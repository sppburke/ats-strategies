#!/usr/bin/env python3
"""Check alignment and score fixed, individual signal features without fitting."""

import csv
from collections import Counter
from pathlib import Path

from minute_data import (ADX_THRESHOLD, BAR, INITIAL_TICKS, TICK, TRIGGER_TICKS, WARMUP,
                         indicators, load_bars, sign)
from profile_oracle import PRIMARY, SECONDARY, load_trades

HERE = Path(__file__).resolve().parent
FEATURES = ("force", "force_raw", "force_slope", "macd", "histogram", "macd_slope",
            "hist_slope", "delta", "body", "location", "minute_delta")


def check_fill(trades, bars, indices):
    results = Counter()
    misses = []
    for t in trades:
        e = indices.get(t.entry)
        x = indices.get(t.exit)
        if e is None or x is None or e <= WARMUP:
            continue
        results["eligible"] += 1
        results["entry exact next open"] += t.entry_price == bars[e].open
        results["entry exact signal close"] += t.entry_price == bars[e - 1].close
        results["exit exact next open"] += t.exit_price == bars[x].open
        results["exit exact signal close"] += t.exit_price == bars[x - 1].close
        results["input has consecutive entry and exit pairs"] += (
            bars[e].stamp - bars[e - 1].stamp == bars[x].stamp - bars[x - 1].stamp == BAR)
        if t.entry_price != bars[e].open or t.exit_price != bars[x].open:
            misses.append((t.idx, str(t.entry), t.entry_price - bars[e].open,
                           str(t.exit), t.exit_price - bars[x].open))
    print(dict(results))
    print("Mismatches (trade, entry timestamp, oracle-minus-local entry points, exit timestamp, exit points):")
    print(misses)


def feature_counts(samples, stats):
    result = {}
    for name in FEATURES:
        values = []
        for i, direction in samples:
            current, prior = sign(getattr(stats[i], name)), sign(getattr(stats[i - 1], name))
            values.append((current * direction, prior * direction))
        result[name] = (sum(now > 0 for now, _ in values), sum(now < 0 for now, _ in values),
                        sum(now > 0 >= prior for now, prior in values),
                        sum(now < 0 <= prior for now, prior in values))
    return result


def main():
    bars = load_bars()
    stats = indicators(bars)
    indices = {bar.stamp: i for i, bar in enumerate(bars)}
    print(f"Five-minute bars: {len(bars)}, {bars[0].stamp} through {bars[-1].stamp}")
    for run in (PRIMARY, SECONDARY):
        print(f"\nFill checks: {run}")
        check_fill(load_trades(run), bars, indices)
    trades = [t for t in load_trades(PRIMARY) if indices.get(t.entry, 0) > WARMUP and t.exit in indices]
    entries = [(indices[t.entry] - 1, t.direction) for t in trades]
    exits = [(indices[t.exit] - 1, t.direction) for t in trades]
    active = [(i, t.direction) for t in trades
              for i in range(indices[t.entry], indices[t.exit] - 1)]
    print(f"\nFeatures as (agrees with trade side, opposes trade side, crosses toward side,"
          " crosses away from side) at each oracle signal")
    print(f"{'feature':14} {'entry/'+str(len(entries)):22} {'exit/'+str(len(exits)):22} {'holding/'+str(len(active))}")
    counts = [feature_counts(sample, stats) for sample in (entries, exits, active)]
    for name in FEATURES:
        print(f"{name:14}", *(f"{str(c[name]):22}" for c in counts))
    for title, sample in (("entry", entries), ("exit", exits), ("holding", active)):
        print(f"ADX at {title}: >= {ADX_THRESHOLD} {sum(stats[i].adx >= ADX_THRESHOLD for i, _ in sample)}/{len(sample)}")
    print("Exit range traversals (in ticks from oracle entry price), before exit fill:")
    for label, adverse, bound in (("adverse", True, INITIAL_TICKS),
                                  ("favorable", False, TRIGGER_TICKS)):
        magnitudes = []
        for t in trades:
            e, x = indices[t.entry], indices[t.exit]
            moves = [(v - t.entry_price) * t.direction for b in bars[e:x] for v in (b.high, b.low)]
            magnitudes.append(max(0, -min(moves) if adverse else max(moves)) / TICK)
        print(f"{label}: max {max(magnitudes):g}; at least {bound}: {sum(v >= bound for v in magnitudes)}")
    with (HERE / "oracle_features.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("trade", "phase", "stamp", "direction", *stats[0]._fields))
        for t, (e, side), (x, _) in zip(trades, entries, exits):
            for phase, indices_in_phase in (("pre-entry", (e - 1,)), ("entry", (e,)),
                                           ("holding", range(e + 1, x)), ("exit", (x,))):
                for i in indices_in_phase:
                    writer.writerow((t.idx, phase, bars[i].stamp, side, *stats[i]))


if __name__ == "__main__":
    main()
