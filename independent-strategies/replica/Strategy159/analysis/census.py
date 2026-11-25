"""Characterize the headerless oracles and read only named Analyzer fields."""
import csv
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

RUNS = Path("/mnt/data/ats-strategies-backtests/2026-11-17/runs")
DOC = RUNS / "doc_Strategy159_LIC"
KEY = RUNS / "key_Strategy159_LIC_key"
PANEL = ("PredictiveFactor ShowOutputPanel EnableTimeFilter StartTime EndTime FlattenAtWindowEnd "
         "RSIPeriod OverboughtLevel OversoldLevel BBPeriod BBStdDev ATRStopMultiplierRange "
         "PositionSizingAdjustmentFactor BasePositionSize MaxPositionSize BreakoutLookbackBars "
         "ATRStopMultiplierTrend LookbackPeriodForPerformance FastEMAPeriod SlowEMAPeriod ATRPeriod "
         "RegimeSlopeThreshold VolatilityThreshold").split()
ANALYZER = ("textBox MarketDataType PART_editor Value From To TradingHoursInstance "
            "IsStableSession IncludeCommission MaximumBarsLookBack BarsRequiredToTrade "
            "OrderFillResolution IsFillLimitOnTouch Slippage EntriesPerDirection EntryHandling "
            "IsExitOnSessionCloseStrategy SetOrderQuantity TimeInForce BacktestCommissionTemplate").split()


def oracle(directory):
    with (directory / "trades.csv").open() as source:
        return [
            dict(n=int(r[0]), instrument=r[1], side=1 if r[2] == "Long" else -1,
                 qty=int(r[3]), ep=float(r[4]), xp=float(r[5]),
                 e=datetime.fromisoformat(r[6]), x=datetime.fromisoformat(r[7]),
                 es=r[8], xs=r[9], pnl=float(r[10]))
            for r in csv.reader(source)
        ]


def settings(directory):
    names = set(PANEL + ANALYZER)
    settings = {}
    with (directory / "meta.json").open() as source:
        for line in source:
            field = re.match(r'\s*"([^"]+)"\s*:', line)
            if field:
                name = field.group(1)
                if any(fragment in name.lower() for fragment in ("licen", "key", "fp")):
                    continue
                name = name.rsplit("PDEX_", 1)[-1]
                if name in names:
                    settings[name] = json.loads(line[field.end():].strip().rstrip(","))
    return settings


def describe(directory):
    trades = oracle(directory)
    labels = lambda field: Counter(row[field] for row in trades)
    day_counts = Counter(row["e"].date() for row in trades)
    print(f"{directory.name}: {len(trades)} trades, {sum(t['pnl'] for t in trades):,.2f} USD")
    print("first/last entry:", trades[0]["e"], trades[-1]["e"])
    for field in ("instrument", "side", "es", "xs", "qty"):
        print(field + ":", dict(labels(field)))
    print("entry by clock:", dict(sorted(Counter(t["e"].strftime("%H:%M") for t in trades).items())))
    print("exit by clock:", dict(sorted(Counter(t["x"].strftime("%H:%M") for t in trades).items())))
    print("entry by weekday:", dict(Counter(t["e"].strftime("%a") for t in trades)))
    print("entry by year:", dict(Counter(t["e"].year for t in trades)))
    print("trades per active day / session:", dict(sorted(Counter(day_counts.values()).items())))
    print("hold minutes:", dict(sorted(Counter(int((t["x"] - t["e"]).total_seconds() / 60)
                                                    for t in trades).items())))
    print("same-day gap (minutes, same vs opposite side):", dict(sorted(Counter(
        (int((n["e"] - p["x"]).total_seconds() / 60), n["side"] == p["side"])
        for p, n in zip(trades, trades[1:]) if p["x"].date() == n["e"].date()).items())))
    print("exit name by entry family:", dict(Counter((t["es"][:-4] if t["side"] == 1 else t["es"][:-5],
                                                      t["xs"]) for t in trades)))
    print("gross cash per contract point:", sorted({t["pnl"] / (t["qty"] * t["side"] * (t["xp"] - t["ep"]))
                                                    for t in trades if t["xp"] != t["ep"]}))
    print("stops:", [(t["n"], t["e"].isoformat(), t["x"].isoformat(), t["es"], t["ep"], t["xp"])
                     for t in trades if t["xs"] == "Stop loss"])
    print()


if __name__ == "__main__":
    describe(DOC)
    describe(KEY)
    first, second = settings(DOC), settings(KEY)
    print("Whitelisted fields with different values:", {field: (first.get(field), second.get(field))
                                                       for field in sorted(first.keys() | second.keys())
                                                       if first.get(field) != second.get(field)})
    print("Whitelisted fields present in both:", len(first.keys() & second.keys()), "of", len(PANEL + ANALYZER))
    overlap = [t for t in oracle(DOC) if t["e"].date() >= datetime(2025, 11, 1).date()]
    key = oracle(KEY)
    signature = lambda o: tuple(o[k] for k in ("e", "x", "es", "xs", "qty", "ep", "xp"))
    a, b = set(map(signature, overlap)), set(map(signature, key))
    print(f"Doc/key window agreement: {len(a & b)} fully matching of {len(a)} doc / {len(b)} key.")
    for directory in (DOC, KEY):
        summary = json.loads((directory / "summary.json").read_text())
        print(directory.name, "Analyzer totals and run dates:",
              {field: summary[field][0] for field in ("Total # of trades", "ATS trades dumped",
                                                      "Start date", "End date")})
