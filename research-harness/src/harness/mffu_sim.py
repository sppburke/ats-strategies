"""MyFundedFutures Rapid EOD $50K v3 evaluation and preset-21 funded accounts.

Use the common event tape with the 15:05 Chicago ceiling on both books and
news_flatten_m on funded paths only. The batch output uses FLEET_COLUMNS.
"""

import json
from dataclasses import dataclass, field
from math import ceil, floor, isfinite
from typing import NamedTuple

import numpy as np
from numba import njit, prange

from . import fleet_sim as fleet
from .sim_core import _funded_size, _native_ticks, _ratchet


MFFU = json.loads((fleet._FIRMS / "myfundedfutures_50k.json").read_text(encoding="utf-8"))
_E, _F, _V3 = MFFU["eval"], MFFU["funded"], MFFU["strategy_v3_defaults"]
_FEE, _MAX_N = _E["fee_promo_usd"], _E["max_micros"]
_PASS, _AIM = _E["pass_profit_usd"], _V3["eval_bot_target_usd"]
_DD, _LOCK = _E["trailing_dd_usd"], _E["floor_lock_usd"]
_DAYS, _CONSISTENCY = _E["eval_min_trading_days"], _E["eval_consistency_max_best_day_frac"]
_EVAL_RISK, _DAY_CAP = _V3["eval_risk_frac"], _V3["eval_daily_target_cap_usd"]
_ENTRY_STOP, _ENTRIES = _V3["eval_daily_entry_stop_usd"], _V3["eval_max_entries_per_slot"]
_BUFFER, _RESERVE = _F["buffer_usd"], _V3["funded_strategic_reserve_usd"]
_MIN_REQUEST, _MIN_CYCLE = _F["min_request_usd"], _F["min_cycle_profit_usd"]
_SPLIT, _MAX_SLOTS = _F["trader_split"], _F["max_funded_accounts"]
_PAD = _V3["funded_tier1_news_pad_min"]
_ABANDON, _DEAD, _STUCK = 300., 60., 400.
_CASH_EPS = 1e-6
SAFETY_FLAT = 1325

# FastFunded50K_MFFU v3 LoadTier1Calendar. The two 2027-11-17 listings
# share one guard. Times are bar-close minutes from 17:00 Chicago.
_RELEASES = {
    "FOMC statement": (1200, """
        2026-01-28 2026-03-18 2026-04-29 2026-06-17 2026-07-29 2026-09-16 2026-10-28 2026-12-09
        2027-01-27 2027-03-17 2027-04-28 2027-06-09 2027-07-28 2027-09-15 2027-11-17"""),
    "FOMC minutes": (1200, """
        2026-02-18 2026-04-08 2026-05-20 2026-07-08 2026-08-19 2026-10-07 2026-11-18 2026-12-30
        2027-02-17 2027-04-07 2027-05-19 2027-06-30 2027-08-18 2027-10-06 2027-11-17 2027-12-08"""),
    "CPI": (870, """
        2026-12-10 2027-01-13 2027-02-11 2027-03-10 2027-04-13 2027-05-12 2027-06-10
        2027-07-14 2027-08-11 2027-09-14 2027-10-14 2027-11-10 2027-12-10"""),
    "NFP": (870, """
        2026-12-04 2027-01-08 2027-02-05 2027-03-05 2027-04-02 2027-05-07 2027-06-04
        2027-07-02 2027-08-06 2027-09-03 2027-10-08 2027-11-05 2027-12-03"""),
}
_NEWS = {(date, minute) for minute, dates in _RELEASES.values() for date in dates.split()}
_BY_DATE = {date: tuple(sorted(m for d, m in _NEWS if d == date)) for date, _ in _NEWS}
_ALL_CATEGORIES_FROM = max(min(dates.split()) for _, dates in _RELEASES.values())


def news_minutes(date: str) -> tuple[int, ...]:
    return _BY_DATE.get(str(date), ())


