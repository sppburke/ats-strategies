"""Synthetic MES bars, and how often this study's real verdict code would return CHANGE on them. Reads no market data.

    PYTHONPATH=src:. python3 -B -m packs.phase3_r1_slot06_mes_tsmom_boxcar.synthetic_power

An effect of 1 is the size published for the S&P 500 future: a slope of 0.0663 on short-gamma days and 0.0082 on the rest
(Baltussen et al. 2021, Table 7), with 48% of days short gamma. HYPOTHESIS.md compares the simulated moments with the papers.
"""
import argparse
from dataclasses import replace
from datetime import date, datetime, timedelta

import numpy as np

from packs.phase3_r1_slot06_mes_tsmom_boxcar.run_study import PARAM_GRID, SETTINGS, build_design
from packs.phase3_r1_slot06_mes_tsmom_boxcar.strategy import (
    CASH_CLOSE_M, DECISION_M, HALF_DAY_CASH_CLOSE_M, HALF_DAY_END, day_moves, generate_events)
from harness import lucid_bridge, prop_bridge, stats, studies
from harness.signals import compute_yardstick
from harness.data import BarGrid
from harness.instruments import load_calendar, load_instrument

LAST_M = 1380
DAILY_SD_PTS = 58.0                                     # about 1.45% of 4,000 and 1.0% of 5,900
SHORT_GAMMA_SHARE, SLOPE_SHORT, SLOPE_LONG = 0.48, 0.0663, 0.0082
STUDY_SPAN = (("2019-05-06", "2026-07-31"),)


def variance_shares() -> np.ndarray:
    """Assumed variance by minute 1..1380. The last half hour gets 9%, an SD ratio of 0.30."""
    morning_to_1430 = np.array([17, 10.5, 8.5, 7, 6, 5.2, 5, 5.3, 5.6, 6.2, 6.7, 7.2])
    half_hours = np.r_[0.58 * morning_to_1430 / morning_to_1430.sum(), 0.09]
    return np.r_[np.full(930, 0.30 / 930), np.repeat(half_hours / 30, 30), np.full(60, 0.03 / 60)]


def calendar_grid(spans=STUDY_SPAN, symbol="MES") -> BarGrid:
    """Every session the pinned calendar lists in the spans, without prices."""
    calendar = load_calendar(load_instrument(symbol).calendar_name)
    dates = [d.isoformat() for first, last in spans
             for d in (date.fromisoformat(first) + timedelta(n)
                       for n in range((date.fromisoformat(last) - date.fromisoformat(first)).days + 1))
             if d.weekday() < 5 and d.isoformat() not in calendar.full_holidays]
    evenings = [datetime.fromisoformat(d) - timedelta(hours=7) for d in dates]                  # 17:00 the day before
    summer = np.array([e.replace(tzinfo=calendar.zoneinfo()).utcoffset() == timedelta(hours=-5) for e in evenings])
    end = np.array([calendar.session_end(d) for d in dates], dtype=np.int64)
    empty = np.full((len(dates), LAST_M + 1), np.nan)
    return BarGrid(np.array(dates, dtype="datetime64[D]").astype(np.int64), dates, *[empty] * 5,
                   ref=np.where(summer, 61, 1), session_end=end, is_shortened=end < LAST_M, dataset_id="synthetic",
                   cutoff_utc="2026-08-01T00:00:00Z", symbol=symbol, price_adjustment="back_adjusted")


