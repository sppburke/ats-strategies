"""Contractual futures accounts and bank-settled owner cash on a shared session clock.

Use the sim_core grid and event layout (day, decision, type, side, stop ticks,
target ticks, ...). Prepare both tables once in historical order for a friction
scenario. Pass (session_seq, A, eo, E, paths, evals, policy) to simulate_fleet_path
or a B x 252 index matrix in place of session_seq to simulate_fleet_batch.
Shorter sequences are useful for inspecting individual transitions.
"""

import json
from dataclasses import dataclass, replace
from math import floor, isfinite
from pathlib import Path
from typing import NamedTuple

import numpy as np
from numba import njit, prange

from .instruments import InstrumentSpec, load_instrument, round_trip_fee, to_ticks
from .sim_core import (
    POINT, TICK, _V9, _V48, _bracket_exit, _eval_size, _funded_size,
    _native_ticks, _ratchet,
)

_MNQ = load_instrument("MNQ")
_to_ticks = njit(cache=True)(to_ticks)


@dataclass(frozen=True)
class EvalSpec:
    fee_usd: float
    fee_promo_sensitivity_usd: float
    pass_profit_usd: float
    bot_target_usd: float
    trailing_dd_usd: float
    floor_lock_usd: float
    max_micros: int
    verified_rt_fee_usd: float
    inactivity_calendar_days: int
    inactivity_min_pnl_usd: float


@dataclass(frozen=True)
class FundedSpec:
    buffer_usd: float
    trailing_dd_usd: float
    floor_lock_usd: float
    consistency_max_best_day_frac: float
    min_cycle_profit_usd: float
    min_request_usd: float
    max_request_caps_usd: tuple[float, ...]
    trader_split: float
    max_payouts: int
    qualifying_days_default: int
    qualifying_days_sensitivity: int
    qualifying_day_min_net_usd: float
    settlement_lag_sessions: int
    payout_downtime_sessions_default: int
    payout_downtime_sessions_sensitivity: int
    inactivity_calendar_days: int
    inactivity_min_pnl_usd: float
    post_payout5_close_slot: bool
    live_terminal_value_usd: float
    sibling_closure_on_payout5_default: bool
    sync_law3_max_pause_sessions: int
    post_payout5_reentry_cooldown_sensitivity_sessions: int


@dataclass(frozen=True)
class FirmSpec:
    schema_version: str
    effective_date: str
    firm: str
    product: str
    option: str
    provisional_fee: bool
    provisional_post_payout5_reentry: bool
    eval: EvalSpec
    funded: FundedSpec


_FIRMS = Path(__file__).resolve().parents[2] / "configs" / "firms"
_FILES = {"lucid": "lucidpro_50k_dll_off.json", "boxcar": "boxcarprime_50k.json"}


def load_firm_spec(firm: str | Path) -> FirmSpec:
    """Load a V1 firm by short name, JSON filename or path."""
    path = Path(_FILES.get(str(firm), firm))
    if path.name not in _FILES.values():
        raise ValueError("Unknown V1 firm")
    if path.parent == Path("."):
        path = _FIRMS / path
    data = json.loads(path.read_text(encoding="utf-8"))
    data["eval"] = EvalSpec(**data["eval"])
    funded = data["funded"]
    funded["max_request_caps_usd"] = tuple(funded["max_request_caps_usd"])
    data["funded"] = FundedSpec(**funded)
    spec = FirmSpec(**data)
    if (spec.option != "DLL_OFF" or _FILES.get(spec.firm) != path.name
            or spec.funded.max_payouts != 5 or len(spec.funded.max_request_caps_usd) != 5):
        raise ValueError("Expected a five-payout DLL_OFF contract")
    return spec


_LUCID = load_firm_spec("lucid")
_BOXCAR = load_firm_spec("boxcar")
_EV, _FU = _LUCID.eval, _LUCID.funded
if (replace(_EV, fee_usd=_BOXCAR.eval.fee_usd,
            fee_promo_sensitivity_usd=_BOXCAR.eval.fee_promo_sensitivity_usd) != _BOXCAR.eval
        or _FU != _BOXCAR.funded or _EV.trailing_dd_usd != _FU.trailing_dd_usd
        or _EV.floor_lock_usd != _FU.floor_lock_usd
        or _EV.inactivity_min_pnl_usd != _FU.inactivity_min_pnl_usd):
    raise ValueError("V1 requires shared funded, drawdown and inactivity rules")

# Numba constants for the common contract. Fees and all firm state are separate.
_DD, _LOCK = _FU.trailing_dd_usd, _FU.floor_lock_usd
_AIM, _PASS, _MAX_N = _EV.bot_target_usd, _EV.pass_profit_usd, _EV.max_micros
_BUFFER, _CAPS, _SPLIT = _FU.buffer_usd, _FU.max_request_caps_usd, _FU.trader_split
_CONSISTENCY, _CYCLE_MIN = _FU.consistency_max_best_day_frac, _FU.min_cycle_profit_usd
_REQUEST_MIN, _QUAL_MIN = _FU.min_request_usd, _FU.qualifying_day_min_net_usd
_ACTIVE_MIN = _FU.inactivity_min_pnl_usd
_REENTRY = _FU.post_payout5_reentry_cooldown_sensitivity_sessions
_RESERVES = np.array([2000., 2000., 2000., 2000., 0.])
_RESERVES.flags.writeable = False
_ALL_SLEEVES = np.empty(0, np.int64)
_ALL_SLEEVES.flags.writeable = False


class FleetPolicy(NamedTuple):
    """Funded controls. A zero daily fill limit is unlimited, an empty scope covers all sleeves."""

    n_slots: int = 1
    reserves_5: np.ndarray = _RESERVES
    min_request: float = _REQUEST_MIN
    qualifying_days_req: int = _FU.qualifying_days_default
    payout_downtime_sessions: int = _FU.payout_downtime_sessions_default
    post_p5_close_firm: bool = _FU.post_payout5_close_slot
    sibling_closure_on_p5: bool = _FU.sibling_closure_on_payout5_default
    sync_law3_max_pause: int = _FU.sync_law3_max_pause_sessions
    f_min1_cap_frac: float = _V9.min1_cap_frac
    stuck_room_mode: int = 0
    stuck_room_fixed: float = _V9.stuck_room
    stuck_room_mult: float = 5.0
    real_rt_fee: float = _EV.verified_rt_fee_usd
    internal_cost_per_micro: float = 2.0
    lucid_eval_fee: float = _EV.fee_usd
    boxcar_eval_fee: float = _BOXCAR.eval.fee_usd
    opening_wallet: float = -1.0
    vps_monthly_usd: float = 50.0
    tax_rate: float = 0.39
    tax_deduct_fees: bool = True
    settlement_lag: int = _FU.settlement_lag_sessions
    canary_gate: bool = True
    stagger: int = 3
    rebuy_cooldown: int = 3
    freeze_after_fails: int = 2
    freeze_sessions: int = 5
    stop_after_fails: int = 3
    inactivity_sessions: int = 21
    start_funded: bool = False
    dual_book_payout_check: bool = False
    f_day_cap_p1: float = _V9.day_cap
    f_day_cap_repeat: float = _V9.day_cap
    f_risk1: float = _V9.risk1
    f_risk2: float = _V9.risk2
    max_fills_per_day: int = 0
    fill_sleeves: tuple[int, ...] | np.ndarray = _ALL_SLEEVES


PATH_COLUMNS = ("stop_pts", "exit_bar", "raw_pts_per_micro", "exit_reason",
                "entry_fill_px", "exit_fill_px")


@njit(cache=True)
def _check_slip(ticks):
    if ticks.shape != (4,) or not np.all(np.isfinite(ticks)) or np.any(ticks < 0):
        raise ValueError("Expected four nonnegative slippage values")


@njit(cache=True)
def _check_inputs(O, H, L, C, end, A, eo, E, entry, timed, stop, shifts):
    nd = len(A)
    if (O.shape != H.shape or O.shape != L.shape or O.shape != C.shape
            or O.shape[0] != nd or len(end) != nd or np.any(end >= O.shape[1])
            or len(eo) != nd + 1 or eo[0] != 0 or eo[-1] != len(E)
            or np.any(eo[1:] < eo[:-1]) or E.shape[1] < 6):
        raise ValueError("Inconsistent bars, session ends or event offsets")
    _check_slip(entry)
    _check_slip(timed)
    _check_slip(stop)
    if shifts.shape != (nd, 4) or not np.all(np.isfinite(shifts)) or np.any(shifts < 0):
        raise ValueError("Expected causal nonnegative entry shifts by day and type")


@njit(cache=True)
def _next_open(O, end, d, m):
    if 0 <= m < end and isfinite(O[d, m]):
        for bar in range(m + 1, end + 1):
            if isfinite(O[d, bar]):
                return bar
    return -1


