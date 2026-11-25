#!/usr/bin/env python3
"""Fixed displacement, gate, and market-exit readings in READINGS.md."""
import csv
from array import array
from collections import Counter
from itertools import product
from math import sqrt
from pathlib import Path
from statistics import median

from brackets import bracket_on_bar, level
from data210 import Bars, FLOW, RUN_NAMES, SESSION, STOP, TARGET, WINDOW, localize, oracle, panel
from entry import BAND_HIGH, BAND_LOW, features, opportunities, score, sign

ENTRY_OUT = Path(__file__).with_name('displacement_scores.csv')
EXIT_OUT = Path(__file__).with_name('flow_exit_scores.csv')
HORIZONS = {'one-bar ATR': 1, 'sqrt(Window) ATR': sqrt(WINDOW), 'Window ATR': WINDOW}
BANDS = ('band', 'minimum', 'maximum', 'neither')
RATIOS = ('none', 'net/path', 'path/net', 'net/mean absolute return', 'net/SD returns',
          'net/mean absolute acceleration', 'net/mean range', 'net/ATR', 'mean velocity/SD returns',
          'mean velocity/mean absolute acceleration', 'path/dispersion', 'net/TR path', 'TR path/net')
REGIMES = ('laminar', 'non-turbulent', 'middle', 'outer', 'above laminar')


def quantiles(sequence):
    a = sorted(sequence)
    return [round(a[int((len(a) - 1) * p)], 5) for p in (0, .1, .25, .5, .75, .9, 1)]


def ratios(b, f, period):
    values = f.direction['Window displacement']
    den = f.denominator
    after_gap = b.atr(WINDOW, wilder=False, gaps=True)
    trpath = [after_gap[i] * WINDOW for i in f.bar_to_feature]
    numerators = (values, den['abs path'], values, values, values, values, values, values, values,
                  den['abs path'], values, trpath)
    divisors = (den['abs path'], values, den['mean abs return'], den['SD returns'], den['mean abs acceleration'],
                den['mean range'], f.atr[period], den['SD returns'], den['mean abs acceleration'],
                den['SD returns'], trpath, values)
    return {k: array('d', (abs(a / b) * (100 / WINDOW if k.startswith('mean velocity') else 100)
                          if b else float('inf') for a, b in zip(n, d)))
            for k, n, d in zip(RATIOS[1:], numerators, divisors)}


def enabled(re, low, high, regime):
    if regime == 'laminar':
        return re <= low
    if regime == 'non-turbulent':
        return re < high
    if regime == 'middle':
        return low <= re < high
    if regime == 'outer':
        return re <= low or re >= high
    return re >= low


def entry_diagnostics(b, f, rows_by_run):
    pairs = {run: opportunities(b, f, rows)[0] for run, rows in rows_by_run.items()}
    same = {}
    for run, rows in rows_by_run.items():
        chosen = [(f.bar_to_feature[e - 1], t.side) for t, e, _ in rows]
        values = f.direction['Window displacement']
        raw = [abs(values[i]) / f.atr[14][i] for i, _ in chosen]
        print(run, 'unscaled absolute displacement / signal ATR(14) quantiles', quantiles(raw))
        for denom, h in HORIZONS.items():
            print(denom, 'below/in/above panel band', sum(x < BAND_LOW * h for x in raw),
                  sum(BAND_LOW * h <= x <= BAND_HIGH * h for x in raw), sum(x > BAND_HIGH * h for x in raw))
        first = {}
        for t, e, _ in rows:
            first.setdefault(b.days[e], (e, t.side))
        same[run] = first
        config = panel(run)
        low, high = int(config['LaminarRe']), int(config['TurbulentRe'])
        for name, v in ratios(b, f, 14).items():
            seq = [v[i] for i, _ in chosen]
            print(name, 'quantiles', quantiles(seq), 'Re <= low / between / >= high',
                  sum(x <= low for x in seq), sum(low < x < high for x in seq), sum(x >= high for x in seq))
    for a, c in ((0, 1), (2, 3), (0, 2), (1, 3)):
        left, right = same[RUN_NAMES[a]], same[RUN_NAMES[c]]
        common = left.keys() & right.keys()
        disagreements = [day for day in sorted(common) if left[day] != right[day]]
        print('first entry agreement', RUN_NAMES[a], RUN_NAMES[c], len(common) - len(disagreements), len(common),
              [(day, b.time[left[day][0]], left[day][1], b.time[right[day][0]], right[day][1])
               for day in disagreements[:8]])
    return pairs


