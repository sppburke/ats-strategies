"""Generate candidates from the MACD/trend/daily/session interpretations and score them."""
from dataclasses import dataclass, replace
from itertools import product

from common import (BARS_REQUIRED, CEILING, END, FAST, FLOOR, LONG, PRIMARY, SHORT, SLOW,
                    SMOOTH, START, THRESHOLD, TREND, index_of, load_oracle, load_tick_bars,
                    profit_ticks, session_date)


def ema(values, period):
    alpha = 2.0 / (period + 1)
    result = [values[0]]
    for value in values[1:]:
        result.append(alpha * value + (1 - alpha) * result[-1])
    return result


def sma(values, period):
    result = []
    total = 0.0
    for i, value in enumerate(values):
        total += value
        if i >= period:
            total -= values[i - period]
        result.append(total / min(period, i + 1))
    return result


OSCILLATORS = (
    "diff state", "line state", "diff level cross", "line level cross",
    "zero cross with line", "zero cross with avg", "zero cross",
    "diff rising beyond level", "line rising beyond level", "contrarian cross with avg",
)
TRENDS = ("ema", "sma", "off")


@dataclass(frozen=True)
class EntryReading:
    osc: str
    trend: str
    window: str = "inclusive"
    daily: str = "closed strict"
    after_exit: int = 0

    def label(self):
        return f"{self.osc}, {self.trend}, {self.window}, {self.daily}, delay {self.after_exit}"


@dataclass
class DailyPnL:
    net: int = 0
    high: int = 0
    gains: int = 0
    losses: int = 0
    last: int = 0
    stop_net: int = 0

    def record(self, ticks, exit_name):
        self.net += ticks
        self.high = max(self.high, self.net)
        self.gains += max(ticks, 0)
        self.losses += min(ticks, 0)
        self.last = ticks
        if exit_name == "Stop loss":
            self.stop_net += ticks


def oscillator_accepts(kind, side, delta, previous_delta, line, previous_line, avg):
    d, dp, m, mp, a = (side * x for x in (delta, previous_delta, line, previous_line, avg))
    if kind == "diff state":
        return d > THRESHOLD
    if kind == "line state":
        return m > THRESHOLD
    if kind == "diff level cross":
        return dp <= THRESHOLD < d
    if kind == "line level cross":
        return mp <= THRESHOLD < m
    if kind == "zero cross with line":
        return dp <= 0 < d and m > THRESHOLD
    if kind == "zero cross with avg":
        return dp <= 0 < d and a > THRESHOLD
    if kind == "zero cross":
        return dp <= 0 < d
    if kind == "diff rising beyond level":
        return d > THRESHOLD and d > dp
    if kind == "line rising beyond level":
        return m > THRESHOLD and m > mp
    if kind == "contrarian cross with avg":
        return dp >= 0 > d and a > THRESHOLD
    raise ValueError(kind)


class Signals:
    def __init__(self, bars):
        self.bars = bars
        self.dates = [bar.time.date() for bar in bars]
        self.sessions = [session_date(bar.time) for bar in bars]
        self.clock = [bar.time.time().replace(microsecond=0) for bar in bars]
        closes = [bar.close for bar in bars]
        self.line = [f - s for f, s in zip(ema(closes, FAST), ema(closes, SLOW))]
        self.avg = ema(self.line, SMOOTH)
        self.delta = [m - a for m, a in zip(self.line, self.avg)]
        self.trend = {"ema": ema(closes, TREND), "sma": sma(closes, TREND)}
        self.cache = {}

    def decisions(self, osc, trend):
        key = osc, trend
        if key not in self.cache:
            sides = [0] * len(self.bars)
            for i in range(BARS_REQUIRED, len(self.bars) - 1):
                if not START <= self.clock[i] <= END:
                    continue
                for side in (LONG, SHORT):
                    if trend != "off" and side * (self.bars[i].close - self.trend[trend][i]) <= 0:
                        continue
                    if oscillator_accepts(osc, side, self.delta[i], self.delta[i - 1],
                                          self.line[i], self.line[i - 1], self.avg[i]):
                        sides[i] = side
                        break
            self.cache[key] = sides
        return self.cache[key]

    def window_passes(self, i, window):
        clock = self.clock[i]
        return ((clock != START or window not in ("exclusive start", "exclusive both"))
                and (clock != END or window not in ("exclusive end", "exclusive both")))

    def gate(self, i, reading, closed, entered):
        if reading.daily == "off":
            return True
        day = self.day(i, reading)
        if reading.daily == "one per date":
            return day not in entered
        pnl = closed.get(day, DailyPnL())
        if reading.daily == "closed inclusive":
            return -FLOOR <= pnl.net <= CEILING
        if reading.daily == "gross loss with net ceiling":
            return pnl.losses > -FLOOR and pnl.net < CEILING
        if reading.daily == "gross loss and gain":
            return pnl.losses > -FLOOR and pnl.gains < CEILING
        if reading.daily == "realized drawdown":
            return pnl.net - pnl.high > -FLOOR and pnl.net < CEILING
        if reading.daily == "last trade":
            return pnl.last > -FLOOR and pnl.net < CEILING
        if reading.daily == "closed stops only":
            return -FLOOR < pnl.stop_net < CEILING
        return -FLOOR < pnl.net < CEILING

    def day(self, i, reading):
        return self.sessions[i] if reading.daily == "closed session" else self.dates[i]


