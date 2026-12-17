#!/usr/bin/env python3
"""cal_eval.py: the decision step of the calibration watch (cal_watch.sh) for the first one-micro calibration of FastEval50K on the
simulated DEMO account. The session handles switch-off separately after END and a fresh flat check (B6, 16 Dec ~21:00).
v2 (16 Dec ~09:00): R139's required fixes S2-S7, E1 and notes 1, 2 and 7 applied (v1, as reviewed: cal_eval.py.v1_reviewed_r139).

The watch only observes. The one action it can ask for is the strategy's own documented manual HOLD (manual_on.ps1, RECOVERY.md
section 2), at most once per evening. It never switches a row off, never cancels, closes or submits an order, never answers a
dialog and never releases or removes anything. A HOLD blocks the strategy's later authored actions, including its timed exit; it
cannot recall an action already dispatched, so an unnecessary HOLD while long can leave the micro open on its stop and target.

Usage (each call updates the state file and prints its decision as the LAST line):
  cal_eval.py <state.json> <cal.env> enable <ok|failed>                     (the agent's switch-on result, R139 S1)
  cal_eval.py <state.json> <cal.env> sr <state_read output> <exit status of box_ps.sh>
  cal_eval.py <state.json> <cal.env> tf <tabs_full output> <exit status of the job pipeline> <job start HH:MM:SS>
  cal_eval.py <state.json> <cal.env> recon <exit status> <output file>       (reconcile.sh FLAT, asked for by RUN RECONCILE_FLAT)
  cal_eval.py <state.json> <cal.env> hold <completed|failed> <request UTC ISO>   (manual_on.ps1, asked for by HOLD)
  cal_eval.py <state.json> <cal.env> tick                                         (deadlines only, no observation)
The current time is the controller's clock in US Central time (the box clock is also Central); --now HH:MM:SS overrides it (tests).
Decisions: CONTINUE | RUN RECONCILE_FLAT | HOLD <CODE> <text> | END <OUTCOME> <text>.
"""
import ast, json, os, re, subprocess, sys
from datetime import datetime, timedelta, timezone

TERMINAL = {"Cancelled", "Filled", "Rejected"}
CONTRACTS = {"MNQ MAR27", "MNQ 03-27"}                       # R139 E1: both display forms
ENTRY_RE = re.compile(r"FPL1_[0-9a-f]{32}")                   # R139 S3: the first drill's signal (fullmatch)
FPX_RE = re.compile(r"FPX[12]_(FPL1_[0-9a-f]{32})")           # R139 S3: the authored exit, attempt 1 or 2
FLAGS = ("completed", "held", "manualHold", "stateOk", "validated", "recoveryRequired")
ROLES = {"entry": ("Buy", "Market"), "stop": ("Sell", "Stop Market"), "target": ("Sell", "Limit"), "fpx": ("Sell", "Market")}


def load_env(path):
    env = {}
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"): continue
        k, _, v = line.partition("=")
        env[k.strip()] = v.strip().strip("'\"")
    need = ("DAY", "EVENING", "PREV_RUN", "PREV_ROUTE", "MVID", "BUILD", "H", "CH", "START_CASH", "BASE_EXEC", "DRILL", "WINDOW_OPEN",
            "ENTRY_LATEST", "EXIT_LATEST", "START_BY", "END_BY")
    miss = [k for k in need if not env.get(k)]
    if miss: sys.exit("cal.env misses " + ", ".join(miss))
    return env


def at(env, hhmmss):   # a time of the calibration evening (naive, Central)
    return datetime.strptime(env["EVENING"] + " " + (hhmmss if hhmmss.count(":") == 2 else hhmmss + ":00"), "%Y-%m-%d %H:%M:%S")


def now_ct(argv):
    if "--now" in argv:
        i = argv.index("--now"); v = argv[i + 1]; del argv[i:i + 2]
        return v
    return datetime.now(timezone.utc).astimezone(timezone(timedelta(hours=-6))).strftime("%H:%M:%S")   # CST in December


def num(v):
    try: return float(str(v).replace(",", "").replace("$", ""))
    except Exception: return None


