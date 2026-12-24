"""Fade failed range-normalized MES extensions toward cash-session VWAP.

Each decision uses only completed bars. Output columns are day, decision minute,
sleeve, side, stop ticks, target ticks and scheduled exit minute. The host prices
the next available open and applies its funded Tier-1 news restrictions.
"""
import numpy as np

from harness.data import BarGrid
from harness.instruments import InstrumentSpec


SLEEVES = {1: "MORNING_FADE", 2: "MIDDAY_FADE"}
# Bar-close minutes after 17:00 Chicago, starting with the bar ending at 08:31.
CASH_FIRST_M, CASH_LAST_M = 931, 1320
# Anchor and scheduled exits. The 14:00 bar bounds late fills if opens are missing.
REQUIRED_MINUTES = (931, 1140, 1260, 1290)

FIXED = {
    # [sleeve, first decision, last decision, flat], on completed five-minute closes.
    "blocks": [[1, 990, 1080, 1140], [2, 1140, 1230, 1290]],
    "bar_minutes": 5,
    "min_stop_ticks": 22,   # <= 12 micros at 10% of $3,500 room
    "max_stop_ticks": 30,   # >= 4 micros at 7.5% of $2,000 room
    "target_share": 0.8,
    "max_target_r": 2,
    "range_limit": 1.0,
    "lookback_sessions": 20,
}


def normal_ranges(grid: BarGrid, tick: float, lookback: int) -> np.ndarray:
    """Median cash range of the previous non-shortened sessions, in ticks."""
    cash = slice(CASH_FIRST_M, CASH_LAST_M + 1)
    out = np.full(len(grid.days), np.nan)
    history: list[float] = []
    for d in range(len(grid.days)):
        if len(history) >= lookback:
            out[d] = np.median(history[-lookback:])
        if grid.is_shortened[d]:
            continue
        high, low = grid.H[d, cash], grid.L[d, cash]
        ok = np.isfinite(high) & np.isfinite(low)
        if ok.any():
            history.append(float(np.rint((high[ok].max() - low[ok].min()) / tick)))
    return out


def session_band(grid: BarGrid, d: int, last_m: int, tick: float):
    """Running valid mask, close, HLC3 VWAP, weighted sigma and high-low range in relative ticks."""
    cash = slice(CASH_FIRST_M, last_m + 1)
    high, low, close, volume = (x[d, cash] for x in (grid.H, grid.L, grid.C, grid.V))
    ok = np.isfinite(high) & np.isfinite(low) & np.isfinite(close) & np.isfinite(volume) & (volume > 0)
    if not len(ok) or not ok[0]:
        return None
    # Subtract before rounding so even the second moment contains no absolute price level.
    h, lo, c = (np.where(ok, np.rint((x - close[0]) / tick), 0.0) for x in (high, low, close))
    w = np.where(ok, volume, 0.0)
    three = h + lo + c
    weight = np.cumsum(w)
    vwap = np.cumsum(w * three) / (3 * weight)
    variance = np.cumsum(w * three * three) / (9 * weight) - vwap * vwap
    sigma = np.sqrt(np.maximum(variance, 0.0))
    travelled = np.maximum.accumulate(np.where(ok, h, -np.inf)) - np.minimum.accumulate(np.where(ok, lo, np.inf))
    return ok, c, vwap, sigma, travelled


def generate_events(grid: BarGrid, instrument: InstrumentSpec, params: dict) -> np.ndarray:
    """At most one counter-trend decision per block, with no overlapping positions."""
    fraction, stop_sigma = float(params["entry_range"]), float(params["stop_sigma"])
    step = int(params["bar_minutes"])
    minimum, maximum = int(params["min_stop_ticks"]), int(params["max_stop_ticks"])
    limit, lookback = float(params["range_limit"]), int(params["lookback_sessions"])
    share, max_r = float(params["target_share"]), int(params["max_target_r"])
    schedule = [tuple(map(int, block)) for block in params["blocks"]]
    if not (0 < fraction < 1 and stop_sigma > 0 and limit > 0 and 0 < share <= 1 and max_r >= 1
            and step >= 1 and 12 <= minimum <= maximum and lookback >= 1):
        raise ValueError("Invalid extension, volatility, bracket or lookback")

    tick = instrument.tick_size
    normal = normal_ranges(grid, tick, lookback)
    events = []
    for d in range(len(grid.days)):
        blocks = [b for b in schedule if b[3] <= min(grid.session_end[d], 1325)]
        if not blocks or not normal[d] > 0:
            continue
        band = session_band(grid, d, max(b[2] for b in blocks), tick)
        if band is None:
            continue
        ok, close, vwap, sigma, span = band
        for sleeve, first, last, flat in blocks:
            for m in range(first, last + 1, step):
                now = m - CASH_FIRST_M
                before = now - step
                if not (ok[now] and ok[before] and span[before] > 0 and sigma[now] > 0):
                    continue
                if span[now] > limit * normal[d]:
                    break  # Running high-low can only increase.
                stretch = close[before] - vwap[before]
                if abs(stretch) < fraction * span[before]:
                    continue
                side = 1 if stretch > 0 else -1
                left = side * (close[now] - vwap[now])
                # A widening range or moving average alone cannot trigger a trade.
                if side * (close[now] - close[before]) >= 0 or not 0 < left < min(abs(stretch), fraction * span[now]):
                    continue
                stop = min(maximum, max(minimum, int(np.rint(stop_sigma * sigma[now]))))
                target = min(max_r * stop, int(np.rint(share * left)))
                if target < stop:
                    continue
                events.append((d, m, sleeve, -side, stop, target, flat))
                break
    return np.asarray(events, dtype=np.int64).reshape(-1, 7)
