"""Conditional entry, conditional bracket and independent replay of fixed readings.

No parameter fitting. See Readings.md. Price arrays are in ticks to keep all
comparisons exact. Oracle history is used only in the conditional tests.
"""
import csv
import datetime as dt
import itertools
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple

from characterize import DATA, ORACLES, read_trades, session

FIRST = dt.datetime(2023, 1, 1)
KEY_FIRST = dt.datetime(2025, 11, 1)
STOP, TARGET = 40, 80
MAX_TRADES, DAILY_LIMIT, WINS = 20, 1000, 3
PFE_PERIOD, PFE_SMOOTH = 14, 10
MIN_BARS, WARMUP = 20, 300
TICK, POINT = 0.25, 20
STOP_NAME, TARGET_NAME = 'Stop loss', 'Profit target'
CLOSE_NAME, REVERSE_NAME = 'Exit on session close', 'Close position'
OUT = Path(__file__).resolve().parent
WINDOWS = [('doc', 88, None), ('30m', 30, FIRST), ('60m', 60, FIRST), ('key', 88, KEY_FIRST)]


class Bar(NamedTuple):
    stamp: dt.datetime
    open: int
    high: int
    low: int
    close: int
    volume: int
    last: bool


class Trade(NamedTuple):
    entry: dt.datetime
    exit: dt.datetime
    side: int
    entry_price: int
    exit_price: int
    exit_name: str
    pnl: float


def ticks(price, tick_size=TICK):
    return round(float(price) / tick_size)


def read_minutes(path=DATA, tick_size=TICK):
    data = defaultdict(list)
    with path.open() as handle:
        reader = csv.reader(handle)
        next(reader)
        for row in reader:
            stamp = dt.datetime.fromisoformat(row[0])
            data[session(stamp)].append((stamp, *(ticks(value, tick_size) for value in row[1:5]), int(row[5])))
    return data


def build_bars(data, period, end_model='observed', first=None):
    bars = []
    for day, rows in data.items():
        if first and day < first.date():
            continue
        anchor = dt.datetime.combine(day - dt.timedelta(days=1), dt.time(17))
        regular_end = dt.datetime.combine(day, dt.time(16))
        observed = rows[-1][0]
        early = observed.hour < 15 and (end_model != 'aligned' or observed.minute % 15 == 0)
        end = observed if early and end_model != 'regular' else regular_end
        if early and end_model == 'observed+minute':
            end += dt.timedelta(minutes=1)
        buckets = {}
        for stamp, op, hi, lo, cl, vol in rows:
            minutes = (stamp - anchor) // dt.timedelta(minutes=1)
            slot = (minutes + period - 1) // period
            label = min(anchor + dt.timedelta(minutes=slot * period), end)
            if label not in buckets:
                buckets[label] = [op, hi, lo, cl, vol]
            else:
                bucket = buckets[label]
                bucket[1] = max(bucket[1], hi)
                bucket[2] = min(bucket[2], lo)
                bucket[3] = cl
                bucket[4] += vol
        last_label = max(buckets)
        bars.extend(Bar(label, *value, label == last_label) for label, value in buckets.items())
    return bars


def trades_for(name, tick_size=TICK):
    return [Trade(dt.datetime.fromisoformat(r[6]), dt.datetime.fromisoformat(r[7]),
                  1 if r[2] == 'Long' else -1, ticks(r[4], tick_size), ticks(r[5], tick_size), r[9],
                  round(float(r[10]), 2))
            for r in read_trades(ORACLES[name])]


def pfe(bars, seed='nt', direction='slope', tick_size=TICK):
    lengths = [1.0]
    total, smooth = 1.0, 0.0
    alpha = 2.0 / (1 + PFE_SMOOTH)
    signals = [0]
    for i in range(1, len(bars)):
        close, previous = bars[i].close * tick_size, bars[i-1].close * tick_size
        lengths.append(math.sqrt((close - previous) ** 2 + 1))
        total += lengths[-1]
        if i < PFE_PERIOD:
            signals.append(-1)
            continue
        total -= lengths[i - PFE_PERIOD]
        delta = close - bars[i - PFE_PERIOD].close * tick_size
        raw = (-1 if delta < 0 else 1) * math.sqrt(delta ** 2 + PFE_PERIOD ** 2) / total
        last = smooth
        smooth = raw if i == PFE_PERIOD and seed == 'raw' else alpha * raw + (1 - alpha) * smooth
        signals.append(1 if (smooth > 0 if direction == 'sign' else smooth > last) else -1)
    if direction == 'turn':
        return [0] + [s if s != prev else 0 for prev, s in zip(signals, signals[1:])]
    return signals


