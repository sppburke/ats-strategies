#!/usr/bin/env python3
"""Conditional entry, forced-position exits and free-running Minute replay."""

import csv
import json
from bisect import bisect_left
from collections import namedtuple
from datetime import datetime, timedelta
from itertools import product
from pathlib import Path

from minute_data import (ADX_THRESHOLD, BAR, DISTANCE_TICKS, ENTRY_NAMES, INITIAL_TICKS,
                         LONG, POINT_VALUE, REV_NAMES, SHORT, TICK, TRIGGER_TICKS, WARMUP,
                         in_window, indicators, load_bars, session_day, sign)
from profile_oracle import PRIMARY, SECONDARY, load_trades

HERE = Path(__file__).resolve().parent
KEY_START = datetime(2025, 11, 1)
DIRECTIONS = (LONG, SHORT)
TREND_RULES = ("levels", "force-slope", "trend", "force-cross", "macd-cross",
               "histogram", "adx-ceiling", "trend-and-impulse")
GATES = ("full", "open", "open-or-carry")
DELTAS = ("unavailable", "strict-zero", "body", "delta", "location", "minute_delta")
EXIT_RULES = ("force-opposite", "force-slope-opposite", "macd-opposite", "macd-slope-opposite",
              "hist-opposite", "hist-slope-opposite", "either-level-opposite", "both-levels-opposite",
              "either-slope-opposite", "both-slopes-opposite", "body-opposite", "delta-opposite",
              "location-opposite", "minute-delta-opposite", "setup-loss", "all-agreement-loss",
              "reference-only")
Match = namedtuple("Match", "price stamp name")
EntryReading = namedtuple("EntryReading", "gate trend lag delta")
ExitReading = namedtuple("ExitReading", "rule lag stop_base trail_base")
SimTrade = namedtuple("SimTrade", "entry exit direction entry_price exit_price exit_name mae mfe")


def agreement(row, previous, direction, rule):
    floor = row.adx >= ADX_THRESHOLD
    force = row.force * direction > 0
    macd = row.macd * direction > 0
    fslope = row.force_slope * direction > 0
    mslope = row.macd_slope * direction > 0
    if rule == "levels":
        return floor and force and macd
    if rule == "force-slope":
        return floor and fslope and macd
    if rule == "trend":
        return floor and force and macd and fslope
    if rule == "both-slopes":
        return floor and force and macd and fslope and mslope
    if rule == "force-cross":
        return floor and force and macd and previous.force * direction <= 0
    if rule == "macd-cross":
        return floor and force and row.histogram * direction > 0 >= previous.histogram * direction
    if rule == "histogram":
        return floor and force and row.histogram * direction > 0
    if rule == "adx-ceiling":
        return not floor and force and macd
    if rule == "trend-and-impulse":
        return floor and force and macd and fslope and mslope and row.delta * direction > 0
    raise ValueError(rule)


def gate_level(stamp, prev_stamp, prev2_stamp):
    if not in_window(stamp) or stamp - prev_stamp != BAR:
        return 0
    if not in_window(prev_stamp):
        return 1
    if prev_stamp - prev2_stamp == BAR and not in_window(prev2_stamp):
        return 2
    return 3


def gate_passes(level, name):
    return level > 0 and (name == "full" or level == 1 or name == "open-or-carry" and level == 2)


def delta_passes(row, direction, rule):
    if rule == "unavailable":
        return True
    if rule == "strict-zero":
        return False
    return getattr(row, rule) * direction < 0


def compile_choices(stats, levels, entry_rules):
    """Evaluate each trend variant once and reuse it across window/delta variants."""
    trends = {}
    candidate_indices = [i for i, level in enumerate(levels) if level]
    for trend, lag in product(TREND_RULES, (0, 1)):
        trend_hits = []
        for i in candidate_indices:
            row, previous = stats[i - lag], stats[i - lag - 1]
            for side in DIRECTIONS:
                if agreement(row, previous, side, trend):
                    trend_hits.append((i, side))
        trends[trend, lag] = trend_hits
    return {
        reading: [(i, side) for i, side in trends[reading.trend, reading.lag]
                  if gate_passes(levels[i], reading.gate) and delta_passes(stats[i], side, reading.delta)]
        for reading in entry_rules
    }


def entry_scores(signals, trades, idx, start):
    signal_indices = [i for i, _ in signals]
    signal_set = set(signals)
    conditional = 0
    qualified = 0
    for t in trades:
        qualified += (idx[t.entry] - 1, t.direction) in signal_set
    previous_exits = [idx[t.exit] for t in trades[:-1]]
    for previous_exit, t in zip(previous_exits, trades[1:]):
        position = bisect_left(signal_indices, max(previous_exit, start))
        if position < len(signals):
            conditional += signals[position] == (idx[t.entry] - 1, t.direction)
    return conditional, qualified


