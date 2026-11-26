"""Score the joint risk-order alternatives suggested by the stop ledger."""

import csv
from dataclasses import replace
from itertools import product

from engine import EntryRule, ExitRule, Feed, score
from inputs import load_runs
from market import HERE, load_bars, load_volumetric


def run_pass():
    runs = [r for r in load_runs() if r.config and not r.config.RequireOppositeDelta]
    volume, deltas = load_volumetric()
    feeds = {"M5": Feed(load_bars(), None, [r for r in runs if r.series == "M5"]),
             "OFV5": Feed(volume, deltas, [r for r in runs if r.series == "OFV5"])}
    e, x = EntryRule(), ExitRule()
    candidates = []
    for trigger, trail, excursion, anchor, lag in product(
            ("extreme", "close", "best-close"), ("close", "extreme"), ("prior-bars", "path"),
            ("best", "current"), (False, True)):
        candidates.append(replace(x, trigger=trigger, trail=trail, excursion=excursion,
                                  anchor=anchor, lag_trail=lag))
    candidates += [replace(x, trigger="close", trail="extreme", excursion="prior-bars",
                           reversal="either")]
    total = []
    with (HERE / "risk_scores.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("reading", "run", "forced", *score([], [])))
        for rule in candidates:
            label = f"{rule.trigger}/{rule.trail}/{rule.excursion}/{rule.anchor}/lag={rule.lag_trail}/{rule.reversal}"
            exacts = []
            for run in runs:
                for forced in (False, True):
                    model = feeds[run.series].simulate(run, e, rule, forced=forced)
                    s = score(model, run.trades)
                    writer.writerow((label, run.name, forced, *s.values()))
                    if not forced:
                        exacts.append(s["exact"])
            total.append((sum(exacts), label, exacts))
    for row in sorted(total, reverse=True)[:20]:
        print(*row, flush=True)


if __name__ == "__main__":
    run_pass()
