"""Phase 2 dual-session handoff trend on three MyFundedFutures slots.

`--print-reservation` prints the exact design to reserve and touches no market data. Without it, the script needs the
host's open reservation, study number and development files, and refuses to run otherwise.
"""
import argparse
import json
import os
from pathlib import Path
import tempfile

from packs.phase2_r1_slot04_mffu_globex_rth_mnq.strategy import (
    GLOBEX_EXIT_M, GRID_LAYOUT, PARAM_GRID, RTH_EXIT_M, generate_events,
)

# Some design workers mount the host Numba cache read-only. Set the fallback
# before importing the bridge, as Numba resolves cached kernels at import.
_cache = os.environ.get("NUMBA_CACHE_DIR")
if _cache and Path(_cache).is_dir() and not os.access(_cache, os.W_OK):
    os.environ["NUMBA_CACHE_DIR"] = str(Path(tempfile.gettempdir()) / "numba")

from harness.prop_bridge import build_prop_reservation_payload, run_prop_study  # noqa: E402

PACK = Path(__file__).resolve().parent
PHASE, FIRM, SYMBOL = "phase2", "mffu", "MNQ"
MECHANISM_KEY = "mnq_regional_handoff_path_continuity_dual_session_trend_v1"
HYPOTHESIS_FAMILY = "mnq_regional_handoff_information_continuity"
THRESHOLDS = dict(delta_min=1500.0, max_ruin_prob=0.10, max_outlay=4500.0)
SETTINGS = dict(
    mechanism_key=MECHANISM_KEY, hypothesis_family=HYPOTHESIS_FAMILY, **THRESHOLDS,
    B=2000,
    warmup_sessions=120,                                # the incumbent's VORB needs 120 sessions of history
    required_minutes=(GLOBEX_EXIT_M, RTH_EXIT_M),       # every timed exit needs a bar to fill on
)


def build_design() -> dict:
    return build_prop_reservation_payload(PARAM_GRID, GRID_LAYOUT, mode="standalone", phase=PHASE, firm=FIRM,
                                          symbol=SYMBOL, **SETTINGS)


def reservation() -> dict:
    return {"mechanism_key": MECHANISM_KEY, "hypothesis_family": HYPOTHESIS_FAMILY, **THRESHOLDS,
            "params": build_design()}


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--print-reservation", action="store_true", help="print the design as JSON and exit")
    if parser.parse_args(argv).print_reservation:
        print(json.dumps(reservation()))
        return
    if not os.environ.get("HARNESS_STUDY_S"):
        parser.error("Scoring requires a host reservation. Use --print-reservation for admission.")
    study_s = int(os.environ["HARNESS_STUDY_S"])
    study_id = f"{PACK.name}-s{study_s}"
    if version := os.environ.get("HARNESS_CODE_VERSION"):
        study_id += f"-{version}"
    result = run_prop_study(
        study_id, None, generate_events, PARAM_GRID, GRID_LAYOUT,
        phase=PHASE, firm=FIRM, symbol=SYMBOL, study_s=study_s, ledger_path=PACK / "ledger/trials.jsonl",
        report_out=PACK / "reports/study_report.md", **SETTINGS,
    )
    for arm, decision in result["verdicts"].items():
        print(arm, decision["verdict"], " | ".join(decision["reasons"]))
    print("lead", result["lead"], result["verdict"], "actionable", result["actionable_change"],
          "restrictions", ",".join(result["restrictions"]))
    print("ledger_head", result["ledger_head"])


if __name__ == "__main__":
    main()