def fill_bars(grid: BarGrid, seed: int, effect: float, level=5000.0, daily_sd=DAILY_SD_PTS, tick=0.25) -> BarGrid:
    """Random bars with volatility clustering, fat tails and a last-half-hour drift of slope x the day's move so far."""
    rng, nd = np.random.default_rng(seed), len(grid.days)
    state = rng.normal(size=nd) * 0.45 * np.r_[1.0, np.full(nd - 1, np.sqrt(1 - 0.97**2))]
    for d in range(1, nd):
        state[d] += 0.97 * state[d - 1]
    sd = daily_sd * np.exp(state + 0.20 * rng.normal(size=nd) - 0.45**2 - 0.20**2)
    half_hour = np.repeat(np.exp(0.25 * rng.normal(size=(nd, LAST_M // 30)) - 0.25**2), 30, axis=1)
    sd = sd[:, None] * np.sqrt(variance_shares()) * half_hour
    steps = sd * rng.standard_t(5, size=sd.shape) * np.sqrt(3 / 5)
    steps[np.arange(1, LAST_M + 1) > grid.session_end[:, None]] = 0.0

    # The day's move runs from the last stock-market close. The drift itself lies before a close, so it never enters.
    path = np.cumsum(steps).reshape(nd, LAST_M)
    # A latent gamma regime persists until a redraw (10% daily probability).
    # Draw separately so high-volatility sessions do not all get the stronger slope.
    gamma_rng = np.random.default_rng([seed, 1])
    redraw = gamma_rng.random(nd) < 0.10
    regime = np.maximum.accumulate(np.where(redraw, np.arange(nd), 0))
    short = gamma_rng.random(nd)[regime] < SHORT_GAMMA_SHARE
    slope = np.where(short, SLOPE_SHORT, SLOPE_LONG)
    close = None
    for d, end in enumerate(grid.session_end):
        if end >= CASH_CLOSE_M:
            if close is not None:
                steps[d, DECISION_M:CASH_CLOSE_M] += effect * slope[d] * (path[d, DECISION_M - 1] - close) / 30
            close = path[d, CASH_CLOSE_M - 1]
        elif end == HALF_DAY_END:
            close = path[d, HALF_DAY_CASH_CLOSE_M - 1]

    ticks = np.rint((level + np.cumsum(steps)) / tick)
    opens = np.r_[round(level / tick), ticks[:-1]].reshape(nd, LAST_M)
    closes = ticks.reshape(nd, LAST_M)
    # Extremes of a Brownian bridge. Without them a stop fill would be too kind, because price would jump over the stop.
    reach = [np.sqrt((closes - opens) ** 2 - 2 * (sd / tick) ** 2 * np.log(rng.random(sd.shape))) for _ in range(2)]
    highs = np.maximum(np.rint((opens + closes + reach[0]) / 2), np.maximum(opens, closes))
    lows = np.minimum(np.rint((opens + closes - reach[1]) / 2), np.minimum(opens, closes))
    fields = {}
    for name, values in dict(O=opens * tick, H=highs * tick, L=lows * tick, C=closes * tick, V=np.ones_like(sd)).items():
        bars = np.full((nd, LAST_M + 1), np.nan)
        bars[:, 1:] = values
        bars[np.arange(LAST_M + 1) > grid.session_end[:, None]] = np.nan
        fields[name] = bars
    return replace(grid, **fields)


def price(grid: BarGrid, events: np.ndarray, scenario="base") -> np.ndarray:
    """Fills from the harness's own MES pricing, one row per event. Column 2 is points per contract before fees."""
    design, any_yardstick = build_design(), np.ones(len(grid.days))
    offsets, tape, flags, names = lucid_bridge.build_phase1_tape(grid, any_yardstick, events, mode="standalone")
    return lucid_bridge.price_phase1_tape(
        grid, any_yardstick, offsets, tape, flags, names, design["cost_scenarios"][scenario],
        warmup_end_date=grid.dates[0], max_exit_m=design["economics"]["max_exit_m"],
        max_micros=design["economics"]["max_micros"], instrument=load_instrument("MES"))[0]


def unadjusted_tail(grid: BarGrid, rolls=()) -> BarGrid:
    """A shorter observation of the same market with optional synthetic contract jumps."""
    keep = np.asarray(grid.dates) >= "2025-05-20"
    tail = replace(grid, dates=np.asarray(grid.dates)[keep].tolist(), price_adjustment="unadjusted",
                   **{f: getattr(grid, f)[keep] for f in ("days", "O", "H", "L", "C", "V", "ref", "session_end",
                                                         "is_shortened")})
    for d in map(tail.dates.index, rolls):
        for prices in (tail.O, tail.H, tail.L, tail.C):
            prices[d, tail.ref[d] + 60:] += 50.0
            prices[d + 1:] += 50.0
    return tail


def base_screen(grid, sessions, design, policies):
    """Necessary condition for CHANGE. Reproduce the primary L=21 cell in both eras before scoring stresses."""
    base, terms = design["cost_scenarios"]["base"], design["economics"]
    scored = np.concatenate(list(sessions.values()))
    paths = {era: idx[stats.era_bootstrap_paths(len(idx), design["blocks"][0], horizon=design["horizon"],
                                               B=design["B"], stride=design["bootstrap_stride"], seed=design["seed"])]
             for era, idx in sessions.items()}
    instrument, yard, arms = load_instrument("MES"), compute_yardstick(grid), {}
    for arm, params in PARAM_GRID.items():
        tape = lucid_bridge.build_phase1_tape(grid, yard, generate_events(grid, instrument, params), mode="standalone")
        funded, evaluation, _ = lucid_bridge.price_phase1_tape(
            grid, yard, *tape, base, warmup_end_date=grid.dates[design["warmup_sessions"]],
            max_exit_m=terms["max_exit_m"], max_micros=terms["max_micros"], instrument=instrument)
        policy = policies[arm]._replace(**dict(studies.FLEETS[design["firm"]], lucid_eval_fee=base["eval_fee"],
                                               real_rt_fee=base["rt_fee"]))
        cash = {era: lucid_bridge._simulate_fleet_matrix(
            years, yard, tape[0], tape[1], funded, evaluation, policy)[1]["mean"] for era, years in paths.items()}
        fills = (funded[:, 0] > 0) & np.isin(tape[1][:, 0], scored)
        arms[arm] = dict(ticks=funded[fills, 2].mean() / instrument.tick_size,
                         trades=fills.sum() * design["horizon"] / len(scored),
                         cash=cash, eligible=min(cash.values()) >= design["thresholds"]["delta_min"])
    return arms


def judge(effect: float, seed: int, B: int) -> dict:
    """Only skip the remaining gates when no arm can earn CHANGE under the registered rule."""
    grid, design = fill_bars(calendar_grid(), seed, effect), build_design()
    design["B"] = B
    grids = {"primary": grid, "secondary": unadjusted_tail(grid)}
    sessions, _ = prop_bridge._sessions(grids, design)
    policies, _ = lucid_bridge.resolve_arm_policies(PARAM_GRID)
    arms = base_screen(grid, sessions["primary"], design, policies)
    eligible = any(arm["eligible"] for arm in arms.values())
    change = False
    if eligible:
        # MNQ is diagnostic only. A small synthetic grid suffices for the power exercise.
        mnq = fill_bars(calendar_grid((("2024-01-02", "2024-06-28"),), "MNQ"), 0, 0.0, 17_000.0, 230.0)
        grids["mnq"] = replace(mnq, price_adjustment="unadjusted")
        sessions, _ = prop_bridge._sessions(grids, design)
        _, verdicts, _, _, _ = prop_bridge._score(grids, sessions, design, generate_events, policies, 1, False)
        change = any(v.startswith("CHANGE") for v, _ in verdicts.values())
    scored = np.concatenate(list(sessions["primary"].values()))
    x = day_moves(grid)[scored]
    y = (grid.C[:, CASH_CLOSE_M] - grid.C[:, DECISION_M])[scored]
    ok = np.isfinite(x) & np.isfinite(y)
    return dict(arms=arms, eligible=eligible, change=change, slope=np.polyfit(x[ok], y[ok], 1)[0], sd=y[ok].std())


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--effects", type=float, nargs="+", default=[0.0, 1.0, 3.0])
    parser.add_argument("--worlds", type=int, default=32)
    parser.add_argument("--B", type=int, default=SETTINGS["B"])
    args = parser.parse_args(argv)
    print(f"Study 1 synthetic power, B={args.B}, {args.worlds} histories per effect, seeds from 1000")
    print("effect | histories meeting both base L=21 hurdles | CHANGE | slope | closing SD (pt)")
    print("Each arm reports annual trades, gross ticks per trade and annual cash by era")
    for effect in args.effects:
        runs = [judge(effect, 1000 + n, args.B) for n in range(args.worlds)]
        print(effect, sum(r["eligible"] for r in runs), sum(r["change"] for r in runs),
              np.mean([r["slope"] for r in runs]), np.mean([r["sd"] for r in runs]), sep=" | ")
        for arm in PARAM_GRID:
            values = [r["arms"][arm] for r in runs]
            print(arm, np.mean([v["trades"] for v in values]), np.mean([v["ticks"] for v in values]),
                  *np.mean([list(v["cash"].values()) for v in values], axis=0), flush=True)


if __name__ == "__main__":
    main()
