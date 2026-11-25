"""Score the written Strategy 134 readings against local OHLC and audit trades."""

import argparse
import json
from collections import Counter
from datetime import date, datetime
from functools import lru_cache

from common import (AUDIT, BARS_REQUIRED, ENTRY_NAME, EXIT_NAME, FIT_PREFIX, HERE, PRIMARY,
                    SESSION_EXIT, WARMUP, in_window, load_bars, oracle)
from readings import ENTRY, EXIT, bar_signals, nt_swing, should_exit

FROM = date(2023, 1, 1)  # local comparisons share the saved fit run's audit window
TO = date(2026, 11, 13)
INSTRUMENTS = {'NQ': (0.25, 20), 'ES': (0.25, 50), 'YM': (1, 5), 'RTY': (0.1, 50)}


def next_signals(bars, inputs):
    result = [None] * len(bars)
    upcoming = None
    for j in range(len(bars) - 2, BARS_REQUIRED - 1, -1):
        if inputs[j] and not bars[j].last and in_window(bars[j].stamp):
            upcoming = (j + 1, inputs[j])
        result[j] = upcoming
    return result


def next_exit(bars, swing, signals, x_rule, fill, side):
    for j in range(fill, len(bars)):
        if bars[j].last:
            return j, bars[j].c, SESSION_EXIT
        if not in_window(bars[j].stamp) or should_exit(x_rule, bars, swing, signals, j, fill - 1, side):
            return j + 1, bars[j + 1].o, EXIT_NAME[side]
    return None


def simulate(bars, swing, signals, e_rule, x_rule):
    next_entry = next_signals(bars, signals[e_rule])
    output = []
    cursor = BARS_REQUIRED
    while cursor < len(bars) and next_entry[cursor] is not None:
        e, side = next_entry[cursor]
        result = next_exit(bars, swing, signals, x_rule, e, side)
        if result is None:
            break
        x, xp, xn = result
        output.append((e, side, x, xp, xn))
        cursor = x + (xn == SESSION_EXIT)
    return output


def money_equal(left, right):
    return abs(left - right) < 1e-6


def excursions(bars, e, x, side, ep, xp, point_value, include_exit_bar):
    interval = bars[e:x + int(include_exit_bar)]
    minimum = min(ep, xp, *(bar.l for bar in interval))
    maximum = max(ep, xp, *(bar.h for bar in interval))
    adverse, favorable = ((ep - minimum, maximum - ep) if side == 1 else (maximum - ep, ep - minimum))
    return adverse * point_value, favorable * point_value


