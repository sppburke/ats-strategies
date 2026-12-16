import re, subprocess, sys, os
Z, RC = sys.argv[1], sys.argv[2]
def load(n): return re.sub(r"\brun=(\d)\1{31}\b", lambda m: "run=r" + m.group(1), open(os.path.join(Z, n)).read())   # short ids while editing; hex again on write
def setlog(t, f):   # f(list of log lines) -> list; keeps log.count/log.sent consistent
    head = [l for l in t.splitlines() if not l.startswith("log: ")]; logs = [l[5:] for l in t.splitlines() if l.startswith("log: ")]
    logs = f(logs); head = [re.sub(r"^log\.(count|sent)=\d+$", lambda m: "log.%s=%d" % (m.group(1), len(logs)), l) for l in head]
    return "\n".join(head + ["log: " + l for l in logs]) + "\n"
A8 = load("R113_seq_A8_stopped_r1_ok.txt"); A11 = load("R113_seq_A11_clean_restart_after_r1_ok.txt"); A12 = load("R113_seq_A12_stopped_r2_ok.txt")
WS0 = "2026-12-15 17:00:00.000 watchdog started, heartbeat C:\\x\\DEMO.txt.heartbeat, run=r0"
cases = [("A12 state", A12, 0), ("A8 state", A8, 0), ("A11 state (R2 live)", A11, 1),
         ("orphan earlier watchdog start (R114)", setlog(A8, lambda L: [WS0] + L), 1),
         ("orphan watchdog start with its own stop", setlog(A8, lambda L: [WS0, "2026-12-15 17:01:00.000 watchdog stopped, recovery required=False , stateOk=True, validated=True, run=r0"] + L), 0),
         ("watchdogstopped (no separator)", setlog(A12, lambda L: [l.replace("watchdog stopped", "watchdogstopped") if "run=r1" in l and "stopped" in l else l for l in L]), 1),
         ("truncated startup of R2", setlog(A12, lambda L: [l.split("orders and prices")[0] if "startup DEMO" in l and "run=r2" in l else l for l in L]), 1),
         ("R1 stopped twice", setlog(A8, lambda L: L + ["2026-12-15 18:46:00.000 watchdog stopped, recovery required=False , stateOk=True, validated=True, run=r1"]), 1),
         ("R1 restarts after its stop", setlog(A8, lambda L: L + ["2026-12-15 18:47:00.000 watchdog started, heartbeat C:\\x\\DEMO.txt.heartbeat, run=r1"]), 1),
         ("heartbeat lines missing (A12)", "\n".join(l for l in A12.splitlines() if not l.startswith("hb")) + "\n", 0),
         ("heartbeat names R1 at A12", A12.replace("hb2.run=r2", "hb2.run=r1"), 1),
         ("SINCE used", A12.replace("log.since=\n", "log.since=2026-12-15 17:00\n"), 1),
         ("R115: R2 MANUAL OFF before R1 stopped", setlog(A12, lambda L: [x for l in L for x in ([l, "2026-12-15 18:42:00.000 MANUAL OFF UTC 2026-12-16T00:42:00.0000000Z C:\\x\\DEMO.manual, run=r2, HOLD, no authored orders until reconciliation and restart"] if l.startswith("2026-12-15 18:40:14.000 MANUAL ON") else [l])]), 1),
         ("R115: cut-off 'watchdog stoppe' line", setlog(A12, lambda L: L[:-1] + ["2026-12-15 18:59:59.000 watchdog stoppe"] + L[-1:]), 1),
         ("R115: startup recovery True without date", setlog(A12, lambda L: [l.replace("recovery required=False ", "recovery required=True FPL1_x") if "startup DEMO" in l and "run=r2" in l else l for l in L]), 1),
         ("R115: no run and a malformed line (no fallback)", setlog(A12, lambda L: ["2026-12-15 17:00:00.000 watchdog stoppe"]), 1),
         ("R116: a trailing cut-off 'wat'", setlog(A12, lambda L: L + ["2026-12-15 19:01:00.000 wat"]), 1),
         ("R116: stop line without the signal separator", setlog(A12, lambda L: [l.replace("recovery required=False , stateOk", "recovery required=False, stateOk") for l in L]), 1),
         ("R116: startup 'recovery required=False <date>'", setlog(A12, lambda L: [l.replace("recovery required=False ", "recovery required=False 2026-12-16") if "startup DEMO" in l and "run=r2" in l else l for l in L]), 1),
         ("R116: no log digest", A12.replace("log.sha256=" + "5e" * 32 + "\n", ""), 1),
         ("R116: no run, no digest (no fallback)", setlog(A12, lambda L: ["2026-12-15 17:00:00.000 session close enabled=True"]).replace("log.sha256=" + "5e" * 32 + "\n", ""), 1),
         ("R116: no run, all in order (fallback applies)", setlog(A12, lambda L: ["2026-12-15 17:00:00.000 session close enabled=True"]).replace("hb1.run=", "hbx.run=").replace("hb2.run=", "hby.run="), 1),
         ("R116: a time-stamp-only line", setlog(A12, lambda L: L + ["2026-12-15 19:01:00.000 "]), 1),
         ("R117: 'watch dog started' of another run", setlog(A12, lambda L: L[:3] + ["2026-12-15 17:05:00.450 watch dog started, heartbeat C:\\x\\DEMO.txt.heartbeat, run=r9"] + L[3:]), 1),
         ("R117: two watchdog starts joined", setlog(A12, lambda L: [l + "2026-12-15 18:50:00.600 watchdog started, heartbeat C:\\x\\DEMO.txt.heartbeat, run=r9" if l.startswith("2026-12-15 18:50:00.500 watchdog started") else l for l in L]), 1),
         ("R117: a lone cut-off 'Simulation dr' (no fallback)", setlog(A12, lambda L: ["2026-12-15 17:00:00.000 Simulation dr"]), 1),
         ("R117: a line with a space before its time stamp", setlog(A12, lambda L: L + [" 2026-12-15 19:01:00.000 execution 7"]), 1),
         ("R118: heartbeat path hiding R9", setlog(A12, lambda L: [l.replace("watchdog started, heartbeat C:", "watchdog started, heartbeat , run=r9 watchdog started, heartbeat C:") if "run=r2" in l and "watchdog started" in l else l for l in L]), 1),
         ("R118: impossible stop time, no heartbeat", "\n".join(x for x in setlog(A12, lambda L: [l.replace("2026-12-15 19:00:00.000", "2026-12-15 99:99:99.000") for l in L]).splitlines() if not x.startswith("hb")) + "\n", 1),
         ("R119: log snapshot without its final line break", A12.replace("log.terminated=True", "log.terminated=False"), 1),
         ("R118: orphan watchdog start before R2's startup", setlog(A12, lambda L: [x for l in L for x in (["2026-12-15 18:49:59.000 watchdog started, heartbeat C:\\x\\DEMO.txt.heartbeat, run=r9", l] if l.startswith("2026-12-15 18:50:00.150") else [l])]), 1)]
ok = 0
for name, text, want in cases:
    text = re.sub(r"\brun=(r\d)\b", lambda m: "run=" + m.group(1)[1] * 32, text)   # v31-style run ids
    p = os.path.join(Z, "rc_" + re.sub(r"\W", "_", name) + ".txt"); open(p, "w").write(text)
    r = subprocess.run([sys.executable, RC, p], capture_output=True, text=True)
    good = r.returncode == want; ok += good
    print(("ok   " if good else "BAD  ") + "%-42s want %d got %d | %s" % (name, want, r.returncode, (r.stdout.strip().splitlines() or ["?"])[-1][:100]))
print("runs_check cases %d, as intended %d" % (len(cases), ok))
