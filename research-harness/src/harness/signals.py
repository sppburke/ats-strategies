"""VORB, VBreak2 and yardstick signals: causal, bar-by-bar ports of the FastEval50K and FastFunded50K handlers.

The kernels read bars in time order, skip minutes without one and never look past the bar they decide on. An event
names its decision bar `dec_m`, the bar whose close produced it. Finding the fill bar is the ledger's job, so the last
bar of a session can still carry an event, just as the C# still calls TryEnter there.

`m` is the grid column, minutes after 17:00 CT of the bar's close. From midnight on, the C# clock minute is `m - 420`.
"""
import numpy as np
from numba import njit

from .data import CASH_LAST_M, LAST_M, BarGrid

# `day` is the grid row. Only VORB brings its own levels; the last three columns are zero for S6 and VBreak2, whose
# TryEnter calls pass no native stop or target.
EVENT_COLUMNS = ('day', 'dec_m', 'type', 'side', 'native_stop_ticks', 'native_target_ticks', 'raw_risk')
S6, VORB, VBREAK2 = 1, 2, 3                             # TryEnter's `type`

TICK = 0.25
CASH_FIRST_M = 931                                      # bar closing 08:31 CT

# VORB, in clock minutes; the fill window is in `m` with its end excluded
CASH_FIRST, OPENING_LAST, SIGNAL_FIRST, SIGNAL_LAST, CASH_LAST = 511, 525, 540, 885, 900
OPEN_FIRST_FILL, OPEN_LAST_FILL = 945, 1050
HISTORY = 120                                           # completed cash sessions required before the first signal

# VBreak2, in clock minutes; the fill window is in `m` with its end excluded
VB_BAR_MINUTES, VB_WINDOW_START, VB_LAST_ENTRY = 30, 600, 840
MID_FIRST_FILL, MID_LAST_FILL = 1110, 1275
VB_LONG_BARRIER, VB_SHORT_BARRIER = 0.45, 0.12          # shares of the previous session's range


def compute_yardstick(grid: BarGrid) -> np.ndarray:
    """Each day's median cash range over the last 20 earlier sessions, NaN until there are ten (NewBotDay).

    A session counts if any bar closed 08:31-15:00 CT, so a noon close is in and an 08:15 or 08:30 close is not.
    """
    cash = slice(CASH_FIRST_M, CASH_LAST_M + 1)
    traded = np.isfinite(grid.H[:, cash]).any(axis=1)
    ranges = np.nanmax(grid.H[traded][:, cash], axis=1) - np.nanmin(grid.L[traded][:, cash], axis=1)
    before = np.cumsum(traded) - traded                 # cash sessions strictly before each day
    return np.array([np.median(ranges[max(0, n - 20):n]) if n >= 10 else np.nan for n in before])


def compute_vorb_signals(grid: BarGrid) -> np.ndarray:
    """VORB entries in EVENT_COLUMNS order, at most one per session (VorbBar, EvaluateBreakout, VorbEntry)."""
    return _vorb(grid.O, grid.H, grid.L, grid.C, grid.V, grid.ref, grid.is_shortened)


def compute_vbreak2_signals(grid: BarGrid, suppress_shortened: bool = True) -> np.ndarray:
    """VBreak2 entries in EVENT_COLUMNS order (VBreak2Bar).

    v48 and v9 take no entry on a shortened session yet still learn its range; v3 and v5 trade it, so they pass False.
    """
    return _vbreak2(grid.O, grid.H, grid.L, grid.C, grid.V, grid.is_shortened & suppress_shortened)


def compute_s6_signals(grid: BarGrid) -> np.ndarray:
    """Strategy 6 changes of side in EVENT_COLUMNS order, only for replaying v3 against nt_chain_2.csv."""
    return _s6(grid.H, grid.L, grid.C, grid.session_end)


