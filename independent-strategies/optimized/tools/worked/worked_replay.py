"""Chronological, single-book execution replay; all cost arrays contain contract-ticks.

The event loop skips intervals with no working orders. Cash and signed inventory
changes are additive, so summing child cash flows and marking the net position at
each settlement gives exactly the same daily P&L as marking every open lot at
every observed minute. This avoids a price-path walk for every candidate size.
"""
import os
from pathlib import Path
from typing import NamedTuple

os.environ.setdefault("NUMBA_CACHE_DIR", str(Path(__file__).resolve().parent / ".numba"))
import numpy as np
import pandas as pd
from numba import njit


class Tape(NamedTuple):
    slot: np.ndarray
    wall_minute: np.ndarray
    day: np.ndarray
    mark: np.ndarray
    open: np.ndarray
    high: np.ndarray
    low: np.ndarray
    close: np.ndarray
    wcap: np.ndarray
    wreal: np.ndarray
    cap: np.ndarray
    ireal: np.ndarray
    local_one: np.ndarray
    j1: np.ndarray
    half_spread: np.ndarray
    stop_buffer: np.ndarray
    supported: np.ndarray


class Orders(NamedTuple):
    ek: np.ndarray
    xk: np.ndarray
    direction: np.ndarray
    xkind: np.ndarray
    entry: np.ndarray
    exit: np.ndarray
    gross_ticks: np.ndarray
    passive_room: np.ndarray
    gross_day: np.ndarray
    exit_unknown: np.ndarray


class Model(NamedTuple):
    tick: float
    tick_value: float
    fee: float
    anchored: bool
    yscale: float


# xkind encodes market, session deadline, stop and resting target, in that order.
ENTRY, MARKET, SESSION, STOP, TARGET, FALLBACK = range(6)
COSTS = ("spread", "impact", "fee", "delay", "stop_delay", "stop_buffer",
         "opportunity", "entry_delay", "target_drift", "stop_execution")


@njit(cache=True)
def _keep_active(active, count, remove):
    write = 0
    for j in range(count):
        if not remove[j]:
            active[write] = active[j]
            write += 1
    return write


