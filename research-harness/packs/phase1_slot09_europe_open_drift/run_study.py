"""Stage-2 study for EU-COR: real MNQ bars, five-slot LucidPro $50K, composite with the v48 + v9 incumbent.

The host runs this inside `sandbox.sh --mode=sweep` with HARNESS_STUDY_S and the reservation already bound:

    python3 -B run_study.py                     register, score and judge all four arms
    python3 -B run_study.py --preflight-only    outcome-blind data check: no ledger row, no P&L, no study counter needed
"""
from __future__ import annotations

import argparse
from dataclasses import replace
import json
import os
from pathlib import Path
import sys
import time

import numpy as np

PACK = Path(__file__).resolve().parent
if str(PACK) not in sys.path:
    sys.path.insert(0, str(PACK))

import strategy  # noqa: E402
from harness import data, lucid_bridge, registry  # noqa: E402
from harness.instruments import load_instrument  # noqa: E402

ERAS = {"era_2020_2023": ("2020-05-26", "2023-12-31"), "era_2024_2026": ("2024-01-01", "2026-07-31")}
WARMUP_END_DATE = "2020-05-26"
LEDGER = PACK / "ledger" / "trials.jsonl"
REPORT = PACK / "reports" / "decision.md"
SUMMARY = PACK / "reports" / "study_summary.json"


def missing_exit_days(grid: data.BarGrid, events: np.ndarray) -> list[str]:
    """Signal days whose scheduled exit minute printed no bar.

    The bridge's generic walker raises on a position still open at such a minute. The strategy cannot skip the day,
    because knowing at 02:30 CT that the 07:25 CT bar will be missing would be look-ahead.
    """
    if not len(events):
        return []
    d, x = events[:, 0], events[:, 6]
    bars = np.stack([grid.O[d, x], grid.H[d, x], grid.L[d, x], grid.C[d, x]])
    return [grid.dates[i] for i in d[~np.isfinite(bars).all(axis=0)]]


def preflight(grids: dict[str, data.BarGrid]) -> dict:
    """Outcome-blind facts per series and arm: signal counts by era and side, and unpriceable exits."""
    mnq = load_instrument("MNQ")
    out: dict[str, dict] = {}
    for series, grid in grids.items():
        dates = np.asarray(grid.dates)
        for arm, params in strategy.PARAM_GRID.items():
            events = lucid_bridge.validate_generic_events(strategy.generate_events(grid, mnq, params), grid)
            when = dates[events[:, 0]]
            out[f"{series}/{arm}"] = {
                "events": len(events),
                "long_share": round(float((events[:, 3] > 0).mean()), 3) if len(events) else None,
                "median_stop_ticks": float(np.median(events[:, 4])) if len(events) else None,
                "by_era": {era: int(((when >= a) & (when <= b)).sum()) for era, (a, b) in ERAS.items()},
                "missing_exit_bar_days": missing_exit_days(grid, events),
            }
    return out


def drop_incomplete(grid: data.BarGrid) -> tuple[data.BarGrid, list[str]]:
    """Drop non-shortened sessions missing the scheduled 07:25 CT exit bar identically for incumbent and arms."""
    m = strategy.EXIT_M
    finite = np.isfinite(grid.O[:, m]) & np.isfinite(grid.H[:, m]) & np.isfinite(grid.L[:, m]) & np.isfinite(grid.C[:, m])
    keep = finite | grid.is_shortened
    if keep.all():
        return grid, []
    dropped = [date for date, kept in zip(grid.dates, keep) if not kept]
    rows = {name: getattr(grid, name)[keep] for name in
            ("days", "O", "H", "L", "C", "V", "ref", "session_end", "is_shortened")}
    return replace(grid, **rows, dates=[date for date, kept in zip(grid.dates, keep) if kept],
                   dataset_id=f"{grid.dataset_id} minus {len(dropped)} incomplete sessions"), dropped


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--preflight-only", action="store_true", help="check the data without registering a trial")
    args = parser.parse_args(argv)

    primary_grid, primary_dropped = drop_incomplete(data.load_unadj_dev())
    secondary_grid, secondary_dropped = drop_incomplete(data.load_nt_backadj("research"))
    checks = preflight({"primary": primary_grid, "secondary": secondary_grid})
    if args.preflight_only:
        print(json.dumps({"preflight": checks, "dropped_sessions": {"primary": primary_dropped, "secondary": secondary_dropped}}, indent=2))
        return 0

    study_s = int(os.environ["HARNESS_STUDY_S"])
    B = registry.min_bootstrap_for_study(study_s)
    gaps = {key: c["missing_exit_bar_days"] for key, c in checks.items() if c["missing_exit_bar_days"]}
    if gaps:
        print(f"WARNING: signal days without a 07:25 CT exit bar; the engine raises unless a stop fires first: {gaps}",
              file=sys.stderr)

    started = time.monotonic()
    result = lucid_bridge.run_phase1_lucid_study(
        f"phase1_slot09_europe_open_drift-s{study_s:04d}",
        primary_grid,
        strategy.generate_events,
        strategy.PARAM_GRID,
        strategy.GRID_LAYOUT,
        study_s=study_s,
        eras=ERAS,
        warmup_end_date=WARMUP_END_DATE,
        ledger_path=LEDGER,
        mode=strategy.STUDY_MODE,
        secondary_grid=secondary_grid,
        B=B,
        reserves_5=lucid_bridge.UNMODIFIED_V9_RESERVES,
        report_out=REPORT,
        **strategy.THRESHOLDS,
    )

    keys = ("mean", "delta_vs_inc", "adj_lower_vs_inc", "p_adj_vs_inc", "delta_vs_zero", "p_adj_vs_zero",
            "p_ruin", "worst5_outlay")
    summary = {
        "study_id": result["study_id"],
        "mechanism_key": strategy.MECHANISM_KEY,
        "mode": result["mode"],
        "study_s": study_s,
        "alpha_s": result["alpha_s"],
        "B": B,
        **strategy.THRESHOLDS,
        "verdict": result["verdict"],
        "lead": result["lead"],
        "verdicts": {arm: {"verdict": v["verdict"], "reasons": v["reasons"]} for arm, v in result["verdicts"].items()},
        "primary_base": [
            {"arm": r["arm"], "era": r["era"], "L": r["L"], **{k: round(float(r[k]), 6) for k in keys}}
            for r in result["rows"]
            if r["series"] == "primary" and r["scenario"] == "base" and r["arm"] in strategy.PARAM_GRID
        ],
        "composite_overlap": result["composite_overlap"],
        "preflight": checks,
        "n_trials": result["n_trials"],
        "ledger_head": result["ledger_head"],
        "report": "reports/decision.md",
        "seconds": round(time.monotonic() - started, 1),
    }
    SUMMARY.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
