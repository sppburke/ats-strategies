#!/usr/bin/env python3
"""Test magnitudes independent of drift and alternate Reynolds regimes."""
import csv
from array import array
from itertools import product
from math import hypot, sqrt
from pathlib import Path

from data210 import Bars, RUN_NAMES, WINDOW, localize, oracle, panel
from entry import BAND_HIGH, BAND_LOW, features, opportunities

OUT = Path(__file__).with_name('activity_scores.csv')
MOTIONS = ('net', 'net / sqrt(Window)', 'mean velocity', 'last return', 'body', 'true range', 'mean absolute return',
           'RMS return', 'SD returns', 'mean absolute acceleration', 'mean range', 'channel / sqrt(Window)',
           'channel / Window', 'rolling TR', 'Wilder Window ATR', 'ATR(14)')
RATIO_PAIRS = (
    ('net', 'mean absolute return'), ('mean velocity', 'mean absolute return'),
    ('net', 'SD returns'), ('mean velocity', 'SD returns'), ('net', 'mean absolute acceleration'),
    ('mean velocity', 'mean absolute acceleration'), ('net', 'mean range'), ('net', 'ATR(14)'),
    ('mean absolute return', 'SD returns'), ('SD returns', 'mean absolute return'),
    ('mean absolute return', 'mean absolute acceleration'), ('mean absolute acceleration', 'mean absolute return'),
    ('RMS return', 'mean absolute return'), ('mean absolute return', 'mean range'), ('mean range', 'mean absolute return'),
    ('mean absolute return', 'ATR(14)'), ('mean range', 'ATR(14)'), ('ATR(14)', 'mean range'),
    ('ATR(14)', 'mean absolute return'), ('last return', 'mean absolute return'), ('last return', 'SD returns'),
    ('last return', 'mean absolute acceleration'), ('last return', 'ATR(14)'),
    ('net', 'channel / Window'), ('channel / Window', 'net'),
    ('channel / sqrt(Window)', 'rolling TR'), ('rolling TR', 'channel / sqrt(Window)'),
    ('rolling TR', 'ATR(14)'), ('Wilder Window ATR', 'ATR(14)'),
)
REGIMES = ('laminar', 'non-turbulent', 'middle', 'turbulent', 'outer', 'above laminar')
MIXES = ('and band', 'laminar OR middle with band', 'outside laminar AND band', 'laminar with max OR middle with min',
         'laminar with min OR middle with max', 'band OR regime')
YES = b'\x01'


def activity_features(b, f):
    vals = {name: array('d') for name in MOTIONS}
    geometry = array('d')
    alignment = array('b')
    for i, j in f.bar_to_feature.items():
        drift = f.direction['Window displacement'][j]
        delta = f.direction['last change'][j]
        previous = b.close[i - 1]
        channel = max(b.high[i - WINDOW + 1:i + 1]) - min(b.low[i - WINDOW + 1:i + 1])
        rolling = sum(max(b.high[k] - b.low[k], b.high[k] - b.close[k - 1], b.close[k - 1] - b.low[k])
                      for k in range(i - WINDOW + 1, i + 1)) / WINDOW
        std = f.denominator['SD returns'][j]
        d = f.denominator
        row = (abs(drift), abs(drift) / sqrt(WINDOW), abs(drift) / WINDOW, abs(delta), abs(b.close[i] - b.open[i]),
               max(b.high[i] - b.low[i], b.high[i] - previous, previous - b.low[i]), d['mean abs return'][j],
               sqrt(std * std + (drift / WINDOW) ** 2), std, d['mean abs acceleration'][j], d['mean range'][j],
               channel / sqrt(WINDOW), channel / WINDOW, rolling, f.atr[WINDOW][j], f.atr[14][j])
        for name, value in zip(MOTIONS, row):
            vals[name].append(value)
        geometry.append(100 * hypot(drift, WINDOW) /
                        sum(hypot(b.close[k] - b.close[k - 1], 1) for k in range(i - WINDOW + 1, i + 1)))
        aligned_prior = drift * (b.close[i - 1] - b.close[i - WINDOW - 1])
        alignment.append((aligned_prior <= 0) - (aligned_prior > 0))
    return vals, geometry, alignment


def segments(indices):
    result = []
    if not indices:
        return result
    start, previous = indices[0], indices[0]
    for i in indices[1:]:
        if i != previous + 1:
            result.append((start, previous + 1))
            start = i
        previous = i
    result.append((start, previous + 1))
    return result


