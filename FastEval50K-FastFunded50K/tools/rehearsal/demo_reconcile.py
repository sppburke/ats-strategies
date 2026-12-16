# timeout=240
# Read-only reconciliation of the used DEMO rehearsal account before a new rehearsal evaluation starts on it (review R93 section 5),
# 15 Dec 2026. Run after the old v3 strategy is switched off. Evidence, account name printed as DEMO:
#   1. NinjaTrader's database: every DEMO execution (time, entry/exit, quantity, price, commission, fee, name, order id) and every
#      DEMO order with its last state; entry and exit quantities must be equal, no order may be in a non-terminal state;
#   2. the Control Center: Positions (no DEMO position), Orders (no working DEMO order), Strategies (no enabled DEMO row),
#      Accounts (the DEMO row's cash value, with the column headers);
#   3. the v3 bot's own state and log in Documents\NinjaTrader 8\FastPass50K (unchanged).
# Ends with "READY TO REBASELINE: cash <value>" or "NOT READY: <reasons>". Nothing is changed anywhere.
import os, re, sqlite3, sys, time
from pathlib import Path
sys.path.insert(0, r"C:\ats")
home = Path(os.path.expanduser("~"))
m = lambda t: re.sub(r"DEMO\d+", "DEMO", str(t))
problems = []
db = (home / "Documents" / "NinjaTrader 8" / "db" / "NinjaTrader.sqlite").resolve()
con = sqlite3.connect(db.as_uri() + "?mode=ro", uri=True, timeout=2)
acc = [r for r in con.execute("SELECT Id, Name FROM Accounts") if re.fullmatch(r"DEMO\d+", r[1] or "")]
if len(acc) != 1: print("STOP: exactly one DEMO account expected"); raise SystemExit(1)
aid, aname = acc[0]
ex = con.execute("SELECT Time, IsEntry, IsExit, Quantity, Price, Commission, Fee, Name, OrderId, ExecutionId, MarketPosition FROM Executions "
                 "WHERE Account=? ORDER BY Time, Id", (aid,)).fetchall()
qin = sum(r[3] for r in ex if r[1]); qout = sum(r[3] for r in ex if r[2]); comm = sum((r[5] or 0) + (r[6] or 0) for r in ex)
print(f"DB executions: {len(ex)} | entry quantity {qin} | exit quantity {qout} | commissions+fees {comm}")
for r in ex: print("   ", [m(x) for x in r])
if qin != qout: problems.append(f"entry quantity {qin} != exit quantity {qout}")
od = con.execute("SELECT OrderId, Name, OrderAction, OrderType, Quantity, Filled, OrderState, Oco, LimitPrice, StopPrice FROM Orders WHERE Account=? ORDER BY Time, Id", (aid,)).fetchall()
print(f"DB orders: {len(od)}")
for r in od:
    print("   ", [m(x) for x in r])
    # OrderState is stored as a number (15 Dec: a filled order = 2, a working one = 10); working status comes from the Orders tab.
con.close()

import ntui
from pywinauto.controls.uiawrapper import UIAWrapper
from pywinauto.uia_element_info import UIAElementInfo
w = lambda e: UIAWrapper(UIAElementInfo(e))
cc = ntui.control_center(); cc.set_focus(); time.sleep(0.4)
def grid(name):
    tab = [t for t in cc.descendants(control_type="TabItem") if (t.element_info.name or "").split(" (")[0].split(" -")[0] == name]
    if not tab: return None, []
    tab[0].select(); time.sleep(1.2)
    g = [g for g in cc.descendants(control_type="DataGrid") if g.is_visible()]
    if not g: return None, []
    n = g[0].iface_grid; h = g[0].iface_table.GetCurrentColumnHeaders()
    hd = [w(h.GetElement(i)).element_info.name or "" for i in range(h.Length)]
    rows = []
    for r in range(n.CurrentRowCount):
        v = {}
        for c in range(n.CurrentColumnCount):
            try: e = w(n.GetItem(r, c)); s = e.element_info.name or " ".join(x.element_info.name or "" for x in e.descendants(control_type="Text"))
            except Exception: s = "?"
            v[hd[c]] = s
        rows.append(v)
    return hd, rows
