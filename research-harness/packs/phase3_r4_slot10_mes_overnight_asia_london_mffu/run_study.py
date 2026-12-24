"""Registered MES overnight study on MyFundedFutures. The host reserves it, then runs it in a sweep.

    python3 -B run_study.py --print-reservation    # the --params-json design for run_phase1_worker.sh

The launcher's default thresholds differ from this design, so it also needs
--delta-min 900 --max-ruin 0.05 --max-outlay 4500.
"""

import argparse
import json
import os
from pathlib import Path

from harness.prop_bridge import build_prop_reservation_payload, run_prop_study
from packs.phase3_r4_slot10_mes_overnight_asia_london_mffu.strategy import REQUIRED_MINUTES, generate_events


PACK = Path(__file__).resolve().parent
MECHANISM = "mes_weak_start_asia_europe_overnight_drift_mffu_v1"
FAMILY = "mes_overnight_asia_london_mffu"

FIXED = dict(lookback=20, stop_frac=0.4, stop_min=48, stop_max=76)
ARMS = {"below_average": dict(FIXED, discount=0.0), "deep_discount": dict(FIXED, discount=0.5)}
LAYOUT = ["below_average", "deep_discount"]
THRESHOLDS = dict(delta_min=900.0, max_ruin_prob=0.05, max_outlay=4500.0)
DESIGN = dict(phase="phase3", firm="mffu", symbol="MES", mechanism_key=MECHANISM, hypothesis_family=FAMILY,
              mode="standalone", B=2000, warmup_sessions=21, required_minutes=REQUIRED_MINUTES)


def reservation(arms=ARMS, layout=LAYOUT):
    return build_prop_reservation_payload(arms, layout, **DESIGN, **THRESHOLDS)


def run(study_id, ledger_path, *, study_s=1, primary_grid=None, **options):
    """Leave primary_grid as None for the reserved study. Explicit grids are for synthetic checks."""
    return run_prop_study(study_id, primary_grid, generate_events, ARMS, LAYOUT, study_s=study_s,
                          ledger_path=ledger_path, relative_half_edge=False, price_level_dependent=False,
                          **{**DESIGN, **THRESHOLDS, **options})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--print-reservation", action="store_true")
    if parser.parse_args().print_reservation:
        print(json.dumps(reservation(), sort_keys=True))
        return
    study_s = int(os.environ["HARNESS_STUDY_S"])
    result = run(f"{PACK.name}-s{study_s}", PACK / "ledger" / "trials.jsonl", study_s=study_s,
                 report_out=PACK / "reports" / "study_report.md")
    print(json.dumps({k: result[k] for k in ("lead", "verdict", "actionable_change", "restrictions", "ledger_head")}))


if __name__ == "__main__":
    main()
