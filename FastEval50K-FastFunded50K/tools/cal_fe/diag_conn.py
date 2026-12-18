#!/usr/bin/env python3
"""diag_conn.py <state read file> [full run id]: the startup connection diagnostics of the strategy (v33 and later: FastPass50K /
FastEval50K), read OFFLINE from a state read already saved by state_read.ps1 (no box access). Prints counts and connection-status
names only, never a log line. v45 inherits v44 C4 startup deferral and clearance. A4/A11 must select the full new run ID
from the corresponding heartbeat. Omission remains available only for historical reads.

Counted per run (runs are delimited by the strategy's startup lines; the run id is printed by prefix only):
  connection updates, by (Status, PriceStatus, live Status, live PriceStatus, deferred)
  "connection confirmed, deferred update cleared" lines
  "connection lost" HOLD lines and "order or price connection unavailable" lines
Verdict line: CONNECTING AT START: yes|no|unknown (yes when any update or connection-lost HOLD shows Connecting; unknown without a
complete read holding the run's startup line, R139 note 4). Exit 0 = clean, including a properly cleared pair,
3 = connection problem, 2 = unknown."""
import os, re, sys
from collections import Counter, OrderedDict
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools"))
from log_grammar import CU_RE, CC_RE, RUNID, conn_problems, g_su

if len(sys.argv) not in (2, 3) or (len(sys.argv) == 3 and not re.fullmatch(RUNID, sys.argv[2])):
    print("CONNECTING AT START: unknown (expected a complete run id)")
    sys.exit(2)
path = sys.argv[1]; want = sys.argv[2] if len(sys.argv) == 3 else ""
logs = [l[5:].rstrip("\r\n") for l in open(path, encoding="utf-8", errors="replace") if l.startswith("log: ")]
UPD = re.compile(r"connection update Status=(\w+), PriceStatus=(\w+), PreviousStatus=(\w+), PreviousPriceStatus=(\w+), "
                 r"live Status=([\w?]+), live PriceStatus=([\w?]+), deferred=(True|False)")
starts = Counter()
runs = OrderedDict(); cur = "(before any startup)"
for l in logs:
    m = g_su(l)
    if m:
        cur = m[2]
        starts[cur] += 1
    r = runs.setdefault(cur, {"lines": [], "updates": Counter(), "cleared": 0, "lost": 0, "lost_status": Counter(), "unavailable": 0})
    r["lines"].append(l)
    u = UPD.search(l)
    if u: r["updates"][(u.group(1), u.group(2), u.group(5), u.group(6), u.group(7))] += 1
    if "connection confirmed, deferred update cleared" in l: r["cleared"] += 1
    lm = re.search(r"\bconnection lost, orders (\w+), prices (\w+)", l)
    if lm and "connection update" not in l: r["lost"] += 1; r["lost_status"][(lm.group(1), lm.group(2))] += 1
    if "order or price connection unavailable" in l: r["unavailable"] += 1
any_connecting = problem = False
kv = {}
for l in open(path, encoding="utf-8", errors="replace"):
    if not l.startswith("log: ") and "=" in l:
        k, _, v = l.rstrip("\r\n").partition("="); kv.setdefault(k, v)
if any(re.search(r" FastEval50K v45, module ", l) for l in logs) and (
        not want or want != kv.get("hb2.run") or want != kv.get("hb1.run")):
    print("CONNECTING AT START: unknown (expected the full current v45 run id)")
    sys.exit(2)
started = [k for k in runs if not k.startswith("(") and (not want or k == want)]
print("log lines read: %d, runs: %d" % (len(logs), len([k for k in runs if not k.startswith("(")])))
# R139 note 4: only a successful complete read with the run's own startup line can say "no"
if not kv.get("nowUtc") or not kv.get("log.count", "").isdigit() or int(kv.get("log.count", "0")) != len(logs) or not logs or not started or any(starts[k] != 1 for k in started):
    print("CONNECTING AT START: unknown (no complete read with %s startup line)" % ("the run's" if want else "a"))
    sys.exit(2)
for k, r in runs.items():
    if want and k != want: continue
    n = sum(r["updates"].values())
    # Keep the occurrence report separate from qualification. Substring counts alone cannot prove a valid sequence.
    if (r["lost"] or r["unavailable"] or conn_problems(r["lines"], scheduled=True)
            or n != sum(bool(CU_RE.match(l)) for l in r["lines"])
            or r["cleared"] != sum(bool(CC_RE.match(l)) for l in r["lines"])
            or (k not in started and r["cleared"])):
        problem = True
    print("run %s: connection updates %d, deferred-update cleared %d, connection-lost lines %d, unavailable lines %d" % (k[:8] if k in started else k, n, r["cleared"], r["lost"], r["unavailable"]))
    for (s, p, ls, lp, d), c in sorted(r["updates"].items()):
        print("   %d x Status=%s PriceStatus=%s | live %s/%s | deferred=%s" % (c, s, p, ls, lp, d))
        if "Connecting" in (s, p): any_connecting = True
    for (s, p), c in sorted(r["lost_status"].items()):
        print("   %d x connection-lost HOLD: orders %s, prices %s" % (c, s, p))
        if "Connecting" in (s, p): any_connecting = True
print("CONNECTING AT START: %s" % ("yes" if any_connecting else "no"))
sys.exit(3 if problem else 0)
