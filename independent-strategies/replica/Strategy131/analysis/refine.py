#!/usr/bin/env python3
"""Score fixed refinements of the lagged trend setup and Force formula."""

import csv
from bisect import bisect_left
from collections import deque
from itertools import product
from pathlib import Path

from minute_data import (ADX_THRESHOLD, FORCE_PERIOD, WARMUP, indicators, load_bars)
from profile_oracle import PRIMARY, SECONDARY, load_trades
from replay import (DIRECTIONS, KEY_START, ExitReading, agreement, entry_scores, exit_scores,
                    gate_level, session_last, simulate, summarize_sim)

HERE = Path(__file__).resolve().parent
PUBLISHED_ADX_RISE_LOOKBACK = 2  # Strategy 4's explicitly published rising-ADX comparison.
FILTERS = (
    "none", "setup-onset", "setup-persists", "force-slope-onset", "macd-slope-onset",
    "either-slope-onset", "both-slopes-onset", "force-accelerates", "macd-accelerates",
    "both-accelerate", "adx-rises", "adx-rises-two", "adx-crosses", "hist-aligned",
    "hist-rises", "hist-strengthens", "hist-rises-or-crosses", "body-aligned", "location-aligned",
    "dm-aligned", "volume-increases", "volume-decreases", "prior-body-opposed",
    "prior-delta-opposed", "prior-location-opposed", "prior-minute-delta-opposed",
    "setup-minute-delta-opposed", "setup-location-opposed",
)
FORCE_FORMS = ("ema", "sma", "wilder")
EXIT = ExitReading("force-slope-opposite", 1, "fill", "close")
SETUP_RULE = "trend-and-impulse"


def qualifies(i, direction, rule, bars, stats):
    row, prior = stats[i], stats[i - 1]
    first = prior.force_slope * direction <= 0
    second = prior.macd_slope * direction <= 0
    up = bars[i].high - bars[i - 1].high
    down = bars[i - 1].low - bars[i].low
    return {
        "none": True,
        "setup-onset": not agreement(prior, stats[i - 2], direction, SETUP_RULE),
        "setup-persists": agreement(prior, stats[i - 2], direction, SETUP_RULE),
        "force-slope-onset": first,
        "macd-slope-onset": second,
        "either-slope-onset": first or second,
        "both-slopes-onset": first and second,
        "force-accelerates": (row.force_slope - prior.force_slope) * direction > 0,
        "macd-accelerates": (row.macd_slope - prior.macd_slope) * direction > 0,
        "both-accelerate": min((row.force_slope - prior.force_slope) * direction,
                               (row.macd_slope - prior.macd_slope) * direction) > 0,
        "adx-rises": row.adx > prior.adx,
        "adx-rises-two": row.adx > stats[i - PUBLISHED_ADX_RISE_LOOKBACK].adx,
        "adx-crosses": prior.adx < ADX_THRESHOLD <= row.adx,
        "hist-aligned": row.histogram * direction > 0,
        "hist-rises": row.hist_slope * direction > 0,
        "hist-strengthens": min(row.histogram * direction, row.hist_slope * direction) > 0,
        "hist-rises-or-crosses": max(row.histogram * direction, row.hist_slope * direction) > 0,
        "body-aligned": row.body * direction > 0,
        "location-aligned": row.location * direction > 0,
        "dm-aligned": (up > max(0, down)) if direction > 0 else (down > max(0, up)),
        "volume-increases": bars[i].volume > bars[i - 1].volume,
        "volume-decreases": bars[i].volume < bars[i - 1].volume,
        "prior-body-opposed": prior.body * direction < 0,
        "prior-delta-opposed": prior.delta * direction < 0,
        "prior-location-opposed": prior.location * direction < 0,
        "prior-minute-delta-opposed": prior.minute_delta * direction < 0,
        "setup-minute-delta-opposed": row.minute_delta * direction < 0,
        "setup-location-opposed": row.location * direction < 0,
    }[rule]


def change_force(stats, form):
    if form == "ema":
        return stats
    updated = []
    track = deque()
    total = value = 0.0
    for row in stats:
        prior = value
        if form == "sma":
            track.append(row.force_raw)
            total += row.force_raw
            if len(track) > FORCE_PERIOD:
                total -= track.popleft()
            value = total / len(track)
        else:
            value = ((FORCE_PERIOD - 1) * value + row.force_raw) / FORCE_PERIOD
        updated.append(row._replace(force=value, force_slope=value - prior))
    return updated


def main():
    bars = load_bars()
    raw = indicators(bars)
    idx = {b.stamp: i for i, b in enumerate(bars)}
    last = session_last(bars)
    oracle = [t for t in load_trades(PRIMARY) if idx.get(t.entry, 0) > WARMUP and t.exit in idx]
    observed = {(idx[t.entry] - 1, t.direction) for t in oracle}
    secondary = load_trades(SECONDARY)
    key_start = bisect_left([b.stamp for b in bars], KEY_START) + WARMUP
    window_edges = [i for i in range(WARMUP, len(bars) - 1) if i not in last and
                    gate_level(bars[i].stamp, bars[i - 1].stamp, bars[i - 2].stamp) in (1, 2)]
    results = []
    for form in FORCE_FORMS:
        stats = change_force(raw, form)
        reference_exits = exit_scores(EXIT, bars, stats, last, oracle, idx)
        potential = [(i, direction) for i, direction in product(window_edges, DIRECTIONS)
                     if agreement(stats[i - 1], stats[i - 2], direction, SETUP_RULE)]
        if form == "ema":
            with (HERE / "selectivity_ledger.csv").open("w", newline="") as handle:
                writer = csv.writer(handle)
                writer.writerow(("submission", "setup", "side", "oracle", *FILTERS))
                for i, side in potential:
                    writer.writerow((bars[i].stamp, bars[i - 1].stamp, side, (i, side) in observed,
                                     *(int(qualifies(i - 1, side, r, bars, stats)) for r in FILTERS)))
        for rule in FILTERS:
            entries = [(i, side) for i, side in potential if qualifies(i - 1, side, rule, bars, stats)]
            conditional, qualified = entry_scores(entries, oracle, idx, WARMUP)
            replay = simulate(entries, EXIT, bars, stats, last, WARMUP)
            scores = summarize_sim(replay, oracle)
            key_replay = simulate(entries, EXIT, bars, stats, last, key_start)
            key_scores = summarize_sim(key_replay, secondary)
            results.append(dict(force=form, filter=rule, conditional=conditional, qualified=qualified,
                                exit_exact=reference_exits["exact"], **scores,
                                shorter_core=key_scores["core"], shorter_sim=key_scores["simulated"]))
    with (HERE / "refine_readings.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)
    for row in results:
        if row["force"] == "ema" or row["filter"] == "none" or row["core"] >= 38:
            print(f"{row['force']:7} {row['filter']:28} qualified {row['qualified']:2}/40  "
                  f"conditional {row['conditional']:2}/39  forced exits {row['exit_exact']:2}/40  "
                  f"free replay {row['core']:2}/40 from {row['simulated']:2}  "
                  f"shorter {row['shorter_core']:2}/14 from {row['shorter_sim']:2}")


if __name__ == "__main__":
    main()
