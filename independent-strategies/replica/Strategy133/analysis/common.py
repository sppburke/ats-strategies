"""Inputs and shared readers. Read only bars and headerless trade exports."""
from collections import defaultdict
import csv
from dataclasses import dataclass
from pathlib import Path

RUNS = Path("/mnt/data/ats-strategies-backtests/2026-11-17/runs")
DATA = Path("/mnt/data/ats-strategies-backtests/2026-11-24-replication/_data")
DOC = RUNS / "doc_Strategy133_Enhanced_LIC"
KEY = RUNS / "key_Strategy133_Enhanced_LIC_key"
TICK_BARS = DATA / "bardump/NQ_Tick150_20260812.csv"
MINUTE_BARS = DATA / "NQ_1min.csv"
TICKS_PER_POINT = 4
DOLLARS_PER_TICK = 5
BAND_PERIOD, BAND_DEVIATION, WIDTH_LOOKBACK, WIDTH_THRESHOLD = 20, 1.5, 100, 100
BARS_REQUIRED, LIMIT_OFFSET, STOP_OFFSET, REENTRY_BARS = 50, 4, 16, 2
START, END, FLATTEN, ICE_MIN_BARS = 2145, 0, 1500, 1


def ticks(value):
    return round(float(value) * TICKS_PER_POINT)


@dataclass(frozen=True)
class Bar:
    time: str
    o: int
    h: int
    l: int
    c: int

    @property
    def clock(self):
        return int(self.time[11:13]) * 100 + int(self.time[14:16])


@dataclass(frozen=True)
class Trade:
    n: int
    side: int
    qty: int
    ep: int
    xp: int
    et: str
    xt: str
    entry: str
    exit: str
    pnl: float
    mae: float
    mfe: float


def load_trades(folder):
    with (folder / "trades.csv").open(newline="") as stream:
        return [
            Trade(int(n), 1 if side == "Long" else -1, int(qty), ticks(ep), ticks(xp),
                  et, xt, entry, exit, float(pnl), float(mae), float(mfe))
            for n, _, side, qty, ep, xp, et, xt, entry, exit, pnl, _, mae, mfe, _, _
            in csv.reader(stream)
        ]


def load_bars(path, start=None, end=None):
    bars = []
    with path.open(newline="") as stream:
        rows = csv.reader(stream)
        tick = next(rows)[0] == "bar"
        for row in rows:
            if tick:
                assert int(row[0]) == len(bars)
                row = row[1:]
            ts, o, h, l, c, _ = row
            if start is not None and ts < start:
                continue
            if end is not None and ts >= end:
                break
            if not tick:
                ts += ":00.000"
            bars.append(Bar(ts, ticks(o), ticks(h), ticks(l), ticks(c)))
    return bars


def stamp_index(bars):
    indices = defaultdict(list)
    for i, bar in enumerate(bars):
        indices[bar.time].append(i)
    return indices


def align(bars, trades):
    indices = stamp_index(bars)
    mapping = []
    for t in trades:
        es = indices.get(t.et, [])
        xs = indices.get(t.xt, [])
        matching_es = [i for i in es if bars[i].l <= t.ep <= bars[i].h]
        matching_xs = [i for i in xs if bars[i].l <= t.xp <= bars[i].h]
        e = (matching_es or es or [None])[0]
        x = (matching_xs or xs or [None])[-1]
        mapping.append((e, x))
    return mapping


if __name__ == "__main__":
    raise SystemExit("Import this module from a measurement script.")