@njit(cache=True)
def _simulate(tape, orders, model, n, T, cap_scale, delay_scale, adverse, trace,
              xs, entry_order, exit_order, day_end, fallback, clock_cutoff):
    nr = len(orders.ek)
    nm = len(tape.slot)
    nd = len(tape.mark)
    cash = np.zeros(nd)
    inventory_change = np.zeros(nd, dtype=np.int64)
    entered = np.zeros(nr, dtype=np.int64)
    exited = np.zeros_like(entered)
    missed = np.zeros(nr, dtype=np.bool_)
    stop_exited = np.zeros_like(entered)
    miss_kind = np.full(nr, -1)
    stop_minutes = np.full(nr, np.nan)
    # status: 1 unmatched/invalid, 2 missing forecast or price, 3 terminal residual
    status = np.zeros(nr, dtype=np.int64)
    unknown_day = np.full(nr, -1)
    costs = np.zeros((10, nr))
    active = np.empty(2 * nr + 1, dtype=np.int64)
    remove = np.empty(2 * nr + 1, dtype=np.bool_)
    # In-minute fills are priced after allocation to aggregate same-side impact.
    batch_trade = np.empty_like(active)
    batch_leg = np.empty_like(active)
    batch_qty = np.empty_like(active)
    batch_trace = np.empty_like(active)
    batch_compat = np.empty(2 * nr + 1, dtype=np.bool_)
    last_slot = np.full(2, -99999)
    prior_qty = np.zeros(2)
    frozen_j = np.zeros(2)
    epoch = np.zeros(2, dtype=np.int64)
    parent_epoch = np.full(2 * nr + 1, -1)
    trace_rows = []
    last_day = -1
    for tr in range(nr):
        if (orders.ek[tr] < 0 or orders.xk[tr] < orders.ek[tr] or
                not np.isfinite(orders.entry[tr])):
            status[tr] = 1
    pe = 0
    px = 0
    count = 0
    m = 0
    while m < nm:
        if count == 0:
            next_e = orders.ek[entry_order[pe]] if pe < len(entry_order) else nm
            next_x = xs[exit_order[px]] if px < len(exit_order) else nm
            m = min(next_e, next_x)
            if m >= nm:
                break
        while pe < len(entry_order) and orders.ek[entry_order[pe]] == m:
            tr = entry_order[pe]
            if status[tr] == 0:
                active[count] = tr
                count += 1
            pe += 1
        while px < len(exit_order) and xs[exit_order[px]] == m:
            tr = exit_order[px]
            if status[tr] == 0:
                active[count] = tr + nr
                count += 1
            px += 1
        slot = tape.slot[m]
        day = tape.day[m]
        planned = 0
        filled = 0
        instant_planned = instant_filled = 0
        # Sum accessible flow at a target only once for competing same-side orders.
        passive_used = np.zeros(2, dtype=np.int64)
        total = np.zeros(2, dtype=np.int64)
        children = np.zeros(2, dtype=np.int64)
        old_parent = np.zeros(2, dtype=np.bool_)
        batch_count = 0
        remove[:count] = False
        for priority in range(3):
            for index in range(count):
                event = active[index]
                tr = event % nr
                entry = event < nr
                # A declared clock can become active before a different exit signal
                # is received. The eventual exit label cannot price or accelerate
                # any child before that decision.
                xkind = 1 if m < orders.xk[tr] else orders.xkind[tr]
                is_stop = not entry and xkind == 2
                if priority != (2 if entry else (0 if is_stop else 1)):
                    continue
                if status[tr] != 0:
                    remove[index] = True
                    continue
                ek = orders.ek[tr]
                xk = orders.xk[tr]
                held = entered[tr] - exited[tr]
                if not entry and m >= xk and orders.exit_unknown[tr]:
                    status[tr] = 1 if tape.supported[m] else 2
                    unknown_day[tr] = day
                    remove[index] = True
                    continue
                if entry:
                    if (m >= xs[tr] or tape.day[ek] != day or slot >= tape.slot[ek] + T
                            or slot % 1380 > day_end[day]):
                        remove[index] = True
                        continue
                    left = n - entered[tr]
                    periods = tape.slot[ek] + T - slot
                    wanted = (left + periods - 1) // periods
                    leg = ENTRY
                else:
                    if held == 0:
                        remove[index] = True
                        continue
                    if xkind == 0:
                        deadline = min(tape.slot[xk] + T - 1, tape.slot[xk] // 1380 * 1380 + day_end[tape.day[xk]])
                    elif xkind == 1:
                        deadline = clock_cutoff[tr]
                    else:
                        deadline = tape.slot[xk]
                    if xkind == 3:
                        # Residual target lots are due at the first observed subsequent open.
                        next_open = fallback[tr]
                        session_end = tape.slot[xk] // 1380 * 1380 + day_end[tape.day[xk]]
                        deadline = min(tape.slot[next_open], session_end) if next_open < nm else session_end
                    deadline = min(deadline, clock_cutoff[tr])
                    if slot > deadline:
                        missed[tr] = True
                        if miss_kind[tr] < 0:
                            miss_kind[tr] = xkind
                    leg = xkind + 1
                    if xkind == 3 and m > xk:
                        leg = FALLBACK
                    periods = max(1, deadline - slot + 1) if xkind <= 1 else 1
                    wanted = (held + periods - 1) // periods
                side = int(orders.direction[tr]) * (1 if entry else -1)
                s = (side + 1) // 2
                if parent_epoch[event] == epoch[s]:
                    old_parent[s] = True
                if (day < 0 or not tape.supported[m] or not np.isfinite(tape.wcap[m]) or
                        not np.isfinite(tape.wreal[m]) or not np.isfinite(tape.half_spread[m])):
                    status[tr] = 2
                    unknown_day[tr] = day
                    remove[index] = True
                    continue
                cap = int(np.floor(cap_scale * tape.wcap[m]))
                real = int(np.floor(cap_scale * tape.wreal[m]))
                request = min(wanted, max(0, cap - planned))
                # A resting order is submitted for its full balance. Its observed queue
                # allocation never changes the forecast-only batch requests below.
                qty = min(request, max(0, real - filled))
                compat = (T == 1 and leg < TARGET and (m == ek if entry else m == xk)
                          and wanted <= tape.cap[m] - instant_planned)
                if leg == FALLBACK or compat:
                    if not np.isfinite(tape.cap[m]) or not np.isfinite(tape.ireal[m]):
                        status[tr] = 2
                        unknown_day[tr] = day
                        remove[index] = True
                        continue
                    request = min(request, max(0, int(tape.cap[m]) - instant_planned))
                    qty = min(request, qty, max(0, int(tape.ireal[m]) - instant_filled))
                    instant_planned += request
                    instant_filled += qty
                if leg == TARGET:
                    if not np.isfinite(orders.passive_room[tr]):
                        status[tr] = 2
                        unknown_day[tr] = day
                        remove[index] = True
                        continue
                    qty = min(qty, max(0, int(orders.passive_room[tr]) - passive_used[s]))
                    passive_used[s] += qty
                planned += request
                filled += qty
                if qty > 0:
                    if (leg != TARGET and (not np.isfinite(tape.local_one[m]) or not np.isfinite(tape.j1[m])
                                           or (leg == STOP and not np.isfinite(tape.stop_buffer[m])))):
                        status[tr] = 2
                        unknown_day[tr] = day
                        remove[index] = True
                        continue
                    if leg != TARGET:
                        total[s] += qty
                        children[s] += 1
                    if entry:
                        entered[tr] += qty
                    else:
                        exited[tr] += qty
                    if is_stop:
                        stop_exited[tr] += qty
                    if entered[tr] - exited[tr] == 0 and is_stop:
                        stop_minutes[tr] = tape.wall_minute[m] - tape.wall_minute[xk] + 1
                    batch_trade[batch_count] = tr
                    batch_leg[batch_count] = leg
                    batch_qty[batch_count] = qty
                    batch_compat[batch_count] = compat
                    batch_trace[batch_count] = len(trace_rows)
                    batch_count += 1
                    last_day = max(last_day, day)
                if entry:
                    if entered[tr] == n or periods == 1:
                        remove[index] = True
                else:
                    if exited[tr] == entered[tr]:
                        remove[index] = True
                    elif slot >= deadline:
                        missed[tr] = True
                        if miss_kind[tr] < 0:
                            miss_kind[tr] = xkind
                if trace:
                    trace_rows.append((tr, m, leg, request, qty, entered[tr]-exited[tr],
                                       np.nan, np.nan, np.nan, np.nan, np.nan))
        rate = np.zeros(2)
        for s in range(2):
            q = total[s]
            if q == 0:
                continue
            if last_slot[s] // 1380 != slot // 1380 or (slot - last_slot[s] > 5 and not old_parent[s]):
                prior_qty[s] = 0.
                frozen_j[s] = tape.j1[m]
                epoch[s] += 1
            Q = prior_qty[s]
            j = frozen_j[s] * ((Q + q)**1.5 - Q**1.5) / q
            rate[s] = max(tape.local_one[m] * np.sqrt(q), j)
            if model.anchored:
                rate[s] = model.yscale * max(0., rate[s] - max(tape.local_one[m], frozen_j[s]))
            prior_qty[s] += q
            last_slot[s] = slot
        for i in range(batch_count):
            tr = batch_trade[i]
            leg = batch_leg[i]
            q = batch_qty[i]
            entry = leg == ENTRY
            event = tr if entry else tr + nr
            side = int(orders.direction[tr]) * (1 if entry else -1)
            s = (side + 1) // 2
            booked = orders.entry[tr] if entry else orders.exit[tr]
            price = (tape.open[m] + tape.high[m] + tape.low[m] + tape.close[m]) / 4
            if adverse:
                price = tape.high[m] if side == 1 else tape.low[m]
            if (batch_compat[i] or leg == TARGET or
                    (leg == STOP and m == orders.xk[tr] and not adverse)):
                price = booked
            elif leg == FALLBACK:
                price = tape.open[m]
            drift = delay_scale * side * (price - booked) / model.tick
            spread = tape.half_spread[m]
            impact = rate[s]
            if leg == TARGET:
                spread = impact = 0.
            else:
                parent_epoch[event] = epoch[s]
                if ((batch_compat[i] or (T == 1 and leg == FALLBACK)) and children[s] == 1):
                    # Legacy immediates were priced as standalone parent orders.
                    one = max(tape.local_one[m], tape.j1[m])
                    impact = one * (model.yscale * max(0., np.sqrt(q)-1) if model.anchored else np.sqrt(q))
            buffer = tape.stop_buffer[m] if leg == STOP else 0.
            proxy = price if delay_scale == 1. else booked + side * model.tick * drift
            if trace:
                ti = batch_trace[i]
                row = trace_rows[ti]
                trace_rows[ti] = (tr, m, leg, row[3], q, row[5], proxy, spread, impact, buffer, model.fee)
            costs[0, tr] += q * spread
            costs[1, tr] += q * impact
            costs[2, tr] += q * model.fee
            costs[3 if leg != STOP else 4, tr] += q * drift
            costs[5, tr] += q * buffer
            if entry:
                costs[7, tr] += q * drift
            if leg == FALLBACK:
                costs[8, tr] += q * drift
            if leg == STOP:
                costs[9, tr] += q * (drift + spread + impact + buffer)
            cash[day] -= q * (side * proxy / model.tick + spread + impact + buffer + model.fee)
            inventory_change[day] += side * q
        count = _keep_active(active, count, remove)
        m += 1
    gross = np.zeros(nd)
    bad_day = np.zeros(nd, dtype=np.bool_)
    daily = np.zeros(nd)
    for tr in range(nr):
        d = orders.gross_day[tr]
        if d >= 0:
            gross[d] += orders.gross_ticks[tr] * n
        else:
            gross[:] = np.nan
        costs[6, tr] = (n - entered[tr]) * orders.gross_ticks[tr]
        if orders.exit_unknown[tr] and status[tr] == 0:
            status[tr] = 1
            xk = orders.xk[tr]
            if 0 <= xk < nm:
                status[tr] = 1 if tape.supported[xk] else 2
                unknown_day[tr] = tape.day[xk]
            else:
                unknown_day[tr] = d
        if entered[tr] != exited[tr] and status[tr] == 0:
            status[tr] = 3
            missed[tr] = True
            if miss_kind[tr] < 0:
                miss_kind[tr] = orders.xkind[tr]
        if status[tr] != 0:
            ek = orders.ek[tr]
            d0 = unknown_day[tr]
            if d0 < 0:
                d0 = tape.day[ek] if ek >= 0 else d
            if d0 < 0 or d < 0:
                bad_day[:] = True
            else:
                end = nd if entered[tr] != exited[tr] else max(d0, d) + 1
                bad_day[d0:end] = True
            costs[:, tr] = np.nan
    inventory = 0
    prior_mark = 0.
    for d in range(nd):
        inventory += inventory_change[d]
        current_mark = inventory * tape.mark[d] / model.tick if inventory != 0 else 0.
        daily[d] = (cash[d] + current_mark - prior_mark) * model.tick_value
        prior_mark = current_mark
        if bad_day[d]:
            daily[d] = np.nan
    return (daily, gross * model.tick_value, entered, exited, missed, stop_minutes,
            status, costs, trace_rows, last_day, stop_exited, miss_kind)


def replay(data, n, horizon, *, cap_scale=1., delay_scale=1., adverse=False, trace=False):
    """Replay one integer size and horizon on a prepared book; return daily USD and trade diagnostics."""
    if int(n) != n or n < 1 or int(horizon) != horizon or horizon < 1:
        raise ValueError("n and horizon must be positive integers")
    if not np.isfinite(cap_scale) or cap_scale < 0 or not np.isfinite(delay_scale):
        raise ValueError("invalid execution sensitivity")
    tape = Tape(*(np.asarray(data[k]) for k in Tape._fields))
    raw = {k: np.asarray(data[k]) for k in Orders._fields[:-1]}
    undated_exit = (raw["xk"] < raw["ek"]) & (raw["ek"] >= 0)
    unknown = np.asarray(data.get("exit_unknown", False)) | ~np.isfinite(raw["exit"]) | undated_exit
    # If even the reported decision interval was outside this calendar, preserve
    # known entries and the ex-ante clock. There is no subsequent signal to enact.
    if undated_exit.any():
        raw["xk"] = np.where(undated_exit, len(tape.slot), raw["xk"])
    orders = Orders(**raw, exit_unknown=unknown)
    model = Model(float(data["tick"]), float(data["tick_value"]), float(data["fee"]),
                  bool(data["anchored"]), float(data.get("yscale", 1.)))
    schedules = data.setdefault("_schedules", {})
    if horizon not in schedules:
        # Ordinary decisions take effect as they arrive. Only a known session
        # cutoff can bring a liquidation forward. Missing slots use up wall time.
        ek, xk = orders.ek, orders.xk
        xs = xk.copy()
        day_end = np.asarray(data.get("end_slot", np.full(len(tape.mark), 1379, dtype=np.int64)))
        cutoff = np.full(len(ek), np.iinfo(np.int64).max, dtype=np.int64)
        valid = (ek >= 0) & (xk >= 0)
        named = (orders.xkind == 1) & valid & (xk < len(tape.slot))
        if data.get("close_policy", False):
            entry = ek[valid]
            cutoff[valid] = tape.slot[entry] // 1380 * 1380 + day_end[tape.day[entry]]
        cutoff[named] = np.minimum(cutoff[named], tape.slot[xk[named]])
        clock = valid if data.get("close_policy", False) else named
        end = cutoff[clock]
        start = np.maximum(end - horizon + 1, end // 1380 * 1380)
        xs[clock] = np.minimum(xk[clock], np.searchsorted(tape.slot, start))
        def ordered(index):
            have = np.flatnonzero(index >= 0)
            return have[np.argsort(index[have], kind="stable")]
        if "_fallback" not in data:
            observed = np.flatnonzero(np.isfinite(tape.open))
            next_open = np.append(observed, len(tape.slot))
            data["_fallback"] = next_open[np.searchsorted(observed, xk, side="right")]
        schedules[horizon] = xs, ordered(ek), ordered(xs), day_end, data["_fallback"], cutoff
    out = _simulate(tape, orders, model, int(n), int(horizon), float(cap_scale),
                    float(delay_scale), bool(adverse), bool(trace), *schedules[horizon])
    daily, gross, entered, exited, missed, minutes, status, costs, rows, last, stop_exited, miss_kind = out
    result = dict(daily_net=daily, daily_gross=gross, entered=entered, exited=exited,
                  deadline_miss=missed, stop_minutes=minutes, unresolved=status != 0,
                  status=status, costs=dict(zip(COSTS, costs)), last_day=last,
                  stop_exited=stop_exited, miss_kind=miss_kind)
    if trace:
        columns = ["trade", "minute", "leg", "request", "qty", "inventory", "proxy",
                   "half_spread", "impact", "stop_buffer", "fee"]
        events = pd.DataFrame(rows, columns=columns)
        labels = np.array(["entry", "market", "session", "stop", "target", "fallback"])
        m = events.minute.to_numpy(dtype=int)
        tr = events.trade.to_numpy(dtype=int)
        leg = events.leg.to_numpy(dtype=int)
        events["slot"] = tape.slot[m]
        side = orders.direction[tr] * np.where(leg == ENTRY, 1, -1)
        events["fill_price"] = events.proxy + side * model.tick * (
            events.half_spread + events.impact + events.stop_buffer)
        events["leg"] = labels[leg]
        result["children"] = events
        observed_stops = (leg == STOP) & np.isfinite(tape.close[m])
        marks = events.loc[observed_stops, ["trade", "minute", "slot", "inventory"]].copy()
        marked_tr = tr[observed_stops]
        marks["close"] = tape.close[m[observed_stops]]
        marks["unrealized_vs_stop_usd"] = (
            (marks.close - orders.exit[marked_tr]) * orders.direction[marked_tr]
            * marks.inventory * (model.tick_value / model.tick)
        )
        result["stop_marks"] = marks.reset_index(drop=True)
    return result
