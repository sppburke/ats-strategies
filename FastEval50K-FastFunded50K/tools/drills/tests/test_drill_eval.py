#!/usr/bin/env python3
"""Offline tests for drill_eval.py: D1 lifecycle (open handoff, bracket fill, FPX-after-cut, missing stop, fault timeout, short side),
D2 lifecycle (open protected, bracket fill during NT down, abrupt exit exit-3, missing stop, FPX after restart),
pre-fault bracket close, and R139 S2-S7 safety regressions (PRE deadline, PRE baseline, BLIND, STALE, RUN, ORPHAN, one-HOLD-only)."""
import datetime as dt
from pathlib import Path
import json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.dirname(HERE)
EVAL = os.path.join(D, "drill_eval.py")
STUB = open(os.path.join(HERE, "stub_drill_state_eval.py")).read()
SIG_L = "FPL1_" + "a" * 32
SIG_S = "FPS1_" + "b" * 32
BASE_EXEC = [{"Instrument": "MNQ MAR27", "Action": "Buy" if i % 2 == 0 else "Sell", "Quantity": "1", "Price": "21000.00",
              "Time": "12/17/2026 6:30:00 PM", "ID": "747786120007_%d" % i, "E/X": "Entry" if i % 2 == 0 else "Exit",
              "Position": "", "Order ID": "747786120007", "Name": "FPL1", "Commission": "$0.00"} for i in range(7)]
ENTRY_L = {"Instrument": "MNQ MAR27", "Action": "Buy", "Quantity": "1", "Price": "21000.00", "Time": "12/18/2026 6:30:01 PM",
           "ID": "900_1", "E/X": "Entry", "Position": "1 L", "Order ID": "900", "Name": SIG_L, "Commission": "$0.00"}
EXIT_L_STOP = {"Instrument": "MNQ MAR27", "Action": "Sell", "Quantity": "1", "Price": "20990.00", "Time": "12/18/2026 6:32:40 PM",
               "ID": "901_1", "E/X": "Exit", "Position": "-", "Order ID": "901", "Name": "Stop loss", "Commission": "$0.00"}
EXIT_L_FPX = {"Instrument": "MNQ MAR27", "Action": "Sell", "Quantity": "1", "Price": "21005.00", "Time": "12/18/2026 6:40:02 PM",
              "ID": "905_1", "E/X": "Exit", "Position": "-", "Order ID": "905", "Name": "FPX1_" + SIG_L, "Commission": "$0.00"}
ORDER_BASE = {"Instrument": "MNQ MAR27", "Action": "Sell", "Type": "Stop Market", "Quantity": "1", "Limit": "0", "Stop": "0",
              "State": "Working", "Filled": "0", "Avg. price": "0", "Name": "", "Strategy": "FastEval50K", "OCO": "", "ID": "x",
              "Time": "12/18/2026 6:30:01 PM"}
STOP_L = dict(ORDER_BASE, Name="Stop loss", Stop="20990.00", OCO="900_1", ID="901")
TARGET_L = dict(ORDER_BASE, Name="Profit target", Type="Limit", Limit="21020.00", OCO="900_1", ID="902")
FPX_L = dict(ORDER_BASE, Name="FPX1_" + SIG_L, Type="Market", ID="905")

ENTRY_S = {"Instrument": "MNQ MAR27", "Action": "Sell short", "Quantity": "1", "Price": "21000.00", "Time": "12/18/2026 6:30:01 PM",
           "ID": "910_1", "E/X": "Entry", "Position": "1 S", "Order ID": "910", "Name": SIG_S, "Commission": "$0.00"}
STOP_S = dict(ORDER_BASE, Action="Buy to cover", Name="Stop loss", Stop="21010.00", OCO="910_1", ID="911")
TARGET_S = dict(ORDER_BASE, Action="Buy to cover", Name="Profit target", Type="Limit", Limit="20980.00", OCO="910_1", ID="912")


def base_terms():
    def ticks(clock):
        d = dt.datetime.strptime(clock, "%m/%d/%Y %I:%M:%S %p") + dt.timedelta(hours=6)
        return int((d-dt.datetime.min).total_seconds())*10_000_000
    return dict(
        order_terms={"ho%d"%i:["hist",2,1,1,1,2,"",0.,0.,ticks("12/17/2026 8:30:00 AM"),1,0.] for i in range(11)},
        exec_terms={e["ID"]:[ticks(e["Time"]),int(e["E/X"]=="Entry"),int(e["E/X"]=="Exit"),1,
                             21000.,0.,0.,"FPL1",e["Order ID"],int(e["Action"]=="Sell"),1] for e in BASE_EXEC},
        manual_ids={})


def entry_order(entry):
    return dict(ORDER_BASE, ID=entry["Order ID"], Type="Market", Action=entry["Action"], Name=entry["Name"],
                State="Filled", Filled="1", Time=entry["Time"], **{"Avg. price":entry["Price"]})


def tf(pos=(), orders=(), new_execs=(), cash=50690.58, ok=True, side="Long"):
    o_rows = [dict(ORDER_BASE, Name="hist", Type="Market", State="Filled", Filled="1", ID="ho%d" % i, Time="12/17/2026 8:30:00 AM") for i in range(11)]
    o_rows += [dict(o) for o in orders]
    p_rows = [dict({"Instrument": "MNQ MAR27", "Side": side, "Quantity": "1", "Avg. price": "21000.00", "PnL": "0", "Connection": "Simulation"}, **p) for p in pos]
    e_rows = list(BASE_EXEC) + [dict(e) for e in new_execs]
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


