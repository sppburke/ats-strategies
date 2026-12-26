"""Pass 1 building blocks for close-stamped MNQ and earlier NQ sessions.

The caller supplies a causal yardstick in points. Decisions are seven-column
generic events. Reference occupancy never replaces executed-fill limits.
"""
from __future__ import annotations

from datetime import date, timedelta

import numpy as np
from numba import njit

from . import signals
from .data import CASH_LAST_M, BarGrid
from .optimizer import normalize_generic_events

__all__ = ("cap_reference_events", "noise_band_events", "crabel_stretch_events", "rth_vwap_chop_masks")

_CASH = slice(signals.CASH_FIRST_M, CASH_LAST_M + 1)


@njit(cache=True)
def _reference(raw, O, H, L, max_fills, limit_m, delay):
    out = np.empty_like(raw)
    n = taken = cursor = 0
    day = -1
    live = False
    entry = np.nan
    for row in raw:
        d, m = row[0], row[1]
        if d != day:
            day, taken, live = d, 0, False
        if taken >= max_fills or m > limit_m:
            continue
        if live:
            previous = out[n - 1]
            for t in range(cursor, m + 1):
                if not np.isfinite(O[d, t]):
                    continue
                if not np.isfinite(entry):
                    entry = O[d, t]
                adverse, favorable = entry - L[d, t], H[d, t] - entry
                if previous[3] < 0:
                    adverse, favorable = favorable, adverse
                if (adverse >= previous[4] * signals.TICK
                        or (previous[5] > 0 and favorable > previous[5] * signals.TICK)
                        or t >= previous[6]):
                    live = False
                    break
            cursor = max(cursor, m + 1)
        if not live:
            out[n] = row
            out[n, 1] = m + delay
            cursor, entry, live = m + delay + 1, np.nan, True
            taken += 1
            n += 1
    return out[:n].copy()


def cap_reference_events(raw_events, O, H, L, *, max_fills: int = 2, limit_m: int = 1290) -> np.ndarray:
    """Select up to max_fills decisions per session in stable chronological order.

    A decision reserves the book immediately. Its fixed bracket anchors at the
    next finite open. Only closed bars through the next decision can release it,
    including a stop touch, a strict target penetration or a timed exit.
    Both wins and losses allow retries. Extra execution fields pass through.
    """
    raw = normalize_generic_events(raw_events)
    if O.shape != H.shape or O.shape != L.shape or max_fills < 1:
        raise ValueError("Expected matching bar grids and a positive reference cap")
    d, m = raw[:, 0], raw[:, 1]
    if np.any((d < 0) | (d >= len(O)) | (m < 1) | (m >= O.shape[1]) | (m >= raw[:, 6])):
        raise ValueError("Invalid reference day, decision or exit")
    return _reference(raw[np.lexsort((m, d))], O, H, L, max_fills, limit_m, 0)


def _prior_mean(values, lookback):
    """Mean of the last lookback finite samples strictly before each row."""
    if lookback < 1:
        raise ValueError("lookback must be positive")
    valid = np.isfinite(values)
    before = valid.cumsum() - valid
    total = np.r_[0., values[valid].cumsum()]
    ready = before >= lookback
    n = before[ready]
    mean = np.full(len(values), np.nan)
    mean[ready] = (total[n] - total[n - lookback]) / lookback
    return mean


def _shortened(grid, ignore):
    # Early NQ metadata comes from the final observed print of the day.
    if grid.dataset_id.startswith("nq_pre2019") and not ignore:
        raise ValueError("Use ignore_shortened_for_decisions=True with inferred session metadata")
    return np.zeros(len(grid.days), dtype=bool) if ignore else grid.is_shortened


