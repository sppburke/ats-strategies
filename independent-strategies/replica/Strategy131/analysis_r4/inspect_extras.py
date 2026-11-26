"""Link surplus entries to the preceding completed trade and setup data."""

import csv
from bisect import bisect_right
from collections import Counter

from engine import EntryRule, ExitRule, Feed, score
from inputs import load_runs
from market import HERE, POINT_VALUE, TICK, load_bars, load_volumetric

BEST = ExitRule(trigger="best-close", excursion="prior-bars", reversal="either")


def main():
    runs = [r for r in load_runs() if r.config and not r.config.RequireOppositeDelta]
    volume, deltas = load_volumetric()
    feeds = {"M5": Feed(load_bars(), None, [r for r in runs if r.series == "M5"]),
             "OFV5": Feed(volume, deltas, [r for r in runs if r.series == "OFV5"])}
    with (HERE / "extra_diagnostics.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("run", "entry", "side", "order_close", "fill_open", "previous_entry",
                         "previous_exit", "previous_side", "previous_reason", "previous_points",
                         "previous_MFE_points", "prior_same_side_entry", "prior_same_side_exit",
                         "prior_same_side_points", "prior_same_side_MFE_points"))
        for run in runs:
            feed = feeds[run.series]
            target = {t.identity: t for t in run.trades}
            split = {side: [t for t in run.trades if t.side == side] for side in (1, -1)}
            points = {side: [t.entry for t in split[side]] for side in split}
            times = [t.entry for t in run.trades]
            prediction = feed.simulate(run, exit_rule=BEST)
            print(run.name, score(prediction, run.trades))
            combos = Counter()
            for t in prediction:
                if t.identity in target:
                    actual = target[t.identity]
                    if t.comparable != actual.comparable:
                        print("row", t, actual)
                    continue
                idx = feed.index[t.entry]
                prev = run.trades[bisect_right(times, t.entry) - 1]
                same = split[t.side][bisect_right(points[t.side], t.entry) - 1]
                writer.writerow((run.name, t.entry, t.side, feed.bars[idx - 1].close, t.entry_price,
                                 prev.entry, prev.exit, prev.side, prev.exit_name, prev.points,
                                 prev.mfe / POINT_VALUE, same.entry, same.exit, same.points,
                                 same.mfe / POINT_VALUE))
                combos[(prev.side == t.side, prev.mfe / POINT_VALUE >= run.config.TrailTriggerTicks * TICK,
                        same.mfe / POINT_VALUE >= run.config.TrailTriggerTicks * TICK)] += 1
            print("Extras with prior trade in same direction, trail-sized MFE on prior trade,"
                  " trail-sized MFE on previous trade in same direction", combos)


if __name__ == "__main__":
    main()
