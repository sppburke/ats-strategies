"""Stage 2: the registered five-slot LucidPro study of strategy.py on real MNQ bars. The host launches it.

Writes ledger/trials.jsonl, reports/decision.md and reports/summary.json, and prints the summary.
"""
from dataclasses import fields, replace
import json
import os
from pathlib import Path

import numpy as np

from harness import data, lucid_bridge, registry, stats
from harness.fleet_sim import simulate_fleet_batch
from harness.instruments import load_instrument
from harness.signals import compute_yardstick
from strategy import (CONTROL, GRID_LAYOUT, MECHANISM_KEY, PARAM_GRID, STUDY_MODE, THRESHOLDS, generate_events)

PACK = Path(__file__).resolve().parent
ERAS = {"era_2020_2023": ("2020-05-26", "2023-12-31"), "era_2024_2026": ("2024-01-01", "2026-07-31")}
WARMUP_END = "2020-05-26"
BLOCKS, HORIZON, SEED = (21, 63), 252, 20261222
SUMMARY_FIELDS = ("mean", "mean_per_day", "delta_vs_inc_per_day", "p_adj_vs_inc", "p_adj_vs_zero", "p_ruin", "worst5_outlay")
CONTRASTS = (("hot_days_shorter", CONTROL), ("quiet_days_shorter", CONTROL), ("quiet_days_shorter", "hot_days_shorter"))


def drop_unpriceable(grid):
    """Remove sessions without a bar at a scheduled exit minute, for every arm and the incumbent alike.

    The fleet engine raises on such a session, and the strategy cannot know at entry that trading will halt. Only the
    existence of a bar is checked, never a price. Dropping a session moves later look-backs, so repeat until none is left.
    """
    mnq, dropped = load_instrument("MNQ"), []
    while True:
        events = np.vstack([generate_events(grid, mnq, params) for params in PARAM_GRID.values()])
        missing = np.unique(events[~np.isfinite(grid.C[events[:, 0], events[:, 6]]), 0])
        if not len(missing):
            return grid, dropped
        dropped += [grid.dates[d] for d in missing]
        keep = np.setdiff1d(np.arange(len(grid.dates)), missing)
        per_day = {f.name: getattr(grid, f.name)[keep] for f in fields(grid)
                   if isinstance(getattr(grid, f.name), np.ndarray)}
        grid = replace(grid, dates=[grid.dates[d] for d in keep], **per_day)


def session_points(E, P, n_sessions):
    """One-micro points per session, over the trades one account can take without overlap."""
    points, free = np.zeros(n_sessions), np.zeros(n_sessions)
    for (day, dec_m), (exit_m, pts) in zip(E[:, :2].astype(np.int64), P[:, 1:3]):
        if exit_m > 0 and dec_m >= free[day]:           # exit_m is 0 without a fill
            points[day] += pts
            free[day] = exit_m
    return points


def horizon_contrasts(grid, B):
    """Does scaling the hold beat the fixed clock? Arm against arm, in the base world, on the study's own resamples.

    The bridge compares each arm with the incumbent and with no trade, not with another arm. Fleet dollars are the question
    but are noisy. The arms share every entry, so one-micro points per session show the exit's effect more directly.
    Both read arms the bridge has already registered, and neither can change a verdict.
    """
    mnq, A, dates = load_instrument("MNQ"), compute_yardstick(grid), np.asarray(grid.dates)
    policy, tables, points = lucid_bridge.lucid_phase1_policy(), {}, {}
    for arm, params in PARAM_GRID.items():
        eo, E, incumbent, names = lucid_bridge.build_phase1_tape(grid, A, generate_events(grid, mnq, params), mode=STUDY_MODE)
        P, ev, _ = lucid_bridge.price_phase1_tape(grid, A, eo, E, incumbent, names, lucid_bridge.SCENARIOS["base"],
                                                  warmup_end_date=WARMUP_END)
        tables[arm], points[arm] = (eo, E, P, ev), session_points(E, P, len(dates))
    out = {}
    for era, (start, end) in ERAS.items():
        sessions = np.flatnonzero((dates >= max(start, WARMUP_END)) & (dates <= end))
        years = sessions[stats.era_bootstrap_paths(len(sessions), BLOCKS[0], horizon=HORIZON, stride=HORIZON, B=B, seed=SEED)]
        eras = sessions[stats.circular_block_indices(len(sessions), BLOCKS[0], len(sessions), B, SEED)]
        cash = {arm: simulate_fleet_batch(years.reshape(-1, HORIZON), A, *table, policy)[:, 0].reshape(years.shape[:2])
                for arm, table in tables.items()}
        for arm, other in CONTRASTS:
            pair = stats.paired_bootstrap_summary(cash[arm], cash[other])
            gap = points[arm] - points[other]
            out[f"{era}: {arm} minus {other}"] = {
                "usd_per_day": round(pair["expected_delta"] / HORIZON, 2),
                "ci90_usd_per_day": [round(x / HORIZON, 2) for x in pair["ci90_expected_delta"]],
                "points_per_session": round(gap[sessions].mean(), 3),
                "ci90_points_per_session": np.quantile(gap[eras].mean(axis=1), [0.05, 0.95]).round(3).tolist()}
    return out


def main():
    study_s = int(os.environ["HARNESS_STUDY_S"])
    B = registry.min_bootstrap_for_study(study_s)
    primary, primary_dropped = drop_unpriceable(data.load_unadj_dev())
    secondary, secondary_dropped = drop_unpriceable(data.load_nt_backadj("research"))
    result = lucid_bridge.run_phase1_lucid_study(
        f"phase1_slot02_vol_scaled_hold-s{study_s}", primary, generate_events, PARAM_GRID, GRID_LAYOUT,
        study_s=study_s, eras=ERAS, warmup_end_date=WARMUP_END, ledger_path=PACK / "ledger" / "trials.jsonl",
        mode=STUDY_MODE, secondary_grid=secondary, blocks=BLOCKS, B=B, horizon=HORIZON, seed=SEED,
        reserves_5=lucid_bridge.UNMODIFIED_V9_RESERVES, report_out=PACK / "reports" / "decision.md", **THRESHOLDS)

    base = {(r["era"], r["arm"]): r for r in result["rows"]
            if (r["series"], r["scenario"], r["L"]) == ("primary", "base", BLOCKS[0])}
    summary = {
        "study_id": result["study_id"], "mechanism_key": MECHANISM_KEY, "study_s": study_s, "alpha_s": result["alpha_s"],
        "B": B, "lead": result["lead"], "verdict": result["verdict"],
        "arms": {arm: {"verdict": result["verdicts"][arm]["verdict"],
                       **{era: {k: round(base[era, arm][k], 4) for k in SUMMARY_FIELDS} for era in ERAS}}
                 for arm in PARAM_GRID},
        "incumbent_usd_per_day": {era: round(base[era, "incumbent_v9"]["mean_per_day"], 2) for era in ERAS},
        "horizon_contrasts": horizon_contrasts(primary, B),
        "sessions_dropped": {"primary": primary_dropped, "secondary": secondary_dropped},
        "ledger_head": result["ledger_head"], "n_trials": result["n_trials"],
    }
    text = json.dumps(summary, indent=2)
    (PACK / "reports" / "summary.json").write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
