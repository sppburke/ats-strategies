# stub of state_eval.py for the offline tests: the verdict comes from a test.verdict.<stage>= line of the state read
import sys
stage, path = sys.argv[1], sys.argv[2]
want = "PASS"
for l in open(path, encoding="utf-8"):
    if l.startswith("test.verdict.%s=" % stage): want = l.strip().split("=", 1)[1]
run = "R3abc"
for l in open(path, encoding="utf-8"):
    if l.startswith("hb2.run="): run = l.strip().split("=", 1)[1]
print("VERDICT %s: %s | run %s" % (stage, want, run))
sys.exit(0 if want == "PASS" else 1)
