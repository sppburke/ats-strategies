"""Scores predeclared rules against completed rows and terminal fill bars."""
from collections import Counter
from dataclasses import dataclass
import csv
from operator import lt, le, gt, ge
from pathlib import Path

from inputs import aggregate_sessions, entry, load_hours, read_probes, window
from model import Market, stochastic, warmups

OUT = Path(__file__).resolve().parent
COMPARE = {'<': lt, '<=': le, '>': gt, '>=': ge}


@dataclass(frozen=True)
class Reading:
    series: str
    price: str
    output: str
    operator: str
    reference: str

    @property
    def name(self):
        return f'{self.series}.{self.price}.{self.output}{self.operator}{self.reference}'


def readings():
    yield Reading('control', '-', 'good', '', '')
    yield Reading('control', '-', 'bad', '', '')
    for series in ('primary', 'primary-prior', 'daily-prev', 'daily-prev2',
                   'daily-partial', 'daily-current-diagnostic'):
        for price in ('ohlc', 'close'):
            for output in ('K', 'p1', 'p2', 'p3'):
                for op in COMPARE:
                    for reference in ('prev', '10', '50', '90'):
                        yield Reading(series, price, output, op, reference)


def stage_pairs(market, series, price):
    scalar = price == 'close'
    if series.startswith('primary'):
        inputs = stochastic(market.bars, scalar)
        shift = int(series == 'primary-prior')
        return {stage: [(vs[max(0, i-shift)], vs[max(0, i-shift-1)]) for i in range(len(vs))]
                for stage, vs in inputs.items()}
    if series == 'daily-partial':
        cache = {}
        # Build the completed-session prefix and the observed partial ETH bar at each close.
        daily = market.daily
        partial = None
        for bar, session in zip(market.bars, market.sessions):
            if partial is None or partial.session != bar.session:
                partial = type(bar)(bar.end, bar.open, bar.high, bar.low, bar.close)
            else:
                partial.end = bar.end
                partial.high = max(partial.high, bar.high)
                partial.low = min(partial.low, bar.low)
                partial.close = bar.close
            stages = stochastic(daily[:session] + [partial], scalar)
            for stage, vs in stages.items():
                cache.setdefault(stage, []).append((vs[-1], vs[-2] if len(vs) > 1 else vs[-1]))
        return cache
    stages = stochastic(market.daily, scalar)
    shift = {'daily-prev': 1, 'daily-prev2': 2, 'daily-current-diagnostic': 0}[series]
    return {stage: [(vs[max(0, i-shift)], vs[max(0, i-shift-1)]) for i in market.sessions]
            for stage, vs in stages.items()}


def classify(reading, stages, size):
    if reading.series == 'control':
        return [reading.output == 'bad'] * size
    op = COMPARE[reading.operator]
    values = stages[reading.series, reading.price][reading.output]
    if reading.reference == 'prev':
        return [op(current, previous) for current, previous in values]
    level = int(reading.reference)
    return [op(current, level) for current, _ in values]


def comparable(row):
    from datetime import datetime
    return entry(row), datetime.fromisoformat(row[7]), row[2], float(row[4]), float(row[5]), row[9]


def measure(counter, probe, market, run):
    actual = [comparable(row) for row in probe.rows]
    predicted = [trade.comparable(market.bars) for trade in run.trades]
    var = probe.variant
    n = len(actual)
    count_ok = n == len(predicted)
    rows_ok = actual == predicted
    stop_ok = probe.stop == run.stop_bar
    counter.update({
        var + '_windows': 1,
        var + '_entry_windows': [r[:3] for r in actual] == [r[:3] for r in predicted],
        var + '_rows_windows': rows_ok,
        var + '_count_windows': count_ok,
        var + '_empty_windows': not n and not predicted,
        var + '_stop_windows': stop_ok,
        var + '_joint_windows': stop_ok and rows_ok,
        var + '_rows_found': len(set(predicted) & set(actual)),
        var + '_entry_rows_found': len({r[:3] for r in predicted} & {r[:3] for r in actual}),
        var + '_extra_rows': len(set(predicted) - set(actual)),
        var + '_rows_total': n,
        var + '_unknown_stop': probe.stop is None,
    })
    if probe.stop is None:
        # Missing diagnostic with zero exports is not proof of a clean run.
        counter[var + '_joint_windows'] -= stop_ok and rows_ok
        counter[var + '_stop_windows'] -= stop_ok


def run_battery():
    specs = list(readings())
    tally = {spec.name: Counter() for spec in specs}
    by_month = {}
    for probe in read_probes():
        by_month.setdefault(probe.start, []).append(probe)
    bars = load_hours('one')
    for probes in by_month.values():
        market = Market(window(bars, probes[0]))
        wf = warmups(market)['daily-12-last-date-used']
        all_stages = {(s.series, s.price) for s in specs if s.series != 'control'}
        stages = {pair: stage_pairs(market, *pair) for pair in all_stages}
        # Equivalent Boolean sequences in each window share the same simulation.
        runs = {}
        for r in specs:
            bad = tuple(classify(r, stages, len(wf)))
            if bad not in runs:
                runs[bad] = {
                    p.variant: market.run(p.variant, bad, wf, consume_skip=True)
                    for p in probes
                }
            for p in probes:
                measure(tally[r.name], p, market, runs[bad][p.variant])
    return tally


def write_scores(tally, path):
    columns = sorted(next(iter(tally.values())))
    rows = sorted(tally.items(), key=lambda row: (
        -sum(row[1][v + '_joint_windows'] for v in 'bc'),
        -sum(row[1][v + '_stop_windows'] for v in 'bc'),
        -sum(row[1][v + '_rows_found'] for v in 'bc'), row[0],
    ))
    with path.open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['reading', *columns])
        for name, counts in rows:
            writer.writerow([name, *(counts[x] for x in columns)])
    return rows


if __name__ == '__main__':
    scored = run_battery()
    rows = write_scores(scored, OUT / 'classifier_scores.csv')
    print('Classifier readings:', len(rows))
    for name, score in rows[:24]:
        print(name, *(f'{v} {score[v+"_joint_windows"]}/{score[v+"_windows"]} '
                      f'(stops {score[v+"_stop_windows"]}, rows {score[v+"_rows_found"]})' for v in 'bc'))
