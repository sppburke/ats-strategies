"""Local bar/entry/fill model adapted from the public 120a replica."""
from dataclasses import dataclass
import math

from inputs import (
    ATR_PERIOD, ENTRY_TIME, FALLBACK_STOP, FALLBACK_TARGET, PERIOD, SLIP,
    STOP_MULT, TARGET_MULT, TICK, aggregate_sessions,
)


def stochastic(bars, scalar=False):
    """Stages of the open DoubleStochasticsinput, including its EMA(3) and flat handling."""
    highs, lows, p1, p2, p3, k = [], [], [], [], [], []
    for bar in bars:
        highs.append(bar.close if scalar else bar.high)
        lows.append(bar.close if scalar else bar.low)
        low, high = min(lows[-PERIOD:]), max(highs[-PERIOD:])
        raw = (p1[-1] if p1 else 50) if high == low else 100 * (bar.close - low) / (high - low)
        p1.append(max(0, min(100, raw)))
        p2.append((p2[-1] + p1[-1]) / 2 if p2 else p1[-1])
        low, high = min(p2[-PERIOD:]), max(p2[-PERIOD:])
        raw = (p3[-1] if p3 else 50) if high == low else 100 * (p2[-1] - low) / (high - low)
        p3.append(max(0, min(100, raw)))
        k.append((k[-1] + p3[-1]) / 2 if k else p3[-1])
    return {'K': k, 'p1': p1, 'p2': p2, 'p3': p3}


def atr(bars):
    result = []
    last_close = bars[0].close
    for bar in bars:
        tr = max(bar.high - bar.low, abs(bar.high - last_close), abs(bar.low - last_close))
        weight = min(len(result) + 1, ATR_PERIOD)
        prev = result[-1] if result else 0
        result.append(((weight - 1) * prev + tr) / weight)
        last_close = bar.close
    return result


def tick(price):
    return math.floor(price / TICK + 0.5) * TICK


@dataclass(frozen=True)
class Trade:
    signal_bar: int
    entry_bar: int
    exit_bar: int
    side: int
    entry_price: float
    exit_price: float
    exit_name: str

    def comparable(self, bars):
        return (
            bars[self.entry_bar].end, bars[self.exit_bar].end,
            'Long' if self.side == 1 else 'Short',
            self.entry_price, self.exit_price, self.exit_name,
        )


@dataclass
class Position:
    signal: int
    fill: int
    side: int
    entry: float
    stop: float
    target: float


@dataclass
class Run:
    trades: list
    stop_bar: int | None
    signals: list
    skipped: list
    terminal: Position | None = None


class Market:
    def __init__(self, bars):
        self.bars = bars
        self.daily, self.sessions = aggregate_sessions(bars)
        self.session_ends = {bar.end for bar in self.daily}
        self.atr = atr(bars)
        self.times = {bar.end: j for j, bar in enumerate(bars)}
        self.entry_time = [bar.end.time() >= ENTRY_TIME for bar in bars]
        self.is_last = [bar.end in self.session_ends for bar in bars]

    def bracket(self, signal, fill, side, base='signal close'):
        sb, fb = self.bars[signal], self.bars[fill]
        entry = fb.open + side * SLIP
        if signal < ATR_PERIOD:
            stop, target = entry - side * FALLBACK_STOP * TICK, entry + side * FALLBACK_TARGET * TICK
        else:
            basis = sb.close if base == 'signal close' else entry
            a = self.atr[signal]
            stop, target = tick(basis - side * STOP_MULT * a), tick(basis + side * TARGET_MULT * a)
        return Position(signal, fill, side, entry, stop, target)

    def run(self, variant, bad, warmup, *, censored=True, base='signal close',
            touch=False, consume_skip=False, phase='continuous', same_bar_stop=True,
            max_bars=0):
        pending, pos, last_date = None, None, None
        time_exit_pending = False
        trades, signals, skipped = [], [], []

        def close(j, price, name):
            trades.append(Trade(pos.signal, pos.fill, j, pos.side, pos.entry, price, name))

        for j, bar in enumerate(self.bars):
            if time_exit_pending:
                close(j, bar.open - pos.side * SLIP, 'TimeExit')
                pos = None
                time_exit_pending = False
            if pending:
                pos = self.bracket(pending[0], j, pending[1], base)
                pending = None
            if pos is not None:
                adverse, favorable = (bar.low, bar.high) if pos.side == 1 else (bar.high, bar.low)
                direction = pos.side
                penetration = direction * (favorable - pos.target)
                beyond_open = direction * (bar.open - pos.target)
                if j > pos.fill and direction * (bar.open - pos.stop) <= 0:
                    close(j, bar.open - direction * SLIP, 'Stop loss')
                    pos = None
                elif j > pos.fill and (beyond_open > 0 or touch and beyond_open == 0):
                    close(j, bar.open, 'Profit target')
                    pos = None
                elif direction * (adverse - pos.stop) <= 0:
                    close(j, pos.stop - direction * SLIP, 'Stop loss')
                    pos = None
                elif penetration > 0 or touch and penetration == 0:
                    close(j, pos.target, 'Profit target')
                    pos = None
            if censored and pos and (same_bar_stop or j > pos.fill):
                return Run(trades, j, signals, skipped, pos)
            if pos and max_bars and j - pos.fill >= max_bars and not self.is_last[j]:
                time_exit_pending = True
            if pos is None and warmup[j] and self.entry_time[j] and bar.end.date() != last_date:
                if phase == 'at-open' and (j == 0 or self.entry_time[j - 1]) and bar.end.hour < 17:
                    continue
                if variant == 'b' and bad[j]:
                    if not skipped or bar.end.date() != self.bars[skipped[-1]].end.date():
                        skipped.append(j)
                    if consume_skip:
                        last_date = bar.end.date()
                else:
                    side = -1 if variant == 'c' and bad[j] else 1
                    signals.append((j, side))
                    if not self.is_last[j]:
                        pending = j, side
                    last_date = bar.end.date()
            if pos and self.is_last[j]:
                close(j, bar.close - pos.side * SLIP, 'Exit on session close')
                pos = None
        return Run(trades, None, signals, skipped)


def warmups(market):
    """The guard order controls whether the final bar can use its calendar date."""
    result = {'off': [True] * len(market.bars)}
    result['primary-period'] = [i >= PERIOD for i in range(len(market.bars))]
    for count in (PERIOD, PERIOD + 1, PERIOD + 2, ATR_PERIOD):
        for phase in ('next-session', 'include-session-close', 'last-date-used'):
            flags = []
            for j, (bar, session) in enumerate(zip(market.bars, market.sessions)):
                ready = session >= count
                if phase == 'include-session-close':
                    ready |= session == count - 1 and market.is_last[j]
                if phase == 'last-date-used' and session == count:
                    ready = bar.end.date() > market.daily[count - 1].end.date()
                flags.append(ready)
            result[f'daily-{count}-{phase}'] = flags
    return result
