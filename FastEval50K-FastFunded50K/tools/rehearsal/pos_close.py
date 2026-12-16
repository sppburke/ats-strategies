# timeout=240
# Emergency close of a leftover DEMO position in MNQ 03-27 (owner's authorization 15 Dec ~09:40: "Yes, both"), DEMO (Simulation) only,
# AFTER the strategy row is switched off. Basic Entry for MNQ 03-27 on DEMO; its position display must show a non-flat position.
# MODE "DRYRUN": open, select instrument and account, read the position display, close the window WITHOUT pressing anything.
# MODE "CLOSE": the same, then press "Close" once (automation id BasicEntryControlCloseButton), answer NinjaTrader's confirmation
# only if its text names MNQ and closing. Hardened per R101 9.7: the complete account view must show exactly one DEMO MNQ position
# (side and quantity) immediately before acting and the Basic Entry display must agree with it; an unreadable or unrecognized
# display stops; the result is FLAT only if the complete account view afterwards shows no DEMO position (exit 0), else exit 1/2.
MODE = "__MODE__"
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
DBURI = (Path(os.path.expanduser("~")) / "Documents" / "NinjaTrader 8" / "db" / "NinjaTrader.sqlite").resolve().as_uri() + "?mode=ro"
def db_exposure():   # R109 2.11: the account's execution IDs and the signed position they imply (read-only)
    con = sqlite3.connect(DBURI, uri=True, timeout=2)
    aid = [r[0] for r in con.execute("SELECT Id, Name FROM Accounts") if r[1] == ACCOUNT]
    rows = con.execute("SELECT ExecutionId, Quantity, MarketPosition FROM Executions WHERE Account=?", (aid[0],)).fetchall() if len(aid) == 1 else []
    con.close()
    if len(aid) != 1: raise RuntimeError("account id not unique")
    net = sum((q if mp == 0 else -q) for _, q, mp in rows)
    return {str(e) for e, _, _ in rows}, net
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
import sa as S
from pywinauto.keyboard import send_keys

class Stop(RuntimeError): pass
def label(e): return e.element_info.name or ""
def aid(e): return e.element_info.automation_id or ""
def one(items, what):
    if len(items) != 1: raise Stop("%s: expected one, found %d" % (what, len(items)))
    return items[0]
def by_aid(win, prefix, ctype=None):
    return one([d for d in win.descendants(control_type=ctype) if aid(d).startswith(prefix)], prefix)
def num(t):
    try: return float(t.replace(",", ""))
    except Exception: return None

def open_window(cc, pid):
    before = {ntui.handle(x) for x in ntui.nt_windows(pid)}
    ntui.click_menu_path(cc, ["New", "Basic Entry"])
    for _ in range(20):
        time.sleep(0.5)
        wins = [x for x in ntui.nt_windows(pid) if ntui.handle(x) not in before and x.is_visible() and x.window_text().startswith("Basic Entry")]
        if wins: return one(wins, "new Basic Entry window"), before
    raise Stop("Basic Entry did not open")


def select(win):
    ed = by_aid(win, "BasicEntryControlInstrumentEdi", "Edit")
    ed.set_focus(); ed.click_input(); time.sleep(0.4); send_keys("^a"); send_keys("MNQ{SPACE}03-27", pause=0.05); time.sleep(0.8); send_keys("{ENTER}"); time.sleep(2.0)
    inst = S.get_value(by_aid(win, "BasicEntryControlInstrumentEdi", "Edit"))
    if " ".join(str(inst).upper().split()) not in ("MNQ 03-27", "MNQ MAR27"): raise Stop("instrument reads %r" % inst)
    acc = S.set_combo(by_aid(win, "BasicEntryControlAccountSelect", "ComboBox"), ACCOUNT)
    if acc != ACCOUNT: raise Stop("account not selected")
    time.sleep(1.5)
    return inst

def position(win):
    return label(by_aid(win, "BasicEntryControlPositionQuant", "Text"))

