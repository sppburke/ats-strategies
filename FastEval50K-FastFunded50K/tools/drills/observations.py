"""Drill observations shared with the staged, standalone SQLite reader."""
import re
from datetime import datetime, timedelta

STATUS = r"(Disconnected|Disconnecting|ConnectionLost|Connected|Connecting)"
UPDATE = re.compile(r"connection update Status="+STATUS+r", PriceStatus="+STATUS+r", PreviousStatus="+STATUS+
                    r", PreviousPriceStatus="+STATUS+r", live Status="+STATUS+r", live PriceStatus="+STATUS+r", deferred=(True|False)")
RECONNECT = re.compile(r"reconnect (?:[1-9]\d*, new order callback=(?:True|False), position callback=(?:True|False), "
                       r"changed cash=(?:True|False), (?:matching views=(?:True|False)|matching executions \d+, "
                       r"replay completion unverified), manual reconciliation required|history or positions unresolved)")
LOSS = re.compile(r"HOLD: (?:connection lost, orders "+STATUS+r", prices "+STATUS+
                  r"|order or price connection unavailable), reconcile orders, fills, positions and cash manually before restart \(no new entries until restart\)")
PROTECTION = "additional safety fault: protection unverified for 15 seconds with open exposure, check closing orders and connection"
CASH_FAULTS = ("additional safety fault: trade cash or cleanup unconfirmed for 60 seconds",
               "additional safety fault: zero-net trade unconfirmed for 60 seconds, reconcile cash and orders manually")

def no_requests(lines):
    return not any(re.search(r"\bFPX\S* (?:returned|submission uncertain)|cancellation (?:requested|failed) for ", l) for l in lines)

def observations(lines, entry, begin, end, until, closed=None):
    """CT timestamps. Use independent exit time even without callback replay."""
    rows = [(datetime.strptime(l[:23], "%Y-%m-%d %H:%M:%S.%f"), l[24:].rstrip()) for l in lines]
    loss = reconnect = audit = None
    if not entry < begin <= end or not no_requests(lines):
        return False
    holds = [(t, LOSS.fullmatch(msg)) for t,msg in rows if msg.startswith("HOLD:")]
    if len(holds)!=1 or not holds[0][1] or not begin <= holds[0][0] < end + timedelta(seconds=1):
        return False
    if holds[0][1].groups()==("Connected","Connected"):
        return False
    pending = cleared = reserved = False
    for line,(t,msg) in zip(lines,rows):
        if msg.startswith(("recovery marker installed for ", "submitting ")):
            reserved = True
        candidate = "".join(msg.lower().split())
        if candidate.startswith("connection") or (candidate and "connection".startswith(candidate)):
            if line[24:] == "connection confirmed, deferred update cleared":
                if not pending or reserved or t >= entry: return False
                pending, cleared = False, True
                continue
            m = UPDATE.fullmatch(msg)
            if not m: return False
            o,p,_,_,lo,lp,defer = m.groups()
            if defer == "True":
                if cleared or reserved or t >= entry or msg != line[24:]: return False
                if (o,p,lo,lp) != ("Connecting","Connecting","Connected","Connected"): return False
                pending = True
                continue
            if (o,p,lo,lp)!=("Connected",)*4:
                if not begin <= t < end + timedelta(seconds=1): return False
                if (o,p)!=("Connected","Connected"): loss = loss or t
                reconnect = audit = None
            elif loss and not reconnect:
                reconnect = t
        if msg.startswith("reconnect "):
            if not RECONNECT.fullmatch(msg) or not reconnect or t < reconnect: return False
            audit = t
    if pending or not (loss and reconnect and audit and loss <= reconnect < end + timedelta(seconds=1)): return False
    deadlines = [(t,msg.split()[-1]) for t,msg in rows if msg.startswith("drill deadline CT ")]
    if len(deadlines)!=1 or not entry <= deadlines[0][0] <= begin: return False
    due = datetime.fromisoformat(deadlines[0][1])
    if due <= begin: return False
    exposed = min(until,closed) if closed else until
    if exposed >= loss + timedelta(seconds=15) and not any(
            msg==PROTECTION and loss+timedelta(seconds=15)<=t<=exposed for t,msg in rows): return False
    if exposed >= due:
        reason = "scheduled CT deadline "+deadlines[0][1]
        wanted = [t for t,msg in rows if msg=="exit wanted: "+reason and t>=due]
        if not wanted or not any(t>=wanted[0] and msg=="exit ("+reason+") waiting for ownership or platform recovery"
                                 for t,msg in rows): return False
    booked = [t for t,msg in rows if msg.startswith("cash expected ")]
    faults = [t for t,msg in rows if msg in CASH_FAULTS]
    if faults and (len(booked)!=1 or min(faults)<booked[0]+timedelta(seconds=60)): return False
    if booked and until >= booked[0]+timedelta(seconds=60) and not faults: return False
    return True


