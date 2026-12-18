# timeout=300
# DRILL COPY (drills/, 16 Dec 2026): cal_fe/tools/demo_reconcile2.py extended with MODE "PRE" (captures dynamic post-ordinary-session
# DEMO baseline snapshot before a drill) and MODE "POST" (D1/D2 stopped reconciliation against that snapshot, supporting arbitrary
# pre-drill history, both long/short drills, zero-FPX enforcement, bracket or owner/emergency manual close, and exact format-9
# update arithmetic). Read-only; never mutates the record or account. Masks DEMO numbers; never prints raw log lines.
# INCLUDE OBSERVATIONS
CASH_ONLY = "__CASH_ONLY__"
EVIDENCE = {}
MODE = "__MODE__"
DAY = "__DAY__"
ENTRY_CASH = "__ENTRY_CASH__"
RUN = "__RUN__"
DRILL = "__DRILL__"
DRILL_KIND = "__DRILL_KIND__"   # D1 or D2 (POST mode)
DRILL_SIDE = "__DRILL_SIDE__"   # 1 or -1 (POST mode)
VERIFIED_RT = "__VERIFIED_RT__" # -1 or verified round-turn USD fees (POST mode)
PRE_BASELINE = r'''__PRE_BASELINE__'''   # JSON snapshot captured by MODE="PRE" (POST mode)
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
import json, os, re, sqlite3, sys, time

def cal_faults(lines):
    """R139 E2 (calibration copy only): the one expected overnight fault of a normal calibration, "trade cash or cleanup unconfirmed
    for 60 seconds", after the NaN expected cash, the commission HOLD and the long close, at least 58 s after the cash line, is not a
    fault here; anything else is. Returns the disqualifying fault lines."""
    faults = [l for l in lines if re.match(r"\S+ \S+ additional safety fault: ", l)]
    expected = "additional safety fault: trade cash or cleanup unconfirmed for 60 seconds"
    if len(faults) != 1 or faults[0].rstrip()[24:] != expected:
        return faults
    cash = [l for l in lines if l[24:].startswith("cash expected NaN from 50565.08,")]
    if len(cash) != 1:
        return faults
    span = lines[lines.index(cash[0]) + 1:lines.index(faults[0])]
    if not any(l[24:].startswith("HOLD: commission unverified,") for l in span):
        return faults
    if not any(l[24:].startswith("closed long 1 micros,") for l in span):
        return faults
    from datetime import datetime as _cdt
    def stamp(l):
        return _cdt.strptime(l[:23], "%Y-%m-%d %H:%M:%S.%f")
    age = (stamp(faults[0]) - stamp(cash[0])).total_seconds()
    return faults if age < 58 else []
from pathlib import Path
DOCS = Path(os.environ["DRILL_TEST_DOCS"]) if os.environ.get("DRILL_TEST_DOCS") else (Path(os.path.expanduser("~")) / "Documents" / "NinjaTrader 8")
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
# ---- hardened complete account view (R101 9.5); drill-only manual closing ID exception ----
if not os.environ.get("DRILL_TEST_VIEW_JSON"):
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
MANUAL_IDS = {}
MANUAL_ORDERS = set(MANUAL_IDS) | {"747786120089"}   # the accepted manual Buy Limit of 15 Dec 09:53 (R101): blank Name, Strategy and OCO are legitimate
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
        # R105 7.8: explicit numeric commission evidence; POST allows blank name only on manual closing fills
        if not re.fullmatch(r"-?\$\d{1,3}(,\d{3})*\.\d\d", r.get("Commission") or ""): raise Unresolved("execution %s: commission %r" % (r["ID"], r.get("Commission")))
        if (r["E/X"]!="Exit" or MANUAL_IDS.get(r["Order ID"]) != r["ID"]) and not (r.get("Name") or "").strip(): raise Unresolved("execution %s: blank name" % r["ID"])
        return
    # R105 7.8: names, protective OCO and averages where required (PRE/POST allow blank name on manual orders)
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
_VIEW_CALL = 0
def account_view():
    global _VIEW_CALL
    if os.environ.get("DRILL_TEST_VIEW_JSON"):
        data = json.load(open(os.environ["DRILL_TEST_VIEW_JSON"], encoding="utf-8"))
        v = data[min(_VIEW_CALL, len(data) - 1)] if isinstance(data, list) else data
        for name in ("Orders","Executions"):
            for row in v[name]["rows"]: _fields(name,row)
        _VIEW_CALL += 1
        return v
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

def cash_sequence(pre_cash, debit, final, begin, closed):
    return sampled_cash(EVIDENCE["cash_series"], begin.date().isoformat(), pre_cash, debit,
                        float(VERIFIED_RT), final, EVIDENCE["entry_seen"], EVIDENCE["exit_seen"], begin, closed)


DBSTATE = {1: "Cancelled", 2: "Filled", 8: "Rejected"}
DBACTION = {0: "Buy", 1: "Buy to cover", 2: "Sell", 3: "Sell short"}
DBTYPE = {0: "Limit", 1: "Market", 2: "MIT", 3: "Stop Limit", 4: "Stop Market"}
D1_HOLD_CONN_RE = re.compile(
    r"^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d{3} HOLD: "
    r"(?:connection lost, orders \w+, prices \w+|order or price connection unavailable)"
    r", reconcile orders, fills, positions and cash manually before restart \(no new entries until restart\)$"
)
D1_ALLOWED_FAULTS = (
    re.compile(r"^additional safety fault: protection unverified for 15 seconds with open exposure, check closing orders and connection$"),
    re.compile(r"^additional safety fault: manual recovery, all authored order actions disabled until restart$"),
    re.compile(r"^additional safety fault: commission unverified, reconcile calibration trade and cash manually$"),
    re.compile(r"^additional safety fault: trade cash or cleanup unconfirmed for 60 seconds$"),
    re.compile(r"^additional safety fault: zero-net trade unconfirmed for 60 seconds, reconcile cash and orders manually$"),
    re.compile(r"^additional safety fault: connection lost, orders \w+, prices \w+, reconcile orders, fills, positions and cash manually before restart$"),
    re.compile(r"^additional safety fault: order or price connection unavailable, reconcile orders, fills, positions and cash manually before restart$"),
)
D2_ALLOWED_FAULTS = (
    re.compile(r"^additional safety fault: manual recovery, all authored order actions disabled until restart$"),
)
def _num_eq(a, b, tol=1e-6):
    try: return abs(float(a) - float(b)) <= tol
    except Exception: return False

def order_evidence(lines, earlier, signal, current, od, ex, ts, issue):
    aliases = submission_aliases(lines, od, ex, ts, issue, earlier)
    reserved = {str(o[0]) for o in od} | {str(v) for x in ex for v in x[8:10]}
    expected = {}
    for order in current:
        label = order[1]
        if label in BRACKETS:
            if label in expected:
                issue("ambiguous protective order")
            expected[label] = (str(order[0]), {1:"BuyToCover", 2:"Sell", 0:"Buy"}.get(order[2]),
                               order[9] or 0, order[8] or 0, order[7], order[5])
    if not bracket_evidence(lines, signal, expected, reserved, earlier):
        issue("inconsistent bracket evidence")
    for line in lines:
        msg = line[24:]
        if not msg.startswith(("order ", "retaining account evidence ", "waiting: unresolved account evidence ")):
            continue
        if not re.match(ts, line):
            issue("invalid callback timestamp")
        event = re.fullmatch(ORDER_EVENT, msg)
        retained = re.fullmatch(RETAINED, msg) or re.fullmatch(WAITING, msg)
        if event:
            name, oid = event[2], event[1]
        elif retained:
            name, oid = retained[1], aliases.get((retained[1], retained[2]), retained[2])
        else:
            issue("malformed order evidence")
            continue
        if name not in BRACKETS and not any(name == row[1] and oid == str(row[0]) for row in current):
            issue("unpaired order evidence")
    return aliases


