"""Optimizer runs for the Strategy Analyzer queue (2026-11-28). Imported by runner.py for specs with
"backtest_type": "Optimize".

A spec gives every strategy setting explicitly, because the Optimize grid keeps its own values:
  "params": {"StopLossTicks": "125;285;40", "Length": "115;115;1", "EnableBreakeven": "False", "BeTrailUpdateMode": "OnBar"}
      numbers: "min;max;increment" (one value: "v;v;1"); switches: "True", "False" or "Optimize"; enums: the item's text
  "bool_display": {"EnableBreakeven": "Enable Breakeven"}   display name of every switch (the grid's id uses it)
  "expected_iterations": 1350
Every optimizer editor the grid shows must be named in "params"; an editor that is not is an error, so a range left
over from an earlier run cannot multiply the grid unnoticed.

Each iteration is written by the AtsOptLog optimization fitness to C:\\ats\\opt\\current\\iterations.csv; when the run
ends the folder becomes C:\\ats\\opt\\<run_id>. The result folder C:\\ats\\results\\<run_id> gets meta.json only."""
import json
import os
import re
import shutil
import time
import traceback

from pywinauto.keyboard import send_keys

import ntui
import sa as S

RES = r"C:\ats\results"
OPT = r"C:\ats\opt"
OCUR = os.path.join(OPT, "current")
TCUR = r"C:\ats\trades\current"
BT = "StrategyAnalyzerTabPropertiesPropertyGridEditorBacktestType"
SRWD = "ParameterPropertyGridEditorSRWD_"
BOOL = "BoolOptimizeParameterDescriptor_"
SKIP_PREFIXES = ("StrategyAnalyzerTabProperties", "BarsPeriod", "NinjaScriptBase", "StrategyBase", "Optimizer")


def now():
    return time.strftime("%Y-%m-%d %H:%M:%S")


def set_mode(w, pid, want):
    """Backtest type of the analyzer ('Backtest' or 'Optimize'); returns the (re-read) window."""
    bt = S.by_id(w, BT, exact=True)
    if S.get_value(bt) == want:
        return w
    S.set_combo(bt, want)
    time.sleep(1.5)
    w = S.get_sa(pid)
    got = S.get_value(S.by_id(w, BT, exact=True))
    if got != want:
        raise RuntimeError(f"backtest type is {got!r}, wanted {want!r}")
    return w


_UIA = []


def _first_edit(el):
    """The first Edit inside a range editor (native search, 0.02 s; walking its descendants in Python took 0.1 s each)."""
    try:
        from pywinauto.controls.uiawrapper import UIAWrapper
        from pywinauto.uia_defines import IUIA
        from pywinauto.uia_element_info import UIAElementInfo
        if not _UIA:
            _UIA.append(IUIA().iuia)
        e = el.element_info.element.FindFirst(4, _UIA[0].CreatePropertyCondition(30003, 50004))   # ControlType = Edit
        if e:
            return UIAWrapper(UIAElementInfo(e))
    except Exception:
        pass
    eds = el.descendants(control_type="Edit")
    return eds[0] if eds else None


NAMES = []          # wanted settings whose names contain an underscore (the id of an editor is '<name>_...'; set by apply_params, 2026-11-30)


def editors(w):
    """The strategy's editors in Optimize mode: (numbers, switches, others).
    numbers: property -> inner Edit of the range editor; switches: id tail ('<Group>_<Display Name>') -> combo;
    others: property -> ordinary editor (strings and anything the optimizer does not vary)."""
    nums, bools, others = {}, {}, {}
    for aid, el in S.all_ids(w):
        if aid.startswith(SRWD):
            tail = aid[len(SRWD):]
            prop = next((p for p in NAMES if tail == p or tail.startswith(p + "_")), tail.split("_", 1)[0])
            ed = _first_edit(el)
            if ed is not None:
                nums[prop] = ed
        elif BOOL in aid:
            bools[aid.split(BOOL, 1)[1]] = el
        elif "PropertyGridEditorPDEX_" in aid:
            pre, prop = aid.split("PropertyGridEditorPDEX_", 1)
            if pre in SKIP_PREFIXES or prop.startswith("PDEX_"):
                continue
            others[prop] = el
    return nums, bools, others


