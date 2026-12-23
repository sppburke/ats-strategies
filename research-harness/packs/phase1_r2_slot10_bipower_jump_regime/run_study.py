"""Stage 2 entry point. The host runs it through `run_phase1_worker.sh --study-script run_study.py` after review.

It needs HARNESS_STUDY_S from the host. Everything scored comes from strategy.py, so the reserved payload and the
study cannot drift apart without one of the two digest checks failing.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

PACK = Path(__file__).resolve().parent
for entry in (str(PACK), str(PACK.parents[1] / "src")):
    if entry not in sys.path:
        sys.path.insert(0, entry)

import numpy as np  # noqa: E402

import strategy  # noqa: E402
from harness import data, lucid_bridge, registry  # noqa: E402
from harness.instruments import load_instrument  # noqa: E402

ERAS = {
    "era_2020_2023": ("2020-05-26", "2023-12-31"),
    "era_2024_2026": ("2024-01-01", "2026-07-31"),
}
WARMUP_END_DATE = "2020-05-26"
BLOCKS = (21, 63)


def check_reservation() -> None:
    """Refuse to run when strategy.py is not what the host reserved.

    The bridge copies `fixed` from the reservation into the payload it re-hashes, so a changed constant would pass
    there. Hashing this pack's own payload closes that gap.
    """
    rid = os.environ.get("HARNESS_RESERVATION_ID", "").strip()
    if not rid:
        return
    info = registry.Phase1Registry().get_open_reservation(rid)
    if info is None:
        raise SystemExit(f"reservation {rid} is not open")
    if info["mechanism_key"] != registry.normalize_mechanism_key(strategy.MECHANISM_KEY):
        raise SystemExit(f"reservation {rid} belongs to mechanism {info['mechanism_key']}")
    if info["params_hash"] != registry.params_digest(strategy.RESERVATION_PARAMS):
        raise SystemExit(f"reservation {rid} params_hash does not match strategy.RESERVATION_PARAMS")


def preflight(grids: dict[str, data.BarGrid]) -> dict[str, dict[str, int]]:
    """Count events, and stop before any trial is registered if a scheduled exit bar is missing.

    The engine raises on such a bar anyway, after registering trials. This never filters an event: dropping one because
    of a later bar would be look-ahead.
    """
    mnq = load_instrument("MNQ")
    counts: dict[str, dict[str, int]] = {}
    for name, grid in grids.items():
        counts[name] = {}
        for arm, params in strategy.PARAM_GRID.items():
            ev = strategy.generate_events(grid, mnq, params)
            counts[name][arm] = len(ev)
            missing = ~np.isfinite(grid.C[ev[:, 0], ev[:, 6]])
            if missing.any():
                days = sorted({grid.dates[d] for d in ev[missing, 0]})
                raise SystemExit(f"{name}/{arm}: no bar at the scheduled exit minute on {days}")
    return counts


def main() -> int:
    study_s = int(os.environ["HARNESS_STUDY_S"])
    B = registry.min_bootstrap_for_study(study_s)
    check_reservation()

    primary_grid = data.load_unadj_dev()
    secondary_grid = data.load_nt_backadj("research")
    events = preflight({"primary": primary_grid, "secondary": secondary_grid})

    result = lucid_bridge.run_phase1_lucid_study(
        f"{PACK.name}-s{study_s}",
        primary_grid,
        strategy.generate_events,
        strategy.PARAM_GRID,
        strategy.GRID_LAYOUT,
        study_s=study_s,
        eras=ERAS,
        warmup_end_date=WARMUP_END_DATE,
        ledger_path=PACK / "ledger" / "trials.jsonl",
        mode=strategy.STUDY_MODE,
        secondary_grid=secondary_grid,
        blocks=BLOCKS,
        B=B,
        incumbent_descendant=True,
        arm_policies=strategy.ARM_POLICIES,
        report_out=PACK / "reports" / "decision.md",
        **strategy.THRESHOLDS,
    )

    base = [r for r in result["rows"]
            if r["series"] == "primary" and r["scenario"] == "base" and r["L"] == BLOCKS[0]
            and r["arm"] in strategy.PARAM_GRID]
    print(json.dumps({
        "study_id": result["study_id"],
        "mechanism_key": strategy.MECHANISM_KEY,
        "mode": result["mode"],
        "study_s": study_s,
        "alpha_s": result["alpha_s"],
        "B": B,
        "verdict": result["verdict"],
        "lead": result["lead"],
        "verdicts": {arm: v["verdict"] for arm, v in result["verdicts"].items()},
        "delta_vs_inc_per_year": {f"{r['arm']}/{r['era']}": round(r["delta_vs_inc"], 2) for r in base},
        "p_adj_vs_inc": {f"{r['arm']}/{r['era']}": r["p_adj_vs_inc"] for r in base},
        "events": events,
        "composite_overlap": result["composite_overlap"],
        "n_trials": result["n_trials"],
        "ledger_head": result["ledger_head"],
        "git_sha": result["git_sha"],
    }, indent=2, default=float))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