POS = re.compile(r"^\s*(?:(Long|Short)\s+)?([+-]?\d+)\s*(L|S|Long|Short)?\s*$")
def display(win):
    t = position(win).strip()
    if t.lower() == "flat": return ("Flat", 0)
    m = POS.match(t)
    if not m: raise Unresolved("unrecognized Basic Entry position display %r" % t)
    if m.group(1) and m.group(3) and {"L": "Long", "S": "Short"}.get(m.group(3), m.group(3)) != m.group(1):
        raise Unresolved("contradictory side labels in %r" % t)
    lbl = m.group(1) or {"L": "Long", "S": "Short"}.get(m.group(3) or "", m.group(3))
    if (m.group(2).startswith("-") and lbl == "Long") or (m.group(2).startswith("+") and lbl == "Short"):
        raise Unresolved("sign contradicts the side in %r" % t)
    side = m.group(1) or m.group(3); qty = int(m.group(2))
    side = {"L": "Long", "S": "Short"}.get(side, side)
    if side is None: raise Unresolved("Basic Entry display %r has no explicit side; not inferred (R102 7.10)" % t)
    return (side, abs(qty))
def tab_position():
    view = account_view()
    rows = [r for r in view["Positions"]["rows"] if r["Quantity"] != "0"]
    if not rows: return ("Flat", 0), view
    if len(rows) != 1 or " ".join(rows[0]["Instrument"].upper().split()) not in ("MNQ MAR27", "MNQ 03-27") or rows[0]["Side"] not in ("Long", "Short"):
        raise Unresolved("DEMO positions not exactly one MNQ 03-27 row: %r" % [(r["Instrument"], r["Side"], r["Quantity"]) for r in rows])
    return (rows[0]["Side"], int(rows[0]["Quantity"])), view