def quick_score(mask, cases):
    exact = cover = premature = 0
    for pieces, expected in cases:
        cover += mask[expected]
        for start, end in pieces:
            first = mask.find(YES, start, end)
            if first >= 0:
                exact += first == expected
                premature += first != expected
                break
    return exact, cover, premature


def mask(values):
    return int.from_bytes(bytes(values), 'little')


def regimes(values, low, high):
    laminar = mask(v <= low for v in values)
    nonturb = mask(v < high for v in values)
    turb = mask(v >= high for v in values)
    return {'laminar': laminar, 'non-turbulent': nonturb, 'middle': nonturb & ~laminar,
            'turbulent': turb, 'outer': laminar | turb, 'above laminar': nonturb & ~laminar | turb}


def main():
    b = Bars()
    f = features(b)
    v, geometry, alignment = activity_features(b, f)
    ratios = {f'{a} / {c}': array('d', (100 * x / y if y else float('inf') for x, y in zip(v[a], v[c])))
              for a, c in RATIO_PAIRS}
    ratios['PFE geometry'] = geometry
    ratios['inverse PFE geometry'] = array('d', (10000 / x for x in geometry))
    n = len(geometry)
    cases = {}
    config = {run: panel(run) for run in RUN_NAMES}
    thresholds = {run: (int(c['LaminarRe']), int(c['TurbulentRe'])) for run, c in config.items()}
    for run in RUN_NAMES:
        localized = localize(b, oracle(run))[0]
        pairs = opportunities(b, f, localized)[0]
        cases[run] = [(segments(ii), expected) for ii, expected, _ in pairs]
        assert all(f.direction['Window displacement'][expected] * side > 0 for _, expected, side in pairs)
    ranked = {run: [] for run in RUN_NAMES}
    nonzero = mask(x != 0 for x in v['net'])
    all_mask = mask(1 for _ in geometry)
    flips = mask(x > 0 for x in alignment)
    with OUT.open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(('run', 'flow magnitude', 'Re reading', 'gate', 'exact', 'coverage', 'premature', 'total'))

        def report(name, allowed):
            for run in RUN_NAMES:
                condition = (allowed[thresholds[run]] & nonzero).to_bytes(n, 'little')
                r = quick_score(condition, cases[run])
                writer.writerow((run, *name, *r, len(cases[run])))
                ranked[run].append((r, name))

        req = list(dict.fromkeys(thresholds.values()))
        report(('none', 'none', 'displacement sign flip alone'), dict.fromkeys(req, flips))
        report(('none', 'none', 'displacement sign persists alone'), dict.fromkeys(req, ~flips))
        re_masks = {name: {t: regimes(read, *t) for t in req} for name, read in ratios.items()}
        atr = v['ATR(14)']
        for magnitude, seq in v.items():
            if magnitude == 'ATR(14)':
                continue
            minimum = mask(x >= a * BAND_LOW for x, a in zip(seq, atr))
            maximum = mask(x <= a * BAND_HIGH for x, a in zip(seq, atr))
            band = minimum & maximum
            for name, keep in (('band', band), ('minimum', minimum), ('maximum', maximum), ('outside band', all_mask & ~band)):
                report((magnitude, 'none', name), dict.fromkeys(req, keep))
            report((magnitude, 'none', 'cross into band'), dict.fromkeys(req, band & ~(band << 8)))
            for re_name, re in re_masks.items():
                for gate in REGIMES:
                    report((magnitude, re_name, 'band AND ' + gate), {t: band & m[gate] for t, m in re.items()})
                models = (
                    {'laminar OR middle with band': m['laminar'] | (m['middle'] & band),
                     'outside laminar AND band': band & m['above laminar'],
                     'laminar with max OR middle with min': (m['laminar'] & maximum) | (m['middle'] & minimum),
                     'laminar with min OR middle with max': (m['laminar'] & minimum) | (m['middle'] & maximum),
                     'band OR regime': band | m['non-turbulent']} for m in re.values()
                )
                all_models = list(models)
                for gate in MIXES[1:]:
                    report((magnitude, re_name, gate), {t: m[gate] for t, m in zip(re, all_models)})
        for re_name, re in re_masks.items():
            for gate in REGIMES:
                report(('none', re_name, gate), {t: m[gate] for t, m in re.items()})
                report(('none', re_name, 'cross into ' + gate), {t: m[gate] & ~(m[gate] << 8) for t, m in re.items()})
    for run, items in ranked.items():
        print(run, 'top (exact, coverage, premature)')
        for item in sorted(items, reverse=True)[:20]:
            print(item)
        print('best standalone magnitude/coverage', sorted((x for x in items if x[1][1] == 'none'), reverse=True)[:12])


if __name__ == '__main__':
    main()