def reversal(row, previous, side, rule):
    simple = {
        "force-opposite": row.force,
        "force-slope-opposite": row.force_slope,
        "macd-opposite": row.macd,
        "macd-slope-opposite": row.macd_slope,
        "hist-opposite": row.histogram,
        "hist-slope-opposite": row.hist_slope,
        "body-opposite": row.body,
        "delta-opposite": row.delta,
        "location-opposite": row.location,
        "minute-delta-opposite": row.minute_delta,
    }
    if rule in simple:
        return simple[rule] * side < 0
    if rule == "either-level-opposite":
        return min(row.force * side, row.macd * side) < 0
    if rule == "both-levels-opposite":
        return max(row.force * side, row.macd * side) < 0
    if rule == "either-slope-opposite":
        return min(row.force_slope * side, row.macd_slope * side) < 0
    if rule == "both-slopes-opposite":
        return max(row.force_slope * side, row.macd_slope * side) < 0
    if rule == "setup-loss":
        return not agreement(row, previous, side, "trend")
    if rule == "all-agreement-loss":
        return not agreement(row, previous, side, "both-slopes")
    if rule == "reference-only":
        return False
    raise ValueError(rule)


def session_last(bars):
    return {i for i, bar in enumerate(bars)
            if i + 1 == len(bars) or session_day(bar.stamp) != session_day(bars[i + 1].stamp)}


def position(bars, stats, lasts, e, entry_price, side, reading):
    """Run one position, starting at an oracle or simulated entry fill."""
    base = entry_price if reading.stop_base == "fill" else bars[e - 1].close
    stop = base - side * INITIAL_TICKS * TICK
    best, worst = 0.0, 0.0
    trailing_best = 0.0
    pending = None
    was_inside = in_window(bars[e - 1].stamp)
    for j in range(e, len(bars)):
        bar = bars[j]
        if pending is not None:
            movement = (bar.open - entry_price) * side
            return Match(bar.open, bar.stamp, pending), j, min(worst, movement), max(best, movement)
        favorable = bar.high if side == LONG else bar.low
        adverse = bar.low if side == LONG else bar.high
        best = max(best, (favorable - entry_price) * side)
        worst = min(worst, (adverse - entry_price) * side)
        if (adverse - stop) * side <= 0:
            price = bar.open if (bar.open - stop) * side <= 0 else stop
            return Match(price, bar.stamp, "Stop loss"), j, worst, best
        if j in lasts:
            return Match(bar.close, bar.stamp, "Exit on session close"), j + 1, worst, best
        now_inside = in_window(bar.stamp)
        if was_inside and not now_inside:
            pending = "FMA_WindowExitLong" if side == LONG else "FMA_WindowExitShort"
        elif reversal(stats[j - reading.lag], stats[j - reading.lag - 1], side, reading.rule):
            pending = REV_NAMES[side]
        was_inside = now_inside
        anchor = bar.close if reading.trail_base == "close" else favorable
        trailing_best = max(trailing_best, (anchor - entry_price) * side)
        if trailing_best >= TRIGGER_TICKS * TICK:
            candidate = entry_price + side * (trailing_best - DISTANCE_TICKS * TICK)
            stop = max(stop * side, candidate * side) * side
    return None, len(bars), worst, best


def exit_scores(reading, bars, stats, lasts, trades, idx):
    result = dict(name=0, stamp=0, price=0, exact=0, excursions=0)
    for t in trades:
        model, _, worst, best = position(bars, stats, lasts, idx[t.entry], t.entry_price, t.direction, reading)
        if model is None:
            continue
        result["name"] += model.name == t.exit_name
        result["stamp"] += model.stamp == t.exit
        result["price"] += model.price == t.exit_price
        exact = model == Match(t.exit_price, t.exit, t.exit_name)
        result["exact"] += exact
        result["excursions"] += exact and (-worst * POINT_VALUE, best * POINT_VALUE) == (t.mae, t.mfe)
    return result


def simulate(potential, reading, bars, stats, lasts, start):
    result = []
    next_flat = start
    for i, side in potential:
        if i < next_flat or i in lasts:
            continue
        e = i + 1
        ep = bars[e].open
        model, next_flat, worst, best = position(bars, stats, lasts, e, ep, side, reading)
        if model is not None:
            result.append(SimTrade(bars[e].stamp, model.stamp, side, ep, model.price, model.name,
                                   -worst * POINT_VALUE, best * POINT_VALUE))
    return result


