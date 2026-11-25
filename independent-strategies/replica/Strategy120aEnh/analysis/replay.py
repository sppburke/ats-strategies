#!/usr/bin/env python3
"""Score fixed clock and exit readings using the available 1-minute bar files."""

import csv
import json
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, time, timedelta
from pathlib import Path

from oracles import CLASS, PRIMARY, RUNS, SHORT, load_trades, session_day

HERE = Path(__file__).resolve().parent
DATA = Path("/mnt/data/ats-strategies-backtests/2026-11-24-replication/_data")
HOUR = timedelta(hours=1)
WARMUP = 300
CASH_OPEN = time(8, 30)
PUBLISHED_UNADJUSTED_CLOCK = time(9, 30)
ATR_PERIOD = 14
STOP_MULT = 4.0
TARGET_MULT = 1.5
FALLBACK_STOP_TICKS = 640
FALLBACK_TARGET_TICKS = 240
MAX_BARS_IN_TRADE = 5
SLIPPAGE_TICKS = 2
CLOSE = "Exit on session close"
STOP = "Stop loss"
TARGET = "Profit target"
TIMED = "Timed market exit"
ENTRY_NAME = "BuyOpen"
# Standard futures contract specifications and the recorded Analyzer dates.
CASES = (
    ("Primary NQ", PRIMARY, "NQ", 0.25, 20.0, CASH_OPEN, None),
    ("Short-window NQ", SHORT, "NQ", 0.25, 20.0, PUBLISHED_UNADJUSTED_CLOCK,
     datetime(2025, 11, 1)),
    ("ES fit", RUNS / f"fit_{CLASS}__ES", "ES", 0.25, 50.0, CASH_OPEN, None),
    ("YM fit", RUNS / f"fit_{CLASS}__YM", "YM", 1.0, 5.0, CASH_OPEN, None),
    ("RTY fit", RUNS / f"fit_{CLASS}__RTY", "RTY", 0.1, 50.0, CASH_OPEN, None),
)
ENTRIES = {
    "E1": "June date-keyed at-or-after clock",
    "E2": "Trading-day-keyed at-or-after clock",
    "E3": "Adjacent bar clocks cross entry time",
    "E4": "Adjacent same-date clocks cross entry time",
    "E5": "Full bar timestamps cross today's entry time",
    "E6": "Calendar day and at-or-after clock before session opens",
    "E7": "Trading day matches calendar day and at-or-after clock",
    "E8": "Exact bar-close clock",
    "E9": "Entry clock within nominal bar",
    "E10": "Same-date clock crosses strictly above entry time",
}


@dataclass(frozen=True)
class ExitReading:
    name: str
    base: str = "signal close"
    target_touch: bool = False
    stop_first: bool = True
    cap_after_fill: int = 0
    close_slippage: bool = True
    gap_at_open: bool = True
    clamp_slippage: bool = False
    nearest_extreme_first: bool = False
    clamp_target_to_low: bool = False


EXITS = {
    "X1": ExitReading("June exit approximation with target touch", target_touch=True),
    "X2": ExitReading("Fill-price base with target touch", base="fill", target_touch=True),
    "X3": ExitReading("Entry-bar open base with target touch", base="open", target_touch=True),
    "X4": ExitReading("Signal close and target trade-through"),
    "X5": ExitReading("Signal close, trade-through and target first", stop_first=False),
    "X6": ExitReading("Five elapsed bars, then market exit", cap_after_fill=MAX_BARS_IN_TRADE),
    "X7": ExitReading("Five held bars, then market exit", cap_after_fill=MAX_BARS_IN_TRADE - 1),
    "X8": ExitReading("Session close without slippage", close_slippage=False),
    "X9": ExitReading("Stops and targets ignore opening gaps", gap_at_open=False),
    "X10": ExitReading("Fill-price base and target trade-through", base="fill"),
    "X11": ExitReading("Signal close and bounded fill slippage", clamp_slippage=True),
    "X12": ExitReading("Bounded slippage and nearest extreme first", clamp_slippage=True,
                       nearest_extreme_first=True),
    "X13": ExitReading("Bounded slippage, nearest extreme and target price floor",
                       clamp_slippage=True, nearest_extreme_first=True, clamp_target_to_low=True),
}
BEST_ENTRY = "E4"
BEST_EXIT = "X13"


