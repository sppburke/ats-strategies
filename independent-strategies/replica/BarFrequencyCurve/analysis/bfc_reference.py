#!/usr/bin/env python3
"""Compare fixed Bar Frequency Curve readings using the standard library."""
import os
import argparse
import csv
import itertools
import json
import math
from collections import deque
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from display import score_display_readings, table

HERE = Path(__file__).resolve().parent
DATA = Path(os.environ.get("ATS_REPLICATION", "/mnt/data/ats-strategies-backtests/2026-11-24-replication")) / "_data"
TICKS = (50, 100, 200, 300, 500, 750, 1000, 1500)
LOOKBACK = 100
TERMINAL = "terminal-excluded"
WINNER = "delta/L+1/pearson/" + TERMINAL
RETURNS = ("delta", "simple", "log", "body")
LENGTHS = ("L-1", "L", "L+1")
ESTIMATORS = ("pearson", "acf", "adjusted-acf", "cosine")
ALIGNMENTS = {
    "end-before": ("16:00:00.000", False, 0),
    "end-inclusive": ("16:00:00.000", True, 0),
    "end-previous": ("16:00:00.000", False, 1),
    "prior-primary-before": ("15:55:00.000", False, 0),
    "prior-primary-inclusive": ("15:55:00.000", True, 0),
}


def read_oracle(data):
    with (data / "indicators819/bfc_screens_ocr.json").open() as stream:
        oracle = json.load(stream)
    # Independently read the footer fields in date order from the images.
    footers = (
        (2, 4, 2), (1, 3, 4), (3, 3, 2), (6, 0, 2), (5, 1, 2), (6, 0, 2),
        (8, 0, 0), (3, 2, 3), (3, 2, 3), (7, 0, 1), (3, 3, 2), (6, 2, 0),
        (3, 3, 2), (5, 2, 1), (4, 2, 2), (6, 1, 1), (3, 3, 2), (2, 3, 3),
        (6, 0, 2), (3, 4, 1), (4, 4, 0), (1, 5, 2), (2, 5, 1), (2, 2, 4),
    )
    if len(oracle) != len(footers):
        raise ValueError("The OCR file and the verified set of captures have different lengths.")
    for day, counts in zip(sorted(oracle), footers):
        row = oracle[day]
        row["banner"] = row["banner"].removeprefix("| ATS BAR FREQUENCY CURVE | ")
        row["footer"] = list(counts)
        row["chart"] = "50 tick"
    # Compare the table and curve at the original image resolution.
    oracle["2026-01-30"]["scores"][6] = 0.070
    oracle["2026-11-04"]["scores"][1] = -0.104
    oracle["2026-11-11"]["scores"][2] = -0.041
    oracle["2026-03-31"]["banner"] = oracle["2026-03-31"]["banner"].replace(" H ", " | ")
    oracle["2026-08-31"]["banner"] = oracle["2026-08-31"]["banner"].replace(" I ", " | ")
    return dict(sorted(oracle.items()))


def minute_anchors(folder, dates):
    latest = dict.fromkeys(dates)
    with (folder / "NQ_Minute5_20190101.csv").open() as stream:
        next(stream)
        for line in stream:
            _, stamp, _ = line.split(",", 2)
            day = stamp[:10]
            if day in latest and stamp[11:] < "17:00:00.000":
                latest[day] = stamp
    return latest


def load_windows(folder, dates, alignments=ALIGNMENTS):
    cutoffs = {(day + " " + time, inclusive) for day in dates
               for time, inclusive, _ in alignments.values()}
    cutoffs = sorted(cutoffs)
    windows = {}
    successors = {}
    for size in TICKS:
        path = folder / f"NQ_Tick{size}_20251121.csv"
        recent = deque(maxlen=LOOKBACK + 3)
        by_cutoff = {}
        pending = iter(cutoffs)
        key = next(pending, None)
        with path.open() as stream:
            next(stream)
            for line in stream:
                _, stamp, prices = line.split(",", 2)
                while key and (stamp > key[0] or (stamp == key[0] and not key[1])):
                    by_cutoff[key] = (tuple(recent), stamp)
                    key = next(pending, None)
                if key is None:
                    break
                fields = prices.split(",")
                recent.append((stamp, float(fields[0]), float(fields[3]), int(fields[4])))
        while key:
            by_cutoff[key] = (tuple(recent), None)
            key = next(pending, None)
        for day in dates:
            for name, (time, inclusive, shift) in alignments.items():
                bars, next_stamp = by_cutoff[(day + " " + time, inclusive)]
                windows[day, size, name] = bars[:-shift] if shift else bars
                if name == "end-before":
                    successors[day, size] = next_stamp

    boundary = {}
    minute_ends = minute_anchors(folder, dates)
    for day in dates:
        tails = [windows[day, size, "end-before"][-1] for size in TICKS]
        if any(tail[0][:10] != day for tail in tails):
            raise ValueError(f"{day}: missing tick export coverage at one or more scales")
        next_times = [successors[day, size] for size in TICKS]
        shared_last_trade = len({bar[0] for bar in tails}) == 1
        following_session = all(time and time >= day + " 17:00:00.000" for time in next_times)
        has_terminal = shared_last_trade and following_session
        for size in TICKS:
            bars = windows[day, size, "end-before"]
            windows[day, size, TERMINAL] = bars[:-1] if has_terminal else bars
        boundary[day] = {
            "primary_anchor": day + " " + ALIGNMENTS["end-before"][0],
            "latest_exported_minute_close": minute_ends[day],
            "source_terminal_excluded": has_terminal,
            "export_last_times": [bar[0] for bar in tails],
            "export_last_volumes": [bar[3] for bar in tails],
            "export_following_times": next_times,
            "selected_times": [windows[day, size, TERMINAL][-1][0] for size in TICKS],
        }
    return windows, boundary


