#!/usr/bin/env python3
"""Independent fixed-reading tests, using only the open Strategy 3 rule and panel."""
import csv
import json
import math
from bisect import bisect_left
from collections import Counter
from dataclasses import dataclass, replace
from datetime import date, datetime, time, timedelta
from pathlib import Path

from census import ORACLES, counts, load_trades

DATA = Path('/mnt/data/ats-strategies-backtests/2026-11-24-replication/_data/NQ_1min.csv')
HERE = Path(__file__).resolve().parent
WARMUP = 300  # Comparable with the Strategy120a study. Drop 300 bars from the local history.
PFE_PERIOD = 14  # Strategy3.cs:62 and July parameter panel
PFE_SMOOTH = 10
BARS_REQUIRED = 20
START = time(1)
END = time(1, 30)
SESSION_OPEN = time(17)
SESSION_CLOSE = time(16)
WINDOWS = {
    'doc5': (date(2019, 1, 1), date(2026, 11, 13)),
    'cmp30': (date(2023, 1, 1), date(2026, 11, 13)),
    'cmp60': (date(2023, 1, 1), date(2026, 11, 13)),
    'key5': (date(2025, 11, 1), date(2026, 11, 13)),
}
SESSION_EXIT = 'Exit on session close'
REVERSAL_EXIT = 'Close position'
# NT's default managed exit names when calling ExitLong()/ExitShort() unlabelled.
WINDOW_EXIT = {1: 'Exit long', -1: 'Exit short'}
POINT_VALUE = 20
QTY = 1
DAY = timedelta(days=1)
# The archived 120a analysis records scheduled closes on the CME quarter-hour
# grid, including 12:15 and 08:30. This is a bar-label reading, not a trade setting.
TEMPLATE_CLOSE_GRID = 15


@dataclass
class Bar:
    stamp: datetime
    session: date
    o: float
    h: float
    l: float
    c: float
    is_last: bool = False

    def extend(self, high, low, close):
        self.h = max(self.h, high)
        self.l = min(self.l, low)
        self.c = close


@dataclass(frozen=True)
class Reading:
    id: str
    description: str
    start_inclusive: bool = True
    end_inclusive: bool = False
    flatten: str = ''
    feb_matrix: bool = False
    strict_falling: bool = False


READINGS = (
    Reading('A', 'Open PFE slope, half-open July entry and reversal gate, session-close exit'),
    Reading('B', 'A with inclusive end', end_inclusive=True),
    Reading('C', 'A with exclusive start', start_inclusive=False),
    Reading('D', 'Open W4 wrapper with panel times: explicit exit on first out-of-window evaluation',
            flatten='outside'),
    Reading('E', 'A plus flatten for fill in the first bar ending at or after EndTime',
            flatten='before_end'),
    Reading('F', 'A intersected with the February published session matrix',
            feb_matrix=True),
    Reading('G', 'A with strict falling required for shorts', strict_falling=True),
)


@dataclass
class Fill:
    index: int
    stamp: datetime
    price: float
    side: int
    name: str


@dataclass
class RoundTrip:
    ent: Fill
    ex: Fill
    quantity: int
    pnl: float
    mae: float
    mfe: float

    @property
    def entry_id(self):
        return (self.ent.stamp, self.ent.side)


def session_day(stamp):
    return stamp.date() + DAY if stamp.time() > SESSION_OPEN else stamp.date()