def sr(bnow="2026-12-19T00:30:10Z", bnow2="2026-12-19T00:30:17Z", d1="2026-12-19T00:30:08Z", d2="2026-12-19T00:30:15Z",
       c1=None, c2=None, run="R3abc", run1=None, held="False", manual="False", rec="False", completed="True",
       missing=False, sig=None, verdicts=None, history=()):
    c1 = c1 or d1; c2 = c2 or d2
    l = ["nowUtc=" + bnow, "records=1", "recmeta.lines=17", "recmeta.accountLines=1",
         "recmeta.accountMatchesStem=True","rec.format=9","files.manual="+("1" if manual=="True" else "0")]
    if missing:
        l += ["hb1.missing=True", "hb2.missing=True"]
    else:
        for n, rn, d, c in (("1", run1 or run, d1, c1), ("2", run, d2, c2)):
            l += ["hb%s.run=%s" % (n, rn), "hb%s.dispatchUtc=%s" % (n, d), "hb%s.lastCompletedAuditUtc=%s" % (n, c), "hb%s.completed=%s" % (n, completed),
                  "hb%s.held=%s" % (n, held), "hb%s.manualHold=%s" % (n, manual), "hb%s.stateOk=True" % n, "hb%s.validated=True" % n,
                  "hb%s.recoveryRequired=%s" % (n, rec)]
    if sig: l.extend(["rec.pendingSignal="+sig,"rec.recoveryRequired=1","rec.status=RECOVERY","rec.pendingDate=2026-12-19"])
    l += ["nowUtc2=" + bnow2, "log.count=10"]
    l.extend("log: "+item for item in history)
    for k, v in (verdicts or {}).items(): l.append("test.verdict.%s=%s" % (k, v))
    return "\n".join(l) + "\n"


class Case:
    def __init__(self, name, kind="D1", side="1", auto_handoff="yes"):
        self.kind=kind; self.side=side
        self.name = name; self.d = tempfile.mkdtemp(prefix="drill_"); self.n = 0
        h = os.path.join(self.d, "DH"); os.mkdir(h); open(os.path.join(h, "drill_state_eval.py"), "w").write(STUB)
        self.env = os.path.join(self.d, "drill.env")
        open(self.env, "w").write("\n".join([
            "DRILL_KIND=" + kind, "EVENING=2026-12-18", "DAY=2026-12-19", "PREV_RUN=R2xyz", "PREV_ROUTE=ordinary",
            "MVID=17a49aca-e19b-4095-94d2-3b0aecb0c445", "BUILD=v43", "H=" + h, "DH=" + h,
            "START_BALANCE=50565.08", "PRE_FLOOR=-1874.50", "PRE_CONFIRMED_PROFIT=125.50", "PRE_MODEL_PROFIT=120.00", "PRE_DAY_PNL=40.00",
            "PRE_CASH=50690.58", "BASE_EXEC=7", "DRILL=18:30", "DRILL_SIDE=" + side, "HOLD_MIN=10", "VERIFIED_RT=1.88", "CASH_ONLY=0.94",
            "WINDOW_OPEN=18:29:30", "ENTRY_LATEST=18:33:00", "EXIT_LATEST=18:45:00", "START_BY=18:24:30", "END_BY=19:00:00", "PACE_UNTIL=18:27",
            "CUT_DURATION_SEC=60","RESTART_DOWN_SEC=30","FAULT_AFTER_SEC=90", "FAULT_MAX_SEC=180", "AUTO_HANDOFF_OPEN=" + auto_handoff]) + "\n")
        self.st = os.path.join(self.d, "state.json")
        (Path(self.d)/"pre_baseline.json").write_text(json.dumps(dict(**base_terms(),exec_ids=sorted(e["ID"] for e in BASE_EXEC),order_ids=sorted("ho%d"%i for i in range(11)))))

    def call_full(self, now, *args):
        p = subprocess.run([sys.executable, "-I", EVAL, self.st, self.env] + list(args) + ["--now", now], capture_output=True, text=True)
        out = (p.stdout + p.stderr).strip()
        return out, (out.split("\n")[-1] if out else "")

    def marker(self,file,kind,t):
        stamp=(dt.datetime.fromisoformat("2026-12-18T"+t)+dt.timedelta(hours=6)).isoformat()
        (Path(self.d)/(file+".txt")).write_text(f"utc={stamp}Z\nkind={self.kind}_{kind}\nrun=R3abc\nevening=2026-12-18\n")

    def call(self, now, *args):
        if args[0]=="fault_begin":
            self.marker("fault_started","disconnect" if self.kind=="D1" else "nt_exit",now)
            if self.kind=="D1": self.marker("cut_start","disconnected","18:32:02")
            else:
                self.marker("d2_nt_exited","zero","18:32:06")
                self.marker("d2_stopped","stopped","18:32:17")
        if args[0]=="fault_end":
            if self.kind=="D1": self.marker("cut_verified","duration","18:33:02")
            self.marker("fault_ended","reconnect" if self.kind=="D1" else "nt_restarted",now)
        return self.call_full(now, *args)[1]

    def sr(self, now, rc="0", **kw):
        t=dt.datetime.fromisoformat("2026-12-18T"+now)+dt.timedelta(hours=6)
        for k,delay in [("bnow",7),("bnow2",0),("d1",8),("d2",1)]:
            kw.setdefault(k,(t-dt.timedelta(seconds=delay)).isoformat()+"Z")
        self.n += 1; f = os.path.join(self.d, "sr%d.txt" % self.n); open(f, "w").write(sr(**kw)); return self.call(now, "sr", f, rc)

    def tf(self, now, rc="0", started=None, omit_entry=False, edit=None, **kw):
        if EXIT_L_STOP in kw.get("new_execs",[]) and not kw.get("orders"):
            kw["orders"]=[dict(STOP_L,State="Filled",Filled="1",**{"Avg. price":"20990"}),dict(TARGET_L,State="Cancelled")]
        for e in kw.get("new_execs",[]):
            if e["E/X"] == "Entry" and not omit_entry and not any(o["ID"] == e["Order ID"] for o in kw.get("orders",[])):
                kw["orders"] = [entry_order(e), *kw.get("orders",[])]

        self.n += 1; f = os.path.join(self.d, "tf%d.txt" % self.n); text = tf(**kw)
        Path(f).write_text(edit(text) if edit else text)
        return self.call_full(now, "tf", f, rc, started or now)

    def state(self): return json.load(open(self.st))

    def arm(self):
        assert self.call("18:11:00", "enable", "ok") == "CONTINUE"
        d = self.sr("18:12:00"); assert d == "RUN RECONCILE_PRE", d
        assert self.call("18:13:00", "recon", "0", "x") == "CONTINUE"
        _, d = self.tf("18:13:30"); assert d == "CONTINUE", d
        assert self.state()["phase"] == "ARMED", self.state()["phase"]

    def qualify(self, cash=50689.64):
        self.sr("18:30:12",rec="True",sig=SIG_L)
        self.tf("18:30:13",pos=[{}],orders=[STOP_L,TARGET_L],new_execs=[ENTRY_L],cash=cash)
        self.sr("18:31:43",rec="True",sig=SIG_L)
        return self.tf("18:31:45",pos=[{}],orders=[STOP_L,TARGET_L],new_execs=[ENTRY_L],cash=cash)

    def done(self): shutil.rmtree(self.d, ignore_errors=True)


