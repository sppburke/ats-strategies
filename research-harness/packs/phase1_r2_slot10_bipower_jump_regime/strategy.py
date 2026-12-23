"""Pre-US bipower jump-share reversion on MNQ (Phase 1, Round 2, Slot 10).

One-minute log returns inside the European / pre-US Globex window are split, over a trailing hour, into realized
variance and realized bipower variation (Andersen, Bollerslev & Diebold 2007, eqs. 3, 5 and 8):

    RV = sum(r_i^2)      BV = (pi / 2) * sum(|r_i| * |r_{i-1}|)      RJ = max(RV - BV, 0) / max(RV, eps)

A high RJ whose largest return is only minutes old is read as a liquidity shock (Christensen, Oomen & Podolskij 2014;
Christensen, Oomen & Reno, "The Drift Burst Hypothesis"). The sleeve fades it, once per session, at the first close
that stops extending the shock, and aims part or all of the way back to the pre-jump price.

Columns of the grid are minutes after 17:00 CT of each bar's close: 540 = 02:00, 600 = 03:00, 840 = 07:00, 928 = 08:28.
Every number that decides an event at minute `m` comes from bars at or before `m` of the same session, plus the pinned
exchange close `session_end[d]`.
"""
from __future__ import annotations

import numpy as np

from harness.data import BarGrid
from harness.instruments import InstrumentSpec
from harness.lucid_bridge import build_policy_reservation_payload
from harness.optimizer import GENERIC_EVENT_COLUMNS

MECHANISM_KEY = "mnq_preus_bipower_jump_share_liquidity_reversion_v1"
STUDY_MODE = "composite"
SLEEVES = {1: "BIPOWER_JUMP_REVERT"}

# Structural constants. None of them is searched; HYPOTHESIS.md gives the source of each.
FIXED = {
    "measure_start_m": 540,         # 02:00 CT close: the base price of the first return used
    "window_returns": 60,           # trailing one-minute returns in RV, BV and the ATR
    "first_dec_m": 600,             # 03:00 CT: the first minute with 60 returns after the European open
    "last_dec_m": 840,              # 07:00 CT: 30 minutes before the 08:30 ET releases (Kurov et al. 2017)
    "exit_m": 928,                  # 08:28 CT flat, before the first VORB decision at m = 944
    "max_jump_age_min": 5,          # five-minute burst window (The Drift Burst Hypothesis, section 5.3)
    "atr_stop_mult": 3.0,           # stop = 3 x mean one-minute true range of the trailing hour
    "min_stop_ticks": 40,
    "min_displacement_ticks": 40,   # still at least 10 points away from the pre-jump price
    "rv_eps": 1e-18,
}

# Axis 1: 99% and 99.9% critical values of the ABD (2007) eq. (18) ratio statistic for n = 60 returns under constant
# volatility, z * sqrt((pi^2 / 4 + pi - 5) / 60) with z = 2.326 and 3.090.
# Axis 2: how far back towards the pre-jump price the target sits.
PARAM_GRID = {
    "rj234_ret050": {"rj_min": 0.234, "retrace": 0.5},
    "rj234_ret100": {"rj_min": 0.234, "retrace": 1.0},
    "rj311_ret050": {"rj_min": 0.311, "retrace": 0.5},
    "rj311_ret100": {"rj_min": 0.311, "retrace": 1.0},
}
GRID_LAYOUT = [
    ["rj234_ret050", "rj234_ret100"],
    ["rj311_ret050", "rj311_ret100"],
]

# The sleeve trades before VORB. A morning win must not trip the $300 daily cap and mute the incumbent before Payout 1.
ARM_POLICIES = {arm: {"f_day_cap_p1": 0.0} for arm in PARAM_GRID}

THRESHOLDS = {"delta_min": 1250.0, "max_ruin_prob": 0.08, "max_outlay": 4500.0}

RESERVATION_PARAMS = build_policy_reservation_payload(
    PARAM_GRID, GRID_LAYOUT, STUDY_MODE, arm_policies=ARM_POLICIES, fixed=FIXED,
)