def period_of(stamp, boundary='half-open'):
    minute = stamp.hour * 60 + stamp.minute
    if boundary == 'right-closed':
        minute -= 1
    if minute < 2 * 60 or minute >= 16 * 60:
        return 0
    if minute < 4 * 60:
        return 1
    if minute < 8 * 60 + 30:
        return 2
    if minute < 10 * 60:
        return 3
    if minute < 12 * 60:
        return 4
    if minute < 14 * 60:
        return 5
    return 6


def allowed(stamp, side, boundary='half-open'):
    phase = period_of(stamp, boundary)
    return phase != 0 and (phase in (3, 4) or (phase in (1, 5)) == (side == 1))


class EntryRule(NamedTuple):
    name: str
    pause: str = 'none'
    reversal: bool = True
    daily: str = 'realized'
    boundary: str = 'half-open'
    signal: str = 'slope'
    after_fill: bool = True
    clock: str = 'signal'
    reverse_gate: str = 'none'


ENTRY_RULES = [
    EntryRule('E1 slope, reversal, realized gates'),
    EntryRule('E2 documented pause on all daily closes', pause='all'),
    EntryRule('E3 pause counts only trades observable open at a bar close', pause='held'),
    EntryRule('E4 pause resets at published window change', pause='phase'),
    EntryRule('E5 pause counts streak starting with next bar', pause='delayed'),
    EntryRule('E6 flat-only entries', reversal=False),
    EntryRule('E7 no realized daily loss gate', daily='no-loss'),
    EntryRule('E8 no daily trade cap', daily='no-cap'),
    EntryRule('E9 right-closed windows', boundary='right-closed'),
    EntryRule('E10 PFE sign', signal='sign'),
    EntryRule('E11 PFE slope turns', signal='turn'),
    EntryRule('E12 wait one bar after bracket exit', after_fill=False),
    EntryRule('E13 apply window to fill bar', clock='fill'),
    EntryRule('E14 strict breach of daily limit', daily='strict-loss'),
    EntryRule('E15 pause for only the next signal bar', pause='one-bar'),
    EntryRule('E16 win pause checks brackets only on later bars, plus other closes', pause='held-or-market'),
]


class EntryState:
    def __init__(self, rule):
        self.rule = rule
        self.day = None
        self.phase = None
        self.count = 0
        self.pnl = 0
        self.streak = 0
        self.reverse_block = 0
        self.reverse_slope = 0
        self.flat_block = False

    def advance(self, stamp):
        phase = period_of(stamp)
        if stamp.date() != self.day:
            self.day = stamp.date()
            self.count = 0
            self.pnl = 0
            self.streak = 0
            self.reverse_block = 0
            self.reverse_slope = 0
            self.flat_block = False
        if self.rule.pause == 'phase' and phase != self.phase:
            self.streak = 0
        self.phase = phase

    def closed(self, trade):
        self.pnl += trade.pnl
        if self.rule.pause == 'held' and (trade.entry == trade.exit or trade.exit_name in (REVERSE_NAME, CLOSE_NAME)):
            return
        if self.rule.pause == 'held-or-market' and trade.entry == trade.exit and trade.exit_name in (STOP_NAME, TARGET_NAME):
            return
        self.streak = self.streak + 1 if trade.pnl > 0 else 0

    def reason(self):
        if self.rule.daily != 'no-cap' and self.count >= MAX_TRADES:
            return 'max trades'
        if self.rule.daily != 'no-loss' and (self.pnl < -DAILY_LIMIT or
                (self.pnl == -DAILY_LIMIT and self.rule.daily != 'strict-loss')):
            return 'daily loss'
        if self.rule.pause != 'none' and self.streak >= WINS:
            if self.rule.pause == 'one-bar':
                self.streak = 0
            return 'pause'
        return None

    def closed_group(self, trades, bar, slope):
        if self.rule.reverse_gate == 'none':
            return
        reversal = next((t for t in trades if t.exit_name == REVERSE_NAME), None)
        if reversal is None:
            return
        new_side = -reversal.side
        child = next((t for t in trades if t.side == new_side and t.entry == t.exit), None)
        if child is None:
            return
        if self.rule.reverse_gate != 'any-bracket' and child.exit_name != STOP_NAME:
            return
        gate = self.rule.reverse_gate
        if gate in ('old-target-slope', 'old-target-rejected'):
            extreme = bar.high if reversal.side == 1 else bar.low
            if (extreme - reversal.entry_price) * reversal.side <= TARGET:
                return
        if gate == 'old-target-rejected':
            if not allowed(bar.stamp, slope, self.rule.boundary):
                return
            new_side = slope
        self.reverse_block = new_side
        self.reverse_slope = new_side
        self.flat_block = True

    def order_allowed(self, side):
        gate = self.rule.reverse_gate
        if gate == 'first-signal' and self.flat_block:
            self.flat_block = False
            self.reverse_block = 0
            return False
        if self.reverse_block == side:
            return False
        self.reverse_block = 0
        self.reverse_slope = 0
        return True


