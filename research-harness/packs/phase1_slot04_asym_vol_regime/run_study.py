"""Stage-2 real-bar study of the slot-04 pack. The host starts it through scripts/run_phase1_worker.sh --study-script.

Writes ledger/trials.jsonl, reports/decision.md and reports/lifecycle.json, then prints one JSON summary. The lifecycle
table describes eval speed and funded blowups. It is computed after the verdict and never feeds it.
"""
from dataclasses import replace
import json
import os
from pathlib import Path

import numpy as np
from numba import njit

from harness import data, lucid_bridge, registry, stats
from harness.fleet_sim import _NEW, _funded_day, eval_step_day
from harness.instruments import load_instrument
from harness.signals import compute_yardstick
import strategy

HERE = Path(__file__).resolve().parent
ERAS = {"era_2020_2023": ("2020-05-26", "2023-12-31"), "era_2024_2026": ("2024-01-01", "2026-07-31")}
WARMUP_END = "2020-05-26"
MAX_DROPPED = 30                                        # about 2% of the scored sessions. More means a broken feed
ROWS = ("days", "O", "H", "L", "C", "V", "ref", "session_end", "is_shortened")


def drop_unpriceable_sessions(grid, instrument):
    """Drop sessions on which any arm schedules an exit at a minute without a bar. Returns (grid, dropped dates).

    The engine raises on such a session. The rule looks at whether the bar exists, never at the trade's result, and the
    incumbent is scored on the same grid. Usually nothing is dropped.
    """
    dropped = []
    while True:
        priced = np.isfinite(grid.O + grid.H + grid.L + grid.C)
        events = np.concatenate([strategy.generate_events(grid, instrument, p) for p in strategy.PARAM_GRID.values()])
        bad = np.unique(events[~priced[events[:, 0], events[:, 6]], 0])
        if not len(bad):
            return grid, dropped
        dropped += [grid.dates[d] for d in bad]
        if len(dropped) > MAX_DROPPED:
            raise ValueError(f"{grid.dataset_id}: no exit bar on {len(dropped)} sessions, first {sorted(dropped)[:5]}")
        keep = np.setdiff1d(np.arange(len(grid.dates)), bad)
        grid = replace(grid, dates=[grid.dates[d] for d in keep], **{name: getattr(grid, name)[keep] for name in ROWS})


@njit
def _eval_lives(paths, A, eo, E, ev):
    """(status, sessions) of one evaluation per path. Status is 1 passed, -1 failed, 0 still open."""
    out = np.zeros((len(paths), 2))
    for i in range(len(paths)):
        cash, floor = 0.0, -2000.0
        for j in range(paths.shape[1]):
            cash, floor, status = eval_step_day(paths[i, j], cash, floor, A, eo, E, ev)
            if status != 0:
                out[i, 0], out[i, 1] = status, j + 1
                break
    return out


@njit
def _funded_lives(paths, eo, E, P, policy):
    """(payouts, session of the first payout, blown) of one funded account per path, on the fleet's own rules."""
    out = np.zeros((len(paths), 3))
    for i in range(len(paths)):
        account, idle, ready = _NEW, 0, 0
        for j in range(paths.shape[1]):
            idle += 1
            if j >= ready:
                account, net, paid, _, _, _ = _funded_day(paths[i, j], eo, E, P, account, policy)
                if net >= 1.0:
                    idle = 0
                if paid > 0:
                    out[i, 0] += 1
                    ready = j + 1 + policy.payout_downtime_sessions
                    if out[i, 1] == 0:
                        out[i, 1] = j + 1
                    if account.paid == 5:
                        break
            if account.cash - account.floor < policy.stuck_room_fixed or idle >= policy.inactivity_sessions:
                out[i, 2] = 1
                break
    return out


