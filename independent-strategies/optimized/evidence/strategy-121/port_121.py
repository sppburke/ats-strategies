"""Offline ATS 121 study. Run from this directory with OPENBLAS_NUM_THREADS=1 nice -n 10 python3 -B.

check [A|B|C]                 Compare the documented NQ deployment with both Analyzer exports.
search [A|B|C] [--jobs 2]     Check parity, score the prespecified design, write CSV/JSON/C#.
run A '{"BarSize":700}' NQ 2026-10-20 2026-11-18
                              Print actual tick-model fills (inclusive session dates).

All commands accept --data-root PATH with NQ/ES/MNQ/MES subfolders. A run overlays the
provided settings on the market's scaled replica defaults. Explicit StopTicks/TargetTicks
are always in the named market's own ticks. BarSize means prints for A and minutes for B/C.
"""

import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from datetime import date, datetime, timedelta
import gzip
import hashlib
import json
import os
from pathlib import Path
import sys

from bars_121 import get_bars, load_ticks
from check_121 import check_all
from class_121 import write_class
from fills_121 import simulate, session_days
from grid_121 import (concentration, design, market_settings, selection,
                      sensitivity_sizes, summarize)

HERE = Path(__file__).resolve().parent
START = "2025-12-08"
END = {"NQ": "2026-11-25", "ES": "2026-11-13", "MNQ": "2026-11-25", "MES": "2026-11-13"}
EPOCH = datetime(1970, 1, 1)
MARKETS = ("NQ", "ES")


def kind(code):
    return "tick" if code == "A" else "minute"


def bar_spec(code, size):
    return {"type": "Order Flow Volumetric", "base": kind(code), "value": size,
            "delta_type": "BidAsk", "ticks_per_level": 1}


def atomic_json(path, obj, indent=2):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    temp.write_text(json.dumps(obj, indent=indent, allow_nan=False) + "\n")
    temp.replace(path)


def signature(data_root, market):
    digest = hashlib.sha256(str(data_root).encode())
    for file in ("bars_121.py", "fills_121.py", "grid_121.py", "port_121.py", "design_121.md"):
        digest.update((HERE / file).read_bytes())
    for column in ("t", "last", "bid", "ask", "vol"):
        stat = (data_root / market / (column + ".npy")).stat()
        digest.update(f"{stat.st_size},{stat.st_mtime_ns},{stat.st_ino}".encode())
    return digest.hexdigest()[:20]


def score_group(task):
    root, market, chart, size, sig, members = task
    path = HERE / ".cache_121" / "scores" / sig / f"{market}_{chart}{size}_{''.join(members)}.json"
    if path.is_file():
        return market, json.loads(path.read_text())
    bars = get_bars(root, market, chart, size)
    ticks = load_ticks(root, market)
    days = session_days(bars, START, END[market])
    results = {}
    for code, settings_list in members.items():
        rows = []
        for index, nq in settings_list:
            params = market_settings(nq, market)
            fills = simulate(bars, ticks, params, market, START, END[market])
            rows.append((index, summarize(fills, days)))
        results[code] = rows
    atomic_json(path, results, indent=None)
    return market, results


def search_scores(root, grids, jobs):
    tasks = []
    for market in MARKETS:
        sig = signature(root, market)
        groups = {}
        for code, grid in grids.items():
            for i, settings in enumerate(grid):
                group = groups.setdefault((kind(code), settings["BarSize"]), {})
                group.setdefault(code, []).append((i, settings))
        for (chart, size), members in groups.items():
            tasks.append((root, market, chart, size, sig, members))
    results = {code: [{} for _ in grid] for code, grid in grids.items()}
    def collect(market, group):
        for code, rows in group.items():
            for index, summary in rows:
                results[code][index][market] = summary
    if jobs == 1:
        for task in tasks:
            collect(*score_group(task))
    else:
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            for market, group in pool.map(score_group, tasks):
                collect(market, group)
    return results