def submission_aliases(lines, od, ex, ts, issue, earlier=()):
    """Resolve only return IDs. Keep every callback, fill and OCO on its original ID."""
    returns = {}
    for i, line in enumerate(lines):
        m = re.fullmatch(r"(?:entry return (\S+)|(FPX\S+) returned order) (\S*)", line[24:])
        if m:
            returns.setdefault(m[1] or m[2], []).append((i, m[3]))

    aliases = {}
    db_ids = {str(o[0]) for o in od} | {str(v) for x in ex for v in x[8:10]}
    for name, outcomes in returns.items():
        if len(outcomes) != 1:
            issue("duplicate order return")
            continue
        start, temp = outcomes[0]
        # A different numeric ID is a mismatch, even if padded to 32 digits.
        if temp.isdigit() or not re.fullmatch(r"[0-9a-f]{32}", temp):
            continue
        matches = [o for o in od if o[1] == name]
        if len(matches) != 1:
            issue("return name missing or ambiguous")
            continue
        final = str(matches[0][0])
        if temp == final:
            continue
        if temp in db_ids:
            issue("temporary ID conflicts with database")
            continue

        # Check the whole run, including earlier reservations and repeated callbacks.
        retained = f"retaining account evidence {name} {temp} Initialized filled 0"
        token = re.compile(r"\b" + temp + r"\b")
        if any(temp in row for row in earlier):
            issue("temporary ID reused in previous history")
            continue
        observed = seen_final = seen_retention = False
        for i, line in enumerate(lines):
            text = line[24:]
            if i != start and token.search(text):
                if not (start < i and not seen_final and not seen_retention and text == retained):
                    issue("temporary ID reused or inconsistent evidence")
                    break
                seen_retention = True
            if text.startswith("execution ") and " order " + final + " " in text:
                if i <= start:
                    issue("execution before temporary return")
                    break
                seen_final = True
            if text.startswith("retaining account evidence " + name + " "):
                if text != retained and not (seen_final and re.fullmatch(
                        r"retaining account evidence " + re.escape(name + " " + final) + r" \w+ filled \d+", text)):
                    issue("inconsistent retained order ID")
                    break
            if not text.startswith("order "):
                continue
            event = re.fullmatch(ORDER_EVENT, text)
            if not event or not re.match(ts, line):
                issue("malformed order callback")
                break
            oid, label = event[1], event[2]
            if oid == final and label != name:
                issue("final order ID used for another name")
                break
            if label != name or not oid:
                continue
            if oid != final or i <= start:
                issue("conflicting or earlier final order ID")
                break
            link = name.split("_", 1)[1] if name.startswith("FPX") and "_" in name else ""
            order = matches[0]
            action = {0: "Buy", 1: "BuyToCover", 2: "Sell", 3: "SellShort"}.get(order[2])
            if (event[3] != link or event[4] != action or event[5] == "Rejected" or
                    int(event[6]) != order[4] or int(event[7]) > order[5] or
                    float(event[8]) != order[9] or float(event[9]) != order[8] or
                    event[10] != (order[7] or "")):
                issue("return order callback mismatch")
                break
            observed = seen_final = True
        else:
            if observed:
                aliases[name, temp] = final
            else:
                issue("temporary ID missing later final order")
    return aliases


