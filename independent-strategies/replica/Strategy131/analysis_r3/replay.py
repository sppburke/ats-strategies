#!/usr/bin/env python3
"""Round 2 Strategy131Indep indicator and execution model for native NQ bars."""

import csv
from collections import namedtuple
from datetime import datetime, time, timedelta
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPLICATION = Path(os.environ.get("ATS_REPLICATION", "/mnt/data/ats-strategies-backtests/2026-11-24-replication"))
DATA = REPLICATION / "_data"
BARS = DATA / "bardump/NQ_Minute5_20190101.csv"
ORACLES = REPLICATION.parent / "2026-11-17/runs"
NATIVE = REPLICATION / "_provenance" / "results"   # the native runs of the first class
RUNS = ("rep_Strategy131Indep_Min5_v3_0", "rep_Strategy131Indep_Min5_v3_1")
ORACLE_DIRS = ("doc_Strategy131_Enhanced_LIC", "key_Strategy131_Enhanced_LIC_key")
STEP = timedelta(minutes=5)
START, END = time(21, 30), time(1, 30)
FORCE_PERIOD = 14
MACD_FAST, MACD_SLOW, MACD_SIGNAL = 12, 26, 9
ADX_PERIOD, ADX_THRESHOLD = 14, 30
BARS_REQUIRED = 40
INITIAL_TICKS, TRIGGER_TICKS, DISTANCE_TICKS = 200, 200, 200
TICK, POINT_VALUE = .25, 20
ENTRY = {1: "FMA_Long", -1: "FMA_Short"}
REV = {1: "FMA_RevExitLong", -1: "FMA_RevExitShort"}
WINDOW = {1: "FMA_WindowExitLong", -1: "FMA_WindowExitShort"}

Bar = namedtuple("Bar", "stamp open high low close volume")
Stats = namedtuple("Stats", "force force_slope raw macd macd_slope hist hist_slope adx di_diff "
                            "move body location")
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


def indicators(bars, start=0, reset_at_session=False, force_body=False):
    """Round 1 stock NT MACD/ADX recurrences plus the candidate's EMA Force."""
    result = [None] * start
    seed = start
    if reset_at_session:
        active_session = None
    for i in range(start, len(bars)):
        bar = bars[i]
        if reset_at_session and session_date(bar.stamp) != active_session:
            active_session = session_date(bar.stamp)
            seed = i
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
        force_before, macd_before, hist_before = force, macd, macd - average
        if i > seed:
            force = ema(raw, force, FORCE_PERIOD)
            fast = ema(bar.close, fast, MACD_FAST)
            slow = ema(bar.close, slow, MACD_SLOW)
            macd = fast - slow
            average = ema(macd, average, MACD_SIGNAL)
            up, down = bar.high - previous.high, previous.low - bar.low
            tr = max(bar.high - bar.low, abs(bar.high - previous.close),
                     abs(bar.low - previous.close))
            if i >= seed + ADX_PERIOD:
                sum_tr -= sum_tr / ADX_PERIOD
                sum_plus -= sum_plus / ADX_PERIOD
                sum_minus -= sum_minus / ADX_PERIOD
            sum_tr += tr
            sum_plus += max(up, 0) if up > down else 0
            sum_minus += max(down, 0) if down > up else 0
            di_plus = 100 * sum_plus / sum_tr if sum_tr else 0
            di_minus = 100 * sum_minus / sum_tr if sum_tr else 0
            total = di_plus + di_minus
            if total:
                dx = 100 * abs(di_plus - di_minus) / total
                adx = ((ADX_PERIOD - 1) * adx + dx) / ADX_PERIOD
            else:
                adx = 50.0
        hist = macd - average
        result.append(Stats(force, force - force_before, raw, macd, macd - macd_before,
                            hist, hist - hist_before, adx, di_plus - di_minus, move,
                            bar.close - bar.open, 2 * bar.close - bar.high - bar.low))
        previous = bar
    return result


def inside(stamp):
    return stamp.time() >= START or stamp.time() < END


def session_date(stamp):
    return stamp.date() + timedelta(days=stamp.time() >= time(17))


def gate(bar, previous, earlier):
    if not inside(bar.stamp) or bar.stamp - previous.stamp != STEP:
        return 0
    if not inside(previous.stamp):
        return 1
    if previous.stamp - earlier.stamp == STEP and not inside(earlier.stamp):
        return 2
    return 0


