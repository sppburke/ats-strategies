"""Score fixed-stop and trailing conventions on oracle entries."""
from collections import Counter
from dataclasses import dataclass, replace
from itertools import product

from common import (ACTIVATE, DISTANCE, END, LONG, PRIMARY, STOP, TICK, index_of,
                    load_oracle, load_tick_bars, session_date)

STOP_NAME, CATCHUP, SESSION_CLOSE = "Stop loss", "TrailCatchup", "Exit on session close"


@dataclass(frozen=True)
class ExitReading:
    base: str = "fill"
    watermark: str = "extreme"
    activation: str = "extreme"
    catchup: str = "at or beyond"
    priority: str = "market"
    trailing: bool = True
    flatten: bool = False

    def label(self):
        return (f"{self.base}, trail {self.trailing}, watermark {self.watermark}, "
                f"activate {self.activation}, catchup {self.catchup}, "
                f"priority {self.priority}, flatten {self.flatten}")


@dataclass
class Position:
    index: int
    side: int
    fill: float
    stop: float
    favorable: float
    active: bool = False
    market_exit: str = ""


@dataclass(frozen=True)
class Exit:
    bar: int
    price: float
    name: str


def open_position(signals, i, side, fill, reading):
    base = fill if reading.base == "fill" else signals[i - 1].close
    return Position(i, side, fill, base - side * STOP * TICK, fill)


def step(bars, i, pos, reading, session_last):
    bar = bars[i]
    side = pos.side
    favorable, adverse = (bar.high, bar.low) if side == LONG else (bar.low, bar.high)

    if pos.market_exit and reading.priority == "market":
        return Exit(i, bar.open, pos.market_exit)
    if side * (bar.open - pos.stop) <= 0:
        return Exit(i, bar.open, STOP_NAME)
    if pos.market_exit:
        return Exit(i, bar.open, pos.market_exit)
    if side * (adverse - pos.stop) <= 0:
        return Exit(i, pos.stop, STOP_NAME)
    if i in session_last:
        return Exit(i, bar.close, SESSION_CLOSE)
    if reading.flatten and bar.time.time() >= END:
        pos.market_exit = "Window exit"
        return None
    if not reading.trailing:
        return None

    new_measurement = favorable if reading.watermark == "extreme" else bar.close
    if side * (new_measurement - pos.favorable) > 0:
        pos.favorable = new_measurement
    activation_price = favorable if reading.activation == "extreme" else bar.close
    if side * (activation_price - pos.fill) >= ACTIVATE * TICK:
        pos.active = True
    if not pos.active:
        return None

    proposed = pos.favorable - side * DISTANCE * TICK
    if side * (proposed - pos.stop) > 0:
        invalid = side * (proposed - bar.close)
        catchup = ((reading.catchup == "at or beyond" and invalid >= 0)
                   or (reading.catchup == "strictly beyond" and invalid > 0))
        if catchup:
            pos.market_exit = CATCHUP
        else:
            pos.stop = proposed
    return None


def last_bars(bars):
    return {i for i, (bar, next_bar) in enumerate(zip(bars, bars[1:]))
            if session_date(bar.time) != session_date(next_bar.time)} | {len(bars) - 1}


def comparisons(bars, trades, reading):
    idx, session_last = index_of(bars), last_bars(bars)
    outcomes = []
    for trade in trades:
        entry_i = idx.get(trade.et)
        exit_i = idx.get(trade.xt)
        if entry_i is None or exit_i is None:
            continue
        position = open_position(bars, entry_i, trade.side, trade.ep, reading)
        for i in range(entry_i, len(bars)):
            forecast = step(bars, i, position, reading, session_last)
            if forecast is not None:
                break
        outcomes.append((trade, Exit(exit_i, trade.xp, trade.exit_name), forecast))
    return outcomes


def score(outcomes):
    return sum(expected == forecast for _, expected, forecast in outcomes)


def readings():
    base = ExitReading()
    yield from (replace(base, base=price, watermark=watermark, activation=activation, catchup=catchup)
                for price, watermark, activation, catchup in product(
                    ("fill", "signal"), ("extreme", "close"), ("extreme", "close"),
                    ("at or beyond", "strictly beyond", "off")))
    yield replace(base, priority="stop")
    yield replace(base, trailing=False)
    yield replace(base, base="signal", trailing=False)
    yield replace(base, flatten=True)


def main():
    bars, trades = load_tick_bars(), load_oracle(PRIMARY)
    print("Each row: exact conditional exit / mapped entries, exact price, bar, name")
    findings = []
    for reading in readings():
        outcomes = comparisons(bars, trades, reading)
        scores = (
            score(outcomes), sum(p.price == e.price for _, e, p in outcomes),
            sum(p.bar == e.bar for _, e, p in outcomes), sum(p.name == e.name for _, e, p in outcomes),
        )
        findings.append((scores[0], reading, outcomes))
        print(f"{reading.label():115} {scores[0]:2}/{len(outcomes)}, {scores[1]:2}, {scores[2]:2}, {scores[3]:2}")
    _, best, outcomes = max(findings, key=lambda row: row[0])
    print(f"\nFirst-pass selection: {best.label()}")
    print("Exact by exit name:", dict(Counter(t.exit_name for t, e, p in outcomes if e == p)))
    print("id expected time/price/name -> forecast time/price/name")
    for trade, expected, forecast in outcomes:
        print(f"{trade.n:2} {bars[expected.bar].time} {expected.price:8.2f} {expected.name:<12} -> "
              f"{bars[forecast.bar].time} {forecast.price:8.2f} {forecast.name:<12} "
              f"{'exact' if expected == forecast else 'DIFF'}")


if __name__ == "__main__":
    main()
