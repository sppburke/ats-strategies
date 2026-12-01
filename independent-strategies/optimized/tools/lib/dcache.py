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


_OLD = None


def _old_stamps():
    """Stamps of the files before the change of 2026-11-30 21:50 (capacity.locate: times inside a minute), opt/cache/old_stamps.json."""
    global _OLD
    if _OLD is None:
        import json
        p = f"{S}/opt/cache/old_stamps.json"
        _OLD = [tuple(tuple(x) for x in s) for s in json.load(open(p))] if os.path.exists(p) else []
    return _OLD


_INSIDE = {}


def _inside_minutes(run_id):
    """Does the run's trade list have a time that is not on a full minute?"""
    if run_id not in _INSIDE:
        bad = False
        with open(f"{S}/results/{run_id}/trades.csv", encoding="utf-8-sig") as fh:
            for line in fh:
                f = line.split(",")
                if len(f) > 8 and not (f[6].endswith(":00.000") and f[7].endswith(":00.000")):
                    bad = True
                    break
        _INSIDE[run_id] = bad
    return _INSIDE[run_id]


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
    for old in _old_stamps():                       # a change of the code that concerns only some runs: the others' stored values are the same
        k2 = hashlib.sha1(repr((kind, run_id, extra, old, st.st_size, int(st.st_mtime))).encode()).hexdigest()[:20]
        p2 = f"{DIR}/{kind}__{run_id}__{k2}.pkl"
        if os.path.exists(p2) and not _inside_minutes(run_id):
            try:
                with open(p2, "rb") as f:
                    value = pickle.load(f)
                os.link(p2, path)
                return value
            except FileExistsError:
                return value
            except Exception:
                pass
    value = fn()
    os.makedirs(DIR, exist_ok=True)
    tmp = f"{path}.{os.getpid()}.tmp"
    with open(tmp, "wb") as f:
        pickle.dump(value, f, protocol=4)
    os.replace(tmp, path)
    return value
