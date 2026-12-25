"""Exact five-identical-slot specialization for this study's candidate arms.

Identical launches, decisions and balances imply identical transitions, including P5.
Cooldown limits the cohort to two purchases, both affordable before any receipts.
No sibling can be unpaid at P4. Settlement precedes any subsequent approval.
"""

import numpy as np
import pack_env  # noqa: F401
from numba import njit, prange

from harness.fleet_sim import (
    _ACTIVE_MIN,
    _CAPS,
    _DD,
    _EMPTY,
    _EVAL,
    _FUNDED,
    _NEW,
    _SPLIT,
    _fleet_terms,
    _funded_day,
    _retirement_room,
    _settle,
    eval_step_day,
)


@njit
def _path(seq, A, eo, E, P, ev, p):
    end = len(seq)
    wallet = low = p.opening_wallet
    settled = fees = escrow = receipt = 0.0
    j = launch = ready = idle = payouts = 0
    vps_day, receipt_day = 20, end
    phase = _EMPTY
    state = _NEW
    cash, floor = 0.0, -_DD
    while j < end:
        if j == receipt_day:
            wallet, settled, escrow = _settle(
                receipt, wallet, settled, fees, escrow, p.tax_rate, p.tax_deduct_fees
            )
            receipt, receipt_day = 0.0, end
        if j == vps_day:
            wallet -= p.vps_monthly_usd
            vps_day += 21
            low = min(low, wallet)
        if phase == _EMPTY:
            if j < launch:
                j = min(launch, vps_day, receipt_day)
                continue
            for _ in range(5):
                wallet -= p.lucid_eval_fee
                fees += p.lucid_eval_fee
            low = min(low, wallet)
            phase, idle = _EVAL, 0
            cash, floor = 0.0, -_DD

        d = seq[j]
        if phase == _EVAL:
            old = cash
            if cash == 0.0 and floor == -_DD:
                cash, floor, status = ev.first[d, 0], ev.first[d, 1], int(ev.first[d, 2])
            else:
                cash, floor, status = eval_step_day(d, cash, floor, A, eo, E, ev)
            idle = 0 if cash - old >= _ACTIVE_MIN else idle + 1
            if status > 0:
                phase, state, idle, ready = _FUNDED, _NEW, 0, j + 1
            elif status < 0 or idle >= p.inactivity_sessions:
                phase, launch = _EMPTY, j + 1 + p.rebuy_cooldown
        elif state.cash - state.floor < _retirement_room(A[d], p, ev.tick_size, ev.point_value):
            phase, launch = _EMPTY, j + 1 + p.rebuy_cooldown
        else:
            idle += 1
            if j >= ready:
                state, net, amount, _, _, _ = _funded_day(
                    d, eo, E, P, state, p, ev.tick_size, ev.point_value, ev.max_micros, ev.whole_ticks
                )
                if net >= _ACTIVE_MIN:
                    idle = 0
                if amount > 0.0:
                    for _ in range(5):
                        receipt += _SPLIT * amount
                    payouts += 5
                    receipt_day = j + p.settlement_lag
                    ready = j + 1 + p.payout_downtime_sessions
            if state.paid == len(_CAPS):
                phase, launch = _EMPTY, end
            elif state.cash <= state.floor or idle >= p.inactivity_sessions:
                phase, launch = _EMPTY, j + 1 + p.rebuy_cooldown
        j += 1
        if phase == _EMPTY:
            j = min(launch, vps_day, receipt_day)
    # The budget guard below rules out insolvency and an unaffordable next ticket.
    ruined = low < -1e-9 or (phase == _EMPTY and receipt == 0.0 and wallet + 1e-9 < p.lucid_eval_fee)
    return wallet - p.opening_wallet, low, 1.0 if ruined else 0.0, float(payouts)


@njit(parallel=True)
def _batch(years, A, eo, E, P, ev, policy):
    out = np.empty((len(years), 4))
    for b in prange(len(years)):
        cash, low, ruined, payouts = _path(years[b], A, eo, E, P, ev, policy)
        out[b, 0], out[b, 1], out[b, 2], out[b, 3] = cash, low, ruined, payouts
    return out


def batch(years, A, eo, E, P, ev, policy):
    """Return net owner cash, minimum wallet, ruin flag and approval count."""
    p = policy
    if (
        years.ndim != 2
        or years.shape[1] != 252
        or p.n_slots != 5
        or p.canary_gate
        or p.stagger
        or p.start_funded
        or not p.post_p5_close_firm
        or p.rebuy_cooldown != 126
        or p.stop_after_fails < 2
        or (p.freeze_after_fails == 1 and p.freeze_sessions > p.rebuy_cooldown)
        or not 1 <= p.settlement_lag <= p.payout_downtime_sessions + 1
        or not p.opening_wallet > 11 * p.lucid_eval_fee + 12 * p.vps_monthly_usd
    ):
        raise ValueError("Synchronized candidate assumptions violated")
    _fleet_terms(years, A, eo, E, P, ev, p, None, None)
    return _batch(years, A, eo, E, P, ev, p)
