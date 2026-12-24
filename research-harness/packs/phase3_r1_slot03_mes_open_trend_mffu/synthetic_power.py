"""Synthetic MES sessions, and the chance that this design passes every study gate at s=1.

No market data. Volatility follows public yearly VIX averages and index levels, minute variance is U-shaped over the
cash session, shocks have fat tails, and one session in four carries a persistent drift whose size sets the edge.
Pricing, accounts, bootstrap and verdicts are the harness's own. Two shortcuts keep it fast: 5-minute bars after the
opening range, and stress scenarios only for histories where some arm already passes every base gate.

    python3 -B -m packs.phase3_r1_slot03_mes_open_trend_mffu.synthetic_power --seconds 150 --out <file>
"""
import argparse
from dataclasses import replace
import json
from multiprocessing import get_context
from pathlib import Path
import time

import numba
import numpy as np

from harness import lucid_bridge as lucid, mffu_sim, stats
from harness.data import BarGrid, _reference_minute
from harness.signals import compute_yardstick
from harness.instruments import load_calendar, load_instrument
from packs.phase3_r1_slot03_mes_open_trend_mffu.run_study import GRID_LAYOUT, PARAM_GRID, build_design
from packs.phase3_r1_slot03_mes_open_trend_mffu.strategy import generate_events

# Year: (average VIX, average index level). 2026 is an assumption, not an observation.
YEARS = {2019: (15, 2980), 2020: (29, 3220), 2021: (20, 4270), 2022: (26, 4100), 2023: (17, 4280),
         2024: (16, 5430), 2025: (19, 6200), 2026: (18, 6900)}
TREND_DAY_SHARE = 0.25
OPEN, CLOSE, LAST = 931, 1320, 1380


def trading_dates(first, last, calendar):
    days = np.arange(np.datetime64(first), np.datetime64(last) + 1)
    return [str(d) for d in days if np.is_busday(d) and str(d) not in calendar.full_holidays]


def synthetic_grid(symbol="MES", first="2019-05-06", last="2026-07-31", drift=0.0, seed=0, full=False,
                   price_adjustment="back_adjusted", dataset_id="synthetic_mes"):
    """drift is the total trend-day move in units of one session's cash volatility. full adds overnight bars."""
    instrument, calendar = load_instrument(symbol), load_calendar("cme_equity_index")
    rng = np.random.default_rng(seed)
    dates = trading_dates(first, last, calendar)
    nd, tick = len(dates), instrument.tick_size
    vix, level = np.array([YEARS[int(d[:4])] for d in dates], dtype=float).T

    log_vol = np.zeros(nd)
    for d in range(1, nd):
        log_vol[d] = 0.96 * log_vol[d - 1] + 0.09 * rng.standard_normal()
    # Three quarters of a day's variance falls in cash hours, and realized volatility runs below the VIX.
    sigma = level * vix / 100 / np.sqrt(252) * np.sqrt(0.75) * 0.68 * np.exp(log_vol + 0.2 * rng.standard_normal(nd))

    minute = np.arange(LAST + 1)
    since, left = minute - OPEN, CLOSE - minute
    weight = np.where((since >= 0) & (left >= 0), 1 + 3 * np.exp(-since / 25) + np.exp(-left / 20), 0.0)
    share = weight / weight.sum()
    share += np.where((minute >= 1) & (weight == 0), 0.33 / (LAST - (CLOSE - OPEN + 1)), 0.0)
    # Student-t(4) shocks: a normal shock whose variance is itself random, which the bar extremes below reuse.
    variance = share * 2 / rng.chisquare(4, size=(nd, LAST + 1))
    noise = rng.standard_normal((nd, LAST + 1)) * np.sqrt(variance)
    trend = (rng.random(nd) < TREND_DAY_SHARE) * rng.choice([-1, 1], nd) * drift
    keep_total = 1 / np.sqrt(1 + TREND_DAY_SHARE * drift ** 2)      # same volatility at every edge
    move = sigma[:, None] * keep_total * (noise + trend[:, None] * weight / weight.sum())
    move[:, 0] = 0

    start = level + np.concatenate([[0], np.cumsum(move[:-1].sum(axis=1))]) % 200
    path = start[:, None] + np.cumsum(move, axis=1)
    C = path.copy()
    O = np.concatenate([path[:, :1], path[:, :-1]], axis=1)
    # Extremes of a Brownian bridge from open to close. Anything ad hoc here gives stops a false cost.
    bridge = 2 * (sigma[:, None] * keep_total) ** 2 * variance
    H, L = ((O + C + s * np.sqrt((C - O) ** 2 + bridge * rng.exponential(1, C.shape))) / 2 for s in (1, -1))
    O, H, L, C = (np.round(a / tick) * tick for a in (O, H, L, C))
    H, L = np.maximum(H, np.maximum(O, C)), np.minimum(L, np.minimum(O, C))

    end = np.array([calendar.session_end(d) for d in dates], dtype=np.int64)
    drop = minute[None, :] > end[:, None]
    drop[:, 0] = True
    if not full:
        drop |= (minute > 1) & (minute < OPEN)
    for a in (O, H, L, C):
        a[drop] = np.nan
    V = np.where(np.isfinite(C), 100.0, np.nan)
    days = np.array(dates, dtype="datetime64[D]").astype(np.int64)
    return BarGrid(days, dates, O, H, L, C, V, ref=np.array([_reference_minute(d) for d in days]), session_end=end,
                   is_shortened=end < LAST, dataset_id=dataset_id, symbol=symbol, price_adjustment=price_adjustment)


