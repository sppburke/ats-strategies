#!/usr/bin/env python3
"""Offline cases for cal_eval.py v2 (no box, no NinjaTrader): synthetic complete account views (tabs_full.py format, real v40
order names, roles, OCO and bracket prices), synthetic state reads (state_read.ps1 format with complete heartbeat samples) and a
stub state_eval.py whose verdicts come from marker lines in the synthetic state reads. Includes R139's adverse observations,
late PRE qualification, the PRE HOLD acknowledgment and the overnight timeout predicate of the calibration tool copies.
Run: python3 test_cal_eval.py   -> one line per case and "cases N, as intended N"."""
import json, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
C = os.path.dirname(HERE)
EVAL = os.path.join(C, "cal_eval.py")
STUB = open(os.path.join(HERE, "stub_state_eval.py")).read()
SIG = "FPL1_" + "a" * 32
BASE_EXEC = [{"Instrument": "MNQ MAR27", "Action": "Buy" if i < 3 else "Sell", "Quantity": "3", "Price": "26435.00", "Time": "12/15/2026 12:52:00 AM",
              "ID": "747786120007_%d" % i, "E/X": "Entry" if i < 3 else "Exit", "Position": "", "Order ID": "747786120007", "Name": "FPL1",
              "Commission": "$0.00"} for i in range(5)]
ENTRY_X = {"Instrument": "MNQ MAR27", "Action": "Buy", "Quantity": "1", "Price": "21000.00", "Time": "12/17/2026 6:30:01 PM", "ID": "900_1",
           "E/X": "Entry", "Position": "1 L", "Order ID": "900", "Name": SIG, "Commission": "$0.52"}
EXIT_X = {"Instrument": "MNQ MAR27", "Action": "Sell", "Quantity": "1", "Price": "21005.00", "Time": "12/17/2026 6:40:02 PM", "ID": "905_1",
          "E/X": "Exit", "Position": "-", "Order ID": "905", "Name": "FPX1_" + SIG, "Commission": "$0.52"}
ORDER = {"Instrument": "MNQ MAR27", "Action": "Sell", "Type": "Stop Market", "Quantity": "1", "Limit": "0", "Stop": "0", "State": "Working",
         "Filled": "0", "Avg. price": "0", "Name": "", "Strategy": "FastEval50K", "OCO": "", "ID": "x", "Time": "12/17/2026 6:30:01 PM"}
STOP = dict(ORDER, Name="Stop loss", Stop="20990.00", OCO="900_1", ID="901")
TARGET = dict(ORDER, Name="Profit target", Type="Limit", Limit="21020.00", OCO="900_1", ID="902")
FPXO = dict(ORDER, Name="FPX1_" + SIG, Type="Market", ID="905")
ENTRYO = dict(ORDER, Name=SIG, Action="Buy", Type="Market", ID="900", Time="12/17/2026 6:30:00 PM")


def tf(pos=(), orders=(), new_execs=(), cash=50565.08, ok=True, drop_exec=None):
    o_rows = [dict(ORDER, Name="hist", Type="Market", State="Filled", Filled="1", ID="ho%d" % i, Time="12/15/2026 8:30:00 AM") for i in range(9)]
    o_rows += [dict(o) for o in orders]
    p_rows = [dict({"Instrument": "MNQ MAR27", "Side": "Long", "Quantity": "1", "Avg. price": "21000.00", "PnL": "0", "Connection": "Simulation"}, **p) for p in pos]
    e_rows = list(BASE_EXEC) + [dict(e) for e in new_execs]
    if drop_exec: e_rows = [e for e in e_rows if e["ID"] != drop_exec]
    term = {"Cancelled", "Filled", "Rejected"}
    lines = []
    for n, rows in (("Orders", o_rows), ("Positions", p_rows), ("Executions", e_rows), ("Accounts", [{"Connection": "Simulation", "Display name": "DEMO", "Cash value": "$%.2f" % cash}])):
        lines.append("%s: grid rows %d, other accounts 0, DEMO rows %d" % (n, len(rows), len(rows)))
        lines += ["    " + repr(r) for r in rows]
    nonterm = [r for r in o_rows if r["State"] not in term]
    lines.append("SUMMARY: DEMO orders %d, non-terminal %d | DEMO positions %d | DEMO executions %d | cash %.2f" % (len(o_rows), len(nonterm), len(p_rows), len(e_rows), cash))
    lines.append("RESULT: COMPLETE" if ok else "RESULT: UNRESOLVED: test")
    lines += ["", "[exit 0]" if ok else "[exit 2]"]
    return "\n".join(lines) + "\n"


