"""Reserve or run the MGC reversion study. The host supplies the reservation and the bound files."""
import json
import os
import sys
from pathlib import Path

PACK = Path(__file__).resolve().parent
for folder in (PACK.parents[1], PACK.parents[1] / "src"):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

from harness.prop_bridge import build_prop_reservation_payload, run_prop_study  # noqa: E402
from packs.phase3_r2_slot10_mgc_reversion_lucid.strategy import EXIT_SLOTS, FIRST_DEC_M, generate_events  # noqa: E402

MECHANISM_KEY = "mgc_session_vwap_stall_fade_band_stop_v1"
HYPOTHESIS_FAMILY = "mgc_intraday_reversion_lucid"
STRETCHES, TARGETS = (0.20, 0.30), (2.0, 3.0)
PARAM_GRID = {f"s{round(100 * s)}_r{t:g}": {"stretch_min": s, "target_r": t} for s in STRETCHES for t in TARGETS}
GRID_LAYOUT = [[f"s{round(100 * s)}_r{t:g}" for t in TARGETS] for s in STRETCHES]
THRESHOLDS = dict(delta_min=1250.0, max_ruin_prob=0.05, max_outlay=2500.0)
SCOPE = dict(phase="phase3", firm="lucid", symbol="MGC", mechanism_key=MECHANISM_KEY,
             hypothesis_family=HYPOTHESIS_FAMILY)
CONTROLS = dict(B=2000, warmup_sessions=20, required_minutes=(FIRST_DEC_M, *EXIT_SLOTS))


def build_design() -> dict:
    return build_prop_reservation_payload(PARAM_GRID, GRID_LAYOUT, mode="standalone", **SCOPE, **THRESHOLDS, **CONTROLS)


def reservation() -> dict:
    return {"mechanism_key": MECHANISM_KEY, "hypothesis_family": HYPOTHESIS_FAMILY, **THRESHOLDS,
            "params": build_design()}


def main() -> int:
    if "--print-reservation" in sys.argv[1:]:
        print(json.dumps(reservation()))
        return 0
    study_s = int(os.environ["HARNESS_STUDY_S"])
    result = run_prop_study(
        f"phase3_r2_slot10_mgc_reversion_lucid-s{study_s}-{os.environ['HARNESS_CODE_VERSION']}",
        None, generate_events, PARAM_GRID, GRID_LAYOUT, study_s=study_s, ledger_path=PACK / "ledger/trials.jsonl",
        report_out=PACK / "reports/study_report.md", **SCOPE, **THRESHOLDS, **CONTROLS)
    print(json.dumps({k: result[k] for k in ("verdict", "lead", "actionable_change", "restrictions", "ledger_head")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