demo = lambda v: any(re.fullmatch(r"DEMO\d+", (x or "").strip()) for x in v.values())
hd, pos = grid("Positions"); p = [v for v in pos if demo(v)]
print(f"Positions tab: {len(pos)} rows, DEMO rows {len(p)}"); [print("   ", {k: m(x) for k, x in v.items() if x}) for v in p]
if p: problems.append("DEMO position open")
hd, ords = grid("Orders"); o = [v for v in ords if demo(v) and (v.get("State") or "") in ("Working", "Accepted", "Submitted", "ChangePending", "CancelPending", "TriggerPending", "PartFilled", "Initialized", "Unknown")]
print(f"Orders tab: {len(ords)} rows, working DEMO rows {len(o)}"); [print("   ", {k: m(x) for k, x in v.items() if x}) for v in o]
if o: problems.append("working DEMO order")
hd, strat = grid("Strategies"); s = [v for v in strat if demo(v) and (v.get("Enabled") or "").lower() == "true"]
print(f"Strategies tab: {len(strat)} rows, enabled DEMO rows {len(s)}")
if s: problems.append("a DEMO strategy row is still enabled")
hd, accs = grid("Accounts"); a = [v for v in accs if demo(v)]
print("Accounts columns:", hd)
cash = None
for v in a:
    print("   ", {k: m(x) for k, x in v.items() if x})
    for k, x in v.items():
        if k.lower().startswith("cash value"): cash = x
if cash is None: problems.append("cash value not read")
st = [t for t in cc.descendants(control_type="TabItem") if (t.element_info.name or "").startswith("Strategies")]
if st: st[0].select()

d = home / "Documents" / "NinjaTrader 8" / "FastPass50K"
for f in sorted(d.glob("DEMO*")):
    if f.suffix in (".txt", ".log"):
        print(f"{m(f.name)} ({f.stat().st_size} bytes):"); [print("   ", m(x)[:220]) for x in f.read_text(errors="replace").splitlines()[-20:]]
    else: print("other file:", m(f.name))
# R94 6: cash arithmetic. MNQ point value $2. Gross from the execution prices; start cash from the v3 log's "start balance";
# total charges = start + gross - final cash (any other documented posting must be added by hand).
start = None
for f in sorted(d.glob("DEMO*.log")):
    for x in f.read_text(errors="replace").splitlines():
        mm = re.search(r"start balance ([0-9.]+)", x)
        if mm: start = float(mm.group(1))
def num(t):
    t = (t or "").replace("$", "").replace(",", "").strip(); neg = t.startswith("(") and t.endswith(")")
    try: v = float(t.strip("()")); return -v if neg else v
    except ValueError: return None
fin = num(cash)
sgn = 1.0 if any(r[1] and int(r[10] or 0) == 0 for r in ex) else -1.0   # MarketPosition 0 = long on the entry fills seen 15 Dec
buy = sum(r[3] * r[4] for r in ex if r[1]); sell = sum(r[3] * r[4] for r in ex if r[2])
gross = sgn * 2.0 * (sell - buy) if qin == qout and qin else None
print(f"cash arithmetic: start {start} | final {fin} | gross from executions {gross} | execution commissions {comm}")
if start is not None and fin is not None and gross is not None:
    charges = start + gross - fin
    print(f"   total charges = start + gross - final = {charges:.2f} ({charges / qin:.4f} per micro round turn over {qin} micros)")
else:
    problems.append("cash arithmetic incomplete")
print(f"READY TO REBASELINE: cash {cash}" if not problems else "NOT READY: " + "; ".join(problems))
