"""Five-minute, end-labelled Central NQ bars and documented NT indicator formulas."""

import csv
from collections import namedtuple
from datetime import datetime, time, timedelta
from pathlib import Path

MINUTE = Path("/mnt/data/ats-strategies-backtests/2026-11-24-replication/_data/NQ_1min.csv")
BAR_MINUTES = 5
BAR = timedelta(minutes=BAR_MINUTES)
WARMUP = 300
START = time(21, 30)
END = time(1, 30)
FORCE_PERIOD = 14
MACD_FAST, MACD_SLOW, MACD_SIGNAL = 12, 26, 9
ADX_PERIOD, ADX_THRESHOLD = 14, 30
INITIAL_TICKS, TRIGGER_TICKS, DISTANCE_TICKS = 200, 200, 200
TICK = 0.25
POINT_VALUE = 20
LONG, SHORT = 1, -1
ENTRY_NAMES = {LONG: "FMA_Long", SHORT: "FMA_Short"}
REV_NAMES = {LONG: "FMA_RevExitLong", SHORT: "FMA_RevExitShort"}

Bar = namedtuple("Bar", "stamp open high low close volume intrabar_delta")
Features = namedtuple("Features", "force force_raw force_slope macd histogram macd_slope hist_slope adx delta body location minute_delta")


def sign(value):
    return (value > 0) - (value < 0)


def in_window(stamp):
    return stamp.time() >= START or stamp.time() < END


def session_day(stamp):
    return stamp.date() + timedelta(days=stamp.hour >= 17)


def load_bars():
    bars = []
    with MINUTE.open(newline="") as handle:
        reader = csv.reader(handle)
        next(reader)
        data = None
        for timestamp, o, h, l, c, v in reader:
            timestamp = datetime.fromisoformat(timestamp)
            o, h, l, c, v = float(o), float(h), float(l), float(c), int(v)
            stamp = timestamp + timedelta(minutes=-timestamp.minute % BAR_MINUTES)
            # The Minute dump final timestamp is 15:59; standard bins are still
            # end-labelled at 16:00. Documented exchange early closes in range
            # also align to five-minute boundaries.
            minute_delta = sign(c - o) * v
            if stamp != (data[0] if data else None):
                if data:
                    bars.append(Bar(*data))
                data = [stamp, o, h, l, c, v, minute_delta]
            else:
                data[2] = max(data[2], h)
                data[3] = min(data[3], l)
                data[4] = c
                data[5] += v
                data[6] += minute_delta
        if data:
            bars.append(Bar(*data))
    assert all(a.stamp < b.stamp for a, b in zip(bars, bars[1:]))
    return bars


def ema(value, last, period):
    alpha = 2.0 / (1 + period)
    return alpha * value + (1 - alpha) * last


def indicators(bars):
    """MACD and ADX follow the archive's stock NT8 source, including seeds."""
    previous = bars[0]
    force = macd = average = 0.0
    fast = slow = previous.close
    sum_tr = previous.high - previous.low
    sum_plus = sum_minus = 0.0
    adx = 50.0
    result = []
    for i, bar in enumerate(bars):
        delta = bar.close - previous.close
        raw = bar.volume * delta
        histogram_before = macd - average
        force_before, macd_before = force, macd
        if i:
            force = ema(raw, force, FORCE_PERIOD)
            fast = ema(bar.close, fast, MACD_FAST)
            slow = ema(bar.close, slow, MACD_SLOW)
            macd = fast - slow
            average = ema(macd, average, MACD_SIGNAL)
            up = bar.high - previous.high
            down = previous.low - bar.low
            tr = max(bar.high - bar.low, abs(bar.high - previous.close), abs(bar.low - previous.close))
            dm_plus = max(up, 0) if up > down else 0
            dm_minus = max(down, 0) if down > up else 0
            if i >= ADX_PERIOD:
                sum_tr -= sum_tr / ADX_PERIOD
                sum_plus -= sum_plus / ADX_PERIOD
                sum_minus -= sum_minus / ADX_PERIOD
            sum_tr += tr
            sum_plus += dm_plus
            sum_minus += dm_minus
            di_plus = 100 * sum_plus / sum_tr if sum_tr else 0
            di_minus = 100 * sum_minus / sum_tr if sum_tr else 0
            total = di_plus + di_minus
            dx = 100 * abs(di_plus - di_minus) / total if total else 50
            adx = ((ADX_PERIOD - 1) * adx + dx) / ADX_PERIOD if total else 50
        hist = macd - average
        result.append(Features(force, raw, force - force_before, macd, hist,
                               macd - macd_before, hist - histogram_before, adx, delta,
                               bar.close - bar.open, 2 * bar.close - bar.high - bar.low,
                               bar.intrabar_delta))
        previous = bar
    return result
