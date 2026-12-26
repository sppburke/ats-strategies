"""Phase-1 Generic/Composite Strategy -> 5-Slot LucidPro $50K Lifecycle Bridge.

Adapts any causal generic MNQ strategy (standalone or combined additively with the
FastEval50K v48 + FastFunded50K v9 incumbent) directly into the single existing
`fleet_sim` contractual engine on `configs/firms/lucidpro_50k_dll_off.json`.

Scores risk-adjusted after-tax, bank-settled owner cash per trading day and per configured
horizon (252 sessions by default) across all mandatory friction worlds and statistical acceptance gates.
"""
from __future__ import annotations

from collections.abc import Mapping
from copy import deepcopy
from math import isfinite
import os
from pathlib import Path
from typing import Any, Callable

import numpy as np

from . import stats, studies, tbbo
from .data import RESEARCH, BarGrid, QuarantineError
from .fleet_sim import (
    FleetPolicy,
    load_firm_spec,
    precompute_generic_eval_outcomes,
    precompute_generic_funded_paths,
    simulate_fleet_batch,
)
from .gate_b_verify import _sanitize_text
from .instruments import InstrumentSpec, load_instrument
from .optimizer import (
    EXTENDED_GENERIC_EVENT_COLUMNS,
    GENERIC_EVENT_COLUMNS,
    RISK_SCALE_BPS_BASE,
    assert_causal_strategy,
    normalize_generic_events,
    resolve_code_version,
)
from .registry import MAX_BOOTSTRAP_INDEX_BYTES, PRIOR_MNQ_TRIALS, Phase1Registry, alpha_for_study, min_bootstrap_for_study, params_digest
from .signals import build_events, compute_yardstick
from .sim_core import _V9
from .studies import _leg_slip_arrays, one_micro_trades

LUCID = load_firm_spec("lucidpro_50k_dll_off.json")
MAX_EXIT_M = 1365  # 15:45 CT flat on a 1380-minute CME session starting at 17:00 CT
LUCID_STANDARD_FEE = float(LUCID.eval.fee_usd)
LUCID_PROMO_FEE = float(LUCID.eval.fee_promo_sensitivity_usd)
LUCID_LIST_STRESS_FEE = 223.00

UNMODIFIED_V9_RESERVES = np.array([2000.0, 2000.0, 2000.0, 2000.0, 2000.0])
UNMODIFIED_V9_RESERVES.flags.writeable = False
P5_DRAIN_RESERVES = np.array([2000.0, 2000.0, 2000.0, 2000.0, 0.0])
P5_DRAIN_RESERVES.flags.writeable = False

_DEFAULT_FLEET_POLICY = FleetPolicy()

FUNDED_POLICY_KEYS = frozenset({
    "reserves_5",
    "min_request",
    "f_day_cap_p1",
    "f_day_cap_repeat",
    "f_risk1",
    "f_risk2",
})
FLEET_COORD_KEYS = frozenset({
    "canary_gate",
    "stagger",
    "rebuy_cooldown",
    "freeze_after_fails",
    "freeze_sessions",
    "stop_after_fails",
    "sync_law3_max_pause",
})
ALLOWED_ARM_POLICY_KEYS = FUNDED_POLICY_KEYS | FLEET_COORD_KEYS
RESERVED_BASELINE_ARMS = frozenset({"incumbent_v9", "no_trade"})
VALID_EVAL_MODES = frozenset({"same", "incumbent_v48"})

MANDATORY_STRESSES = ("half_edge", "all_in_3.30", "track2_2tick", "track2_4tick", "list_223")
SCENARIOS: dict[str, dict[str, Any]] = {
    "base": {"eval_fee": LUCID_STANDARD_FEE, "rt_fee": 1.0, "slip_ticks": 0.0, "half_edge": False, "stop_first": True},
    "promo_127": {"eval_fee": LUCID_PROMO_FEE, "rt_fee": 1.0, "slip_ticks": 0.0, "half_edge": False, "stop_first": True},
    "list_223": {"eval_fee": LUCID_LIST_STRESS_FEE, "rt_fee": 1.0, "slip_ticks": 0.0, "half_edge": False, "stop_first": True},
    "all_in_2.00": {"eval_fee": LUCID_STANDARD_FEE, "rt_fee": 2.0, "slip_ticks": 0.0, "half_edge": False, "stop_first": True},
    "all_in_3.30": {"eval_fee": LUCID_STANDARD_FEE, "rt_fee": 3.3, "slip_ticks": 0.0, "half_edge": False, "stop_first": True},
    "half_edge": {"eval_fee": LUCID_STANDARD_FEE, "rt_fee": 1.0, "slip_ticks": 0.0, "half_edge": True, "stop_first": True},
    "track2_2tick": {"eval_fee": LUCID_STANDARD_FEE, "rt_fee": 1.0, "slip_ticks": 2.0, "half_edge": False, "stop_first": True},
    "track2_4tick": {"eval_fee": LUCID_STANDARD_FEE, "rt_fee": 1.0, "slip_ticks": 4.0, "half_edge": False, "stop_first": True},
    "measured_1": {"eval_fee": LUCID_STANDARD_FEE, "rt_fee": 1.0, "slip_ticks": 0.0, "friction": "measured_1", "half_edge": False, "stop_first": True},
    "target_first": {"eval_fee": LUCID_STANDARD_FEE, "rt_fee": 1.0, "slip_ticks": 0.0, "half_edge": False, "stop_first": False},
}


def __getattr__(name):
    if name == "MEASURED_1":
        return studies.MEASURED_1
    raise AttributeError(name)


def phase1_ruin_ok(cell: Mapping, scenario: str) -> bool:
    cap = 0.0002 if scenario in ("base", "target_first", "delay_base", "delay_symmetric") else 0.001
    return 0 <= cell["p_ruin"] <= cap and cell["p_ruin"] <= cell["incumbent_p_ruin"] <= 1


def phase1_outlay_ok(cell: Mapping) -> bool:
    return 0 <= cell["worst5_outlay"] <= 5000.0


def lucid_phase1_policy(
    *,
    reserves_5: np.ndarray = UNMODIFIED_V9_RESERVES,
    eval_fee: float = LUCID_STANDARD_FEE,
    real_rt_fee: float = 1.0,
    dual_book_payout_check: bool = True,
    min_request: float = float(LUCID.funded.min_request_usd),
    f_day_cap_p1: float = _V9.day_cap,
    f_day_cap_repeat: float = _V9.day_cap,
    f_risk1: float = _V9.risk1,
    f_risk2: float = _V9.risk2,
    canary_gate: bool = _DEFAULT_FLEET_POLICY.canary_gate,
    stagger: int = _DEFAULT_FLEET_POLICY.stagger,
    rebuy_cooldown: int = _DEFAULT_FLEET_POLICY.rebuy_cooldown,
    freeze_after_fails: int = _DEFAULT_FLEET_POLICY.freeze_after_fails,
    freeze_sessions: int = _DEFAULT_FLEET_POLICY.freeze_sessions,
    stop_after_fails: int = _DEFAULT_FLEET_POLICY.stop_after_fails,
    sync_law3_max_pause: int = _DEFAULT_FLEET_POLICY.sync_law3_max_pause,
) -> FleetPolicy:
    """5-slot LucidPro $50K DLL_OFF contractual fleet policy (never combined with Boxcar)."""
    cg = _as_bool(canary_gate, "canary_gate")
    st = _as_int(stagger, "stagger", minimum=0)
    rc = _as_int(rebuy_cooldown, "rebuy_cooldown", minimum=0)
    faf = _as_int(freeze_after_fails, "freeze_after_fails", minimum=1)
    fs = _as_int(freeze_sessions, "freeze_sessions", minimum=0)
    saf = _as_int(stop_after_fails, "stop_after_fails", minimum=1)
    sl3 = _as_int(sync_law3_max_pause, "sync_law3_max_pause", minimum=0)
    if faf > saf:
        raise ValueError(f"freeze_after_fails ({faf}) must be <= stop_after_fails ({saf})")
    return FleetPolicy(
        n_slots=5,
        reserves_5=_normalize_reserves_5(reserves_5),
        min_request=_as_real_float(min_request, "min_request"),
        sync_law3_max_pause=sl3,
        lucid_eval_fee=float(eval_fee),
        real_rt_fee=float(real_rt_fee),
        opening_wallet=5000.0,
        canary_gate=cg,
        stagger=st,
        rebuy_cooldown=rc,
        freeze_after_fails=faf,
        freeze_sessions=fs,
        stop_after_fails=saf,
        dual_book_payout_check=dual_book_payout_check,
        f_day_cap_p1=_as_real_float(f_day_cap_p1, "f_day_cap_p1"),
        f_day_cap_repeat=_as_real_float(f_day_cap_repeat, "f_day_cap_repeat"),
        f_risk1=_as_real_float(f_risk1, "f_risk1"),
        f_risk2=_as_real_float(f_risk2, "f_risk2"),
    )


