"""The registered MGC study. The host supplies the bars, the study number and the reservation."""
import argparse
import json
import os
from pathlib import Path

# Initialize the pack's worker cache before importing the bridge, including in script mode.
from packs.phase3_r1_slot08_mgc_comex_open_trend_lucid.strategy import EXIT_M, OPEN_FIRST_M, OPEN_LAST_M, generate_events
from harness.prop_bridge import build_prop_reservation_payload, run_prop_study

PACK = Path(__file__).resolve().parent

PARAM_GRID = {
    "brk05_stp25": {"break_k": 0.05, "stop_k": 0.25},
    "brk05_stp35": {"break_k": 0.05, "stop_k": 0.35},
    "brk15_stp25": {"break_k": 0.15, "stop_k": 0.25},
    "brk15_stp35": {"break_k": 0.15, "stop_k": 0.35},
}
GRID_LAYOUT = [["brk05_stp25", "brk05_stp35"],
               ["brk15_stp25", "brk15_stp35"]]

THRESHOLDS = dict(delta_min=1500.0, max_ruin_prob=0.05, max_outlay=4500.0)
STUDY = dict(
    mode="standalone", phase="phase3", firm="lucid", symbol="MGC",
    mechanism_key="mgc_comex_floor_open_range_breakout_to_settlement_v1",
    hypothesis_family="mgc_comex_open_trend",
    B=1000,
    warmup_sessions=25,         # 20 full sessions for the volatility unit, plus holidays and screened days
    # Lucid checks 1365 automatically. Require 1325 separately for MGC feed quality.
    required_minutes=(OPEN_FIRST_M, OPEN_LAST_M, EXIT_M, 1325),
)


def build_design() -> dict:
    """The exact payload the host reserves and run_prop_study checks again before scoring."""
    return build_prop_reservation_payload(PARAM_GRID, GRID_LAYOUT, **STUDY, **THRESHOLDS)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--print-reservation", action="store_true", help="print the design to reserve, then stop")
    if parser.parse_args(argv).print_reservation:
        print(json.dumps({"mechanism_key": STUDY["mechanism_key"], "hypothesis_family": STUDY["hypothesis_family"],
                          **THRESHOLDS, "params": build_design()}))
        return 0

    study_s = int(os.environ["HARNESS_STUDY_S"])
    study_id = f"{STUDY['hypothesis_family']}-s{study_s}-{os.environ['HARNESS_CODE_VERSION'][:12]}"
    result = run_prop_study(study_id, None, generate_events, PARAM_GRID, GRID_LAYOUT, study_s=study_s,
                            relative_half_edge=False,
                            ledger_path=PACK / "ledger/trials.jsonl", report_out=PACK / "reports/study_report.md",
                            **STUDY, **THRESHOLDS)
    print(json.dumps({k: result[k] for k in ("study_id", "lead", "verdict", "evidence_coverage", "restrictions",
                                             "actionable_change", "alpha_s", "ledger_head", "mnq_diagnostics")},
                     indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
