# timeout=300
# Emergency cancel of ONE non-terminal DEMO order by its ID (any order: strategy stop, target, FPX or entry; R101 9.7), from the
# Orders tab's own Cancel cell, for use AFTER the strategy row is switched off or under an acknowledged manual handoff (RECOVERY.md
# sections 2-6). One request only: if the request raises, nothing is retried; the order is read again and reported. Then the
# complete account view. Ends "RESULT: TERMINAL" (exit 0), "RESULT: NOT TERMINAL" (1) or "RESULT: UNRESOLVED" (2).
ORDER_ID = "__ORDER_ID__"
import os, re, sqlite3, sys, time
from pathlib import Path
def _demo():
    con = sqlite3.connect((Path(os.path.expanduser("~")) / "Documents" / "NinjaTrader 8" / "db" / "NinjaTrader.sqlite").resolve().as_uri() + "?mode=ro", uri=True, timeout=2)
    rows = [r for r in con.execute("SELECT Name, DisplayName FROM Accounts") if re.fullmatch(r"DEMO\d+", r[0] or "")]
    con.close()
    if len(rows) != 1 or rows[0][0] != rows[0][1]:
        sys.exit("STOP: exactly one demo account with an unchanged display name expected")
    return rows[0][0]
ACCOUNT = _demo()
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

SHOW = ("Instrument", "Action", "Type", "Quantity", "Limit", "Stop", "State", "Filled", "Name", "Strategy", "ID")
def locate(g, cols):
    native = g.iface_grid; ci = cols.index("ID"); ai = cols.index("Account display name"); hits = []
    for i in range(native.CurrentRowCount):
        try:
            if text_of(W(native.GetItem(i, ci))) == ORDER_ID and text_of(W(native.GetItem(i, ai))) == ACCOUNT:
                hits.append((i, {c: text_of(W(native.GetItem(i, j))) for j, c in enumerate(cols) if c != "Cancel"}))
        except Exception:
            continue
    return hits
