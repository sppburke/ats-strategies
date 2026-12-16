"""The v35 FastEval50K log grammar shared by state_eval.py and runs_check.py (R113-R117 F1/F4, 15 Dec).

v35 writes every log line through Note(): the time stamp "yyyy-MM-dd HH:mm:ss.fff", one space, then the text (the only use of that
time-stamp format in v35). The event lines (startup, drill authorisation, MANUAL transition, watchdog start and stop) are matched
exactly as v35 writes them, without stripping (the box transport keeps trailing spaces). Candidates for these events are found on
the text after the time stamp with all white space removed and case ignored (no other v35 literal contains these keywords), also
when the line is cut off inside the leading words. A line is malformed when it does not begin with the exact time stamp and text,
holds a second log-style time stamp (two joined lines), or is an event candidate outside its exact grammar."""
import re
from datetime import datetime
TS = r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d{3} "
RUNID, SIGF = r"[0-9a-f]{32}", r"FP[LS]\d+_[0-9a-f]{32}"          # Guid "N" run ids; live signal names
PATH = r"(?=[^,\s])(?:(?!run=)[^,])+"                             # R117/R118 F1: no comma and no "run=" anywhere in a path
GR_SU = (TS + r"startup DEMO MNQ (03-27|MAR27), run=(" + RUNID + r"), stateOk=(True|False), orders and prices connected=(True|False), flat=(True|False), "
         r"recovery required=(?:True (" + SIGF + r") \d{4}-\d\d-\d\d|False (?:" + SIGF + r")?)$")
GR_DR = TS + r"Simulation drills enabled on DEMO at \d\d:\d\d(?:,\d\d:\d\d)* Chicago, DrillOnly=(True|False)$"
GR_MN = (TS + r"MANUAL (ON|OFF) UTC (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{7}Z) " + PATH + r"\.manual, run=(" + RUNID + r"), HOLD, "
         r"no authored orders until reconciliation and restart$")
GR_WS = TS + r"watchdog started, heartbeat " + PATH + r"\.txt\.heartbeat, run=(" + RUNID + r")$"
STOP_RE = re.compile(TS + r"watchdog stopped, recovery required=(True|False) ((?:" + SIGF + r")?), stateOk=(True|False), validated=(True|False), run=(" + RUNID + r")$")
BENIGN_STARTUP = TS + r"startup requires connected order and price services$"
EMB_TS = re.compile(r"\d{4}-\d\d-\d\d\s*\d\d:\d\d:\d\d\.\d{3}")    # a log-style time stamp inside the text = two joined lines


def body(l):   # the text after a (possibly malformed) leading time stamp, without any white space
    return re.sub(r"\s+", "", re.sub(r"^\s*\d{4}-\d\d-\d\d\s*\d\d:\d\d:\d\d(?:\.\d+)?", "", l))
def low(l): return body(l).lower()
def cut(l, lead): b = low(l); return len(b) >= 1 and lead.lower().startswith(b)
def c_su(l): b = low(l); return "startupdemo" in b or cut(l, "startupDEMOMNQ") or (b.startswith("startup") and not re.match(BENIGN_STARTUP, l))
def c_dr(l): return "simulationdrills" in low(l) or cut(l, "SimulationdrillsenabledonDEMOat")
def c_mn(l): b = low(l); return "manualon" in b or "manualoff" in b or cut(l, "MANUALONUTC") or cut(l, "MANUALOFFUTC")
def c_st(l): return "watchdogstop" in low(l) or cut(l, "watchdogstopped,recoveryrequired=")
def c_ws(l): return "watchdogstart" in low(l) or cut(l, "watchdogstarted,heartbeat")
def c_wd(l): return "watchdogst" in low(l) or cut(l, "watchdogst")
def g_su(l): return re.match(GR_SU, l)
def g_dr(l): return re.match(GR_DR, l)
def g_mn(l): return re.match(GR_MN, l)
def g_ws(l): return re.match(GR_WS, l)
def g_st(l): return STOP_RE.match(l)
def ts_ok(l):   # R118 F1: the time stamp's values are a real time
    try: datetime.strptime(l[:23], "%Y-%m-%d %H:%M:%S.%f"); return True
    except ValueError: return False
def malformed(l):
    return bool(not re.match(TS + r"\S", l) or not ts_ok(l) or EMB_TS.search(l[24:]) or (c_su(l) and not g_su(l)) or (c_dr(l) and not g_dr(l))
                or (c_mn(l) and not g_mn(l)) or (c_st(l) and not g_st(l)) or (c_ws(l) and not g_ws(l)) or (c_wd(l) and not (g_st(l) or g_ws(l))))