def shown(text):
    """'100;300;50 (60)' -> '100;300;50' (the grid appends the single value in parentheses)."""
    t = (text or "").strip()
    return t.split(" (", 1)[0].strip() if t.endswith(")") and " (" in t else t


def same_range(a, b):
    pa, pb = shown(a).split(";"), shown(b).split(";")
    if len(pa) != len(pb):
        return False
    for x, y in zip(pa, pb):
        try:
            if abs(float(x.replace(",", "")) - float(y.replace(",", ""))) > 1e-9:
                return False
        except ValueError:
            if x.strip() != y.strip():
                return False
    return True


def clock(v):
    """(hour, minute, second) of a clock-time text ('08:30:00', '08:30 AM', '3:00 PM'), else None."""
    m = re.match(r"^(?:\d{1,2}/\d{1,2}/\d{4}\s+)?(\d{1,2}):(\d{2})(?::(\d{2}))?\s*([AaPp][Mm])?$", str(v).strip())
    if not m:
        return None
    h = int(m.group(1))
    if m.group(4):
        h = h % 12 + (12 if m.group(4).lower() == "pm" else 0)
    return h, int(m.group(2)), int(m.group(3) or 0)


def same_other(cur, value):
    """An ordinary editor shows the wanted value: the same text, the same switch position, or the same clock time
    (a time editor shows '08:30 AM' for '08:30:00')."""
    if isinstance(cur, bool):
        return str(cur).lower() == str(value).lower()
    a, b = clock(cur), clock(value)
    if a is not None or b is not None:
        if a is None or b is None:
            return False
        if not re.search(r"[AaPp][Mm]\s*$", str(cur).strip()) and 1 <= a[0] <= 12:
            return False   # a 12-hour time editor without its AM/PM part: not a complete value (seen after writing '02:00:00')
        return a == b
    return str(cur) == str(value)


def clock_forms(value):
    """Ways to write a clock time into a time editor, the editor's own form ('02:00 AM') first: written as
    '02:00:00' the editor on a7-max shows '02:00 ' with the AM/PM part empty (probe of 2026-11-29)."""
    c = clock(value)
    if c is None:
        return [str(value)]
    h, m, s = c
    ap = "AM" if h < 12 else "PM"
    h12 = h % 12 or 12
    out = [f"{h12:02d}:{m:02d} {ap}", f"{h12}:{m:02d} {ap}", str(value)]
    return list(dict.fromkeys(out))


def set_range(e, text):
    try:
        e.set_focus()
    except Exception:
        pass
    time.sleep(0.1)
    try:
        e.iface_value.SetValue(text)
    except Exception:
        try:
            e.set_focus()
        except Exception:
            pass
        send_keys("^a")
        send_keys(text.replace(" ", "{SPACE}"), pause=0.01)
    time.sleep(0.1)
    send_keys("{TAB}")
    time.sleep(0.25)


def set_switch(w, key, value):
    """Choose True, False or Optimize in a switch's combo; the element is looked up afresh (rows are re-created when
    the grid scrolls) and the list is given time to open."""
    last = None
    for attempt in range(4):
        el = editors(w)[1][key]
        if S.get_value(el) == value:
            return value
        try:
            el.set_focus()
        except Exception:
            pass
        time.sleep(0.2)
        try:
            el.expand()
        except Exception as e:
            last = e
            time.sleep(0.5)
            continue
        hit = None
        t0 = time.time()
        while time.time() - t0 < 4 and hit is None:
            time.sleep(0.3)
            for it in el.descendants(control_type="ListItem"):
                names = [it.element_info.name] + [x.element_info.name for x in it.descendants(control_type="Text")]
                if value in names:
                    hit = it
                    break
        if hit is None:
            try:
                el.collapse()
            except Exception:
                pass
            send_keys("{ESC}")
            time.sleep(0.5)
            continue
        try:
            hit.select()
        except Exception:
            hit.click_input()
        time.sleep(0.4)
        try:
            el.collapse()
        except Exception:
            pass
        time.sleep(0.3)
    got = S.get_value(editors(w)[1][key])
    if got != value:
        raise RuntimeError(f"switch {key!r} shows {got!r}, wanted {value!r} ({last})")
    return got


def bool_key(bools, display):
    hits = [k for k in bools if k == display or k.endswith("_" + display)]
    if len(hits) != 1:
        raise RuntimeError(f"switch {display!r}: {len(hits)} editors match among {sorted(bools)}")
    return hits[0]