def jump_share(returns: np.ndarray) -> tuple[float, float, float]:
    """(RV, BV, RJ) of one window of consecutive returns: the reference form of what `_window_features` vectorizes."""
    a = np.abs(np.asarray(returns, dtype=np.float64))
    rv = float(np.sum(a * a))
    bv = float((np.pi / 2.0) * np.sum(a[1:] * a[:-1]))
    return rv, bv, max(rv - bv, 0.0) / max(rv, FIXED["rv_eps"])


def _trailing_sum(x: np.ndarray, n: int) -> np.ndarray:
    """Sums over each full trailing window of n columns. A running sum, so column k never depends on a later one."""
    total = np.cumsum(x, axis=1)
    out = total[:, n - 1:].copy()
    out[:, 1:] -= total[:, :-n]
    return out


def _window_features(grid: BarGrid) -> dict[str, np.ndarray]:
    """RJ, ATR and jump age at every decision minute, one row per session and one column per minute 600..840.

    A window with any missing bar has RJ = -1 and can never trade.
    """
    start, n, last = FIXED["measure_start_m"], FIXED["window_returns"], FIXED["last_dec_m"]
    bars = slice(start, last + 1)
    C, H, L = grid.C[:, bars], grid.H[:, bars], grid.L[:, bars]
    with np.errstate(invalid="ignore", divide="ignore"):
        r = np.diff(np.log(C), axis=1)                                  # column i is the return of minute start + 1 + i
        tr = np.maximum(H[:, 1:], C[:, :-1]) - np.minimum(L[:, 1:], C[:, :-1])
    seen = np.isfinite(r) & np.isfinite(tr)
    a = np.where(seen, np.abs(r), 0.0)
    full = _trailing_sum(seen.astype(np.int64), n) == n

    rv = _trailing_sum(a * a, n)
    adjacent = a[:, 1:] * a[:, :-1]                                     # n returns hold n - 1 adjacent products
    bv = (np.pi / 2.0) * _trailing_sum(adjacent, n - 1)
    rj = np.where(full, np.maximum(rv - bv, 0.0) / np.maximum(rv, FIXED["rv_eps"]), -1.0)
    atr = _trailing_sum(np.where(seen, tr, 0.0), n) / n

    # Minutes since the largest |r| of the window, the most recent one on a tie.
    windows = np.lib.stride_tricks.sliding_window_view(a, n, axis=1)
    age = np.argmax(windows[:, :, ::-1], axis=2)
    return {"rj": rj, "atr": atr, "age": age}


def generate_events(grid: BarGrid, instrument: InstrumentSpec, params: dict) -> np.ndarray:
    """At most one fade per session, int64 rows in GENERIC_EVENT_COLUMNS order."""
    rj_min, retrace = float(params["rj_min"]), float(params["retrace"])
    if not 0.0 < rj_min < 1.0 or not 0.0 < retrace <= 1.0:
        raise ValueError("rj_min must be in (0, 1) and retrace in (0, 1]")
    tick = float(instrument.tick_size)
    first = FIXED["first_dec_m"]
    f = _window_features(grid)

    candidate = (f["rj"] >= rj_min) & (f["age"] >= 1) & (f["age"] <= FIXED["max_jump_age_min"])
    events: list[tuple[int, ...]] = []
    traded = -1
    for d, k in np.argwhere(candidate):                                 # sessions in order, then minutes in order
        d, m = int(d), first + int(k)
        exit_m = min(FIXED["exit_m"], int(grid.session_end[d]))         # the pinned calendar, never a later bar
        if d == traded or m >= exit_m:
            continue
        jump_m = m - int(f["age"][d, k])
        pre, now = float(grid.C[d, jump_m - 1]), float(grid.C[d, m])
        shock = 1 if grid.C[d, jump_m] > pre else -1
        if shock * (now - float(grid.C[d, m - 1])) > 0:                 # still extending: not absorbed yet
            continue
        displacement = round(shock * (now - pre) / tick)
        if displacement < FIXED["min_displacement_ticks"]:              # already back, or too small to pay costs
            continue
        stop = max(FIXED["min_stop_ticks"], int(np.ceil(FIXED["atr_stop_mult"] * f["atr"][d, k] / tick - 1e-9)))
        target = max(1, round(retrace * displacement))
        events.append((d, m, 1, -shock, stop, target, exit_m))
        traded = d
    return np.asarray(events, dtype=np.int64).reshape(-1, len(GENERIC_EVENT_COLUMNS))