@njit(cache=True)
def _entry(O, end, d, event, slip, shift, incumbent=True, tick_size=TICK, whole_ticks=False):
    m, typ, side = int(event[1]), int(event[2]), int(event[3])
    if incumbent and not ((typ == 2 and 945 <= m + 1 < 1050) or (typ == 3 and 1110 <= m + 1 < 1275)):
        return -1, 0.0, 0.0
    bar = _next_open(O, end, d, m)
    if bar < 0:
        return -1, 0.0, 0.0
    o = O[d, bar]
    if whole_ticks:
        anchor_ticks = _to_ticks(o, tick_size) + side * int(slip[typ])
        shift_ticks = _to_ticks(shift[d, typ], tick_size, True)
        return bar, (anchor_ticks + side * shift_ticks) * tick_size, anchor_ticks * tick_size
    # Preserve the exact fractional fill expression so zero-shift and legacy prices stay ULP-identical.
    fill_px = o + side * (shift[d, typ] + slip[typ] * tick_size)
    anchor_px = o + side * slip[typ] * tick_size
    return bar, fill_px, anchor_px


@njit(cache=True)
def _native_bracket(event, typ, side):
    # VBreak2 derives fixed brackets from the direction regardless of the raw row.
    ns, nt = _native_ticks(typ, side, event[4], event[5])
    st = event[10] if len(event) == 13 and event[10] > 0 else ns
    tg = event[11] if len(event) == 13 and event[11] > 0 else nt
    return st, tg, st != ns or tg != nt


@njit(cache=True)
def _eval_target_px(anchor, entry, side, tg, native_target, tick):
    """Dynamic evaluation target from shifted entry, clamped at any finite strategy native limit."""
    aim_tgp = entry + side * tg * tick
    if isfinite(native_target):
        native_tgp = anchor + side * native_target * tick
        return min(native_tgp, aim_tgp) if side > 0 else max(native_tgp, aim_tgp)
    return aim_tgp


@njit(cache=True)
def _walk(O, H, L, C, end, d, bar, typ, side, anchor, st, tg, timed, stop, touch, target_first=None,
          target_px=np.nan, timed_m=-1):
    """MNQ incumbents flatten on the next callback after their timed signal."""
    stp = anchor - side * st * TICK
    tgp = target_px if isfinite(target_px) else anchor + side * tg * TICK
    cutoff = timed_m if timed_m >= 0 else (1095 if typ == 2 else 1290)
    flatten = False
    for m in range(bar, end + 1):
        o = O[d, m]
        if not isfinite(o):
            continue
        if flatten:
            return m, o - side * timed[typ] * TICK, 3
        px, why = _bracket_exit(side, stp, tgp, o, H[d, m], L[d, m], C[d, m], m == end, touch, target_first)
        if why:
            slip = stop[typ] if why == 1 else (timed[typ] if why == 3 else 0.0)
            return m, px - side * slip * TICK, why
        flatten = m >= cutoff
    raise ValueError("Open position at a missing session endpoint")


@njit(cache=True)
def _generic_bar(side, stp, tgp, has_tg, o, hi, lo, cl, timed, stop, touch, stop_first, at_end, whole_ticks):
    """Specializes to integer ticks, or legacy MNQ prices with fractional measured slippage."""
    epsilon = 0 if whole_ticks else 1e-12
    if side * (o - stp) <= 0:
        return o - side * stop, 1
    if has_tg and side * (o - tgp) > epsilon:
        if whole_ticks:
            return tgp, 2
        return (max(tgp, lo) if side > 0 else min(tgp, hi)), 2
    hs = lo <= stp if side > 0 else hi >= stp
    through = hi - tgp if side > 0 else tgp - lo
    ht = has_tg and (through >= 0 if touch else through > epsilon)
    if hs and (stop_first or not ht):
        return stp - side * stop, 1
    if ht:
        return tgp, 2
    if at_end:
        return cl - side * timed, 3
    return 0, 0


@njit(cache=True)
def precompute_funded_paths(O, H, L, C, session_end, A, eo, E, slip_entry_ticks_by_type,
                            slip_exit_ticks_by_type, slip_stop_ticks_by_type,
                            half_edge_shift_pts, limit_on_touch=False):
    """One row per candidate. Zero stop marks no fill. Points include slip, exclude fees."""
    _check_inputs(O, H, L, C, session_end, A, eo, E, slip_entry_ticks_by_type,
                  slip_exit_ticks_by_type, slip_stop_ticks_by_type, half_edge_shift_pts)
    paths = np.zeros((len(E), len(PATH_COLUMNS)))
    for d in range(len(A)):
        if not A[d] > 0:
            continue
        end = int(session_end[d])
        for k in range(eo[d], eo[d + 1]):
            bar, px, anchor = _entry(O, end, d, E[k], slip_entry_ticks_by_type, half_edge_shift_pts)
            if bar < 0:
                continue
            typ, side = int(E[k, 2]), int(E[k, 3])
            ns, nt, changed = _native_bracket(E[k], typ, side)
            wide = A[d] * (0.30 if typ == 2 else 0.20)
            st = int(min(floor(wide / TICK + 1e-9), ns))
            if st < 1:
                continue
            tg = min(2 * st, int(nt)) if nt > 0 else 2 * st
            xb, xp, why = _walk(O, H, L, C, end, d, bar, typ, side, anchor, st, tg,
                                slip_exit_ticks_by_type, slip_stop_ticks_by_type, limit_on_touch,
                                target_first=False if changed else None,
                                timed_m=int(E[k, 12]) if E.shape[1] == 13 else -1)
            paths[k, 0], paths[k, 1], paths[k, 2] = st * TICK, xb, side * (xp - px)
            paths[k, 3], paths[k, 4], paths[k, 5] = why, px, xp
    return paths


class EvalOutcomes(NamedTuple):
    """Fresh-day (cash, floor, status) cache and inputs for state-dependent replays."""

    first: np.ndarray
    O: np.ndarray
    H: np.ndarray
    L: np.ndarray
    C: np.ndarray
    end: np.ndarray
    fills: np.ndarray
    timed: np.ndarray
    stop: np.ndarray
    touch: bool
    real_fee: float
    internal: float
    generic_mode: bool
    stop_first: bool
    incumbent_flag: np.ndarray
    cutoff_m: np.ndarray
    tick_size: float
    point_value: float
    max_micros: int
    whole_ticks: bool
    anchor_px: np.ndarray
    hard_cap_m: np.ndarray
    eo: np.ndarray
    E: np.ndarray
    first_exit: np.ndarray
    max_fills_per_day: int
    fill_sleeves: np.ndarray
    eval_risk_scale_bps: int = 0


class TierPricing(NamedTuple):
    """Unpriced funded tape and whole-tick costs. Missing entry tiers carry -1."""

    funded: EvalOutcomes
    ticks: np.ndarray


@njit(cache=True)
def _gross_dollars(raw_pts_per_micro, tick_size, point_value, whole_ticks):
    if whole_ticks:
        return _to_ticks(raw_pts_per_micro, tick_size) * (tick_size * point_value)
    return raw_pts_per_micro * point_value


