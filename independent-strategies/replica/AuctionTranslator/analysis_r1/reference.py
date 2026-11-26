#!/usr/bin/env python3
"""Emit the independent Auction Translator's closed-bar CSV from VolDump files."""

import argparse
import csv
import sys
from collections import Counter, deque
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from itertools import groupby

RAW = ("bar", "time", "open", "high", "low", "close", "volume", "buy", "sell", "delta",
       "maxdelta", "mindelta", "cumdelta", "deltash", "deltasl", "trades", "poc")
HEADER = ("version", *RAW, "delta_pct", "price_slow_ticks", "price20_ticks", "price5_ticks",
          "poc5_ticks", "profile_poc", "buy_stack", "sell_stack", "high_bid", "high_ask",
          "low_bid", "low_ask", "state", "accept", "trade_idea", "vol_ahead", "events")
MEDIUM_BARS = 20
FAST_BARS = 5
VOL_AHEAD_DELTA = 156
THRUST_POINTS = 62
THRUST_WINDOW = timedelta(minutes=30)


def sign(value):
    return (value > 0) - (value < 0)


def side(direction):
    return "up" if direction > 0 else "down"


@dataclass
class Footprint:
    raw: dict
    index: int
    time: datetime
    open: float
    high: float
    low: float
    close: float
    poc: float
    delta: int
    volume: int
    price_slow: int = None
    price_medium: int = None
    price_fast: int = None
    poc_fast: int = None
    profile_poc: float = None
    probe_high: float = None
    probe_low: float = None
    high_bid: int = None
    high_ask: int = None
    low_bid: int = None
    low_ask: int = None
    buy_stack: int = 0
    sell_stack: int = 0
    state: str = "Balanced"
    accept: str = "Two-sided"
    idea: str = "Watch the auction"
    vol_ahead: bool = False
    retested: bool = False
    lower_high: bool = False
    higher_low: bool = False
    events: list = field(default_factory=list)

    @classmethod
    def read(cls, raw):
        return cls(raw, int(raw["bar"]), datetime.fromisoformat(raw["time"]),
                   *(float(raw[key]) for key in ("open", "high", "low", "close", "poc")),
                   int(raw["delta"]), int(raw["volume"]))

    def add(self, code, priority=False):
        if priority:
            self.events.insert(0, code)
        else:
            self.events.append(code)

    def csv(self, version):
        profile = None if self.profile_poc is None else format(self.profile_poc, ".15g")
        delta_pct = self.delta / self.volume * 100 if self.volume else 0.0
        return (version, *(self.raw[key] for key in RAW), f"{delta_pct:.6f}",
                self.price_slow, self.price_medium, self.price_fast, self.poc_fast, profile,
                self.buy_stack, self.sell_stack, self.high_bid, self.high_ask,
                self.low_bid, self.low_ask, self.state, self.accept, self.idea,
                int(self.vol_ahead), "|".join(self.events))