def entry_batch(b, f, rows_by_run, pairs):
    thresholds = {r: (int(panel(r)['LaminarRe']), int(panel(r)['TurbulentRe'])) for r in rows_by_run}
    ranked = {r: [] for r in rows_by_run}
    drift = f.direction['Window displacement']
    directions = array('b', map(sign, drift))
    with ENTRY_OUT.open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(('run', 'ATR period', 'flow normalization', 'flow band test', 'Re reading', 'Re gate',
                         'exact', 'same bar', 'coverage', 'premature', 'wrong side', 'total'))
        for period in (8, 14):
            rr = ratios(b, f, period)
            mag = array('d', (abs(d / a) if a else 0 for d, a in zip(drift, f.atr[period])))
            for (dimension, h), band in product(HORIZONS.items(), BANDS):
                if band == 'neither' and dimension != 'one-bar ATR':
                    continue
                candidates = [i for i, value in enumerate(mag)
                              if (band not in ('band', 'minimum') or value >= BAND_LOW * h)
                              and (band not in ('band', 'maximum') or value <= BAND_HIGH * h)]
                base = array('b', [0]) * len(directions)
                for i in candidates:
                    base[i] = directions[i]
                for ratio in RATIOS:
                    for regime in (('no gate',) if ratio == 'none' else REGIMES):
                        masks = {}
                        for low, high in dict.fromkeys(thresholds.values()):
                            if ratio == 'none':
                                mask = base
                            else:
                                reading = rr[ratio]
                                mask = array('b', [0]) * len(directions)
                                for i in candidates:
                                    if enabled(reading[i], low, high, regime):
                                        mask[i] = base[i]
                            masks[low, high] = mask
                        for run, cases in pairs.items():
                            sc = score(cases, masks[thresholds[run]])
                            name = (period, dimension, band, ratio, regime)
                            writer.writerow((run, *name, *sc, len(cases)))
                            ranked[run].append((sc, name))
    for run, scores in ranked.items():
        print(run, 'leaders (exact, same bar, side coverage, premature, wrong side)')
        for row in sorted(scores, reverse=True)[:12]:
            print(row)


def exit_batch(b, f, rows_by_run):
    atr = b.atr(14)
    drift = f.direction['Window displacement']
    feats = f.bar_to_feature
    with EXIT_OUT.open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(('run', 'flow break', 'priority', 'all exact', 'flow exact', 'bracket exact', 'session exact', 'total'))
        for run, rows in rows_by_run.items():
            p = panel(run)
            stop_mul, target_mul = float(p['StopAtrMult']), float(p['TargetAtrMult'])
            low, high = int(p['LaminarRe']), int(p['TurbulentRe'])
            strict = Counter()
            for t, e, x in rows:
                if t.xname != FLOW:
                    continue
                for kind, i in (('exit signal', x - 1), ('previous bar', x - 2)):
                    strict[kind, sign(t.side * drift[feats[i]])] += 1
                for i in range(e, x - 1):
                    strict['held', sign(t.side * drift[feats[i]])] += 1
            print(run, 'displacement aligned signs', sorted(strict.items()))
            read = ratios(b, f, 14)
            for rule, priority in product(('strict reversal', 'reversal or zero', 'none', 'reversal or low flow',
                                           'reversal or turbulence: path/net', 'reversal or turbulence: net/SD returns'),
                                          ('market', 'bracket gap', 'bracket')):
                exact = Counter()
                for t, e, x in rows:
                    stop = level(t.ep, -t.side * stop_mul * atr[e - 1], 'nearest')
                    target = level(t.ep, t.side * target_mul * atr[e - 1], 'nearest')
                    pending = False
                    for i in range(e, x + 1):
                        touch = bracket_on_bar(b, i, t.side, stop, target, entry_price=t.ep if i == e else None)
                        if pending and not (touch and (priority == 'bracket' or (priority == 'bracket gap' and touch[1] == b.open[i]))):
                            label, px = FLOW, b.open[i]
                        elif touch:
                            label, px = touch
                        elif i in b.last:
                            label, px = SESSION, b.close[i]
                        else:
                            j = feats.get(i)
                            if rule != 'none' and j is not None and i < x:
                                aligned = t.side * drift[j]
                                pending = aligned < 0 or (rule == 'reversal or zero' and aligned == 0)
                                if rule == 'reversal or low flow':
                                    pending |= aligned < BAND_LOW * atr[i]
                                if rule.startswith('reversal or turbulence:'):
                                    pending |= read[rule.split(': ')[1]][j] >= high
                            continue
                        if i == x and (label, px) == (t.xname, t.xp):
                            exact[label] += 1
                        break
                writer.writerow((run, rule, priority, sum(exact.values()), exact[FLOW], exact[STOP] + exact[TARGET],
                                 exact[SESSION], len(rows)))
                if rule in ('strict reversal', 'reversal or zero'):
                    print(run, rule, priority, 'exact', sum(exact.values()), dict(exact))


def main():
    b = Bars()
    f = features(b)
    rows = {run: localize(b, oracle(run))[0] for run in RUN_NAMES}
    pairs = entry_diagnostics(b, f, rows)
    exit_batch(b, f, rows)
    entry_batch(b, f, rows, pairs)


if __name__ == '__main__':
    main()
