#!/usr/bin/env python3
"""Compute fixed BFC readings on NT BarDump CSVs or audit the redacted table."""

import os
import argparse
import csv
import json
import math
import re
from collections import deque
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path


SCALES = (50, 100, 200, 300, 500, 750, 1000, 1500)
DEFAULT_LOOKBACK = 100
BAR_DIR = Path(os.environ.get("ATS_REPLICATION", "/mnt/data/ats-strategies-backtests/2026-11-24-replication")) / "_data" / "bardump"
ESTIMATORS = ("S1", "S2", "S3", "S4", "S5", "S6", "S7")
LABEL_READINGS = ("R1", "R2", "R3", "R4", "R5")
BANNER_READINGS = ("B1", "B2", "B3")
ALIGNMENTS = ("A1", "A2")
GROUPS = ("Mean Rev", "Momentum", "Weak / Flat")
DOMINANT = ("MEAN REVERSION DOMINATES", "MOMENTUM DOMINATES", "WEAK / FLAT DOMINATES")

# The redacted screenshot gives a date and displayed decimals, with no exact cutoff.
OBSERVED_DATE = date(2026, 11, 17)
OBSERVED_SCORES = tuple(map(Decimal, (
    "+0.143", "+0.010", "-0.032", "+0.053", "+0.269", "+0.119", "+0.080", "-0.058",
)))
OBSERVED_LABELS = (
    "Momentum", "Weak / Flat", "Mean Rev", "Momentum",
    "Momentum", "Momentum", "Momentum", "Mean Rev",
)
OBSERVED_COUNTS = (2, 5, 1)
OBSERVED_BANNER = "MOMENTUM DOMINATES | 5 of 8 scales"
OBSERVED_FOOTER_SIZE = "1500 tick"


@dataclass(frozen=True)
class Bar:
    index: int
    time: datetime
    open: float
    close: float


def timestamp(text):
    """BarDump's millisecond timestamp on the US Central platform clock."""
    result = datetime.fromisoformat(text)
    if result.tzinfo is not None:
        raise ValueError("use naive US Central timestamps, as in BarDump")
    return result


def read_bars(path):
    previous_index = None
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not {"bar", "time", "open", "close"}.issubset(reader.fieldnames or ()):
            raise ValueError(f"{path}: expected bar,time,open,close fields")
        for row in reader:
            bar = Bar(int(row["bar"]), timestamp(row["time"]),
                      float(row["open"]), float(row["close"]))
            if previous_index is not None and bar.index != previous_index + 1:
                raise ValueError(f"{path}: bar index {bar.index} is out of sequence")
            if not math.isfinite(bar.open) or not math.isfinite(bar.close):
                raise ValueError(f"{path}: nonfinite price at bar {bar.index}")
            previous_index = bar.index
            yield bar


def bars_required(lookback, reading):
    return lookback if reading in ("S5", "S6") else lookback + 1


def select_window(path, cutoff, lookback, reading, alignment):
    window = deque(maxlen=bars_required(lookback, reading))
    reaches_cutoff = False
    previous_time = None
    for bar in read_bars(path):
        if previous_time is not None and bar.time < previous_time:
            raise ValueError(f"{path}: timestamps reverse at bar {bar.index}; "
                             "export a window with unambiguous Central timestamps")
        previous_time = bar.time
        if bar.time >= cutoff:
            reaches_cutoff = True
        if bar.time > cutoff or (bar.time == cutoff and alignment == "A1"):
            break
        window.append(bar)
    return tuple(window), reaches_cutoff


def sequential_sum(values):
    # Match the C# implementation's chronological summation on Python 3.12+ too.
    total = 0.0
    for value in values:
        total += value
    return total