def build_events(grid: BarGrid, include_s6: bool = False,
                 suppress_shortened_vb2: bool = True) -> tuple[np.ndarray, np.ndarray]:
    """All events sorted by (day, dec_m, type), with offsets: day `d` owns rows `eo[d]:eo[d + 1]` of `E`."""
    parts = [compute_vorb_signals(grid), compute_vbreak2_signals(grid, suppress_shortened_vb2)]
    if include_s6:
        parts.append(compute_s6_signals(grid))
    E = np.concatenate(parts)
    E = E[np.lexsort((E[:, 2], E[:, 1], E[:, 0]))]
    return np.searchsorted(E[:, 0], np.arange(len(grid.days) + 1)), E


@njit(cache=True)
def _emit(out, k, day, m, kind, side, stop, target, risk):
    out[k, 0], out[k, 1], out[k, 2], out[k, 3] = day, m, kind, side
    out[k, 4], out[k, 5], out[k, 6] = stop, target, risk
    return k + 1


@njit(cache=True)
def _offset_ticks(offset):
    """AbsoluteOffsetTicks: half ticks round toward the higher price, so the two sides can differ by one tick."""
    return abs(np.floor(offset / TICK + 0.5))


@njit(cache=True)
def _upper_quartile(values):
    ranked = np.sort(values)
    rank = (values.size - 1) * 0.75
    low = int(rank)
    return ranked[low] + (rank - low) * (ranked[low + 1] - ranked[low])


@njit(cache=True)
def _vorb(O, H, L, C, V, ref, shortened):
    out = np.empty((C.shape[0], 7))                     # a session consumes one breakout at most
    fractions = np.empty(HISTORY)                       # opening ranges of the last 120 completed sessions, as a ring
    k = completed = 0
    prev_close = prev_ref = 0.0
    current_bar = -1                                    # NinjaTrader's CurrentBar, counted over the whole series
    for d in range(C.shape[0]):
        blocked = consumed = has_ref = high_volatility = pending_candle = False
        last_cash, pending_minute, pending_side = CASH_FIRST - 1, -1, 0
        ref_open = cash_open = opening_close = older = newer = fraction = 0.0
        opening_high, opening_low = -np.inf, np.inf
        quarter_high = quarter_low = volume = price_volume = 0.0
        for m in range(1, LAST_M + 1):
            c = C[d, m]
            if not np.isfinite(c):
                continue
            current_bar += 1
            if current_bar < 15:
                continue
            if m == ref[d]:
                ref_open, has_ref = O[d, m], True
            minute = m - 420
            if blocked or minute < CASH_FIRST or minute > CASH_LAST:
                continue
            if not (has_ref or shortened[d]) or minute != last_cash + 1:
                blocked = True                          # no reference price or a missing cash bar ends VORB for the day
                continue
            last_cash = minute

            o, h, l, v = O[d, m], H[d, m], L[d, m], V[d, m]
            if minute <= SIGNAL_FIRST:
                volume += v
                price_volume += (h + l + c) / 3 * v
            if minute == CASH_FIRST:
                cash_open = o
            if minute <= OPENING_LAST:
                opening_high, opening_low = max(opening_high, h), min(opening_low, l)
            if minute == OPENING_LAST:
                opening_close = older = newer = c
                fraction = (opening_high - opening_low) / ((opening_high + opening_low) / 2)
                high_volatility = completed >= HISTORY and fraction >= _upper_quartile(fractions)
            if minute % 15 == 1:
                quarter_high, quarter_low = h, l
            else:
                quarter_high, quarter_low = max(quarter_high, h), min(quarter_low, l)

            side = 0                                    # side of an entry decided at this close
            if minute == pending_minute:
                side = pending_side
                if pending_candle and side * (c - o) > 0:
                    side = -side
            if minute % 15 == 0 and SIGNAL_FIRST <= minute <= SIGNAL_LAST:
                momentum = c / older - 1                # over the last two quarter-hours, one at SIGNAL_FIRST
                older, newer = newer, c
                if not shortened[d] and not consumed and completed >= HISTORY:
                    breakout = 1 if c > opening_high else -1 if c < opening_low else 0
                    width = opening_high - opening_low
                    quarter = quarter_high - quarter_low
                    from_adverse = c - quarter_low if breakout > 0 else quarter_high - c
                    if breakout != 0 and width > 0 and quarter > 0 and 5 * from_adverse >= 3 * quarter:
                        consumed = True
                        penetration = c - opening_high if breakout > 0 else opening_low - c
                        weak = 4 * penetration <= width
                        trap = (breakout * (prev_close / prev_ref - 1) >= 0.01
                                and breakout * (opening_close - cash_open) <= 0)
                        allow_delay = minute != SIGNAL_FIRST or (
                            volume > 0 and breakout * (c / (price_volume / volume) - 1) >= 0.002)
                        if trap and allow_delay:        # fade the breakout two bars later
                            pending_minute, pending_side, pending_candle = minute + 2, -breakout, False
                        elif weak and breakout * momentum >= 0.0025 and allow_delay:    # enter against the next candle
                            pending_minute, pending_side, pending_candle = minute + 1, breakout, True
                        else:
                            side = breakout

            if side != 0 and OPEN_FIRST_FILL <= m + 1 < OPEN_LAST_FILL:
                risk = min(100.0, (opening_high - opening_low) * 1.25)
                target = side * risk * (1.25 if high_volatility else 3.0)
                k = _emit(out, k, d, m, VORB, side, _offset_ticks(-side * risk), _offset_ticks(target), risk)
            if minute == CASH_LAST and has_ref and opening_high > opening_low:
                fractions[completed % HISTORY] = fraction
                completed += 1
                prev_close, prev_ref = c, ref_open
    return out[:k]