@njit(cache=True)
def _walk_event(ev, d, k, typ, side, st, tg, native_target=-1.0, be_ticks=0, trail_ticks=0,
                bracket_changed=False, entry_ticks=0):
    bar, entry, anchor = int(ev.fills[k, 0]), ev.fills[k, 1], ev.anchor_px[k]
    if entry_ticks:
        entry += side * entry_ticks * ev.tick_size
        anchor += side * entry_ticks * ev.tick_size
    cutoff = int(ev.cutoff_m[k]) if ev.generic_mode else int(ev.end[d])
    hard_cap = int(ev.hard_cap_m[k]) if ev.generic_mode else int(ev.end[d])
    if ev.incumbent_flag[k]:
        tgp = _eval_target_px(anchor, entry, side, tg, native_target, TICK) if native_target >= 0.0 else np.nan
        target_first = True if ev.whole_ticks and not ev.stop_first else None
        if bracket_changed:
            target_first = not ev.stop_first
        xb, xp, why = _walk(ev.O, ev.H, ev.L, ev.C, cutoff, d, bar, typ, side, anchor,
                            st, tg, ev.timed, ev.stop, ev.touch, target_first, tgp,
                            int(ev.E[k, 12]) if ev.E.shape[1] == 13 else -1)
        return xb, xp, why, side * (xp - entry)

    tick = ev.tick_size
    if ev.whole_ticks:
        entry_ticks = _to_ticks(entry, tick)
        anchor_ticks = _to_ticks(anchor, tick)
        stp_ticks = anchor_ticks - side * st
        best_cl_t = 0
        has_cl = False
        be_armed = be_ticks == 0
        if native_target >= 0.0:
            shift_ticks = side * (entry_ticks - anchor_ticks)
            eff_tg = min(int(native_target), tg + shift_ticks) if isfinite(native_target) else tg + shift_ticks
        else:
            eff_tg = tg
        tgp_ticks, has_tg = anchor_ticks + side * eff_tg, eff_tg > 0
        for m in range(bar, hard_cap + 1):
            o, hi, lo, cl = ev.O[d, m], ev.H[d, m], ev.L[d, m], ev.C[d, m]
            if not (isfinite(o) and isfinite(hi) and isfinite(lo) and isfinite(cl)):
                continue
            cl_t = _to_ticks(cl, tick)
            xt, reason = _generic_bar(
                side, stp_ticks, tgp_ticks, has_tg, _to_ticks(o, tick), _to_ticks(hi, tick),
                _to_ticks(lo, tick), cl_t, int(ev.timed[typ]), int(ev.stop[typ]),
                ev.touch, ev.stop_first, m >= cutoff, True)
            if reason:
                return m, xt * tick, reason, side * (xt - entry_ticks) * tick
            if be_ticks > 0 or trail_ticks > 0:
                if side > 0:
                    if not has_cl or cl_t > best_cl_t:
                        best_cl_t = cl_t
                        has_cl = True
                    if be_ticks > 0 and not be_armed and cl_t - anchor_ticks >= be_ticks:
                        be_armed = True
                        if anchor_ticks > stp_ticks:
                            stp_ticks = anchor_ticks
                    if trail_ticks > 0 and be_armed:
                        cand_t = best_cl_t - trail_ticks
                        if cand_t > stp_ticks:
                            stp_ticks = cand_t
                else:
                    if not has_cl or cl_t < best_cl_t:
                        best_cl_t = cl_t
                        has_cl = True
                    if be_ticks > 0 and not be_armed and anchor_ticks - cl_t >= be_ticks:
                        be_armed = True
                        if anchor_ticks < stp_ticks:
                            stp_ticks = anchor_ticks
                    if trail_ticks > 0 and be_armed:
                        cand_t = best_cl_t + trail_ticks
                        if cand_t < stp_ticks:
                            stp_ticks = cand_t
    else:
        stp = anchor - side * st * tick
        best_cl = 0.0
        has_cl = False
        be_armed = be_ticks == 0
        be_pts = be_ticks * tick
        trail_pts = trail_ticks * tick
        tgp = (_eval_target_px(anchor, entry, side, tg, native_target, tick)
               if native_target >= 0.0 else anchor + side * tg * tick)
        has_tg = tg > 0
        for m in range(bar, hard_cap + 1):
            o, hi, lo, cl = ev.O[d, m], ev.H[d, m], ev.L[d, m], ev.C[d, m]
            if not (isfinite(o) and isfinite(hi) and isfinite(lo) and isfinite(cl)):
                continue
            xp, why = _generic_bar(
                side, stp, tgp, has_tg, o, hi, lo, cl, ev.timed[typ] * tick,
                ev.stop[typ] * tick, ev.touch, ev.stop_first, m >= cutoff, False)
            if why:
                return m, xp, why, side * (xp - entry)
            if be_ticks > 0 or trail_ticks > 0:
                if side > 0:
                    if not has_cl or cl > best_cl:
                        best_cl = cl
                        has_cl = True
                    if be_ticks > 0 and not be_armed and cl - anchor >= be_pts - 1e-12:
                        be_armed = True
                        if anchor > stp:
                            stp = anchor
                    if trail_ticks > 0 and be_armed:
                        cand = best_cl - trail_pts
                        if cand > stp:
                            stp = cand
                else:
                    if not has_cl or cl < best_cl:
                        best_cl = cl
                        has_cl = True
                    if be_ticks > 0 and not be_armed and anchor - cl >= be_pts - 1e-12:
                        be_armed = True
                        if anchor < stp:
                            stp = anchor
                    if trail_ticks > 0 and be_armed:
                        cand = best_cl + trail_pts
                        if cand < stp:
                            stp = cand
    raise ValueError("Missing exit bar at or after scheduled cutoff")


@njit(cache=True)
def _eval_walk(ev, d, k, typ, side, st, tg, native_target=-1.0, be_ticks=0, trail_ticks=0,
               bracket_changed=False):
    busy, _, _, pts = _walk_event(ev, d, k, typ, side, st, tg, native_target, be_ticks, trail_ticks,
                                  bracket_changed)
    return busy, _gross_dollars(pts, ev.tick_size, ev.point_value, ev.whole_ticks)


def _fill_scope(limit, sleeves):
    if (isinstance(limit, bool) or not isinstance(limit, (int, np.integer)) or limit < 0
            or not isinstance(sleeves, (tuple, np.ndarray))
            or any(isinstance(s, bool) or not isinstance(s, (int, np.integer)) or s <= 0 for s in sleeves)
            or len(set(sleeves)) != len(sleeves)):
        raise ValueError("Expected nonnegative integer max_fills_per_day and distinct positive fill_sleeves")
    # Numba's parallel loop cannot unpack nested tuples, including the empty scope.
    scope = np.array(sleeves, dtype=np.int64)
    scope.flags.writeable = False
    return scope


def eval_scale_bps(value: int | None) -> int:
    """Zero is reserved for the compiled book's per-event sizing default."""
    if value is None:
        return 0
    if isinstance(value, bool) or not isinstance(value, (int, np.integer)) or not 1 <= value <= 10000:
        raise ValueError("eval_risk_scale_bps must be an integer in 1..10000")
    return int(value)


@njit(cache=True)
def _in_fill_scope(controls, sleeve):
    return controls.max_fills_per_day > 0 and (
        len(controls.fill_sleeves) == 0 or sleeve in controls.fill_sleeves)


@njit(inline="always", cache=True)
def _record_interval(intervals, entry, exit_bar, side):
    # Row zero holds the number of executed intervals in this session.
    i = intervals[0, 0] + 1
    intervals[i, 0], intervals[i, 1], intervals[i, 2] = entry, exit_bar, side
    intervals[0, 0] = i


@njit(cache=True)
def _eval_bracket(ev, k, row, yard, equity, floor_rel):
    typ, side = int(row[2]), int(row[3])
    generic = ev.generic_mode and ev.incumbent_flag[k] == 0
    changed = False
    if generic:
        ns = float(row[4])
        # Zero disables the strategy target. The evaluation profit target still applies.
        nt = float(row[5]) if row[5] > 0 else np.inf
        wide = ns * ev.tick_size
    else:
        ns, nt, changed = _native_bracket(row, typ, side)
        wide = yard * (0.30 if typ == 2 else 0.20)
    if ev.eval_risk_scale_bps:
        scale = ev.eval_risk_scale_bps / 10000.0
    else:
        scale = row[9] / 10000.0 if len(row) >= 10 else 1.0
    n, st, tg = _eval_size(wide, ns, nt, equity, floor_rel, _AIM,
                           ev.max_micros, ev.internal, max(ev.internal, ev.real_fee),
                           ev.tick_size, ev.point_value, generic, scale)
    return n, st, tg, nt, changed


@njit(cache=True)
def eval_step_day(d, cash, floor_rel, A, eo, E, ev, intervals=None, cache_first=False, first_room=None):
    """Advance one v48 evaluation (legacy or generic/composite). Status is +1 pass, -1 fail/replace, 0 open."""
    if cash - floor_rel < _V48.abandon_below:
        return cash, floor_rel, -1
    model = cash
    busy = -1
    filled = 0
    has_ext = E.shape[1] >= 10
    for k in range(eo[d], eo[d + 1]):
        if ev.fills[k, 0] < 0 or E[k, 1] < busy:
            continue
        typ, side = int(E[k, 2]), int(E[k, 3])
        scoped = _in_fill_scope(ev, typ)
        if scoped and filled >= ev.max_fills_per_day:
            continue
        generic = ev.generic_mode and ev.incumbent_flag[k] == 0
        be_t = int(E[k, 7]) if (generic and has_ext) else 0
        tr_t = int(E[k, 8]) if (generic and has_ext) else 0
        n, st, tg, nt, changed = _eval_bracket(ev, k, E[k], A[d], min(model, cash), floor_rel)
        if n == 0:
            continue
        filled += int(scoped)
        busy, _, reason, pts = _walk_event(ev, d, k, typ, side, st, tg, nt, be_t, tr_t, changed)
        gross = _gross_dollars(pts, ev.tick_size, ev.point_value, ev.whole_ticks)
        if cache_first:
            ev.first_exit[k] = busy
        if intervals is not None and len(intervals) > 0:
            _record_interval(intervals, int(ev.fills[k, 0]), busy, side)
        model += n * (gross - ev.internal)
        cash += n * (gross - ev.real_fee)
        if first_room is not None and np.isnan(first_room[0]):
            # Only the first executed order of a fresh launch can supply this observation.
            first_room[0] = cash - floor_rel if reason == 1 else np.inf
        if cash >= _PASS - 1e-6:
            return cash, floor_rel, 1
        if cash <= floor_rel:
            return cash, floor_rel, -1
    return cash, _ratchet(floor_rel, cash, _DD, _LOCK), 0