def evaluate(instrument):
    tick, point_value = INSTRUMENTS[instrument]
    run = PRIMARY if instrument == 'NQ' else AUDIT / (FIT_PREFIX + '__' + instrument)
    source = [t for t in oracle(run) if FROM <= t.entry.date() <= TO]
    bars = load_bars(instrument)
    index = {bar.stamp: j for j, bar in enumerate(bars)}
    def scoped(stamp):
        return FROM <= stamp.date() <= TO and stamp > bars[WARMUP].stamp

    match_set = [t for t in source if t.entry in index and t.exit in index and scoped(t.entry)]
    if len(match_set) != len(source):
        print('Unscoreable trades:', [(t.number, t.entry, t.exit) for t in source if t not in match_set])
    swing = nt_swing(bars)
    signals = bar_signals(bars, swing)
    fill_hits = sum(abs(bars[index[t.entry]].o - t.entry_price) < tick / 2 for t in match_set)
    open_hits = sum(abs(bars[index[t.exit]].o - t.exit_price) < tick / 2 for t in match_set)
    close_hits = sum(abs(bars[index[t.exit] - 1].c - t.exit_price) < tick / 2 for t in match_set)
    pairs = [(a, b) for a, b in zip(match_set, match_set[1:])]
    counts = {'entry': {}, 'exit': {}, 'free': {}}
    print(f'{instrument}: {len(bars)} bars, {bars[0].stamp} to {bars[-1].stamp}, '
          f'{FROM} to {TO} comparison, {len(match_set)} oracle rows')
    print(f'Oracle market prices: entry next open {fill_hits}/{len(match_set)}, '
          f'exit next open {open_hits}/{len(match_set)}, exit previous close {close_hits}/{len(match_set)}')
    print('Entry readings: next exact after oracle exit, oracle signal coverage, scoped candidate signals.')
    for name, description in ENTRY.items():
        candidates = next_signals(bars, signals[name])
        next_exact = sum(candidates[index[a.exit]] == (index[b.entry], b.side) for a, b in pairs)
        coverage = sum(signals[name][index[t.entry] - 1] == t.side for t in match_set)
        emitted = sum(bool(signal) and in_window(bar.stamp) and scoped(bar.stamp)
                      for bar, signal in zip(bars, signals[name]))
        counts['entry'][name] = dict(next_exact=next_exact, pairs=len(pairs), coverage=coverage,
                                     trades=len(match_set), signals=emitted, description=description)
        print(f'{name} {next_exact}/{len(pairs)} | {coverage}/{len(match_set)} | {emitted}: {description}')

    @lru_cache(maxsize=None)
    def exit_for(name, e, side):
        return next_exit(bars, swing, signals, name, e, side)

    print('Exit readings: exact time/price/name, exact time/name, pre-window close time/name.')
    for name, description in EXIT.items():
        hits = Counter()
        for t in match_set:
            predicted = exit_for(name, index[t.entry], t.side)
            if predicted is None:
                continue
            x, xp, xn = predicted
            exact_time = x == index[t.exit] and xn == t.exit_name
            early_exit = in_window(bars[index[t.exit] - 1].stamp)
            hits['time'] += exact_time
            hits['early'] += exact_time and early_exit
            hits['early_total'] += early_exit
            hits['exact'] += exact_time and abs(xp - t.exit_price) < tick / 2
        counts['exit'][name] = dict(exact=hits['exact'], time=hits['time'], trades=len(match_set),
                                   early=hits['early'], early_total=hits['early_total'], description=description)
        print(f'{name} {hits["exact"]}/{len(match_set)} | {hits["time"]}/{len(match_set)} | '
              f'{hits["early"]}/{hits["early_total"]}: {description}')

    print('Excursions from oracle entries/exits, both MAE and MFE exact:')
    for include_exit in (False, True):
        hit = 0
        for t in match_set:
            mae, mfe = excursions(bars, index[t.entry], index[t.exit], t.side,
                                  t.entry_price, t.exit_price, point_value, include_exit)
            hit += money_equal(mae, t.mae) and money_equal(mfe, t.mfe)
        print(f'  Include all exit bar range = {include_exit}: {hit}/{len(match_set)}')

    exit_rule = max(EXIT, key=lambda name: (counts['exit'][name]['time'], counts['exit'][name]['exact']))
    expected = {(index[t.entry], t.side): t for t in match_set}
    print(f'Free-running with highest conditional exit score ({exit_rule}). Exact core = side, quantity, '
          'names, entry/exit times, prices and P&L. Full fields also include MAE/MFE, excluding trade index.')
    for entry_rule in ENTRY:
        sim = [s for s in simulate(bars, swing, signals, entry_rule, exit_rule)
               if scoped(bars[s[0]].stamp)]
        shared = correct = full = 0
        net = 0.0
        for e, side, x, xp, xn in sim:
            ep = bars[e].o
            trades_pnl = (xp - ep) * side * point_value
            net += trades_pnl
            t = expected.get((e, side))
            if t is None:
                continue
            shared += 1
            core = (x == index[t.exit] and abs(ep - t.entry_price) < tick / 2
                    and abs(xp - t.exit_price) < tick / 2 and money_equal(trades_pnl, t.pnl)
                    and t.quantity == 1 and ENTRY_NAME[side] == t.entry_name and xn == t.exit_name)
            correct += core
            if core:
                mae, mfe = excursions(bars, e, x, side, ep, xp, point_value, xn == SESSION_EXIT)
                full += (money_equal(mae, t.mae) and money_equal(mfe, t.mfe) and t.commission == 0
                         and t.mode == 'Backtest' and money_equal((xp - ep) * side, t.points))
        counts['free'][entry_rule] = dict(exit_rule=exit_rule, candidate=len(sim), oracle=len(expected),
                                         shared=shared, correct=correct, full=full,
                                         recall=shared / len(expected), precision=shared / len(sim) if sim else 0,
                                         net_sim=round(net, 2), net_oracle=round(sum(t.pnl for t in match_set), 2))
        print(f'{entry_rule} {len(sim)} trades, {shared} shared, {correct} core, {full} full, '
              f'net {net:,.2f} vs {counts["free"][entry_rule]["net_oracle"]:,.2f}')

    best = max(ENTRY, key=lambda name: (counts['entry'][name]['next_exact'], counts['entry'][name]['coverage']))
    candidate = next_signals(bars, signals[best])
    print(f'First conditional entry misses, {best} (previous exit, expected, predicted):')
    mismatches = [(a.exit, b.entry, b.side, (bars[p[0]].stamp, p[1]) if p else None)
                  for a, b in pairs if (p := candidate[index[a.exit]]) != (index[b.entry], b.side)]
    for miss in mismatches[:12]:
        print(miss)
    for name in ('E10', 'E14'):
        sim = [s for s in simulate(bars, swing, signals, name, exit_rule) if scoped(bars[s[0]].stamp)]
        extras = [(bars[e].stamp, side, bars[e - 2].c, swing[e - 1][:2], bars[e - 1].c,
                   (xp - bars[e].o) * side * point_value)
                  for e, side, _, xp, _ in sim if (e, side) not in expected]
        print(f'{name} extra trades (entry, side, prior close, swing low/high, signal close, P&L): {extras}')
    print(f'First conditional exit misses, {exit_rule} (entry, side, expected time and price, predicted):')
    mismatches = [(t.entry, t.side, t.exit, t.exit_price, (bars[p[0]].stamp, p[1], p[2]) if p else None)
                  for t in match_set if (p := exit_for(exit_rule, index[t.entry], t.side)) is None
                  or p[0] != index[t.exit] or abs(p[1] - t.exit_price) >= tick / 2 or p[2] != t.exit_name]
    for miss in mismatches[:12]:
        print(miss)
    counts['best_entry'] = best
    counts['best_exit'] = exit_rule
    counts['fill_open_matches'] = fill_hits
    counts['exit_open_matches'] = open_hits
    return counts


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('instrument', choices=INSTRUMENTS, nargs='?', default='NQ')
    opt = cli.parse_args()
    results = evaluate(opt.instrument)
    (HERE / f'model_{opt.instrument}.json').write_text(json.dumps(results, indent=2) + '\n')
