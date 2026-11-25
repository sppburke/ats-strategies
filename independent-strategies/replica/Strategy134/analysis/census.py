"""Characterize all Strategy 134 oracles and save allowlisted replay settings."""

import hashlib
import json
import re
from collections import Counter
from statistics import median

from common import AUDIT, FIT_PREFIX, HERE, PRIMARY, SHORT_RUN, grid_stamp, oracle, session_start

INVENTORY = HERE / 'inventory.json'
FIELDS = frozenset({
    'textBox', 'MarketDataType', 'PART_editor', 'Value', 'From', 'To', 'TradingHoursInstance',
    'instrument_applied', 'bar_type_applied', 'bar_value_applied', 'from_applied', 'to_applied',
    'EnableTimeFilter', 'StartTime', 'EndTime', 'FlattenAtWindowEnd', 'Quantity', 'Direction',
    'SwingStrength', 'IncludeCommission', 'MaximumBarsLookBack', 'BarsRequiredToTrade',
    'OrderFillResolution', 'IsFillLimitOnTouch', 'Slippage', 'EntriesPerDirection',
    'EntryHandling', 'IsExitOnSessionCloseStrategy', 'SetOrderQuantity', 'TimeInForce',
    'StrategyAnalyzerTabPropertiesPropertyGridEditorBacktestType', 'IsStableSession',
    'BacktestCommissionTemplate',
})
FIELD_START = re.compile(r'^\s*"([^"]+)"\s*:\s*')


def settings(path, line_numbers=None):
    """Read only the specified UI fields. Skip all others, including sensitive fields."""
    found = {}
    with path.open(encoding='utf-8-sig') as source:
        for number, line in enumerate(source, 1):
            field = FIELD_START.match(line)
            if field is None:
                continue
            name = field[1]
            if any(term in name.casefold() for term in ('licen', 'key', 'fp')):
                continue
            name = name.rsplit('PDEX_', 1)[-1]
            if name not in FIELDS:
                continue
            found[name] = json.JSONDecoder().raw_decode(line[field.end():])[0]
            if line_numbers is not None:
                line_numbers[name] = number
    return found


def describe_primary(trades):
    print('\nPRIMARY TRADE PROFILE')
    fields = {
        'side': lambda t: 'Long' if t.side == 1 else 'Short',
        'quantity': lambda t: t.quantity,
        'entry names': lambda t: t.entry_name,
        'exit names': lambda t: t.exit_name,
        'entry hour (CT)': lambda t: t.entry.hour,
        'exit hour (CT)': lambda t: t.exit.hour,
        'entry stamps (CT)': lambda t: t.entry.strftime('%H:%M'),
        'exit stamps (CT)': lambda t: t.exit.strftime('%H:%M'),
        'entry weekdays': lambda t: t.entry.strftime('%A'),
        'exit weekdays': lambda t: t.exit.strftime('%A'),
        'entry years': lambda t: t.entry.year,
        'holding minutes': lambda t: int((t.exit - t.entry).total_seconds() / 60),
        'P&L per contract point': lambda t: round(t.pnl / (t.points * t.quantity), 8) if t.points else 'flat',
        'commission dollars': lambda t: t.commission,
    }
    for label, get_value in fields.items():
        print(f'{label}: {sorted(Counter(map(get_value, trades)).items(), key=lambda x: str(x[0]))}')
    per_date = Counter(t.entry.date() for t in trades)
    per_session = Counter(session_start(t.entry) for t in trades)
    same_session = [(a, b) for a, b in zip(trades, trades[1:])
                    if session_start(a.entry) == session_start(b.entry)]
    print('Trades per active calendar date:', sorted(Counter(per_date.values()).items()))
    print('Trades per active CME session:', sorted(Counter(per_session.values()).items()))
    print('Same-session reentries by previous-exit to next-entry bar minutes:',
          sorted(Counter(int((b.entry - a.exit).total_seconds() / 60) for a, b in same_session).items()))
    print('Same-session reentries by sides:', sorted(Counter((a.side, b.side) for a, b in same_session).items()))
    print('Cross-session trades:', sum(session_start(t.entry) != session_start(t.exit) for t in trades))
    print('Median holding minutes:', median((t.exit - t.entry).total_seconds() / 60 for t in trades))
    for label, stamps in [('entry', [t.entry for t in trades]), ('exit', [t.exit for t in trades])]:
        off = [t for t in stamps if grid_stamp(t) != t]
        print(f'17:00 grid on {label}: {len(stamps) - len(off)}/{len(stamps)}; off grid = {off}')


def main():
    runs = [PRIMARY, SHORT_RUN, *sorted(directory for directory in AUDIT.glob(FIT_PREFIX + '*')
                                       if directory.name == FIT_PREFIX or directory.name.startswith(FIT_PREFIX + '__'))]
    inventory = []
    by_digest = {}
    for run in runs:
        readback = settings(run / 'meta.json')
        trades = oracle(run)
        instruments = sorted({t.instrument for t in trades})
        digest = hashlib.sha256((run / 'trades.csv').read_bytes()).hexdigest()
        first = by_digest.setdefault(digest, run.name)
        different = f' [same trade bytes as {first}]' if first != run.name else ''
        print(f'{run.name}: {instruments} {len(trades)} rows, net ${sum(t.pnl for t in trades):,.2f}, '
              f'UI instrument {readback.get("textBox")}, {readback.get("from_applied")} '
              f'to {readback.get("to_applied")}{different}')
        inventory.append({'run': run.name, 'instrument_rows': instruments, 'trade_count': len(trades),
                          'sha256': digest, 'settings': readback})
    INVENTORY.write_text(json.dumps(inventory, indent=2) + '\n', encoding='utf-8')
    print('\nPRIMARY ALLOWLISTED SETTINGS')
    print(json.dumps(inventory[0]['settings'], indent=2))
    line_numbers = {}
    settings(PRIMARY / 'meta.json', line_numbers)
    print('Primary metadata line numbers:', line_numbers)
    primary = oracle(PRIMARY)
    describe_primary(primary)
    for run in [SHORT_RUN, AUDIT / (FIT_PREFIX + '__NQ')]:
        sample = oracle(run)
        comparisons = {t.entry: tuple(vars(t).values())[1:] for t in primary}
        identical = sum(comparisons.get(t.entry) == tuple(vars(t).values())[1:] for t in sample)
        print(f'{run.name}: {identical}/{len(sample)} rows equal primary (ignoring index).')


if __name__ == '__main__':
    main()