@njit(cache=True)
def precompute_eval_outcomes(O, H, L, C, session_end, A, eo, E, slip_entry_ticks_by_type,
                             slip_exit_ticks_by_type, slip_stop_ticks_by_type,
                             half_edge_shift_pts, limit_on_touch=False, real_rt_fee=1.0,
                             internal_cost_per_micro=2.0):
    """Cache every launch day without assuming its historical successor is sampled."""
    _check_inputs(O, H, L, C, session_end, A, eo, E, slip_entry_ticks_by_type,
                  slip_exit_ticks_by_type, slip_stop_ticks_by_type, half_edge_shift_pts)
    ev = EvalOutcomes(np.empty((len(A), 3)), O, H, L, C, session_end,
                      np.empty((len(E), 2)), slip_exit_ticks_by_type.copy(), slip_stop_ticks_by_type.copy(),
                      limit_on_touch, real_rt_fee, internal_cost_per_micro,
                      False, True, np.ones(len(E), dtype=np.int8), np.full(len(E), -1, dtype=np.int64),
                      TICK, POINT, _MAX_N, False, np.empty(len(E)), np.full(len(E), -1, dtype=np.int64),
                      eo, E, np.full(len(E), -1, dtype=np.int64), 0, _ALL_SLEEVES, 0)
    for d in range(len(A)):
        for k in range(eo[d], eo[d + 1]):
            ev.fills[k, 0], ev.fills[k, 1], ev.anchor_px[k] = _entry(
                O, int(session_end[d]), d, E[k], slip_entry_ticks_by_type, half_edge_shift_pts)
        ev.first[d, 0], ev.first[d, 1], ev.first[d, 2] = eval_step_day(
            d, 0.0, -_DD, A, eo, E, ev, cache_first=True)
    return ev


@njit(cache=True)
def _fill_entries(ev, A, eo, E, slip, shift, incumbent_only, generic_only):
    for d in range(len(A)):
        for k in range(eo[d], eo[d + 1]):
            inc = ev.incumbent_flag[k] != 0
            if (inc and (generic_only or not A[d] > 0)) or (incumbent_only and not inc):
                ev.fills[k, 0], ev.fills[k, 1], ev.anchor_px[k] = -1., 0., 0.
            else:
                ev.fills[k, 0], ev.fills[k, 1], ev.anchor_px[k] = _entry(
                    ev.O, ev.cutoff_m[k], d, E[k], slip, shift, inc, ev.tick_size, ev.whole_ticks)


def _generic_cache(O, H, L, C, session_end, A, eo, E, incumbent_flag, slip_entry, slip_exit, slip_stop,
                   shift, touch, stop_first, max_exit_m, instrument, max_micros, news_flatten_m,
                   real_rt_fee=None, internal=2.0, incumbent_only=False, generic_only=False,
                   max_fills_per_day=0, fill_sleeves=(), eval_risk_scale_bps=None):
    nd = len(A)
    whole_ticks = instrument is not None
    spec = instrument or _MNQ
    cap = _MAX_N if max_micros is None else max_micros
    if (O.shape != H.shape or O.shape != L.shape or O.shape != C.shape or O.shape[0] != nd
            or len(session_end) != nd or np.any(session_end >= O.shape[1]) or len(eo) != nd + 1
            or eo[0] != 0 or eo[-1] != len(E) or np.any(eo[1:] < eo[:-1]) or len(incumbent_flag) != len(E)
            or E.shape[1] not in (7, 10, 13) or shift.shape != (nd, len(slip_entry)) or np.any(shift < 0)
            or not np.isfinite(shift).all() or not 1 <= cap <= _MAX_N or cap != int(cap)):
        raise ValueError("Inconsistent generic/composite grid, events or size limit")
    for slip in (slip_entry, slip_exit, slip_stop):
        if (slip.shape != (shift.shape[1],) or not np.isfinite(slip).all() or np.any(slip < 0)
                or (whole_ticks and np.any(slip != np.floor(slip)))):
            raise ValueError("Expected nonnegative slippage in whole ticks per sleeve")
    inc = incumbent_flag != 0
    if inc.any() and spec != _MNQ:
        raise ValueError("Incumbent events require MNQ")
    generic = E[~inc]
    if (not np.isfinite(generic).all() or np.any(generic != np.floor(generic))
            or np.any(generic[:, 4] < 1) or np.any(generic[:, 5] < 0)
            or np.any(generic[:, 1] < 1) or np.any(generic[:, 1] >= generic[:, 6])
            or np.any(E[:, 2] < 1) or np.any(E[:, 2] >= len(slip_entry)) or np.any(np.abs(E[:, 3]) != 1)):
        raise ValueError("Expected whole-tick generic events with positive stop_ticks and dec_m < exit_m")
    if E.shape[1] >= 10:
        if (np.any(generic[:, 7] < 0) or np.any(generic[:, 8] < 0)
                or np.any(generic[:, 9] < 1) or np.any(generic[:, 9] > 10000)):
            raise ValueError("Expected be_trigger_ticks >= 0, trail_ticks >= 0, and risk_scale_bps in 1..10000")
        if E.shape[1] == 10 and np.any(E[inc, 9] != 10000):
            raise ValueError("Incumbent risk_scale_bps must be 10000")

    hard_cap = np.repeat(np.minimum(session_end, max_exit_m), np.diff(eo)).astype(np.int64)
    if E.shape[1] == 13:
        native = E[inc]
        overrides = native[:, 7:]
        timed = native[:, 12]
        if (np.any(generic[:, 10:] != -1) or not np.isfinite(overrides).all()
                or np.any(overrides != np.floor(overrides)) or np.any(native[:, 7:9] != 0)
                or np.any((native[:, 9] < 1) | (native[:, 9] > 10000))
                or np.any((native[:, 10:12] != -1) & (native[:, 10:12] < 1))
                or np.any((timed != -1) & ((timed <= native[:, 1]) | (timed >= hard_cap[inc])))):
            raise ValueError("Invalid native execution overrides")
    if not whole_ticks and news_flatten_m is None and np.any(generic[:, 6] > hard_cap[~inc]):
        raise ValueError("Generic event exit_m exceeds min(max_exit_m, session_end)")
    cutoff = hard_cap.copy()
    cutoff[~inc] = np.minimum(cutoff[~inc], generic[:, 6])
    if whole_ticks or news_flatten_m is not None:
        # Incumbent column 6 holds raw risk. Its timed signal fills on the next open.
        callback = np.where(E[inc, 2] == 2, 1096, 1291)
        if E.shape[1] == 13:
            callback = np.where(timed > 0, timed + 1, callback)
        cutoff[inc] = np.minimum(cutoff[inc], callback)
    if news_flatten_m is not None:
        if np.shape(news_flatten_m) != (len(E),):
            raise ValueError("Expected a news limit for each event")
        hard_cap = np.minimum(hard_cap, news_flatten_m).astype(np.int64)
        cutoff = np.minimum(cutoff, hard_cap).astype(np.int64)
    fee = round_trip_fee(spec, 0., 0., 1, fee_per_unit_rt=real_rt_fee)
    ev = EvalOutcomes(np.empty((nd, 3)), O, H, L, C, session_end, np.empty((len(E), 2)),
                      slip_exit.copy(), slip_stop.copy(), touch, fee, internal, True, stop_first,
                      incumbent_flag.copy(), cutoff, spec.tick_size, spec.point_value, int(cap), whole_ticks,
                      np.empty(len(E)), hard_cap, eo, E, np.full(len(E), -1, dtype=np.int64),
                      max_fills_per_day, _fill_scope(max_fills_per_day, fill_sleeves),
                      eval_scale_bps(eval_risk_scale_bps))
    _fill_entries(ev, A, eo, E, slip_entry, shift, incumbent_only, generic_only)
    return ev


@njit(cache=True)
def _funded_bracket(ev, k, yard):
    row = ev.E[k]
    if ev.incumbent_flag[k]:
        typ = int(row[2])
        ns, nt, changed = _native_bracket(row, typ, int(row[3]))
        wide = yard * (0.30 if typ == 2 else 0.20)
        st = int(min(floor(wide / ev.tick_size + 1e-9), ns))
        tg = min(2 * st, int(nt)) if nt > 0 else 2 * st
        return st, tg, changed
    return int(row[4]), int(row[5]), False


@njit(cache=True)
def _generic_paths(A, eo, E, ev):
    paths = np.zeros((len(E), len(PATH_COLUMNS)))
    for d in range(len(A)):
        for k in range(eo[d], eo[d + 1]):
            if ev.fills[k, 0] < 0:
                continue
            typ, side = int(E[k, 2]), int(E[k, 3])
            st, tg, changed = _funded_bracket(ev, k, A[d])
            if st < 1:
                continue
            extended = not ev.incumbent_flag[k] and E.shape[1] >= 10
            be_t = int(E[k, 7]) if extended else 0
            tr_t = int(E[k, 8]) if extended else 0
            xb, xp, why, pts = _walk_event(ev, d, k, typ, side, st, tg, -1.0, be_t, tr_t, changed)
            paths[k, 0], paths[k, 1], paths[k, 2] = st * ev.tick_size, xb, pts
            paths[k, 3], paths[k, 4], paths[k, 5] = why, ev.fills[k, 1], xp
    return paths


def precompute_generic_funded_paths(O, H, L, C, session_end, A, eo, E, incumbent_flag,
                                    slip_entry, slip_exit, slip_stop, half_edge_shift_pts,
                                    limit_on_touch=False, stop_first=True, max_exit_m=1365,
                                    funded_generic_only=False, *, instrument: InstrumentSpec | None = None,
                                    max_micros: int | None = None, news_flatten_m=None):
    """Funded fills in points. Each news limit is an exit minute, or zero to block that event."""
    ev = _generic_cache(O, H, L, C, session_end, A, eo, E, incumbent_flag, slip_entry, slip_exit, slip_stop,
                        half_edge_shift_pts, limit_on_touch, stop_first, max_exit_m, instrument,
                        max_micros, news_flatten_m, generic_only=funded_generic_only)
    return _generic_paths(A, eo, E, ev)