def apply_params(w, spec, meta):
    wanted = dict(spec.get("params") or {})
    NAMES[:] = sorted((p for p in wanted if "_" in p), key=len, reverse=True)
    disp = spec.get("bool_display") or {}
    nums, bools, others = editors(w)
    meta["editors"] = {"numbers": sorted(nums), "switches": sorted(bools), "others": sorted(others)}
    bool_props = {}
    for prop, d in disp.items():
        if prop in wanted:
            bool_props[prop] = bool_key(bools, d)
    unknown = [p for p in wanted if p not in nums and p not in bool_props and p not in others]
    if unknown:
        raise RuntimeError(f"settings not in the grid: {unknown}")
    unset = [p for p in nums if p not in wanted] + [k for k in bools if k not in bool_props.values()]
    if unset:
        raise RuntimeError(f"grid editors without a value in the spec: {unset}")
    def look(snap, prop, value):
        """(element, shown value, matches) from a snapshot of the grid (editors(w))."""
        n2, b2, o2 = snap
        if prop in n2:
            cur = n2[prop].iface_value.CurrentValue
            return n2[prop], cur, same_range(cur, value)
        if prop in bool_props:
            el = b2[bool_props[prop]]
            cur = S.get_value(el)
            return el, cur, cur == value
        el = o2[prop]
        cur = S.get_value(el)
        return el, cur, same_other(cur, value)

    def write(el, prop, value, attempt):
        if prop in nums:
            set_range(el, value)
        elif prop in bool_props:
            set_switch(w, bool_props[prop], value)
        elif el.element_info.class_name == "CheckBox":
            S.set_check(el, value.lower() == "true")
        elif el.element_info.control_type == "ComboBox":
            S.set_combo(el, value)
        else:
            forms = clock_forms(value)
            S.set_text(el, forms[attempt % len(forms)])

    # One fresh snapshot tells which settings differ (a class that was run before has none: 1 s instead of 8-40 s); those are written
    # the careful way, one at a time with a fresh look each (rows are re-created when the grid scrolls, and an element taken before
    # an earlier write can belong to another row by then: writing the old snapshot's elements set the wrong rows, seen 2026-11-29).
    def current(prop, value):
        n2, b2, o2 = editors(w)
        if prop in n2:
            cur = n2[prop].iface_value.CurrentValue
            return n2[prop], cur, same_range(cur, value)
        if prop in bool_props:
            el = b2[bool_props[prop]]
            cur = S.get_value(el)
            return el, cur, cur == value
        el = o2[prop]
        cur = S.get_value(el)
        return el, cur, same_other(cur, value)

    got, bad = {}, {}
    first = editors(w)
    todo = []
    for prop, value in wanted.items():
        value = str(value)
        try:
            _, cur, ok = look(first, prop, value)
        except Exception:
            cur, ok = None, False
        got[prop] = cur
        if not ok:
            todo.append((prop, value))
    for prop, value in todo:
        ok, cur = False, None
        for attempt in range(5):
            el, cur, ok = current(prop, value)
            if ok:
                break
            write(el, prop, value, attempt)
            time.sleep(0.2)
        got[prop] = cur
        if not ok:
            bad[prop] = [value, str(cur)]
    bad = {}                                          # decided by the fresh look below
    # a last look at everything together (a later edit must not have disturbed an earlier one)
    n2, b2, o2 = editors(w)
    for prop, value in wanted.items():
        value = str(value)
        try:
            el, cur, ok = look((n2, b2, o2), prop, value)
        except Exception as e:
            cur, ok = f"<{type(e).__name__}>", False
        got[prop] = cur
        if not ok:
            bad[prop] = [value, str(cur)]
    meta["params_shown"] = got
    meta["param_mismatch"] = bad
    if bad:
        raise RuntimeError(f"settings did not take the intended values: {bad}")


def count_lines(f):
    try:
        with open(f, "rb") as fh:
            return fh.read().count(b"\n")
    except Exception:
        return 0


