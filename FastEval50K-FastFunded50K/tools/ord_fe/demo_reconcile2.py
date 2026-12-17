# timeout=300
# Ordinary version of the approved read-only reconciliation. The controller fills
# SETTINGS and embeds the shared grammar, time rules and running-state evaluator.
SETTINGS = __SETTINGS__
MODE, DAY = SETTINGS["mode"], SETTINGS["day"]
# R105 7.9: frozen baseline contract, times (UTC ticks), fees and averages from the database (15 Dec 12:5x read-only probe).
BASE_INSTRUMENT = 699839150768377
BASE_EXEC_EXTRA = {"747786120007_1": (639329143209730000, 0.0, 0.0), "747786120007_2": (639329143209730000, 0.0, 0.0), "747786120007_3": (639329143209730000, 0.0, 0.0),
                   "747786120048_1": (639329418001790000, 0.0, 0.0), "747786120048_2": (639329418001790000, 0.0, 0.0)}
BASE_ORDER_EXTRA = {"747786120007": (639329143209730000, 26435.222222222), "747786120048": (639329418001790000, 26467.555555556),
                    "747786120030": (639329418004700000, 0.0), "747786120033": (639329418005010000, 0.0), "747786120036": (639329418005020000, 0.0),
                    "747786120039": (639329418005020000, 0.0), "747786120042": (639329418005020000, 0.0), "747786120045": (639329418005020000, 0.0),
                    "747786120089": (639329469726590000, 0.0)}
BASE_CASH = 50565.08
# R104 7.9: the accepted baseline (15 Dec 08:34 reconciliation + the 09:55 manual order): (Name, OrderAction, OrderType, Quantity, Filled,
# OrderState, Oco, LimitPrice, StopPrice) per order and (IsEntry, IsExit, Quantity, Price, Name, OrderId, MarketPosition) per execution.
BASE_ORDER_TERMS = {
    "747786120007": ("FPL1", 0, 1, 9, 9, 2, "", 0.0, 0.0), "747786120048": ("FPX", 2, 1, 9, 9, 2, "", 0.0, 0.0),
    "747786120030": ("Stop loss", 2, 4, 3, 0, 1, "747786120007_1", 0.0, 26326.25), "747786120033": ("Profit target", 2, 0, 3, 0, 1, "747786120007_1", 26602.75, 0.0),
    "747786120036": ("Stop loss", 2, 4, 4, 0, 1, "747786120007_2", 0.0, 26326.5), "747786120039": ("Profit target", 2, 0, 4, 0, 1, "747786120007_2", 26603.0, 0.0),
    "747786120042": ("Stop loss", 2, 4, 2, 0, 1, "747786120007_3", 0.0, 26326.75), "747786120045": ("Profit target", 2, 0, 2, 0, 1, "747786120007_3", 26603.25, 0.0),
    "747786120089": ("", 0, 0, 1, 0, 1, "", 25957.0, 0.0)}
BASE_EXEC_TERMS = {
    "747786120007_1": (1, 0, 3, 26435.0, "FPL1", "747786120007", 0), "747786120007_2": (1, 0, 4, 26435.25, "FPL1", "747786120007", 0),
    "747786120007_3": (1, 0, 2, 26435.5, "FPL1", "747786120007", 0), "747786120048_1": (0, 1, 1, 26468.0, "FPX", "747786120048", 1),
    "747786120048_2": (0, 1, 8, 26467.5, "FPX", "747786120048", 1)}
BASE_EXEC = {"747786120007_1", "747786120007_2", "747786120007_3", "747786120048_1", "747786120048_2"}
BASE_ORDERS = {"747786120007", "747786120030", "747786120033", "747786120036", "747786120039", "747786120042", "747786120045",
               "747786120048", "747786120089"}
KEYS17 = ["format", "account", "mode", "FundedVersion", "start", "floor", "status", "lastEod", "confirmedProfit", "confirmedDate", "modelProfit",
          "modelDate", "dayPnl", "dayPnlDate", "recoveryRequired", "pendingSignal", "pendingDate"]
import os, re, sqlite3, sys, time

