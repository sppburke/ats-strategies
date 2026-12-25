"""Two causal pre-cash MNQ windows. All times are minute closes after 17:00 CT."""
from copy import deepcopy

import numpy as np

FRICTION_VERSION = 4
SLEEVES = {1: "Tokyo_ORB", 2: "Macro_0730"}
PARAM_GRID = {
    "policy_only": {"tokyo": False, "macro": False},
    "tokyo":       {"tokyo": True,  "macro": False},
    "macro":       {"tokyo": False, "macro": True},
    "combo":       {"tokyo": True,  "macro": True},
}
GRID_LAYOUT = [["policy_only", "tokyo"], ["macro", "combo"]]
ANCHOR = dict(canary_gate=False, stagger=0, rebuy_cooldown=126, stop_after_fails=3,
              f_day_cap_p1=1500.0, f_day_cap_repeat=950.0, min_request=2000.0,
              f_risk1=.075, f_risk2=.125, reserves_5=[2000., 2000., 2000., 2000., 0.])
ARM_POLICIES = {arm: deepcopy(ANCHOR) for arm in PARAM_GRID}


def _valid(grid, first, last):
    """Per-bar validity. A bad bar invalidates only decisions using that prefix."""
    sl = np.s_[:, first:last+1]
    o, h, l, c, v = [arr[sl] for arr in (grid.O, grid.H, grid.L, grid.C, grid.V)]
    return (np.isfinite(o) & np.isfinite(h) & np.isfinite(l) & np.isfinite(c)
            & np.isfinite(v) & (v > 0) & (l <= np.minimum(o, c)) & (h >= np.maximum(o, c)))


def generate_events(grid, instrument, params):
    """At most one decision per enabled window. Execution belongs to the bridge."""
    tick = instrument.tick_size
    if tick != .25 or instrument.symbol != "MNQ":
        raise ValueError("Only MNQ is supported")
    rows = []
    eligible = ~np.asarray(grid.is_shortened, dtype=bool)
    if params["tokyo"] and grid.C.shape[1] > 390:
        valid = np.logical_and.accumulate(_valid(grid, 121, 180), axis=1)[:, 15:]
        hi = grid.H[:, 121:136].max(axis=1)
        lo = grid.L[:, 121:136].min(axis=1)
        volume = grid.V[:, 121:136].mean(axis=1)
        closes = grid.C[:, 136:181]
        above = closes >= hi[:, None] + tick
        below = closes <= lo[:, None] - tick
        hit = valid & (above | below) & (grid.V[:, 136:181] >= volume[:, None])
        for d in np.flatnonzero(eligible & (grid.session_end >= 390) & (hi > lo) & hit.any(axis=1)):
            i = hit[d].argmax()
            stop = max(48, min(200, round((hi[d] - lo[d]) / tick)))
            rows.append((d, 136+i, 1, 1 if above[d, i] else -1, stop, 2*stop, 390))

    if params["macro"] and grid.C.shape[1] > 925:
        valid = _valid(grid, 865, 876).all(axis=1)
        width = grid.H[:, 871:877].max(axis=1) - grid.L[:, 871:877].min(axis=1)
        move = grid.C[:, 876] - grid.O[:, 871]
        impulse = (abs(move) >= 40*tick) & (5*abs(move) >= 3*width)
        active = grid.V[:, 871:877].sum(axis=1) >= 1.5*grid.V[:, 865:871].sum(axis=1)
        for d in np.flatnonzero(eligible & (grid.session_end >= 925) & valid & impulse & active):
            stop = max(48, min(200, round(width[d] / tick)))
            rows.append((d, 876, 2, 1 if move[d] > 0 else -1, stop, 2*stop, 925))

    return np.asarray(sorted(rows), dtype=np.int64).reshape(-1, 7)