def run():
    if MODE not in ("FLAT", "CAL", "ACCOUNT", "PRE", "POST") or (MODE not in ("ACCOUNT", "PRE") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", DAY)):
        raise Unresolved("MODE/DAY not filled in")
    pre_snap = None
    if MODE == "POST":
        try: pre_snap = json.loads(PRE_BASELINE)
        except Exception as e: raise Unresolved("invalid PRE_BASELINE JSON: %s" % e)
        if DRILL_KIND not in ("D1", "D2") or DRILL_SIDE not in ("1", "-1") or not RUN:
            raise Unresolved("POST requires DRILL_KIND (D1|D2), DRILL_SIDE (1|-1) and RUN")
    checks = []
    def ok(name, cond, detail=""): checks.append((bool(cond), name, detail))
    con = sqlite3.connect(DB, uri=True, timeout=2)
    Q_EX = "SELECT Time, IsEntry, IsExit, Quantity, Price, Commission, Fee, Name, OrderId, ExecutionId, MarketPosition, Instrument FROM Executions WHERE Account=? ORDER BY Time, Id"
    Q_OD = "SELECT OrderId, Name, OrderAction, OrderType, Quantity, Filled, OrderState, Oco, LimitPrice, StopPrice, Time, Instrument, AvgFillPrice FROM Orders WHERE Account=? ORDER BY Time, Id"
    ex = con.execute(Q_EX, (AID,)).fetchall()
    od = con.execute(Q_OD, (AID,)).fetchall()
    con.close()
    db_exec = {str(r[9]) for r in ex}; db_orders = {str(r[0]) for r in od}
    fin = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and v == v and abs(v) != float("inf")
    for r in ex: ok("execution %s: numeric commission and fee in the database" % r[9], fin(r[5]) and fin(r[6]), (r[5], r[6]))
    for r in od: ok("order %s: average consistent with its fills (no NULL)" % r[0], fin(r[12]) and ((r[5] == 0 and r[12] == 0) or (r[5] > 0 and r[12] > 0)), (r[5], r[12]))
    for r in od: ok("order id well formed", re.fullmatch(r"\d{6,}", str(r[0] or "")), r[0])
    for r in ex: ok("execution ids well formed", re.fullmatch(r"\d{6,}_\d+", str(r[9] or "")) and re.fullmatch(r"\d{6,}", str(r[8] or "")), (r[9], r[8]))
    ok("unique database execution IDs", len(db_exec) == len(ex)); ok("unique database order IDs", len(db_orders) == len(od))
    if MODE == "PRE":
        new_ex, new_od = [], []
        base_instr = {r[11] for r in ex}
    elif MODE == "POST":
        pre_ex_set = set(pre_snap["exec_ids"]); pre_od_set = set(pre_snap["order_ids"])
        new_ex = [r for r in ex if str(r[9]) not in pre_ex_set]; new_od = [r for r in od if str(r[0]) not in pre_od_set]
        ok("all %d pre-drill executions present" % len(pre_ex_set), pre_ex_set <= db_exec, len(pre_ex_set - db_exec))
        ok("all %d pre-drill orders present" % len(pre_od_set), pre_od_set <= db_orders, len(pre_od_set - db_orders))
        for r in od:
            oid = str(r[0])
            if oid in pre_snap.get("order_terms", {}):
                cur_t = [r[1] or "", r[2], r[3], r[4], r[5], r[6], r[7] or "", float(r[8] or 0), float(r[9] or 0), int(r[10]), r[11], round(float(r[12] or 0), 6)]
                ok("pre-drill order %s unchanged" % oid, cur_t == pre_snap["order_terms"][oid], oid)
        for r in ex:
            eid = str(r[9])
            if eid in pre_snap.get("exec_terms", {}):
                cur_e = [int(r[0]), r[1], r[2], r[3], float(r[4]), float(r[5] or 0), float(r[6] or 0), r[7] or "", str(r[8]), r[10], r[11]]
                ok("pre-drill execution %s unchanged" % eid, cur_e == pre_snap["exec_terms"][eid], eid)
        base_instr = {r[11] for r in ex if str(r[9]) in pre_ex_set} or {r[11] for r in new_ex}
    else:
        new_ex = [r for r in ex if str(r[9]) not in BASE_EXEC]; new_od = [r for r in od if str(r[0]) not in BASE_ORDERS]
    if MODE != "POST":
        ok("5 baseline executions present", BASE_EXEC <= db_exec, sorted(BASE_EXEC - db_exec))
        ok("9 baseline orders present", BASE_ORDERS <= db_orders, sorted(BASE_ORDERS - db_orders))
        for r in od:
            if str(r[0]) in BASE_ORDER_TERMS:
                ok("baseline order %s unchanged" % r[0], tuple([r[1] or "", r[2], r[3], r[4], r[5], r[6], r[7] or "", float(r[8] or 0), float(r[9] or 0)]) == BASE_ORDER_TERMS[str(r[0])], r[1:10])
        for r in ex:
            if str(r[9]) in BASE_EXEC_TERMS:
                ok("baseline execution %s unchanged" % r[9], (r[1], r[2], r[3], float(r[4]), r[7] or "", str(r[8]), r[10]) == BASE_EXEC_TERMS[str(r[9])], r[1:11])
        for r in ex:
            if str(r[9]) in BASE_EXEC_EXTRA:
                ok("baseline execution %s: contract, time, fees frozen" % r[9], r[11] == BASE_INSTRUMENT and (int(r[0]), float(r[5] or 0), float(r[6] or 0)) == BASE_EXEC_EXTRA[str(r[9])], (r[11], r[0], r[5], r[6]))
        for r in od:
            if str(r[0]) in BASE_ORDER_EXTRA:
                ok("baseline order %s: contract, time, average frozen" % r[0], r[11] == BASE_INSTRUMENT and int(r[10]) == BASE_ORDER_EXTRA[str(r[0])][0]
                   and abs(float(r[12] or 0) - BASE_ORDER_EXTRA[str(r[0])][1]) < 1e-6, (r[11], r[10], r[12]))
        base_instr = {r[11] for r in ex if str(r[9]) in BASE_EXEC}
    for r in od:
        units = sum(e[3] for e in ex if str(e[8]) == str(r[0]))
        ok("order %s fills equal its executions" % r[0], r[5] == units, (r[5], units))
    print("new executions %d, new orders %d" % (len(new_ex), len(new_od)), flush=True)
    for r in new_ex: print("   exec", [str(x) for x in r[1:]], "| time", r[0], flush=True)
    for r in new_od: print("   order", [str(x) for x in r], flush=True)
    recs = sorted(p for p in (DOCS / "FastEval50K").glob("DEMO*.txt") if re.fullmatch(r"DEMO\d+\.txt", p.name))
    def phys_lines(s):
        ls = re.split(r"\r\n|\r|\n", s)
        return ls[:-1] if ls and ls[-1] == "" else ls
    lines = phys_lines(recs[0].read_bytes().decode("utf-8-sig", errors="replace")) if len(recs) == 1 and MODE != "ACCOUNT" else []
    keys = [l.split("=", 1)[0] for l in lines if "=" in l]
    rec = dict(l.split("=", 1) for l in lines if "=" in l)
    if MODE != "ACCOUNT":
        ok("record belongs to the selected account", len(recs) == 1 and recs[0].stem == ACCOUNT and rec.get("account") == ACCOUNT)
        ok("record has exactly the 17 keys in 17 physical lines, one '=' each, no duplicates", sorted(keys) == sorted(KEYS17) and len(keys) == 17
           and len(lines) == 17 and all(l.count("=") == 1 for l in lines), (len(lines), sorted(keys)))
        print("record:", " | ".join("%s=%s" % (k, rec.get(k)) for k in KEYS17 if k != "account"), flush=True)
        for k, v in (("format", "9"), ("mode", "evaluation"), ("FundedVersion", "10")):
            ok("record %s=%s" % (k, v), rec.get(k) == v, rec.get(k))
        if MODE == "PRE":
            ok("pre-drill record clean (status empty, recoveryRequired=0, pending empty)",
               rec.get("status") == "" and rec.get("recoveryRequired") == "0" and rec.get("pendingSignal") == "" and rec.get("pendingDate") == "",
               (rec.get("status"), rec.get("recoveryRequired"), rec.get("pendingSignal"), rec.get("pendingDate")))
            ok("pre-drill record dates agree", len({rec.get(k) for k in ("lastEod", "confirmedDate", "modelDate", "dayPnlDate")}) == 1
               and bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", rec.get("lastEod") or "")), rec.get("lastEod"))
            if DAY:
                for k in ("lastEod", "confirmedDate", "modelDate", "dayPnlDate"):
                    ok("record %s=%s" % (k, DAY), rec.get(k) == DAY, rec.get(k))
        elif MODE == "POST":
            for k in ("start", "floor", "confirmedProfit", "modelProfit", "dayPnl"):
                ok("record %s matches pre-drill baseline" % k, _num_eq(rec.get(k), pre_snap[k]), (rec.get(k), pre_snap[k]))
            for k in ("lastEod", "confirmedDate", "modelDate", "dayPnlDate"):
                ok("record %s=%s" % (k, DAY), rec.get(k) == DAY, rec.get(k))
        else:
            for k, v in (("start", "50565.08"), ("floor", "-2000"), ("confirmedProfit", "0"), ("modelProfit", "0"), ("dayPnl", "0")):
                ok("record %s=%s" % (k, v), rec.get(k) == v, rec.get(k))
            for k in ("lastEod", "confirmedDate", "modelDate", "dayPnlDate"): ok("record %s=%s" % (k, DAY), rec.get(k) == DAY, rec.get(k))
    view = account_view()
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
               and t["Action"] in ({0: ("Buy", "Buy to cover"), 1: ("Sell", "Sell short")}.get(r[10], ())) and t["E/X"] == ("Entry" if r[1] == 1 and r[2] == 0 else "Exit" if r[2] == 1 and r[1] == 0 else "?")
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
    from datetime import datetime as _dt, timedelta as _td
    utc = lambda ticks: _dt(1, 1, 1) + _td(microseconds=int(ticks) // 10)
    ct = lambda ticks: utc(ticks) - _td(hours=6)   # Central Standard Time in December (UTC-6)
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
    def snapshot():
        snap = {
            "cash": round(cash, 2),
            "start": rec.get("start", ""),
            "floor": rec.get("floor", ""),
            "confirmedProfit": rec.get("confirmedProfit", ""),
            "modelProfit": rec.get("modelProfit", ""),
            "dayPnl": rec.get("dayPnl", ""),
            "lastEod": rec.get("lastEod", ""),
            "exec_ids": sorted(db_exec),
            "order_ids": sorted(db_orders),
            "exec_terms": {str(r[9]): [int(r[0]), r[1], r[2], r[3], float(r[4]), float(r[5] or 0), float(r[6] or 0), r[7] or "", str(r[8]), r[10], r[11]] for r in ex},
            "order_terms": {str(r[0]): [r[1] or "", r[2], r[3], r[4], r[5], r[6], r[7] or "", float(r[8] or 0), float(r[9] or 0), int(r[10]), r[11], round(float(r[12] or 0), 6)] for r in od},
        }
        snap["manual_ids"] = MANUAL_IDS
        return snap
    if MODE == "PRE":
        try:
            exp_cash = float(rec.get("start", "nan")) + float(rec.get("confirmedProfit", "nan"))
        except Exception:
            exp_cash = float("nan")
        ok("pre-drill cash agrees with record start + confirmedProfit", abs(cash - exp_cash) < 0.005, (cash, exp_cash))
        snap = snapshot()
        print("BASELINE_JSON: " + json.dumps(snap, separators=(",", ":"), sort_keys=True), flush=True)
    elif MODE == "POST":
        sig = rec.get("pendingSignal", "")
        side_int = int(DRILL_SIDE)
        entry_prefix = "FPL" if side_int == 1 else "FPS"
        ok("drill marker retained", rec.get("status") == "RECOVERY" and rec.get("recoveryRequired") == "1" and rec.get("pendingDate") == DAY
           and re.fullmatch(entry_prefix + r"\d+_[0-9a-f]{32}", sig or ""), (rec.get("status"), rec.get("recoveryRequired"), rec.get("pendingDate"), sig))
        TS = r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d{3} "
        lt = lambda l: _dt.strptime(l[:23], "%Y-%m-%d %H:%M:%S.%f")
        logs = sorted(p for p in (DOCS / "FastEval50K").glob("DEMO*.log") if re.fullmatch(r"DEMO\d+\.log", p.name))
        ok("exactly one account log, of the selected account", len(logs) == 1 and logs[0].stem == ACCOUNT, len(logs))
        loglines = logs[0].read_text(errors="replace").splitlines() if len(logs) == 1 else []
        su = [i for i, l in enumerate(loglines) if re.match(TS + r"startup " + re.escape(ACCOUNT) + r" MNQ (03-27|MAR27), run=" + re.escape(RUN) + r",", l)]
        st = [i for i, l in enumerate(loglines) if re.match(TS + r"watchdog stopped, ", l) and l.rstrip().endswith(", run=" + RUN)]
        ok("run %s: one startup on the selected account and one stop line" % (RUN[:8] or "?"), bool(RUN) and len(su) == 1 and len(st) == 1 and st[0] > su[0], (len(su), len(st)))
        seg = loglines[su[0]:st[0] + 1] if len(su) == 1 and len(st) == 1 else []
        pre = []
        if len(su) == 1:
            k = su[0] - 1
            while k >= 0 and not re.match(TS + r"(watchdog stopped, |startup )", loglines[k]): k -= 1
            pre = loglines[k + 1:su[0]]
        drills_l = [l for l in pre if re.match(TS + r"Simulation drills enabled on ", l)]
        ok("one drill authorisation before the run's startup: %s Chicago, DrillOnly=True" % DRILL,
           len(drills_l) == 1 and drills_l[0].rstrip().endswith(" Simulation drills enabled on %s at %s Chicago, DrillOnly=True" % (ACCOUNT, DRILL)), len(drills_l))
        marks = [l for l in seg if re.match(TS + r"recovery marker installed for ", l)]
        subs = [l for l in seg if re.match(TS + r"submitting \w+ entry ", l)]
        ok("one reservation in the run, for the pending signal", len(marks) == 1 and (" for " + sig + ", entry cutoff CT ") in marks[0], len(marks))
        ok("one submission in the run: drill entry side %s qty 1 stop 40 target 80 ticks" % DRILL_SIDE,
           len(subs) == 1 and (" submitting drill entry " + sig + " side " + DRILL_SIDE + " qty 1 stop 40 target 80 ticks, ") in subs[0], len(subs))
        fpx_pat = re.compile(r"FPX[1-9][0-9]*_" + re.escape(sig))
        fpx_lines = [l for l in seg if re.search(r"FPX\S* (returned|submission uncertain)", l)]
        ok("zero FPX submissions logged in %s run" % DRILL_KIND, not fpx_lines, len(fpx_lines))
        holds = [l.rstrip() for l in seg if re.match(TS + r"HOLD: ", l)]
        faults = [l.rstrip() for l in seg if re.match(TS + r"additional safety fault: ", l)]
        if DRILL_KIND == "D1":
            ok("D1: primary HOLD is connection-loss HOLD", len(holds) == 1 and bool(D1_HOLD_CONN_RE.match(holds[0])), len(holds))
            ok("D1: no unauthorized requests",no_requests(seg))
            bad_f = [f for f in faults if not any(p.match(f[24:]) for p in D1_ALLOWED_FAULTS)]
            ok("D1: no unexpected safety fault in the run", not bad_f, len(bad_f))
        else:
            ok("D2: no unexpected HOLD before NinjaTrader exit", not holds and no_requests(seg), len(holds))
            bad_f = [f for f in faults if not any(p.match(f[24:]) for p in D2_ALLOWED_FAULTS)]
            ok("D2: no unexpected safety fault before NinjaTrader exit", not faults, len(faults))
        fpx_od = [o for o in new_od if fpx_pat.fullmatch(o[1] or "") or (o[1] or "").startswith("FPX")]
        ok("zero FPX orders in database for %s" % DRILL_KIND, not fpx_od, len(fpx_od))
        entries = [r for r in new_ex if r[1] == 1 and r[2] == 0]; exits = [r for r in new_ex if r[2] == 1 and r[1] == 0]
        ok("exactly two new executions: one entry and one exit", len(new_ex) == 2 and len(entries) == 1 and len(exits) == 1, (len(new_ex), len(entries), len(exits)))
        stops = [o for o in new_od if o[1] == "Stop loss"]; targets = [o for o in new_od if o[1] == "Profit target"]
        entry_ods = [o for o in new_od if o[1] == sig]
        er = [l for l in seg if l[24:].startswith("entry return ")]
        # POST previously needed no return. Leave an absent or null return alone.
        aliases = order_evidence(seg, loglines[:su[0]] if su else [], sig, new_od, od, ex, TS, lambda reason: ok(reason, False))
        if er and not (len(er) == 1 and er[0][24:] == f"entry return {sig} null"):
            ret = re.fullmatch(TS + r"entry return (\S+) (\S+)", er[0])
            ok("one entry return for the drill signal and order ID", len(er) == 1 and ret and ret[1] == sig
               and len(entry_ods) == 1 and aliases.get((sig, ret[2]), ret[2]) == str(entry_ods[0][0]))
        manual_ods = [o for o in new_od if o not in entry_ods and o not in stops and o not in targets and o not in fpx_od]
        ok("new orders: 1 entry, 1 stop, 1 target, and 0 or 1 manual/emergency closer",
           len(entry_ods) == 1 and len(stops) == 1 and len(targets) == 1 and len(manual_ods) <= 1,
           (len(entry_ods), len(stops), len(targets), len(manual_ods)))
        ok("every new execution and order on the contract", len(base_instr) == 1 and all(r[11] in base_instr for r in new_ex) and all(o[11] in base_instr for o in new_od),
           (len(base_instr), len(new_ex), len(new_od)))
        if len(entries) == 1 and len(exits) == 1:
            e, x = entries[0], exits[0]
            begin,down,end = (_dt.fromisoformat(EVIDENCE[k]) for k in ("begin","down","end"))
            scheduled = _dt.fromisoformat(DAY+"T"+DRILL)-_td(days=1)
            latest = _dt.fromisoformat(str(scheduled.date())+"T"+EVIDENCE["latest"])
            ok("dispatch and fill within scheduled run before fault", len(marks)==len(subs)==1 and
               lt(seg[0])<=lt(marks[0])<=lt(subs[0])<=ct(e[0])<=latest and scheduled<=lt(marks[0])
               and ct(e[0])<begin<=down<=ct(x[0]) and begin<=lt(seg[-1]) and
               ct(x[0])<_dt.fromisoformat(DAY+"T17:00:00") and str(e[9])==EVIDENCE["entry"])
            if DRILL_KIND=="D1":
                ok("D1: actual outage, reconnect and timer observations",bool(seg) and
                   observations(seg,ct(e[0]).replace(microsecond=0),begin,end,lt(seg[-1]),ct(x[0])))
            exp_e_mp, exp_x_mp = (0, 1) if side_int == 1 else (1, 0)
            ok("entry qty 1 before exit qty 1 with matching sides",
               e[10] == exp_e_mp and x[10] == exp_x_mp and e[3] == 1 and x[3] == 1 and int(e[0]) < int(x[0]) and e[9] != x[9], (e[10], x[10], e[0], x[0]))
            ok("on-tick, positive execution prices", all(r[4] > 0 and abs(r[4] * 4 - round(r[4] * 4)) < 1e-9 for r in new_ex), [r[4] for r in new_ex])
            ok("entry execution named as pending signal", e[7] == sig, (e[7], sig))
            byid = {str(o[0]): o for o in new_od}
            eo, xo = byid.get(str(e[8])), byid.get(str(x[8]))
            ok("entry and closing orders are distinct new orders", eo is not None and xo is not None and eo[0] != xo[0])
            exp_entry_act = ("Buy",) if side_int == 1 else ("Sell short", "Sell")
            exp_close_act = ("Sell",) if side_int == 1 else ("Buy to cover", "Buy")
            ok("entry order: Market 1 Filled named as signal", eo is not None and eo[1] == sig and DBACTION.get(eo[2]) in exp_entry_act
               and DBTYPE.get(eo[3]) == "Market" and eo[4] == 1 and eo[5] == 1 and DBSTATE.get(eo[6]) == "Filled", eo and (eo[1], eo[2], eo[3], eo[4], eo[5], eo[6]))
            if len(stops) == 1 and len(targets) == 1:
                so, to = stops[0], targets[0]
                ok("original protective pair",EVIDENCE["legs"]=={"stop":str(so[0]),"target":str(to[0])})
                if str(x[8])==str(to[0]):
                    ok("target execution at limit or better",side_int*(x[4]-to[8])>=0)
                exp_stop = e[4] - 10.0 * side_int; exp_tgt = e[4] + 20.0 * side_int
                ok("stop: Stop Market 1 at entry %+.2f" % (-10.0 * side_int), DBACTION.get(so[2]) in exp_close_act and DBTYPE.get(so[3]) == "Stop Market"
                   and so[4] == 1 and abs((so[9] or 0) - exp_stop) < 1e-6, (so[2], so[3], so[4], so[9], e[4]))
                ok("target: Limit 1 at entry %+.2f" % (20.0 * side_int), DBACTION.get(to[2]) in exp_close_act and DBTYPE.get(to[3]) == "Limit"
                   and to[4] == 1 and abs((to[8] or 0) - exp_tgt) < 1e-6, (to[2], to[3], to[4], to[8], e[4]))
                ok("stop and target share one OCO = entry execution ID", so[7] and so[7] == to[7] and so[7] == str(e[9]), (so[7], to[7], e[9]))
                ok("only stop and target own that OCO", sorted(str(o[0]) for o in new_od if (o[7] or "") == so[7]) == sorted([str(so[0]), str(to[0])]))
            closer = xo[1] if xo else None
            kind = "target" if closer == "Profit target" else "stop" if closer == "Stop loss" else ("manual" if xo in manual_ods else None)
            ok("closing order identified (%s)" % kind, kind is not None, closer)
            ok("identities and averages",eo and xo and x[7]==xo[1] and
               all(str(r[9]).split("_")[0]==str(r[8]) and abs(byid[str(r[8])][12]-r[4])<1e-6 for r in (e,x)))
            ok("no unused fourth order",len(new_od)==3+(kind=="manual") and len(manual_ods)==(kind=="manual"))
            if kind == "manual" and xo is not None:
                h=EVIDENCE["handoff"]
                ok("independently authorized manual Market close", h.get("run")==RUN and h.get("exclusive") is True and h.get("verified") is True
                   and h.get("route") in ("owner","emergency") and str(xo[0])==h.get("order_id")
                   and str(x[9])==h.get("execution_id") and DBTYPE.get(xo[3])=="Market" and x[3]==xo[4]==1
                   and end<=_dt.fromisoformat(h["authorized_ct"])<=ct(xo[10]) and _dt.fromisoformat(h["authorized_ct"])<=ct(x[0]))
                ok("manual closer has closing action and no OCO", DBACTION.get(xo[2]) in exp_close_act and not (xo[7] or ""), (xo[2], xo[7]))
            for o in new_od:
                fills = sum(r[3] for r in new_ex if str(r[8]) == str(o[0]))
                ok("order %s fills match executions" % o[0], o[4] == 1 and o[5] == fills and ((DBSTATE.get(o[6]) == "Filled" and fills == 1) or (DBSTATE.get(o[6]) == "Cancelled" and fills == 0)),
                   (o[4], o[5], fills, o[6]))
            filled = sorted(str(o[0]) for o in new_od if DBSTATE.get(o[6]) == "Filled")
            ok("exactly entry and closing order filled", eo is not None and xo is not None and filled == sorted([str(eo[0]), str(xo[0])]), filled)
        signed = [(r[3] if r[10] == 0 else -r[3], r[4]) for r in new_ex]
        net = sum(q for q, _ in signed); gross = -sum(q * p for q, p in signed) * 2.0
        ok("new executions net to zero", net == 0, net)
        time.sleep(0 if os.environ.get("DRILL_TEST_VIEW_JSON") else 15)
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
        if all(g for g, _, _ in checks):
            pre_cash = float(pre_snap["cash"]); start_b = float(pre_snap["start"])
            charges = round(pre_cash + gross - cash2, 2)
            new_conf = round(cash2 - start_b, 2)
            new_model = round(float(pre_snap["modelProfit"]) + gross - 2.0, 2)
            new_day = round(float(pre_snap["dayPnl"]) + gross - 2.0, 2)
            print("drill arithmetic: kind %s | pre_cash %.2f | gross %.2f | final_cash %.2f | charges %.2f | new_confirmedProfit %.2f | new_modelProfit %.2f | new_dayPnl %.2f"
                  % (DRILL_KIND, pre_cash, gross, cash2, charges, new_conf, new_model, new_day), flush=True)
            rt,co=float(VERIFIED_RT),float(CASH_ONLY)
            posted=sum(r[5]+r[6] for r in new_ex)
            fee_ok=(rt>0 and charges>=0 and abs(charges-rt)<=.005 and all(r[5]>=0 and r[6]>=0 for r in new_ex))
            if co==-1:
                fee_ok=fee_ok and abs(posted-rt)<=.005
            else:
                fee_ok=fee_ok and posted==0 and 0<=co<=rt and bool(ENTRY_CASH) and abs(pre_cash-float(ENTRY_CASH)-co)<=.005
                fee_ok=fee_ok and cash_sequence(pre_cash,co,cash2,begin,ct(x[0]))
                if (rt, co) == (1.88, .94):
                    fee_ok = fee_ok and cash_events(seg, pre_cash, co, rt, cash2, ct(e[0]), ct(x[0]), begin)
            ok("verified fee posting",fee_ok)
            print("fee_check_ok=%s" % fee_ok)
            if not fee_ok:
                print("POSTING UNVERIFIED")
            else:
                status = "PASSED" if new_conf>=3000.-1e-6 else "FAILED" if new_conf<=float(pre_snap["floor"]) else ""
                replacement=dict(rec,status=status,recoveryRequired="0",pendingSignal="",pendingDate="",
                                 confirmedProfit=new_conf,modelProfit=new_model,dayPnl=new_day)
                del replacement["account"]
                print("REPLACEMENT_JSON: "+json.dumps(replacement))
                archive=snapshot()
                archive.update(confirmedProfit=new_conf,modelProfit=new_model,dayPnl=new_day)
                print("HISTORY_JSON: "+json.dumps(archive))
        else:
            print("drill arithmetic withheld until every identity check passes", flush=True)
    elif MODE in ("FLAT", "ACCOUNT"):
        ok("no new execution", not new_ex); ok("no new order", not new_od)
        ok("cash unchanged at 50565.08", abs(cash - BASE_CASH) < 0.005, cash)
        if MODE == "FLAT":
            for k, v in (("status", ""), ("recoveryRequired", "0"), ("pendingSignal", ""), ("pendingDate", "")):
                ok("record %s=%r" % (k, v), rec.get(k) == v, rec.get(k))
    else:
        sig = rec.get("pendingSignal", "")
        ok("calibration marker retained", rec.get("status") == "RECOVERY" and rec.get("recoveryRequired") == "1" and rec.get("pendingDate") == DAY
           and re.fullmatch(r"FPL\d+_[0-9a-f]{32}", sig or ""), (rec.get("status"), rec.get("recoveryRequired"), rec.get("pendingDate"), sig))
        # ---- R107 2.5/2.8/2.9: the run's own log, read first and independently of the execution count ----
        # The bot writes "yyyy-MM-dd HH:mm:ss.fff <text>" in the box's local time, Central (v3 exit: log 08:30:00, database 14:30:00.179 UTC).
        TS = r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d{3} "
        lt = lambda l: _dt.strptime(l[:23], "%Y-%m-%d %H:%M:%S.%f")
        logs = sorted(p for p in (DOCS / "FastEval50K").glob("DEMO*.log") if re.fullmatch(r"DEMO\d+\.log", p.name))
        ok("exactly one account log, of the selected account", len(logs) == 1 and logs[0].stem == ACCOUNT, len(logs))
        loglines = logs[0].read_text(errors="replace").splitlines() if len(logs) == 1 else []
        su = [i for i, l in enumerate(loglines) if re.match(TS + r"startup " + re.escape(ACCOUNT) + r" MNQ (03-27|MAR27), run=" + re.escape(RUN) + r",", l)]
        st = [i for i, l in enumerate(loglines) if re.match(TS + r"watchdog stopped, ", l) and l.rstrip().endswith(", run=" + RUN)]
        ok("run %s: one startup on the selected account and one stop line" % (RUN[:8] or "?"), RUN and len(su) == 1 and len(st) == 1 and st[0] > su[0], (len(su), len(st)))
        seg = loglines[su[0]:st[0] + 1] if len(su) == 1 and len(st) == 1 else []
        pre = []
        if len(su) == 1:
            k = su[0] - 1
            while k >= 0 and not re.match(TS + r"(watchdog stopped, |startup )", loglines[k]): k -= 1
            pre = loglines[k + 1:su[0]]
        drills = [l for l in pre if re.match(TS + r"Simulation drills enabled on ", l)]
        ok("one drill authorisation before the run's startup: the selected account at %s Chicago, DrillOnly=True" % DRILL,
           len(drills) == 1 and drills[0].rstrip().endswith(" Simulation drills enabled on %s at %s Chicago, DrillOnly=True" % (ACCOUNT, DRILL)), len(drills))
        sched = _dt.strptime((_dt.strptime(DAY, "%Y-%m-%d") - _td(days=1)).strftime("%Y-%m-%d") + " " + DRILL, "%Y-%m-%d %H:%M")   # 18:30 CT the evening before the trading date
        tol = _td(seconds=2)   # the log and the Simulation fills both use the box clock
        marks = [l for l in seg if re.match(TS + r"recovery marker installed for ", l)]
        subs = [l for l in seg if re.match(TS + r"submitting \w+ entry ", l)]
        ok("one reservation in the run, for the pending signal", len(marks) == 1 and (" for " + sig + ", entry cutoff CT ") in marks[0], len(marks))
        ok("one submission in the run: drill entry long 1, stop 40, target 80 ticks",
           len(subs) == 1 and (" submitting drill entry " + sig + " side 1 qty 1 stop 40 target 80 ticks, ") in subs[0], len(subs))
        tsub = None; deadline = None
        if len(marks) == 1 and len(subs) == 1:
            m = re.search(r", entry cutoff CT (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)$", marks[0].rstrip())
            cutoff = _dt.strptime(m.group(1), "%Y-%m-%dT%H:%M:%S") if m else None
            m2 = re.search(r", CT deadline (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d), ", subs[0])
            deadline = _dt.strptime(m2.group(1), "%Y-%m-%dT%H:%M:%S") if m2 else None
            tm, tsub = lt(marks[0]), lt(subs[0])
            # R109 2.8: the drill's entry cutoff is the session cutoff EntryCutoff(4, DAY) = min(session end 16:00 - 30 min, SafetyFlat 15:30)
            # = DAY 15:30:00; the ten-minute hold deadline is separate ("CT deadline" = submission + DrillHoldMinutes).
            ok("reservation then submission within 60 s of the scheduled %s bar close" % DRILL, sched <= tm <= tsub <= sched + _td(seconds=60), (str(tm), str(tsub)))
            ok("entry cutoff = %s 15:30:00 (session cutoff) and the submission before it" % DAY,
               cutoff == _dt.strptime(DAY + " 15:30:00", "%Y-%m-%d %H:%M:%S") and tsub <= cutoff, str(cutoff))
            ok("hold deadline = submission + 10 minutes (CT deadline in the submission line)",
               deadline is not None and _td(minutes=10) - tol <= deadline - tsub.replace(microsecond=0) <= _td(minutes=10) + tol, (str(tsub), str(deadline)))
        aliases = order_evidence(seg, loglines[:su[0]] if su else [], sig, new_od, od, ex, TS, lambda reason: ok(reason, False))
        # R109 2.10: every outcome-like FPX line is parsed strictly first; malformed, null, uncertain, other-signal or repeated outcomes fail.
        # Diagnostics ("exit (...) submission uncertain, awaiting FPX...", "checking FPX...") do not put the FPX name before the outcome.
        fpx_pat = re.compile(r"FPX([1-9][0-9]*)_" + re.escape(sig))
        like = [(l, mm) for l in seg for mm in [re.search(r"(FPX\S*) (returned|submission uncertain)", l)] if mm]
        strict = re.compile(r"(FPX[1-9][0-9]*_" + re.escape(sig) + r") (returned order (\d{6,}|[0-9a-f]{32})|returned null, requires terminal acknowledgement and executions|submission uncertain: .+)$")
        parsed = [(l, strict.match(l[mm.start():].rstrip())) for l, mm in like]
        ok("every FPX outcome line well formed and for the pending signal", all(p_ for _, p_ in parsed), [l[24:80] for l, p_ in parsed if not p_][:2])
        outs = [(lt(l), p_.group(1), p_.group(2), p_.group(3)) for l, p_ in parsed if p_]
        names = [n for _, n, _, _ in outs]; rids = [i for _, _, _, i in outs if i]
        ok("at most two FPX outcomes, each attempt name once, distinct returned IDs", len(outs) <= 2 and len(set(names)) == len(names) and len(set(rids)) == len(rids), (len(outs), len(set(names)), len(rids)))
        ok("no FPX returned null or uncertain (those need a separate stopped reconciliation)", all(o.startswith("returned order") for _, _, o, _ in outs), [(n[:6], o[:16]) for _, n, o, _ in outs])
        returned = sorted((n, aliases.get((n, i), i)) for _, n, o, i in outs if o.startswith("returned order"))
        if deadline is not None:
            ok("every FPX outcome at or after the hold deadline", all(t_ >= deadline - tol for t_, _, _, _ in outs), [str(t_) for t_, _, _, _ in outs])
        holds = [l for l in seg if re.match(TS + r"HOLD: ", l)]
        ok("exactly one HOLD in the run: commission unverified", len(holds) == 1 and holds[0].rstrip().endswith(
            " HOLD: commission unverified, reconcile calibration trade and cash manually (no new entries until restart)"), len(holds))
        ok("no additional safety fault in the run", not cal_faults(seg))   # R139 E2 (CAL only)
        closed_l = [l for l in seg if re.match(TS + r"closed ", l)]
        closed = [re.match(TS + r"closed long 1 micros, ([0-9.]+) -> ([0-9.]+) \((.+?)\), model (-?[0-9.]+), daily (-?[0-9.]+) on (\d{4}-\d\d-\d\d)$", l.rstrip()) for l in closed_l]
        ok("one booked close in the run: long 1 micro on %s" % DAY, len(closed) == 1 and closed[0] is not None and closed[0].group(6) == DAY, len(closed))
        # R109 2.9: the bot's own entry return, execution observations and cash line
        er = [re.match(TS + r"entry return (\S+) (\S+)$", l.rstrip()) for l in seg if re.match(TS + r"entry return ", l)]
        cash_l = [re.match(TS + r"cash expected (\S+) from (-?[0-9.]+), gross (-?[0-9.]+), modeled net (-?[0-9.]+), execution fees (\S+), execution sequence (\d+)$", l.rstrip())
                  for l in seg if re.match(TS + r"cash expected ", l)]
        xl = [(l, re.match(TS + r"execution (\S+) order (\S+) (.+) (Buy|Sell|SellShort|BuyToCover) qty (\d+) price (\S+) signal (\S*) at (\S+) commission (\S+)$", l.rstrip()))
              for l in seg if re.match(TS + r"execution ", l)]
        ok("every execution line in the run well formed", all(m_ for _, m_ in xl), [l[24:90] for l, m_ in xl if not m_][:2])
        fpx = [o for o in new_od if fpx_pat.fullmatch(o[1] or "")]
        ok("FPX orders = the run's returned-order outcomes, one order per name", sorted((o[1], str(o[0])) for o in fpx) == returned and len({o[1] for o in fpx}) == len(fpx),
           (sorted(o[1][:6] for o in fpx), [n[:6] for n, _ in returned]))
        # ---- the executions and orders ----
        entries = [r for r in new_ex if r[1] == 1 and r[2] == 0]; exits = [r for r in new_ex if r[2] == 1 and r[1] == 0]
        ok("exactly two new executions: one entry and one exit", len(new_ex) == 2 and len(entries) == 1 and len(exits) == 1, (len(new_ex), len(entries), len(exits)))
        stops = [o for o in new_od if o[1] == "Stop loss"]; targets = [o for o in new_od if o[1] == "Profit target"]
        ok("no unidentified new order", len(new_od) == 1 + len(stops) + len(targets) + len(fpx), [(str(o[0]), (o[1] or "")[:20]) for o in new_od])
        ok("every new execution and order on the baseline contract", len(base_instr) == 1 and all(r[11] in base_instr for r in new_ex) and all(o[11] in base_instr for o in new_od),
           (base_instr, {r[11] for r in new_ex}, {o[11] for o in new_od}))
        if seg:
            t0, t1 = lt(seg[0]), lt(seg[-1])
            ok("every new execution and order inside the run's startup..stop interval", all(t0 <= ct(r[0]) <= t1 for r in new_ex) and all(t0 <= ct(o[10]) <= t1 for o in new_od),
               (str(t0), str(t1), [str(ct(r[0])) for r in new_ex]))
        if len(entries) == 1 and len(exits) == 1:
            e, x = entries[0], exits[0]
            ok("entry Buy 1 before exit Sell 1", e[10] == 0 and x[10] == 1 and e[3] == 1 and x[3] == 1 and int(e[0]) < int(x[0]) and e[9] != x[9], (e[0], x[0]))
            ok("on-tick, positive execution prices", all(r[4] > 0 and abs(r[4] * 4 - round(r[4] * 4)) < 1e-9 for r in new_ex), [r[4] for r in new_ex])
            te, tx = tab_exec.get(str(e[9]), {}), tab_exec.get(str(x[9]), {})
            ok("both on MNQ 03-27", all(" ".join(str(t.get("Instrument", "")).upper().split()) in ("MNQ MAR27", "MNQ 03-27") for t in (te, tx)))
            ok("entry execution named as the pending signal", e[7] == sig, (e[7], sig))
            byid = {str(o[0]): o for o in new_od}
            eo, xo = byid.get(str(e[8])), byid.get(str(x[8]))
            ok("entry and closing orders are distinct new orders", eo is not None and xo is not None and eo[0] != xo[0])
            ok("entry order: Buy 1 Market, named as the signal, Filled 1", eo is not None and eo[1] == sig and DBACTION.get(eo[2]) == "Buy" and DBTYPE.get(eo[3]) == "Market"
               and eo[4] == 1 and eo[5] == 1 and DBSTATE.get(eo[6]) == "Filled", eo and (eo[1], eo[2], eo[3], eo[4], eo[5], eo[6]))
            for r in new_ex:
                o = byid.get(str(r[8]))
                ok("execution %s matches its order (name, action, average)" % r[9], o is not None and (r[7] or "") == (o[1] or "")
                   and DBACTION.get(o[2]) == {0: "Buy", 1: "Sell"}.get(r[10]) and abs(float(o[12] or 0) - r[4]) < 1e-6, o and (r[7], o[1], o[2], r[10], o[12], r[4]))
            # R107 2.8: chronology bound to the logged submission; every order's last update agrees with its fill or follows the entry
            te_ct, tx_ct = ct(e[0]), ct(x[0])
            if tsub is not None:
                ok("entry fill within 60 s after the logged submission", tsub - tol <= te_ct <= tsub + _td(seconds=60), (str(tsub), str(te_ct)))
            ok("entry and closing orders updated with their fills (within 2 s)", eo is not None and xo is not None and abs(ct(eo[10]) - te_ct) <= tol and abs(ct(xo[10]) - tx_ct) <= tol,
               eo and xo and (str(ct(eo[10])), str(te_ct), str(ct(xo[10])), str(tx_ct)))
            ok("protective and FPX orders updated after the entry fill", all(ct(o[10]) >= te_ct - tol for o in stops + targets + fpx), [str(ct(o[10])) for o in stops + targets + fpx])
            ok("closing fill after the entry fill", tx_ct > te_ct, (str(te_ct), str(tx_ct)))
            ok("exactly one stop and one target", len(stops) == 1 and len(targets) == 1, (len(stops), len(targets)))
            if len(stops) == 1 and len(targets) == 1:
                so, to = stops[0], targets[0]
                ok("stop: Sell 1 Stop Market at entry - 10.00", DBACTION.get(so[2]) == "Sell" and DBTYPE.get(so[3]) == "Stop Market" and so[4] == 1 and abs((so[9] or 0) - (e[4] - 10.0)) < 1e-6,
                   (so[2], so[3], so[4], so[9], e[4]))
                ok("target: Sell 1 Limit at entry + 20.00", DBACTION.get(to[2]) == "Sell" and DBTYPE.get(to[3]) == "Limit" and to[4] == 1 and abs((to[8] or 0) - (e[4] + 20.0)) < 1e-6,
                   (to[2], to[3], to[4], to[8], e[4]))
                ok("stop and target share one OCO, equal to the entry execution ID (as in the v3 evidence)", so[7] and so[7] == to[7] and so[7] == str(e[9]), (so[7], to[7], e[9]))
                ok("only the stop and the target own that OCO", sorted(str(o[0]) for o in new_od if (o[7] or "") == so[7]) == sorted([str(so[0]), str(to[0])]))
            closer = xo[1] if xo else None
            kind = "target" if closer == "Profit target" else "stop" if closer == "Stop loss" else "FPX" if closer and fpx_pat.fullmatch(closer) else None
            ok("closing order identified (%s)" % kind, kind is not None, closer)
            if kind == "target" and xo is not None: ok("target filled at or above its limit", x[4] >= (xo[8] or 0), (x[4], xo[8]))
            # R107 2.8: the bot's booked close agrees with the actual executions (name, prices, gross, modeled result with CostPerMicro 2)
            if len(closed) == 1 and closed[0] is not None:
                c = closed[0]; gross1 = (x[4] - e[4]) * 2.0
                ok("booked close = executions: closer name, entry and exit prices, model and daily = gross - 2",
                   c.group(3) == (closer or "?") and abs(float(c.group(1)) - e[4]) < 1e-6 and abs(float(c.group(2)) - x[4]) < 1e-6
                   and abs(float(c.group(4)) - (gross1 - 2.0)) < 0.005 and abs(float(c.group(5)) - (gross1 - 2.0)) < 0.005,
                   (c.group(3)[:14], c.group(1), c.group(2), c.group(4), c.group(5), e[4], x[4]))
                # R109 2.9: the booked close and the commission HOLD follow the closing fill (2 s tolerance, at most 60 s later)
                tcl = lt(closed_l[0])
                ok("booked close and commission HOLD logged after the closing fill (within 60 s)", tx_ct - tol <= tcl <= tx_ct + _td(seconds=60)
                   and len(holds) == 1 and tx_ct - tol <= lt(holds[0]) <= tx_ct + _td(seconds=60), (str(tx_ct), str(tcl), holds and str(lt(holds[0]))))
            # R109 2.9: the bot's entry return names the entry order
            entry_return = er[0] if len(er) == 1 else None
            ok("one entry return line: the pending signal and the entry order ID",
               entry_return and entry_return[1] == sig and eo is not None and
               aliases.get((sig, entry_return[2]), entry_return[2]) == str(eo[0]), len(er))
            # R109 2.9: every execution observation names a new execution and agrees with the database (order, name, side, qty, price, time)
            def xtime(v):
                try:
                    d_ = _dt.fromisoformat(re.sub(r"(\.\d{6})\d*", r"\1", v))
                    return (d_.astimezone(__import__("datetime").timezone.utc).replace(tzinfo=None) - _td(hours=6)) if d_.tzinfo else d_
                except Exception: return None
            dbx = {str(r[9]): r for r in new_ex}
            good_x = [m_ for _, m_ in xl if m_]
            ok("every execution line names a new execution", all(m_.group(1) in dbx for m_ in good_x), [m_.group(1) for m_ in good_x if m_.group(1) not in dbx][:2])
            def agrees(m_, r):
                t_ = xtime(m_.group(8))
                return (m_.group(2) == str(r[8]) and m_.group(3) == (r[7] or "") and m_.group(4) == {0: "Buy", 1: "Sell"}.get(r[10]) and int(m_.group(5)) == r[3]
                        and abs(float(m_.group(6)) - r[4]) < 1e-6 and t_ is not None and abs(t_ - ct(r[0])) <= _td(seconds=1) and m_.group(9) in ("0", "0.0"))
            ok("each new execution observed in the log and every observation agrees with the database",
               all(any(m_.group(1) == k for m_ in good_x) for k in dbx) and all(agrees(m_, dbx[m_.group(1)]) for m_ in good_x if m_.group(1) in dbx),
               [(m_.group(1), m_.group(2), m_.group(4), m_.group(5), m_.group(6), m_.group(8)) for m_ in good_x][:3])
            # R109 2.9: the bot's cash line: start cash, gross and modeled net of the actual executions, no execution fees
            g1 = (x[4] - e[4]) * 2.0
            ok("one cash line: from 50565.08, gross and modeled net (gross - 2) of the executions, execution fees 0",
               len(cash_l) == 1 and cash_l[0] is not None and cash_l[0].group(2) == "50565.08" and abs(float(cash_l[0].group(3)) - g1) < 0.005
               and abs(float(cash_l[0].group(4)) - (g1 - 2.0)) < 0.005 and cash_l[0].group(5) in ("0", "0.0"), cash_l and cash_l[0] and cash_l[0].groups()[1:5])
            for o in new_od:
                fills = sum(r[3] for r in new_ex if str(r[8]) == str(o[0]))
                ok("order %s fills match executions" % o[0], o[4] == 1 and o[5] == fills and ((DBSTATE.get(o[6]) == "Filled" and fills == 1) or (DBSTATE.get(o[6]) == "Cancelled" and fills == 0)),
                   (o[4], o[5], fills, o[6]))
            filled = sorted(str(o[0]) for o in new_od if DBSTATE.get(o[6]) == "Filled")
            ok("exactly the entry and the closing order filled", eo is not None and xo is not None and filled == sorted([str(eo[0]), str(xo[0])]), filled)
        signed = [(r[3] if r[10] == 0 else -r[3], r[4]) for r in new_ex]
        net = sum(q for q, _ in signed); gross = -sum(q * p for q, p in signed) * 2.0
        ok("new executions net to zero", net == 0, net)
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
        if all(g for g, _, _ in checks):
            charges = round(BASE_CASH + gross - cash2, 2)
            comps_zero = all(r[5] == 0 and r[6] == 0 for r in new_ex)   # each component explicitly zero (numeric, checked above)
            print("calibration arithmetic: gross %.2f | every execution commission and fee component zero: %s | final cash %.2f | charges = 50565.08 + gross - cash = %.2f"
                  % (gross, comps_zero, cash2, charges), flush=True)
            if re.fullmatch(r"\d{4,6}\.\d{2}", ENTRY_CASH):
                debit = round(BASE_CASH - float(ENTRY_CASH), 2)
                print("entry-side debit (typed from B4): %.2f | round turn: %.2f | cash-only arithmetic consistent: %s"
                      % (debit, charges, comps_zero and 0 < debit <= 5 and 0 < charges <= 10 and abs(charges - 2 * debit) <= 0.02), flush=True)
            # R107 2.10: this tool never certifies the posting model; the sequence needs the kept B4 evidence and a stopped review.
            print("POSTING UNVERIFIED - arithmetic only; no fee setting changes before a stopped review of the kept posting evidence", flush=True)
        else:
            print("calibration arithmetic withheld until every identity check passes; POSTING UNVERIFIED", flush=True)
    print("view: DEMO orders %d, executions %d, cash %.2f" % (len(tab_orders), len(tab_exec), cash), flush=True)
    for good, name, detail in checks:
        if not good: print("FAIL " + name, flush=True)
    bad = [n for g, n, _ in checks if not g]
    print("checks: %d, failed %d" % (len(checks), len(bad)), flush=True)
    print("RESULT:", "RECONCILED" if not bad else "NOT RECONCILED (%d failed)" % len(bad), flush=True)
    return 0 if not bad else 1

if __name__ == "__main__":
    try:
        sys.exit(run())
    except Unresolved as exc:
        print("RESULT: UNRESOLVED", flush=True); sys.exit(2)
    except Exception as exc:
        print("RESULT: UNRESOLVED", flush=True); sys.exit(2)
