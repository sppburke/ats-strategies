"""Test reversal timing and state-based controls for remaining engine extras."""

import csv
from dataclasses import replace
from itertools import product

from context_pass import SELECTED_EXIT
from engine import EntryRule, Feed, score
from inputs import load_runs
from market import HERE, TICK, load_bars, load_volumetric


ENTRY = EntryRule()
EXIT = replace(SELECTED_EXIT, reversal="either")


def carry_model(feed, run, arm, reset):
    bars, stats = feed.bars, feed.stats(run)
    c = run.config
    threshold = c.TrailTriggerTicks * TICK
    blocked_side = 0
    blocked_until = 0
    flat = 0
    prior = None
    predictions = []
    for order, side in feed.setups(run, ENTRY):
        if order < flat:
            continue
        if blocked_side and prior is not None:
            if reset == "session":
                released = feed.days[order] != feed.days[prior]
            elif reset == "other-setup":
                released = side != blocked_side
            else:
                col = "force" if reset == "force-level" else "macd"
                released = any(blocked_side * getattr(stats[j - 1], col) <= 0
                               for j in range(max(flat, blocked_until), order + 1))
            if released:
                blocked_side = 0
            blocked_until = order + 1
        if side == blocked_side:
            continue
        trade, flat = feed.trade_at(run, order + 1, side, ENTRY, EXIT)
        if trade is None:
            continue
        predictions.append(trade)
        if arm == "close":
            reaches = any(side * (bar.close - trade.entry_price) >= threshold
                          for bar in bars[order + 1:flat])
        elif arm == "high-low":
            reaches = any(side * ((bar.high if side > 0 else bar.low) - trade.entry_price) >= threshold
                          for bar in bars[order + 1:flat])
        else:
            assert arm == "exit-fill"
            reaches = trade.points >= threshold
        if reaches and trade.exit_name in ("FMA_RevExitLong", "FMA_RevExitShort"):
            prior = flat
            blocked_side = side
            blocked_until = flat
    return predictions


def delayed_model(feed, run, after):
    flat = 0
    predictions = []
    for order, side in feed.setups(run, ENTRY):
        if order < flat:
            continue
        trade, flat = feed.trade_at(run, order + 1, side, ENTRY, EXIT)
        if trade is None:
            continue
        predictions.append(trade)
        if after == "all" or trade.exit_name == "Stop loss":
            flat += 1
    return predictions


def run_pass():
    runs = [r for r in load_runs() if r.config and not r.config.RequireOppositeDelta]
    vb, vd = load_volumetric()
    feeds = {"M5": Feed(load_bars(), None, [r for r in runs if r.series == "M5"]),
             "OFV5": Feed(vb, vd, [r for r in runs if r.series == "OFV5"])}
    with (HERE / "residual_scores.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("reading", "run", *score([], [])))
        for run in runs:
            feed = feeds[run.series]
            for reason in ("force", "either"):
                x = replace(EXIT, reversal=reason)
                prediction = feed.simulate(run, ENTRY, x)
                s = score(prediction, run.trades)
                writer.writerow(("selected trail with " + reason, run.name, *s.values()))
                print(run.name, reason, s, flush=True)
            for after in ("all", "stop"):
                s = score(delayed_model(feed, run, after), run.trades)
                writer.writerow(("re-entry delay after " + after, run.name, *s.values()))
            for arm, reset in product(("close", "high-low", "exit-fill"),
                                      ("session", "force-level", "macd-level", "other-setup")):
                s = score(carry_model(feed, run, arm, reset), run.trades)
                writer.writerow((f"carry {arm} until {reset}", run.name, *s.values()))


if __name__ == "__main__":
    run_pass()