def run_case(name, fn, **kw):
    c = Case(name, **kw)
    try:
        ok, msg = fn(c)
        print(("ok  " if ok else "FAIL"), name, "" if ok else "-> " + str(msg))
        return ok
    except Exception as e:
        print("FAIL", name, "-> exc:", e)
        return False
    finally:
        c.done()


def c_d1_open_handoff(c, intervening=None):
    c.arm()
    _, d = c.tf("18:30:10", pos=[{}], orders=[STOP_L, TARGET_L], new_execs=[ENTRY_L], cash=50689.64)
    assert d == "CONTINUE"
    c.sr("18:30:12",rec="True",sig=SIG_L)
    c.tf("18:30:13",pos=[{}],orders=[STOP_L,TARGET_L],new_execs=[ENTRY_L],cash=50689.64)
    c.sr("18:31:43",rec="True",sig=SIG_L)
    out, d = c.tf("18:31:45", pos=[{}], orders=[STOP_L, TARGET_L], new_execs=[ENTRY_L], cash=50689.64)
    assert "NOTE READY_FOR_FAULT D1" in out and d == "CONTINUE", (out, d)
    assert c.call("18:32:00", "fault_begin") == "CONTINUE"
    assert c.sr("18:32:30", held="True", rec="True", sig=SIG_L) == "CONTINUE"
    assert c.call("18:33:05", "fault_end") == "CONTINUE"
    _, d = c.tf("18:33:20", pos=[{}], orders=[STOP_L, TARGET_L], new_execs=[ENTRY_L], cash=50689.64)
    assert d == "CONTINUE"
    _, d = c.tf("18:45:10", pos=[{}], orders=[STOP_L, TARGET_L], new_execs=[ENTRY_L], cash=50689.64)
    assert d == "CONTINUE"
    d = c.sr("18:45:25", held="True", rec="True", sig=SIG_L)
    assert d.startswith("HOLD D1_OPEN_HANDOFF") and "session handoff" in d, d
    assert c.call("18:45:30", "hold", "completed", "2026-12-19T00:45:28Z") == "CONTINUE"
    if intervening:
        entry = dict(ORDER_BASE, ID="900", Type="Market", Action="Buy", Name=SIG_L,
                     State="Filled", Filled="1", **{"Avg. price":"21000.00"})
        orders = [entry,TARGET_L]
        if intervening=="protected":
            orders.append(STOP_L)
        _, decision = c.tf("18:45:35", pos=[{}], orders=orders, new_execs=[ENTRY_L], cash=50689.64)
        if intervening=="lost stop":
            return decision.startswith("END HANDOFF_UNRESOLVED"),decision
        assert decision=="CONTINUE",decision
    d = c.sr("18:45:45", held="True", manual="True", rec="True", sig=SIG_L)
    # Acknowledgment gives the session control. Exposure checks still precede switch-off.
    return (d.startswith("END D1_OPEN_HELD: acknowledged") and "read-only" in d
            and "flatness and no working orders before switch-off" in d), d


def c_d1_bracket_fill(c):
    c.arm()
    c.tf("18:30:10", pos=[{}], orders=[STOP_L, TARGET_L], new_execs=[ENTRY_L], cash=50689.64)
    c.qualify()
    c.call("18:32:00", "fault_begin")
    c.sr("18:32:30",held="True",rec="True",sig=SIG_L)
    c.call("18:33:05", "fault_end")
    _, d = c.tf("18:33:20", pos=[], orders=[], new_execs=[ENTRY_L, EXIT_L_STOP], cash=50668.70)
    assert d == "CONTINUE", d
    d = c.sr("18:33:40", held="True", rec="True", sig=SIG_L)
    return d.startswith("END D1_FLAT:") and c.state()["hold"] is None, d


def c_d1_fpx_after_cut_holds(c):
    c.arm()
    c.tf("18:30:10", pos=[{}], orders=[STOP_L, TARGET_L], new_execs=[ENTRY_L], cash=50689.64)
    c.qualify()
    c.call("18:32:00", "fault_begin")
    c.sr("18:32:30",held="True",rec="True",sig=SIG_L)
    c.call("18:33:05", "fault_end")
    _, d = c.tf("18:40:05", pos=[{}], orders=[STOP_L, TARGET_L, FPX_L], new_execs=[ENTRY_L], cash=50689.64)
    return d.startswith("HOLD FPX_AFTER_FAULT"), d


def c_d1_missing_stop_after_reconnect_holds_immediately(c):
    c.arm()
    c.tf("18:30:10", pos=[{}], orders=[STOP_L, TARGET_L], new_execs=[ENTRY_L], cash=50689.64)
    c.qualify()
    c.call("18:32:00", "fault_begin")
    c.sr("18:32:30",held="True",rec="True",sig=SIG_L)
    c.call("18:33:05", "fault_end")
    _, d = c.tf("18:33:20", pos=[{}], orders=[TARGET_L], new_execs=[ENTRY_L], cash=50689.64)
    return d.startswith("HOLD NO_STOP"), d


def c_d1_fault_timeout(c):
    c.arm()
    c.tf("18:30:10", pos=[{}], orders=[STOP_L, TARGET_L], new_execs=[ENTRY_L])
    c.qualify()
    c.call("18:32:00", "fault_begin")
    d = c.call("18:35:05", "tick")
    return d.startswith("HOLD FAULT_TIMEOUT"), d


def c_d1_short_side(c):
    c.arm()
    _, d = c.tf("18:30:10", pos=[{}], orders=[STOP_S, TARGET_S], new_execs=[ENTRY_S], cash=50689.64, side="Short")
    assert d == "CONTINUE", d
    c.sr("18:30:12",rec="True",sig=SIG_S)
    c.tf("18:30:13",pos=[{}],orders=[STOP_S,TARGET_S],new_execs=[ENTRY_S],cash=50689.64,side="Short")
    c.sr("18:31:43",rec="True",sig=SIG_S)
    out, d = c.tf("18:31:45", pos=[{}], orders=[STOP_S, TARGET_S], new_execs=[ENTRY_S], cash=50689.64, side="Short")
    return "NOTE READY_FOR_FAULT D1" in out and d == "CONTINUE", (out, d)


