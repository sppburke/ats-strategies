"""Phase 1 LucidPro MNQ payout policy study. Only a reserved host may load bars."""

import argparse
import signal
import json
import os
from pathlib import Path
import sys
import tempfile

PACK = Path(__file__).resolve().parent
sys.path[:0] = [str(PACK), str(PACK.parents[1] / "src")]

from strategy import generate_events  # noqa: E402

LEDGER = PACK / "ledger" / "trials.jsonl"
# Prevent harness.data's implicit default-state discovery outside a configured host.
if not os.environ.get("HARNESS_RESERVATION_ID", "").strip():
    os.environ["HARNESS_STATE"] = str(PACK / ".synthetic_state")
_cache_path = Path(os.environ.get("NUMBA_CACHE_DIR", ""))
if (
    not os.environ.get("HARNESS_RESERVATION_ID", "").strip()
    and not _cache_path.is_relative_to(tempfile.gettempdir())
    and not _cache_path.is_relative_to("/tmp")
):
    _cache = tempfile.TemporaryDirectory(prefix="p1cap-numba-")
    os.environ["NUMBA_CACHE_DIR"] = _cache.name

from harness import lucid_bridge, studies  # noqa: E402
from harness.registry import check_bootstrap_memory, min_bootstrap_for_study  # noqa: E402

S = 13
DESIGN_B = B = 6000
SEED = 20261222
STRIDE = 21
HORIZON = 252
BLOCKS = (21, 63)
DELTA_MIN = 500.0
MAX_OUTLAY = 5000.0
MAX_RUIN = 1e-6
BUDGET = 2500.0
ERAS = {key: studies.ERAS[key] for key in studies.SCORED}
WARMUP = ERAS[studies.SCORED[0]][0]
INDEX_BYTES = {}
for sessions in (939, 675):
    check_bootstrap_memory(B, sessions, HORIZON, STRIDE)
    INDEX_BYTES[sessions] = B * len(range(0, sessions, STRIDE)) * HORIZON * 8

if studies.FRICTION_VERSION != 4 or B < min_bootstrap_for_study(S):
    raise RuntimeError("Unexpected friction version or insufficient bootstrap count")

LAYOUT = [
    ["p1_0_m1500", "p1_0_m2000"],
    ["p1_1500_m1500", "p1_1500_m2000"],
]
GRID = {arm: {} for row in LAYOUT for arm in row}
POLICIES = {
    f"p1_{cap}_m{minimum}": {
        "f_day_cap_p1": float(cap),
        "min_request": float(minimum),
        "f_day_cap_repeat": 950.0,
        "f_risk1": 0.075,
        "f_risk2": 0.125,
        "reserves_5": [2000.0, 2000.0, 2000.0, 2000.0, 0.0],
        "canary_gate": False,
        "stagger": 0,
        "rebuy_cooldown": 126,
        "stop_after_fails": 3,
    }
    for cap in (0, 1500)
    for minimum in (1500, 2000)
}
DESIGN = dict(
    param_grid=GRID,
    grid_layout=LAYOUT,
    mode="composite",
    eval_mode="same",
    arm_policies=POLICIES,
    horizon=HORIZON,
    bootstrap_stride=STRIDE,
    outlay_budget=BUDGET,
    max_outlay=MAX_OUTLAY,
)


def reservation():
    """Return the bridge's normalized payload, without opening a registry."""
    return lucid_bridge.build_policy_reservation_payload(
        **DESIGN,
        fixed={
            "phase": "phase1",
            "firm": "lucidpro_50k_dll_off",
            "symbol": "MNQ",
            "n_slots": 5,
            "hypothesis_family": "mnq_incumbent",
            "incumbent_descendant": True,
            "incumbent": "FastEval50K v48 + FastFunded50K v9",
            "generic_events": 0,
            "friction_version": 4,
            "eval_mode": "same",
            "B": B,
            "seed": SEED,
            "blocks": list(BLOCKS),
            "study_s": S,
            "warmup_end_date": WARMUP,
            "era_bounds": {key: list(bounds) for key, bounds in ERAS.items()},
            "feeds": ["unadj_dev", "nt_backadj_dev"],
            "scenarios": list(lucid_bridge.SCENARIOS),
            "delta_min": DELTA_MIN,
            "max_outlay": MAX_OUTLAY,
            "max_ruin_prob": MAX_RUIN,
            "exact_zero_ruin_all_rows": True,
            "dual_book_payout_check": True,
        },
    )