class Translator:
    def __init__(self, options):
        self.options = options
        self.recent = deque(maxlen=max(options.window - 1, MEDIUM_BARS - 1, options.swing_bars * 2))
        self.thrust_window = deque()
        self.profile_window = deque()
        self.profile = Counter()
        self.last_high = None
        self.last_low = None
        self.buying_absorbed = None
        self.selling_absorbed = None
        self.structure = 0
        self.last_thrust = 0

    def past(self, lag):
        return self.recent[-lag] if 0 < lag <= len(self.recent) else None

    def ticks(self, price):
        return round(price / self.options.tick_size)

    def ladder(self, bar, levels):
        low, high = self.ticks(bar.low), self.ticks(bar.high)
        if len(levels) != high - low + 1 or low not in levels or high not in levels:
            raise ValueError(f"bar {bar.index} has missing or misaligned price levels")
        bar.high_bid, bar.high_ask = levels[high]
        bar.low_bid, bar.low_ask = levels[low]
        buys = sells = previous_bid = 0
        ratio = self.options.imbalance_ratio
        for tick in range(low, high + 1):
            bid, ask = levels[tick]
            if ratio > 1 and tick != low and ask > 0 and previous_bid > 0:
                buys = buys + 1 if ask >= ratio * previous_bid else 0
                sells = sells + 1 if previous_bid >= ratio * ask else 0
                bar.buy_stack = max(bar.buy_stack, buys)
                bar.sell_stack = max(bar.sell_stack, sells)
            else:
                buys = sells = 0
            previous_bid = bid
        if self.options.profile_bars > 0:
            self.update_profile(bar, levels)

    def update_profile(self, bar, levels):
        distribution = {tick: bid + ask for tick, (bid, ask) in levels.items() if bid + ask}
        self.profile.update(distribution)
        self.profile_window.append(distribution)
        if len(self.profile_window) > self.options.profile_bars:
            self.profile.subtract(self.profile_window.popleft())
            self.profile += Counter()
        if self.profile:
            tick = max(self.profile, key=lambda tick: (self.profile[tick], -tick))
            bar.profile_poc = tick * self.options.tick_size

    def recent_price(self, bar, lag):
        earlier = self.past(lag)
        return None if earlier is None else self.ticks(bar.close - earlier.close)

    @staticmethod
    def retest(bar, previous, code):
        if previous is not None and not previous.retested and bar.low <= previous.poc <= bar.high:
            bar.add(code)
            previous.retested = True

    def add_stack(self, bar, direction, candle, delta):
        run = bar.buy_stack if direction > 0 else bar.sell_stack
        if self.options.stack_min <= 0 or run < self.options.stack_min:
            return
        absorbed = candle == -direction
        if absorbed or delta == direction:
            name = "buy" if direction > 0 else "sell"
            bar.add(name + ("_stack_absorbed" if absorbed else "_stack"))

    def probes(self, bar, previous):
        high = previous.high if self.last_high is None else self.last_high.high
        low = previous.low if self.last_low is None else self.last_low.low
        if bar.high > high:
            bar.probe_high = high
            if bar.close <= high:
                bar.add("high_sweep_rejected", True)
        if bar.low < low:
            bar.probe_low = low
            if bar.close >= low:
                bar.add("low_sweep_rejected", True)
        if (previous.probe_high is not None and previous.close > previous.probe_high
                and previous.delta > 0 and bar.close <= previous.probe_high):
            bar.add("buyer_trap", True)
        if (previous.probe_low is not None and previous.close < previous.probe_low
                and previous.delta < 0 and bar.close >= previous.probe_low):
            bar.add("seller_trap", True)

    def swings(self, bar):
        width = self.options.swing_bars
        if width <= 0 or 2 * width > len(self.recent):
            return
        pivot = self.past(width)
        neighbours = [bar] + [self.past(lag) for lag in range(1, 2 * width + 1) if lag != width]
        if all(pivot.high > other.high for other in neighbours):
            if self.last_high is not None:
                self.swing_clue(bar, 1, sign(pivot.high - self.last_high.high))
            self.last_high = pivot
        if all(pivot.low < other.low for other in neighbours):
            if self.last_low is not None:
                self.swing_clue(bar, -1, sign(pivot.low - self.last_low.low))
            self.last_low = pivot

    def swing_clue(self, bar, direction, movement):
        if movement == direction:
            self.structure = direction
            if self.options.show_changepoints:
                bar.add("higher_high" if direction > 0 else "lower_low", True)
        elif movement == -direction:
            bar.lower_high |= direction > 0
            bar.higher_low |= direction < 0
            if self.options.show_changepoints:
                bar.add("lower_high" if direction > 0 else "higher_low", True)
            if self.structure == direction:
                self.structure = -direction
                if self.options.show_changepoints:
                    bar.add("trend_flip_down" if direction > 0 else "trend_flip_up", True)

    def setups(self, bar, previous):
        lookback = self.options.setup_lookback
        if previous is None or not self.options.show_setups or lookback <= 0:
            return
        if (bar.higher_low and self.selling_absorbed is not None
                and 0 < bar.index - self.selling_absorbed.index <= lookback and bar.close > previous.high):
            bar.add("setup_long", True)
        if (bar.lower_high and self.buying_absorbed is not None
                and 0 < bar.index - self.buying_absorbed.index <= lookback and bar.close < previous.low):
            bar.add("setup_short", True)

    def thrust(self, bar):
        earliest = bar.time - THRUST_WINDOW
        while self.thrust_window and self.thrust_window[0].time < earliest:
            self.thrust_window.popleft()
        direction = 0
        if self.thrust_window:
            movement = bar.close - self.thrust_window[0].close
            if abs(movement) >= THRUST_POINTS:
                direction = sign(movement)
        if direction and direction != self.last_thrust:
            bar.add("thrust_up" if direction > 0 else "thrust_down", True)
        self.last_thrust = direction
        self.thrust_window.append(bar)

    def update(self, bar, levels=None):
        if levels is not None:
            self.ladder(bar, levels)
        previous = self.past(1)
        bar.price_slow = self.recent_price(bar, self.options.window - 1)
        bar.price_medium = self.recent_price(bar, MEDIUM_BARS - 1)
        bar.price_fast = self.recent_price(bar, FAST_BARS)
        fast = self.past(FAST_BARS)
        if fast is not None and bar.poc and fast.poc:
            bar.poc_fast = self.ticks(bar.poc - fast.poc)
        price, value = sign(bar.price_fast or 0), sign(bar.poc_fast or 0)
        slow, medium = sign(bar.price_slow or 0), sign(bar.price_medium or 0)
        if price and price == value:
            bar.accept = "Accepted " + side(price)
            bar.add("value_" + side(price))

        candle, delta = sign(bar.close - bar.open), sign(bar.delta)
        delta_pct = bar.delta / bar.volume * 100 if bar.volume else 0.0
        signal = delta != 0 and abs(delta_pct) >= self.options.signal_threshold_pct
        self.retest(bar, self.buying_absorbed, "retest_buying_absorbed")
        self.retest(bar, self.selling_absorbed, "retest_selling_absorbed")
        absorption = signal and candle == -delta
        if absorption:
            bar.add("buying_absorbed" if delta > 0 else "selling_absorbed", True)
            if slow and slow != candle:
                bar.add("countertrend_absorption")

        self.add_stack(bar, 1, candle, delta)
        self.add_stack(bar, -1, candle, delta)
        if previous is not None:
            self.probes(bar, previous)
        top = bar.probe_high is not None and bar.high_ask == 0 and bar.close < bar.high
        bottom = bar.probe_low is not None and bar.low_bid == 0 and bar.close > bar.low
        if top:
            bar.add("buyers_exhausted", True)
        if bottom:
            bar.add("sellers_exhausted", True)
        if bar.high_bid and bar.high_ask:
            bar.add("unfinished_high")
        if bar.low_bid and bar.low_ask:
            bar.add("unfinished_low")

        self.swings(bar)
        self.setups(bar, previous)
        if absorption and bar.poc:
            if delta > 0:
                self.buying_absorbed = bar
            else:
                self.selling_absorbed = bar
        if self.options.version == 2 and self.options.instrument == "NQ":
            self.thrust(bar)
            bar.vol_ahead = self.options.period == "Minute5" and abs(bar.delta) >= VOL_AHEAD_DELTA

        if top != bottom:
            bar.state = "Topping" if top else "Bottoming"
        elif ((price and value and price != value) or "high_sweep_rejected" in bar.events
              or "low_sweep_rejected" in bar.events):
            bar.state = "Two-way"
        elif signal and price and price == value == delta:
            bar.state = "Imbalance " + side(price)

        larger = slow if slow == medium else 0
        if slow and medium and slow != medium:
            bar.idea = "Transition, stand down"
        elif (self.options.version == 2 and larger
              and (bar.state in ("Two-way", "Balanced") or price == -larger)):
            bar.idea = f"Larger auction {side(larger)}, stand down or scalps only"
        elif "setup_long" in bar.events or "setup_short" in bar.events:
            bar.idea = "Watch the higher low" if "setup_long" in bar.events else "Watch the lower high"
        elif larger:
            bar.idea = "Watch for continuation " + side(larger)
        self.recent.append(bar)


