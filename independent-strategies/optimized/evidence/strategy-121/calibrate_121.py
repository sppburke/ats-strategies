"""Read only native numeric bar dumps; verify bar fields and BidAsk conventions.

Run as a standalone script to reproduce the supplementary bar-level evidence.
"""
import argparse
from collections import Counter
import csv
import datetime as dt
import itertools
import json
from pathlib import Path

import numpy as np

from bars_121 import DEFAULT_DATA_ROOT, EPOCH, get_bars, load_ticks

DEFAULT_DUMP = Path('/mnt/data/ats-strategies-backtests/2026-11-24-replication/_data/bardump')
DUMP_NAMES = {'tick': 'Tick1000', 'minute': 'Minute5'}


def _dump(folder, kind):
    return folder / f'VOL_NQ_{DUMP_NAMES[kind]}_tpl1_20251121_bars.csv'


def _stamp(text):
    value = dt.datetime.fromisoformat(text)
    return ((value.date() - EPOCH).days * 86_400 + value.hour * 3600 +
            value.minute * 60 + value.second) * 1_000_000 + value.microsecond


def bar_agreement(root, folder, kind):
    size = 1000 if kind == 'tick' else 5
    bars = get_bars(root, 'NQ', kind, size)
    totals, differences = Counter(), Counter()
    i = 0
    with _dump(folder, kind).open() as f:
        for row in csv.DictReader(f):
            totals['native_bars'] += 1
            stamp = _stamp(row['time'])
            while i < len(bars) and bars[i]['time'] < stamp:
                i += 1
            if i == len(bars) or bars[i]['time'] != stamp:
                differences[row['time'][:10]] += 1
                continue
            bar = bars[i]
            i += 1
            totals['clock'] += 1
            ohlc = all(bar[k] == round(float(row[k]) * 4)
                       for k in ('open', 'high', 'low', 'close'))
            trades = bar['end'] - bar['start'] == int(row['trades'])
            delta = bar['delta'] == int(row['delta'])
            sl = bar['delta_sl'] == int(row['deltasl'])
            totals['clock_and_ohlc'] += int(ohlc)
            totals['clock_ohlc_trade_count_and_both_deltas'] += int(ohlc and trades and delta and sl)
            if not (ohlc and trades and delta and sl):
                differences[row['time'][:10]] += 1
    return {**totals, 'unmatched_or_different_by_civil_date': dict(sorted(differences.items()))}


def inside_audit(root, folder):
    """All interior prints in the first 12M NQ records; calibrate only aligned native bars."""
    tape = load_ticks(root, 'NQ')
    bars = get_bars(root, 'NQ', 'tick', 1000)
    num_prints = min(len(tape['last']), 12_000_000)
    interiors = []
    for start in range(0, num_prints, 1_000_000):
        chunk = slice(start, min(start + 1_000_000, num_prints))
        last = tape['last'][chunk]
        interior = (tape['bid'][chunk] < last) & (last < tape['ask'][chunk])
        interiors.extend(start + np.flatnonzero(interior))
    affected = np.unique(bars['end'].searchsorted(interiors, side='right'))
    stamps = {int(bars[i]['time']): i for i in affected}
    last_stamp = max(stamps, default=0)
    matches = Counter()
    native_count = 0
    with _dump(folder, 'tick').open() as f:
        for row in csv.DictReader(f):
            stamp = _stamp(row['time'])
            if stamp > last_stamp:
                break
            if stamp not in stamps:
                continue
            bar = bars[stamps[stamp]]
            start, end = bar['start'], bar['end']
            if int(row['trades']) != end - start:
                continue
            idx = slice(start, end)
            price, bid, ask, vol = (tape[name][idx] for name in ('last', 'bid', 'ask', 'vol'))
            if int(row['volume']) != vol.sum() or any(
                    round(float(row[n]) * 4) != bar[n] for n in ('open', 'high', 'low', 'close')):
                continue
            native_count += 1
            sides = np.where(price >= ask, 1, np.where(price <= bid, -1, 0))
            missing = np.flatnonzero(sides == 0)
            previous = start - 1
            while previous >= 0 and tape['bid'][previous] < tape['last'][previous] < tape['ask'][previous]:
                previous -= 1
            side_before_bar = (0 if previous < 0 else
                               (1 if tape['last'][previous] >= tape['ask'][previous] else -1))
            for rule in ('prior_side', 'uptick_downtick', 'nearest_quote', 'omit', 'always_sell', 'always_buy'):
                side = sides.copy()
                for j in missing:
                    prior = side[j - 1] if j else side_before_bar
                    if rule == 'prior_side':
                        side[j] = prior
                    elif rule == 'uptick_downtick':
                        change = int(price[j]) - int(tape['last'][max(0, start + j - 1)])
                        side[j] = np.sign(change) or prior
                    elif rule == 'nearest_quote':
                        side[j] = np.sign(2 * int(price[j]) - int(ask[j]) - int(bid[j])) or prior
                    elif rule == 'always_sell':
                        side[j] = -1
                    elif rule == 'always_buy':
                        side[j] = 1
                matches[rule] += int(np.dot(side, vol.astype(np.int64)) == int(row['delta']))
    return {'sample_prints': num_prints, 'interior_prints': len(interiors),
            'affected_bars': len(affected), 'aligned_native_bars': native_count,
            'bar_delta_matches': dict(matches)}


def evidence(root=DEFAULT_DATA_ROOT, folder=DEFAULT_DUMP):
    return {'native_files': {kind: str(_dump(folder, kind)) for kind in DUMP_NAMES},
            'tick_root': str(root),
            'bars': {kind: bar_agreement(root, folder, kind) for kind in DUMP_NAMES},
            'inside_spread': inside_audit(root, folder), 'delta_sl': low_audit(root, folder)}


def low_audit(root, folder):
    """Test all first/last and inclusive/exclusive low-print choices on the first 512 bars."""
    tape = load_ticks(root, 'NQ')
    bars = get_bars(root, 'NQ', 'tick', 1000)
    matches = Counter()
    aligned = 0
    side_before_bar = 0
    with _dump(folder, 'tick').open() as f:
        for bar, row in itertools.islice(zip(bars, csv.DictReader(f)), 512):
            idx = slice(bar['start'], bar['end'])
            price, bid, ask, vol = (tape[name][idx] for name in ('last', 'bid', 'ask', 'vol'))
            sides = np.where(price >= ask, 1, np.where(price <= bid, -1, 0))
            for j in np.flatnonzero(sides == 0):
                sides[j] = sides[j - 1] if j else side_before_bar
            side_before_bar = sides[-1]
            if (bar['time'] != _stamp(row['time']) or int(row['trades']) != len(price) or
                    int(row['volume']) != vol.sum() or int(row['delta']) != np.dot(sides, vol)):
                continue
            aligned += 1
            flow = sides * vol
            touches = np.flatnonzero(price == price.min())
            native = int(row['deltasl'])
            for which, touch in (('first', touches[0]), ('last', touches[-1])):
                matches[which + '_inclusive'] += int(flow[touch:].sum() == native)
                matches[which + '_exclusive'] += int(flow[touch + 1:].sum() == native)
    return {'sample_native_bars': 512, 'aligned_native_bars': aligned, 'delta_sl_matches': dict(matches)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=DEFAULT_DATA_ROOT)
    parser.add_argument('--native-bars', type=Path, default=DEFAULT_DUMP)
    args = parser.parse_args()
    print(json.dumps(evidence(args.root, args.native_bars), indent=2))