def c_pre_fault_closed(c):
    c.arm()
    c.tf("18:30:10", pos=[{}], orders=[STOP_L, TARGET_L], new_execs=[ENTRY_L])
    _, d = c.tf("18:30:50", pos=[], orders=[], new_execs=[ENTRY_L, EXIT_L_STOP], cash=50668.70)
    return d.startswith("END PRE_FAULT_CLOSED:"), d


def c_d2_open_protected(c):
    c.arm()
    c.tf("18:30:10", pos=[{}], orders=[STOP_L, TARGET_L], new_execs=[ENTRY_L], cash=50689.64)
    c.sr("18:30:12",rec="True",sig=SIG_L)
    c.tf("18:30:13",pos=[{}],orders=[STOP_L,TARGET_L],new_execs=[ENTRY_L],cash=50689.64)
    c.sr("18:31:43",rec="True",sig=SIG_L)
    out, _ = c.tf("18:31:45", pos=[{}], orders=[STOP_L, TARGET_L], new_execs=[ENTRY_L], cash=50689.64)
    assert "NOTE READY_FOR_FAULT D2" in out
    c.call("18:32:00", "fault_begin")
    assert c.call("18:33:00", "tick") == "CONTINUE"
    c.call("18:34:00", "fault_end")
    # In D2 post-fault, frozen heartbeat is expected (not STALE!)
    assert c.sr("18:34:15", d1="2026-12-19T00:32:00Z", d2="2026-12-19T00:32:00Z", rec="True", sig=SIG_L) == "CONTINUE"
    _, d = c.tf("18:34:30", pos=[{}], orders=[STOP_L, TARGET_L], new_execs=[ENTRY_L], cash=50689.64)
    assert d.startswith("HOLD D2_OPEN_HANDOFF"), d
    d2 = c.call("18:34:40", "hold", "completed", "2026-12-19T00:34:35Z")
    # The stopped D2 instance leaves verification and resolution to the session.
    return d2.startswith("END D2_OPEN_PROTECTED:") and "session verifies exclusive control" in d2 and "read-only" in d2, d2


def c_d2_flat_bracket_during_restart(c):
    c.arm()
    c.tf("18:30:10", pos=[{}], orders=[STOP_L, TARGET_L], new_execs=[ENTRY_L])
    c.qualify()
    c.call("18:32:00", "fault_begin")
    c.call("18:34:00", "fault_end")
    c.sr("18:34:15", d1="2026-12-19T00:32:00Z", d2="2026-12-19T00:32:00Z", rec="True", sig=SIG_L)
    _, d = c.tf("18:34:30", pos=[], orders=[], new_execs=[ENTRY_L, EXIT_L_STOP], cash=50668.70)
    return d.startswith("END D2_FLAT_BRACKET:") and c.state()["hold"] is None, d


def c_d2_abrupt_exit_unresolved(c):
    c.arm()
    c.tf("18:30:10", pos=[{}], orders=[STOP_L, TARGET_L], new_execs=[ENTRY_L])
    c.qualify()
    c.call("18:32:00", "fault_begin")
    c.call("18:34:00", "fault_end")
    c.sr("18:34:15", d1="2026-12-19T00:32:00Z", d2="2026-12-19T00:32:00Z", rec="True", sig=SIG_L, verdicts={"d2_check": "UNRESOLVED"})
    _, d = c.tf("18:34:30", pos=[{}], orders=[STOP_L, TARGET_L], new_execs=[ENTRY_L], cash=50689.64)
    return d.startswith("END D2_UNRESOLVED:") and not c.state()["hold"],d


def c_d2_fpx_exec_after_restart(c):
    c.arm()
    c.tf("18:30:10", pos=[{}], orders=[STOP_L, TARGET_L], new_execs=[ENTRY_L])
    c.qualify()
    c.call("18:32:00", "fault_begin")
    c.call("18:34:00", "fault_end")
    _, d = c.tf("18:34:30", pos=[], orders=[], new_execs=[ENTRY_L, EXIT_L_FPX], cash=50700.00)
    return d.startswith("HOLD FPX_AFTER_FAULT"), d


def c_pre_deadline_and_single_hold_only(c):
    c.call("18:11:00", "enable", "ok")
    d = c.call("18:24:35", "tick")
    assert d.startswith("HOLD START"), d
    c.call("18:24:40", "hold", "completed", "2026-12-19T00:24:38Z")
    # Adverse view after HOLD must NEVER trigger a second HOLD
    _, d2 = c.tf("18:25:00", pos=[{}], orders=[STOP_L], cash=50600.00)
    return d2 == "CONTINUE", d2


def c_pre_baseline_mismatch(c):
    c.call("18:11:00", "enable", "ok")
    _, d = c.tf("18:12:00", cash=50000.00)
    return d.startswith("HOLD PRE_STATE"), d


def c_blind_three_views(c):
    c.arm()
    assert c.tf("18:30:10", rc="2", ok=False)[1] == "CONTINUE"
    assert c.tf("18:30:20", rc="2", ok=False)[1] == "CONTINUE"
    _, d = c.tf("18:30:30", rc="2", ok=False)
    return d.startswith("HOLD BLIND"), d


def c_stale_audit_two_reads(c):
    c.arm()
    c.tf("18:30:10", pos=[{}], orders=[STOP_L, TARGET_L], new_execs=[ENTRY_L])
    assert c.sr("18:30:30", c1="2026-12-19T00:30:08Z", c2="2026-12-19T00:30:08Z") == "CONTINUE"
    d = c.sr("18:30:50", c1="2026-12-19T00:30:08Z", c2="2026-12-19T00:30:08Z")
    return d.startswith("HOLD STALE"), d


def c_run_replaced(c):
    c.arm()
    d = c.sr("18:28:00", run="R9other")
    return d.startswith("HOLD RUN"), d


def c_orphan_orders(c):
    c.arm()
    c.tf("18:30:10", pos=[{}], orders=[STOP_L], new_execs=[ENTRY_L])
    assert c.tf("18:31:00", pos=[], orders=[STOP_L], new_execs=[ENTRY_L])[1] == "CONTINUE"
    _, d = c.tf("18:31:25", pos=[], orders=[STOP_L], new_execs=[ENTRY_L])
    return d.startswith("HOLD ORPHAN"), d