@njit(cache=True)
def _cache_first(A, eo, E, ev):
    for d in range(len(A)):
        ev.first[d, 0], ev.first[d, 1], ev.first[d, 2] = eval_step_day(
            d, 0.0, -_DD, A, eo, E, ev, cache_first=True)


def precompute_generic_eval_outcomes(O, H, L, C, session_end, A, eo, E, incumbent_flag,
                                     slip_entry, slip_exit, slip_stop, half_edge_shift_pts,
                                     limit_on_touch=False, stop_first=True, real_rt_fee=None,
                                     internal_cost_per_micro=2.0, max_exit_m=1365,
                                     eval_incumbent_only=False, *, instrument: InstrumentSpec | None = None,
                                     max_micros: int | None = None, news_flatten_m=None,
                                     max_fills_per_day: int = 0, fill_sleeves: tuple[int, ...] = (),
                                     eval_risk_scale_bps: int | None = None):
    """Cache fresh-day evaluations and the execution terms for state-dependent replays."""
    ev = _generic_cache(O, H, L, C, session_end, A, eo, E, incumbent_flag, slip_entry, slip_exit, slip_stop,
                        half_edge_shift_pts, limit_on_touch, stop_first, max_exit_m, instrument,
                        max_micros, news_flatten_m, real_rt_fee, internal_cost_per_micro, eval_incumbent_only,
                        max_fills_per_day=max_fills_per_day, fill_sleeves=fill_sleeves,
                        eval_risk_scale_bps=eval_risk_scale_bps)
    _cache_first(A, eo, E, ev)
    return ev


class _Account(NamedTuple):
    cash: float
    floor: float
    cycle_start: float
    best: float
    paid: int
    qualifying: int


_NEW = _Account(0., -_DD, 0., 0., 0, 0)


@njit(cache=True)
def _retirement_room(yard, policy, tick_size=TICK, point_value=POINT):
    if policy.stuck_room_mode == 0:
        return policy.stuck_room_fixed
    risk = min(400 * tick_size, 0.30 * yard) * point_value if yard > 0 else 0.0
    return min(_DD - 0.01, policy.stuck_room_mult * risk)


@njit(cache=True)
def _funded_quantity(st, room, risk_frac, scale, policy, max_micros, tick_size, point_value):
    cost = policy.internal_cost_per_micro
    n, _, _ = _funded_size(st, np.inf, 0., room, risk_frac * scale, policy.f_min1_cap_frac * scale,
                           _V9.margin, max_micros, cost, max(cost, policy.real_rt_fee), tick_size, point_value)
    return n


@njit(cache=True)
def _funded_day(d, eo, E, P, state, policy, tick_size=TICK, point_value=POINT, max_micros=_MAX_N,
                whole_ticks=False, intervals=None, entries=None):
    """Reconcile at the open, size from both books, then settle on firm cash."""
    cash = model = state.cash
    modeled_day = net = 0.
    busy = -1
    filled = 0
    risk_frac = policy.f_risk2 if state.floor >= _LOCK else policy.f_risk1
    day_cap = policy.f_day_cap_p1 if state.paid == 0 else policy.f_day_cap_repeat
    cost = policy.internal_cost_per_micro
    vorb_block = vbreak_block = vorb_taken = False
    has_ext = E.shape[1] >= 10
    for k in range(eo[d], eo[d + 1]):
        st = P[k, 0]
        if st <= 0 or E[k, 1] < busy:
            continue
        if day_cap > 0.0 and modeled_day >= day_cap:
            break
        scoped = _in_fill_scope(policy, int(E[k, 2]))
        if scoped and filled >= policy.max_fills_per_day:
            continue
        room = min(cash, model) - state.floor
        scale = (E[k, 9] / 10000.0) if has_ext else 1.0
        # The precomputed stop is already capped and tick-aligned. Reuse the
        # exact Ledger 1 size and verified-room checks with that distance.
        n = _funded_quantity(st, room, risk_frac, scale, policy, max_micros, tick_size, point_value)
        if n == 0:
            if _gross_dollars(st, tick_size, point_value, whole_ticks) > policy.f_min1_cap_frac * scale * room:
                vorb_block |= E[k, 2] == 2
                vbreak_block |= E[k, 2] == 3
            continue
        vorb_taken |= E[k, 2] == 2
        busy = int(P[k, 1])
        filled += int(scoped)
        if intervals is not None and len(intervals) > 0 and entries is not None:
            _record_interval(intervals, entries[k], busy, int(E[k, 3]))
        gross = _gross_dollars(P[k, 2], tick_size, point_value, whole_ticks)
        modeled = n * (gross - cost)
        confirmed = n * (gross - policy.real_rt_fee)
        model += modeled
        cash += confirmed
        modeled_day += modeled
        net += confirmed
        if cash <= state.floor:
            break

    result, amount = _finish_funded(state, policy, cash, model, net)
    return result, net, amount, vorb_block, vbreak_block, vorb_taken


@njit(cache=True)
def _finish_funded(state, policy, cash, model, net):
    floor_rel = _ratchet(state.floor, cash, _DD, _LOCK)
    best = max(state.best, net)
    start, paid = state.cycle_start, state.paid
    qualifying = state.qualifying + int(net >= _QUAL_MIN)
    cycle = cash - start
    amount = 0.
    if (paid < len(_CAPS) and qualifying >= policy.qualifying_days_req
            and cycle >= _CYCLE_MIN and best <= _CONSISTENCY * cycle + 1e-9):
        cap = _CAPS[paid]
        minimum = cap if policy.min_request == -1. else max(_REQUEST_MIN, policy.min_request)
        avail_equity = min(cash, model) if policy.dual_book_payout_check else cash
        available = min(cap, avail_equity - _BUFFER - policy.reserves_5[paid])
        if available >= minimum and cash - available > floor_rel:
            amount = available
            cash -= amount
            paid += 1
            start, best, qualifying = cash, 0., 0
    result = _Account(cash, floor_rel, start, best, paid, qualifying)
    return result, amount


@njit(cache=True)
def _diagnose_lives(sequences, eo, E, P, policy):
    rows = np.zeros((len(sequences), 8))
    downtime = policy.payout_downtime_sessions
    for i in range(len(sequences)):
        state = _NEW
        idle = 0
        ready = 0
        row = rows[i]
        for j in range(len(sequences[i])):
            d = sequences[i, j]
            if state.cash - state.floor < _V9.stuck_room:
                row[4] = 1
                break
            idle += 1
            if j >= ready:
                state, net, amount, vb, bb, took = _funded_day(d, eo, E, P, state, policy)
                if took and row[0]:
                    row[3] = 1
                if vb:
                    row[0] = 1
                    row[2] += 1
                    if bb:
                        row[1] = 1
                if net >= _ACTIVE_MIN:
                    idle = 0
                if amount > 0:
                    row[7] += _SPLIT * amount
                    ready = j + 1 + downtime
                if state.paid == len(_CAPS):
                    row[6] = 1
                    break
                if state.cash <= state.floor:
                    break
            if idle >= policy.inactivity_sessions:
                row[5] = 1
                break
    return rows


def diagnose_v9_stuck_accounts(A, eo, E, P, starts, horizon=252, real_rt_fee=1.0,
                               inactivity_sessions=21):
    """Run individual v9 lives, retaining the original $2,000 even at P5.

    Supply historical starts or a matrix of sampled sessions. Percentages
    use 0..100. A block requires an actual eligible candidate, both blocks
    must occur in the same session, and recovery means a later VORB trade.
    Recovery is conditional on ever being blocked. Kept means approved split
    dollars for ever-blocked vs never-blocked lives. Empty groups report NaN.
    """
    seq = np.asarray(starts, dtype=np.int64)
    if seq.ndim == 1:
        seq = seq[:, None] + np.arange(horizon)
    if seq.ndim != 2 or not seq.size or seq.min() < 0 or seq.max() >= len(A):
        raise ValueError("Expected complete funded lives")
    policy = FleetPolicy(reserves_5=np.full(5, _V9.reserve), real_rt_fee=real_rt_fee,
                         inactivity_sessions=inactivity_sessions, start_funded=True,
                         tax_rate=0.0, vps_monthly_usd=0.0)
    _validate(A, eo, E, P, None, policy)
    r = _diagnose_lives(seq, eo, E, P, policy)
    blocked = r[:, 0] > 0
    means = r.mean(axis=0)
    kept = tuple(float(r[m, 7].mean()) if m.any() else np.nan for m in (blocked, ~blocked))
    return dict(pct_any_vorb_blocked=100 * means[0], pct_any_both_blocked=100 * means[1],
                mean_sessions_vorb_blocked=means[2],
                pct_recovered_after_vorb_block=100 * means[3] / means[0] if means[0] else np.nan,
                pct_retired_below_stuck_room=100 * means[4], pct_inactivity_closed=100 * means[5],
                pct_completed_5_payouts=100 * means[6], mean_kept_stuck_vs_nonstuck=kept)


