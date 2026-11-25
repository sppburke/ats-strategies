#!/usr/bin/env python3
"""Score fixed post-FlowBreak managed-bracket conflict readings."""
import csv
import json
from collections import Counter
from itertools import product
from pathlib import Path

from brackets import bracket_on_bar, level
from data210 import Bars, FLOW, RUN_NAMES, STOP, TARGET, localize, oracle, panel
from replay import compare, conditional_entry, price_activity, simulate

OUT = Path(__file__).with_name('managed_conflict_scores.csv')

METRICS = Path(__file__).with_name('final_metrics.json')


def overlaps(b, atr, p, rows):
    counts = Counter()
    w = int(p['Window'])
    stop_mul, target_mul = float(p['StopAtrMult']), float(p['TargetAtrMult'])
    min_flow, max_flow = float(p['MinFlowAtr']), float(p['MaxFlowAtr'])
    time_to_trade = {t.entry: t for t, _, _ in rows}
    for t, e, x in rows:
        if t.xname != FLOW or x in b.last:
            continue
        stop = level(t.ep, -t.side * stop_mul * atr[e - 1], 'nearest')
        target = level(t.ep, t.side * target_mul * atr[e - 1], 'nearest')
        bracket = bracket_on_bar(b, x, t.side, stop, target)
        if not bracket:
            continue
        label, _ = bracket
        counts[label, 'possible concurrent'] += 1
        flow = price_activity(b, x, w, atr)
        if min_flow <= flow <= max_flow and b.close[x] != b.close[x - w]:
            counts[label, 'activity passes'] += 1
            actual = time_to_trade.get(b.time[x + 1])
            if actual is not None:
                counts[label, 'oracle re-enters immediately'] += 1
                counts[label, 'oracle re-enters immediately same side'] += actual.side == t.side
    return counts


def main():
    b = Bars()
    atr = b.atr(14)
    finalists = {}
    with OUT.open('w', newline='') as stream:
        writer = None
        for run in RUN_NAMES:
            p = panel(run)
            rows = localize(b, oracle(run))[0]
            print(run, sorted(overlaps(b, atr, p, rows).items()), flush=True)
            ranked = []
            for suppress, same_side, count_suppressed in product((STOP, TARGET, 'either'), (False, True), (False, True)):
                args = dict(suppress=suppress, same_side=same_side, count_suppressed=count_suppressed, calendar=True)
                exact, misses = conditional_entry(b, atr, p, rows, **args)
                sim = simulate(b, atr, p, **args)
                stats = {'run': run, 'competing bracket': suppress, 'require same side': same_side,
                         'count suppressed submit': count_suppressed, 'conditional_entry_exact': f'{exact}/{len(rows) - 1}',
                         **compare(sim, rows)[0]}
                if suppress == TARGET and not same_side and count_suppressed:
                    finalists[run] = stats
                    print('finalist', stats, 'conditional misses', misses[:2], flush=True)
                if writer is None:
                    writer = csv.DictWriter(stream, fieldnames=list(stats))
                    writer.writeheader()
                writer.writerow(stats)
                ranked.append((stats['identical'], suppress, same_side, count_suppressed, stats['sim_trades']))
            print('best variant (identical, competitor, same side only, count submit, sim trades)',
                  sorted(ranked, reverse=True)[:5], flush=True)
    METRICS.write_text(json.dumps(finalists, indent=2) + '\n')


if __name__ == '__main__':
    main()