@njit(cache=True)
def _vbreak2(O, H, L, C, V, muted):
    out = np.empty((C.shape[0] * 6, 7))                 # six 30-minute closes fit the windows: m = 1110, 1140 ... 1260
    k = 0
    prior_range = 0.0
    for d in range(C.shape[0]):
        if not np.isfinite(C[d, 1]):
            continue                                    # no 17:01 bar: the session neither trades nor sets a range
        session_open, high, low = O[d, 1], H[d, 1], L[d, 1]
        price_volume = volume = 0.0
        bucket, bars_in_bucket = -1, 0
        for m in range(1, LAST_M + 1):
            c = C[d, m]
            if not np.isfinite(c):
                continue
            high, low = max(high, H[d, m]), min(low, L[d, m])
            price_volume += (H[d, m] + L[d, m] + c) / 3.0 * V[d, m]
            volume += V[d, m]
            if (m - 1) // VB_BAR_MINUTES != bucket:
                bucket, bars_in_bucket = (m - 1) // VB_BAR_MINUTES, 0
            bars_in_bucket += 1
            if m % VB_BAR_MINUTES != 0 or bars_in_bucket != VB_BAR_MINUTES:
                continue
            if muted[d] or prior_range <= 0 or not VB_WINDOW_START <= m - 420 <= VB_LAST_ENTRY:
                continue
            vwap = price_volume / volume if volume > 0 else c
            side = 0
            if c - session_open > prior_range * VB_LONG_BARRIER and c > vwap:
                side = 1
            elif session_open - c > prior_range * VB_SHORT_BARRIER and c < vwap:
                side = -1
            if side != 0 and MID_FIRST_FILL <= m + 1 < MID_LAST_FILL:
                k = _emit(out, k, d, m, VBREAK2, side, 0.0, 0.0, 0.0)
        if high > low:
            prior_range = high - low                    # muted sessions included
    return out[:k]


# ---- Strategy 6, legacy v3 only: PFE(6, 12) and DoubleStochastics(14) of it, DoubleStochastics(10) of price ----

