#!/usr/bin/env python3
"""Score the fixed panel readings in READINGS.md against the 5-minute dump."""

import argparse
import csv
from datetime import datetime, timedelta
from decimal import Decimal
from itertools import product

SAMPLES = (
    ("06:58:39", (-398, 110, -4, 11)),
    ("07:48:39", (40, 247, 34, 77)),
    ("09:28:39", (320, -118, -19, -13)),
    ("10:28:11", (437, 82, -357, -148)),
    ("10:54:07", (139, -150, -270, -327)),
)
HELD_OUT = (
    ("08:13:39", (-71, 151, -42, -121)),
    ("09:45:19", (684, 586, 539, 330)),
    ("10:04:14", (744, 498, 143, 66)),
    ("10:45:02", (5, -302, -446, -652)),
)


def read_bars(path):
    with open(path, encoding="utf-8-sig", newline="") as source:
        return [
            (datetime.fromisoformat(row["time"]), Decimal(row["open"]),
             Decimal(row["close"]), Decimal(row["poc"]))
            for row in csv.DictReader(source)
        ]


def score(bars, eastern, forming, lags, use_open, samples):
    by_time = {row[0]: index for index, row in enumerate(bars)}
    matches = [0] * 4
    predictions = []
    for clock, expected in samples:
        playback = datetime.fromisoformat("2026-08-05 " + clock)
        floor = playback.replace(minute=playback.minute // 5 * 5, second=0)
        end = floor - timedelta(hours=int(eastern), minutes=-5 * int(forming))
        index = by_time[end]
        past_50, past_20, past_5 = (bars[index - lag] for lag in lags)
        _, _, close, poc = bars[index]
        past_column = 1 if use_open else 2
        actual = tuple(int((close - row[past_column]) * 4)
                       for row in (past_50, past_20, past_5)) + (int((poc - past_5[3]) * 4),)
        predictions.append((end.strftime("%H:%M"), actual, expected))
        for column, (predicted, observed) in enumerate(zip(actual, expected)):
            matches[column] += predicted == observed
    return matches, predictions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bars")
    args = parser.parse_args()
    print("| Clock | Latest | Lag | Past price | 50 | 20 | 5 price | 5 POC | Total |")
    print("|---|---|---|---|---:|---:|---:|---:|---:|")
    bars = read_bars(args.bars)
    for eastern, forming, inclusive, use_open in product((False, True), repeat=4):
        lags = tuple(n - int(inclusive) for n in (50, 20, 5))
        matches, _ = score(bars, eastern, forming, lags, use_open, SAMPLES)
        reading = ("ET" if eastern else "CT", "ceiling" if forming else "closed",
                   "N-1" if inclusive else "N", "open" if use_open else "close")
        print("|", " | ".join(map(str, (*reading, *matches, sum(matches)))), "|")
    print()
    print("| Mixed reading | CT bar close | Predicted (50, 20, 5, POC) | Observed |")
    print("|---|---|---|---|")
    for label, samples in (("Original", SAMPLES), ("Held out", HELD_OUT)):
        matches, predictions = score(bars, True, False, (49, 19, 5), False, samples)
        for end, actual, expected in predictions:
            print(f"| {label} | {end} | {actual} | {expected} |")
        print(f"| **{label} score** | | **{sum(matches)}/{4 * len(samples)}** | |")


if __name__ == "__main__":
    main()
