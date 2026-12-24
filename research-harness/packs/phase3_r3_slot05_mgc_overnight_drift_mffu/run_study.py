"""Preregistered MGC overnight-drift study on three MyFundedFutures Rapid EOD $50K accounts.

--print-reservation prints the design the host must reserve. Without it, score that open reservation.
"""

import argparse
import json
import os
from pathlib import Path
import tempfile

# The design worker can inherit a read-only JIT cache. Keep its fallback local to that worker.
if os.getenv("NUMBA_CACHE_DIR") and not os.access(os.environ["NUMBA_CACHE_DIR"], os.W_OK):
    os.environ["NUMBA_CACHE_DIR"] = str(Path(tempfile.gettempdir()) / "numba")

from harness.prop_bridge import build_prop_reservation_payload, run_prop_study
from packs.phase3_r3_slot05_mgc_overnight_drift_mffu.strategy import generate_events


PACK_DIR = Path(__file__).resolve().parent
MECHANISM_KEY = "mgc_early_asia_discount_asia_london_demand_v1"
HYPOTHESIS_FAMILY = "mgc_overnight_drift_mffu"
DELTA_MIN, MAX_RUIN_PROB, MAX_OUTLAY = 750.0, 0.05, 4000.0

FIXED = {"lookback": 20, "stop_frac": 0.8, "stop_min": 65, "stop_max": 85}
PARAM_GRID = {
    "below_average": {**FIXED, "discount": 0.0},
    "deep_discount": {**FIXED, "discount": 0.5},
}
GRID_LAYOUT = list(PARAM_GRID)

STUDY = dict(
    phase="phase3", firm="mffu", symbol="MGC", mechanism_key=MECHANISM_KEY, hypothesis_family=HYPOTHESIS_FAMILY,
    delta_min=DELTA_MIN, max_ruin_prob=MAX_RUIN_PROB, max_outlay=MAX_OUTLAY, B=2000,
    warmup_sessions=FIXED["lookback"] + 1,
    # Both exits and the last possible London fill. No delayed order can cross 02:30 CT.
    required_minutes=(270, 570, 630),
)


def build_design() -> dict:
    return build_prop_reservation_payload(PARAM_GRID, GRID_LAYOUT, mode="standalone", **STUDY)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--print-reservation", action="store_true")
    if parser.parse_args().print_reservation:
        print(json.dumps({
            "mechanism_key": MECHANISM_KEY, "hypothesis_family": HYPOTHESIS_FAMILY, "delta_min": DELTA_MIN,
            "max_ruin_prob": MAX_RUIN_PROB, "max_outlay": MAX_OUTLAY, "params": build_design(),
        }))
        return
    study_s = int(os.environ["HARNESS_STUDY_S"])
    study_id = f"{HYPOTHESIS_FAMILY}-s{study_s}-{os.environ['HARNESS_CODE_VERSION']}"
    result = run_prop_study(
        study_id, None, generate_events, PARAM_GRID, GRID_LAYOUT, mode="standalone", study_s=study_s,
        ledger_path=PACK_DIR / "ledger/trials.jsonl",
        report_out=PACK_DIR / "reports/study_report.md", **STUDY,
    )
    print(result["verdict"], result["lead"], result["evidence_coverage"], result["restrictions"], result["ledger_head"])


if __name__ == "__main__":
    main()
