"""Slot 08: fade rejected VWAP overshoots on MNQ sessions that opened in balance.

Every decision uses closed one-minute bars, as `Calculate.OnBarClose` does. Minute `m` closes `m` minutes after 17:00 CT.

1. Balance, known at the 09:30 CT close. The opening hour's Kaufman efficiency ratio is at most `er_max`, and its range
   is 0.60 to 1.50 times the median opening-hour range of the last 20 full sessions.
2. Overshoot. A close lands at least `z_entry` volume-weighted standard deviations from the cash-session VWAP.
3. Rejection, 10:30-13:30 CT. The next close is back inside that band, VWAP traded in the last 90 minutes, and this
   excursion has not been faded yet.
4. Bracket. The stop is one standard deviation, the target is the distance to VWAP, and the trade ends after 60 minutes.

Only bars 08:31-13:30 CT are read, so overnight levels, gaps and the closing half hour cannot influence a decision.
"""
from __future__ import annotations

from math import isfinite, sqrt

import numpy as np
from numba import njit

from harness.data import BarGrid
from harness.instruments import InstrumentSpec
from harness.optimizer import GENERIC_EVENT_COLUMNS

MECHANISM_KEY = "balanced_open_vwap_overshoot_fade_v1"
STUDY_MODE = "composite"
SLEEVES = {1: "VWAP_FADE"}
THRESHOLDS = {"delta_min": 1500.0, "max_ruin_prob": 0.10, "max_outlay": 4500.0}

# Two monotonic parameters. Down the layout the overshoot gets rarer and larger, across it the balance test gets stricter.
PARAM_GRID = {
    "z200_er16": {"z_entry": 2.0, "er_max": 0.16},
    "z200_er10": {"z_entry": 2.0, "er_max": 0.10},
    "z250_er16": {"z_entry": 2.5, "er_max": 0.16},
    "z250_er10": {"z_entry": 2.5, "er_max": 0.10},
}
GRID_LAYOUT = [["z200_er16", "z200_er10"], ["z250_er16", "z250_er10"]]

# Fixed before any real bar was seen. design.md gives the reason for each.
OPEN_FIRST_M, OPEN_LAST_M = 931, 990                    # opening hour: bars closing 08:31-09:30 CT
MIN_OPEN_BARS = 55                                      # of 60
RANGE_LOOKBACK, MIN_RANGE_HISTORY = 20, 10              # full sessions before today
RANGE_RATIO_MIN, RANGE_RATIO_MAX = 0.60, 1.50
ENTRY_FIRST_M, ENTRY_LAST_M = 1050, 1230                # decisions at 10:30-13:30 CT
MAX_EXCURSION_M = 90                                    # since VWAP last traded
HOLD_M = 60                                             # so the latest exit is m = 1290, 14:30 CT
STOP_SIGMA = 1.0
MIN_STOP_TICKS = 40                                     # 10 points, about four times the harshest round-trip cost
MAX_EXIT_M = 1365
MAX_PER_DAY = 1 + (ENTRY_LAST_M - ENTRY_FIRST_M) // HOLD_M


@njit(cache=True)
def _opening_hour(O, H, L, C, d):
    """Efficiency ratio and range of the opening hour. A range of 0 marks a session without a usable one."""
    first = O[d, OPEN_FIRST_M]
    if not isfinite(first):
        return 1.0, 0.0
    high, low, last, path, bars = first, first, first, 0.0, 0
    for m in range(OPEN_FIRST_M, OPEN_LAST_M + 1):
        h, l, c = H[d, m], L[d, m], C[d, m]
        if not (isfinite(h) and isfinite(l) and isfinite(c)):
            continue
        path += abs(c - last)
        high, low, last = max(high, h), min(low, l), c
        bars += 1
    if bars < MIN_OPEN_BARS or path <= 0:
        return 1.0, 0.0
    return abs(last - first) / path, high - low


