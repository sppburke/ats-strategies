"""EU-COR: European cash-open confirmed repricing continuation on MNQ (Phase-1 slot 09, composite sleeve).

At 08:00 Europe/London (the LSE/Xetra/Euronext cash open) European institutions reprice US index exposure.
When their first half-hour both confirms the overnight Globex move and is large relative to its own recent
history, the sleeve follows it from the next minute until 07:25 CT, flat before the 07:30 CT US macro releases
and more than an hour before the 08:30 CT US cash open.

Every input is a price difference inside one session, so contract rolls and additive back-adjustment cancel.
All state is trailing: day `d` uses completed earlier sessions plus bars `0..decision_m` of day `d` only.
Grid column `m` is the bar closing `m` minutes after 17:00 CT, NinjaTrader's close-stamped OnBarClose clock.
"""
from __future__ import annotations

from datetime import datetime
from functools import lru_cache
from math import isfinite
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np
from numba import njit

from harness.data import BarGrid
from harness.instruments import InstrumentSpec
from harness.optimizer import GENERIC_EVENT_COLUMNS

# ---- Preregistered study card (mirrored in design.md and in the host --params-json) ----
MECHANISM_KEY = "mnq_european_cash_open_confirmed_repricing_continuation"
STUDY_MODE = "composite"
THRESHOLDS = {"delta_min": 1500.0, "max_ruin_prob": 0.10, "max_outlay": 4500.0}
PARAM_GRID: dict[str, dict[str, float]] = {
    "k050_s050": {"open_impulse_k": 0.5, "stop_range_mult": 0.5},
    "k050_s100": {"open_impulse_k": 0.5, "stop_range_mult": 1.0},
    "k100_s050": {"open_impulse_k": 1.0, "stop_range_mult": 0.5},
    "k100_s100": {"open_impulse_k": 1.0, "stop_range_mult": 1.0},
}
# Rows ascend in open_impulse_k, columns in stop_range_mult: one step along an axis changes one parameter.
GRID_LAYOUT = [["k050_s050", "k050_s100"], ["k100_s050", "k100_s100"]]

SLEEVES = {1: "EU_COR"}
SLEEVE_ID = 1

# ---- Fixed design constants: economic definitions, not searched ----
CHICAGO = ZoneInfo("America/Chicago")
LONDON = ZoneInfo("Europe/London")
REF_LAST_M = 5                  # overnight reference: first open printed 17:01-17:05 CT
OPEN_WINDOW_MIN = 30            # the European session's "first half-hour"
EXIT_M = 865                    # 07:25 CT close, before the 07:30 CT US releases (hard Phase-1 cap is 915)
LOOKBACK_SESSIONS = 60          # trailing sessions behind each median
MIN_HISTORY = 40                # sessions required before the first signal
MIN_WINDOW_BARS = 25            # of the 30 opening-window minutes; fewer means a halted or limit-locked tape
MIN_HOLD_BARS_FRAC = 0.80       # completeness a past session needs to enter the range history
MIN_STOP_TICKS = 2

_PARAM_KEYS = frozenset({"open_impulse_k", "stop_range_mult"})


@lru_cache(maxsize=None)
def london_open_minute(date: str) -> int:
    """Grid column of the bar closing at 08:00 London on trading date `date`.

    540 (02:00 CT) most of the year, 600 (03:00 CT) in the weeks when US and European clocks are out of step.
    Calendar arithmetic only, so it is known long before the session starts.
    """
    ct = datetime.fromisoformat(f"{date}T08:00:00").replace(tzinfo=LONDON).astimezone(CHICAGO)
    return ct.hour * 60 + ct.minute + 420