def entry_decision(rule, state, bars, signals, i, position, closed_bracket):
    if bars[i].last or not signals[i] or position == signals[i]:
        return 0
    if position and not rule.reversal:
        return 0
    if closed_bracket and not rule.after_fill:
        return 0
    clock = bars[i if rule.clock == 'signal' else i + 1].stamp
    if rule.reverse_gate in ('slope-change', 'old-target-slope') and signals[i] != state.reverse_slope:
        state.reverse_block = 0
        state.reverse_slope = 0
    if not allowed(clock, signals[i], rule.boundary) or state.reason() or not state.order_allowed(signals[i]):
        return 0
    return signals[i]


def conditional_entries(bars, signals, trades, rule, first_i):
    idx = {bar.stamp: i for i, bar in enumerate(bars)}
    starts, ends = {}, {}
    for trade in trades:
        if trade.entry in idx:
            starts[idx[trade.entry]] = trade
        if trade.exit in idx:
            ends.setdefault(idx[trade.exit], []).append(trade)
    state = EntryState(rule)
    position = 0
    previous_start = None
    guesses, details = [], []
    counts = Counter()
    for i in range(len(bars) - 1):
        state.advance(bars[i].stamp)
        for trade in ends.get(i, []):
            if trade.exit_name == REVERSE_NAME:
                state.closed(trade)
                position = 0
        if i in starts:
            state.count += 1
            position = starts[i].side
            previous_start = i
            guesses = []
        bracket = any(t.exit_name in (STOP_NAME, TARGET_NAME) for t in ends.get(i, []))
        ordinary_closes = [t for t in ends.get(i, []) if t.exit_name != REVERSE_NAME]
        for trade in ordinary_closes:
            if rule.pause != 'delayed' or trade.exit_name == CLOSE_NAME:
                state.closed(trade)
            else:
                state.pnl += trade.pnl
            position = 0
        state.closed_group(ends.get(i, []), bars[i], signals[rule.signal][i])
        signal = entry_decision(rule, state, bars, signals[rule.signal], i, position, bracket)
        if signal:
            guesses.append((i+1, signal))
        if rule.pause == 'delayed':
            for trade in ordinary_closes:
                if trade.exit_name != CLOSE_NAME:
                    state.streak = state.streak + 1 if trade.pnl > 0 else 0
        if i + 1 in starts and i >= first_i and previous_start is not None:
            actual = (i+1, starts[i+1].side)
            expected = guesses[0] if guesses else None
            counts['total'] += 1
            if expected == actual:
                counts['exact'] += 1
            else:
                kind = ('absent' if expected is None else 'early' if expected[0] < actual[0] else 'side')
                counts[kind] += 1
                details.append((bars[i+1].stamp, actual[1], bars[expected[0]].stamp if expected else None,
                                expected[1] if expected else None, state.count, state.pnl, state.streak,
                                position, trade_info(ends.get(i, []))))
    return counts, details


def trade_info(trades):
    return [(t.exit_name, t.side, t.pnl) for t in trades]


class ExitRule(NamedTuple):
    name: str
    order: str = 'near-low-tie'
    basis: str = 'fill'
    touch: bool = False
    gap: bool = True
    same_bar: bool = True
    session_price: str = 'close'
    precedence: str = 'reverse'


EXIT_RULES = [
    ExitRule('X1 nearest extreme, low on tie'),
    ExitRule('X2 nearest extreme, high on tie', order='near-high-tie'),
    ExitRule('X3 stop first', order='stop'),
    ExitRule('X4 target first', order='target'),
    ExitRule('X5 high first', order='high'),
    ExitRule('X6 low first', order='low'),
    ExitRule('X7 favorable extreme first on directional candle', order='candle'),
    ExitRule('X8 unfavorable extreme first on directional candle', order='inverse-candle'),
    ExitRule('X9 farthest extreme first', order='far'),
    ExitRule('X10 from signal close', basis='signal'),
    ExitRule('X11 target fills on touch', touch=True),
    ExitRule('X12 no gap improvement or deterioration', gap=False),
    ExitRule('X13 no bracket on fill bar', same_bar=False),
    ExitRule('X14 session close at last bar open', session_price='open'),
    ExitRule('X15 gap stop/target precedes a managed reversal', precedence='gap'),
    ExitRule('X16 closer order level first', order='level'),
]


