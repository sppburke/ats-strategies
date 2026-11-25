#!/usr/bin/env python3
"""Free-running and conditional next-entry replay of the identified activity band."""
import csv
import json
from collections import Counter
from datetime import datetime
from math import floor
from pathlib import Path

from brackets import bracket_on_bar
from data210 import Bars, FLOW, LONG, POINT_VALUE, RUN_NAMES, SESSION, SHORT, TICK, WARMUP, localize, oracle, panel

OUT = Path(__file__).with_name('replay_scores.csv')
METRICS = Path(__file__).with_name('replay_metrics.json')
MODES = {
    'full band': {},
    'min only': {'band': 'min'},
    'max only': {'band': 'max'},
    'no band': {'band': 'none'},
    'strict band': {'band': 'strict'},
    'Eastern interpretation': {'clock_shift': -100},
    'strict time': {'strict_time': True},
    'allow equality at daily loss': {'allow_loss_equality': True},
    'calendar date': {'calendar': True},
    'bracket gap first': {'bracket_gap': True},
}


def distance_level(base, move):
    """Match the NinjaScript's tick distance, rounding midpoint away from zero."""
    ticks = max(1, floor(abs(move) / TICK + 0.5))
    return base + (ticks if move >= 0 else -ticks) * TICK


def to_hhmm(hhmmss):
    return int(hhmmss) // 100


def price_activity(b, i, period, atr):
    return sum(abs(b.close[j] - b.close[j - 1]) for j in range(i - period + 1, i + 1)) / (period * atr[i]) if atr[i] else 0.0


def band_pass(activity, low, high, band):
    if band == 'min':
        return activity >= low
    if band == 'max':
        return activity <= high
    if band == 'none':
        return True
    if band == 'strict':
        return low < activity < high
    return low <= activity <= high


def day_at(b, i, calendar):
    return b.time[i].date() if calendar else b.days[i]


def day_pass(count, pnl, limit, max_trades, equality):
    return count < max_trades and (pnl >= -limit if equality else pnl > -limit)


def clock_pass(clock, start, end, strict_time):
    return start < clock < end if strict_time else start <= clock <= end


def begin_and_end(b, p):
    start = datetime.strptime(p['From'], '%m/%d/%Y').date()
    end = datetime.strptime(p['To'], '%m/%d/%Y').date()
    first = next(i for i, day in enumerate(b.days) if day >= start and i >= WARMUP)
    last = next((i for i in range(len(b.days) - 1, first, -1) if b.days[i] <= end), len(b.days) - 1)
    return first, last


def conditional_entry(b, atr, p, rows, *, band='band', clock_shift=0, strict_time=False,
                      allow_loss_equality=False, calendar=False, bracket_gap=False,
                      suppress=None, same_side=False, count_suppressed=False):
    w = int(p['Window'])
    start, end = to_hhmm(p['StartTime']) + clock_shift, to_hhmm(p['EndTime']) + clock_shift
    limit, max_trades = float(p['DailyLossLimit']), int(p['MaxTradesPerDay'])
    low, high = float(p['MinFlowAtr']), float(p['MaxFlowAtr'])
    stop_mult, target_mult = float(p['StopAtrMult']), float(p['TargetAtrMult'])
    count = pnl = day = None
    exact = 0
    misses = []
    for a, t in zip(rows, rows[1:]):
        date = day_at(b, a.e, calendar)
        if date != day:
            count, pnl, day = 0, 0.0, date
        count += 1
        pnl += a.t.pnl
        chosen = None
        competing = None
        if suppress is not None and a.t.xname == FLOW:
            stop = distance_level(a.t.ep, -a.t.side * stop_mult * atr[a.e - 1])
            target = distance_level(a.t.ep, a.t.side * target_mult * atr[a.e - 1])
            touch = bracket_on_bar(b, a.x, a.t.side, stop, target)
            competing = touch[0] if touch else None
        for i in range(a.x + (a.t.xname == SESSION), t.e):
            if i in b.last or not clock_pass(b.clock[i], start, end, strict_time):
                continue
            if day_at(b, i, calendar) == day and not day_pass(count, pnl, limit, max_trades, allow_loss_equality):
                continue
            drift = b.close[i] - b.close[i - w]
            activity = price_activity(b, i, w, atr)
            if drift and band_pass(activity, low, high, band):
                side = 1 if drift > 0 else -1
                if (i == a.x and competing is not None and suppress in (competing, 'either')
                        and (not same_side or side == a.t.side)):
                    count += count_suppressed
                    continue
                chosen = (i + 1, side)
                break
        if chosen == (t.e, t.t.side):
            exact += 1
        else:
            misses.append((a, t, chosen, pnl, count))
    return exact, misses


