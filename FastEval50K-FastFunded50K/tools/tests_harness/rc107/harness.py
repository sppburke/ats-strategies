"""Local in-memory harness for demo_reconcile2.py (R107 2.3/2.5-2.10): a synthetic NinjaTrader database, record and log in a temp
HOME, the account view stubbed from the database (as the tabs show it), time.sleep a no-op. Usage: harness.py (runs all cases)."""
import os, re, sqlite3, sys, types, tempfile, shutil, io, contextlib
from datetime import datetime, timedelta
SRC = "/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/rehearsal/demo_reconcile2.py"
ACC = "DEMO7654321"; DAY = "2026-12-16"; RUN = "0f1e2d3c4b5a69788796a5b4c3d2e1f0"; SIG = "FPL1_" + "ab" * 16
P = 25900.25   # entry price
def ticks(ct_str):   # CT "YYYY-mm-dd HH:MM:SS.fff" -> UTC .NET ticks
    t = datetime.strptime(ct_str, "%Y-%m-%d %H:%M:%S.%f") + timedelta(hours=6)
    return int((t - datetime(1, 1, 1)).total_seconds() * 10**7)
def load_constants():
    g = {}
    src = open(SRC).read()
    i = src.index("BASE_INSTRUMENT"); j = src.index("KEYS17")
    exec(src[i:j], g)
    return g
C = load_constants()
def base_rows():
    od, ex = [], []
    for oid, (name, act, typ, q, f, st, oco, lim, stp) in C["BASE_ORDER_TERMS"].items():
        t, avg = C["BASE_ORDER_EXTRA"][oid]
        od.append(dict(OrderId=oid, Name=name, OrderAction=act, OrderType=typ, Quantity=q, Filled=f, OrderState=st, Oco=oco, LimitPrice=lim, StopPrice=stp, Time=t, Instrument=C["BASE_INSTRUMENT"], AvgFillPrice=avg))
    for eid, (ie, ix, q, pr, name, oid, mp) in C["BASE_EXEC_TERMS"].items():
        t, com, fee = C["BASE_EXEC_EXTRA"][eid]
        ex.append(dict(Time=t, IsEntry=ie, IsExit=ix, Quantity=q, Price=pr, Commission=com, Fee=fee, Name=name, OrderId=oid, ExecutionId=eid, MarketPosition=mp, Instrument=C["BASE_INSTRUMENT"]))
    return od, ex
def cal_rows(closer="target", entry_t="2026-12-15 18:30:01.000", exit_t="2026-12-15 18:34:00.000", prot_t=None, entry_order_t=None):
    od, ex = [], []
    E1 = "747786120101_1"
    od.append(dict(OrderId="747786120101", Name=SIG, OrderAction=0, OrderType=1, Quantity=1, Filled=1, OrderState=2, Oco="", LimitPrice=0.0, StopPrice=0.0, Time=ticks(entry_order_t or entry_t), Instrument=C["BASE_INSTRUMENT"], AvgFillPrice=P))
    ex.append(dict(Time=ticks(entry_t), IsEntry=1, IsExit=0, Quantity=1, Price=P, Commission=0.0, Fee=0.0, Name=SIG, OrderId="747786120101", ExecutionId=E1, MarketPosition=0, Instrument=C["BASE_INSTRUMENT"]))
    pt = ticks(prot_t or exit_t)
    xp = {"target": P + 20, "stop": P - 10, "fpx": P + 3.5}[closer]
    od.append(dict(OrderId="747786120104", Name="Stop loss", OrderAction=2, OrderType=4, Quantity=1, Filled=1 if closer == "stop" else 0, OrderState=2 if closer == "stop" else 1, Oco=E1, LimitPrice=0.0, StopPrice=P - 10, Time=pt, Instrument=C["BASE_INSTRUMENT"], AvgFillPrice=xp if closer == "stop" else 0.0))
    od.append(dict(OrderId="747786120107", Name="Profit target", OrderAction=2, OrderType=0, Quantity=1, Filled=1 if closer == "target" else 0, OrderState=2 if closer == "target" else 1, Oco=E1, LimitPrice=P + 20, StopPrice=0.0, Time=pt, Instrument=C["BASE_INSTRUMENT"], AvgFillPrice=xp if closer == "target" else 0.0))
    if closer == "fpx":
        od.append(dict(OrderId="747786120110", Name="FPX1_" + SIG, OrderAction=2, OrderType=1, Quantity=1, Filled=1, OrderState=2, Oco="", LimitPrice=0.0, StopPrice=0.0, Time=ticks(exit_t), Instrument=C["BASE_INSTRUMENT"], AvgFillPrice=xp))
    xo = {"target": "747786120107", "stop": "747786120104", "fpx": "747786120110"}[closer]
    xn = {"target": "Profit target", "stop": "Stop loss", "fpx": "FPX1_" + SIG}[closer]
    ex.append(dict(Time=ticks(exit_t), IsEntry=0, IsExit=1, Quantity=1, Price=xp, Commission=0.0, Fee=0.0, Name=xn, OrderId=xo, ExecutionId=xo + "_1", MarketPosition=1, Instrument=C["BASE_INSTRUMENT"]))
    return od, ex, xp, xn
