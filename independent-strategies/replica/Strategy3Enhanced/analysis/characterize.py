"""Census of headerless trades and whitelisted Strategy Analyzer settings."""
import csv
import datetime as dt
import hashlib
import json
from collections import Counter
from pathlib import Path

AUDIT = Path('/mnt/data/ats-strategies-backtests/2026-11-17/runs')
COMPARE = Path('/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/results')
DATA = Path('/mnt/data/ats-strategies-backtests/2026-11-24-replication/_data/NQ_1min.csv')
CLASS = 'Strategy3_Enhanced_LIC'
ORACLES = {
    'doc': AUDIT / ('doc_' + CLASS),
    '30m': COMPARE / 'cmp_S3Enh_LIC_NQ30_key2',
    '60m': COMPARE / 'cmp_S3Enh_LIC_NQ60_key2',
    'key': AUDIT / ('key_' + CLASS + '_key'),
}
FIT = ('', '6B', '6E', '6J', 'CL', 'ES', 'GC', 'HG', 'NG', 'NQ', 'RTY', 'SI', 'YM', 'ZB', 'ZC', 'ZN', 'ZS', 'ZW')
for symbol in FIT:
    ORACLES['fit' + ('_' + symbol if symbol else '')] = AUDIT / ('fit_' + CLASS + ('__' + symbol if symbol else ''))
PERIOD = {'doc': 88, '30m': 30, '60m': 60, 'key': 88}
PANEL = frozenset('PFEPeriod PFESmoothing UseStopLoss StopLossTicks UseTakeProfit TakeProfitTicks MaxDailyTrades DailyLossLimit UseSessionFilter UseVolExpansionFilter VolExpansionThreshold UseThinAirFilter ThinAirPriceMoveMult ThinAirVolumeRatio UseTrendCompression TrendCompPFEMin TrendCompATRMax UseStopCascade CascadeBarRangeMult CascadeRetracementMin UseWinStreakPause WinStreakPauseAfter ShowSessionBackground ShowVolRegimeOnBars ShowEntryArrows ShowStatusOverlay ShowColorLegend ShowBarLabels'.split())
SETTINGS = frozenset('textBox Value PART_editor From To TradingHoursInstance IsStableSession IncludeCommission BacktestCommissionTemplate MaximumBarsLookBack BarsRequiredToTrade OrderFillResolution IsFillLimitOnTouch Slippage EntriesPerDirection EntryHandling IsExitOnSessionCloseStrategy SetOrderQuantity TimeInForce MarketDataType StrategyAnalyzerTabPropertiesPropertyGridEditorBacktestType'.split())
APPLIED = frozenset('instrument_applied bar_type_applied bar_value_applied from_applied to_applied instrument bar_type bar_value from to'.split())


def read_trades(directory):
    with (directory / 'trades.csv').open(newline='') as handle:
        return list(csv.reader(handle))


def selected_meta(directory):
    # Select UI field names only, without consulting the corresponding value for any excluded field.
    with (directory / 'meta.json').open() as handle:
        meta = json.load(handle, object_pairs_hook=lambda pairs: {
            name: value for name, value in pairs
            if not any(part in name.lower() for part in ('licen', 'key', 'fp'))
        })

    def visit(node, exposed):
        if isinstance(node, dict):
            for name in node:
                field = name.rsplit('PDEX_', 1)[-1]
                if field in PANEL or field in SETTINGS or field in APPLIED:
                    exposed[field] = node[name]
                elif isinstance(node[name], (dict, list)):
                    visit(node[name], exposed)
        elif isinstance(node, list):
            for item in node:
                visit(item, exposed)
        return exposed

    return visit(meta, {})


def session(stamp):
    return stamp.date() + dt.timedelta(days=stamp.hour >= 17)


def report(name, rows):
    pair = [(dt.datetime.fromisoformat(row[6]), dt.datetime.fromisoformat(row[7])) for row in rows]
    print('range', pair[0], pair[-1], 'net', sum(float(r[10]) for r in rows))
    print('entry side, name, quantity', Counter((r[2], r[8], r[3]) for r in rows))
    print('exit name', Counter(r[9] for r in rows))
    print('pnl per point', Counter(round(float(r[10]) / float(r[14]), 4) for r in rows if float(r[14])))
    print('entry weekdays', sorted(Counter(e.weekday() for e, x in pair).items()))
    print('entry hours', sorted(Counter(e.hour for e, x in pair).items()))
    print('exit hours', sorted(Counter(x.hour for e, x in pair).items()))
    per_time = {}
    for (e, x), row in zip(pair, rows):
        per_time.setdefault(e.strftime('%H:%M'), Counter())[row[2]] += 1
    print('entry close clock [long, short]', [(key, [value['Long'], value['Short']]) for key, value in sorted(per_time.items())])
    for label, group in [('date', lambda e: e.date()), ('session', session)]:
        print('trades per ' + label, sorted(Counter(Counter(group(e) for e, x in pair).values()).items()))
    held = Counter(int((x - e).total_seconds() / 60) for e, x in pair)
    print('hold minutes top, max', held.most_common(14), max(held))
    reentry = Counter((int((e - old_x).total_seconds() / 60), r[9]) for (_, old_x), (e, _), r in zip(pair, pair[1:], rows) if session(old_x) == session(e))
    print('same-session reentry minutes from exit', reentry.most_common(18))
    streak = 0
    after = Counter()
    after_loss_limit = Counter()
    daily = 0
    for i, (row, (e, x)) in enumerate(zip(rows, pair)):
        if i == 0 or e.date() != pair[i-1][0].date():
            streak = 0
            daily = 0
        pnl = float(row[10])
        streak = streak + 1 if pnl > 0 else 0
        daily += pnl
        if i + 1 < len(pair) and x.date() == pair[i+1][0].date():
            if streak >= 3:
                after[(streak, int((pair[i+1][0]-x).total_seconds()/60))] += 1
            if daily <= -1000:
                after_loss_limit[round(daily)] += 1
    print('next entry same date after >=3 consecutive wins (streak, minutes)', after.most_common(15))
    print('next entry same date at <= -1000 realized', sum(after_loss_limit.values()), after_loss_limit.most_common(10))
    for exit_name in Counter(r[9] for r in rows):
        subset = [(r, x.time()) for r, (e, x) in zip(rows, pair) if r[9] == exit_name]
        print(exit_name, 'pnl most common', Counter(float(r[10]) for r, x in subset).most_common(8),
              'exit clock most common', Counter(x.isoformat() for r, x in subset).most_common(5))


def main():
    for name, directory in ORACLES.items():
        print('\n' + name, directory)
        if not (directory / 'trades.csv').exists():
            print('trade export missing')
            continue
        rows = read_trades(directory)
        print('rows', len(rows), 'instruments', Counter(r[1] for r in rows), 'sha256', hashlib.sha256((directory / 'trades.csv').read_bytes()).hexdigest())
        if (directory / 'meta.json').exists():
            meta = selected_meta(directory)
            print('settings', json.dumps({k: v for k, v in meta.items() if k in SETTINGS}, sort_keys=True))
            print('panel', json.dumps({k: v for k, v in meta.items() if k in PANEL}, sort_keys=True))
            print('applied', json.dumps({k: v for k, v in meta.items() if k in APPLIED}, sort_keys=True))
        if name in PERIOD:
            report(name, rows)
    with DATA.open() as handle:
        rows = csv.reader(handle)
        print('\nminute header', next(rows), 'first minute', next(rows))
        for row in rows:
            end = row
        print('last minute', end)


if __name__ == '__main__':
    main()
