"""Reserve and run the preregistered MES opening-range trend study on MyFundedFutures Rapid EOD $50K."""
import argparse
import json
import os
from pathlib import Path

from harness.prop_bridge import build_prop_reservation_payload, run_prop_study
from packs.phase3_r1_slot03_mes_open_trend_mffu.strategy import generate_events

PACK = Path(__file__).resolve().parent
PHASE, FIRM, SYMBOL = "phase3", "mffu", "MES"
HYPOTHESIS_FAMILY = "mes_open_trend_mffu"
MECHANISM_KEY = "mes_open_range_vol_scaled_breakout_cash_close_hold_v1"
DELTA_MIN, MAX_RUIN_PROB, MAX_OUTLAY = 900.0, 0.05, 4500.0

# Only buffer_frac and stop_frac vary. The rest is fixed, and listed so that the reservation digest binds it.
FIXED = dict(or_minutes=30, last_entry_m=1140, exit_m=1320, min_stop_ticks=16, target_ticks=0)
BUFFERS, STOPS = (0.05, 0.15), (0.25, 0.40)
GRID_LAYOUT = [[f"b{round(100 * b):02d}_s{round(100 * s):02d}" for s in STOPS] for b in BUFFERS]
PARAM_GRID = {GRID_LAYOUT[i][j]: dict(FIXED, buffer_frac=b, stop_frac=s)
              for i, b in enumerate(BUFFERS) for j, s in enumerate(STOPS)}
OPTIONS = dict(B=2000, warmup_sessions=20, required_minutes=(931, 960, 1320))
IDENTITY = dict(phase=PHASE, firm=FIRM, symbol=SYMBOL, mechanism_key=MECHANISM_KEY,
                hypothesis_family=HYPOTHESIS_FAMILY, delta_min=DELTA_MIN, max_ruin_prob=MAX_RUIN_PROB,
                max_outlay=MAX_OUTLAY)


def build_design() -> dict:
    return build_prop_reservation_payload(PARAM_GRID, GRID_LAYOUT, mode="standalone", **IDENTITY, **OPTIONS)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--print-reservation", action="store_true", help="print the reservation JSON and exit")
    if parser.parse_args(argv).print_reservation:
        print(json.dumps({"mechanism_key": MECHANISM_KEY, "hypothesis_family": HYPOTHESIS_FAMILY,
                          "delta_min": DELTA_MIN, "max_ruin_prob": MAX_RUIN_PROB, "max_outlay": MAX_OUTLAY,
                          "params": build_design()}))
        return 0
    study_s = int(os.environ["HARNESS_STUDY_S"])
    result = run_prop_study(f"{PACK.name}-s{study_s}", None, generate_events, PARAM_GRID, GRID_LAYOUT,
                            study_s=study_s, ledger_path=PACK / "ledger/trials.jsonl",
                            report_out=PACK / "reports/study_report.md", **IDENTITY, **OPTIONS)
    print(json.dumps({k: result[k] for k in ("study_id", "lead", "verdict", "evidence_coverage", "restrictions",
                                             "actionable_change", "alpha_s", "ledger_head")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
