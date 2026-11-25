"""Conditional readings for market-exit re-entry and gap execution."""
from collections import Counter
from dataclasses import replace
from itertools import product

from common import DOC, KEY, MINUTE_BARS, REENTRY_BARS, TICK_BARS, align, load_bars, load_trades, stamp_index
from entries import make_signals, predictions
from exits import ExitReading, compare_exits
from study import bands

TRIGGER = "wick within offset, current raw"
PRICE = ("market", 0)


def entry_scores(bars, trades, mapped, candidates, policy="immediate"):
    by_type, score, misses = Counter(), Counter(), []
    cursor = 0
    for n, (t, (e, x)) in enumerate(zip(trades, mapped)):
        prev = trades[n-1] if n else None
        exit_i = mapped[n-1][1] if n else 0
        if e is None or exit_i is None:
            continue
        step = {
            "immediate": 0,
            "after mid": int(bool(prev and prev.exit == "MidBandExit")),
            "after either market": int(bool(prev and prev.exit in {"MidBandExit", "Flatten"})),
            "two after mid": REENTRY_BARS if prev and prev.exit == "MidBandExit" else 0,
            "two after either market": REENTRY_BARS if prev and prev.exit in {"MidBandExit", "Flatten"} else 0,
        }[policy]
        while cursor < len(candidates) and candidates[cursor][0] < exit_i+step:
            cursor += 1
        if cursor >= len(candidates):
            score["missing"] += 1
            continue
        s, f, side, ep = candidates[cursor]
        label = "first" if prev is None else prev.exit
        side_stamp = (bars[f].time, side) == (t.et, t.side)
        if side_stamp:
            score["stamp and side"] += 1
        if side_stamp and ep == t.ep:
            score["exact"] += 1
        else:
            by_type[label, "early" if f < e else "later or same bar"] += 1
            misses.append((t.n, label, exit_i, e, s, f, t.side, side, t.ep, ep))
    return score, by_type, misses


def main():
    for bars, trades in (
        (load_bars(TICK_BARS), load_trades(DOC)),
        (load_bars(MINUTE_BARS, "2025-11-02 17:00", "2026-11-14"), load_trades(KEY)),
    ):
        mapped, s = align(bars, trades), bands(bars)
        baseline = ExitReading()
        print("Oracle count", len(trades))
        for reading in ("seconds", "strict", "minute"):
            cs = predictions(bars, make_signals(bars, s, reading), TRIGGER, PRICE)
            for policy in ("immediate", "after mid", "after either market", "two after mid", "two after either market"):
                score, types, misses = entry_scores(bars, trades, mapped, cs, policy)
                print(reading, policy, dict(score), dict(types))
                if reading == "seconds" and policy == "after either market":
                    print("first misses", misses[:25])
        for gap, priority in product(("open", "at level", "clipped level"),
                                     ("market before bracket", "open gap first", "target gap first")):
            reading = replace(baseline, target_gap=gap, market_priority=priority)
            score, misses = compare_exits(bars, s, trades, mapped, reading, True)
            print("exit gap, priority", gap, priority, dict(score))
            if (gap, priority) in {("open", "market before bracket"), ("clipped level", "target gap first")}:
                for n, e, x, name, xp, pi, pname, pxp in misses[:30]:
                    t = trades[n]
                    print("exit miss", n, "side", t.side, "entry", t.ep, "expected", x, name, xp,
                          "predicted", pi, pname, pxp, "exit bar", bars[x])
        timestamps = stamp_index(bars)
        for t, (e, x) in zip(trades, mapped):
            if len(timestamps[t.et]) > 1 or len(timestamps[t.xt]) > 1:
                print("ambiguous stamp", t.n, t, "mapping", e, x,
                      [(i, bars[i]) for i in sorted(set(timestamps[t.et]+timestamps[t.xt]))])
        for label, lo, hi in (("completed incl entry", 0, 0), ("incl exit", 0, 1), ("excl entry", 1, 0)):
            measured = Counter()
            for t, (e, x) in zip(trades, mapped):
                if e is None or x is None:
                    continue
                observed = [t.ep, t.xp]
                for b in bars[e+lo:x+hi]:
                    observed.extend((b.h, b.l))
                changes = [(value-t.ep)*t.side*5 for value in observed]
                measured["mae"] += -min(changes) == t.mae
                measured["mfe"] += max(changes) == t.mfe
                measured["both"] += -min(changes) == t.mae and max(changes) == t.mfe
            print("excursions", label, dict(measured))
        print()


if __name__ == "__main__":
    main()
