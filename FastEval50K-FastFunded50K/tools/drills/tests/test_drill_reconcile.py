#!/usr/bin/env python3
"""Offline tests for the REAL drill_reconcile.py against temporary SQLite DB + stubbed Control Center tabs + FastEval50K folder.
Tests PRE baseline snapshot capture and POST reconciliation (D1 stop-fill, D1 manual owner close with verified fees,
D2 short target-fill, and adverse rejections: FPX order, mutated pre-drill order, non-flat position, cleared recovery marker,
and fee mismatch)."""
import datetime as dt, json, os, shutil, sqlite3, subprocess, sys, tempfile
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import dec17
REC_SRC = Path(D) / "drill_reconcile.py"
ACCT = "DEMO123456"
INSTR = 699839150768377
DAY = "2026-12-19"
RUN_ID = "2" * 32
SIG_L = "FPL1_" + "a" * 32
SIG_S = "FPS1_" + "b" * 32


def ct_to_ticks(s):
    d_ct = dt.datetime.strptime(s, "%Y-%m-%d %H:%M:%S")
    d_utc = d_ct + dt.timedelta(hours=6)
    delta = d_utc - dt.datetime(1, 1, 1)
    return int((delta.days * 86400 + delta.seconds) * 10_000_000)


def ct_to_tab(s):
    d_ct = dt.datetime.strptime(s, "%Y-%m-%d %H:%M:%S")
    return d_ct.strftime("%m/%d/%Y %I:%M:%S %p").lstrip("0").replace("/0", "/")


