# timeout=86400
"""Batch backtest runner for NinjaTrader 8's Strategy Analyzer (runs in the test account's desktop session).

Reads run specs from C:\\ats\\queue.json (a JSON list; re-read after every run so it can grow while
running) and executes every spec whose result folder does not exist yet, in order. For each run it
writes C:\\ats\\results\\<run_id>\\ with meta.json (spec + settings actually applied), summary.json
(the analyzer's Summary grid), trades.csv (every trade, from the AtsTradeDump performance metric) and
ntlog.txt (NinjaTrader log lines written during the run). Stops when C:\\ats\\stop_runner exists.
The license key, when a spec asks for it, is read from C:\\ats\\secret\\license-key and never printed."""
import csv
import glob
import json
import os
import shutil
import sys
import time
import traceback

sys.path.insert(0, r"C:\ats")
import ntui  # noqa: E402
import sa as S  # noqa: E402
import optrun  # noqa: E402  (specs with "backtest_type": "Optimize"; added 2026-11-28)

QUEUE = r"C:\ats\queue.json"
RES = r"C:\ats\results"
CUR = r"C:\ats\trades\current"
STOP = r"C:\ats\stop_runner"
KEYFILE = r"C:\ats\secret\license-key"
NTLOG = os.path.expandvars(r"%USERPROFILE%\Documents\NinjaTrader 8\log")
SKIP_PREFIXES = ("StrategyAnalyzerTabProperties", "BarsPeriod", "NinjaScriptBase", "StrategyBase")

os.makedirs(RES, exist_ok=True)


def now():
    return time.strftime("%Y-%m-%d %H:%M:%S")


