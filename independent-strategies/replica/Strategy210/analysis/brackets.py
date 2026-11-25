#!/usr/bin/env python3
"""Score the bracket matrix written in READINGS.md, then replay first hits."""
import csv
from collections import Counter
from itertools import product
from math import ceil, floor
from pathlib import Path
from statistics import median

from data210 import Bars, FLOW, RUN_NAMES, SESSION, STOP, TARGET, TICK, VARIANTS, localize, oracle, panel, summarize

OUT = Path(__file__).with_name('bracket_scores.csv')
ATR_TYPES = ('Wilder TR', 'SMA TR', 'Wilder H-L')
PERIODS = (8, 14)
ROUNDING = ('nearest', 'toward', 'away')
SAMPLES = ('signal', 'fill')
BASES = ('signal close', 'oracle fill')
HITS = ('through', 'touch')
ORDERS = ('stop', 'target')


def level(base, move, rounding):
    ticks = (base + move) / TICK
    if rounding == 'nearest':
        return round(ticks) * TICK
    up = (move > 0) == (rounding == 'away')
    return (ceil(ticks) if up else floor(ticks)) * TICK


def levels(b, row, a, stop, target, sample, base, rounding):
    t, e, _ = row
    anchor = b.close[e - 1] if base == 'signal close' else t.ep
    at = a[e - (sample == 'signal')]
    return level(anchor, -t.side * stop * at, rounding), level(anchor, t.side * target * at, rounding)


def bracket_on_bar(b, i, side, stop, target, hit='through', order='stop', entry_price=None):
    op = b.open[i] if entry_price is None else entry_price
    adverse, favorable = (b.low[i], b.high[i]) if side == 1 else (b.high[i], b.low[i])
    if side * (op - stop) <= 0:
        return STOP, op
    if side * (op - target) > 0 or (hit == 'touch' and op == target):
        return TARGET, op
    stop_hit = side * (adverse - stop) <= 0
    target_dist = side * (favorable - target)
    target_hit = target_dist > 0 or (hit == 'touch' and target_dist == 0)
    if stop_hit and (order == 'stop' or not target_hit):
        return STOP, stop
    if target_hit:
        return TARGET, target
    return None


def score(b, rows, data, stop_mul, target_mul, sample, base, rounding):
    count = Counter()
    for row in rows:
        t, e, x = row
        stop, target = levels(b, row, data, stop_mul, target_mul, sample, base, rounding)
        if t.xname in (STOP, TARGET):
            is_stop = t.xname == STOP
            px = stop if is_stop else target
            gap = t.side * (b.open[x] - px) * (-1 if is_stop else 1) > 0
            if x > e and gap:
                px = b.open[x]
            count[t.xname] += px == t.xp
    return count[STOP], count[TARGET]


def replay(b, rows, data, stop_mul, target_mul, sample, base, rounding, hit, order):
    count = Counter()
    for row in rows:
        t, e, x = row
        stop, target = levels(b, row, data, stop_mul, target_mul, sample, base, rounding)
        for i in range(e, x + 1):
            actual = bracket_on_bar(b, i, t.side, stop, target, hit, order, t.ep if i == e else None)
            if actual:
                count['bracket exact'] += i == x and actual == (t.xname, t.xp)
                count['false bracket before flow/session'] += t.xname in (FLOW, SESSION)
                count['wrong/premature bracket'] += t.xname in (STOP, TARGET) and (i != x or actual != (t.xname, t.xp))
                break
    return tuple(count[key] for key in ('bracket exact', 'false bracket before flow/session', 'wrong/premature bracket'))


def main():
    b = Bars()
    print('Bars', len(b.time), b.time[0], b.time[-1])
    a = {(kind, p): b.atr(p, not kind.startswith('SMA'), kind != 'Wilder H-L')
         for kind, p in product(ATR_TYPES, PERIODS)}
    with OUT.open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(('run', 'ATR reading', 'period', 'sample', 'base', 'rounding', 'limit', 'precedence',
                         'exit-bar stop price exact', 'exit-bar target price exact', 'stop total', 'target total',
                         'first-hit exact', 'false bracket before flow/session', 'wrong/premature bracket'))
        for run in RUN_NAMES:
            config = panel(run)
            stop_mul, target_mul = float(config['StopAtrMult']), float(config['TargetAtrMult'])
            rows, missing = localize(b, oracle(run))
            print('\n' + run, summarize(b, rows, missing), 'missing', missing[:5])
            counts = Counter(row.t.xname for row in rows)
            print('exit mix', counts)
            print('market entry matches actual bar open / previous close',
                  sum(b.open[e] == t.ep for t, e, _ in rows), sum(b.close[e - 1] == t.ep for t, e, _ in rows))
            flow = [r for r in rows if r.t.xname == FLOW]
            print('flow exit matches actual bar open / previous close / actual close',
                  sum(b.open[x] == t.xp for t, _, x in flow), sum(b.close[x - 1] == t.xp for t, _, x in flow),
                  sum(b.close[x] == t.xp for t, _, x in flow), 'of', len(flow))
            print('session exits vs local prices', [(t.exit, t.xp, b.open[x], b.close[x], x in b.last)
                                                   for t, _, x in rows if t.xname == SESSION])
            ranking = []
            for (kind, p), sample, base, rounding in product(a, SAMPLES, BASES, ROUNDING):
                sc = score(b, rows, a[kind, p], stop_mul, target_mul, sample, base, rounding)
                for hit, order in product(HITS, ORDERS):
                    rr = replay(b, rows, a[kind, p], stop_mul, target_mul, sample, base, rounding, hit, order)
                    writer.writerow((run, kind, p, sample, base, rounding, hit, order, *sc, counts[STOP], counts[TARGET], *rr))
                    ranking.append((rr[0], -rr[1], -rr[2], sum(sc), sc, kind, p, sample, base, rounding, hit, order))
            print('best first-hit readings (exact, -false, -wrong, price exact sum, stop/target exact, settings)')
            for item in sorted(ranking, reverse=True)[:9]:
                print(item)


if __name__ == '__main__':
    main()
