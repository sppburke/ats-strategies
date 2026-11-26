#!/usr/bin/env python3
"""Native feeds and NT indicator recurrences carried from Rounds 2–3."""

import os
import csv
from collections import namedtuple
from datetime import datetime, time, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = Path(os.environ.get("ATS_REPLICATION", "/mnt/data/ats-strategies-backtests/2026-11-24-replication")) / "_data"
BARS = DATA / "bardump/NQ_Minute5_20190101.csv"
VOL_BARS = DATA / "bardump/VOL_NQ_Minute5_tpl1_20251121_bars.csv"
STEP = timedelta(minutes=5)
START, END = time(21, 30), time(1, 30)
TICK, POINT_VALUE = .25, 20
ENTRY = {1: "FMA_Long", -1: "FMA_Short"}
REV = {1: "FMA_RevExitLong", -1: "FMA_RevExitShort"}
WINDOW = "FMA_WinClose"

Bar = namedtuple("Bar", "stamp open high low close volume")
Stats = namedtuple("Stats", "force force_slope raw macd macd_slope hist hist_slope adx di_diff "
                            "move body location average average_slope")
Entry = namedtuple("Entry", "submission side slot")


class Trade(namedtuple("TradeRow", "idx instrument side quantity entry_price exit_price "
                       "entry exit entry_name exit_name pnl commission mae mfe points mode")):
    __slots__ = ()

    @property
    def identity(self):
        return self.entry, self.side

    @property
    def comparable(self):
        return self[1:]


def sign(value):
    return (value > 0) - (value < 0)


def load_bars():
    bars = []
    with BARS.open(newline="") as handle:
        reader = csv.reader(handle)
        assert next(reader) == ["bar", "time", "open", "high", "low", "close", "volume"]
        for i, stamp, o, h, l, c, v in reader:
            assert int(i) == len(bars)
            bars.append(Bar(datetime.fromisoformat(stamp), float(o), float(h), float(l),
                            float(c), int(v)))
    assert all(a.stamp < b.stamp for a, b in zip(bars, bars[1:]))
    return bars


def load_trades(path):
    with path.open(newline="") as handle:
        return [Trade(int(r[0]), r[1], {"Long": 1, "Short": -1}[r[2]], int(r[3]),
                      float(r[4]), float(r[5]), datetime.fromisoformat(r[6]),
                      datetime.fromisoformat(r[7]), r[8], r[9], *map(float, r[10:15]), r[15])
                for r in csv.reader(handle) if r]


def ema(value, last, period):
    alpha = 2.0 / (1 + period)
    return alpha * value + (1 - alpha) * last


def indicators(bars, config, start=0, force_body=False):
    """Round 1 stock NT MACD/ADX recurrences plus the candidate's EMA Force."""
    result = [None] * start
    seed = start
    for i in range(start, len(bars)):
        bar = bars[i]
        if i == seed:
            previous = bar
            force = macd = average = 0.0
            fast = slow = bar.close
            sum_tr = bar.high - bar.low
            sum_plus = sum_minus = di_plus = di_minus = 0.0
            adx = 50.0
        move = bar.close - previous.close
        force_move = bar.close - bar.open if force_body else move
        raw = bar.volume * force_move
        force_before, macd_before, average_before = force, macd, average
        if i > seed:
            force = ema(raw, force, config.ForcePeriod)
            fast = ema(bar.close, fast, config.MacdFast)
            slow = ema(bar.close, slow, config.MacdSlow)
            macd = fast - slow
            average = ema(macd, average, config.MacdSignal)
            up, down = bar.high - previous.high, previous.low - bar.low
            tr = max(bar.high - bar.low, abs(bar.high - previous.close),
                     abs(bar.low - previous.close))
            if i >= seed + config.AdxPeriod:
                sum_tr -= sum_tr / config.AdxPeriod
                sum_plus -= sum_plus / config.AdxPeriod
                sum_minus -= sum_minus / config.AdxPeriod
            sum_tr += tr
            sum_plus += max(up, 0) if up > down else 0
            sum_minus += max(down, 0) if down > up else 0
            di_plus = 100 * sum_plus / sum_tr if sum_tr else 0
            di_minus = 100 * sum_minus / sum_tr if sum_tr else 0
            total = di_plus + di_minus
            if total:
                dx = 100 * abs(di_plus - di_minus) / total
                adx = ((config.AdxPeriod - 1) * adx + dx) / config.AdxPeriod
            else:
                adx = 50.0
        hist = macd - average
        result.append(Stats(force, force - force_before, raw, macd, macd - macd_before,
                            hist, hist - (macd_before - average_before), adx, di_plus - di_minus, move,
                            bar.close - bar.open, 2 * bar.close - bar.high - bar.low,
                            average, average - average_before))
        previous = bar
    return result


Delta = namedtuple("Delta", "buy sell bar_delta maximum minimum cumulative since_high since_low poc")


def load_volumetric():
    bars, deltas = [], []
    with VOL_BARS.open(newline="") as handle:
        for row in csv.DictReader(handle):
            assert int(row["bar"]) == len(bars)
            bar = Bar(datetime.fromisoformat(row["time"]),
                      *(float(row[k]) for k in ("open", "high", "low", "close")),
                      int(row["volume"]))
            delta = Delta(*(int(row[k]) for k in ("buy", "sell", "delta", "maxdelta",
                                                  "mindelta", "cumdelta", "deltash", "deltasl")),
                          float(row["poc"]))
            assert delta.buy - delta.sell == delta.bar_delta
            assert delta.buy + delta.sell == bar.volume
            bars.append(bar)
            deltas.append(delta)
    assert all(a.stamp < b.stamp for a, b in zip(bars, bars[1:]))
    return bars, deltas


def session_date(stamp):
    return stamp.date() + timedelta(days=stamp.time() >= time(17))