def log_lines(closer_name="Profit target", xp=P + 20, shift=None, fpx_returned=None, extra=(), drop=(), exit_hms="18:34:00.000", xo="747786120107", cash_gross=None, cutoff="2026-12-16T15:30:00", entry_ret="747786120101", xlines_extra=()):
    def ts(hms): return "2026-12-15 " + (shift.get(hms, hms) if shift else hms)
    gross = (xp - P) * 2
    eh = exit_hms; e2 = eh[:6] + "%06.3f" % (float(eh[6:]) + 0.1)
    L = ["2026-12-15 17:40:00.000 watchdog stopped, recovery required=False , stateOk=True, validated=True, run=r2",
         ts("18:10:00.100") + " Simulation drills enabled on %s at 18:30 Chicago, DrillOnly=True" % ACC,
         ts("18:10:00.150") + " session close enabled=True, seconds=30, tick=0.25, point value=2, fees per micro=unknown, first fill requires reconciliation",
         ts("18:10:00.200") + " FastPass50K v30, module 4e30931a-0000-4000-8000-123456789abc, Calculate=OnBarClose",
         ts("18:10:00.300") + " startup %s MNQ 03-27, run=%s, stateOk=True, orders and prices connected=True, flat=True, recovery required=False " % (ACC, RUN),
         ts("18:10:00.500") + " watchdog started, heartbeat C:\\x\\%s.txt.heartbeat, run=%s" % (ACC, RUN),
         ts("18:30:00.010") + " recovery marker installed for %s, entry cutoff CT %s" % (SIG, cutoff),
         ts("18:30:00.020") + " submitting drill entry %s side 1 qty 1 stop 40 target 80 ticks, CT deadline 2026-12-15T18:40:00, cash 50565.08, model 0.00, room 2000.00" % SIG,
         ts("18:30:00.900") + " entry return %s %s" % (SIG, entry_ret),
         ts("18:30:01.050") + " execution 747786120101_1 order 747786120101 %s Buy qty 1 price %s signal  at 2026-12-15T18:30:01.0000000 commission 0" % (SIG, repr(P))]
    if fpx_returned: L.append(ts("18:40:00.100") + " FPX1_%s returned order %s" % (SIG, fpx_returned))
    cg = gross if cash_gross is None else cash_gross
    L += [ts(e2) + " execution %s_1 order %s %s Sell qty 1 price %s signal %s at 2026-12-15T%s0000 commission 0" % (xo, xo, closer_name, repr(xp), SIG, eh)]
    L += list(xlines_extra)
    L += [ts(e2[:9] + "200") + " cash expected NaN from 50565.08, gross %.2f, modeled net %.2f, execution fees 0, execution sequence 2" % (cg, cg - 2),
          ts(e2[:9] + "201") + " HOLD: commission unverified, reconcile calibration trade and cash manually (no new entries until restart)",
          ts(e2[:9] + "202") + " realized model 2026-12-16 %.2f" % (gross - 2),
          ts(e2[:9] + "203") + " closed long 1 micros, %s -> %s (%s), model %.2f, daily %.2f on 2026-12-16" % (repr(P), repr(xp), closer_name, gross - 2, gross - 2)]
    L += list(extra)
    L += [ts("18:50:00.000") + " watchdog stopped, recovery required=True %s, stateOk=True, validated=True, run=%s" % (SIG, RUN)]
    return [l for l in L if not any(d in l for d in drop)]
