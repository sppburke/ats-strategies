#!/usr/bin/env python3
"""diag_conn.py <state read file> [run id prefix]: the startup connection diagnostics of the strategy (v33 and later: FastPass50K /
FastEval50K), read OFFLINE from a state read already saved by state_read.ps1 (no box access). Prints counts and connection-status
names only, never a log line. Used for the calibration's precondition P3 (RUNBOOK_cal_fe.md): a scheduled start is not eligible
for the deferral of a Connecting / Connecting update (R122-R135: "no scheduled-start exemption"), so any such update at a start
means the scheduled calibration start would be held at once.

Counted per run (runs are delimited by the strategy's startup lines; the run id is printed by prefix only):
  connection updates, by (Status, PriceStatus, live Status, live PriceStatus, deferred)
  "connection confirmed, deferred update cleared" lines
  "connection lost" HOLD lines and "order or price connection unavailable" lines
Verdict line: CONNECTING AT START: yes|no|unknown (yes when any update or connection-lost HOLD shows Connecting; unknown without a
complete read holding the run's startup line, R139 note 4). Exit 0 = no, 3 = yes, 2 = unknown."""
import re, sys
from collections import Counter, OrderedDict

path = sys.argv[1]; want = sys.argv[2] if len(sys.argv) > 2 else ""
logs = [l[5:].rstrip("\r\n") for l in open(path, encoding="utf-8", errors="replace") if l.startswith("log: ")]
UPD = re.compile(r"connection update Status=(\w+), PriceStatus=(\w+), PreviousStatus=(\w+), PreviousPriceStatus=(\w+), "
                 r"live Status=([\w?]+), live PriceStatus=([\w?]+), deferred=(True|False)")
SU = re.compile(r"^\S+ \S+ startup \S+ .*run=([0-9a-f]+)")
runs = OrderedDict(); cur = "(before any startup)"
for l in logs:
    m = SU.search(l)
    if m: cur = m.group(1)[:8]
    r = runs.setdefault(cur, {"updates": Counter(), "cleared": 0, "lost": 0, "lost_status": Counter(), "unavailable": 0})
    u = UPD.search(l)
    if u: r["updates"][(u.group(1), u.group(2), u.group(5), u.group(6), u.group(7))] += 1
    if "connection confirmed, deferred update cleared" in l: r["cleared"] += 1
    lm = re.search(r"\bconnection lost, orders (\w+), prices (\w+)", l)
    if lm and "connection update" not in l: r["lost"] += 1; r["lost_status"][(lm.group(1), lm.group(2))] += 1
    if "order or price connection unavailable" in l: r["unavailable"] += 1
any_connecting = False
kv = {}
for l in open(path, encoding="utf-8", errors="replace"):
    if not l.startswith("log: ") and "=" in l:
        k, _, v = l.rstrip("\r\n").partition("="); kv.setdefault(k, v)
started = [k for k in runs if not k.startswith("(") and (not want or k.startswith(want[:8]))]
print("log lines read: %d, runs: %d" % (len(logs), len([k for k in runs if not k.startswith("(")])))
# R139 note 4: only a successful complete read with the run's own startup line can say "no"
if not kv.get("nowUtc") or not kv.get("log.count", "").isdigit() or int(kv.get("log.count", "0")) != len(logs) or not logs or not started:
    print("CONNECTING AT START: unknown (no complete read with %s startup line)" % ("the run's" if want else "a"))
    sys.exit(2)
for k, r in runs.items():
    if want and not k.startswith(want[:8]): continue
    n = sum(r["updates"].values())
    print("run %s: connection updates %d, deferred-update cleared %d, connection-lost lines %d, unavailable lines %d" % (k, n, r["cleared"], r["lost"], r["unavailable"]))
    for (s, p, ls, lp, d), c in sorted(r["updates"].items()):
        print("   %d x Status=%s PriceStatus=%s | live %s/%s | deferred=%s" % (c, s, p, ls, lp, d))
        if "Connecting" in (s, p): any_connecting = True
    for (s, p), c in sorted(r["lost_status"].items()):
        print("   %d x connection-lost HOLD: orders %s, prices %s" % (c, s, p))
        if "Connecting" in (s, p): any_connecting = True
print("CONNECTING AT START: %s" % ("yes" if any_connecting else "no"))
sys.exit(3 if any_connecting else 0)