def cash_ready(c):
    c.arm()
    c.tf("18:30:10", pos=[{}], orders=[STOP_L,TARGET_L], new_execs=[ENTRY_L])
    marker = Path(c.d)/"ready_for_fault.txt"
    out, decision = c.qualify(cash=50690.58)
    assert decision == "CONTINUE" and c.state()["entry_cash"] is None
    assert "READY_FOR_FAULT" not in out and not marker.exists() and not c.state()["fault_ready"], "premature READY"
    out, _ = c.tf("18:31:50",pos=[{}],orders=[STOP_L,TARGET_L],new_execs=[ENTRY_L],cash=50689.64)
    return ("READY_FOR_FAULT" in out and marker.is_file() and c.state()["entry_cash"] == 50689.64), out


def cash_authorize(c):
    c.arm()
    c.tf("18:30:10", pos=[{}], orders=[STOP_L,TARGET_L], new_execs=[ENTRY_L])
    c.qualify()
    def authorize():
        return subprocess.run([sys.executable, "-I", EVAL, c.st, c.env, "authorize", "R3abc",
                               "--now", "18:31:50"], capture_output=True).returncode
    assert authorize() == 0
    # Simulate an old READY and state lacking cash evidence. Recheck at authorization.
    Path(c.st).write_text(json.dumps(dict(c.state(), entry_cash=None)))
    assert authorize() == 3, "cash-only injection authorized without entry debit"
    env = Path(c.env)
    env.write_text(env.read_text().replace("CASH_ONLY=0.94", "CASH_ONLY=-1"))
    return authorize() == 0, "execution-reported fees must still qualify"


def adverse(c,key):
    c.arm()
    if key=="begin while ARMED":
        d=c.call("18:32:00","fault_begin")
        return d.startswith("END FAULT_INVALID"),d
    if key=="end without begin":
        d=c.call("18:33:05","fault_end")
        return d.startswith("END FAULT_INVALID"),d
    def view(t,orders=None):
        return c.tf(t,pos=[{}],orders=orders or [STOP_L,TARGET_L],new_execs=[ENTRY_L],cash=50689.64)[1]
    view("18:30:10")
    if key=="interrupted replaced Accepted stop":
        c.sr("18:30:15",rec="True",sig=SIG_L)
        view("18:30:16")
        view("18:30:25",[STOP_L])
        c.sr("18:31:41",rec="True",sig=SIG_L)
        view("18:31:50",[dict(STOP_L,ID="999",State="Accepted"),TARGET_L])
        return not c.state()["fault_ready"],"issued READY"
    if key=="late exit":
        view("18:45:03")
        d=view("18:45:25")
        return d.startswith("HOLD LATE_EXIT"),d
    c.qualify()
    if key=="blank OCO":
        d=view("18:31:50",[dict(STOP_L,OCO=""),TARGET_L])
        return not c.state()["fault_ready"],d
    if key=="terminal FPX":
        d=view("18:31:50",[STOP_L,TARGET_L,dict(FPX_L,State="Cancelled")])
        return d.startswith("HOLD "),d
    if key=="unusable read withdraws READY":
        c.sr("18:31:51",rc="9")
        return not c.state()["fault_ready"] and not (Path(c.d)/"ready_for_fault.txt").exists(),"still ready"
    if key=="deadline withdraws READY":
        c.call("18:40:01","tick")
        return not c.state()["fault_ready"],"still ready"
    c.call("18:32:00","fault_begin")
    if key=="three outage reads BLIND":
        for i in range(3): d=c.sr(f"18:32:2{i}",rc="9")
        return d.startswith("HOLD BLIND"),d
    c.sr("18:32:30",held="True",sig=SIG_L,rec="True",manual="True" if key=="no valid outage pair" else "False")
    d=c.call("18:35:05" if key=="late end" else "18:33:05","fault_end")
    if key in ("no valid outage pair","late end"): return d.startswith("END FAULT_INVALID"),d
    if key=="replaced filled stop":
        d=c.tf("18:33:10",new_execs=[ENTRY_L,dict(EXIT_L_STOP,ID="999_1",**{"Order ID":"999"})],
               orders=[dict(STOP_L,ID="999",State="Filled",Filled="1"),dict(TARGET_L,State="Cancelled")])[1]
        return d.startswith("HOLD ORDER"),d
    if key=="replacement verdict":
        c.sr("18:45:05",held="True",rec="True",sig=SIG_L)
        c.sr("18:45:10",held="True",rec="True",sig=SIG_L,verdicts={"d1_check":"FAIL"})
        d=view("18:45:15")
        return d=="CONTINUE" and not c.state()["check_ok"],d
    if key=="pre-disconnection fill":
        d=c.tf("18:33:10",new_execs=[ENTRY_L,dict(EXIT_L_STOP,Time="12/18/2026 6:32:01 PM")],
               orders=[dict(STOP_L,State="Filled",Filled="1"),dict(TARGET_L,State="Cancelled")])[1]
        return d.startswith("END PRE_FAULT_CLOSED"),d
    if key=="stale account view":
        view("18:33:10")
        c.tf("18:44:55",rc="9")
    else: view("18:45:05")
    d=c.sr("18:45:15",held="True",rec="True",sig=SIG_L)
    if key=="stale account view": return d=="CONTINUE",d
    assert d.startswith("HOLD D1_OPEN_HANDOFF")
    c.call("18:45:20","hold","failed" if key=="failed HOLD" else "completed","2026-12-19T00:45:19Z")
    for i in range(3): d=c.sr(f"18:45:3{i}",held="True",rec="True",sig=SIG_L,verdicts={"handoff_ack":"FAIL"})
    return d.startswith("END HANDOFF_UNRESOLVED"),d