def log(msg):
    line = f"{now()} {msg}"
    print(line, flush=True)
    with open(os.path.join(RES, "_runner.log"), "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def latest_log():
    files = glob.glob(os.path.join(NTLOG, "log.*.txt"))
    return max(files, key=os.path.getmtime)


def log_mark():
    f = latest_log()
    return f, os.path.getsize(f)


def log_since(mark):
    f, pos = mark
    cur = latest_log()
    if cur != f:
        pos = 0
    with open(cur, "rb") as fh:
        fh.seek(pos)
        return fh.read().decode("utf-8", "replace")


def strategy_params(w):
    out = {}
    for aid, el in S.all_ids(w):
        if "PropertyGridEditorPDEX_" in aid:
            pre, prop = aid.split("PropertyGridEditorPDEX_", 1)
            if pre in SKIP_PREFIXES or prop.startswith("PDEX_"):
                continue
            out[prop] = (pre, el)
    return out


def set_param(el, value):
    cls = el.element_info.class_name
    if cls == "CheckBox":
        return S.set_check(el, str(value).lower() in ("1", "true", "yes", "on"))
    if el.element_info.control_type == "ComboBox":
        return S.set_combo(el, str(value))
    if cls == "XamMaskedEditor":
        if optrun.clock(value) is not None:   # a time editor: written in its own form, read back with its AM/PM part
            last = None
            for f in optrun.clock_forms(value):
                last = S.set_text(el, f)
                if optrun.same_other(last, value):
                    break
            return last
        return S.set_date(el, str(value))
    return S.set_text(el, value)


def _norm(v):
    import re as _re
    if isinstance(v, bool):
        return "true" if v else "false"
    s = str(v).strip()
    if s.lower() in ("true", "false", "on", "off"):
        return "true" if s.lower() in ("true", "on") else "false"
    m = _re.match(r"^(?:\d{1,2}/\d{1,2}/\d{4}\s+)?(\d{1,2}):(\d{2})(?::\d{2})?\s*([AaPp][Mm])?$", s)
    if m:
        h = int(m.group(1))
        if m.group(3):
            h = h % 12 + (12 if m.group(3).lower() == "pm" else 0)
        return f"{h:02d}:{m.group(2)}"
    t = s.replace(",", "")
    try:
        return repr(float(t))
    except ValueError:
        return s


def same_value(a, b):
    if a is None:
        return False
    if optrun.clock(b) is not None:
        return optrun.same_other(a, b)
    return _norm(a) == _norm(b)


def parse_int(s):
    try:
        return int(str(s).replace(",", "").strip())
    except Exception:
        return None


def handle_dialogs(before, pid, notes):
    for w in ntui.new_windows(before, pid):
        try:
            title = w.window_text()
            if title.startswith(("Strategy Analyzer", "NinjaScript", "Chart", "Market Analyzer", "Settings")) or not title and not ntui.button_names(w):
                continue
            tx = ntui.texts(w, 30)
            btns = ntui.button_names(w)
            notes.append({"title": title, "texts": tx, "buttons": btns})
            for b in ("OK", "Close", "No"):
                if ntui.click_button(w, b):
                    break
        except Exception as e:
            notes.append({"error": str(e)})


def capture_output(pid):
    """Text of the NinjaScript Output window (copied through the clipboard), or None."""
    from pywinauto import clipboard
    from pywinauto.keyboard import send_keys
    ow = [x for x in ntui.nt_windows(pid) if x.window_text().startswith("NinjaScript Output")]
    if not ow:
        return None
    ed = [e for e in ow[0].descendants(control_type="Edit") if e.element_info.automation_id == "syntaxEditor"]
    if not ed:
        return None
    try:
        clipboard.EmptyClipboard()
    except Exception:
        pass
    try:
        ow[0].set_focus()
        time.sleep(0.4)
    except Exception:
        pass
    ed[0].click_input()
    time.sleep(0.2)
    send_keys("^a")
    send_keys("^c")
    time.sleep(0.4)
    try:
        return clipboard.GetData()
    except Exception:
        return ""


def pick_dump(total):
    files = []
    for f in glob.glob(os.path.join(CUR, "*.csv")):
        with open(f, newline="", encoding="utf-8", errors="replace") as fh:
            rows = list(csv.reader(fh))
        files.append((len(rows), f, rows))
    files.sort(key=lambda x: -x[0])
    by_inst = {}
    for n, f, rows in files:
        insts = {r[1] for r in rows if len(r) > 1}
        if len(insts) == 1:
            i = next(iter(insts))
            if i not in by_inst or n > by_inst[i][0]:
                by_inst[i] = (n, f, rows)
    return files, by_inst


def do_run(spec, w, pid):
    rid = spec["run_id"]
    out = os.path.join(RES, rid)
    tmp = out + ".partial"
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    meta = dict(spec)
    meta["started"] = now()
    notes = []
    before = {ntui.handle(x) for x in ntui.nt_windows(pid)}
    mark = log_mark()
    out_before = capture_output(pid) if spec.get("capture_output") else None
    status, error = "ok", ""
    summ = {}
    t_run = None
    try:
        S.wait_idle(w, 900)
        w = optrun.set_mode(w, pid, "Backtest")   # an optimization may have left the analyzer in Optimize mode
        S.select_strategy(w, spec["strategy_display"], pid)
        params = strategy_params(w)
        meta["param_class"] = sorted({p for p, _ in params.values()})
        applied, missing = {}, []
        wanted = spec.get("params") or {}
        required = set(spec["params_required"]) if "params_required" in spec else set(wanted)
        for prop, value in wanted.items():
            if prop not in params:
                if prop in required:
                    raise RuntimeError(f"parameter {prop!r} not found; have {sorted(params)}")
                missing.append(prop)
                continue
            el = params[prop][1]
            try:
                cur = S.get_value(el)
            except Exception:
                cur = None
            applied[prop] = cur if same_value(cur, value) else set_param(el, value)
        meta["params_applied"] = applied
        meta["params_missing"] = missing
        # The analyzer keeps a strategy's previous values when it is selected again: read every value back.
        mism = {}
        for attempt in range(2):
            params2 = strategy_params(w)
            mism = {}
            for prop, value in wanted.items():
                if prop not in params2:
                    continue
                try:
                    got = S.get_value(params2[prop][1])
                except Exception as e:
                    got = f"<{e}>"
                if not same_value(got, value):
                    mism[prop] = [str(value), str(got)]
            if not mism:
                break
            for prop in mism:
                set_param(params2[prop][1], wanted[prop])
        meta["param_mismatch"] = mism
        if mism:
            raise RuntimeError(f"parameters did not take the intended values: {mism}")
        lic = spec.get("license")
        if lic:
            lp = [p for p in params if "licen" in p.lower()]
            if not lp:
                raise RuntimeError(f"no license parameter; have {sorted(params)}")
            if lic == "key":
                with open(KEYFILE, encoding="utf-8") as fh:
                    key = fh.read().strip()
            elif lic == "empty":
                key = ""
            else:
                key = "INVALID-KEY-0000-TEST"
            import hashlib
            from pywinauto.keyboard import send_keys

            def fp(v):
                return hashlib.sha256((v or "").encode("utf-8")).hexdigest()[:12]

            el = params[lp[0]][1]
            for attempt in range(3):
                el.set_focus()
                time.sleep(0.2)
                try:
                    el.iface_value.SetValue(key)
                except Exception:
                    el.click_input()
                    send_keys("^a{BACKSPACE}")
                    if key:
                        send_keys(key.replace(" ", "{SPACE}").replace("+", "{+}").replace("%", "{%}").replace("^", "{^}"), pause=0.01)
                send_keys("{TAB}")
                time.sleep(0.4)
                el = strategy_params(w)[lp[0]][1]
                got = S.get_value(el)
                if fp(got) == fp(key):
                    break
            meta["license_param"] = lp[0]
            meta["license_key_used"] = lic
            meta["license_fp_expected"] = fp(key)
            meta["license_fp_actual"] = fp(got)
            meta["license_value_matches"] = fp(got) == fp(key)
            if not meta["license_value_matches"]:
                raise RuntimeError("license field did not take the intended value")
            key = got = None
        MONTHS = {"01": "JAN", "02": "FEB", "03": "MAR", "04": "APR", "05": "MAY", "06": "JUN", "07": "JUL",
                  "08": "AUG", "09": "SEP", "10": "OCT", "11": "NOV", "12": "DEC"}

        def shown(sym):
            m_ = sym.split()
            if len(m_) == 2 and "-" in m_[1]:
                mm, yy = m_[1].split("-")
                return f"{m_[0]} {MONTHS.get(mm, mm)}{yy}"
            return sym

        cur_inst = S.get_value(S.by_id(w, "textBox", exact=True))
        if spec.get("instrument_list"):
            want = "<" + spec["instrument_list"] + ">"
            meta["instrument_applied"] = cur_inst if cur_inst == want else S.set_instrument_list(w, spec["instrument_list"])
        else:
            meta["instrument_applied"] = cur_inst if cur_inst == shown(spec["instrument"]) else S.set_instrument(w, spec["instrument"])
        el = S.by_id(w, "PART_editor", exact=True)
        want_bt = spec.get("bar_type", "Minute")
        meta["bar_type_applied"] = want_bt if S.get_value(el) == want_bt else S.set_combo(el, want_bt)
        if want_bt == "Order Flow Volumetric":
            # Volumetric series: second PART_editor combo = base period type, then base period value and delta type;
            # the "Value" editor below is ticks per level (bar_value). Added 2026-11-25.
            panel = S.settings_panel(w)
            combos = [c for c in panel.descendants(control_type="ComboBox") if (c.element_info.automation_id or "") == "PART_editor"]
            if len(combos) < 2:
                raise RuntimeError("no base period type combo for the Volumetric series")
            want_vt = spec.get("vol_base_type", "Minute")
            meta["vol_base_type_applied"] = want_vt if S.get_value(combos[1]) == want_vt else S.set_combo(combos[1], want_vt)
            el = S.by_id(w, "BarsPeriodPropertyGridEditorPDEX_PDEX_BaseBarsPeriodValue")
            want_vv = str(spec.get("vol_base_value", 1))
            meta["vol_base_value_applied"] = want_vv if str(S.get_value(el)) == want_vv else S.set_text(el, want_vv)
            el = S.by_id(w, "BarsPeriodPropertyGridEditorPDEX_PDEX_VolumetricDeltaType")
            want_vd = spec.get("vol_delta_type", "BidAsk")
            meta["vol_delta_type_applied"] = want_vd if S.get_value(el) == want_vd else S.set_combo(el, want_vd)
            for k_, want_ in (("vol_base_type_applied", want_vt), ("vol_base_value_applied", want_vv), ("vol_delta_type_applied", want_vd)):
                if str(meta[k_]) != str(want_):
                    raise RuntimeError(f"Volumetric setting did not take: {k_}={meta[k_]!r}, wanted {want_!r}")
        el = S.by_id(w, "BarsPeriodPropertyGridEditorPDEX_PDEX_Value")
        want_bv = str(spec.get("bar_value", 1))
        meta["bar_value_applied"] = want_bv if str(S.get_value(el)) == want_bv else S.set_text(el, want_bv)
        el = S.by_id(w, "NinjaScriptBasePropertyGridEditorPDEX_From")
        meta["from_applied"] = spec["from"] if S.get_value(el) == spec["from"] else S.set_date(el, spec["from"])
        el = S.by_id(w, "NinjaScriptBasePropertyGridEditorPDEX_To")
        meta["to_applied"] = spec["to"] if S.get_value(el) == spec["to"] else S.set_date(el, spec["to"])
        if spec.get("trading_hours"):
            meta["trading_hours_applied"] = S.set_combo(S.by_id(w, "StrategyBasePropertyGridEditorPDEX_TradingHoursInstance"), spec["trading_hours"])
        if spec.get("fill_resolution"):
            meta["fill_resolution_applied"] = S.set_combo(S.by_id(w, "StrategyBasePropertyGridEditorPDEX_OrderFillResolution"), spec["fill_resolution"])
        # Tick Replay (the box appears once NinjaTrader's "Show Tick Replay" option is on): always set explicitly,
        # off unless the spec asks, so one run's setting cannot carry into the next. Added 2026-11-25.
        want_tr = bool(spec.get("tick_replay", False))
        try:
            tr = S.by_id(w, "StrategyBasePropertyGridEditorPDEX_IsTickReplay")
        except RuntimeError:
            tr = None
        if tr is not None:
            if bool(tr.get_toggle_state()) != want_tr:
                tr.toggle()
                time.sleep(0.4)
            meta["tick_replay_applied"] = bool(tr.get_toggle_state())
            if meta["tick_replay_applied"] != want_tr:
                raise RuntimeError("Tick Replay setting did not take")
        elif want_tr:
            raise RuntimeError("no Tick Replay box: enable Tools > Settings > Market data > Show Tick Replay")
        # Any other analyzer setting, by automation-id suffix (StrategyBase... unless a full id is given), in order:
        # e.g. {"OrderFillResolutionType": "Tick", "OrderFillResolutionValue": 1, "IsExitOnSessionCloseStrategy": true}
        for key, value in (spec.get("base_settings") or {}).items():
            aid = key if "PropertyGridEditorPDEX_" in key else "StrategyBasePropertyGridEditorPDEX_" + key
            meta.setdefault("base_settings_applied", {})[key] = set_param(S.by_id(w, aid), value)
            time.sleep(0.3)
        el = S.by_id(w, "StrategyBasePropertyGridEditorPDEX_IncludeCommission")
        if S.get_value(el):
            S.set_check(el, False)
        settings = {}
        for aid, el in S.all_ids(w):
            if "licen" in aid.lower():
                settings[aid] = "<set>" if S.get_value(el) else "<empty>"
                continue
            try:
                settings[aid] = S.get_value(el)
            except Exception as e:
                settings[aid] = f"<{e}>"
        meta["settings_actual"] = settings
        if meta["instrument_applied"] in (None, "", "Select"):
            raise RuntimeError("instrument not applied")
        shutil.rmtree(CUR, ignore_errors=True)
        os.makedirs(CUR)
        t_run, hidden = S.run(w, timeout=spec.get("timeout", 2400))
        meta["run_seconds"] = round(t_run, 1)
        meta["run_button_hid"] = hidden
        time.sleep(1.0)
        summ = S.summary(w)
    except Exception as e:
        status, error = "error", f"{type(e).__name__}: {e}"
        notes.append({"traceback": traceback.format_exc()[-2000:]})
        try:
            from pywinauto.keyboard import send_keys
            send_keys("{ESC}")
        except Exception:
            pass
    handle_dialogs(before, pid, notes)
    if spec.get("capture_output"):
        try:
            after = capture_output(pid) or ""
            prev = out_before or ""
            new = after[len(prev):] if after.startswith(prev) else after
            with open(os.path.join(tmp, "output.txt"), "w", encoding="utf-8") as fh:
                fh.write(new)
            meta["output_lines"] = len(new.splitlines())
        except Exception as e:
            notes.append({"output_capture_error": str(e)})
        try:
            S.get_sa(pid).set_focus()
        except Exception:
            pass
    nt = log_since(mark)
    with open(os.path.join(tmp, "ntlog.txt"), "w", encoding="utf-8") as fh:
        fh.write(nt)
    total = parse_int((summ.get("Total # of trades") or (None,))[0]) if summ else None
    files, by_inst = pick_dump(total)
    meta["dump_files"] = [(os.path.basename(f), n) for n, f, _ in files]
    # A strategy that trades a second instrument itself (e.g. NQ and MNQ) has no single-instrument file with all its
    # trades; then take the file whose row count equals the Summary's total (not for instrument-list baskets).
    exact = [x for x in files if total is not None and x[0] == total] if not spec.get("instrument_list") else []
    if exact and not any(v[0] == total for v in by_inst.values()):
        n, f, rows = exact[0]
        shutil.copyfile(f, os.path.join(tmp, "trades.csv"))
        meta["trades_dumped"] = n
        meta["dump_profit_sum"] = round(sum(float(r[10]) for r in rows), 2)
        meta["multi_instrument_trades"] = {i: sum(1 for r in rows if len(r) > 1 and r[1] == i) for i in sorted({r[1] for r in rows if len(r) > 1})}
    elif by_inst:
        n, f, rows = max(by_inst.values(), key=lambda x: x[0])
        shutil.copyfile(f, os.path.join(tmp, "trades.csv"))
        meta["trades_dumped"] = n
        meta["dump_profit_sum"] = round(sum(float(r[10]) for r in rows), 2)
        if len(by_inst) > 1:
            meta["instruments_in_dump"] = {i: v[0] for i, v in by_inst.items()}
            os.makedirs(os.path.join(tmp, "by_instrument"), exist_ok=True)
            for i, (n2, f2, _) in by_inst.items():
                shutil.copyfile(f2, os.path.join(tmp, "by_instrument", i.replace(" ", "_") + ".csv"))
    else:
        meta["trades_dumped"] = 0
    meta["summary_total_trades"] = total
    if status == "ok":
        if total is None:
            status, error = "error", "no summary"
        elif total == 0:
            status = "no_trades"
        elif meta["trades_dumped"] != total and not meta.get("instruments_in_dump"):
            notes.append({"warning": f"dump has {meta['trades_dumped']} trades, summary {total}"})
    errs = [ln for ln in nt.splitlines() if "|2|" in ln or "|3|" in ln or "rror" in ln]
    meta["ntlog_errors"] = errs[:30]
    meta["status"] = status
    meta["error"] = error
    meta["notes"] = notes
    meta["finished"] = now()
    with open(os.path.join(tmp, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summ, fh, indent=1)
    with open(os.path.join(tmp, "meta.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=1, default=str)
    shutil.rmtree(out, ignore_errors=True)
    os.replace(tmp, out)
    np = (summ.get("Total net profit") or ("",))[0] if summ else ""
    log(f"{rid}: {status} trades={total} net={np} secs={meta.get('run_seconds')} {error[:200]}")


def main():
    pid = None
    for _ in range(120):
        try:
            pid = ntui.nt_pid()
            break
        except Exception:
            time.sleep(5)
    if pid is None:
        raise RuntimeError("NinjaTrader Control Center not reachable")
    w = S.get_sa(pid)
    try:
        w.set_focus()
    except Exception:
        pass
    log("runner started")
    done_this_session = set()
    while not os.path.exists(STOP):
        try:
            with open(QUEUE, encoding="utf-8") as fh:
                queue = json.load(fh)
        except Exception as e:
            log(f"queue unreadable: {e}")
            time.sleep(5)
            continue
        todo = [s for s in queue if not os.path.exists(os.path.join(RES, s["run_id"], "meta.json")) and s["run_id"] not in done_this_session]
        with open(os.path.join(RES, "_progress.json"), "w") as fh:
            json.dump({"time": now(), "queue": len(queue), "todo": len(todo)}, fh)
        if not todo:
            time.sleep(5)
            continue
        spec = todo[0]
        done_this_session.add(spec["run_id"])
        try:
            w = S.get_sa(pid)
            if spec.get("backtest_type") == "Optimize":
                optrun.do_opt(spec, w, pid, log)
            else:
                do_run(spec, w, pid)
        except Exception as e:
            log(f"{spec['run_id']}: runner failure {e}")
            traceback.print_exc()
            time.sleep(3)
    log("runner stopped")


if __name__ == "__main__":
    main()
