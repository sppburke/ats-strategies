"""Capacity candidates of the ATS strategies: the grid's sets that trade only in the liquid hours.

In the cost model, the size a version can carry is stopped by where its orders fall on the clock: an order in a thin
minute (the evening session, the last minute of the futures session) is above the model's participation limit at one
contract. So each grid is studied once more on its *cash-hours family*: the sets of which, on NQ and on ES, at least
95% of the entries and at least 95% of the market and stop exits of the whole optimizer run fall in the clock hours
08:00 to 15:59 Central (the optimizer log gives fills by clock hour only, so the family is defined by whole hours).
The selection rule's choice among those sets is candidate "s1c". It goes to the final comparison like every other
candidate. When it is the grid's choice anyway, it has no run of its own (final/ATS_<tag>_same.json names its twin).

History: written 2026-11-29 05:10 Central, after the final comparisons of 115 and 134 (which showed that the size of
both defaults in the cost model is stopped by the clock time of their orders) and before the study of any of the other
fifteen strategies existed. For 115 and 134 it is therefore a rule made after seeing their results."""
import json
import os
import pickle

import numpy as np

import atsfinal
import atsrun
import sel
import study

STAGE = "s1c"
FIRST_HOUR, LAST_HOUR = 8, 15       # clock hours 08:00-15:59 Central
SHARE = 0.95
MIN_SETS = 8                        # a family smaller than this is not studied
WHAT = ("the sets with at least 95% of their entries and of their market and stop exits in the clock hours 08:00 to 15:59 Central, "
        "on NQ and on ES")


def shares(g):
    """Per set of one instrument's grid: the smaller of the share of entries and the share of market/stop exits that
    fall in the cash hours (a set without such exits counts by its entries alone)."""
    h = g.hours.astype(np.float64)
    lo, hi = FIRST_HOUR, LAST_HOUR + 1
    e_tot, x_tot = h[:, 0, :].sum(1), h[:, 1, :].sum(1)
    e_in = np.where(e_tot > 0, h[:, 0, lo:hi].sum(1) / np.maximum(e_tot, 1.0), 0.0)
    x_in = np.where(x_tot > 0, h[:, 1, lo:hi].sum(1) / np.maximum(x_tot, 1.0), 1.0)
    return np.minimum(e_in, x_in)


def family(o):
    """Mask over the sets of a stage study's (aligned) grids: inside the cash-hours family on every instrument."""
    g = o["_grids"]
    return np.minimum.reduce([shares(g[r]) for r in g if r not in (o.get("left_out") or [])]) >= SHARE


def same_path(e):
    return f"{atsfinal.OUT}/ATS_{atsrun.tag(e)}_same.json"


def note_same(e, name, twin):
    """Record that candidate `name` is the set candidate `twin` already is (no run of its own)."""
    p = same_path(e)
    d = json.load(open(p)) if os.path.exists(p) else {}
    d[name] = twin
    json.dump(d, open(p, "w"), indent=1)
    return d


def restricted(ident, stage=STAGE):
    """The study of the grid's cash-hours family, saved like a stage study -> (study, index of its choice in the
    whole grid, number of sets in the family). Raises ValueError when the family is too small to study."""
    e = atsrun.entry(ident)
    t = atsrun.tag(e)
    o = atsfinal.stage_study(ident, "s1")
    g = o["_grids"]
    g0 = g["NQ"]
    mask = family(o)
    n = int(mask.sum())
    if n < MIN_SETS:
        raise ValueError(f"{n} of the grid's {g0.n} sets are inside the cash-hours family")
    disk = f"{atsfinal.OUT}/cache/ats_{t}_{stage}.pkl"
    src = f"{atsfinal.OUT}/cache/ats_{t}_s1.pkl"
    if os.path.exists(disk) and os.path.exists(src) and os.path.getmtime(disk) > os.path.getmtime(src):
        o2 = pickle.load(open(disk, "rb"))
    else:
        sub = {r: g[r].subset(mask) for r in g}
        ref = atsfinal.reference(e)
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
        o2["restricted_to"] = WHAT
        o2["parent_sets"] = int(g0.n)
        pickle.dump(o2, open(disk, "wb"))
        with open(f"{sel.S}/opt/reports/ATS_{t}_{stage}.txt", "w") as fh:
            fh.write(study.text(o2) + "\n")
        with open(f"{sel.S}/opt/reports/ATS_{t}_{stage}.json", "w") as fh:
            json.dump({k: v for k, v in o2.items() if not k.startswith("_")}, fh, indent=1, default=str)
    i = int(np.flatnonzero(mask)[int(o2["best"])])
    a, b = atsfinal.settings_of(o, i), atsfinal.settings_of(o2, int(o2["best"]))
    if a != b:
        raise ValueError(f"{ident}: the family's choice does not map back to the whole grid: {a} / {b}")
    return o2, i, n