def record(clean=False):
    r = {"format": "9", "account": ACC, "mode": "evaluation", "FundedVersion": "10", "start": "50565.08", "floor": "-2000", "status": "" if clean else "RECOVERY",
         "lastEod": DAY, "confirmedProfit": "0", "confirmedDate": DAY, "modelProfit": "0", "modelDate": DAY, "dayPnl": "0", "dayPnlDate": DAY,
         "recoveryRequired": "0" if clean else "1", "pendingSignal": "" if clean else SIG, "pendingDate": "" if clean else DAY}
    return "\n".join("%s=%s" % kv for kv in r.items()) + "\n"
def build_home(od, ex, rec_text, log, log_stem=ACC):
    home = tempfile.mkdtemp(prefix="rc107_")
    docs = os.path.join(home, "Documents", "NinjaTrader 8"); os.makedirs(os.path.join(docs, "db")); os.makedirs(os.path.join(docs, "FastPass50K"))
    con = sqlite3.connect(os.path.join(docs, "db", "NinjaTrader.sqlite"))
    con.execute("CREATE TABLE Accounts (Id INTEGER, Name TEXT, DisplayName TEXT)")
    con.execute("INSERT INTO Accounts VALUES (7, ?, ?)", (ACC, ACC)); con.execute("INSERT INTO Accounts VALUES (8, 'Sim101', 'Sim101')")
    con.execute("CREATE TABLE Orders (Id INTEGER PRIMARY KEY, Account INTEGER, OrderId TEXT, Name TEXT, OrderAction INTEGER, OrderType INTEGER, Quantity INTEGER, Filled INTEGER, OrderState INTEGER, Oco TEXT, LimitPrice REAL, StopPrice REAL, Time INTEGER, Instrument INTEGER, AvgFillPrice REAL)")
    con.execute("CREATE TABLE Executions (Id INTEGER PRIMARY KEY, Account INTEGER, Time INTEGER, IsEntry INTEGER, IsExit INTEGER, Quantity INTEGER, Price REAL, Commission REAL, Fee REAL, Name TEXT, OrderId TEXT, ExecutionId TEXT, MarketPosition INTEGER, Instrument INTEGER)")
    for o in od: con.execute("INSERT INTO Orders (Account, OrderId, Name, OrderAction, OrderType, Quantity, Filled, OrderState, Oco, LimitPrice, StopPrice, Time, Instrument, AvgFillPrice) VALUES (7,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                             (o["OrderId"], o["Name"], o["OrderAction"], o["OrderType"], o["Quantity"], o["Filled"], o["OrderState"], o["Oco"], o["LimitPrice"], o["StopPrice"], o["Time"], o["Instrument"], o["AvgFillPrice"]))
    for e in ex: con.execute("INSERT INTO Executions (Account, Time, IsEntry, IsExit, Quantity, Price, Commission, Fee, Name, OrderId, ExecutionId, MarketPosition, Instrument) VALUES (7,?,?,?,?,?,?,?,?,?,?,?,?)",
                             (e["Time"], e["IsEntry"], e["IsExit"], e["Quantity"], e["Price"], e["Commission"], e["Fee"], e["Name"], e["OrderId"], e["ExecutionId"], e["MarketPosition"], e["Instrument"]))
    con.commit(); con.close()
    open(os.path.join(docs, "FastPass50K", ACC + ".txt"), "w").write(rec_text)
    open(os.path.join(docs, "FastPass50K", log_stem + ".log"), "w").write("\n".join(log) + "\n")
    return home
ACT = {0: "Buy", 2: "Sell"}; TYP = {0: "Limit", 1: "Market", 4: "Stop Market"}; STATE = {1: "Cancelled", 2: "Filled"}
def tabtime(t):
    d = datetime(1, 1, 1) + timedelta(microseconds=t // 10) - timedelta(hours=6)
    return d.strftime("%m/%d/%Y ") + str(int(d.strftime("%I"))) + d.strftime(":%M:%S %p")
def fmt(x): return "0" if not x else ("%.2f" % x if abs(x * 100 - round(x * 100)) < 1e-9 else repr(x))
def view_from(od, ex, cash, positions=(), tab_override=None):
    O = [{"Instrument": "MNQ MAR27", "Action": ACT[o["OrderAction"]], "Type": TYP[o["OrderType"]], "Quantity": str(o["Quantity"]), "Limit": fmt(o["LimitPrice"]),
          "Stop": fmt(o["StopPrice"]), "State": STATE[o["OrderState"]], "Filled": str(o["Filled"]), "Avg. price": fmt(o["AvgFillPrice"] or 0), "Name": o["Name"],
          "Strategy": "" if o["OrderId"] == "747786120089" else "FastPass50K", "OCO": o["Oco"], "ID": o["OrderId"], "Time": tabtime(o["Time"]), "Account display name": ACC} for o in od]
    X = [{"Instrument": "MNQ MAR27", "Action": "Buy" if e["MarketPosition"] == 0 else "Sell", "Quantity": str(e["Quantity"]), "Price": "%.2f" % e["Price"], "Time": tabtime(e["Time"]),
          "ID": e["ExecutionId"], "E/X": "Entry" if e["IsEntry"] else "Exit", "Position": "-", "Order ID": e["OrderId"], "Name": e["Name"],
          "Commission": "$%.2f" % ((e["Commission"] or 0) + (e["Fee"] or 0)), "Account display name": ACC} for e in ex]
    if tab_override: tab_override(O, X)
    return {"Orders": {"rows": O}, "Positions": {"rows": list(positions)}, "Executions": {"rows": X},
            "Accounts": {"rows": [{"": "Connected", "Display name": ACC, "Connection": "Simulation", "Cash value": "$" + format(cash, ",.2f")}]}}
def run_case(name, mode, od, ex, rec_text, log, cash, want, entry_cash="50564.14", log_stem=ACC, positions=(), tab_override=None, show=False):
    home = build_home(od, ex, rec_text, log, log_stem)
    src = open(SRC).read().replace('MODE = "__MODE__"', 'MODE = "%s"' % mode).replace('DAY = "__DAY__"', 'DAY = "%s"' % (DAY if mode != "ACCOUNT" else "")) \
        .replace('ENTRY_CASH = "__ENTRY_CASH__"', 'ENTRY_CASH = "%s"' % entry_cash).replace('RUN = "__RUN__"', 'RUN = "%s"' % RUN)
    for m in ("ntui", "win32gui", "pywinauto", "pywinauto.controls", "pywinauto.controls.uiawrapper", "pywinauto.uia_element_info"):
        sys.modules[m] = types.ModuleType(m)
    sys.modules["pywinauto.controls.uiawrapper"].UIAWrapper = object; sys.modules["pywinauto.uia_element_info"].UIAElementInfo = object
    old_home = os.environ.get("HOME"); os.environ["HOME"] = home
    out = io.StringIO(); real_stdout = sys.stdout
    try:
        g = {"__name__": "rc_case"}
        with contextlib.redirect_stdout(out):
            exec(compile(src, "demo_reconcile2.py", "exec"), g)
            g["account_view"] = lambda: view_from(od, ex, cash, positions, tab_override)
            g["time"].sleep = lambda s: None
            try: rc = g["run"]()
            except g["Unresolved"] as e: print("RESULT: UNRESOLVED:", e); rc = 2
    finally:
        sys.stdout = real_stdout
        if old_home is not None: os.environ["HOME"] = old_home
        shutil.rmtree(home, ignore_errors=True)
    text = out.getvalue()
    res = [l for l in text.splitlines() if l.startswith("RESULT")]
    got = "RECONCILED" if res and res[-1] == "RESULT: RECONCILED" else ("UNRESOLVED" if res and "UNRESOLVED" in res[-1] else "NOT")
    fails = [l[5:100] for l in text.splitlines() if l.startswith("FAIL")]
    print(("ok   " if got == want else "BAD  ") + "%-64s want %-10s got %-10s %s" % (name, want, got, fails[:2] if got != "RECONCILED" else ""))
    if show: print(text)
    return got == want
if __name__ == "__main__":
    A = []
    bod, bex = base_rows()
    cash_flat = 50565.08
    A.append(run_case("ACCOUNT on the baseline", "ACCOUNT", bod, bex, "account=v3style\n", ["old v3 line"], cash_flat, "RECONCILED"))
    A.append(run_case("FLAT on the baseline with a clean record", "FLAT", bod, bex, record(clean=True), ["x"], cash_flat, "RECONCILED"))
    bex_null = [dict(e) for e in bex]; bex_null[0]["Commission"] = None
    A.append(run_case("R107 2.7: NULL database commission (FLAT)", "FLAT", bod, bex_null, record(clean=True), ["x"], cash_flat, "NOT"))
    for closer in ("target", "stop", "fpx"):
        xt = "18:40:00.500" if closer == "fpx" else "18:34:00.000"
        od, ex, xp, xn = cal_rows(closer, exit_t="2026-12-15 " + xt)
        cash = round(50565.08 + (xp - P) * 2 - 1.88, 2)
        xo = {"target": "747786120107", "stop": "747786120104", "fpx": "747786120110"}[closer]
        log = log_lines(xn, xp, fpx_returned="747786120110" if closer == "fpx" else None, exit_hms=xt, xo=xo)
        A.append(run_case("CAL %s close (good)" % closer, "CAL", bod + od, bex + ex, record(), log, cash, "RECONCILED"))
    od, ex, xp, xn = cal_rows("target"); cash = round(50565.08 + 40 - 1.88, 2); good_log = log_lines(xn, xp)
    sh = {"18:30:00.010": "18:15:00.010", "18:30:00.020": "18:15:00.020"}
    od2, ex2, _, _ = cal_rows("target", entry_t="2026-12-15 18:15:01.000", exit_t="2026-12-15 18:19:00.000")
    A.append(run_case("R107 2.8: whole trade shifted to 18:15, authorisation 18:30", "CAL", bod + od2, bex + ex2, record(), log_lines(xn, xp, shift=sh), cash, "NOT"))
    od3, ex3, _, _ = cal_rows("target", prot_t="2026-12-15 18:29:00.000")
    A.append(run_case("R107 2.8: protective updates before the entry", "CAL", bod + od3, bex + ex3, record(), good_log, cash, "NOT"))
    od4, ex4, _, _ = cal_rows("target", entry_order_t="2026-12-15 18:30:59.000")
    A.append(run_case("R107 2.8: entry order time 58 s after its fill", "CAL", bod + od4, bex + ex4, record(), good_log, cash, "NOT"))
    A.append(run_case("R107 2.8: log books Stop loss at another price", "CAL", bod + od, bex + ex, record(), log_lines("Stop loss", P - 10), cash, "NOT"))
    A.append(run_case("R107 2.8: log without the close and the HOLD", "CAL", bod + od, bex + ex, record(), log_lines(xn, xp, drop=(" closed long", " HOLD: ")), cash, "NOT"))
    A.append(run_case("R107 2.9: uncertain FPX of another signal", "CAL", bod + od, bex + ex, record(), log_lines(xn, xp, extra=["2026-12-15 18:35:00.000 FPX1_FPL9_%s submission uncertain: x" % ("cd" * 16)]), cash, "NOT"))
    A.append(run_case("R107 2.9: additional safety fault after the close", "CAL", bod + od, bex + ex, record(), log_lines(xn, xp, extra=["2026-12-15 18:45:00.000 additional safety fault: late"]), cash, "NOT"))
    A.append(run_case("R107 2.9: returned null for the signal", "CAL", bod + od, bex + ex, record(), log_lines(xn, xp, extra=["2026-12-15 18:33:59.000 FPX1_%s returned null, requires terminal acknowledgement and executions" % SIG]), cash, "NOT"))
    A.append(run_case("R107 2.5: the log of another DEMO stem", "CAL", bod + od, bex + ex, record(), good_log, cash, "NOT", log_stem="DEMO1111111"))
    od5 = [dict(o) for o in od]; od5[1]["AvgFillPrice"] = P - 10   # cancelled zero-fill stop with an average
    A.append(run_case("R107 2.6: zero-fill stop with an average (database side)", "CAL", bod + od5, bex + ex, record(), good_log, cash, "NOT"))
    od6, ex6 = od[:1] + od[1:3], ex[:1]   # one-sided: entry only, protective orders still Working is not representable: keep them cancelled
    A.append(run_case("one-sided evidence (entry, no exit): evaluated, not reconciled", "CAL", bod + od6, bex + ex6, record(), good_log, cash, "NOT"))
    ex7 = [dict(e) for e in ex]; ex7[0]["Commission"] = 1.0; ex7[1]["Commission"] = -1.0
    A.append(run_case("R107 2.10: offsetting commissions (no POSTING CONSISTENT ever)", "CAL", bod + od, bex + ex7, record(), good_log, cash, "RECONCILED", show=True))
    # ---- R109 2.8-2.10 cases ----
    A.append(run_case("R109 2.8: 18:31 cutoff (not the session cutoff)", "CAL", bod + od, bex + ex, record(), log_lines(xn, xp, cutoff="2026-12-15T18:31:00"), cash, "NOT"))
    A.append(run_case("R109 2.9: close booked at 18:30:02, exit at 18:34", "CAL", bod + od, bex + ex, record(),
                      [l.replace("2026-12-15 18:34:00.203 closed", "2026-12-15 18:30:02.000 closed") for l in good_log], cash, "NOT"))
    A.append(run_case("R109 2.9: cash line gross -10, actual +40", "CAL", bod + od, bex + ex, record(), log_lines(xn, xp, cash_gross=-10.0), cash, "NOT"))
    A.append(run_case("R109 2.9: an unrelated execution line", "CAL", bod + od, bex + ex, record(),
                      log_lines(xn, xp, xlines_extra=["2026-12-15 18:35:00.000 execution 747786120999_1 order 747786120999 Profit target Sell qty 1 price 25920.25 signal %s at 2026-12-15T18:35:00.0000000 commission 0" % SIG]), cash, "NOT"))
    A.append(run_case("R109 2.9: contradictory entry return ID", "CAL", bod + od, bex + ex, record(), log_lines(xn, xp, entry_ret="747786120555"), cash, "NOT"))
    odF, exF, xpF, xnF = cal_rows("fpx", exit_t="2026-12-15 18:40:00.500")
    dup = [dict(o) for o in odF if o["Name"].startswith("FPX")]
    extra_orders = []
    for k, oid in enumerate(("747786120113", "747786120116")):
        o2 = dict(dup[0]); o2["OrderId"] = oid; o2["Filled"] = 0; o2["OrderState"] = 1; o2["AvgFillPrice"] = 0.0; extra_orders.append(o2)
    three = log_lines(xnF, xpF, fpx_returned="747786120110", exit_hms="18:40:00.500", xo="747786120110",
                      extra=["2026-12-15 18:40:01.000 FPX1_%s returned order 747786120113" % SIG, "2026-12-15 18:40:02.000 FPX1_%s returned order 747786120116" % SIG])
    A.append(run_case("R109 2.10: three FPX orders with one attempt name", "CAL", bod + odF + extra_orders, bex + exF, record(), three, round(50565.08 + (xpF - P) * 2 - 1.88, 2), "NOT"))
    A.append(run_case("R109 2.10: FPX outcome without its returned ID", "CAL", bod + odF, bex + exF, record(),
                      log_lines(xnF, xpF, fpx_returned="747786120110", exit_hms="18:40:00.500", xo="747786120110", extra=["2026-12-15 18:40:03.000 FPX2_%s returned order" % SIG]), round(50565.08 + (xpF - P) * 2 - 1.88, 2), "NOT"))
    early = [l.replace("2026-12-15 18:40:00.100 FPX1_", "2026-12-15 18:29:00.100 FPX1_") for l in log_lines(xnF, xpF, fpx_returned="747786120110", exit_hms="18:40:00.500", xo="747786120110")]
    A.append(run_case("R109 2.10: FPX return before the reservation", "CAL", bod + odF, bex + exF, record(), early, round(50565.08 + (xpF - P) * 2 - 1.88, 2), "NOT"))
    print("cases %d, as intended %d" % (len(A), sum(A)))
