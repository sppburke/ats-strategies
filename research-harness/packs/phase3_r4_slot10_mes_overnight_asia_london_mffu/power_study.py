"""Synthetic power of the registered design, scored by the harness's own MFFU study path.

No market data enters here. Volatility levels are round-number assumptions, listed in HYPOTHESIS.md.

    python3 -B power_study.py --worlds null main --reps 32 --shard 0/4 --out reports/power_0.jsonl
    python3 -B power_study.py --summarize reports/power_*.jsonl
    python3 -B power_study.py --replay main
"""

import argparse
from collections import Counter
from contextlib import contextmanager
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import tempfile
from unittest import mock

import numpy as np

from harness import data, lucid_bridge, prop_bridge, registry
from harness.instruments import load_calendar, load_instrument
from packs.phase3_r4_slot10_mes_overnight_asia_london_mffu import run_study
from packs.phase3_r4_slot10_mes_overnight_asia_london_mffu.strategy import WINDOWS, generate_events


# Mean ticks of drift per window over all weak-start days. 3 ticks is about 1.5 bp at an index of 5,000.
# "slow" has the total drift of "main" but spreads it evenly over 20:00-03:30.
WORLDS = {"null": (0.0, False), "literature": (3.0, False), "weak": (12.0, False), "mid": (16.0, False),
          "main": (20.0, False), "strong": (24.0, False), "slow": (20.0, True)}
MES_VOL = ((1, 540, 2.9), (541, 930, 4.2), (931, 1320, 9.5), (1321, 1380, 4.0))  # ticks per minute
FULL = 1380


def two_by_two():
    """The rejected alternative: the same discounts, each at a second, wider stop."""
    arms = {f"{name}_s{frac:g}": dict(arm, stop_frac=frac)
            for name, arm in run_study.ARMS.items() for frac in (0.4, 0.6)}
    return arms, [[f"{name}_s{frac:g}" for frac in (0.4, 0.6)] for name in run_study.LAYOUT]


def sessions_between(first, last):
    cal = load_calendar("cme_equity_index")
    days = np.arange(np.datetime64(first), np.datetime64(last) + 1)
    dates = [str(d) for d in days[np.is_busday(days)] if str(d) not in cal.full_holidays]
    return dates, np.array([cal.session_end(d) for d in dates], dtype=np.int64)


def synthetic_grid(seed, gain=0.0, slow=False, *, first="2019-11-01", last="2026-07-31", symbol="MES", scale=1.0):
    """A fat-tailed walk with persistent volatility, plus a drift proportional to the inventory shock."""
    rng = np.random.default_rng(seed)
    dates, end = sessions_between(first, last)
    nd = len(dates)
    sigma = np.zeros(FULL + 1)
    for a, b, s in MES_VOL:
        sigma[a:b + 1] = s * scale
    log_vol = np.zeros(nd)
    shocks = rng.normal(0, 0.35 * np.sqrt(1 - 0.97 ** 2), nd)
    for d in range(1, nd):
        log_vol[d] = 0.97 * log_vol[d - 1] + shocks[d]
    vol = np.exp(log_vol - 0.35 ** 2)
    steps = rng.standard_t(5, (nd, FULL + 1)) * np.sqrt(3 / 5) * sigma * vol[:, None]
    minutes = np.arange(FULL + 1)
    steps[minutes[None, :] > end[:, None]] = 0.0

    if gain:
        full = np.flatnonzero(end == FULL)
        prior = np.searchsorted(full, np.arange(nd)) - 1
        shock = steps[:, 1:121].sum(axis=1) + np.where(prior >= 0, steps[full[np.maximum(prior, 0)], 1321:].sum(axis=1), 0)
        scale_d = np.sqrt((120 * sigma[1] ** 2 + 60 * sigma[1321] ** 2) * 2 / np.pi) * vol
        drift = gain * np.maximum(0.0, -shock / scale_d)
        if slow:
            steps[:, 121:571] += (2 * drift / 450)[:, None]
        else:
            for _, decision, exit_m in WINDOWS:
                steps[:, decision + 1:exit_m + 1] += (drift / (exit_m - decision))[:, None]

    steps[:, 0] = rng.normal(0, 6 * scale, nd) * vol
    close = np.rint(16_000 + np.cumsum(steps.ravel()).reshape(nd, -1))
    open_ = np.empty_like(close)
    open_[:, 1:] = close[:, :-1] + rng.integers(-1, 2, (nd, FULL))
    wick = np.rint(np.abs(rng.normal(0, 0.5, (2, nd, FULL + 1))) * sigma * vol[:, None])
    high, low = np.maximum(open_, close) + wick[0], np.minimum(open_, close) - wick[1]
    tick = load_instrument(symbol).tick_size
    outside = (minutes[None, :] > end[:, None]) | (minutes[None, :] == 0)
    bars = [np.where(outside, np.nan, x * tick) for x in (open_, high, low, close)]
    days = np.array(dates, dtype="datetime64[D]").astype(np.int64)
    return data.BarGrid(days, dates, *bars, np.where(outside, np.nan, 1000.0),
                        ref=np.array([data._reference_minute(d) for d in days], dtype=np.int64), session_end=end,
                        is_shortened=end < FULL, dataset_id=f"synthetic_{symbol.lower()}", symbol=symbol,
                        price_adjustment="back_adjusted" if symbol == "MES" else "unadjusted")


