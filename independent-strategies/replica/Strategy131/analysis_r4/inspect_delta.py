"""Profile the previous-window sign hypothesis separately by submission slot."""

from collections import Counter

from boundary_pass import BoundaryFeed, Snapshot
from engine import EntryRule
from inputs import load_runs
from market import load_bars


def main():
    all_runs = load_runs()
    runs = [r for r in all_runs if r.config and r.config.RequireOppositeDelta and
              r.name.startswith("pr819") and r.series == "M5" and r.config.EnableTimeFilter
              and r.config.Direction == "Both" and (r.config.FlattenAtWindowEnd)]
    feed = BoundaryFeed(load_bars(), None, runs, {})
    for run in runs:
        eligible = dict(feed.setups(run, EntryRule(scope="opening")))
        obs = {feed.index[t.entry] - 1: t.side for t in run.trades}
        allowed = feed.check(run, Snapshot("change", "last", "opposite"))
        stats = Counter()
        previous_snapshot_agreement = Counter()
        for i, side in eligible.items():
            slot = feed.slot(i, run.config)
            stats[slot, i in obs, allowed(i, side)] += 1
            if i in obs:
                before = feed.contexts_for(run)[i][0]
                b = feed.bars
                previous_snapshot_agreement[slot, tuple(
                    (side * x > 0) - (side * x < 0) for x in
                    (b[before - 1].close - b[before - 2].close,
                     b[before - 1].close - b[before - 1].open,
                     b[before - 2].close - b[before - 3].close,
                     b[before].close - b[before - 1].close))] += 1
        print(run.name, sorted(stats.items()), flush=True)
        print("Snapshot signs on observed rows by slot", previous_snapshot_agreement.most_common(12), flush=True)


if __name__ == "__main__":
    main()