def summarize_sim(simulated, oracle):
    by_entry = {t.entry_id: t for t in oracle}
    shared = core = full = 0
    for t in simulated:
        match = by_entry.get((t.entry, t.direction))
        if match is None:
            continue
        shared += 1
        exact = (t.exit, t.entry_price, t.exit_price, t.exit_name, ENTRY_NAMES[t.direction], 1) == (
            match.exit, match.entry_price, match.exit_price, match.exit_name, match.entry_name, match.quantity)
        core += exact
        full += exact and (t.mae, t.mfe) == (match.mae, match.mfe)
    return dict(simulated=len(simulated), oracle=len(oracle), shared=shared, core=core,
                exact_with_excursions=full, recall=shared / len(oracle),
                precision=shared / len(simulated) if simulated else 0.0,
                net_sim=sum((t.exit_price - t.entry_price) * t.direction * POINT_VALUE for t in simulated),
                net_oracle=sum(t.pnl for t in oracle))


def main():
    bars = load_bars()
    stats = indicators(bars)
    idx = {b.stamp: i for i, b in enumerate(bars)}
    lasts = session_last(bars)
    local = [t for t in load_trades(PRIMARY) if idx.get(t.entry, 0) > WARMUP and t.exit in idx]
    short_run = load_trades(SECONDARY)
    levels = [gate_level(b.stamp, bars[i - 1].stamp, bars[i - 2].stamp)
              if i >= WARMUP and i + 1 < len(bars) and i not in lasts else 0
              for i, b in enumerate(bars)]
    all_entry = [EntryReading(*r) for r in product(GATES, TREND_RULES, (0, 1), DELTAS)]
    all_exit = [ExitReading(*r) for r in product(EXIT_RULES, (0, 1), ("fill", "signal"), ("close", "extreme"))]
    entries = compile_choices(stats, levels, all_entry)
    exit_results = {rule: exit_scores(rule, bars, stats, lasts, local, idx) for rule in all_exit}
    best_exit = max(all_exit, key=lambda r: exit_results[r]["exact"])
    print(f"Local sample {len(local)} oracle trades, {len(local) - 1} conditional pairs.")
    print("Exit models on forced oracle fills:")
    with (HERE / "exit_readings.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow((*ExitReading._fields, *next(iter(exit_results.values())).keys()))
        for rule, results in exit_results.items():
            writer.writerow((*rule, *results.values()))
        for rule in (ExitReading(name, lag, "fill", "close") for name, lag in product(EXIT_RULES, (0, 1))):
            print(rule.rule, f"lag={rule.lag}", exit_results[rule])
    print("Best exit:", best_exit, exit_results[best_exit])
    scores = []
    start = WARMUP
    for rule, potential in entries.items():
        conditional, qualified = entry_scores(potential, local, idx, start)
        simulation = simulate(potential, best_exit, bars, stats, lasts, start)
        metrics = summarize_sim(simulation, local)
        metrics.update(conditional=conditional, qualified=qualified, potential=len(potential))
        scores.append((rule, metrics))
    with (HERE / "entry_readings.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow((*EntryReading._fields, *scores[0][1].keys()))
        for rule, metrics in scores:
            writer.writerow((*rule, *metrics.values()))
    def rank(row):
        _, m = row
        f1 = 2 * m["shared"] / (m["simulated"] + m["oracle"])
        return m["core"], f1, m["conditional"]
    ranking = sorted(scores, key=rank, reverse=True)
    print("Best joint scores by core identically priced trades, then entry F1:")
    for rule, metrics in ranking[:24]:
        print(rule, metrics)
    print("Best conditional entries:")
    for rule, metrics in sorted(scores, key=lambda row: (row[1]["conditional"], rank(row)), reverse=True)[:12]:
        print(rule, metrics)
    print("Unranked comparison: full-window lagged trend baseline")
    baseline = EntryReading("full", "trend-and-impulse", 1, "unavailable")
    print(baseline, dict(scores)[baseline])
    rule, metrics = ranking[0]
    simulation = simulate(entries[rule], best_exit, bars, stats, lasts, WARMUP)
    key_start = bisect_left([b.stamp for b in bars], KEY_START) + WARMUP
    key_sim = simulate(entries[rule], best_exit, bars, stats, lasts, key_start)
    print("Secondary simulation:", summarize_sim(key_sim, short_run))
    with (HERE / "best_simulated_trades.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(SimTrade._fields)
        writer.writerows(simulation)
    summary = dict(entry=rule._asdict(), exit=best_exit._asdict(), primary=metrics,
                   exit_scores=exit_results[best_exit], secondary=summarize_sim(key_sim, short_run))
    (HERE / "best_replay.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
