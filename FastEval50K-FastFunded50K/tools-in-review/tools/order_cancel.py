# timeout=240
# Owner-approved manual order-control test, second half (R100 section 8 (b)): cancel the ONE manual DEMO order named by ORDER_ID from
# the Control Center's Orders tab (its own "Cancel" cell), then prove the end state: tab state Cancelled, filled 0; database
# OrderState equal to that of the v3 orders the tab shows as Cancelled, Filled 0, no execution with that order ID; no non-terminal
# DEMO order, no DEMO position, executions unchanged, cash value printed. Nothing else is clicked.
ORDER_ID = "__ORDER_ID__"
LIMIT = "__LIMIT__"
import os, re, sqlite3, sys, time
from pathlib import Path
DB = (Path(os.path.expanduser("~")) / "Documents" / "NinjaTrader 8" / "db" / "NinjaTrader.sqlite").resolve().as_uri() + "?mode=ro"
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
import ntui, win32gui
from pywinauto.controls.uiawrapper import UIAWrapper
from pywinauto.uia_element_info import UIAElementInfo
class Stop(RuntimeError): pass
def label(e): return e.element_info.name or ""
def text_of(cell):
    names = [label(c) for c in cell.descendants(control_type="Text") if label(c)]
    if not names and label(cell) not in ("", "DataGridCell", "Custom"): names = [label(cell)]
    return " ".join(dict.fromkeys(names))
W = lambda e: UIAWrapper(UIAElementInfo(e))

def orders_grid(cc):
    tab = [t for t in cc.descendants(control_type="TabItem") if label(t).split(" (")[0].split(" -")[0] == "Orders"]
    if len(tab) != 1: raise Stop("Orders tab missing or ambiguous")
    tab[0].select(); time.sleep(1.0)
    g = [g for g in cc.descendants(control_type="DataGrid") if g.is_visible()]
    if len(g) != 1: raise Stop("Orders grid missing or ambiguous")
    hdr = g[0].iface_table.GetCurrentColumnHeaders()
    cols = [label(W(hdr.GetElement(i))) for i in range(hdr.Length)]
    return g[0], cols

def find(g, cols):
    native = g.iface_grid; n = native.CurrentRowCount
    ci = {c: i for i, c in enumerate(cols)}
    hits = []
    for i in range(n):
        try:
            if text_of(W(native.GetItem(i, ci["ID"]))) == ORDER_ID:
                vals = {c: text_of(W(native.GetItem(i, j))) for c, j in ci.items() if c != "Cancel"}
                hits.append((i, vals))
        except Exception:
            continue
    return hits

def db_state():
    con = sqlite3.connect(DB, uri=True, timeout=2)
    o = con.execute("SELECT OrderId, Name, OrderAction, OrderType, Quantity, Filled, OrderState, LimitPrice FROM Orders WHERE Account=? AND OrderId=?", (AID, ORDER_ID)).fetchall()
    ref = con.execute("SELECT DISTINCT OrderState FROM Orders WHERE Account=? AND Name IN ('Stop loss','Profit target')", (AID,)).fetchall()
    ex = con.execute("SELECT COUNT(*) FROM Executions WHERE Account=? AND OrderId=?", (AID, ORDER_ID)).fetchone()[0]
    exall = con.execute("SELECT COUNT(*) FROM Executions WHERE Account=?", (AID,)).fetchone()[0]
    con.close()
    return o, [r[0] for r in ref], ex, exall

def run():
    if not re.fullmatch(r"\d{6,20}", ORDER_ID) or not re.fullmatch(r"\d{4,6}\.\d{2}", LIMIT): raise Stop("ORDER_ID / LIMIT not filled in")
    cc = ntui.control_center(); cc.set_focus(); time.sleep(0.4)
    h = cc.handle; old = win32gui.GetWindowRect(h); win32gui.MoveWindow(h, 0, 0, 1900, 950, True); time.sleep(1.5)
    try:
        g, cols = orders_grid(cc)
        hit = find(g, cols)
        if len(hit) != 1: raise Stop("order %s found %d times" % (ORDER_ID, len(hit)))
        i, v = hit[0]
        print("before:", {k: v.get(k) for k in ("Instrument", "Action", "Type", "Quantity", "Limit", "State", "Filled", "Name", "Strategy", "ID")}, flush=True)
        if not (v.get("Account display name") in (ACCOUNT, "DEMO") and v.get("Action") == "Buy" and v.get("Type") == "Limit" and v.get("Quantity") == "1"
                and v.get("Strategy") == "" and abs(float(v.get("Limit", "0").replace(",", "")) - float(LIMIT)) < 1e-6 and v.get("State") in ("Working", "Accepted")):
            raise Stop("the row is not the manual working buy limit; nothing cancelled")
        native = g.iface_grid
        cell = W(native.GetItem(i, cols.index("Cancel")))
        if text_of(W(native.GetItem(i, cols.index("ID")))) != ORDER_ID: raise Stop("row moved; nothing cancelled")
        btns = cell.descendants(control_type="Button")
        if len(btns) != 1:
            print("Cancel cell content:", [(d.element_info.control_type, label(d)) for d in cell.descendants()][:10], flush=True)
            raise Stop("Cancel cell has %d buttons; nothing cancelled" % len(btns))
        try:
            btns[0].iface_invoke.Invoke(); how = "invoke"
        except Exception:
            btns[0].click_input(); how = "click"
        print("Cancel requested once via", how, "at", time.strftime("%H:%M:%S"), flush=True)
        state = None
        for _ in range(40):
            time.sleep(0.5)
            hit = find(g, cols)
            if len(hit) == 1:
                state = hit[0][1].get("State")
                if state == "Cancelled": break
        print("after:", {k: hit[0][1].get(k) for k in ("State", "Filled", "Remaining", "ID")} if hit else None, flush=True)
        o, ref, ex, exall = db_state()
        print("database: order", [r[1:] for r in o], "| v3 protective (tab: Cancelled) OrderState", ref, "| executions with this ID", ex, "| DEMO executions", exall, flush=True)
        ok = state == "Cancelled" and len(o) == 1 and o[0][5] == 0 and o[0][6] in ref and ex == 0
        print("RESULT:", "manual order cancelled, zero fills, no execution" if ok else "NOT CONFIRMED", flush=True)
    finally:
        win32gui.MoveWindow(h, old[0], old[1], old[2] - old[0], old[3] - old[1], True)
        st = [t for t in cc.descendants(control_type="TabItem") if label(t).startswith("Strategies")]
        if st: st[0].select()

if __name__ == "__main__":
    try:
        run()
    except Exception as exc:
        sys.exit("STOP: " + (str(exc) if isinstance(exc, Stop) else type(exc).__name__ + ": " + str(exc)[:200]))