def bracket(bar, side, base, rule, open_only=False):
    op, hi, lo = side * bar.open, side * (bar.high if side == 1 else bar.low), side * (bar.low if side == 1 else bar.high)
    stop, target = side * base - STOP, side * base + TARGET + (not rule.touch)
    if op <= stop:
        return side * (op if rule.gap else stop), STOP_NAME
    if op >= target:
        return side * (op if rule.gap else target - (not rule.touch)), TARGET_NAME
    if open_only:
        return None
    hit_stop, hit_target = lo <= stop, hi >= target
    if hit_stop and hit_target:
        ordering = rule.order
        if ordering in ('high', 'low'):
            high_first = ordering == 'high'
            hit_target = high_first == (side == 1)
        elif ordering in ('near-low-tie', 'near-high-tie', 'far'):
            above, below = bar.high - bar.open, bar.open - bar.low
            high_first = above < below or (above == below and ordering == 'near-high-tie')
            if ordering == 'far':
                high_first = not high_first
            hit_target = high_first == (side == 1)
        elif ordering in ('candle', 'inverse-candle'):
            high_first = bar.close < bar.open
            if ordering == 'inverse-candle':
                high_first = not high_first
            hit_target = high_first == (side == 1)
        elif ordering == 'level':
            hit_target = target - op < op - stop
        else:
            hit_target = ordering == 'target'
    if hit_target:
        return side * (target - (not rule.touch)), TARGET_NAME
    if hit_stop:
        return side * stop, STOP_NAME
    return None


def exit_on_bar(bars, f, j, side, entry, rule, reverse):
    bar = bars[j]
    base = entry if rule.basis == 'fill' else bars[f-1].close
    if reverse:
        crossed = bracket(bar, side, base, rule, open_only=True) if rule.precedence == 'gap' else None
        return crossed or (bar.open, REVERSE_NAME)
    if j != f or rule.same_bar:
        crossed = bracket(bar, side, base, rule)
        if crossed:
            return crossed
    if bar.last:
        return (bar.close if rule.session_price == 'close' else bar.open), CLOSE_NAME
    return None


def conditional_exits(bars, trades, rule, first_i, signals, entry_rule):
    idx = {bar.stamp: i for i, bar in enumerate(bars)}
    counts = Counter()
    misses = []
    exit_state = EntryState(entry_rule)
    for trade in trades:
        f, x = idx.get(trade.entry), idx.get(trade.exit)
        if f is None or x is None or f < first_i:
            continue
        counts['total'] += 1
        counts['fill'] += bars[f].open == trade.entry_price
        actual = (x, trade.exit_price, trade.exit_name)
        predicted = None
        for j in range(f, len(bars)):
            requested = j > f and entry_decision(entry_rule, exit_state, bars, signals, j-1, trade.side, False)
            result = exit_on_bar(bars, f, j, trade.side, trade.entry_price, rule, requested)
            if result:
                predicted = (j, *result)
                break
        if predicted == actual:
            counts['exact'] += 1
        else:
            counts[trade.exit_name] += 1
            misses.append((trade, predicted,
                           [(bar.stamp, bar.open, bar.high, bar.low, bar.close, bar.last)
                            for bar in bars[f:min(f+3, len(bars))]]))
        if predicted is not None:
            counts['name'] += predicted[2] == actual[2]
            counts['bar'] += predicted[0] == actual[0]
            counts['price'] += predicted[1] == actual[1]
        if trade.exit_name == CLOSE_NAME:
            counts['session exit open'] += bars[x].open == trade.exit_price
            counts['session exit close'] += bars[x].close == trade.exit_price
        if trade.exit_name in (STOP_NAME, TARGET_NAME):
            threshold = (-STOP if trade.exit_name == STOP_NAME else TARGET) * trade.side
            counts['observed bracket price on fill base'] += trade.entry_price + threshold == trade.exit_price
            counts['observed bracket price on signal base'] += bars[f-1].close + threshold == trade.exit_price
    return counts, misses


def pnl_of(side, first, last, dollars_per_tick):
    return (last - first) * side * dollars_per_tick


