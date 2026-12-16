# se_conn_run.py (16 Dec, R123 F1): runs da2's evaluator suite (se113/gen.py, which execs new_cases.py: 232 cases) with its case
# files written to this folder, then the connection-history cases below on the same sequences (A4 A7 A8 A11 A12, B3, B5).
import io, os, re, sys, contextlib
# The evaluator kit (gen.py + new_cases.py, written by an earlier agent session) lives in the shared folder bot/tests_harness; the
# replacements below redirect the two session paths written inside gen.py to this folder and to the kit.
SRC = "/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/tests_harness/se113/"
HERE = os.path.dirname(os.path.abspath(__file__)) + "/se_cases/"
os.makedirs(HERE, exist_ok=True)
src = open(SRC + "gen.py").read()
src = src.replace('p = "/tmp/claude-1000/s/871084502059/scratchpad/se113/" + re.sub', 'p = "' + HERE + '" + re.sub')
src = src.replace('exec(open("/tmp/claude-1000/s/871084502059/scratchpad/se113/new_cases.py").read())', 'exec(open("' + SRC + 'new_cases.py").read())')
src = src.replace('print("cases %d, as intended %d" % (len(A), sum(A)))', 'BASE = (len(A), sum(A))')
g = {"__name__": "gen"}
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(compile(src, "gen.py", "exec"), g)
base = g["BASE"]
print("base suite: cases %d, as intended %d" % base)
for l in buf.getvalue().splitlines():
    if l.startswith("BAD"): print(l[:180])
run, sample, rec, live, hb, pre, stop, trade = (g[k] for k in ("run", "sample", "rec", "live", "hb", "pre", "stop", "trade"))
L1, manR1, A11AUD, A7AUD = g["L1"], g["manR1"], g["A11AUD"], g["A7AUD"]
s4, s7, s8, s11, s12 = (g[k] for k in ("s4", "s7", "s8", "s11", "s12"))
a4, a7, a8, a11, a12 = (g[k] for k in ("a4", "a7", "a8", "a11", "a12"))
G, SIG, DAY, T, F = g["G"], g["SIG"], g["DAY"], g["T"], g["F"]
def cu(ts, st, pst, lst="Connected", lpst="Connected", d="True", pv="Connected", ppv="Connected"):
    return ("2026-12-15 %s connection update Status=%s, PriceStatus=%s, PreviousStatus=%s, PreviousPriceStatus=%s, live Status=%s, "
            "live PriceStatus=%s, deferred=%s" % (ts, st, pst, pv, ppv, lst, lpst, d))
def cl(ts): return "2026-12-15 %s connection confirmed, deferred update cleared" % ts
def hist(t0, kind):   # connection lines in a run's interval right after its watchdog start at <t0>.500
    a, b = t0 + ".600", t0[:-2] + "05.510"
    return {"documented+clear": [cu(a, "Connecting", "Connecting"), cl(b)],
            "documented, no clearance": [cu(a, "Connecting", "Connecting")],
            "Disconnected deferred+clear": [cu(a, "Disconnected", "Connecting"), cl(b)],
            "connected report, live Disconnected": [cu(a, "Connected", "Connected", lst="Disconnected", d="False")],
            "all connected": [cu(a, "Connected", "Connected", d="False")],
            "clearance alone": [cl(b)],
            "cut-off connection line": ["2026-12-15 %s connection update Status=Connecting" % a],
            # v33 (CHANGES.md 35-42): "?" where a live value could not be read
            "v33 live values unreadable": [cu(a, "Connected", "Connected", lst="?", lpst="?", d="False")],
            "v33 live PriceStatus unreadable": [cu(a, "Connected", "Connected", lpst="?", d="False")],
            "v33 Disconnected report, live values unreadable": [cu(a, "Disconnected", "Connected", lst="?", lpst="?", d="False")],
            # R125 F1: a line cut off inside "connection"; a previous-status token outside the platform enumeration; a second
            # deferral-and-clearance cycle; and the permitted form with several eligible updates before the one clearance
            "cut inside the word": ["2026-12-15 %s connectio" % a],
            "cut to one letter": ["2026-12-15 %s c" % a],
            "PreviousStatus=garbage, deferral+clear": [cu(a, "Connecting", "Connecting", pv="garbage"), cl(b)],
            "PreviousPriceStatus=garbage, connected report": [cu(a, "Connected", "Connected", d="False", ppv="garbage")],
            "second deferral+clear cycle": [cu(a, "Connecting", "Connecting"), cl(b), cu(t0[:-2] + "06.000", "Connecting", "Connecting"), cl(t0[:-2] + "10.510")],
            "two deferred updates, one clearance": [cu(a, "Connecting", "Connecting"), cu(t0 + ".900", "Connecting", "Connecting"), cl(b)],
            "ConnectionLost report": [cu(a, "ConnectionLost", "Connected", d="False")],
            "Disconnecting previous values, connected report": [cu(a, "Connected", "Connected", d="False", pv="Disconnecting", ppv="ConnectionLost")]}[kind]
R = []
def case(name, text, args, want): R.append(run("R123 F1: " + name, text, args, want))
# A4 flat_start (R1 at 17:05:00)
for k, w in (("documented+clear", "PASS"), ("documented, no clearance", "FAIL"), ("Disconnected deferred+clear", "FAIL"),
             ("connected report, live Disconnected", "FAIL"), ("all connected", "PASS"), ("clearance alone", "FAIL"), ("cut-off connection line", "FAIL")):
    case("A4 " + k, s4(L1 + hist("17:05:00", k)), a4, w)