def score(window, lookback, reading="S1"):
    required = bars_required(lookback, reading)
    if len(window) < required:
        return None
    bars = window[-required:]
    if reading == "S5":
        returns = [bar.close - bar.open for bar in bars]
    else:
        older = [bar.close for bar in bars[:-1]]
        newer = [bar.close for bar in bars[1:]]
        if reading == "S3":
            if any(price == 0 for price in older):
                return None
            returns = [right / left - 1 for left, right in zip(older, newer)]
        elif reading == "S4":
            if any(price <= 0 for price in older + newer):
                return None
            returns = [math.log(right / left) for left, right in zip(older, newer)]
        else:
            returns = [right - left for left, right in zip(older, newer)]

    first, second = returns[:-1], returns[1:]
    if len(first) < 2:
        return None
    if reading == "S2":
        mean = sequential_sum(returns) / len(returns)
        centered = [value - mean for value in returns]
        numerator = sequential_sum(left * right for left, right in zip(centered, centered[1:]))
        denominator = sequential_sum(value * value for value in centered)
    else:
        mean_first = 0
        mean_second = 0
        if reading != "S7":
            mean_first = sequential_sum(first) / len(first)
            mean_second = sequential_sum(second) / len(second)
        centered_first = [value - mean_first for value in first]
        centered_second = [value - mean_second for value in second]
        numerator = sequential_sum(left * right for left, right in zip(centered_first, centered_second))
        squares_first = sequential_sum(value * value for value in centered_first)
        squares_second = sequential_sum(value * value for value in centered_second)
        denominator = math.sqrt(squares_first * squares_second)
    return numerator / denominator if denominator > 0 else None


def crossover_rows(scores):
    if any(value is None for value in scores):
        return ()
    negative = [i for i, value in enumerate(scores) if value < 0]
    positive = [i for i, value in enumerate(scores) if value > 0]
    if not negative or not positive or negative[-1] >= positive[0]:
        return ()
    left, right = negative[-1], positive[0]
    if right - left > 1:
        return range(left + 1, right)
    distance = min(abs(scores[left]), abs(scores[right]))
    return tuple(i for i in (left, right) if abs(scores[i]) == distance)


def classify(scores, lookback, reading="R5"):
    valid = [value for value in scores if value is not None]
    both_signs = any(value > 0 for value in valid) and any(value < 0 for value in valid)
    crossover = crossover_rows(scores) if reading == "R5" else ()
    use_nearest = reading in ("R2", "R3", "R5") and both_signs and not crossover
    nearest = min(map(abs, valid)) if use_nearest else None
    labels = []
    for index, value in enumerate(scores):
        if value is None:
            label = None
        elif index in crossover:
            label = "CROSSOVER"
        elif value == 0 or (reading == "R4" and abs(value) * lookback <= 1):
            label = "Weak / Flat"
        elif use_nearest and abs(value) == nearest:
            label = "CROSSOVER" if reading == "R3" else "Weak / Flat"
        else:
            label = "Momentum" if value > 0 else "Mean Rev"
        labels.append(label)
    return tuple(labels)


def counts(labels):
    return (labels.count("Mean Rev"), labels.count("Momentum"),
            labels.count("Weak / Flat") + labels.count("CROSSOVER"))


def banner(scores, group_counts, reading="B1"):
    if any(value is None for value in scores):
        return "WAITING FOR SCORES"
    if reading == "B3":
        signs = [value > 0 for value in scores if value != 0]
        if sum(left != right for left, right in zip(signs, signs[1:])) > 1:
            return "MIXED REGIME"
    rank = sorted(range(len(group_counts)), key=group_counts.__getitem__, reverse=True)
    best_count = group_counts[rank[0]]
    if reading == "B2":
        dominates = best_count > group_counts[rank[1]]
    else:
        dominates = best_count * 2 > len(scores)
    if dominates:
        return f"{DOMINANT[rank[0]]} | {best_count} of {len(scores)} scales"
    return "MIXED REGIME"


def count_fields(group_counts):
    return dict(zip(("MR", "MOM", "weak"), group_counts))


def predict(args):
    files = dict(args.bars)
    if len(files) != len(args.bars):
        raise ValueError("specify at most one file per scale")
    rows = []
    for size in SCALES:
        row = {"ticks": size, "score": None}
        if size not in files:
            row["status"] = "missing-file"
        else:
            bars, covered = select_window(files[size], args.at, args.lookback,
                                          args.reading, args.alignment)
            if bars:
                row.update(first_bar=bars[0].index, last_bar=bars[-1].index,
                           last_time=bars[-1].time.isoformat(sep=" ", timespec="milliseconds"))
            if not covered:
                row["status"] = "export-ends-before-cutoff"
            elif len(bars) < bars_required(args.lookback, args.reading):
                row["status"] = "insufficient-bars"
            else:
                row["score"] = score(bars, args.lookback, args.reading)
                row["status"] = "ok" if row["score"] is not None else "undefined-score"
        rows.append(row)
    values = tuple(row["score"] for row in rows)
    labels = classify(values, args.lookback, args.regime)
    for row, label in zip(rows, labels):
        row["label"] = label
    group_counts = counts(labels)
    return {
        "at_ct": args.at.isoformat(sep=" ", timespec="milliseconds"),
        "lookback": args.lookback,
        "reading": args.reading,
        "alignment": args.alignment,
        "regime": args.regime,
        "banner": banner(values, group_counts, args.banner),
        "counts": count_fields(group_counts),
        "rows": rows,
    }


