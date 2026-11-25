"""Read the approved bar/trade inputs and model tick-based orders."""
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
import csv

HERE = Path(__file__).resolve().parent
RUNS = Path("/mnt/data/ats-strategies-backtests/2026-11-17/runs")
PRIMARY = RUNS / "doc_Strategy_112_LIC_108v2"
SECONDARY = RUNS / "key_Strategy_112_LIC_108v2_key"
BAR_DUMP = Path("/mnt/data/ats-strategies-backtests/2026-11-24-replication/_data/bardump/NQ_Second90_20260812.csv")
TICK = 0.25
POINT_VALUE = 20
SLIPPAGE = 2
MAX_HOLD = 240
COOLDOWN = 10
CLOSE = "Exit on session close"
STOP = "Stop loss"
TARGET = "Profit target"
DURATION = "DurExit"
ENTRY = {1: "PolarLong", -1: "PolarShort"}
OFFSET = {1: 12, -1: 6}
LIFETIME = {1: 10, -1: 3}
STOP_TICKS = {1: 25, -1: 50}
TARGET_TICKS = 330


@dataclass(frozen=True)
class Bar:
    time: datetime
    open: int
    high: int
    low: int
    close: int
    volume: int


@dataclass(frozen=True)
class Trade:
    n: int
    side: int
    quantity: int
    entry_price: int
    exit_price: int
    entry: datetime
    exit: datetime
    entry_name: str
    exit_name: str
    pnl: float
    mae: float = 0
    mfe: float = 0

    @property
    def fill_key(self):
        return self.entry, self.side, self.entry_price

    @property
    def execution_key(self):
        return self.fill_key, self.quantity, self.entry_name, self.exit, self.exit_name, self.exit_price, self.pnl

    @property
    def exit_key(self):
        return self.exit, self.exit_name, self.exit_price


def ticks(price):
    return round(float(price) / TICK)


def load_bars():
    bars = []
    with BAR_DUMP.open(newline="") as f:
        for i, row in enumerate(csv.DictReader(f)):
            assert i == int(row["bar"])
            t = datetime.fromisoformat(row["time"])
            assert not bars or t > bars[-1].time
            bars.append(Bar(t, *(ticks(row[name]) for name in ("open", "high", "low", "close")), int(row["volume"])))
    return bars


def load_trades(run):
    with (run / "trades.csv").open(newline="") as f:
        return [
            Trade(int(r[0]), 1 if r[2] == "Long" else -1, int(r[3]),
                  ticks(r[4]), ticks(r[5]), datetime.fromisoformat(r[6]),
                  datetime.fromisoformat(r[7]), r[8], r[9], float(r[10]),
                  float(r[12]), float(r[13]))
            for r in csv.reader(f)
        ]


def session_date(t):
    return t.date() + timedelta(days=t.hour >= 17)


def session_ends(bars):
    return {
        i for i, (a, b) in enumerate(zip(bars, bars[1:]))
        if session_date(a.time) != session_date(b.time)
    }


def limit_fill(bar, side, limit, touch=False, improve=True):
    best = bar.low if side == 1 else bar.high
    if side * (best - limit) < 0 or (touch and best == limit):
        return side * min(side * bar.open, side * limit) if improve else limit
    return None


def entry_origins(bars, entry_i, trade, touch=False, improve=True, lifetime=None,
                  price_base="close"):
    side = trade.side
    lifetime = LIFETIME[side] if lifetime is None else lifetime
    origins = []
    for i in range(max(entry_i - lifetime, 0), entry_i):
        limit = getattr(bars[i], price_base) - side * OFFSET[side]
        for j in range(i + 1, entry_i + 1):
            fill = limit_fill(bars[j], side, limit, touch, improve)
            if fill is not None:
                if j == entry_i and fill == trade.entry_price:
                    origins.append(i)
                break
    return origins


def path(bar, rule):
    high_first = bar.high - bar.open < bar.open - bar.low
    if rule == "candle":
        high_first = bar.close < bar.open
    elif rule == "far":
        high_first = bar.high - bar.open > bar.open - bar.low
    elif rule == "high":
        high_first = True
    elif rule == "low":
        high_first = False
    extremes = (bar.high, bar.low) if high_first else (bar.low, bar.high)
    return (bar.open, *extremes, bar.close)