class FleetResult(NamedTuple):
    net_after_tax_cash: float
    total_net_payouts_settled: float
    pending_receivables_at_end: float
    total_eval_fees: float
    total_vps_fees: float
    tax_escrow: float
    ending_wallet: float
    min_wallet: float
    owner_withdrawals: float
    peak_20s_rebuy_draw: float
    ruined: float
    zero_payouts: float
    unused_payout_tickets: float
    retained_account_equity: float
    eval_passes: float
    eval_fails: float
    payout_count: float
    failed_attempts: float
    sync_pause_sessions: float
    sibling_closures: float
    stuck_retirements: float
    inactivity_closures: float
    funded_sessions: float


FLEET_COLUMNS = FleetResult._fields
_EMPTY, _EVAL, _FUNDED = 0, 1, 2


@njit(cache=True)
def _validate(A, eo, E, P, ev, p):
    if (p.n_slots not in (1, 5, 10) or len(p.reserves_5) != len(_CAPS)
            or p.stuck_room_mode not in (0, 1) or not 0 <= p.f_min1_cap_frac <= 1
            or (p.min_request != -1. and not _REQUEST_MIN <= p.min_request <= max(_CAPS))
            or p.settlement_lag < 0 or p.inactivity_sessions <= 0
            or p.stagger < 0 or p.rebuy_cooldown < 0 or p.payout_downtime_sessions < 0
            or p.stuck_room_fixed < 0 or p.stuck_room_mult < 0 or p.qualifying_days_req < 0
            or p.lucid_eval_fee < 0 or p.boxcar_eval_fee < 0 or p.vps_monthly_usd < 0
            or p.sync_law3_max_pause < 0 or p.freeze_sessions < 0
            or not 0 < p.freeze_after_fails <= p.stop_after_fails
            or (p.opening_wallet < 0 and p.opening_wallet != -1.)
            or not 0 <= p.tax_rate <= 1 or p.real_rt_fee < 0 or p.internal_cost_per_micro < 0
            or not isfinite(p.f_day_cap_p1) or p.f_day_cap_p1 < 0.0
            or not isfinite(p.f_day_cap_repeat) or p.f_day_cap_repeat < 0.0
            or not isfinite(p.f_risk1) or not 0.0 < p.f_risk1 <= 1.0
            or not isfinite(p.f_risk2) or not 0.0 < p.f_risk2 <= 1.0):
        raise ValueError("Invalid fleet policy")
    for reserve in p.reserves_5:
        if not isfinite(reserve) or reserve < 0:
            raise ValueError("Invalid payout reserve")
    if (len(eo) != len(A) + 1 or eo[0] != 0 or eo[-1] != len(E)
            or (P is not None and (len(E) != len(P) or P.shape[1] < 3))
            or E.shape[1] < 3 or np.any(eo[1:] < eo[:-1])):
        raise ValueError("Misaligned funded paths")
    if not p.start_funded:
        if ev is None:
            raise ValueError("Evaluation outcomes required for clean starts")
        if (len(ev.first) != len(A) or len(ev.eo) != len(A) + 1 or ev.eo[0] != 0
                or ev.eo[-1] != len(ev.E) or np.any(ev.eo[1:] < ev.eo[:-1])
                or len(ev.fills) != len(ev.E) or len(ev.anchor_px) != len(ev.E)
                or len(ev.first_exit) != len(ev.E)
                or ev.real_fee != p.real_rt_fee or ev.internal != p.internal_cost_per_micro):
            raise ValueError("Evaluation outcomes must match the grid and fee scenario")


@njit(cache=True)
def _settle(receipt, wallet, settled, fees, escrow, rate, deduct):
    settled += receipt
    # Escrow is non-reinvestable. Later fees can offset future tax, never
    # release prior withholding or tax the same cumulative profit twice.
    due = rate * max(0., settled - fees) if deduct else escrow + rate * receipt
    extra = max(0., due - escrow)
    return wallet + receipt - extra, settled, escrow + extra


@njit(cache=True)
def _bank_approval(approvals, bank, j, lag, wallet, settled, fees, escrow, tax, tax_deduct, pending):
    due = j + lag
    if due == j:
        wallet, settled, escrow = _settle(approvals, wallet, settled, fees, escrow, tax, tax_deduct)
    elif due < len(bank):
        bank[due] += approvals
    else:
        pending += approvals
    return wallet, settled, escrow, pending


@njit(cache=True)
def _funded_entries(eo, E, P, ev):
    # The public six-column funded table has no entry bar. Recover it from the
    # shared grid using the same next-open rule, even when the tapes differ.
    entries = np.full(len(E), -1, dtype=np.int64)
    if ev is not None:
        for d in range(len(eo) - 1):
            for k in range(eo[d], eo[d + 1]):
                m, xb = E[k, 1], P[k, 1]
                if (P[k, 0] > 0 and E[k, 0] == d and abs(E[k, 3]) == 1
                        and 0 <= m < xb <= ev.end[d] and m == int(m) and xb == int(xb)
                        and isfinite(ev.O[d, int(xb)])):
                    entries[k] = _next_open(ev.O, int(xb), d, int(m))
    return entries


class OpposingExposureError(ValueError):
    """Executed trades on different accounts overlap with opposite signs."""


# Reduce by maximum across parallel paths so incomplete execution evidence takes precedence.
_CLEAR, _OPPOSING, _UNVERIFIABLE, _MISSING_TIER, _TOO_LARGE = range(5)


def _require_clear_exposure(status):
    if status == _TOO_LARGE:
        raise ValueError("Simultaneous execution exceeds 40 contracts")
    if status == _MISSING_TIER:
        raise ValueError("Missing measured entry tier for simultaneous execution")
    if status == _UNVERIFIABLE:
        raise ValueError("Invalid or unverifiable cross-account exposure")
    if status == _OPPOSING:
        raise OpposingExposureError("Opposing cross-account exposure")


@njit(cache=True)
def _exposure_status(intervals):
    # A slot stays busy through its exit bar, so overlapping intervals are
    # necessarily from different accounts. Boundaries are inclusive.
    status = _CLEAR
    for i in range(1, intervals[0, 0] + 1):
        entry, exit_bar, side = intervals[i, 0], intervals[i, 1], intervals[i, 2]
        if entry < 0 or exit_bar < entry or abs(side) != 1:
            return _UNVERIFIABLE
        for j in range(1, i):
            if side != intervals[j, 2] and intervals[j, 0] <= exit_bar and entry <= intervals[j, 1]:
                status = _OPPOSING
                break
    return status


class _Book(NamedTuple):
    cash: float
    model: float
    net: float
    modeled_day: float
    busy: int
    filled: int
    status: int


class _Order(NamedTuple):
    signal: tuple[int, int, int]
    k: int
    n: int
    st: int
    tg: int
    nt: float
    changed: bool
    scoped: bool


_NO_ORDER = _Order((0, 0, 0), -1, 0, 0, 0, -1., False, False)


@njit(cache=True)
def _next_order(tape, d, start, yard, book, state, evaluation, p):
    if book.status:
        return _NO_ORDER
    if not evaluation:
        cap = p.f_day_cap_p1 if state.paid == 0 else p.f_day_cap_repeat
        if cap > 0 and book.modeled_day >= cap:
            return _NO_ORDER
    equity = min(book.model, book.cash)
    for k in range(start, tape.eo[d + 1]):
        row = tape.E[k]
        if tape.fills[k, 0] < 0 or row[1] < book.busy:
            continue
        typ = int(row[2])
        if evaluation:
            scoped = _in_fill_scope(tape, typ)
            if scoped and book.filled >= tape.max_fills_per_day:
                continue
            n, st, tg, nt, changed = _eval_bracket(tape, k, row, yard, equity, state.floor)
        else:
            scoped = _in_fill_scope(p, typ)
            if scoped and book.filled >= p.max_fills_per_day:
                continue
            st, tg, changed = _funded_bracket(tape, k, yard)
            nt = -1.
            risk = p.f_risk2 if state.floor >= _LOCK else p.f_risk1
            scale = row[9] / 10000.0 if len(row) >= 10 else 1.0
            n = _funded_quantity(st * tape.tick_size, equity - state.floor, risk, scale, p,
                                 tape.max_micros, tape.tick_size, tape.point_value)
        if n:
            # Telemetry groups a single mode/day by signal bar and slot. A generic
            # sleeve reusing code 2 or 3 is not VORB or VBreak2.
            signal = (int(row[1]), int(not tape.incumbent_flag[k]), typ)
            return _Order(signal, k, n, st, tg, nt, changed, scoped)
    return _NO_ORDER


@njit(cache=True)
def _pausing(state, unpaid, paused, p):
    return state.paid == 4 and unpaid and paused < p.sync_law3_max_pause