@dataclass(frozen=True)
class Bar:
    stamp: datetime
    open: float
    high: float
    low: float
    close: float


def aggregate_session(minutes, reference_ends):
    end = minutes[-1].stamp
    reference_end = reference_ends.get(session_day(end), end)
    is_early = end.minute and end.hour < 15 and reference_end <= end
    buckets = {}
    for minute in minutes:
        stamp = minute.stamp
        hour_end = stamp if stamp.minute == 0 else stamp.replace(minute=0) + HOUR
        if is_early:
            hour_end = min(hour_end, end)
        if hour_end not in buckets:
            buckets[hour_end] = [minute.open, minute.high, minute.low, minute.close]
        else:
            values = buckets[hour_end]
            values[1] = max(values[1], minute.high)
            values[2] = min(values[2], minute.low)
            values[3] = minute.close
    return [Bar(stamp, *values) for stamp, values in buckets.items()]


def load_bars(symbol, reference_ends):
    bars, minutes, trading_day, ends = [], [], None, {}

    def finish_session():
        ends[trading_day] = minutes[-1].stamp
        bars.extend(aggregate_session(minutes, reference_ends))

    with (DATA / f"{symbol}_1min.csv").open(newline="") as stream:
        rows = csv.reader(stream)
        assert next(rows) == ["time", "open", "high", "low", "close", "volume"]
        for stamp, op, high, low, close, _ in rows:
            parsed = datetime.fromisoformat(stamp)
            day = session_day(parsed)
            if day != trading_day:
                if minutes:
                    finish_session()
                minutes, trading_day = [], day
            minutes.append(Bar(parsed, float(op), float(high), float(low), float(close)))
    finish_session()
    assert all(a.stamp < b.stamp for a, b in zip(bars, bars[1:]))
    return bars, ends


def atr_series(bars):
    result = [bars[0].high - bars[0].low]
    for index, bar in enumerate(bars[1:], start=1):
        previous_close = bars[index - 1].close
        true_range = max(bar.high - bar.low, abs(bar.high - previous_close),
                         abs(bar.low - previous_close))
        length = min(index + 1, ATR_PERIOD)
        result.append(((length - 1) * result[-1] + true_range) / length)
    return result


