"""One MNQ close-location sleeve, evaluated and funded on the same composite."""
from copy import deepcopy

import numpy as np
from harness.signals import compute_vorb_signals

SLEEVES = {1: "CLV"}
WINDOWS = ((1051, 1105), (1292, 1360))  # CT close minutes since 17:00
PARAM_GRID = {
    "clv_08": {"threshold": .08},
    "clv_16": {"threshold": .16},
    "policy_only": {"threshold": 1.01},  # above the upper bound on |CLV|
}
GRID_LAYOUT = list(PARAM_GRID)
_POLICY = dict(canary_gate=False, stagger=0, rebuy_cooldown=126, stop_after_fails=3,
               f_day_cap_p1=1500., f_day_cap_repeat=950., min_request=2000.,
               f_risk1=.075, f_risk2=.125, reserves_5=[2000., 2000., 2000., 2000., 0.])
ARM_POLICIES = {name: deepcopy(_POLICY) for name in PARAM_GRID}


def _valid(grid, last):
    window = slice(last - 29, last + 1)
    o, h, l, c, v = (x[:, window] for x in (grid.O, grid.H, grid.L, grid.C, grid.V))
    return (np.isfinite(o) & np.isfinite(h) & np.isfinite(l) & np.isfinite(c)
            & np.isfinite(v) & (v > 0) & (h > l) & (l <= np.minimum(o, c))
            & (np.maximum(o, c) <= h)).all(axis=1)


def generate_events(grid, instrument, params):
    """Use only completed bars and calendar metadata. The bridge owns fills."""
    threshold = params["threshold"]
    empty = np.empty((0, 7), dtype=np.int64)
    if threshold > 1 or grid.C.shape[1] < 1381:
        return empty
    valid = _valid(grid, 960) & ~grid.is_shortened
    opening = np.sign(grid.C[:, 960] - grid.O[:, 931])
    # VORB's last possible decision is 1048. Ignore all later observations,
    # even if an earlier VORB would in fact have already stopped out.
    vorb = compute_vorb_signals(grid)
    blocked = np.zeros(len(grid.days), dtype=bool)
    blocked[vorb[vorb[:, 1] < 1051, 0].astype(int)] = True
    chunks = []
    for m, exit_m in WINDOWS:
        if grid.C.shape[1] <= exit_m:
            continue
        eligible = valid & _valid(grid, m) & (grid.session_end >= exit_m)
        if m == 1051:
            eligible &= ~blocked
        # Afternoon's 30-bar validation includes the VBreak2 timed callback at 1291.
        days = np.flatnonzero(eligible)
        window = slice(m - 29, m + 1)
        h, l, c = (x[days, window] for x in (grid.H, grid.L, grid.C))
        width = h - l
        clv = ((2*c - h - l) / width).mean(axis=1)
        take = opening[days] * clv >= threshold
        stops = np.clip(np.ceil(4 * width[take].mean(axis=1) / instrument.tick_size), 2, 320)
        for d, stop in zip(days[take], stops):
            chunks.append((d, m, 1, opening[d], stop, 2*stop, exit_m))
    return np.asarray(sorted(chunks), dtype=np.int64).reshape(-1, 7)
