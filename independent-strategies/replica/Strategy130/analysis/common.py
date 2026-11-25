"""Local inputs and types. Only allowlisted scalar metadata values are decoded."""
import csv
import datetime as dt
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import NamedTuple

ROOT = Path("/mnt/data/ats-strategies-backtests")
DATA = ROOT / "2026-11-24-replication/_data"
RUNS = ROOT / "2026-11-17/runs"
TICK_BARS = DATA / "bardump/NQ_Tick1000_20260812.csv"
MINUTE_BARS = DATA / "NQ_1min.csv"
PRIMARY = RUNS / "doc_Strategy130_Enhanced_LIC"
SECONDARY = RUNS / "key_Strategy130_Enhanced_LIC_key"
OUTPUT = Path(__file__).resolve().parent

TICK = 0.25
POINT_VALUE = 20
FAST, SLOW, SMOOTH, THRESHOLD, TREND = 12, 26, 9, 2, 200
BARS_REQUIRED = 200
START, END = dt.time(12), dt.time(13, 30)
STOP, ACTIVATE, DISTANCE, FLOOR, CEILING = 50, 100, 60, 50, 100
INSTRUMENT = "NQ DEC26"
LONG, SHORT = 1, -1
SIGNALS = {LONG: "MACDLong", SHORT: "MACDShort"}

META_FIELDS = frozenset("""
Direction Quantity MACDFast MACDSlow MACDSmooth MACDThreshold TrendFilterPeriod
SessionStartHour SessionStartMinute SessionEndHour SessionEndMinute StopLossTicks
TrailActivationTicks TrailDistanceTicks DailyLossFloorTicks DailyProfitCeilingTicks
StrategyAnalyzerTabPropertiesPropertyGridEditorBacktestType textBox MarketDataType
PART_editor Value From To TradingHoursInstance IsStableSession IncludeCommission
BacktestCommissionTemplate MaximumBarsLookBack BarsRequiredToTrade OrderFillResolution
IsFillLimitOnTouch Slippage EntriesPerDirection EntryHandling IsExitOnSessionCloseStrategy
SetOrderQuantity TimeInForce StartBehavior StopTargetHandling Calculate
""".split())
METADATA_PREFIXES = (
    "Strategy130_Enhanced_LICPropertyGridEditorPDEX_",
    "BarsPeriodPropertyGridEditorPDEX_PDEX_",
    "NinjaScriptBasePropertyGridEditorPDEX_",
    "StrategyBasePropertyGridEditorPDEX_",
)


class Bar(NamedTuple):
    time: dt.datetime
    open: float
    high: float
    low: float
    close: float


@dataclass(frozen=True)
class Trade:
    n: int
    instrument: str
    side: int
    qty: int
    ep: float
    xp: float
    et: dt.datetime
    xt: dt.datetime
    entry_name: str
    exit_name: str
    pnl: float
    commission: float
    mae: float
    mfe: float
    points: float
    mode: str


def allowed_meta(run, line_number=None):
    # Match allowlisted property names only. An excluded value is never captured or decoded.
    names = "|".join(sorted(META_FIELDS, key=len, reverse=True))
    prefixes = "|".join(METADATA_PREFIXES)
    item = re.compile(
        r'(?<!\\)"(?:' + prefixes + r')?(' + names + r')"\s*:\s*'
        r'("(?:[^"\\]|\\.)*"|true|false|null|-?\d+(?:\.\d+)?)'
        r'(?=\s*(?:[,}\]]|$))'
    )
    with (run / "meta.json").open() as source:
        return {match[1]: json.loads(match[2])
                for number, line in enumerate(source, 1)
                if line_number is None or number == line_number
                for match in item.finditer(line)}


def load_oracle(run):
    with (run / "trades.csv").open(newline="") as source:
        trades = [
            Trade(
                int(n), ins, {"Long": LONG, "Short": SHORT}[side], int(qty),
                float(ep), float(xp), dt.datetime.fromisoformat(et), dt.datetime.fromisoformat(xt),
                en, xn, float(pnl), float(comm), float(mae), float(mfe), float(points), mode,
            )
            for n, ins, side, qty, ep, xp, et, xt, en, xn, pnl, comm, mae, mfe, points, mode
            in csv.reader(source)
        ]
    assert [trade.n for trade in trades] == list(range(len(trades)))
    return trades


def load_tick_bars():
    with TICK_BARS.open(newline="") as source:
        rows = csv.DictReader(source)
        bars = []
        for i, row in enumerate(rows):
            assert int(row["bar"]) == i
            bars.append(Bar(dt.datetime.fromisoformat(row["time"]),
                            *(float(row[x]) for x in ("open", "high", "low", "close"))))
        return bars


def session_date(time):
    return time.date() + dt.timedelta(days=int(time.hour >= 17))


def index_of(bars):
    return {bar.time: i for i, bar in enumerate(bars)}


def profit_ticks(side, entry, exit_price):
    return round(side * (exit_price - entry) / TICK)
