#!/usr/bin/env python3
"""Score the follow-up v2 panel checks in READINGS.md."""

import argparse
import csv
from datetime import datetime, timedelta

from score_video import HELD_OUT, SAMPLES

OBSERVED_VOL_AHEAD = (False, False, False, False, True, True, True, True, True)
OBSERVED_ACCEPT = (0, 1, -1, 0, 1, 1, -1, -1, -1)
OBSERVED_PRESSURE = ((2, 19, "buy"), (7, 38, "buy"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bars")
    args = parser.parse_args()
    with open(args.bars, encoding="utf-8-sig", newline="") as source:
        bars = {datetime.fromisoformat(row["time"]): row for row in csv.DictReader(source)}
    samples = sorted(SAMPLES + HELD_OUT)
    closes = []
    for clock, _ in samples:
        playback = datetime.fromisoformat("2026-08-05 " + clock)
        floor = playback.replace(minute=playback.minute // 5 * 5, second=0)
        closes.append(floor - timedelta(hours=1))
    print("| Reading | Exact | Predictions in video order |")
    print("|---|---:|---|")
    for name, minutes in (("Selected close", 0), ("One earlier close", -5), ("Ceiling proxy", 5)):
        active = [abs(int(bars[t + timedelta(minutes=minutes)]["delta"])) >= 156 for t in closes]
        print(f"| VOL AHEAD, {name} | {sum(a == b for a, b in zip(active, OBSERVED_VOL_AHEAD))}/9 "
              f"| {', '.join(str(int(a)) for a in active)} |")
    accept = [((price > 0) - (price < 0)) if price * poc > 0 else 0
              for _, (_, _, price, poc) in samples]
    print(f"| ACCEPT, matching signs | {sum(a == b for a, b in zip(accept, OBSERVED_ACCEPT))}/9 "
          f"| {', '.join(map(str, accept))} |")
    for use_gross in (False, True):
        guesses = []
        matches = 0
        for frame, observed_pct, observed_side in OBSERVED_PRESSURE:
            row = bars[closes[frame]]
            delta, volume = int(row["delta"]), int(row["volume"])
            side = "buy" if delta > 0 else "sell"
            numerator = int(row[side]) if use_gross else abs(delta)
            pct = round(numerator / volume * 100)
            guesses.append(f"{pct}% {side}")
            matches += pct == observed_pct and side == observed_side
        name = "gross share" if use_gross else "absolute net share"
        print(f"| EVIDENCE, {name} | {matches}/2 | {', '.join(guesses)} |")


if __name__ == "__main__":
    main()