class Replay:
    def __init__(self, bars, tick, point_value, entry_time):
        self.bars = bars
        self.atr = atr_series(bars)
        self.index = {bar.stamp: i for i, bar in enumerate(bars)}
        self.session = [session_day(bar.stamp) for bar in bars]
        self.last_bar = {
            i for i, day in enumerate(self.session)
            if i + 1 == len(bars) or day != self.session[i + 1]
        }
        self.tick = tick
        self.point_value = point_value
        self.slip = SLIPPAGE_TICKS * tick
        self.entry_time = entry_time

    def price_equal(self, left, right):
        return abs(left - right) < self.tick / 1000

    def entry_slot(self, reading, index):
        now = self.bars[index].stamp
        if reading in ("E2", "E7"):
            return self.session[index]
        return now.date()

    def entry_gate(self, reading, index):
        now = self.bars[index].stamp
        before = self.bars[index - 1].stamp if index else None
        clock = now.time()
        if reading == "E8":
            return clock == self.entry_time
        if reading == "E9":
            threshold = datetime.combine(now.date(), self.entry_time)
            return now - HOUR < threshold <= now
        if reading == "E10":
            return (before is not None and before.date() == now.date()
                    and before.time() <= self.entry_time < clock)
        if clock < self.entry_time:
            return False
        if reading in ("E1", "E2"):
            return True
        if reading == "E3":
            return before is not None and before.time() < self.entry_time
        if reading == "E4":
            return (before is not None and before.date() == now.date()
                    and before.time() < self.entry_time)
        if reading == "E5":
            return before is None or before < datetime.combine(now.date(), self.entry_time)
        if reading in ("E6", "E7"):
            return self.session[index] == now.date()
        raise ValueError(reading)

    def entry_after(self, reading, previous):
        previous_fill = self.index[previous["e"]]
        prior_exit = self.index[previous["x"]]
        used = self.entry_slot(reading, previous_fill - 1)
        start = prior_exit + (previous["exit_name"] == CLOSE)
        for signal in range(start, len(self.bars)):
            slot = self.entry_slot(reading, signal)
            if slot != used and self.entry_gate(reading, signal):
                if signal not in self.last_bar:
                    return self.bars[signal + 1].stamp
                used = slot
        return None

    def entry_price(self, fill, reading):
        bar = self.bars[fill]
        price = bar.open + self.slip
        return min(price, bar.high) if reading.clamp_slippage else price

    def sale_price(self, raw, bar, reading):
        price = raw - self.slip
        return max(price, bar.low) if reading.clamp_slippage else price

    def brackets(self, reading, fill, entry):
        signal = fill - 1
        if signal < ATR_PERIOD:
            return entry - FALLBACK_STOP_TICKS * self.tick, entry + FALLBACK_TARGET_TICKS * self.tick
        base = self.bars[signal].close
        if reading.base == "fill":
            base = entry
        elif reading.base == "open":
            base = self.bars[fill].open
        atr = self.atr[signal]
        return (round((base - STOP_MULT * atr) / self.tick) * self.tick,
                round((base + TARGET_MULT * atr) / self.tick) * self.tick)

    def bar_exit(self, reading, index, fill, stop, target):
        bar = self.bars[index]
        if reading.cap_after_fill and index - fill > reading.cap_after_fill:
            return TIMED, self.sale_price(bar.open, bar, reading)
        hit_target = (bar.high > target and not self.price_equal(bar.high, target)
                      or reading.target_touch and self.price_equal(bar.high, target))
        hit_stop = bar.low < stop or self.price_equal(bar.low, stop)
        if reading.gap_at_open and index > fill:
            if bar.open < stop or self.price_equal(bar.open, stop):
                return STOP, self.sale_price(bar.open, bar, reading)
            if (bar.open > target and not self.price_equal(bar.open, target)
                    or reading.target_touch and self.price_equal(bar.open, target)):
                return TARGET, bar.open
        stop_first = reading.stop_first
        if reading.nearest_extreme_first:
            stop_first = bar.open - bar.low <= bar.high - bar.open
        if hit_stop and (stop_first or not hit_target):
            return STOP, self.sale_price(stop, bar, reading)
        if hit_target:
            price = max(target, bar.low) if reading.clamp_target_to_low else target
            return TARGET, price
        if index in self.last_bar:
            price = self.sale_price(bar.close, bar, reading) if reading.close_slippage else bar.close
            return CLOSE, price
        return None

    def exit_for_fill(self, reading, fill, entry):
        stop, target = self.brackets(reading, fill, entry)
        for index in range(fill, len(self.bars)):
            exit_fill = self.bar_exit(reading, index, fill, stop, target)
            if exit_fill is not None:
                name, price = exit_fill
                return self.bars[index].stamp, name, price
        raise AssertionError("Every local session must have a last bar")

    def run(self, entry_reading, exit_reading):
        position, pending, used = None, None, None
        for index, bar in enumerate(self.bars):
            if pending is not None:
                assert pending == index - 1
                pending = None
                entry = self.entry_price(index, exit_reading)
                stop, target = self.brackets(exit_reading, index, entry)
                position = index, entry, stop, target
            close_after_update = False
            if position is not None:
                fill, entry, stop, target = position
                exit_fill = self.bar_exit(exit_reading, index, fill, stop, target)
                if exit_fill is not None:
                    name, price = exit_fill
                    close_after_update = name == CLOSE
                    points = price - entry
                    yield {
                        "e": self.bars[fill].stamp, "x": bar.stamp, "side": "Long",
                        "entry_name": ENTRY_NAME, "exit_name": name, "ep": entry, "xp": price,
                        "pnl": round(points * self.point_value, 2), "quantity": 1,
                        "commission": 0.0, "mode": "Backtest", "points": points,
                    }
                    position = None
            if position is None and not close_after_update:
                slot = self.entry_slot(entry_reading, index)
                if slot != used and self.entry_gate(entry_reading, index):
                    used = slot
                    if index not in self.last_bar:
                        pending = index


