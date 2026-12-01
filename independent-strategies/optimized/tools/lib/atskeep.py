"""The holding rule of the ATS strategies: a class default does not carry trades overnight where the reference set-up
never does.

The test is on the one-minute-fill runs (NQ and ES): a candidate *carries trades overnight* when more than 5% of its
trades on NQ or on ES are held longer than ten hours while fewer than 1% of the reference set-up's are. Such a
candidate cannot be the default; it is shown as a labeled alternative when it scores above the default.

So that the default has a candidate of its own where the grid's choice fails the test, the grids that vary
`FlattenAtWindowEnd` (the switch that closes a position at the end of the strategy's own trading window) are studied
a second time on the sets that keep the switch at the reference set-up's value and have a trading window of at most
ten hours (stage "s1h"). With the switch on, a trade cannot outlast the window.

History: first written 2026-11-29 03:52 Central (after the final comparison of 115 and 134, before any study of 159
and 131) as "keep the switch" only (atskeep.py.v1, stage "s1k"). 134's candidate from that family still held 277 of
1,631 NQ trades over ten hours, because its window ran from 17:30 to 12:45 the next day. This version (04:04 Central
the same night, still before any study of 159 and 131) adds the limit on the window and the test on the runs."""
import json
import os
import pickle

import atsfinal
import atsrun
import sel
import study

HOLD = ("FlattenAtWindowEnd",)
STAGE = "s1h"
LONG_MINUTES = 600      # a trade held longer than this spans more than one cash session
MAX_WINDOW_HOURS = 10.0
CARRIES, NEVER = 0.05, 0.01
MIN_REFERENCE = 30      # trades of the reference set-up on the market below which the comparison is not made (added 2026-12-01 00:10)


def switches(e):
    """The holding switches the strategy's grid varies."""
    g = e["stage1"]["NQ"]
    return [s for s in HOLD if isinstance(g.get(s), (list, tuple)) and len(g[s]) > 1]


def moved(e, cand):
    """[(switch, reference value, candidate's value)] of the holding switches the candidate moves (NQ settings)."""
    ref = atsfinal.reference(e)
    return [(s, ref[s], cand["NQ"].get(s, ref[s])) for s in switches(e) if str(cand["NQ"].get(s, ref[s])) != str(ref[s])]


def _clock(v):
    v = int(float(v))
    return v // 10000 + (v // 100 % 100) / 60.0 + (v % 100) / 3600.0


def window_hours(start, end):
    """Length of the trading window from two HHMMSS clock settings (a window may run through midnight; an empty
    difference is a whole day)."""
    d = (_clock(end) - _clock(start)) % 24.0
    return d if d > 0 else 24.0


def in_family(e, settings):
    """A settings dict keeps the holding switches at the reference set-up's values and has a window of at most ten hours."""
    ref = atsfinal.reference(e)
    if any(str(settings.get(s, ref[s])) != str(ref[s]) for s in switches(e)):
        return False
    return window_hours(settings.get("StartTime", ref["StartTime"]), settings.get("EndTime", ref["EndTime"])) <= MAX_WINDOW_HOURS + 1e-9


def long_share(rid):
    """(trades held longer than ten hours, trades) of a run, or None when the run is not here."""
    try:
        d = sel.read_trades(rid)
    except Exception:
        return None
    if not len(d):
        return 0, 0
    mins = (d["t_out"] - d["t_in"]).dt.total_seconds() / 60.0
    return int((mins > LONG_MINUTES).sum()), int(len(d))


def long_facts(e, name):
    """{instrument: (trades held longer than ten hours, those of them that end on a later calendar day than they begin,
    the longest hold in hours)} of a candidate's runs on NQ and ES; an instrument without a run is left out."""
    out = {}
    for r in ("NQ", "ES"):
        try:
            d = sel.read_trades(atsfinal.run_id(e, name, r))
        except Exception:
            continue
        if not len(d):
            out[r] = (0, 0, 0.0)
            continue
        mins = (d["t_out"] - d["t_in"]).dt.total_seconds() / 60.0
        lg = mins > LONG_MINUTES
        later = d["t_out"].dt.normalize() > d["t_in"].dt.normalize()
        out[r] = (int(lg.sum()), int((lg & later).sum()), float(mins.max()) / 60.0)
    return out