sys.path.insert(0, os.path.dirname(g["SE"])); import log_grammar as LG   # the rehearsal copy that state_eval.py imports
# v33: a "?" live value fails as a live service not Connected (not as a malformed line)
for k in ("v33 live values unreadable", "v33 live PriceStatus unreadable", "v33 Disconnected report, live values unreadable"):
    case("A4 " + k, s4(L1 + hist("17:05:00", k)), a4, "FAIL")
    pr = LG.conn_problems(hist("17:05:00", k))
    R.append(len(pr) == 1 and pr[0].startswith("live service not Connected: "))
    print("v33 grammar %s: %s" % (k, pr))
# R125 F1 at A4 (flat_start), then the same histories at A7, A8, A11 (as the predecessor and as R2) and A12
R125 = (("cut inside the word", "FAIL"), ("cut to one letter", "FAIL"), ("PreviousStatus=garbage, deferral+clear", "FAIL"),
        ("PreviousPriceStatus=garbage, connected report", "FAIL"), ("second deferral+clear cycle", "FAIL"),
        ("two deferred updates, one clearance", "PASS"), ("ConnectionLost report", "FAIL"),
        ("Disconnecting previous values, connected report", "PASS"))
for k, w in R125: case("R125 A4 " + k, s4(L1 + hist("17:05:00", k)), a4, w)
# A7 handoff_ack and A8 stopped r1 (R1's interval holds the history before its handoff)
for k, w7, w8 in (("documented+clear", "PASS", "PASS"), ("documented, no clearance", "FAIL", "UNRESOLVED"), ("connected report, live Disconnected", "FAIL", "UNRESOLVED")):
    case("A7 " + k, s7(L1 + hist("17:05:00", k) + manR1), a7, w7)
    case("A8 " + k, s8(L1 + hist("17:05:00", k) + manR1 + stop("r1", "18:45:00")), a8, w8)
# A11 clean_restart r2 (R2 at 18:50:00) after r1, and the predecessor's history; A12 stopped r2
P1 = lambda k: L1 + hist("17:05:00", k) + manR1 + stop("r1", "18:45:00")
case("A11 R2 documented+clear, R1 documented+clear", s11(P1("documented+clear") + pre("r2", ts="18:50:00") + hist("18:50:00", "documented+clear")), a11, "PASS")
case("A11 R2 clean, predecessor R1 deferral never cleared", s11(P1("documented, no clearance") + pre("r2", ts="18:50:00")), a11, "FAIL")
case("A11 R2 Disconnected deferred+clear", s11(P1("documented+clear") + pre("r2", ts="18:50:00") + hist("18:50:00", "Disconnected deferred+clear")), a11, "FAIL")
case("A12 R2 documented+clear", s12(P1("documented+clear") + pre("r2", ts="18:50:00") + hist("18:50:00", "documented+clear") + stop("r2", "19:00:00")), a12, "PASS")
case("A12 R2 connected report, live Disconnected", s12(P1("documented+clear") + pre("r2", ts="18:50:00") + hist("18:50:00", "connected report, live Disconnected") + stop("r2", "19:00:00")), a12, "UNRESOLVED")
# B3 clean_restart with the 18:30 drill (scheduled: no deferral at all) and B5 cal_done
R2 = L1 + stop("r1", "17:20:00") + pre("r2", ts="17:30:00")
R3 = R2 + stop("r2", "17:40:00") + pre("r3", ts="18:10:00", drill="18:30")
h3 = live("r3", (T, F, F, T, T, F), (T, F, F, T, T, F))
b3 = ["clean_restart", "--run", "r3", "--prev-run", "r2", "--prev-route", "r2", "--drill", "18:30", "--mvid", G, "--build", "v29"]
case("B3 scheduled run with the documented deferral and clearance", sample(rec(), *h3, R3 + hist("18:10:00", "documented+clear")), b3, "FAIL")
case("B3 scheduled run, all connected", sample(rec(), *h3, R3 + hist("18:10:00", "all connected")), b3, "PASS")
hc = live("r3", (T, T, F, T, T, T), (T, T, F, T, T, T))
case("B5 cal_done with the documented deferral and clearance", sample(rec("RECOVERY", "1", SIG, DAY), *hc, R3 + hist("18:10:00", "documented+clear") + trade("r3")), ["cal_done", "--run", "r3"], "FAIL")
for k, w in R125:
    w8 = "PASS" if w == "PASS" else "UNRESOLVED"
    case("R125 A7 " + k, s7(L1 + hist("17:05:00", k) + manR1), a7, w)
    case("R125 A8 " + k, s8(L1 + hist("17:05:00", k) + manR1 + stop("r1", "18:45:00")), a8, w8)
    case("R125 A11 predecessor R1 " + k, s11(P1(k) + pre("r2", ts="18:50:00")), a11, w)
    case("R125 A11 R2 " + k, s11(P1("documented+clear") + pre("r2", ts="18:50:00") + hist("18:50:00", k)), a11, w)
    case("R125 A12 R2 " + k, s12(P1("documented+clear") + pre("r2", ts="18:50:00") + hist("18:50:00", k) + stop("r2", "19:00:00")), a12, w8)
print("connection cases %d, as intended %d" % (len(R), sum(R)))
print("TOTAL cases %d, as intended %d" % (base[0] + len(R), base[1] + sum(R)))
