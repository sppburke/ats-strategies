"""Stage 2: the preregistered study on real pre-cutoff MNQ bars. The host launches this; Stage 1 never does.

The host binds HARNESS_STUDY_S, HARNESS_RESERVATION_ID and HARNESS_CODE_VERSION. Only ledger/ and reports/ are written.
"""
import json
import os
from dataclasses import replace
from pathlib import Path

import numpy as np

import strategy
from harness import data, lucid_bridge, registry
from harness.instruments import load_instrument

PACK = Path(__file__).resolve().parent
ERAS = {"era_2020_2023": ("2020-05-26", "2023-12-31"), "era_2024_2026": ("2024-01-01", "2026-07-31")}
WARMUP_END_DATE = "2020-05-26"


def drop_unclosable(grid: data.BarGrid) -> data.BarGrid:
    """Drop full sessions without a bar at the sleeve's exit minute, before any indicator sees them (PLAYBOOK, Gate C).

    The engine aborts the whole study if a trade is still open there. The test is whether the bar exists, never a price
    or a result, and it hits the incumbent and every arm alike. The new dataset_id puts the dropped dates in the ledger.
    """
    keep = grid.is_shortened | np.isfinite(grid.C[:, strategy.EXIT_M])
    if keep.all():
        return grid
    gone = [date for date, kept in zip(grid.dates, keep) if not kept]
    rows = {name: getattr(grid, name)[keep]
            for name in ("days", "O", "H", "L", "C", "V", "ref", "session_end", "is_shortened")}
    return replace(grid, dates=[date for date in grid.dates if date not in gone],
                   dataset_id=f"{grid.dataset_id} minus {' '.join(gone)}", **rows)


def main() -> None:
    study_s = int(os.environ["HARNESS_STUDY_S"])
    B = registry.min_bootstrap_for_study(study_s)
    primary_grid = data.load_unadj_dev()
    secondary_grid = data.load_nt_backadj("research")
    primary_grid, secondary_grid = drop_unclosable(primary_grid), drop_unclosable(secondary_grid)

    result = lucid_bridge.run_phase1_lucid_study(
        f"phase1_slot05_vwap_pullback_trend-s{study_s}",
        primary_grid,
        strategy.generate_events,
        strategy.PARAM_GRID,
        strategy.GRID_LAYOUT,
        study_s=study_s,
        eras=ERAS,
        warmup_end_date=WARMUP_END_DATE,
        ledger_path=PACK / "ledger" / "trials.jsonl",
        report_out=PACK / "reports" / "decision.md",
        mode=strategy.STUDY_MODE,
        reserves_5=lucid_bridge.UNMODIFIED_V9_RESERVES,
        secondary_grid=secondary_grid,
        B=B,
        **strategy.THRESHOLDS,
    )

    mnq = load_instrument("MNQ")
    events = {arm: len(strategy.generate_events(primary_grid, mnq, params)) for arm, params in strategy.PARAM_GRID.items()}
    base = [r for r in result["rows"] if r["scenario"] == "base" and r["arm"] in strategy.PARAM_GRID]
    keys = ("mean", "delta_vs_inc", "delta_vs_inc_per_day", "p_adj_vs_inc", "p_adj_vs_zero", "p_ruin", "worst5_outlay")
    print(json.dumps({
        "study_id": result["study_id"],
        "mechanism_key": strategy.MECHANISM_KEY,
        "mode": result["mode"],
        "study_s": study_s,
        "alpha_s": result["alpha_s"],
        "B": B,
        "lead": result["lead"],
        "verdict": result["verdict"],
        "verdicts": {arm: v["verdict"] for arm, v in result["verdicts"].items()},
        "lead_reasons": result["verdicts"][result["lead"]]["reasons"],
        "dataset_id": result["dataset_id"],
        "events": events,
        "base": {f"{r['arm']}/{r['series']}/{r['era']}/L{r['L']}": {k: round(float(r[k]), 4) for k in keys} for r in base},
        "overlap": result["composite_overlap"],
        "execution_physics": result["execution_physics_status"],
        "n_trials": result["n_trials"],
        "ledger_head": result["ledger_head"],
    }, indent=2))


if __name__ == "__main__":
    main()
