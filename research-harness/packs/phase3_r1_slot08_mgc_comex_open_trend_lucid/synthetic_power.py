"""Synthetic MGC sessions, and the power of the registered design at s = 1. Reads no market data.

From research-harness/, with PYTHONPATH=src:. set:
    python3 -B -m packs.phase3_r1_slot08_mgc_comex_open_trend_lucid.synthetic_power
"""
import argparse
from pathlib import Path
import tempfile

import numpy as np

from harness.data import RESEARCH, BarGrid, _reference_minute
from harness.instruments import load_calendar, load_instrument
from harness.optimizer import simulate_generic_trades
from harness.lucid_bridge import MAX_EXIT_M
from harness.prop_bridge import GOLD_ERAS, run_prop_study, screen_sessions
from packs.phase3_r1_slot08_mgc_comex_open_trend_lucid.run_study import GRID_LAYOUT, PARAM_GRID, STUDY, THRESHOLDS
from packs.phase3_r1_slot08_mgc_comex_open_trend_lucid.strategy import EXIT_M, OPEN_FIRST_M, generate_events

MGC = load_instrument("MGC")
FLOOR = slice(OPEN_FIRST_M, EXIT_M + 1)     # 07:20-12:25 CT, where the injected drift lives

# Assumed full-day range in points. These scenario inputs are independent of the staged development file.
DAILY_RANGE = {"2023-05-15": 21, "2023-10-15": 24, "2024-03-15": 28, "2024-08-01": 36, "2024-12-31": 34,
               "2025-04-15": 75, "2025-07-15": 45, "2025-10-20": 95, "2025-12-15": 70, "2026-01-31": 170,
               "2026-03-20": 150, "2026-05-15": 100, "2026-07-31": 85}
# Variance per minute by (first, last) minute: Asia, London, the floor open, the releases, midday, the afternoon.
SHAPE = ((1, 120, .35), (121, 480, .45), (481, 860, .8), (861, 870, 1.5), (871, 990, 2.6), (991, 1050, 2.0),
         (1051, 1170, 1.3), (1171, 1380, .5))


def _calendar(name, sessions):
    cal = load_calendar(name)
    days = np.arange(np.datetime64("2023-05-15"), np.datetime64(RESEARCH[0]) + 1)
    dates = [str(d) for d in days if np.is_busday(d) and str(d) not in cal.full_holidays][:sessions]
    return dates, np.array(dates, "datetime64[D]").astype(np.int64), np.array([cal.session_end(d) for d in dates])


def _grid(symbol, tick, dates, days, end, start, step, wick, **fields):
    """Place close-to-close steps and wicks on whole ticks, with no bar after a session's end."""
    close = start[:, None] + np.cumsum(step, axis=1)
    opened = np.concatenate([np.full((len(days), 1), np.nan), close[:, :-1]], axis=1)
    high, low = np.maximum(opened, close) + wick[0], np.minimum(opened, close) - wick[1]
    lift = max(0.0, 300.0 - np.nanmin(low))
    absent = np.arange(step.shape[1]) > end[:, None]
    absent[:, 0] = True
    bars = [np.where(absent, np.nan, np.rint((px + lift) / tick) * tick) for px in (opened, high, low, close)]
    return BarGrid(days, dates, *bars, np.where(absent, np.nan, 100.0),
                   ref=np.array([_reference_minute(d) for d in days]), session_end=end,
                   cutoff_utc=RESEARCH[1], symbol=symbol, **fields)


def make_mgc_grid(seed, theta=0.0, sessions=None):
    """Sessions on the real COMEX calendar with fat tails and clustered volatility.

    Each day draws one latent drift for 07:20-12:25 CT, normal with a standard deviation of theta times that window's
    noise. At theta = 0 prices are a martingale and no breakout rule has an edge.
    """
    rng = np.random.default_rng(seed)
    dates, days, end = _calendar("cme_comex_metals", sessions)
    n = len(days)
    knots = np.array(list(DAILY_RANGE), "datetime64[D]").astype(np.int64)
    shock = rng.normal(size=n)
    for i in range(1, n):
        shock[i] = 0.6 * shock[i - 1] + 0.8 * shock[i]
    day_range = np.exp(np.interp(days, knots, np.log(list(DAILY_RANGE.values()))) + 0.35 * shock - 0.06)

    variance = np.zeros((n, 1381))
    for first, last, weight in SHAPE:
        variance[:, first:last + 1] = weight
    variance[rng.random(n) < 0.4, 871:876] *= 7             # the first five minutes after a 07:30 release
    sd = day_range[:, None] / 1.6 * np.sqrt(variance / variance.sum(axis=1).mean())
    step = sd * rng.standard_t(4, size=sd.shape) / np.sqrt(2)
    window = sd[:, FLOOR] ** 2
    step[:, FLOOR] += (theta * rng.normal(size=(n, 1)) * window / np.sqrt(window.sum(axis=1, keepdims=True)))

    gaps = np.r_[0.0, step[:-1].sum(axis=1) + rng.normal(size=n - 1) * day_range[1:] * 0.05]
    wick = rng.exponential(size=(2, *sd.shape)) * sd * 0.45
    return _grid("MGC", MGC.tick_size, dates, days, end, 2000.0 + np.cumsum(gaps), step, wick,
                 is_shortened=end < 1380, dataset_id=f"synthetic_mgc_{seed}", price_adjustment="back_adjusted")