def zero_ruin(result, arm):
    """Any nonzero or missing ruin value vetoes the arm, including diagnostics."""
    rows = [r for r in result["rows"] if r["arm"] == arm]
    return bool(rows) and all(r.get("p_ruin") == 0.0 for r in rows)


def _require_host():
    rid = os.environ.get("HARNESS_RESERVATION_ID", "").strip()
    if not rid or os.environ.get("HARNESS_STUDY_S") != str(S):
        raise RuntimeError("An open host reservation for study s=13 is required")
    return rid


def run(
    primary, secondary, eras, warmup, ledger_path, *, seed=SEED, synthetic=True, B=B
):
    """Use the same bridge and frozen controls for all synthetic and host runs."""
    if synthetic:
        if os.environ.get("HARNESS_RESERVATION_ID", "").strip():
            raise RuntimeError("Synthetic runs must be isolated from host reservations")
        if Path(ledger_path).resolve() == LEDGER:
            raise ValueError("Synthetic runs require a separate ledger")
    else:
        _require_host()
        if (
            B != DESIGN_B
            or seed != SEED
            or eras != ERAS
            or warmup != WARMUP
            or secondary is None
            or Path(ledger_path).resolve() != LEDGER
        ):
            raise ValueError("Host run differs from the registered design")

    result = lucid_bridge.run_phase1_lucid_study(
        study_id=PACK.name,
        primary_grid=primary,
        secondary_grid=secondary,
        strategy_fn=generate_events,
        eras=eras,
        warmup_end_date=warmup,
        ledger_path=ledger_path,
        study_s=S,
        blocks=BLOCKS,
        B=B,
        seed=seed,
        delta_min=DELTA_MIN,
        max_ruin_prob=MAX_RUIN,
        incumbent_descendant=True,
        git_sha="2b4c1a7f+synthetic" if synthetic else None,
        physics_path=PACK / ".missing_synthetic_physics.json" if synthetic else None,
        allow_small_b_synthetic=synthetic and B < DESIGN_B,
        **DESIGN,
    )
    result["exact_zero_ruin"] = {arm: zero_ruin(result, arm) for arm in GRID}
    result["actionable_change"] = {
        arm: (
            not synthetic
            and result["exact_zero_ruin"][arm]
            and result["verdicts"][arm]["verdict"].startswith("CHANGE")
        )
        for arm in GRID
    }
    return result


def _host_main():
    rid = _require_host()
    from harness import data
    from harness.registry import Phase1Registry, params_digest

    info = Phase1Registry().get_open_reservation(rid)
    if not info or any(
        info.get(k) != v
        for k, v in {
            "pack_id": PACK.name,
            "study_s": S,
            "pack_ledger_path": str(LEDGER),
            "params_hash": params_digest(reservation()),
            "code_version": os.environ.get("HARNESS_CODE_VERSION"),
            "delta_min": DELTA_MIN,
            "max_ruin_prob": MAX_RUIN,
            "max_outlay": MAX_OUTLAY,
        }.items()
    ):
        raise RuntimeError("Host reservation does not match this study")
    primary = data.load_unadj_dev()
    secondary = data.load_nt_backadj("research", path=data.NT_BACKADJ_DEV)
    res = run(primary, secondary, ERAS, WARMUP, LEDGER, synthetic=False)
    out_json = PACK / "reports" / "study_results.json"
    out_json.write_text(json.dumps(res, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    summary = {
        "study_id": res.get("study_id"),
        "study_s": res.get("study_s"),
        "verdicts": res.get("verdicts"),
        "exact_zero_ruin": res.get("exact_zero_ruin"),
        "actionable_change": res.get("actionable_change"),
        "results_path": str(out_json),
    }
    print(json.dumps(summary, indent=2, allow_nan=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--print-reservation-json", action="store_true")
    modes.add_argument(
        "--synthetic",
        action="store_true",
        help="All 43 and 32 starts per replicate, checkpoint after each history",
    )
    modes.add_argument(
        "--synthetic-screen",
        action="store_true",
        help="Diagnostic three-start panel and full-start audit",
    )
    args = parser.parse_args()
    if args.print_reservation_json:
        print(json.dumps(reservation(), sort_keys=True, allow_nan=False))
    elif args.synthetic or args.synthetic_screen:
        # SIGALRM also bounds native kernels and leaves a margin for imports.
        signal.alarm(860)
        from calibration import main as calibrate

        calibrate(screen=args.synthetic_screen)
        signal.alarm(0)
    else:
        _host_main()


if __name__ == "__main__":
    main()