def lifecycle(grid, eras, warmup_end, *, n_paths=1000, horizon=252, block=21, seed=20261222):
    """Eval speed, funded survival and points per trade, per era, for the incumbent and every arm (base costs)."""
    mnq, A, dates = load_instrument("MNQ"), compute_yardstick(grid), np.asarray(grid.dates)
    tapes = {"incumbent_v9": lucid_bridge.build_phase1_tape(grid, A, None, mode="incumbent")}
    for arm, params in strategy.PARAM_GRID.items():
        events = strategy.generate_events(grid, mnq, params)
        tapes[arm] = lucid_bridge.build_phase1_tape(grid, A, events, mode=strategy.STUDY_MODE)
    policy, table = lucid_bridge.lucid_phase1_policy(), {}
    for arm, (eo, E, incumbent, names) in tapes.items():
        P, ev, _ = lucid_bridge.price_phase1_tape(grid, A, eo, E, incumbent, names, lucid_bridge.SCENARIOS["base"],
                                                  warmup_end_date=warmup_end)
        # A fallback row repeats its decision, so count each (day, minute, sleeve) once.
        first = np.r_[True, np.any(E[1:, :3] != E[:-1, :3], axis=1)][:len(E)] & (P[:, 0] > 0)
        for era, (start, end) in eras.items():
            sessions = np.flatnonzero((dates >= start) & (dates <= end))
            paths = sessions[stats.circular_block_indices(len(sessions), block, horizon, n_paths, seed)]
            evals, funded = _eval_lives(paths, A, eo, E, ev), _funded_lives(paths, eo, E, P, policy)
            passed, paid = evals[:, 0] > 0, funded[:, 0] > 0
            sleeves = {}
            for code, name in (names if arm == "incumbent_v9" else strategy.SLEEVES).items():
                pick = first & (E[:, 2] == code) & np.isin(E[:, 0], sessions)
                sleeves[name] = {"n": int(pick.sum()), "mean_pts": _mean(P[pick, 2]),
                                 "mean_R": _mean(P[pick, 2] / P[pick, 0])}
            table.setdefault(era, {})[arm] = {
                "eval_pass_rate": _mean(passed), "median_sessions_to_pass": _median(evals[passed, 1]),
                "funded_blown_before_payout": _mean(~paid & (funded[:, 2] > 0)),
                "funded_reached_payout": _mean(paid), "median_sessions_to_payout": _median(funded[paid, 1]),
                "payouts_per_funded_account": _mean(funded[:, 0]), "sleeves": sleeves,
            }
    return table


def _mean(x):
    return round(float(np.mean(x)), 4) if len(x) else None


def _median(x):
    return float(np.median(x)) if len(x) else None


def summarize(result, dropped):
    """The decision in one small dictionary: verdicts, base results per era and block, and the weakest stress."""
    rows = result["rows"]
    arms = {}
    for arm, info in result["verdicts"].items():
        mine = [r for r in rows if r["arm"] == arm and r["series"] == "primary"]
        weakest = min((r for r in mine if r["scenario"] in lucid_bridge.MANDATORY_STRESSES), key=lambda r: r["mean"])
        arms[arm] = {
            "verdict": info["verdict"], "reasons": len(info["reasons"]), "first_reason": (info["reasons"] or [None])[0],
            "base": {f"{r['era']}/L{r['L']}": {
                "net_yr": round(r["mean"], 2), "vs_incumbent_yr": round(r["delta_vs_inc"], 2),
                "p_adj_vs_incumbent": r["p_adj_vs_inc"], "p_adj_vs_zero": r["p_adj_vs_zero"],
                "ruin": r["p_ruin"], "worst5_outlay": round(r["worst5_outlay"], 2),
            } for r in mine if r["scenario"] == "base"},
            "weakest_stress": {"scenario": weakest["scenario"], "era": weakest["era"],
                               "net_yr": round(weakest["mean"], 2)},
        }
    keys = ("study_id", "mode", "study_s", "alpha_s", "B", "git_sha", "dataset_id", "lead", "verdict", "n_trials",
            "ledger_head")
    return {key: result[key] for key in keys} | {"dropped_sessions": dropped, "arms": arms}


def run(primary, secondary, *, study_s, B, out_dir, eras=ERAS, warmup_end=WARMUP_END, lifecycle_options=None,
        **options):
    """Clean both grids, run the registered study, then add the descriptive lifecycle table."""
    mnq, dropped = load_instrument("MNQ"), {}
    primary, dropped["primary"] = drop_unpriceable_sessions(primary, mnq)
    secondary, dropped["secondary"] = drop_unpriceable_sessions(secondary, mnq)
    result = lucid_bridge.run_phase1_lucid_study(
        f"phase1_slot04_asym_vol_regime-s{study_s}", primary, strategy.generate_events, strategy.PARAM_GRID,
        strategy.GRID_LAYOUT, study_s=study_s, eras=eras, warmup_end_date=warmup_end,
        ledger_path=out_dir / "ledger" / "trials.jsonl", mode=strategy.STUDY_MODE, secondary_grid=secondary, B=B,
        reserves_5=lucid_bridge.UNMODIFIED_V9_RESERVES, report_out=out_dir / "reports" / "decision.md",
        **strategy.THRESHOLDS, **options)
    summary = summarize(result, dropped)
    # The trials are closed by now, so a failure in this descriptive table must not turn into a failed study.
    try:
        summary["lifecycle"] = lifecycle(primary, eras, warmup_end, **(lifecycle_options or {}))
        (out_dir / "reports" / "lifecycle.json").write_text(json.dumps(summary["lifecycle"], indent=2) + "\n")
    except Exception as error:
        summary["lifecycle_error"] = f"{type(error).__name__}: {error}"
    return summary


def main():
    study_s = int(os.environ["HARNESS_STUDY_S"])
    B = registry.min_bootstrap_for_study(study_s)
    primary_grid = data.load_unadj_dev()
    secondary_grid = data.load_nt_backadj("research")
    print(json.dumps(run(primary_grid, secondary_grid, study_s=study_s, B=B, out_dir=HERE), indent=2))


if __name__ == "__main__":
    main()
