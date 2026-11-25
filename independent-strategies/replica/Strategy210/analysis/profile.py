#!/usr/bin/env python3
"""Profile the four headerless trade exports and show only safe panel settings."""
import csv
import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from statistics import median

RUNS = Path('/mnt/data/ats-strategies-backtests/2026-11-17/runs')
RUN_NAMES = ('doc_Strategy210A_LIC', 'doc_Strategy210B_LIC', 'key_Strategy210A_LIC_key', 'key_Strategy210B_LIC_key')
SETTING_NAMES = frozenset('Window LaminarRe TurbulentRe MinFlowAtr MaxFlowAtr StopAtrMult TargetAtrMult '
                          'DailyLossLimit MaxTradesPerDay StartTime EndTime MaxPyramidContracts ReverseSignals '
                          'CalendarCells StrategyAnalyzerTabPropertiesPropertyGridEditorBacktestType textBox '
                          'MarketDataType PART_editor Value From To TradingHoursInstance IsStableSession '
                          'IncludeCommission BacktestCommissionTemplate MaximumBarsLookBack BarsRequiredToTrade '
                          'OrderFillResolution IsFillLimitOnTouch Slippage EntriesPerDirection EntryHandling '
                          'IsExitOnSessionCloseStrategy SetOrderQuantity TimeInForce Calculate'.split())


SETTING_FIELD = re.compile(r'^\s*"(?P<field>[^"\\]+)"\s*:\s*')


def settings(path, include_lines=False):
    result = {}
    with path.open() as stream:
        for line_no, line in enumerate(stream, 1):
            match = SETTING_FIELD.match(line)
            if match is None:
                continue
            field = match.group('field')
            if any(part in field.lower() for part in ('licen', 'key', 'fp')):
                continue
            name = field.rsplit('PDEX_', 1)[-1]
            if name not in SETTING_NAMES:
                continue
            value = json.loads(line[match.end():].strip().removesuffix(','))
            result[name] = (line_no, value) if include_lines else value
    return result

def trades(path):
    with path.open(newline='') as stream:
        for row in csv.reader(stream):
            yield (int(row[0]), 1 if row[2] == 'Long' else -1, int(row[3]), float(row[4]), float(row[5]),
                   datetime.fromisoformat(row[6]), datetime.fromisoformat(row[7]), row[8], row[9], float(row[10]))


def profile(name):
    directory = RUNS / name
    print('\n' + name, json.dumps(settings(directory / 'meta.json'), sort_keys=True))
    rows = list(trades(directory / 'trades.csv'))
    by_day = defaultdict(list)
    print(f'{len(rows)} trades; first/last rows {rows[0]} / {rows[-1]}')
    print('side, quantity, entry signal and exit label counts', Counter((r[1], r[2], r[7], r[8]) for r in rows))
    print('entry hours', sorted(Counter(r[5].hour for r in rows).items()))
    print('exit hours', sorted(Counter(r[6].hour for r in rows).items()))
    print('entry weekdays', sorted(Counter(r[5].strftime('%A') for r in rows).items()))
    print('earliest/latest entry/exit wall clock', min(r[5].time() for r in rows), max(r[5].time() for r in rows),
          min(r[6].time() for r in rows), max(r[6].time() for r in rows))
    print('entry time top counts', Counter(r[5].strftime('%H:%M') for r in rows).most_common(10))
    print('exit time top counts', Counter(r[6].strftime('%H:%M') for r in rows).most_common(10))
    print('session-close exit times', Counter(r[6].strftime('%H:%M:%S') for r in rows if r[8] == 'Exit on session close'))
    holds = [(r[6] - r[5]).total_seconds() / 60 for r in rows]
    print('hold minutes min/median/max and most common', min(holds), median(holds), max(holds), Counter(holds).most_common(8))
    print('net and P&L per point', sum(r[9] for r in rows), Counter(round(r[9] / ((r[4] - r[3]) * r[1] * r[2]), 4) for r in rows if r[4] != r[3]))
    for row in rows:
        by_day[row[5].date()].append(row)
    print('entry counts per date (same as session for these daytime fills)', sorted(Counter(map(len, by_day.values())).items()))
    prior = [(a, b) for a, b in zip(rows, rows[1:]) if a[5].date() == b[5].date()]
    reentry = Counter((b[5] - a[6]).total_seconds() / 60 for a, b in prior)
    print('same-day re-entry gap minutes top counts and overlaps', reentry.most_common(12), sum(v for k, v in reentry.items() if k < 0))
    breaches = Counter()
    for items in by_day.values():
        total = 0
        for row in items:
            if total <= -1000:
                breaches['next entry after realized <= -1000'] += 1
            total += row[9]
        if total <= -1000:
            breaches['day ends realized <= -1000'] += 1
    print('daily loss checks', breaches)


if __name__ == '__main__':
    for run in RUN_NAMES:
        profile(run)