def write_csv(code, grid, summaries, scores):
    path = HERE / f"sets_121{code}.csv.gz"
    temp = path.with_suffix(".gz.tmp")
    with gzip.open(temp, "wt", newline="") as stream:
        writer = None
        for settings, markets, scores_row in zip(grid, summaries, scores):
            es = market_settings(settings, "ES")
            row = dict(settings, StopTicks_ES=es["StopTicks"], TargetTicks_ES=es["TargetTicks"], **scores_row)
            for market, samples in markets.items():
                for sample, metrics in samples.items():
                    for key, value in metrics.items():
                        row[f"{market}_{sample}_{key}"] = value
            if writer is None:
                writer = csv.DictWriter(stream, fieldnames=row.keys())
                writer.writeheader()
            writer.writerow(row)
    temp.replace(path)


def replay(root, code, nq, market, doubled=False):
    settings = market_settings(nq, market)
    bars = get_bars(root, market, kind(code), settings["BarSize"])
    ticks = load_ticks(root, market)
    days = session_days(bars, START, END[market])
    trades = simulate(bars, ticks, settings, market, START, END[market], doubled=doubled)
    return trades, days


def paired(summary):
    def f(sample):
        return sum(summary[market][sample]["sharpe"] for market in MARKETS) / 2
    first, second = f("first"), f("second")
    return dict(F=f("full"), F_first=first, F_second=second, G=min(first, second))


def describe(code, grid, summaries, scores, i):
    if i is None:
        return None
    nq = grid[i]
    spec = bar_spec(code, nq["BarSize"])
    return dict(**scores[i], settings_nq=nq, settings_es=market_settings(nq, "ES"),
                bar_nq=spec, bar_es=spec, MaxEntriesPerBar=1,
                **{market: summaries[i][market]["full"] for market in MARKETS})


def micro_checks(root, code, chosen, result):
    for market in ("MNQ", "MES"):
        cols = ("t", "bid", "ask", "last", "vol")
        if not all((root / market / (c + ".npy")).is_file() for c in cols):
            continue
        trades, days = replay(root, code, chosen, market)
        if len(days) == 0:
            continue
        metrics = summarize(trades, days)
        first = EPOCH.date() + timedelta(days=int(days[0]))
        last = EPOCH.date() + timedelta(days=int(days[-1]))
        micro = dict(metrics["full"], first_session=str(first), last_session=str(last),
                     halves=metrics, settings=market_settings(chosen, market),
                     concentration=concentration(trades, days))
        result[market] = micro
        result["chosen"][market] = metrics["full"]