def sr(bnow="2026-12-18T00:30:10Z", bnow2="2026-12-18T00:30:17Z", d1="2026-12-18T00:30:08Z", d2="2026-12-18T00:30:15Z", c1=None, c2=None,
       run="R3abc", run1=None, held="False", manual="False", rec="False", completed="True", missing=False, sig=None, verdicts=None):
    c1 = c1 or d1; c2 = c2 or d2
    l = ["nowUtc=" + bnow, "records=1"]
    if missing:
        l += ["hb1.missing=True", "hb2.missing=True"]
    else:
        for n, rn, d, c in (("1", run1 or run, d1, c1), ("2", run, d2, c2)):
            l += ["hb%s.run=%s" % (n, rn), "hb%s.dispatchUtc=%s" % (n, d), "hb%s.lastCompletedAuditUtc=%s" % (n, c), "hb%s.completed=%s" % (n, completed),
                  "hb%s.held=%s" % (n, held), "hb%s.manualHold=%s" % (n, manual), "hb%s.stateOk=True" % n, "hb%s.validated=True" % n,
                  "hb%s.recoveryRequired=%s" % (n, rec)]
    if sig: l.append("rec.pendingSignal=" + sig)
    l += ["nowUtc2=" + bnow2, "log.count=10"]
    for k, v in (verdicts or {}).items(): l.append("test.verdict.%s=%s" % (k, v))
    return "\n".join(l) + "\n"


class Case:
    def __init__(self, name):
        self.name = name; self.d = tempfile.mkdtemp(prefix="cal_"); self.n = 0
        h = os.path.join(self.d, "H"); os.mkdir(h); open(os.path.join(h, "state_eval.py"), "w").write(STUB)
        self.env = os.path.join(self.d, "cal.env")
        open(self.env, "w").write("\n".join([
            "EVENING=2026-12-17", "DAY=2026-12-18", "PREV_RUN=R2xyz", "PREV_ROUTE=r2", "MVID=00000000-0000-0000-0000-000000000000",
            "BUILD=v40", "H=" + h, "CH=" + h, "START_CASH=50565.08", "BASE_EXEC=5", "DRILL=18:30", "WINDOW_OPEN=18:29:30", "ENTRY_LATEST=18:33:00",
            "EXIT_LATEST=18:45:00", "START_BY=18:24:30", "END_BY=18:55:00", "PACE_UNTIL=18:27"]) + "\n")
        self.st = os.path.join(self.d, "state.json")

    def call(self, now, *args):
        p = subprocess.run([sys.executable, EVAL, self.st, self.env] + list(args) + ["--now", now], capture_output=True, text=True)
        return (p.stdout + p.stderr).strip().split("\n")[-1]

    def sr(self, now, rc="0", **kw):
        self.n += 1; f = os.path.join(self.d, "sr%d.txt" % self.n); open(f, "w").write(sr(**kw)); return self.call(now, "sr", f, rc)

    def tf(self, now, rc="0", started=None, **kw):
        self.n += 1; f = os.path.join(self.d, "tf%d.txt" % self.n); open(f, "w").write(tf(**kw)); return self.call(now, "tf", f, rc, started or now)

    def state(self): return json.load(open(self.st))

    def arm(self):
        assert self.call("18:11:00", "enable", "ok") == "CONTINUE"
        d = self.sr("18:12:00"); assert d == "RUN RECONCILE_FLAT", d
        assert self.call("18:13:00", "recon", "0", "x") == "CONTINUE"
        d = self.tf("18:13:30"); assert d == "CONTINUE", d
        assert self.state()["phase"] == "ARMED", self.state()["phase"]

    def done(self): shutil.rmtree(self.d, ignore_errors=True)


def in_trade(c, now="18:30:20"):
    d = c.tf(now, pos=[{}], orders=[STOP, TARGET], new_execs=[ENTRY_X]); assert d == "CONTINUE", d


