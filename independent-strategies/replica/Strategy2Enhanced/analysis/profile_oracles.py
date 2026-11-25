#!/usr/bin/env python3
"""Read the headerless trade exports and describe their timing and position history."""
from collections import Counter
import csv
from dataclasses import dataclass
from datetime import datetime, time, timedelta
from pathlib import Path
from statistics import median

RUNS = Path("/mnt/data/ats-strategies-backtests/2026-11-17/runs")
ORACLES = {
    "primary": RUNS / "doc_Strategy2_Enhanced_LIC" / "trades.csv",
    "secondary": RUNS / "key_Strategy2_Enhanced_LIC_key" / "trades.csv",
}
SESSION_OPEN = time(17)
BAR_MINUTES = 36
SESSION_EXIT = "Exit on session close"
REVERSAL_EXIT = "Close position"


@dataclass(frozen=True)
class Trade:
    number: int
    instrument: str
    side: str
    quantity: int
    entry_price: float
    exit_price: float
    entry: datetime
    exit: datetime
    entry_name: str
    exit_name: str
    pnl: float
    commission: float
    mae: float
    mfe: float
    points: float
    mode: str


def read_trades(path):
    with path.open(newline="") as source:
        return [
            Trade(int(row[0]), row[1], row[2], int(row[3]), float(row[4]), float(row[5]),
                  datetime.fromisoformat(row[6]), datetime.fromisoformat(row[7]), row[8], row[9],
                  *map(float, row[10:15]), row[15])
            for row in csv.reader(source)
        ]


def session_day(stamp):
    return stamp.date() + timedelta(days=stamp.time() > SESSION_OPEN)


def offset(stamp):
    return (stamp.hour * 60 + stamp.minute - SESSION_OPEN.hour * 60) % (24 * 60)


def census(name, trades):
    print(f"{name}: {len(trades)} rows, first row #{trades[0].number}, "
          f"{trades[0].entry} to {trades[-1].exit}")
    for label, counts in (
        ("instrument", Counter(t.instrument for t in trades)),
        ("side and entry label", Counter((t.side, t.entry_name) for t in trades)),
        ("quantity and commission", Counter((t.quantity, t.commission) for t in trades)),
        ("exit name", Counter(t.exit_name for t in trades)),
        ("entry hour", Counter(t.entry.hour for t in trades)),
        ("exit hour", Counter(t.exit.hour for t in trades)),
        ("entry weekday (Mon=0)", Counter(t.entry.weekday() for t in trades)),
        ("exit weekday (Mon=0)", Counter(t.exit.weekday() for t in trades)),
        ("entry 17:00-grid residual, minutes", Counter(offset(t.entry) % BAR_MINUTES for t in trades)),
        ("reversal 17:00-grid residual, minutes", Counter(offset(t.exit) % BAR_MINUTES for t in trades
                                                         if t.exit_name == REVERSAL_EXIT)),
        ("session-close clock", Counter(str(t.exit.time()) for t in trades if t.exit_name == SESSION_EXIT)),
        ("trades per calendar date", Counter(Counter(t.entry.date() for t in trades).values())),
        ("trades per CME session", Counter(Counter(session_day(t.entry) for t in trades).values())),
        ("USD per point and contract", Counter(t.pnl / t.points / t.quantity for t in trades if t.points)),
    ):
        print(f"  {label}: {dict(sorted(counts.items()))}")
    holding = [(t.exit - t.entry).total_seconds() / 60 for t in trades]
    print(f"  hold minutes min/median/max: {min(holding):g}/{median(holding):g}/{max(holding):g}")
    print(f"  same-stamp entry/exit: {sum(t.entry == t.exit for t in trades)}")
    print(f"  positions crossing session: {sum(session_day(t.entry) != session_day(t.exit) for t in trades)}")
    pairs = list(zip(trades, trades[1:]))
    print(f"  previous exit equals next entry: {sum(a.exit == b.entry for a, b in pairs)}")
    print(f"  same-timestamp reversals, same price: "
          f"{sum(a.exit == b.entry and a.exit_price == b.entry_price and a.side != b.side for a, b in pairs)}")
    print(f"  same-session next entry after session exit: "
          f"{sum(a.exit_name == SESSION_EXIT and session_day(a.exit) == session_day(b.entry) for a, b in pairs)}")
    print(f"  net P&L: {sum(t.pnl for t in trades):.2f}")


def main():
    runs = {name: read_trades(path) for name, path in ORACLES.items()}
    for name, trades in runs.items():
        census(name, trades)
    left = {(t.entry, t.side): t for t in runs["primary"]}
    right = {(t.entry, t.side): t for t in runs["secondary"]}
    shared = left.keys() & right.keys()
    exact = sum(
        (a.entry_price, a.exit, a.exit_price, a.entry_name, a.exit_name, a.pnl, a.mae, a.mfe, a.points)
        == (b.entry_price, b.exit, b.exit_price, b.entry_name, b.exit_name, b.pnl, b.mae, b.mfe, b.points)
        for a, b in ((left[k], right[k]) for k in shared)
    )
    print(f"oracle-to-oracle: {len(shared)}/{len(right)} secondary entries shared, "
          f"{exact}/{len(shared)} corresponding records agree except for row number")


if __name__ == "__main__":
    main()