def simulate(b, atr, p, *, band='band', clock_shift=0, strict_time=False, allow_loss_equality=False,
             calendar=False, bracket_gap=False, suppress=None, same_side=False, count_suppressed=False):
    first, last = begin_and_end(b, p)
    w = int(p['Window'])
    start, end = to_hhmm(p['StartTime']) + clock_shift, to_hhmm(p['EndTime']) + clock_shift
    low, high = float(p['MinFlowAtr']), float(p['MaxFlowAtr'])
    stop_mult, target_mult = float(p['StopAtrMult']), float(p['TargetAtrMult'])
    limit, max_trades = float(p['DailyLossLimit']), int(p['MaxTradesPerDay'])
    trades = []
    day = None
    count, pnl = 0, 0.0
    side, entry, ep, stop, target = 0, 0, 0.0, 0.0, 0.0
    pending_entry = 0
    pending_exit = False
    for i in range(first, last + 1):
        current_day = day_at(b, i, calendar)
        if current_day != day:
            day, count, pnl = current_day, 0, 0.0
        if pending_entry:
            side, entry, ep = pending_entry, i, b.open[i]
            stop = distance_level(ep, -side * stop_mult * atr[i - 1])
            target = distance_level(ep, side * target_mult * atr[i - 1])
            pending_entry = 0
            count += 1
        competing, exited_side = None, None
        if side:
            touch = bracket_on_bar(b, i, side, stop, target)
            if pending_exit and not (bracket_gap and touch and touch[1] == b.open[i]):
                exit_action = FLOW, b.open[i]
                competing = touch[0] if touch else None
                exited_side = side
            elif touch:
                exit_action = touch
            elif i in b.last:
                exit_action = SESSION, b.close[i]
            else:
                exit_action = None
            if exit_action:
                label, xp = exit_action
                net = (xp - ep) * side * POINT_VALUE
                trades.append((entry, side, 1, ep, i, xp, LONG if side > 0 else SHORT, label, net))
                pnl += net
                side, pending_exit = 0, False
        if side:
            pending_exit = side * (b.close[i] - b.close[i - w]) < 0
        elif (i not in b.last and clock_pass(b.clock[i], start, end, strict_time)
              and day_pass(count, pnl, limit, max_trades, allow_loss_equality)):
            drift = b.close[i] - b.close[i - w]
            if drift and band_pass(price_activity(b, i, w, atr), low, high, band):
                signal = 1 if drift > 0 else -1
                suppressed = (competing is not None and suppress in (competing, 'either')
                              and (not same_side or exited_side == signal))
                if suppressed:
                    count += count_suppressed
                else:
                    pending_entry = signal
    return trades


def compare(sim, rows):
    keyed = {(e, t.side): (e, t.side, t.qty, t.ep, x, t.xp, t.ename, t.xname, t.pnl) for t, e, x in rows}
    indep = {row[:2]: row for row in sim}
    shared = keyed.keys() & indep.keys()
    identical = {k for k in shared if keyed[k] == indep[k]}
    o, s = len(keyed), len(indep)
    assert o == len(rows) and s == len(sim)
    return {'oracle_trades': o, 'sim_trades': s, 'shared_entries': len(shared), 'identical': len(identical),
            'recall': len(shared) / o, 'precision': len(shared) / s, 'free_running_identical_pct': 100 * len(identical) / o,
            'identical_among_shared_pct': 100 * len(identical) / len(shared) if shared else 0,
            'net_sim': sum(row[-1] for row in sim), 'net_oracle': sum(t.pnl for t, _, _ in rows)}, keyed, indep, identical


def print_differences(b, atr, p, misses, keyed, indep, same):
    w = int(p['Window'])
    for a, t, got, pnl, count in misses[:8]:
        signal = t.e - 1
        print('conditional miss prior', a.t.entry, a.t.exit, a.t.xname, 'expected', t.t.entry, t.t.side,
              'predicted', (b.time[got[0]], got[1]) if got else None, 'pnl/count after prior', pnl, count)
        lo = min(got[0] - 1, signal) if got else signal
        hi = min(signal + 1, lo + w)
        for i in range(lo, hi):
            print('  ', b.time[i], 'activity', price_activity(b, i, w, atr), 'ATR', atr[i],
                  'drift', b.close[i] - b.close[i - w], 'session last', i in b.last)
    for label, left, right in (('oracle only', keyed, indep), ('sim only', indep, keyed)):
        extras = sorted(left.keys() - right.keys())
        print(label, len(extras), [(str(b.time[i]), side, left[i, side][3], str(b.time[left[i, side][4]]), left[i, side][7])
                                  for i, side in extras[:30]])
    print('shared but different', len(keyed.keys() & indep.keys()) - len(same))
    for key in sorted((keyed.keys() & indep.keys()) - same)[:12]:
        print('  ', b.time[key[0]], 'oracle and sim', keyed[key], indep[key])


def main():
    b = Bars()
    atr = b.atr(14)
    metrics = {}
    with OUT.open('w', newline='') as stream:
        writer = None
        for run in RUN_NAMES:
            p = panel(run)
            rows, missing = localize(b, oracle(run))
            assert not missing
            for reading, args in MODES.items():
                exact, misses = conditional_entry(b, atr, p, rows, **args)
                sim = simulate(b, atr, p, **args)
                compare_stats, keyed, indep, same = compare(sim, rows)
                stats = {'run': run, 'reading': reading, 'conditional_entry_exact': f'{exact}/{len(rows) - 1}', **compare_stats}
                if writer is None:
                    writer = csv.DictWriter(stream, fieldnames=list(stats))
                    writer.writeheader()
                writer.writerow(stats)
                if reading == 'full band':
                    print('\n', run, stats, flush=True)
                    print_differences(b, atr, p, misses, keyed, indep, same)
                    metrics[run] = stats
    METRICS.write_text(json.dumps(metrics, indent=2) + '\n')


if __name__ == '__main__':
    main()