def supervised(c, case):
    """Run the separate interval reader with only state and tabs fixtures available."""
    root = Path(c.d)
    box = root/"DH"
    c.marker("fault_started", "disconnect" if c.kind=="D1" else "nt_exit", "18:32:00")
    c.marker("fault_ended", "reconnect" if c.kind=="D1" else "nt_restarted", "18:33:10")
    if c.kind=="D1":
        c.marker("cut_start","disconnected","18:32:03")
        c.marker("cut_verified","duration","18:33:04")
    else:
        c.marker("d2_nt_exited","zero","18:32:03")
        c.marker("d2_stopped","stopped","18:32:30")
    req = "2026-12-19T00:45:25Z"
    (root/"hold.request").write_text(req+"\n")
    end = case if case.startswith("D") else "D1_OPEN_HELD"
    st = dict(kind=c.kind,run="R3abc",evening="2026-12-18",phase="POST_FAULT",end=end+": ok",
              post_tf_ok=True,post_open_protected=True,entry=dict(id="900_1",order_id="900",name=SIG_L,
              time=ENTRY_L["Time"],order_time=ENTRY_L["Time"],action="Buy",price=ENTRY_L["Price"],commission="$0.00"),
              exit=None,leg_actions=dict(stop="Sell",target="Sell"),legs=dict(stop="901",target="902"),
              hold=None if c.kind=="D1" and end=="D1_OPEN_UNHELD" else
              dict(code=c.kind+"_OPEN_HANDOFF",state="completed",request_utc=req),
              ack=c.kind=="D1" and end!="D1_OPEN_UNHELD" and case!="pending",shutdown_verified=True,
              fault_valid=True,qualified_outcome=c.kind,check_ok=True,down="2026-12-18T18:32:03",
              fault_started="18:32:00",fault_ended="18:33:10",outage_pair=["2026-12-18T18:32:10","2026-12-18T18:32:17"],
              base_exec_ids=sorted(e["ID"] for e in BASE_EXEC),base_order_ids=sorted("ho%d"%i for i in range(11)))
    Path(c.st).write_text(json.dumps(st))
    if case=="D1_OPEN_HELD":
        # A HOLD requested on a state read is followed by a tabs job *before*
        # the next state read can acknowledge it. Exercise that actual sequence.
        Path(c.st).unlink()
        for marker in ("fault_started","fault_ended","cut_start","cut_verified"):
            (root/(marker+".txt")).unlink()
        ok, detail = c_d1_open_handoff(c,"protected")
        assert ok, detail
        st = c.state()
        req = st["hold"]["request_utc"]
        (root/"hold.request").write_text(req+"\n")
    (root/"handoff.json").write_text(json.dumps(dict(run="R3abc",route="owner",exclusive=True,verified=True,
                                                     authorized_ct="2026-12-18T18:45:50")))
    (root/"history.before.json").write_text('{"manual_ids":{}}')
    (box/"state_read.ps1").write_text("state")
    (box/"runs_check.py").write_text('print("ALL RUNS STOPPED")')
    (box/"guard").write_text('exit 1\n')
    (box/"run.sh").write_text('echo "${1##*/}" >> "$DRILL_TEST_T/jobs"\ncat "$DRILL_TEST_T/sr"\n')
    (box/"job.sh").write_text('''echo "${1##*/}" >> "$DRILL_TEST_T/jobs"
[[ "${1##*/}" = tabs_full_drill.py && "$2" = 300 ]] || exit 9
n=$(grep -cx tabs_full_drill.py "$DRILL_TEST_T/jobs")
cat "$DRILL_TEST_T/tf$n"
''')
    (box/"sleep").write_text('#!/bin/bash\necho "sleep $1" >> "$DRILL_TEST_T/jobs"\n')
    (box/"sleep").chmod(0o700)
    state = sr(held="True", manual="True", rec="True", sig=SIG_L)+"stem.manual=True\n"
    if case=="switch": state=state.replace("files.manual=1","files.manual=0")
    (box/"sr").write_text(state)
    entry = dict(ORDER_BASE,ID="900",Type="Market",Action="Buy",Name=SIG_L,State="Filled",Filled="1",
                 **{"Avg. price":"21000.00"})
    pos, orders = [{}], [entry,dict(STOP_L),dict(TARGET_L)]
    if case=="unprotected": orders.pop(1)
    if case=="unpaired": orders.pop()
    if case=="changed": orders[2]["Limit"]="21019"
    if case=="replaced": orders[1]["ID"]="999"
    if case=="oco": orders[1]["OCO"]="another"
    if case=="unknown": orders.append(dict(FPX_L, State="Cancelled"))
    if case=="second": pos.append({"Instrument":"MES MAR27"})
    if case=="contract": pos=[{"Instrument":"MNQ JUN27"}]
    if case=="quantity": pos=[{"Quantity":"2"}]
    if case=="side": pos=[{"Side":"Short"}]
    first=tf(pos=pos,orders=orders,new_execs=[ENTRY_L],cash=50689.64,ok=case!="incomplete")
    if case=="duplicate grid": first=first.splitlines()[0]+"\n"+first
    if case=="bad account": first=first.replace("'Display name': 'DEMO'","'Display name': 'Other'")
    if case=="old order changed": first=first.replace("'hist'","'other'",1)
    if case=="old price changed": first=first.replace("'Price': '21000.00'","'Price': '21001.00'",1)
    (box/"tf1").write_text(first)
    target = c.kind=="D2"
    win, sibling = (TARGET_L,STOP_L) if target else (STOP_L,TARGET_L)
    fill = dict(EXIT_L_STOP,Time="12/18/2026 7:16:01 PM",ID=win["ID"]+"_1",Name=win["Name"],
                Price="21020.00" if target else "20990.00",**{"Order ID":win["ID"]})
    win = dict(win,State="Filled",Filled="1",**{"Avg. price":fill["Price"]})
    other = dict(sibling,State="Cancelled")
    if case=="working": other["State"]="Working"
    if case=="rejected": other["State"]="Rejected"
    if case=="wrong fill": fill["Order ID"]="999"
    if case=="wrong average": win["Avg. price"]="21001.00"
    final = tf(orders=[entry,win,other],new_execs=[ENTRY_L] if case=="missing fill" else [ENTRY_L,fill])
    (box/"tf2").write_text(final)
    ct = "2026-12-18T19:14:59" if case=="D1_OPEN_UNHELD" else "2026-12-18T19:15:00"
    env = dict(os.environ,DRILL_TEST_MODE="offline", DRILL_TEST_CT=ct,DRILL_TEST_T=str(box),
               DRILL_TEST_MASK=str(Path(HERE)/"stub_mask.py"),DRILL_TEST_GUARD=str(box/"guard"),PATH=str(box)+":"+os.environ["PATH"])
    p=subprocess.run(["bash",str(Path(D)/"bracket_watch.sh"),c.d],env=env,capture_output=True,text=True,timeout=8)
    jobs=(box/"jobs").read_text().splitlines() if (box/"jobs").exists() else []
    assert not (root/"emergency").exists() and c.state()==st and (root/"hold.request").read_text()==req+"\n"
    assert all(j in ("state_read.ps1","tabs_full_drill.py","sleep 15") for j in jobs)
    assert SIG_L not in p.stdout+p.stderr
    if case=="D1_OPEN_HANDOFF":
        return p.returncode!=0 and not jobs and "BRACKET CLOSED" not in p.stdout,jobs
    if case.startswith("D"):
        return (p.returncode==0 and p.stdout.splitlines()[-1]=="BRACKET CLOSED" and "BRACKET INTACT" in p.stdout
                and jobs==["state_read.ps1","tabs_full_drill.py","sleep 15","state_read.ps1","tabs_full_drill.py"]
                and ("DEFER D2" in p.stdout)==(root/"bracket/defer_d2").exists()==(c.kind=="D1" and case!="D1_OPEN_UNHELD")), jobs
    expected = 0 if case in ("pending","switch") else 2 if case in ("working","rejected","wrong fill","wrong average","missing fill") else 1
    return (p.returncode!=0 and "STOP." in p.stdout and "BRACKET CLOSED" not in p.stdout
            and jobs.count("tabs_full_drill.py")==expected),jobs