from pathlib import Path
DOCS = Path(os.path.expanduser("~")) / "Documents" / "NinjaTrader 8"
DB = (DOCS / "db" / "NinjaTrader.sqlite").resolve().as_uri() + "?mode=ro"
def _demo():
    con = sqlite3.connect(DB, uri=True, timeout=2)
    rows = [r for r in con.execute("SELECT Id, Name, DisplayName FROM Accounts") if re.fullmatch(r"DEMO\d+", r[1] or "")]
    con.close()
    if len(rows) != 1 or rows[0][1] != rows[0][2]:
        sys.exit("STOP: exactly one demo account with an unchanged display name expected")
    return rows[0][0], rows[0][1]
AID, ACCOUNT = _demo()
class _Mask:
    def __init__(self, f): self._f = f
    def write(self, x): return self._f.write(re.sub(r"DEMO\d+", "DEMO", x.replace(ACCOUNT, "DEMO")) if isinstance(x, str) else x)
    def flush(self): return self._f.flush()
    def __getattr__(self, n): return getattr(self._f, n)
sys.stdout = _Mask(sys.stdout); sys.stderr = _Mask(sys.stderr)
sys.path.insert(0, r"C:\ats")
# ---- hardened complete account view (R101 9.5); identical in tabs_full.py and demo_reconcile2.py ----
import ntui, win32gui
from pywinauto.controls.uiawrapper import UIAWrapper
from pywinauto.uia_element_info import UIAElementInfo
TERMINAL = {"Cancelled", "Filled", "Rejected"}
REQ = {"Orders": ("Instrument", "Action", "Type", "Quantity", "Limit", "Stop", "State", "Filled", "Name", "Strategy", "ID", "Account display name"),
       "Positions": ("Instrument", "Side", "Quantity", "Account display name"),
       "Executions": ("Instrument", "Action", "Quantity", "Price", "ID", "Order ID", "Account display name"),
       "Accounts": ("Connection", "Display name", "Cash value")}
KEY = {"Orders": "ID", "Executions": "ID", "Positions": "Instrument", "Accounts": "Display name"}
# R102 7.8: every material field is read twice and must agree (not only the identity column).
MATERIAL = {"Orders": ("ID", "Account display name", "Instrument", "Action", "Type", "Quantity", "Limit", "Stop", "State", "Filled", "Name", "OCO", "Avg. price", "Time"),
            "Executions": ("ID", "Order ID", "Account display name", "Instrument", "Action", "Price", "Quantity", "Name", "E/X", "Commission", "Time"),
            "Positions": ("Account display name", "Instrument", "Side", "Quantity"),
            "Accounts": ("", "Display name", "Connection", "Cash value")}
ACCT = {"Orders": "Account display name", "Positions": "Account display name", "Executions": "Account display name", "Accounts": "Display name"}
class Unresolved(RuntimeError): pass
def label(e): return e.element_info.name or ""
W = lambda e: UIAWrapper(UIAElementInfo(e))
def text_of(cell):
    names = [label(c) for c in cell.descendants(control_type="Text") if label(c)]
    if not names and label(cell) not in ("", "DataGridCell", "Custom"): names = [label(cell)]
    return " ".join(dict.fromkeys(names))
def _scan(native, sc, count, cols, only=None):   # only: a tuple of column names
    rows = {}
    for pct in range(0, 101, 10):
        if sc.CurrentVerticallyScrollable: sc.SetScrollPercent(-1, pct); time.sleep(0.6)
        if native.CurrentRowCount != count: raise Unresolved("row count changed during the scan")
        for i in range(count):
            if i in rows: continue
            try: rows[i] = {c: text_of(W(native.GetItem(i, j))) for j, c in enumerate(cols) if only is None or c in only}
            except Exception: continue
        if len(rows) == count or not sc.CurrentVerticallyScrollable: break
    if sc.CurrentVerticallyScrollable: sc.SetScrollPercent(-1, 0); time.sleep(0.4)
    if len(rows) != count: raise Unresolved("incomplete scan: %d of %d rows" % (len(rows), count))
    return rows