def get_returns(bars, kind, count):
    required = count if kind == "body" else count + 1
    if len(bars) < required:
        raise ValueError(f"At least {required} bars are needed, found {len(bars)}.")
    if kind == "body":
        return [close - open_ for _, open_, close, _ in bars[-count:]]
    closes = [bar[2] for bar in bars[-count - 1:]]
    if kind == "delta":
        return [later - earlier for earlier, later in zip(closes, closes[1:])]
    if kind == "simple":
        return [later / earlier - 1.0 for earlier, later in zip(closes, closes[1:])]
    return [math.log(later / earlier) for earlier, later in zip(closes, closes[1:])]


def estimate(returns, estimator):
    older, newer = returns[:-1], returns[1:]
    if estimator in ("acf", "adjusted-acf"):
        mean = sum(returns) / len(returns)
        centered = [value - mean for value in returns]
        cross = sum(x * y for x, y in zip(centered, centered[1:]))
        variance = sum(value * value for value in centered)
        if estimator == "adjusted-acf":
            cross *= len(returns) / len(older)
        return cross / variance if variance else math.nan
    if estimator == "pearson":
        older_mean, newer_mean = sum(older) / len(older), sum(newer) / len(newer)
        older = [value - older_mean for value in older]
        newer = [value - newer_mean for value in newer]
    cross = sum(x * y for x, y in zip(older, newer))
    norm = math.sqrt(sum(x * x for x in older) * sum(y * y for y in newer))
    return cross / norm if norm else math.nan


def rendered(raw):
    if not math.isfinite(raw):
        return ""
    rounded = Decimal(raw).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)
    return f"{rounded:+.3f}" if rounded else "0.000"


def metrics(predictions, oracle):
    compared = [(predictions[day][i], row["scores"][i])
                for day, row in oracle.items() for i in range(len(TICKS))
                if math.isfinite(predictions[day][i])]
    errors = [abs(a - b) for a, b in compared]
    exact = [rendered(a) == rendered(b) for a, b in compared]
    return {
        "exact_scores": sum(exact),
        "compared": len(errors),
        "mae": sum(errors) / len(errors) if errors else None,
        "max_error": max(errors, default=None),
    }


def numeric_readings(oracle, windows):
    for kind, length, estimator, alignment in itertools.product(
            RETURNS, LENGTHS, ESTIMATORS, (*ALIGNMENTS, TERMINAL)):
        count = LOOKBACK + LENGTHS.index(length) - 1
        predictions = {
            day: [estimate(get_returns(windows[day, size, alignment], kind, count), estimator)
                  for size in TICKS] for day in oracle
        }
        yield "/".join((kind, length, estimator, alignment)), predictions


def score_dates(oracle, predictions, boundary):
    per_date = {}
    for day, expected in oracle.items():
        values = predictions[day]
        actual = table(values, TICKS, LOOKBACK)
        differences = [
            {"ticks": size, "actual": rendered(value), "expected": rendered(target)}
            for size, value, target in zip(TICKS, values, expected["scores"])
            if rendered(value) != rendered(target)
        ]
        per_date[day] = {
            "exact_scores": len(TICKS) - len(differences),
            "exact_regimes": sum(a == b for a, b in zip(actual["regimes"], expected["regimes"])),
            "exact_banner": actual["banner"] == expected["banner"],
            "exact_footer": actual["footer"] == expected["footer"] and actual["chart"] == expected["chart"],
            "scores": [rendered(value) for value in values],
            "regimes": actual["regimes"],
            "banner": actual["banner"],
            "footer": f"chart: {actual['chart']} | lookback: {LOOKBACK} | "
                      f"MR:{actual['footer'][0]} MOM:{actual['footer'][1]} weak:{actual['footer'][2]}",
            "secondary_ends": boundary[day]["selected_times"],
            "score_differences": differences,
        }
    return per_date


