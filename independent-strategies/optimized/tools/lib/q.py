"""The box's queue, kept here as opt/queue_master.json: append specs (ids already present are skipped), optionally at
the front of what has not run yet, and upload. The runner re-reads C:\\ats\\queue.json after every run and skips ids
that already have a result folder."""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
import sel  # noqa: E402

MASTER = sel.S + "/opt/queue_master.json"


def read():
    return json.load(open(MASTER)) if os.path.exists(MASTER) else []


def add(specs, after=None, front=False, upload=True):
    q = read()
    have = {s["run_id"] for s in q}
    new = [s for s in specs if s["run_id"] not in have]
    if front:
        q = new + q
    elif after:
        i = max(k for k, s in enumerate(q) if s["run_id"] == after)
        q = q[:i + 1] + new + q[i + 1:]
    else:
        q = q + new
    json.dump(q, open(MASTER, "w"))
    if upload:
        push()
    return len(new), len(q)


def push():
    r = subprocess.run(["bash", sel.S + "/a7/put.sh", MASTER, "C:/ats/queue.json"], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("queue upload failed: " + r.stderr[-300:])
