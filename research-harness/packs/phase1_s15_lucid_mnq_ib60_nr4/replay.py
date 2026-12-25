"""Specialization for the fixed, synchronous synthetic fleet. See parity checks in calibrate.py."""

import numpy as np
from numba import njit, prange
from harness import fleet_sim as fleet


@njit
def _sync(year, A, eo, E, P, ev, p):
    # Each launch buys all five. Even two launches at list plus a year of VPS
    # cost only $2,830, so wallet checks cannot split or halt this cohort.
    wallet = low = p.opening_wallet
    settled = fees = escrow = payouts = 0.0
    j = 0
    while j < 252:
        for _ in range(5):
            wallet -= p.lucid_eval_fee
            fees += p.lucid_eval_fee
        low = min(low, wallet - ((j + 1) // 21) * p.vps_monthly_usd)
        cash, floor = 0.0, -fleet._DD
        idle = 0
        passed = False
        while j < 252:
            d = year[j]
            prev = cash
            if cash == 0.0 and floor == -fleet._DD:
                cash, floor, status = ev.first[d, 0], ev.first[d, 1], int(ev.first[d, 2])
            else:
                cash, floor, status = fleet.eval_step_day(d, cash, floor, A, eo, E, ev)
            idle = 0 if cash - prev >= fleet._ACTIVE_MIN else idle + 1
            j += 1
            if status or idle >= p.inactivity_sessions:
                passed = status > 0
                break
        if passed:
            state = fleet._NEW
            idle = 0
            ready = j
            while j < 252:
                d = year[j]
                j += 1
                if state.cash - state.floor < p.stuck_room_fixed:
                    break
                idle += 1
                if j - 1 >= ready:
                    state, net, amount, _, _, _ = fleet._funded_day(d, eo, E, P, state, p)
                    if net >= fleet._ACTIVE_MIN:
                        idle = 0
                    if amount > 0:
                        payouts += 5
                        ready = j + p.payout_downtime_sessions
                        due = j - 1 + p.settlement_lag
                        if due < 252:
                            # No other fee can intervene before settlement. Book
                            # monthly VPS cumulatively when the wallet can bottom.
                            low = min(low, wallet - (due // 21) * p.vps_monthly_usd)
                            receipt = 0.0
                            for _ in range(5):
                                receipt += fleet._SPLIT * amount
                            wallet, settled, escrow = fleet._settle(
                                receipt, wallet, settled, fees, escrow, p.tax_rate, p.tax_deduct_fees
                            )
                        if state.paid == 5:
                            j = 252
                            break
                    if state.cash <= state.floor:
                        break
                if idle >= p.inactivity_sessions:
                    break
        j += p.rebuy_cooldown
    wallet -= 12 * p.vps_monthly_usd
    return wallet - p.opening_wallet, min(low, wallet), payouts


@njit(parallel=True)
def synchronized(years, A, eo, E, P, ev, p):
    out = np.zeros((len(years), 4))
    for i in prange(len(years)):
        out[i, 0], out[i, 1], out[i, 3] = _sync(years[i], A, eo, E, P, ev, p)
        out[i, 2] = 1.0 if out[i, 1] < 0.0 else 0.0
    return out
