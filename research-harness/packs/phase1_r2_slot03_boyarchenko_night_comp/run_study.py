"""Stage 2: score NIGHT_LONG with unmodified VORB + VBreak2 on five LucidPro $50K slots. The host runs this file.

    python3 -B run_study.py --print-reservation    the JSON for the host's --params-json; reads no bars
    python3 -B run_study.py                        the study; needs the host's HARNESS_STUDY_S
"""
from dataclasses import replace
import json
import os
from pathlib import Path
import sys

import numpy as np

from harness import data, registry
from harness.data import BarGrid
from harness.lucid_bridge import run_phase1_lucid_study
import strategy

PACK = Path(__file__).resolve().parent
ERAS = {"era_2020_2023": ("2020-05-26", "2023-12-31"), "era_2024_2026": ("2024-01-01", "2026-07-31")}


def carry_exit_bar(grid: BarGrid) -> tuple[BarGrid, int]:
    """Give a session that printed nothing at 03:00 CT a flat, zero-volume bar at its last close. Returns the count too.

    The engine raises when a timed exit lands on a missing minute, which would fail the study and spend its study number.
    generate_events cannot screen for that, since at 23:00 CT nobody knows which later minutes will print. The bar adds
    no price that hadn't traded, and VORB, VBreak2 and the yardstick come out the same with or without it.
    """
    dec_m, exit_m = strategy.FIXED["dec_m"], strategy.FIXED["exit_m"]
    held = np.isfinite(grid.C[:, dec_m + 1:exit_m])     # a session with no bar here has no entry to close
    rows = np.flatnonzero(~np.isfinite(grid.C[:, exit_m]) & held.any(axis=1))
    if not len(rows):
        return grid, 0
    last = exit_m - 1 - held[rows, ::-1].argmax(axis=1)
    filled = {name: getattr(grid, name).copy() for name in "OHLCV"}
    for name in "OHLC":
        filled[name][rows, exit_m] = grid.C[rows, last]
    filled["V"][rows, exit_m] = 0.0
    return replace(grid, **filled, dataset_id=f"{grid.dataset_id}+carried_0300ct_{len(rows)}"), len(rows)


def run(primary: BarGrid, secondary: BarGrid, study_s: int, **overrides) -> dict:
    """The preregistered study. Only the synthetic test passes overrides."""
    settings = {
        "study_s": study_s,
        "eras": ERAS,
        "warmup_end_date": "2020-05-26",
        "blocks": (21, 63),
        "B": registry.min_bootstrap_for_study(study_s),
        "mode": strategy.STUDY_MODE,
        "arm_policies": strategy.ARM_POLICIES,
        "incumbent_descendant": True,
        "ledger_path": PACK / "ledger" / "trials.jsonl",
        "report_out": PACK / "reports" / "decision.md",
        **strategy.THRESHOLDS,
        **overrides,
    }
    primary, carried_primary = carry_exit_bar(primary)
    secondary, carried_secondary = carry_exit_bar(secondary)
    result = run_phase1_lucid_study(
        f"p1r2-slot03-boyarchenko-night-comp-s{study_s}", primary, strategy.generate_events,
        strategy.PARAM_GRID, strategy.GRID_LAYOUT, secondary_grid=secondary, **settings)
    result["carried_exit_bars"] = {"primary": carried_primary, "secondary": carried_secondary}
    return result


def summarize(result: dict) -> dict:
    """The decision fields of a result, in plain JSON types."""
    fields = ("mean", "delta_vs_inc", "ci90_vs_inc", "p_adj_vs_inc", "delta_vs_zero", "p_adj_vs_zero", "p_ruin",
              "worst5_outlay")
    return {
        **{key: result[key] for key in ("study_id", "study_s", "alpha_s", "B", "git_sha", "dataset_id", "lead", "verdict",
                                        "verdicts", "composite_overlap", "carried_exit_bars",
                                        "execution_physics_status", "n_trials", "ledger_head")},
        "mechanism_key": strategy.MECHANISM_KEY,
        "primary_base": [
            {"arm": row["arm"], "era": row["era"], "block": row["L"], **{name: row[name] for name in fields}}
            for row in result["rows"]
            if row["series"] == "primary" and row["scenario"] == "base" and row["arm"] in strategy.PARAM_GRID
        ],
    }


def main(argv: list[str]) -> int:
    if argv == ["--print-reservation"]:
        print(json.dumps(strategy.RESERVATION_PARAMS, sort_keys=True))
        return 0
    if argv:
        raise SystemExit(f"unknown arguments {argv}")
    study_s = os.environ.get("HARNESS_STUDY_S", "").strip()
    if not study_s:
        raise SystemExit("HARNESS_STUDY_S is not set. The host assigns it when it reserves the study.")
    result = run(data.load_unadj_dev(), data.load_nt_backadj("research"), int(study_s))
    print(json.dumps(summarize(result), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
