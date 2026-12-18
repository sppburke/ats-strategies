#!/usr/bin/env python3
"""DRILL COPY (drills/, 16 Dec 2026): cal_fe/cal_eval.py extended for D1 (connection cut) and D2 (NinjaTrader restart)
drills on FastEval50K after ordinary DEMO sessions.

Preserves all R139 S2-S7 containment and decision invariants: observation-only apart from at most ONE manual HOLD request
(manual_on.ps1, RECOVERY.md section 2). Never switches a row off, never cancels/closes/submits orders, never answers dialogs,
never releases or removes anything.

Usage (each call updates state.json and prints its decision as the LAST line):
  drill_eval.py <state.json> <drill.env> enable <ok|failed>
  drill_eval.py <state.json> <drill.env> sr <state_read output> <exit status>
  drill_eval.py <state.json> <drill.env> tf <tabs_full output> <exit status> <job start HH:MM:SS>
  drill_eval.py <state.json> <drill.env> recon <exit status> <output file>
  drill_eval.py <state.json> <drill.env> hold <completed|failed> <request UTC ISO>
  drill_eval.py <state.json> <drill.env> fault_begin
  drill_eval.py <state.json> <drill.env> fault_end
  drill_eval.py <state.json> <drill.env> tick
Decisions: CONTINUE | RUN RECONCILE_PRE | HOLD <CODE> <text> | END <OUTCOME> <text>.
"""
from pathlib import Path
import ast, json, os, re, subprocess, sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(Path(__file__).resolve().parent))
from evidence import can_inject, entry_cash_ready, fault_times, stamp, healthy
from observations import sampled_cash, tab_brackets

TERMINAL = {"Cancelled", "Filled", "Rejected"}
CONTRACTS = {"MNQ MAR27", "MNQ 03-27"}
ENTRY_RE_BY_SIDE = {
    "1": re.compile(r"FPL1_[0-9a-f]{32}"),
    "-1": re.compile(r"FPS1_[0-9a-f]{32}"),
}
FPX_RE_BY_SIDE = {
    "1": re.compile(r"FPX[12]_(FPL1_[0-9a-f]{32})"),
    "-1": re.compile(r"FPX[12]_(FPS1_[0-9a-f]{32})"),
}
FLAGS = ("completed", "held", "manualHold", "stateOk", "validated", "recoveryRequired")
ROLES_BY_SIDE = {
    "1": {"entry": (("Buy",), "Market"), "stop": (("Sell",), "Stop Market"), "target": (("Sell",), "Limit"), "fpx": (("Sell",), "Market")},
    "-1": {"entry": (("Sell short", "Sell"), "Market"), "stop": (("Buy to cover", "Buy"), "Stop Market"),
           "target": (("Buy to cover", "Buy"), "Limit"), "fpx": (("Buy to cover", "Buy"), "Market")},
}


def settings(path):
    env = {}
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line or line.startswith("#"): continue
        k, _, v = line.partition("=")
        if k in env or "#" in v or not _ or k.strip()!=k or v.strip()!=v: raise ValueError("ambiguous environment")
        env[k] = v
    return env

def load_env(path):
    env = settings(path)
    need = ("DRILL_KIND", "DAY", "EVENING", "PREV_RUN", "PREV_ROUTE", "MVID", "BUILD", "H", "DH", "START_BALANCE", "PRE_CASH",
            "BASE_EXEC", "DRILL", "DRILL_SIDE", "WINDOW_OPEN", "ENTRY_LATEST", "EXIT_LATEST", "START_BY", "END_BY")
    miss = [k for k in need if not env.get(k)]
    if miss: sys.exit("drill.env misses " + ", ".join(miss))
    if env["DRILL_KIND"] not in ("D1", "D2"): sys.exit("DRILL_KIND must be D1 or D2")
    if env["DRILL_SIDE"] not in ("1", "-1"): sys.exit("DRILL_SIDE must be 1 or -1")
    env.setdefault("PRE_FLOOR", "-2000")
    env.setdefault("PRE_CONFIRMED_PROFIT", "0")
    env.setdefault("PRE_MODEL_PROFIT", "0")
    env.setdefault("PRE_DAY_PNL", "0")
    env.setdefault("VERIFIED_RT", "-1")
    env.setdefault("FAULT_AFTER_SEC", "90")
    env.setdefault("FAULT_MAX_SEC", "180" if env["DRILL_KIND"] == "D1" else "600")
    env.setdefault("AUTO_HANDOFF_OPEN", "yes")
    return env


def at(env, hhmmss):   # a time of the calibration evening (naive, Central)
    return datetime.fromisoformat(env["EVENING"] + "T" + hhmmss)


def now_ct(argv):
    if "--now" in argv:
        i = argv.index("--now"); v = argv[i + 1]; del argv[i:i + 2]
        return v
    return datetime.now(timezone.utc).astimezone(timezone(timedelta(hours=-6))).strftime("%H:%M:%S.%f")   # CST in December


def num(v):
    try: return float(str(v).replace(",", "").replace("$", ""))
    except Exception: return None


