# timeout=300
# Reconciliation for v23+ on DEMO (R100 7.3, strict predicate per R101 9.6), read-only. MODE "FLAT" (flat test) or "CAL" (after the
# calibration, row off). Baseline: cash 50565.08, the five reconciled v3 executions and the nine known orders of 15 Dec. DAY: the
# trading date every balance date of the record must carry (empty: not checked). Ends "RESULT: RECONCILED" (exit 0) or "RESULT: NOT
# RECONCILED" with the failed checks (exit 1); "RESULT: UNRESOLVED" (exit 2) when the account view itself is in doubt.
MODE = "FLAT"
DAY = "__DAY__"
BASE_CASH = 50565.08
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
ACCT = {"Orders": "Account display name", "Positions": "Account display name", "Executions": "Account display name", "Accounts": "Display name"}
class Unresolved(RuntimeError): pass
def label(e): return e.element_info.name or ""
W = lambda e: UIAWrapper(UIAElementInfo(e))
def text_of(cell):
    names = [label(c) for c in cell.descendants(control_type="Text") if label(c)]
    if not names and label(cell) not in ("", "DataGridCell", "Custom"): names = [label(cell)]
    return " ".join(dict.fromkeys(names))
def _scan(native, sc, count, cols, only=None):
    rows = {}
    for pct in range(0, 101, 10):
        if sc.CurrentVerticallyScrollable: sc.SetScrollPercent(-1, pct); time.sleep(0.6)
        if native.CurrentRowCount != count: raise Unresolved("row count changed during the scan")
        for i in range(count):
            if i in rows: continue
            try: rows[i] = {c: text_of(W(native.GetItem(i, j))) for j, c in enumerate(cols) if only is None or c == only}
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
    bad = [c for c in REQ[name] if cols.count(c) != 1]
    if bad: raise Unresolved(name + " required columns missing or ambiguous: %r" % bad)
    count = native.CurrentRowCount; sc = g.iface_scroll
    rows = _scan(native, sc, count, cols)
    again = _scan(native, sc, count, cols, only=KEY[name])
    if any(again[i][KEY[name]] != rows[i][KEY[name]] for i in rows): raise Unresolved(name + " row identities changed between two reads")
    for i, r in rows.items():
        if not r[ACCT[name]]: raise Unresolved(name + " row %d has no readable account" % (i + 1))
    mine = [r for _, r in sorted(rows.items()) if r[ACCT[name]] == ACCOUNT]
    if name in ("Orders", "Executions"):
        ids = [r["ID"] for r in mine]
        if len(set(ids)) != len(ids) or any(not x for x in ids): raise Unresolved(name + " DEMO IDs blank or duplicated")
    if name == "Positions":
        for r in mine:
            if not re.fullmatch(r"\d+", r["Quantity"] or ""): raise Unresolved("unreadable DEMO position quantity %r" % r["Quantity"])
    if name == "Accounts":
        sim = [r for r in mine if r["Connection"] == "Simulation"]
        if len(mine) != 1 or len(sim) != 1 or not re.fullmatch(r"\$-?[\d,]+\.\d\d", sim[0]["Cash value"] or ""):
            raise Unresolved("exactly one Simulation DEMO account row with a valid cash value expected")
    return {"count": count, "other": len(rows) - len(mine), "rows": mine}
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