def _as_bool(value: Any, name: str) -> bool:
    if not isinstance(value, (bool, np.bool_)):
        raise ValueError(f"{name} must be a bool (got {value!r})")
    return bool(value)


def _as_int(value: Any, name: str, *, minimum: int = 0) -> int:
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, np.integer)):
        raise ValueError(f"{name} must be an integer >= {minimum} (got {value!r})")
    val = int(value)
    if val < minimum:
        raise ValueError(f"{name} must be >= {minimum} (got {val})")
    return val


def _as_real_float(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float, np.integer, np.floating)):
        raise ValueError(f"{name} must be a finite real number (got {value!r})")
    val = float(value)
    if not isfinite(val):
        raise ValueError(f"{name} must be finite (got {value!r})")
    return val


def _normalize_reserves_5(reserves_5: Any) -> np.ndarray:
    if isinstance(reserves_5, (str, bytes)) or not hasattr(reserves_5, "__len__"):
        raise ValueError(f"reserves_5 must be a 5-element numeric sequence (got {reserves_5!r})")
    vals = list(reserves_5)
    if len(vals) != 5:
        raise ValueError(f"reserves_5 must have length 5 (got {len(vals)})")
    out = np.array([_as_real_float(v, f"reserves_5[{i}]") for i, v in enumerate(vals)], dtype=np.float64)
    if np.any(out < 0.0):
        raise ValueError(f"reserves_5 values must be nonnegative (got {out.tolist()})")
    out.flags.writeable = False
    return out


def resolve_arm_policies(
    param_grid: Mapping[str, Mapping[str, Any]],
    *,
    reserves_5: np.ndarray = UNMODIFIED_V9_RESERVES,
    arm_policies: Mapping[str, Mapping[str, Any]] | None = None,
) -> tuple[dict[str, FleetPolicy], dict[str, dict[str, Any]]]:
    """Validate and resolve per-arm funded/fleet policies once for scoring, diagnostics, and reservation hashing."""
    for arm in param_grid:
        if arm in RESERVED_BASELINE_ARMS:
            raise ValueError(f"Candidate arm {arm!r} collides with reserved baseline name")
    base_res = _normalize_reserves_5(reserves_5)
    overrides: Mapping[str, Mapping[str, Any]] = {}
    if arm_policies is not None:
        if not isinstance(arm_policies, Mapping):
            raise ValueError("arm_policies must be a mapping of arm -> override dict")
        for arm, cfg in arm_policies.items():
            if arm in RESERVED_BASELINE_ARMS:
                raise ValueError(f"Cannot override reserved baseline {arm!r} in arm_policies")
            if arm not in param_grid:
                raise ValueError(f"Unknown arm {arm!r} in arm_policies (not in param_grid)")
            if not isinstance(cfg, Mapping):
                raise ValueError(f"arm_policies[{arm!r}] must be a mapping")
            unknown = sorted(set(cfg.keys()) - ALLOWED_ARM_POLICY_KEYS)
            if unknown:
                raise ValueError(f"Unsupported arm_policies keys for {arm!r}: {unknown}")
        overrides = arm_policies

    caller_has_fleet = any(bool(set(cfg.keys()) & FLEET_COORD_KEYS) for cfg in overrides.values())
    min_req_lo = float(LUCID.funded.min_request_usd)
    p1_cap = float(LUCID.funded.max_request_caps_usd[0])
    resolved_policies: dict[str, FleetPolicy] = {}
    resolved_dicts: dict[str, dict[str, Any]] = {}
    for arm in param_grid:
        cfg = overrides.get(arm, {})
        r5 = _normalize_reserves_5(cfg["reserves_5"]) if "reserves_5" in cfg else base_res
        min_req = _as_real_float(cfg.get("min_request", min_req_lo), f"arm_policies[{arm!r}].min_request")
        if min_req != -1.0 and not (min_req_lo <= min_req <= p1_cap):
            raise ValueError(
                f"arm_policies[{arm!r}].min_request must be -1.0 or in [{min_req_lo}, {p1_cap}] (got {min_req})"
            )
        cap_p1 = _as_real_float(cfg.get("f_day_cap_p1", _V9.day_cap), f"arm_policies[{arm!r}].f_day_cap_p1")
        cap_rep = _as_real_float(cfg.get("f_day_cap_repeat", _V9.day_cap), f"arm_policies[{arm!r}].f_day_cap_repeat")
        if cap_p1 < 0.0 or cap_rep < 0.0:
            raise ValueError(f"arm_policies[{arm!r}] daily caps must be nonnegative (got {cap_p1}, {cap_rep})")
        r1 = _as_real_float(cfg.get("f_risk1", _V9.risk1), f"arm_policies[{arm!r}].f_risk1")
        r2 = _as_real_float(cfg.get("f_risk2", _V9.risk2), f"arm_policies[{arm!r}].f_risk2")
        if not (0.0 < r1 <= 1.0 and 0.0 < r2 <= 1.0):
            raise ValueError(f"arm_policies[{arm!r}] risk fractions must be in (0, 1] (got {r1}, {r2})")
        cg = _as_bool(cfg.get("canary_gate", _DEFAULT_FLEET_POLICY.canary_gate), f"arm_policies[{arm!r}].canary_gate")
        st = _as_int(cfg.get("stagger", _DEFAULT_FLEET_POLICY.stagger), f"arm_policies[{arm!r}].stagger", minimum=0)
        rc = _as_int(cfg.get("rebuy_cooldown", _DEFAULT_FLEET_POLICY.rebuy_cooldown), f"arm_policies[{arm!r}].rebuy_cooldown", minimum=0)
        faf = _as_int(cfg.get("freeze_after_fails", _DEFAULT_FLEET_POLICY.freeze_after_fails), f"arm_policies[{arm!r}].freeze_after_fails", minimum=1)
        fs = _as_int(cfg.get("freeze_sessions", _DEFAULT_FLEET_POLICY.freeze_sessions), f"arm_policies[{arm!r}].freeze_sessions", minimum=0)
        saf = _as_int(cfg.get("stop_after_fails", _DEFAULT_FLEET_POLICY.stop_after_fails), f"arm_policies[{arm!r}].stop_after_fails", minimum=1)
        sl3 = _as_int(cfg.get("sync_law3_max_pause", _DEFAULT_FLEET_POLICY.sync_law3_max_pause), f"arm_policies[{arm!r}].sync_law3_max_pause", minimum=0)
        if faf > saf:
            raise ValueError(f"arm_policies[{arm!r}].freeze_after_fails ({faf}) must be <= stop_after_fails ({saf})")
        resolved_policies[arm] = lucid_phase1_policy(
            reserves_5=r5,
            min_request=min_req,
            f_day_cap_p1=cap_p1,
            f_day_cap_repeat=cap_rep,
            f_risk1=r1,
            f_risk2=r2,
            canary_gate=cg,
            stagger=st,
            rebuy_cooldown=rc,
            freeze_after_fails=faf,
            freeze_sessions=fs,
            stop_after_fails=saf,
            sync_law3_max_pause=sl3,
        )
        eff_dict: dict[str, Any] = {
            "reserves_5": [float(x) for x in r5],
            "min_request": min_req,
            "f_day_cap_p1": cap_p1,
            "f_day_cap_repeat": cap_rep,
            "f_risk1": r1,
            "f_risk2": r2,
        }
        if caller_has_fleet:
            eff_dict.update({
                "canary_gate": cg,
                "stagger": st,
                "rebuy_cooldown": rc,
                "freeze_after_fails": faf,
                "freeze_sessions": fs,
                "stop_after_fails": saf,
                "sync_law3_max_pause": sl3,
            })
        resolved_dicts[arm] = eff_dict
    return resolved_policies, resolved_dicts