def merge_windows(grid):
    """One bar per holding window. Stops and timed exits are unchanged, and scoring is many times faster."""
    bars = {k: getattr(grid, k).copy() for k in ("O", "H", "L", "C", "V")}
    for _, decision, exit_m in WINDOWS:
        inside = slice(decision + 1, exit_m + 1)
        bars["O"][:, exit_m] = grid.O[:, decision + 1]
        bars["H"][:, exit_m] = grid.H[:, inside].max(axis=1)
        bars["L"][:, exit_m] = grid.L[:, inside].min(axis=1)
        for values in bars.values():
            values[:, decision + 1:exit_m] = np.nan
    return replace(grid, **bars)


def unadjusted_twin(grid, first="2025-05-21", roll_ticks=220):
    """The same trades quoted on raw contracts, so each quarterly roll jumps the price level."""
    keep = np.array([d >= first for d in grid.dates])
    dates = [d for d in grid.dates if d >= first]
    quarter = np.array([(int(d[:4]) * 12 + int(d[5:7]) - 1 + (int(d[8:]) >= 14)) // 3 for d in dates])
    shift = ((quarter - quarter[-1]) * roll_ticks * 0.25)[:, None]
    prices = {k: getattr(grid, k)[keep] + shift for k in ("O", "H", "L", "C")}
    return replace(grid, dates=dates, **prices, price_adjustment="unadjusted", dataset_id="synthetic_mes_unadj",
                   **{k: getattr(grid, k)[keep] for k in ("days", "V", "ref", "session_end", "is_shortened")})


def synthetic_feeds(seed, gain=0.0, slow=False, merged=True):
    primary = synthetic_grid(seed, gain, slow)
    if merged:
        primary = merge_windows(primary)
    mnq = synthetic_grid(seed + 1_000_000, last="2020-06-30", symbol="MNQ", scale=4.0)
    return dict(primary=primary, mnq=mnq, secondary=unadjusted_twin(primary))


def score(feeds, arms=run_study.ARMS, layout=run_study.LAYOUT, **overrides):
    """run_prop_study without its ledger and causality suite: the same screens, sessions and scorer."""
    design = dict(run_study.reservation(arms, layout), **overrides)
    grids = {}
    for role, raw in feeds.items():
        minutes = [1095, 1096, 1290, 1291] if role == "mnq" else design["required_minutes"]
        grids[role] = prop_bridge.screen_sessions(raw, max_exit_m=design["economics"]["max_exit_m"],
                                                  required_minutes=minutes, news=True)
    sessions, _ = prop_bridge._sessions(grids, design)
    policies, _ = lucid_bridge.resolve_arm_policies(arms)
    return prop_bridge._score(grids, sessions, design, generate_events, policies, 1, False)


def staged_score(feeds, arms, layout):
    """Exact on CHANGE, at half the cost when the answer is no.

    Every gate is a conjunction, so an arm that misses CHANGE on some of the gates misses it on all of them.
    """
    costs = run_study.reservation(arms, layout)["cost_scenarios"]
    first = score(feeds, arms, layout, blocks=[21], cost_scenarios={k: costs[k] for k in ("base", "half_edge", "target_first")})
    if any(verdict == "CHANGE" for verdict, _ in first[1].values()):
        return score(feeds, arms, layout), "full"
    return first, "screened"


def replay_rows(scored):
    """The scorer's cells in the order and shape that run_prop_study reports them."""
    return [dict(series=f, scenario=s, era=e, L=L, arm=a, **row)
            for (f, s, e, L), group in scored[2].items() for a, row in group.items()]


@contextmanager
def admitted(feeds):
    """Reserve the design in a throwaway registry, with synthetic feeds standing in for the host's files."""
    hashes, sha = {"synthetic": "0" * 64}, "0" * 40
    with tempfile.TemporaryDirectory() as tmp:
        ledger = Path(tmp) / "trials.jsonl"
        host = registry.Phase1Registry(Path(tmp) / "registry" / "phase3_multi_instrument.jsonl", phase="phase3")
        row = host.reserve(run_study.MECHANISM, json.loads(json.dumps(run_study.reservation())), pack_id=run_study.PACK.name,
                           dataset_hashes=hashes, code_version=sha, hypothesis_family=run_study.FAMILY,
                           require_design=True, slot=10, pack_ledger_path=ledger, **run_study.THRESHOLDS)
        env = dict(HARNESS_STATE=tmp, HARNESS_PHASE="phase3", HARNESS_STUDY_S=str(row["study_s"]),
                   HARNESS_RESERVATION_ID=row["reservation_id"], HARNESS_CODE_VERSION=sha)
        with (mock.patch.dict(os.environ, env), mock.patch.object(prop_bridge, "_load_grids", return_value=feeds),
              mock.patch.object(prop_bridge.datasets, "verified_dataset_hashes", return_value=hashes)):
            yield row, ledger


def compare(scored, result):
    """Whether run_prop_study returned the power scorer's lead, verdicts and every number, byte for byte."""
    ours = [scored[0], {a: v for a, (v, _) in scored[1].items()}, replay_rows(scored)]
    theirs = [result["lead"], {a: v["verdict"] for a, v in result["verdicts"].items()}, result["rows"]]
    a, b = (json.dumps(x, sort_keys=True).encode() for x in (ours, theirs))
    return dict(identical=a == b, bytes=len(a), sha256=hashlib.sha256(b).hexdigest())


def replay(world, seed=0):
    """The reserved study exactly as the host runs it, at the registered B, against the power scorer."""
    with admitted(dict(synthetic_feeds(seed, *WORLDS[world]))) as (_, ledger):
        result = run_study.run("synthetic-reserved-replay", ledger, report_out=ledger.with_name("report.md"))
    check = compare(score(synthetic_feeds(seed, *WORLDS[world])), result)
    return dict(world=world, seed=seed, B=result["design"]["B"], verdict=result["verdict"], lead=result["lead"],
                actionable_change=result["actionable_change"], restrictions=result["restrictions"], **check)


def summary_row(world, seed, scored, stage="full"):
    lead, verdicts, cells, _, _ = scored
    row = dict(world=world, seed=seed, stage=stage, lead=lead, verdict=verdicts[lead][0],
               arms={a: v for a, (v, _) in verdicts.items()}, reasons=verdicts[lead][1][:6])
    for (feed, scenario, era, L), cell in cells.items():
        if feed == "primary":
            row[f"{scenario}|{era}|{L}"] = {a: [round(cell[a]["mean"], 2), round(cell[a]["p_adj_vs_zero"], 6),
                                                round(cell[a]["p_ruin"], 4), round(cell[a]["worst5_outlay"], 2)]
                                            for a in verdicts}
    return row


def summarize(paths):
    """Per world: replicates that reached CHANGE, a 95% Wilson interval, and the gates that stopped the rest."""
    rows = [json.loads(line) for p in paths for line in Path(p).read_text().splitlines()]
    out = {}
    for world in dict.fromkeys(r["world"] for r in rows):
        mine = [r for r in rows if r["world"] == world]
        n, hits = len(mine), sum(r["verdict"] == "CHANGE" for r in mine)
        rate, z = hits / n, 1.96
        mid = (rate + z * z / (2 * n)) / (1 + z * z / n)
        half = z * np.sqrt(rate * (1 - rate) / n + z * z / (4 * n * n)) / (1 + z * z / n)
        base = [k for k in mine[0] if k.startswith("base|")]
        second = sum(any(r["arms"][a] == "CHANGE" and all(r[k][a][1] <= 0.1 / 6 for k in base) for a in r["arms"]) for r in mine)
        gates = Counter(g for r in mine if r["verdict"] != "CHANGE" for g in {x.split("] ")[1] for x in r["reasons"]})
        out[world] = dict(n=n, change=hits, ci95=[round(max(0.0, mid - half), 3), round(mid + half, 3)],
                          change_at_alpha_2=second, by_arm={a: sum(r["arms"][a] == "CHANGE" for r in mine) for a in mine[0]["arms"]},
                          stopped_by=dict(gates.most_common(4)))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worlds", nargs="+", default=["null", "main"], choices=WORLDS)
    parser.add_argument("--reps", type=int, default=32)
    parser.add_argument("--shard", default="0/1")
    parser.add_argument("--first", type=int, default=0)
    parser.add_argument("--staged", action="store_true")
    parser.add_argument("--two-by-two", action="store_true")
    parser.add_argument("--out", type=Path, default=run_study.PACK / "reports" / "synthetic_power.jsonl")
    parser.add_argument("--summarize", nargs="+", type=Path)
    parser.add_argument("--replay", choices=WORLDS)
    args = parser.parse_args()
    if args.replay:
        print(json.dumps(replay(args.replay), indent=1))
        return
    if args.summarize:
        print(json.dumps(summarize(args.summarize), indent=1))
        return
    shard, shards = map(int, args.shard.split("/"))
    arms, layout = two_by_two() if args.two_by_two else (run_study.ARMS, run_study.LAYOUT)
    with args.out.open("a") as out:
        for rep in range(args.first + shard, args.reps, shards):
            for world in args.worlds:
                gain, slow = WORLDS[world]
                feeds = synthetic_feeds(rep, gain, slow)
                scored = staged_score(feeds, arms, layout) if args.staged else (score(feeds, arms, layout), "full")
                row = summary_row(world + "_2x2" * args.two_by_two, rep, *scored)
                out.write(json.dumps(row) + "\n")
                out.flush()


if __name__ == "__main__":
    main()