@njit(cache=True)
def _tiered_day(d, j, yard, phase, states, ready, unpaid, paused, ev, funded, p, ticks, intervals):
    """Merge each account's next eligible order before walking any fill in its signal."""
    books = [_Book(state.cash, state.cash, 0., 0., -1, 0, 0) for state in states]
    orders = [_NO_ORDER for _ in states]
    for s, state in enumerate(states):
        evaluation = phase[s] == _EVAL
        if evaluation:
            if state.cash - state.floor < _V48.abandon_below:
                books[s] = _Book(state.cash, state.cash, 0., 0., -1, 0, -1)
                continue
        elif (phase[s] != _FUNDED or j < ready[s] or _pausing(state, unpaid[s // 5], paused[s], p)):
            continue
        tape = ev if evaluation else funded
        orders[s] = _next_order(tape, d, tape.eo[d], yard, books[s], state, evaluation, p)
    while True:
        total = 0
        signal = _NO_ORDER.signal
        for order in orders:
            if order.n and (not total or order.signal < signal):
                signal, total = order.signal, order.n
            elif order.signal == signal:
                total += order.n
        if not total:
            return books, _CLEAR
        if total > 40:
            return books, _TOO_LARGE
        entry_ticks = ticks[0 if total <= 5 else (1 if total <= 19 else 2)]
        if entry_ticks < 0:
            return books, _MISSING_TIER
        for s, order in enumerate(orders):
            if order.signal != signal:
                continue
            evaluation = phase[s] == _EVAL
            tape = ev if evaluation else funded
            state, book, k = states[s], books[s], order.k
            row = tape.E[k]
            side = int(row[3])
            extended = not tape.incumbent_flag[k] and len(row) >= 10
            busy, _, _, pts = _walk_event(
                tape, d, k, int(row[2]), side, order.st, order.tg, order.nt,
                int(row[7]) if extended else 0, int(row[8]) if extended else 0, order.changed, entry_ticks)
            if len(intervals):
                _record_interval(intervals, int(tape.fills[k, 0]), busy, side)
            # Pooled exit cost applies once, including limits, irrespective of outcome.
            gross = _gross_dollars(pts - ticks[3] * tape.tick_size, tape.tick_size,
                                   tape.point_value, tape.whole_ticks)
            modeled = order.n * (gross - tape.internal)
            confirmed = order.n * (gross - tape.real_fee)
            cash = book.cash + confirmed
            status = 1 if evaluation and cash >= _PASS - 1e-6 else (-1 if cash <= state.floor else 0)
            books[s] = _Book(cash, book.model + modeled, book.net + confirmed, book.modeled_day + modeled,
                             busy, book.filled + int(order.scoped), status)
            orders[s] = _next_order(tape, d, k + 1, yard, books[s], state, evaluation, p)


@njit(cache=True)
def _run_fleet(session_seq, A, eo, E, P, ev, p, terms, entries, tier_ticks, funded, diagnostics=None):
    tick_size, point_value, max_micros, whole_ticks, capacity = terms
    horizon, n = len(session_seq), p.n_slots
    opening = p.opening_wallet if p.opening_wallet >= 0 else (2000. if n == 1 else 5000.)
    wallet = low = opening
    tax = p.tax_rate
    downtime = p.payout_downtime_sessions
    fees_by_firm = (float(p.lucid_eval_fee), float(p.boxcar_eval_fee))
    bank = np.zeros(horizon)
    rebuys = np.zeros(20)
    settled = pending = fees = vps = escrow = rolling = peak = 0.
    passes = fails = payouts = attempts = pauses = closures = retired = inactive = traded = 0
    canary_buys = 0
    insolvent = False

    states = [_NEW for _ in range(n)]
    phase = np.full(n, _FUNDED if p.start_funded else _EMPTY)
    launched = np.full(n, -1)
    ready = np.arange(n) * p.stagger
    idle = np.zeros(n, np.int64)
    paused = np.zeros(n, np.int64)
    locked = p.canary_gate and not p.start_funded
    if p.start_funded:
        ready[:] = 0

    firm_ready = np.zeros(2, np.int64)
    streak = np.zeros(2, np.int64)
    unpaid = np.zeros(2, np.bool_)
    p5 = np.zeros(2, np.bool_)
    resolved = np.zeros((2, horizon), np.int8)
    intervals = np.empty((capacity, 3), np.int64)
    exposure = _CLEAR
    for j in range(horizon):
        d = session_seq[j]
        if capacity:
            intervals[0, 0] = 0
        # Morning bank receipts are spendable before purchases. A zero-lag
        # receipt is instead posted at the close, after that day's trading.
        if bank[j] > 0:
            wallet, settled, escrow = _settle(bank[j], wallet, settled, fees, escrow,
                                               tax, p.tax_deduct_fees)
        if locked and settled > 0:
            locked = False
            for s in range(1, n):
                ready[s] = max(ready[s], j + (s - 1) * p.stagger)
        if (j + 1) % 21 == 0 and p.vps_monthly_usd > 0:
            wallet -= p.vps_monthly_usd
            vps += p.vps_monthly_usd
            if wallet < -1e-9:
                insolvent = True

        rolling -= rebuys[j % 20]
        rebuys[j % 20] = 0.
        unpaid[:] = False
        p5[:] = False
        # Retire below-threshold funded accounts before constructing the sibling snapshot
        # so a terminal sibling cannot force a P4 leader into a Law #3 pause.
        ret_room = _retirement_room(A[d], p, tick_size, point_value)
        for s in range(n):
            f = s // 5
            if phase[s] == _FUNDED and states[s].cash - states[s].floor < ret_room:
                retired += 1
                phase[s], ready[s] = _EMPTY, j + 1 + p.rebuy_cooldown
                continue
            if phase[s] == _FUNDED and states[s].paid == 0:
                unpaid[f] = True
            if (phase[s] != _EMPTY or p.start_funded or insolvent
                    or (locked and (s > 0 or canary_buys >= 4))
                    or j < ready[s] or j < firm_ready[f]):
                continue
            fee = fees_by_firm[f]
            if wallet + 1e-9 < fee:
                continue
            wallet -= fee
            fees += fee
            if locked:
                canary_buys += 1
            if launched[s] >= 0:
                rebuys[j % 20] += fee
            launched[s], phase[s], states[s] = j, _EVAL, _NEW
            idle[s] = paused[s] = 0
        rolling += rebuys[j % 20]
        peak, low = max(peak, rolling), min(low, wallet)

        # Every slot sees the same open-of-session sibling snapshot and d.
        # Defer all cross-slot consequences until all trades have settled.
        approvals = 0.
        first_resolved = j + 1
        if tier_ticks is not None:
            books, exposure = _tiered_day(d, j, A[d], phase, states, ready, unpaid, paused,
                                           ev, funded, p, tier_ticks, intervals)
            if exposure != _CLEAR:
                break
        for s in range(n):
            if phase[s] == _EMPTY:
                continue
            f, state = s // 5, states[s]
            if phase[s] == _EVAL and ev is not None:
                if tier_ticks is not None:
                    cash, status = books[s].cash, books[s].status
                    floor_rel = _ratchet(state.floor, cash, _DD, _LOCK)
                elif diagnostics is not None:
                    cash, floor_rel, status = eval_step_day(
                        d, state.cash, state.floor, A, ev.eo, ev.E, ev, intervals, False,
                        diagnostics[0][s, launched[s]:launched[s] + 1])
                elif state.cash == 0. and state.floor == -_DD:
                    cash, floor_rel, status = ev.first[d, 0], ev.first[d, 1], int(ev.first[d, 2])
                    if capacity:
                        for k in range(ev.eo[d], ev.eo[d + 1]):
                            if ev.first_exit[k] >= 0:
                                _record_interval(intervals, int(ev.fills[k, 0]), ev.first_exit[k], int(ev.E[k, 3]))
                else:
                    cash, floor_rel, status = eval_step_day(
                        d, state.cash, state.floor, A, ev.eo, ev.E, ev, intervals)
                idle[s] = 0 if cash - state.cash >= _ACTIVE_MIN else idle[s] + 1
                if not status and idle[s] >= p.inactivity_sessions:
                    inactive += 1
                    status = -1
                if not status:
                    states[s] = _Account(cash, floor_rel, 0., 0., 0, 0)
                    continue
                # Members with the same firm and launch date have identical
                # evaluations on this tape. Record the outcome once per group.
                resolved[f, launched[s]] = status
                first_resolved = min(first_resolved, launched[s])
                if status > 0:
                    passes += 1
                    phase[s], states[s], idle[s] = _FUNDED, _NEW, 0
                else:
                    fails += 1
                    phase[s], ready[s] = _EMPTY, j + 1 + p.rebuy_cooldown
                continue

            idle[s] += 1
            if j >= ready[s]:
                if _pausing(state, unpaid[f], paused[s], p):
                    paused[s] += 1
                    pauses += 1
                else:
                    traded += 1
                    if tier_ticks is not None:
                        net = books[s].net
                        state, amount = _finish_funded(state, p, books[s].cash, books[s].model, net)
                    else:
                        state, net, amount, _, _, _ = _funded_day(
                            d, eo, E, P, state, p, tick_size, point_value, max_micros, whole_ticks,
                            intervals, entries)
                    states[s] = state
                    if net >= _ACTIVE_MIN:
                        idle[s] = 0
                    if amount > 0:
                        approvals += _SPLIT * amount
                        payouts += 1
                        ready[s] = j + 1 + downtime
                        if state.paid == len(_CAPS):
                            p5[f] = True
                            phase[s] = _EMPTY
                            continue
                    if state.cash <= state.floor:
                        phase[s], ready[s] = _EMPTY, j + 1 + p.rebuy_cooldown
                        continue
            if idle[s] >= p.inactivity_sessions:
                inactive += 1
                phase[s], ready[s] = _EMPTY, j + 1 + p.rebuy_cooldown

        if capacity:
            exposure = _exposure_status(intervals)
            if exposure != _CLEAR:
                break
        for f in range(2):
            for start in range(first_resolved, j + 1):
                outcome = resolved[f, start]
                if outcome == 0:
                    continue
                resolved[f, start] = 0
                if outcome > 0:
                    if diagnostics is not None:
                        diagnostics[1][f, start] = streak[f]
                    streak[f] = 0
                else:
                    attempts += 1
                    streak[f] += 1
                    if streak[f] >= p.stop_after_fails:
                        firm_ready[f] = horizon
                    elif streak[f] == p.freeze_after_fails:
                        firm_ready[f] = max(firm_ready[f], j + 1 + p.freeze_sessions)
            if p5[f]:
                until = horizon if p.post_p5_close_firm else j + 1 + _REENTRY
                firm_ready[f] = max(firm_ready[f], until)
                if p.sibling_closure_on_p5:
                    for s in range(f * 5, min(n, f * 5 + 5)):
                        if phase[s] != _EMPTY:
                            closures += 1
                            phase[s] = _EMPTY
        if approvals > 0:
            wallet, settled, escrow, pending = _bank_approval(
                approvals, bank, j, p.settlement_lag, wallet, settled, fees, escrow, tax, p.tax_deduct_fees, pending)

    if diagnostics is not None:
        diagnostics[1][:, horizon] = streak

    # Only live funded slots retain tickets and equity. Neither enters cash.
    tickets = 0
    equity = 0.
    for s in range(n):
        if phase[s] == _FUNDED:
            tickets += len(_CAPS) - states[s].paid
            equity += states[s].cash
    cheapest = fees_by_firm[0] if locked or n < 10 else min(fees_by_firm)
    ruined = insolvent or (not p.start_funded and not np.any(phase) and pending == 0.
                           and wallet + 1e-9 < cheapest)
    withdrawals = 0.  # All spendable receipts stay in the owner wallet.
    return FleetResult(wallet - opening + withdrawals, settled, pending, fees, vps, escrow,
                       wallet, low, withdrawals, peak, 1. if ruined else 0., 1. if payouts == 0 else 0.,
                       float(tickets), equity, float(passes), float(fails), float(payouts),
                       float(attempts), float(pauses), float(closures), float(retired),
                       float(inactive), float(traded)), exposure


def _fleet_terms(session_seq, A, eo, E, P, ev, policy, instrument, max_micros):
    _validate(A, eo, E, P, ev, policy)
    if np.any(session_seq < 0) or np.any(session_seq >= len(A)):
        raise ValueError("Session index outside the precomputed grid")
    if ev is not None:
        if ((instrument is not None and (instrument.tick_size, instrument.point_value) != (ev.tick_size, ev.point_value))
                or (max_micros is not None and max_micros != ev.max_micros)):
            raise ValueError("Evaluation and funded execution terms must match")
        return ev.tick_size, ev.point_value, ev.max_micros, ev.whole_ticks
    spec = instrument or _MNQ
    cap = _MAX_N if max_micros is None else max_micros
    if not 1 <= cap <= _MAX_N or cap != int(cap):
        raise ValueError("Invalid contract limit")
    return spec.tick_size, spec.point_value, int(cap), instrument is not None


def _fleet_inputs(seq, A, eo, E, P, ev, policy, instrument, max_micros, check_hedging):
    policy = policy._replace(fill_sleeves=_fill_scope(policy.max_fills_per_day, policy.fill_sleeves))
    tiered = isinstance(P, TierPricing)
    terms = _fleet_terms(seq, A, eo, E, None if tiered else P, ev, policy, instrument, max_micros)
    empty = np.empty(0, np.int64)
    if tiered:
        funded = P.funded
        if (ev is None or funded.eo is not eo or funded.E is not E or ev.max_micros != funded.max_micros
                or ev.real_fee != policy.real_rt_fee or funded.real_fee != policy.real_rt_fee
                or ev.internal != policy.internal_cost_per_micro or funded.internal != policy.internal_cost_per_micro
                or not np.isfinite(ev.fills).all() or not np.isfinite(funded.fills).all()):
            raise ValueError("Tiered execution must match both role tapes, fees and contract limits")
        capacity = 1 + policy.n_slots * max(np.diff(eo).max(initial=0), np.diff(ev.eo).max(initial=0))
        return funded.fills, ev, policy, (*terms, int(capacity) if check_hedging else 0), empty, P.ticks, funded
    if not check_hedging:
        return P, ev, policy, (*terms, 0), empty, None, None
    if (not seq.size or E.shape[1] < 4 or not np.isfinite(P[:, :3]).all()
            or (ev is not None and (len(ev.end) != len(A) or len(ev.O) != len(A)
                                    or not np.isfinite(ev.fills).all() or not np.isfinite(ev.first).all()))):
        raise ValueError("Invalid or unverifiable cross-account exposure")
    max_events = max(np.diff(eo).max(initial=0), np.diff(ev.eo).max(initial=0) if ev is not None else 0)
    return P, ev, policy, (*terms, 1 + policy.n_slots * int(max_events)), _funded_entries(eo, E, P, ev), None, None


def simulate_fleet_path(session_seq, A, eo, E, P, evals, policy, *, instrument: InstrumentSpec | None = None,
                        max_micros: int | None = None, check_hedging: bool = False):
    """Run one shared timeline. Set start_funded=True for one funded life per slot (evals may then be None).

    Counts refer to approvals. Pending dollars are split-adjusted and untaxed.
    Cooldowns skip full subsequent sessions. Peak draw counts replacement fees
    only. Retained equity is signed funded cash relative to the original balance.
    """
    inputs = _fleet_inputs(
        session_seq, A, eo, E, P, evals, policy, instrument, max_micros, check_hedging)
    row, exposure = _run_fleet(session_seq, A, eo, E, *inputs)
    _require_clear_exposure(exposure)
    return row


def evaluation_diagnostics(session_seq, A, eo, E, P, evals, policy):
    """Trace first-stop room per launch and consecutive failed launch groups on a historical path."""
    if isinstance(P, TierPricing) or policy.start_funded:
        raise ValueError("Expected an evaluation start under historical costs")
    inputs = _fleet_inputs(session_seq, A, eo, E, P, evals, policy, None, None, True)
    rooms = np.full((policy.n_slots, len(session_seq)), np.nan)
    streaks = np.zeros((2, len(session_seq) + 1), dtype=np.int64)
    row, exposure = _run_fleet(session_seq, A, eo, E, *inputs, (rooms, streaks))
    _require_clear_exposure(exposure)
    return dict(fresh_stop_rooms=rooms[np.isfinite(rooms)].tolist(),
                failure_streaks=streaks[streaks > 0].tolist(),
                eval_passes=int(row.eval_passes), eval_fails=int(row.eval_fails))


def simulate_fleet_batch(session_seqs, A, eo, E, P, evals, policy, *, instrument: InstrumentSpec | None = None,
                         max_micros: int | None = None, check_hedging: bool = False):
    """B independent fleets in FLEET_COLUMNS order. Set NUMBA_NUM_THREADS=4."""
    inputs = _fleet_inputs(
        session_seqs, A, eo, E, P, evals, policy, instrument, max_micros, check_hedging)
    out, exposure = _fleet_batch(session_seqs, A, eo, E, *inputs)
    _require_clear_exposure(exposure.max(initial=_CLEAR))
    return out


def check_cross_account_hedging(session_seqs, A, eo, E, P, evals, policy, **kwargs):
    """Verify actual simultaneous exposure on one or more complete fleet paths."""
    seqs = np.asarray(session_seqs)
    if seqs.ndim not in (1, 2) or not seqs.size:
        raise ValueError("Expected nonempty fleet paths for cross-account exposure")
    simulate = simulate_fleet_path if seqs.ndim == 1 else simulate_fleet_batch
    simulate(seqs, A, eo, E, P, evals, policy, check_hedging=True, **kwargs)
    return True


@njit(parallel=True, cache=True)
def _fleet_batch(session_seqs, A, eo, E, P, evals, policy, terms, entries, tier_ticks, funded):
    out = np.empty((len(session_seqs), len(FLEET_COLUMNS)))
    exposure = np.empty(len(session_seqs), np.int8)
    for b in prange(len(session_seqs)):
        row, exposure[b] = _run_fleet(session_seqs[b], A, eo, E, P, evals, policy, terms, entries, tier_ticks, funded)
        for col in range(len(FLEET_COLUMNS)):
            out[b, col] = row[col]
    return out, exposure