def c_normal(c):
    c.arm()
    assert c.tf("18:29:40") == "CONTINUE"
    in_trade(c)
    assert c.sr("18:30:40", rec="True", sig=SIG) == "CONTINUE"
    assert c.tf("18:35:00", pos=[{}], orders=[STOP, TARGET], new_execs=[ENTRY_X], cash=50564.56) == "CONTINUE"
    assert c.tf("18:40:10", pos=[{}], orders=[STOP, TARGET, FPXO], new_execs=[ENTRY_X], cash=50564.56) == "CONTINUE"
    assert c.tf("18:40:30", new_execs=[ENTRY_X, EXIT_X], cash=50568.04) == "CONTINUE"
    d = c.sr("18:40:50", held="True", rec="True", sig=SIG)
    s = c.state()
    return d.startswith("END NORMAL") and s["entry_cash"] == 50565.08, "%s | entry cash %s" % (d, s["entry_cash"])


def c_entry_cash_post_entry(c):
    c.arm()
    c.tf("18:29:40")
    c.tf("18:30:20", pos=[{}], orders=[STOP, TARGET], new_execs=[ENTRY_X], cash=50564.56)
    return c.state()["entry_cash"] == 50564.56, c.state()["entry_cash"]


def c_missed(c):
    c.arm()
    d = c.tf("18:33:10")
    if not d.startswith("HOLD MISSED"): return False, d
    c.call("18:33:20", "hold", "completed", "2026-12-18T00:33:20Z")
    d = c.sr("18:33:40", held="True", manual="True")
    if d != "CONTINUE": return False, d
    d = c.tf("18:34:00")
    return d.startswith("END HELD MISSED: acknowledged"), d


def hold_case(code, steps):
    def f(c):
        c.arm(); d = ""
        for kind, now, kw in steps:
            d = c.tf(now, **kw) if kind == "tf" else c.sr(now, **kw)
            if d.startswith("HOLD") or d.startswith("END"): break
        return d.startswith("HOLD " + code), d
    return f


def no_hold_case(steps):
    def f(c):
        c.arm(); ds = []
        for kind, now, kw in steps:
            ds.append(c.tf(now, **kw) if kind == "tf" else c.sr(now, **kw))
        return all(d == "CONTINUE" for d in ds), " / ".join(ds)
    return f


def c_start_late(c):   # R139 S2: a clean start accepted after START_BY must not arm
    c.call("18:11:00", "enable", "ok")
    a = c.sr("18:12:00", verdicts={"clean_restart": "FAIL"})
    d = c.sr("18:24:40")
    return a == "CONTINUE" and d.startswith("HOLD START"), a + " / " + d


def c_pre_hold_ack(c):   # R139 S2: a PRE HOLD reaches the acknowledgment branch and ends
    c.call("18:11:00", "enable", "ok")
    c.sr("18:12:00", verdicts={"clean_restart": "FAIL"})
    d = c.tf("18:24:40")
    if not d.startswith("HOLD START"): return False, d
    c.call("18:24:50", "hold", "completed", "2026-12-18T00:24:50Z")
    a = c.sr("18:25:10", held="True", manual="True")
    d = c.tf("18:25:40")
    return a == "CONTINUE" and d.startswith("END HELD START: acknowledged"), a + " / " + d


def c_pre_baseline_not_retained(c):   # R139 S2: a baseline seen before qualification does not count; a later bad view holds
    c.call("18:11:00", "enable", "ok")
    c.tf("18:11:30")
    c.sr("18:12:00", verdicts={"clean_restart": "FAIL"})
    d = c.tf("18:13:00", pos=[{"Quantity": "2"}])
    return d.startswith("HOLD PRE_STATE"), d


def c_enable_failed(c):
    d = c.call("18:12:00", "enable", "failed")
    return d.startswith("HOLD START"), d


def c_before_enable_ignored(c):
    a = c.sr("18:11:00")
    return a == "CONTINUE" and not c.state()["start_ok"], a


