#!/usr/bin/env python3
"""Analyze the paired B deviations and score alternate loss bases."""
from collections import Counter
from datetime import date
from itertools import product

from brackets import bracket_on_bar, level
from data210 import Bars, RUN_NAMES, localize, oracle, panel
from replay import band_pass, price_activity

DIFF_DATE = date(2024, 3, 8)


def daily_checks(rows, value):
    count = Counter()
    day, net, loss = None, 0.0, 0.0
    for t in rows:
        if t.entry.date() != day:
            day, net, loss = t.entry.date(), 0.0, 0.0
        count['trades'] += 1
        count['entry violates realized net loss cap'] += net <= -value
        count['entry violates symmetric net P&L cap'] += abs(net) >= value
        count['entry violates gross cumulative losing trades cap'] += loss <= -value
        net += t.pnl
        loss += min(t.pnl, 0.0)
    return count


def main():
    b = Bars()
    atr = b.atr(14)
    for run in RUN_NAMES:
        config = panel(run)
        rows = oracle(run)
        print(run, daily_checks(rows, float(config['DailyLossLimit'])))
        if 'doc_' not in run:
            continue
        w = int(config['Window'])
        day_rows = [r for r in rows if r.entry.date() == DIFF_DATE]
        loc = localize(b, day_rows)[0]
        for t, e, x in loc:
            s = e - 1
            stop = level(t.ep, -t.side * float(config['StopAtrMult']) * atr[s], 'nearest')
            target = level(t.ep, t.side * float(config['TargetAtrMult']) * atr[s], 'nearest')
            print(t, 'signal activity', price_activity(b, s, w, atr), 'stop/target', stop, target,
                  'bracket if exit order absent', bracket_on_bar(b, x, t.side, stop, target),
                  'exit o/h/l/c', b.open[x], b.high[x], b.low[x], b.close[x])
        if '210B' in run:
            last = loc[-1].x
            minimum, maximum = float(config['MinFlowAtr']), float(config['MaxFlowAtr'])
            stopped_at = min(i for i in b.last if i > last)
            activity = [i for i in range(last, stopped_at) if (b.close[i] - b.close[i - w])
                        and band_pass(price_activity(b, i, w, atr), minimum, maximum, 'band')]
            print('passing band after the B fifth exit through session end', len(activity),
                  [(b.time[i].strftime('%H:%M'), round(price_activity(b, i, w, atr), 6), b.close[i] - b.close[i - w])
                   for i in activity[:25]])
            print('observed B fills + one hypothetical unfilled submission', len(loc) + 1)


if __name__ == '__main__':
    main()