def news_coverage_status(first_date: str, last_date: str) -> str:
    """CPI and payrolls first appear in December 2026, after the research cutoff."""
    if _ALL_CATEGORIES_FROM <= str(first_date) <= str(last_date) <= _V3["funded_news_schedule_valid_through"]:
        return "COMPLETE"
    return "INCOMPLETE_HISTORICAL_NEWS"


def news_flatten_m(dates, E, O=None) -> np.ndarray:
    """Per-event funded exit ceilings. Zero vetoes submission or a late fill."""
    limits = np.full(len(E), SAFETY_FLAT, np.int64)
    for k, row in enumerate(E):
        d, decision = int(row[0]), int(row[1])
        for release in news_minutes(dates[d]):
            if decision > release + _PAD:
                continue
            block = release - _PAD - 1
            # Bar m+1 opens at the instant bar m closes. A missing open can
            # move that instant inside the entry blackout.
            if decision >= block or (O is not None and not np.isfinite(O[d, decision + 1:block + 1]).any()):
                limits[k] = 0
            else:
                limits[k] = release - _PAD
            break
    return limits


_DEFAULT = fleet.FleetPolicy()


@dataclass(frozen=True)
class MffuPolicy:
    """Wallet assumptions. Buy available slots together, replace next session."""

    n_slots: int = _MAX_SLOTS
    opening_wallet: float = 5000.
    settlement_days: int = _DEFAULT.settlement_lag
    vps_monthly_usd: float = _DEFAULT.vps_monthly_usd
    tax_rate: float = field(init=False, default=_DEFAULT.tax_rate)
    eval_fee: float = field(init=False, default=_FEE)
    eval_fee_provenance: str = field(init=False, default=f"provisional promotional fee as of {_E['fee_promo_as_of']}")
    fee_verified: bool = field(init=False, default=not MFFU["provisional_fee"])
    balance_basis: str = field(init=False, default="provisional_zero")

    def __post_init__(self):
        if (type(self.n_slots) is not int or not 1 <= self.n_slots <= _MAX_SLOTS
                or type(self.settlement_days) is not int or self.settlement_days < 0
                or not isfinite(self.opening_wallet) or self.opening_wallet < 0
                or not isfinite(self.vps_monthly_usd) or self.vps_monthly_usd < 0):
            raise ValueError("Invalid MFFU fleet policy")


class _Account(NamedTuple):
    confirmed_profit: float
    model_profit: float
    floor: float
    trade_days: int
    best_day: float
    paid: int
    last_post_payout: float


_NEW = _Account(0., 0., -_DD, 0, 0., 0, 0.)


@njit
def _eval_size(st, native_target, x, floor_rel, today, tick_dollars, cost, held, max_micros, risk_scale=1.0):
    if st < 2 or today >= _ENTRY_STOP - _CASH_EPS or not risk_scale > 0:
        return 0, 0
    room, risk = x - floor_rel, st * tick_dollars
    fit = floor((room - _DEAD) / (risk + held))
    if fit < 1:
        return 0, 0
    n = min(max_micros, fit, floor(_EVAL_RISK * risk_scale * room / risk))
    if n < 1 and risk <= .35 * risk_scale * room:
        n = 1
    goal = _AIM - x
    if goal <= _CASH_EPS:
        n, goal = 1, 25.
    elif _DAY_CAP - today < goal - _CASH_EPS:
        goal = _DAY_CAP - today
        if goal < 150. - _CASH_EPS:
            return 0, 0
        n = min(n, max(1, floor(goal / (.65 * risk))))
    if n < 1:
        return 0, 0
    tg = ceil((goal + n * cost) / (n * tick_dollars) - 1e-9)
    return n, min(tg, native_target) if native_target > 0 else tg