# ---------- observations ----------
def parse_tf(path, strict=False):
    """A complete account view, or None with the reason."""
    try: text = open(path, encoding="utf-8", errors="strict").read()
    except Exception as e: return None, "unreadable output: %s" % e
    lines = [l.rstrip("\r") for l in text.split("\n")]
    nonempty = [l for l in lines if l.strip()]
    if not nonempty or nonempty[-1] != "[exit 0]": return None, "job did not end with [exit 0]"
    if any(l.startswith("[job.sh] still running") for l in lines): return None, "job timed out"
    if sum(1 for l in lines if l == "RESULT: COMPLETE") != 1: return None, "no single RESULT: COMPLETE"
    tabs, cur = {}, None
    for l in lines:
        m = re.match(r"^(Orders|Positions|Executions|Accounts): grid rows (\d+), other accounts (\d+), DEMO rows (\d+)$", l)
        if m:
            if strict and (m[1] in tabs or int(m[2]) != int(m[3])+int(m[4])):
                return None, "ambiguous grid"
            cur = m.group(1); tabs[cur] = {"declared": int(m.group(4)), "rows": []}; continue
        if l.startswith("    {") and cur:
            try: tabs[cur]["rows"].append(ast.literal_eval(l.strip()))
            except Exception: return None, "unparsable %s row" % cur
            continue
        if l.startswith("SUMMARY:"): cur = None
        elif strict and l.strip() and l not in ("RESULT: COMPLETE","[exit 0]"):
            return None, "unexpected account evidence"
    for n in ("Orders", "Positions", "Executions", "Accounts"):
        if n not in tabs or len(tabs[n]["rows"]) != tabs[n]["declared"]: return None, "tab %s incomplete" % n
    sm = [l for l in lines if l.startswith("SUMMARY: ")]
    m = re.match(r"^SUMMARY: DEMO orders (\d+), non-terminal (\d+) \| DEMO positions (\d+) \| DEMO executions (\d+) \| cash (-?\d+\.\d\d)$",
                 sm[0]) if len(sm) == 1 else None
    if not m: return None, "no SUMMARY line"
    if strict:
        accounts = tabs["Accounts"]["rows"]
        if (nonempty[-3:] != [sm[0],"RESULT: COMPLETE","[exit 0]"] or nonempty.count("[exit 0]") != 1
                or len(accounts)!=1 or accounts[0].get("Connection")!="Simulation"
                or accounts[0].get("Display name")!="DEMO" or num(accounts[0].get("Cash value"))!=float(m[5])):
            return None, "ambiguous account or result"
    orders = tabs["Orders"]["rows"]; execs = tabs["Executions"]["rows"]
    nonterm = [o for o in orders if o.get("State") not in TERMINAL]
    pos = [p for p in tabs["Positions"]["rows"] if p.get("Quantity") != "0"]
    if (int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4))) != (len(orders), len(nonterm), len(pos), len(execs)):
        return None, "SUMMARY disagrees with the rows"
    return {"orders": orders, "nonterm": nonterm, "pos": pos, "execs": execs, "cash": float(m.group(5))}, ""


def utc(s):
    try: return datetime.fromisoformat(re.sub(r"(\.\d{6})\d*", r"\1", str(s).replace("Z", "+00:00"))).astimezone(timezone.utc)
    except Exception: return None


def parse_sr(path):
    """R139 S6: a usable state read has valid box times and two complete heartbeat samples (run, dispatch, audit, six flags)."""
    try: text = open(path, encoding="utf-8", errors="strict").read()
    except Exception as e: return None, "unreadable output: %s" % e
    kv = {}
    for l in text.split("\n"):
        l = l.rstrip("\r")
        if l.startswith("log: ") or "=" not in l: continue
        k, _, v = l.partition("=")
        if k in kv: return None, "duplicate state field"
        kv[k] = v
    if utc(kv.get("nowUtc")) is None or utc(kv.get("nowUtc2")) is None: return None, "no valid box times"
    for n in ("1", "2"):
        if "hb%s.missing" % n in kv: return None, "heartbeat sample %s missing" % n
        if not kv.get("hb%s.run" % n): return None, "heartbeat sample %s without run" % n
        if utc(kv.get("hb%s.dispatchUtc" % n)) is None or utc(kv.get("hb%s.lastCompletedAuditUtc" % n)) is None:
            return None, "heartbeat sample %s without valid times" % n
        if any(kv.get("hb%s.%s" % (n, f)) not in ("True", "False") for f in FLAGS):
            return None, "heartbeat sample %s without its six flags" % n
    return kv, ""


def tab_time(v):
    try: return datetime.strptime(v or "", "%m/%d/%Y %I:%M:%S %p")
    except ValueError: return None


def elapsed(env, seq):   # R139 S5: from the FIRST observation of a condition to the latest
    return (at(env, seq[-1]) - at(env, seq[0])).total_seconds() if len(seq) >= 2 else 0.0


def terms(o, key, entry, side, actions):
    stop = key=="stop"
    ep = num(entry["price"]) if entry else None
    return (ep is not None and o.get("ID") and o.get("Instrument") in CONTRACTS and o.get("Quantity")=="1"
            and o.get("Action") in actions and o.get("Type")==("Stop Market" if stop else "Limit")
            and o.get("OCO") and o["OCO"]==entry["id"]
            and num(o.get("Limit" if stop else "Stop"))==0
            and num(o.get("Stop" if stop else "Limit"))==ep+side*(-10 if stop else 20))

