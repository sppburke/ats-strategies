#!/usr/bin/env python3
"""Census of the headerless exports. Reads only trade rows and allowlisted panel values."""
import csv
import json
import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

RUNS = Path('/mnt/data/ats-strategies-backtests/2026-11-17/runs')
SCRATCH = Path('/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/results')
ORACLES = {
    'doc88': (88, RUNS / 'doc_Strategy3Enh_Enhanced_LIC'),
    'doc5': (5, RUNS / 'doc_Strategy3Enh_Enhanced_LIC_m5'),
    'cmp30': (30, SCRATCH / 'cmp_S3EnhJul_LIC_NQ30_key2'),
    'cmp60': (60, SCRATCH / 'cmp_S3EnhJul_LIC_NQ60_key2'),
    'key88': (88, RUNS / 'key_Strategy3Enh_Enhanced_LIC_key'),
    'key5': (5, RUNS / 'key_Strategy3Enh_Enhanced_LIC_m5_key'),
}
SAFE_META_FIELDS = (
    'instrument', 'bar_type', 'bar_value', 'from', 'to', 'trading_hours',
    'textBox', 'PART_editor',
)
assert all(not any(bad in name.lower() for bad in ('licen', 'key', 'fp'))
           for name in SAFE_META_FIELDS)
SAFE_META = re.compile(
    r'("(?:' + '|'.join(SAFE_META_FIELDS) + r')")\s*:\s*("(?:[^"\\]|\\.)*"|true\b|false\b|null\b|\d+)'
)


@dataclass(frozen=True)
class Trade:
    number: int
    instrument: str
    side: int
    quantity: int
    ep: float
    xp: float
    entry: datetime
    exit: datetime
    es: str
    xs: str
    pnl: float
    commission: float
    mae: float
    mfe: float
    points: float
    mode: str

    @property
    def entry_id(self):
        return (self.entry, self.side)


def load_trades(directory):
    path = directory / 'trades.csv'
    if not path.is_file():
        return []
    with path.open(newline='') as handle:
        return [Trade(int(r[0]), r[1], {'Long': 1, 'Short': -1}[r[2]], int(r[3]),
                      float(r[4]), float(r[5]), datetime.fromisoformat(r[6]),
                      datetime.fromisoformat(r[7]), r[8], r[9], *map(float, r[10:15]), r[15])
                for r in csv.reader(handle) if r]


def load_run_settings(directory):
    safe = {}
    with (directory / 'meta.json').open() as handle:
        for line in handle:
            for item in SAFE_META.finditer(line):
                field, value = map(json.loads, item.groups())
                safe.setdefault(field, value)  # Retain the first (run-input) instrument.
    return safe


def counts(items):
    return dict(sorted(Counter(items).items()))


def at(value):
    return value.strftime('%H:%M:%S')


def main():
    all_trades = {}
    for name, (minutes, path) in ORACLES.items():
        print(f'\n{name}: {minutes} minute | {path}')
        print('  allowlisted settings:', load_run_settings(path))
        rows = load_trades(path)
        all_trades[name] = rows
        if not rows:
            print('  no usable trades')
            continue
        print(f'  {len(rows)} trades; first #{rows[0].number} at {rows[0].entry}; '
              f'last #{rows[-1].number} at {rows[-1].exit}; net {sum(t.pnl for t in rows):g}')
        assert len({t.entry_id for t in rows}) == len(rows)
        print('  instrument / quantity / commission / mode:',
              counts((t.instrument, t.quantity, t.commission, t.mode) for t in rows))
        print('  dollars per point:', counts(round(t.pnl / t.points, 6) for t in rows if t.points))
        print('  weekday:', counts(t.entry.strftime('%w %a') for t in rows))
        print('  entry time / side:', counts((at(t.entry), t.es, t.side) for t in rows))
        print('  exit time / name:', counts((at(t.exit), t.xs) for t in rows))
        print('  trades per Central date:', counts(counts(t.entry.date() for t in rows).values()))
        # All entries are in the same CME session as the corresponding Central date here.
        assert all(t.entry.date() == t.exit.date() and t.entry.hour < 17 for t in rows)
        print('  holding minutes by exit:', {label: counts(int((t.exit - t.entry).total_seconds() / 60)
              for t in rows if t.xs == label) for label in sorted({t.xs for t in rows})})
        pairs = [(t, u) for t, u in zip(rows, rows[1:]) if t.entry.date() == u.entry.date()]
        print(f'  same-date pairs {len(pairs)}; simultaneous opposite-side '
              f'at same price {sum(t.exit == u.entry and t.xp == u.ep and t.side == -u.side for t, u in pairs)}')
        print('  same-date reversals by prior exit name:', counts(t.xs for t, _ in pairs))
    full = {t.entry_id: t for t in all_trades['doc5']}
    suffix = [t for t in all_trades['doc5'] if t.entry.date() >= datetime(2025, 11, 1).date()]
    comparable = lambda a, b: vars(a) | {'number': b.number} == vars(b)
    print(f'\n5-minute shorter run vs primary suffix of {len(suffix)}: '
          f'{sum(t.entry_id in full and comparable(full[t.entry_id], t) for t in all_trades["key5"])} '
          'rows match every field except index')
    m30 = {t.entry.date(): t for t in all_trades['cmp30']}
    m60 = {t.entry.date(): t for t in all_trades['cmp60']}
    days = set(m30) & set(m60)
    print(f'30/60-minute joint dates {len(days)}; same entry open '
          f'{sum(m30[d].ep == m60[d].ep for d in days)}; same direction '
          f'{sum(m30[d].side == m60[d].side for d in days)}')


if __name__ == '__main__':
    main()
