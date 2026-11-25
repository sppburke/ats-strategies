"""Conditional exit replay, including first-bar brackets and Standard fill paths."""
from collections import Counter
from dataclasses import dataclass, replace

from common import DOC, FLATTEN, KEY, MINUTE_BARS, STOP_OFFSET, TICK_BARS, align, load_bars, load_trades
from entries import gate
from study import bands

TARGET_TICKS = 40  # fixed-ticks interpretation of the panel's Target1Pct = 40
STOP, TARGET, MID, FLAT = "Stop loss", "Profit target", "MidBandExit", "Flatten"


@dataclass(frozen=True)
class ExitReading:
    path: str = "closer extreme"
    on_entry_bar: bool = True
    target_touch: bool = False
    market_priority: str = "market before bracket"
    mid_source: str = "close"
    time_gate: str = "seconds"
    flatten_priority: bool = True
    flatten_outside: bool = True
    target_base: str = "fill plus ticks"
    target_gap: str = "open"


def target_gap_price(bar, target, reading):
    if reading.target_gap == "open":
        return bar.o
    if reading.target_gap == "clipped level":
        return min(bar.h, max(bar.l, target))
    return target


def bar_path(bar, side, model):
    if model == "closer extreme":
        high_first = bar.h - bar.o < bar.o - bar.l
    elif model == "closer, ties high":
        high_first = bar.h - bar.o <= bar.o - bar.l
    elif model == "farther extreme":
        high_first = bar.h - bar.o > bar.o - bar.l
    elif model == "stop first":
        high_first = side == -1
    elif model == "target first":
        high_first = side == 1
    elif model == "against candle":
        high_first = bar.c < bar.o
    elif model == "with candle":
        high_first = bar.c >= bar.o
    else:
        raise ValueError(model)
    return (bar.o, bar.h, bar.l, bar.c) if high_first else (bar.o, bar.l, bar.h, bar.c)


def bracket(bar, side, entry, stop, target, entering, reading):
    if entering and not reading.on_entry_bar:
        return None
    if not entering or entry == bar.o:
        if side*(bar.o-stop) <= 0:
            return bar.o, STOP
        if side*(bar.o-target) >= int(not reading.target_touch):
            return target_gap_price(bar, target, reading), TARGET

    hits_stop = (bar.l <= stop if side == 1 else bar.h >= stop)
    extreme = bar.h if side == 1 else bar.l
    hits_target = side*(extreme-target) >= int(not reading.target_touch)
    if not hits_stop and not hits_target:
        return None
    if (not entering or entry == bar.o) and hits_stop != hits_target:
        return (stop, STOP) if hits_stop else (target, TARGET)

    path = bar_path(bar, side, reading.path)
    active = not entering or entry == bar.o
    for p, q in zip(path, path[1:]):
        if not active and side*(q-entry) < 0:
            p, active = entry, True
        if not active:
            continue
        if side*(q-p) < 0 and side*(q-stop) <= 0:
            return stop, STOP
        if side*(q-p) > 0 and side*(q-target) >= int(not reading.target_touch):
            return target, TARGET
    return None


def market_signal(bar, side, mid, reading):
    outside = not gate(bar, reading.time_gate)
    flatten = outside if reading.flatten_outside else outside and bar.clock >= FLATTEN
    if flatten and reading.flatten_priority:
        return FLAT
    price = bar.c if reading.mid_source == "close" else (bar.h if side == 1 else bar.l)
    if side*(price-mid) >= 0:
        return MID
    return FLAT if flatten else None


def target_price(entry, side, series, i, base):
    if base == "fill plus ticks":
        return entry + TARGET_TICKS * side
    mid, upper, lower = series
    if base == "fraction to mid":
        return round(entry + TARGET_TICKS/100*(mid[i-1]-entry))
    if base == "fraction to opposite band":
        return round(entry + TARGET_TICKS/100*((upper if side == 1 else lower)[i-1]-entry))
    raise ValueError(base)


def replay_exit(bars, series, e, entry, side, reading):
    stop = entry-STOP_OFFSET*side
    target = target_price(entry, side, series, e, reading.target_base)
    pending = None
    middles = series[0]
    for i in range(e, len(bars)):
        bar = bars[i]
        if pending and reading.market_priority == "market before bracket":
            return i, bar.o, pending
        if pending and reading.market_priority in {"open gap first", "target gap first"}:
            if reading.market_priority == "open gap first" and side*(bar.o-stop) <= 0:
                return i, bar.o, STOP
            if side*(bar.o-target) >= int(not reading.target_touch):
                return i, target_gap_price(bar, target, reading), TARGET
            return i, bar.o, pending
        hit = bracket(bar, side, entry, stop, target, i == e, reading)
        if hit:
            return (i, *hit)
        if pending:
            return i, bar.o, pending
        pending = market_signal(bar, side, middles[i], reading)
    return None


def compare_exits(bars, series, trades, mapped, reading, details=False):
    scores, misses = Counter(), []
    for t, (e, x) in zip(trades, mapped):
        if e is None or x is None:
            continue
        p = replay_exit(bars, series, e, t.ep, t.side, reading)
        scores["tested"] += 1
        if p is None:
            continue
        i, price, name = p
        key = name == t.exit and bars[i].time == t.xt and price == t.xp
        scores["name"] += name == t.exit
        scores["stamp"] += bars[i].time == t.xt
        scores["price"] += price == t.xp
        scores["exact"] += key
        scores[(t.exit, "exact")] += key
        if not key and details:
            misses.append((t.n, e, x, t.exit, t.xp, i, name, price))
    return scores, misses


def main():
    for bars, trades in (
        (load_bars(TICK_BARS), load_trades(DOC)),
        (load_bars(MINUTE_BARS, "2025-11-02 17:00", "2026-11-14"), load_trades(KEY)),
    ):
        mapped, series = align(bars, trades), bands(bars)
        default = ExitReading()
        reading_list = [default]
        alternatives = {
            "path": ["closer, ties high", "farther extreme", "stop first", "target first", "against candle", "with candle"],
            "on_entry_bar": [False],
            "target_touch": [True],
            "market_priority": ["open gap first", "bracket before market"],
            "mid_source": ["wick"],
            "time_gate": ["minute", "strict"],
            "flatten_priority": [False],
            "flatten_outside": [False],
            "target_base": ["fraction to mid", "fraction to opposite band"],
        }
        reading_list.extend(replace(default, **{key: alt}) for key, alts in alternatives.items() for alt in alts)
        print("Oracle count", len(trades))
        for reading in reading_list:
            score, misses = compare_exits(bars, series, trades, mapped, reading, reading == default)
            changed = {k:v for k,v in vars(reading).items() if v != vars(default)[k]}
            print("changes", changed, "score", dict(score))
            if misses:
                print("first misses", misses[:30])
        print()


if __name__ == "__main__":
    main()
