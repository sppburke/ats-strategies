"""Synthetic 252-session shortcut for the unchanged five-slot Lucid incumbent."""

import numpy as np
from numba import njit, prange

from harness.fleet_sim import (
    _ACTIVE_MIN,
    _EMPTY,
    _EVAL,
    _FUNDED,
    _NEW,
    _SPLIT,
    _funded_day,
    _settle,
)
from fast_eval import resolve_eval


@njit(cache=True)
def _path(seq, A, eo, E, P, ev, p, cache):
    wallet = low = 5000.0
    fees = settled = escrow = bank1 = bank2 = 0.0
    fee = p.lucid_eval_fee
    insolvent = False
    states = [_NEW for _ in range(5)]
    # Rows are slot attributes, with space for today's five ordered resolutions.
    slots = np.zeros((9, 5), np.int64)
    phase, ready, idle, paused = slots[0], slots[1], slots[2], slots[3]
    launch, end, outcome, starts, outcomes = (
        slots[4],
        slots[5],
        slots[6],
        slots[7],
        slots[8],
    )
    n = 1
    canary = streak = firm_ready = payouts = j = 0
    while j < 252:
        if bank1 > 0.0:
            wallet, settled, escrow = _settle(
                bank1, wallet, settled, fees, escrow, p.tax_rate, True
            )
            if n == 1:
                n = 5
                for s in range(1, 5):
                    ready[s] = max(s * 3, j + (s - 1) * 3)
        bank1, bank2 = bank2, 0.0
        if j % 21 == 20:
            wallet -= 50.0
            insolvent |= wallet < -1e-9

        unpaid = False
        bought = False
        finish = status = 0
        for s in range(n):
            if phase[s] == _FUNDED:
                if states[s].cash - states[s].floor < p.stuck_room_fixed:
                    phase[s], ready[s] = _EMPTY, j + 4
                elif states[s].paid == 0:
                    unpaid = True
            elif (
                phase[s] == _EMPTY
                and not insolvent
                and j >= ready[s]
                and j >= firm_ready
                and (n == 5 or canary < 4)
                and wallet + 1e-9 >= fee
            ):
                wallet -= fee
                fees += fee
                if n == 1:
                    canary += 1
                if not bought:
                    finish, status = resolve_eval(seq, j, A, eo, E, ev, cache)
                    bought = True
                launch[s], end[s], outcome[s] = j, finish, status
                phase[s], idle[s], paused[s] = _EVAL, 0, 0
        low = min(low, wallet)

        resolved = 0
        close_firm = False
        funded = False
        for s in range(n):
            if phase[s] == _EMPTY:
                continue
            if phase[s] == _EVAL:
                if j != end[s]:
                    continue
                if outcome[s] > 0:
                    phase[s], states[s] = _FUNDED, _NEW
                    funded = True
                else:
                    phase[s], ready[s] = _EMPTY, j + 4
                # Only one outcome per launch group, in launch-date order.
                pos = 0
                while pos < resolved and starts[pos] < launch[s]:
                    pos += 1
                if pos == resolved or starts[pos] != launch[s]:
                    for k in range(resolved, pos, -1):
                        starts[k], outcomes[k] = starts[k - 1], outcomes[k - 1]
                    starts[pos], outcomes[pos] = launch[s], outcome[s]
                    resolved += 1
                continue

            idle[s] += 1
            if j >= ready[s]:
                if states[s].paid == 4 and unpaid and paused[s] < 10:
                    paused[s] += 1
                else:
                    state, net, amount, _, _, _ = _funded_day(
                        seq[j],
                        eo,
                        E,
                        P,
                        states[s],
                        p,
                        ev.tick_size,
                        ev.point_value,
                        ev.max_micros,
                        ev.whole_ticks,
                    )
                    states[s] = state
                    if net >= _ACTIVE_MIN:
                        idle[s] = 0
                    if amount > 0.0:
                        bank2 += _SPLIT * amount
                        payouts += 1
                        ready[s] = j + 2
                        if state.paid == 5:
                            close_firm = True
                            continue
                    if state.cash <= state.floor:
                        phase[s], ready[s] = _EMPTY, j + 4
                        continue
            if idle[s] >= 21:
                phase[s], ready[s] = _EMPTY, j + 4
            else:
                funded = True

        for k in range(resolved):
            if outcomes[k] > 0:
                streak = 0
            else:
                streak += 1
                if streak >= 3:
                    firm_ready = 252
                elif streak == 2:
                    firm_ready = max(firm_ready, j + 6)
        if close_firm:
            firm_ready = 252
            phase[:] = _EMPTY
            funded = False

        j += 1
        if not funded and bank1 == 0.0 and bank2 == 0.0:
            # Jump to the next buy or evaluation resolution. Debit each skipped
            # VPS bill separately to retain the reference floating point order.
            nxt = 252
            can_buy = (
                not insolvent
                and (n == 5 or canary < 4)
                and wallet + 1e-9 >= fee
                and firm_ready < 252
            )
            for s in range(n):
                if phase[s] == _EVAL:
                    nxt = min(nxt, end[s])
                elif can_buy:
                    nxt = min(nxt, max(ready[s], firm_ready, j))
            for k in range(j // 21, nxt // 21):
                wallet -= 50.0
            low = min(low, wallet)
            insolvent |= wallet < -1e-9
            j = nxt

    alive = False
    for s in range(n):
        alive |= phase[s] != _EMPTY
    ruined = insolvent or (
        not alive and bank1 == 0.0 and bank2 == 0.0 and wallet + 1e-9 < fee
    )
    return wallet - 5000.0, low, (1.0 if ruined else 0.0), float(payouts)


@njit(cache=True, parallel=True)
def incumbent(seqs, A, eo, E, P, ev, p, cache):
    """Return owner cash, wallet low, ruin and payout count for each path."""
    out = np.empty((len(seqs), 4))
    for i in prange(len(seqs)):
        row = _path(seqs[i], A, eo, E, P, ev, p, cache)
        for k in range(4):
            out[i, k] = row[k]
    return out
