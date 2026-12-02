"""Long-only, one-contract print executions for the three bar-close replicas.

Market executions cross the recorded spread and receive one adverse tick.
A stop can trigger on the entry print, then executes on the following print.
A target fills at the limit only after a trade at least one tick beyond it.
The stress run doubles fees and adverse ticks and widens the execution price
by another half of the observed spread on each market or stop fill. This
synthetic price (possibly half a tick) anchors the stressed bracket.

The platform session timer is modeled 30 seconds before the scheduled close,
including the early closes in the archived data. A surviving position takes
the first quote at or after that instant, or the session's final quote if its
tape ends early. Working brackets are evaluated in print order up to the timer.
"""
from collections import OrderedDict
from datetime import date
import numpy as np
from numba import njit
from bars_121 import EARLY_CLOSE_MINUTES

DAY = 86_400_000_000
MINUTE = 60_000_000
EPOCH = date(1970, 1, 1)
TICK_VALUE = {"NQ": 5., "ES": 12.5, "MNQ": .5, "MES": 1.25}
FEES = {"NQ": 2.5, "ES": 2.5, "MNQ": .85, "MES": .85}
REASONS = {1: "Stop loss", 2: "Profit target", 3: "WinExit",
           4: "TimeStop", 5: "Exit on session close"}
TRADE_DTYPE = np.dtype([
    ("entry_us", "i8"), ("exit_us", "i8"), ("side", "U4"),
    ("entry_ticks", "f8"), ("exit_ticks", "f8"), ("reason", "U21"),
    ("session", "i4"), ("net", "f8"), ("entry_bar", "i4"), ("exit_bar", "i4"),
])
BLOCK = 128
_bar_cache = OrderedDict()
_block_cache = OrderedDict()
_candidate_cache = OrderedDict()


def _remember(cache, key, value, limit):
    cache[key] = value
    cache.move_to_end(key)
    if len(cache) > limit:
        cache.popitem(last=False)
    return value


def epoch_day(value):
    if isinstance(value, (int, np.integer)):
        return int(value)
    if isinstance(value, str):
        value = date.fromisoformat(value)
    return (value - EPOCH).days


def session_days(bars, start, end):
    a, b = epoch_day(start), epoch_day(end)
    sessions = bars["session"]
    return np.unique(sessions[sessions.searchsorted(a):sessions.searchsorted(b, side="right")])