def _slice(grid, keep, **changes):
    fields = ("days", "O", "H", "L", "C", "V", "ref", "session_end", "is_shortened")
    return replace(grid, dates=np.asarray(grid.dates)[keep].tolist(), **{f: getattr(grid, f)[keep] for f in fields},
                   **changes)


def five_minute(grid):
    """The opening range keeps its 1-minute bars. Later bars merge into blocks closing at 09:05, 09:10 and so on."""
    out = {f: getattr(grid, f).copy() for f in "OHLC"}
    blocks = {f: a[:, 961:1326].reshape(len(a), 73, 5).copy() for f, a in out.items()}      # the views are overwritten
    merged = dict(O=blocks["O"][:, :, 0], H=blocks["H"].max(2), L=blocks["L"].min(2), C=blocks["C"][:, :, 4])
    for f, a in out.items():
        a[:, 961:1326] = np.nan
        a[:, 965:1326:5] = merged[f]
    return replace(grid, **out)


def one_study(drift, seed, B, design):
    instrument, eras = load_instrument("MES"), design["era_bounds"]
    grid = five_minute(synthetic_grid(first="2019-11-01", drift=drift, seed=seed))
    yard, dates = compute_yardstick(grid), np.asarray(grid.dates)
    index = {e: np.flatnonzero((np.arange(len(dates)) >= 20) & (dates >= a) & (dates <= b)) for e, (a, b) in eras.items()}
    tapes = {a: lucid.build_phase1_tape(grid, yard, generate_events(grid, instrument, p), mode="standalone")
             for a, p in PARAM_GRID.items()}
    cells, gross = {}, {}

    def run(name, lengths):
        priced = {}
        for arm, (eo, E, flags, names) in tapes.items():
            P, ev, _ = lucid.price_phase1_tape(
                grid, yard, eo, E, flags, names, design["cost_scenarios"][name], warmup_end_date=dates[20],
                max_exit_m=mffu_sim.SAFETY_FLAT, max_micros=30, instrument=instrument,
                news_flatten_m=mffu_sim.news_flatten_m(grid.dates, E, grid.O))
            priced[arm] = yard, eo, E, P, ev, mffu_sim.MffuPolicy()
            if name == "base":
                if not (P[:, 0] > 0).any():
                    raise ValueError("The synthetic history produced no trades")
                gross[arm] = float(P[P[:, 0] > 0, 2].mean())
        for era, idx in index.items():
            for L in lengths:
                years = idx[stats.era_bootstrap_paths(len(idx), L, B=B, seed=design["seed"])]
                out = {a: lucid._simulate_fleet_matrix(years, *p, simulate=mffu_sim.simulate_mffu_batch)
                       for a, p in priced.items()}
                cash, rows = ({a: o[i] for a, o in out.items()} for i in (0, 1))
                cells["primary", name, era, L] = lucid._paired_cell(cash, rows, PARAM_GRID, 252, None)

    limits = design["thresholds"]
    run("base", (21, 63))
    base = {a: [cells["primary", "base", e, L][a] for e in eras for L in (21, 63)] for a in PARAM_GRID}
    passes = {a: all(r["mean"] >= limits["delta_min"] and r["adj_lower_vs_zero"] > 0 and r["p_adj_vs_zero"] <= 0.05
                     for r in rows) for a, rows in base.items()}
    change = False
    if any(passes.values()):
        stresses = [s for s in design["cost_scenarios"] if s != "base"]
        for name in stresses:
            run(name, (21,))
        mandatory = tuple(s for s in stresses if s != "target_first")
        lead, verdicts = lucid._study_verdicts(cells, PARAM_GRID, np.array(GRID_LAYOUT, dtype=object), tuple(eras),
                                               (21, 63), mandatory, 0.05, **limits, outlay_budget=0.0, descendant=False,
                                               incumbent=None, require_secondary=False)
        change = verdicts[lead][0] == "CHANGE"
    best = max(base, key=lambda a: min(r["mean"] for r in base[a]))
    return dict(seed=seed, gross_points=float(np.mean(list(gross.values()))), best=best, base_pass=any(passes.values()),
                change=change, cash={e: cells["primary", "base", e, 21][best]["mean"] for e in eras},
                p_ruin=max(r["p_ruin"] for r in base[best]), outlay=max(r["worst5_outlay"] for r in base[best]))


def _worker(job):
    drift, B, seconds = job
    numba.set_num_threads(1)
    design, rows, seed = build_design(), [], 0
    start = time.time()
    while time.time() - start < seconds:
        rows.append(one_study(drift, seed, B, design))
        seed += 1
    return drift, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--drifts", type=float, nargs="+", default=[0.0, 0.6, 0.85, 1.3])
    parser.add_argument("--seconds", type=float, default=150)
    parser.add_argument("--B", type=int, default=100, help="resamples per history, below the study's for speed")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    with get_context("spawn").Pool(len(args.drifts)) as pool:
        results = dict(pool.map(_worker, [(d, args.B, args.seconds) for d in args.drifts]))
    table = []
    for drift, rows in results.items():
        worst = [min(r["cash"].values()) for r in rows]
        table.append(dict(drift=drift, studies=len(rows), gross_points=float(np.mean([r["gross_points"] for r in rows])),
                          cash=float(np.mean([list(r["cash"].values()) for r in rows])),
                          worst_era_cash=float(np.mean(worst)), p_base_pass=float(np.mean([r["base_pass"] for r in rows])),
                          p_change=float(np.mean([r["change"] for r in rows])),
                          p_ruin=float(np.mean([r["p_ruin"] for r in rows])),
                          outlay=float(np.mean([r["outlay"] for r in rows]))))
        print(json.dumps(table[-1]), flush=True)
    if args.out:
        args.out.write_text(json.dumps(dict(B=args.B, table=table, studies=results), indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
