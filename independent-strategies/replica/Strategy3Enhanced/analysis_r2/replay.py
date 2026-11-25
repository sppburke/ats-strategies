"""Historical entry gates and a standard-fill replay driven by the NinjaTrader bars."""
import csv
import itertools
import math
from collections import Counter, defaultdict
from datetime import datetime, timedelta

from audit import (BARS, POINTS, ROOT, RUNS, TICKS, Bar, Trade, bars, difference, trades,
                   STOP, TARGET, REVERSAL, SESSION)

STOP_TICKS, TARGET_TICKS = 40, 80
PERIOD, SMOOTH = 14, 10
DAILY_LIMIT, TRADE_CAP, BARS_REQUIRED = 1000, 20, 20
START_RECENT = datetime(2023, 1, 1)
START_SHORT = datetime(2025, 11, 1)
STOP_TIME = datetime(2026, 11, 13, 16)
ANCHOR_HOUR, END_HOUR = 17, 16


def nq_minutes(path, dump=False):
    with path.open(newline="") as handle:
        reader = csv.reader(handle)
        next(reader)
        for row in reader:
            if dump:
                row = row[1:]
            yield Bar(datetime.fromisoformat(row[0]), *map(float, row[1:5]))


def build_nq(period, start):
    """Aggregate NT1 through 2022 and the overlapping supplied minutes thereafter."""
    primary = nq_minutes(BARS / "NQ_Minute1_20190101.csv", True)
    recent = nq_minutes(ROOT / "_data/NQ_1min.csv")
    combined = recent if start >= START_RECENT else itertools.chain(
        primary, (bar for bar in recent if bar.time >= START_RECENT))
    sessions = itertools.groupby(combined, lambda bar: (
        bar.time + timedelta(hours=24 - ANCHOR_HOUR)).date())
    result = []
    for day, rows in sessions:
        end = datetime.combine(day, datetime.min.time()).replace(hour=END_HOUR)
        if end.date() < start.date() or end > STOP_TIME:
            continue
        rows = list(rows)
        observed = rows[-1].time
        if observed.hour < 15 and observed.minute % 15 == 0 and observed.date() == day:
            end = observed
        anchor = end.replace(hour=ANCHOR_HOUR, minute=0) - timedelta(days=1)

        def bucket(bar):
            minutes = (bar.time - anchor) // timedelta(minutes=1)
            slot = (minutes + period - 1) // period
            return min(anchor + timedelta(minutes=slot * period), end)

        for stamp, group in itertools.groupby(rows, bucket):
            chunk = list(group)
            result.append(Bar(stamp, chunk[0].open, max(b.high for b in chunk),
                              min(b.low for b in chunk), chunk[-1].close))
    return result


def load_bars(run, nq):
    if run.market != "NQ":
        return bars(run.bars) if run.bars.exists() else None
    start = {1: START_RECENT, 2: START_RECENT, 3: START_SHORT}.get(run.number,
                                                               datetime(2019, 1, 1))
    cache_id = run.minutes, start
    if cache_id not in nq:
        nq[cache_id] = build_nq(run.minutes, start)
    return nq[cache_id]


def slopes(series):
    """Use the rolling expression and EMA seed from the open PFE implementation."""
    steps = [1.0]
    total, ema = 1.0, 0.0
    alpha = 2.0 / (1 + SMOOTH)
    direction = [-1]
    for i in range(1, len(series)):
        step = math.sqrt((series[i - 1].close - series[i].close) ** 2 + 1)
        steps.append(step)
        total = step + total
        if i < PERIOD:
            direction.append(-1)
            continue
        total -= steps[i - PERIOD]
        delta = series[i].close - series[i - PERIOD].close
        raw = math.copysign(math.sqrt(delta ** 2 + PERIOD ** 2) / total, -1 if delta < 0 else 1)
        previous = ema
        ema = alpha * raw + (1 - alpha) * previous
        direction.append(1 if ema > previous else -1)
    return direction


def permits(stamp, side):
    minute = stamp.hour * 60 + stamp.minute
    if 120 <= minute < 240 or 720 <= minute < 840:
        return side == 1
    if 240 <= minute < 510 or 840 <= minute < 960:
        return side == -1
    return 510 <= minute < 720


