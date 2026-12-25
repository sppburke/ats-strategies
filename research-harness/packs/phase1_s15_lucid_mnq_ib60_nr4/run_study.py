"""Stage 2 for the five-slot LucidPro MNQ composite. Print the design without loading bars."""
from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path

import numpy as np

import sys
PACK = Path(__file__).resolve().parent
sys.path[:0] = [str(PACK), str(PACK.parents[1] / "src")]
MECHANISM = "a17_ib60_narrow_range_nr4"
CONTROL = "policy_only"
B = 6000
SEED = 20261222
BLOCKS = (21, 63)
HORIZON = 252
STRIDE = 21
DELTA_MIN = 500.0
MAX_RUIN_PROB = 1e-6
MAX_OUTLAY = 5000.0
OUTLAY_BUDGET = 2500.0
FRICTION_VERSION = 4


def supplemental_checks(rows, arms):
    """Compare unrounded arm means within cells, without inferring paired p-values."""
    def cell(row):
        return row["series"], row["scenario"], row["era"], row["L"]

    references = {cell(r): r["mean"] for r in rows if r["arm"] == CONTROL}
    if not references:
        raise ValueError("Missing policy_only control")
    zero_ruin = {}
    contrasts = []
    for arm in arms:
        arm_rows = [r for r in rows if r["arm"] == arm]
        if {cell(r) for r in arm_rows} != references.keys():
            raise ValueError(f"{arm} has different cells from policy_only")
        zero_ruin[arm] = all(r["p_ruin"] == 0.0 for r in arm_rows)
        for row in arm_rows:
            if arm == CONTROL or row["scenario"] not in ("base", "half_edge"):
                continue
            delta = row["mean"] - references[cell(row)]
            contrasts.append({
                **{k: row[k] for k in ("series", "scenario", "era", "L", "arm")},
                "delta_vs_policy_only": delta,
                "delta_vs_policy_only_per_day": delta / HORIZON,
            })
    return {"exact_zero_ruin_all_rows": zero_ruin, "policy_only_contrasts": contrasts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--print-reservation-json", action="store_true",
                        help="emit only the canonical --params-json value, without a reservation")
    args = parser.parse_args()
    if not args.print_reservation_json:
        host_s = os.environ.get("HARNESS_STUDY_S", "").strip()
        if not host_s or not os.environ.get("HARNESS_RESERVATION_ID", "").strip():
            parser.error("Stage 2 requires host HARNESS_STUDY_S and HARNESS_RESERVATION_ID")
        study_s = int(host_s)

    # The strategy configures a writable Numba cache before the harness is imported.
    from strategy import ARM_POLICIES, GRID_LAYOUT, IB, PARAM_GRID, WINDOWS, generate_events
    from harness import data, studies
    from harness.lucid_bridge import SCENARIOS, build_policy_reservation_payload, run_phase1_lucid_study
    from harness.registry import check_bootstrap_memory, min_bootstrap_for_study

    if studies.FRICTION_VERSION != FRICTION_VERSION:
        raise ValueError("This design requires friction_version=4")
    eras = {key: studies.ERAS[key] for key in studies.SCORED}
    warmup_end = eras[studies.SCORED[0]][0]
    # Each feed has at most one trading session per weekday.
    max_sessions = max(np.busday_count(start, np.datetime64(end) + 1) for start, end in eras.values())
    check_bootstrap_memory(B, max_sessions, HORIZON, STRIDE)
    design = dict(
        param_grid=PARAM_GRID, grid_layout=GRID_LAYOUT, arm_policies=ARM_POLICIES,
        mode="composite", eval_mode="same", horizon=HORIZON, bootstrap_stride=STRIDE,
        outlay_budget=OUTLAY_BUDGET, max_outlay=MAX_OUTLAY,
    )
    fixed = dict(
        mechanism_key=MECHANISM, hypothesis_family="mnq_incumbent", phase="phase1",
        firm="lucidpro_50k_dll_off", symbol="MNQ", n_slots=5, incumbent_descendant=True,
        incumbent="FastEval50K v48 + FastFunded50K v9", dual_book_payout_check=True,
        feeds=["unadj_dev", "nt_backadj_dev"], era_bounds=eras, warmup_end_date=warmup_end,
        B=B, seed=SEED, blocks=BLOCKS, eval_mode=design["eval_mode"],
        scenarios=list(SCENARIOS), friction_version=FRICTION_VERSION,
        delta_min=DELTA_MIN, max_ruin_prob=MAX_RUIN_PROB, max_outlay=MAX_OUTLAY,
        exact_zero_ruin_all_rows=True, control=CONTROL,
        ib_first_m=IB.start, ib_last_m=IB.stop - 1, decision_windows_and_exits=WINDOWS,
    )
    payload = build_policy_reservation_payload(**design, fixed=fixed)
    policies = payload["arm_policies"]
    if any(policy != policies[CONTROL] for policy in policies.values()):
        raise ValueError("All sleeve arms must use the policy_only fleet policy")
    if args.print_reservation_json:
        print(json.dumps(payload, sort_keys=True, allow_nan=False))
        return

    if B < min_bootstrap_for_study(study_s):
        raise ValueError(f"Preregistered B={B} is too small for host study s={study_s}")
    result = run_phase1_lucid_study(
        study_id=MECHANISM, study_s=study_s, strategy_fn=generate_events,
        primary_grid=data.load_unadj_dev(),
        secondary_grid=data.load_nt_backadj("research", path=data.NT_BACKADJ_DEV),
        eras=eras, warmup_end_date=warmup_end, B=B, blocks=BLOCKS, seed=SEED,
        incumbent_descendant=True, delta_min=DELTA_MIN, max_ruin_prob=MAX_RUIN_PROB,
        ledger_path=PACK / "ledger" / "trials.jsonl",
        report_out=PACK / "reports" / "study_report.md",
        **design,
    )
    result["design"] = payload
    result["supplemental"] = supplemental_checks(result["rows"], PARAM_GRID)
    # Newey-West effective N is undefined for a constant series.
    for diag in result["yearly_diagnostics"].values():
        if "n_eff_nw" in diag and not math.isfinite(diag["n_eff_nw"]):
            diag["n_eff_nw"] = None
    (PACK / "reports" / "study_results.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    lead = result["lead"]
    print(json.dumps({"lead": lead, "verdict": result["verdict"],
                      "exact_zero_ruin_all_rows": result["supplemental"]["exact_zero_ruin_all_rows"][lead]}))


if __name__ == "__main__":
    main()