def bucket_end(opening, stamp, period):
    offset = int((stamp - opening).total_seconds()) // 60
    return opening + timedelta(minutes=((offset + period - 1) // period) * period)


def load_bars(periods):
    """Aggregate end-labelled minutes, anchored to 17:00, capped at early ends."""
    out = {p: [] for p in periods}

    def emit(rows):
        session = session_day(rows[0][0])
        opening = datetime.combine(session - DAY, SESSION_OPEN)
        final_minute = rows[-1][0]
        # Like the reference 120a harness, recognize the shortened terminal bar from
        # the file for early closes. Treat a missing minute near 16:00 as missing data.
        early = final_minute.time() < time(15)
        close = final_minute if early else datetime.combine(session, SESSION_CLOSE)
        for p, bars in out.items():
            prior = None
            first = len(bars)
            for stamp, o, h, l, c in rows:
                if stamp <= opening or stamp > close:
                    continue
                label = min(bucket_end(opening, stamp, p), close)
                if label != prior:
                    bars.append(Bar(label, session, o, h, l, c))
                    prior = label
                else:
                    bars[-1].extend(h, l, c)
            if len(bars) > first:
                bars[-1].is_last = True

    rows = []
    with DATA.open(newline='') as file:
        reader = csv.reader(file)
        next(reader)  # Minute file has a header. Trade exports do not.
        for row in reader:
            stamp = datetime.fromisoformat(row[0])
            if rows and session_day(rows[0][0]) != session_day(stamp):
                emit(rows)
                rows = []
            rows.append((stamp, *map(float, row[1:5])))
    if rows:
        emit(rows)
    for bars in out.values():
        assert all(a.stamp < b.stamp for a, b in zip(bars, bars[1:]))
    return out


def quarter_hour_caps(bars, minutes):
    """Keep observed early closes on the template grid; bucket off-grid data outages."""
    result = list(bars)
    changes = []
    for i, bar in enumerate(result):
        if not bar.is_last or bar.stamp.time() >= time(15) or bar.stamp.minute % TEMPLATE_CLOSE_GRID == 0:
            continue
        opening = datetime.combine(bar.session - DAY, SESSION_OPEN)
        label = bucket_end(opening, bar.stamp, minutes)
        if label != bar.stamp:
            changes.append((bar.stamp.isoformat(' '), label.isoformat(' ')))
            result[i] = replace(bar, stamp=label)
    print(f'  off-grid terminal label changes ({minutes}m): {changes}')
    return result


def pfe_values(bars):
    """@PFE.cs:64-81 with @EMA.cs:54-61, using consecutive closes."""
    series = []
    steps = []
    path = 0.0
    ema = 0.0
    alpha = 2.0 / (1 + PFE_SMOOTH)
    for i, bar in enumerate(bars):
        change = bars[i - 1].c - bar.c if i else 0.0
        step = math.sqrt(change ** 2 + 1)
        steps.append(step)
        path += step
        if i >= PFE_PERIOD:
            path -= steps[i - PFE_PERIOD]
            difference = bar.c - bars[i - PFE_PERIOD].c
            raw = (-1 if difference < 0 else 1) * math.sqrt(difference ** 2 + PFE_PERIOD ** 2) / path
            ema = raw * alpha + ema * (1 - alpha)
        series.append(ema)
    return series


def in_window(clock, reading):
    after_start = clock >= START if reading.start_inclusive else clock > START
    before_end = clock <= END if reading.end_inclusive else clock < END
    return after_start and before_end


def desired_side(value, previous, reading):
    if value > previous:
        return 1
    if value < previous or not reading.strict_falling:
        return -1
    return 0


def decisions(bars, pfe, reading):
    sides = []
    flatten = []
    for i, bar in enumerate(bars):
        clock = bar.stamp.time()
        eligible = in_window(clock, reading) and not reading.feb_matrix  # February blocks 18:00–02:00.
        has_bars = i >= BARS_REQUIRED
        sides.append(desired_side(pfe[i], pfe[i - 1], reading) if eligible and has_bars else 0)
        fills_at_boundary = (i + 1 < len(bars) and bars[i + 1].session == bar.session
                             and clock < END <= bars[i + 1].stamp.time())
        flatten.append((reading.flatten == 'outside' and not in_window(clock, reading))
                       or (reading.flatten == 'before_end' and fills_at_boundary))
    return sides, flatten


def entry_fill(bars, index, side):
    bar = bars[index]
    return Fill(index, bar.stamp, bar.o, side, 'L' if side == 1 else 'S')


def close_fill(bars, index, side, name):
    bar = bars[index]
    price = bar.c if name == SESSION_EXIT else bar.o
    return Fill(index, bar.stamp, price, side, name)


def make_trade(bars, ent, ex):
    # A reversal exits at the fill bar's open, so its post-open high and low
    # belong to the new position. A session exit is at the final bar's close.
    end = ex.index + (ex.name == SESSION_EXIT)
    highs = (b.h for b in bars[ent.index:end])
    lows = (b.l for b in bars[ent.index:end])
    high = max(ent.price, ex.price, max(highs, default=ent.price))
    low = min(ent.price, ex.price, min(lows, default=ent.price))
    mae, mfe = ((ent.price - low, high - ent.price) if ent.side == 1
                else (high - ent.price, ent.price - low))
    return RoundTrip(ent, ex, QTY, ent.side * (ex.price - ent.price) * QTY * POINT_VALUE,
                     mae * QTY * POINT_VALUE, mfe * QTY * POINT_VALUE)


def simulate(bars, sides, flatten):
    pending = None
    position = None
    result = []
    for i, bar in enumerate(bars):
        if pending is not None:
            side, label = pending
            pending = None
            if position is not None:
                result.append(make_trade(bars, position, close_fill(bars, i, position.side, label)))
                position = None
            if side:
                position = entry_fill(bars, i, side)
        if bar.is_last:
            if position is not None:
                result.append(make_trade(bars, position, close_fill(bars, i, position.side, SESSION_EXIT)))
                position = None
        elif flatten[i]:
            if position is not None:
                pending = (0, WINDOW_EXIT[position.side])
        elif sides[i] and (position is None or sides[i] != position.side):
            pending = (sides[i], REVERSAL_EXIT)
    return result


def next_entry(bars, stamps, sides, flatten, last, index):
    """Condition on a keyed trade exit, including the order that caused any reversal."""
    exited_at = index.get(last.exit)
    if exited_at is None:
        if last.xs != SESSION_EXIT:
            return None
        # The oracle already says this position closed. A local session-label
        # difference cannot erase that observed flat starting state.
        exited_at = bisect_left(stamps, last.exit)
    # At the old position's reversal fill, infer what the model would have
    # ordered at the preceding close, without requiring it to predict this trade's entry.
    if last.xs == REVERSAL_EXIT:
        before = exited_at - 1
        if before >= 0 and not flatten[before] and sides[before] == -last.side:
            return entry_fill(bars, exited_at, sides[before])
    for i in range(exited_at, len(bars) - 1):
        if not bars[i].is_last and sides[i] and not flatten[i]:
            return entry_fill(bars, i + 1, sides[i])
    return None


def exit_on_entry(bars, sides, flatten, entry_index, side):
    for i in range(entry_index, len(bars)):
        if bars[i].is_last:
            return close_fill(bars, i, side, SESSION_EXIT)
        if flatten[i]:
            return close_fill(bars, i + 1, side, WINDOW_EXIT[side])
        if sides[i] == -side:
            return close_fill(bars, i + 1, side, REVERSAL_EXIT)
    return None


def same_exit(predicted, trade):
    return (predicted is not None and predicted.stamp == trade.exit
            and predicted.name == trade.xs and predicted.price == trade.xp)


def trade_match(sim, oracle):
    return (sim.ent.stamp == oracle.entry and sim.ent.side == oracle.side and sim.ent.name == oracle.es
            and sim.ent.price == oracle.ep and sim.quantity == oracle.quantity and sim.pnl == oracle.pnl
            and same_exit(sim.ex, oracle))


def evaluate(bars, pfe, oracle, bounds, reading, label=None):
    stamps = [b.stamp for b in bars]
    index = {stamp: i for i, stamp in enumerate(stamps)}
    sides, flatten = decisions(bars, pfe, reading)
    start, end = bounds

    def in_scope(stamp):
        return start <= stamp.date() <= end

    target = [t for t in oracle if in_scope(t.entry)]
    sim = [t for t in simulate(bars, sides, flatten) if in_scope(t.ent.stamp)]
    s_entries = {t.entry_id: t for t in sim}
    o_entries = {t.entry_id: t for t in target}
    common = sorted(s_entries.keys() & o_entries.keys())
    entry_prediction = [(t, next_entry(bars, stamps, sides, flatten, prev, index))
                        for prev, t in zip(oracle, oracle[1:])
                        if in_scope(t.entry) and in_scope(prev.entry)]
    exit_prediction = [(t, exit_on_entry(bars, sides, flatten, index[t.entry], t.side)
                        if t.entry in index else None) for t in target]
    conditional_matches = [(t, f) for t, f in entry_prediction
                           if f is not None and f.stamp == t.entry and f.side == t.side]
    exit_matches = [(t, f) for t, f in exit_prediction if same_exit(f, t)]
    identical = [k for k in common if trade_match(s_entries[k], o_entries[k])]
    excursion_match = [k for k in identical if (s_entries[k].mae, s_entries[k].mfe)
                       == (o_entries[k].mae, o_entries[k].mfe)]
    summary = {
        'oracle_trades': len(target),
        'sim_trades': len(sim),
        'conditional_entry_exact': f'{len(conditional_matches)}/{len(entry_prediction)}',
        'conditional_entry_time': f'{sum(f is not None and f.stamp == t.entry for t, f in entry_prediction)}/{len(entry_prediction)}',
        'entry_open_exact': f'{sum(t.entry in index and bars[index[t.entry]].o == t.ep for t in target)}/{len(target)}',
        'exit_model_exact': f'{len(exit_matches)}/{len(target)}',
        'exit_model_name_and_time': f'{sum(f is not None and f.stamp == t.exit and f.name == t.xs for t, f in exit_prediction)}/{len(target)}',
        'reversal_exit_exact': f'{sum(t.xs == REVERSAL_EXIT for t, _ in exit_matches)}/{sum(t.xs == REVERSAL_EXIT for t in target)}',
        'session_exit_exact': f'{sum(t.xs == SESSION_EXIT for t, _ in exit_matches)}/{sum(t.xs == SESSION_EXIT for t in target)}',
        'shared': len(common),
        'identical': len(identical),
        'with_excursions': len(excursion_match),
        'free_running_identical_pct': 100 * len(identical) / len(target),
        'recall': 100 * len(common) / len(target),
        'precision': 100 * len(common) / len(sim) if sim else None,
        'net_sim': sum(t.pnl for t in sim),
        'net_oracle': sum(t.pnl for t in target),
    }
    print(label or reading.id, json.dumps(summary))
    if reading.id == 'A':
        fill_text = lambda f: (f.stamp.isoformat(' '), f.side, f.price, f.name) if f else None
        only_oracle = sorted(set(o_entries) - set(s_entries))
        only_sim = sorted(set(s_entries) - set(o_entries))
        print('  oracle-only entries:', only_oracle)
        print('  sim-only entries:', only_sim)
        print('  conditional entry misses:', [(t.number, t.entry.isoformat(' '), t.side, fill_text(f))
              for t, f in entry_prediction if f is None or f.stamp != t.entry or f.side != t.side])
        print('  conditional exit misses:', [(t.number, t.entry.isoformat(' '), t.exit.isoformat(' '),
              t.xp, t.xs, fill_text(f)) for t, f in exit_prediction if not same_exit(f, t)])
        print('  entry price differences:', counts(t.ep - bars[index[t.entry]].o for t in target if t.entry in index))
        print('  differences among common entries:', counts((
              s_entries[k].ent.price == o_entries[k].ep,
              s_entries[k].ex.stamp == o_entries[k].exit,
              s_entries[k].ex.price == o_entries[k].xp,
              s_entries[k].ex.name == o_entries[k].xs) for k in common))
        print('  excursions exact among core matches:', 'MAE', sum(s_entries[k].mae == o_entries[k].mae for k in identical),
              'MFE', sum(s_entries[k].mfe == o_entries[k].mfe for k in identical))
    return summary


def main():
    bars = load_bars((5, 30, 60, 88))
    reports = {}
    for key, (start, end) in WINDOWS.items():
        period, path = ORACLES[key]
        history = [b for b in bars[period] if b.session >= start]
        pfe = pfe_values(history)
        # Only the primary lacks its entire leading history. Apply the reference warm-up
        # to that replay, keeping the matching sample fixed across candidate readings.
        comparable_start = history[WARMUP].session if key == 'doc5' else start
        oracle = load_trades(path)
        print(f'\n{key}: {len(history)} bars from {history[0].stamp} to {history[-1].stamp}; '
              f'comparison {comparable_start} through {end}')
        for reading in READINGS:
            print(f'{reading.id}: {reading.description}')
        records = {r.id: evaluate(history, pfe, oracle, (comparable_start, end), r)
                   for r in (READINGS if key == 'doc5' else READINGS[:1])}
        on_grid = quarter_hour_caps(history, period)
        records['A-grid'] = evaluate(on_grid, pfe_values(on_grid), oracle,
                                     (comparable_start, end), READINGS[0], 'A-grid')
        records['A-grid-through-prior-session'] = evaluate(
            on_grid, pfe_values(on_grid), oracle, (comparable_start, end - DAY),
            READINGS[0], 'A-grid-through-prior-session')
        reports[key] = {'window': f'{comparable_start} through {end}', 'readings': records}
    history = bars[88]
    clock_stamps = sorted({b.stamp.time().isoformat() for b in history if b.stamp.hour <= END.hour + 1})
    print('\n88-minute locally reconstructed labels near the gate:', clock_stamps)
    for reading in READINGS:
        sides, flatten = decisions(history, pfe_values(history), reading)
        predicted = simulate(history, sides, flatten)
        print(f'{reading.id}: {len(predicted)} 88-minute trades in local history; '
              f'{sum(t.ent.stamp.date() >= WINDOWS["key5"][0] for t in predicted)} in shorter window')
    (HERE / 'replay.json').write_text(json.dumps(reports, indent=2) + '\n')


if __name__ == '__main__':
    main()
