"""a0a_check.py <fresh SR file> <reference SR file> (A0a, R123 I1): the old class's state must match the last successful
read after Wednesday's sequence ended: every key line in the same order with the same value (files,
record, both heartbeat samples, log count, digest and termination, identity counts), the same log lines, and the fresh read's two box
times at least 7 s apart. Only nowUtc and nowUtc2 may differ. Prints A0A STATE UNCHANGED (exit 0) or the first differences (exit 1).
Run runs_check.py on the same SR as well (ALL RUNS STOPPED)."""
import os, sys
from datetime import datetime
REF = sys.argv[2]
def split(path):
    keys, logs = [], []
    for line in open(path, encoding="utf-8", errors="strict").read().split("\n"):
        if line == "": continue
        if line.startswith("log: "): logs.append(line); continue
        keys.append(line)
    return keys, logs
rk, rl = split(REF); fk, fl = split(sys.argv[1])
times = {l.split("=", 1)[0]: l.split("=", 1)[1] for l in fk if l.startswith(("nowUtc=", "nowUtc2="))}
strip = lambda ks: [l for l in ks if not l.startswith(("nowUtc=", "nowUtc2="))]
bad = []
if strip(rk) != strip(fk):
    a, b = strip(rk), strip(fk)
    diff = [(i, a[i] if i < len(a) else None, b[i] if i < len(b) else None) for i in range(max(len(a), len(b))) if (a[i] if i < len(a) else None) != (b[i] if i < len(b) else None)]
    bad.append("key lines differ from reference read (%d): %s" % (len(diff), diff[:3]))
if rl != fl: bad.append("log lines differ from reference read (%d vs %d lines)" % (len(rl), len(fl)))
try:
    t1, t2 = (datetime.fromisoformat(times[k][:26].rstrip("Z") if len(times[k]) > 26 else times[k].rstrip("Z")) for k in ("nowUtc", "nowUtc2"))
    if (t2 - t1).total_seconds() < 7: bad.append("box times less than 7 s apart")
except Exception as e:
    bad.append("box times missing or invalid: %s" % e)
for x in bad: print("DIFF " + x)
print("A0A STATE UNCHANGED" if not bad else "A0A STATE CHANGED: no installation, the owner decides")
sys.exit(0 if not bad else 1)
