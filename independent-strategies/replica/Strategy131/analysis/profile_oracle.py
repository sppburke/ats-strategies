#!/usr/bin/env python3
"""Profile the licensed strategy's headerless trade exports."""

import csv
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

RUNS = Path("/mnt/data/ats-strategies-backtests/2026-11-17/runs")
PRIMARY = "doc_Strategy131_Enhanced_LIC"
SECONDARY = "key_Strategy131_Enhanced_LIC_key"
SESSION_START = 17


@dataclass(frozen=True)
class Trade:
    idx: int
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

    @property
    def direction(self):
        return {"Long": 1, "Short": -1}[self.side]

    @property
    def entry_id(self):
        return self.entry, self.direction

    @property
    def comparable(self):
        return (self.instrument, self.entry, self.direction, self.quantity, self.entry_price,
                self.entry_name, self.exit, self.exit_price, self.exit_name, self.pnl,
                self.commission, self.mae, self.mfe, self.points, self.mode)


def load_trades(run):
    with (RUNS / run / "trades.csv").open(newline="") as file:
        return [
            Trade(int(r[0]), r[1], r[2], int(r[3]), float(r[4]), float(r[5]),
                  datetime.fromisoformat(r[6]), datetime.fromisoformat(r[7]),
                  r[8], r[9], *map(float, r[10:15]), r[15])
            for r in csv.reader(file) if r
        ]


def session_day(stamp):
    return stamp.date() + timedelta(days=stamp.hour >= SESSION_START)


def histogram(items):
    return dict(sorted(Counter(items).items()))


def show(trades, run):
    print(f"{run}: {len(trades)} trades, indices {trades[0].idx} to {trades[-1].idx}")
    print(f"Dates: {trades[0].entry} through {trades[-1].exit}")
    print("Instruments:", histogram(t.instrument for t in trades))
    print("Year counts:", histogram(t.entry.year for t in trades))
    print("Quantity:", histogram(t.quantity for t in trades))
    print("Sides:", histogram(t.side for t in trades))
    print("Entry names:", histogram((t.side, t.entry_name) for t in trades))
    print("Exit names:", histogram(t.exit_name for t in trades))
    print("Entry hours:", histogram(t.entry.hour for t in trades))
    print("Exit hours:", histogram(t.exit.hour for t in trades))
    print("Entry times:", histogram(t.entry.strftime("%H:%M") for t in trades))
    print("Exit times by name:", histogram((t.exit_name, t.exit.strftime("%H:%M")) for t in trades))
    print("Entry weekdays (0 Monday):", histogram(t.entry.weekday() for t in trades))
    print("Trades per active calendar day:", histogram(Counter(t.entry.date() for t in trades).values()))
    print("Trades per active CME session:", histogram(Counter(session_day(t.entry) for t in trades).values()))
    holds = sorted((t.exit - t.entry).total_seconds() // 60 for t in trades)
    print(f"Holding minutes min/median/max: {holds[0]:g}/{(holds[(len(holds)-1)//2]+holds[len(holds)//2])/2:g}/{holds[-1]:g}")
    print("Holding minutes histogram:", histogram(int(n) for n in holds))
    pairs = [(a, b) for a, b in zip(trades, trades[1:])
             if session_day(a.entry) == session_day(b.entry)]
    print("Same-session re-entry, exit stamp -> next entry stamp:", [
        (str(a.exit), str(b.entry), a.exit_name, a.side, b.side) for a, b in pairs])
    print("Exit minus entry prices signed by side, grouped by exit name:",
          histogram((t.exit_name, (t.exit_price - t.entry_price) * t.direction) for t in trades))
    print("Nonzero trade dollars per signed price point times quantity:",
          histogram(t.pnl / ((t.exit_price - t.entry_price) * t.direction * t.quantity)
                    for t in trades if t.exit_price != t.entry_price))
    print("Net P&L:", sum(t.pnl for t in trades))
    print()


def main():
    primary = load_trades(PRIMARY)
    secondary = load_trades(SECONDARY)
    show(primary, PRIMARY)
    show(secondary, SECONDARY)
    start = datetime(2025, 11, 1)
    shared_primary = {t.entry_id: t for t in primary if t.entry >= start}
    shared_secondary = {t.entry_id: t for t in secondary}
    shared_ids = shared_primary.keys() & shared_secondary.keys()
    exact = sum(shared_primary[k].comparable == shared_secondary[k].comparable for k in shared_ids)
    print(f"Overlap from {start.date()}: {len(shared_primary)} primary, {len(shared_secondary)} secondary,"
          f" {len(shared_ids)} shared time+side, {exact} identical rows excluding run index")
    print("Primary-only:", sorted(shared_primary.keys() - shared_secondary.keys()))
    print("Secondary-only:", sorted(shared_secondary.keys() - shared_primary.keys()))
    print("Shared but different trade fields:",
          sorted(k for k in shared_ids if shared_primary[k].comparable != shared_secondary[k].comparable))


if __name__ == "__main__":
    main()