@njit(cache=True)
def _bars59(H, L, C, session_end):
    """59-minute bars as [day, stamp, decision bar, high, low, close]; decision bar 0 = never closed in session."""
    bars = np.empty((C.shape[0] * 24, 6))
    k = 0
    for d in range(C.shape[0]):
        stamp = 0                                       # no bar open
        for m in range(1, session_end[d] + 1):
            if not np.isfinite(C[d, m]):
                continue
            if 0 < stamp < m:                           # no bar at the stamp: the platform closes it one bar late
                bars[k, 2] = m
                k += 1
                stamp = 0
            if stamp == 0:
                stamp = min(session_end[d], 59 * ((m + 58) // 59))
                bars[k, 0], bars[k, 1], bars[k, 2] = d, stamp, 0
                bars[k, 3], bars[k, 4] = H[d, m], L[d, m]
            bars[k, 3] = max(bars[k, 3], H[d, m])
            bars[k, 4] = min(bars[k, 4], L[d, m])
            bars[k, 5] = C[d, m]
            if m == stamp:
                bars[k, 2] = m
                k += 1
                stamp = 0
        if stamp != 0:
            k += 1                                      # feeds the indicators, decides nothing
    return bars[:k]


@njit(cache=True)
def _ema(x, n):
    k = 2.0 / (1 + n)
    y = np.empty(x.size)
    for t in range(x.size):
        y[t] = x[t] * k + (1 - k) * y[t - 1] if t > 0 else x[t]
    return y


@njit(cache=True)
def _pfe(close, period, smooth):
    """Polarized fractal efficiency."""
    step, travel, raw = np.ones(close.size), np.zeros(close.size), np.zeros(close.size)
    for t in range(close.size):
        if t > 0:
            move = close[t - 1] - close[t]
            step[t] = np.sqrt(move * move + 1)
        travel[t] = step[t] + (travel[t - 1] if t > 0 else 0.0)
        if t >= period:
            travel[t] -= step[t - period]
            net = close[t] - close[t - period]
            raw[t] = (-1.0 if net < 0 else 1.0) * np.sqrt(net * net + period * period) / travel[t]
    return _ema(raw, smooth)


@njit(cache=True)
def _stochastic(x, high, low, period):
    """Position of x in its rolling range, 0..100; a flat range repeats the last value."""
    y = np.empty(x.size)
    for t in range(x.size):
        start = max(0, t - period + 1)
        top, bottom = high[start:t + 1].max(), low[start:t + 1].min()
        if abs(top - bottom) < 1e-10:
            y[t] = y[t - 1] if t > 0 else 50.0
        else:
            y[t] = min(100.0, max(0.0, 100 * (x[t] - bottom) / (top - bottom)))
    return y


@njit(cache=True)
def _double_stochastic(x, high, low, period):
    once = _ema(_stochastic(x, high, low, period), 3)
    return _ema(_stochastic(once, once, once, period), 3)


@njit(cache=True)
def _s6(H, L, C, session_end):
    bars = _bars59(H, L, C, session_end)
    high, low, close = bars[:, 3].copy(), bars[:, 4].copy(), bars[:, 5].copy()
    efficiency = _pfe(close, 6, 12)
    trend = _double_stochastic(efficiency, efficiency, efficiency, 14)
    price = _double_stochastic(close, high, low, 10)
    out = np.empty((len(bars), 7))
    k = held = 0                                        # held: the virtual position, flat at every session start
    for t in range(20, len(bars)):
        d, stamp, dec_m = int(bars[t, 0]), int(bars[t, 1]), int(bars[t, 2])
        if bars[t - 1, 0] != d:
            held = 0
        if stamp >= session_end[d]:
            continue                                    # the session close flattens instead
        rising = price[t] > price[t - 1]
        side = 1 if trend[t] >= 85 and rising else -1 if trend[t] <= 4 and not rising else 0
        if side != 0 and side != held:
            held = side
            if dec_m > 0:
                k = _emit(out, k, d, dec_m, S6, side, 0.0, 0.0, 0.0)
    return out[:k]