def read_tab(cc, name):
    tab = [t for t in cc.descendants(control_type="TabItem") if label(t).split(" (")[0].split(" -")[0] == name]
    if len(tab) != 1: raise Unresolved(name + " tab missing or ambiguous")
    tab[0].select(); time.sleep(1.0)
    g = [g for g in cc.descendants(control_type="DataGrid") if g.is_visible()]
    if len(g) != 1: raise Unresolved(name + " grid missing or ambiguous")
    g = g[0]; native = g.iface_grid; hdr = g.iface_table.GetCurrentColumnHeaders()
    cols = [label(W(hdr.GetElement(i))) for i in range(hdr.Length)]
    if len(cols) != native.CurrentColumnCount: raise Unresolved(name + " header and column counts differ")
    bad = [c for c in set(REQ[name]) | set(MATERIAL[name]) if cols.count(c) != 1]   # R104 7.8: every compared column exactly once
    if bad: raise Unresolved(name + " required columns missing or ambiguous: %r" % bad)
    count = native.CurrentRowCount; sc = g.iface_scroll
    rows = _scan(native, sc, count, cols)
    if name == "Accounts" and cols.count("") != 1: raise Unresolved("Accounts status column missing or ambiguous")
    again = _scan(native, sc, count, cols, only=MATERIAL[name])
    changed = [i + 1 for i in rows if any(again[i].get(c) != rows[i].get(c) for c in MATERIAL[name])]
    if changed: raise Unresolved(name + " rows changed between two reads: %r" % changed[:6])
    for i, r in rows.items():   # R109 2.7: blank or padded account fields are unreadable, before any row is filtered by account
        a_ = r[ACCT[name]] or ""
        if not a_.strip() or a_ != a_.strip(): raise Unresolved(name + " row %d has no readable account" % (i + 1))
    mine = [r for _, r in sorted(rows.items()) if r[ACCT[name]] == ACCOUNT]
    if name in ("Orders", "Executions"):
        ids = [r["ID"] for r in mine]
        if len(set(ids)) != len(ids) or any(not x for x in ids): raise Unresolved(name + " DEMO IDs blank or duplicated")
        for r in mine: _fields(name, r)
    if name == "Positions":
        keys = [(r["Account display name"], r["Instrument"]) for r in mine]
        if len(set(keys)) != len(keys): raise Unresolved("duplicate DEMO position identities")
        for r in mine:
            if not re.fullmatch(r"\d+", r["Quantity"] or "") or not r["Instrument"]: raise Unresolved("unreadable DEMO position %r" % ((r["Instrument"], r["Quantity"]),))
            if r["Quantity"] != "0" and r["Side"] not in ("Long", "Short"): raise Unresolved("unrecognized DEMO position side %r" % r["Side"])
            if r["Quantity"] == "0" and r["Side"] not in ("", "-", "Flat"): raise Unresolved("zero DEMO position still showing side %r" % r["Side"])
    if name == "Accounts":
        sim = [r for r in mine if r["Connection"] == "Simulation" and r.get("") == "Connected"]
        if len(mine) != 1 or len(sim) != 1 or not re.fullmatch(r"\$-?[\d,]+\.\d\d", sim[0]["Cash value"] or ""):
            raise Unresolved("exactly one connected Simulation DEMO account row with a valid cash value expected")
    return {"count": count, "other": len(rows) - len(mine), "rows": mine}
ACTIONS = {"Buy", "Sell", "Buy to cover", "Sell short"}
def _int(v, what):
    if not re.fullmatch(r"\d{1,3}(,\d{3})+|\d{1,6}", v or ""): raise Unresolved("unreadable %s %r" % (what, v))   # R104 7.8: digits or correct grouping
    return int(v.replace(",", ""))
def _price(v, what, positive=True):
    try: x = float((v or "").replace(",", ""))
    except ValueError: raise Unresolved("unreadable %s %r" % (what, v))
    if x != x or x in (float("inf"), float("-inf")) or (positive and x <= 0): raise Unresolved("invalid %s %r" % (what, v))
    return x
MANUAL_ORDERS = {"747786120089"}   # the accepted manual Buy Limit of 15 Dec 09:53 (R101): blank Name, Strategy and OCO are legitimate
def _time(v, what):
    try: return time.strptime(v or "", "%m/%d/%Y %I:%M:%S %p")
    except ValueError: raise Unresolved("unreadable %s %r" % (what, v))
