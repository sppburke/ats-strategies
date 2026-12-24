"""MES opening-range breakout with a volatility-scaled buffer and stop, held to the 15:00 CT cash close.

One decision per full session. Every level is a difference of whole-tick prices, so adding a constant to a
back-adjusted feed cannot change a decision.
"""
from dataclasses import replace

import numpy as np

from harness.optimizer import GENERIC_EVENT_COLUMNS
from harness.signals import CASH_FIRST_M, compute_yardstick

SLEEVES = {1: "MES_OPEN_TREND"}
FIRM_FLAT_M = 1325                                      # MyFundedFutures safety flat, 15:05 CT


def whole_ticks(prices: np.ndarray, tick_size: float) -> np.ndarray:
    """Whole ticks, NaN where a bar is missing. Halves always round up, so a whole-tick shift moves every price alike."""
    return np.floor(prices / tick_size + 0.5)


def generate_events(grid, instrument, params: dict) -> np.ndarray:
    """First close beyond the opening range by buffer_frac of the volatility scale, at most one per session.

    The scale is the harness yardstick: the median 08:31-15:00 CT range of the 20 cash sessions before this one.
    The decision is made on a bar's close, and the engine fills at the next bar's open.
    """
    or_last_m = CASH_FIRST_M + int(params["or_minutes"]) - 1
    last_entry_m, exit_m = int(params["last_entry_m"]), int(params["exit_m"])
    buffer_frac, stop_frac = float(params["buffer_frac"]), float(params["stop_frac"])
    min_stop, target = int(params["min_stop_ticks"]), int(params["target_ticks"])
    if not (CASH_FIRST_M <= or_last_m < last_entry_m < exit_m <= FIRM_FLAT_M):
        raise ValueError("Expected opening range < last entry < exit <= 15:05 CT")
    if buffer_frac < 0 or stop_frac <= 0 or min_stop < 16 or target != 0:
        raise ValueError("Expected a nonnegative buffer, a positive stop of at least 16 ticks and no profit target")

    high, low, close = (whole_ticks(a, instrument.tick_size) for a in (grid.H, grid.L, grid.C))
    scale = compute_yardstick(replace(grid, H=high, L=low))             # ticks, from earlier sessions only
    opening = slice(CASH_FIRST_M, or_last_m + 1)
    top, bottom = high[:, opening].max(axis=1), low[:, opening].min(axis=1)    # NaN if an opening bar is missing
    buffer = buffer_frac * scale

    closes = close[:, or_last_m + 1:last_entry_m + 1]
    above = closes > (top + buffer)[:, None]            # NaN compares False, so a missing level never signals
    below = closes < (bottom - buffer)[:, None]
    signal = above | below
    tradable = signal.any(axis=1) & (np.asarray(grid.session_end) >= exit_m)    # early closes have no 15:00 CT close
    day = np.flatnonzero(tradable)
    first = signal[day].argmax(axis=1)
    side = np.where(above[day, first], 1, -1)
    stop = np.maximum(min_stop, np.floor(stop_frac * scale[day] + 0.5))

    events = np.zeros((len(day), len(GENERIC_EVENT_COLUMNS)), dtype=np.int64)
    for column, values in enumerate((day, or_last_m + 1 + first, 1, side, stop, target, exit_m)):
        events[:, column] = values
    return events