def make_env(td, *, orders, execs, cash, rec_fields, log_lines, pos=()):
    def change(r,i,v):
        return r[:i]+(v,)+r[i+1:]
    if mutate=="fourth cancelled":
        orders.append(("910004","unrelated",0,1,1,0,1,"",0.,0.,orders[-1][10],INSTR,0.))
    if mutate=="wrong average": orders[-1]=change(orders[-1],12,20979.0)
    if mutate=="prior day fills": execs[-2:]=[change(r,0,r[0]-86400*10000000) for r in execs[-2:]]
    if mutate=="55 commission": execs[-1]=change(execs[-1],5,55.)
    if mutate=="reported fees": execs[-2:]=[change(change(r,5,.90),6,.04) for r in execs[-2:]]
    if mutate=="wrong target":
        execs[-1]=change(execs[-1],4,20981.)
        orders[-1]=change(orders[-1],12,20981.)
        cash-=2.
    if mutate=="blank execution":
        execs[-1]=change(execs[-1],7,"")
    if mutate=="name mismatch": execs[-1]=change(execs[-1],7,"different")
    if mutate=="missing history": orders=orders[:-1]
    if mutate=="daily carry": rec_fields=dict(rec_fields,dayPnl="8")
    docs = Path(td) / "docs"
    (docs / "db").mkdir(parents=True)
    (docs / "FastEval50K").mkdir(parents=True)
    dbp = docs / "db" / "NinjaTrader.sqlite"
    con = sqlite3.connect(str(dbp))
    con.execute("CREATE TABLE Accounts (Id INTEGER PRIMARY KEY, Name TEXT, DisplayName TEXT)")
    con.execute("CREATE TABLE Executions (Id INTEGER PRIMARY KEY, Account INTEGER, Time INTEGER, IsEntry INTEGER, IsExit INTEGER, Quantity INTEGER, Price REAL, Commission REAL, Fee REAL, Name TEXT, OrderId TEXT, ExecutionId TEXT, MarketPosition INTEGER, Instrument INTEGER)")
    con.execute("CREATE TABLE Orders (Id INTEGER PRIMARY KEY, Account INTEGER, OrderId TEXT, Name TEXT, OrderAction INTEGER, OrderType INTEGER, Quantity INTEGER, Filled INTEGER, OrderState INTEGER, Oco TEXT, LimitPrice REAL, StopPrice REAL, Time INTEGER, Instrument INTEGER, AvgFillPrice REAL)")
    con.execute("INSERT INTO Accounts VALUES (1, ?, ?)", (ACCT, ACCT))
    for i, e in enumerate(execs, 1):
        con.execute("INSERT INTO Executions VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (i, 1) + e)
    for i, o in enumerate(orders, 1):
        con.execute("INSERT INTO Orders VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (i, 1) + o)
    con.commit(); con.close()

    rec_order = ["format", "account", "mode", "FundedVersion", "start", "floor", "status", "lastEod",
                 "confirmedProfit", "confirmedDate", "modelProfit", "modelDate", "dayPnl", "dayPnlDate",
                 "recoveryRequired", "pendingSignal", "pendingDate"]
    rec_text = "\n".join(f"{k}={rec_fields[k]}" for k in rec_order) + "\n"
    (docs / "FastEval50K" / f"{ACCT}.txt").write_text(rec_text, encoding="utf-8")
    (docs / "FastEval50K" / f"{ACCT}.log").write_text("\n".join(log_lines) + "\n", encoding="utf-8")

    dbstate = {1: "Cancelled", 2: "Filled", 8: "Rejected"}
    dbact = {0: "Buy", 1: "Buy to cover", 2: "Sell", 3: "Sell short"}
    dbtype = {0: "Limit", 1: "Market", 2: "MIT", 3: "Stop Limit", 4: "Stop Market"}

    def ticks_to_tab(tk):
        d = dt.datetime(1, 1, 1) + dt.timedelta(microseconds=tk // 10) - dt.timedelta(hours=6)
        return d.strftime("%m/%d/%Y %I:%M:%S %p")

    tab_orders = [{
        "ID": str(o[0]), "Account display name": ACCT, "Instrument": "MNQ MAR27", "Action": dbact[o[2]],
        "Type": dbtype[o[3]], "Quantity": str(o[4]), "Filled": str(o[5]), "State": dbstate[o[6]],
        "Name": o[1], "OCO": o[7], "Limit": f"{o[8]:.2f}" if o[8] else "0", "Stop": f"{o[9]:.2f}" if o[9] else "0",
        "Avg. price": f"{o[12]:.6f}" if o[12] else "0", "Time": ticks_to_tab(o[10]),
    } for o in orders]
    tab_execs = [{
        "ID": str(e[9]), "Order ID": str(e[8]), "Account display name": ACCT, "Instrument": "MNQ MAR27",
        "Action": "Buy" if e[10] == 0 else "Sell", "Price": f"{e[4]:.2f}", "Quantity": str(e[3]),
        "Name": e[7], "E/X": "Entry" if e[1] == 1 else "Exit", "Commission": f"${e[5] + e[6]:.2f}",
        "Time": ticks_to_tab(e[0]),
    } for e in execs]
    view = {
        "Orders": {"count": len(tab_orders), "other": 0, "rows": tab_orders},
        "Executions": {"count": len(tab_execs), "other": 0, "rows": tab_execs},
        "Positions": {"count": len(pos), "other": 0, "rows": list(pos)},
        "Accounts": {"count": 1, "other": 0, "rows": [{"": "Connected", "Display name": ACCT, "Connection": "Simulation", "Cash value": f"${cash:,.2f}"}]},
    }
    vp = Path(td) / "view.json"
    vp.write_text(json.dumps(view), encoding="utf-8")
    return docs, vp


def run_rec(td, docs, vp, *, mode, day=DAY, run_id=RUN_ID, drill="18:30", kind="D1", side="1", vrt="-1", pre_json="{}", evidence=None, entry_cash="50689.64"):
    if mutate=="daily carry": pre_json=json.dumps(dict(json.loads(pre_json),dayPnl="8"))
    text = REC_SRC.read_text(encoding="utf-8")
    if "# INCLUDE OBSERVATIONS" in text:
        text=text.replace("# INCLUDE OBSERVATIONS",(REC_SRC.parent/"observations.py").read_text())
        base="91" if side=="-1" else "90"
        h=dict(run=RUN_ID,exclusive=True,verified=True,route="owner",order_id="900004",execution_id="900004_1",authorized_ct="2026-12-18T18:46:01")
        ev=dict(begin="2026-12-18T18:32:00",down="2026-12-18T18:32:05",end="2026-12-18T18:33:06",latest="18:33:00",
                entry=base+"0001_1",legs=dict(stop=base+"0002",target=base+"0003"),handoff=h)
        ev.update(cash_series=[["18:30:10",50690.58],["18:30:20",50689.64],["18:31:55",50689.64]],
                  entry_seen="18:30:10",exit_seen=None)
        if mutate=="intervening cash reversal":
            ev["cash_series"].insert(2,["18:31:20",50690.58])
        if mutate=="missing cash series": ev["cash_series"]=[]
        if mutate=="wrong protective IDs": ev["legs"]["stop"]="123456"
        if mutate=="missing manual evidence": ev["handoff"]={}
        if evidence: ev.update(evidence)
        text=text.replace("EVIDENCE = {}","EVIDENCE = "+repr(ev))
        if mutate!="missing manual evidence": text=text.replace("MANUAL_IDS = {}","MANUAL_IDS = {'900004':'900004_1'}")
        text=text.replace('CASH_ONLY = "__CASH_ONLY__"', "CASH_ONLY = "+repr("-1" if mutate=="reported fees" else "0.94"))
    rep = {
        'MODE = "__MODE__"': f"MODE = {mode!r}",
        'DAY = "__DAY__"': f"DAY = {day!r}",
        'ENTRY_CASH = "__ENTRY_CASH__"': f"ENTRY_CASH = {entry_cash!r}" if mutate!="wrong entry debit" else "ENTRY_CASH = '50689.00'",
        'RUN = "__RUN__"': f"RUN = {run_id!r}",
        'DRILL = "__DRILL__"': f"DRILL = {drill!r}",
        'DRILL_KIND = "__DRILL_KIND__"': f"DRILL_KIND = {kind!r}",
        'DRILL_SIDE = "__DRILL_SIDE__"': f"DRILL_SIDE = {side!r}",
        'VERIFIED_RT = "__VERIFIED_RT__"': f"VERIFIED_RT = {vrt!r}",
        "PRE_BASELINE = r'''__PRE_BASELINE__'''": f"PRE_BASELINE = {pre_json!r}",
    }
    for k, v in rep.items():
        assert k in text, k
        text = text.replace(k, v, 1)
    sp = Path(td) / f"rec_{mode}.py"
    sp.write_text(text, encoding="utf-8")
    env = dict(os.environ, DRILL_TEST_DOCS=str(docs), DRILL_TEST_VIEW_JSON=str(vp))
    r = subprocess.run([sys.executable, "-I", str(sp)], capture_output=True, text=True, env=env)
    return r.returncode, r.stdout + r.stderr


mutate=""
# Build the real frozen history using the reviewed constants, without importing any box UI dependencies.
namespace={}
src=REC_SRC.read_text()
exec(src[src.index("BASE_INSTRUMENT ="):src.index("KEYS17 =")],namespace)
PRE_ORDERS=[(oid,*o,namespace["BASE_ORDER_EXTRA"][oid][0],INSTR,namespace["BASE_ORDER_EXTRA"][oid][1])
            for oid,o in namespace["BASE_ORDER_TERMS"].items()]
PRE_EXECS=[(namespace["BASE_EXEC_EXTRA"][eid][0],*e[:4],0.,0.,*e[4:6],eid,e[6],INSTR)
           for eid,e in namespace["BASE_EXEC_TERMS"].items()]
PRE_REC = {
    "format": "9", "account": ACCT, "mode": "evaluation", "FundedVersion": "10",
    "start": "50565.08", "floor": "-1874.5", "status": "", "lastEod": DAY,
    "confirmedProfit": "125.5", "confirmedDate": DAY, "modelProfit": "120", "modelDate": DAY,
    "dayPnl": "0", "dayPnlDate": DAY, "recoveryRequired": "0", "pendingSignal": "", "pendingDate": "",
}


def d1_log(sig=SIG_L, side="1", extra=()):
    return [
        f"2026-12-18 18:10:00.100 Simulation drills enabled on {ACCT} at 18:30 Chicago, DrillOnly=True",
        f"2026-12-18 18:10:00.500 startup {ACCT} MNQ 03-27, run={RUN_ID}, stateOk=True, orders and prices connected=True, flat=True, recovery required=False ",
        f"2026-12-18 18:30:00.100 recovery marker installed for {sig}, entry cutoff CT {DAY}T15:30:00",
        f"2026-12-18 18:30:00.200 submitting drill entry {sig} side {side} qty 1 stop 40 target 80 ticks, CT deadline 2026-12-18T18:40:00, live",
        "2026-12-18 18:30:01.100 drill deadline CT 2026-12-18T18:40:01",
        "2026-12-18 18:32:00.100 HOLD: connection lost, orders Disconnected, prices Disconnected, reconcile orders, fills, positions and cash manually before restart (no new entries until restart)",
        "2026-12-18 18:32:00.105 connection update Status=Disconnected, PriceStatus=Disconnected, PreviousStatus=Connected, PreviousPriceStatus=Connected, live Status=Disconnected, live PriceStatus=Disconnected, deferred=False",
        "2026-12-18 18:32:16.100 additional safety fault: protection unverified for 15 seconds with open exposure, check closing orders and connection",
        "2026-12-18 18:33:05.100 connection update Status=Connected, PriceStatus=Connected, PreviousStatus=Disconnected, PreviousPriceStatus=Disconnected, live Status=Connected, live PriceStatus=Connected, deferred=False",
        "2026-12-18 18:33:08.100 reconnect 1, new order callback=False, position callback=False, changed cash=False, matching views=True, manual reconciliation required",
        "2026-12-18 18:40:02.000 exit wanted: scheduled CT deadline 2026-12-18T18:40:01",
        "2026-12-18 18:40:02.001 exit (scheduled CT deadline 2026-12-18T18:40:01) waiting for ownership or platform recovery",
    ] + list(extra) + [
        f"2026-12-18 18:46:00.500 watchdog stopped, recovery required=True {sig}, stateOk=True, validated=True, run={RUN_ID}",
    ]


def d2_log(sig=SIG_S, side="-1"):
    return [
        f"2026-12-18 18:10:00.100 Simulation drills enabled on {ACCT} at 18:30 Chicago, DrillOnly=True",
        f"2026-12-18 18:10:00.500 startup {ACCT} MNQ 03-27, run={RUN_ID}, stateOk=True, orders and prices connected=True, flat=True, recovery required=False ",
        f"2026-12-18 18:30:00.100 recovery marker installed for {sig}, entry cutoff CT {DAY}T15:30:00",
        f"2026-12-18 18:30:00.200 submitting drill entry {sig} side {side} qty 1 stop 40 target 80 ticks, CT deadline 2026-12-18T18:40:00, live",
        f"2026-12-18 18:32:05.000 watchdog stopped, recovery required=True {sig}, stateOk=True, validated=True, run={RUN_ID}",
    ]


def capture_pre():
    td = tempfile.mkdtemp(prefix="rec_pre_")
    try:
        docs, vp = make_env(td, orders=PRE_ORDERS, execs=PRE_EXECS, cash=50690.58, rec_fields=PRE_REC, log_lines=[])
        rc, out = run_rec(td, docs, vp, mode="PRE")
        assert rc==0 and "RESULT: RECONCILED" in out and ACCT not in out, [x[:70] for x in out.splitlines() if x.startswith(("FAIL","RESULT"))]
        bj = [l[len("BASELINE_JSON: "):] for l in out.splitlines() if l.startswith("BASELINE_JSON: ")][0]
        return bj
    finally:
        shutil.rmtree(td, ignore_errors=True)


PRE_JSON = capture_pre()
results = []


def test(name, fn):
    td = tempfile.mkdtemp(prefix="rec_t_")
    try:
        ok, detail = fn(td)
        print(("ok  " if ok else "FAIL"), name, "" if ok else "reconciliation assertion failed")
        results.append(ok)
    except Exception as e:
        print("FAIL", name, type(e).__name__)
        results.append(False)
    finally:
        shutil.rmtree(td, ignore_errors=True)


def t_pre_ok(td):
    s = json.loads(PRE_JSON)
    return s["cash"] == 50690.58 and len(s["exec_ids"]) == 5 and len(s["order_ids"]) == 9, s


def t_d1_stop_unverified(td):
    orders = PRE_ORDERS + [
        ("900001", SIG_L, 0, 1, 1, 1, 2, "", 0.0, 0.0, ct_to_ticks("2026-12-18 18:30:01"), INSTR, 21000.0),
        ("900002", "Stop loss", 2, 4, 1, 1, 2, "900001_1", 0.0, 20990.0, ct_to_ticks("2026-12-18 18:32:40"), INSTR, 20990.0),
        ("900003", "Profit target", 2, 0, 1, 0, 1, "900001_1", 21020.0, 0.0, ct_to_ticks("2026-12-18 18:32:40"), INSTR, 0.0),
    ]
    execs = PRE_EXECS + [
        (ct_to_ticks("2026-12-18 18:30:01"), 1, 0, 1, 21000.0, 0.0, 0.0, SIG_L, "900001", "900001_1", 0, INSTR),
        (ct_to_ticks("2026-12-18 18:32:40"), 0, 1, 1, 20990.0, 0.0, 0.0, "Stop loss", "900002", "900002_1", 1, INSTR),
    ]
    rec = dict(PRE_REC, status="RECOVERY", recoveryRequired="1", pendingSignal=SIG_L, pendingDate=DAY)
    docs, vp = make_env(td, orders=orders, execs=execs, cash=50668.70, rec_fields=rec, log_lines=d1_log())
    rc, out = run_rec(td, docs, vp, mode="POST", kind="D1", side="1", vrt="-1", pre_json=PRE_JSON)
    return rc != 0 and "POSTING UNVERIFIED" in out and ACCT not in out, (rc, out[-300:])


def t_d1_owner_manual_close_verified_fees(td, submission=(), reason=None):
    orders = PRE_ORDERS + [
        ("900001", SIG_L, 0, 1, 1, 1, 2, "", 0.0, 0.0, ct_to_ticks("2026-12-18 18:30:01"), INSTR, 21000.0),
        ("900002", "Stop loss", 2, 4, 1, 0, 1, "900001_1", 0.0, 20990.0, ct_to_ticks("2026-12-18 18:46:10"), INSTR, 0.0),
        ("900003", "Profit target", 2, 0, 1, 0, 1, "900001_1", 21020.0, 0.0, ct_to_ticks("2026-12-18 18:46:10"), INSTR, 0.0),
        ("900004", "", 2, 1, 1, 1, 2, "", 0.0, 0.0, ct_to_ticks("2026-12-18 18:46:10"), INSTR, 21005.0),
    ]
    execs = PRE_EXECS + [
        (ct_to_ticks("2026-12-18 18:30:01"), 1, 0, 1, 21000.0, 0.0, 0.0, SIG_L, "900001", "900001_1", 0, INSTR),
        (ct_to_ticks("2026-12-18 18:46:10"), 0, 1, 1, 21005.0, 0.0, 0.0, "", "900004", "900004_1", 1, INSTR),
    ]
    rec = dict(PRE_REC, status="RECOVERY", recoveryRequired="1", pendingSignal=SIG_L, pendingDate=DAY)
    log = d1_log()
    log[4:4] = submission
    docs, vp = make_env(td, orders=orders, execs=execs, cash=50698.70, rec_fields=rec, log_lines=log)
    rc, out = run_rec(td, docs, vp, mode="POST", kind="D1", side="1", vrt="1.88", pre_json=PRE_JSON)
    if reason:
        return rc == 1 and "FAIL " + reason in out, rc
    if mutate=="missing manual evidence": return rc!=0,rc
    return rc == 0 and "RESULT: RECONCILED" in out and "fee_check_ok=True" in out, (rc, out[-300:])


def t_d2_short_target_fill(td):
    orders = PRE_ORDERS + [
        ("910001", SIG_S, 3, 1, 1, 1, 2, "", 0.0, 0.0, ct_to_ticks("2026-12-18 18:30:01"), INSTR, 21000.0),
        ("910002", "Stop loss", 1, 4, 1, 0, 1, "910001_1", 0.0, 21010.0, ct_to_ticks("2026-12-18 18:33:10"), INSTR, 0.0),
        ("910003", "Profit target", 1, 0, 1, 1, 2, "910001_1", 20980.0, 0.0, ct_to_ticks("2026-12-18 18:33:10"), INSTR, 20980.0),
    ]
    execs = PRE_EXECS + [
        (ct_to_ticks("2026-12-18 18:30:01"), 1, 0, 1, 21000.0, 0.0, 0.0, SIG_S, "910001", "910001_1", 1, INSTR),
        (ct_to_ticks("2026-12-18 18:33:10"), 0, 1, 1, 20980.0, 0.0, 0.0, "Profit target", "910003", "910003_1", 0, INSTR),
    ]
    rec = dict(PRE_REC, status="RECOVERY", recoveryRequired="1", pendingSignal=SIG_S, pendingDate=DAY)
    docs, vp = make_env(td, orders=orders, execs=execs, cash=50728.70, rec_fields=rec, log_lines=d2_log())
    rc, out = run_rec(td, docs, vp, mode="POST", kind="D2", side="-1", vrt="1.88", pre_json=PRE_JSON)
    if mutate=="daily carry": return rc==0 and "new_dayPnl 46.00" in out,rc
    if mutate and mutate!="reported fees": return rc!=0 and "RESULT: RECONCILED" not in out,rc
    return rc == 0 and "RESULT: RECONCILED" in out and "gross 40.00" in out and "fee_check_ok=True" in out, (rc, out[-300:])


def t_reject_fpx_order_in_d1(td):
    orders = PRE_ORDERS + [
        ("900001", SIG_L, 0, 1, 1, 1, 2, "", 0.0, 0.0, ct_to_ticks("2026-12-18 18:30:01"), INSTR, 21000.0),
        ("900002", "Stop loss", 2, 4, 1, 0, 1, "900001_1", 0.0, 20990.0, ct_to_ticks("2026-12-18 18:40:01"), INSTR, 0.0),
        ("900003", "Profit target", 2, 0, 1, 0, 1, "900001_1", 21020.0, 0.0, ct_to_ticks("2026-12-18 18:40:01"), INSTR, 0.0),
        ("900005", "FPX1_" + SIG_L, 2, 1, 1, 1, 2, "", 0.0, 0.0, ct_to_ticks("2026-12-18 18:40:01"), INSTR, 21005.0),
    ]
    execs = PRE_EXECS + [
        (ct_to_ticks("2026-12-18 18:30:01"), 1, 0, 1, 21000.0, 0.0, 0.0, SIG_L, "900001", "900001_1", 0, INSTR),
        (ct_to_ticks("2026-12-18 18:40:01"), 0, 1, 1, 21005.0, 0.0, 0.0, "FPX1_" + SIG_L, "900005", "900005_1", 1, INSTR),
    ]
    rec = dict(PRE_REC, status="RECOVERY", recoveryRequired="1", pendingSignal=SIG_L, pendingDate=DAY)
    docs, vp = make_env(td, orders=orders, execs=execs, cash=50698.70, rec_fields=rec, log_lines=d1_log())
    rc, out = run_rec(td, docs, vp, mode="POST", kind="D1", side="1", vrt="1.88", pre_json=PRE_JSON)
    return rc == 1 and "zero FPX orders in database" in out, (rc, out[-250:])


def t_reject_mutated_pre_order(td):
    mut_pre = [
        ("747786120007", "FPL1", 0, 1, 2, 2, 2, "", 0.0, 0.0, ct_to_ticks("2026-12-17 18:30:01"), INSTR, 21001.0),  # mutated avg
        *PRE_ORDERS[1:],
    ]
    orders = mut_pre + [
        ("900001", SIG_L, 0, 1, 1, 1, 2, "", 0.0, 0.0, ct_to_ticks("2026-12-18 18:30:01"), INSTR, 21000.0),
        ("900002", "Stop loss", 2, 4, 1, 1, 2, "900001_1", 0.0, 20990.0, ct_to_ticks("2026-12-18 18:32:40"), INSTR, 20990.0),
        ("900003", "Profit target", 2, 0, 1, 0, 1, "900001_1", 21020.0, 0.0, ct_to_ticks("2026-12-18 18:32:40"), INSTR, 0.0),
    ]
    execs = PRE_EXECS + [
        (ct_to_ticks("2026-12-18 18:30:01"), 1, 0, 1, 21000.0, 0.0, 0.0, SIG_L, "900001", "900001_1", 0, INSTR),
        (ct_to_ticks("2026-12-18 18:32:40"), 0, 1, 1, 20990.0, 0.0, 0.0, "Stop loss", "900002", "900002_1", 1, INSTR),
    ]
    rec = dict(PRE_REC, status="RECOVERY", recoveryRequired="1", pendingSignal=SIG_L, pendingDate=DAY)
    docs, vp = make_env(td, orders=orders, execs=execs, cash=50668.70, rec_fields=rec, log_lines=d1_log())
    rc, out = run_rec(td, docs, vp, mode="POST", kind="D1", side="1", vrt="-1", pre_json=PRE_JSON)
    return rc == 1 and "pre-drill order 747786120007 unchanged" in out, (rc, out[-250:])


def t_reject_cleared_marker(td):
    orders = PRE_ORDERS + [
        ("900001", SIG_L, 0, 1, 1, 1, 2, "", 0.0, 0.0, ct_to_ticks("2026-12-18 18:30:01"), INSTR, 21000.0),
        ("900002", "Stop loss", 2, 4, 1, 1, 2, "900001_1", 0.0, 20990.0, ct_to_ticks("2026-12-18 18:32:40"), INSTR, 20990.0),
        ("900003", "Profit target", 2, 0, 1, 0, 1, "900001_1", 21020.0, 0.0, ct_to_ticks("2026-12-18 18:32:40"), INSTR, 0.0),
    ]
    execs = PRE_EXECS + [
        (ct_to_ticks("2026-12-18 18:30:01"), 1, 0, 1, 21000.0, 0.0, 0.0, SIG_L, "900001", "900001_1", 0, INSTR),
        (ct_to_ticks("2026-12-18 18:32:40"), 0, 1, 1, 20990.0, 0.0, 0.0, "Stop loss", "900002", "900002_1", 1, INSTR),
    ]
    docs, vp = make_env(td, orders=orders, execs=execs, cash=50668.70, rec_fields=PRE_REC, log_lines=d1_log())
    rc, out = run_rec(td, docs, vp, mode="POST", kind="D1", side="1", vrt="-1", pre_json=PRE_JSON)
    return rc == 1 and "drill marker retained" in out, (rc, out[-250:])


def t_reject_nonflat_position(td):
    orders = PRE_ORDERS + [
        ("900001", SIG_L, 0, 1, 1, 1, 2, "", 0.0, 0.0, ct_to_ticks("2026-12-18 18:30:01"), INSTR, 21000.0),
        ("900002", "Stop loss", 2, 4, 1, 1, 2, "900001_1", 0.0, 20990.0, ct_to_ticks("2026-12-18 18:32:40"), INSTR, 20990.0),
        ("900003", "Profit target", 2, 0, 1, 0, 1, "900001_1", 21020.0, 0.0, ct_to_ticks("2026-12-18 18:32:40"), INSTR, 0.0),
    ]
    execs = PRE_EXECS + [
        (ct_to_ticks("2026-12-18 18:30:01"), 1, 0, 1, 21000.0, 0.0, 0.0, SIG_L, "900001", "900001_1", 0, INSTR),
        (ct_to_ticks("2026-12-18 18:32:40"), 0, 1, 1, 20990.0, 0.0, 0.0, "Stop loss", "900002", "900002_1", 1, INSTR),
    ]
    rec = dict(PRE_REC, status="RECOVERY", recoveryRequired="1", pendingSignal=SIG_L, pendingDate=DAY)
    pos = [{"Account display name": ACCT, "Instrument": "MNQ MAR27", "Side": "Long", "Quantity": "1"}]
    docs, vp = make_env(td, orders=orders, execs=execs, cash=50668.70, rec_fields=rec, log_lines=d1_log(), pos=pos)
    rc, out = run_rec(td, docs, vp, mode="POST", kind="D1", side="1", vrt="-1", pre_json=PRE_JSON)
    return rc == 1 and "no DEMO position" in out, (rc, out[-250:])


def t_reject_verified_fee_mismatch(td):
    orders = PRE_ORDERS + [
        ("900001", SIG_L, 0, 1, 1, 1, 2, "", 0.0, 0.0, ct_to_ticks("2026-12-18 18:30:01"), INSTR, 21000.0),
        ("900002", "Stop loss", 2, 4, 1, 1, 2, "900001_1", 0.0, 20990.0, ct_to_ticks("2026-12-18 18:32:40"), INSTR, 20990.0),
        ("900003", "Profit target", 2, 0, 1, 0, 1, "900001_1", 21020.0, 0.0, ct_to_ticks("2026-12-18 18:32:40"), INSTR, 0.0),
    ]
    execs = PRE_EXECS + [
        (ct_to_ticks("2026-12-18 18:30:01"), 1, 0, 1, 21000.0, 0.0, 0.0, SIG_L, "900001", "900001_1", 0, INSTR),
        (ct_to_ticks("2026-12-18 18:32:40"), 0, 1, 1, 20990.0, 0.0, 0.0, "Stop loss", "900002", "900002_1", 1, INSTR),
    ]
    rec = dict(PRE_REC, status="RECOVERY", recoveryRequired="1", pendingSignal=SIG_L, pendingDate=DAY)
    docs, vp = make_env(td, orders=orders, execs=execs, cash=50665.00, rec_fields=rec, log_lines=d1_log())  # charges 5.58 != 1.88
    rc, out = run_rec(td, docs, vp, mode="POST", kind="D1", side="1", vrt="1.88", pre_json=PRE_JSON)
    return rc == 1 and "fee_check_ok=False" in out, (rc, out[-250:])


for nm, fn in [
    ("PRE captures dynamic post-ordinary-session baseline JSON cleanly", t_pre_ok),
    ("POST unverified posting stays unresolved", t_d1_stop_unverified),
    ("POST D1 owner manual close (blank order name) + verified fees -> RECONCILED", t_d1_owner_manual_close_verified_fees),
    ("POST D2 short target-fill + verified fees -> RECONCILED", t_d2_short_target_fill),
    ("POST rejects FPX order in D1", t_reject_fpx_order_in_d1),
    ("POST rejects mutated pre-drill historical order", t_reject_mutated_pre_order),
    ("POST rejects cleared recovery marker", t_reject_cleared_marker),
    ("POST rejects non-flat position", t_reject_nonflat_position),
    ("POST rejects verified fee mismatch", t_reject_verified_fee_mismatch),
]:
    test(nm, fn)

def measured_post(td, variant):
    orders, fills = dec17.inventory()
    before = dict(json.loads(PRE_JSON), cash=50565.08, confirmedProfit="0", floor="-2000",modelProfit="0")
    log = d1_log(fills[0][7])
    log.extend(dec17.evidence_lines(variant))
    raw = dec17.shifted_events()
    if variant in ("late raw", "boundary"):
        start_time = raw[0].rsplit(" ",1)[1]
        fraction = int(start_time[-8:-1])+50000+int(variant=="late raw")
        raw[3] = raw[3].replace(start_time, start_time[:-8]+f"{fraction:07d}Z")
    elif variant == "raw extra":
        raw.append(raw[-1])
    elif variant == "raw value":
        raw[6] = raw[6].replace("50563.59","50563.58")
    log = sorted(log+raw, key=lambda line:line[:23])
    # Move the measured fills together with their protective orders. Preserve
    # the relative provider times, including the subsecond exit and cancellation.
    shifted_orders = [(*row[:10],row[10]+(86400+147*int(i>0))*10_000_000,*row[11:]) for i,row in enumerate(orders)]
    shifted_fills = [(row[0]+(86400+147*i)*10_000_000,*row[1:]) for i,row in enumerate(fills)]
    rec = dict(PRE_REC, status="RECOVERY", recoveryRequired="1", pendingSignal=fills[0][7], pendingDate=DAY,
               floor="-2000",confirmedProfit="0",modelProfit="0")
    docs, vp = make_env(td, orders=PRE_ORDERS+shifted_orders, execs=PRE_EXECS+shifted_fills,
                        cash=50542.70, rec_fields=rec, log_lines=log)
    series = [["18:30:02",50564.14],["18:31:45",50564.14],["18:33:12",50542.70]]
    if variant == "bad sample":
        series.insert(1,["18:31:10",50563.80])
    if variant == "split samples":
        series = [[f"18:30:01.23{i}",50565.08+delta] for i,delta in enumerate(dec17.components()[:4])] + series
    override = dict(entry=fills[0][9], legs=dict(stop=orders[1][0],target=orders[2][0]),
                    entry_seen=series[0][0],exit_seen=series[-1][0],cash_series=series)
    rc, report = run_rec(td,docs,vp,mode="POST",vrt="1.88",pre_json=json.dumps(before),
                         evidence=override,entry_cash="50564.14")
    if variant in ("accepted", "boundary", "missing oco", "no return", "split samples"):
        return rc == 0 and "fee_check_ok=True" in report and "new_confirmedProfit -22.38" in report, rc
    reason = "fee_check_ok=False" if variant in ("bad sample","late raw","raw extra","raw value") else "FAIL inconsistent bracket evidence"
    if variant == "orphan":
        reason = "FAIL unpaired order evidence"
    return rc == 1 and reason in report and "REPLACEMENT_JSON:" not in report, rc


for variant in ("accepted","no return","split samples","boundary","bad sample","late raw","raw extra","raw value",
                "missing oco","parent","side","quantity","stop","limit","oco","provider","ambiguous","wrong name",
                "reused","duplicate","late","early","filled","state","missing target","numeric","uppercase","execution",
                "db","filled callback","orphan","backdated","execution parent","unknown status"):
    test("D1 measured cash and bracket "+variant, lambda td: measured_post(td,variant))

temp = "ab19" * 8
post_return = [
    f"2026-12-18 18:30:00.217 entry return {SIG_L} {temp}",
    f"2026-12-18 18:30:00.220 retaining account evidence {SIG_L} {temp} Initialized filled 0",
    f"2026-12-18 18:30:00.320 order 900001 {SIG_L} () Buy Submitted qty 1 filled 0 stop 0 limit 0 error NoError  OCO  at 2026-12-18T18:30:00.3200000",
]
test("POST preserves an entry null return", lambda td: t_d1_owner_manual_close_verified_fees(
    td, [post_return[0].replace(temp, "null")]))
test("POST accepts a confirmed temporary entry ID", lambda td: t_d1_owner_manual_close_verified_fees(td, post_return))
test("POST requires a later callback for temporary ID", lambda td: t_d1_owner_manual_close_verified_fees(
    td, post_return[:2], "temporary ID missing later final order"))


def pre_missing(td):
    docs,vp=make_env(td,orders=PRE_ORDERS,execs=PRE_EXECS,cash=50690.58,rec_fields=PRE_REC,log_lines=[])
    rc,_=run_rec(td,docs,vp,mode="PRE")
    return rc!=0,rc
for mutate in ("intervening cash reversal","missing cash series","fourth cancelled","wrong average","prior day fills","55 commission","wrong target","wrong protective IDs",
               "wrong entry debit","reported fees","name mismatch","blank execution","missing manual evidence","daily carry","missing history"):
    test(mutate,pre_missing if mutate=="missing history" else t_d1_owner_manual_close_verified_fees if mutate=="missing manual evidence" else t_d2_short_target_fill)
def installed(td):
    d=Path(td)
    rec={k:v for k,v in PRE_REC.items() if k!="account"}
    (d/"replacement.json").write_text(json.dumps(rec))
    def accepted(fields,matched=True):
        state=d/"installed.state"
        state.write_text("records=1\nrecmeta.lines=17\nrecmeta.accountLines=1\nrecmeta.accountMatchesStem="+str(matched)+"\n"+
                         "".join(f"rec.{k}={v}\n" for k,v in fields.items()))
        return subprocess.run([sys.executable,"-I","-B",str(REC_SRC.parent/"baseline.py"),td,"verify",str(state)],
                              capture_output=True).returncode==0
    return (accepted(rec) and not accepted(rec,False) and
            not any(accepted({**rec,k:"invalid"}) for k in rec)),None

def validators(td):
    import re,time
    for src in (REC_SRC,REC_SRC.parent/"tabs_full_drill.py"):
        text=src.read_text()
        ns=dict(re=re,time=time,Unresolved=ValueError,MODE="POST")
        code=text[text.index("ACTIONS ="):text.index("def account_view()")]
        exec(code.replace("MANUAL_IDS = {}",'MANUAL_IDS = {"900004":"900004_1"}'),ns)
        fill={"Account display name":"DEMO","ID":"900004_1","Order ID":"900004","Instrument":"MNQ MAR27","Action":"Sell",
              "Price":"21000","Commission":"$0.00","Quantity":"1","Time":"12/18/2026 6:47:05 PM","E/X":"Exit","Name":""}
        ns["_fields"]("Executions",fill)
        for change in ({"ID":"900004_2"},{"E/X":"Entry"}):
            try: ns["_fields"]("Executions",{**fill,**change})
            except ValueError: continue
            return False,None
    return True,None

test("both UI validators allow only identified blank manual exit",validators)

def stage(td, tool, oid="", ids=None, emergency=True):
    root = Path(td)
    if emergency:
        (root/"emergency").touch()
    if ids is None:
        ids = {"900004": "900004_1"}
    (root/"history.before.json").write_text(json.dumps({"manual_ids": ids}))
    return subprocess.run([sys.executable, "-I", "-B", str(Path(D)/"stage_exposure.py"), td, tool, oid],
                          capture_output=True)

def staged_validator(td, tool):
    import re, time
    oid = "900005" if tool == "order_cancel_any.py" else ""
    path = Path(td)/tool
    p = stage(td, tool, oid)
    assert p.returncode == 0 and not p.stdout and not p.stderr and not (path.stat().st_mode & 0o077)
    text = path.read_text()
    compile(text, tool, "exec")
    assert stage(td, tool, oid).returncode != 0 and path.read_text() == text
    if oid:
        assert text.startswith("# timeout=300\n") and "__ORDER_ID__" not in text
    else:
        assert text.startswith("# timeout=240\n") and 'return 3' in text and 'return 2' in text
        assert 'MODE = "' + ("DRYRUN" if "dryrun" in tool else "CLOSE") + '"' in text
    ns = dict(re=re, time=time, Unresolved=ValueError)
    exec(text[text.index("ACTIONS ="):text.index("def account_view()")], ns)
    common = {"Account display name":"DEMO", "Instrument":"MNQ MAR27", "Action":"Sell", "Name":"",
              "Quantity":"1", "Time":"12/18/2026 6:47:05 PM"}
    order = dict(common, ID="900004", Type="Market", State="Filled", Filled="1", **{"Avg. price":"21000"})
    fill = dict(common, ID="900004_1", Price="21000", Commission="$0.00", **{"Order ID":"900004", "E/X":"Exit"})
    ns["_fields"]("Orders", order)
    ns["_fields"]("Executions", fill)
    for name, row in (("Orders", dict(order, ID="900005")), ("Executions", dict(fill, ID="900004_2")),
                      ("Executions", {**fill, "E/X":"Entry"}), ("Executions", {**fill, "Order ID":"900005"})):
        try: ns["_fields"](name, row)
        except ValueError: continue
        return False, None
    return True, None

def staged_cancel(td):
    # Exercise the staged run() only with an in-memory grid. Intercept the click before any polling.
    from unittest.mock import Mock
    import re
    name = "order_cancel_any.py"
    assert stage(td, name, "900005").returncode == 0
    text = (Path(td)/name).read_text()
    class Click(BaseException): pass
    for initial, final, allowed in (("MNQ MAR27","MNQ MAR27",True), ("MNQ 03-27","MNQ 03-27",True),
                                    ("MES MAR27","MES MAR27",False), ("MNQ 06-27","MNQ 06-27",False),
                                    ("MNQ MAR27","MES MAR27",False)):
        row = {"Account display name":"DEMO","ID":"900005","Instrument":initial,"State":"Working"}
        cols = [*row,"Cancel"]
        grid, nt, gui, button = Mock(), Mock(), Mock(), Mock()
        nt.control_center.return_value.descendants.return_value = [grid]
        gui.GetWindowRect.return_value = (0, 0, 1, 1)
        hdr = grid.iface_table.GetCurrentColumnHeaders.return_value
        hdr.Length = len(cols)
        hdr.GetElement.side_effect = cols.__getitem__
        cell = Mock()
        cell.descendants.return_value = [button]
        grid.iface_grid.GetItem.side_effect = lambda i,j: cell if cols[j]=="Cancel" else dict(row,Instrument=final)[cols[j]]
        button.iface_invoke.Invoke.side_effect = Click
        ns = dict(re=re, time=Mock(), ntui=nt, win32gui=gui, Unresolved=ValueError, ACCOUNT="DEMO",
                  TERMINAL={"Cancelled","Filled","Rejected"}, read_tab=lambda *_: {"rows":[row]},
                  label=str, text_of=str, W=lambda item:item, locate=lambda *_: [(0,row)], print=Mock())
        exec(next(l for l in text.splitlines() if l.startswith("ORDER_ID = ")), ns)
        exec(text[text.index("SHOW = "):text.index("def locate(")] + text[text.index("def run()"):text.index("if __name__")], ns)
        try: ns["run"]()
        except (ValueError, Click): pass
        assert button.iface_invoke.Invoke.call_count == int(allowed)
    return True, None

def bad_stage(td):
    tool = "order_cancel_any.py"
    # Require a working renderer first. A missing program cannot pass negative cases.
    assert stage(td, "pos_close_dryrun.py").returncode == 0
    (Path(td)/"emergency").unlink()
    assert stage(td, tool, "900005", emergency=False).returncode != 0
    for oid, ids in (("x", {}), ("", {}), ("900005", {"900004":"900005_1"}), ("900005", {"1":"1_1"})):
        assert stage(td, tool, oid, ids).returncode != 0 and not (Path(td)/tool).exists()
    return stage(td, tool, "900005", {}).returncode == 0, None

for tool in ("order_cancel_any.py", "pos_close_dryrun.py", "pos_close_close.py"):
    test("private staged " + tool + " accepts only archived blank closes", lambda td: staged_validator(td,tool))
test("staged cancel checks MNQ before selection and at the click", staged_cancel)
test("stage refuses missing emergency and malformed order or history", bad_stage)
test("installed record verifies all 17 fields",installed)
sys.path.insert(0, HERE)
import monday_cases
monday_cases.run(test, json.loads(PRE_JSON), PRE_REC)
print(f"drill_reconcile cases {len(results)}, as intended {sum(results)}")
sys.exit(0 if all(results) else 1)
