"""Reserve or score the three fixed LucidPro 50K DLL_OFF MNQ composite arms.

--print-reservation-json only constructs the design. Scoring requires the
reserved Phase 1 host worker and uses its verified development feeds.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
import json
import math
import os
from pack_env import PACK
from harness import data, lucid_bridge, registry, stats, studies
import strategy


STUDY_S = 16
B = 6000
SEED = 20261222
HORIZON = 252
STRIDE = 21
BLOCKS = (21, 63)
ERAS = {era: studies.ERAS[era] for era in studies.SCORED}
WARMUP_END = ERAS[studies.SCORED[0]][0]
DELTA_MIN = 500.0
MAX_OUTLAY = 5000.0
OUTLAY_BUDGET = 2500.0
MAX_RUIN_PROB = 1e-6  # The bridge requires a positive cap. Also veto any observed ruin.
EVAL_MODE = "incumbent_v48"
GRID_LAYOUT = ["policy_only", "pm_z06", "pm_z10"]
POLICY = {
    "canary_gate": False,
    "stagger": 0,
    "rebuy_cooldown": 126,
    "stop_after_fails": 3,
    "f_day_cap_p1": 1500.0,
    "f_day_cap_repeat": 950.0,
    "min_request": 1500.0,
    "f_risk1": 0.075,
    "f_risk2": 0.125,
    "reserves_5": [2000.0, 2000.0, 2000.0, 2000.0, 0.0],
}
ARM_POLICIES = {arm: deepcopy(POLICY) for arm in GRID_LAYOUT}


def _design() -> dict:
    if studies.FRICTION_VERSION != 4:
        raise ValueError("This design requires FRICTION_VERSION 4")
    if list(strategy.PARAM_GRID) != GRID_LAYOUT:
        raise ValueError("Candidate grid must match the preregistered layout and order")
    if B < registry.min_bootstrap_for_study(STUDY_S):
        raise ValueError("Too few bootstrap replicates for the family study counter")
    for sessions in (939, 675):
        registry.check_bootstrap_memory(B, sessions, HORIZON, STRIDE)
    return dict(
        param_grid=strategy.PARAM_GRID,
        grid_layout=GRID_LAYOUT,
        mode="composite",
        arm_policies=ARM_POLICIES,
        eval_mode=EVAL_MODE,
        horizon=HORIZON,
        bootstrap_stride=STRIDE,
        outlay_budget=OUTLAY_BUDGET,
        max_outlay=MAX_OUTLAY,
    )


def reservation() -> dict:
    """Canonical --params-json, including the bridge's resolved fleet defaults."""
    fixed = {
        "friction_version": 4,
        "study_s": STUDY_S,
        "B": B,
        "seed": SEED,
        "blocks": list(BLOCKS),
        "era_bounds": {name: list(bounds) for name, bounds in ERAS.items()},
        "warmup_end_date": WARMUP_END,
        "incumbent_descendant": True,
        "delta_min": DELTA_MIN,
        "max_ruin_prob": MAX_RUIN_PROB,
        "max_outlay": MAX_OUTLAY,
        "require_zero_primary_ruin": True,
        "eval_mode": EVAL_MODE,
        "cash_open_m": 931,
        "decision_m": strategy.DEC_M,
        "entry_m": strategy.ENTRY_M,
        "exit_m": strategy.EXIT_M,
    }
    return lucid_bridge.build_policy_reservation_payload(**_design(), fixed=fixed)


def passes_marginal(cell: dict, arm: str) -> bool:
    """Strictly positive incremental after-tax settled cash on the same paths."""
    row = cell[arm]
    return (
        arm in GRID_LAYOUT[1:]
        and row["p_ruin"] == 0.0
        and row["worst5_outlay"] <= OUTLAY_BUDGET
        and math.isfinite(row["mean"])
        and all(row["mean"] > cell[ref]["mean"] for ref in ("policy_only", "incumbent_v9", "no_trade"))
    )


def admission_vetoes(result: dict) -> dict:
    """Require the same sleeve to clear the bridge and all supplemental checks."""
    primary = {}
    for row in result["rows"]:
        if row["series"] == "primary":
            key = row["era"], row["scenario"], row["L"]
            primary.setdefault(key, {})[row["arm"]] = row
    vetoes = {}
    for arm in GRID_LAYOUT[1:]:
        reasons = []
        if result["verdicts"][arm]["verdict"] != stats.CHANGE:
            reasons.append("bridge gates did not pass")
        for era in ERAS:
            for scenario, block in (("base", BLOCKS[0]), ("base", BLOCKS[1]), ("half_edge", BLOCKS[0])):
                if not passes_marginal(primary[era, scenario, block], arm):
                    reasons.append(f"{era} {scenario} L={block} failed marginal cash or risk check")
        for (era, scenario, block), cell in primary.items():
            if cell[arm]["p_ruin"] != 0.0:
                reasons.append(f"{era} {scenario} L={block} failed zero ruin")
        vetoes[arm] = reasons
    return vetoes


def run() -> dict:
    if not os.getenv("HARNESS_RESERVATION_ID", "").strip() or os.getenv("HARNESS_STUDY_S") != str(
        STUDY_S
    ):
        raise SystemExit(f"Scoring requires a host reservation for s={STUDY_S}")
    design = _design()
    # Explicit dev-only paths prevent fallback to the raw back-adjusted file.
    return lucid_bridge.run_phase1_lucid_study(
        study_id=PACK.name,
        strategy_fn=strategy.generate_events,
        primary_grid=data.load_unadj_dev(path=data.UNADJ_DEV),
        secondary_grid=data.load_nt_backadj("research", path=data.NT_BACKADJ_DEV),
        study_s=STUDY_S,
        B=B,
        blocks=BLOCKS,
        seed=SEED,
        eras=ERAS,
        warmup_end_date=WARMUP_END,
        incumbent_descendant=True,
        delta_min=DELTA_MIN,
        max_ruin_prob=MAX_RUIN_PROB,
        ledger_path=PACK / "ledger" / "trials.jsonl",
        report_out=PACK / "reports" / "study_report.md",
        **design,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--print-reservation-json", action="store_true")
    if parser.parse_args().print_reservation_json:
        print(json.dumps(reservation(), allow_nan=False, separators=(",", ":")))
        return
    result = run()
    ctrl = {
        (r["series"], r["scenario"], r["era"], r["L"]): r["mean"]
        for r in result["rows"]
        if r["arm"] == "policy_only"
    }
    for row in result["rows"]:
        delta = row["mean"] - ctrl[(row["series"], row["scenario"], row["era"], row["L"])]
        row["delta_vs_policy_only"] = delta
        row["delta_vs_policy_only_per_day"] = delta / HORIZON
    result["supplemental_admission_vetoes"] = admission_vetoes(result)
    for diag in result.get("yearly_diagnostics", {}).values():
        if isinstance(diag.get("n_eff_nw"), float) and not math.isfinite(diag["n_eff_nw"]):
            diag["n_eff_nw"] = None
    (PACK / "reports" / "study_results.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "lead": result["lead"],
                "verdict": result["verdict"],
                "alpha_s": result["alpha_s"],
                "supplemental_admission_vetoes": result["supplemental_admission_vetoes"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
