#!/usr/bin/env python3
"""Characterize the Enhanced trade exports and read allowlisted Analyzer settings."""

import csv
import hashlib
import json
from collections import Counter
from datetime import datetime, time, timedelta
from pathlib import Path

RUNS = Path("/mnt/data/ats-strategies-backtests/2026-11-17/runs")
CLASS = "Strategy120a_Enhanced_LIC"
PRIMARY = RUNS / f"doc_{CLASS}"
SHORT = RUNS / f"key_{CLASS}_key"
FIT = RUNS / f"fit_{CLASS}"
RUN_DIRS = (PRIMARY, SHORT, *sorted(RUNS.glob(f"fit_{CLASS}*")))
PANEL = (
    "AtrPeriod", "StopAtrMult", "TargetAtrMult", "MaxBarsInTrade", "EntryHour",
    "EntryMinute", "EnableLong", "EnableShort", "FallbackStopTicks",
    "FallbackTargetTicks", "EnableRegimeFilter", "RegimeEmaPeriod",
)
ANALYZER = (
    "StrategyAnalyzerTabPropertiesPropertyGridEditorBacktestType", "textBox",
    "MarketDataType", "PART_editor", "Value", "From", "To", "TradingHoursInstance",
    "IsStableSession", "IncludeCommission", "BacktestCommissionTemplate",
    "MaximumBarsLookBack", "BarsRequiredToTrade", "OrderFillResolution",
    "IsFillLimitOnTouch", "Slippage", "EntriesPerDirection", "EntryHandling",
    "IsExitOnSessionCloseStrategy", "SetOrderQuantity", "TimeInForce",
)
BLOCKED_FIELD_FRAGMENTS = ("licen", "key", "fp")
SESSION_OPEN = time(17)


def permitted_fields(pairs):
    return {
        name: value for name, value in pairs
        if not any(fragment in name.lower() for fragment in BLOCKED_FIELD_FRAGMENTS)
    }


def analyzer_settings(run):
    with (run / "meta.json").open() as stream:
        metadata = json.load(stream, object_pairs_hook=permitted_fields)
    allowed = set(PANEL + ANALYZER)
    actual = metadata["settings_actual"]
    result = {}
    for field, value in actual.items():
        name = field if field in allowed else field.rsplit("_", 1)[-1]
        if name in allowed:
            result[name] = value
    return result


def load_trades(run):
    with (run / "trades.csv").open(newline="") as stream:
        return [
            dict(
                index=int(row[0]), instrument=row[1], side=row[2], quantity=int(row[3]),
                ep=float(row[4]), xp=float(row[5]), e=datetime.fromisoformat(row[6]),
                x=datetime.fromisoformat(row[7]), entry_name=row[8], exit_name=row[9],
                pnl=float(row[10]), commission=float(row[11]), mae=float(row[12]),
                mfe=float(row[13]), points=float(row[14]), mode=row[15],
            )
            for row in csv.reader(stream) if row
        ]


def session_day(stamp):
    return stamp.date() + timedelta(days=stamp.time() > SESSION_OPEN)


def ordered_counts(values):
    return dict(sorted(Counter(values).items()))


def describe(trades):
    date_counts = Counter(trade["e"].date() for trade in trades)
    session_counts = Counter(session_day(trade["e"]) for trade in trades)
    print(f"  Entry stamps {trades[0]['e']} through {trades[-1]['e']}")
    print(f"  Entry clock {ordered_counts(t['e'].strftime('%H:%M') for t in trades)}")
    print(f"  Exit clock  {ordered_counts(t['x'].strftime('%H:%M') for t in trades)}")
    print(f"  Entry weekday {ordered_counts(t['e'].strftime('%a') for t in trades)}")
    print(f"  Exit weekday  {ordered_counts(t['x'].strftime('%a') for t in trades)}")
    print(f"  Calendar-date and session frequencies {ordered_counts(date_counts.values())} "
          f"and {ordered_counts(session_counts.values())}")
    print(f"  Same-session re-entries {sum(count - 1 for count in session_counts.values())}")
    print(f"  Entry signals {ordered_counts(t['entry_name'] for t in trades)}; "
          f"exit names {ordered_counts(t['exit_name'] for t in trades)}")
    print(f"  Side {ordered_counts(t['side'] for t in trades)}; "
          f"size {ordered_counts(t['quantity'] for t in trades)}")
    print(f"  Holding minutes {ordered_counts(int((t['x'] - t['e']).total_seconds() / 60) for t in trades)}")
    print(f"  $/point {ordered_counts(round(t['pnl'] / t['points'], 6) for t in trades if t['points'])}; "
          f"net {sum(t['pnl'] for t in trades):.2f}; commission {sum(t['commission'] for t in trades):.2f}")
    assert trades[0]["index"] == 0


def main():
    signatures = {}
    settings_seen = []
    for run in RUN_DIRS:
        trades = load_trades(run)
        signature = hashlib.sha256((run / "trades.csv").read_bytes()).hexdigest()
        settings = analyzer_settings(run)
        print(f"{run.name}: {len(trades)}, export instruments "
              f"{sorted({trade['instrument'] for trade in trades})}, SHA-256 {signature}")
        if signature not in signatures:
            signatures[signature] = run.name
            describe(trades)
        else:
            print(f"  Same bytes as {signatures[signature]}")
        if run.name.endswith("__ZC"):
            print(f"  Evening fills {[(str(t['e']), str(t['x']), t['exit_name']) for t in trades if t['e'].hour >= 17]}")
        if settings not in settings_seen:
            settings_seen.append(settings)
            print(f"  Panel and Analyzer fields, group {len(settings_seen)}: {json.dumps(settings, sort_keys=True)}")
        else:
            print(f"  Panel and Analyzer fields, group {settings_seen.index(settings) + 1}")


if __name__ == "__main__":
    main()