@njit
def _eval_day(d, A, eo, E, ev, state):
    """Reconcile at the open and test the firm rules on each completed trade."""
    cash = model = state.confirmed_profit
    if cash - state.floor < _ABANDON - _CASH_EPS:
        return state, -1
    tick_dollars = ev.tick_size * ev.point_value
    held = max(ev.internal, ev.real_fee)
    submissions = np.zeros(len(ev.timed), np.int64)
    busy = -1
    best, days = state.best_day, state.trade_days
    status = 0
    has_ext = E.shape[1] >= 10
    for k in range(eo[d], eo[d + 1]):
        m, typ, side = int(E[k, 1]), int(E[k, 2]), int(E[k, 3])
        if m < busy or submissions[typ] >= _ENTRIES or m >= ev.cutoff_m[k] or not isfinite(ev.O[d, m]):
            continue
        st, tg = int(E[k, 4]), int(E[k, 5])
        be_t = 0
        tr_t = 0
        r_scale = 1.0
        if ev.incumbent_flag[k]:
            if ev.fills[k, 0] < 0:
                continue
            ns, nt = _native_ticks(typ, side, st, tg)
            share = .30 if typ == 2 else .20
            st, tg = min(floor(share * A[d] / ev.tick_size + 1e-9), int(ns)), int(nt)
        elif has_ext:
            be_t, tr_t = int(E[k, 7]), int(E[k, 8])
            r_scale = E[k, 9] / 10000.0
        n, target = _eval_size(st, tg, min(model, cash), state.floor,
                               max(model, cash) - state.confirmed_profit, tick_dollars,
                               ev.internal, held, min(ev.max_micros, _MAX_N), r_scale)
        if not n:
            continue
        submissions[typ] += 1
        if ev.fills[k, 0] < 0:
            continue
        busy, gross = fleet._eval_walk(ev, d, k, typ, side, st, target, float(tg) if tg > 0 else np.inf, be_t, tr_t)
        model += n * (gross - ev.internal)
        cash += n * (gross - ev.real_fee)
        days = state.trade_days + 1
        # Freeze only prior sessions. A second loss can lower today's best.
        best = max(state.best_day, cash - state.confirmed_profit)
        if cash >= _PASS - _CASH_EPS and days >= _DAYS and best <= _CONSISTENCY * cash + _CASH_EPS:
            status = 1
            break
        if cash <= state.floor + 1. + _CASH_EPS:
            status = -1
            break
    floor_rel = _ratchet(state.floor, cash, _DD, _LOCK)
    if cash - floor_rel < _ABANDON - _CASH_EPS:
        status = -1
    return _Account(cash, model, floor_rel, days, best, 0, 0.), status


@njit
def _funded_day_end(state, cash, model):
    floor_rel = _ratchet(state.floor, cash, _DD, _LOCK)
    x = min(cash, model)
    paid, last = state.paid, state.last_post_payout
    amount = x - _BUFFER - _RESERVE
    if (amount >= _MIN_REQUEST - _CASH_EPS and (paid == 0 or x - last >= _MIN_CYCLE - _CASH_EPS)
            and x - amount > floor_rel + _CASH_EPS):
        cash -= amount
        model -= amount
        amount = max(amount, _MIN_REQUEST)
        last = cash
        paid += 1
    else:
        amount = 0.
    return _Account(cash, model, floor_rel, 0, 0., paid, last), amount


@njit
def _funded_day(d, eo, E, P, ev, state):
    cash = model = state.confirmed_profit
    risk_frac = .10 if state.floor >= _LOCK - _CASH_EPS else .075
    held = max(ev.internal, ev.real_fee)
    busy = -1
    has_ext = E.shape[1] >= 10
    for k in range(eo[d], eo[d + 1]):
        if P[k, 0] <= 0 or E[k, 1] < busy:
            continue
        room = min(cash, model) - state.floor
        scale = (E[k, 9] / 10000.0) if has_ext else 1.0
        n, _, _ = _funded_size(P[k, 0], np.inf, 0., room, risk_frac * scale, .20 * scale, 100.,
                               min(ev.max_micros, _MAX_N), ev.internal, held, ev.tick_size, ev.point_value)
        if not n:
            continue
        busy = int(P[k, 1])
        gross = fleet._gross_dollars(P[k, 2], ev.tick_size, ev.point_value, ev.whole_ticks)
        cash += n * (gross - ev.real_fee)
        model += n * (gross - ev.internal)
        if cash <= state.floor + _CASH_EPS:
            break
    return _funded_day_end(state, cash, model)


