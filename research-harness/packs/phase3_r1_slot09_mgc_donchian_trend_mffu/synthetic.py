"""Synthetic MGC sessions on the real COMEX calendar, for the tests and for the power table. No market data.

    python3 -B synthetic.py <trend> <first seed> <histories> [bootstrap replicates]

prints how often the study's own gates pass on whole histories whose sessions drift by `trend` daily sigmas.

The volatility levels and the intraday profile are round numbers from general knowledge of the gold market. They were
not measured on the development file, which the design sandbox cannot see.
"""

import sys

import numpy as np

from packs.phase3_r1_slot09_mgc_donchian_trend_mffu.run_study import GRID_LAYOUT, PARAM_GRID, build_design
from packs.phase3_r1_slot09_mgc_donchian_trend_mffu.strategy import generate_events
from harness import lucid_bridge as lucid, mffu_sim, prop_bridge, registry, stats
from harness.data import BarGrid
from harness.instruments import load_calendar, load_instrument
from harness.signals import compute_yardstick
from harness.studies import one_micro_trades


# Share of a session's variance by Chicago hour, 17:00 to 15:59: quiet Asia, busy London, busiest around US data.
HOURLY_VARIANCE = np.array([1.5, 2, 3, 3.5, 2.5, 2, 2, 2, 3, 5, 5, 4, 3.5, 4, 11, 11, 10.5, 7, 4.5, 4, 4, 2.5, 2])
DATA_M, DATA_SHARE, DATA_JUMP = 871, 0.15, 0.35         # on 15% of days the 07:30 release gaps the open, 0.35 sigmas


def trading_dates(symbol: str, start: str, end: str) -> list[str]:
    calendar = load_calendar(load_instrument(symbol).calendar_name)
    days = np.arange(np.datetime64(start), np.datetime64(end) + 1)
    return [d for d in days[np.is_busday(days)].astype(str).tolist() if d not in calendar.full_holidays]


def make_grid(seed: int, trend: float = 0.0, *, symbol: str = "MGC", start: str = "2023-05-15",
              end: str = "2026-07-31", daily_ticks: tuple[float, float] = (200.0, 450.0)) -> BarGrid:
    """One-minute bars whose sessions drift `trend` daily sigmas in a random direction.

    daily_ticks holds the typical daily sigma before and from 2025. Volatility also clusters around those levels.
    """
    instrument = load_instrument(symbol)
    calendar = load_calendar(instrument.calendar_name)
    dates = trading_dates(symbol, start, end)
    rng, n, minutes = np.random.default_rng(seed), len(dates), calendar.regular_session_length_min

    level = np.empty(n)
    state = rng.standard_normal()
    for d, shock in enumerate(rng.standard_normal(n)):
        state = 0.97 * state + np.sqrt(1 - 0.97 ** 2) * shock
        level[d] = state
    sigma = np.where(np.array(dates) < "2025", *daily_ticks) * np.exp(0.35 * level)

    end_m = np.array([calendar.session_end(d) for d in dates], dtype=np.int64)
    closed = np.arange(1, minutes + 1) > end_m[:, None]
    share = np.where(closed, 0.0, np.repeat(HOURLY_VARIANCE / HOURLY_VARIANCE.sum() / 60, 60)[:minutes])
    noise = sigma[:, None] * np.sqrt(share)
    drift = (trend * sigma * rng.choice([-1.0, 1.0], n))[:, None] * share
    move, gap = noise * rng.standard_normal(share.shape) + drift, np.zeros_like(share)
    gap[:, DATA_M - 1] = DATA_JUMP * sigma * rng.standard_normal(n) * (rng.random(n) < DATA_SHARE)
    last = 200_000.0 + np.cumsum(move + gap).reshape(share.shape)
    first = last - move
    # Brownian bridge marginal extrema, sampled separately and rounded to the MGC grid.
    up, down = (np.sqrt(move ** 2 + 2 * noise ** 2 * rng.standard_exponential(share.shape)) for _ in range(2))
    high, low = np.floor((first + last + up) / 2), np.ceil((first + last - down) / 2)
    first, last = np.rint(first), np.rint(last)
    high, low = np.maximum(high, np.maximum(first, last)), np.minimum(low, np.minimum(first, last))

    def place(values: np.ndarray) -> np.ndarray:
        bars = np.full((n, minutes + 1), np.nan)
        bars[:, 1:] = np.where(closed, np.nan, values)
        return bars

    tick = instrument.tick_size
    days = np.array(dates, dtype="datetime64[D]").astype(np.int64)
    return BarGrid(days, dates, *(place(a * tick) for a in (first, high, low, last)), place(np.full_like(last, 50.0)),
                   ref=np.ones(n, dtype=np.int64), session_end=end_m, is_shortened=end_m < minutes, symbol=symbol,
                   dataset_id=f"synthetic_{symbol}_{seed}", price_adjustment="back_adjusted")


GATES = ("economic", "significant", "statistical_CHANGE")