def _fields(name, r):
    # R103 7.8: required fields readable, quantities bounded integers, prices finite, actions known, state and fills consistent.
    for k in ("Account display name", "Instrument", "Action"):
        if not (r.get(k) or "").strip(): raise Unresolved("%s %s: blank %s" % (name, r.get("ID"), k))   # R107 2.6: whitespace counts as blank
    if r["Action"] not in ACTIONS: raise Unresolved("%s %s: unknown action %r" % (name, r.get("ID"), r["Action"]))
    _time(r.get("Time"), "%s %s time" % (name, r.get("ID")))   # R105 7.8: usable times
    # R109 2.7: well-formed identities (orders: digits; executions: <order id>_<n>, and their order id)
    if not re.fullmatch(r"\d{6,}" if name == "Orders" else r"\d{6,}_\d+", r.get("ID") or ""): raise Unresolved("%s: malformed ID %r" % (name, r.get("ID")))
    if name == "Executions" and not re.fullmatch(r"\d{6,}", r.get("Order ID") or ""): raise Unresolved("execution %s: malformed order ID %r" % (r["ID"], r.get("Order ID")))
    if name == "Executions":
        if _int(r["Quantity"], "execution quantity") < 1: raise Unresolved("execution %s quantity below 1" % r["ID"])
        _price(r["Price"], "execution price")
        if not r.get("Order ID") or r.get("E/X") not in ("Entry", "Exit"): raise Unresolved("execution %s: blank order ID or E/X %r" % (r["ID"], r.get("E/X")))
        # R105 7.8: explicit numeric commission evidence and a named fill (no manual fills exist on DEMO)
        if not re.fullmatch(r"-?\$\d{1,3}(,\d{3})*\.\d\d", r.get("Commission") or ""): raise Unresolved("execution %s: commission %r" % (r["ID"], r.get("Commission")))
        if not (r.get("Name") or "").strip(): raise Unresolved("execution %s: blank name" % r["ID"])
        return
    # R105 7.8: names, protective OCO and averages where required
    if r["ID"] not in MANUAL_ORDERS and not (r.get("Name") or "").strip(): raise Unresolved("order %s: blank name" % r["ID"])
    if (r.get("Name") or "").strip() in ("Stop loss", "Profit target") and not (r.get("OCO") or "").strip(): raise Unresolved("protective order %s: blank OCO" % r["ID"])
    for k in ("State", "Type"):
        if not r.get(k): raise Unresolved("order %s: blank %s" % (r.get("ID"), k))
    q = _int(r["Quantity"], "order quantity"); f = _int(r["Filled"], "order fills")
    if q < 1 or f > q: raise Unresolved("order %s: quantity %d, filled %d" % (r["ID"], q, f))
    if "Limit" in r["Type"] and r["Type"] != "Market": _price(r["Limit"], "limit price")
    if "Stop" in r["Type"]: _price(r["Stop"], "stop price")
    if r["State"] == "Filled" and f != q: raise Unresolved("order %s Filled with %d of %d" % (r["ID"], f, q))
    if f > 0: _price(r.get("Avg. price"), "order %s average price" % r["ID"])   # R105 7.8: filled orders have a usable average
    elif _price(r.get("Avg. price"), "order %s average price" % r["ID"], positive=False) != 0:   # R107 2.6: no average without a fill
        raise Unresolved("order %s: average %r with no fill" % (r["ID"], r.get("Avg. price")))
    if r["State"] in ("Cancelled", "Rejected", "Working", "Accepted") and f >= q: raise Unresolved("order %s %s with %d of %d filled" % (r["ID"], r["State"], f, q))
    if r["State"] == "PartFilled" and not 0 < f < q: raise Unresolved("order %s PartFilled with %d of %d" % (r["ID"], f, q))
def account_view():
    cc = ntui.control_center(); cc.set_focus(); time.sleep(0.4)
    h = cc.handle; old = win32gui.GetWindowRect(h); win32gui.MoveWindow(h, 0, 0, 1900, 950, True); time.sleep(1.5)
    try:
        return {n: read_tab(cc, n) for n in ("Orders", "Positions", "Executions", "Accounts")}
    finally:
        win32gui.MoveWindow(h, old[0], old[1], old[2] - old[0], old[3] - old[1], True)
        st = [t for t in cc.descendants(control_type="TabItem") if label(t).startswith("Strategies")]
        if st: st[0].select()
