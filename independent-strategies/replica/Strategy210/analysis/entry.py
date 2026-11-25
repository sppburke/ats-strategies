#!/usr/bin/env python3
"""Score fixed flow and Reynolds entry readings conditional on observed exits."""
import csv
from array import array
from collections import Counter
from dataclasses import dataclass
from itertools import product
from math import sqrt
from pathlib import Path

from data210 import Bars, END, LIMIT, MAX_TRADES, RUN_NAMES, SESSION, START, WINDOW, localize, oracle, panel, summarize

OUT = Path(__file__).with_name('entry_scores.csv')
DIRECTIONS = ('last change', 'Window displacement', 'EMA velocity', 'OLS slope')
ATRS = (8, 14)
BAND_LOW = 0.55
BAND_HIGH = 1.5
NUMERATORS = ('speed', 'speed * Window')
DENOMINATORS = ('abs path', 'mean abs return', 'SD returns', 'mean abs acceleration', 'mean range', 'ATR')
REGIMES = ('laminar', 'non-turbulent', 'middle')
SCALES = (1, 100)


@dataclass
class Features:
    bar_to_feature: dict
    direction: dict
    atr: dict
    denominator: dict


def features(b):
    bar_to_feature = {}
    direction = {key: array('d') for key in DIRECTIONS}
    atr_full = {p: b.atr(p) for p in ATRS}
    atr = {p: array('d') for p in ATRS}
    denominator = {name: array('d') for name in DENOMINATORS if name != 'ATR'}
    smooth = 0.0
    alpha = 2 / (WINDOW + 1)
    reg = range(WINDOW + 1)
    center = WINDOW / 2
    sumsq = sum((j - center) ** 2 for j in reg)
    for i in range(1, len(b.time)):
        cl = b.close[i]
        delta = cl - b.close[i - 1]
        smooth += alpha * (delta - smooth)
        # Include post-window bars for discretionary exit tests and earlier bars for clock controls.
        if i <= WINDOW or not 830 <= b.clock[i] <= 1600:
            continue
        k = i - WINDOW
        closes = b.close[k:i + 1]
        deltas = [closes[j] - closes[j - 1] for j in range(1, WINDOW + 1)]
        drift = closes[-1] - closes[0]
        path = sum(map(abs, deltas))
        accel = sum(abs(deltas[j] - deltas[j - 1]) for j in range(1, WINDOW)) / (WINDOW - 1)
        noise = sqrt(max(0, sum((d - drift / WINDOW) ** 2 for d in deltas) / WINDOW))
        span = sum(b.high[j] - b.low[j] for j in range(k + 1, i + 1)) / WINDOW
        vals = (delta, drift, smooth, sum((j - center) * (closes[j] - cl) for j in reg) / sumsq)
        bar_to_feature[i] = len(direction[DIRECTIONS[0]])
        for name, val in zip(DIRECTIONS, vals):
            direction[name].append(val)
        for p, seq in atr.items():
            seq.append(atr_full[p][i])
        for name, val in zip(denominator, (path, path / WINDOW, noise, accel, span)):
            denominator[name].append(val)
    return Features(bar_to_feature, direction, atr, denominator)


def opportunities(b, f, rows):
    ranges = []
    missing = 0
    # For each next oracle entry use the observed prior position and realized history.
    # A closed prior date with exhausted gates is skipped; other dates retain eligible bars.
    day = count = pnl = None
    for a, current in zip(rows, rows[1:]):
        if day != b.days[a.e]:
            day, count, pnl = b.days[a.e], 0, 0.0
        count += 1
        pnl += a.t.pnl
        wanted = current.e - 1
        expected = f.bar_to_feature.get(wanted)
        if expected is None:
            missing += 1
            continue
        start = a.x + (a.t.xname == SESSION)
        eligible = [f.bar_to_feature[i] for i in range(start, wanted + 1)
                    if START <= b.clock[i] <= END and i not in b.last
                    and (b.days[i] != day or (count < MAX_TRADES and pnl > -LIMIT))]
        if not eligible or eligible[-1] != expected:
            missing += 1
            ranges.append(([], expected, current.t.side))
            continue
        ranges.append((eligible, expected, current.t.side))
    return ranges, missing


def sign(value):
    return (value > 0) - (value < 0)


def normalize(values, atr, floor=0):
    return [abs(v) / a if a > floor else float('inf') for v, a in zip(values, atr)]


def regime_ok(value, low, high, regime):
    if regime == 'laminar':
        return value <= low
    if regime == 'non-turbulent':
        return value < high
    return low <= value < high