@njit(cache=True)
def _path(seq, A, eo, E, P, ev, slots, opening, lag, monthly, tax):
    states = [_NEW for _ in range(slots)]
    phase = np.zeros(slots, np.int8)
    bank = np.zeros(len(seq))
    wallet = low = opening
    settled = fees = vps = escrow = pending = 0.
    passes = fails = payouts = retired = funded_sessions = 0
    for j in range(len(seq)):
        d = seq[j]
        if bank[j] > 0:
            wallet, settled, escrow = fleet._settle(bank[j], wallet, settled, fees, escrow, tax, True)
        if (j + 1) % 21 == 0:
            wallet -= monthly
            vps += monthly
        approvals = 0.
        for s in range(slots):
            if phase[s] == fleet._EMPTY and low >= -_CASH_EPS and wallet >= _FEE - _CASH_EPS:
                wallet -= _FEE
                fees += _FEE
                phase[s], states[s] = fleet._EVAL, _NEW
            if phase[s] == fleet._EVAL:
                state, status = _eval_day(d, A, eo, E, ev, states[s])
                states[s] = state
                if status > 0:
                    passes += 1
                    phase[s], states[s] = fleet._FUNDED, _NEW
                elif status < 0:
                    fails += 1
                    phase[s] = fleet._EMPTY
            elif phase[s] == fleet._FUNDED:
                funded_sessions += 1
                state, amount = _funded_day(d, eo, E, P, ev, states[s])
                states[s] = state
                if amount > 0:
                    approvals += _SPLIT * amount
                    payouts += 1
                if state.confirmed_profit - state.floor < _STUCK - _CASH_EPS:
                    retired += int(state.confirmed_profit > state.floor + _CASH_EPS)
                    phase[s] = fleet._EMPTY
        low = min(low, wallet)
        if approvals > 0:
            wallet, settled, escrow, pending = fleet._bank_approval(
                approvals, bank, j, lag, wallet, settled, fees, escrow, tax, True, pending)
    equity = 0.
    for s in range(slots):
        if phase[s] == fleet._FUNDED:
            equity += states[s].confirmed_profit
    ruined = low < -_CASH_EPS or (not np.any(phase) and pending == 0. and wallet < _FEE - _CASH_EPS)
    return fleet.FleetResult(wallet - opening, settled, pending, fees, vps, escrow, wallet, low,
                             0., 0., 1. if ruined else 0., 1. if not payouts else 0., 0., equity, float(passes),
                             float(fails), float(payouts), 0., 0., 0., float(retired), 0., float(funded_sessions))


@njit(parallel=True)
def _batch(seqs, A, eo, E, P, ev, slots, opening, lag, monthly, tax):
    out = np.empty((len(seqs), len(fleet.FLEET_COLUMNS)))
    for b in prange(len(seqs)):
        row = _path(seqs[b], A, eo, E, P, ev, slots, opening, lag, monthly, tax)
        for col in range(len(fleet.FLEET_COLUMNS)):
            out[b, col] = row[col]
    return out


def simulate_mffu_batch(session_seqs, A, eo, E, P, ev, policy=MffuPolicy()):
    """Return per-path bank cash, outlay inputs and counts for stats.annual_outcomes."""
    if (session_seqs.ndim != 2 or not np.issubdtype(session_seqs.dtype, np.integer)
            or np.any(session_seqs < 0) or np.any(session_seqs >= len(A))
            or len(eo) != len(A) + 1 or eo[0] != 0 or eo[-1] != len(E)
            or np.any(eo[1:] < eo[:-1]) or len(P) != len(E) or len(ev.fills) != len(E)):
        raise ValueError("Misaligned MFFU paths or session indices")
    return _batch(session_seqs, A, eo, E, P, ev, policy.n_slots, float(policy.opening_wallet),
                  policy.settlement_days, float(policy.vps_monthly_usd), policy.tax_rate)