def run():
    if not re.fullmatch(r"\d{6,20}", ORDER_ID): raise Unresolved("ORDER_ID not filled in")
    cc = ntui.control_center(); cc.set_focus(); time.sleep(0.4)
    h = cc.handle; old = win32gui.GetWindowRect(h); win32gui.MoveWindow(h, 0, 0, 1900, 950, True); time.sleep(1.5)
    outcome = None
    state = None
    initial_filled = None
    try:
        before = read_tab(cc, "Orders")
        mine = [r for r in before["rows"] if r["ID"] == ORDER_ID]
        if len(mine) != 1: raise Unresolved("order %s is not exactly one DEMO row" % ORDER_ID)
        print("before:", {k: mine[0].get(k) for k in SHOW}, flush=True)
        initial_filled = None
        if mine[0]["State"] in TERMINAL:
            state = mine[0]["State"]
            initial_filled = _int(mine[0]["Filled"], "initial fills")   # R104 7.10: the initial terminal disposition is kept
            outcome = "already terminal (%s); nothing requested" % state
        else:
            g = [g for g in cc.descendants(control_type="DataGrid") if g.is_visible()][0]
            hdr = g.iface_table.GetCurrentColumnHeaders(); cols = [label(W(hdr.GetElement(i))) for i in range(hdr.Length)]
            hit = locate(g, cols)
            terms = ("Account display name", "ID", "Instrument", "Action", "Type", "Quantity", "Limit", "Stop", "State", "Filled", "Name", "OCO")
            if len(hit) != 1 or any(hit[0][1].get(k) != mine[0].get(k) for k in terms):
                raise Unresolved("order moved or changed before the request; nothing requested")
            if hit[0][1]["State"] not in ("Working", "Accepted", "TriggerPending", "Submitted"):
                raise Unresolved("order state %r is not a plain open state (pending change or cancel?); nothing requested" % hit[0][1]["State"])
            if cols.count("Cancel") != 1: raise Unresolved("Cancel column missing or ambiguous; nothing requested")
            cell = W(g.iface_grid.GetItem(hit[0][0], cols.index("Cancel")))
            btns = cell.descendants(control_type="Button")
            if len(btns) != 1: raise Unresolved("Cancel cell has %d buttons; nothing requested" % len(btns))
            # R103 7.10: the selected row's own ID and account, read again immediately before the request
            if (text_of(W(g.iface_grid.GetItem(hit[0][0], cols.index("ID")))) != ORDER_ID
                    or text_of(W(g.iface_grid.GetItem(hit[0][0], cols.index("Account display name")))) != ACCOUNT):
                raise Unresolved("the selected row no longer shows this order and account; nothing requested")
            try:
                btns[0].iface_invoke.Invoke(); print("Cancel requested once at", time.strftime("%H:%M:%S"), flush=True)
            except Exception as exc:
                print("Cancel request raised %s; NOT retried, reading the order again" % type(exc).__name__, flush=True)
            state = None
            for _ in range(40):
                time.sleep(0.5)
                hit = locate(g, cols)
                if len(hit) == 1:
                    state = hit[0][1]["State"]
                    if state in TERMINAL: break
            print("after:", {k: hit[0][1].get(k) for k in SHOW} if len(hit) == 1 else "order row not found", flush=True)
            outcome = "terminal: %s" % state if state in TERMINAL else "not terminal: %s" % state
    finally:
        win32gui.MoveWindow(h, old[0], old[1], old[2] - old[0], old[3] - old[1], True)
    view = account_view()
    final = [r for r in view["Orders"]["rows"] if r["ID"] == ORDER_ID]
    ident = ("Account display name", "Instrument", "Action", "Type", "Quantity", "Limit", "Stop", "Name", "OCO")
    same_identity = len(final) == 1 and all(final[0].get(k) == mine[0].get(k) for k in ident)
    tab_exec_fills = sum(int(r["Quantity"].replace(",", "")) for r in view["Executions"]["rows"] if r["Order ID"] == ORDER_ID)
    polled = state
    con = sqlite3.connect((Path(os.path.expanduser("~")) / "Documents" / "NinjaTrader 8" / "db" / "NinjaTrader.sqlite").resolve().as_uri() + "?mode=ro", uri=True, timeout=2)
    filled_db = con.execute("SELECT COALESCE(SUM(e.Quantity), 0) FROM Executions e JOIN Accounts a ON a.Id = e.Account WHERE a.Name = ? AND e.OrderId = ?", (ACCOUNT, ORDER_ID)).fetchone()[0]
    con.close()
    tab_filled = int(final[0]["Filled"].replace(",", "")) if len(final) == 1 and re.fullmatch(r"\d{1,4}", final[0]["Filled"].replace(",", "")) else None
    print("final view of the order:", {k: final[0].get(k) for k in SHOW} if len(final) == 1 else "%d rows" % len(final), "| database executions for it:", filled_db, flush=True)
    nonterm = [r for r in view["Orders"]["rows"] if r["State"] not in TERMINAL]
    pos = [r for r in view["Positions"]["rows"] if r["Quantity"] != "0"]
    print("account after: non-terminal DEMO orders %d %s | DEMO positions %d %s | cash %.2f" % (len(nonterm), [r["ID"] for r in nonterm], len(pos), [(r["Instrument"], r["Side"], r["Quantity"]) for r in pos], cash_of(view)), flush=True)
    # R102 7.10: success only from the FINAL complete view: exactly that order, terminal, its fills equal to the database executions.
    print("identity unchanged:", same_identity, "| fills: order", tab_filled, "tab executions", tab_exec_fills, "database", filled_db, flush=True)
    stable_terminal = (mine[0]["State"] not in TERMINAL or (len(final) == 1 and final[0]["State"] == mine[0]["State"] and tab_filled == initial_filled))
    print("initially terminal and unchanged:", stable_terminal, flush=True)
    good = (outcome is not None and same_identity and stable_terminal and final[0]["State"] in TERMINAL and tab_filled is not None
            and tab_filled == filled_db == tab_exec_fills
            and (polled is None or polled == final[0]["State"] or not outcome.startswith("terminal")))
    print("RESULT:", ("TERMINAL (" + outcome + "; check the positions above)") if good else ("NOT TERMINAL (" + str(outcome) + ")"), flush=True)
    return 0 if good else 1

if __name__ == "__main__":
    try:
        sys.exit(run())
    except Unresolved as exc:
        print("RESULT: UNRESOLVED:", str(exc), flush=True); sys.exit(2)
    except Exception as exc:
        print("RESULT: UNRESOLVED:", type(exc).__name__, str(exc)[:200], flush=True); sys.exit(2)
