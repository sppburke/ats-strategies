"""Reserved Phase 3 study: gold session-handoff breakouts on three MyFundedFutures Rapid EOD $50K accounts.

    python3 -B run_study.py --print-reservation     print the design for the host to reserve
    python3 -B run_study.py                         run it, inside the sweep sandbox that holds the reservation
"""

import argparse
import json
import os
from pathlib import Path

from packs.phase3_r1_slot09_mgc_donchian_trend_mffu.strategy import generate_events
from harness.prop_bridge import build_prop_reservation_payload, run_prop_study


PACK = Path(__file__).resolve().parent

MECHANISM_KEY = "mgc_asia_london_comex_session_channel_breakout_v1"
HYPOTHESIS_FAMILY = "mgc_donchian_mffu_trend"
DELTA_MIN = 750.0           # after-tax USD per year for the three-account fleet
MAX_RUIN_PROB = 0.05
MAX_OUTLAY = 4_000.0        # of the 5,000 opening wallet, in the worst 5% of years

PARAM_GRID = {
    "day_stop20": {"channel_sessions": 0, "stop_pct": 20},
    "day_stop30": {"channel_sessions": 0, "stop_pct": 30},
    "prior_stop20": {"channel_sessions": 1, "stop_pct": 20},
    "prior_stop30": {"channel_sessions": 1, "stop_pct": 30},
}
GRID_LAYOUT = [["day_stop20", "day_stop30"],
               ["prior_stop20", "prior_stop30"]]

# The reservation and the run read the same controls, so they cannot disagree.
CONTROLS = dict(
    phase="phase3", firm="mffu", symbol="MGC", mechanism_key=MECHANISM_KEY, hypothesis_family=HYPOTHESIS_FAMILY,
    delta_min=DELTA_MIN, max_ruin_prob=MAX_RUIN_PROB, max_outlay=MAX_OUTLAY,
    # The channel uses observed extremes, with a coverage check in the signal.
    # The bridge already requires the open, close, flat and news exit bars.
    B=2000, warmup_sessions=40, required_minutes=(),
)


def build_design() -> dict:
    return build_prop_reservation_payload(PARAM_GRID, GRID_LAYOUT, mode="standalone", **CONTROLS)


def reservation() -> dict:
    return dict(mechanism_key=MECHANISM_KEY, hypothesis_family=HYPOTHESIS_FAMILY, delta_min=DELTA_MIN,
                max_ruin_prob=MAX_RUIN_PROB, max_outlay=MAX_OUTLAY, params=build_design())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--print-reservation", action="store_true", help="print the design as JSON and stop")
    if parser.parse_args().print_reservation:
        print(json.dumps(reservation()))
        return
    result = run_prop_study(
        PACK.name, None, generate_events, PARAM_GRID, GRID_LAYOUT, mode="standalone",
        study_s=int(os.environ["HARNESS_STUDY_S"]), relative_half_edge=False, price_level_dependent=False,
        ledger_path=PACK / "ledger/trials.jsonl", report_out=PACK / "reports/study_report.md", **CONTROLS)
    print(result["verdict"], result["lead"], *result["restrictions"], result["ledger_head"])


if __name__ == "__main__":
    main()