def audit(directory):
    exports = []
    for path in sorted(directory.glob("NQ_Tick*_*.csv")):
        match = re.fullmatch(r"NQ_Tick(\d+)_\d+\.csv", path.name)
        if match is None:
            continue
        bars = read_bars(path)
        first = next(bars, None)
        if first is None:
            continue
        last = deque(bars, maxlen=1)
        end = last[0].time if last else first.time
        exports.append({
            "file": path.name,
            "ticks": int(match[1]),
            "first_ct": first.time.isoformat(sep=" ", timespec="milliseconds"),
            "last_ct": end.isoformat(sep=" ", timespec="milliseconds"),
            "reaches_observed_date": end.date() >= OBSERVED_DATE,
        })

    scored = []
    for reading in LABEL_READINGS:
        labels = classify(OBSERVED_SCORES, DEFAULT_LOOKBACK, reading)
        group_counts = counts(labels)
        scored.append({
            "reading": reading,
            "labels": labels,
            "label_matches": sum(p == a for p, a in zip(labels, OBSERVED_LABELS)),
            "label_total": len(SCALES),
            "counts": count_fields(group_counts),
            "count_matches": sum(p == a for p, a in zip(group_counts, OBSERVED_COUNTS)),
            "count_total": len(GROUPS),
            "rounding": "100-tick row can flip" if reading == "R4" else "stable",
        })
    for reading in BANNER_READINGS:
        predicted = banner(OBSERVED_SCORES, OBSERVED_COUNTS, reading)
        scored.append({
            "reading": reading,
            "predicted": predicted,
            "matches": int(predicted == OBSERVED_BANNER),
            "total": 1,
        })
    for reading, predicted in (("F1", "5 minute"), ("F2", f"{SCALES[-1]} tick")):
        scored.append({
            "reading": reading,
            "predicted": predicted,
            "matches": int(predicted == OBSERVED_FOOTER_SIZE),
            "total": 1,
        })
    return {
        "observed_date_ct": OBSERVED_DATE.isoformat(),
        "observed_cutoff_ct": None,
        "observed_scores": {size: str(value) for size, value in zip(SCALES, OBSERVED_SCORES)},
        "observed_labels": OBSERVED_LABELS,
        "observed_counts": count_fields(OBSERVED_COUNTS),
        "observed_banner": OBSERVED_BANNER,
        "observed_footer_chart": OBSERVED_FOOTER_SIZE,
        "exports": exports,
        "numeric_readings": {
            "estimators": ESTIMATORS,
            "alignments": (*ALIGNMENTS, "A3"),
            "comparable_rows": 0,
            "numeric_error": None,
            "reason": "The screenshot has no exact cutoff. The supplied standard tick "
                      "exports stop before its date and cover only one displayed scale.",
        },
        "readings_scored": len(scored),
        "scored": scored,
    }


def size_and_path(text):
    size_text, sep, path = text.partition("=")
    if sep and size_text.isdecimal() and int(size_text) in SCALES and path:
        return int(size_text), Path(path)
    raise argparse.ArgumentTypeError("expected SIZE=PATH for one of the eight tick scales")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    audit_parser = commands.add_parser("audit", help="score display readings against the screenshot")
    audit_parser.add_argument("--bar-dir", type=Path, default=BAR_DIR)
    predict_parser = commands.add_parser("predict", help="evaluate a reading at a primary close")
    predict_parser.add_argument("--at", type=timestamp, required=True, help="US Central wall time")
    predict_parser.add_argument("--bars", type=size_and_path, action="append", required=True)
    predict_parser.add_argument("--lookback", type=int, default=DEFAULT_LOOKBACK)
    predict_parser.add_argument("--reading", choices=ESTIMATORS, default="S1")
    predict_parser.add_argument("--alignment", choices=ALIGNMENTS, default="A1")
    predict_parser.add_argument("--regime", choices=LABEL_READINGS, default="R5")
    predict_parser.add_argument("--banner", choices=BANNER_READINGS, default="B1")
    args = parser.parse_args()
    try:
        if args.command == "audit":
            result = audit(args.bar_dir)
        else:
            minimum = 4 if args.reading == "S6" else 3
            if args.lookback < minimum:
                parser.error(f"{args.reading} requires a lookback of at least {minimum}")
            result = predict(args)
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