def level_groups(source, translator):
    rows = csv.DictReader(source)
    for number, group in groupby(rows, key=lambda row: int(row["bar"])):
        levels = {}
        for row in group:
            tick = translator.ticks(float(row["price"]))
            if tick in levels:
                raise ValueError(f"bar {number} repeats price tick {tick}")
            levels[tick] = int(row["bid"]), int(row["ask"])
        yield number, levels


def emit(source, level_source, options, out):
    translator = Translator(options)
    groups = level_groups(level_source, translator) if level_source is not None else iter(())
    group = next(groups, None)
    output = csv.writer(out, lineterminator="\n")
    output.writerow(HEADER)
    last_logged = None
    for row in csv.DictReader(source):
        bar = Footprint.read(row)
        if options.end is not None and bar.time > options.end:
            return
        ladder = None
        if level_source is not None:
            if group is None or group[0] != bar.index:
                raise ValueError(f"bar {bar.index} is missing its corresponding level group")
            ladder = group[1]
            group = next(groups, None)
        translator.update(bar, ladder)
        if (last_logged is None or bar.time < last_logged or
                (bar.time - last_logged).total_seconds() >= options.log_interval_seconds):
            if options.start is None or bar.time >= options.start:
                output.writerow(bar.csv(options.version))
            last_logged = bar.time
    if group is not None:
        raise ValueError(f"price levels start to extend past bar data at index {group[0]}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bars", help="VolDump bar CSV")
    parser.add_argument("--levels", help="matching one-tick-per-level VolDump CSV")
    parser.add_argument("--version", type=int, choices=(1, 2), required=True)
    parser.add_argument("--instrument", default="NQ")
    parser.add_argument("--period", choices=("Minute5", "Tick1000", "Other"), required=True)
    parser.add_argument("--tick-size", type=float, default=0.25)
    parser.add_argument("--start", type=datetime.fromisoformat, help="inclusive output time, retain earlier warm-up")
    parser.add_argument("--end", type=datetime.fromisoformat, help="inclusive output time")
    parser.add_argument("--window", type=int, default=50)
    parser.add_argument("--signal-threshold-pct", type=float, default=0)
    parser.add_argument("--imbalance-ratio", type=int, default=0)
    parser.add_argument("--stack-min", type=int, default=0)
    parser.add_argument("--show-changepoints", action="store_true")
    parser.add_argument("--swing-bars", type=int, default=0)
    parser.add_argument("--show-setups", action="store_true")
    parser.add_argument("--setup-lookback", type=int, default=0)
    parser.add_argument("--profile-bars", type=int, default=0)
    parser.add_argument("--log-interval-seconds", type=int, default=0)
    args = parser.parse_args()
    if (args.window < 2 or args.tick_size <= 0 or args.signal_threshold_pct < 0 or
            min(args.imbalance_ratio, args.stack_min, args.swing_bars, args.setup_lookback,
                args.profile_bars, args.log_interval_seconds) < 0):
        parser.error("window must be at least 2, tick size must be positive, and thresholds cannot be negative")
    with open(args.bars, encoding="utf-8-sig", newline="") as bars:
        if args.levels:
            with open(args.levels, encoding="utf-8-sig", newline="") as levels:
                emit(bars, levels, args, sys.stdout)
        else:
            emit(bars, None, args, sys.stdout)


if __name__ == "__main__":
    main()
