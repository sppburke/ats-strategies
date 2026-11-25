#!/usr/bin/env python3
"""Describe the oracle using only headerless Trades-tab rows and safe UI settings."""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

RUNS = Path("/mnt/data/ats-strategies-backtests/2026-11-17/runs")
CLASS = "Strategy115_Enhanced_LIC"
LIST = [RUNS / ("doc_" + CLASS), RUNS / ("key_" + CLASS + "_key")]
LIST += sorted(RUNS.glob("fit_" + CLASS + "*"))
ALLOWED_UI = {
    "EnableTimeFilter", "StartTime", "EndTime", "FlattenAtWindowEnd", "Quantity",
    "Direction", "Maxpnl", "Minpnl", "From", "To", "textBox", "PART_editor", "Value",
    "MarketDataType", "TradingHoursInstance", "IsStableSession", "IncludeCommission",
    "MaximumBarsLookBack", "BarsRequiredToTrade", "OrderFillResolution",
    "IsFillLimitOnTouch", "Slippage", "EntriesPerDirection", "EntryHandling",
    "IsExitOnSessionCloseStrategy", "SetOrderQuantity", "TimeInForce", "Calculate",
}


def safe_ui(node, name_path=()):
    if isinstance(node, dict):
        for label in ("name", "Name", "property", "Property", "label", "Label"):
            field = node.get(label)
            if isinstance(field, str):
                if field in ALLOWED_UI:
                    for value_key in ("value", "Value"):
                        if value_key in node:
                            yield (".".join(name_path + (field,)), node[value_key])
                return
        for name in node:
            if any(word in name.lower() for word in ("licen", "key", "fp")):
                continue
            value = node[name]
            if name in ALLOWED_UI and not isinstance(value, (dict, list)):
                yield (".".join(name_path + (name,)), value)
            yield from safe_ui(value, name_path + (name,))
    elif isinstance(node, list):
        for item in node:
            yield from safe_ui(item, name_path)


def read_trades(path):
    with path.open(newline="") as file:
        return list(csv.reader(file))


def stamp(value):
    return datetime.fromisoformat(value)


def main():
    for directory in LIST:
        path = directory / "trades.csv"
        rows = read_trades(path)
        schedule = [tuple(row[2:4] + row[6:10]) for row in rows]
        print(directory.name, "rows", len(rows), "trade instrument", rows[0][1],
              "first/last", rows[0][6], rows[-1][6],
              "schedule SHA256", hashlib.sha256(repr(schedule).encode()).hexdigest())
        print("  exits", Counter(row[9] for row in rows))
        print("  safe UI", json.dumps(dict(safe_ui(json.loads((directory / "meta.json").read_text()))),
                                        sort_keys=True))
    rows = read_trades(LIST[0] / "trades.csv")
    days = defaultdict(list)
    for row in rows:
        days[stamp(row[6]).date()].append(row)
    print("primary first trade index", rows[0][0], "net", sum(float(r[10]) for r in rows))
    print("primary entry name x side x quantity", Counter((r[8], r[2], r[3]) for r in rows))
    print("primary entry times x sides", Counter((r[6][11:16], r[2]) for r in rows))
    print("primary exit times x names", Counter((r[7][11:16], r[9]) for r in rows))
    print("primary entry weekdays", Counter(stamp(r[6]).strftime("%a") for r in rows))
    print("primary hold minutes", Counter((stamp(r[7]) - stamp(r[6])).total_seconds() / 60 for r in rows))
    print("primary per entry day", Counter(map(len, days.values())))
    print("primary side sequences", Counter(tuple(r[2] for r in rr) for rr in days.values()))
    print("primary abs dollars per point", Counter(round(abs(float(r[10]) / float(r[14])), 6)
                                                  for r in rows if float(r[14])))
    print("close position exit followed immediately by opposite entry at same time/price",
          sum(a[9] == "Close position" and a[7] == b[6] and a[5] == b[4] and a[2] != b[2]
              for a, b in zip(rows, rows[1:])))
    print("primary patterns by entry time and exit name",
          Counter(tuple((r[6][11:16], r[9]) for r in rr) for rr in days.values()))
    print("non-regular entry or exit timestamps",
          [(r[6], r[7], r[9]) for r in rows
           if r[6][11:16] not in ("14:54", "16:00") or r[7][11:16] != "16:00"])


if __name__ == "__main__":
    main()