@njit(cache=True)
def _fade(O, H, L, C, V, session_end, shortened, tick, z_entry, er_max):
    out = np.empty((C.shape[0] * MAX_PER_DAY, 7), dtype=np.int64)
    widths = np.empty(RANGE_LOOKBACK)                   # ring of earlier opening-hour ranges
    seen = k = 0
    for d in range(C.shape[0]):
        limit = min(MAX_EXIT_M, session_end[d])
        if shortened[d] or limit <= ENTRY_LAST_M:
            continue
        efficiency, width = _opening_hour(O, H, L, C, d)
        if width <= 0:
            continue
        balanced = False
        if seen >= MIN_RANGE_HISTORY:
            usual = np.median(widths[:min(seen, RANGE_LOOKBACK)])
            balanced = efficiency <= er_max and RANGE_RATIO_MIN * usual <= width <= RANGE_RATIO_MAX * usual
        widths[seen % RANGE_LOOKBACK] = width
        seen += 1
        if not balanced:
            continue

        base = O[d, OPEN_FIRST_M]                       # prices relative to the cash open keep the squares small
        volume = price_volume = square_volume = 0.0
        touched, fresh, outside, free = -1, False, 0, 0
        for m in range(OPEN_FIRST_M, ENTRY_LAST_M + 1):
            h, l, c = H[d, m] - base, L[d, m] - base, C[d, m] - base
            if not (isfinite(O[d, m]) and isfinite(h) and isfinite(l) and isfinite(c)):
                continue
            v = V[d, m]
            if v > 0:                                   # false for NaN too
                typical = (h + l + c) / 3.0
                volume += v
                price_volume += typical * v
                square_volume += typical * typical * v
            if volume <= 0:
                continue
            vwap = price_volume / volume
            sigma = sqrt(max(square_volume / volume - vwap * vwap, 0.0))
            gap = c - vwap
            if l <= vwap <= h:                          # VWAP traded: any later excursion is a new one
                touched, fresh = m, True

            side_out = 0
            if sigma > 0 and abs(gap) >= z_entry * sigma:
                side_out = 1 if gap > 0 else -1
            rejected = side_out == 0 and outside * gap > 0
            if (rejected and fresh and m >= ENTRY_FIRST_M and m >= free
                    and m - touched <= MAX_EXCURSION_M):
                stop = int(np.floor(STOP_SIGMA * sigma / tick + 0.5))
                target = int(np.floor(abs(gap) / tick + 0.5))
                if stop >= MIN_STOP_TICKS and target >= stop:
                    free = min(m + HOLD_M, limit)
                    out[k, 0], out[k, 1], out[k, 2], out[k, 3] = d, m, 1, -outside
                    out[k, 4], out[k, 5], out[k, 6] = stop, target, free
                    k += 1
                    fresh = False
            outside = side_out
    return out[:k].copy()


def generate_events(grid: BarGrid, instrument: InstrumentSpec, params: dict) -> np.ndarray:
    """Rows of (day, dec_m, sleeve, side, stop_ticks, target_ticks, exit_m), int64, sorted and never overlapping."""
    if instrument.symbol != "MNQ":
        raise ValueError(f"Phase 1 trades MNQ only, not {instrument.symbol}")
    if set(params) != {"z_entry", "er_max"}:
        raise ValueError(f"expected z_entry and er_max, got {sorted(params)}")
    z_entry, er_max = float(params["z_entry"]), float(params["er_max"])
    if not (1.0 < z_entry < 10.0 and 0.0 < er_max <= 1.0):
        raise ValueError(f"z_entry={z_entry} or er_max={er_max} is out of range")
    events = _fade(grid.O, grid.H, grid.L, grid.C, grid.V, np.asarray(grid.session_end, dtype=np.int64),
                   np.asarray(grid.is_shortened, dtype=np.bool_), float(instrument.tick_size), z_entry, er_max)
    return events.reshape(-1, len(GENERIC_EVENT_COLUMNS))