def position_path(bar, side, entry, exit_price, order):
    """OHLC path from a resting limit entry where its path can be identified."""
    if order == "all":
        return path(bar, "near")
    seq = path(bar, order)
    if side * (seq[0] - entry) <= 0:
        return seq
    for j, price in enumerate(seq[1:], 1):
        if side * (price - entry) <= 0:
            return (entry, *seq[j:])
    return (entry, exit_price)


def protective_fill(bar, side, fill_price, base, entry_bar, order="near",
                    clamp=True, same_bar=True, target_touch=False,
                    stop_gap="open"):
    if entry_bar and not same_bar:
        return None
    stop, target = base - side * STOP_TICKS[side], base + side * TARGET_TICKS
    adverse = bar.low if side == 1 else bar.high
    favorable = bar.high if side == 1 else bar.low
    hit_stop = side * (adverse - stop) <= 0
    hit_target = side * (favorable - target) > 0 or (target_touch and favorable == target)
    if not hit_stop and not hit_target:
        return None
    if not entry_bar:
        if hit_stop and side * (bar.open - stop) <= 0:
            hit_target = False
        elif hit_target and side * (bar.open - target) >= 0:
            hit_stop = False
    if order in ("near", "far", "candle", "high", "low") and hit_target:
        seq = position_path(bar, side, fill_price, bar.close, order) if entry_bar else path(bar, order)
        for price in seq:
            if hit_stop and side * (price - stop) <= 0:
                hit_target = False
                break
            if side * (price - target) > 0 or (target_touch and price == target):
                hit_stop = False
                break
        else:
            hit_target = False
    if hit_stop and (not hit_target or order != "target"):
        start = min(side * stop, side * bar.open) if not entry_bar and stop_gap == "open" else side * stop
        price = start - SLIPPAGE
        return STOP, side * (max(price, side * adverse) if clamp else price)
    if hit_target:
        price = max(side * target, side * bar.open) if not entry_bar else side * target
        return TARGET, side * price
    return None


def replay_exit(bars, ends, entry_i, side, entry, *, base=None, max_hold=False,
                close_slip=True, clamp=True, same_bar=True, order="near",
                target_touch=False, stop_gap="open"):
    if base is None:
        base = entry
    due = False
    for i in range(entry_i, len(bars)):
        b = bars[i]
        if due:
            price = side * max(side * b.open - SLIPPAGE, side * (b.low if side == 1 else b.high))
            return i, DURATION, price
        hit = protective_fill(b, side, entry, base, i == entry_i, order, clamp, same_bar, target_touch, stop_gap)
        if hit:
            return i, *hit
        if i in ends:
            price = b.close - side * (SLIPPAGE if close_slip else 0)
            return i, CLOSE, price
        elapsed = b.time - bars[entry_i].time
        due = max_hold and elapsed >= timedelta(minutes=MAX_HOLD)
    return None


def census(trades):
    hold = sorted((t.exit - t.entry).total_seconds() / 60 for t in trades)
    days = Counter(t.entry.date().isoformat() for t in trades)
    sessions = Counter(session_date(t.entry).isoformat() for t in trades)
    print(f"rows={len(trades)} first={trades[0].entry} last_entry={trades[-1].entry} last_exit={trades[-1].exit}")
    print("side", dict(Counter("Long" if t.side == 1 else "Short" for t in trades)),
          "quantity", dict(Counter(t.quantity for t in trades)),
          "entry name", dict(Counter(t.entry_name for t in trades)),
          "exit name", dict(Counter(t.exit_name for t in trades)))
    print("entry hours", dict(sorted(Counter(t.entry.hour for t in trades).items())),
          "weekdays", dict(Counter(t.entry.strftime("%a") for t in trades)))
    print("calendar dates", dict(days), "sessions", dict(sessions))
    print(f"P&L={sum(t.pnl for t in trades):+.0f}",
          f"winners={sum(t.pnl > 0 for t in trades)}",
          "point values", dict(Counter(round(t.pnl / ((t.exit_price - t.entry_price) * t.side * TICK * t.quantity), 5)
                                       for t in trades if t.exit_price != t.entry_price)))
    print(f"Hold minutes min/median/max {hold[0]}/{(hold[(len(hold) - 1)//2] + hold[len(hold)//2])/2}/{hold[-1]}",
          f"same-bar={hold.count(0)} >{MAX_HOLD}min={sum(x > MAX_HOLD for x in hold)}")
    print("over-duration", [(t.n, (t.exit-t.entry).total_seconds()/60, t.exit_name)
                            for t in trades if t.exit-t.entry > timedelta(minutes=MAX_HOLD)])
