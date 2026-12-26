"""Ledger 1. MNQ Analyzer replay and live, reconciled strategy accounting.

Days are absolute grid indices in [d0, d1). Minutes label bar closes since
17:00 Chicago. The signal layer supplies time-ordered decisions, including
the version-specific shortened-day filters. A missing open means no callback.
"""

from dataclasses import dataclass
from math import ceil, floor, inf, isfinite
from typing import NamedTuple

import numpy as np
from numba import njit


TICK = 0.25
POINT = 2.0
TRADE_COLUMNS = (
    "eday", "ebar", "xday", "xbar", "side", "n", "entry", "exit",
    "typ", "acc", "x_after", "why", "stop_t", "tgt_t", "floor", "yardstick",
)
PAYOUT_COLUMNS = ("day", "acc", "amount", "balance_after")


class _EvalRules(NamedTuple):
    profit_target: float
    abandon_below: float
    dead_room: float
    delay_min: int
    share_s6: float
    enable_night: bool


class _FundedRules(NamedTuple):
    risk1: float
    risk2: float
    min1_cap_frac: float
    day_cap: float
    reserve: float
    stuck_room: float
    margin: float
    enforce_above_floor: bool


_V48 = _EvalRules(3025.0, 300.0, 60.0, 30, 0.20, False)
_V9 = _FundedRules(0.075, 0.10, 0.20, 300.0, 2000.0, 400.0, 100.0, True)


@njit(cache=True)
def _native_ticks(typ, side, stop, target):
    if typ == 1:
        return inf, inf
    if typ == 3:
        return (177.0, 457.0) if side > 0 else (390.0, 130.0)
    return float(stop), float(target)


@njit(cache=True)
def _eval_size(wide, native_stop, native_target, x, floor_rel, profit_target,
               max_micros, cost, room_cost, tick_size=TICK, point_value=POINT,
               use_stop_ticks=False, risk_scale=1.0):
    """The uncapped yardstick share determines quantity. Cap ticks afterwards."""
    room = x - floor_rel
    if not wide > 0 or not risk_scale > 0:
        return 0, 0, 0
    tick_value = tick_size * point_value
    wide_risk = native_stop * tick_value if use_stop_ticks else wide * point_value
    eff_room = room * risk_scale
    nn = min(max_micros, floor(eff_room / wide_risk))
    if nn < 1 and wide_risk <= eff_room:
        nn = 1
    if nn < 1:
        return 0, 0, 0
    fees = nn * room_cost
    goal = (profit_target - x + fees) / (nn * point_value)
    risk = min(wide, (room - fees) / (nn * point_value))
    tg = min(ceil(goal / tick_size - 1e-9), native_target)
    st = min(floor(risk / tick_size + 1e-9), native_stop)
    # Live only. A rounding epsilon may never spend verified room.
    if room_cost > cost and nn * st * tick_value + fees > room:
        st -= 1
    if st < 2 or tg < 1:
        return 0, 0, 0
    return int(nn), int(st), int(tg)


@njit(cache=True)
def _funded_size(wide, native_stop, native_target, room, risk_frac, min1_cap_frac,
                 margin, max_micros, cost, room_cost, tick_size=TICK, point_value=POINT):
    if not wide > 0:
        return 0, 0, 0
    st = min(floor(wide / tick_size + 1e-9), native_stop)
    if st < 1:
        return 0, 0, 0
    goal = 2.0 * st * tick_size
    if native_target > 0:
        goal = min(goal, native_target * tick_size)
    tg = ceil(goal / tick_size - 1e-9)
    risk = st * (tick_size * point_value)
    nn = min(max_micros, floor(risk_frac * room / risk))
    if nn < 1 and risk <= min1_cap_frac * room:
        nn = 1
    nn = min(nn, floor((room - margin) / (risk + room_cost)))
    if room_cost > cost and nn * risk + nn * room_cost + margin > room:
        nn -= 1
    if nn < 1:
        return 0, 0, 0
    return int(nn), int(st), int(tg)


@njit(cache=True)
def _bracket_exit(p, stp, tgp, o, h, l, c, at_end, limit_on_touch, target_first=None):
    """Driver.Replay with gap improvement. None preserves Standard's directional tie rule.

    Strict directional penetration (> 1e-12) matches tick-aligned 1-tick-through
    Analyzer fills identically and handles fractional entry-slippage anchors accurately.
    """
    if p * (o - stp) <= 0:
        return o, 1
    if tgp > 0 and p * (o - tgp) > 1e-12:
        return (max(tgp, l) if p > 0 else min(tgp, h)), 2
    hs = l <= stp if p > 0 else h >= stp
    if tgp > 0:
        if p > 0:
            ht = h >= tgp - 1e-12 if limit_on_touch else h > tgp + 1e-12
        else:
            ht = l <= tgp + 1e-12 if limit_on_touch else l < tgp - 1e-12
    else:
        ht = False
    if target_first is None:
        up = (h - o) < (o - l)
        target_first = up == (p > 0)
    if ht and (not hs or target_first):
        return tgp, 2
    if hs:
        return stp, 1
    if at_end:
        return c, 3
    return 0.0, 0


