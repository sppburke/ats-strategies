"""Read the supplied Volumetric bars and public Analyzer trade exports."""
import csv
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = Path(os.environ.get("ATS_REPLICATION_DATA", "/mnt/data/ats-strategies-backtests/2026-11-24-replication/_data"))
BAR_ROOT = DATA / "bardump"
ORACLES = DATA / "oracles_vol"
WINDOWS = {"A": (14500, 53000), "B": (220000, 14500), "C": (94500, 121500)}
BASES = {"A": "Tick1000", "B": "Minute5", "C": "Minute5"}
STARTS = {"2526": "2025-11-01", "2608": "2026-08-13"}
END = "2026-11-13"
TICKS_PER_POINT = 4  # NQ tick size is 0.25 points.
DOLLARS_PER_TICK = 5  # NQ contract multiplier is $20 per point.
BARS_REQUIRED = 2
STOP = 30
TARGET = 160
MAX_BARS = 20
CLOSE_LOC = 0.34
ENTRY_NAME = "ExhFade"


def ticks(text):
    return round(float(text) * TICKS_PER_POINT)


def clock(timestamp):
    return int(timestamp[11:19].replace(":", ""))


def in_window(timestamp, window, end_inclusive=False, start_inclusive=True):
    start, end = window
    now = clock(timestamp)
    after_start = now >= start if start_inclusive else now > start
    before_end = now <= end if end_inclusive else now < end
    return after_start and before_end if start <= end else after_start or before_end


@dataclass(frozen=True)
class Bar:
    i: int
    time: str
    open: int
    high: int
    low: int
    close: int
    volume: int
    buy: int
    sell: int
    delta: int
    maxdelta: int
    mindelta: int
    cumdelta: int
    deltash: int
    deltasl: int
    trades: int
    poc: int

    @property
    def close_loc(self):
        return (self.close - self.low) / (self.high - self.low) if self.high > self.low else None


@dataclass(frozen=True)
class Trade:
    row: tuple
    entry: int
    exit: int

    @property
    def number(self):
        return int(self.row[0])

    @property
    def entry_price(self):
        return ticks(self.row[4])

    @property
    def exit_price(self):
        return ticks(self.row[5])

    @property
    def exit_name(self):
        return self.row[9]

    @property
    def excursion(self):
        return int(self.row[12]), int(self.row[13])


def bar_path(base, suffix):
    return BAR_ROOT / f"VOL_NQ_{base}_tpl1_20251121_{suffix}.csv"


def read_bars(base):
    with bar_path(base, "bars").open(newline="") as stream:
        rows = csv.reader(stream)
        next(rows)
        bars = [
            Bar(int(i), time, *map(ticks, (o, h, l, c)), *map(int, flow), ticks(poc))
            for i, time, o, h, l, c, *flow, poc in rows
        ]
    assert all(b.i == i for i, b in enumerate(bars))
    return bars


def session_open(timestamp):
    # The overnight CME session starts at 17:00 CT on the previous civil date.
    return clock(timestamp) >= 170000


@dataclass(frozen=True)
class Run:
    name: str
    bars: list
    trades: list
    start: int
    end: int
    window: tuple
    sessions: set


def read_runs():
    series = {base: read_bars(base) for base in set(BASES.values())}
    by_time = {}
    for base, bars in series.items():
        stamps = defaultdict(list)
        for b in bars:
            stamps[b.time].append(b.i)
        by_time[base] = stamps
    for build, base in BASES.items():
        bars = series[base]
        stamps = by_time[base]
        sessions = {
            j - 1 for j in range(1, len(bars))
            if session_open(bars[j].time)
            and (bars[j].time[:10] != bars[j - 1].time[:10] or not session_open(bars[j - 1].time))
        }
        end = max(b.i for b in bars if b.time[:10] <= END and not (
            b.time[:10] == END and session_open(b.time)))
        for span, start_date in STARTS.items():
            name = f"vol_K121{build}_{span}"
            previous_date = str(date.fromisoformat(start_date) - timedelta(days=1))
            start = next(
                b.i for b in bars
                if b.time[:10] >= start_date
                or (b.time[:10] == previous_date and session_open(b.time))
            )

            def locate(timestamp):
                matches = stamps[timestamp]
                if len(matches) != 1:
                    raise ValueError((name, timestamp, matches))
                return matches[0]
            with (ORACLES / name / "trades.csv").open(newline="") as stream:
                trades = [Trade(tuple(row), locate(row[6]), locate(row[7])) for row in csv.reader(stream)]
            assert all(start <= t.entry <= t.exit <= end for t in trades)
            yield Run(name, bars, trades, start, end, WINDOWS[build], sessions)
