"""Stage-2 study on the real MNQ development bars. Only the host launches it, through run_phase1_worker.sh.

Writes ledger/trials.jsonl and reports/decision.md next to this file and prints one JSON summary.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import strategy
from harness import data, lucid_bridge, registry

PACK = Path(__file__).resolve().parent
ERAS = {"era_2020_2023": ("2020-05-26", "2023-12-31"), "era_2024_2026": ("2024-01-01", "2026-07-31")}
WARMUP_END_DATE = "2020-05-26"
BLOCKS = (21, 63)


def reservation_matches_pack() -> bool | None:
    """Whether the host reserved exactly this mechanism and grid. None outside a reservation. Reported, not enforced."""
    rid = os.environ.get("HARNESS_RESERVATION_ID", "").strip()
    if not rid:
        return None
    info = registry.Phase1Registry().get_open_reservation(rid)
    return bool(info
                and info["mechanism_key"] == registry.normalize_mechanism_key(strategy.MECHANISM_KEY)
                and info["params_hash"] == registry.params_digest(strategy.RESERVATION_PARAMS))


def summarize(result: dict) -> dict:
    """The decision per arm with its primary base rows at the first block length."""
    main_block = result["rows"][0]["L"]
    arms = {}
    for arm, decision in result["verdicts"].items():
        rows = [r for r in result["rows"] if (r["arm"], r["series"], r["scenario"], r["L"])
                == (arm, "primary", "base", main_block)]
        arms[arm] = {
            "verdict": decision["verdict"], "n_reasons": len(decision["reasons"]), "reasons": decision["reasons"][:4],
            "overlap": result["composite_overlap"].get(arm),
            "eras": {r["era"]: {k: round(float(r[k]), 6) for k in (
                "mean", "mean_per_day", "delta_vs_inc", "p_adj_vs_inc", "delta_vs_zero", "p_adj_vs_zero",
                "p_ruin", "worst5_outlay")} for r in rows},
        }
    keys = ("study_id", "mode", "study_s", "alpha_s", "B", "git_sha", "dataset_id", "execution_physics_status",
            "lead", "verdict", "n_trials", "ledger_head")
    return {"mechanism_key": strategy.MECHANISM_KEY, **{k: result[k] for k in keys}, "arms": arms}


def main() -> dict:
    raw_s = os.environ.get("HARNESS_STUDY_S", "").strip()
    if not raw_s:
        raise SystemExit("HARNESS_STUDY_S is unset: run this through the host's Stage-2 admission")
    study_s = int(raw_s)
    B = registry.min_bootstrap_for_study(study_s)
    primary_grid = data.load_unadj_dev()
    secondary_grid = data.load_nt_backadj("research")
    result = lucid_bridge.run_phase1_lucid_study(
        f"phase1_slot06_lunch_squeeze_expand-s{study_s}",
        primary_grid,
        strategy.generate_events,
        strategy.PARAM_GRID,
        strategy.GRID_LAYOUT,
        study_s=study_s,
        eras=ERAS,
        warmup_end_date=WARMUP_END_DATE,
        ledger_path=PACK / "ledger" / "trials.jsonl",
        report_out=PACK / "reports" / "decision.md",
        mode=strategy.STUDY_MODE,
        secondary_grid=secondary_grid,
        reserves_5=lucid_bridge.UNMODIFIED_V9_RESERVES,
        blocks=BLOCKS,
        B=B,
        **strategy.THRESHOLDS,
    )
    summary = {**summarize(result), "reservation_matches_pack": reservation_matches_pack()}
    print(json.dumps(summary, indent=2, default=str))
    return summary


if __name__ == "__main__":
    main()