def _breakouts(grid, yard, shortened, minutes, moves, widths, *, k, stop_frac, stop_mode,
               target_r, short_target_r, target_round, max_fills, limit_m, exit_m, delay, sleeve):
    if (delay < 0 or max_fills < 1 or sleeve < 1 or k < 0 or min(stop_frac, target_r, short_target_r) <= 0
            or not np.isfinite([k, stop_frac, target_r, short_target_r]).all()):
        raise ValueError("Invalid breakout controls")
    yard = np.asarray(yard)
    if yard.shape != grid.days.shape:
        raise ValueError("Expected one yardstick per session")
    stops = np.floor(yard * stop_frac / signals.TICK + 1e-9)
    if stop_mode == "clamp_ge2":
        stops = np.maximum(2, stops)
    eligible = ~shortened & np.isfinite(yard) & (yard > 0) & (stops >= (2 if stop_mode == "skip_lt2" else 1))
    d, j = np.nonzero(eligible[:, None] & (minutes + delay < exit_m) & np.isfinite(grid.O[:, minutes])
                      & np.isfinite(moves) & (np.abs(moves) > k * widths))
    side = np.sign(moves[d, j])
    targets = stops[d] * np.where(side > 0, target_r, short_target_r)
    if target_round == "nearest_even":
        targets = np.rint(targets)
    else:
        targets = np.floor(targets + (0.5 if target_round == "half_up" else 1e-9))
    raw = np.empty((len(d), 7), dtype=np.int64)
    raw[:, 0], raw[:, 1], raw[:, 2], raw[:, 3] = d, minutes[j], sleeve, side
    raw[:, 4], raw[:, 5], raw[:, 6] = stops[d], np.maximum(1, targets), exit_m
    return _reference(raw, grid.O, grid.H, grid.L, max_fills, limit_m, delay)


def noise_band_events(
    grid: BarGrid, yard, *, step_m: int = 15, lookback: int = 14, k: float = 0.75,
    stop_frac: float = 0.30, target_r: float = 2.0, short_target_r: float | None = None,
    stop_mode: str = "skip_lt2", target_round: str = "floor", max_fills: int = 2,
    limit_m: int = 1290, exit_m: int = 1315, clock_offset: int = 0, delay: int = 0,
    sleeve: int = 1, allow_shortened_history: bool = True, ignore_shortened_for_decisions: bool = False,
) -> np.ndarray:
    """Break the prior same-clock mean absolute point move from the cash open.

    Sample 960 + clock_offset through limit_m inclusive. Delay shifts submission
    only. Every valid slot learns after the decision, even while occupied.
    F15 skips small stops and floors targets. F16 and S55 clamp stops and use
    nearest-even targets. S55 used sleeve 4 and applied its cap in execution.
    S69 also used sleeve 4, with a clamped stop and floored side-specific targets.
    """
    if stop_mode not in ("skip_lt2", "clamp_ge2") or target_round not in ("floor", "nearest_even"):
        raise ValueError("Unknown stop_mode or target_round")
    if step_m < 1 or 960 + clock_offset < signals.CASH_FIRST_M or limit_m >= grid.C.shape[1]:
        raise ValueError("Invalid noise band clock")
    shortened = _shortened(grid, ignore_shortened_for_decisions)
    minutes = np.arange(960 + clock_offset, limit_m + 1, step_m)
    moves = grid.C[:, minutes] - grid.O[:, signals.CASH_FIRST_M, None]
    history = np.abs(moves)
    if not allow_shortened_history:
        history[shortened] = np.nan
    widths = np.empty_like(history)
    for j in range(len(minutes)):
        widths[:, j] = _prior_mean(history[:, j], lookback)
    return _breakouts(grid, yard, shortened, minutes, moves, widths, k=k, stop_frac=stop_frac,
                      stop_mode=stop_mode, target_r=target_r, target_round=target_round,
                      short_target_r=target_r if short_target_r is None else short_target_r,
                      max_fills=max_fills, limit_m=limit_m, exit_m=exit_m, delay=delay, sleeve=sleeve)


