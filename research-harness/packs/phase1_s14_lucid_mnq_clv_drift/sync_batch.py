"""Stage 1 only. Skip identical sibling work and jump over the 126-session cooldown."""
import numpy as np
from numba import njit, prange
from harness.fleet_sim import _NEW, _funded_day, eval_step_day, _settle, simulate_fleet_batch


@njit
def _sync_path(seq, A, eo, E, P, ev, p):
    # All slots launch together and see the same history. A failed launch
    # consumes at least 127 days, so a third attempt and firm freezes are moot.
    j = purchases = payouts = 0
    settled = fees = escrow = 0.
    wallet = low = p.opening_wallet
    pending = 0.
    due = len(seq)
    months = 0
    while j < len(seq):
        purchases += 1
        wallet -= 5*p.lucid_eval_fee
        fees += 5*p.lucid_eval_fee
        low = min(low, wallet-(j//21-months)*50.)
        idle = 0
        cash, floor = 0., -2000.
        funded = False
        state = _NEW
        ready = j
        while j < len(seq):
            d = seq[j]
            if j == due:
                wallet, settled, escrow = _settle(pending, wallet, settled, fees, escrow, p.tax_rate, True)
                pending = 0.
            if (j+1)%21 == 0:
                wallet -= ((j+1)//21-months)*50.
                months = (j+1)//21
                low = min(low, wallet)
            j += 1
            if not funded:
                prev = cash
                if cash == 0. and floor == -2000.:
                    cash, floor, status = ev.first[d,0], ev.first[d,1], int(ev.first[d,2])
                else:
                    cash, floor, status = eval_step_day(d, cash, floor, A, eo, E, ev)
                idle = 0 if cash-prev >= 1 else idle+1
                if status == 1:
                    funded = True
                    idle = 0
                elif status < 0 or idle >= 21:
                    break
            else:
                if state.cash-state.floor < 400.:
                    break
                idle += 1
                if j-1 >= ready:
                    state, net, amount, _, _, _ = _funded_day(d, eo, E, P, state, p)
                    if net >= 1.:
                        idle = 0
                    if amount > 0:
                        payouts += 5
                        pending = 5*(.9*amount)
                        due = j+1
                        ready = j+1
                        if state.paid == 5:
                            j = len(seq)
                            break
                    if state.cash <= state.floor:
                        break
                if idle >= 21:
                    break
        j += 126
        if pending > 0. and due < len(seq):
            low = min(low, wallet-(due//21-months)*50.)
            wallet, settled, escrow = _settle(pending, wallet, settled, fees, escrow, p.tax_rate, True)
            pending = 0.
        wallet -= (min(j,len(seq))//21-months)*50.
        months = min(j,len(seq))//21
        low = min(low, wallet)
    return wallet-p.opening_wallet, p.opening_wallet-low, payouts


@njit(parallel=True, cache=True)
def _batch(years, A, eo, E, P, ev, p):
    result = np.zeros((len(years), 4))
    for i in prange(len(years)):
        cash, outlay, payouts = _sync_path(years[i], A, eo, E, P, ev, p)
        result[i,0], result[i,1], result[i,2] = cash, outlay, payouts
        # Even two full list-price launches plus VPS cannot exhaust $5000.
        result[i,3] = 1. if outlay >= p.opening_wallet - p.lucid_eval_fee else 0.
    return result


def reference(years, *args):
    raw = simulate_fleet_batch(years, *args)
    return np.column_stack((raw[:,0], 5000.-raw[:,7], raw[:,16], raw[:,10]))


def batch(years, *args):
    p = args[-1]
    assert (years.shape[1] == 252 and p.n_slots == 5 and p.stagger == 0 and not p.canary_gate
            and p.rebuy_cooldown == 126 and p.inactivity_sessions == 21 and p.settlement_lag == 2
            and p.payout_downtime_sessions == 1 and p.vps_monthly_usd == 50 and p.tax_deduct_fees
            and p.lucid_eval_fee <= 223 and p.opening_wallet == 5000 and p.post_p5_close_firm)
    result = _batch(years, *args)
    np.testing.assert_allclose(result[:32], reference(years[:32], *args), atol=1e-7, rtol=0.)
    return result
