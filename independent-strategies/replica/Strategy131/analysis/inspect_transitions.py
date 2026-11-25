#!/usr/bin/env python3
"""Print oracle signal and holding transitions as dimensionless sign diagnostics."""

import csv
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
INPUT = HERE / "oracle_features.csv"
FIELDS = ("force", "force_slope", "macd", "macd_slope", "histogram", "hist_slope",
          "delta", "body", "location", "minute_delta")
ADFLOOR = 30


def main():
    with INPUT.open(newline="") as handle:
        groups = defaultdict(list)
        for row in csv.DictReader(handle):
            groups[row["trade"]].append(row)
    counts = defaultdict(Counter)
    print("Columns:", FIELDS, "and ADX")
    for trade, rows in groups.items():
        print(trade, rows[1]["stamp"], "Long" if int(rows[1]["direction"]) > 0 else "Short")
        for row in rows:
            values = [float(row[f]) * int(row["direction"]) for f in FIELDS]
            letters = "".join("+" if n > 0 else "-" if n < 0 else "0" for n in values)
            adx = float(row["adx"])
            print(f"   {row['phase']:10} {row['stamp'][11:16]}  {letters} {adx:.2f}")
            for f, n in zip(FIELDS, letters):
                counts[row["phase"]][(f, n)] += 1
            counts[row["phase"]][("ADX", "+" if adx >= ADFLOOR else "-")] += 1
    print("\nSign counts by phase and ADX at or above 30")
    for f in (*FIELDS, "ADX"):
        print(f, {phase: tuple(counts[phase][(f, n)] for n in "+-0") for phase in counts})


if __name__ == "__main__":
    main()
