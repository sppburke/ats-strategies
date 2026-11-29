"""Disk cache for evaluations that take seconds each (finals.evaluate, capsum.summary).

A stored value is reused only while the run's trade list and every file the evaluation depends on (the cost model, its
parameters, the selection and bar helpers) are unchanged: their sizes and modification times are part of the key, so
editing any of them invalidates every stored value."""
import hashlib
import os
import pickle

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(os.path.dirname(HERE))
DIR = f"{S}/opt/cache/dc"
DEPS = [f"{HERE}/{n}" for n in ("capacity.py", "capsum.py", "finals.py", "sel.py", "bars.py", "parity.py")] + [f"{S}/opt/capacity/capacity_params.json"]
_STAMP = None


def _stamp():
    global _STAMP
    if _STAMP is None:
        _STAMP = tuple((os.path.basename(p), os.path.getsize(p), int(os.path.getmtime(p))) for p in DEPS)
    return _STAMP


def get(kind, run_id, extra, fn):
    """fn() for this run, from disk when nothing it depends on has changed."""
    st = os.stat(f"{S}/results/{run_id}/trades.csv")
    key = hashlib.sha1(repr((kind, run_id, extra, _stamp(), st.st_size, int(st.st_mtime))).encode()).hexdigest()[:20]
    path = f"{DIR}/{kind}__{run_id}__{key}.pkl"
    if os.path.exists(path):
        try:
            with open(path, "rb") as f:
                return pickle.load(f)
        except Exception:
            pass
    value = fn()
    os.makedirs(DIR, exist_ok=True)
    tmp = f"{path}.{os.getpid()}.tmp"
    with open(tmp, "wb") as f:
        pickle.dump(value, f, protocol=4)
    os.replace(tmp, path)
    return value
