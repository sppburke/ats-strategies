"""Synthetic MGC and MNQ minute bars for the tests and the power analysis. No real bar is read.

The price is an efficient random walk plus transient pressure driven by the same shocks:

    pressure[t] = rho * pressure[t-1] + pressure_share * shock[t],   half-life 30 minutes

pressure_share = 0 is the null, a martingale. The volatility levels are round numbers for gold in each era from
general knowledge. They were not measured on the staged feed.
"""
from dataclasses import replace

import numpy as np
from numba import njit

from harness.data import LAST_M, BarGrid
from harness.instruments import load_calendar, load_instrument

HALF_LIFE_M = 30.0
# One-minute standard deviation inside 07:20-13:30 CT, in ticks, by the date it takes effect.
MGC_SIGMA = (("2023-05-15", 7.0), ("2024-03-01", 9.0), ("2025-01-01", 14.0), ("2025-10-01", 22.0))
CALM_SIGMA = (("2023-05-15", 7.0), ("2024-03-01", 9.0)) # counterfactual: 2024 volatility never rises
# Coarse paths jump past a stop that the engine then fills at the stop price, which flatters a zero-edge rule.
# At 24 steps a minute the null earns zero within sampling error. At 6 it does not.
STEPS = 24
# Reproduces the reversion slope that Safari and Schmidhuber (2025) report for horizons up to 16 minutes.
LITERATURE_SHARE = 0.12


def session_dates(symbol: str, start: str, n: int) -> list[str]:
    cal = load_calendar(load_instrument(symbol).calendar_name)
    days = np.busday_offset(start, np.arange(2 * n + 20), roll="forward").astype(str)
    return [d for d in days if d not in cal.full_holidays][:n]


@njit(cache=True)
def _paths(ends, sigma, share, rho, seed, start_ticks, steps):
    np.random.seed(seed)
    nd = len(ends)
    O = np.full((nd, LAST_M + 1), np.nan)
    H, L, C, V = O.copy(), O.copy(), O.copy(), O.copy()
    efficient, pressure = float(start_ticks), 0.0
    level = 0.0
    step_rho = rho ** (1.0 / steps)
    for d in range(nd):
        level = 0.9 * level + 0.15 * np.random.normal() # persistent log volatility, sd about 0.34
        for m in range(1, ends[d] + 1):
            if m <= 540:
                season = 0.30                           # Asia
            elif m <= 860:
                season = 0.50                           # London
            elif m <= 1080:
                season = 1.15                           # New York morning
            elif m <= 1230:
                season = 0.80
            else:
                season = 0.40
            # Student t with 5 degrees of freedom, unit variance: one volatility draw per minute.
            sd = sigma[d] * season * np.exp(level - 0.06) * np.sqrt(3.0 / np.random.chisquare(5.0))
            sd = min(sd, 6.0 * sigma[d]) / np.sqrt(steps)
            price = efficient + pressure
            o = hi = lo = price
            for _ in range(steps):
                shock = sd * np.random.normal()
                efficient += shock
                pressure = step_rho * pressure + share * shock
                price = efficient + pressure
                hi, lo = max(hi, price), min(lo, price)
            O[d, m], C[d, m] = np.floor(o + 0.5), np.floor(price + 0.5)
            H[d, m] = max(np.floor(hi + 0.5), O[d, m], C[d, m])
            L[d, m] = min(np.floor(lo + 0.5), O[d, m], C[d, m])
            V[d, m] = np.floor(1.0 + 400.0 * season * np.exp(0.5 * np.random.normal()))
    return O, H, L, C, V


def _grid(symbol, dates, sigma, share, seed, start_ticks, adjustment, steps):
    inst = load_instrument(symbol)
    cal = load_calendar(inst.calendar_name)
    ends = np.array([cal.session_end(d) for d in dates], dtype=np.int64)
    bars = _paths(ends, np.asarray(sigma, dtype=np.float64), float(share), 0.5 ** (1.0 / HALF_LIFE_M),
                  int(seed), int(start_ticks), int(steps))
    prices = [np.round(x * inst.tick_size, 10) for x in bars[:4]]
    return BarGrid(np.array(dates, dtype="datetime64[D]").astype(np.int64), list(dates), *prices, bars[4],
                   ref=np.ones(len(dates), dtype=np.int64), session_end=ends,
                   is_shortened=ends < cal.regular_session_length_min, dataset_id=f"synthetic_{symbol.lower()}_{seed}",
                   symbol=symbol, price_adjustment=adjustment)


def mgc_grid(n=831, *, start="2023-05-15", share=0.0, seed=1, levels=MGC_SIGMA, steps=STEPS) -> BarGrid:
    dates = session_dates("MGC", start, n)
    sigma = [next(s for since, s in reversed(levels) if d >= since) for d in dates]
    return _grid("MGC", dates, sigma, share, seed, 20_000, "back_adjusted", steps)


def mnq_grid(n=831, *, start="2023-05-15", seed=2, steps=4) -> BarGrid:
    dates = session_dates("MNQ", start, n)
    return _grid("MNQ", dates, [30.0] * len(dates), 0.0, seed, 60_000, "unadjusted", steps)


def add_edge(grid, events, ticks_per_minute):
    """Positive control: drift every non-overlapping trade its own way from the decision to its scheduled exit."""
    tick, out = load_instrument(grid.symbol).tick_size, {k: getattr(grid, k).copy() for k in "OHLC"}
    minute, day, free = np.arange(grid.C.shape[1]), -1, 0
    for d, m, _, side, _, _, exit_m in events:
        if d == day and m < free:
            continue
        day, free = d, exit_m
        close = np.floor(ticks_per_minute * np.clip(minute - m, 0, exit_m - m) + 0.5) * side * tick
        opened = np.r_[0.0, close[:-1]]
        out["O"][d] += opened
        out["C"][d] += close
        out["H"][d] += np.maximum(opened, close)
        out["L"][d] += np.minimum(opened, close)
    return replace(grid, **{k: np.round(v, 10) for k, v in out.items()})
