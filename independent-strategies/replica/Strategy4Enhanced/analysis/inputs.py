"""Read the supplied trades and minute data without changing the originals."""

import csv
import datetime as dt
import json
import re
from dataclasses import dataclass
from pathlib import Path


RUNS = Path("/mnt/data/ats-strategies-backtests/2026-11-17/runs")
MINUTE_DATA = Path("/mnt/data/ats-strategies-backtests/2026-11-24-replication/_data/NQ_1min.csv")
COMPARISON = Path("/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/results")
ORACLES = {
    "range36": (RUNS / "doc_Strategy4_Enhanced_LIC", None, "2026-08-13", "2026-11-13"),
    "minute15": (COMPARISON / "cmp_S4Enh_LIC_NQ15_key2", 15, "2023-01-01", "2026-11-13"),
    "minute5": (RUNS / "key_Strategy4_Enhanced_LIC_key", 5, "2025-11-01", "2026-11-13"),
}

TICK_SIZE = 0.25
DOLLARS_PER_TICK = 5
SLIPPAGE = 2
STOP_TICKS = 40
TARGET_TICKS = 80
MACD_FAST, MACD_SLOW, MACD_SMOOTH = 12, 26, 9
ADX_PERIOD, ADX_THRESHOLD = 14, 25
BARS_REQUIRED = 30
WARMUP = 300
STOP = "Stop loss"
TARGET = "Profit target"
SESSION_CLOSE = "Exit on session close"
SESSION_OPEN = dt.time(17)
SESSION_END = dt.time(16)

VISIBLE_FIELDS = set("""
    MACDFast MACDSlow MACDSmooth ADXPeriod ADXThreshold AllowLongs AllowShorts
    UseSessionFilter SessionStartTime SessionEndTime UseWeekFilter TradeWeek1
    TradeWeek2 TradeWeek3 TradeWeek4 TradeWeek5 UseStopLoss StopLossTicks
    UseTakeProfit TakeProfitTicks UseTrailingStop TrailActivationTicks TrailStepTicks
    UseDailyProfitTarget DailyProfitTarget UseDailyStopLoss DailyStopLoss
    UseMaxDailyTrades MaxDailyTrades UseDrawdownLimit MaxDrawdownPercent
    StrategyAnalyzerTabPropertiesPropertyGridEditorBacktestType textBox
    MarketDataType PART_editor Value From To TradingHoursInstance IsStableSession
    Calculate IncludeCommission BacktestCommissionTemplate MaximumBarsLookBack
    BarsRequiredToTrade OrderFillResolution IsFillLimitOnTouch Slippage
    EntriesPerDirection EntryHandling IsExitOnSessionCloseStrategy
    SetOrderQuantity TimeInForce
""".split())
FIELD = re.compile(r'^\s*"([^"]+)"\s*:\s*')


@dataclass(frozen=True)
class Trade:
    number: int
    instrument: str
    side: int
    qty: int
    entry_price: int
    exit_price: int
    entry: dt.datetime
    exit: dt.datetime
    signal: str
    exit_name: str
    pnl: float
    commission: float
    mae: float
    mfe: float
    points: float
    mode: str


@dataclass(frozen=True)
class Bar:
    time: dt.datetime
    open: int
    high: int
    low: int
    close: int
    session_last: bool


def session_date(stamp):
    return stamp.date() + dt.timedelta(days=(stamp.time() >= SESSION_OPEN))


def price_ticks(price):
    return round(float(price) / TICK_SIZE)


def load_trades(directory):
    with (directory / "trades.csv").open(newline="") as handle:
        return [
            Trade(int(r[0]), r[1], {"Long": 1, "Short": -1}[r[2]], int(r[3]),
                  price_ticks(r[4]), price_ticks(r[5]),
                  dt.datetime.fromisoformat(r[6]), dt.datetime.fromisoformat(r[7]),
                  r[8], r[9], *(float(v) for v in r[10:15]), r[15])
            for r in csv.reader(handle)
        ]


def visible_meta(directory):
    """Extract allow-listed scalar fields from the pretty-printed audit JSON."""
    result = {}
    with (directory / "meta.json").open() as handle:
        for line in handle:
            match = FIELD.match(line)
            if match is None:
                continue
            name = match[1]
            if any(fragment in name.lower() for fragment in ("licen", "key", "fp")):
                continue
            name = name.rsplit("PDEX_", 1)[-1]
            if name in VISIBLE_FIELDS:
                result[name] = json.loads(line[match.end():].strip().rstrip(","))
    return result


def minute_sessions(first, last):
    today = None
    rows = []
    with MINUTE_DATA.open(newline="") as handle:
        reader = csv.reader(handle)
        assert next(reader)[:5] == ["time", "open", "high", "low", "close"]
        for stamp, open_, high, low, close, _ in reader:
            if stamp[:10] < first:
                continue
            if stamp[:10] > last:
                break
            time = dt.datetime.fromisoformat(stamp)
            day = session_date(time)
            if day != today and rows:
                yield today, rows
                rows = []
            today = day
            rows.append((time, price_ticks(open_), price_ticks(high), price_ticks(low), price_ticks(close)))
    if rows:
        yield today, rows


def load_bars(period, first, last):
    bars = []
    for day, rows in minute_sessions(first, last):
        start = dt.datetime.combine(day - dt.timedelta(days=1), SESSION_OPEN)
        ordinary_end = dt.datetime.combine(day, SESSION_END)
        last_minute = rows[-1][0]
        # Minutes ending just before 16:00 still belong to the bar stamped 16:00.
        # Holiday sessions ending before 15:00 can truncate the last minute bar.
        end = last_minute if last_minute.hour < 15 else ordinary_end
        current = None
        for time, open_, high, low, close in rows:
            offset = (time - start) // dt.timedelta(minutes=1)
            bucket = min(start + dt.timedelta(minutes=((offset + period - 1) // period) * period),
                         end)
            if current is None or current[0] != bucket:
                if current is not None:
                    bars.append(Bar(*current, False))
                current = [bucket, open_, high, low, close]
            else:
                current[2] = max(current[2], high)
                current[3] = min(current[3], low)
                current[4] = close
        if current is not None:
            bars.append(Bar(*current, True))
    return bars
