"""Score the MES opening-range fade on LucidPro $50K, inside a host reservation.

    python3 -B packs/phase3_r2_slot04_mes_orb_fade_lucid/run_study.py --print-reservation
"""
import argparse
import json
import os
from pathlib import Path
import traceback

from packs.phase3_r2_slot04_mes_orb_fade_lucid.strategy import (
    GRID_LAYOUT, PARAM_GRID, REQUIRED_MINUTES, WARMUP_SESSIONS, generate_events,
)
from harness.data import STATE_ROOT, load_instrument_bars
from harness.instruments import load_instrument
from harness.prop_bridge import build_prop_reservation_payload, run_prop_study, screen_sessions

PACK = Path(__file__).resolve().parent
REPORT = PACK / "reports/study_report.md"
MECHANISM_KEY = "mes_failed_opening_range_probe_fade_capped_stop_v1"
HYPOTHESIS_FAMILY = "mes_orb_fade_lucid"
STUDY = dict(phase="phase3", firm="lucid", symbol="MES", mechanism_key=MECHANISM_KEY,
             hypothesis_family=HYPOTHESIS_FAMILY)
THRESHOLDS = dict(delta_min=1250.0, max_ruin_prob=0.05, max_outlay=2500.0)
SCORING = dict(mode="standalone", B=2000, warmup_sessions=WARMUP_SESSIONS, required_minutes=REQUIRED_MINUTES)


def build_design():
    """The canonical payload the host hashes, and run_prop_study rebuilds and compares."""
    return build_prop_reservation_payload(PARAM_GRID, GRID_LAYOUT, **STUDY, **THRESHOLDS, **SCORING)


def score_synthetic(feeds, folder, *, B=SCORING["B"]):
    """The same study on explicit synthetic grids and a throwaway ledger. The result is marked SYNTHETIC."""
    return run_prop_study(
        "synthetic", feeds["primary"], generate_events, PARAM_GRID, GRID_LAYOUT, **STUDY, **THRESHOLDS,
        **{**SCORING, "B": B}, study_s=1, secondary_grid=feeds["secondary"], mnq_grid=feeds["mnq"],
        ledger_path=Path(folder) / "trials.jsonl", report_out=Path(folder) / "report.md",
        git_sha=os.environ.get("HARNESS_CODE_VERSION") or "synthetic", allow_small_b_synthetic=True,
    )


def trade_section(grid, design):
    """Markdown table of each registered arm's trades by era. The runner reports only account cash."""
    from packs.phase3_r2_slot04_mes_orb_fade_lucid.power import trade_profile

    grid = screen_sessions(grid, max_exit_m=design["economics"]["max_exit_m"], required_minutes=REQUIRED_MINUTES)
    lines = ["", "## Non-overlapping MES trades before fees and slippage", "",
             "The fee costs 1.504 ticks per trade. Size assumes $150 of risk on a fresh funded account. "
             "Standard errors cluster trades by session. These diagnostics do not affect the verdict.", "",
             "| Arm | Era | Trades | Trades per session | Median stop | Micros, median and range | Hit target "
             "| Gross ticks per trade | Standard error |", "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for arm, params in PARAM_GRID.items():
        for era, (first, last) in design["era_bounds"].items():
            t = trade_profile(grid, params, first, last)
            if not t["trades"]:
                lines.append(f"| {arm} | {era} | 0 | — | — | — | — | — | — |")
                continue
            se = "—" if t["gross_se"] is None else f"{t['gross_se']:.2f}"
            lines.append(f"| {arm} | {era} | {t['trades']} | {t['per_session']:.2f} | {t['stop']:.0f} | {t['micros']:.0f} "
                         f"({t['micros_min']}-{t['micros_max']}) | {t['hit_target']:.1%} | {t['gross_ticks']:+.2f} "
                         f"| {se} |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--print-reservation", action="store_true", help="print the design to reserve, then stop")
    args = parser.parse_args()
    if args.print_reservation:
        print(json.dumps(dict(mechanism_key=MECHANISM_KEY, hypothesis_family=HYPOTHESIS_FAMILY, **THRESHOLDS,
                              params=build_design())))
        return
    study_s = int(os.environ["HARNESS_STUDY_S"])
    result = run_prop_study(
        f"{PACK.name}-s{study_s}", None, generate_events, PARAM_GRID, GRID_LAYOUT, **STUDY, **THRESHOLDS, **SCORING,
        study_s=study_s, ledger_path=PACK / "ledger/trials.jsonl", report_out=REPORT,
    )
    print(json.dumps({key: result[key] for key in ("study_id", "lead", "verdict", "verdicts", "evidence_coverage",
                                                   "restrictions", "actionable_change", "mnq_diagnostics",
                                                   "ledger_head")}, indent=2))
    try:
        design = build_design()
        grid = load_instrument_bars(STATE_ROOT / "data" / design["feeds"]["primary"], load_instrument("MES"),
                                    time_col="time", timestamp_mode="close", price_adjustment="back_adjusted")
        section = trade_section(grid, design)
        with REPORT.open("a", encoding="utf-8") as report:
            report.write(section)
        print(section)
    except Exception:       # the study is already scored and its ledger closed, so a failure here must not void it
        traceback.print_exc()


if __name__ == "__main__":
    main()
