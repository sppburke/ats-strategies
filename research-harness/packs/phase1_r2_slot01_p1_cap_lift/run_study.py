"""Stage-2 entry point for the Payout-1 cap-lift study. The host runs it inside `sandbox.sh --mode=sweep`.

It writes only ledger/trials.jsonl and reports/decision.md, and prints one JSON document to stdout.
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path
from typing import Any

import numpy as np
from numba import njit

import strategy
from harness import data, lucid_bridge, registry
from harness.fleet_sim import _ACTIVE_MIN, _NEW, _funded_day
from harness.signals import compute_yardstick
from harness.sim_core import _V9

PACK = Path(__file__).resolve().parent
ERAS = {"era_2020_2023": ("2020-05-26", "2023-12-31"), "era_2024_2026": ("2024-01-01", "2026-07-31")}
WARMUP_END_DATE = "2020-05-26"
BLOCKS = (21, 63)
LIFE_SESSIONS = 252


@njit
def p1_lives(starts, horizon, eo, E, P, policy, reference):
    """Fresh funded accounts, one per start, run until Payout 1 or until the account ends.

    Columns: sessions to Payout 1 (0 = never paid), sessions on which the arm's day P&L differs from the
    reference policy's from the same opening state, and the summed difference in dollars.
    """
    out = np.zeros((len(starts), 3))
    for i in range(len(starts)):
        state, idle = _NEW, 0
        for j in range(horizon):
            if state.cash - state.floor < _V9.stuck_room:
                break
            d = starts[i] + j
            ref_net = _funded_day(d, eo, E, P, state, reference)[1]
            state, net, amount, _, _, _ = _funded_day(d, eo, E, P, state, policy)
            if net != ref_net:
                out[i, 1] += 1
                out[i, 2] += net - ref_net
            if amount > 0:
                out[i, 0] = j + 1
                break
            idle = 0 if net >= _ACTIVE_MIN else idle + 1
            if state.cash <= state.floor or idle >= policy.inactivity_sessions:
                break
    return out


def p1_timing(grid: data.BarGrid, eras: dict[str, tuple[str, str]] = ERAS, *,
              warmup_end_date: str = WARMUP_END_DATE, horizon: int = LIFE_SESSIONS) -> dict[str, Any]:
    """Descriptive only: how fast each registered arm reaches Payout 1 on overlapping historical starts.

    It adds no arm, feeds no gate and cannot change the verdict.
    """
    A = compute_yardstick(grid)
    eo, E, inc_flag, names = lucid_bridge.build_phase1_tape(grid, A, None, mode="incumbent")
    P, _, _ = lucid_bridge.price_phase1_tape(grid, A, eo, E, inc_flag, names, lucid_bridge.SCENARIOS["base"],
                                             warmup_end_date=warmup_end_date)
    incumbent = lucid_bridge.lucid_phase1_policy()
    arms, _ = lucid_bridge.resolve_arm_policies(strategy.PARAM_GRID, arm_policies=strategy.ARM_POLICIES)
    dates = np.asarray(grid.dates)
    last_start = np.flatnonzero(dates <= max(end for _, end in eras.values()))[-1] - horizon + 1
    table: dict[str, Any] = {}
    for era, (start, end) in eras.items():
        starts = np.flatnonzero((dates >= max(start, warmup_end_date)) & (dates <= end))
        starts = starts[starts <= last_start]
        table[era] = {"starts": len(starts), "arms": {}}
        if not len(starts):
            continue
        for arm, policy in {"incumbent_v9": incumbent, **arms}.items():
            lives = p1_lives(starts, horizon, eo, E, P, policy, incumbent)
            paid = lives[lives[:, 0] > 0, 0]
            changed = lives[:, 1].sum()
            table[era]["arms"][arm] = {
                "p1_reached_pct": 100.0 * len(paid) / len(starts),
                "median_sessions_to_p1": float(np.median(paid)) if len(paid) else None,
                "changed_sessions_per_life": float(lives[:, 1].mean()),
                "mean_usd_per_changed_session": float(lives[:, 2].sum() / changed) if changed else None,
            }
    return table


def summarize(result: dict[str, Any]) -> dict[str, Any]:
    """The decision, the primary base cells and the worst mandatory stress, per arm."""
    keep = ("mean", "mean_per_day", "delta_vs_inc", "delta_vs_inc_per_day", "ci90_vs_inc", "adj_lower_vs_inc",
            "p_adj_vs_inc", "delta_vs_zero", "p_adj_vs_zero", "p_ruin", "worst5_outlay")
    arms: dict[str, Any] = {}
    for arm in strategy.PARAM_GRID:
        rows = [r for r in result["rows"] if r["arm"] == arm]
        stressed = [r for r in rows if r["series"] == "primary" and r["scenario"] in lucid_bridge.MANDATORY_STRESSES]
        worst = min(stressed, key=lambda r: r["delta_vs_inc"])
        arms[arm] = {
            **result["verdicts"][arm],
            "policy": result["arm_policies"][arm],
            "primary_base": {f"{r['era']}/L{r['L']}": {k: r[k] for k in keep}
                             for r in rows if r["series"] == "primary" and r["scenario"] == "base"},
            "secondary_base_delta_vs_inc": {r["era"]: r["delta_vs_inc"] for r in rows if r["series"] == "secondary"},
            "worst_stress_vs_inc": {k: worst[k] for k in ("scenario", "era", "delta_vs_inc")},
        }
    incumbent = {f"{r['era']}/L{r['L']}": {k: r[k] for k in ("mean", "p_ruin", "worst5_outlay")}
                 for r in result["rows"]
                 if r["arm"] == "incumbent_v9" and r["series"] == "primary" and r["scenario"] == "base"}
    head = {k: result[k] for k in ("study_id", "study_s", "alpha_s", "B", "horizon", "mode", "git_sha", "dataset_id",
                                   "execution_physics_status", "lead", "verdict", "n_trials", "ledger_head")}
    return {"mechanism_key": strategy.MECHANISM_KEY, **head, "thresholds": strategy.THRESHOLDS,
            "incumbent_v9": incumbent, "arms": arms, "yearly_diagnostics": result["yearly_diagnostics"]}


def _plain(value: Any) -> Any:
    """Plain JSON types, with non-finite numbers as null."""
    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, np.ndarray)):
        return [_plain(v) for v in value]
    if isinstance(value, np.generic):
        value = value.item()
    return None if isinstance(value, float) and not math.isfinite(value) else value


def main() -> int:
    host_s = os.environ.get("HARNESS_STUDY_S", "").strip()
    if not host_s:
        raise SystemExit("HARNESS_STUDY_S is unset. The host assigns it when it reserves the study.")
    study_s = int(host_s)
    B = registry.min_bootstrap_for_study(study_s)
    primary_grid = data.load_unadj_dev()
    secondary_grid = data.load_nt_backadj("research")

    result = lucid_bridge.run_phase1_lucid_study(
        f"{strategy.PACK_ID}-s{study_s}",
        primary_grid,
        strategy.generate_events,
        strategy.PARAM_GRID,
        strategy.GRID_LAYOUT,
        study_s=study_s,
        eras=ERAS,
        warmup_end_date=WARMUP_END_DATE,
        ledger_path=PACK / "ledger" / "trials.jsonl",
        mode=strategy.STUDY_MODE,
        secondary_grid=secondary_grid,
        blocks=BLOCKS,
        B=B,
        incumbent_descendant=True,
        arm_policies=strategy.ARM_POLICIES,
        report_out=PACK / "reports" / "decision.md",
        **strategy.THRESHOLDS,
    )
    summary = summarize(result)
    # The trials are closed by now. A fault in a descriptive table must not turn a finished study into a failed one.
    try:
        summary["p1_timing_descriptive"] = p1_timing(primary_grid)
    except Exception as exc:  # noqa: BLE001
        summary["p1_timing_descriptive"] = {"error": f"{type(exc).__name__}: {exc}"}
    print(json.dumps(_plain(summary), indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
