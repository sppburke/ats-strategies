"""Read headerless trade exports and print only explicitly allowed panel settings."""
import csv
import json
import re
import statistics
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

AUDIT = Path("/mnt/data/ats-strategies-backtests/2026-11-17/runs")
CMP = Path("/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/results/cmp_S5Enh_LIC_NQ15_key2")
ORACLES = {
    "range36": AUDIT / "doc_Strategy5_Enhanced_LIC",
    "minute15": CMP,
    "minute44": AUDIT / "key_Strategy5_Enhanced_LIC_key",
}
PANEL_NAMES = (
    "MACDFast MACDSlow MACDSmooth RSSPeriod RSSSmooth RSSSignal DSPeriod "
    "DSUpperThreshold DSLowerThreshold CrossoverBars AllowLongs AllowShorts "
    "UseSessionFilter SessionStartTime SessionEndTime UseWeekFilter TradeWeek1 "
    "TradeWeek2 TradeWeek3 TradeWeek4 TradeWeek5 UseStopLoss StopLossTicks "
    "UseTakeProfit TakeProfitTicks UseTrailingStop TrailActivationTicks TrailStepTicks "
    "UseMACDExit UseDailyProfitTarget DailyProfitTarget UseDailyStopLoss DailyStopLoss "
    "UseMaxDailyTrades MaxDailyTrades UseDrawdownLimit MaxDrawdownPercent"
).split()
ANALYZER_NAMES = (
    "StrategyAnalyzerTabPropertiesPropertyGridEditorBacktestType "
    "instrument bar_type bar_value bars_type bars_value period from to From To "
    "instrument_applied bar_type_applied bar_value_applied from_applied to_applied "
    "trading_hours TradingHoursInstance textBox MarketDataType PART_editor Value "
    "IsStableSession IncludeCommission BacktestCommissionTemplate MaximumBarsLookBack "
    "BarsRequiredToTrade OrderFillResolution IsFillLimitOnTouch Slippage "
    "EntriesPerDirection EntryHandling IsExitOnSessionCloseStrategy SetOrderQuantity TimeInForce"
).split()
ALLOWED = re.compile(
    r'^\s*"(?:(?:Strategy5_Enhanced_LIC|BarsPeriod|NinjaScriptBase|StrategyBase)'
    r'PropertyGridEditorPDEX_(?:PDEX_)?)?('
    + "|".join(PANEL_NAMES + ANALYZER_NAMES) + r')"\s*:\s*(.+?),?\s*$'
)


def trades(path):
    with (path / "trades.csv").open(newline="") as stream:
        rows = list(csv.reader(stream))
    assert rows[0][0] == "0"
    return [
        (int(row[0]), row[1], 1 if row[2] == "Long" else -1, int(row[3]),
         round(float(row[4]) * 4), round(float(row[5]) * 4),
         datetime.fromisoformat(row[6]), datetime.fromisoformat(row[7]),
         row[8], row[9], float(row[10]), float(row[11]))
        for row in rows
    ]


def session(stamp):
    return stamp.date() + timedelta(days=stamp.hour >= 17)


def settings(path):
    values = {}
    with (path / "meta.json").open() as stream:
        for line in stream:
            matched = ALLOWED.match(line)
            if matched:
                k, v = matched.groups()
                values.setdefault(k, json.loads(v))
    return values


def profile(path):
    rows = trades(path)
    print(f"n={len(rows)} entry {rows[0][6]} .. {rows[-1][6]} exit through {max(t[7] for t in rows)}")
    print("instrument, side, quantity, entry labels:", Counter((t[1], t[2], t[3], t[8]) for t in rows))
    print("exit counts:", Counter(t[9] for t in rows))
    print("exit breakdown by side:", Counter((t[2], t[9]) for t in rows))
    print("entry weekday:", sorted(Counter(t[6].strftime("%a") for t in rows).items()))
    print("entry hour:", sorted(Counter(t[6].hour for t in rows).items()))
    print("exit hour:", sorted(Counter(t[7].hour for t in rows).items()))
    print("exit ticks, signed, most frequent:", Counter((t[9], t[2] * (t[5] - t[4])) for t in rows).most_common(15))
    print("dollars per point:", Counter(round(t[10] / (t[2] * (t[5] - t[4]) / 4), 8) for t in rows if t[5] != t[4]))
    print("net, commissions:", sum(t[10] for t in rows), sum(t[11] for t in rows))
    for name, groups in (("calendar days", Counter(t[6].date() for t in rows)),
                         ("CME sessions", Counter(session(t[6]) for t in rows))):
        print(f"{name}={len(groups)} trades min/median/max={min(groups.values())}/{statistics.median(groups.values())}/{max(groups.values())}")
    holds = [(t[7] - t[6]).total_seconds() / 60 for t in rows]
    print("same stamp (by exit):", Counter(t[9] for t in rows if t[6] == t[7]))
    print("hold minutes median/max:", statistics.median(holds), max(holds))
    pairs = list(zip(rows, rows[1:]))
    print("overlaps and exit=next-entry:", sum(b[6] < a[7] for a, b in pairs),
          Counter((a[9], a[2] == b[2]) for a, b in pairs if b[6] == a[7]))
    print("session-close clocks:", Counter(t[7].time() for t in rows if t[9] == "Exit on session close"))
    for period in (15, 44):
        print(f"{period}-minute entry residues from 17:00:",
              Counter(((t[6].hour - 17) % 24 * 60 + t[6].minute) % period for t in rows).most_common(8))
    for k, v in settings(path).items():
        print(f"  {k} = {v!r}")


if __name__ == "__main__":
    for name, path in ORACLES.items():
        print(f"\n{name}")
        profile(path)