def score(cases, signals):
    exact = same_bar = cover = premature = wrong_side = 0
    for indices, expected, side in cases:
        cover += signals[expected] == side
        for index in indices:
            got = signals[index]
            if not got:
                continue
            if index == expected:
                same_bar += 1
                exact += got == side
                wrong_side += got != side
            else:
                premature += 1
            break
    return exact, same_bar, cover, premature, wrong_side


def candidate_masks(f, thresholds):
    for name, values in f.direction.items():
        # Window displacement represents WINDOW bars of travel; divide for a speed numerator.
        speeds = [abs(value) / (WINDOW if name == 'Window displacement' else 1) for value in values]
        flow_readings = [('native', values)]
        if name == 'Window displacement':
            flow_readings.append(('per-bar mean', speeds))
        if name in ('EMA velocity', 'OLS slope'):
            flow_readings.append(('Window travel', [value * WINDOW for value in values]))
        for period, (magnitude, flow) in product(ATRS, flow_readings):
            a = f.atr[period]
            base = array('b', (sign(d) if BAND_LOW * at <= abs(m) <= BAND_HIGH * at else 0
                              for d, m, at in zip(values, flow, a)))
            yield (name, magnitude, period, 'none', 'none', 0, 'no gate'), dict.fromkeys(thresholds, base)
            indices = [i for i, v in enumerate(base) if v]
            for num, denom, factor, regime in product(NUMERATORS, DENOMINATORS, SCALES, REGIMES):
                divisor = a if denom == 'ATR' else f.denominator[denom]
                scale = factor * (WINDOW if num == 'speed * Window' else 1)
                masks = {}
                for low, high in thresholds:
                    mask = array('b', [0]) * len(base)
                    for i in indices:
                        if divisor[i] > 0 and regime_ok(speeds[i] * scale / divisor[i], low, high, regime):
                            mask[i] = base[i]
                    masks[low, high] = mask
                yield (name, magnitude, period, num, denom, factor, regime), masks


def main():
    b = Bars()
    f = features(b)
    threshold_by_run, conditional, localized = {}, {}, {}
    for run in RUN_NAMES:
        config = panel(run)
        threshold_by_run[run] = int(config['LaminarRe']), int(config['TurbulentRe'])
        rows, missing = localize(b, oracle(run))
        localized[run] = rows
        cases, anomalies = opportunities(b, f, rows)
        conditional[run] = cases
        print(run, summarize(b, rows, missing), f'conditional pairs {len(cases)}, gate/stamp anomalies {anomalies}')
        print('entry coverage by raw direction, previous signal bar only')
        for name, values in f.direction.items():
            hits = sum(sign(values[f.bar_to_feature[e - 1]]) == t.side for t, e, _ in rows)
            for p in ATRS:
                indices = [(f.bar_to_feature[e - 1], t.side) for t, e, _ in rows]
                covered = sum(sign(values[i]) == side and BAND_LOW * f.atr[p][i] <= abs(values[i]) <= BAND_HIGH * f.atr[p][i]
                              for i, side in indices)
                print(name, p, 'side', hits, 'side+band', covered)
        print('exit FlowBreak direction on preceding signal and continuation bars')
        for name, val in f.direction.items():
            before, on, reversed_cross, held = 0, 0, 0, 0
            exposure = Counter()
            for t, e, x in rows:
                if t.xname != 'NS_FlowBreak':
                    continue
                ix, prev = f.bar_to_feature[x - 1], f.bar_to_feature[x - 2]
                a, c = val[prev] * t.side, val[ix] * t.side
                before += a <= 0
                on += c <= 0
                reversed_cross += a > 0 and c <= 0
                for j in range(e, x - 1):
                    held += 1
                    exposure['opposite'] += val[f.bar_to_feature[j]] * t.side <= 0
            print(name, 'opposite prior/on/cross/held/n held', before, on, reversed_cross, exposure['opposite'], held)
    ranking = {run: [] for run in RUN_NAMES}
    thresholds = list(dict.fromkeys(threshold_by_run.values()))
    with OUT.open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(('run', 'direction', 'flow magnitude', 'ATR period', 'Re numerator', 'Re denominator',
                         'Re scale', 'Re gate', 'exact', 'same bar', 'oracle side coverage', 'premature', 'wrong side', 'total'))
        for reading, masks in candidate_masks(f, thresholds):
            for run, cases in conditional.items():
                result = score(cases, masks[threshold_by_run[run]])
                writer.writerow((run, *reading, *result, len(cases)))
                ranking[run].append((result, reading))
    for run, scores in ranking.items():
        print('\n' + run, 'leaders (exact, same bar, side coverage, premature, wrong side)')
        for row in sorted(scores, reverse=True)[:15]:
            print(row)


if __name__ == '__main__':
    main()
