#!/usr/bin/env python3
"""Rebuild ETH bars, measure fixed directional readings, and simulate market orders."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, time, timedelta
from math import sqrt

from census import LIST, read_trades, stamp

DATA = LIST[0].parents[2] / "2026-11-24-replication" / "_data"
FIT = {p.name.rsplit("__", 1)[-1]: p for p in LIST if "__" in p.name}
SYMBOLS = ("NQ", "ES", "YM", "RTY")
POINT_VALUE = {"NQ": 20.0, "ES": 50.0, "YM": 5.0, "RTY": 50.0}
PERIOD_MINUTES = 73
SESSION_OPEN = time(17)
SESSION_CLOSE = time(16)
EARLY_CUTOFF = time(15)
START = time(12, 30)
END = time(16)
BARS_REQUIRED = 20
WARMUP = 300
PFE_PERIOD = 14
PFE_SMOOTH = 10
D_STO_PERIOD = 10
D_STO_SMOOTH = 3
D_STO_MID = 50.0
STO_TOP = 90.0
STO_BOTTOM = 10.0
LINE_PERIOD = 14
CLOSE = "Exit on session close"
REVERSE = "Close position"
SIDE_NAME = {1: "Buy", -1: "Sell short"}


@dataclass
class Bar:
    time: datetime
    session: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int
    last: bool = False


@dataclass(frozen=True)
class Trade:
    entry: datetime
    side: int
    entry_price: float
    exit: datetime
    exit_price: float
    exit_name: str
    entry_name: str
    qty: int
    pnl: float

    def entry_id(self):
        return self.entry, self.side

    def execution(self):
        return (self.entry, self.side, self.entry_price, self.exit, self.exit_price,
                self.exit_name, self.entry_name, self.qty)


def session_of(t):
    day = t.date()
    if t.time() <= SESSION_OPEN:
        day -= timedelta(days=1)
    return datetime.combine(day, SESSION_OPEN)


def load_bars(symbol):
    path = DATA / (symbol + "_1min.csv")
    bars = []
    origin = None
    last_stamp = None
    with path.open(newline="") as file:
        records = csv.reader(file)
        next(records)
        for t, o, h, l, c, v in records:
            t = datetime.fromisoformat(t)
            if last_stamp is None or t.date() != last_stamp.date() or t.hour != last_stamp.hour or t.time() == time(17, 1):
                session = session_of(t)
            if session != origin:
                if origin is not None:
                    finish_session(bars, last_stamp)
                origin = session
            mins = (t - origin) // timedelta(minutes=1)
            elapsed = ((mins + PERIOD_MINUTES - 1) // PERIOD_MINUTES) * PERIOD_MINUTES
            nominal_end = datetime.combine(origin.date() + timedelta(days=1), SESSION_CLOSE)
            label = min(origin + timedelta(minutes=elapsed), nominal_end)
            o, h, l, c, v = float(o), float(h), float(l), float(c), int(v)
            if bars and bars[-1].time == label:
                bar = bars[-1]
                bar.high = max(bar.high, h)
                bar.low = min(bar.low, l)
                bar.close = c
                bar.volume += v
            else:
                bars.append(Bar(label, origin, o, h, l, c, v))
            last_stamp = t
    if bars:
        finish_session(bars, last_stamp)
    return bars


def finish_session(bars, last_stamp):
    # The minute file may fall short of the full close by 1 minute at its endpoint.
    # Equity-index early-close days have a last print before 15:00.
    if last_stamp.time() < EARLY_CUTOFF:
        bars[-1].time = last_stamp
    bars[-1].last = True


def oracle_path(path):
    return [Trade(stamp(r[6]), 1 if r[2] == "Long" else -1, float(r[4]), stamp(r[7]),
                  float(r[5]), r[9], r[8], int(r[3]), float(r[10]))
            for r in read_trades(path / "trades.csv")]


def oracle(symbol):
    return oracle_path(LIST[0] if symbol == "NQ" else FIT[symbol])


def sign(value):
    return (value > 0) - (value < 0)


def ema(values, period):
    alpha = 2.0 / (period + 1)
    result = []
    for value in values:
        result.append(alpha * value + (1 - alpha) * result[-1] if result else value)
    return result


def raw_pfe(closes):
    steps = [1] + [sqrt((b - a) ** 2 + 1) for a, b in zip(closes, closes[1:])]
    divisor = 0.0
    output = []
    for i, step in enumerate(steps):
        divisor = step + divisor
        if i < PFE_PERIOD:
            output.append(0.0)
        else:
            divisor -= steps[i - PFE_PERIOD]
            change = closes[i] - closes[i - PFE_PERIOD]
            output.append((-1 if change < 0 else 1) * sqrt(change ** 2 + PFE_PERIOD ** 2) / divisor)
    return output


def stochastic(values, highs, lows):
    result = []
    for i, value in enumerate(values):
        start = max(0, i - D_STO_PERIOD + 1)
        low = min(lows[start:i + 1])
        high = max(highs[start:i + 1])
        if abs(high - low) <= 1e-12:  # ApproxCompare(0) in archived DoubleStochastics.
            result.append(result[-1] if i else D_STO_MID)
        else:
            result.append(min(100.0, max(0.0, 100.0 * (value - low) / (high - low))))
    return result


def double_stochastic(values, highs, lows):
    first = ema(stochastic(values, highs, lows), D_STO_SMOOTH)
    return ema(stochastic(first, first, first), D_STO_SMOOTH)


def readings(bars):
    closes = [b.close for b in bars]
    pfe = ema(raw_pfe(closes), PFE_SMOOTH)
    ds_pfe = double_stochastic(pfe, pfe, pfe)
    ds_price = double_stochastic(closes, [b.high for b in bars], [b.low for b in bars])
    names = ("body", "close-step", "session", "momentum14", "pfe-rise", "pfe-zero",
             "dsto6-open", "dsto6-latch", "dsto-pfe-mid", "dsto-price-mid",
             "lin-cross", "lin-state", "lin-slope")
    result = {name: [] for name in names}
    session_open = bars[0].open
    latch = previous_line = 0
    for i, b in enumerate(bars):
        if i == 0 or bars[i - 1].session != b.session:
            session_open = b.open
        dsto = 0
        if i:
            if ds_pfe[i] >= STO_TOP and ds_price[i] > ds_price[i - 1]:
                dsto = 1
            elif ds_pfe[i] <= STO_BOTTOM and ds_price[i] <= ds_price[i - 1]:
                dsto = -1
        latch = dsto or latch
        tail = bars[max(0, i - LINE_PERIOD + 1):i + 1]
        n = len(tail)
        mean = sum(bb.close for bb in tail) / n
        center = (n - 1) / 2
        ss = sum((j - center) ** 2 for j in range(n))
        slope = sum((j - center) * (bb.close - mean) for j, bb in enumerate(tail)) / ss if ss else 0
        line = mean + slope * center
        total_volume = sum(bb.volume for bb in tail)
        vwma = sum(bb.close * bb.volume for bb in tail) / total_volume if total_volume else mean
        line_state = sign(line - vwma)
        for name, value in zip(names, (
            sign(b.close - b.open), sign(b.close - closes[i - 1]) if i else 0,
            sign(b.close - session_open), sign(b.close - closes[i - PFE_PERIOD]) if i >= PFE_PERIOD else 0,
            1 if i and pfe[i] > pfe[i - 1] else -1, sign(pfe[i]),
            dsto, latch, sign(ds_pfe[i] - D_STO_MID), sign(ds_price[i] - D_STO_MID),
            line_state if line_state != previous_line else 0, line_state, sign(slope),
        )):
            result[name].append(value)
        previous_line = line_state
    return result


def eligible(t):
    return START <= t.time() < END


def next_entry(bars, direction, by_time, prior):
    if prior.exit_name == CLOSE:
        start, live_side = by_time[prior.exit] + 1, 0
    else:
        start, live_side = by_time[prior.entry], prior.side
    for j in range(start, len(bars) - 1):
        bar = bars[j]
        if bar.last:
            live_side = 0
        elif eligible(bar.time) and direction[j] and direction[j] != live_side:
            return bars[j + 1].time, direction[j]
    return None


def simulate(bars, direction, symbol):
    trades = []
    pending = 0
    pos = None

    def record(bar, price, label):
        entry, side, entry_price = pos
        pnl = round((price - entry_price) * side * POINT_VALUE[symbol], 8)
        trades.append(Trade(entry, side, entry_price, bar.time, price, label,
                            SIDE_NAME[side], 1, pnl))

    for j, bar in enumerate(bars):
        if pending:
            if pos:
                record(bar, bar.open, REVERSE)
            pos = (bar.time, pending, bar.open)
            pending = 0
        if j >= BARS_REQUIRED and not bar.last and eligible(bar.time):
            desired = direction[j]
            if desired and (pos is None or pos[1] != desired):
                pending = desired
        if pos and bar.last:
            record(bar, bar.close, CLOSE)
            pos = None
    return trades


def conditional(bars, direction, actual, by_time):
    first_hit = reversals = quiet = false_reversal = 0
    first_total = reversal_total = quiet_total = no_timing = 0
    first_in_session = {}
    for i, b in enumerate(bars):
        first_in_session.setdefault(b.session, i)
    last = {b.session: i for i, b in enumerate(bars)}
    for t in actual:
        i = by_time[t.entry]
        if bars[i].last:
            continue
        first_total += 1
        session = bars[i].session
        first = next((j for j in range(first_in_session[session], last[session])
                      if eligible(bars[j].time)), None)
        # Start the first-entry prediction flat after the previous session close.
        # There are no earlier eligible signals on the regular grid.
        if first != i - 1:
            no_timing += 1
        first_hit += first == i - 1 and direction[i - 1] == t.side
        x = by_time[t.exit]
        next_side = direction[x - 1]
        predicts_reversal = eligible(bars[x - 1].time) and next_side == -t.side
        if t.exit_name == REVERSE:
            reversal_total += 1
            reversals += predicts_reversal
        else:
            quiet_total += 1
            quiet += not predicts_reversal
            false_reversal += predicts_reversal
    return first_hit, first_total, reversals, reversal_total, quiet, quiet_total, false_reversal, no_timing


def compare(sim, actual):
    o = {t.entry_id(): t for t in actual}
    s = {t.entry_id(): t for t in sim}
    shared = o.keys() & s.keys()
    ident = sum(s[k].execution() == o[k].execution() for k in shared)
    return len(sim), len(shared), ident, sum(t.pnl for t in sim)


def evaluate(symbol):
    bars = load_bars(symbol)
    by_time = {b.time: i for i, b in enumerate(bars)}
    all_t = oracle(symbol)
    first, last = bars[WARMUP].time, bars[-1].time
    window = [t for t in all_t if first <= t.entry <= last]
    actual = [t for t in window if t.entry in by_time and t.exit in by_time]
    days = defaultdict(list)
    for t in actual:
        days[t.entry.date()].append(t)
    market = [t.entry_price == bars[by_time[t.entry]].open for t in actual]
    prev_close = [t.entry_price == bars[by_time[t.entry] - 1].close for t in actual]
    other = [(t.exit_name, t.exit_price == (bars[by_time[t.exit]].open if t.exit_name == REVERSE
                                           else bars[by_time[t.exit]].close)) for t in actual]
    no_rev_exacts = sum(xs == CLOSE and ok for xs, ok in other)
    eligible_next = {b.time for i, b in enumerate(bars) if i > WARMUP and
                     bars[i - 1].session == b.session and eligible(bars[i - 1].time)}
    clock_gate = sum(t.entry in eligible_next for t in actual)
    fill_clock = sum(eligible(t.entry) for t in actual)
    opportunities = [b for b in bars if first <= b.time and b.last and b.time.time() == SESSION_CLOSE]
    missing = [b.time.isoformat() for b in opportunities if b.time.date() not in days]
    print(f"{symbol}: {len(bars)} bars, {first} .. {last}; {len(actual)}/{len(window)} rows matched both stamps,"
          f" {len(days)} traded days, oracle net {sum(t.pnl for t in actual):.2f}")
    print(f"  Session close times: {Counter(b.time.strftime('%H:%M') for b in bars if b.last)}")
    print(f"  16:00 bar label on date without a scored trade: {missing}")
    print(f"  Signal-clock gate {clock_gate}/{len(actual)}, fill-clock gate {fill_clock}/{len(actual)}")
    print(f"  Entry open {sum(market)}/{len(actual)}, prior close {sum(prev_close)}/{len(actual)}")
    print(f"  Exit matches on given names, next open or last close: {Counter(other)};"
          f" hold-to-close {no_rev_exacts}/{len(actual)}")
    print("  Sim columns: trades, signed entry matches, identical execution tuples, net before costs")
    print("  Entry columns: first side+time, reversals exact, no-reversal exact, false reversals, timing-only misses")
    pairs = list(zip(actual, actual[1:]))
    for name, direction in readings(bars).items():
        sim = [t for t in simulate(bars, direction, symbol) if first <= t.entry <= last]
        fh, ft, rh, rt, qh, qt, fp, tm = conditional(bars, direction, actual, by_time)
        sim_n, shared, ident, pnl = compare(sim, actual)
        conditional_exit = sum(
            t.exit_price == (bars[by_time[t.exit]].open if t.exit_name == REVERSE
                             else bars[by_time[t.exit]].close)
            and (bars[by_time[t.entry]].last or
                 (direction[by_time[t.exit] - 1] == -t.side) == (t.exit_name == REVERSE))
            for t in actual
        )
        sequential = sum(next_entry(bars, direction, by_time, a) == b.entry_id() for a, b in pairs)
        print(f"  {name:16s} entry {fh}/{ft} {rh}/{rt} {qh}/{qt} {fp} {tm};"
              f" next entry {sequential}/{len(pairs)};"
              f" conditional exit {conditional_exit}/{len(actual)};"
              f" sim {sim_n} {shared} {ident} {pnl:.2f}")
    print("  Fill discrepancies (entry):", [(str(t.entry), t.entry_price, bars[by_time[t.entry]].open)
                                          for t, ok in zip(actual, market) if not ok][:20])
    print("  Fill discrepancies (exit):", [(str(t.exit), t.exit_name, t.exit_price,
                                          bars[by_time[t.exit]].open if t.exit_name == REVERSE
                                          else bars[by_time[t.exit]].close)
                                         for t, item in zip(actual, other) if not item[1]][:20])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("symbols", nargs="*", default=SYMBOLS, choices=SYMBOLS)
    for instrument in parser.parse_args().symbols:
        evaluate(instrument)