# ---------- the decision ----------
def main(argv):
    now_s = now_ct(argv)
    st_path, env_path, kind = argv[1], argv[2], argv[3]
    env = load_env(env_path)
    dkind = env["DRILL_KIND"]
    side = env["DRILL_SIDE"]
    side_int = int(side)
    ENTRY_RE = ENTRY_RE_BY_SIDE[side]
    FPX_RE = FPX_RE_BY_SIDE[side]
    ROLES = ROLES_BY_SIDE[side]
    exp_pos_side = "Long" if side_int == 1 else "Short"
    entry_actions = ROLES["entry"][0]
    exit_actions = ROLES["stop"][0]

    st = json.load(open(st_path)) if os.path.exists(st_path) else {
        "phase": "PRE", "enable": None, "notes": [], "hold": None, "run": None, "run_seen": None, "start_ok": False, "recon_ok": False,
        "recon_tries": 0, "recon_asked": False, "baseline_ok": False, "base_exec_ids": None, "entry": None, "exit": None,
        "entry_cash": None, "cash_series": [], "tf_fail": 0, "sr_fail": 0, "seq": {"posnoentry": [], "nostop": [], "late": [], "orphan": []},
        "stale": 0, "ack": False, "ack_tries": 0, "flat_done": False, "check_ok": False, "check_verdict": None, "check_rc": None,
        "post_tf_ok": False, "post_open_protected": False, "bracket_seen": None, "fault_ready": False,
        "fault_started": None, "fault_ended": None, "end": None, "last_exposure": False}
    now = at(env, now_s)
    out = []
    folder = Path(st_path).parent
    ready = folder / "ready_for_fault.txt"
    st.setdefault("kind", dkind)
    st.setdefault("evening", env["EVENING"])
    def withdraw():
        st["bracket_seen"] = None
        st["fault_ready"] = False
        ready.unlink(missing_ok=True)
    if kind == "authorize":
        want = f"run={st['run']}\nkind={dkind}\nevening={env['EVENING']}\n"
        return 0 if can_inject(st,env,now) and st["run"] == argv[4] and ready.read_text()==want else 3
    if st["phase"] == "IN_TRADE" and st.get("deadline") and now >= datetime.fromisoformat(st["deadline"]) and kind!="fault_begin":
        withdraw()

    def note(msg):
        out.append("NOTE " + msg); st["notes"].append(now_s + " " + msg)

    def decide(d):
        if st["check_ok"] and st["post_tf_ok"] and not st.get("qualified_outcome"):
            if d.startswith(("END D1_","END D2_","HOLD D1_OPEN_HANDOFF","HOLD D2_OPEN_HANDOFF")):
                st["qualified_outcome"] = dkind
        if (st["hold"] or st["end"] or st["phase"] != "IN_TRADE"
                or (st["fault_ready"] and not entry_cash_ready(st, env))):
            withdraw()
        json.dump(st, open(st_path + ".part", "w"), indent=1); os.replace(st_path + ".part", st_path)
        if st["fault_ready"]:
            pending = ready.with_suffix(".part")
            pending.write_text(f"run={st['run']}\nkind={dkind}\nevening={env['EVENING']}\n")
            pending.replace(ready)
        for l in out: print(l)
        print(d); return 0

    def hold(code, text):
        if (folder/"pause.request").exists() and (folder/"fault_started.txt").exists():
            (folder/"unresolved").touch()
            return end("FAULT_UNRESOLVED: " + code + " during supervised recovery")
        if st["hold"]:   # never a second request
            note("would HOLD %s (%s) but a HOLD was already requested" % (code, text)); return decide("CONTINUE")
        st["hold"] = {"code": code, "text": text, "asked": now_s, "state": "asked"}
        return decide("HOLD %s %s" % (code, text))

    def end(text):
        st["end"] = text; return decide("END " + text)

    def base_stage_args():
        return ["--start", env["START_BALANCE"], "--floor", env["PRE_FLOOR"],
                "--confirmed-profit", env["PRE_CONFIRMED_PROFIT"], "--model-profit", env["PRE_MODEL_PROFIT"],
                "--day-pnl", env["PRE_DAY_PNL"], "--verified-rt", env["VERIFIED_RT"], "--drill-side", side]

    def stage(name, path, *extra):
        cmd = [sys.executable, "-I", os.path.join(env["DH"], "drill_state_eval.py"), name, path, "--day", env["DAY"]] + base_stage_args() + list(extra)
        if name in ("d1_check","d2_check") or "--drill-fault" in extra:
            cmd.extend(["--evidence", str(folder)])
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        v = [l for l in p.stdout.split("\n") if l.startswith("VERDICT ")]
        open(path + "." + name + ".txt", "w").write(p.stdout + p.stderr)
        if p.returncode == 0:
            run = extra[extra.index("--run")+1] if "--run" in extra else r"[A-Za-z0-9_-]{4,64}"
            if len(v)!=1 or not re.fullmatch(r"VERDICT "+name+r": PASS \| run "+run, v[0]):
                return 1, "missing or mismatched verdict"
        return p.returncode, (v[-1] if v else "no VERDICT line")

    if st["end"]: return decide("END " + st["end"])

    # ---- results of actions and drill fault-window markers ----
    if kind == "enable":
        st["enable"] = argv[4]
        note("switch-on result: %s" % argv[4])
        if argv[4] == "failed" and not os.path.lexists(folder/"enable.attempt"):
            return end("ENABLE_NOT_DISPATCHED: switch-on blocked before attempt")
        if argv[4] != "ok" and not st["hold"]:
            return hold("START", "the drill row was not confirmed on (enable result %s)" % argv[4])
        return decide("CONTINUE")
    if kind == "hold":
        result, req = argv[4], (argv[5] if len(argv) > 5 else "")
        if not st["hold"]: sys.exit("hold result without a request")
        st["hold"]["state"] = result; st["hold"]["request_utc"] = req
        if result != "completed":
            if st["hold"]["code"].endswith("_OPEN_HANDOFF"):
                return end("HANDOFF_UNRESOLVED: request failed")
            note("HOLD request did not complete: authority unresolved; no retry by the watch (RECOVERY.md 2)")
        elif st["hold"]["code"] == "D2_OPEN_HANDOFF":
            # In D2 after NinjaTrader restart the strategy row is stopped; a stopped instance cannot acknowledge .manual (RECOVERY.md 3).
            return end("D2_OPEN_PROTECTED: manual switch installed (instance stopped), 1 micro open with intact bracket; session verifies exclusive control and watches read-only for bracket exit")
        return decide("CONTINUE")
    if kind == "recon":
        rc = argv[4]
        if st["hold"]: note("pre-drill reconciliation result %s after a HOLD request (ignored)" % rc); return decide("CONTINUE")
        if now >= at(env, env["START_BY"]):
            return hold("START", "qualification deadline reached")
        st["recon_tries"] += 1
        if rc == "0":
            st["recon_ok"] = True; note("pre-drill reconciliation RECONCILED")
        elif st["recon_tries"] < 2:
            note("pre-drill reconciliation failed (exit %s); one more attempt" % rc); st["recon_asked"] = False
        else:
            return hold("START", "pre-drill reconciliation failed twice (exit %s)" % rc)
        return decide("CONTINUE")
    if kind == "fault_begin":
        try:
            begin = stamp(folder, "fault_started.txt", "D1_disconnect" if dkind=="D1" else "D2_nt_exit", st["run"], env["EVENING"])
            if not can_inject(st,env,begin) or begin>now: raise ValueError()
        except (ValueError, OSError, KeyError, TypeError):
            return end("FAULT_INVALID: out of sequence begin")
        st["phase"] = "FAULT_ACTIVE"
        st["fault_started"] = begin.time().isoformat()
        st["tf_fail"] = st["sr_fail"] = st["stale"] = 0
        return decide("CONTINUE")
    if kind == "fault_end":
        if st["phase"] != "FAULT_ACTIVE" or not st["fault_started"]:
            return end("FAULT_INVALID: no accepted begin")
        try:
            begin, down, finish = fault_times(folder,env,st)
            if begin != at(env,st["fault_started"]) or finish>now: raise ValueError()
        except (ValueError, OSError, KeyError, TypeError):
            return end("FAULT_INVALID: timing or recovery evidence missing")
        st.update(phase="POST_FAULT", fault_ended=finish.time().isoformat(), down=down.isoformat(), fault_valid=True)
        return decide("CONTINUE")

    # ---- observations ----
    tf = sr = None; path = None
    if kind == "tf":
        st["post_tf_ok"] = False
        st["post_open_protected"] = False
        st["flat_done"] = False
        path, rc, started = argv[4], argv[5], argv[6]
        tf, why = parse_tf(path, strict=True) if rc == "0" else (None, "job pipeline exit %s" % rc)
        if tf is None:
            withdraw()
            if not st["hold"]: st.update(check_ok=False,check_rc=None)
            st["tf_fail"] += 1; st["flat_done"] = False; note("account view not usable (%s); %d in a row" % (why, st["tf_fail"]))
        else:
            tf["started"] = started
    elif kind == "sr":
        path, rc = argv[4], argv[5]
        if not st["hold"]: st.update(check_ok=False,check_rc=None,health_at=None)
        sr, why = parse_sr(path) if rc == "0" else (None, "box_ps.sh exit %s" % rc)
        if sr is None:
            withdraw()
            st.update(check_ok=False,check_rc=None,post_tf_ok=False,post_open_protected=False,flat_done=False)
            st["sr_fail"] += 1; note("state read not usable (%s); %d in a row" % (why, st["sr_fail"]))
        else:
            st["sr_fail"] = 0
            r2 = sr.get("hb2.run")
            if r2 and r2 != env["PREV_RUN"] and not st.get("run_seen"): st["run_seen"] = r2
    elif kind != "tick":
        sys.exit("unknown kind " + kind)

    # ---- after a HOLD request (any phase): acknowledgment and observation only ----
    if st["hold"]:
        h = st["hold"]
        # A request made on an sr cycle can be followed by another account
        # view before the acknowledgment. Never discard a protection change.
        if h["code"] == "D1_OPEN_HANDOFF" and kind == "tf":
            from bracket import check_view
            try:
                if tf is None:
                    raise ValueError()
                result = check_view(folder, env, st, path)
                st["post_tf_ok"] = True
                st["post_open_protected"] = result == "BRACKET INTACT"
                st["cash_series"].append([now_s, tf["cash"]])
                if result == "BRACKET CLOSED":
                    st["bracket_closed"] = True
                    st.setdefault("exit_seen", now_s)
            except (OSError, ValueError, KeyError, TypeError, AttributeError, OverflowError):
                return end("HANDOFF_UNRESOLVED: bracket evidence uncertain; STOP")
        d2_stopped_hold = dkind == "D2" and st.get("shutdown_verified",False)
        if not d2_stopped_hold and sr is not None and h.get("state") == "completed" and not st["ack"] and st["ack_tries"] < 3:
            run = st["run"] or st.get("run_seen")
            st["ack_tries"] += 1
            if run:
                extra = ["--marked"] if sr.get("hb2.recoveryRequired") == "True" else ["--drill", env["DRILL"]]
                if dkind == "D1" and st["fault_started"]:
                    extra += ["--drill-fault", "d1"]
                rc, verdict = stage("handoff_ack", path, "--run", run, "--request-utc", h.get("request_utc", ""), *extra)
                note("handoff_ack: %s (exit %d)" % (verdict[:140], rc))
                if rc == 0:
                    st["ack"] = True; note("HOLD acknowledged by run %s" % run)
            else:
                note("no run to acknowledge the HOLD")
            if not st["ack"] and st["ack_tries"] >= 3:
                note("HOLD not acknowledged after three state reads: authority unresolved (R139 note 7)")
        hstate = ("manual switch installed while stopped" if d2_stopped_hold and h.get("state") == "completed"
                  else ("acknowledged" if st["ack"] else "acknowledgment NOT established, authority unresolved") if h.get("state") == "completed"
                  else ("request FAILED, authority unresolved" if h.get("state") == "failed" else "request result unknown"))
        if h["code"] == "D1_OPEN_HANDOFF" and (st["ack"] or h.get("state") == "failed" or st["ack_tries"] >= 3):
            if not st["ack"]: return end("HANDOFF_UNRESOLVED: acknowledgment missing")
            return end("D1_OPEN_HELD: %s; session watches read-only for bracket exit and verifies flatness and no working orders before switch-off" % hstate)
        if tf is not None:
            if tf["pos"] or tf["nonterm"]:
                note("after the HOLD: positions %d, working orders %d" % (len(tf["pos"]), len(tf["nonterm"])))
            elif st["ack"] or d2_stopped_hold or h.get("state") == "failed" or st["ack_tries"] >= 3:
                return end("HELD %s: %s, flat (complete view)" % (h["code"], hstate))
        if now >= at(env, env["END_BY"]):
            exposure = "unknown" if tf is None else ("flat" if not tf["pos"] and not tf["nonterm"] else "OPEN or working orders")
            return end("HELD %s at the watch's end time: %s, exposure %s" % (h["code"], hstate, exposure))
        return decide("CONTINUE")

    # ---- PRE: switch-on, clean scheduled start, PRE reconciliation, account baseline; all by START_BY ----
    if st["phase"] == "PRE":
        if now >= at(env, env["START_BY"]):
            return hold("START", "qualification deadline reached")
        if st["enable"] != "ok":
            if kind != "tick": note("observation before the switch-on result: ignored")
            return decide("CONTINUE")
        if sr is not None and not st["start_ok"]:
            rc, verdict = stage("clean_restart", path, "--prev-run", env["PREV_RUN"], "--prev-route", env["PREV_ROUTE"], "--drill",
                                env["DRILL"], "--mvid", env["MVID"], "--build", env["BUILD"])
            m = re.search(r"\| run (\S+)$", verdict)
            if rc == 0 and m and m.group(1) != env["PREV_RUN"]:
                st["run"] = m.group(1); st["start_ok"] = True; note("clean scheduled start PASS, run %s" % st["run"])
            else:
                note("clean scheduled start not (yet) accepted: %s" % verdict[:160])
        if tf is not None:
            ok = (not tf["pos"] and not tf["nonterm"] and len(tf["execs"]) == int(env["BASE_EXEC"])
                  and abs(tf["cash"] - float(env["PRE_CASH"])) < 0.005)
            if not ok:
                return hold("PRE_STATE", "account not at pre-drill baseline (positions %d, working orders %d, executions %d, cash %.2f)"
                            % (len(tf["pos"]), len(tf["nonterm"]), len(tf["execs"]), tf["cash"]))
            st["tf_fail"] = 0
            if st["start_ok"] and st["recon_ok"]:
                st["base_order_ids"] = sorted(o["ID"] for o in tf["orders"])
                saved = folder / "pre_baseline.json"
                if not saved.exists(): return hold("PRE_STATE","missing second PRE")
                snap = json.loads(saved.read_text())
                if st["base_order_ids"] != snap["order_ids"] or sorted(e["ID"] for e in tf["execs"]) != snap["exec_ids"]:
                    return hold("PRE_STATE", "baseline IDs changed")
                st["base_exec_ids"] = snap["exec_ids"]
                from bracket import check_history
                try:
                    check_history(folder, tf, st)
                except (OSError, ValueError, KeyError, TypeError, OverflowError):
                    return hold("PRE_STATE", "baseline terms changed")
                st["baseline_ok"] = True
                note("pre-drill account baseline: flat, no working order, %d executions, cash %.2f" % (len(tf["execs"]), tf["cash"]))
        if st["start_ok"] and not st["recon_ok"] and not st["recon_asked"]:
            st["recon_asked"] = True; return decide("RUN RECONCILE_PRE")
        if st["start_ok"] and st["recon_ok"] and st["baseline_ok"]:
            st["phase"] = "ARMED"; note("armed for %s at %s" % (dkind, env["DRILL"]))
        return decide("CONTINUE")

    if st["tf_fail"] >= 3 or st["sr_fail"] >= 3:
        return hold("BLIND", "no usable %s for three observations in a row" % ("account view" if st["tf_fail"] >= 3 else "state read"))

    # ---- FAULT_ACTIVE: planned D1 disconnect or D2 NinjaTrader restart window ----
    if st["phase"] == "FAULT_ACTIVE":
        fmax = int(env["FAULT_MAX_SEC"])
        if st["fault_started"] and (now - at(env, st["fault_started"])).total_seconds() >= fmax:
            return hold("FAULT_TIMEOUT", "%s fault window exceeded %ds without completion" % (dkind, fmax))
        if dkind == "D1" and sr is not None:
            for n in ("1", "2"):
                r = sr.get("hb%s.run" % n)
                if r and r != st["run"]:
                    return hold("RUN", "a different run %s replaced %s during D1 cut" % (r, st["run"]))
            d1, d2 = utc(sr.get("hb1.dispatchUtc")), utc(sr.get("hb2.dispatchUtc"))
            c1, c2 = utc(sr.get("hb1.lastCompletedAuditUtc")), utc(sr.get("hb2.lastCompletedAuditUtc"))
            n2 = utc(sr.get("nowUtc2"))
            stale = ((n2 - d2).total_seconds() > 60 or (d1 == d2 and c1 == c2) or c2 <= c1 or sr.get("hb2.completed") != "True"
                     or (n2 - c2).total_seconds() > 60)
            st["stale"] = st["stale"] + 1 if stale else 0
            if st["stale"] >= 2:
                return hold("STALE", "heartbeat/audit stalled during D1 cut")
            if healthy(sr,st,env,True):
                start = folder/"cut_start.txt"
                if start.exists():
                    pair=[(utc(sr[k])-timedelta(hours=6)).replace(tzinfo=None) for k in ("nowUtc","nowUtc2")]
                    # A locally queued read may be evaluated after verification.
                    # fault_times also rechecks both acquisition times at fault_end.
                    if (stamp(folder,start.name,"D1_disconnected",st["run"],env["EVENING"]) <= pair[0]
                            and (not (folder/"cut_verified.txt").exists() or
                                 pair[1] <= stamp(folder,"cut_verified.txt","D1_duration",st["run"],env["EVENING"]))):
                        st["outage_pair"]=[v.isoformat() for v in pair]
            note("D1 outage sr: held=%s recoveryRequired=%s stateOk=%s" % (sr.get("hb2.held"), sr.get("hb2.recoveryRequired"), sr.get("hb2.stateOk")))
        if now >= at(env, env["END_BY"]):
            return hold("END_BY", "%s did not exit fault window by %s" % (dkind, env["END_BY"]))
        return decide("CONTINUE")

    # ---- ARMED / IN_TRADE / POST_FAULT ----
    if sr is not None:
        if not (dkind == "D2" and st["phase"] == "POST_FAULT"):
            for n in ("1", "2"):
                r = sr.get("hb%s.run" % n)
                if r and r != st["run"]:
                    return hold("RUN", "a different run %s replaced %s during %s" % (r, st["run"], dkind))
            d1, d2 = utc(sr.get("hb1.dispatchUtc")), utc(sr.get("hb2.dispatchUtc"))
            c1, c2 = utc(sr.get("hb1.lastCompletedAuditUtc")), utc(sr.get("hb2.lastCompletedAuditUtc"))
            n2 = utc(sr.get("nowUtc2"))
            stale = ((n2 - d2).total_seconds() > 60 or (d1 == d2 and c1 == c2) or c2 <= c1 or sr.get("hb2.completed") != "True"
                     or (n2 - c2).total_seconds() > 60)
            exposure_possible = st["phase"] in ("IN_TRADE", "POST_FAULT") or st.get("last_exposure")
            st["stale"] = st["stale"] + 1 if (stale and exposure_possible) else 0
            if st["stale"] >= 2:
                return hold("STALE", "the strategy's heartbeat or audit did not advance in two state reads while exposure exists")
        if st["phase"] == "IN_TRADE":
            if healthy(sr,st,env):
                # A retained deadline or protective callback belongs to its own run.
                history = [row[5:] for row in Path(path).read_text().splitlines() if row.startswith("log: ")]
                starts = [i for i,row in enumerate(history) if row[24:].startswith("startup ") and ", run="+st["run"]+"," in row]
                current = history[starts[0]:] if len(starts)==1 else []
                if st.get("legs") and history and (not current or not tab_brackets(current, st, side_int, history[:starts[0]])):
                    return hold("ORDER", "unresolved protective order identity")
                deadlines = [row.split()[-1] for row in current if row[24:].startswith("drill deadline CT ")]
                if deadlines:
                    actual = datetime.fromisoformat(deadlines[-1])
                    if actual.date()==now.date():
                        st["deadline"]=min(actual,datetime.fromisoformat(st["deadline"])).isoformat()
                        if now>=actual: withdraw()
                t = (utc(sr["nowUtc2"])-timedelta(hours=6)).replace(tzinfo=None)
                if 0 <= (now-t).total_seconds() <= 60: st["health_at"] = t.isoformat()
            if not st["health_at"]: withdraw()
        sig = sr.get("rec.pendingSignal")
        if st["entry"] and sig and sig != st["entry"]["name"]:
            return hold("EXECUTIONS", "the reservation %s differs from the entry signal" % sig[:12])
        if st["phase"] == "POST_FAULT":
            st["check_at"] = now_s
            if dkind == "D1" and (st["flat_done"] or now >= at(env, env["EXIT_LATEST"])):
                rc, verdict = stage("d1_check", path, "--run", st["run"])
                st["check_rc"] = rc; st["check_verdict"] = verdict[:140]
                if rc == 0:
                    st["check_ok"] = True; note("d1_check PASS: %s" % verdict[:120])
                else:
                    note("d1_check not (yet) PASS (exit %d): %s" % (rc, verdict[:140]))
            elif dkind == "D2" and not st["check_ok"]:
                rc, verdict = stage("d2_check", path, "--run", st["run"])
                st["check_rc"] = rc; st["check_verdict"] = verdict[:140]
                if rc == 0:
                    st["shutdown_verified"] = True; st["check_ok"] = True; note("d2_check PASS: %s" % verdict[:120])
                elif rc == 3:
                    note("d2_check STOPPED/UNRESOLVED (exit 3): %s" % verdict[:140])
                else:
                    note("d2_check FAIL (exit %d): %s" % (rc, verdict[:140]))

    if tf is not None:
        st["tf_started"] = tf["started"]
        seq = st["seq"]
        from bracket import check_history, check_trade
        try:
            current_orders, current_fills = check_history(folder, tf, st)
        except (OSError, ValueError, KeyError, TypeError, OverflowError):
            return hold("PRE_STATE", "archived history missing or changed")
        fresh_orders = list(current_orders.values())
        if any((o.get("Name") or "").startswith("FPX") for o in fresh_orders):
            return hold("FPX_AFTER_FAULT" if st["fault_started"] else "ORDER", "new FPX order")
        if any((o.get("Name") or "") not in ("Stop loss","Profit target") and not ENTRY_RE.fullmatch(o.get("Name") or "") for o in fresh_orders):
            return hold("ORDER","competing request")
        early_scan = now < at(env, env["WINDOW_OPEN"])
        for p in tf["pos"]:
            if p.get("Instrument") not in CONTRACTS or p.get("Side") != exp_pos_side or p.get("Quantity") != "1" or len(tf["pos"]) > 1:
                return hold("EXPOSURE", "unexpected position %s" % {k: p.get(k) for k in ("Instrument", "Side", "Quantity")})
        ids = set(current_fills)
        new = list(current_fills.values())
        for key, acts in (("entry", entry_actions), ("exit", exit_actions)):
            rec_ = st[key]
            if rec_ and rec_["id"] not in ids:
                if st.get("legs") or any(e.get("Action") in acts for e in new):
                    return hold("EXECUTIONS", "the recorded %s was replaced by another execution" % key)
                withdraw()
                st.update(check_ok=False,check_rc=None)
                st["tf_fail"] += 1; st["flat_done"] = False
                note("established %s execution %s missing from the view: not usable; %d in a row" % (key, rec_["id"], st["tf_fail"]))
                if st["tf_fail"] >= 3: return hold("BLIND", "established execution evidence missing in three views")
                return decide("CONTINUE")
        st["tf_fail"] = 0
        if len(new) > 2:
            return hold("EXECUTIONS", "%d executions after baseline (at most an entry and an exit expected)" % len(new))
        entries, exits = [], []
        for e in new:
            name = e.get("Name") or ""
            if e.get("Instrument") not in CONTRACTS or e.get("Quantity") != "1":
                return hold("EXECUTIONS", "unexpected execution %s" % {k: e.get(k) for k in ("Instrument", "Action", "Quantity", "Name")})
            if e.get("Action") in entry_actions and e.get("E/X") == "Entry" and ENTRY_RE.fullmatch(name):
                entries.append(e)
            elif e.get("Action") in exit_actions and e.get("E/X") == "Exit" and (name in ("Stop loss", "Profit target") or FPX_RE.fullmatch(name)):
                fm = FPX_RE.fullmatch(name)
                if fm:
                    if st["phase"] == "POST_FAULT":
                        return hold("FPX_AFTER_FAULT", "unexpected FPX execution after %s fault" % dkind)
                    if st["entry"] and fm.group(1) != st["entry"]["name"]:
                        return hold("EXECUTIONS", "an exit of another entry signal")
                exits.append(e)
            else:
                return hold("EXECUTIONS", "unexpected execution %s" % {k: e.get(k) for k in ("Action", "E/X", "Quantity", "Name")})
        if len(entries) > 1 or len(exits) > 1 or (exits and not entries):
            return hold("EXECUTIONS", "executions out of order: %d entries, %d exits" % (len(entries), len(exits)))
        if entries and exits:
            et, xt = tab_time(entries[0].get("Time")), tab_time(exits[0].get("Time"))
            if et is None or xt is None or xt < et:
                return hold("EXECUTIONS", "invalid execution chronology")
        first_entry_view = False
        if entries:
            e = entries[0]
            if st["entry"] and (e.get("ID"), e.get("Order ID"), e.get("Name")) != (st["entry"]["id"], st["entry"]["order_id"], st["entry"]["name"]):
                return hold("EXECUTIONS", "the recorded entry was replaced by another execution")
            if st["entry"] and (e["Time"] != st["entry"]["time"] or e["Commission"] != st["entry"]["commission"]
                                or num(e["Price"]) != num(st["entry"]["price"]) or e["Action"] != st["entry"]["action"]):
                return hold("EXECUTIONS", "entry terms changed")
            if not st["entry"]:
                et = tab_time(e.get("Time"))
                st["entry"] = {"id": e.get("ID"), "order_id": e.get("Order ID"), "name": e.get("Name"), "time": e.get("Time"),
                               "price": e.get("Price"), "commission": e.get("Commission"), "action": e["Action"], "seen": now_s}
                first_entry_view = True
                if et is None:
                    return hold("ENTRY_TIME", "unreadable entry time %r" % e.get("Time"))
                if et < at(env, env["WINDOW_OPEN"]) or et > at(env, env["ENTRY_LATEST"]):
                    return hold("ENTRY_TIME", "entry at %s, outside %s-%s" % (et.strftime("%H:%M:%S"), env["WINDOW_OPEN"], env["ENTRY_LATEST"]))
                st["deadline"] = (et + timedelta(minutes=int(env["HOLD_MIN"]))).isoformat()
                note("entry %s at %s, price %s" % (st["entry"]["id"], st["entry"]["time"], st["entry"]["price"]))
        if exits:
            x = exits[0]
            if st["exit"] and (x.get("ID"), x.get("Order ID"), x.get("Name")) != (st["exit"]["id"], st["exit"]["order_id"], st["exit"]["name"]):
                return hold("EXECUTIONS", "the recorded exit was replaced by another execution")
            if not st["exit"]:
                st["exit"] = {"id": x.get("ID"), "order_id": x.get("Order ID"), "name": x.get("Name"), "time": x.get("Time"),
                              "price": x.get("Price"), "commission": x.get("Commission"), "seen": now_s}
                st["exit_seen"] = now_s
                note("exit %s (%s) at %s, price %s" % (st["exit"]["id"], st["exit"]["name"], st["exit"]["time"], st["exit"]["price"]))
        st["cash_series"].append([now_s, tf["cash"]])
        debit = float(env.get("CASH_ONLY","-1"))
        if st["entry"] and not st["exit"] and st["entry_cash"] is None:
            if debit == -1 or abs(float(env["PRE_CASH"])-tf["cash"]-debit)<=.005:
                st["entry_cash"] = tf["cash"]
        legs = [o for o in fresh_orders if o["Name"] in ("Stop loss","Profit target")]
        if st["entry"]:
            if len({o["ID"] for o in fresh_orders}) != len(fresh_orders) or any(
                    o["Name"] not in ("Stop loss","Profit target") and
                    (o["ID"]!=st["entry"]["order_id"] or o["Name"]!=st["entry"]["name"]) for o in fresh_orders):
                return hold("ORDER","duplicate order or competing entry")
            if st.get("legs"):
                if st["exit"] and st.get("down") and tab_time(st["exit"]["time"]) < datetime.fromisoformat(st["down"]):
                    st["fault_valid"] = False
                    return end("PRE_FAULT_CLOSED: fill before verified outage")
                try:
                    check_trade(env, st, tf, current_orders, current_fills)
                except (ValueError, KeyError, TypeError, OverflowError):
                    code = "NO_STOP" if tf["pos"] and st["legs"]["stop"] not in current_orders else "ORDER"
                    return hold(code, "qualified entry or protective pair missing or changed")
        # The initial debit may still be posting. A later reversal invalidates
        # this sequence even if a subsequent sample happens to match again.
        if st["entry"] and debit != -1 and (not st["exit"] or st["phase"] == "POST_FAULT"):
            before, total = float(env["PRE_CASH"]), float(env["VERIFIED_RT"])
            final = None
            if st["exit"]:
                final = before + side_int*2*(num(st["exit"]["price"])-num(st["entry"]["price"])) - total
            if not sampled_cash(st["cash_series"], env["EVENING"], before, debit, total, final,
                                st["entry"]["seen"], st.get("exit_seen"), live=True):
                st["cash_invalid"] = True
                withdraw()
                if st["phase"] == "POST_FAULT":
                    return hold("PRE_STATE", "unexplained cash change")
        roles = {}
        for o in tf["nonterm"]:
            name = o.get("Name") or ""
            if ENTRY_RE.fullmatch(name): role = "entry"
            elif name == "Stop loss": role = "stop"
            elif name == "Profit target": role = "target"
            elif FPX_RE.fullmatch(name): role = "fpx"
            else: role = None
            acts_, typ = ROLES.get(role, ((), None))
            if role is None or o.get("Instrument") not in CONTRACTS or o.get("Quantity") != "1" or o.get("Action") not in acts_ or o.get("Type") != typ:
                return hold("ORDER", "unexpected working order %s" % {k: o.get(k) for k in ("Instrument", "Action", "Type", "Quantity", "Name", "State")})
            if role == "fpx":
                if st["phase"] == "POST_FAULT":
                    return hold("FPX_AFTER_FAULT", "unexpected working FPX order after %s fault" % dkind)
                if st["entry"] and FPX_RE.fullmatch(name).group(1) != st["entry"]["name"]:
                    return hold("ORDER", "a time exit of another entry signal")
            if role == "entry":
                if st["entry"] and not (first_entry_view and o.get("ID") == st["entry"]["order_id"]):
                    return hold("ORDER", "a working entry after the entry was observed")
                ot = tab_time(o.get("Time"))
                if early_scan or (ot is not None and ot < at(env, env["WINDOW_OPEN"])):
                    return hold("ENTRY_TIME", "a working entry order before %s" % env["WINDOW_OPEN"])
            if role == "target" and st["entry"] and num(st["entry"]["price"]) is not None and num(o.get("Limit")) is not None \
                    and abs(num(o.get("Limit")) - (num(st["entry"]["price"]) + 20.0 * side_int)) > 1e-6:
                return hold("ORDER", "profit target not at entry %+.2f" % (20.0 * side_int))
            roles.setdefault(role, []).append(o)
        if any(len(v) > 1 for v in roles.values()):
            return hold("ORDER", "more than one working order of one role %s" % sorted(k for k, v in roles.items() if len(v) > 1))
        if early_scan and (tf["pos"] or new or tf["nonterm"] or abs(tf["cash"] - float(env["PRE_CASH"])) >= 0.005):
            return hold("PRE_STATE", "before the window: positions %d, new executions %d, working orders %d, cash %.2f"
                        % (len(tf["pos"]), len(new), len(tf["nonterm"]), tf["cash"]))
        st["last_exposure"] = bool(tf["pos"] or tf["nonterm"])
        flat_done = not tf["pos"] and not tf["nonterm"] and len(entries) == 1 and len(exits) == 1
        if st["entry"] and st["phase"] == "ARMED": st["phase"] = "IN_TRADE"
        if flat_done:
            st["flat_done"] = True
            if st["phase"] == "IN_TRADE":
                return end("PRE_FAULT_CLOSED: bracket closed before %s fault injection (exit %s); no fault injected" % (dkind, st["exit"]["name"]))
        else:
            st["flat_done"] = False
        if tf["pos"] and not entries:
            seq["posnoentry"].append(now_s)
            if elapsed(env, seq["posnoentry"]) >= 20:
                return hold("EXPOSURE", "a position without a new entry execution in views %ss apart" % int(elapsed(env, seq["posnoentry"])))
        else:
            seq["posnoentry"] = []
        if now >= at(env, env["ENTRY_LATEST"]) and at(env, tf["started"]) >= at(env, env["ENTRY_LATEST"]):
            if "entry" in roles:
                return hold("ENTRY_STUCK", "an entry order still working at %s" % env["ENTRY_LATEST"])
            if not st["entry"] and not tf["pos"]:
                return hold("MISSED", "no entry by %s" % env["ENTRY_LATEST"])
        if tf["pos"]:
            def working(key):
                return any(o["State"]=="Working" and o["Filled"]=="0" and terms(o,key,st["entry"],side_int,exit_actions)
                           for o in roles.get(key,[]))
            has_stop, has_target = working("stop"), working("target")
            protected = has_stop and has_target and len(tf["nonterm"])==2 and len(legs)==2 and not st["exit"]
            if st["phase"] == "IN_TRADE" and now >= at(env,env["EXIT_LATEST"]):
                seq["late"].append(now_s)
                if elapsed(env,seq["late"])>=20: return hold("LATE_EXIT","position still open after exit deadline")
            seen = at(env, st["entry"]["seen"]) if st["entry"] else now
            if not has_stop and (st["phase"] == "POST_FAULT" or (now - seen).total_seconds() >= 30):
                seq["nostop"].append(now_s)
                if st["phase"] == "POST_FAULT" or elapsed(env, seq["nostop"]) >= 20:
                    return hold("NO_STOP", "open position without working stop loss at entry %+.2f" % (-10.0 * side_int))
            elif has_stop:
                seq["nostop"] = []
            if st["phase"] == "IN_TRADE":
                if not protected or now >= datetime.fromisoformat(st["deadline"]):
                    withdraw()
                    return decide("CONTINUE")
                if not st.get("legs"):
                    st["legs"] = {k:roles[k][0]["ID"] for k in ("stop","target")}
                    st["leg_actions"] = {k:roles[k][0]["Action"] for k in st["legs"]}
                    try:
                        st["entry"]["order_time"] = current_orders[st["entry"]["order_id"]]["Time"]
                        check_trade(env, st, tf, current_orders, current_fills)
                    except (ValueError, KeyError, TypeError, OverflowError):
                        return hold("ORDER", "strict entry and bracket verification failed")
                if st.get("cash_invalid"):
                    withdraw()
                    return decide("CONTINUE")
                st["qualified_at"] = now.isoformat()
                if not st.get("health_at") or not 0 <= (now-datetime.fromisoformat(st["health_at"])).total_seconds() <= 60:
                    withdraw()
                    return decide("CONTINUE")
                if not st["bracket_seen"]:
                    st["bracket_seen"] = now_s
                    note("working bracket confirmed (stop and target)")
                if (not st["fault_ready"] and entry_cash_ready(st, env)
                        and (now - at(env, st["bracket_seen"])).total_seconds() >= int(env["FAULT_AFTER_SEC"])):
                    st["fault_ready"] = True
                    note("READY_FOR_FAULT %s" % dkind)
            if st["phase"] == "POST_FAULT":
                st["post_tf_ok"] = True
                st["post_open_protected"] = protected
        else:
            withdraw()
            seq["nostop"] = []; seq["late"] = []
            if st["phase"] == "POST_FAULT" and flat_done:
                st["post_tf_ok"] = True
                st["post_open_protected"] = False
        if not tf["pos"] and any(o.get("Action") in exit_actions for o in tf["nonterm"]):
            seq["orphan"].append(now_s)
            if elapsed(env, seq["orphan"]) >= 20:
                return hold("ORPHAN", "working closing orders without a position for %ss" % int(elapsed(env, seq["orphan"])))
        else:
            seq["orphan"] = []

    # ---- POST_FAULT completion decisions ----
    if st["phase"] == "POST_FAULT":
        paired = (kind in ("sr","tf") and st.get("check_at") and st.get("tf_started")
                  and all(0 <= (now-at(env,st[k])).total_seconds() <= 90 for k in ("check_at","tf_started")))
        if paired and dkind == "D1" and st["check_ok"] and st["post_tf_ok"]:
            if st["flat_done"]:
                return end("D1_FLAT: %s" % (st["check_verdict"] or "d1_check PASS"))
            if now >= at(env, env["EXIT_LATEST"]) and at(env,st["tf_started"]) >= at(env,env["EXIT_LATEST"]) and st["post_open_protected"]:
                if env["AUTO_HANDOFF_OPEN"] == "yes":
                    return hold("D1_OPEN_HANDOFF", "D1 verified past %s with zero FPX and intact bracket; requesting manual HOLD for session handoff" % env["EXIT_LATEST"])
                return end("D1_OPEN_UNHELD: verified past %s with zero FPX and intact bracket; establish exclusive control and verify switch before read-only bracket watch" % env["EXIT_LATEST"])
        if paired and dkind == "D2" and st["post_tf_ok"] and st["check_rc"] is not None:
            if st["check_ok"]:
                if st["flat_done"]:
                    return end("D2_FLAT_BRACKET: %s" % (st["check_verdict"] or "d2_check PASS"))
                if st["post_open_protected"]:
                    if env["AUTO_HANDOFF_OPEN"] == "yes":
                        return hold("D2_OPEN_HANDOFF", "D2 verified after restart with intact bracket; installing manual switch while stopped")
                    return end("D2_OPEN_PROTECTED: 1 micro open with intact bracket after NinjaTrader restart; session verifies exclusive control and switch before read-only bracket watch")
            else:
                return end("D2_UNRESOLVED: shutdown or restart evidence failed")

    if now >= at(env, env["END_BY"]):
        return hold("END_BY", "%s did not reach an accepted end by %s" % (dkind, env["END_BY"]))
    return decide("CONTINUE")


if __name__ == "__main__":
    sys.exit(main(list(sys.argv)))
