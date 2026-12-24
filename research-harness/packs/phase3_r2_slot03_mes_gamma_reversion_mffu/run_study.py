"""Host-bound study: MES failed-extension fade against no trade on three MyFundedFutures Rapid EOD $50K accounts.

    python3 -B run_study.py --print-reservation     the exact design to reserve, as JSON. Reads no bars
    python3 -B run_study.py                         score the open reservation on the host-bound feeds, once

Scoring needs HARNESS_STUDY_S, HARNESS_RESERVATION_ID and HARNESS_CODE_VERSION, which the host sets.
"""
from __future__ import annotations

import argparse
import atexit
import json
import os
from pathlib import Path
import sys
import tempfile

PACK = Path(__file__).resolve().parent
for folder in (PACK.parents[1], PACK.parents[1] / "src"):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

# Some read-only workers expose the host cache without write access. Numba
# checks this at decorator time, even for a reservation-only invocation.
if os.environ.get("NUMBA_CACHE_DIR") and not os.access(os.environ["NUMBA_CACHE_DIR"], os.W_OK):
    _cache = tempfile.TemporaryDirectory(prefix="mes-numba-")
    atexit.register(_cache.cleanup)
    os.environ["NUMBA_CACHE_DIR"] = _cache.name

from harness.prop_bridge import build_prop_reservation_payload, run_prop_study  # noqa: E402
from packs.phase3_r2_slot03_mes_gamma_reversion_mffu.strategy import (  # noqa: E402
    FIXED, REQUIRED_MINUTES, generate_events)


# Rows: a deeper extension before the fade. Columns: a wider stop. Everything else is FIXED.
PARAM_GRID = {
    f"r{pct}_s{s * 100:03.0f}": {**FIXED, "entry_range": pct / 100, "stop_sigma": s}
    for pct in (50, 55) for s in (0.75, 1.0)
}
GRID_LAYOUT = [["r50_s075", "r50_s100"], ["r55_s075", "r55_s100"]]

THRESHOLDS = dict(delta_min=900.0, max_ruin_prob=0.05, max_outlay=4500.0)
# One source for the reservation and the run, so the two cannot drift apart.
STUDY = dict(
    phase="phase3", firm="mffu", symbol="MES", mode="standalone",
    mechanism_key="mes_failed_cash_range_extension_vwap_fade_v1",
    hypothesis_family="mes_intraday_gamma_reversion",
    B=2000, warmup_sessions=25, required_minutes=REQUIRED_MINUTES, **THRESHOLDS,
)


def build_design() -> dict:
    return build_prop_reservation_payload(PARAM_GRID, GRID_LAYOUT, **STUDY)


def reservation() -> dict:
    return dict(mechanism_key=STUDY["mechanism_key"], hypothesis_family=STUDY["hypothesis_family"],
                **THRESHOLDS, params=build_design())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--print-reservation", action="store_true")
    if parser.parse_args(argv).print_reservation:
        print(json.dumps(reservation()))
        return 0
    if not os.environ.get("HARNESS_STUDY_S"):
        parser.error("scoring needs a host reservation: HARNESS_STUDY_S is not set")
    study_s = int(os.environ["HARNESS_STUDY_S"])
    result = run_prop_study(
        f"{PACK.name}-s{study_s}", None, generate_events, PARAM_GRID, GRID_LAYOUT,
        study_s=study_s, ledger_path=PACK / "ledger/trials.jsonl", report_out=PACK / "reports/study_report.md",
        **STUDY)
    print(json.dumps({k: result[k] for k in ("study_id", "lead", "verdict", "actionable_change", "restrictions",
                                             "mnq_diagnostics", "ledger_head")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