def _normalize_scoring_controls(
    horizon: Any,
    bootstrap_stride: Any,
    outlay_budget: Any,
    *,
    max_outlay: Any = None,
) -> tuple[int, int | None, float]:
    h = _as_int(horizon, "horizon", minimum=1)
    bs: int | None = None
    if bootstrap_stride is not None:
        bs = _as_int(bootstrap_stride, "bootstrap_stride", minimum=1)
        if bs > h:
            raise ValueError(f"bootstrap_stride ({bs}) must be <= horizon ({h})")
    ob = _as_real_float(outlay_budget, "outlay_budget")
    if ob < 0.0:
        raise ValueError(f"outlay_budget must be >= 0 (got {ob})")
    ob = 0.0 if ob == 0.0 else ob
    if max_outlay is not None:
        mo = _as_real_float(max_outlay, "max_outlay")
        if mo <= 0.0:
            raise ValueError(f"max_outlay must be > 0 (got {mo})")
        if ob > mo:
            raise ValueError(f"outlay_budget ({ob}) must be <= max_outlay ({mo})")
    elif ob > 0.0:
        raise ValueError("outlay_budget > 0 requires finite positive max_outlay")
    return h, bs, ob


def _policy_reservation_payload(
    param_grid: Mapping[str, Mapping[str, Any]],
    grid_layout: list[Any],
    mode: str,
    resolved_dicts: Mapping[str, Mapping[str, Any]],
    *,
    eval_mode: str = "same",
    horizon: int = 252,
    bootstrap_stride: int | None = None,
    outlay_budget: float = 0.0,
    max_outlay: float | None = None,
    fixed: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    if eval_mode not in VALID_EVAL_MODES:
        raise ValueError(f"eval_mode must be one of {sorted(VALID_EVAL_MODES)} (got {eval_mode!r})")
    h, bs, ob = _normalize_scoring_controls(horizon, bootstrap_stride, outlay_budget, max_outlay=max_outlay)
    payload: dict[str, Any] = {
        "param_grid": param_grid,
        "grid_layout": grid_layout,
        "mode": mode,
        "arm_policies": resolved_dicts,
    }
    if eval_mode != "same":
        payload["eval_mode"] = eval_mode
    if bs is not None or ob > 0.0:
        payload["horizon"] = h
        if bs is not None:
            payload["bootstrap_stride"] = bs
        if ob > 0.0:
            payload["outlay_budget"] = ob
    if fixed is not None:
        payload["fixed"] = fixed
    return payload


def build_policy_reservation_payload(
    param_grid: Mapping[str, Mapping[str, Any]],
    grid_layout: list[Any],
    mode: str,
    *,
    reserves_5: np.ndarray = UNMODIFIED_V9_RESERVES,
    arm_policies: Mapping[str, Mapping[str, Any]] | None = None,
    eval_mode: str = "same",
    horizon: int = 252,
    bootstrap_stride: int | None = None,
    outlay_budget: float = 0.0,
    max_outlay: float | None = None,
    fixed: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Build the canonical policy-bearing payload hashed into Phase1Registry reservations."""
    if mode not in ("standalone", "composite"):
        raise ValueError("mode must be 'standalone' or 'composite'")
    if eval_mode not in VALID_EVAL_MODES:
        raise ValueError(f"eval_mode must be one of {sorted(VALID_EVAL_MODES)} (got {eval_mode!r})")
    _, resolved_dicts = resolve_arm_policies(param_grid, reserves_5=reserves_5, arm_policies=arm_policies)
    return _policy_reservation_payload(
        param_grid,
        grid_layout,
        mode,
        resolved_dicts,
        eval_mode=eval_mode,
        horizon=horizon,
        bootstrap_stride=bootstrap_stride,
        outlay_budget=outlay_budget,
        max_outlay=max_outlay,
        fixed=fixed,
    )


def assert_truncated_future_causal(
    grid: BarGrid,
    instrument: InstrumentSpec,
    strategy_fn: Callable[[BarGrid, InstrumentSpec, dict], np.ndarray],
    params: dict,
    *,
    probe_day: int,
    probe_m: int,
) -> None:
    """Set all bars strictly after (probe_day, probe_m) to NaN and assert byte-identical prefix."""
    base = normalize_generic_events(strategy_fn(grid, instrument, params), pad_extended=True)
    mutated = deepcopy(grid)
    for bars in (mutated.O, mutated.H, mutated.L, mutated.C, mutated.V):
        bars[probe_day, probe_m + 1:] = np.nan
        bars[probe_day + 1:] = np.nan

    def prefix(ev: np.ndarray) -> np.ndarray:
        if not len(ev):
            return ev
        d, m = ev[:, 0], ev[:, 1]
        return ev[(d < probe_day) | ((d == probe_day) & (m <= probe_m))]

    after = normalize_generic_events(strategy_fn(mutated, instrument, params), pad_extended=True)
    b_pre, a_pre = prefix(base), prefix(after)
    if b_pre.dtype != a_pre.dtype or b_pre.shape != a_pre.shape or b_pre.tobytes() != a_pre.tobytes():
        raise AssertionError(f"Truncated-future NaN look-ahead at day {probe_day}, minute {probe_m}")


def verify_causality_suite(
    grid: BarGrid,
    instrument: InstrumentSpec,
    strategy_fn: Callable[[BarGrid, InstrumentSpec, dict], np.ndarray],
    params: dict,
) -> dict[str, int]:
    """Run >= 5 perturbation probes + truncated-future NaN probes covering first/last/mid/shortened/decision bars."""
    events = normalize_generic_events(strategy_fn(grid, instrument, params))
    nd = len(grid.days)
    if nd < 2:
        raise ValueError("Causality suite requires at least 2 sessions")
    shortened = np.flatnonzero(grid.is_shortened)
    mid_day = int(events[len(events) // 2, 0]) if len(events) else nd // 2
    mid_m = int(events[len(events) // 2, 1]) if len(events) else min(960, int(grid.session_end[mid_day]) // 2)
    probes: list[tuple[int, int]] = [
        (0, min(945, int(grid.session_end[0]) // 2)),
        (nd - 1, min(945, int(grid.session_end[nd - 1]) // 2)),
        (mid_day, max(1, mid_m - 1)),
        (mid_day, mid_m),
        (mid_day, min(int(grid.session_end[mid_day]) - 1, mid_m + 1)),
    ]
    if len(events):
        # Sample decision bars chronologically across the event span AND per distinct (sleeve_id, side)
        # so rare auxiliary sleeves and side-specific rules (e.g., short-only filters) are directly probed across their timeline.
        ordered = events[np.lexsort((events[:, 1], events[:, 0]))]
        for frac in (0.10, 0.25, 0.50, 0.75, 0.90):
            row = ordered[min(len(ordered) - 1, int(len(ordered) * frac))]
            probes.append((int(row[0]), int(row[1])))
        for sid in np.unique(ordered[:, 2]):
            sid_rows = ordered[ordered[:, 2] == sid]
            for side in np.unique(sid_rows[:, 3]):
                sub = sid_rows[sid_rows[:, 3] == side]
                for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
                    row = sub[min(len(sub) - 1, int((len(sub) - 1) * frac))]
                    probes.append((int(row[0]), int(row[1])))
    if len(shortened):
        sd = int(shortened[0])
        probes.append((sd, min(945, int(grid.session_end[sd]) // 2)))
    probes = list(dict.fromkeys(probes))
    for d, m in probes:
        assert_causal_strategy(grid, instrument, strategy_fn, params, probe_day=d, probe_m=m)
        assert_truncated_future_causal(grid, instrument, strategy_fn, params, probe_day=d, probe_m=m)
    return {"perturbation_probes": len(probes), "nan_truncated_probes": len(probes)}


def validate_generic_events(events: np.ndarray, grid: BarGrid, *, max_exit_m: int = MAX_EXIT_M) -> np.ndarray:
    """Validate 7- or 10-column whole-tick generic events with positive stops and 0 < exit_m <= min(1365, session_end)."""
    ev = normalize_generic_events(events)
    nd = len(grid.days)
    for row in ev:
        d, dec, sleeve, side, st, tg, exit_m = map(int, row[:7])
        if not (0 <= d < nd):
            raise ValueError(f"Event day {d} out of range 0..{nd - 1}")
        limit = min(int(grid.session_end[d]), max_exit_m)
        if dec < 1 or dec >= limit:
            raise ValueError(f"Event dec_m={dec} must be in 1..{limit - 1}")
        if sleeve < 1:
            raise ValueError(f"Event sleeve={sleeve} must be >= 1")
        if side not in (-1, 1):
            raise ValueError(f"Event side={side} must be -1 or +1")
        if st < 1:
            raise ValueError(f"Event stop_ticks={st} must be >= 1")
        if tg < 0:
            raise ValueError(f"Event target_ticks={tg} must be >= 0")
        if exit_m <= 0 or exit_m > limit or dec >= exit_m:
            raise ValueError(f"Event exit_m={exit_m} violates dec_m < exit_m <= min({max_exit_m}, session_end={grid.session_end[d]})")
    return ev


def build_phase1_tape(
    grid: BarGrid,
    A: np.ndarray,
    generic_events: np.ndarray | None,
    *,
    mode: str,
    max_exit_m: int = MAX_EXIT_M,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, dict[int, str]]:
    """Build deterministic (eo, E, incumbent_flag, sleeve_names) for incumbent, standalone, or composite modes."""
    if mode not in ("incumbent", "standalone", "composite"):
        raise ValueError(f"Unknown mode {mode!r}")
    rows: list[np.ndarray] = []
    flags: list[np.ndarray] = []
    sleeve_names: dict[int, str] = {}

    ev_gen: np.ndarray | None = None
    if mode in ("standalone", "composite"):
        if generic_events is None:
            raise ValueError(f"mode={mode!r} requires generic_events")
        ev_gen = validate_generic_events(generic_events, grid, max_exit_m=max_exit_m)
    ncols = 10 if (ev_gen is not None and ev_gen.shape[1] == 10) else 7

    if mode in ("incumbent", "composite"):
        _, E_inc = build_events(grid, include_s6=False)
        if len(E_inc):
            if ncols == 10:
                inc_pad = np.empty((len(E_inc), 10), dtype=np.float64)
                inc_pad[:, :7] = E_inc
                inc_pad[:, 7] = 0.0
                inc_pad[:, 8] = 0.0
                inc_pad[:, 9] = float(RISK_SCALE_BPS_BASE)
                rows.append(inc_pad)
            else:
                rows.append(E_inc.astype(np.float64))
            flags.append(np.ones(len(E_inc), dtype=np.int8))
        sleeve_names[2] = "VORB"
        sleeve_names[3] = "VBreak2"

    if ev_gen is not None and len(ev_gen):
        ev_f = ev_gen.astype(np.float64).copy()
        # Offset generic sleeve codes cleanly above incumbent codes (2, 3) in composite mode.
        if mode == "composite":
            ev_f[:, 2] = ev_f[:, 2] + 3
        rows.append(ev_f)
        flags.append(np.zeros(len(ev_f), dtype=np.int8))
        for code in sorted({int(c) for c in ev_f[:, 2]}):
            sleeve_names[code] = f"GEN_{code}"

    if not rows:
        E = np.zeros((0, ncols), dtype=np.float64)
        inc_flag = np.zeros(0, dtype=np.int8)
    else:
        E_all = np.vstack(rows)
        f_all = np.concatenate(flags)
        # Deterministic ordering: (day, dec_m, incumbent-before-generic on tie, sleeve).
        order = np.lexsort((E_all[:, 2], -f_all, E_all[:, 1], E_all[:, 0]))
        E = E_all[order]
        inc_flag = f_all[order]
    eo = np.searchsorted(E[:, 0], np.arange(len(grid.days) + 1)).astype(np.int64)
    return eo, E, inc_flag, sleeve_names


def price_phase1_tape(
    grid: BarGrid,
    A: np.ndarray,
    eo: np.ndarray,
    E: np.ndarray,
    inc_flag: np.ndarray,
    sleeve_names: dict[int, str],
    scenario: dict[str, Any],
    *,
    warmup_end_date: str,
    max_exit_m: int = MAX_EXIT_M,
    eval_incumbent_only: bool = False,
    funded_generic_only: bool = False,
    instrument: InstrumentSpec | None = None,
    max_micros: int | None = None,
    news_flatten_m: np.ndarray | None = None,
) -> tuple[np.ndarray, Any, dict[str, Any]]:
    """Precompute funded paths and eval outcomes for one friction scenario."""
    max_code = max([3, *sleeve_names.keys()])
    friction_mode = scenario.get("friction")
    if friction_mode is None:
        slip_val = float(scenario["slip_ticks"])
        entry_vec = np.full(max_code + 1, slip_val, dtype=np.float64)
        timed_vec = entry_vec
        stop_vec = entry_vec
    elif friction_mode == "measured_1":
        e_arr, t_arr, s_arr = _leg_slip_arrays(studies.MEASURED_1)
        entry_vec = np.zeros(max_code + 1, dtype=np.float64)
        timed_vec = np.zeros(max_code + 1, dtype=np.float64)
        stop_vec = np.zeros(max_code + 1, dtype=np.float64)
        for code, name in sleeve_names.items():
            # Resolve by sleeve name so standalone generic codes 2/3 never collide with VORB/VBreak2;
            # non-VORB generic sleeves use the intraday VBreak2 archive profile as a documented proxy.
            idx = 2 if name == "VORB" else 3
            entry_vec[code] = e_arr[idx]
            timed_vec[code] = t_arr[idx]
            stop_vec[code] = s_arr[idx]
    else:
        raise ValueError(f"unsupported scenario friction mode: {friction_mode!r}")
    zeros_s = np.zeros((len(grid.days), max_code + 1), dtype=np.float64)
    stop_first = bool(scenario.get("stop_first", True))
    rt_fee = float(scenario["rt_fee"])

    execution = dict(instrument=instrument, max_micros=max_micros)

    def _causal_shift(P_src: np.ndarray, row_mask: np.ndarray | None = None) -> np.ndarray:
        if row_mask is None:
            ki = one_micro_trades(E, P_src)
        else:
            ki = np.flatnonzero(row_mask)[one_micro_trades(E[row_mask], P_src[row_mask])]
        if not len(ki):
            return zeros_s
        gains = P_src[ki, 2]
        if instrument is not None:
            gains = np.rint(gains / instrument.tick_size).astype(np.int64)
        h_s, _ = stats.compute_causal_half_edge_shift(
            grid.dates,
            E[ki, 0].astype(np.int64),
            E[ki, 2].astype(np.int64),
            gains,
            warmup_end_date=warmup_end_date,
            sleeve_names=sleeve_names,
            relative=False,
        )
        if instrument is not None:
            h_s = np.rint(h_s) * instrument.tick_size
        shift = np.zeros_like(zeros_s)
        shift[:, :h_s.shape[1]] = h_s
        return shift

    h_shift_funded = zeros_s
    h_shift_eval = zeros_s
    if scenario.get("half_edge") and len(E):
        P_raw = precompute_generic_funded_paths(
            grid.O, grid.H, grid.L, grid.C, grid.session_end, A, eo, E, inc_flag,
            np.zeros(max_code + 1), np.zeros(max_code + 1), np.zeros(max_code + 1),
            zeros_s, False, stop_first, max_exit_m, **execution,
        )
        funded_mask = (inc_flag == 0) if funded_generic_only else None
        if news_flatten_m is None:
            h_shift_funded = _causal_shift(P_raw, funded_mask)
        else:
            funded_raw = precompute_generic_funded_paths(
                grid.O, grid.H, grid.L, grid.C, grid.session_end, A, eo, E, inc_flag,
                entry_vec, timed_vec, stop_vec, zeros_s, False, stop_first, max_exit_m,
                news_flatten_m=news_flatten_m, **execution,
            )
            h_shift_funded = _causal_shift(funded_raw, funded_mask)
        if eval_incumbent_only:
            h_shift_eval = _causal_shift(P_raw, inc_flag != 0)
        elif funded_generic_only or news_flatten_m is not None:
            h_shift_eval = _causal_shift(P_raw, None)
        else:
            h_shift_eval = h_shift_funded

    P = precompute_generic_funded_paths(
        grid.O, grid.H, grid.L, grid.C, grid.session_end, A, eo, E, inc_flag,
        entry_vec, timed_vec, stop_vec, h_shift_funded, False, stop_first, max_exit_m,
        funded_generic_only, news_flatten_m=news_flatten_m, **execution,
    )
    ev = precompute_generic_eval_outcomes(
        grid.O, grid.H, grid.L, grid.C, grid.session_end, A, eo, E, inc_flag,
        entry_vec, timed_vec, stop_vec, h_shift_eval, False, stop_first,
        real_rt_fee=rt_fee, internal_cost_per_micro=2.0, max_exit_m=max_exit_m,
        eval_incumbent_only=eval_incumbent_only, **execution,
    )
    return P, ev, {"n_events": len(E), "n_filled_funded": int((P[:, 0] > 0).sum())}


def _simulate_fleet_matrix(years: np.ndarray, A: np.ndarray, eo: np.ndarray, E: np.ndarray,
                           P: np.ndarray, ev: Any, policy: FleetPolicy, *, simulate=None) -> tuple[np.ndarray, dict[str, Any]]:
    out = (simulate or simulate_fleet_batch)(years.reshape(-1, years.shape[-1]), A, eo, E, P, ev, policy)
    cash = out[:, 0].reshape(years.shape[:2])
    outlay = policy.opening_wallet - out[:, 7]
    row = stats.annual_outcomes(out[:, 0], out[:, 16], out[:, 10], outlay)
    row["mean_per_day"] = float(row["mean"] / years.shape[-1])
    return cash, row


def _yearly_diagnostics(grid: BarGrid, A: np.ndarray, eo: np.ndarray, E: np.ndarray,
                        P: np.ndarray, ev: Any, policy: FleetPolicy, scored_mask: np.ndarray, *, simulate=None) -> dict[str, Any]:
    """Consecutive-year stability, worst-year, leave-one-year-out, and non-overlapping N_years cohorts."""
    dates = np.asarray(grid.dates)
    idx_scored = np.flatnonzero(scored_mask)
    if not len(idx_scored):
        return {"by_year": {}, "worst_year": None, "loyo_min_mean": None, "cohorts": {}}
    years_map: dict[str, np.ndarray] = {}
    for d in idx_scored:
        yr = str(dates[d])[:4]
        years_map.setdefault(yr, [])
        years_map[yr].append(int(d))
    by_year: dict[str, float] = {}
    for yr, seq in sorted(years_map.items()):
        if len(seq) < 20:
            continue
        arr = np.asarray(seq, dtype=np.int64)[None, :]
        out = (simulate or simulate_fleet_batch)(arr, A, eo, E, P, ev, policy)
        by_year[yr] = float(out[0, 0])
    vals = list(by_year.values())
    loyo = {
        yr: float(np.mean([v for k, v in by_year.items() if k != yr]))
        for yr in by_year
        if len(by_year) > 1
    }
    cohorts_cash: list[float] = []
    if len(idx_scored) >= 252:
        starts = np.arange(0, len(idx_scored) - 252 + 1, 252)
        seqs = np.stack([idx_scored[s:s + 252] for s in starts])
        cohorts_cash = [float(x) for x in (simulate or simulate_fleet_batch)(seqs, A, eo, E, P, ev, policy)[:, 0]]
    return {
        "by_year": by_year,
        "positive_years": sum(1 for v in vals if v > 0),
        "total_years": len(vals),
        "worst_year": min(vals) if vals else None,
        "loyo_min_mean": min(loyo.values()) if loyo else None,
        "n_years_cohorts": len(cohorts_cash),
        "cohort_means": cohorts_cash,
        "n_eff_nw": float(stats.effective_sample_size_nw(np.asarray(vals))) if len(vals) >= 2 else float(len(vals)),
    }


def _composite_overlap_diagnostics(inc_events: np.ndarray, gen_events: np.ndarray,
                                   P_inc: np.ndarray, P_gen: np.ndarray) -> dict[str, Any]:
    inc_days = {int(inc_events[i, 0]) for i in range(len(inc_events)) if P_inc[i, 0] > 0}
    gen_days = {int(gen_events[i, 0]) for i in range(len(gen_events)) if P_gen[i, 0] > 0}
    union = inc_days | gen_days
    inter = inc_days & gen_days
    return {
        "incumbent_trade_days": len(inc_days),
        "generic_trade_days": len(gen_days),
        "overlap_days": len(inter),
        "overlap_frac_of_generic": (len(inter) / len(gen_days)) if gen_days else 0.0,
        "jaccard_overlap": (len(inter) / len(union)) if union else 0.0,
    }


def _paired_cell(cash, rows, candidates, horizon, incumbent, *, include_incumbent_vs_zero=False):
    baselines = {}
    cell = {}
    if incumbent:
        baselines["inc"] = cash[incumbent]
        cell[incumbent] = {**rows[incumbent], "delta_vs_inc": 0.0, "delta_vs_zero": rows[incumbent]["mean"]}
    baselines["zero"] = np.zeros_like(cash[next(iter(candidates))])
    cell["no_trade"] = {"mean": 0.0, "mean_per_day": 0.0, "p_ruin": 0.0, "worst5_outlay": 0.0}
    for key, baseline in baselines.items():
        family = (*candidates, incumbent) if key == "zero" and include_incumbent_vs_zero else candidates
        rw = stats.romano_wolf_max_t(np.column_stack([(cash[a] - baseline).mean(axis=1) for a in family]))
        for i, arm in enumerate(family):
            pair = stats.paired_bootstrap_summary(cash[arm], baseline)
            gain = float(pair["expected_delta"])
            cell.setdefault(arm, rows[arm].copy()).update({
                f"delta_vs_{key}": gain, f"delta_vs_{key}_per_day": gain / horizon,
                f"ci90_vs_{key}": pair["ci90_expected_delta"],
                f"adj_lower_vs_{key}": float(rw["lower"][i]), f"p_adj_vs_{key}": float(rw["p_adj"][i]),
            })
    return cell


def _study_verdicts(cells, arms, layout, eras, blocks, stresses, alpha_s, delta_min, max_ruin_prob,
                    max_outlay, outlay_budget, descendant, incumbent, *, require_secondary):
    main = blocks[0]
    baselines = {"inc": incumbent, "zero": "no_trade"} if incumbent else {"zero": "no_trade"}
    gains = {k: {a: min(cells["primary", "base", e, main][a][f"delta_vs_{k}"] for e in eras)
                 for a in arms} for k in baselines}
    grids = [np.array([g.get(a, np.nan) for a in layout.flat]).reshape(layout.shape) for g in gains.values()]

    def judge(arm, world):
        coords = np.argwhere(layout == arm)
        neighbors = len(coords) == 1 and all(stats.adjacent_grid_check(g, tuple(coords[0])) for g in grids)
        decisions, reasons, alpha_reasons = [], [], []
        for key, baseline in baselines.items():
            delta = f"delta_vs_{key}"
            primary, risk, secondary = {}, {}, {}
            stress = {s: {} for s in stresses}
            for era in eras:
                primary[era] = {}
                for L in blocks:
                    row = cells["primary", world if L == main else "base", era, L][arm]
                    primary[era][L] = {"mean": row[delta], "adj_lower": row[f"adj_lower_vs_{key}"],
                                       "upper": row[f"ci90_vs_{key}"][1]}
                base = cells["primary", world, era, main]
                risk[era] = {"cand": base[arm], "base": base[baseline]}
                for s in stresses:
                    row = cells["primary", s, era, main][arm]
                    stress[s][era] = {"net_cash": row["mean"], "delta": row[delta]}
                confirmations = [cells[feed, "base", era, main][arm][delta]
                                 for feed in ("secondary", "primary_overlap") if (feed, "base", era, main) in cells]
                if confirmations:
                    secondary[era] = min(confirmations)
            caps = (dict(budget=outlay_budget) if key == "inc"
                    else dict(max_ruin_prob=max_ruin_prob, max_outlay=max_outlay))
            v, why = stats.evaluate_verdict(
                delta_min, primary, secondary if len(secondary) == len(eras) else None, stress, risk, neighbors,
                eras=eras, blocks=blocks, stresses_list=stresses, require_secondary=require_secondary, **caps,
            )
            if len(secondary) < len(eras):
                why.extend(f"{e}: secondary series disagrees" for e, val in secondary.items() if not val >= 0)
            decisions.append(v)
            reasons.extend(f"[vs_{key}] {x}" for x in why)
        if stats.KEEP in decisions:
            return stats.KEEP, reasons
        for e in eras:
            for L in blocks:
                row = cells["primary", world if L == main else "base", e, L][arm]
                for key in baselines:
                    p = row[f"p_adj_vs_{key}"]
                    if not p <= alpha_s:
                        alpha_reasons.append(f"{e} L={L}: p_adj_vs_{key}={p:.6g} > alpha_s={alpha_s:.6g}")
        if reasons or alpha_reasons or any(v != stats.CHANGE for v in decisions):
            return stats.INSUFFICIENT, reasons + alpha_reasons
        return (stats.CHANGE if descendant else "CHANGE"), []

    verdicts = {}
    for arm in arms:
        v, reasons = judge(arm, "base")
        other, _ = judge(arm, "target_first")
        if v != other:
            reasons.append(f"target_first decision flip ({v} -> {other})")
            v = stats.INSUFFICIENT
        verdicts[arm] = v, reasons

    def rank(arm):
        v = verdicts[arm][0]
        tier = 2 if v.startswith("CHANGE") else (1 if v == stats.INSUFFICIENT else 0)
        return tier, gains["inc" if incumbent else "zero"][arm]

    return max(arms, key=rank), verdicts


def run_phase1_lucid_study(
    study_id: str,
    primary_grid: BarGrid,
    strategy_fn: Callable[[BarGrid, InstrumentSpec, dict], np.ndarray],
    param_grid: dict[str, dict[str, Any]],
    grid_layout: list[Any],
    *,
    study_s: int,
    eras: dict[str, tuple[str, str]],
    warmup_end_date: str,
    ledger_path: str | Path,
    delta_min: float,
    max_ruin_prob: float,
    max_outlay: float,
    mode: str = "composite",
    eval_mode: str = "same",
    secondary_grid: BarGrid | None = None,
    blocks: tuple[int, ...] = (21, 63),
    B: int = 1000,
    horizon: int = 252,
    bootstrap_stride: int | None = None,
    outlay_budget: float = 0.0,
    seed: int = 20261222,
    incumbent_descendant: bool = True,
    reserves_5: np.ndarray = UNMODIFIED_V9_RESERVES,
    arm_policies: Mapping[str, Mapping[str, Any]] | None = None,
    git_sha: str | None = None,
    physics_path: str | Path | None = None,
    allow_small_b_synthetic: bool = False,
    allow_non_decision_unknown: bool = False,
    report_out: str | Path | None = None,
) -> dict[str, Any]:
    """Execute a Phase-1 5-slot LucidPro $50K study with full statistical, stress, and risk decision gates."""
    if mode not in ("standalone", "composite"):
        raise ValueError("mode must be 'standalone' or 'composite'")
    if eval_mode not in VALID_EVAL_MODES:
        raise ValueError(f"eval_mode must be one of {sorted(VALID_EVAL_MODES)} (got {eval_mode!r})")
    if not param_grid or len(param_grid) > 4:
        raise ValueError(f"Phase 1 restricts studies to 1..4 actable candidate arms (got {len(param_grid)})")
    layout_arr = np.asarray(grid_layout, dtype=object)
    if layout_arr.ndim > 2:
        raise ValueError(f"Phase 1 restricts grid_layout to <= 2 monotonic parameters (got ndim={layout_arr.ndim})")
    B = _as_int(B, "B", minimum=2)
    if not allow_small_b_synthetic:
        min_b = min_bootstrap_for_study(study_s)
        if B < min_b:
            raise ValueError(f"Study s={study_s} requires B >= {min_b} (got {B})")
    if not eras or not blocks:
        raise ValueError("Invalid eras, blocks, B, or horizon")
    delta_min = _as_real_float(delta_min, "delta_min")
    max_ruin_prob = _as_real_float(max_ruin_prob, "max_ruin_prob")
    max_outlay = _as_real_float(max_outlay, "max_outlay")
    if delta_min <= 0 or not (0 < max_ruin_prob <= 1) or max_outlay <= 0:
        raise ValueError("Preregistered delta_min, max_ruin_prob, and max_outlay must be positive/valid")
    horizon, bs, ob = _normalize_scoring_controls(
        horizon, bootstrap_stride, outlay_budget, max_outlay=max_outlay
    )
    eff_stride = horizon if bs is None else bs

    base_reserves = _normalize_reserves_5(reserves_5)
    has_caller_policy = arm_policies is not None or not np.array_equal(base_reserves, UNMODIFIED_V9_RESERVES)
    if (mode == "composite" or has_caller_policy or eval_mode == "incumbent_v48") and not incumbent_descendant:
        raise ValueError(
            "Composite, funded/fleet policy, and incumbent_v48 studies require incumbent_descendant=True "
            "(seeding >= 113,231 prior MNQ trials)"
        )
    arm_base_policies, arm_policy_dicts = resolve_arm_policies(
        param_grid, reserves_5=base_reserves, arm_policies=arm_policies
    )
    caller_has_fleet = any(bool(set(cfg.keys()) & FLEET_COORD_KEYS) for cfg in arm_policy_dicts.values())

    grids = {"primary": primary_grid}
    if secondary_grid is not None:
        grids["secondary"] = secondary_grid
    for g in grids.values():
        if max(g.dates) > RESEARCH[0]:
            raise QuarantineError(f"Grid {g.dataset_id} extends into holdout past {RESEARCH[0]}")

    resolved_sha = resolve_code_version(git_sha, allow_non_decision_unknown=allow_non_decision_unknown)
    host_s = os.environ.get("HARNESS_STUDY_S", "").strip()
    if host_s and int(host_s) != int(study_s):
        raise ValueError(f"Caller study_s={study_s} conflicts with host HARNESS_STUDY_S={host_s}")
    host_res_id = os.environ.get("HARNESS_RESERVATION_ID", "").strip()
    if host_res_id:
        reg = Phase1Registry()
        if not reg.path.is_file():
            raise ValueError(f"Host HARNESS_RESERVATION_ID={host_res_id!r} requires readable host registry at {reg.path}")
        info = reg.get_open_reservation(host_res_id)
        if info is None:
            raise ValueError(f"Host HARNESS_RESERVATION_ID={host_res_id!r} is not an open reservation")
        if int(info["study_s"]) != int(study_s):
            raise ValueError(f"Reservation {host_res_id!r} requires study_s={info['study_s']}, got {study_s}")
        if (abs(float(info["delta_min"]) - float(delta_min)) > 1e-9
                or abs(float(info["max_ruin_prob"]) - float(max_ruin_prob)) > 1e-9
                or abs(float(info["max_outlay"]) - float(max_outlay)) > 1e-9):
            raise ValueError(f"Study thresholds disagree with open reservation {host_res_id!r}")
        res_params = info.get("params")
        reserved_arms = res_params.get("arm_policies") if isinstance(res_params, Mapping) else None
        reserved_has_fleet = isinstance(reserved_arms, Mapping) and any(
            isinstance(v, Mapping) and bool(set(v.keys()) & FLEET_COORD_KEYS)
            for v in reserved_arms.values()
        )
        has_reserved_policy = isinstance(res_params, Mapping) and (
            "arm_policies" in res_params or "eval_mode" in res_params
        )
        has_reserved_scoring = isinstance(res_params, Mapping) and any(
            k in res_params for k in ("bootstrap_stride", "outlay_budget", "horizon")
        )
        has_caller_scoring = (bs is not None) or (ob > 0.0)
        is_novel_standalone_scoring = (
            not incumbent_descendant
            and mode == "standalone"
            and eval_mode == "same"
            and not has_caller_policy
            and isinstance(res_params, Mapping)
            and res_params.get("mode") == "standalone"
            and res_params.get("eval_mode", "same") == "same"
            and not reserved_has_fleet
            and reserved_arms == arm_policy_dicts
            and has_reserved_scoring
        )
        if has_reserved_policy and not incumbent_descendant and not is_novel_standalone_scoring:
            raise ValueError(
                "Policy-bearing reservations require incumbent_descendant=True "
                "(seeding >= 113,231 prior MNQ trials)"
            )
        if has_reserved_policy or has_caller_policy or eval_mode != "same" or has_reserved_scoring or has_caller_scoring:
            if caller_has_fleet != reserved_has_fleet:
                raise ValueError(
                    f"Fleet-coordination policy presence disagrees with open reservation {host_res_id!r} params_hash"
                )
            expected_payload = _policy_reservation_payload(
                param_grid,
                grid_layout,
                mode,
                arm_policy_dicts,
                eval_mode=eval_mode,
                horizon=horizon,
                bootstrap_stride=bs,
                outlay_budget=ob,
                max_outlay=max_outlay,
            )
            if isinstance(res_params, Mapping) and "fixed" in res_params:
                expected_payload["fixed"] = res_params["fixed"]
            if params_digest(expected_payload) != info["params_hash"]:
                raise ValueError(
                    f"Resolved policies/eval_mode/scoring controls disagree with open reservation {host_res_id!r} params_hash"
                )

    era_sessions_by_series: dict[str, dict[str, np.ndarray]] = {}
    max_k = 0
    for series, grid in grids.items():
        dates = np.asarray(grid.dates)
        es = {
            era: np.flatnonzero((dates >= max(start, warmup_end_date)) & (dates <= end))
            for era, (start, end) in eras.items()
        }
        for era, idx in es.items():
            if not len(idx):
                raise ValueError(f"Era {era!r} has zero scored sessions in {series}")
            max_k = max(max_k, len(range(0, len(idx), eff_stride)))
        era_sessions_by_series[series] = es
    index_bytes = int(B) * int(max_k) * int(horizon) * 8
    if index_bytes > MAX_BOOTSTRAP_INDEX_BYTES:
        raise ValueError(
            f"Bootstrap index allocation ({index_bytes} bytes for B={B}, K={max_k}, horizon={horizon}, "
            f"stride={eff_stride}) exceeds MAX_BOOTSTRAP_INDEX_BYTES ({MAX_BOOTSTRAP_INDEX_BYTES})"
        )

    alpha_s = alpha_for_study(study_s)
    mnq = load_instrument("MNQ")
    physics = tbbo.read_execution_physics(physics_path)

    # Every candidate arm must pass the causality suite before any real-bar scoring.
    causality_receipts = {
        arm: verify_causality_suite(primary_grid, mnq, strategy_fn, params)
        for arm, params in param_grid.items()
    }

    dataset_id = " + ".join(f"{g.dataset_id} < {g.cutoff_utc or RESEARCH[1]}" for g in grids.values())
    if _sanitize_text(f"{study_id} {dataset_id}") != f"{study_id} {dataset_id}":
        raise ValueError("Refusing to register study containing private identifiers")

    ledger = stats.TrialLedger(path=ledger_path)
    genesis = ledger.seed_prior_trials(prior_trials=PRIOR_MNQ_TRIALS if incumbent_descendant else {})
    required_prior = sum(PRIOR_MNQ_TRIALS.values())
    if incumbent_descendant and int(genesis.get("n_trials", 0)) < required_prior:
        raise ValueError(
            f"Existing ledger {ledger_path} has only {genesis.get('n_trials', 0)} prior trials; "
            f"incumbent_descendant=True requires >= {required_prior}"
        )

    trials: dict[str, str] = {}
    main_block = blocks[0]
    try:
        for arm, params in param_grid.items():
            eff = arm_policy_dicts[arm]
            trials[arm] = ledger.preregister(
                study_id, arm,
                {"params": params, "mode": mode, "eval_mode": eval_mode, "study_s": study_s, "alpha_s": alpha_s, "B": B,
                 "horizon": horizon, "bootstrap_stride": eff_stride, "outlay_budget": ob,
                 "delta_min": delta_min, "max_ruin_prob": max_ruin_prob, "max_outlay": max_outlay,
                 "reserves_5": eff["reserves_5"], "arm_policy": eff, "dual_book_payout_check": True},
                dataset_id, git_sha=resolved_sha,
            )

        cells: dict[tuple[str, str, str, int], dict[str, dict[str, Any]]] = {}
        yearly_diag: dict[str, dict[str, Any]] = {}
        overlap_diag: dict[str, dict[str, Any]] = {}
        incumbent_label = "incumbent_v9"

        for series, grid in grids.items():
            A = compute_yardstick(grid)
            dates = np.asarray(grid.dates)
            era_sessions = era_sessions_by_series[series]

            tapes: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray, dict[int, str]]] = {
                incumbent_label: build_phase1_tape(grid, A, None, mode="incumbent")
            }
            tape_mode = "composite" if eval_mode == "incumbent_v48" else mode
            gen_raw: dict[str, np.ndarray] = {}
            for arm, params in param_grid.items():
                ev_gen = validate_generic_events(strategy_fn(grid, mnq, params), grid)
                gen_raw[arm] = ev_gen
                tapes[arm] = build_phase1_tape(grid, A, ev_gen, mode=tape_mode)

            scenarios_to_run = SCENARIOS if series == "primary" else {"base": SCENARIOS["base"]}
            priced: dict[str, dict[str, tuple[np.ndarray, Any, dict[str, Any]]]] = {k: {} for k in tapes}
            for arm_key, (eo, E, inc_flag, s_names) in tapes.items():
                if mode == "composite" and arm_key != incumbent_label and len(gen_raw[arm_key]) == 0:
                    priced[arm_key] = priced[incumbent_label]
                    continue
                is_cand = arm_key != incumbent_label
                eval_inc_only = is_cand and eval_mode == "incumbent_v48"
                funded_gen_only = is_cand and eval_mode == "incumbent_v48" and mode == "standalone"
                for sc_name, sc in scenarios_to_run.items():
                    priced[arm_key][sc_name] = price_phase1_tape(
                        grid, A, eo, E, inc_flag, s_names, sc,
                        warmup_end_date=warmup_end_date,
                        eval_incumbent_only=eval_inc_only,
                        funded_generic_only=funded_gen_only,
                    )

            if series == "primary":
                scored_mask = (dates >= warmup_end_date) & (dates <= max(e for _, e in eras.values()))
                pol_inc_base = lucid_phase1_policy(reserves_5=UNMODIFIED_V9_RESERVES)
                for arm_key in tapes:
                    eo, E, _, _ = tapes[arm_key]
                    P0, ev0, _ = priced[arm_key]["base"]
                    p_diag = pol_inc_base if arm_key == incumbent_label else arm_base_policies[arm_key]
                    yearly_diag[arm_key] = _yearly_diagnostics(grid, A, eo, E, P0, ev0, p_diag, scored_mask)
                if mode == "composite":
                    _, E_inc, _, _ = tapes[incumbent_label]
                    P_inc, _, _ = priced[incumbent_label]["base"]
                    for arm in param_grid:
                        eo_g, E_g, fl_g, sn_g = build_phase1_tape(grid, A, gen_raw[arm], mode="standalone")
                        P_g, _, _ = price_phase1_tape(grid, A, eo_g, E_g, fl_g, sn_g, SCENARIOS["base"], warmup_end_date=warmup_end_date)
                        overlap_diag[arm] = _composite_overlap_diagnostics(E_inc, E_g, P_inc, P_g)

            cand_keys = list(param_grid.keys())
            for era, indices in era_sessions.items():
                L_list = blocks if series == "primary" else (main_block,)
                for L in L_list:
                    paths = stats.era_bootstrap_paths(
                        len(indices), L, horizon=horizon, stride=eff_stride, B=B, seed=seed
                    )
                    years = indices[paths]
                    del paths
                    for sc_name, sc in scenarios_to_run.items():
                        if L != main_block and sc_name != "base":
                            continue
                        pol_inc = lucid_phase1_policy(
                            reserves_5=UNMODIFIED_V9_RESERVES,
                            eval_fee=sc["eval_fee"],
                            real_rt_fee=sc["rt_fee"],
                        )
                        cash_by_arm: dict[str, np.ndarray] = {}
                        row_by_arm: dict[str, dict[str, Any]] = {}
                        for arm_key in (incumbent_label, *cand_keys):
                            eo, E, _, _ = tapes[arm_key]
                            P, ev, _ = priced[arm_key][sc_name]
                            pol_use = (
                                pol_inc
                                if arm_key == incumbent_label
                                else arm_base_policies[arm_key]._replace(
                                    lucid_eval_fee=float(sc["eval_fee"]),
                                    real_rt_fee=float(sc["rt_fee"]),
                                )
                            )
                            c_mat, r_dict = _simulate_fleet_matrix(years, A, eo, E, P, ev, pol_use)
                            cash_by_arm[arm_key] = c_mat
                            row_by_arm[arm_key] = r_dict

                        cells[(series, sc_name, era, L)] = _paired_cell(
                            cash_by_arm, row_by_arm, cand_keys, horizon, incumbent_label
                        )
                    del years

        era_names = tuple(eras.keys())

        def _get(arm_k: str, era: str, L: int = main_block, world: str = "base", series: str = "primary") -> dict[str, Any]:
            return cells[(series, world, era, L)][arm_k]

        lead, verdicts = _study_verdicts(
            cells, param_grid, layout_arr, era_names, blocks, MANDATORY_STRESSES, alpha_s,
            delta_min, max_ruin_prob, max_outlay, ob, incumbent_descendant, incumbent_label,
            require_secondary=True,
        )
        receipt = None
        for arm in list(trials.keys()):
            v_label = verdicts[arm][0]
            metrics = {}
            for e in era_names:
                metrics[f"{e}/delta_vs_inc_yr"] = _get(arm, e)["delta_vs_inc"]
                metrics[f"{e}/delta_vs_inc_day"] = _get(arm, e)["delta_vs_inc_per_day"]
                metrics[f"{e}/mean_yr"] = _get(arm, e)["mean"]
                metrics[f"{e}/mean_day"] = _get(arm, e)["mean_per_day"]
            receipt = ledger.complete(trials[arm], metrics, v_label)
            del trials[arm]
    except Exception:
        for tid in list(trials.values()):
            ledger.complete(tid, {}, "FAILED", status="FAILED")
        raise

    result = {
        "study_id": study_id,
        "mode": mode,
        "eval_mode": eval_mode,
        "study_s": study_s,
        "alpha_s": alpha_s,
        "B": B,
        "horizon": horizon,
        "bootstrap_stride": eff_stride,
        "outlay_budget": ob,
        "git_sha": resolved_sha,
        "dataset_id": dataset_id,
        "reserves_5": base_reserves.tolist(),
        "arm_policies": arm_policy_dicts,
        "dual_book_payout_check": True,
        "execution_physics_status": physics["status"],
        "execution_physics_slices": tbbo.format_physics_slice_summary(physics),
        "v48_distinct_trades": physics["v48_distinct_trades"],
        "causality": causality_receipts,
        "lead": lead,
        "verdict": verdicts[lead][0],
        "verdicts": {k: {"verdict": v[0], "reasons": v[1]} for k, v in verdicts.items()},
        "yearly_diagnostics": yearly_diag,
        "composite_overlap": overlap_diag,
        "n_trials": receipt["n_trials"] if receipt else 0,
        "ledger_head": ledger.verify_chain(),
        "rows": [
            {"series": s, "scenario": w, "era": e, "L": L, "arm": a, **r}
            for (s, w, e, L), arms in cells.items()
            for a, r in arms.items()
        ],
    }
    if report_out is not None:
        _write_phase1_report(result, Path(report_out))
    return result


def _write_phase1_report(result: dict[str, Any], path: Path) -> None:
    def _fmt_usd(val: float) -> str:
        return f"${val:,.2f}" if val == round(val, 2) else f"${val!r}"

    lines = [
        f"# Phase-1 LucidPro $50K Study Report: {result['study_id']}",
        "",
        f"- **Lead arm:** `{result['lead']}` -> **`{result['verdict']}`**",
        (
            f"- **Mode:** `{result['mode']}` | **Eval mode:** `{result.get('eval_mode', 'same')}` "
            f"| **Study counter:** `s={result['study_s']}` (`alpha_s={result['alpha_s']:.6g}`, `B={result['B']}`, "
            f"`horizon={result['horizon']}`, `stride={result.get('bootstrap_stride', result['horizon'])}`, "
            f"`outlay_budget={_fmt_usd(float(result.get('outlay_budget', 0.0)))}`)"
        ),
        f"- **Provenance:** `{result['git_sha']}` | **Dataset:** `{result['dataset_id']}`",
        f"- **Live calibration (`execution_physics.v1`):** `{result['execution_physics_status']}` ({result['v48_distinct_trades']} verified distinct v48+ fills; {result.get('execution_physics_slices', 'slices unavailable')})",
        "",
        "## Decisions",
        "",
    ]
    for arm, info in result["verdicts"].items():
        reason_str = "; ".join(info["reasons"]) if info["reasons"] else "all gates passed"
        lines.append(f"- `{arm}`: **{info['verdict']}** ({reason_str})")

    lines += [
        "",
        "## Effective Funded Policies",
        "",
        "| Arm | Reserves (P1..P5) | Min Request | P1 Day Cap | Repeat Day Cap | Risk1 | Risk2 |",
        "|---|---|---:|---:|---:|---:|---:|",
        f"| `incumbent_v9` | `{UNMODIFIED_V9_RESERVES.tolist()}` | {_fmt_usd(float(LUCID.funded.min_request_usd))} "
        f"| {_fmt_usd(_V9.day_cap)} | {_fmt_usd(_V9.day_cap)} | {_V9.risk1!r} | {_V9.risk2!r} |",
    ]
    for arm, eff in result.get("arm_policies", {}).items():
        min_req_s = "full-cap (-1)" if eff["min_request"] == -1.0 else _fmt_usd(eff["min_request"])
        cap_p1_s = "off (0)" if eff["f_day_cap_p1"] == 0.0 else _fmt_usd(eff["f_day_cap_p1"])
        cap_rep_s = "off (0)" if eff["f_day_cap_repeat"] == 0.0 else _fmt_usd(eff["f_day_cap_repeat"])
        lines.append(
            f"| `{arm}` | `{eff['reserves_5']}` | {min_req_s} | {cap_p1_s} | {cap_rep_s} "
            f"| {eff['f_risk1']!r} | {eff['f_risk2']!r} |"
        )
    if any(bool(set(eff.keys()) & FLEET_COORD_KEYS) for eff in result.get("arm_policies", {}).values()):
        dp = _DEFAULT_FLEET_POLICY
        lines += [
            "",
            "## Effective Fleet Coordination",
            "",
            "| Arm | Canary Gate | Stagger | Rebuy Cooldown | Freeze Fails | Freeze Sessions | Stop Fails | Sync Law3 Pause |",
            "|---|---|---:|---:|---:|---:|---:|---:|",
            f"| `incumbent_v9` | `{dp.canary_gate}` | {dp.stagger} | {dp.rebuy_cooldown} | {dp.freeze_after_fails} "
            f"| {dp.freeze_sessions} | {dp.stop_after_fails} | {dp.sync_law3_max_pause} |",
        ]
        for arm, eff in result.get("arm_policies", {}).items():
            lines.append(
                f"| `{arm}` | `{eff['canary_gate']}` | {eff['stagger']} | {eff['rebuy_cooldown']} "
                f"| {eff['freeze_after_fails']} | {eff['freeze_sessions']} | {eff['stop_after_fails']} "
                f"| {eff['sync_law3_max_pause']} |"
            )
    def _summary_rows(scenario_name: str) -> list[str]:
        return [
            f"| `{r['arm']}` | {r['era']} | {r['L']} | ${r['mean']:,.2f} | ${r['mean_per_day']:,.2f} "
            f"| ${r['delta_vs_inc']:+,.2f} | ${r['delta_vs_inc_per_day']:+,.2f} "
            f"| {r['p_adj_vs_inc']:.6g} | {r['p_ruin']:.2%} | ${r['worst5_outlay']:,.2f} |"
            for r in result["rows"]
            if r["series"] == "primary" and r["scenario"] == scenario_name and r["arm"] not in ("no_trade", "incumbent_v9")
        ]

    header = [
        "| Arm | Era | Block | Net/Yr | Net/Day | Delta vs Inc/Yr | Delta vs Inc/Day | p_adj vs Inc | Ruin | Worst 5% Outlay |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    lines += [
        "",
        "## Primary Base Summary (5-Slot LucidPro After-Tax Net Owner Payouts)",
        "",
        *header,
        *_summary_rows("base"),
    ]
    measured_lines = _summary_rows("measured_1")
    if measured_lines:
        measured = studies.MEASURED_1
        e_arr, t_arr, s_arr = _leg_slip_arrays(measured)
        lines += [
            "",
            "## Measured Archive Slippage Summary (`measured_1`, Jan–May 2026 pre-holdout archive; non-VORB generic sleeves use VBreak2 intraday proxy)",
            "",
            (
                f"Diagnostic 1-micro archive slippage at `main_block` "
                f"(VORB `{e_arr[2]:.2f} / {t_arr[2]:.2f} / {s_arr[2]:.2f}`, "
                f"VBreak2 & generic proxy `{e_arr[3]:.2f} / {t_arr[3]:.2f} / {s_arr[3]:.2f}` "
                f"entry/timed/stop ticks, `${measured.fee:.2f}` RT fee; 5-month quote window, constant means, "
                "L1 depth extrapolation, does not establish live Gate D calibration)."
            ),
            "",
            *header,
            *measured_lines,
        ]
    lines += ["", f"Ledger head (`n_trials={result['n_trials']}`): `{result['ledger_head']}`", ""]
    text = "\n".join(lines)
    if _sanitize_text(text) != text:
        raise ValueError("Refusing to write report containing private identifiers")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