def finalize(root, code, check, grid, summaries):
    scores, decision = selection(grid, summaries)
    write_csv(code, grid, summaries, scores)
    i, j = decision["chosen"], decision["first_chosen"]
    chosen = describe(code, grid, summaries, scores, i)
    ref_stats = {market: summaries[0][market]["full"] for market in MARKETS}
    ref = dict(describe(code, grid, summaries, scores, 0), settings=grid[0],
               bar=bar_spec(code, grid[0]["BarSize"]), maxent0=ref_stats, maxent1=ref_stats)
    result = dict({
        "class": f"Strategy121{code}", "feasible": True, "why_not": None,
        "port_check": check, "reference": ref, "chosen": chosen,
        "reference_stands": decision["reference_stands"], "sets_per_market": len(grid),
        "scoring_period": {"first_session": START, "second_half_starts": "2026-06-01",
                           "last_session": {m: END[m] for m in MARKETS},
                           "observed_sessions": {m: ref_stats[m]["days"] for m in MARKETS}},
        "half_year_check": dict(setting=describe(code, grid, summaries, scores, j),
                                training_leader_id=decision["first_leader"],
                                first_F=scores[j]["F_first"], held_out_F=scores[j]["F_second"],
                                held_out={market: summaries[j][market]["second"] for market in MARKETS}),
        "selection": decision, "share_of_sets_positive": decision["share_of_sets_positive"],
        "share_of_sets_positive_G": decision["share_of_sets_positive_G"],
        "share_of_sets_positive_both": decision["share_of_sets_positive_both"],
        "best_holding_excluded": describe(code, grid, summaries, scores, decision["best_holding_excluded"]),
        "concentration": {}, "seven_bar_sizes": [], "doubled_costs": {},
        "notes": [
            "Frozen design and eligibility, ties and neighbour definitions are in design_121.md.",
            "Native order-flow calibration is reproducible with calibrate_121.py; see calibration_121.json. Trades inside the spread inherit the last classified side. DeltaSl excludes the most recent print at the bar low and sums subsequent signed volume.",
            "F is the mean of the two market Sharpes. G is the lower half-period F. Selection uses neighbourhood_G.",
            "Windows and timestamps are US Central wall time. One long contract. One closed-bar entry decision; entry caps 0/1 are equivalent.",
            "Search F uses the NQ/ES tapes only. Different end dates reflect available history.",
            "Fees per side are USD 2.50 on NQ/ES and USD 0.85 on MNQ/MES. Entries and bar-close market exits pay the next print's quote plus one adverse tick. Stops trigger on last and take the following quote plus one adverse tick; a target needs a one-tick trade-through and fills at the limit.",
            "Session flatten uses the first quote at or after 30 seconds before the scheduled close (including early closes), or the final available quote if the tape ends sooner. Standard historical parity instead uses the final bar close.",
            "Stress reruns the fills with double fees, two adverse ticks and an extra contemporaneous half spread. Bracket levels follow the new entry.",
            "The in-sample neighbourhood and bar-size checks reuse the year. The first-half decision is selected without second-half returns."]
    })
    for label, idx in (("chosen", i), ("reference", 0)):
        if label == "reference" and i == 0:
            result["concentration"][label] = result["concentration"]["chosen"]
            result["doubled_costs"][label] = result["doubled_costs"]["chosen"]
            continue
        exposure, stress = {}, {}
        for market in MARKETS:
            trades, days = replay(root, code, grid[idx], market)
            if summarize(trades, days) != summaries[idx][market]:
                raise RuntimeError(f"Non-reproducible search result on {code}/{market}/{idx}")
            exposure[market] = concentration(trades, days)
            trades, days = replay(root, code, grid[idx], market, doubled=True)
            stress[market] = summarize(trades, days)
        result["concentration"][label] = exposure
        result["doubled_costs"][label] = dict(**paired(stress), **stress)
    result["doubled_costs"].update({market: result["doubled_costs"]["chosen"][market]["full"] for market in MARKETS})
    result["doubled_costs"].update({key: result["doubled_costs"]["chosen"][key] for key in ("F", "G", "F_first", "F_second")})
    for size in sensitivity_sizes(code, grid[i]["BarSize"]):
        settings = dict(grid[i], BarSize=size)
        both = {}
        for market in MARKETS:
            trades, days = replay(root, code, settings, market)
            both[market] = summarize(trades, days)
        result["seven_bar_sizes"].append(dict(BarSize=size, **paired(both),
                                              **{m: both[m]["full"] for m in MARKETS}))
    micro_checks(root, code, grid[i], result)
    atomic_json(HERE / f"result_Strategy121{code}.json", result)
    write_class(code, chosen["settings_nq"], chosen["settings_es"])
    return result


def perform_search(options, classes):
    root = options.data_root
    checks = check_all(root, classes)
    for code, item in checks.items():
        print(code, "Standard agreement", [(r["same_exit"], r["nt_trades"]) for r in item["runs"]], flush=True)
    grids = {code: design(code) for code in classes if checks[code]["passed"]}
    if grids:
        all_stats = search_scores(root, grids, options.jobs)
        for code, grid in grids.items():
            result = finalize(root, code, checks[code], grid, all_stats[code])
            print(code, "chosen", result["chosen"]["settings_nq"], "F", result["chosen"]["F"],
                  "G", result["chosen"]["G"], flush=True)
    failed = set(classes) - set(grids)
    if failed:
        raise SystemExit(f"Port agreement below 90% on at least one run for {sorted(failed)}")