def c_recon_fail_twice(c):
    c.call("18:11:00", "enable", "ok")
    c.sr("18:12:00")
    a = c.call("18:13:00", "recon", "9", "x")
    b = c.sr("18:13:30")
    d = c.call("18:14:00", "recon", "9", "x")
    return a == "CONTINUE" and b == "RUN RECONCILE_FLAT" and d.startswith("HOLD START"), "%s / %s / %s" % (a, b, d)


def c_exited_not_sticky(c):   # R139 S7
    c.arm(); in_trade(c)
    c.tf("18:40:30", new_execs=[ENTRY_X, EXIT_X])
    a = c.tf("18:40:45", pos=[{}], new_execs=[ENTRY_X, EXIT_X])
    d = c.sr("18:41:00", held="True", rec="True")
    return not d.startswith("END NORMAL") and c.state()["phase"] == "IN_TRADE", a + " / " + d


def c_flat_with_orphan_then_caldone(c):   # R139 §2 last row: no END NORMAL while a sell order survives
    c.arm(); in_trade(c)
    a = c.tf("18:40:30", orders=[STOP], new_execs=[ENTRY_X, EXIT_X])
    d = c.sr("18:40:50", held="True", rec="True")
    return a == "CONTINUE" and d == "CONTINUE", a + " / " + d


def c_ack_fails(c):   # R139 notes 1, 7: a failing handoff_ack never counts as acknowledgment
    c.arm()
    c.tf("18:33:10")
    c.call("18:33:20", "hold", "completed", "2026-12-18T00:33:20Z")
    for t in ("18:33:40", "18:34:10", "18:34:40"):
        c.sr(t, held="True", manual="True", verdicts={"handoff_ack": "FAIL"})
    d = c.tf("18:35:00")
    return d.startswith("END HELD MISSED: acknowledgment NOT established"), d


def c_hold_failed(c):
    c.arm()
    c.tf("18:33:10")
    c.call("18:33:20", "hold", "failed", "2026-12-18T00:33:20Z")
    d = c.tf("18:33:40")
    return d.startswith("END HELD MISSED: request FAILED"), d


def c_second_hold_suppressed(c):
    c.arm()
    d = c.tf("18:30:20", pos=[{"Quantity": "2"}], new_execs=[ENTRY_X])
    if not d.startswith("HOLD EXPOSURE"): return False, d
    c.call("18:30:25", "hold", "completed", "2026-12-18T00:30:25Z")
    d = c.tf("18:31:00", pos=[{"Quantity": "2"}], orders=[dict(ORDER, Name="Close", Quantity="2")], new_execs=[ENTRY_X])
    return d == "CONTINUE", d


def c_end_sticky(c):
    ok, d = c_missed(c)
    if not ok: return False, d
    d = c.tf("18:35:00", pos=[{"Quantity": "3"}])
    return d.startswith("END HELD MISSED"), d


def c_straddle(c):   # R139 E1: a scan starting 18:29:28 that finds the 18:30 entry order is not early
    c.arm()
    d = c.tf("18:30:05", started="18:29:28", orders=[dict(ENTRYO, Time="12/17/2026 6:30:00 PM")])
    return d == "CONTINUE", d


def c_disappearing_entry(c):   # R139 S4: established evidence missing = unusable view, BLIND after three
    c.arm(); in_trade(c); d = ""
    for t in ("18:31:00", "18:31:30", "18:32:00"):
        d = c.tf(t, pos=[{}], orders=[STOP, TARGET], new_execs=[ENTRY_X], drop_exec="900_1")
    return d.startswith("HOLD BLIND"), d


def c_end_by(c):
    c.arm(); in_trade(c)
    c.tf("18:40:30", new_execs=[ENTRY_X, EXIT_X])
    for t in ("18:41:00", "18:42:00", "18:43:00"):
        c.sr(t, held="True", rec="True", verdicts={"cal_done": "FAIL"})
    d = c.sr("18:55:10", held="True", rec="True", verdicts={"cal_done": "FAIL"})
    return d.startswith("HOLD END_BY"), d


def c_end_unheld(c):
    c.arm(); in_trade(c)
    c.tf("18:40:30", new_execs=[ENTRY_X, EXIT_X])
    a = c.sr("18:40:50", verdicts={"cal_done": "FAIL"})
    b = c.sr("18:41:30", verdicts={"cal_done": "FAIL"})
    return a == "CONTINUE" and b.startswith("HOLD END_UNHELD"), a + " / " + b


