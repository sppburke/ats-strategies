"""Print the Phase 1 reservation design, or run the host-admitted LucidPro sweep."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys

import numpy as np

# Stage 1 has read-only harness sources and needs no compiled simulators.
if __name__ == "__main__" and ("--print-reservation-json" in sys.argv or not os.getenv("HARNESS_RESERVATION_ID")):
    os.environ["NUMBA_DISABLE_JIT"] = "1"

PACK = Path(__file__).resolve().parent
sys.path[:0] = [str(PACK), str(PACK.parents[1] / "src")]
from harness import data, lucid_bridge, registry, studies
from harness.instruments import load_instrument
from strategy import ARM_POLICIES, GRID_LAYOUT, PARAM_GRID, generate_events


STUDY_ID = "phase1_s14_lucid_mnq_clv_drift"
STUDY_S = 14  # Planning reference only. Stage 2 takes the current family counter from the host.
MODE = "composite"
EVAL_MODE = "same"
FRICTION_VERSION = 4
DELTA_MIN = 500.0
MAX_RUIN_PROB = 0.000001
MAX_OUTLAY = 5000.0
OUTLAY_BUDGET = 2500.0
B = 6000
BOOTSTRAP_STRIDE = 21
HORIZON = 252
BLOCKS = (21, 63)
SEED = 20261222
ERAS = {era: studies.ERAS[era] for era in studies.SCORED}
WARMUP_END_DATE = ERAS["era_2020_2023"][0]
LEDGER = PACK / "ledger" / "trials.jsonl"


def reservation_payload() -> dict:
    """Resolve the policies and check the bootstrap allocation without loading bars."""
    if studies.FRICTION_VERSION != FRICTION_VERSION:
        raise ValueError("This design requires FRICTION_VERSION=4")
    sessions = max(int(np.busday_count(start, np.datetime64(end) + 1)) for start, end in ERAS.values())
    registry.check_bootstrap_memory(B, sessions, HORIZON, BOOTSTRAP_STRIDE)
    return lucid_bridge.build_policy_reservation_payload(
        PARAM_GRID, GRID_LAYOUT, MODE, eval_mode=EVAL_MODE, arm_policies=ARM_POLICIES,
        horizon=HORIZON, bootstrap_stride=BOOTSTRAP_STRIDE,
        outlay_budget=OUTLAY_BUDGET, max_outlay=MAX_OUTLAY,
        fixed={
            "phase": "phase1", "hypothesis_family": "mnq_incumbent",
            "firm": "lucidpro_50k_dll_off", "n_slots": 5, "symbol": "MNQ",
            "incumbent": "FastEval50K v48 + FastFunded50K v9",
            "incumbent_descendant": True, "dual_book_payout_check": True,
            "eval_mode": EVAL_MODE, "friction_version": FRICTION_VERSION,
            "feeds": ["unadj_dev", "nt_backadj_dev"],
            "era_bounds": {era: list(bounds) for era, bounds in ERAS.items()},
            "warmup_end_date": WARMUP_END_DATE, "planning_study_s": STUDY_S,
            "scenarios": list(lucid_bridge.SCENARIOS), "blocks": list(BLOCKS), "B": B, "seed": SEED,
            "delta_min": DELTA_MIN, "max_ruin_prob": MAX_RUIN_PROB, "max_outlay": MAX_OUTLAY,
        },
    )


def add_ablation(result: dict) -> None:
    """Compare each sleeve to the identical policy on the same paths.

    Retain the native bridge verdict separately. A policy-only win does
    not make the new sleeve eligible.
    """
    def key(row):
        return row["series"], row["era"], row["scenario"], row["L"]

    policy = {key(r): r["mean"] for r in result["rows"] if r["arm"] == "policy_only"}
    for row in result["rows"]:
        row["delta_vs_policy_only"] = row["mean"] - policy[key(row)]

    result["sleeve_economic_gate"] = {}
    for arm in PARAM_GRID:
        if arm == "policy_only":
            continue
        rows = [r for r in result["rows"] if r["arm"] == arm and r["series"] == "primary"
                and r["scenario"] in ("base", "half_edge") and r["L"] == BLOCKS[0]]
        result["sleeve_economic_gate"][arm] = (
            len(rows) == 2 * len(ERAS)
            and all(r["p_ruin"] == 0.0 and min(r["mean"], r["delta_vs_inc"],
                                               r["delta_vs_policy_only"]) > 0 for r in rows)
        )


def run_study() -> dict:
    """Require host admission and check even the fixed fields before opening development feeds."""
    reservation_id = os.environ.get("HARNESS_RESERVATION_ID", "").strip()
    host_s = os.environ.get("HARNESS_STUDY_S", "").strip()
    version = os.environ.get("HARNESS_CODE_VERSION", "").strip()
    if not (reservation_id and host_s and version):
        raise RuntimeError("Real-bar scoring requires an admitted Stage 2 sweep")
    study_s = int(host_s)
    if B < registry.min_bootstrap_for_study(study_s):
        raise ValueError(f"B={B} is too small for the assigned s={study_s}")
    info = registry.Phase1Registry(phase="phase1").get_open_reservation(reservation_id)
    expected = {
        "study_s": study_s, "pack_id": STUDY_ID, "code_version": version,
        "params_hash": registry.params_digest(reservation_payload()),
        "delta_min": DELTA_MIN, "max_ruin_prob": MAX_RUIN_PROB, "max_outlay": MAX_OUTLAY,
    }
    if not info or any(info.get(k) != v for k, v in expected.items()):
        raise ValueError("Open Phase 1 reservation does not match the frozen pack design")

    primary = data.load_unadj_dev(path=data.UNADJ_DEV)
    secondary = data.load_nt_backadj("research", path=data.NT_BACKADJ_DEV)
    # The bridge runs its own suite on primary only. Check every arm on secondary too.
    mnq = load_instrument("MNQ")
    secondary_receipts = {
        arm: lucid_bridge.verify_causality_suite(secondary, mnq, generate_events, params)
        for arm, params in PARAM_GRID.items()
    }
    result = lucid_bridge.run_phase1_lucid_study(
        study_id=STUDY_ID, primary_grid=primary, secondary_grid=secondary,
        strategy_fn=generate_events, param_grid=PARAM_GRID, grid_layout=GRID_LAYOUT,
        mode=MODE, eval_mode=EVAL_MODE, arm_policies=ARM_POLICIES, incumbent_descendant=True,
        study_s=study_s, eras=ERAS, warmup_end_date=WARMUP_END_DATE, ledger_path=LEDGER,
        delta_min=DELTA_MIN, max_ruin_prob=MAX_RUIN_PROB, max_outlay=MAX_OUTLAY,
        blocks=BLOCKS, B=B, seed=SEED, horizon=HORIZON,
        bootstrap_stride=BOOTSTRAP_STRIDE, outlay_budget=OUTLAY_BUDGET,
        report_out=PACK / "reports" / "study.md",
    )
    result["secondary_causality"] = secondary_receipts
    add_ablation(result)
    # The bridge reports undefined Newey-West sample size for constant yearly cash.
    for diagnostics in result["yearly_diagnostics"].values():
        if not np.isfinite(diagnostics["n_eff_nw"]):
            diagnostics["n_eff_nw"] = None
    # Keep full precision for both baselines, all stress worlds and each arm.
    (PACK / "reports" / "study.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--print-reservation-json", action="store_true",
                        help="Print the --params-json value without scoring or reserving")
    if parser.parse_args().print_reservation_json:
        print(json.dumps(reservation_payload(), sort_keys=True, allow_nan=False))
        return
    result = run_study()
    print(json.dumps({k: result[k] for k in ("study_s", "lead", "verdict", "verdicts",
                                              "sleeve_economic_gate")}))


if __name__ == "__main__":
    main()
