"""The box's queue, kept here as opt/queue_master.json: append specs (ids already present are skipped), optionally at
the front of what has not run yet, and upload. The runner re-reads C:\\ats\\queue.json after every run and skips ids
that already have a result folder."""
import gzip
import json
import os
import subprocess
import sys
import time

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
    """Upload what has not run yet (no result folder here), packed, and put it in place in one step: the runner could not read the queue
    while a plain upload of the whole list was under way on a slow link (2026-11-30)."""
    waiting = [s for s in read() if not os.path.exists(f"{sel.S}/results/{s['run_id']}/meta.json")]
    tmp = f"{sel.S}/opt/tmp/queue_upload.json.gz"
    os.makedirs(os.path.dirname(tmp), exist_ok=True)
    with gzip.open(tmp, "wt", encoding="utf-8", compresslevel=9) as fh:
        json.dump(waiting, fh, separators=(",", ":"))
    for attempt in range(3):
        r = subprocess.run(["bash", sel.S + "/a7/put.sh", tmp, "C:/ats/queue_new.json.gz"], capture_output=True, text=True)
        if r.returncode == 0:
            e = dict(os.environ, A7_TIMEOUT="90")
            o = subprocess.run(["bash", sel.S + "/a7/run.sh", sel.S + "/opt/lib/queue_place.ps1"], capture_output=True, text=True, env=e)
            if f"queue placed {len(waiting)}" in o.stdout.replace("\r", ""):
                return
            r = o
        time.sleep(5)
    raise RuntimeError("queue upload failed: " + (r.stderr or r.stdout)[-300:])