def agreement(row, side):
    return row.adx >= ADX_THRESHOLD and all(
        side * value > 0 for value in
        (row.force, row.force_slope, row.macd, row.macd_slope, row.move))


def eligible(feeds, start):
    bars = feeds.bars
    for i in range(start + BARS_REQUIRED, len(bars) - 1):
        if i in feeds.last:
            continue
        slot = gate(bars[i], bars[i - 1], bars[i - 2])
        if slot:
            for side in (1, -1):
                yield Entry(i, side, slot)


def position(feeds, e, side, reversal="force"):
    bars, stats, last = feeds.bars, feeds.stats, feeds.last
    entry = bars[e]
    fill = entry.open
    stop = fill - side * INITIAL_TICKS * TICK
    best_close = fill
    mae = mfe = 0.0
    queued = None
    for j in range(e, len(bars)):
        bar = bars[j]
        move = side * (bar.open - fill)
        if queued:
            mae, mfe = max(mae, -move), max(mfe, move)
            break
        favorable, adverse = (bar.high, bar.low) if side > 0 else (bar.low, bar.high)
        mae = max(mae, -side * (adverse - fill))
        mfe = max(mfe, side * (favorable - fill))
        if side * (adverse - stop) <= 0:
            queued = "Stop loss"
            move = side * ((bar.open if side * (bar.open - stop) <= 0 else stop) - fill)
            break
        if j in last:
            queued = "Exit on session close"
            move = side * (bar.close - fill)
            break
        row = stats[j - 1]
        reason = {
            "force": row.force_slope * side < 0,
            "either-slope": min(row.force_slope * side, row.macd_slope * side) < 0,
            "setup-loss": not agreement(row, side),
        }[reversal]
        if not inside(bar.stamp) and inside(bars[j - 1].stamp):
            queued = WINDOW[side]
        elif reason:
            queued = REV[side]
        else:
            best_close = max(best_close, bar.close) if side > 0 else min(best_close, bar.close)
            if side * (best_close - fill) >= TRIGGER_TICKS * TICK:
                proposed = best_close - side * DISTANCE_TICKS * TICK
                if side * (proposed - stop) > 0:
                    stop = proposed
    else:
        raise ValueError("Position did not close within the provided bars")
    trade = Trade(-1, "NQ DEC26", side, 1, fill, fill + side * move, entry.stamp, bar.stamp,
                  ENTRY[side], queued, move * POINT_VALUE, 0.0, mae * POINT_VALUE,
                  mfe * POINT_VALUE, move, "Backtest")
    return trade, j


def score(predicted, oracle):
    model = {t.identity: t for t in predicted}
    keyed = {t.identity: t for t in oracle}
    assert len(model) == len(predicted) and len(keyed) == len(oracle)
    shared = model.keys() & keyed.keys()
    return dict(predicted=len(predicted), reference=len(oracle), entries=len(shared),
                exact=sum(model[k].comparable == keyed[k].comparable for k in shared),
                extras=len(model.keys() - keyed.keys()), misses=len(keyed.keys() - model.keys()),
                recall=len(shared) / len(oracle), precision=len(shared) / len(model) if model else 0)


class Feed:
    def __init__(self, bars, date):
        self.bars = bars
        self.start = next(i for i, b in enumerate(bars) if b.stamp >= date)
        self.stats = indicators(bars, self.start)
        self.last = {i for i in range(len(bars) - 1)
                     if session_date(bars[i].stamp) != session_date(bars[i + 1].stamp)}
        self.last.add(len(bars) - 1)
        self.index = {b.stamp: i for i, b in enumerate(bars)}
        self.signals = list(eligible(self, self.start))
        self.positions = {}

    def trade_at(self, i, side):
        k = (i, side)
        if k not in self.positions:
            self.positions[k] = position(self, i, side)
        return self.positions[k]

    def simulate(self, signals):
        result = []
        next_flat = self.start
        for signal in signals:
            if signal.submission < next_flat:
                continue
            trade, next_flat = self.trade_at(signal.submission + 1, signal.side)
            result.append(trade._replace(idx=len(result)))
        return result


def baseline(feed, signal):
    return agreement(feed.stats[signal.submission - 1], signal.side)