# OnOrderUpdate has the full order terms. The account retention diagnostic
# alone has neither the parent nor the prices and cannot establish an alias.
NUM = r"-?[0-9]+(?:\.[0-9]+)?(?:[Ee][+-]?[0-9]+)?"
ORDER_EVENT = (r"order (\S*) (.+?) \((\S*)\) (\w+) (\w+) qty (\d+) filled (\d+) stop (" + NUM +
               r") limit (" + NUM + r") error NoError .* OCO (\S*) at (\S+)")
RETAINED = r"retaining account evidence (.+?) (\S+) (\w+) filled (\d+)"
WAITING = r"waiting: unresolved account evidence (.+?) (\S+) (\w+) filled (\d+), reconcile order identity and executions"
BRACKETS = ("Stop loss", "Profit target")
UNFILLED = {"Initialized", "Submitted", "Accepted", "TriggerPending", "Working",
            "ChangePending", "ChangeSubmitted", "CancelPending", "CancelSubmitted", "Cancelled"}


def leg_status(status, count, filled):
    return (status in UNFILLED and count == "0") or (status == "Filled" and count == "1" and filled == 1)


def bracket_evidence(lines, signal, expected, reserved, earlier=(), *, tabs=False):
    """Check each protective leg against its own tab/SQLite ID. Never rewrite IDs."""
    pending, seen = {}, set()
    finals = {terms[0] for terms in expected.values()}
    if len(finals) != len(expected):
        return False
    for index, line in enumerate(lines):
        msg = line[24:]
        waiting = msg.startswith("waiting: unresolved account evidence ")
        if waiting or msg.startswith("retaining account evidence "):
            match = re.fullmatch(WAITING if waiting else RETAINED, msg)
            if not match:
                return False
            name, oid, status, count = match.groups()
            if name not in BRACKETS:
                if oid in finals or (tabs and name != signal):
                    return False
                continue
            if name not in expected:
                return False
            final, _, _, _, _, filled = expected[name]
            if oid == final:
                if name in pending or not leg_status(status, count, filled):
                    return False
                seen.add(name)
                continue
            if (name in seen or oid.isdigit() or not re.fullmatch("[0-9a-f]{32}", oid)
                    or oid in reserved or (status, count) != ("Initialized", "0")):
                return False
            if waiting:
                if name not in pending or pending[name][0] != oid:
                    return False
                continue
            if name in pending:
                return False
            # One retention only. The platform may repeat the same unresolved
            # identity in its waiting diagnostic before the first provider event.
            if any(oid in old for old in earlier) or any(oid in old for old in lines[:index]):
                return False
            diagnostic = f"waiting: unresolved account evidence {name} {oid} Initialized filled 0, reconcile order identity and executions"
            if any(oid in later and later[24:] != diagnostic for later in lines[index+1:]):
                return False
            pending[name] = (oid, line[:23])
        elif msg.startswith("order "):
            event = re.fullmatch(ORDER_EVENT, msg)
            if not event:
                return False
            oid, name, parent, action, status, qty, count, stop, limit, oco, _ = event.groups()
            if name not in BRACKETS:
                if oid in finals or (tabs and name != signal):
                    return False
                continue
            if name not in expected:
                return False
            final, side, loss, target, group, filled = expected[name]
            if (not re.fullmatch(r"\d{6,}", oid) or oid != final or parent != signal or action != side
                    or qty != "1" or not leg_status(status, count, filled)
                    or float(stop) != loss or float(limit) != target or (oco and oco != group)
                    or (name in pending and (count != "0" or line[:23] < pending[name][1]))):
                return False
            pending.pop(name, None)
            seen.add(name)
        elif msg.startswith("execution "):
            execution = re.fullmatch(r"execution (\S+) order (\S+) (.+?) (\w+) qty (\d+) price \S+ signal (\S*) at \S+ commission \S+", msg)
            if not execution:
                return False
            if execution[3] in BRACKETS or execution[2] in finals:
                leg = expected.get(execution[3])
                if (not leg or leg[0] != execution[2] or not leg[5] or execution[3] in pending
                        or execution[4] != leg[1] or execution[5] != "1" or execution[6] != signal
                        or not re.fullmatch(re.escape(leg[0])+r"_\d+", execution[1])):
                    return False
                seen.add(execution[3])
    return not pending