def run():
    if MODE not in ("FLAT", "CAL") or (DAY and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", DAY)): raise Unresolved("MODE/DAY not filled in")
    checks = []
    def ok(name, cond, detail=""): checks.append((bool(cond), name, detail))
    con = sqlite3.connect(DB, uri=True, timeout=2)
    ex = con.execute("SELECT Time, IsEntry, IsExit, Quantity, Price, Commission, Fee, Name, OrderId, ExecutionId, MarketPosition FROM Executions WHERE Account=? ORDER BY Time, Id", (AID,)).fetchall()
    od = con.execute("SELECT OrderId, Name, OrderAction, OrderType, Quantity, Filled, OrderState, Oco, LimitPrice, StopPrice FROM Orders WHERE Account=? ORDER BY Time, Id", (AID,)).fetchall()
    con.close()
    db_exec = {str(r[9]) for r in ex}; db_orders = {str(r[0]) for r in od}
    new_ex = [r for r in ex if str(r[9]) not in BASE_EXEC]; new_od = [r for r in od if str(r[0]) not in BASE_ORDERS]
    ok("5 baseline executions present", BASE_EXEC <= db_exec, sorted(BASE_EXEC - db_exec))
    ok("9 baseline orders present", BASE_ORDERS <= db_orders, sorted(BASE_ORDERS - db_orders))
    print("new executions %d, new orders %d" % (len(new_ex), len(new_od)), flush=True)
    for r in new_ex: print("   exec", [str(x) for x in r[1:]], flush=True)
    for r in new_od: print("   order", [str(x) for x in r], flush=True)
    recs = sorted(p for p in (DOCS / "FastPass50K").glob("DEMO*.txt") if re.fullmatch(r"DEMO\d+\.txt", p.name))
    ok("exactly one DEMO record", len(recs) == 1, len(recs))
    rec = {}
    if len(recs) == 1:
        lines = recs[0].read_text(errors="replace").splitlines()
        rec = dict(l.split("=", 1) for l in lines if "=" in l)
        ok("record has exactly the 17 keys", sorted(rec) == sorted(KEYS17) and len([l for l in lines if l]) == 17, sorted(rec))
        ok("record format=9", rec.get("format") == "9"); ok("record account = file stem", rec.get("account") == recs[0].stem)
        print("record:", " | ".join("%s=%s" % (k, rec.get(k)) for k in KEYS17 if k != "account"), flush=True)
        for k, v in (("mode", "evaluation"), ("start", "50565.08"), ("floor", "-2000")): ok("record %s=%s" % (k, v), rec.get(k) == v, rec.get(k))
        if DAY:
            for k in ("lastEod", "confirmedDate", "modelDate", "dayPnlDate"): ok("record %s=%s" % (k, DAY), rec.get(k) == DAY, rec.get(k))
    view = account_view()
    tab_exec = {r["ID"] for r in view["Executions"]["rows"]}; tab_orders = {r["ID"]: r for r in view["Orders"]["rows"]}
    ok("tab and database execution IDs agree", tab_exec == db_exec, (sorted(tab_exec ^ db_exec)))
    ok("tab and database order IDs agree", set(tab_orders) == db_orders, sorted(set(tab_orders) ^ db_orders))
    nonterm = [i for i, r in tab_orders.items() if r["State"] not in TERMINAL]
    ok("no non-terminal DEMO order", not nonterm, nonterm)
    pos = [r for r in view["Positions"]["rows"] if r["Quantity"] != "0"]
    ok("no DEMO position", not pos, pos)
    cash = cash_of(view)
    signed = [(r[3] if r[10] == 0 else -r[3], r[4]) for r in new_ex]
    ok("new executions have a known direction", all(r[10] in (0, 1) for r in new_ex))
    net = sum(q for q, _ in signed); gross = -sum(q * p for q, p in signed) * 2.0
    charges = round(BASE_CASH + gross - cash, 2)
    if MODE == "FLAT":
        ok("no new execution", not new_ex); ok("no new order", not new_od)
        ok("cash unchanged at 50565.08", abs(cash - BASE_CASH) < 0.005, cash)
        for k, v in (("status", ""), ("confirmedProfit", "0"), ("modelProfit", "0"), ("dayPnl", "0"), ("recoveryRequired", "0"), ("pendingSignal", ""), ("pendingDate", "")):
            ok("record %s=%r" % (k, v), rec.get(k) == v, rec.get(k))
    else:
        entries = [r for r in new_ex if r[1] == 1]; exits = [r for r in new_ex if r[2] == 1]
        ok("one new entry execution of 1 micro", len(entries) == 1 and entries[0][3] == 1, [(r[3], r[7]) for r in entries])
        ok("closing executions total 1 micro", sum(r[3] for r in exits) == 1, [(r[3], r[7]) for r in exits])
        ok("new executions net to zero", net == 0, net)
        ok("every new order terminal in the tab", all(tab_orders.get(str(r[0]), {}).get("State") in TERMINAL for r in new_od), [(str(r[0]), tab_orders.get(str(r[0]), {}).get("State")) for r in new_od])
        print("calibration arithmetic: gross %.2f | execution commissions %.2f | final cash %.2f | charges = 50565.08 + gross - cash = %.2f"
              % (gross, sum((r[5] or 0) + (r[6] or 0) for r in new_ex), cash, charges), flush=True)
    print("view: DEMO orders %d, executions %d, cash %.2f" % (len(tab_orders), len(tab_exec), cash), flush=True)
    for good, name, detail in checks: print(("PASS " if good else "FAIL ") + name + ("" if good else "  -> " + str(detail)[:200]), flush=True)
    bad = [n for g, n, _ in checks if not g]
    print("RESULT:", "RECONCILED" if not bad else "NOT RECONCILED (%d failed)" % len(bad), flush=True)
    return 0 if not bad else 1

if __name__ == "__main__":
    try:
        sys.exit(run())
    except Unresolved as exc:
        print("RESULT: UNRESOLVED:", str(exc), flush=True); sys.exit(2)
    except Exception as exc:
        print("RESULT: UNRESOLVED:", type(exc).__name__, str(exc)[:200], flush=True); sys.exit(2)