def _geometry(bars, tape):
    key = (id(bars), id(tape["t"]))
    if key in _bar_cache:
        _bar_cache.move_to_end(key)
        return _bar_cache[key][2:]
    second = (bars["time"] % DAY // 1_000_000).astype(np.int32)
    clock = second // 3600 * 10000 + second % 3600 // 60 * 100 + second % 60
    sessions = bars["session"]
    days, first = np.unique(sessions, return_index=True)
    days = days.astype(np.int64, copy=False)
    closing_minute = np.full(len(days), 960, np.int64)
    for holiday, minute in EARLY_CLOSE_MINUTES.items():
        closing_minute[days == holiday] = minute
    timer = tape["t"].searchsorted(days * DAY + closing_minute * MINUTE - 30_000_000)
    last_bar = np.r_[first[1:] - 1, len(bars) - 1]
    cutoffs = np.zeros(int(days[-1] - days[0]) + 1, np.int64)
    cutoffs[days - days[0]] = np.minimum(timer, bars["end"][last_bar] - 1)
    info = (clock, cutoffs, int(days[0]))
    _remember(_bar_cache, key, (bars, tape["t"], *info), 32)
    return info


def _extrema(last):
    key = id(last)
    if key in _block_cache:
        _block_cache.move_to_end(key)
        return _block_cache[key][1:]
    size = (len(last) + BLOCK - 1) // BLOCK
    low = np.full(size, np.iinfo(np.int32).max, np.int32)
    high = np.empty(size, np.int32)
    _remember(_block_cache, key, (last, low, high), 4)
    return low, high


@njit(cache=True)
def _inside(time, start, end):
    if start <= end:
        return start <= time < end
    return time >= start or time < end


@njit(cache=True)
def _signal_indices(bars, clock, a, b, loc, delta, delta_sl, time_filter, start, end):
    indices = np.empty(max(b - a, 0), np.int32)
    n = 0
    for i in range(max(2, a), min(b, len(bars) - 1)):
        if time_filter and not _inside(clock[i], start, end):
            continue
        bar = bars[i]
        if bar["session"] != bars[i+1]["session"]:
            continue
        if bar["delta"] <= delta or bar["delta_sl"] <= delta_sl:
            continue
        span = bar["high"] - bar["low"]
        if span <= 0 or (bar["close"] - bar["low"]) / span > loc:
            continue
        indices[n] = i
        n += 1
    return indices[:n].copy()


@njit(cache=True)
def _first_touch(last, first, end, stop, target, low, high):
    """Return the first qualifying raw print. Blocks only skip impossible hits."""
    i = first
    while i < end:
        block = i // BLOCK
        edge = min((block + 1) * BLOCK, end)
        if edge - i == BLOCK:
            if low[block] == 2147483647:
                lo = hi = last[i]
                for j in range(i + 1, edge):
                    lo = min(lo, last[j])
                    hi = max(hi, last[j])
                low[block], high[block] = lo, hi
            if low[block] > stop and high[block] < target + 1:
                i = edge
                continue
        for j in range(i, edge):
            if last[j] <= stop:
                return j, 1
            if last[j] >= target + 1:
                return j, 2
        i = edge
    return -1, 0


@njit(cache=True)
def _market_price(bid, ask, i, buy, doubled):
    adverse = 1.0
    if doubled:
        adverse = 2.0 + max(0, ask[i] - bid[i]) * 0.5
    if buy:
        return ask[i] + adverse
    return bid[i] - adverse


@njit(cache=True)
def _execute(bars, clock, cutoffs, first_day, signals, last, bid, ask, low, high,
             stop_ticks, target_ticks, max_bars, time_filter, flatten, start, end, doubled):
    # Per-signal maximum is one trade. Only individual trade prices use floats.
    row_i = np.empty((len(signals), 5), np.int64)
    row_p = np.empty((len(signals), 2), np.float64)
    n = 0
    previous_exit = -1
    for signal in signals:
        entry_bar = signal + 1
        entry = bars[entry_bar]["start"]
        cutoff = cutoffs[bars[signal]["session"] - first_day]
        if previous_exit >= bars[signal]["end"] or entry >= cutoff:
            continue
        price = _market_price(bid, ask, entry, True, doubled)
        stop = price - stop_ticks
        target = price + target_ticks
        b = entry_bar
        reason = 0
        while reason == 0:
            bar = bars[b]
            stop_at = min(bar["end"], cutoff)
            if bar["low"] <= stop or bar["high"] >= target + 1:
                hit, reason = _first_touch(last, bar["start"], stop_at, stop, target, low, high)
                if reason:
                    exit_tick = hit if reason == 2 else hit + 1
                    break
            if cutoff < bar["end"]:
                exit_tick, reason = cutoff, 5
            elif time_filter and flatten and not _inside(clock[b], start, end):
                exit_tick, reason = min(bars[b+1]["start"], cutoff), 3
            elif b - entry_bar + 1 >= max_bars:
                exit_tick, reason = min(bars[b+1]["start"], cutoff), 4
            else:
                b += 1
        exit_price = target if reason == 2 else _market_price(bid, ask, exit_tick, False, doubled)
        if exit_tick >= bars[b]["end"]:
            b += 1
        row_i[n, 0], row_i[n, 1], row_i[n, 2] = entry, exit_tick, reason
        row_i[n, 3], row_i[n, 4] = entry_bar, b
        row_p[n, 0], row_p[n, 1] = price, exit_price
        previous_exit = exit_tick
        n += 1
    return row_i[:n], row_p[:n]


def simulate(bars, ticks, settings, market, start, end, doubled=False):
    """Run actual market settings on inclusive session dates, returning TRADE_DTYPE."""
    if int(settings.get("Quantity", 1)) != 1 or settings.get("Direction", "Long") != "Long":
        raise ValueError("The study supports one long contract")
    if not len(bars):
        return np.empty(0, dtype=TRADE_DTYPE)
    a, b = epoch_day(start), epoch_day(end)
    if b < a:
        raise ValueError("The end session must be on or after the start")
    lo = bars["session"].searchsorted(a)
    hi = bars["session"].searchsorted(b, side="right")
    clock, cutoffs, first_day = _geometry(bars, ticks)
    time_filter = bool(settings.get("EnableTimeFilter", True))
    flatten = bool(settings.get("FlattenAtWindowEnd", True))
    opening, closing = int(settings["StartTime"]), int(settings["EndTime"])
    params = (lo, hi, float(settings.get("CloseLocMax", .34)),
              int(settings.get("MinBarDelta", 0)), int(settings.get("MinDeltaSl", 0)),
              time_filter, opening, closing)
    key = (id(bars), *params)
    if key in _candidate_cache:
        _candidate_cache.move_to_end(key)
        signals = _candidate_cache[key][1]
    else:
        signals = _signal_indices(bars, clock, *params)
        _remember(_candidate_cache, key, (bars, signals), 96)
    stop, target, age = (int(settings.get(k, v)) for k, v in
                         (("StopTicks", 30), ("TargetTicks", 160), ("MaxBarsInTrade", 20)))
    if min(stop, target, age) < 1:
        raise ValueError("StopTicks, TargetTicks and MaxBarsInTrade must be positive")
    idx, prices = _execute(bars, clock, cutoffs, first_day, signals, ticks["last"],
                           ticks["bid"], ticks["ask"], *_extrema(ticks["last"]),
                           stop, target, age, time_filter, flatten, opening, closing, doubled)
    out = np.empty(len(idx), TRADE_DTYPE)
    out["side"] = "Long"
    out["entry_us"], out["exit_us"] = ticks["t"][idx[:, 0]], ticks["t"][idx[:, 1]]
    out["entry_ticks"], out["exit_ticks"] = prices[:, 0], prices[:, 1]
    out["entry_bar"], out["exit_bar"] = idx[:, 3], idx[:, 4]
    out["session"] = bars["session"][idx[:, 4]]
    labels = np.array([""] + list(REASONS.values()), dtype="U21")
    out["reason"] = labels[idx[:, 2]]
    fees = FEES[market] * (2 if doubled else 1)
    out["net"] = (out["exit_ticks"] - out["entry_ticks"]) * TICK_VALUE[market] - 2 * fees
    return out