def compare_exit(replay, trade, predicted):
    stamp, name, price = predicted
    return stamp == trade["x"] and name == trade["exit_name"] and replay.price_equal(price, trade["xp"])


def compare_trade(replay, oracle, sim):
    same = ("e", "x", "side", "entry_name", "exit_name", "quantity", "commission", "mode")
    return (all(sim[field] == oracle[field] for field in same)
            and all(replay.price_equal(sim[field], oracle[field]) for field in ("ep", "xp", "points"))
            and abs(oracle["pnl"] - sim["pnl"]) < 0.001)


def score_run(replay, oracle, simulated, first, last):
    key = lambda trade: (trade["e"], trade["side"])
    actual = {key(trade): trade for trade in oracle if first <= trade["e"] <= last}
    model = {key(trade): trade for trade in simulated if first <= trade["e"] <= last}
    shared = actual.keys() & model.keys()
    identical = {k for k in shared if compare_trade(replay, actual[k], model[k])}
    score = dict(
        oracle=len(actual), simulated=len(model), shared=len(shared), identical=len(identical),
        recall=len(shared) / len(actual), precision=len(shared) / len(model) if model else 0.0,
        free_running_identical_pct=100 * len(identical) / len(actual),
        net_sim=round(sum(t["pnl"] for t in model.values()), 2),
        net_oracle=round(sum(t["pnl"] for t in actual.values()), 2),
    )
    return (score, [actual[k]["e"] for k in sorted(actual.keys() - model.keys())],
            [model[k]["e"] for k in sorted(model.keys() - actual.keys())],
            [(actual[k], model[k]) for k in sorted(shared - identical)])