def tab_brackets(lines, st, side, earlier):
    """Use the immutable first qualified pair even when a server fill was not replayed."""
    if not any("account evidence " in row or row[24:].startswith("order ") for row in lines):
        return True
    entry = st["entry"]
    price = float(entry["price"])
    expected = {}
    for key, name in zip(("stop", "target"), BRACKETS):
        action = {"Buy to cover":"BuyToCover", "Buy":"Buy", "Sell":"Sell"}[st["leg_actions"][key]]
        expected[name] = (st["legs"][key], action, price-10*side if key=="stop" else 0,
                          price+20*side if key=="target" else 0, entry["id"], 1)
    reserved = set(st["base_exec_ids"] + st["base_order_ids"]) | set(st["legs"].values())
    reserved.update((entry["id"], entry["order_id"]))
    if st.get("exit"):
        reserved.add(st["exit"]["id"])
    return bracket_evidence(lines, entry["name"], expected, reserved, earlier, tabs=True)


def ticks_ct(when):
    delta = when - datetime.min
    return ((delta.days * 86400 + delta.seconds) * 1000000 + delta.microseconds) * 10


def cash_path(points, before, debit, total, final, entered, exited, fault, *, raw=False, live=False):
    """One micro. A sampled view can skip components. It cannot undo a debit.
    The two fee bursts have separate clocks. Gross is a separate settlement.
    """
    measured = debit == .94 and total == 1.88
    entry = before - debit
    fee_cash = before - total
    last_tick = -1
    last = before
    posted = settled = False
    burst = None
    component = 0
    steps = (.35, .54, .55, .94)
    for tick, value in points:
        if tick < last_tick or not 0 < value < float("inf"):
            return False
        last_tick = tick
        closing = exited is not None and tick >= exited
        if closing and not posted:
            return False
        if tick >= entered and not posted and abs(value-entry) <= .005:
            if fault is not None and tick > fault:
                return False
            if burst is not None and (tick-burst > 50000 or raw and component != 3):
                return False
            component = 0
            posted, burst, last = True, None, entry
            continue
        if abs(value-last) <= .005:
            continue
        if settled or tick < entered:
            return False
        if closing and final is not None and abs(value-final) <= .005:
            if burst is not None:
                return False
            settled, last = True, final
            continue
        if not measured or value >= last or posted != closing:
            return False
        origin = entry if closing else before
        if not any(abs(origin-value-part) < 1e-6 for part in steps):
            return False
        if raw:
            # A complete raw split must include all four measured changes.
            # A single posting of the entire side remains admissible.
            if component == 0 and abs(origin-value-debit) < 1e-6:
                component = 3
            if component >= len(steps) or abs(origin-value-steps[component]) >= 1e-6:
                return False
            component += 1
        if burst is None:
            burst = tick
        if tick-burst > 50000:
            return False
        if closing and abs(value-fee_cash) < 1e-6:
            burst = None
        last = value
    # A stopped strategy may never see a server fill. POST still requires
    # the independent entry sample and two matching, settled account reads.
    return live or (burst is None and (posted or raw))


def sampled_cash(series, day, before, debit, total, final, entry_seen, exit_seen, fault=None, closed=None, live=False):
    def clock(value):
        return ticks_ct(datetime.fromisoformat(day+"T"+value))
    points = [(clock(hms), amount) for hms, amount in series]
    entered = clock(entry_seen)
    exited = clock(exit_seen) if exit_seen else None
    seen = {tick for tick, _ in points}
    return (entered in seen and (exited is None or (exited in seen and (closed is None or exited >= ticks_ct(closed))))
            and cash_path(points, before, debit, total, final, entered, exited,
                          ticks_ct(fault) if fault else None, live=live))


def cash_events(lines, before, debit, total, final, entry_time, close_time, fault):
    # CashValue's embedded UTC timestamp has seven places. The prefix is
    # when the queue was drained, which can be later. Preserve the last tick.
    points = []
    for line in lines:
        msg = line[24:]
        if not msg.startswith("USD CashValue"):
            continue
        m = re.fullmatch(r"USD CashValue #(\d+) ("+NUM+r") UTC (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{7})Z", msg)
        if not m or int(m[1]) != len(points)+1:
            return False
        local = datetime.fromisoformat(m[3][:-1])-timedelta(hours=6)
        points.append((ticks_ct(local)+int(m[3][-1]), float(m[2])))
    return cash_path(points, before, debit, total, final, ticks_ct(entry_time),
                     ticks_ct(close_time) if close_time else None, ticks_ct(fault), raw=True)
