"""Synthetic-only cache of contiguous v48 evaluation prefixes."""

import numpy as np
from numba import njit, prange
from harness.fleet_sim import eval_step_day, _funded_day, _NEW, _settle


@njit(cache=True)
def eval_cache(A, eo, E, ev):
    cache = np.zeros((len(A), 64, 4))
    for d in range(len(A)):
        cash, fl, idle = 0.0, -2000.0, 0
        for length in range(1, min(len(A) - d, 63) + 1):
            cash2, fl, status = eval_step_day(d + length - 1, cash, fl, A, eo, E, ev)
            idle = 0 if cash2 - cash >= 1 else idle + 1
            cash = cash2
            if not status and idle >= 21:
                status = -1
            cache[d, length, 0] = cash
            cache[d, length, 1] = fl
            cache[d, length, 2] = idle
            cache[d, length, 3] = status
            if status:
                break
    return cache


@njit(cache=True)
def resolve_eval(seq, j, A, eo, E, ev, cache):
    d = seq[j]
    length = 1
    while True:
        status = int(cache[d, length, 3])
        if status:
            return j + length - 1, status
        if j + length == 252:
            return 252, 0
        if length == 63 or seq[j + length] != d + length:
            break
        length += 1
    cash = cache[d, length, 0]
    fl = cache[d, length, 1]
    idle = int(cache[d, length, 2])
    for k in range(j + length, 252):
        cash2, fl, status = eval_step_day(seq[k], cash, fl, A, eo, E, ev)
        idle = 0 if cash2 - cash >= 1 else idle + 1
        cash = cash2
        if not status and idle >= 21:
            status = -1
        if status:
            return k, status
    return 252, 0


@njit(cache=True)
def _sync(seq, A, eo, E, P, ev, p, cache):
    # All five move together. Two buys at most even if the first fails on day 0.
    wallet = low = 5000.0
    settled = fees = escrow = 0.0
    j = month = count = 0
    while j < 252:
        # Purchases occur after this morning's VPS, before trading.
        while month < (j + 1) // 21:
            month += 1
            wallet -= 50.0
        for s in range(5):
            wallet -= p.lucid_eval_fee
            fees += p.lucid_eval_fee
        low = min(low, wallet)
        end, status = resolve_eval(seq, j, A, eo, E, ev, cache)
        j = end + 1
        if status < 0:
            j += 126
            continue
        state = _NEW
        idle = 0
        while j < 252:
            if state.cash - state.floor < 400.0:
                j += 127
                break
            state, net, amount, _, _, _ = _funded_day(
                seq[j], eo, E, P, state, p, 0.25, 2.0, 40, False
            )
            idle = 0 if net >= 1.0 else idle + 1
            if amount > 0.0:
                count += 5
                if j + 2 < 252:
                    while month < (j + 2) // 21:
                        month += 1
                        wallet -= 50.0
                    low = min(low, wallet)
                    receipt = 0.0
                    for s in range(5):
                        receipt += 0.90 * amount
                    wallet, settled, escrow = _settle(
                        receipt, wallet, settled, fees, escrow, 0.39, True
                    )
                if state.paid == 5:
                    j = 252
                    break
                j += 1
                idle += 1
            if state.cash <= state.floor or idle >= 21:
                j += 127
                break
            j += 1
    while month < 12:
        month += 1
        wallet -= 50.0
    return wallet - 5000.0, min(low, wallet), (1.0 if low < 0.0 else 0.0), float(count)


@njit(parallel=True, cache=True)
def synchronized(seqs, A, eo, E, P, ev, p, cache):
    out = np.empty((len(seqs), 4))
    for i in prange(len(seqs)):
        row = _sync(seqs[i], A, eo, E, P, ev, p, cache)
        for k in range(4):
            out[i, k] = row[k]
    return out