def simulate(bars, signals, entry_rule, exit_rule, dollars_per_tick=TICK * POINT):
    state = EntryState(entry_rule)
    trades = []
    position = pending = 0
    entry = f = None
    for i, bar in enumerate(bars):
        state.advance(bar.stamp)
        first_closed = len(trades)
        if pending and position:
            result = exit_on_bar(bars, f, i, position, entry, exit_rule, True)
            price, name = result
            trade = Trade(bars[f].stamp, bar.stamp, position, entry, price, name,
                          pnl_of(position, entry, price, dollars_per_tick))
            trades.append(trade)
            state.closed(trade)
            position = 0
        if pending:
            position, entry, f = pending, bar.open, i
            state.count += 1
        closed_bracket = False
        if position:
            result = exit_on_bar(bars, f, i, position, entry, exit_rule, False)
            if result:
                price, name = result
                trade = Trade(bars[f].stamp, bar.stamp, position, entry, price, name,
                              pnl_of(position, entry, price, dollars_per_tick))
                trades.append(trade)
                if entry_rule.pause == 'delayed' and name != CLOSE_NAME:
                    state.pnl += trade.pnl
                else:
                    state.closed(trade)
                position = 0
                closed_bracket = name in (STOP_NAME, TARGET_NAME)
        state.closed_group(trades[first_closed:], bar, signals[entry_rule.signal][i])
        pending = entry_decision(entry_rule, state, bars, signals[entry_rule.signal], i, position, closed_bracket) if MIN_BARS <= i < len(bars)-1 else 0
        if entry_rule.pause == 'delayed' and closed_bracket:
            state.streak = state.streak + 1 if trades[-1].pnl > 0 else 0
    return trades


def score(sim, oracle, first):
    ours = {(t.entry, t.side): t for t in sim if t.entry >= first}
    theirs = {(t.entry, t.side): t for t in oracle if t.entry >= first}
    overlap = ours.keys() & theirs.keys()
    same = sum(ours[k] == theirs[k] for k in overlap)
    return {'sim': len(ours), 'oracle': len(theirs), 'shared': len(overlap), 'identical': same,
            'recall': len(overlap) / len(theirs), 'precision': len(overlap) / len(ours),
            'identical_pct': same / len(theirs), 'net_sim': sum(t.pnl for t in ours.values()),
            'net_oracle': sum(t.pnl for t in theirs.values())}


def alignment(data, period, trades, first):
    print('alignment: entries/exit stamps missing within local dates')
    for model in ('regular', 'observed', 'observed+minute'):
        bars = build_bars(data, period, model, first)
        label = {b.stamp for b in bars}
        local = [t for t in trades if session(t.entry) >= session(bars[0].stamp)]
        missing = Counter(s for t in local for s in (t.entry, t.exit) if s not in label)
        print(model, 'count', len(bars), sum(missing.values()), 'stamps', len(missing),
              [(str(s), n, str(data[session(s)][-1][0]) if session(s) in data else None)
               for s, n in sorted(missing.items())][:35])
    bars = build_bars(data, period, first=first)
    return bars


def main():
    data = read_minutes()
    print('last minute histogram', Counter(stamps[-1][0].time().isoformat() for stamps in data.values()))
    results = {}
    for label, period, first in WINDOWS:
        print('\n', label)
        trades = trades_for(label)
        bars = alignment(data, period, trades, first)
        first_i = MIN_BARS if label == 'key' else WARMUP
        signals = {direction: pfe(bars, direction=direction) for direction in ('slope', 'sign', 'turn')}
        start = bars[first_i+1].stamp
        report = {'start': str(start), 'entries': {}, 'exits': {}, 'simulation': {}}
        for rule in ENTRY_RULES:
            counts, details = conditional_entries(bars, signals, trades, rule, first_i)
            print(rule.name, dict(counts))
            if rule == ENTRY_RULES[0]:
                print('E1 misses first 25', details[:25])
            report['entries'][rule.name] = dict(counts)
        for rule in EXIT_RULES:
            counts, misses = conditional_exits(bars, trades, rule, first_i+1, signals['slope'], ENTRY_RULES[0])
            print(rule.name, dict(counts))
            if rule == EXIT_RULES[0]:
                print('X1 misses first 16', misses[:16])
            report['exits'][rule.name] = dict(counts)
        for ent, ext in itertools.chain(((ent, EXIT_RULES[0]) for ent in ENTRY_RULES),
                                        ((ENTRY_RULES[0], ext) for ext in EXIT_RULES[1:])):
            name = ent.name.split()[0] + '/' + ext.name.split()[0]
            metrics = score(simulate(bars, signals, ent, ext), trades, start)
            print(name, metrics)
            report['simulation'][name] = metrics
        results[label] = report
    (OUT / 'replay.json').write_text(json.dumps(results, indent=2) + '\n')


if __name__ == '__main__':
    main()