@njit(cache=True)
def _eu_cor_kernel(O, H, L, C, open_m, tradable, ref_last, window, exit_m, lookback,  # noqa: E741
                   min_history, min_window_bars, min_hold_frac, k, s, tick, sleeve):
    nd = C.shape[0]
    out = np.empty((nd, 7), dtype=np.int64)
    impulse = np.empty(nd)                              # |first European half-hour move| of past sessions
    hold_range = np.empty(nd)                           # high-low range of past holding windows
    n_out = n_imp = n_rng = 0
    for d in range(nd):
        if not tradable[d]:
            continue
        start = open_m[d]
        dec = start + window

        ref = np.nan
        for m in range(1, ref_last + 1):
            if np.isfinite(O[d, m]):
                ref = O[d, m]
                break
        bars = 0
        for m in range(start + 1, dec + 1):
            if np.isfinite(C[d, m]):
                bars += 1
        c_open, c_dec = C[d, start], C[d, dec]

        if np.isfinite(ref) and np.isfinite(c_open) and np.isfinite(c_dec) and bars >= min_window_bars:
            overnight = c_open - ref
            opening = c_dec - c_open
            if n_imp >= min_history and n_rng >= min_history and dec + 1 < exit_m:
                typical = np.median(impulse[max(0, n_imp - lookback):n_imp])
                span = np.median(hold_range[max(0, n_rng - lookback):n_rng])
                # Europe confirms the overnight move, and its first half-hour is at least k x typical.
                if (typical > 0 and span > 0 and overnight * opening > 0
                        and abs(opening) >= k * typical):
                    stop = max(MIN_STOP_TICKS, int(np.floor(s * span / tick + 0.5)))
                    out[n_out, 0], out[n_out, 1], out[n_out, 2] = d, dec, sleeve
                    out[n_out, 3] = 1 if opening > 0 else -1
                    out[n_out, 4], out[n_out, 5], out[n_out, 6] = stop, 0, exit_m
                    n_out += 1
            impulse[n_imp] = abs(opening)               # stored after the decision, so only later days read it
            n_imp += 1

        high, low, seen = -np.inf, np.inf, 0
        for m in range(dec + 1, exit_m + 1):
            if np.isfinite(H[d, m]) and np.isfinite(L[d, m]):
                high, low = max(high, H[d, m]), min(low, L[d, m])
                seen += 1
        # This day's future, visible to later days only. The bar count scales with the day's own window, which is an
        # hour shorter in clock-mismatch weeks.
        if seen >= min_hold_frac * (exit_m - dec) and high > low:
            hold_range[n_rng] = high - low
            n_rng += 1
    return out[:n_out].copy()


def generate_events(grid: BarGrid, instrument: InstrumentSpec, params: dict[str, Any]) -> np.ndarray:
    """At most one entry per full session, as int64 rows in GENERIC_EVENT_COLUMNS order."""
    unknown = set(params) - _PARAM_KEYS
    if unknown:
        raise ValueError(f"Unknown EU-COR parameters {sorted(unknown)}")
    k, s = float(params["open_impulse_k"]), float(params["stop_range_mult"])
    if not (isfinite(k) and isfinite(s) and k >= 0 and s > 0):
        raise ValueError(f"EU-COR needs open_impulse_k >= 0 and stop_range_mult > 0 (got {params})")
    if grid.C.shape[1] <= EXIT_M:
        raise ValueError("EU-COR needs an overnight grid reaching 07:25 CT")

    open_m = np.array([london_open_minute(date) for date in grid.dates], dtype=np.int64)
    tradable = ~np.asarray(grid.is_shortened, dtype=np.bool_) & (np.asarray(grid.session_end) > EXIT_M)
    events = _eu_cor_kernel(
        grid.O, grid.H, grid.L, grid.C, open_m, tradable, REF_LAST_M, OPEN_WINDOW_MIN, EXIT_M,
        LOOKBACK_SESSIONS, MIN_HISTORY, MIN_WINDOW_BARS, MIN_HOLD_BARS_FRAC,
        k, s, float(instrument.tick_size), SLEEVE_ID)
    return events.reshape(-1, len(GENERIC_EVENT_COLUMNS))
