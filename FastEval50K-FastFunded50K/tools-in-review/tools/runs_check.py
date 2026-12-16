"""R113-R117 F6 (15 Dec): verified shutdown of every identified run in a complete state read (SR without SINCE).
Usage: python3 runs_check.py <SR file>. Exit 0 = "ALL RUNS STOPPED"; 1 = not verified (the reasons are printed).
A run is identified by any startup or watchdog start line (an orphan watchdog start counts). Every identified run must close with
exactly one stop line of its own before any line of another run; manual lines belong to the open run; nothing may remain open at the
end of the log; the heartbeat names the last run. Every line is held to the shared exact v35 grammar (log_grammar.py: the exact time
stamp first, no second one, every startup, drill, manual and watchdog candidate in its exact form). A complete read needs no SINCE,
matching counts and a valid log digest. Runs print by id prefix only."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from log_grammar import GR_SU, GR_WS, GR_MN, STOP_RE, c_su, c_ws, c_st, c_mn, malformed
kv, logs = {}, []
for line in open(sys.argv[1], encoding="utf-8", errors="replace"):
    line = line.rstrip("\r\n")
    if line.startswith("log: "): logs.append(line[5:]); continue
    if "=" in line and not line.startswith(" "): k, v = line.split("=", 1); kv.setdefault(k, v)
bad = []
if kv.get("log.since"): bad.append("SINCE was used (a complete read is needed)")
if not (kv.get("log.sent", "").isdigit() and kv.get("log.count", "").isdigit() and int(kv["log.sent"]) == int(kv["log.count"]) == len(logs)):
    bad.append("log incomplete (sent %s, count %s, received %d)" % (kv.get("log.sent"), kv.get("log.count"), len(logs)))
if not re.fullmatch(r"[0-9a-f]{64}", kv.get("log.sha256", "")): bad.append("no valid log digest (log.sha256) in the state read")
if kv.get("log.terminated") != "True": bad.append("the log snapshot does not end with a line break (a cut-off last line)")   # R119
ev = []   # (index, kind, run)
for i, l in enumerate(logs):
    if malformed(l): bad.append("line outside the bot's form or grammar: %s" % l[:90])
    for c, g, kind, grp in ((c_su, re.compile(GR_SU), "startup", 2), (c_ws, re.compile(GR_WS), "watchdog start", 1), (c_st, STOP_RE, "stop", 5),
                            (c_mn, re.compile(GR_MN), "manual", 3)):
        if c(l):
            m = g.match(l)
            if m: ev.append((i, kind, m.group(grp)))
open_run, runs, stopped = None, [], {}
for i, kind, rid in ev:
    if rid not in runs and kind != "stop": runs.append(rid)
    if kind == "manual":   # a switch transition belongs to the open run only
        if open_run != rid: bad.append("manual line of run %s while %s is open" % (rid[:8], open_run and open_run[:8]))
        continue
    if kind == "stop":
        if open_run != rid: bad.append("stop line of run %s without its own open run (open: %s)" % (rid[:8], open_run and open_run[:8]))
        elif rid in stopped: bad.append("run %s stopped twice" % rid[:8])
        else: stopped[rid] = i
        open_run = None
    else:
        if open_run is not None and open_run != rid: bad.append("run %s has no stop line before run %s" % (open_run[:8], rid[:8]))
        if rid in stopped: bad.append("run %s restarts after its stop" % rid[:8])
        open_run = rid
if open_run is not None: bad.append("run %s has no stop line (an instance may be live)" % open_run[:8])
for rid in runs:
    if rid in stopped:
        m = STOP_RE.match(logs[stopped[rid]])
        print("run %s: stop %s (recovery required=%s, stateOk=%s, validated=%s)" % (rid[:8], logs[stopped[rid]][11:23], m.group(1), m.group(3), m.group(4)))
    elif not any(rid[:8] in b for b in bad): bad.append("run %s has no stop line" % rid[:8])
if not runs and not bad: bad.append("no run identified (no startup or watchdog start line), nothing else wrong: the no-run fallback of A-abort step 2 applies")
elif not runs: bad.append("no run identified, and the log above is not in order: no fallback, go to the owner")
hr = kv.get("hb2.run") or kv.get("hb1.run")
if runs and hr and hr != runs[-1]: bad.append("the heartbeat names another run than the last one in the log")
if bad:
    for b in bad: print("NOT VERIFIED: " + b)
    sys.exit(1)
print("ALL RUNS STOPPED (%d runs)" % len(runs))
