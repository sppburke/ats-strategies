"""Stage-2 study for slot 08. The host runs it through an admitted `sandbox.sh --mode=sweep` (design.md, section 7)."""
from __future__ import annotations

from dataclasses import replace
import json
import os
from pathlib import Path

import numpy as np

from harness import data, lucid_bridge, registry

import strategy

PACK = Path(__file__).resolve().parent
ERAS = {"era_2020_2023": ("2020-05-26", "2023-12-31"), "era_2024_2026": ("2024-01-01", "2026-07-31")}
WARMUP_END_DATE = "2020-05-26"
BLOCKS = (21, 63)
# Every minute a fade can time out on: m = 1110 to 1290.
TIMED_EXITS = slice(strategy.ENTRY_FIRST_M + strategy.HOLD_M, strategy.ENTRY_LAST_M + strategy.HOLD_M + 1)


def drop_incomplete(grid: data.BarGrid) -> tuple[data.BarGrid, list[str]]:
    """Leave out full sessions that lack a bar at a minute where a fade could time out, and name them.

    The engine prices a timed exit on that exact bar and raises without it, which would fail the whole study. The
    strategy cannot know at its decision that a later bar will be missing. This looks only at whether bars exist, and
    the incumbent and every arm share the resulting grid, as they do for `data.UNADJ_DEFECTS`.
    """
    whole = np.logical_and.reduce([np.isfinite(bars[:, TIMED_EXITS]).all(axis=1)
                                   for bars in (grid.O, grid.H, grid.L, grid.C)])
    keep = whole | grid.is_shortened
    if keep.all():
        return grid, []
    dropped = [date for date, kept in zip(grid.dates, keep) if not kept]
    rows = {name: getattr(grid, name)[keep] for name in
            ("days", "O", "H", "L", "C", "V", "ref", "session_end", "is_shortened")}
    return replace(grid, **rows, dates=[date for date, kept in zip(grid.dates, keep) if kept],
                   dataset_id=f"{grid.dataset_id} minus {len(dropped)} incomplete sessions"), dropped


def run(primary_grid, secondary_grid, *, study_s: int, B: int, out_dir: Path = PACK) -> dict:
    return lucid_bridge.run_phase1_lucid_study(
        f"p1s{study_s:04d}-slot08-{strategy.MECHANISM_KEY}",
        primary_grid,
        strategy.generate_events,
        strategy.PARAM_GRID,
        strategy.GRID_LAYOUT,
        study_s=study_s,
        eras=ERAS,
        warmup_end_date=WARMUP_END_DATE,
        ledger_path=out_dir / "ledger" / "trials.jsonl",
        mode=strategy.STUDY_MODE,
        secondary_grid=secondary_grid,
        blocks=BLOCKS,
        B=B,
        reserves_5=lucid_bridge.UNMODIFIED_V9_RESERVES,
        report_out=out_dir / "reports" / "decision.md",
        **strategy.THRESHOLDS,
    )


def summarize(result: dict) -> dict:
    """The decision and, per arm, the primary base cells at the first block length that drive it."""
    base = {(r["arm"], r["era"]): r for r in result["rows"]
            if r["series"] == "primary" and r["scenario"] == "base" and r["L"] == BLOCKS[0]}
    arms = {}
    for arm, decision in result["verdicts"].items():
        cells = {era: base[arm, era] for era in ERAS}
        arms[arm] = {
            "verdict": decision["verdict"],
            "n_reasons": len(decision["reasons"]),
            "first_reasons": decision["reasons"][:3],
            "delta_vs_inc_yr": {era: round(r["delta_vs_inc"], 2) for era, r in cells.items()},
            "delta_vs_inc_day": {era: round(r["delta_vs_inc_per_day"], 2) for era, r in cells.items()},
            "p_adj_vs_inc": {era: r["p_adj_vs_inc"] for era, r in cells.items()},
            "p_ruin": {era: r["p_ruin"] for era, r in cells.items()},
            "worst5_outlay": {era: round(r["worst5_outlay"], 2) for era, r in cells.items()},
            "trade_days": result["composite_overlap"][arm]["generic_trade_days"],
            "overlap_frac": round(result["composite_overlap"][arm]["overlap_frac_of_generic"], 3),
        }
    return {
        "study_id": result["study_id"],
        "mechanism_key": strategy.MECHANISM_KEY,
        "mode": result["mode"],
        "study_s": result["study_s"],
        "alpha_s": result["alpha_s"],
        "B": result["B"],
        "lead": result["lead"],
        "verdict": result["verdict"],
        "arms": arms,
        "execution_physics": result["execution_physics_status"],
        "n_trials": result["n_trials"],
        "ledger_head": result["ledger_head"],
    }


def main(out_dir: Path = PACK) -> int:
    study_s = int(os.environ["HARNESS_STUDY_S"])
    B = registry.min_bootstrap_for_study(study_s)
    primary_grid, primary_dropped = drop_incomplete(data.load_unadj_dev())
    secondary_grid, secondary_dropped = drop_incomplete(data.load_nt_backadj("research"))
    result = run(primary_grid, secondary_grid, study_s=study_s, B=B, out_dir=out_dir)
    dropped = {"primary": primary_dropped, "secondary": secondary_dropped}
    print(json.dumps(summarize(result) | {"dropped_sessions": dropped}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
