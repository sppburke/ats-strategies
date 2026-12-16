# timeout=300
# Reconciliation for v23+ on DEMO (R100 7.3, strict predicate per R101 9.6), read-only. MODE "FLAT" (flat test) or "CAL" (after the
# calibration, row off). Baseline: cash 50565.08, the five reconciled v3 executions and the nine known orders of 15 Dec. DAY: the
# trading date every balance date of the record must carry (required). Ends "RESULT: RECONCILED" (exit 0) or "RESULT: NOT
# RECONCILED" with the failed checks (exit 1); "RESULT: UNRESOLVED" (exit 2) when the account view itself is in doubt.
FLAT_PROOF = None  # supervised A only
STOPPED = None  # supplied by the service from stopped SR and B5
MODE = "__MODE__"
DAY = "__DAY__"
ENTRY_CASH = "__ENTRY_CASH__"   # CAL: the cash value observed right after the entry fill (runbook B4), or empty
RUN = "__RUN__"                 # CAL: the calibration run id (R3); the trade must lie inside this run's startup..stop interval
STOP_PIN = "__STOP_PIN__"      # required CAL input from stopped SE, before masking
DRILL = "18:30"                 # CAL: tonight's scheduled drill time (Chicago); reservation and submission must follow it within 60 s (R107 2.8)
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
MATERIAL = {"Orders": ("Strategy", "ID", "Account display name", "Instrument", "Action", "Type", "Quantity", "Limit", "Stop", "State", "Filled", "Name", "OCO", "Avg. price", "Time"),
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
# BEGIN shared event checks (also bundled into Windows jobs)
def history(seg, sig, day, *, final=False, manual=False):
    """Replay one reservation. Never synthesize a managed-call timestamp from a return."""
    import math
    import re
    from datetime import datetime as DT, timedelta as TD, timezone as TZ

    def check(test, why):
        if not test:
            raise ValueError(why)

    def ct(value):
        d = DT.fromisoformat(value.replace('Z', '+00:00'))
        return d if d.tzinfo is None else d.astimezone(TZ(-TD(hours=6))).replace(tzinfo=None)

    def note(i):
        return ct(seg[i][:23])

    def epoch(d):
        return d.replace(tzinfo=TZ(-TD(hours=6))).timestamp() if d else None

    names = [sig, 'Stop loss', 'Profit target', 'FPX1_'+sig, 'FPX2_'+sig]
    terminal = {'Cancelled', 'Filled'}
    levels = dict(Initialized=0, Submitted=1, Accepted=2, TriggerPending=3, Working=4,
                  CancelPending=5, CancelSubmitted=6, Cancelled=7, Filled=7)
    order_re = (r'order (\d{6,}) (.+) \(([^()]*)\) (Buy|Sell) (\w+) qty 1 filled ([01]) '
                r'stop (\S+) limit (\S+) error NoError  OCO (\S*) at (\S+)')
    exec_re = (r'execution (\d{6,}_\d+) order (\d{6,}) (.+) (Buy|Sell) qty 1 '
               r'price (\S+) signal (\S*) at (\S+) commission (\S+)')
    schedule = DT.fromisoformat(day+'T18:30:00') - TD(days=1)
    mark = sub = due = deadline = request = booking = close = coverage = None
    orders, ids, returned, settled, refused, fills, cash = {}, {}, {}, {}, {}, [], []
    child_times, losses = [], []
    session = ack = applied = commission = realized = sequence = None
    decision = {}
    waiting = {}
    retained, balances = [], []
    leg = r'(?:Stop loss|Profit target|FPX[12]_'+re.escape(sig)+')'
    obs = r'('+leg+'|'+re.escape(sig)+r') (\d{6,}) (\w+) filled ([01])'
    reason_manual = "manual recovery, all authored order actions disabled until restart"
    reason_comm = "commission unverified, reconcile calibration trade and cash manually"
    held = []
    session_text = (f"session {day}, confirmed cash 50565.08, model 0.00, floor -2000.00, "
                    "room 2000.00, daily 0.00, status trading")
    identity = re.fullmatch(r"startup (DEMO\d*) MNQ (?:03-27|MAR27), run=([a-f0-9]{32}), "
                            r"stateOk=True, orders and prices connected=True, flat=True, recovery required=False ",seg[0][24:])
    check(identity, "unclean startup")
    account,run = identity.groups()
    watch = False
    signed = 0
    last_zero = -1

    def bind(name, oid):
        check(name in names and ids.setdefault(name,oid) == oid and len(set(ids.values())) == len(ids),
              'unattributed or changing order identity')

    for i, line in enumerate(seg):
        b = line[24:]
        compact = ''.join(b.lower().split())
        t = note(i)
        check(not i or note(i-1) <= t, 'regressing Note time')
        check(re.match(r'\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d{3} \S', line), 'bad Note')
        if b.startswith('session '):
            check(b==session_text and not mark and not ack, 'session reconciliation changed')
            session = t
        elif b.startswith('watchdog started,'):
            check(not watch and b.endswith('.txt.heartbeat, run='+run), 'foreign watchdog')
            watch = True
        elif compact.startswith(('hold','additionalsafety')):
            reason = next((reason for reason in (reason_manual,reason_comm)
                           if b == (('additional safety fault: '+reason) if held else
                                    ('HOLD: '+reason+' (no new entries until restart)'))),None)
            check(reason and reason not in held, 'unpermitted HOLD or safety fault')
            if reason==reason_manual:
                check(manual and not ack, 'unauthorized manual HOLD')
            else:
                check(booking and not realized, 'commission HOLD outside booking')
                commission = t
            held.append(reason)
        elif compact.startswith('manual'):
            m = re.fullmatch(r'MANUAL ON UTC (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{7}Z) [^,]*[\\/]'
                             +account+r'\.manual, run='+run+r', HOLD, no authored orders until reconciliation and restart',b)
            check(manual and watch and not ack and m and held and held[-1]==reason_manual and
                  reason_manual in seg[i-1] and note(0)<=ct(m[1])<=t+TD(milliseconds=1),
                  'unauthorized switch transition')
            ack = ct(m[1])
        elif b.startswith('recovery marker'):
            check(session and watch and not held, 'unqualified or held reservation')
            check(not mark and re.fullmatch(r'FPL\d+_[a-f0-9]{32}', sig)
                  and b == f'recovery marker installed for {sig}, entry cutoff CT {day}T15:30:00'
                  and schedule <= t < schedule+TD(seconds=60), 'reservation')
            mark = t
        elif b.startswith('submitting'):
            m = re.fullmatch('submitting drill entry '+re.escape(sig)+
                             r' side 1 qty 1 stop 40 target 80 ticks, CT deadline (\S+), cash 50565\.08, model 0\.00, room [0-9]+\.\d\d', b)
            check(mark and not held and not sub and m and t < min(schedule+TD(seconds=60),mark+TD(seconds=30))
                  and abs((ct(m[1])-t).total_seconds()-600) <= 2, 'bad or late submission')
            sub = t
        elif b.startswith('entry return'):
            m = re.fullmatch('entry return '+re.escape(sig)+r' (\d{6,})',b)
            check(sub and m and sig not in returned and t < min(schedule+TD(seconds=60), mark+TD(seconds=30)), 'unverified entry return')
            bind(sig,m[1])
            returned[sig] = m[1]
        elif b.startswith('order '):
            m = re.fullmatch(order_re,b)
            check(sub and m, 'malformed order observation')
            oid,name,signal,side,state,f,stop,limit,oco,at = m.groups()
            bind(name,oid)
            entry = name == sig
            tm = ct(at)
            check((signal,side) == (('','Buy') if entry else (sig,'Sell')) and state in levels
                  and (state=='Filled') == (f=='1') and sub <= tm <= t+TD(milliseconds=1), 'order attribution, state or time')
            if name.startswith('FPX'):
                check(name in decision and tm >= decision[name], 'unrequested or early FPX order')
            if name in names[1:3]:
                child_times.append(tm)
                if coverage and state not in ('Working','Accepted'):
                    losses.append(tm)
            terms = (oid, side, float(stop), float(limit), oco)
            if name in orders:
                prior,prev,old = orders[name]
                check(terms == prior and tm >= old and levels[state] >= levels[prev]
                      and (prev not in terminal or (state == prev and tm == old)), 'order regression')
            check(name not in settled, 'callback after settlement')
            orders[name] = (terms,state,tm)
        elif b.startswith('execution '):
            m = re.fullmatch(exec_re,b)
            check(m and sub and len(fills)<2, 'unknown execution')
            eid,oid,name,side,price,signal,at,fee = m.groups()
            bind(name,oid)
            tm = ct(at)
            check(sub <= tm <= t+TD(milliseconds=1) and math.isfinite(float(fee)) and float(fee)>=0
                  and float(price)>0 and float(price)*4 == round(float(price)*4), 'execution terms or clock')
            if not fills:
                check((name,side,signal)==(sig,'Buy','') and max(t,tm)<mark+TD(seconds=30), 'entry attribution or timeout')
                due = tm+TD(seconds=600)
            else:
                check(name != sig and (side,signal)==('Sell',sig) and eid != fills[0][0] and
                      fills[0][4] < tm and max(t,tm) < fills[0][4]+TD(seconds=640), 'exit attribution or timeout')
                if name.startswith('FPX'):
                    check(name in decision and tm>=decision[name], 'early FPX execution')
            fills.append((eid,oid,name,float(price),tm,float(fee),i))
        elif b.startswith('signed strategy'):
            m = re.fullmatch(r'signed strategy ([01]), PositionAccount \1, account row \1, ledger \1, other exposure False: agree',b)
            check(m and int(m[1]) == len(fills)%2, 'signed exposure contradiction')
            signed = int(m[1])
            if not signed:
                if len(fills)==2:
                    check(applied, 'flat before execution application')
                last_zero = i
        elif b.startswith('drill deadline'):
            check(due and not deadline and t >= fills[0][4] and b=='drill deadline CT '+due.isoformat(timespec='seconds'),
                  'effective deadline precedes fill or disagrees')
            deadline = t
        elif b.startswith('stop coverage'):
            check(len(fills)==1 and re.fullmatch(r'stop coverage [01]/1, targets [01], (protected|shortage|unsafe or closing)', b),
                  'dangerous or unexplained coverage')
            if b == 'stop coverage 1/1, targets 1, protected':
                check(coverage or fills[0][4] <= t < fills[0][4]+TD(seconds=15), 'late coverage')
                check(all(leg in orders and orders[leg][1] in ('Accepted','Working')
                          for leg in names[1:3]), 'coverage without two active protective callbacks')
                coverage = coverage or t
            elif b.endswith('unsafe or closing'):
                losses.append(t)
            elif b.endswith('targets 0, protected'):
                check(not coverage and orders.get(names[1],(None,None))[1] in ('Working','Accepted'), 'lost coverage')
            else:
                check(not coverage and b.startswith('stop coverage 0/'), 'lost coverage')
        elif b.startswith('exit wanted'):
            check(not request and deadline and t>=due and len(fills)==1 and
                  b=='exit wanted: scheduled CT deadline '+due.isoformat(timespec='seconds'), 'unexpected exit request')
            request = t
        elif b.startswith('retaining account evidence '):
            m = re.fullmatch('retaining account evidence '+obs,b)
            check(m and sub and m[3] in levels, 'unattributed retained order')
            bind(m[1],m[2])
            name,oid,state,qty = m.groups()
            if name in orders and orders[name][1] in terminal:
                check(state==orders[name][1], 'late contradictory retained observation')
            if name in names[1:3] and coverage and state not in ('Working','Accepted'):
                losses.append(t)
            retained.append(m.groups())
        elif b.startswith('waiting: '):
            wait = b[9:]
            # Explicitly documented transient states only. Require a matching reconciliation.
            pending_order = re.fullmatch(r'unresolved account evidence '+obs+r', reconcile order identity and executions',wait)
            if pending_order:
                check(pending_order.groups() in retained, 'unbound account observation')
            else:
                transient = re.fullmatch('('+leg+r') (?:reported ([01]) executed ([01]) awaiting settlement|'
                                         r'awaiting matching terminal snapshot)',wait)
                change = re.fullmatch('closing transition ('+leg+r') (\w+)',wait)
                if transient or change:
                    n = (transient or change)[1]
                    check(n in orders and (not change or change[2] in levels), 'foreign closing wait')
                    if change:
                        check(change[2]==orders[n][1], 'closing wait disagrees with callback')
                    if transient and transient[2]:
                        check(int(transient[3])==sum(f[2]==n for f in fills), 'unexplained executed quantity')
                        if transient[2]=='1':
                            retained.append((n,orders[n][0][0],'Filled','1'))
                else:
                    check(sub and re.fullmatch(r'account executions unresolved|possible close in position or cash update|'
                          r'position before entry execution|possible fill before entry execution|terminal entry snapshot pending|'
                          r'entry snapshot pending (?:Accepted|Working|Filled|Cancelled), callback (?:Filled|Cancelled)',wait),
                          'unresolved identity or closing fault')
            waiting.setdefault('closing',t)
        elif b.startswith('waiting for sibling of '):
            check(fills and b in ['waiting for sibling of '+n+' OCO '+fills[0][0] for n in names[1:3]],
                  'unattributed sibling')
            waiting.setdefault('sibling',t)
        elif b in ('OCO cancellation reconciled','closing updates reconciled'):
            key = 'sibling' if b.startswith('OCO') else 'closing'
            check(key in waiting and t-waiting.pop(key)<TD(seconds=15), 'unmatched or late reconciliation')
        elif b.startswith('exit ('):
            check(request and due and b.startswith('exit (scheduled CT deadline '+due.isoformat(timespec='seconds')+') '),
                  'decision without matching request')
            text = b.split(') ',1)[1]
            if text.startswith('checking '):
                check(len(decision)<2 and len(fills)==1 and not ack and coverage and not losses, 'unexpected attempt')
                n = names[3+len(decision)]
                check(text=='checking '+n+' qty 1 signed 1' and (n==names[3] or
                      (names[3] in refused and names[3] in settled and names[3] in returned and
                       t>=refused[names[3]]+TD(seconds=30))), 'wrong attempt or premature retry')
                decision[n] = t
            elif text=='awaiting flat account, closing orders and executions':
                check(close, 'premature cleanup')
            elif text=='waiting for 30 second refusal interval':
                check(names[3] in refused and len(decision)==1, 'unproven refusal interval')
            elif text=='waiting for OCO sibling reconciliation':
                check('sibling' in waiting, 'no sibling pending')
            elif text.startswith('waiting for FPX') and ' ' not in text[12:]:
                n = text[len('waiting for '):]
                check(n in decision and n not in settled, 'unknown attempt pending')
            elif text.startswith('waiting for ') and 'closing' in waiting:
                check('waiting: '+text[12:] in [l[24:] for l in seg[:i]], 'unattributed closing wait')
            elif text in ('waiting for protection or OCO settlement','waiting for entry reconciliation',
                          'waiting for reported entry fills','waiting for entry cancellation and executions'):
                check(len(fills)==1, 'unexpected entry wait')
            else:
                raise ValueError('unrecognized or uncertain exit decision')
        elif compact.startswith('fp') or compact == 'f':
            m = re.fullmatch(r'(FPX[12]_\S+) (returned order (\d{6,})|settled, terminal=([01]) executed=\4|refused, .+)',b)
            check(m and request and m[1] in decision, 'malformed FPX outcome')
            name = m[1]
            if m[3]:
                check(name not in returned, 'duplicate FPX return')
                bind(name, m[3])
                returned[name] = m[3]
            elif m[4]:
                check(name not in settled and name in orders and orders[name][1] == ('Filled' if m[4]=='1' else 'Cancelled')
                      and (name in refused if m[4]=='0' else (applied and fills[1][2]==name)) and t>=orders[name][2], 'contradictory settlement')
                settled[name] = t
            else:
                check(name in orders and orders[name][1]=='Cancelled' and name not in refused and
                      m[2]==('refused, no retry for 30 seconds' if name==names[3] else
                             'refused, FPX exhausted, verify remaining exposure now'), 'unproven refusal')
                refused[name] = t
        elif b.startswith('cash expected'):
            check(applied and not booking and t>=fills[1][4], 'premature or duplicate booking')
            gross = (fills[1][3]-fills[0][3])*2
            net = gross-2
            m = re.fullmatch(re.escape(f'cash expected NaN from 50565.08, gross {gross:.2f}, modeled net {net:.2f}, ')
                             +r'execution fees (\S+), execution sequence (0|[1-9]\d*)',b)
            check(m and abs(float(m[1])-sum(f[5] for f in fills))<1e-9, 'booking economics')
            sequence = int(m[2])
            booking = t
        elif b.startswith('realized model '):
            check(commission and not realized and b==f'realized model {day} {net:.2f}', 'contradictory realized model')
            realized = t
        elif b.startswith('closed '):
            check(realized and not close and b==f'closed long 1 micros, {fills[0][3]:.12g} -> {fills[1][3]:.12g} '
                  f'({fills[1][2]}), model {net:.2f}, daily {net:.2f} on {day}', 'unproven close')
            close = t
        elif b.startswith('applied '):
            check(len(fills)==2 and not applied and not booking and
                  b==f'applied {fills[1][0]} on {day}, entry qty 1, closed 1, remaining 0', 'unresolved execution application')
            applied = t
        elif b.startswith('cash observed '):
            m = re.fullmatch(r'cash observed (\d+\.\d\d), update (\d+\.\d\d) sequence (\d+), pre-trade sequence (\d+)',b)
            check(close and m and not manual, 'invalid observed cash')
            balances.append((t,float(m[1]),float(m[2]),int(m[3]),int(m[4])))
        elif 'cashvalue' in compact or compact.startswith('usd'):
            m = re.fullmatch(r'USD CashValue #(\d+) (\S+) UTC (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{7}Z)', b)
            check(m and int(m[1])==len(cash)+1 and (not cash or cash[-1][0]<=ct(m[3])) and ct(m[3])<=t+TD(milliseconds=1),
                  'cash-event sequence or time')
            cash.append((ct(m[3]),float(m[2])))
        elif (i==0 or b.startswith(('live on MNQ ','connection update Status='))
              or b=='connection confirmed, deferred update cleared'
              or (i==len(seg)-1 and b.startswith('watchdog stopped,') and b.endswith('run='+run))
              or re.fullmatch(r'prior confirmed close \d{4}-\d\d-\d\d profit 0\.00',b)):
            continue
        else:
            raise ValueError('unresolved or unrecognized trading observation')
    check(session and watch and bool(ack)==manual and bool(commission)==bool(booking), 'missing session, handoff or booking HOLD')
    if losses:
        check(len(fills)==2 and min(losses)>=fills[1][4], 'protection gap before closure')
    if booking:
        # Cash callbacks can be flushed after the execution Note. Use their embedded UTC times.
        check(sum(when<note(fills[1][6]) for when,_ in cash)<=sequence<=
              sum(when<=applied+TD(milliseconds=1) for when,_ in cash), 'unsupported execution cash sequence')
    for n,oid,state,f in retained:
        check((state=='Filled')==(f=='1') and (n in orders or not final), 'unresolved retained order')
        if n in orders:
            terms,latest,_ = orders[n]
            check(terms[0]==oid and (state not in terminal or state==latest)
                  and (not final or latest in terminal), 'retained observation contradicts terminal evidence')
    if final:
        check(not waiting and set(decision)==set(settled), 'unresolved settlement or attempted exit')
    check(not child_times or (fills and min(child_times)>=fills[0][4]), 'protective callback predates entry')
    for name,(terms,state,at) in orders.items():
        if name in names[1:3]:
            check(fills and at>=fills[0][4] and terms[4]==fills[0][0] and
                  terms[2:4]==((fills[0][3]-10,0) if name==names[1] else (0,fills[0][3]+20)), 'protective order contradiction')
        else:
            check(terms[2:]==(0,0,''), 'market order terms')
        if state in terminal:
            check((state=='Filled')==any(e[2]==name for e in fills), 'unmatched terminal fill')
    moves = set()
    finals = set()
    for at,value in cash:
        check(math.isfinite(value), 'nonfinite cash')
        if not fills or at < fills[0][4]:
            check(value==50565.08, 'idle cash changed')
        elif len(fills)==1 or at < fills[1][4]:
            check(50565.08-1.885 <= value <= 50565.085, 'unexpected entry debit')
            if value!=50565.08 or moves:
                moves.add(value)
        else:
            check(-.005 <= 50565.08+2*(fills[1][3]-fills[0][3])-value <= 1.885, 'unexplained closing cash')
            finals.add(value)
    for t,value,update,seq,pre in balances:
        check(pre==sum(when<mark for when,_ in cash) and sequence<=seq<=len(cash)
              and (seq==0 or cash[seq-1][0]<=t+TD(milliseconds=1))
              and abs(update-(cash[seq-1][1] if seq else 0))<.005, 'cash snapshot sequence conflict')
        check(-.005<=50565.08+gross-value<=1.885, 'unexplained observed cash')
        finals.add(value)
    check(len(moves)<=1 and len(finals)<=1, 'intervening cash dispute')
    if final and sig != '-':
        check(sub and sig in returned and set(ids)==set(orders) and all(s in terminal for _,s,_ in orders.values())
              and not signed and (not fills or (len(fills)==2 and deadline and booking and close and coverage and last_zero>fills[-1][-1]
              and all(n in orders for n in names[:3]))), 'unresolved reservation, order or exposure')
        check(all((n in returned and n in settled) for n in ids if n.startswith('FPX'))
              and (not request or names[3] in settled), 'missing timed outcome')
    return dict(session=epoch(session),ack=epoch(ack),mark=epoch(mark), sub=epoch(sub), returned=returned, orders=orders, fills=fills, request=epoch(request),
                covered=epoch(coverage), booking=epoch(booking), close=epoch(close), deadline=epoch(deadline),
                settled=settled, refused=refused, signed=signed, zero=last_zero, cash=moves, finals=finals)
# END shared event checks

def run():
    # ACCOUNT (R107 2.3): the account and database part only, for install step 12 while the v3 record is still in place
    if MODE not in ("FLAT", "CAL", "ACCOUNT") or (MODE != "ACCOUNT" and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", DAY)):
        raise Unresolved("MODE/DAY not filled in (DAY is required for FLAT and CAL)")
    checks = []
    def ok(name, cond, detail=""): checks.append((bool(cond), name, detail))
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
    new_ex = [r for r in ex if str(r[9]) not in BASE_EXEC]; new_od = [r for r in od if str(r[0]) not in BASE_ORDERS]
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
    base_instr = {r[11] for r in ex if str(r[9]) in BASE_EXEC}
    print("new executions %d, new orders %d" % (len(new_ex), len(new_od)), flush=True)
    for r in new_ex: print("   exec", [str(x) for x in r[1:]], "| time", r[0], flush=True)
    for r in new_od: print("   order", [str(x) for x in r], flush=True)
    def inventory_pin():
        import hashlib
        root = DOCS/"FastEval50K"
        files = {p.name for p in root.iterdir() if p.name.lower().startswith("demo")}
        wanted = {ACCOUNT+suffix for suffix in (".txt",".txt.heartbeat",".log",".lock")}
        if STOPPED["manual"]: wanted.add(ACCOUNT+".manual")
        if STOPPED["gate"]: wanted.add(ACCOUNT+".manual.gate")
        ok("accepted stopped inventory",files==wanted and all((root/k).is_file() for k in files))
        for suffix,key in ((".txt","record"),(".txt.heartbeat","heart")):
            ok("unchanged stopped "+key, hashlib.sha256((root/(ACCOUNT+suffix)).read_bytes()).hexdigest()==STOPPED[key])
        ok("selected database account unchanged",_demo()==(AID,ACCOUNT))
        return {n:((root/n).stat().st_ino,(root/n).stat().st_size,(root/n).stat().st_mtime_ns) for n in files}

    bound = MODE=="CAL" and isinstance(STOPPED,dict)
    if MODE=="CAL":
        ok("accepted B5 and stopped SR required",bound and STOPPED['entry']==ENTRY_CASH and
           STOPPED['run']==RUN and STOPPED['stop']==STOP_PIN)
        if bound:
            original_files = inventory_pin()
    recs = sorted(p for p in (DOCS / "FastEval50K").glob("DEMO*.txt") if re.fullmatch(r"DEMO\d+\.txt", p.name))
    def phys_lines(s):   # R113 F2: as the bot's ReadAllLines: only CR, LF or CRLF end a line, no empty line after a final break
        ls = re.split(r"\r\n|\r|\n", s)
        return ls[:-1] if ls and ls[-1] == "" else ls
    lines = phys_lines(recs[0].read_bytes().decode("utf-8-sig", errors="replace")) if len(recs) == 1 and MODE != "ACCOUNT" else []
    keys = [l.split("=", 1)[0] for l in lines if "=" in l]
    rec = dict(l.split("=", 1) for l in lines if "=" in l)
    if MODE != "ACCOUNT":
        ok("record belongs to the selected account", len(recs) == 1 and recs[0].stem == ACCOUNT and rec.get("account") == ACCOUNT)
        # R112 F2: 17 physical lines (blank interior lines count), each with exactly one '=' (the bot's ReadAllLines contract)
        ok("record has exactly the 17 keys in 17 physical lines, one '=' each, no duplicates", sorted(keys) == sorted(KEYS17) and len(keys) == 17
           and len(lines) == 17 and all(l.count("=") == 1 for l in lines), (len(lines), sorted(keys)))
        print("record:", " | ".join("%s=%s" % (k, rec.get(k)) for k in KEYS17 if k != "account"), flush=True)
        for k, v in (("format", "9"), ("mode", "evaluation"), ("FundedVersion", "10"), ("start", "50565.08"), ("floor", "-2000"),
                     ("confirmedProfit", "0"), ("modelProfit", "0"), ("dayPnl", "0")):
            ok("record %s=%s" % (k, v), rec.get(k) == v, rec.get(k))
        for k in ("lastEod", "confirmedDate", "modelDate", "dayPnlDate"): ok("record %s=%s" % (k, DAY), rec.get(k) == DAY, rec.get(k))
    stopped_flat = MODE == "FLAT" and STOP_PIN not in ("", "__"+"STOP_PIN__")
    def flat_pin():
        import hashlib
        raw = (DOCS / "FastEval50K" / (ACCOUNT+".log")).read_bytes()
        ls = phys_lines(raw.decode("utf-8-sig"))
        ok("accepted FLAT shutdown still final", raw.endswith(b"\n") and ls and
           STOP_PIN == "%d:%s" % (len(ls),hashlib.sha256(raw).hexdigest()) and
           re.fullmatch(r"[0-9a-f]{32}",RUN) and
           ls[-1].endswith(" watchdog stopped, recovery required=False , stateOk=True, validated=True, run="+RUN))
        return raw
    if stopped_flat and FLAT_PROOF is None:
        raise Unresolved("missing stopped FLAT authority")
    def flat_stationary():
        if isinstance(FLAT_PROOF,dict):
            if not (stopped_flat and (RUN,DAY,STOP_PIN)==(FLAT_PROOF['run'],FLAT_PROOF['day'],FLAT_PROOF['stop'])
                    and _demo()==(AID,ACCOUNT) and
                    flat_files(DOCS/"FastEval50K",ACCOUNT)==FLAT_PROOF['files']):
                raise Unresolved("changed supervised stopped inventory")
    if stopped_flat:
        flat_stationary()
        first_log = flat_pin()
    view = account_view()
    flat_stationary()
    if bound:
        ok("state through first read", inventory_pin()==original_files)
        def same_b5(data):
            for table,cols in MATERIAL.items():
                def project(rows):
                    return sorted(tuple(str(row[c]).replace(ACCOUNT,'DEMO') for c in cols) for row in rows)
                ok("B5 continuity "+table,project(data[table]['rows'])==project(STOPPED['view'][table]))
        same_b5(view)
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
    if MODE in ("FLAT", "ACCOUNT"):
        ok("no new execution", not new_ex); ok("no new order", not new_od)
        ok("cash unchanged at 50565.08", abs(cash - BASE_CASH) < 0.005, cash)
        if stopped_flat:
            time.sleep(15)
            flat_stationary()
            other = account_view()
            flat_stationary()
            for k in MATERIAL:
                rows = lambda v: sorted(tuple(r.get(c) for c in MATERIAL[k]) for r in v[k]["rows"])
                ok("stopped FLAT stable "+k,rows(other)==rows(view))
            con = sqlite3.connect(DB, uri=True, timeout=2)
            ok("stopped FLAT stable inventory",con.execute(Q_EX,(AID,)).fetchall()==ex and con.execute(Q_OD,(AID,)).fetchall()==od)
            con.close()
            ok("stopped FLAT continuity", flat_pin()==first_log and
               phys_lines(recs[0].read_bytes().decode("utf-8-sig"))==lines)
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
        import hashlib
        def pinned_log():
            logs = [p for p in (DOCS / "FastEval50K").glob("DEMO*.log") if re.fullmatch(r"DEMO\d+\.log", p.name)]
            if len(logs) != 1 or logs[0].stem != ACCOUNT:
                ok("one log belonging to the selected account", False)
                return []
            raw = logs[0].read_bytes()
            lines = phys_lines(raw.decode("utf-8-sig"))
            ok("complete terminated log matches B6 count and SHA-256",
               raw.endswith(b"\n") and STOP_PIN == "%d:%s" % (len(lines), hashlib.sha256(raw).hexdigest()))
            stop = "watchdog stopped, recovery required=True %s, stateOk=True, validated=True, run=%s" % (sig, RUN)
            ok("accepted marked shutdown is still final", lines and re.fullmatch(TS + re.escape(stop), lines[-1]))
            return lines
        loglines = pinned_log()
        su = [i for i, l in enumerate(loglines) if re.match(TS + r"startup " + re.escape(ACCOUNT) + r" MNQ (03-27|MAR27), run=" + re.escape(RUN) + r",", l)]
        st = [i for i, l in enumerate(loglines) if re.match(TS + r"watchdog stopped, ", l) and l.rstrip().endswith(", run=" + RUN)]
        ok("run %s: one startup on the selected account and one stop line" % (RUN[:8] or "?"), RUN and len(su) == 1 and len(st) == 1 and st[0] > su[0], (len(su), len(st)))
        seg = loglines[su[0]:st[0] + 1] if len(su) == 1 and len(st) == 1 else []
        try:
            ledger = history(seg, sig, DAY, final=True,manual=bool(bound and STOPPED["manual"]))
            if bound:
                entry = float(ENTRY_CASH)
                ok("entry debit agrees with evidence", BASE_CASH-1.885<=entry<=BASE_CASH+.005 and
                   (not ledger['cash'] or entry in ledger['cash']))
                ok("terminal cash agrees with cash events",not ledger['finals'] or cash in ledger['finals'])
            for terms,state,at in ledger['orders'].values():
                key,side,stop,limit,oco = terms
                o, = [o for o in new_od if str(o[0]) == key]
                ok("terminal callback bound to DB and tab", ledger['orders'][o[1]][0] == terms and
                   (DBACTION[o[2]],o[4],o[5],DBSTATE[o[6]],o[7] or "",o[8],o[9]) ==
                   (side,1,int(state=='Filled'),state,oco,limit,stop) and abs(at-ct(o[10])) <= _td(milliseconds=1))
            ok("callback inventory exhaustive", len(new_od)==len(ledger['orders']))
        except (ValueError,KeyError,IndexError,TypeError,OverflowError) as exc:
            ok("callback chronology or identity conflict",False,type(exc).__name__)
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
        # I111 B4. OnOrderUpdate can precede the managed return, even for a synchronous fill.
        # Inspect every FPX-leading body, including truncated, padded and wrong-signal variants.
        fpx_pat = re.compile(r"FPX[12]_" + re.escape(sig))
        event = re.compile(TS + r"(" + fpx_pat.pattern + r") (returned order (\d{6,})|"
                           r"refused, no retry for 30 seconds|refused, FPX exhausted, verify remaining exposure now|"
                           r"settled, terminal=([01]) executed=([01]))")
        outcomes, refusals, settled, callbacks = [], {}, {}, {}
        for idx, l in enumerate(seg):
            body = re.sub(r"\s+", "", l[24:]).lower()
            if body.startswith("fp") or body == "f" or re.search(r"fpx.*(?:return|submiss|uncertain)", body):
                z = event.fullmatch(l)
                ok("strict FPX outcome, refusal or settlement", z, l[24:104])
                if not z: continue
                name, text, oid, term, done = z.groups()
                if oid:
                    outcomes.append((idx, name, oid))
                elif term:
                    ok("one settlement, terminal equals executed", name not in settled and term == done)
                    settled[name] = (idx, int(term))
                else:
                    want = ("refused, no retry for 30 seconds" if name.startswith("FPX1_")
                            else "refused, FPX exhausted, verify remaining exposure now")
                    ok("one refusal with the correct attempt limit", name not in refusals and text == want)
                    refusals[name] = idx
            elif body.startswith("order") and "fpx" in body:
                z = re.fullmatch(TS + r"order (\d{6,}) (" + fpx_pat.pattern + r") \(" + re.escape(sig) +
                                 r"\) Sell (\w+) qty 1 filled ([01]) stop 0 limit 0 error NoError .* OCO  at (\S+)", l)
                ok("FPX order observation, ID, attribution and terms", z, l[24:104])
                if z: callbacks.setdefault(z[2], []).append((idx, z[1], z[3], int(z[4]), z[5]))
        names = [n for _, n, _ in outcomes]
        returned = sorted((n, oid) for _, n, oid in outcomes)
        ok("sequential FPX1 then optional FPX2, no unreturned evidence",
           len(names) <= 2 and names == ["FPX%d_%s" % (i+1, sig) for i in range(len(names))]
           and set(refusals) | set(settled) | set(callbacks) <= set(names), names)
        holds = [l for l in seg if l[24:].startswith(("HOLD: commission unverified,",
                                                        "additional safety fault: commission unverified,"))]
        ok("one booking commission HOLD",len(holds)==1)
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
           (sorted(o[1][:6] for o in fpx), [(n[:6], i) for n, i in returned]))
        # ---- the executions and orders ----
        ok("new orders belong to FastEval50K", all(tab_orders.get(str(o[0]), {}).get("Strategy") == "FastEval50K" for o in new_od))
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
            def xtime(v):
                try:
                    d_ = _dt.fromisoformat(re.sub(r"(\.\d{6})\d*", r"\1", v))
                    return (d_.astimezone(__import__("datetime").timezone.utc).replace(tzinfo=None) - _td(hours=6)) if d_.tzinfo else d_
                except Exception: return None
            # B3: the submission deadline is provisional. ToString("s") truncates the fill-based value.
            due = te_ct + _td(minutes=10)
            deadline_text = due.isoformat(timespec="seconds")
            def candidate(prefix):
                return [i for i, l in enumerate(seg) if re.sub(r"\s+", "", l[24:]).lower().startswith(prefix)]
            dl, wanted = candidate("drilldeadline"), candidate("exitwanted")
            ok("one effective drill deadline = entry fill + ten minutes", len(dl) == 1 and
               seg[dl[0]][24:] == "drill deadline CT " + deadline_text and
               any(m and m[1] == str(e[9]) and seg.index(l) < dl[0] for l, m in xl))
            ok("scheduled exit request uses effective deadline", len(wanted) <= 1 and
               (not outcomes or wanted) and all(seg[i][24:] == "exit wanted: scheduled CT deadline " + deadline_text
               and dl and i > dl[0] and lt(seg[i]) >= due and lt(seg[i]) >= lt(seg[dl[0]]) for i in wanted))
            orders_by_name = {o[1]:o for o in fpx}
            for i, name, oid in outcomes:
                o = orders_by_name.get(name)
                if not o: continue  # already a failed returned-order match above
                ok("FPX Sell 1 Market without OCO or prices", o[2:5] == (2, 1, 1) and not o[7] and o[8:10] == (0, 0))
                obs = callbacks.get(name, [])
                ok("FPX callback state, quantity and observed time", all(
                    state in ("Initialized", "Submitted", "Accepted", "Working", "CancelPending", "CancelSubmitted",
                              "Cancelled", "Filled") and (state == "Filled") == (qty == 1)
                    and (state not in TERMINAL or abs((xtime(at) or _dt.min)-ct(o[10])) <= tol)
                    for j,key,state,qty,at in obs))
                observations = [seg.index(l) for l,m in xl if m and m[2] == oid]
                first = min([i] + [a[0] for a in obs] + observations)
                request = lt(seg[wanted[0]]) if wanted else _dt.max
                update = ct(o[10])
                ok("FPX request before outcome, order, callbacks and any fill", wanted and first > wanted[0]
                   and lt(seg[i]) >= request and update >= request and (not o[5] or tx_ct >= request)
                   and all(lt(seg[j]) >= request for j in observations)
                   and all(j > wanted[0] and lt(seg[j]) >= request and key == oid and
                           xt >= request and fill <= o[5] for j,key,state,fill,xt in
                           [(j,k,a,b,xtime(t) or _dt.min) for j,k,a,b,t in obs]))
                terminal = [j for j,k,a,b,t in obs if a in TERMINAL and a == DBSTATE.get(o[6]) and b == o[5]]
                ok("FPX terminal callback and settlement agree with DB", terminal and
                   all(j in terminal for j,k,a,b,t in obs if a in TERMINAL) and
                   name in settled and settled[name][1] == o[5] and terminal[0] < settled[name][0]
                   and (not o[5] or (observations and observations[0] < settled[name][0])))
                refusal = refusals.get(name)
                ok("FPX refusal proven by Cancelled 0, callback, settlement and no execution",
                   (o[5] == 1 and refusal is None) or
                   (o[5] == 0 and o[6] == 1 and terminal and refusal is not None and name in settled and
                    terminal[0] < refusal < settled[name][0] and update <= lt(seg[refusal]) + tol))
                if name.startswith("FPX2_"):
                    prior = "FPX1_" + sig
                    proven = prior in refusals and prior in settled and prior in orders_by_name
                    retry = max(lt(seg[refusals[prior]]), ct(orders_by_name[prior][10])) + _td(seconds=30) if proven else _dt.max
                    ok("FPX2 after proven zero-fill settlement and 30 seconds from refusal", proven and
                       settled[prior][1] == 0 and settled[prior][0] < first and lt(seg[settled[prior][0]]) <= lt(seg[first]) and
                       min(lt(seg[first]), lt(seg[i]), update) >= retry and (not o[5] or tx_ct >= retry)
                       and all(lt(seg[j]) >= retry for j in observations)
                       and all(lt(seg[j]) >= retry and (xtime(t) or _dt.min) >= retry for j,k,a,b,t in obs))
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
            ok("one entry return line: the pending signal and the entry order ID", len(er) == 1 and er[0] is not None and er[0].group(1) == sig and eo is not None and er[0].group(2) == str(eo[0]),
               er and er[0] and (er[0].group(1)[:6], er[0].group(2)))
            # R109 2.9: every execution observation names a new execution and agrees with the database (order, name, side, qty, price, time)
            dbx = {str(r[9]): r for r in new_ex}
            good_x = [m_ for _, m_ in xl if m_]
            ok("every execution line names a new execution", all(m_.group(1) in dbx for m_ in good_x), [m_.group(1) for m_ in good_x if m_.group(1) not in dbx][:2])
            def agrees(m_, r):
                t_ = xtime(m_.group(8))
                return (m_.group(2) == str(r[8]) and m_.group(3) == (r[7] or "") and m_.group(4) == {0: "Buy", 1: "Sell"}.get(r[10]) and int(m_.group(5)) == r[3]
                        and abs(float(m_.group(6)) - r[4]) < 1e-6 and t_ is not None and abs(t_ - ct(r[0])) <= _td(milliseconds=1) and m_.group(7) == ("" if r[1] else sig)
                        and fin(r[5]) and r[5] >= 0 and abs(float(m_.group(9)) - r[5]) < 1e-9)
            ok("each new execution observed in the log and every observation agrees with the database",
               all(any(m_.group(1) == k for m_ in good_x) for k in dbx) and all(agrees(m_, dbx[m_.group(1)]) for m_ in good_x if m_.group(1) in dbx),
               [(m_.group(1), m_.group(2), m_.group(4), m_.group(5), m_.group(6), m_.group(8)) for m_ in good_x][:3])
            # B5: both observations precede BookTrade, even if their displayed timestamps tie.
            bookings = candidate("cashexpected") + candidate("closed")
            ok("cash and booked close after both execution observations", len(bookings) == 2 and
               bookings[0] < bookings[1] and lt(seg[bookings[0]]) <= lt(seg[bookings[1]]) and
               all(any(m and m[1] == oid and seg.index(l) < bookings[0] and lt(l) <= lt(seg[bookings[0]])
                       for l,m in xl) for oid in dbx))
            # Commission is Execution.Commission in v35. Fee is separate on disk and included in the tab.

            g1 = (x[4] - e[4]) * 2.0
            ok("one cash line: from 50565.08, gross and modeled net (gross - 2) of the executions, aggregate reported commissions",
               len(cash_l) == 1 and cash_l[0] is not None and cash_l[0].group(2) == "50565.08" and abs(float(cash_l[0].group(3)) - g1) < 0.005
               and abs(float(cash_l[0].group(4)) - (g1 - 2.0)) < 0.005 and cash_l[0][1] == "NaN"
               and all(fin(r[5]) and fin(r[6]) and r[6] == 0 for r in new_ex)
               and abs(float(cash_l[0][5]) - sum(r[5] for r in new_ex)) < 1e-9, cash_l and cash_l[0] and cash_l[0].groups()[1:5])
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
        if bound:
            same_b5(view2)
            ok("complete state through second observation",inventory_pin()==original_files)
            charges = BASE_CASH + gross - cash
            ok("no unexplained balance change",-.005<=charges<=1.885 and
               BASE_CASH-float(ENTRY_CASH)<=charges+.005)
        key_o = lambda v: sorted(tuple(r.get(k) for k in MATERIAL["Orders"]) for r in v["Orders"]["rows"])
        key_x = lambda v: sorted(tuple(r.get(k) for k in MATERIAL["Executions"]) for r in v["Executions"]["rows"])
        ok("second view: same orders and executions on every material term", key_o(view2) == key_o(view) and key_x(view2) == key_x(view))
        ok("second view: no open order, no position", not [r for r in view2["Orders"]["rows"] if r["State"] not in TERMINAL]
           and not [r for r in view2["Positions"]["rows"] if r["Quantity"] != "0"])
        con = sqlite3.connect(DB, uri=True, timeout=2)
        ok("database unchanged at the second view", con.execute(Q_EX, (AID,)).fetchall() == ex and con.execute(Q_OD, (AID,)).fetchall() == od)
        con.close()
        ok("complete log unchanged through second account and database read", pinned_log() == loglines)
        if bound:
            ok("final stopped inventory and digests",inventory_pin()==original_files)
        ok("final cash stable over two complete reads", abs(cash2 - cash) < 0.005, (cash, cash2))
        if all(g for g, _, _ in checks):
            charges = round(BASE_CASH + gross - cash2, 2)
            comps_zero = all(r[5] == 0 and r[6] == 0 for r in new_ex)   # each component explicitly zero (numeric, checked above)
            print("calibration arithmetic: gross %.2f | every execution commission and fee component zero: %s | final cash %.2f | charges = 50565.08 + gross - cash = %.2f"
                  % (gross, comps_zero, cash2, charges), flush=True)
            if re.fullmatch(r"\d{4,6}\.\d{2}", ENTRY_CASH):
                debit = round(BASE_CASH - float(ENTRY_CASH), 2)
                print("entry-side debit (observed in B4): %.2f | round turn: %.2f | cash-only arithmetic consistent: %s"
                      % (debit, charges, comps_zero and 0 < debit <= 5 and 0 < charges <= 10 and abs(charges - 2 * debit) <= 0.02), flush=True)
            # R107 2.10: this tool never certifies the posting model; the sequence needs the kept B4 evidence and a stopped review.
            print("POSTING UNVERIFIED - arithmetic only; no fee setting changes before a stopped review of the kept posting evidence", flush=True)
        else:
            print("calibration arithmetic withheld until every identity check passes; POSTING UNVERIFIED", flush=True)
    flat_stationary()
    print("view: DEMO orders %d, executions %d, cash %.2f" % (len(tab_orders), len(tab_exec), cash), flush=True)
    for good, name, detail in checks:
        if not good: print("FAIL " + name + "  -> " + str(detail)[:220], flush=True)
    bad = [n for g, n, _ in checks if not g]
    print("checks: %d, failed %d" % (len(checks), len(bad)), flush=True)
    print("RESULT:", "RECONCILED" if not bad else "NOT RECONCILED (%d failed)" % len(bad), flush=True)
    return 0 if not bad else 1

if __name__ == "__main__":
    try:
        sys.exit(run())
    except Unresolved as exc:
        print("RESULT: UNRESOLVED:", str(exc), flush=True); sys.exit(2)
    except Exception as exc:
        print("RESULT: UNRESOLVED:", type(exc).__name__, str(exc)[:200], flush=True); sys.exit(2)