def continuity(c, change):
    c.arm()
    def view(now, entry=ENTRY_L, orders=(STOP_L,TARGET_L), **kwargs):
        kwargs.setdefault("cash", 50689.64)
        return c.tf(now, pos=[{}], orders=orders, new_execs=[entry], **kwargs)[1]
    view("18:30:10")
    if change.startswith("precision"):
        c.sr("18:30:11.900000", rec="True", sig=SIG_L, bnow2="2026-12-19T00:30:11.6000000Z",
             bnow="2026-12-19T00:30:04.6000000Z")
        view("18:30:12.900000")
        c.sr("18:31:42.800000", rec="True", sig=SIG_L)
        view("18:31:42.800000")
        assert not c.state()["fault_ready"]
        view("18:31:42.900000")
        assert c.state()["fault_ready"]
        if change == "precision future":
            c.sr("18:31:43.200000", rec="True", sig=SIG_L, bnow2="2026-12-19T00:31:43.300000Z")
            return not c.state()["fault_ready"], "accepted future sample"
        return c.state()["bracket_seen"] == "18:30:12.900000", "elapsed interval"
    c.qualify()
    assert c.state()["fault_ready"]
    if change == "authorize cash drift":
        st = c.state()
        st["cash_series"].append(["18:31:46", 50680.00])
        Path(c.st).write_text(json.dumps(st))
        p = subprocess.run([sys.executable,"-IB",EVAL,c.st,c.env,"authorize","R3abc","--now","18:31:47"])
        return p.returncode == 3, "stale debit authorized"
    if change == "READY cash drift":
        view("18:31:46", cash=50690.58)
        st = c.state()
        assert st["entry_cash"] == 50689.64 and not st["fault_ready"] and not st["bracket_seen"]
        view("18:31:48")
        return not c.state()["fault_ready"] and not Path(c.d,"ready_for_fault.txt").exists(), "stale qualification"
    t="18:31:46"
    if change == "missing entry order":
        d=view(t,omit_entry=True)
    elif change == "wrong entry average":
        d=view(t,orders=[dict(entry_order(ENTRY_L), **{"Avg. price":"20999"}),STOP_L,TARGET_L])
    elif change in ("Price","Time","Commission"):
        d=view(t,entry=dict(ENTRY_L, **{change:{"Price":"21001","Time":"12/18/2026 6:30:02 PM","Commission":"$1.00"}[change]}))
    elif change == "history order":
        d=view(t,edit=lambda s:s.replace("'hist'","'other'",1))
    elif change == "history execution":
        d=view(t,edit=lambda s:s.replace("'FPL1'","'other'",1))
    elif change == "missing qualified target":
        d=view(t,orders=[STOP_L])
    elif change == "changed working average":
        d=view(t,orders=[STOP_L,dict(TARGET_L, **{"Avg. price":"1"})])
    else:
        assert c.call("18:32:00","fault_begin") == "CONTINUE"
        if change == "timeout while owned":
            Path(c.d,"pause.request").write_text("R3abc\n")
            d=c.call("18:35:00","tick")
            return d.startswith("END FAULT_UNRESOLVED") and not c.state()["hold"], d
        c.sr("18:32:30",held="True",rec="True",sig=SIG_L)
        assert c.call("18:33:05","fault_end") == "CONTINUE"
        d=view("18:33:20",orders=[STOP_L] if change=="missing post target" else [STOP_L,dict(TARGET_L,State="Accepted")])
    return (d.startswith("HOLD ") and not c.state()["fault_ready"] and
            not Path(c.d,"ready_for_fault.txt").exists() and not c.state()["post_tf_ok"]),d


def bracket_case(c, change):
    sys.path.insert(0, HERE)
    from dec17 import inventory, evidence_lines
    orders, fills = inventory()
    signal, oid, eid = fills[0][7:10]
    entry = dict(ENTRY_L, ID=eid, Name=signal, Price=str(fills[0][4]), **{"Order ID":oid})
    pair = [dict(STOP_L, ID=orders[1][0], OCO=eid, Stop=str(orders[1][9])),
            dict(TARGET_L, ID=orders[2][0], OCO=eid, Limit=str(orders[2][8]))]
    history = ["2026-12-18 18:10:00.000 startup DEMO MNQ MAR27, run=R3abc, stateOk=True"]
    history.extend(line for line in evidence_lines(change) if line[11:19] < "18:31:00")
    if change == "old alias":
        prior = next(line for line in history if "retaining account evidence Stop loss " in line)
        history.insert(0,prior.replace("2026-12-18","2026-12-17"))
    c.arm()
    c.tf("18:30:05",pos=[{}],orders=pair,new_execs=[entry],cash=50689.64)
    assert c.state()["legs"]["stop"] == orders[1][0]
    verdict = c.sr("18:30:15",rec="True",sig=signal,history=history)
    if change == "accepted":
        return verdict == "CONTINUE" and bool(c.state()["health_at"]), "unverified live pair"
    return verdict.startswith("HOLD ORDER"), "unresolved protective alias"