def compare_native(paths, oracle):
    snapshots = {}
    for path in paths:
        with path.open(newline="", encoding="utf-8-sig") as stream:
            for row in csv.DictReader(stream):
                day = row["primary_time"][:10]
                if row["event"] != "historical_end" or day not in oracle:
                    continue
                if day in snapshots:
                    raise ValueError(f"More than one historical-end snapshot for {day}.")
                snapshots[day] = row
    failed = False
    for day, row in sorted(snapshots.items()):
        observed = oracle[day]
        sizes = tuple(int(row[f"ticks_{i + 1}"]) for i in range(len(TICKS)))
        if sizes != TICKS or int(row["lookback"]) != LOOKBACK:
            raise ValueError(f"{day}: native capture has different tick sizes or lookback.")
        differences = []
        for i, (size, expected) in enumerate(zip(sizes, observed["scores"]), 1):
            target = rendered(expected)
            raw = row[f"score_{i}"]
            display = row[f"display_{i}"]
            if not raw or rendered(float(raw)) != target or display != target:
                differences.append((size, raw, display, target))
        labels = [row[f"regime_{i}"] for i in range(1, len(sizes) + 1)]
        expected_labels = ["CROSSOVER" if label == "Crossover" else label for label in observed["regimes"]]
        mr, momentum, weak = observed["footer"]
        footer = (f"chart: {observed['chart']} | lookback: {LOOKBACK} | "
                  f"MR:{mr} MOM:{momentum} weak:{weak}")
        display_ok = (labels == expected_labels and row["footer"] == footer
                      and row["banner"] == observed["banner"])
        print(day, f"{len(sizes) - len(differences)}/{len(sizes)}",
              "display matches" if display_ok else "display differs", differences)
        failed |= bool(differences) or not display_ok
    if not snapshots:
        raise SystemExit("No known capture dates in the native CSV.")
    print(f"Native coverage: {len(snapshots)}/{len(oracle)} capture dates.")
    return int(failed)


def dump(path, data):
    with path.open("w") as stream:
        json.dump(data, stream, indent=2, allow_nan=False)
        stream.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("--native-csv", type=Path, nargs="+")
    args = parser.parse_args()
    oracle = read_oracle(args.data)
    if args.native_csv:
        return compare_native(args.native_csv, oracle)

    windows, boundary = load_windows(args.data / "bardump", oracle)
    scored = {name: (metrics(values, oracle), values)
              for name, values in numeric_readings(oracle, windows)}
    order = sorted(scored, key=lambda name: (-scored[name][0]["exact_scores"], scored[name][0]["mae"]))
    predictions = scored[WINNER][1]
    display_readings = score_display_readings(oracle, predictions, TICKS, LOOKBACK, rendered)
    per_date = score_dates(oracle, predictions, boundary)
    exact = all(row["exact_scores"] == row["exact_regimes"] == len(TICKS)
                and row["exact_banner"] and row["exact_footer"] for row in per_date.values())
    result = {
        "base": "BarFrequencyCurve",
        "classes": ["ATSBarFrequencyCurveIndep"],
        "verdict": "exact-candidate" if exact else "partial",
        "per_date": per_date,
        "unresolved": [
            "The independent class has not been compiled or run on NT8 8.1.9.1.",
            "The native event boundary, tied timestamps, live updates, and nondefault chart settings remain unverified.",
            "The exact deadband boundary and behavior with other lookbacks, alternate crossover shapes, and a weak majority are unobserved.",
            "The earlier audit displays 1500 tick in the footer. The Round 2 captures all display 50 tick.",
        ],
        "readings_scored": len(scored) + len(display_readings),
    }
    dump(HERE / "scores.json", {
        "numeric_readings": {name: scored[name][0] for name in order},
        "display_readings": display_readings,
        "leading_reading": order[0],
        "selected_reading": WINNER,
        "selected_raw_values": predictions,
        "capture_boundaries": boundary,
    })
    dump(HERE.parent / "RESULT.json", result)
    print(f"{WINNER}: {scored[WINNER][0]}")
    print(f"{len(scored)} numeric readings and {len(display_readings)} display readings")
    print("date         scores  rows  banner footer")
    for day, row in per_date.items():
        print(day, f"  {row['exact_scores']}/8    {row['exact_regimes']}/8",
              f"  {row['exact_banner']!s:5}  {row['exact_footer']!s:5}", row["score_differences"])
    return int(not exact)


if __name__ == "__main__":
    raise SystemExit(main())