def do_opt(spec, w, pid, log):
    rid = spec["run_id"]
    out = os.path.join(RES, rid)
    tmp = out + ".partial"
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    meta = dict(spec)
    meta["started"] = now()
    notes = []
    status, error = "ok", ""
    expected = int(spec.get("expected_iterations") or 0)
    f = os.path.join(OCUR, "iterations.csv")
    n = 0
    shutil.rmtree(OCUR, ignore_errors=True)   # never hand a previous run's log to this one
    t_all = time.time()
    def stamp(name):   # how long each step takes (2026-11-29: the overhead of a run was measured at 28-40 s)
        meta.setdefault("timing", {})[name] = round(time.time() - t_all, 1)
    try:
        S.wait_idle(w, 900)
        stamp("idle")
        w = set_mode(w, pid, "Optimize")
        stamp("mode")
        S.select_strategy(w, spec["strategy_display"], pid)
        stamp("select")
        if S.EXPANDED:   # categories of the settings list that were collapsed (their editors did not exist)
            meta["categories_expanded"] = list(S.EXPANDED)
        if len(S.TRACE) > 1 or any("raised" in str(t[0]) for t in S.TRACE):   # the first way of choosing the strategy did not work
            meta["select_trace"] = [[str(t[0])[:60], list(t[1]), t[2]] for t in S.TRACE]
        time.sleep(0.5)
        w = S.get_sa(pid)
        apply_params(w, spec, meta)
        stamp("params")
        months = {"01": "JAN", "02": "FEB", "03": "MAR", "04": "APR", "05": "MAY", "06": "JUN", "07": "JUL",
                  "08": "AUG", "09": "SEP", "10": "OCT", "11": "NOV", "12": "DEC"}
        sym = spec["instrument"]
        m_ = sym.split()
        want_inst = f"{m_[0]} {months.get(m_[1].split('-')[0], '')}{m_[1].split('-')[1]}" if len(m_) == 2 and "-" in m_[1] else sym
        cur_inst = S.get_value(S.by_id(w, "textBox", exact=True))
        meta["instrument_applied"] = cur_inst if cur_inst == want_inst else S.set_instrument(w, sym)
        if meta["instrument_applied"] != want_inst:
            raise RuntimeError(f"instrument shows {meta['instrument_applied']!r}, wanted {want_inst!r}")
        el = S.by_id(w, "PART_editor", exact=True)
        want_bt = spec.get("bar_type", "Minute")
        meta["bar_type_applied"] = want_bt if S.get_value(el) == want_bt else S.set_combo(el, want_bt)
        el = S.by_id(w, "BarsPeriodPropertyGridEditorPDEX_PDEX_Value")
        want_bv = str(spec.get("bar_value", 1))
        meta["bar_value_applied"] = want_bv if str(S.get_value(el)) == want_bv else S.set_text(el, want_bv)
        el = S.by_id(w, "NinjaScriptBasePropertyGridEditorPDEX_From")
        meta["from_applied"] = spec["from"] if S.get_value(el) == spec["from"] else S.set_date(el, spec["from"])
        el = S.by_id(w, "NinjaScriptBasePropertyGridEditorPDEX_To")
        meta["to_applied"] = spec["to"] if S.get_value(el) == spec["to"] else S.set_date(el, spec["to"])
        for k_, want_ in (("bar_type_applied", want_bt), ("bar_value_applied", want_bv), ("from_applied", spec["from"]), ("to_applied", spec["to"])):
            if str(meta[k_]) != str(want_):
                raise RuntimeError(f"{k_}={meta[k_]!r}, wanted {want_!r}")
        base = {"OrderFillResolution": spec.get("fill_resolution", "Standard"), "Slippage": 0,
                "OptimizationFitness": spec.get("fitness", "AtsOptLog"), "Optimizer": spec.get("optimizer", "Default")}
        if spec.get("trading_hours"):
            base["TradingHoursInstance"] = spec["trading_hours"]
        base.update(spec.get("base_settings") or {})
        applied = {}
        for key, value in base.items():
            el = S.by_id(w, key if "PropertyGridEditorPDEX_" in key else "StrategyBasePropertyGridEditorPDEX_" + key)
            cur = S.get_value(el)
            if str(cur) == str(value):
                applied[key] = cur
            elif el.element_info.class_name == "CheckBox":
                applied[key] = S.set_check(el, str(value).lower() == "true")
            elif el.element_info.control_type == "ComboBox":
                applied[key] = S.set_combo(el, str(value))
            else:
                applied[key] = S.set_text(el, value)
            if str(applied[key]) != str(value):
                raise RuntimeError(f"analyzer setting {key} shows {applied[key]!r}, wanted {value!r}")
        meta["base_settings_applied"] = applied
        for aid, wantv in (("StrategyBasePropertyGridEditorPDEX_IncludeCommission", False),
                           ("StrategyBasePropertyGridEditorPDEX_IsOptimizeDataSeries", False),
                           ("StrategyBasePropertyGridEditorPDEX_IsTickReplay", bool(spec.get("tick_replay", False)))):
            try:
                el = S.by_id(w, aid)
            except RuntimeError:
                continue
            if bool(el.get_toggle_state()) != wantv:
                el.toggle()
                time.sleep(0.4)
            if bool(el.get_toggle_state()) != wantv:
                raise RuntimeError(f"{aid} did not take {wantv}")
        settings = {}
        for aid, el in S.all_ids(w):
            if "licen" in aid.lower():
                continue
            try:
                settings[aid] = S.get_value(el)
            except Exception as e:
                settings[aid] = f"<{e}>"
        meta["settings_actual"] = settings
        shutil.rmtree(OCUR, ignore_errors=True)
        os.makedirs(OCUR)
        if spec.get("log_trades"):
            open(os.path.join(OCUR, "trades.flag"), "w").close()
        shutil.rmtree(TCUR, ignore_errors=True)   # AtsTradeDump stays silent during optimizations
        stamp("settings")
        timeout = float(spec.get("timeout", 14400))
        btn = S.run_button(w)
        t0 = time.time()
        btn.click_input()
        last, last_change, vis_since, first_line = -1, t0, None, None
        while True:
            time.sleep(2.0)
            t = time.time()
            n = count_lines(f)
            vis = S.run_visible(w)
            if n != last:
                last, last_change = n, t
                if first_line is None and n > 0:
                    first_line = t - t0
            vis_since = (vis_since or t) if vis else None
            idle = vis_since is not None and t - vis_since
            quiet = t - last_change
            if vis and expected and n >= expected + 1 and quiet >= 3:
                break
            if vis and n >= max(expected, 1) and quiet >= float(spec.get("quiet_seconds", 45)) and idle >= 20:
                notes.append({"note": "no extra line after the grid (the best result was not run again)"})
                break
            if vis and n == 0 and t - t0 > float(spec.get("start_timeout", 240)) and idle >= 60:
                raise RuntimeError("no iteration was logged")
            if vis and 0 < n < expected and quiet >= float(spec.get("stall_seconds", 180)) and idle >= 60:
                status = "short"
                error = f"{n} lines for {expected} expected iterations"
                break
            if t - t0 > timeout:
                for b in w.descendants(control_type="Button"):
                    if b.element_info.automation_id == "btnCancel" or (b.element_info.name or "") == "Abort":
                        try:
                            b.invoke()
                        except Exception:
                            pass
                S.wait_idle(w, 600)
                raise RuntimeError(f"optimization timed out after {timeout:.0f} s with {n} lines (aborted)")
        meta["run_seconds"] = round(time.time() - t0, 1)
        stamp("run_end")
        meta["first_line_seconds"] = None if first_line is None else round(first_line, 1)
    except Exception as e:
        status, error = "error", f"{type(e).__name__}: {e}"
        notes.append({"traceback": traceback.format_exc()[-2500:]})
        try:
            send_keys("{ESC}")
        except Exception:
            pass
    n = count_lines(f)
    meta["iterations_logged"] = n
    meta["expected_iterations"] = expected
    dest = os.path.join(OPT, rid)
    try:
        if os.path.isdir(OCUR):
            shutil.rmtree(dest, ignore_errors=True)
            os.replace(OCUR, dest)
            meta["log_folder"] = dest
            meta["log_bytes"] = os.path.getsize(os.path.join(dest, "iterations.csv")) if n else 0
    except Exception as e:
        notes.append({"move_error": str(e)})
    meta["status"] = status
    meta["error"] = error
    meta["notes"] = notes
    meta["finished"] = now()
    with open(os.path.join(tmp, "meta.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=1, default=str)
    shutil.rmtree(out, ignore_errors=True)
    os.replace(tmp, out)
    log(f"{rid}: optimize {status} lines={n}/{expected} secs={meta.get('run_seconds')} {error[:300]}")