def make_mnq_grid(seed, sessions=None):
    """An MNQ random walk, only there to feed the mandatory diversification diagnostics."""
    rng = np.random.default_rng((seed, 1))
    dates, days, end = _calendar("cme_equity_index", sessions)
    variance = np.full(1381, 0.4)
    variance[0], variance[931:1321] = 0.0, 2.2
    sd = np.tile(180 * np.sqrt(variance / variance.sum()), (len(days), 1))
    step = sd * rng.normal(size=sd.shape)
    start = 15_000 + np.r_[0.0, np.cumsum(step[:-1].sum(axis=1))]
    return _grid("MNQ", 0.25, dates, days, end, start, step, np.full((2, 1, 1), 1.0),
                 is_shortened=end <= 1320, dataset_id=f"synthetic_mnq_{seed}")


def gross_ticks(grid, params):
    """Mean gross ticks per filled trade after screening and warmup, before fees and slippage."""
    events = generate_events(grid, MGC, params)
    paths = simulate_generic_trades(grid.O, grid.H, grid.L, grid.C, grid.session_end, events, MGC.tick_size, 0,
                                    np.zeros((len(grid.days), 2)), False, True, False)
    scored = (events[:, 0] >= STUDY["warmup_sessions"]) & (paths[:, 0] == 1)
    dates = np.asarray(grid.dates)[events[scored, 0]]
    ticks = np.rint(paths[scored, 4] / MGC.tick_size)
    return [float(ticks[(dates >= a) & (dates <= b)].mean()) for a, b in GOLD_ERAS.values()]


def last_half_hour(grid):
    """Descriptive proxy for Baltussen et al. (2021), never an input to a signal.

    Normalize changes in points by full-session realized volatility. Pool pairs across histories.
    """
    settlement = 1170  # 12:30 CT, distinct from the strategy's scheduled exit
    full = np.flatnonzero(~grid.is_shortened[1:] & ~grid.is_shortened[:-1]) + 1
    volatility = np.sqrt((np.diff(grid.C[full, 1:], axis=1) ** 2).sum(axis=1))
    noon = grid.C[full, settlement - 30]
    return (noon - grid.C[full - 1, settlement]) / volatility, (grid.C[full, settlement] - noon) / volatility


def measure(theta, histories, B, first_seed=1000):
    """Score independent histories with the registered design and the real runner."""
    rest, last, gross, cash, verdicts, passed, beat_costs = [], [], [], [], [], [], []
    mnq = make_mnq_grid(0)
    with tempfile.TemporaryDirectory() as folder:
        for seed in range(first_seed, first_seed + histories):
            grid = make_mgc_grid(seed, theta)
            pair = last_half_hour(grid)
            rest.append(pair[0])
            last.append(pair[1])
            # Simulate the seven known gaps on regularly spaced full sessions, independently of returns.
            gaps = np.flatnonzero(~grid.is_shortened)[100:800:100]
            for bars in (grid.O, grid.H, grid.L, grid.C, grid.V):
                bars[gaps, 1325] = np.nan
            screened = screen_sessions(grid, max_exit_m=MAX_EXIT_M, required_minutes=STUDY["required_minutes"])
            gross.append(np.mean([gross_ticks(screened, p) for p in PARAM_GRID.values()], axis=0))
            study = run_prop_study(f"power-{seed}", grid, generate_events, PARAM_GRID, GRID_LAYOUT, study_s=1,
                                   ledger_path=Path(folder) / f"{seed}.jsonl", mnq_grid=mnq, git_sha="synthetic",
                                   allow_small_b_synthetic=True, **{**STUDY, "B": B}, **THRESHOLDS)
            base = [r for r in study["rows"] if r["scenario"] == "base"]
            stresses = ("half_edge", "stress_fee", "track2_1x", "track2_2x", "list_223")
            stress = [r for r in study["rows"] if r["scenario"] in stresses]
            cash.append([next(r["mean"] for r in base if r["arm"] == study["lead"]
                              and r["era"] == era and r["L"] == 21) for era in GOLD_ERAS])
            verdicts.append(study["verdict"])
            passed.append(any(all(r["p_adj_vs_zero"] <= study["alpha_s"] for r in base if r["arm"] == arm)
                              for arm in PARAM_GRID))
            beat_costs.append(any(all(r["mean"] > 0 for r in stress if r["arm"] == arm) for arm in PARAM_GRID))
    rest, last = np.concatenate(rest), np.concatenate(last)
    slope, r2 = np.polyfit(rest, last, 1)[0], np.corrcoef(rest, last)[0, 1] ** 2
    return dict(theta=theta, histories=histories, slope=slope, r2=r2, gross=np.mean(gross, axis=0),
                cash=np.mean(cash, axis=0), p_gate=np.mean(passed), stress_gate=np.mean(beat_costs),
                keep=np.mean([v == "KEEP" for v in verdicts]), change=np.mean([v == "CHANGE" for v in verdicts]))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--theta", type=float, nargs="+", default=[0.0, 0.64, 1.0, 1.25])
    parser.add_argument("--histories", type=int, default=40)
    parser.add_argument("--first-seed", type=int, default=1000)
    parser.add_argument("--B", type=int, default=STUDY["B"])
    args = parser.parse_args(argv)
    print("| theta | histories | last-30m slope x100 | last-30m R2 | gross ticks/trade by era | lead cash/yr by era "
          "| all p_adj <= 0.05 | all stresses > 0 | KEEP | CHANGE |\n|---|---|---|---|---|---|---|---|---|---|", flush=True)
    for theta in args.theta:
        m = measure(theta, args.histories, args.B, args.first_seed)
        print(f"| {theta:g} | {m['histories']} | {100 * m['slope']:+.2f} | {m['r2']:.2%} "
              f"| {m['gross'][0]:+.1f} / {m['gross'][1]:+.1f} | {m['cash'][0]:+,.0f} / {m['cash'][1]:+,.0f} "
              f"| {m['p_gate']:.1%} | {m['stress_gate']:.1%} | {m['keep']:.1%} | {m['change']:.1%} |", flush=True)


if __name__ == "__main__":
    main()