def replay_case(case, bars, original_bars):
    name, run, symbol, tick, point_value, entry_time, from_date = case
    if from_date is not None:
        bars = [bar for bar in bars if bar.stamp >= from_date]
    replay = Replay(bars, tick, point_value, entry_time)
    print(f"\n=== {name} ({symbol}), clock {entry_time}, {len(bars)} bars "
          f"{bars[0].stamp} through {bars[-1].stamp} ===")
    all_oracle = load_trades(run)
    first = bars[WARMUP + 1].stamp
    last = bars[-1].stamp
    oracle = [trade for trade in all_oracle if first <= trade["e"] <= last]
    mapped = [
        trade for trade in oracle
        if replay.index.get(trade["e"], 0) > 0 and trade["x"] in replay.index
    ]
    pairs = [
        (previous, following) for previous, following in zip(oracle, oracle[1:])
        if replay.index.get(previous["e"], 0) > 0 and previous["x"] in replay.index
    ]
    stats = dict(window=f"{first} through {last} US Central", conditional_entries={},
                 conditional_exits={}, free_running={})
    print(f"Warm scoring window {stats['window']}; {len(oracle)} oracle trades, "
          f"{len(mapped)} mapped, {len(pairs)} scored consecutive pairs")
    print(f"Unmapped entry or exit timestamps "
          f"{[(str(t['e']), str(t['x'])) for t in oracle if t not in mapped]}")
    print(f"Held > {MAX_BARS_IN_TRADE} elapsed bars: "
          f"{sum(replay.index[t['x']] - replay.index[t['e']] > MAX_BARS_IN_TRADE for t in mapped)}")
    print("Conditional entries, starting at previous oracle exit")
    for reading, description in ENTRIES.items():
        misses = [
            (previous["x"], following["e"], predicted)
            for previous, following in pairs
            for predicted in [replay.entry_after(reading, previous)]
            if (predicted, "Long") != (following["e"], following["side"])
        ]
        score = f"{len(pairs) - len(misses)}/{len(pairs)}"
        stats["conditional_entries"][reading] = score
        print(f"  {reading} {score}  {description}; first misses {misses[:3]}")
    print("Conditional exits, from actual oracle entry timestamp and price")
    for variant, reading in EXITS.items():
        exact, miss_kinds = Counter(), Counter()
        for trade in mapped:
            predicted = replay.exit_for_fill(reading, replay.index[trade["e"]], trade["ep"])
            if compare_exit(replay, trade, predicted):
                exact[trade["exit_name"]] += 1
            else:
                miss_kinds[(trade["exit_name"], predicted[1])] += 1
        score = f"{sum(exact.values())}/{len(oracle)}"
        stats["conditional_exits"][variant] = score
        print(f"  {variant:3s} {score}  {reading.name}; exact {dict(exact)}; misses {dict(miss_kinds)}")
    for reading in ("X4", BEST_EXIT):
        fill_deltas = Counter(
            round((trade["ep"] - replay.entry_price(replay.index[trade["e"]], EXITS[reading])) / tick, 6)
            for trade in mapped
        )
        print(f"{reading} entry fill oracle minus model, ticks: {dict(sorted(fill_deltas.items()))}")
    print("Free-running scores, one axis varied at a time")
    combinations = [(e, BEST_EXIT) for e in ENTRIES]
    combinations.extend((BEST_ENTRY, x) for x in EXITS if x != BEST_EXIT)
    for entry, exit_variant in combinations:
        calculated = list(replay.run(entry, EXITS[exit_variant]))
        score, missing, extra, different = score_run(replay, oracle, calculated, first, last)
        stats["free_running"][f"{entry}/{exit_variant}"] = score
        print(f"  {entry}/{exit_variant:3s} {score['identical']}/{score['oracle']} identical, "
              f"{score['shared']} shared / {score['simulated']} simulated, "
              f"recall {score['recall']:.2%}, precision {score['precision']:.2%}; "
              f"net ${score['net_sim']:,.2f} vs ${score['net_oracle']:,.2f}")
        if (entry, exit_variant) == (BEST_ENTRY, BEST_EXIT):
            print(f"    Oracle only {[str(e) for e in missing]}")
            print(f"    Simulation only {[str(e) for e in extra]}")
            for actual, model in different:
                signature = lambda t: (t["ep"], t["xp"], str(t["x"]), t["exit_name"])
                fill = replay.bars[replay.index[actual["e"]]]
                modeled_exit = replay.bars[replay.index[model["x"]]]
                print(f"    {actual['e']} oracle {signature(actual)} model {signature(model)}")
                print(f"      Local fill bar {fill}; local model exit bar {modeled_exit}")
            if from_date is not None:
                full, _, _, _ = score_run(replay, all_oracle, calculated, bars[0].stamp, last)
                stats["include_seed"] = full
                print(f"    Full short-window including ATR start-up: {full}")
            if run == PRIMARY:
                full_day_end = datetime.combine(last.date(), time.min) - timedelta(microseconds=1)
                result = score_run(replay, oracle, calculated, first, full_day_end)[0]
                exit_exact = sum(
                    compare_exit(replay, trade, replay.exit_for_fill(
                        EXITS[exit_variant], replay.index[trade["e"]], trade["ep"]))
                    for trade in mapped if trade["e"] <= full_day_end
                )
                result["conditional_exits"] = f"{exit_exact}/{result['oracle']}"

                stats["complete_sessions"] = result
                print(f"    Primary excluding trailing truncated session: {result}")
    if bars is not original_bars and from_date is None:
        legacy = Replay(original_bars, tick, point_value, entry_time)
        old_score = score_run(legacy, oracle, legacy.run(BEST_ENTRY, EXITS[BEST_EXIT]), first, last)[0]
        stats["per_instrument_early_close"] = old_score
        print(f"  G1 per-instrument partial close baseline: {old_score}")
    return stats


def main():
    results = {}
    cached_symbol, bars, reference_ends, original_bars = None, None, {}, None
    for case in CASES:
        name, _, symbol, *_ = case
        if symbol != cached_symbol:
            original_bars, instrument_ends = load_bars(symbol, {})
            bars = original_bars
            if any(stamp.minute and stamp.hour < 15 and reference_ends.get(day, stamp) > stamp
                   for day, stamp in instrument_ends.items()):
                bars, _ = load_bars(symbol, reference_ends)
            if symbol in ("NQ", "ES"):
                for day, stamp in instrument_ends.items():
                    reference_ends[day] = max(stamp, reference_ends.get(day, stamp))
            cached_symbol = symbol
        results[name] = replay_case(case, bars, original_bars)
    (HERE / "replay.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
