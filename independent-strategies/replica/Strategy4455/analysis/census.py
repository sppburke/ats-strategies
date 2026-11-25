"""Summarize headerless trade exports and report their UI-visible run settings."""
import csv
import json
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
import re

AUDIT = Path('/mnt/data/ats-strategies-backtests/2026-11-17/runs')
NQ = Path('/mnt/data/ats-strategies-backtests/2026-11-24-replication/_data/NQ_1min.csv')
ORACLES = {
    'doc5': AUDIT / 'doc_Strategy4455_LIC',
    'cmp15': Path('/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/results/cmp_S4455_LIC_NQ15_key2'),
    'key5': AUDIT / 'key_Strategy4455_LIC_key',
}
VISIBLE = set('''MACDFast MACDSlow MACDSmooth CrossoverBars UseMACDExit UseDailyProfitTarget
DailyProfitTarget UseDailyStopLoss DailyStopLoss UseMaxDailyTrades MaxDailyTrades UseDrawdownLimit
MaxDrawdownPercent ADXPeriod ADXThreshold RSSPeriod RSSSmooth RSSSignal DSPeriod DSUpperThreshold
DSLowerThreshold UseADXFilter UseDoubleStochFilter RequireAllFilters AllowLongs AllowShorts
UseSessionFilter SessionStartTime SessionEndTime UseWeekFilter TradeWeek1 TradeWeek2 TradeWeek3
TradeWeek4 TradeWeek5 UseStopLoss StopLossTicks UseTakeProfit TakeProfitTicks UseTrailingStop
TrailActivationTicks TrailStepTicks textBox MarketDataType PART_editor Value From To TradingHoursInstance
IsStableSession IncludeCommission BacktestCommissionTemplate MaximumBarsLookBack BarsRequiredToTrade
OrderFillResolution IsFillLimitOnTouch Slippage EntriesPerDirection EntryHandling
IsExitOnSessionCloseStrategy SetOrderQuantity TimeInForce instrument from to bar_type bar_value
status phase trades strategy class_name strategy_name'''.split())
PREFIXES = ("Strategy4455_LICPropertyGridEditorPDEX_", "BarsPeriodPropertyGridEditorPDEX_PDEX_",
            "NinjaScriptBasePropertyGridEditorPDEX_", "StrategyBasePropertyGridEditorPDEX_")
FIELD_NAME = re.compile(r'^\s*"([A-Za-z_][A-Za-z_0-9]*)"\s*:\s*')
SCALAR = re.compile(r'("[^"\n]*"|true|false|null|-?\d+(?:\.\d+)?)\s*,?\s*$')
DAY = timedelta(days=1)
WEEKDAYS = ('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun')


def read_trades(path):
    with (path / 'trades.csv').open(newline='') as f:
        return [tuple([int(x[0]), x[1], 1 if x[2] == 'Long' else -1, int(x[3]),
                       float(x[4]), float(x[5]), datetime.fromisoformat(x[6]),
                       datetime.fromisoformat(x[7]), x[8], x[9], *map(float, x[10:15]), x[15]])
                for x in csv.reader(f)]


def session_day(t):
    d = t.date()
    if t.hour >= 17:
        d += DAY
    return d + DAY * ({5: 2, 6: 1}.get(d.weekday(), 0))


def settings(path):
    selected = {}
    with (path / 'meta.json').open() as f:
        for line in f:
            field = FIELD_NAME.match(line)
            if not field:
                continue
            name = field[1]
            if any(part in name.lower() for part in ("licen", "key", "fp")):
                continue
            for prefix in PREFIXES:
                if name.startswith(prefix):
                    name = name[len(prefix):]
                    break
            if name in VISIBLE:
                value = SCALAR.match(line, field.end())
                if value:
                    selected[name] = json.loads(value[1])
    return selected


def ordered(values):
    return dict(sorted(Counter(values).items()))


def main():
    defaults = settings(ORACLES['doc5'])
    for name, path in ORACLES.items():
        trades = read_trades(path)
        holds = sorted((t[7] - t[6]).total_seconds() / 60 for t in trades)
        gaps = Counter((t[6] - p[7]).total_seconds() / 60 for p, t in zip(trades, trades[1:]))
        print(name, path, 'trades', len(trades), 'first/last id', trades[0][0], trades[-1][0])
        print('entry span', trades[0][6], trades[-1][6], 'net', sum(t[10] for t in trades))
        print('side/entry', ordered(t[8] for t in trades), 'exits', ordered(t[9] for t in trades))
        print('exit by side', ordered((t[8], t[9]) for t in trades))
        print('quantity', ordered(t[3] for t in trades), 'dollars per point',
              ordered(t[10] / t[14] for t in trades if t[14]))
        print('entry hours', ordered(t[6].hour for t in trades))
        print('entry weekdays', {day: sum(t[6].weekday() == i for t in trades) for i, day in enumerate(WEEKDAYS)})
        print('entry calendar day count distribution', ordered(Counter(t[6].date() for t in trades).values()))
        print('entry session day count distribution', ordered(Counter(session_day(t[6]) for t in trades).values()))
        print('same-bar exits', ordered(t[9] for t in trades if t[6] == t[7]))
        print('hold minutes p0/p25/p50/p75/p95/p100', [holds[round(p * (len(holds) - 1))] for p in (0,.25,.5,.75,.95,1)])
        print('re-entry gap most common minutes', gaps.most_common(12), 'overlap', sum(n for g,n in gaps.items() if g < 0),
              'same stamp:', ordered((p[9], p[8] == t[8]) for p,t in zip(trades,trades[1:]) if p[7] == t[6]))
        print('session exit times', ordered(t[7].strftime('%H:%M') for t in trades if t[9] == 'Exit on session close'))
        print('profit points by exit (most common)', {label: Counter(t[14] for t in trades if t[9] == label).most_common(6)
              for label in sorted({t[9] for t in trades})})
        params = settings(path)
        print('visible settings' if name == 'doc5' else 'visible differences',
              json.dumps({k: v for k, v in params.items() if name == 'doc5' or defaults.get(k) != v}, sort_keys=True))
        print('visible fields missing vs doc5', ', '.join(sorted(defaults.keys() - params.keys())))
        print()


if __name__ == '__main__':
    main()