def cash_of(view):
    return float(view["Accounts"]["rows"][0]["Cash value"].replace("$", "").replace(",", ""))
# ---- end of the hardened view ----

DBSTATE = {1: "Cancelled", 2: "Filled"}   # established from the 15 Dec rows the Orders tab shows Cancelled / Filled (R102 7.9)
DBACTION = {0: "Buy", 1: "Buy to cover", 2: "Sell", 3: "Sell short"}   # NinjaTrader OrderAction; 0/2 checked against the tab on 15 Dec
DBTYPE = {0: "Limit", 1: "Market", 2: "MIT", 3: "Stop Limit", 4: "Stop Market"}   # NinjaTrader OrderType; 0/1/4 checked on 15 Dec

# __EVALUATOR__


def history_snapshot(rec, cash, ex, od):
    # Same fields and row layout as drills/drill_reconcile.py snapshot(). No account or log.
    snap = {k: rec.get(k, "") for k in ("start", "floor", "confirmedProfit", "modelProfit", "dayPnl", "lastEod")}
    snap["cash"] = round(cash, 2)
    snap["exec_terms"] = {
        str(r[9]): [int(r[0]), r[1], r[2], r[3], float(r[4]), float(r[5] or 0), float(r[6] or 0),
                    r[7] or "", str(r[8]), r[10], r[11]] for r in ex}
    snap["order_terms"] = {
        str(r[0]): [r[1] or "", r[2], r[3], r[4], r[5], r[6], r[7] or "", float(r[8] or 0),
                    float(r[9] or 0), int(r[10]), r[11], round(float(r[12] or 0), 6)] for r in od}
    snap["exec_ids"] = sorted(snap["exec_terms"])
    snap["order_ids"] = sorted(snap["order_terms"])
    return snap


