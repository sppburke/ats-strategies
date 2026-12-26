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

from . import registry, stats, studies, tbbo
from .data import RESEARCH, BarGrid, QuarantineError
from .fleet_sim import (
    FLEET_COLUMNS,
    FleetPolicy,
    OpposingExposureError,
    TierPricing,
    _generic_cache,
    eval_scale_bps,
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
ROLE_MODES = {"V00": "stock", "V10": "challenger_eval_only", "V01": "incumbent_v48", "V11": "same"}
ROLE_IDS = {mode: role for role, mode in ROLE_MODES.items()}
VALID_EVAL_MODES = frozenset(ROLE_IDS) - {"stock"}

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
    max_fills_per_day: int = 0,
    fill_sleeves: tuple[int, ...] = (),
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
    limits = _fill_limits(max_fills_per_day, fill_sleeves)
    if not limits["fill_sleeves"]:
        del limits["fill_sleeves"]
    return FleetPolicy(
        n_slots=5,
        **limits,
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


def _fill_limits(max_fills_per_day, fill_sleeves):
    cap = _as_int(max_fills_per_day, "max_fills_per_day")
    if not isinstance(fill_sleeves, (tuple, list)):
        raise ValueError("fill_sleeves must contain final numeric sleeve codes")
    scope = tuple(sorted(_as_int(code, "sleeve", minimum=1) for code in fill_sleeves))
    if scope and (not cap or len(scope) != len(set(scope))):
        raise ValueError("Selected sleeves require a positive fill cap and distinct codes")
    return {"max_fills_per_day": cap, "fill_sleeves": scope}


def execution_config(strategy_fn, *, eval_risk_scale_bps: int | None = None):
    """The strategy checksum covers both callbacks and the fixed per-account controls."""
    callback = getattr(strategy_fn, "modify_native_events", None)
    if callback is not None and not callable(callback):
        raise ValueError("modify_native_events must be callable")
    limits = _fill_limits(getattr(strategy_fn, "max_fills_per_day", 0), getattr(strategy_fn, "fill_sleeves", ()))
    config = {"modify_native_events": callback is not None, "max_fills_per_day": limits["max_fills_per_day"],
              "fill_sleeves": list(limits["fill_sleeves"])}
    bound = eval_scale_bps(getattr(strategy_fn, "eval_risk_scale_bps", None))
    requested = eval_scale_bps(eval_risk_scale_bps)
    if bound and requested and requested != bound:
        raise ValueError("eval_risk_scale_bps differs from strategy")
    if bound or requested:
        config["eval_risk_scale_bps"] = bound or requested
    return config


def _priced_roles(eval_mode, stock, challenger):
    evaluation, funded = resolve_roles(eval_mode, stock, challenger)
    if evaluation is stock and evaluation[3].eval_risk_scale_bps:
        raise ValueError("Stock evaluations cannot have an eval_risk_scale_bps override")
    return funded[0], funded[1], funded[2], evaluation[3], funded[4]


def price_roles(grid, A, stock, challenger, scenario, policy, *, eval_mode, strategy_fn,
                warmup_end_date, max_exit_m=MAX_EXIT_M, priced_stock=None,
                eval_risk_scale_bps: int | None = None):
    """Price each source on its own history, then pair the two account replays."""
    if policy.max_fills_per_day or len(policy.fill_sleeves):
        raise ValueError("Role pricing needs an uncapped stock policy. Bind challenger limits to the strategy.")
    config = execution_config(strategy_fn, eval_risk_scale_bps=eval_risk_scale_bps)
    scale, _ = resolve_roles(eval_mode, None, config.get("eval_risk_scale_bps"))
    settings = dict(warmup_end_date=warmup_end_date, max_exit_m=max_exit_m)
    if eval_mode != "same" and priced_stock is None:
        P, ev, _ = price_phase1_tape(grid, A, *stock, scenario, **settings)
        priced_stock = (*stock[:2], P, ev, policy)
    candidate = None
    if eval_mode != "stock":
        limits = dict(max_fills_per_day=config["max_fills_per_day"], fill_sleeves=tuple(config["fill_sleeves"]))
        P, ev, _ = price_phase1_tape(grid, A, *challenger, scenario, **settings, **limits, eval_risk_scale_bps=scale)
        if limits["max_fills_per_day"]:
            policy = policy._replace(**limits)
        candidate = (*challenger[:2], P, ev, policy)
    return _priced_roles(eval_mode, priced_stock, candidate)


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


def resolve_roles(eval_mode: str, stock, challenger) -> tuple:
    """Select evaluation and funded inputs independently of how either tape was built."""
    if eval_mode == "stock":
        return stock, stock
    if eval_mode == "challenger_eval_only":
        return challenger, stock
    if eval_mode == "incumbent_v48":
        return stock, challenger
    if eval_mode == "same":
        return challenger, challenger
    raise ValueError(f"Unknown eval_mode {eval_mode!r}")


def _call_strategy(strategy_fn, grid, params, *args, native=False):
    """Keep shared market data, registered parameters and sizing unchanged across callbacks."""
    # A view can expose a later session through its NumPy base even after slicing.
    inputs = deepcopy(grid)
    for name in ("O", "H", "L", "C", "V", "days", "ref", "session_end", "is_shortened"):
        getattr(inputs, name).flags.writeable = False
    controls = deepcopy(params)
    config = execution_config(strategy_fn)
    callback = strategy_fn.modify_native_events if native else strategy_fn
    result = callback(inputs, *args, controls)
    if params_digest(controls) != params_digest(params):
        raise ValueError("Strategy changed its registered parameters")
    if execution_config(strategy_fn) != config:
        raise ValueError("Strategy changed its registered execution settings")
    return result


def _native_decisions(grid, A, strategy_fn, params, max_exit_m, *, source=None):
    """Return pristine signals and a decision for every native key, including drops."""
    eo, E = build_events(grid, include_s6=False) if source is None else source
    yard, eo, E = A.copy(), eo.copy(), E.copy()
    for arr in (yard, eo, E):
        arr.flags.writeable = False
    changes = _call_strategy(strategy_fn, grid, params, yard, eo, E, native=True)
    if not isinstance(changes, Mapping):
        raise ValueError("modify_native_events must return a mapping keyed by (day, dec_m, sleeve, side)")

    # Match generic probe width. Columns 4:7 are explicit overrides, 7 is keep,
    # 8 is unused and 9 is risk scale. Column 6 of the actual signal remains raw risk.
    decisions = np.zeros((len(E), 10), dtype=np.int64)
    decisions[:, :4] = E[:, :4]
    decisions[:, 4:7] = -1
    decisions[:, 7] = 1
    decisions[:, 9] = RISK_SCALE_BPS_BASE
    index = {tuple(row[:4]): i for i, row in enumerate(decisions)}
    for key, change in changes.items():
        if key not in index or any(isinstance(x, (bool, np.bool_)) for x in key):
            raise ValueError(f"Unknown native event key {key!r}")
        if not isinstance(change, Mapping) or set(change) - {
            "keep", "stop_ticks", "target_ticks", "exit_m", "risk_scale_bps",
        }:
            raise ValueError(f"Invalid native decision for {key!r}")
        row = decisions[index[key]]
        row[7] = _as_bool(change.get("keep", True), "keep")
        if not row[7] and len(change) != 1:
            raise ValueError("Dropped native events cannot have execution overrides")
        for col, name in enumerate(("stop_ticks", "target_ticks", "exit_m"), start=4):
            if name in change:
                row[col] = _as_int(change[name], name, minimum=1)
        if row[6] != -1 and not row[1] < row[6] < min(max_exit_m, grid.session_end[row[0]]):
            raise ValueError("Native exit_m must follow dec_m and allow a next-open exit before the hard cap")
        scale = _as_int(change.get("risk_scale_bps", RISK_SCALE_BPS_BASE), "risk_scale_bps", minimum=1)
        if scale > RISK_SCALE_BPS_BASE:
            raise ValueError(f"risk_scale_bps must be <= {RISK_SCALE_BPS_BASE}")
        row[9] = scale
    return E, decisions


def _causal_decisions(grid, instrument, strategy_fn, params, *, source=None):
    generic = normalize_generic_events(_call_strategy(strategy_fn, grid, params, instrument), pad_extended=True)
    if getattr(strategy_fn, "modify_native_events", None) is None:
        return generic
    _, native = _native_decisions(grid, compute_yardstick(grid), strategy_fn, params, MAX_EXIT_M, source=source)
    # Probe native and generic sleeve/side groups separately even when their codes coincide.
    native[:, 2] *= -1
    return np.vstack((generic, native))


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
    base = _causal_decisions(grid, instrument, strategy_fn, params)
    mutated = deepcopy(grid)
    for bars in (mutated.O, mutated.H, mutated.L, mutated.C, mutated.V):
        bars[probe_day, probe_m + 1:] = np.nan
        bars[probe_day + 1:] = np.nan

    def prefix(ev: np.ndarray) -> np.ndarray:
        if not len(ev):
            return ev
        d, m = ev[:, 0], ev[:, 1]
        return ev[(d < probe_day) | ((d == probe_day) & (m <= probe_m))]

    after = _causal_decisions(mutated, instrument, strategy_fn, params)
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
    events = _causal_decisions(grid, instrument, strategy_fn, params)

    def decisions(g, inst, settings):
        if np.shares_memory(g.C, grid.C):
            return events
        return _causal_decisions(g, inst, strategy_fn, settings)

    if getattr(strategy_fn, "modify_native_events", None) is not None:
        if not np.array_equal(events, _causal_decisions(grid, instrument, strategy_fn, params)):
            raise AssertionError("Non-deterministic native strategy decisions")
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

        def sample(group):
            if len(group):
                for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
                    row = group[int((len(group) - 1) * frac)]
                    probes.append((int(row[0]), int(row[1])))

        for sid in np.unique(ordered[:, 2]):
            sid_rows = ordered[ordered[:, 2] == sid]
            for side in np.unique(sid_rows[:, 3]):
                sub = sid_rows[sid_rows[:, 3] == side]
                sample(sub)
                if sid < 0:
                    # Rare drops and overrides must be sampled even among many unchanged decisions.
                    sample(sub[sub[:, 7] == 0])
                    changed = (sub[:, 4:7] != -1).any(axis=1) | (sub[:, 9] != RISK_SCALE_BPS_BASE)
                    sample(sub[changed])
    if len(shortened):
        sd = int(shortened[0])
        probes.append((sd, min(945, int(grid.session_end[sd]) // 2)))
    probes = list(dict.fromkeys(probes))
    for d, m in probes:
        assert_causal_strategy(grid, instrument, decisions, params, probe_day=d, probe_m=m)
        assert_truncated_future_causal(grid, instrument, decisions, params, probe_day=d, probe_m=m)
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
    ev_gen = None
    if mode in ("standalone", "composite"):
        if generic_events is None:
            raise ValueError(f"mode={mode!r} requires generic_events")
        ev_gen = validate_generic_events(generic_events, grid, max_exit_m=max_exit_m)
    native = build_events(grid, include_s6=False)[1] if mode != "standalone" else None
    return _assemble_tape(len(grid.days), native, ev_gen)


def _assemble_tape(n_days: int, native: np.ndarray | None, generic: np.ndarray | None,
                   decisions: np.ndarray | None = None) -> tuple:
    if decisions is not None:
        keep = decisions[:, 7] != 0
        native, decisions = native[keep], decisions[keep]
    n_native = 0 if native is None else len(native)
    n_generic = 0 if generic is None else len(generic)
    width = 13 if decisions is not None else (7 if generic is None else generic.shape[1])
    E = np.zeros((n_native + n_generic, width), dtype=np.float64)
    flags = np.zeros(len(E), dtype=np.int8)
    names = {}
    if width >= 10:
        E[:, 9] = RISK_SCALE_BPS_BASE
    if native is not None:
        E[:n_native, :7] = native
        flags[:n_native] = 1
        names = {2: "VORB", 3: "VBreak2"}
    if decisions is not None:
        E[:, 10:] = -1
        E[:n_native, 9] = decisions[:, 9]
        E[:n_native, 10:] = decisions[:, 4:7]
    if generic is not None:
        E[n_native:, :generic.shape[1]] = generic
        if native is not None:
            E[n_native:, 2] += 3
        for code in np.unique(E[n_native:, 2].astype(int)):
            names[int(code)] = f"GEN_{code}"

    # Native before generic on ties, preserving input order within a sleeve.
    order = np.lexsort((E[:, 2], -flags, E[:, 1], E[:, 0]))
    E = E[order]
    eo = np.searchsorted(E[:, 0], np.arange(n_days + 1)).astype(np.int64)
    return eo, E, flags[order], names


def build_challenger_tape(
    grid: BarGrid, A: np.ndarray, strategy_fn: Callable, params: dict, *,
    mode: str, instrument: InstrumentSpec, delay: bool = False, max_exit_m: int = MAX_EXIT_M,
) -> tuple[tuple, int]:
    """Build a complete challenger and count preserved entries for the symmetric delay comparison.

    A composite strategy may attach modify_native_events(grid, A, eo_inc, E_inc, params).
    Omitted native keys are kept unchanged. Generic additions always incur the requested delay.
    """
    if mode not in ("standalone", "composite"):
        raise ValueError("mode must be 'standalone' or 'composite'")
    modify = getattr(strategy_fn, "modify_native_events", None)
    if modify is not None and mode != "composite":
        raise ValueError("modify_native_events requires composite mode")
    generic = validate_generic_events(_call_strategy(strategy_fn, grid, params, instrument), grid, max_exit_m=max_exit_m)
    preserved = 0
    if delay:
        from . import private_exam

        if mode == "standalone":
            _, stock = build_events(grid, include_s6=False)
            generic, preserved = private_exam.shift_new_events_entry_delay(generic, stock)
        else:
            generic = private_exam.shift_events_entry_delay(generic)
    if modify is None:
        native = build_events(grid, include_s6=False)[1] if mode == "composite" else None
        return _assemble_tape(len(grid.days), native, generic), preserved
    native, decisions = _native_decisions(grid, A, strategy_fn, params, max_exit_m)
    return _assemble_tape(len(grid.days), native, generic, decisions), int(decisions[:, 7].sum())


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
    max_fills_per_day: int = 0,
    fill_sleeves: tuple[int, ...] = (),
    eval_risk_scale_bps: int | None = None,
) -> tuple[np.ndarray | TierPricing, Any, dict[str, Any]]:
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

    execution = dict(instrument=instrument, max_micros=scenario.get("max_units_per_slot", max_micros))

    def _causal_shift(P_src: np.ndarray, row_mask: np.ndarray | None = None) -> np.ndarray:
        limits = dict(max_fills_per_day=max_fills_per_day, fill_sleeves=fill_sleeves)
        if row_mask is None:
            ki = one_micro_trades(E, P_src, **limits)
        else:
            ki = np.flatnonzero(row_mask)[one_micro_trades(E[row_mask], P_src[row_mask], **limits)]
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

    if "tier_ticks" in scenario:
        # A fresh account's result and a funded exit both depend on siblings'
        # eligible sizes. Cache only the next opens and causal half-edge shifts.
        if eval_incumbent_only or funded_generic_only or news_flatten_m is not None:
            raise ValueError("Tier pricing requires separate Phase-1 role tapes")
        ev = _generic_cache(
            grid.O, grid.H, grid.L, grid.C, grid.session_end, A, eo, E, inc_flag,
            np.zeros_like(entry_vec), timed_vec, stop_vec, h_shift_eval, False, stop_first, max_exit_m,
            instrument, execution["max_micros"], None, real_rt_fee=rt_fee,
            max_fills_per_day=max_fills_per_day, fill_sleeves=fill_sleeves,
            eval_risk_scale_bps=eval_risk_scale_bps,
        )
        ticks = np.asarray(scenario["tier_ticks"])
        if (ticks.shape != (4,) or ticks.dtype.kind not in "iu" or (ticks < -1).any() or ticks[3] < 0):
            raise ValueError("Expected three entry tiers and one pooled exit charge in whole ticks")
        return TierPricing(ev, ticks), ev, {"n_events": len(E)}

    P = precompute_generic_funded_paths(
        grid.O, grid.H, grid.L, grid.C, grid.session_end, A, eo, E, inc_flag,
        entry_vec, timed_vec, stop_vec, h_shift_funded, False, stop_first, max_exit_m,
        funded_generic_only, news_flatten_m=news_flatten_m, **execution,
    )
    ev = precompute_generic_eval_outcomes(
        grid.O, grid.H, grid.L, grid.C, grid.session_end, A, eo, E, inc_flag,
        entry_vec, timed_vec, stop_vec, h_shift_eval, False, stop_first,
        real_rt_fee=rt_fee, internal_cost_per_micro=2.0, max_exit_m=max_exit_m,
        eval_incumbent_only=eval_incumbent_only, max_fills_per_day=max_fills_per_day,
        fill_sleeves=fill_sleeves, eval_risk_scale_bps=eval_risk_scale_bps, **execution,
    )
    return P, ev, {"n_events": len(E), "n_filled_funded": int((P[:, 0] > 0).sum())}


def _simulate_fleet_matrix(years: np.ndarray, A: np.ndarray, eo: np.ndarray, E: np.ndarray,
                           P: np.ndarray, ev: Any, policy: FleetPolicy, *, simulate=None) -> tuple[np.ndarray, dict[str, Any]]:
    horizon = years.shape[-1]
    out = _simulate_paths(years.reshape(-1, horizon), A, eo, E, P, ev, policy, simulate=simulate)
    columns = dict(zip(FLEET_COLUMNS, out.T))
    # Cached paired cash must not retain the full result matrix.
    cash = columns["net_after_tax_cash"].reshape(years.shape[:2]).copy()
    payouts = columns["payout_count"]
    ruined = columns["ruined"] > 0
    settled = columns["total_net_payouts_settled"] > 0
    passes = columns["eval_passes"].sum()
    resolved = passes + columns["eval_fails"].sum()
    row = {
        **stats.annual_outcomes(columns["net_after_tax_cash"], payouts, columns["ruined"],
                                policy.opening_wallet - columns["min_wallet"]),
        **{name: float(values.mean()) for name, values in columns.items()},
        "pass_rate": float(passes / resolved) if resolved else None,
        "passes_per_slot_year": float(passes * stats.HORIZON / (len(out) * horizon * policy.n_slots)),
        "p_ruin_before_first_approval": float(np.mean(ruined & (payouts == 0))),
        "p_ruin_after_first_approval": float(np.mean(ruined & (payouts > 0))),
        "p_zero_bank_settlements": float(np.mean(~settled)),
        "p_ruin_without_bank_settlement": float(np.mean(ruined & ~settled)),
        "p_ruin_with_bank_settlement": float(np.mean(ruined & settled)),
    }
    row["mean_per_day"] = float(row["mean"] / horizon)
    return cash, row


def _simulate_paths(paths, *tables, simulate=None):
    if simulate is not None:
        return simulate(paths, *tables)
    return simulate_fleet_batch(paths, *tables, check_hedging=True)


def _chronological_paths(grid: BarGrid, start: str, end: str, max_starts: int = 21) -> np.ndarray:
    """Consecutive, equal-length starts within one scoring window."""
    dates = np.asarray(grid.dates)
    idx = np.flatnonzero((dates >= start) & (dates <= end))
    if not len(idx):
        return np.empty((0, 0), dtype=np.int64)
    n = min(max_starts, max(1, len(idx) // 4))
    return np.stack([idx[i:i + len(idx) - n + 1] for i in range(n)])


def _percentiles(cash):
    levels = (5, 25, 50, 75, 95)
    return dict(zip((f"p{q:02d}" for q in levels), np.percentile(cash, levels).tolist())) if len(cash) else {}


def _dispersion(cash):
    if not len(cash):
        return {}
    return {"mean": float(cash.mean()), "std": float(cash.std()),
            "min": float(cash.min()), "max": float(cash.max()), **_percentiles(cash)}


def _paired_chronological(grid: BarGrid, A: np.ndarray, challenger, stock, start: str, end: str,
                          *, max_starts: int = 21, rolling: bool = False) -> dict[str, Any]:
    """Paired fleet cash by start. Overlapping windows measure dispersion only."""
    def paired(paths):
        cand = _simulate_paths(paths, A, *challenger)[:, 0] if len(paths) else np.empty(0)
        try:
            inc = _simulate_paths(paths, A, *stock)[:, 0] if len(paths) else np.empty(0)
        except OpposingExposureError as exc:
            raise ValueError("Opposing cross-account exposure in the stock baseline") from exc
        return {"cand": cand, "incumbent": inc, "delta": cand - inc}

    paths = _chronological_paths(grid, start, end, max_starts)
    outcomes = paired(paths)
    means = {k: float(v.mean()) if len(v) else 0.0 for k, v in outcomes.items()}
    # Preserve the historical difference of the two means used by admission.
    means["delta"] = means["cand"] - means["incumbent"]
    report = {
        **means,
        "starts": [
            {"start_date": grid.dates[path[0]], "end_date": grid.dates[path[-1]],
             **{k: float(v[i]) for k, v in outcomes.items()}}
            for i, path in enumerate(paths)
        ],
        "percentiles": {k: _percentiles(v) for k, v in outcomes.items()},
    }
    if rolling:
        sessions = np.arange(paths[0, 0], paths[-1, -1] + 1) if len(paths) else np.empty(0, dtype=np.int64)
        years = studies.chronological_years(sessions)
        report["rolling_252"] = {"count": len(years), **{k: _dispersion(v) for k, v in paired(years).items()}}
    return report


def _yearly_diagnostics(grid: BarGrid, A: np.ndarray, eo: np.ndarray, E: np.ndarray,
                        P: np.ndarray, ev: Any, policy: FleetPolicy, scored_mask: np.ndarray, *, simulate=None) -> dict[str, Any]:
    """Consecutive-year stability, worst-year, leave-one-year-out, and non-overlapping N_years cohorts."""
    dates = np.asarray(grid.dates)
    idx_scored = np.flatnonzero(scored_mask)
    if not len(idx_scored):
        return {"by_year": {}, "worst_year": None, "loyo_min_mean": None, "cohorts": {}, "rolling_252": {"count": 0}}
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
        out = _simulate_paths(arr, A, eo, E, P, ev, policy, simulate=simulate)
        by_year[yr] = float(out[0, 0])
    vals = list(by_year.values())
    loyo = {
        yr: float(np.mean([v for k, v in by_year.items() if k != yr]))
        for yr in by_year
        if len(by_year) > 1
    }
    seqs = studies.chronological_years(idx_scored)
    rolling = _simulate_paths(seqs, A, eo, E, P, ev, policy, simulate=simulate)[:, 0] if len(seqs) else np.empty(0)
    cohorts_cash = rolling[::stats.HORIZON].tolist()
    return {
        "by_year": by_year,
        "positive_years": sum(1 for v in vals if v > 0),
        "total_years": len(vals),
        "worst_year": min(vals) if vals else None,
        "loyo_min_mean": min(loyo.values()) if loyo else None,
        "n_years_cohorts": len(cohorts_cash),
        "cohort_means": cohorts_cash,
        "rolling_252": {"count": len(rolling), **_dispersion(rolling)},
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


def _locked_phase1_design(
    param_grid, grid_layout, mode, *, pack_dir, registration_sha256, receipt_sha256, exam_sha256, harness_revision,
    mechanism_key, delta_min, max_ruin_prob, max_outlay, eval_mode="same", eras=None,
    warmup_end_date="2020-01-01", blocks=stats.BLOCKS, B=1000, seed=20261222,
    horizon=stats.HORIZON, bootstrap_stride=None, outlay_budget=0.0, eval_risk_scale_bps: int | None = None,
):
    """Reconstruct the design without executing pack code or opening private exam records."""
    import hashlib
    import json
    from datetime import date
    from . import phase1_frontier, private_exam, prop_bridge

    pack = Path(pack_dir)
    if hashlib.sha256((pack / "REGISTRATION.sha256").read_bytes()).hexdigest() != registration_sha256:
        raise ValueError("Registration digest differs from pre-exam pin")
    manifest = private_exam.verify_registration_manifest(pack)
    raw = (pack / "DEV_ADMISSION_RECEIPT.json").read_bytes()
    if manifest["DEV_ADMISSION_RECEIPT.json"] != receipt_sha256 or hashlib.sha256(raw).hexdigest() != receipt_sha256:
        raise ValueError("Development receipt differs from pre-exam pin")
    receipt = json.loads(raw)
    bound = eval_scale_bps(receipt["execution_config"].get("eval_risk_scale_bps"))
    if eval_risk_scale_bps is not None and eval_scale_bps(eval_risk_scale_bps) != bound:
        raise ValueError("eval_risk_scale_bps differs from frozen development admission")
    if receipt["code_version"] != harness_revision:
        raise ValueError("Harness revision differs from frozen development admission")
    if (receipt["pack"] != pack.name or receipt["strategy_sha256"] != manifest["strategy.py"]
            or receipt["mode"] != mode or receipt["eval_mode"] != eval_mode or eval_mode not in VALID_EVAL_MODES
            or receipt["mechanism"] != phase1_frontier._key(mechanism_key)
            or params_digest(receipt["param_grid"]) != params_digest(param_grid)
            or receipt["solvency_all_ok"] is not True or receipt["zero_cross_account_hedging"] is not True):
        raise ValueError("Study differs from frozen development admission")
    rows = phase1_frontier._ledger(pack)
    frozen = receipt["ledger"]
    ledger = phase1_frontier._snapshot(rows)
    if (ledger["open"] or frozen["open"]
            or phase1_frontier._snapshot(rows[:frozen["rows"]])["head"] != frozen["head"]):
        raise ValueError("Missing frozen development ledger or open trials")
    family = registry.discovery_family(receipt.get("settings", {}).get("hypothesis_family", registry.MNQ_FAMILY))
    registry.check_prior_trials(family, ledger["prior_trials"])
    if len(param_grid) == 1:
        stats.verify_dev_plateau_evidence(pack, receipt)

    bounds = prop_bridge.INDEX_ERAS if eras is None else eras
    if (params_digest(bounds) != params_digest(prop_bridge.INDEX_ERAS)
            or date.fromisoformat(warmup_end_date).isoformat() != warmup_end_date
            or warmup_end_date > min(a for a, _ in bounds.values())
            or tuple(blocks) != stats.BLOCKS or horizon != stats.HORIZON):
        raise ValueError("Registered studies require both complete eras, both blocks and a 252-session horizon")
    design = prop_bridge.build_prop_reservation_payload(
        param_grid, grid_layout, mode, phase="phase1", firm="lucid", symbol="MNQ",
        mechanism_key=mechanism_key, delta_min=delta_min, max_ruin_prob=max_ruin_prob, max_outlay=max_outlay,
        B=B, seed=seed, eras=bounds, blocks=blocks, horizon=horizon,
        bootstrap_stride=horizon if bootstrap_stride is None else bootstrap_stride, outlay_budget=outlay_budget,
        required_minutes=(1095, 1096, 1290, 1291),
    )
    if family != registry.MNQ_FAMILY:
        if mode != "standalone" or eval_mode != "same":
            raise ValueError("Independent discovery requires a standalone strategy")
        design["discovery_family"] = family
    design.update(
        cost_scenarios=deepcopy(SCENARIOS), warmup_end_date=warmup_end_date, pack_id=pack.name,
        registration_sha256=registration_sha256, receipt_sha256=receipt_sha256, exam_sha256=exam_sha256,
        harness_revision=harness_revision,
        strategy_sha256=receipt["strategy_sha256"], execution_config=receipt["execution_config"],
        plateau_sha256=params_digest(receipt["plateau_evidence"]),
        eval_mode=eval_mode, role=ROLE_IDS[eval_mode], runner="harness.lucid_bridge.run_phase1_lucid_study",
    )
    return design


def build_phase1_reservation_payload(
    param_grid, grid_layout, mode="composite", *, pack_dir, registration_sha256, receipt_sha256,
    reservation_hashes=None, **settings,
):
    """Host-only builder for --study-script registered, after the private batch has been graded."""
    from . import private_exam

    pins = dict(registration_sha256=registration_sha256, receipt_sha256=receipt_sha256)
    exam = private_exam.verify_exam_pass(pack_dir, **pins, arms=param_grid, reservation_hashes=reservation_hashes)
    return _locked_phase1_design(
        param_grid, grid_layout, mode, pack_dir=pack_dir, **pins, exam_sha256=exam,
        harness_revision=studies.code_version(harness_only=True), **settings,
    )


def _registered_settings(pack, design):
    return dict(
        pack_dir=pack, **{k: design[k] for k in (
            "registration_sha256", "receipt_sha256", "mechanism_key", "warmup_end_date", "eval_mode",
            "blocks", "B", "seed", "horizon", "bootstrap_stride", "outlay_budget",
        )},
        **{k: design["arms"][k] for k in ("param_grid", "grid_layout", "mode")},
        **design["thresholds"], eras=design["era_bounds"],
    )


def verify_phase1_dispatch(pack, design, *, reservation_hashes=None):
    """Recheck the private grade and locked design on the host before allocating a study number."""
    if not isinstance(design, dict) or design.get("runner") != "harness.lucid_bridge.run_phase1_lucid_study":
        raise ValueError("Expected a registered Phase-1 design in --params-json")
    expected = build_phase1_reservation_payload(**_registered_settings(pack, design), reservation_hashes=reservation_hashes)
    if params_digest(expected) != params_digest(design):
        raise ValueError("Host design differs from the registered Phase-1 inputs")


def run_registered_phase1():
    """Sweep entry point. The host owns the command and the worker sees only the reserved design."""
    pack = Path("packs") / os.environ["HARNESS_WORKER_PACK"]
    reservation = os.environ["HARNESS_RESERVATION_ID"]
    info = Phase1Registry().get_open_reservation(reservation)
    if not info:
        raise ValueError("Expected an open Phase-1 reservation")
    return run_phase1_lucid_study(
        reservation, None, None, **_registered_settings(pack, info["params"]),
        study_s=int(os.environ["HARNESS_STUDY_S"]), ledger_path=pack / "ledger/trials.jsonl",
        report_out=pack / "reports/study_report.md",
    )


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
                    max_outlay, outlay_budget, descendant, incumbent, *, require_secondary, locked_design=None):
    main = blocks[0]
    baselines = {"inc": incumbent, "zero": "no_trade"} if incumbent else {"zero": "no_trade"}
    gains = {k: {a: min(cells["primary", "base", e, main][a][f"delta_vs_{k}"] for e in eras)
                 for a in arms} for k in baselines}
    grids = [np.array([g.get(a, np.nan) for a in layout.flat]).reshape(layout.shape) for g in gains.values()]

    def judge(arm, world):
        coords = np.argwhere(layout == arm)
        if locked_design and len(arms) == 1:
            neighbors = layout.size == len(coords) == 1 and bool(locked_design["plateau_sha256"])
        else:
            neighbors = len(coords) == 1 and all(stats.adjacent_grid_check(g, tuple(coords[0])) for g in grids)
        decisions, reasons, alpha_reasons = [], [], []
        if locked_design:
            for (feed, scenario, era, L), group in cells.items():
                if scenario not in (*stresses, world) and (feed != "secondary" or scenario != "base"):
                    continue
                row = dict(group[arm], incumbent_p_ruin=group[incumbent]["p_ruin"])
                if (not phase1_ruin_ok(row, scenario) or (scenario == "base" and row["p_ruin"] != 0)
                        or not phase1_outlay_ok(row)):
                    return stats.KEEP, [f"{feed} {scenario} {era} L={L}: fails Phase-1 solvency limits"]
        for key, baseline in baselines.items():
            delta = f"delta_vs_{key}"
            primary, secondary = {}, {}
            risk = {L: {} for L in (blocks if locked_design else (main,))}
            stress = {s: {} for s in stresses}
            for era in eras:
                primary[era] = {}
                for L in blocks:
                    row = cells["primary", world if locked_design or L == main else "base", era, L][arm]
                    primary[era][L] = {"mean": row[delta], "adj_lower": row[f"adj_lower_vs_{key}"],
                                       "upper": row[f"ci90_vs_{key}"][1]}
                for L in risk:
                    base = cells["primary", world, era, L]
                    risk[L][era] = {"cand": base[arm], "base": base[baseline]}
                for s in stresses:
                    row = cells["primary", s, era, main][arm]
                    stress[s][era] = {"net_cash": row["mean"], "delta": row[delta]}
                confirmations = [cells[feed, "base", era, main][arm][delta]
                                 for feed in ("secondary", "primary_overlap") if (feed, "base", era, main) in cells]
                if confirmations:
                    secondary[era] = min(confirmations)
            caps = (dict(budget=outlay_budget) if key == "inc"
                    else dict(max_ruin_prob=max_ruin_prob, max_outlay=max_outlay))
            for L, block_risk in risk.items():
                v, why = stats.evaluate_verdict(
                    delta_min, primary, secondary if len(secondary) == len(eras) else None, stress, block_risk, neighbors,
                    eras=eras, blocks=(L,) if locked_design else blocks, stresses_list=stresses,
                    require_secondary=require_secondary, **caps,
                )
                if len(secondary) < len(eras):
                    why.extend(f"{e}: secondary series disagrees" for e, val in secondary.items() if not val >= 0)
                decisions.append(v)
                label = f"vs_{key} L={L}" if locked_design else f"vs_{key}"
                reasons.extend(f"[{label}] {x}" for x in why)
        if stats.KEEP in decisions:
            return stats.KEEP, reasons
        for e in eras:
            for L in blocks:
                row = cells["primary", world if locked_design or L == main else "base", e, L][arm]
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


def _registered_strategy(pack, design):
    from . import private_exam

    mode, eval_mode = design["arms"]["mode"], design["eval_mode"]
    param_grid = design["arms"]["param_grid"]
    module = private_exam.load_strategy_bytes(pack, design["strategy_sha256"])
    strategy_fn = module.generate_events
    if (module.MODE != mode or module.EVAL_MODE != eval_mode
            or any(module.PARAM_GRID.get(a) != p for a, p in param_grid.items())
            or execution_config(strategy_fn) != design["execution_config"]):
        raise ValueError("Registered strategy differs from the frozen execution settings")
    return strategy_fn


def _registered_grids(design):
    from . import prop_bridge

    grids = prop_bridge._load_grids(design)
    if grids.keys() != design["feeds"].keys():
        raise ValueError("Expected both registered feeds")
    for feed, grid in grids.items():
        if grid.symbol != "MNQ" or grid.price_adjustment != ("unadjusted" if feed == "primary" else "back_adjusted"):
            raise ValueError(f"Unexpected registered feed {feed}")
        grids[feed] = prop_bridge.screen_sessions(
            grid, max_exit_m=MAX_EXIT_M, required_minutes=design["required_minutes"],
        )
    return grids


def _study_sessions(grids, eras, warmup_end_date, blocks, B, horizon, eff_stride):
    era_sessions_by_series: dict[str, dict[str, np.ndarray]] = {}
    max_k = 0
    for series, grid in grids.items():
        if max(grid.dates) > RESEARCH[0]:
            raise QuarantineError(f"Grid {grid.dataset_id} extends into holdout past {RESEARCH[0]}")
        dates = np.asarray(grid.dates)
        es = {
            era: np.flatnonzero((dates >= max(start, warmup_end_date)) & (dates <= end))
            for era, (start, end) in eras.items()
        }
        for era, idx in es.items():
            if len(idx) < (max(blocks) if series == "primary" else blocks[0]):
                raise ValueError(f"Era {era!r} has insufficient scored sessions in {series}")
            max_k = max(max_k, len(range(0, len(idx), eff_stride)))
        era_sessions_by_series[series] = es
    index_bytes = int(B) * int(max_k) * int(horizon) * 8
    if index_bytes > MAX_BOOTSTRAP_INDEX_BYTES:
        raise ValueError(
            f"Bootstrap index allocation ({index_bytes} bytes for B={B}, K={max_k}, horizon={horizon}, "
            f"stride={eff_stride}) exceeds MAX_BOOTSTRAP_INDEX_BYTES ({MAX_BOOTSTRAP_INDEX_BYTES})"
        )
    return era_sessions_by_series


def _score_phase1_cells(grids, era_sessions_by_series, mnq, strategy_fn, param_grid, mode, eval_mode,
                        arm_base_policies, warmup_end_date, blocks, B, horizon, eff_stride, seed, costs,
                        *, design, params_hash, eval_risk_scale_bps=None):
    cells: dict[tuple[str, str, str, int], dict[str, dict[str, Any]]] = {}
    yearly_diag: dict[str, dict[str, Any]] = {}
    overlap_diag: dict[str, dict[str, Any]] = {}
    incumbent_label = "incumbent_v9"
    main_block = blocks[0]
    locked = design is not None

    for series, grid in grids.items():
        A = compute_yardstick(grid)
        dates = np.asarray(grid.dates)
        era_sessions = era_sessions_by_series[series]

        stock = build_phase1_tape(grid, A, None, mode="incumbent")
        challengers = {
            arm: build_challenger_tape(grid, A, strategy_fn, params, mode=mode, instrument=mnq)[0]
            for arm, params in param_grid.items()
        }
        if locked and (params_digest(design) != params_hash
                       or execution_config(strategy_fn) != design["execution_config"]):
            raise ValueError("Strategy changed its registered parameters or execution settings")
        scenarios = costs if series == "primary" else {"base": costs["base"]}
        for name, scenario in scenarios.items():
            fees = dict(lucid_eval_fee=scenario["eval_fee"], real_rt_fee=scenario["rt_fee"])
            incumbent = price_roles(
                grid, A, stock, None, scenario, lucid_phase1_policy()._replace(**fees),
                eval_mode="stock", strategy_fn=None, warmup_end_date=warmup_end_date,
            )
            priced = {incumbent_label: incumbent}
            for arm, tape in challengers.items():
                priced[arm] = price_roles(
                    grid, A, stock, tape, scenario, arm_base_policies[arm]._replace(**fees),
                    eval_mode=eval_mode, strategy_fn=strategy_fn, warmup_end_date=warmup_end_date,
                    priced_stock=incumbent, eval_risk_scale_bps=eval_risk_scale_bps,
                )
            if series == "primary" and name == "base" and "tier_ticks" not in scenario:
                scored = np.isin(np.arange(len(dates)), np.concatenate(list(era_sessions.values())))
                for arm, args in priced.items():
                    yearly_diag[arm] = _yearly_diagnostics(grid, A, *args, scored)
                if mode == "composite":
                    for arm, (_, events, flags, _) in challengers.items():
                        generic = events[flags == 0, :10]
                        generic_tape = _assemble_tape(len(dates), None, generic)
                        paths, _, _ = price_phase1_tape(
                            grid, A, *generic_tape, scenario, warmup_end_date=warmup_end_date,
                        )
                        overlap_diag[arm] = _composite_overlap_diagnostics(stock[1], generic, incumbent[2], paths)

            both = series == "primary" and (name == "base" or (locked and name == "target_first"))
            for era, indices in era_sessions.items():
                for L in blocks if both else (main_block,):
                    years = indices[stats.era_bootstrap_paths(
                        len(indices), L, horizon=horizon, stride=eff_stride, B=B, seed=seed,
                    )]
                    cash, rows = {}, {}
                    for arm, args in priced.items():
                        cash[arm], rows[arm] = _simulate_fleet_matrix(years, A, *args)
                    cells[series, name, era, L] = _paired_cell(
                        cash, rows, param_grid, horizon, incumbent_label,
                    )
                    del years
    return cells, yearly_diag, overlap_diag


def deployment_cost_scenarios(profile, *, max_units_per_slot):
    """Apply measured costs or the registered independent stress, never both cost tracks."""
    cap = _as_int(max_units_per_slot, "max_units_per_slot", minimum=1)
    if cap > LUCID.eval.max_micros:
        raise ValueError("Deployment exceeds the Phase-1 contract limit")
    entry = profile["entry_ticks"]
    tiers = [entry.get(key, -1) for key in ("1-5", "6-19", "20-40")]
    costs = {}
    for name in ("base", *MANDATORY_STRESSES, "target_first"):
        row = dict(SCENARIOS[name], max_units_per_slot=cap)
        if name != "all_in_3.30":
            row["rt_fee"] = profile["rt_fee"]
        if name in ("all_in_3.30", "track2_2tick", "track2_4tick"):
            # Fixed track-2 costs use the usual stop/timed-only exit schedule.
            ticks = [int(row["slip_ticks"]) if v >= 0 else -1 for v in tiers] + [0]
        else:
            ticks = [*tiers, profile["exit_ticks"]]
        costs[name] = dict(row, tier_ticks=ticks)
    return costs


def score_deployment_costs(pack, design, arm, profile, *, study_s, B, max_units_per_slot):
    """Replay only the approved arm and its controls inside the caller's registered trial."""
    if _as_int(B, "B", minimum=2) < min_bootstrap_for_study(study_s):
        raise ValueError("Insufficient deployment bootstrap count")
    params_hash = params_digest(design)
    costs = deployment_cost_scenarios(profile, max_units_per_slot=max_units_per_slot)
    strategy_fn = _registered_strategy(pack, design)
    grids = _registered_grids(design)
    eras, blocks = design["era_bounds"], design["blocks"]
    warmup, horizon, stride = design["warmup_end_date"], design["horizon"], design["bootstrap_stride"]
    sessions = _study_sessions(grids, eras, warmup, blocks, B, horizon, stride)
    arms = {arm: design["arms"]["param_grid"][arm]}
    cells, _, _ = _score_phase1_cells(
        grids, sessions, load_instrument("MNQ"), strategy_fn, arms, design["arms"]["mode"],
        design["eval_mode"], {arm: lucid_phase1_policy()}, warmup, blocks, B, horizon, stride, design["seed"],
        costs, design=design, params_hash=params_hash,
    )
    alpha = alpha_for_study(study_s)
    _, verdicts = _study_verdicts(
        cells, arms, np.asarray([arm]), tuple(eras), blocks, MANDATORY_STRESSES, alpha,
        **design["thresholds"], outlay_budget=design["outlay_budget"], descendant=True,
        incumbent="incumbent_v9", require_secondary=True, locked_design=design,
    )
    verdict, reasons = verdicts[arm]
    return dict(
        verdict=verdict, reasons=reasons, alpha_s=alpha, zero_cross_account_hedging=True,
        primary_base=[dict(arm=arm, era=e, L=L, **cells["primary", "base", e, L][arm])
                      for e in eras for L in blocks],
        rows=[dict(series=s, scenario=w, era=e, L=L, arm=a, **row)
              for (s, w, e, L), group in cells.items() for a, row in group.items()],
    )


def run_phase1_lucid_study(
    study_id: str,
    primary_grid: BarGrid | None,
    strategy_fn: Callable[[BarGrid, InstrumentSpec, dict], np.ndarray] | None,
    param_grid: dict[str, dict[str, Any]],
    grid_layout: list[Any],
    *,
    study_s: int,
    eras: dict[str, tuple[str, str]] | None = None,
    warmup_end_date: str = "2020-01-01",
    ledger_path: str | Path,
    delta_min: float,
    max_ruin_prob: float,
    max_outlay: float,
    mode: str = "composite",
    eval_mode: str = "same",
    eval_risk_scale_bps: int | None = None,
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
    pack_dir: str | Path | None = None,
    registration_sha256: str | None = None,
    receipt_sha256: str | None = None,
    mechanism_key: str | None = None,
) -> dict[str, Any]:
    """Pass None for both the grid and the callback to score an exam-locked reservation."""
    from . import prop_bridge

    locked = primary_grid is None or any(x is not None for x in (pack_dir, registration_sha256, receipt_sha256, mechanism_key))
    if locked:
        if (primary_grid is not None or secondary_grid is not None or strategy_fn is not None
                or not all((pack_dir, registration_sha256, receipt_sha256, mechanism_key))
                or allow_small_b_synthetic or allow_non_decision_unknown or not incumbent_descendant):
            raise ValueError("Registered scoring requires host-bound feeds, locked code and decision controls")
        if eras is None:
            eras = prop_bridge.INDEX_ERAS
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
    if (mode == "composite" or has_caller_policy or eval_mode != "same") and not incumbent_descendant:
        raise ValueError(
            "Composite, funded/fleet policy, and incumbent_v48 studies require incumbent_descendant=True "
            "(seeding >= 113,231 prior MNQ trials)"
        )
    arm_base_policies, arm_policy_dicts = resolve_arm_policies(
        param_grid, reserves_5=base_reserves, arm_policies=arm_policies
    )
    caller_has_fleet = any(bool(set(cfg.keys()) & FLEET_COORD_KEYS) for cfg in arm_policy_dicts.values())

    resolved_sha = resolve_code_version(git_sha, allow_non_decision_unknown=allow_non_decision_unknown)
    host_s = os.environ.get("HARNESS_STUDY_S", "").strip()
    if host_s and int(host_s) != int(study_s):
        raise ValueError(f"Caller study_s={study_s} conflicts with host HARNESS_STUDY_S={host_s}")
    host_res_id = os.environ.get("HARNESS_RESERVATION_ID", "").strip()
    design = None
    provenance = {}
    if locked and not host_res_id:
        raise ValueError("Registered scoring requires an open host reservation")
    if host_res_id:
        reg = Phase1Registry()
        if not reg.path.is_file():
            raise ValueError(f"Host HARNESS_RESERVATION_ID={host_res_id!r} requires readable host registry at {reg.path}")
        info = reg.get_open_reservation(host_res_id)
        if info is None:
            raise ValueError(f"Host HARNESS_RESERVATION_ID={host_res_id!r} is not an open reservation")
    if locked:
        import hashlib

        pack = Path(pack_dir)
        if (has_caller_policy or info["pack_id"] != pack.name
                or os.getenv("HARNESS_WORKER_PACK", pack.name) != pack.name
                or info.get("pack_ledger_path") != str((pack / "ledger/trials.jsonl").resolve())
                or not info["params"].get("exam_sha256")):
            raise ValueError("Expected a locked Phase-1 reservation with the fixed policy and pack ledger")
        design = _locked_phase1_design(
            param_grid, grid_layout, mode, pack_dir=pack, registration_sha256=registration_sha256,
            receipt_sha256=receipt_sha256, exam_sha256=info["params"]["exam_sha256"],
            harness_revision=os.environ.get("HARNESS_REVISION") or studies.code_version(harness_only=True),
            mechanism_key=mechanism_key, eval_mode=eval_mode, eras=eras, warmup_end_date=warmup_end_date,
            delta_min=delta_min, max_ruin_prob=max_ruin_prob, max_outlay=max_outlay, B=B, seed=seed,
            horizon=horizon, blocks=blocks, bootstrap_stride=bs, outlay_budget=ob,
            eval_risk_scale_bps=eval_risk_scale_bps,
        )
        info = prop_bridge._verify_reservation(design, study_s, resolved_sha, ledger_path)
        registry.check_prior_trials(registry.MNQ_FAMILY, info["prior_trials_total"])
        strategy_fn = _registered_strategy(pack, design)
        provenance = dict(design=design, reservation_id=host_res_id, params_hash=info["params_hash"],
                          prior_trials_total=info["prior_trials_total"],
                          dataset_hashes=info["dataset_hashes"], quote_hashes=info.get("quote_hashes", {}),
                          pack_ledger_path_sha256=hashlib.sha256(info["pack_ledger_path"].encode()).hexdigest())
        grids = _registered_grids(design)
    else:
        grids = {"primary": primary_grid}
        if secondary_grid is not None:
            grids["secondary"] = secondary_grid
    config = execution_config(strategy_fn, eval_risk_scale_bps=eval_risk_scale_bps)
    if not locked and "eval_risk_scale_bps" in config:
        provenance["execution_config"] = config
    if host_res_id and not locked:
        if int(info["study_s"]) != int(study_s):
            raise ValueError(f"Reservation {host_res_id!r} requires study_s={info['study_s']}, got {study_s}")
        if (abs(float(info["delta_min"]) - float(delta_min)) > 1e-9
                or abs(float(info["max_ruin_prob"]) - float(max_ruin_prob)) > 1e-9
                or abs(float(info["max_outlay"]) - float(max_outlay)) > 1e-9):
            raise ValueError(f"Study thresholds disagree with open reservation {host_res_id!r}")
        res_params = info.get("params")
        if isinstance(res_params, Mapping) and "phase" in res_params:
            raise ValueError("A host-bound reservation cannot use caller-supplied feeds or callbacks")
        if eval_mode == "challenger_eval_only" or config != execution_config(None):
            raise ValueError("New roles and execution controls require a locked Phase-1 reservation")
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

    era_sessions_by_series = _study_sessions(grids, eras, warmup_end_date, blocks, B, horizon, eff_stride)
    alpha_s = alpha_for_study(study_s)
    mnq = load_instrument("MNQ")
    physics = tbbo.read_execution_physics(physics_path)

    # Every candidate arm must pass the causality suite before any real-bar scoring.
    causality_receipts = {}
    for series, grid in grids.items():
        causality_receipts[series] = {
            arm: verify_causality_suite(grid, mnq, strategy_fn, params) for arm, params in param_grid.items()
        }
        if locked and grid.price_adjustment == "back_adjusted":
            from dataclasses import replace

            shifted = replace(grid, **{k: getattr(grid, k) + 12347 * mnq.tick_size for k in ("O", "H", "L", "C")})
            # The incumbent itself uses price ratios. Probe both callbacks on the same native opportunities.
            source = build_events(grid, include_s6=False)
            for params in param_grid.values():
                if not np.array_equal(_causal_decisions(grid, mnq, strategy_fn, params, source=source),
                                      _causal_decisions(shifted, mnq, strategy_fn, params, source=source)):
                    raise ValueError("Back-adjusted decisions depend on absolute price levels")
    if locked and params_digest(design) != info["params_hash"]:
        raise ValueError("Strategy changed its registered parameters")

    dataset_id = " + ".join(f"{g.dataset_id} < {g.cutoff_utc or RESEARCH[1]}" for g in grids.values())
    if _sanitize_text(f"{study_id} {dataset_id}") != f"{study_id} {dataset_id}":
        raise ValueError("Refusing to register study containing private identifiers")

    ledger = stats.TrialLedger(path=ledger_path)
    # Registered studies spend incumbent alpha even when the pinned discovery ledger started at zero.
    family = (design or {}).get("discovery_family", registry.MNQ_FAMILY)
    prior = PRIOR_MNQ_TRIALS if incumbent_descendant and family == registry.MNQ_FAMILY else {}
    genesis = ledger.seed_prior_trials(prior_trials=prior)
    if incumbent_descendant:
        registry.check_prior_trials(family, genesis["n_trials"])

    trials: dict[str, str] = {}
    main_block = blocks[0]
    try:
        for arm, params in param_grid.items():
            eff = arm_policy_dicts[arm]
            trials[arm] = ledger.preregister(
                study_id, arm,
                {**provenance, "params": params, "mode": mode, "eval_mode": eval_mode, "study_s": study_s, "alpha_s": alpha_s, "B": B,
                 "horizon": horizon, "bootstrap_stride": eff_stride, "outlay_budget": ob,
                 "delta_min": delta_min, "max_ruin_prob": max_ruin_prob, "max_outlay": max_outlay,
                 "reserves_5": eff["reserves_5"], "arm_policy": eff, "dual_book_payout_check": True},
                dataset_id, git_sha=resolved_sha,
            )

        cells, yearly_diag, overlap_diag = _score_phase1_cells(
            grids, era_sessions_by_series, mnq, strategy_fn, param_grid, mode, eval_mode, arm_base_policies,
            warmup_end_date, blocks, B, horizon, eff_stride, seed, SCENARIOS, design=design,
            params_hash=info["params_hash"] if locked else None,
            eval_risk_scale_bps=config.get("eval_risk_scale_bps"),
        )
        era_names = tuple(eras.keys())

        lead, verdicts = _study_verdicts(
            cells, param_grid, layout_arr, era_names, blocks, MANDATORY_STRESSES, alpha_s,
            delta_min, max_ruin_prob, max_outlay, ob, incumbent_descendant, "incumbent_v9",
            require_secondary=True, locked_design=design,
        )
        primary_base = [
            dict(arm=arm, era=era, L=L, **cells["primary", "base", era, L][arm])
            for arm in param_grid for era in era_names for L in blocks
        ]
        receipt = None
        for arm in list(trials.keys()):
            v_label = verdicts[arm][0]
            metrics = {"primary_base": [r for r in primary_base if r["arm"] == arm],
                       "zero_cross_account_hedging": True, "reasons": verdicts[arm][1]}
            for e in era_names:
                row = cells["primary", "base", e, main_block][arm]
                metrics[f"{e}/delta_vs_inc_yr"] = row["delta_vs_inc"]
                metrics[f"{e}/delta_vs_inc_day"] = row["delta_vs_inc_per_day"]
                metrics[f"{e}/mean_yr"] = row["mean"]
                metrics[f"{e}/mean_day"] = row["mean_per_day"]
            receipt = ledger.complete(trials[arm], metrics, v_label)
            del trials[arm]
    except Exception:
        for tid in list(trials.values()):
            ledger.complete(tid, {}, "FAILED", status="FAILED")
        raise

    result = {
        **provenance,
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
        "causality": causality_receipts["primary"],
        "feed_causality": causality_receipts,
        "zero_cross_account_hedging": True,
        "primary_base": primary_base,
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

    scale = result.get("design", result).get("execution_config", {}).get("eval_risk_scale_bps")
    if scale is not None:
        applied, _ = resolve_roles(result["eval_mode"], "stock sizing", f"{scale} basis points")
        lines += ["", f"Registered `eval_risk_scale_bps={scale}`. Evaluation uses {applied}."]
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
    if "design" in result:
        import json

        fields = ("design", "reservation_id", "params_hash", "dataset_hashes", "quote_hashes", "pack_ledger_path_sha256",
                  "git_sha", "study_s", "alpha_s", "prior_trials_total", "zero_cross_account_hedging", "primary_base")
        lines += [
            "", "## Registration and unrounded comparisons", "", "```json",
            json.dumps({k: result[k] for k in fields}, sort_keys=True, indent=2, allow_nan=False), "```",
        ]
    lines += ["", f"Ledger head (`n_trials={result['n_trials']}`): `{result['ledger_head']}`", ""]
    text = "\n".join(lines)
    if _sanitize_text(text) != text:
        raise ValueError("Refusing to write report containing private identifiers")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