def carries(e, name):
    """[(instrument, candidate's share, reference set-up's share)] where the candidate carries trades overnight and the
    reference set-up does not; [] when it keeps the holding profile. None when a run is missing."""
    out = []
    for r in ("NQ", "ES"):
        a, b = long_share(atsfinal.run_id(e, name, r)), long_share(atsfinal.run_id(e, "reference", r))
        if a is None or b is None:
            return None
        sa, sb = (a[0] / a[1] if a[1] else 0.0), (b[0] / b[1] if b[1] else 0.0)
        if sa > CARRIES and sb < NEVER and b[1] >= MIN_REFERENCE:      # a reference set-up with a handful of trades says nothing about what it "never" does (2026-12-01: 66b, 95)
            out.append((r, sa, sb))
    return out


def restricted(ident, stage=STAGE):
    """The study of the grid's sets inside the family (in_family), saved like a stage study -> (study, index of its
    choice in the full grid). None when the grid has no holding switch."""
    e = atsrun.entry(ident)
    sw = switches(e)
    if not sw:
        return None
    t = atsrun.tag(e)
    o = atsfinal.stage_study(ident, "s1")
    ref = atsfinal.reference(e)
    g = o["_grids"]
    g0 = g["NQ"]
    import numpy as np
    rows = [dict(g0.fixed, **sel.describe(g0, i)) for i in range(g0.n)]
    mask = np.array([in_family(e, r) for r in rows])
    if not mask.any():
        raise ValueError(f"{ident}: no set of the grid is inside the family")
    disk = f"{atsfinal.OUT}/cache/ats_{t}_{stage}.pkl"
    src = f"{atsfinal.OUT}/cache/ats_{t}_s1.pkl"
    if os.path.exists(disk) and os.path.exists(src) and os.path.getmtime(disk) > os.path.getmtime(src):
        o2 = pickle.load(open(disk, "rb"))
    else:
        sub = {r: g[r].subset(mask) for r in g}
        base = {c: ref[c] for c in sub["NQ"].params.columns if c in ref}
        try:
            if sub["NQ"].find(**base) is None:
                base = None
        except Exception:
            base = None
        left = o.get("left_out") or []
        o2 = study.study({r: x for r, x in sub.items() if r not in left}, slip="sel", baseline=base, label=f"ATS_{t}_{stage}", verbose=False, min_trades_per_year=o.get("min_trades_per_year") or 20, **atsfinal.joint_of(t))
        if left:
            o2["left_out"], o2["_grids"] = left, sub
        o2["restricted_to"] = {s: ref[s] for s in sw}
        o2["restricted_window_hours"] = MAX_WINDOW_HOURS
        o2["parent_sets"] = int(g0.n)
        pickle.dump(o2, open(disk, "wb"))
        with open(f"{sel.S}/opt/reports/ATS_{t}_{stage}.txt", "w") as fh:
            fh.write(study.text(o2) + "\n")
        with open(f"{sel.S}/opt/reports/ATS_{t}_{stage}.json", "w") as fh:
            json.dump({k: v for k, v in o2.items() if not k.startswith("_")}, fh, indent=1, default=str)
    want = dict(o2["best_settings"])
    want.update({s: ref[s] for s in sw})
    i = g0.find(**{k: v for k, v in want.items() if k in g0.params.columns})
    if i is None:
        raise ValueError(f"{ident}: the restricted choice is not in the full grid: {want}")
    if abs(float(o["_score"][i]) - float(o2["score"])) > 1e-6:
        # the neighbourhood of a set at the edge of the family loses the neighbours outside it
        o2["score_in_full_grid"] = float(o["_score"][i])
    return o2, int(i)