def decide(seed: int, trend: float, B: int = 99) -> dict:
    """Estimate power before coverage vetoes. Short-circuit only if CHANGE is already impossible."""
    design, grid, instrument = build_design(), make_grid(seed, trend), load_instrument("MGC")
    limits, layout, arms = design["thresholds"], np.asarray(GRID_LAYOUT, dtype=object), tuple(PARAM_GRID)
    sessions, _ = prop_bridge._sessions({"primary": grid}, design)
    sessions, yard, warm = sessions["primary"], compute_yardstick(grid), grid.dates[design["warmup_sessions"]]
    tapes = {a: lucid.build_phase1_tape(grid, yard, generate_events(grid, instrument, p), mode="standalone")
             for a, p in PARAM_GRID.items()}
    priced, edge = {}, {}

    def cell(world, era, L):
        idx, cash, rows = sessions[era], {}, {}
        years = idx[stats.era_bootstrap_paths(len(idx), L, B=B, seed=design["seed"],
                                             horizon=design["horizon"], stride=design["bootstrap_stride"])]
        for a in arms:
            eo, events, flags, sleeves = tapes[a]
            if (a, world) not in priced:
                paths, ev, _ = lucid.price_phase1_tape(
                    grid, yard, eo, events, flags, sleeves, design["cost_scenarios"][world], warmup_end_date=warm,
                    max_exit_m=mffu_sim.SAFETY_FLAT, max_micros=30, instrument=instrument,
                    news_flatten_m=mffu_sim.news_flatten_m(grid.dates, events, grid.O))
                priced[a, world] = paths, ev
                if world == "base":
                    k = one_micro_trades(events, paths)
                    k = k[np.isin(events[k, 0], np.concatenate(list(sessions.values())))]
                    edge[a] = float((paths[k, 2] / paths[k, 0]).mean())
            paths, ev = priced[a, world]
            cash[a], rows[a] = lucid._simulate_fleet_matrix(
                years, yard, eo, events, paths, ev, mffu_sim.MffuPolicy(), simulate=mffu_sim.simulate_mffu_batch)
        return lucid._paired_cell(cash, rows, arms, design["horizon"], None)

    main, alpha = design["blocks"][0], registry.alpha_for_study(1)
    base = {(e, main): cell("base", e, main) for e in sessions}
    gains = np.array([min(base[e, main][a]["mean"] for e in sessions) for a in layout.flat]).reshape(layout.shape)
    alive = [a for a in arms if stats.adjacent_grid_check(gains, tuple(np.argwhere(layout == a)[0]))
             and all(base[e, main][a]["mean"] >= limits["delta_min"]
                     and base[e, main][a]["p_ruin"] <= limits["max_ruin_prob"]
                     and base[e, main][a]["worst5_outlay"] <= limits["max_outlay"] + 0.005 for e in sessions)]
    passed = 0
    if alive:
        passed = 1
        base |= {(e, L): cell("base", e, L) for e in sessions for L in design["blocks"][1:]}
        alive = [a for a in alive if all(row[a]["mean"] >= limits["delta_min"] and row[a]["adj_lower_vs_zero"] > 0
                                         and row[a]["p_adj_vs_zero"] <= alpha for row in base.values())]
    if alive:
        passed = 2
        cells = {("primary", "base", e, length): rows for (e, length), rows in base.items()}
        stresses = [s for s in design["cost_scenarios"] if s not in ("base", "target_first")]
        for world in [*stresses, "target_first"]:
            for e in sessions:
                cells["primary", world, e, main] = cell(world, e, main)
        # The bridge tests target-first reversals and every mandatory stress on the same arm.
        lead, verdicts = lucid._study_verdicts(
            cells, arms, layout, tuple(sessions), design["blocks"], stresses, alpha, **limits,
            outlay_budget=design["outlay_budget"], descendant=False, incumbent=None, require_secondary=False)
        passed += int(verdicts[lead][0] == "CHANGE")
    return dict(passed=passed, edge=edge,
                cash={a: [base[e, main][a]["mean"] for e in sessions] for a in arms})


def power(trend: float, seed: int, histories: int, B: int = 99) -> str:
    runs = [decide(s, trend, B) for s in range(seed, seed + histories)]
    lines = [f"trend {trend:.2f}, first seed {seed}, {histories} histories, B={B}, passed so far: "
             + ", ".join(f"{g} {sum(r['passed'] > i for r in runs)}" for i, g in enumerate(GATES))]
    for a in PARAM_GRID:
        first, second = np.mean([r["cash"][a] for r in runs], axis=0)
        lines.append(f"  {a:13s} {np.mean([r['edge'][a] for r in runs]):+.3f}R gross per trade, "
                     f"{first:+8,.0f} and {second:+8,.0f} USD a year by era")
    return "\n".join(lines)


if __name__ == "__main__":
    print(power(float(sys.argv[1]), *map(int, sys.argv[2:])))