def last_bar(series, i):
    """Read session breaks from consecutive end-labelled bars."""
    if i + 1 >= len(series):
        return True
    bar, next_bar = series[i], series[i + 1]
    across_date = next_bar.time.date() != bar.time.date()
    after_break = next_bar.time.hour >= ANCHOR_HOUR
    return ((8 <= bar.time.hour <= 16 and (across_date or after_break))
            or (across_date and after_break and bar.time.hour < 17))


def tick(price, tick_size):
    return round(price / tick_size)


def price(ticks, tick_size):
    # Convert to the decimal grid before returning to binary64.
    # Division by the integer inverse avoids 24.91 becoming 24.910000000000004.
    inverse = 1 / tick_size
    return ticks / round(inverse) if inverse >= 1 and math.isclose(inverse, round(inverse)) else ticks * tick_size


def collision_features(closed, bar, tick_size):
    previous = next((t for t in closed if t.reason == REVERSAL), None)
    stopped = next((t for t in closed if t.reason in (STOP, TARGET) and t.entry == bar.time), None)
    if not previous or not stopped or previous.side == stopped.side:
        return None
    old, op, high, low = [tick(p, tick_size)
                         for p in (previous.price_in, bar.open, bar.high, bar.low)]
    old_side = previous.side
    favorable, adverse = (high, low) if old_side == 1 else (low, high)
    return {
        "old_side": old_side,
        "new_exit": stopped.reason,
        "target_reached": old_side * (favorable - old) > TARGET_TICKS,
        "stop_reached": old_side * (old - adverse) >= STOP_TICKS,
        "target_from_open": TARGET_TICKS - old_side * (op - old),
        "new_stop_from_open": old_side * (tick(stopped.price_out, tick_size) - op),
        "favorable_first": (high - op <= op - low) == (old_side == 1),
        "old_entry": previous.price_in,
        "new_stop": stopped.price_out,
    }


def latches(rule, closed, bar, side, tick_size):
    if rule == "C1" or not permits(bar.time, side):
        return False
    feature = collision_features(closed, bar, tick_size)
    if not feature:
        return False
    if feature["new_exit"] == TARGET:
        return (rule in ("C10", "C11") and
                (feature["target_reached"] and feature["stop_reached"] if rule == "C10"
                 else feature["target_reached"] or feature["stop_reached"]))
    if not feature["target_reached"]:
        return False
    if rule in ("C10", "C11"):
        rule = "C8"
    return {
        "C0": True,
        "C2": side == -feature["old_side"],
        "C3": feature["target_from_open"] > feature["new_stop_from_open"],
        "C4": feature["target_from_open"] <= feature["new_stop_from_open"],
        "C5": feature["stop_reached"],
        "C6": not feature["favorable_first"],
        "C7": feature["favorable_first"],
        "C8": (feature["target_from_open"] >= feature["new_stop_from_open"]
               or feature["stop_reached"]),
        "C9": (feature["target_from_open"] >= feature["new_stop_from_open"]
               or (feature["stop_reached"] and not feature["favorable_first"])),
    }[rule]


class State:
    def __init__(self, market, risk, collision):
        self.point = POINTS[market]
        self.tick = TICKS[market]
        self.tick_value = self.tick * POINTS[market]
        self.risk = risk
        self.collision = collision
        self.day = None
        self.count = 0
        self.pnl = 0.0
        self.cumulative = 0.0
        self.baseline = 0.0
        self.gross_wins = self.gross_losses = self.cumulative_points = 0.0
        self.gross_baseline = self.points_baseline = 0.0
        self.halt = False
        self.pnl_ticks = 0
        self.latch = 0

    def advance(self, stamp, opened, closed, bar, side):
        if stamp.date() != self.day:
            self.day = stamp.date()
            self.count = 0
            self.pnl = 0.0
            self.baseline = self.cumulative
            self.gross_baseline = self.gross_wins + self.gross_losses
            self.points_baseline = self.cumulative_points
            self.halt = False
            self.pnl_ticks = 0
            self.latch = 0
        self.count += opened
        for t in closed:
            self.pnl += t.pnl
            self.cumulative += t.pnl
            self.gross_wins += max(t.pnl, 0)
            self.gross_losses += min(t.pnl, 0)
            self.cumulative_points += t.side * (t.price_out - t.price_in)
            self.pnl_ticks += t.side * (tick(t.price_out, self.tick) - tick(t.price_in, self.tick))
        if self.risk == "R4" and round(self.pnl, 2) <= -DAILY_LIMIT:
            self.halt = True
        if self.risk == "R5" and self.pnl <= -DAILY_LIMIT:
            self.halt = True
        if self.risk == "R8" and self.gross_wins + self.gross_losses - self.gross_baseline <= -DAILY_LIMIT:
            self.halt = True
        if latches(self.collision, closed, bar, side, self.tick):
            self.latch = side

    def eligible(self, bar, side, position, last):
        value = {
            "R0": self.pnl,
            "R1": round(self.pnl, 2),
            "R2": self.cumulative - self.baseline,
            "R3": self.pnl_ticks * self.tick_value,
            "R4": self.pnl,
            "R5": self.pnl,
            "R6": self.gross_wins + self.gross_losses - self.gross_baseline,
            "R7": (self.cumulative_points - self.points_baseline) * self.point,
            "R8": self.gross_wins + self.gross_losses - self.gross_baseline,
        }[self.risk]
        if (last or not permits(bar.time, side) or side == position or self.latch == side
                or self.count >= TRADE_CAP or self.halt or value <= -DAILY_LIMIT):
            return 0
        self.latch = 0
        return side


