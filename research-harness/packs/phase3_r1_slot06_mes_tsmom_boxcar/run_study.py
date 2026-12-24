"""Preregistered MES last-half-hour momentum study on five BoxcarPrime $50K accounts.

    python3 -B run_study.py --print-reservation     the design as JSON, for the host to reserve
    python3 -B run_study.py                         score it, inside the reserved sweep only
"""
import argparse
import json
import os
from pathlib import Path

from packs.phase3_r1_slot06_mes_tsmom_boxcar.strategy import CASH_CLOSE_M, DECISION_M, generate_events
from harness.prop_bridge import build_prop_reservation_payload, run_prop_study

PACK = Path(__file__).resolve().parent
SCOPE = dict(phase="phase3", firm="boxcar", symbol="MES",
             mechanism_key="mes_rest_of_day_last_half_hour_momentum_v1",
             hypothesis_family="mes_intraday_tsmom_boxcar")
THRESHOLDS = dict(delta_min=1250.0, max_ruin_prob=0.05, max_outlay=2500.0)
# Screen before indicator construction. A missing low or high could hide a stop.
SETTINGS = dict(B=1000, warmup_sessions=30, required_minutes=tuple(range(DECISION_M, CASH_CLOSE_M + 1)))

PARAM_GRID = {
    "move15_stop050": {"min_move_pts": 15.0, "stop_frac": 0.50},
    "move15_stop080": {"min_move_pts": 15.0, "stop_frac": 0.80},
    "move25_stop050": {"min_move_pts": 25.0, "stop_frac": 0.50},
    "move25_stop080": {"min_move_pts": 25.0, "stop_frac": 0.80},
}
GRID_LAYOUT = [["move15_stop050", "move15_stop080"], ["move25_stop050", "move25_stop080"]]


def build_design() -> dict:
    return build_prop_reservation_payload(PARAM_GRID, GRID_LAYOUT, mode="standalone", **SCOPE, **THRESHOLDS, **SETTINGS)


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--print-reservation", action="store_true")
    if parser.parse_args(argv).print_reservation:
        names = {key: SCOPE[key] for key in ("mechanism_key", "hypothesis_family")}
        print(json.dumps({**names, **THRESHOLDS, "params": build_design()}))
        return
    study_s = int(os.environ["HARNESS_STUDY_S"])
    result = run_prop_study(
        f"{PACK.name}-s{study_s}-{os.environ['HARNESS_CODE_VERSION']}", None, generate_events, PARAM_GRID, GRID_LAYOUT,
        study_s=study_s, ledger_path=PACK / "ledger/trials.jsonl", report_out=PACK / "reports/study_report.md",
        **SCOPE, **THRESHOLDS, **SETTINGS)
    print(json.dumps({key: result[key] for key in ("verdict", "lead", "evidence_coverage", "restrictions",
                                                   "actionable_change", "study_s", "alpha_s", "ledger_head",
                                                   "mnq_diagnostics")}, allow_nan=False))


if __name__ == "__main__":
    main()