def conditional(signals, trades, reading):
    idx = index_of(signals.bars)
    decisions = signals.decisions(reading.osc, reading.trend)
    closed, entered = {}, set()
    first = BARS_REQUIRED
    tests = []
    for trade in trades:
        signal = idx[trade.et] - 1
        exit_bar = idx[trade.xt]
        forecast = next(((i, decisions[i]) for i in range(first, signal + 1)
                         if decisions[i] and signals.window_passes(i, reading.window)
                         and signals.gate(i, reading, closed, entered)), None)
        tests.append((trade.n, signal, trade.side, forecast, decisions[signal] == trade.side))
        closed.setdefault(signals.day(exit_bar, reading), DailyPnL()).record(
            profit_ticks(trade.side, trade.ep, trade.xp), trade.exit_name)
        entered.add(signals.day(signal, reading))
        first = exit_bar + reading.after_exit
    extras = [i for i in range(first, len(decisions)) if decisions[i]
              and signals.window_passes(i, reading.window) and signals.gate(i, reading, closed, entered)]
    return tests, extras


def score(tests):
    return sum(guess == (signal, side) for _, signal, side, guess, _ in tests)


def first_readings():
    return [EntryReading(osc, trend) for osc, trend in product(OSCILLATORS, TRENDS)]


def gate_readings(best):
    return [replace(best, **{field: value}) for field, choices in (
        ("window", ("exclusive end", "exclusive start", "exclusive both")),
        ("daily", ("closed inclusive", "closed session", "one per date", "off")),
        ("after_exit", (1,)),
    ) for value in choices]


def followup_readings(best):
    return [replace(best, daily=daily) for daily in (
        "gross loss with net ceiling", "gross loss and gain", "realized drawdown",
        "last trade", "closed stops only")]


def main():
    bars, trades = load_tick_bars(), load_oracle(PRIMARY)
    signals = Signals(bars)
    readings = first_readings()
    best = max(readings, key=lambda reading: score(conditional(signals, trades, reading)[0]))
    readings += gate_readings(best) + followup_readings(best)
    print("Each row: exact conditional first entry, signal predicate hits, trailing false signals")
    for reading in readings:
        tests, extras = conditional(signals, trades, reading)
        print(f"{reading.label():82} {score(tests):2}/{len(tests)}, "
              f"{sum(ok for *_, ok in tests):2}/{len(tests)}, {len(extras)}")
    tests, extras = conditional(signals, trades, best)
    print(f"\nFirst-pass selection: {best.label()}")
    print("id expected-side bar, proposed-side bar, predicate at expected bar")
    for n, i, side, proposed, predicate in tests:
        print(f"{n:2} {side:+} {i:5} {bars[i].time} -> "
              f"{str(proposed):>12} {str(bars[proposed[0]].time) if proposed else '-':26} {predicate}")
    print("Trailing false signals:", extras)


if __name__ == "__main__":
    main()