def run():
    checks = []
    def ok(name, cond, detail=""):
        checks.append(bool(cond))
    try:
        state = state_read()
    except Exception:
        issue("state read")
        state = None
    if state:
        try:
            evaluate(state)
        except Exception:
            issue("state evidence")
    view = account_view()
    EVIDENCE.update(complete=True, positions=sum(r["Quantity"] != "0" for r in view["Positions"]["rows"]),
                    working=sum(r["State"] not in TERMINAL for r in view["Orders"]["rows"]),
                    orders=len(view["Orders"]["rows"]), executions=len(view["Executions"]["rows"]))
    if EVIDENCE["positions"]:
        issue("open position")
    if EVIDENCE["working"]:
        issue("working order")
    con = sqlite3.connect(DB, uri=True, timeout=2)
    Q_EX = "SELECT Time, IsEntry, IsExit, Quantity, Price, Commission, Fee, Name, OrderId, ExecutionId, MarketPosition, Instrument FROM Executions WHERE Account=? ORDER BY Time, Id"
    Q_OD = "SELECT OrderId, Name, OrderAction, OrderType, Quantity, Filled, OrderState, Oco, LimitPrice, StopPrice, Time, Instrument, AvgFillPrice FROM Orders WHERE Account=? ORDER BY Time, Id"
    ex = con.execute(Q_EX, (AID,)).fetchall()
    od = con.execute(Q_OD, (AID,)).fetchall()
    con.close()
    db_exec = {str(r[9]) for r in ex}; db_orders = {str(r[0]) for r in od}
    # R107 2.7: explicit, finite numeric commission and fee evidence for every execution (no NULL taken as zero)
    fin = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and v == v and abs(v) != float("inf")
    for r in ex: ok("execution %s: numeric commission and fee in the database" % r[9], fin(r[5]) and fin(r[6]), (r[5], r[6]))
    # R107 2.6: no average price on an order without fills; a usable positive average on every filled order
    for r in od: ok("order %s: average consistent with its fills (no NULL)" % r[0], fin(r[12]) and ((r[5] == 0 and r[12] == 0) or (r[5] > 0 and r[12] > 0)), (r[5], r[12]))
    # R109 2.7: well-formed database identities
    for r in od: ok("order id well formed", re.fullmatch(r"\d{6,}", str(r[0] or "")), r[0])
    for r in ex: ok("execution ids well formed", re.fullmatch(r"\d{6,}_\d+", str(r[9] or "")) and re.fullmatch(r"\d{6,}", str(r[8] or "")), (r[9], r[8]))
    ok("unique database execution IDs", len(db_exec) == len(ex)); ok("unique database order IDs", len(db_orders) == len(od))
    ok("every execution has an order", all(str(r[8]) in db_orders for r in ex))
    ok("5 baseline executions present", BASE_EXEC <= db_exec, sorted(BASE_EXEC - db_exec))
    ok("9 baseline orders present", BASE_ORDERS <= db_orders, sorted(BASE_ORDERS - db_orders))
    # R104 7.9: the baseline equals the accepted archive term by term, and every order's fills equal its executions (whole history).
    for r in od:
        if str(r[0]) in BASE_ORDER_TERMS:
            ok("baseline order %s unchanged" % r[0], tuple([r[1] or "", r[2], r[3], r[4], r[5], r[6], r[7] or "", float(r[8] or 0), float(r[9] or 0)]) == BASE_ORDER_TERMS[str(r[0])], r[1:10])
    for r in ex:
        if str(r[9]) in BASE_EXEC_TERMS:
            ok("baseline execution %s unchanged" % r[9], (r[1], r[2], r[3], float(r[4]), r[7] or "", str(r[8]), r[10]) == BASE_EXEC_TERMS[str(r[9])], r[1:11])
    for r in od:
        units = sum(e[3] for e in ex if str(e[8]) == str(r[0]))
        ok("order %s fills equal its executions" % r[0], r[5] == units, (r[5], units))
    for r in ex:
        if str(r[9]) in BASE_EXEC_EXTRA:
            ok("baseline execution %s: contract, time, fees frozen" % r[9], r[11] == BASE_INSTRUMENT and (int(r[0]), float(r[5] or 0), float(r[6] or 0)) == BASE_EXEC_EXTRA[str(r[9])], (r[11], r[0], r[5], r[6]))
    for r in od:
        if str(r[0]) in BASE_ORDER_EXTRA:
            ok("baseline order %s: contract, time, average frozen" % r[0], r[11] == BASE_INSTRUMENT and int(r[10]) == BASE_ORDER_EXTRA[str(r[0])][0]
               and abs(float(r[12] or 0) - BASE_ORDER_EXTRA[str(r[0])][1]) < 1e-6, (r[11], r[10], r[12]))
    tab_exec = {r["ID"]: r for r in view["Executions"]["rows"]}; tab_orders = {r["ID"]: r for r in view["Orders"]["rows"]}
    ok("tab and database execution IDs agree", set(tab_exec) == db_exec, sorted(set(tab_exec) ^ db_exec))
    ok("tab and database order IDs agree", set(tab_orders) == db_orders, sorted(set(tab_orders) ^ db_orders))
    num = lambda x: float(str(x).replace(",", "").replace("$", "")) if str(x).strip() not in ("", "-") else 0.0
    # R103 7.9 B: every order and execution, database against tab, on all material terms.
    for r in ex:
        t = tab_exec.get(str(r[9]))
        if t:
            ok("execution %s same in tab and database" % r[9],
               t["Order ID"] == str(r[8]) and num(t["Quantity"]) == r[3] and num(t["Price"]) == r[4] and t["Name"] == (r[7] or "")
               and t["Action"] == {0: "Buy", 1: "Sell"}.get(r[10]) and t["E/X"] == ("Entry" if r[1] == 1 and r[2] == 0 else "Exit" if r[2] == 1 and r[1] == 0 else "?")
               and abs(num(t.get("Commission", "")) - ((r[5] or 0) + (r[6] or 0))) < 0.005,
               (t["Order ID"], t["Quantity"], t["Price"], t["Name"], t["Action"], t["E/X"], r[8], r[3], r[4], r[7], r[10], r[1], r[2]))
    for r in od:
        st = DBSTATE.get(r[6]); t = tab_orders.get(str(r[0]))
        ok("order %s terminal in the database (%s)" % (r[0], r[6]), st is not None, r[6])
        if t:
            ok("order %s same in tab and database" % r[0],
               t["State"] == st and num(t["Filled"]) == r[5] and num(t["Quantity"]) == r[4] and t["Name"] == (r[1] or "") and t["Action"] == DBACTION.get(r[2])
               and t["Type"] == DBTYPE.get(r[3]) and num(t["Limit"]) == (r[8] or 0.0) and num(t["Stop"]) == (r[9] or 0.0) and (t["OCO"] or "") == (r[7] or ""),
               (t["State"], t["Filled"], t["Quantity"], t["Name"], t["Action"], t["Type"], t["Limit"], t["Stop"], t["OCO"], st, r[5], r[4], r[1], r[2], r[3], r[8], r[9], r[7]))
    from datetime import datetime as _dt
    ct = local_ticks
    tabtime = lambda s: _dt.strptime(s, "%m/%d/%Y %I:%M:%S %p")
    norm_i = lambda v: " ".join(str(v).upper().split())
    ok("every DEMO order and execution row on MNQ MAR27", all(norm_i(r["Instrument"]) in ("MNQ MAR27", "MNQ 03-27") for r in list(tab_orders.values()) + list(tab_exec.values())))
    for r in ex:
        t = tab_exec.get(str(r[9]))
        if t: ok("execution %s: tab time = database time (CT, to the second)" % r[9], tabtime(t["Time"]) == ct(r[0]).replace(microsecond=0), (t["Time"], str(ct(r[0]))))
    for r in od:
        t = tab_orders.get(str(r[0]))
        if t:
            ok("order %s: tab time = database time and average = database average" % r[0], tabtime(t["Time"]) == ct(r[10]).replace(microsecond=0)
               and abs(num(t["Avg. price"]) - float(r[12] or 0)) < 1e-6, (t["Time"], str(ct(r[10])), t["Avg. price"], r[12]))
    nonterm = [i for i, r in tab_orders.items() if r["State"] not in TERMINAL]
    ok("no non-terminal DEMO order", not nonterm, nonterm)
    pos = [r for r in view["Positions"]["rows"] if r["Quantity"] != "0"]
    ok("no DEMO position", not pos, pos)
    cash = cash_of(view)

    if MODE == "ORD":
        # R103/R104 7.9 C: a second complete view about 15 s later must agree in full; the database is read again.
        time.sleep(15)
        view2 = account_view()
        cash2 = cash_of(view2)
        key_o = lambda v: sorted(tuple(r.get(k) for k in MATERIAL["Orders"]) for r in v["Orders"]["rows"])
        key_x = lambda v: sorted(tuple(r.get(k) for k in MATERIAL["Executions"]) for r in v["Executions"]["rows"])
        ok("second view: same orders and executions on every material term", key_o(view2) == key_o(view) and key_x(view2) == key_x(view))
        ok("second view: no open order, no position", not [r for r in view2["Orders"]["rows"] if r["State"] not in TERMINAL]
           and not [r for r in view2["Positions"]["rows"] if r["Quantity"] != "0"])
        con = sqlite3.connect(DB, uri=True, timeout=2)
        ok("database unchanged at the second view", con.execute(Q_EX, (AID,)).fetchall() == ex and con.execute(Q_OD, (AID,)).fetchall() == od)
        con.close()
        ok("final cash stable over two complete reads", abs(cash2 - cash) < 0.005, (cash, cash2))
        if state:
            ok("record unchanged", fields(DOCS / "FastEval50K" / (ACCOUNT + ".txt"), KEYS17) == state["record"])

    EVIDENCE.update(comparisons=len(checks), differences=checks.count(False))
    if not all(checks):
        issue("database or account difference")
    if state:
        try:
            ledger(state, ex, od, cash)
        except Exception:
            issue("incomplete trade or cash evidence")
        if MODE == "ORD":
            try:
                reconcile(state, ex, cash)
                EVIDENCE["reconciled"] = not EVIDENCE["issues"]
                if EVIDENCE["reconciled"] and SETTINGS["archive"]:
                    EVIDENCE["history"] = history_snapshot(state["record"], cash, ex, od)
            except Exception:
                issue("reconciliation difference")


if __name__ == "__main__":
    try:
        run()
    except Exception:
        issue("account or database read")
    print("EVIDENCE " + json.dumps(EVIDENCE, sort_keys=True), flush=True)
    sys.exit(1 if EVIDENCE["issues"] else 0)