# ---------- observations ----------
def parse_tf(path, *, strict=False):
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
            if strict and (m[1] in tabs or int(m[2]) != int(m[3]) + int(m[4])):
                return None, "duplicate tab or inconsistent grid count"
            cur = m.group(1); tabs[cur] = {"declared": int(m.group(4)), "rows": []}; continue
        if l.startswith("    {") and cur:
            try: row = ast.literal_eval(l.strip())
            except Exception: return None, "unparsable %s row" % cur
            if strict and (not isinstance(row, dict) or not row or not all(isinstance(v, str) for v in row.values())):
                return None, "invalid %s row" % cur
            tabs[cur]["rows"].append(row)
            continue
        if strict and l.lstrip().startswith(("Orders:", "Positions:", "Executions:", "Accounts:", "{")):
            return None, "malformed tab or unexpected row"
        if l.startswith("SUMMARY:"): cur = None
    for n in ("Orders", "Positions", "Executions", "Accounts"):
        if n not in tabs or len(tabs[n]["rows"]) != tabs[n]["declared"]: return None, "tab %s incomplete" % n
    sm = [l for l in lines if l.startswith("SUMMARY: ")]
    m = re.match(r"^SUMMARY: DEMO orders (\d+), non-terminal (\d+) \| DEMO positions (\d+) \| DEMO executions (\d+) \| cash (-?\d+\.\d\d)$",
                 sm[0]) if len(sm) == 1 else None
    if not m: return None, "no SUMMARY line"
    orders = tabs["Orders"]["rows"]; execs = tabs["Executions"]["rows"]
    nonterm = [o for o in orders if o.get("State") not in TERMINAL]
    pos = [p for p in tabs["Positions"]["rows"] if p.get("Quantity") != "0"]
    if (int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4))) != (len(orders), len(nonterm), len(pos), len(execs)):
        return None, "SUMMARY disagrees with the rows"
    if strict:
        accounts = tabs["Accounts"]["rows"]
        if (len(accounts) != 1 or accounts[0].get("Display name") != "DEMO"
                or accounts[0].get("Connection") != "Simulation"
                or str(accounts[0].get("Cash value")).replace(",", "") != "$" + m[5]):
            return None, "Simulation account or cash disagrees with SUMMARY"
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
        k, _, v = l.partition("="); kv.setdefault(k, v)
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


