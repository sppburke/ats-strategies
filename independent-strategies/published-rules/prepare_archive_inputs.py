# SPDX-License-Identifier: 0BSD
"""Prepare local research inputs from the named, historical Strategy Analyzer trade exports."""

import argparse
import bisect
import csv
import json
import tempfile
from collections import defaultdict
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo

from build_hourly_pnl import build

CENTRAL = ZoneInfo("America/Chicago")
START = datetime(2023, 5, 15, 0, tzinfo=CENTRAL).astimezone(timezone.utc)
END = datetime(2026, 11, 13, 17, tzinfo=CENTRAL).astimezone(timezone.utc)
# Strategy name, market and round-turn commission plus one tick per contract, in local currency.
SEVEN = (
    ("NQ57", "NQ", "10", "oos_ml_ct_def_Strategy57_NQ17_113_r4"),
    ("YM32", "YM", "10", "oos_ml_ct_def_Strategy32CT_YM59_72_r4"),
    ("ES40", "ES", "17.50", "oos_ml_ct_def_Strategy40_ES10_74_r4"),
    ("EMD60", "EMD", "15", "oos_ap_ct_def_Strategy60_EMD31_89_r4"),
    ("RTY60", "RTY", "10", "oos_ap_ct_def_Strategy60_RTY17_94_r4"),
    ("MGC1", "MGC", "2.50", "oos_ap_ct_def_Strategy1_MGC60_8_r4"),
    ("FDAX41a", "FDAX", "30", "oos_ap_ct_def_Strategy41aCT_FDAX23_54_r4"),
)
# Separate demonstration universe, chosen by strategy ID order from plain open-source CL runs.
CRUDE = (("CL3", "CL", "15", "fit_Strategy3__CL"),
         ("CL30", "CL", "15", "fit_Strategy30__CL"),
         ("CL31", "CL", "15", "fit_Strategy31__CL"))
TRADE_FIELDS = ("strategy", "instrument", "trade_id", "entry_time", "exit_time", "pnl")


def stamp(dt):
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def central_time(raw):
    local = datetime.fromisoformat(raw).replace(tzinfo=CENTRAL)
    if local.replace(fold=1).utcoffset() != local.utcoffset():
        raise ValueError(f"ambiguous or nonexistent Central timestamp {raw}")
    return local


def session_date(local_exit):
    day = local_exit.date()
    if local_exit.time() > time(16):
        day += timedelta(days=1)
    while day.weekday() >= 5:
        day += timedelta(days=1)
    return day


def read_exports(root, runs, exchange_rates):
    rates_by_day = sorted(exchange_rates)
    out = []
    for strategy, market, cost, run in runs:
        directory = root / "runs" / run
        meta = json.loads((directory / "meta.json").read_text(encoding="utf-8"))
        first = datetime.strptime(meta["from"], "%m/%d/%Y").date()
        last = datetime.strptime(meta["to"], "%m/%d/%Y").date()
        if meta.get("status") != "ok" or first > START.astimezone(CENTRAL).date() or last < END.date():
            raise ValueError(f"incomplete historical coverage in {run}")
        with (directory / "trades.csv").open(encoding="utf-8-sig", newline="") as handle:
            for row in csv.reader(handle):
                if row[1].split()[0] != market:
                    raise ValueError(f"unexpected instrument in {run}")
                exit_time = central_time(row[7])
                if not START <= exit_time < END:
                    continue
                pnl = Decimal(row[10]) - Decimal(row[3]) * Decimal(cost)
                if market == "FDAX":
                    # Use only reference rates available before the exit date.
                    index = bisect.bisect_left(rates_by_day, exit_time.date()) - 1
                    if index < 0:
                        raise ValueError(f"no prior EUR/USD rate for {exit_time}")
                    pnl *= exchange_rates[rates_by_day[index]]
                out.append((strategy, market, run + "/" + row[0], stamp(central_time(row[6])),
                            stamp(exit_time), pnl.quantize(Decimal("0.01"))))
    return sorted(out, key=lambda trade: (datetime.fromisoformat(trade[4].replace("Z", "+00:00")), trade[2]))


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(fields)
        writer.writerows(rows)


def prepare(root, output):
    with (root / "data/eurusd_ecb.csv").open(newline="", encoding="utf-8-sig") as handle:
        rates = {date.fromisoformat(row["Date"]): Decimal(row["USD"])
                 for row in csv.DictReader(line for line in handle if not line.startswith("#")) if row["USD"]}
    trades = read_exports(root, SEVEN, rates)
    write_csv(output / "seven_trades.csv", TRADE_FIELDS, trades)
    build(output / "seven_trades.csv", output / "seven_hourly.csv", START, END)
    write_csv(output / "seven_roster.csv", ("effective_at", "strategy", "started_at", "eligible", "front_page"),
              ((stamp(START), s, stamp(START), "true", "true") for s, _, _, _ in SEVEN))

    results = defaultdict(list)
    for strategy, _, _, _, exited, pnl in trades:
        local_exit = datetime.fromisoformat(exited.replace("Z", "+00:00")).astimezone(CENTRAL)
        results[strategy, session_date(local_exit)].append(pnl)
    daily = []
    day = START.astimezone(CENTRAL).date()
    while day <= END.astimezone(CENTRAL).date():
        available = datetime.combine(day, time(16, 5), CENTRAL)
        if day.weekday() < 5 and available <= END:
            for s, _, _, _ in SEVEN:
                pnls = results[s, day]
                daily.append((s, day, stamp(available), sum(pnls), sum(x for x in pnls if x > 0),
                              -sum(x for x in pnls if x < 0), len(pnls)))
        day += timedelta(days=1)
    write_csv(output / "seven_daily.csv",
              ("strategy", "session_date", "available_at", "net", "gross_profit", "gross_loss", "trades"), daily)

    # Keep CL separate so adding this input cannot alter the seven-strategy NQ signals.
    crude_trades = read_exports(root, CRUDE, rates)
    with tempfile.TemporaryDirectory() as tmp:
        normalized = Path(tmp) / "cl_trades.csv"
        write_csv(normalized, TRADE_FIELDS, crude_trades)
        build(normalized, output / "cl_example_hourly.csv", START, END, cl_feed=True)
    return len(trades), len(crude_trades)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="2026-11-17 directory containing runs/ and data/")
    parser.add_argument("output", type=Path, help="new output directory")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("choose a new output directory")
    # Publish all five related inputs together.
    with tempfile.TemporaryDirectory(dir=args.output.parent) as tmp:
        output = Path(tmp) / "inputs"
        output.mkdir()
        count, crude_count = prepare(args.archive, output)
        output.rename(args.output)
    print(f"Prepared five CSVs from {count} portfolio trades and {crude_count} separate CL trades.")


if __name__ == "__main__":
    main()