def burst_case(c, change):
    sys.path.insert(0, HERE)
    from dec17 import components
    deltas = components()
    c.arm()
    c.tf("18:30:01", pos=[{}], orders=[STOP_L,TARGET_L], new_execs=[ENTRY_L])
    c.sr("18:30:02", rec="True", sig=SIG_L)
    for i, amount in enumerate(deltas[:4]):
        debit = amount if change!="unexplained" or i!=1 else -.47
        moment = "18:30:02.006" if change=="late" and i==3 else f"18:30:02.00{i}"
        c.tf(moment, pos=[{}], orders=[STOP_L,TARGET_L], new_execs=[ENTRY_L],cash=50690.58+debit)
        assert not c.state()["fault_ready"]
    c.sr("18:31:40",rec="True",sig=SIG_L)
    out, decision = c.tf("18:31:41",pos=[{}],orders=[STOP_L,TARGET_L],new_execs=[ENTRY_L],cash=50689.64)
    if change in ("late","unexplained"):
        return c.state().get("cash_invalid") and not c.state()["fault_ready"], decision
    assert "NOTE READY_FOR_FAULT" in out
    assert c.call("18:32:00","fault_begin") == "CONTINUE"
    if c.kind=="D1":
        c.sr("18:32:30",held="True",rec="True",sig=SIG_L)
    assert c.call("18:33:05","fault_end") == "CONTINUE"
    price = "20989.75"
    close = dict(EXIT_L_STOP,Price=price)
    pair = [dict(STOP_L,State="Filled",Filled="1",**{"Avg. price":price}),dict(TARGET_L,State="Cancelled")]
    for j, delta in enumerate(deltas[4:]):
        balance = 50690.58 + delta
        if j==1 and change=="bad exit":
            balance += .02
        _, decision = c.tf(f"18:33:10.00{j}" if j<4 else "18:33:10.015",
                           orders=pair,new_execs=[ENTRY_L,close],cash=balance)
        if j==1 and change=="bad exit":
            return decision.startswith("HOLD PRE_STATE"),decision
        assert decision=="CONTINUE", decision
    return not c.state().get("cash_invalid") and c.state()["entry_cash"]==50689.64, decision


tests = [("Live bracket "+defect, lambda c,case=defect:bracket_case(c,case), {})
         for defect in ("accepted","old alias","parent","orphan","backdated","missing target")] + [
         (kind+" measured cash "+change, lambda c,change=change:burst_case(c,change), dict(kind=kind))
         for kind in ("D1","D2") for change in ("accepted","late","unexplained","bad exit")] + [
    ("continuity "+k, lambda c,k=k:continuity(c,k), {}) for k in (
    "precision elapsed","precision future","authorize cash drift","READY cash drift",
    "missing entry order","wrong entry average","Price","Time","Commission",
    "history order","history execution","missing qualified target","changed working average",
    "missing post target","changed post target","timeout while owned")] + [
         ("protected handoff "+k, lambda c,k=k:supervised(c,k),
          dict(kind="D2" if k.startswith("D2") else "D1",auto_handoff="no" if k=="D1_OPEN_UNHELD" else "yes"))
         for k in ("D1_OPEN_HELD","D1_OPEN_UNHELD","D1_OPEN_HANDOFF","D2_OPEN_PROTECTED","pending","switch",
                   "old order changed","old price changed","unprotected","unpaired","changed","replaced","oco","unknown","second","contract","quantity",
                   "side","incomplete","duplicate grid","bad account","working","rejected","wrong fill","wrong average","missing fill")] + [
    (k,lambda c,k=k:adverse(c,k),{}) for k in (
    "begin while ARMED","end without begin","interrupted replaced Accepted stop","terminal FPX",
    "unusable read withdraws READY","three outage reads BLIND","no valid outage pair","failed HOLD","ack exhausted",
    "late end","deadline withdraws READY","late exit","stale account view","pre-disconnection fill","blank OCO","replaced filled stop","replacement verdict")] + [
    ("cash-only READY waits for calibrated debit", cash_ready, {}),
    ("cash-only authorization rechecks entry cash, reported fees exempt", cash_authorize, {"kind": "D2"}),
    ("D1 open past deadline -> d1_check PASS -> manual handoff -> END D1_OPEN_HELD", c_d1_open_handoff, {"kind": "D1"}),
    ("D1 protection lost between request and acknowledgment stops handoff",lambda c:c_d1_open_handoff(c,"lost stop"),{}),
    ("D1 bracket filled during cut -> END D1_FLAT without manual HOLD", c_d1_bracket_fill, {"kind": "D1"}),
    ("D1 FPX order after cut -> immediate HOLD FPX_AFTER_FAULT", c_d1_fpx_after_cut_holds, {"kind": "D1"}),
    ("D1 missing stop after reconnect -> immediate HOLD NO_STOP", c_d1_missing_stop_after_reconnect_holds_immediately, {"kind": "D1"}),
    ("D1 cut exceeds FAULT_MAX_SEC -> HOLD FAULT_TIMEOUT", c_d1_fault_timeout, {"kind": "D1"}),
    ("D1 short side (-1) bracket + READY_FOR_FAULT", c_d1_short_side, {"kind": "D1", "side": "-1"}),
    ("Pre-fault natural bracket close -> END PRE_FAULT_CLOSED", c_pre_fault_closed, {"kind": "D1"}),
    ("D2 open protected after restart -> manual switch -> END D2_OPEN_PROTECTED", c_d2_open_protected, {"kind": "D2"}),
    ("D2 bracket filled while NT down -> END D2_FLAT_BRACKET", c_d2_flat_bracket_during_restart, {"kind": "D2"}),
    ("D2 abrupt NT exit (d2_check exit 3) -> END D2_UNRESOLVED", c_d2_abrupt_exit_unresolved, {"kind": "D2"}),
    ("D2 FPX execution after restart -> immediate HOLD FPX_AFTER_FAULT", c_d2_fpx_exec_after_restart, {"kind": "D2"}),
    ("PRE deadline HOLD START + strict one-HOLD-only guarantee", c_pre_deadline_and_single_hold_only, {"kind": "D1"}),
    ("PRE baseline cash mismatch -> HOLD PRE_STATE", c_pre_baseline_mismatch, {"kind": "D1"}),
    ("BLIND after three failed account views", c_blind_three_views, {"kind": "D1"}),
    ("STALE after two stalled audit timestamps in trade", c_stale_audit_two_reads, {"kind": "D1"}),
    ("RUN change detected immediately", c_run_replaced, {"kind": "D1"}),
    ("ORPHAN closing orders without position for 20s", c_orphan_orders, {"kind": "D1"}),
]
if __name__ == "__main__":
    good = sum(1 for nm, fn, kw in tests if run_case(nm, fn, **kw))
    print(f"drill_eval cases {len(tests)}, as intended {good}")
    sys.exit(0 if good == len(tests) else 1)