# every v35 entry, order, execution, exit or booking form (R113-R117 F4), on the white-space-free text, case ignored; USD CashValue lines
# can appear without a trade and stay allowed; the exposure line only in its exact all-zero agreeing form
BAD = tuple(x.lower() for x in (
    "recoverymarkerinstalledfor", "submitting", "entryreturn", "execution", "duplicateexecution", "queuedexecution", "pending", "order", "exitwanted:", "exit(",
    "cancellationrequestedfor", "cancellationfailedfor", "closed", "cashexpected", "cashconfirmed", "realizedmodel", "applied", "zero-netroundtrip",
    "retired", "entryskipped:", "entryunresolved", "drillskipped", "drilldeadline", "noentry:", "retainingaccountevidence", "accountobstacle:",
    "stopcoverage", "cashobserved", "waitingforsiblingof", "OCOcancellationreconciled", "waiting:", "closingupdatesreconciled", "partialcloselotallocation",
    "reconnect"))   # R118 F4: v35 audits a reconnect only with an active entry (LiveWatch returns earlier when idle)
EXPO_FLAT = TS + r"signed strategy 0, PositionAccount 0, account row 0, ledger 0, other exposure False: agree$"
def trading(l):
    b = low(l)
    return bool(b.startswith(BAD) or b in ("f","fp") or "fpx" in b or ("signedstrategy" in b and not re.match(EXPO_FLAT, l)))
# 16 Dec (R123 F1): v32 writes one note per connection-status update and one when a deferred startup update is settled
# (v32 CHANGES.md lines 27-38); v33 writes the same two texts and "?" for a live value it could not read (v33 CHANGES.md 27-42),
# reported below as a live service not Connected. The connection history of a qualification interval may hold only fully connected reports and,
# on an observation-only (unscheduled) run, the documented startup deferral: Connecting/Connecting reported while both live values
# are Connected, followed by its clearance. Everything else is a problem: other adverse reports, live services not Connected, a
# deferral on a scheduled run, a deferral never cleared, a clearance without a permitted deferral, a malformed connection line.
# R125 F1: every status token must be a value of NinjaTrader.Cbi.ConnectionStatus as installed (8.1.9.1, read by reflection,
# tests_1216/enum_probe_box.txt: Disconnected, Disconnecting, ConnectionLost, Connected, Connecting); "?" only for a live value v33 could not read.
CS = r"(Disconnected|Disconnecting|ConnectionLost|Connected|Connecting)"
CU_RE = re.compile(TS + r"connection update Status=" + CS + r", PriceStatus=" + CS + r", PreviousStatus=" + CS + r", PreviousPriceStatus=" + CS + r", "
                   r"live Status=(Disconnected|Disconnecting|ConnectionLost|Connected|Connecting|\?), "
                   r"live PriceStatus=(Disconnected|Disconnecting|ConnectionLost|Connected|Connecting|\?), deferred=(True|False)$")
CC_RE = re.compile(TS + r"connection confirmed, deferred update cleared$")
def c_cn(l): return low(l).startswith("connection") or cut(l, "connection")   # R125 F1: also a line cut off inside the word
def conn_problems(lines, scheduled=False):
    out, open_, cleared = [], False, False
    for l in lines:
        if not c_cn(l): continue
        m, c = CU_RE.match(l), CC_RE.match(l)
        if m:
            st, pst, _pv, _ppv, lst, lpst, d = m.groups()
            if (lst, lpst) != ("Connected", "Connected"): out.append("live service not Connected: " + l[24:120])
            elif d == "True":
                if scheduled: out.append("deferred connection exception on a scheduled run: " + l[24:120])
                elif (st, pst) != ("Connecting", "Connecting"): out.append("deferral other than the documented Connecting pair: " + l[24:120])
                elif cleared: out.append("renewed deferral after the clearance (the startup check completes once): " + l[24:120])   # R125 F1
                else: open_ = True
            elif (st, pst) != ("Connected", "Connected"): out.append("adverse connection report: " + l[24:120])
        elif c:
            if not open_: out.append("clearance without a permitted deferral: " + l[24:120])
            open_, cleared = False, True
        else: out.append("malformed connection line: " + l[24:120])
    if open_: out.append("deferred connection update not cleared")
    return out