@njit(cache=True)
def _ratchet(floor_rel, x, trailing_dd, floor_lock):
    return max(floor_rel, min(x - trailing_dd, floor_lock))


@njit(cache=True)
def _funded_day_end(x, floor_rel, day_pnl, best, cycle_start, paid,
                    trailing_dd, floor_lock, reserve, enforce_above_floor):
    best = max(best, day_pnl)
    floor_rel = _ratchet(floor_rel, x, trailing_dd, floor_lock)
    cycle = x - cycle_start
    if cycle >= 500.0 and best <= 0.40 * cycle + 1e-9:
        amount = min(2000.0 if paid == 0 else 2500.0, x - 2100.0 - reserve)
        if amount >= 500.0 and (not enforce_above_floor or x - amount > floor_rel):
            x -= amount
            return x, floor_rel, 0.0, x, paid + 1, amount
    return x, floor_rel, best, cycle_start, paid, 0.0


@njit(cache=True)
def _run_chain(O, H, L, C, session_end, A, eo, E, d0, d1, trailing_dd,
               floor_lock, max_micros, cost, share_open, share_mid, safety_flat,
               limit_on_touch, funded, ev, fu, exception_days_mask):
    # Each decision can produce at most one trade, each day at most one payout.
    trades = np.empty((eo[d1] - eo[d0], len(TRADE_COLUMNS)), dtype=np.float64)
    payouts = np.empty((d1 - d0 if funded else 0, len(PAYOUT_COLUMNS)), dtype=np.float64)
    nt = npay = passes = accounts = 0
    alive = False
    x, floor_rel, free = 0.0, -trailing_dd, -1
    best = cycle_start = 0.0
    paid = 0
    yard = np.nan
    pos = typ = n = st = tg = eday = ebar = 0
    entry = stp = tgp = 0.0

    for d in range(d0, d1):
        # E and X expire with the session. An open Eval bracket can survive
        # a missing endpoint, with its original basis.
        pen = pex = False
        pending_side = 0
        day_pnl = 0.0
        last_m = 0
        end = int(session_end[d])
        k, k1 = eo[d], eo[d + 1]
        for m in range(1, min(end + 1, O.shape[1])):
            o = O[d, m]
            if not isfinite(o):
                continue

            # Executions precede OnBarUpdate, even on the first bar of a day.
            xp, why = 0.0, 0
            if pex:
                xp, why = o, 3
                pex = False
            if pen:
                pos, entry, eday, ebar = pending_side, o, d, m
                stp = o - pos * st * TICK
                tgp = o + pos * tg * TICK
                pen = False
            if pos and not why:
                xp, why = _bracket_exit(pos, stp, tgp, o, H[d, m], L[d, m],
                                        C[d, m], m == end, limit_on_touch)
            if why:
                if funded:
                    pnl = pos * (xp * n - entry * n) * POINT - n * cost
                    day_pnl += pnl
                else:
                    pnl = pos * (xp - entry) * n * POINT - n * cost
                x += pnl
                row = trades[nt]
                row[0], row[1], row[2], row[3] = eday, ebar, d, m
                row[4], row[5], row[6], row[7] = pos, n, entry, xp
                row[8], row[9], row[10], row[11] = typ, accounts, x, why
                row[12], row[13], row[14], row[15] = st, tg, floor_rel, yard
                nt += 1
                pos = 0
                if funded:
                    if x <= floor_rel:
                        alive = False
                elif x >= ev.profit_target - 1e-6:
                    passes += 1
                    alive, free = False, m + ev.delay_min
                elif x <= floor_rel + 1.0:
                    alive, free = False, m + ev.delay_min

            if last_m == 0:
                if alive and not funded:
                    floor_rel = _ratchet(floor_rel, x, trailing_dd, floor_lock)
                    if x - floor_rel < ev.dead_room:
                        alive = False
                yard = A[d]
                threshold = fu.stuck_room if funded else ev.abandon_below
                if not alive or x - floor_rel < threshold:
                    accounts += 1
                    alive, x, floor_rel, free = True, 0.0, -trailing_dd, -1
                    best = cycle_start = 0.0
                    paid = 0

            if pos and (m >= safety_flat or (typ == 1 and m >= 930)
                        or (typ == 2 and m >= 1095) or (typ == 3 and m >= 1290)):
                pex = True

            while k < k1 and E[k, 1] <= m:
                i = k
                k += 1
                if E[i, 1] != m:
                    continue
                kind, side = int(E[i, 2]), int(E[i, 3])
                decision = m
                # TryEnter checks the intended fill minute. Missing bars
                # cannot retroactively change eligibility at the decision.
                if kind == 1:
                    if funded or not ev.enable_night:
                        continue
                    if pos == -side and typ == 1:
                        pex = True
                    # A late secondary callback still uses its own 59m stamp.
                    stamp = 59 * ((last_m + 58) // 59)
                    if last_m < stamp < m and m % 59:
                        decision = stamp
                    if decision + 1 >= 900:
                        continue
                elif kind == 2:
                    if not 945 <= m + 1 < 1050:
                        continue
                elif kind == 3:
                    if not 1110 <= m + 1 < 1275:
                        continue
                else:
                    continue
                if pos or pen or pex or decision < free:
                    continue
                if not alive and not funded:
                    accounts += 1
                    alive, x, floor_rel, free = True, 0.0, -trailing_dd, -1
                if not alive or not yard > 0:
                    continue
                ns, target = _native_ticks(kind, side, E[i, 4], E[i, 5])
                share = ev.share_s6 if kind == 1 else (share_open if kind == 2 else share_mid)
                if funded:
                    if fu.day_cap > 0 and day_pnl >= fu.day_cap:
                        continue
                    rf = fu.risk2 if floor_rel >= floor_lock else fu.risk1
                    n, st, tg = _funded_size(share * yard, ns, target, x - floor_rel,
                                              rf, fu.min1_cap_frac, fu.margin,
                                              max_micros, cost, cost)
                else:
                    n, st, tg = _eval_size(share * yard, ns, target, x, floor_rel,
                                            ev.profit_target, max_micros, cost, cost)
                if n:
                    pen, pending_side, typ = True, side, kind
            last_m = m

        if funded:
            # No funded execution may cross a bot date. Settle the flat day
            # before the next NewAccount, or at Terminated for the final day.
            final = d == d1 - 1
            if pos:
                raise ValueError("Unsettled funded Analyzer day")
            if last_m != end or last_m == 0:
                if (final or exception_days_mask is None or d >= len(exception_days_mask)
                        or not exception_days_mask[d]):
                    raise ValueError("Incomplete funded session")
            if alive:
                x, floor_rel, best, cycle_start, paid, amount = _funded_day_end(
                    x, floor_rel, day_pnl, best, cycle_start, paid,
                    trailing_dd, floor_lock, fu.reserve, fu.enforce_above_floor)
                if amount > 0:
                    pay = payouts[npay]
                    pay[0], pay[1], pay[2], pay[3] = d, accounts, amount, x
                    npay += 1
    return trades[:nt], payouts[:npay], passes, accounts


@njit(cache=True)
def run_eval_chain(O, H, L, C, session_end, A, eo, E, d0, d1, profit_target,
                   trailing_dd, floor_lock, abandon_below, dead_room, delay_min,
                   max_micros, cost_per_micro, share_s6, share_open, share_mid,
                   safety_flat, enable_night, limit_on_touch):
    """Return (trades, passes, accounts) for v48 or the night-enabled v3."""
    ev = _EvalRules(profit_target, abandon_below, dead_room, delay_min,
                    share_s6, enable_night)
    trades, _, passes, accounts = _run_chain(
        O, H, L, C, session_end, A, eo, E, d0, d1, trailing_dd, floor_lock,
        max_micros, cost_per_micro, share_open, share_mid, safety_flat,
        limit_on_touch, False, ev, _V9, np.empty(0, dtype=np.bool_))
    return trades, passes, accounts


@njit(cache=True)
def run_funded_chain(O, H, L, C, session_end, A, eo, E, d0, d1, trailing_dd,
                     floor_lock, max_micros, cost_per_micro, share_open, share_mid,
                     safety_flat, f_risk1, f_risk2, f_min1_cap_frac, f_day_cap,
                     f_reserve, stuck_room, funded_margin,
                     enforce_post_payout_above_floor, limit_on_touch, exception_days_mask):
    """Return (trades, payouts, accounts). Exceptions permit flat rollovers only."""
    fu = _FundedRules(f_risk1, f_risk2, f_min1_cap_frac, f_day_cap, f_reserve,
                      stuck_room, funded_margin, enforce_post_payout_above_floor)
    trades, payouts, _, accounts = _run_chain(
        O, H, L, C, session_end, A, eo, E, d0, d1, trailing_dd, floor_lock,
        max_micros, cost_per_micro, share_open, share_mid, safety_flat,
        limit_on_touch, True, _V48, fu, exception_days_mask)
    return trades, payouts, accounts


@dataclass
class LiveDualBookState:
    """One live strategy, in dollars relative to its original starting cash.

    Each step assumes a flat, reconciled account. A terminal status persists
    for the life of that account. Firm eligibility and bank receipts belong
    to the other ledgers.
    """

    funded: bool = False
    verified_round_turn: float = 2.0
    model_profit: float = 0.0
    confirmed_profit: float = 0.0
    floor: float = -2000.0
    day_pnl: float = 0.0
    status: str = ""
    cost_per_micro: float = 2.0
    profit_target: float = _V48.profit_target
    firm_pass_profit: float = 3000.0
    max_micros: int = 40
    trailing_dd: float = 2000.0
    floor_lock: float = 100.0
    share_open: float = 0.30
    share_mid: float = 0.20
    f_day_cap: float = _V9.day_cap
    f_risk1: float = _V9.risk1
    f_risk2: float = _V9.risk2
    f_min1_cap_frac: float = _V9.min1_cap_frac
    funded_margin: float = _V9.margin
    stuck_room: float = _V9.stuck_room
    abandon_below: float = _V48.abandon_below
    dead_room: float = _V48.dead_room

    @property
    def room_cost(self) -> float:
        return max(self.cost_per_micro, self.verified_round_turn)

    @property
    def x_sizing(self) -> float:
        return min(self.model_profit, self.confirmed_profit)

    @property
    def can_enter(self) -> bool:
        return not self.status and not (
            self.funded and self.f_day_cap > 0 and self.day_pnl >= self.f_day_cap
        )

    def size(self, typ: int, side: int, yardstick: float,
             native_stop_ticks: int = 0, native_target_ticks: int = 0
             ) -> tuple[int, int, int] | None:
        """Return (micros, stop ticks, target ticks) or None for a skipped signal."""
        if not self.can_enter or typ not in (2, 3) or not yardstick > 0:
            return None
        ns, tg = _native_ticks(typ, side, native_stop_ticks, native_target_ticks)
        wide = (self.share_open if typ == 2 else self.share_mid) * yardstick
        if self.funded:
            rf = self.f_risk2 if self.floor >= self.floor_lock else self.f_risk1
            order = _funded_size(wide, ns, tg, self.x_sizing - self.floor, rf,
                                 self.f_min1_cap_frac, self.funded_margin,
                                 self.max_micros, self.cost_per_micro, self.room_cost)
        else:
            order = _eval_size(wide, ns, tg, self.x_sizing, self.floor,
                               self.profit_target, self.max_micros,
                               self.cost_per_micro, self.room_cost)
        return order if order[0] else None

    def _decide_status(self, new_day: bool) -> None:
        if self.status:
            return
        room = self.confirmed_profit - self.floor
        if not self.funded and self.confirmed_profit >= self.firm_pass_profit - 1e-6:
            self.status = "PASSED"
        elif room <= 0:
            self.status = "FAILED"
        elif new_day and self.funded and room < self.stuck_room:
            self.status = "STUCK"
        elif new_day and not self.funded:
            if room < self.dead_room:
                self.status = "FAILED"
            elif room < self.abandon_below:
                self.status = "REPLACE"

    def book_trade(self, gross_pnl: float, n: int, *, slippage: float = 0.0) -> None:
        """Book a confirmed round trip. Gross and adverse slippage are total dollars."""
        if n < 1 or self.status:
            raise ValueError("Invalid quantity or inactive account")
        gross = gross_pnl - slippage
        modeled = gross - n * self.cost_per_micro
        self.model_profit += modeled
        self.day_pnl += modeled
        self.confirmed_profit += gross - n * self.verified_round_turn
        self._decide_status(False)

    def begin_day(self, *, first: bool = False) -> None:
        """Roll a prior confirmed close. Use first=True for initial startup only."""
        if not first:
            self.floor = _ratchet(self.floor, self.confirmed_profit,
                                  self.trailing_dd, self.floor_lock)
        self.model_profit = self.confirmed_profit
        self.day_pnl = 0.0
        self._decide_status(not first or self.funded)

    def reconcile_payout(self, debit: float) -> None:
        """Apply one verified gross account debit without rolling the session."""
        if (not self.funded or self.status or self.floor != self.floor_lock
                or not isfinite(debit) or debit <= 0
                or self.confirmed_profit - debit <= self.floor):
            raise ValueError("Invalid reconciled funded debit")
        self.confirmed_profit -= debit
        self.model_profit -= debit