def c_cal_faults(c):   # R139 E2: the predicate in both calibration copies
    res = []
    for p in (os.path.join(C, "tools", "state_eval.py"), os.path.join(C, "tools", "demo_reconcile2.py")):
        src = open(p).read()
        m = re.search(r"\ndef cal_faults\(lines\):.*?\n    return faults if age < 58 else \[\]\n", src, re.S)
        if not m: return False, "cal_faults missing in " + p
        ns = {"re": re}; exec(m.group(0), ns); f = ns["cal_faults"]
        T = lambda s, txt: "2026-12-17 18:%s %s" % (s, txt)
        cash = T("40:02.100", "cash expected NaN from 50565.08, gross 2.50, modeled net 0.50, execution fees 0, execution sequence 2")
        held = T("40:02.101", "HOLD: commission unverified, reconcile calibration trade and cash manually (no new entries until restart)")
        closed = T("40:02.102", "closed long 1 micros, 21000.00 -> 21005.00 (FPX1), model 0, daily 0 on 2026-12-18")
        fault = T("41:02.500", "additional safety fault: trade cash or cleanup unconfirmed for 60 seconds")
        early = T("40:50.000", "additional safety fault: trade cash or cleanup unconfirmed for 60 seconds")
        other = T("41:02.500", "additional safety fault: unexpected position")
        res.append(f([cash, held, closed, fault]) == [])
        res.append(f([cash, held, closed, early]) == [early])
        res.append(f([cash, held, closed, fault, fault]) != [])
        res.append(f([cash, held, closed, other]) == [other])
        fin = cash.replace("NaN", "50566.00")
        res.append(f([fin, held, closed, fault]) == [fault])
        res.append(f([cash, closed, fault]) == [fault])
    return all(res), str(res)


TWELVE = [("tf", "18:30:%02d" % s, dict(pos=[{}], orders=[TARGET], new_execs=[ENTRY_X])) for s in range(20, 60, 12)] + \
         [("tf", "18:31:%02d" % s, dict(pos=[{}], orders=[TARGET], new_execs=[ENTRY_X])) for s in range(0, 60, 12)] + \
         [("tf", "18:32:%02d" % s, dict(pos=[{}], orders=[TARGET], new_execs=[ENTRY_X])) for s in range(0, 60, 12)]

