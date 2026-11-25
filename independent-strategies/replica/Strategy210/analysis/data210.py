#!/usr/bin/env python3
"""Input and bar normalization shared by the Strategy210 experiments."""
import csv
from array import array
from collections import namedtuple
from datetime import datetime, timedelta

from profile import RUNS, RUN_NAMES, settings, trades

MINUTE_DATA = '/mnt/data/ats-strategies-backtests/2026-11-24-replication/_data/NQ_1min.csv'
TICK = 0.25
POINT_VALUE = 20
WARMUP = 300
START = 935
END = 1555
WINDOW = 8
LIMIT = 1000
MAX_TRADES = 6
STOP = 'Stop loss'
TARGET = 'Profit target'
FLOW = 'NS_FlowBreak'
SESSION = 'Exit on session close'
LONG = 'NS_FlowLong'
SHORT = 'NS_FlowShort'
VARIANTS = ('A', 'B')
Trade = namedtuple('Trade', 'n side qty ep xp entry exit ename xname pnl')
LocalTrade = namedtuple('LocalTrade', 't e x')
TICKS_PER_POINT = int(1 / TICK)
DAY = timedelta(days=1)


class Bars:
    def __init__(self):
        self.time = []
        self.open, self.high, self.low, self.close = (array('d') for _ in range(4))
        self.index = {}
        self.days = []
        self.clock = array('H')
        self.last = set()
        with open(MINUTE_DATA, newline='') as stream:
            reader = csv.reader(stream)
            next(reader)
            for stamp, op, hi, lo, cl, _ in reader:
                time = datetime.fromisoformat(stamp)
                i = len(self.time)
                self.index[time] = i
                self.time.append(time)
                for values, price in ((self.open, op), (self.high, hi), (self.low, lo), (self.close, cl)):
                    values.append(float(price))
                self.clock.append(time.hour * 100 + time.minute)
                d = time.date()
                if time.hour >= 17:
                    d += DAY
                if not self.days:
                    self.days.append(d)
                    continue
                if d != self.days[-1]:
                    self.last.add(i - 1)
                self.days.append(d)
        self.last.add(len(self.time) - 1)

    def atr(self, period, wilder=True, gaps=True):
        values = array('d')
        recent = array('d')
        running = 0.0
        for i, (hi, lo) in enumerate(zip(self.high, self.low)):
            r = hi - lo
            if i and gaps:
                prev = self.close[i - 1]
                r = max(r, hi - prev, prev - lo)
            n = min(i + 1, period)
            if wilder:
                previous = values[-1] if i else 0
                values.append(((n - 1) * previous + r) / n)
            else:
                recent.append(r)
                running += r
                if i >= period:
                    running -= recent[i - period]
                values.append(running / n)
        return values


def oracle(run):
    return [Trade(*row) for row in trades(RUNS / run / 'trades.csv')]


def panel(run):
    return settings(RUNS / run / 'meta.json')


def localize(bars, rows):
    result = []
    missing = []
    for t in rows:
        if not bars.time[WARMUP] <= t.entry <= bars.time[-1]:
            continue
        e = bars.index.get(t.entry)
        x = bars.index.get(t.exit)
        if e is None or x is None:
            missing.append(t)
        else:
            result.append(LocalTrade(t, e, x))
    return result, missing


def summarize(bars, rows, missing):
    return (f'{len(rows)} mapped, {len(missing)} missing stamps, '
            f'{rows[0].t.entry} through {rows[-1].t.entry}, '
            f'${sum(row.t.pnl for row in rows):,.0f} mapped; warm-up ends {bars.time[WARMUP]}')