def run_single(options):
    code, market = options.code, options.market
    start, end = options.start, options.end
    if date.fromisoformat(start) > date.fromisoformat(end):
        raise ValueError("Start must precede end")
    settings = market_settings(design(code)[0], market)
    settings.update(Quantity=1, Direction="Long", EnableTimeFilter=True, FlattenAtWindowEnd=True)
    supplied = json.loads(options.settings)
    if not isinstance(supplied, dict) or set(supplied) - set(settings):
        raise ValueError(f"Supply a JSON object with settings from {list(settings)}")
    settings.update(supplied)
    for key, value in settings.items():
        if key in ("EnableTimeFilter", "FlattenAtWindowEnd"):
            if type(value) is not bool:
                raise ValueError(f"{key} must be a JSON boolean")
        elif key == "Direction":
            if value != "Long":
                raise ValueError("Direction must be Long")
        elif key == "CloseLocMax":
            if type(value) not in (int, float) or not (0 <= value <= 1):
                raise ValueError("CloseLocMax must be in [0, 1]")
        elif type(value) is not int:
            raise ValueError(f"{key} must be an integer")
    if settings["Quantity"] != 1:
        raise ValueError("The study sizes each trade at one contract")
    for key in ("BarSize", "StopTicks", "TargetTicks", "MaxBarsInTrade"):
        if settings[key] <= 0:
            raise ValueError(f"{key} must be positive")
    for key in ("StartTime", "EndTime"):
        value = settings[key]
        if not (0 <= value < 240000 and value % 100 < 60 and value // 100 % 100 < 60):
            raise ValueError(f"Invalid HHmmss time for {key}")
    bars = get_bars(options.data_root, market, kind(code), settings["BarSize"])
    ticks = load_ticks(options.data_root, market)
    trades = simulate(bars, ticks, settings, market, start, end)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("entry_time_ct", "side", "entry_price", "exit_time_ct", "exit_price", "reason", "net_usd"))
    for row in trades:
        entry = EPOCH + timedelta(microseconds=int(row["entry_us"]))
        exit_time = EPOCH + timedelta(microseconds=int(row["exit_us"]))
        writer.writerow((entry.isoformat(" "), "Long", row["entry_ticks"] / 4,
                         exit_time.isoformat(" "), row["exit_ticks"] / 4,
                         row["reason"], round(float(row["net"]), 2)))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    default_root = os.getenv("ATS_TICK_DATA", HERE.parent.parent / "data")
    parser.add_argument("--data-root", type=Path, default=default_root)
    sub = parser.add_subparsers(required=True, dest="command")
    for mode in ("check", "search", "run"):
        p = sub.add_parser(mode)
        p.add_argument("--data-root", type=Path, default=argparse.SUPPRESS)
        if mode in ("check", "search"):
            p.add_argument("code", nargs="?", choices=list("ABC"))
        else:
            p.add_argument("code", choices=list("ABC"))
            p.add_argument("settings")
            p.add_argument("market", choices=list(END))
            p.add_argument("start")
            p.add_argument("end")
        if mode == "search":
            p.add_argument("--jobs", type=int, choices=range(1, 6), default=2)
    options = parser.parse_args()
    options.data_root = Path(options.data_root).resolve()
    if options.command == "run":
        run_single(options)
    else:
        classes = options.code or "ABC"
        if options.command == "check":
            print(json.dumps(check_all(options.data_root, classes), indent=2))
        else:
            perform_search(options, classes)


if __name__ == "__main__":
    main()
