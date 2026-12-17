"""D1 observations shared with the staged, standalone SQLite reader."""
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
