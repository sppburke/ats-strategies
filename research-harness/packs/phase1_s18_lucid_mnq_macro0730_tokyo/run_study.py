"""Print the Phase 1 Study 18 reservation payload or run the host-reserved LucidPro sweep."""
from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
import sys

if __name__ == "__main__" and ("--print-reservation-json" in sys.argv or not os.getenv("HARNESS_RESERVATION_ID")):
    os.environ["NUMBA_DISABLE_JIT"] = "1"

PACK = Path(__file__).resolve().parent
sys.path[:0] = [str(PACK), str(PACK.parents[1] / "src")]

STUDY_S = 18
FRICTION_VERSION = 4
MECHANISM_KEY = "a39_macro0730_plus_tokyo_preopen"
ERAS = {
    "era_2020_2023": ("2020-05-26", "2023-12-31"),
    "era_2024_2026": ("2024-01-01", "2026-07-31"),
}
FIXED = dict(
    B=6000,
    blocks=(21, 63),
    seed=20261222,
    eras=ERAS,
    warmup_end_date="2020-05-26",
    incumbent_descendant=True,
    delta_min=500.0,
    max_ruin_prob=1e-6,
)
DESIGN = dict(
    mode="composite",
    eval_mode="incumbent_v48",
    horizon=252,
    bootstrap_stride=21,
    outlay_budget=2500.0,
    max_outlay=5000.0,
)


def add_ablation(result: dict) -> None:
    """Expose the matched policy increment without altering bridge verdicts."""
    keys = ("series", "scenario", "era", "L")
    anchors = {
        tuple(row[k] for k in keys): row["mean"]
        for row in result["rows"]
        if row["arm"] == "policy_only"
    }
    for row in result["rows"]:
        row["delta_vs_policy_only"] = row["mean"] - anchors[tuple(row[k] for k in keys)]
        row["delta_vs_policy_only_per_day"] = row["delta_vs_policy_only"] / result["horizon"]
    result["sleeve_checks"] = {}
    for arm in result["arm_policies"]:
        if arm == "policy_only":
            continue
        scored = [r for r in result["rows"] if r["arm"] == arm and r["series"] == "primary"]
        tests = [r for r in scored if r["scenario"] in ("base", "half_edge")]
        result["sleeve_checks"][arm] = {
            "positive_increment_both_scenarios": bool(tests) and all(
                min(r["delta_vs_policy_only"], r["delta_vs_inc"], r["mean"]) > 0 for r in tests
            ),
            "zero_observed_ruin": bool(scored) and all(r["p_ruin"] == 0.0 for r in scored),
        }


def reservation_payload() -> dict:
    from harness import lucid_bridge, studies
    from strategy import ARM_POLICIES, GRID_LAYOUT, PARAM_GRID

    if studies.FRICTION_VERSION != FRICTION_VERSION:
        raise ValueError(f"This design requires FRICTION_VERSION={FRICTION_VERSION}.")
    return lucid_bridge.build_policy_reservation_payload(
        param_grid=PARAM_GRID,
        grid_layout=GRID_LAYOUT,
        arm_policies=ARM_POLICIES,
        **DESIGN,
        fixed=dict(**FIXED, study_s=STUDY_S, friction_version=FRICTION_VERSION, max_outlay=DESIGN["max_outlay"]),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--print-reservation-json", action="store_true",
                        help="Print the host's --params-json value and exit.")
    args = parser.parse_args()
    params = reservation_payload()
    if args.print_reservation_json:
        print(json.dumps(params, sort_keys=True, allow_nan=False))
        return

    if (
        os.getenv("HARNESS_PHASE") != "phase1"
        or os.getenv("HARNESS_WORKER_PACK") != PACK.name
        or not os.getenv("HARNESS_RESERVATION_ID", "").strip()
        or not os.getenv("HARNESS_CODE_VERSION", "").strip()
        or not os.getenv("HARNESS_STUDY_S", "").strip()
    ):
        parser.error("Run through the Phase 1 worker with a host reservation for this pack.")
    host_s = int(os.environ["HARNESS_STUDY_S"])

    from harness import data, lucid_bridge, registry
    from harness.instruments import load_instrument
    from strategy import ARM_POLICIES, GRID_LAYOUT, PARAM_GRID, generate_events

    if FIXED["B"] < registry.min_bootstrap_for_study(host_s):
        parser.error(f"B={FIXED['B']} < min_B for s={host_s}")
    rid = os.environ["HARNESS_RESERVATION_ID"]
    info = registry.Phase1Registry(phase="phase1").get_open_reservation(rid)
    expected = {
        "study_s": host_s,
        "pack_id": PACK.name,
        "code_version": os.environ["HARNESS_CODE_VERSION"],
        "params_hash": registry.params_digest(params),
        "delta_min": FIXED["delta_min"],
        "max_ruin_prob": FIXED["max_ruin_prob"],
        "max_outlay": DESIGN["max_outlay"],
    }
    if not info or any(info.get(k) != v for k, v in expected.items()):
        raise ValueError("Open Phase 1 reservation does not match the frozen pack design")

    primary = data.load_unadj_dev(path=data.UNADJ_DEV)
    secondary = data.load_nt_backadj("research", path=data.NT_BACKADJ_DEV)
    mnq = load_instrument("MNQ")
    secondary_checks = {
        arm: lucid_bridge.verify_causality_suite(secondary, mnq, generate_events, config)
        for arm, config in PARAM_GRID.items()
    }
    result = lucid_bridge.run_phase1_lucid_study(
        study_id=f"{PACK.name}-s{host_s}",
        study_s=host_s,
        primary_grid=primary,
        secondary_grid=secondary,
        strategy_fn=generate_events,
        param_grid=PARAM_GRID,
        grid_layout=GRID_LAYOUT,
        arm_policies=ARM_POLICIES,
        ledger_path=PACK / "ledger" / "trials.jsonl",
        report_out=PACK / "reports" / "study_report.md",
        git_sha=info["code_version"],
        **DESIGN,
        **FIXED,
    )
    result["reservation_params"] = params
    result["secondary_causality"] = secondary_checks
    add_ablation(result)
    for diagnostics in result["yearly_diagnostics"].values():
        if not math.isfinite(diagnostics.get("n_eff_nw", 0.0)):
            diagnostics["n_eff_nw"] = None
    (PACK / "reports" / "study_results.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    print(f"{result['study_id']}  {result['lead']}  {result['verdict']}")


if __name__ == "__main__":
    main()