def crabel_stretch_events(
    grid: BarGrid, yard, *, lookback: int = 10, k: float = 1.50, stop_frac: float = 0.25,
    target_r: float = 2.5, max_fills: int = 2, start_m: int = 935, limit_m: int = 1260,
    exit_m: int = 1315, delay: int = 0, sleeve: int = 1, ignore_shortened_for_decisions: bool = False,
) -> np.ndarray:
    """S61 stretch from prior complete regular sessions, with shared reference retries.

    The smaller of the two open-to-extreme distances enters history at session
    completion. Stops floor to whole ticks, skipping zero. Targets round half up.
    """
    if start_m < signals.CASH_FIRST_M or limit_m >= grid.C.shape[1]:
        raise ValueError("Invalid stretch clock")
    shortened = _shortened(grid, ignore_shortened_for_decisions)
    complete = ~shortened
    for bars in (grid.O, grid.H, grid.L, grid.C):
        complete &= np.isfinite(bars[:, _CASH]).all(axis=1)
    opening = grid.O[:, signals.CASH_FIRST_M]
    stretch = np.minimum(grid.H[:, _CASH].max(axis=1) - opening, opening - grid.L[:, _CASH].min(axis=1))
    stretch[~complete] = np.nan
    widths = _prior_mean(stretch, lookback)[:, None]
    minutes = np.arange(start_m, limit_m + 1)
    moves = grid.C[:, minutes] - opening[:, None]
    return _breakouts(grid, yard, shortened, minutes, moves, widths, k=k, stop_frac=stop_frac,
                      stop_mode="skip_lt1", target_r=target_r, target_round="half_up", short_target_r=target_r,
                      max_fills=max_fills, limit_m=limit_m, exit_m=exit_m, delay=delay, sleeve=sleeve)


def _spans_roll(previous, current):
    if current.month % 3:
        return False
    fifteenth = current.replace(day=15)
    expiry = fifteenth + timedelta(days=(4 - fifteenth.weekday()) % 7)
    return current >= expiry - timedelta(days=8) and previous < expiry - timedelta(days=3)


@njit(cache=True)
def _cash_masks(H, L, C, V, low_dom, high_dom, min_crosses):
    outside = np.zeros(len(C), dtype=np.bool_)
    chop = np.zeros(C.shape, dtype=np.bool_)
    last_high = last_low = np.nan
    for d in range(len(C)):
        high, low = -np.inf, np.inf
        volume = weighted = 0.
        bars = above = last = crosses = 0
        for m in range(signals.CASH_FIRST_M, min(CASH_LAST_M + 1, C.shape[1])):
            h, lo, c, v = H[d, m], L[d, m], C[d, m], V[d, m]
            if not (np.isfinite(h) and np.isfinite(lo) and np.isfinite(c)):
                continue
            high, low = max(high, h), min(low, lo)
            if not np.isfinite(v):
                continue
            weighted += (h + lo + c) / 3 * v
            volume += v
            vwap = weighted / volume if volume > 0 else c
            sign = 1 if c > vwap else (-1 if c < vwap else 0)
            bars += 1
            above += sign > 0
            if sign:
                crosses += sign * last < 0
                last = sign
            chop[d, m] = low_dom < above / bars < high_dom and crosses > min_crosses
        if d + 1 < len(C) and high > low:
            outside[d + 1] = high > last_high and low < last_low
        last_high, last_low = (high, low) if high > low else (np.nan, np.nan)
    return outside, chop


def rth_vwap_chop_masks(
    grid: BarGrid, *, low_dom: float = 0.30, high_dom: float = 0.70, min_crosses: int = 10,
    exclude_roll_days: bool = True,
) -> tuple[np.ndarray, np.ndarray]:
    """Return S68 H1[day] outside bars and H2[day, minute] intraday chop.

    H1 compares the last two completed cash ranges, excluding comparisons
    spanning Thursday before expiry week through Tuesday of expiry week.
    H2 includes the current close in cumulative HLC3 VWAP. Ties count as bars
    and preserve the last strict side. Balance and crossing bounds are strict.
    """
    if not 0 <= low_dom < high_dom <= 1 or min_crosses < 0:
        raise ValueError("Invalid chop bounds")
    outside, chop = _cash_masks(grid.H, grid.L, grid.C, grid.V, low_dom, high_dom, min_crosses)
    if exclude_roll_days:
        for d in np.flatnonzero(outside):
            if _spans_roll(date.fromisoformat(grid.dates[d - 2]), date.fromisoformat(grid.dates[d - 1])):
                outside[d] = False
    return outside, chop