# ---------- the decision ----------
def main(argv):
    now_s = now_ct(argv)
    st_path, env_path, kind = argv[1], argv[2], argv[3]
    env = load_env(env_path)
    st = json.load(open(st_path)) if os.path.exists(st_path) else {
        "phase": "PRE", "enable": None, "notes": [], "hold": None, "run": None, "run_seen": None, "start_ok": False, "recon_ok": False,
        "recon_tries": 0, "recon_asked": False, "baseline_ok": False, "base_exec_ids": None, "entry": None, "exit": None,
        "entry_cash": None, "cash_series": [], "tf_fail": 0, "sr_fail": 0, "seq": {"posnoentry": [], "nostop": [], "late": [], "orphan": []},
        "stale": 0, "ack": False, "ack_tries": 0, "flat_done": False, "caldone_fail": 0, "unheld": 0, "end": None, "last_exposure": False}
    now = at(env, now_s)
    out = []

    def note(msg):
        out.append("NOTE " + msg); st["notes"].append(now_s + " " + msg)

    def decide(d):
        json.dump(st, open(st_path + ".part", "w"), indent=1); os.replace(st_path + ".part", st_path)
        for l in out: print(l)
        print(d); return 0

    def hold(code, text):
        if st["hold"]:   # never a second request
            note("would HOLD %s (%s) but a HOLD was already requested" % (code, text)); return decide("CONTINUE")
        st["hold"] = {"code": code, "text": text, "asked": now_s, "state": "asked"}
        return decide("HOLD %s %s" % (code, text))

    def end(text):
        st["end"] = text; return decide("END " + text)

    def stage(name, path, *extra):
        cmd = [sys.executable, "-I", os.path.join(env["CH"], "state_eval.py"), name, path, "--day", env["DAY"]] + list(extra)
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        v = [l for l in p.stdout.split("\n") if l.startswith("VERDICT ")]
        open(path + "." + name + ".txt", "w").write(p.stdout + p.stderr)
        return p.returncode, (v[-1] if v else "no VERDICT line")

    if st["end"]: return decide("END " + st["end"])

    # ---- results of actions the watch or the agent took ----
    if kind == "enable":
        st["enable"] = argv[4]
        note("switch-on result: %s" % argv[4])
        if argv[4] != "ok" and not st["hold"]:
            return hold("START", "the calibration row was not confirmed on (enable result %s)" % argv[4])
        return decide("CONTINUE")
    if kind == "hold":
        result, req = argv[4], (argv[5] if len(argv) > 5 else "")
        if not st["hold"]: sys.exit("hold result without a request")
        st["hold"]["state"] = result; st["hold"]["request_utc"] = req
        if result != "completed":
            note("HOLD request did not complete: authority unresolved; no retry by the watch (RECOVERY.md 2)")
        return decide("CONTINUE")
    if kind == "recon":
        rc = argv[4]
        if st["hold"]: note("flat reconciliation result %s after a HOLD request (ignored)" % rc); return decide("CONTINUE")
        if now >= at(env, env["START_BY"]):   # R139 S2: the deadline before accepting the result
            return hold("START", "qualification deadline reached")
        st["recon_tries"] += 1
        if rc == "0":
            st["recon_ok"] = True; note("flat reconciliation RECONCILED")
        elif st["recon_tries"] < 2:
            note("flat reconciliation failed (exit %s); one more attempt" % rc); st["recon_asked"] = False
        else:
            return hold("START", "flat reconciliation failed twice (exit %s)" % rc)
        return decide("CONTINUE")

    # ---- observations ----
    tf = sr = None; path = None
    if kind == "tf":
        path, rc, started = argv[4], argv[5], argv[6]
        tf, why = parse_tf(path) if rc == "0" else (None, "job pipeline exit %s" % rc)
        if tf is None:
            st["tf_fail"] += 1; st["flat_done"] = False; note("account view not usable (%s); %d in a row" % (why, st["tf_fail"]))
        else:
            tf["started"] = started
    elif kind == "sr":
        path, rc = argv[4], argv[5]
        sr, why = parse_sr(path) if rc == "0" else (None, "box_ps.sh exit %s" % rc)
        if sr is None:
            st["sr_fail"] += 1; note("state read not usable (%s); %d in a row" % (why, st["sr_fail"]))
        else:
            st["sr_fail"] = 0
            r2 = sr.get("hb2.run")
            if r2 and r2 != env["PREV_RUN"] and not st.get("run_seen"): st["run_seen"] = r2   # R139 note 1
    elif kind != "tick":
        sys.exit("unknown kind " + kind)

    # ---- after a HOLD request (any phase, START and PRE_STATE included: R139 S2): acknowledgment and observation only ----
    if st["hold"]:
        h = st["hold"]
        if sr is not None and h.get("state") == "completed" and not st["ack"] and st["ack_tries"] < 3:
            run = st["run"] or st.get("run_seen")
            st["ack_tries"] += 1
            if run:
                extra = ["--marked"] if sr.get("hb2.recoveryRequired") == "True" else ["--drill", env["DRILL"]]   # R139 note 1
                rc, verdict = stage("handoff_ack", path, "--run", run, "--request-utc", h.get("request_utc", ""), *extra)
                note("handoff_ack: %s (exit %d)" % (verdict[:140], rc))
                if rc == 0:
                    st["ack"] = True; note("HOLD acknowledged by run %s" % run)
            else:
                note("no run to acknowledge the HOLD")
            if not st["ack"] and st["ack_tries"] >= 3:
                note("HOLD not acknowledged after three state reads: authority unresolved (R139 note 7)")
        hstate = ("acknowledged" if st["ack"] else "acknowledgment NOT established, authority unresolved") if h.get("state") == "completed" \
            else ("request FAILED, authority unresolved" if h.get("state") == "failed" else "request result unknown")
        if tf is not None:
            if tf["pos"] or tf["nonterm"]:
                note("after the HOLD: positions %d, working orders %d" % (len(tf["pos"]), len(tf["nonterm"])))
            elif st["ack"] or h.get("state") == "failed" or st["ack_tries"] >= 3:
                return end("HELD %s: %s, flat (complete view)" % (h["code"], hstate))
        if now >= at(env, env["END_BY"]):
            exposure = "unknown" if tf is None else ("flat" if not tf["pos"] and not tf["nonterm"] else "OPEN or working orders")
            return end("HELD %s at the watch's end time: %s, exposure %s" % (h["code"], hstate, exposure))
        return decide("CONTINUE")

    # ---- PRE: switch-on, clean scheduled start, flat reconciliation, account baseline; all by START_BY (R139 S2) ----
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
        if tf is not None:   # R139 S2: every PRE view against the baseline
            ok = (not tf["pos"] and not tf["nonterm"] and len(tf["execs"]) == int(env["BASE_EXEC"])
                  and abs(tf["cash"] - float(env["START_CASH"])) < 0.005)
            if not ok:
                return hold("PRE_STATE", "account not at its baseline before the drill (positions %d, working orders %d, executions %d, cash %.2f)"
                            % (len(tf["pos"]), len(tf["nonterm"]), len(tf["execs"]), tf["cash"]))
            st["tf_fail"] = 0
            if st["start_ok"] and st["recon_ok"]:
                st["baseline_ok"] = True; st["base_exec_ids"] = sorted(e.get("ID") for e in tf["execs"])
                note("account baseline: flat, no working order, %d executions, cash %.2f" % (len(tf["execs"]), tf["cash"]))
        if st["start_ok"] and not st["recon_ok"] and not st["recon_asked"]:
            st["recon_asked"] = True; return decide("RUN RECONCILE_FLAT")
        if st["start_ok"] and st["recon_ok"] and st["baseline_ok"]:
            st["phase"] = "ARMED"; note("armed for the %s drill" % env["DRILL"])
        return decide("CONTINUE")

    # ---- ARMED / IN_TRADE / EXITED ----
    if now >= at(env, env["END_BY"]):   # R139 S7: no accepted normal end and no HOLD by END_BY
        return hold("END_BY", "the calibration did not reach an accepted end by %s" % env["END_BY"])
    if st["tf_fail"] >= 3 or st["sr_fail"] >= 3:
        return hold("BLIND", "no usable %s for three observations in a row" % ("account view" if st["tf_fail"] >= 3 else "state read"))

    if sr is not None:
        for n in ("1", "2"):   # R139 S6: both samples against the accepted run
            r = sr.get("hb%s.run" % n)
            if r and r != st["run"]:
                return hold("RUN", "a different run %s replaced %s during the calibration" % (r, st["run"]))
        d1, d2 = utc(sr.get("hb1.dispatchUtc")), utc(sr.get("hb2.dispatchUtc"))
        c1, c2 = utc(sr.get("hb1.lastCompletedAuditUtc")), utc(sr.get("hb2.lastCompletedAuditUtc"))
        n2 = utc(sr.get("nowUtc2"))
        stale = ((n2 - d2).total_seconds() > 60 or (d1 == d2 and c1 == c2) or c2 <= c1 or sr.get("hb2.completed") != "True"
                 or (n2 - c2).total_seconds() > 60)
        exposure_possible = st["phase"] == "IN_TRADE" or st.get("last_exposure")
        st["stale"] = st["stale"] + 1 if (stale and exposure_possible) else 0
        if st["stale"] >= 2:
            return hold("STALE", "the strategy's heartbeat or audit did not advance in two state reads while a position or working order exists")
        sig = sr.get("rec.pendingSignal")
        if st["entry"] and sig and sig != st["entry"]["name"]:
            return hold("EXECUTIONS", "the reservation %s differs from the entry signal" % sig[:12])
        if st["phase"] == "EXITED" and st["flat_done"]:   # R139 S7: cal_done only with current flat evidence
            rc, verdict = stage("cal_done", path, "--run", st["run"])
            if rc == 0:
                return end("NORMAL: %s" % verdict[:120])
            st["caldone_fail"] += 1; note("cal_done not accepted (%d): %s" % (st["caldone_fail"], verdict[:160]))
            if sr.get("hb2.held") != "True":
                st["unheld"] += 1
                if st["unheld"] >= 2:
                    return hold("END_UNHELD", "flat after the calibration but the strategy is not held (two state reads)")
            else:
                st["unheld"] = 0

    if tf is not None:
        seq = st["seq"]
        early_scan = now < at(env, env["WINDOW_OPEN"])          # R139 E1: the whole scan finished before the window
        # positions: never more than one long micro of the one contract
        for p in tf["pos"]:
            if p.get("Instrument") not in CONTRACTS or p.get("Side") != "Long" or p.get("Quantity") != "1" or len(tf["pos"]) > 1:
                return hold("EXPOSURE", "unexpected position %s" % {k: p.get(k) for k in ("Instrument", "Side", "Quantity")})
        # executions after the baseline (R139 S3/S4)
        base = set(st["base_exec_ids"] or [])
        ids = {e.get("ID") for e in tf["execs"]}
        new = [e for e in tf["execs"] if e.get("ID") not in base]
        for key, action in (("entry", "Buy"), ("exit", "Sell")):
            rec_ = st[key]
            if rec_ and rec_["id"] not in ids:
                if any(e.get("Action") == action for e in new):   # replaced by another execution (R139 §2 table)
                    return hold("EXECUTIONS", "the recorded %s was replaced by another execution" % key)
                st["tf_fail"] += 1; st["flat_done"] = False     # disappeared: an unusable view (R139 S4)
                note("established %s execution %s missing from the view: not usable; %d in a row" % (key, rec_["id"], st["tf_fail"]))
                if st["tf_fail"] >= 3: return hold("BLIND", "established execution evidence missing in three views")
                return decide("CONTINUE")
        st["tf_fail"] = 0
        if len(new) > 2:
            return hold("EXECUTIONS", "%d executions after the baseline (at most an entry and an exit expected)" % len(new))
        entries, exits = [], []
        for e in new:
            name = e.get("Name") or ""
            if e.get("Instrument") not in CONTRACTS or e.get("Quantity") != "1":
                return hold("EXECUTIONS", "unexpected execution %s" % {k: e.get(k) for k in ("Instrument", "Action", "Quantity", "Name")})
            if e.get("Action") == "Buy" and e.get("E/X") == "Entry" and ENTRY_RE.fullmatch(name):
                entries.append(e)
            elif e.get("Action") == "Sell" and e.get("E/X") == "Exit" and (name in ("Stop loss", "Profit target") or FPX_RE.fullmatch(name)):
                fm = FPX_RE.fullmatch(name)
                if fm and st["entry"] and fm.group(1) != st["entry"]["name"]:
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
            if not st["entry"]:
                et = tab_time(e.get("Time"))
                st["entry"] = {"id": e.get("ID"), "order_id": e.get("Order ID"), "name": e.get("Name"), "time": e.get("Time"),
                               "price": e.get("Price"), "commission": e.get("Commission"), "seen": now_s}
                first_entry_view = True
                if et is None:
                    return hold("ENTRY_TIME", "unreadable entry time %r" % e.get("Time"))
                if et < at(env, env["WINDOW_OPEN"]) or et > at(env, env["ENTRY_LATEST"]):
                    return hold("ENTRY_TIME", "entry at %s, outside %s-%s" % (et.strftime("%H:%M:%S"), env["WINDOW_OPEN"], env["ENTRY_LATEST"]))
                note("entry %s at %s, price %s" % (st["entry"]["id"], st["entry"]["time"], st["entry"]["price"]))
        if exits:
            x = exits[0]
            if st["exit"] and (x.get("ID"), x.get("Order ID"), x.get("Name")) != (st["exit"]["id"], st["exit"]["order_id"], st["exit"]["name"]):
                return hold("EXECUTIONS", "the recorded exit was replaced by another execution")
            if not st["exit"]:
                st["exit"] = {"id": x.get("ID"), "order_id": x.get("Order ID"), "name": x.get("Name"), "time": x.get("Time"),
                              "price": x.get("Price"), "commission": x.get("Commission"), "seen": now_s}
                note("exit %s (%s) at %s, price %s" % (st["exit"]["id"], st["exit"]["name"], st["exit"]["time"], st["exit"]["price"]))
        # cash: R139 note 2: ENTRY CASH = the first cash after the entry fill and before the exit; every cash value is kept
        st["cash_series"].append([now_s, tf["cash"]])
        if st["entry"] and not st["exit"] and st["entry_cash"] is None:
            st["entry_cash"] = tf["cash"]
        # working orders (R139 S3): each one of the four roles, one order per role at most, all on the contract, one micro
        roles = {}
        for o in tf["nonterm"]:
            name = o.get("Name") or ""
            if ENTRY_RE.fullmatch(name): role = "entry"
            elif name == "Stop loss": role = "stop"
            elif name == "Profit target": role = "target"
            elif FPX_RE.fullmatch(name): role = "fpx"
            else: role = None
            act_, typ = ROLES.get(role, (None, None))
            if role is None or o.get("Instrument") not in CONTRACTS or o.get("Quantity") != "1" or o.get("Action") != act_ or o.get("Type") != typ:
                return hold("ORDER", "unexpected working order %s" % {k: o.get(k) for k in ("Instrument", "Action", "Type", "Quantity", "Name", "State")})
            if role == "fpx" and st["entry"] and FPX_RE.fullmatch(name).group(1) != st["entry"]["name"]:
                return hold("ORDER", "a time exit of another entry signal")
            if role == "entry":
                if st["entry"] and not (first_entry_view and o.get("ID") == st["entry"]["order_id"]):
                    return hold("ORDER", "a working buy after the entry was observed")
                ot = tab_time(o.get("Time"))
                if early_scan or (ot is not None and ot < at(env, env["WINDOW_OPEN"])):
                    return hold("ENTRY_TIME", "a working entry order before %s" % env["WINDOW_OPEN"])
            if role == "target" and st["entry"] and num(st["entry"]["price"]) is not None and num(o.get("Limit")) is not None \
                    and abs(num(o.get("Limit")) - (num(st["entry"]["price"]) + 20.0)) > 1e-6:
                return hold("ORDER", "profit target not at entry + 20.00")
            roles.setdefault(role, []).append(o)
        if any(len(v) > 1 for v in roles.values()):
            return hold("ORDER", "more than one working order of one role %s" % sorted(k for k, v in roles.items() if len(v) > 1))
        if early_scan and (tf["pos"] or new or tf["nonterm"] or abs(tf["cash"] - float(env["START_CASH"])) >= 0.005):
            return hold("PRE_STATE", "before the window: positions %d, new executions %d, working orders %d, cash %.2f"
                        % (len(tf["pos"]), len(new), len(tf["nonterm"]), tf["cash"]))
        st["last_exposure"] = bool(tf["pos"] or tf["nonterm"])
        # phase changes (R139 S4/S7)
        flat_done = not tf["pos"] and not tf["nonterm"] and len(entries) == 1 and len(exits) == 1
        if st["entry"] and st["phase"] == "ARMED": st["phase"] = "IN_TRADE"
        if flat_done:
            if st["phase"] != "EXITED": note("flat after one entry and one exit; cash %.2f (entry cash %s)" % (tf["cash"], st["entry_cash"]))
            st["phase"] = "EXITED"; st["flat_done"] = True
        elif st["phase"] == "EXITED":
            st["phase"] = "IN_TRADE"; st["flat_done"] = False; note("no longer flat after the exit: back to the trade checks")
        # position without its entry execution (two views at least 20 s apart, from the first)
        if tf["pos"] and not entries:
            seq["posnoentry"].append(now_s)
            if elapsed(env, seq["posnoentry"]) >= 20:
                return hold("EXPOSURE", "a position without a new entry execution in views %ss apart" % int(elapsed(env, seq["posnoentry"])))
        else:
            seq["posnoentry"] = []
        # entry deadline, independently of the phase (R139 S4)
        if now >= at(env, env["ENTRY_LATEST"]) and at(env, tf["started"]) >= at(env, env["ENTRY_LATEST"]):
            if "entry" in roles:
                return hold("ENTRY_STUCK", "an entry order still working at %s" % env["ENTRY_LATEST"])
            if not st["entry"] and not tf["pos"]:
                return hold("MISSED", "no entry by %s" % env["ENTRY_LATEST"])
        # protection while the position is open (R139 S3/S5)
        if tf["pos"]:
            ep = num(st["entry"]["price"]) if st["entry"] else None
            def covering(o):
                return (o.get("Name") == "Stop loss" and o.get("Action") == "Sell" and o.get("Type") == "Stop Market"
                        and o.get("State") in ("Accepted", "Working") and o.get("Quantity") == "1" and o.get("Filled") == "0"
                        and ep is not None and num(o.get("Stop")) is not None and abs(num(o.get("Stop")) - (ep - 10.0)) <= 1e-6
                        and (not o.get("OCO") or not st["entry"] or o.get("OCO") == st["entry"]["id"]))
            has_stop = any(covering(o) for o in tf["nonterm"])
            seen = at(env, st["entry"]["seen"]) if st["entry"] else now
            if not has_stop and (now - seen).total_seconds() >= 30:
                seq["nostop"].append(now_s)
                if elapsed(env, seq["nostop"]) >= 20:
                    return hold("NO_STOP", "an open position without a working stop loss at entry - 10.00 for %ss" % int(elapsed(env, seq["nostop"])))
            elif has_stop:
                seq["nostop"] = []
            if now >= at(env, env["EXIT_LATEST"]):
                seq["late"].append(now_s)
                if elapsed(env, seq["late"]) >= 20:
                    return hold("LATE_EXIT", "the position is still open after %s" % env["EXIT_LATEST"])
        else:
            seq["nostop"] = []; seq["late"] = []
        # working sell orders without a position (an orphan could open a short)
        if not tf["pos"] and any(o.get("Action") == "Sell" for o in tf["nonterm"]):
            seq["orphan"].append(now_s)
            if elapsed(env, seq["orphan"]) >= 20:
                return hold("ORPHAN", "working sell orders without a position for %ss" % int(elapsed(env, seq["orphan"])))
        else:
            seq["orphan"] = []

    return decide("CONTINUE")


if __name__ == "__main__":
    sys.exit(main(list(sys.argv)))
