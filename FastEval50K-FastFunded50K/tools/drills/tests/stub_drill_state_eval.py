#!/usr/bin/env python3
"""Stub drill_state_eval.py for offline drill_eval.py and drill_watch.sh tests."""
import sys

stage, path = sys.argv[1], sys.argv[2]
kv = {}
for l in open(path, encoding="utf-8", errors="replace"):
    if "=" in l and not l.startswith("log: "):
        k, _, v = l.strip().partition("=")
        kv.setdefault(k, v)
run = kv.get("hb2.run", "R3abc")
v = kv.get("test.verdict." + stage, "PASS")
if stage in ("stopped", "d2_check"):
    print("A10 release argument (log lines:digest): 20:" + "a" * 64)
if v == "PASS":
    print("VERDICT %s: PASS | run %s" % (stage, run))
    sys.exit(0)
if v == "UNRESOLVED":
    print("VERDICT %s: STOPPED, RECOVERY UNRESOLVED (1) | run %s" % (stage, run))
    sys.exit(3)
print("VERDICT %s: FAIL (1) | run %s" % (stage, run))
sys.exit(1)