def run():
    if MODE not in ("DRYRUN", "CLOSE"): raise Stop("MODE must be DRYRUN or CLOSE")
    tp, v0 = tab_position()
    ids0, net0 = db_exposure()
    print("Positions tab: DEMO", tp, "| executions in the database %d, signed position %d" % (len(ids0), net0), flush=True)
    open0 = [r["ID"] for r in v0["Orders"]["rows"] if r["State"] not in TERMINAL]
    if MODE == "CLOSE" and open0:   # R103 7.10: also when already flat
        raise Unresolved("open DEMO orders %r compete with a Close; resolve them first (order_cancel_any.py), nothing pressed" % open0)
    cc = ntui.control_center(); cc.set_focus(); time.sleep(0.4)
    pid = ntui.nt_pid()
    win, before = open_window(cc, pid)
    pressed = False; basic_flat = False; confirmed = False; left = []; pending = False; flat_already = False
    try:
        win.set_focus(); time.sleep(0.5)
        inst = select(win)
        dp = display(win)
        print("Basic Entry: instrument %s, account DEMO, position %r" % (inst, dp), flush=True)
        if dp != tp: raise Unresolved("Basic Entry display %r disagrees with the Positions tab %r" % (dp, tp))
        if MODE == "DRYRUN":
            # R105 7.10: a dry run is recovery evidence only with a verified zero-open-order view
            if open0: print("RESULT: DRYRUN NOT ACCEPTED (open DEMO orders %r), nothing pressed" % open0, flush=True); return 1
            print("RESULT: DRYRUN, nothing pressed (no open DEMO order)", flush=True); return 0
        if dp == ("Flat", 0):
            print("already flat, nothing pressed; final checks follow", flush=True); flat_already = True
        if not flat_already:
            btn = one([b for b in win.descendants(control_type="Button") if aid(b) == "BasicEntryControlCloseButton" and label(b) == "Close"], "Close button")
            base = {ntui.handle(x) for x in ntui.nt_windows(pid)}
            tp2, v2 = tab_position()
            inst2 = S.get_value(by_aid(win, "BasicEntryControlInstrumentEdi", "Edit"))
            if (S.get_value(by_aid(win, "BasicEntryControlAccountSelect", "ComboBox")) != ACCOUNT or display(win) != tp or tp2 != tp
                    or " ".join(str(inst2).upper().split()) not in ("MNQ 03-27", "MNQ MAR27")
                    or [r["ID"] for r in v2["Orders"]["rows"] if r["State"] not in TERMINAL]):
                raise Unresolved("account, contract, position or open orders changed before the press; nothing pressed")
            # R109 2.11: immediately before the press, no new execution since the first look and the signed execution balance
            # equal to both position displays; otherwise nothing is pressed and the stopped reconciliation is repeated
            ids1, net1 = db_exposure()
            want = tp[1] if tp[0] == "Long" else -tp[1] if tp[0] == "Short" else 0
            if ids1 != ids0 or net1 != want or display(win) != tp:
                raise Unresolved("executions changed (%d new) or signed balance %d differs from the displays %r; nothing pressed" % (len(ids1 - ids0), net1, tp))
            pending = True   # R107 2.11: uncertain from here on: any exception leaves every window as it is (the finally block closes nothing)
            btn.iface_invoke.Invoke(); pressed = True
            print("Close pressed once at", time.strftime("%H:%M:%S"), flush=True)
            # R104 7.10: no automatic confirmation. A dialog is printed exactly and left open for the operator (dialog_confirm.py
            # with the exact title and text); the result is then CONFIRMATION PENDING and nothing else is pressed.
            dlg = []
            for _ in range(12):
                time.sleep(0.5)
                dlg = [x for x in ntui.nt_windows(pid) if ntui.handle(x) not in base and x.is_visible()]
                if dlg: break
            time.sleep(1.0)
            dlg = [x for x in ntui.nt_windows(pid) if ntui.handle(x) not in base and x.is_visible()]   # settled set
            for d in dlg:
                words = [label(t) for t in d.descendants(control_type="Text") if label(t)]
                print("dialog title:", repr(d.window_text()), "| text:", repr(" | ".join(words)), "| buttons:", [label(b) for b in d.descendants(control_type="Button")],
                      "| handle:", ntui.handle(d), flush=True)
            # R105 7.10: whatever happened after the press, nothing more is done here and the windows stay as they are
            if len(dlg) == 1:
                others = sorted(ntui.handle(x) for x in ntui.nt_windows(pid) if x.is_visible() and ntui.handle(x) != ntui.handle(dlg[0]))
                print("dialog owner:", win32gui.GetWindow(ntui.handle(dlg[0]), 4), "| Basic Entry window:", ntui.handle(win), flush=True)   # 4 = GW_OWNER
                print("other visible windows:", ",".join(str(h) for h in others), flush=True)
                print("RESULT: CONFIRMATION PENDING (one dialog left open; nothing else pressed)", flush=True)
                return 3
            # R105 7.10: no dialog or several -> unresolved until the stopped reconciliation, even if the display turns flat
            final = display(win)
            print("Basic Entry display after:", final, flush=True)
            print("RESULT: UNRESOLVED (%d dialogs after the press; Close was pressed once; reconcile while stopped before anything else)" % len(dlg), flush=True)
            return 2
    finally:
        if not pending:   # a pending confirmation stays with its Basic Entry window for the operator
            try:
                win.iface_window.Close(); time.sleep(1.0)
            except Exception as exc:
                print("window close failed:", type(exc).__name__, flush=True)
        left = [x.window_text() for x in ntui.nt_windows(pid) if ntui.handle(x) not in before and x.is_visible()]
        print("windows left open:", left, flush=True)
    after, view = tab_position()
    nonterm = [r["ID"] for r in view["Orders"]["rows"] if r["State"] not in TERMINAL]
    print("Positions tab after: DEMO", after, "| non-terminal DEMO orders", nonterm, "| cash %.2f" % cash_of(view), flush=True)
    good = after == ("Flat", 0) and not nonterm and not left and not pressed   # a press always ends above (pending or unresolved)
    print("RESULT:", "FLAT" if good else "NOT FLAT / UNRESOLVED", "(Close pressed)" if pressed else "", flush=True)
    return 0 if good else 1

if __name__ == "__main__":
    try:
        sys.exit(run())
    except (Unresolved, Stop) as exc:
        print("RESULT: UNRESOLVED:", str(exc), flush=True); sys.exit(2)
    except Exception as exc:
        print("RESULT: UNRESOLVED:", type(exc).__name__, str(exc)[:200], flush=True); sys.exit(2)