CASES = [
    ("normal trade ends NORMAL; entry cash = first view after the entry", c_normal),
    ("entry cash is the first post-entry, pre-exit cash (note 2)", c_entry_cash_post_entry),
    ("missed entry: HOLD MISSED, acknowledged, END HELD", c_missed),
    ("late clean start after 18:24:30: HOLD START (S2)", c_start_late),
    ("PRE HOLD reaches the acknowledgment and END (S2)", c_pre_hold_ack),
    ("PRE baseline before qualification not retained (S2)", c_pre_baseline_not_retained),
    ("switch-on failed: HOLD START (S1)", c_enable_failed),
    ("observations before the switch-on result are ignored (S1)", c_before_enable_ignored),
    ("flat reconciliation failing twice: HOLD START", c_recon_fail_twice),
    ("baseline cash differs: HOLD PRE_STATE", lambda c: (lambda d: (d.startswith("HOLD PRE_STATE"), d))(
        (c.call("18:11:00", "enable", "ok"), c.sr("18:12:00"), c.call("18:13:00", "recon", "0", "x"), c.tf("18:13:30", cash=50000.00))[-1])),
    ("two micros: HOLD EXPOSURE", hold_case("EXPOSURE", [("tf", "18:30:20", dict(pos=[{"Quantity": "2"}], new_execs=[ENTRY_X]))])),
    ("short: HOLD EXPOSURE", hold_case("EXPOSURE", [("tf", "18:30:20", dict(pos=[{"Side": "Short"}], new_execs=[ENTRY_X]))])),
    ("other instrument: HOLD EXPOSURE", hold_case("EXPOSURE", [("tf", "18:30:20", dict(pos=[{"Instrument": "NQ MAR27"}], new_execs=[ENTRY_X]))])),
    ("contract shown as MNQ 03-27: no HOLD (E1)", no_hold_case([("tf", "18:30:20", dict(pos=[{"Instrument": "MNQ 03-27"}], orders=[STOP, TARGET], new_execs=[ENTRY_X]))])),
    ("position without entry execution for 20 s: HOLD EXPOSURE", hold_case("EXPOSURE", [("tf", "18:30:05", dict(pos=[{}], orders=[STOP])), ("tf", "18:30:15", dict(pos=[{}], orders=[STOP])), ("tf", "18:30:30", dict(pos=[{}], orders=[STOP]))])),
    ("position seen once before its execution: no HOLD", no_hold_case([("tf", "18:30:05", dict(pos=[{}], orders=[STOP, TARGET])), ("tf", "18:30:30", dict(pos=[{}], orders=[STOP, TARGET], new_execs=[ENTRY_X]))])),
    ("two working stops: HOLD ORDER (R139 §2)", hold_case("ORDER", [("tf", "18:30:20", dict(pos=[{}], orders=[STOP, dict(STOP, ID="903"), TARGET], new_execs=[ENTRY_X]))])),
    ("a working buy after the entry: HOLD ORDER (R139 §2)", hold_case("ORDER", [("tf", "18:30:20", dict(pos=[{}], orders=[STOP, TARGET], new_execs=[ENTRY_X])), ("tf", "18:30:50", dict(pos=[{}], orders=[STOP, TARGET, dict(ENTRYO, ID="910")], new_execs=[ENTRY_X]))])),
    ("the entry order in the scan that first finds its fill: no HOLD", no_hold_case([("tf", "18:30:20", dict(pos=[{}], orders=[ENTRYO, STOP, TARGET], new_execs=[ENTRY_X]))])),
    ("sell named FPXjunk: HOLD ORDER (R139 §2)", hold_case("ORDER", [("tf", "18:30:20", dict(pos=[{}], orders=[STOP, TARGET, dict(FPXO, Name="FPXjunk")], new_execs=[ENTRY_X]))])),
    ("stop as Stop Limit: HOLD ORDER (R139 §2)", hold_case("ORDER", [("tf", "18:30:20", dict(pos=[{}], orders=[dict(STOP, Type="Stop Limit"), TARGET], new_execs=[ENTRY_X]))])),
    ("target not at entry + 20.00: HOLD ORDER", hold_case("ORDER", [("tf", "18:30:20", dict(pos=[{}], orders=[STOP, dict(TARGET, Limit="21030.00")], new_execs=[ENTRY_X]))])),
    ("unknown working order: HOLD ORDER", hold_case("ORDER", [("tf", "18:30:20", dict(pos=[{}], orders=[STOP, dict(ORDER, Name="Close")], new_execs=[ENTRY_X]))])),
    ("stop stays CancelPending: HOLD NO_STOP (R139 §2)", hold_case("NO_STOP", [("tf", "18:30:20", dict(pos=[{}], orders=[dict(STOP, State="CancelPending"), TARGET], new_execs=[ENTRY_X])), ("tf", "18:30:55", dict(pos=[{}], orders=[dict(STOP, State="CancelPending"), TARGET], new_execs=[ENTRY_X])), ("tf", "18:31:20", dict(pos=[{}], orders=[dict(STOP, State="CancelPending"), TARGET], new_execs=[ENTRY_X]))])),
    ("stop at the wrong price: HOLD NO_STOP (R139 §2)", hold_case("NO_STOP", [("tf", "18:30:20", dict(pos=[{}], orders=[dict(STOP, Stop="20980.00"), TARGET], new_execs=[ENTRY_X])), ("tf", "18:30:55", dict(pos=[{}], orders=[dict(STOP, Stop="20980.00"), TARGET], new_execs=[ENTRY_X])), ("tf", "18:31:20", dict(pos=[{}], orders=[dict(STOP, Stop="20980.00"), TARGET], new_execs=[ENTRY_X]))])),
    ("stop missing over 12-second cycles: HOLD NO_STOP (S5)", hold_case("NO_STOP", TWELVE)),
    ("stop missing for a moment after the entry: no HOLD", no_hold_case([("tf", "18:30:10", dict(pos=[{}], orders=[TARGET], new_execs=[ENTRY_X])), ("tf", "18:30:40", dict(pos=[{}], orders=[STOP, TARGET], new_execs=[ENTRY_X]))])),
    ("normal timed exit with three sell orders: no HOLD", no_hold_case([("tf", "18:30:20", dict(pos=[{}], orders=[STOP, TARGET], new_execs=[ENTRY_X])), ("tf", "18:40:10", dict(pos=[{}], orders=[STOP, TARGET, FPXO], new_execs=[ENTRY_X]))])),
    ("exit time before entry time: HOLD EXECUTIONS (R139 §2)", hold_case("EXECUTIONS", [("tf", "18:30:20", dict(new_execs=[ENTRY_X, dict(EXIT_X, Time="12/17/2026 6:30:00 PM")]))])),
    ("entry replaced by another execution ID: HOLD EXECUTIONS (R139 §2)", hold_case("EXECUTIONS", [("tf", "18:30:20", dict(pos=[{}], orders=[STOP, TARGET], new_execs=[ENTRY_X])), ("tf", "18:30:50", dict(pos=[{}], orders=[STOP, TARGET], new_execs=[dict(ENTRY_X, ID="977_1", **{"Order ID": "977"})]))])),
    ("a second entry execution: HOLD EXECUTIONS", hold_case("EXECUTIONS", [("tf", "18:30:20", dict(pos=[{}], orders=[STOP, TARGET], new_execs=[ENTRY_X])), ("tf", "18:30:50", dict(pos=[{}], orders=[STOP, TARGET], new_execs=[ENTRY_X, dict(ENTRY_X, ID="977_1")]))])),
    ("three new executions: HOLD EXECUTIONS", hold_case("EXECUTIONS", [("tf", "18:30:20", dict(new_execs=[ENTRY_X, EXIT_X, dict(ENTRY_X, ID="950_1")]))])),
    ("exit without entry: HOLD EXECUTIONS", hold_case("EXECUTIONS", [("tf", "18:30:20", dict(new_execs=[EXIT_X]))])),
    ("entry with E/X not Entry: HOLD EXECUTIONS", hold_case("EXECUTIONS", [("tf", "18:30:20", dict(pos=[{}], new_execs=[dict(ENTRY_X, **{"E/X": "Exit"})]))])),
    ("reservation differs from the entry signal: HOLD EXECUTIONS", hold_case("EXECUTIONS", [("tf", "18:30:20", dict(pos=[{}], orders=[STOP, TARGET], new_execs=[ENTRY_X])), ("sr", "18:30:40", dict(rec="True", sig="FPL1_" + "b" * 32))])),
    ("early entry 18:20: HOLD ENTRY_TIME", hold_case("ENTRY_TIME", [("tf", "18:29:40", dict(pos=[{}], orders=[STOP], new_execs=[dict(ENTRY_X, Time="12/17/2026 6:20:00 PM")]))])),
    ("late entry 18:34: HOLD ENTRY_TIME", hold_case("ENTRY_TIME", [("tf", "18:34:20", dict(pos=[{}], orders=[STOP], new_execs=[dict(ENTRY_X, Time="12/17/2026 6:34:00 PM")]))])),
    ("working entry order before the window: HOLD ENTRY_TIME", hold_case("ENTRY_TIME", [("tf", "18:20:00", dict(orders=[dict(ENTRYO, Time="12/17/2026 6:19:59 PM")]))])),
    ("scan straddling 18:29:30 with the 18:30 entry order: no HOLD (E1)", c_straddle),
    ("entry order still working at 18:33: HOLD ENTRY_STUCK", hold_case("ENTRY_STUCK", [("tf", "18:33:05", dict(orders=[ENTRYO]))])),
    ("still open at 18:45 for 20 s: HOLD LATE_EXIT", hold_case("LATE_EXIT", [("tf", "18:30:20", dict(pos=[{}], orders=[STOP, TARGET], new_execs=[ENTRY_X])), ("tf", "18:45:05", dict(pos=[{}], orders=[STOP, TARGET], new_execs=[ENTRY_X])), ("tf", "18:45:15", dict(pos=[{}], orders=[STOP, TARGET], new_execs=[ENTRY_X])), ("tf", "18:45:30", dict(pos=[{}], orders=[STOP, TARGET], new_execs=[ENTRY_X]))])),
    ("orphan stop after the exit for 20 s: HOLD ORPHAN", hold_case("ORPHAN", [("tf", "18:30:20", dict(pos=[{}], orders=[STOP, TARGET], new_execs=[ENTRY_X])), ("tf", "18:40:30", dict(orders=[STOP], new_execs=[ENTRY_X, EXIT_X])), ("tf", "18:40:40", dict(orders=[STOP], new_execs=[ENTRY_X, EXIT_X])), ("tf", "18:40:55", dict(orders=[STOP], new_execs=[ENTRY_X, EXIT_X]))])),
    ("first flat view with a surviving sell, then cal_done: no END (R139 §2)", c_flat_with_orphan_then_caldone),
    ("EXITED is not sticky (S7)", c_exited_not_sticky),
    ("stale heartbeat in the trade: HOLD STALE", hold_case("STALE", [("tf", "18:30:20", dict(pos=[{}], orders=[STOP, TARGET], new_execs=[ENTRY_X])), ("sr", "18:30:40", dict(d1="2026-12-18T00:30:00Z", d2="2026-12-18T00:30:00Z")), ("sr", "18:31:10", dict(d1="2026-12-18T00:30:00Z", d2="2026-12-18T00:30:00Z"))])),
    ("advancing dispatch with a frozen audit: HOLD STALE (S6)", hold_case("STALE", [("tf", "18:30:20", dict(pos=[{}], orders=[STOP, TARGET], new_execs=[ENTRY_X])), ("sr", "18:30:40", dict(c1="2026-12-18T00:29:00Z", c2="2026-12-18T00:29:00Z")), ("sr", "18:31:10", dict(c1="2026-12-18T00:29:00Z", c2="2026-12-18T00:29:00Z"))])),
    ("three reads with heartbeats missing: HOLD BLIND (S6)", hold_case("BLIND", [("sr", "18:29:40", dict(missing=True)), ("sr", "18:30:10", dict(missing=True)), ("sr", "18:30:40", dict(missing=True)), ("tf", "18:30:50", dict())])),
    ("three unusable views: HOLD BLIND", hold_case("BLIND", [("tf", "18:29:40", dict(ok=False)), ("tf", "18:30:10", dict(ok=False)), ("tf", "18:30:40", dict(ok=False)), ("tf", "18:30:50", dict())])),
    ("entry execution disappears in three views: HOLD BLIND (S4)", c_disappearing_entry),
    ("different run (either sample): HOLD RUN", hold_case("RUN", [("sr", "18:30:40", dict(run1="R9other"))])),
    ("flat after exit, not held twice: HOLD END_UNHELD", c_end_unheld),
    ("EXITED with failing cal_done until 18:55: HOLD END_BY (S7)", c_end_by),
    ("successful state read at 18:55:28 after a flat exit: HOLD END_BY", hold_case("END_BY", [
        ("tf", "18:40:30", dict(new_execs=[ENTRY_X, EXIT_X])),
        ("sr", "18:55:28", dict(held="True", rec="True", sig=SIG, verdicts={"cal_done": "PASS"},
                                bnow="2026-12-18T00:55:21Z", bnow2="2026-12-18T00:55:28Z",
                                d1="2026-12-18T00:55:20Z", d2="2026-12-18T00:55:27Z"))])),
    ("a failing handoff_ack never counts: END says not established (notes 1, 7)", c_ack_fails),
    ("HOLD request failed: END reports it", c_hold_failed),
    ("a second condition after a HOLD: no second request", c_second_hold_suppressed),
    ("after END every call answers END", c_end_sticky),
    ("overnight cash timeout predicate in both calibration copies (E2)", c_cal_faults),
]

if __name__ == "__main__":
    good = 0
    for name, fn in CASES:
        c = Case(name)
        try:
            ok, detail = fn(c)
        except AssertionError as e:
            ok, detail = False, "assertion: %s" % e
        print(("ok   " if ok else "FAIL ") + name + ("" if ok else "  -> " + str(detail)[:220]))
        good += bool(ok); c.done()
    print("cases %d, as intended %d" % (len(CASES), good))
    sys.exit(0 if good == len(CASES) else 1)
