"""Score rolling volume, location and sweep interpretations."""
import json
from collections import Counter
from itertools import product
from math import sqrt
from pathlib import Path

from reference import captures, load_oracle, sign, tape


def profile_stats(window, ladders, mode):
    weights = Counter()
    for bar in window:
        if mode == "ladder":
            for tick, bid, ask in ladders[bar.id]:
                weights[tick / 4] += bid + ask
        else:
            price = {
                "close": bar.close, "typical": (bar.high + bar.low + bar.close) / 3,
                "midrange": (bar.high + bar.low) / 2, "poc": bar.poc,
            }[mode]
            weights[price] += bar.volume
    total = sum(weights.values())
    mean = sum(price * weight for price, weight in weights.items()) / total
    std = sqrt(sum((price - mean) ** 2 * weight for price, weight in weights.items()) / total)
    return mean, std, weights


def main():
    runs = [run for run in captures() if run.name in
            ("at_v1_keyed", "at_v1_oct", "at_v1_t1000", "at_v1_prof50", "at_v1_setup10", "at_v2_keyed", "at_v2_oct")]
    data = tape(runs)
    results = {}
    for run in runs:
        bars, ladders = data[run.name]
        cfg = run.settings
        counts = Counter()
        for row in load_oracle(run):
            i = int(row["barIdx"]) - 1
            b, p = bars[i], bars[i - 1]

            def check(column, reading, value):
                counts[column + " | " + reading] += row[column] == str(value)

            for mode, end_offset in product(("ladder", "close", "typical", "midrange", "poc"), (0, 1)):
                end = i + 1 - end_offset
                start = end - cfg.profile_bars
                window = bars[start:end] if start >= 2 else ()
                if window:
                    mean, std, weights = profile_stats(window, ladders, mode)
                    span = sum(x.high - x.low for x in window) / len(window)
                    atr = sum(max(x.high, bars[j-1].close) - min(x.low, bars[j-1].close)
                              for j, x in enumerate(window, start)) / len(window)
                    distances = {"std": std, "mean range": span, "mean true range": atr,
                                 "current range": b.high - b.low, "point": 1,
                                 "half average range": span / 2}
                else:
                    mean = b.close
                    distances = dict.fromkeys(("std", "mean range", "mean true range",
                                               "current range", "point", "half average range"), 0)
                for label, denom in distances.items():
                    value = (b.close - mean) / denom if denom else 0
                    check("vwapDist", f"{mode}, end offset {end_offset}, {label}", f"{value:.3f}")

            # Stops run: probe beyond a prior extreme and snap back inside.
            for size, strict, inside, body in product(("prior n", "incl n", "prior one"), (False, True),
                                                       ("none", "extreme", "midpoint", "close"), (False, True)):
                window = bars[i - (cfg.setup_lookback if size == "prior n" else cfg.setup_lookback - 1 if size == "incl n" else 1):i]
                hi, lo = max(x.high for x in window), min(x.low for x in window)
                top = b.high > hi if strict else b.high >= hi
                bottom = b.low < lo if strict else b.low <= lo
                if inside == "extreme":
                    top &= b.close < hi
                    bottom &= b.close > lo
                elif inside == "midpoint":
                    top &= b.location < 0.5
                    bottom &= b.location > 0.5
                elif inside == "close":
                    top &= b.close < p.close
                    bottom &= b.close > p.close
                if body:
                    top &= b.close < b.open
                    bottom &= b.close > b.open
                check("setup", f"{size}, {'strict' if strict else 'inclusive'}, {inside}, {'opposite body' if body else 'any body'}",
                      "TOP" if top else "BTM" if bottom else "")
        results[run.name] = dict(sorted(counts.items()))
    Path("analysis/profile_readings.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