def bracket(bar, side, entry, tick_size, fills):
    op, hi, lo, fill = [tick(p, tick_size) for p in (bar.open, bar.high, bar.low, entry)]
    stop, target = fill - side * STOP_TICKS, fill + side * TARGET_TICKS
    if fills in ("F2", "F3") and fill <= 0:
        return None
    allow_stop = fills in ("F0", "F2") or stop > 0
    allow_target = fills in ("F0", "F2") or target > 0
    if allow_stop and side * (op - stop) <= 0:
        return bar.open, STOP
    if allow_target and side * (op - target) > 0:
        target_price = price(target, tick_size)
        return target_price if fills == "F3" and abs(op - target) == 1 else bar.open, TARGET
    hit_stop = allow_stop and (lo <= stop if side == 1 else hi >= stop)
    hit_target = allow_target and (hi > target if side == 1 else lo < target)
    if hit_target and (not hit_stop or (hi - op <= op - lo) == (side == 1)):
        return price(target, tick_size), TARGET
    if hit_stop:
        return price(stop, tick_size), STOP
    return None


def simulate(run, series, direction, risk, collision, fills="F3"):
    state = State(run.market, risk, collision)
    position, order = 0, 0
    result = []
    entered, fill = None, 0

    def close(reason, exit_price):
        pnl = position * (exit_price - fill) * POINTS[run.market]
        return Trade(entered, bar.time, position, fill, exit_price, reason, pnl)

    for i, (bar, side) in enumerate(zip(series, direction)):
        last = last_bar(series, i)
        closed = []
        opened = bool(order)
        if order:
            if position:
                closed.append(close(REVERSAL, bar.open))
            position, entered, fill = order, bar.time, bar.open
        exit_fill = bracket(bar, position, fill, state.tick, fills) if position else None
        if position and (exit_fill or last):
            exit_price, reason = exit_fill or (bar.close, SESSION)
            closed.append(close(reason, exit_price))
            position = 0
        result.extend(closed)
        state.advance(bar.time, opened, closed, bar, side)
        order = state.eligible(bar, side, position, last) if i >= BARS_REQUIRED else 0
    return result


def conditional(run, series, direction, history, risk, collision):
    """Score every next-bar order with the observed fills available up to this bar."""
    start_at, end_at = {}, defaultdict(list)
    for t in history:
        start_at[t.entry] = t
        end_at[t.exit].append(t)
    state = State(run.market, risk, collision)
    position = 0
    missed, extra = [], []
    for i, (bar, side) in enumerate(zip(series[:-1], direction)):
        opened, closed = start_at.get(bar.time), end_at[bar.time]
        if opened:
            position = opened.side
        if any(t.reason != REVERSAL for t in closed):
            position = 0
        state.advance(bar.time, bool(opened), closed, bar, side)
        guess = state.eligible(bar, side, position, last_bar(series, i)) if i >= BARS_REQUIRED else 0
        following = series[i + 1].time
        expected = start_at[following].side if following in start_at else 0
        if guess != expected:
            if guess:
                extra.append((following, guess, state.pnl))
            if expected:
                missed.append((following, expected, state.pnl))
    return extra, missed
