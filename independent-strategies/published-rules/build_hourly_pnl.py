# SPDX-License-Identifier: 0BSD
"""Aggregate normalized closed trades over an explicitly observed time interval."""

import argparse
import csv
import os
import tempfile
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

HOUR = timedelta(hours=1)


def utc_timestamp(value):
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if stamp.utcoffset() is None:
        raise ValueError(f"timestamp requires a UTC offset: {value!r}")
    return stamp.astimezone(timezone.utc)


def build(source, destination, start, end, cl_feed=False):
    if start >= end or any(t.minute or t.second or t.microsecond for t in (start, end)):
        raise ValueError("coverage bounds must be increasing whole UTC hours")
    if source.resolve() == destination.resolve():
        raise ValueError("input and output paths must differ")
    portfolio = defaultdict(Decimal)
    crude = defaultdict(Decimal)
    with source.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not {"exit_time", "instrument", "pnl"}.issubset(reader.fieldnames or ()):
            raise ValueError("expected columns exit_time,instrument,pnl")
        for row in reader:
            try:
                stamp = utc_timestamp(row["exit_time"])
                instrument = row["instrument"].strip().upper().split()[0]
                pnl = Decimal(row["pnl"])
                if not pnl.is_finite():
                    raise ValueError("nonfinite P&L")
            except (ValueError, InvalidOperation, IndexError, AttributeError, TypeError) as exc:
                raise ValueError(f"invalid trade at {source}:{reader.line_num}: {exc}") from exc
            if start <= stamp < end:
                # A fill exactly at a decision time becomes available for the next decision.
                hour_end = stamp.replace(minute=0, second=0, microsecond=0) + HOUR
                portfolio[hour_end] += pnl
                if cl_feed and instrument == "CL":
                    crude[hour_end] += pnl

    # Write out zeros only inside the caller's confirmed interval of continuous observation.
    with tempfile.NamedTemporaryFile("w", dir=destination.parent, encoding="utf-8",
                                     newline="", delete=False) as tmp:
        tmp_path = Path(tmp.name)
        try:
            writer = csv.writer(tmp, lineterminator="\n")
            writer.writerow(("hour_end_utc", "portfolio_pnl", "cl_pnl"))
            hour = start + HOUR
            while hour <= end:
                writer.writerow((hour.strftime("%Y-%m-%dT%H:%M:%SZ"),
                                 format(portfolio.get(hour, 0), "f"),
                                 format(crude.get(hour, 0), "f") if cl_feed else ""))
                hour += HOUR
            tmp.close()
            os.replace(tmp_path, destination)
        finally:
            tmp_path.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trades", type=Path, help="CSV with exit_time,instrument,pnl in one account currency")
    parser.add_argument("output", type=Path)
    parser.add_argument("--start", required=True, help="inclusive start of verified coverage (UTC hour)")
    parser.add_argument("--end", required=True, help="exclusive end of verified coverage (UTC hour)")
    parser.add_argument("--cl-feed", action="store_true",
                        help="the source includes continuously monitored CL strategies over the entire interval")
    args = parser.parse_args()
    try:
        build(args.trades, args.output, utc_timestamp(args.start), utc_timestamp(args.end), args.cl_feed)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
