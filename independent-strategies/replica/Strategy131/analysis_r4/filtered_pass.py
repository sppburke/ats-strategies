"""Replay a two-close history fed exclusively by bars inside the time window."""

import csv
from dataclasses import dataclass, replace

from context_pass import SELECTED_EXIT
from engine import EntryRule, Feed, score
from inputs import load_runs
from market import HERE, load_bars, load_volumetric


FINAL_EXIT = replace(SELECTED_EXIT, reversal="either")


@dataclass(frozen=True)
class Filtered:
    source: str
    use_native: str = "none"

    @property
    def name(self):
        return f"{self.source}/{self.use_native}"


READINGS = (
    Filtered("close"), Filtered("open"), Filtered("midpoint"), Filtered("typical"),
    Filtered("close", "bar-delta"), Filtered("close", "cumulative"),
)


def delta_checks(feed, run, reading):
    values = {}
    c = run.config
    lo, hi = feed.run_bars[run.name]
    bars = feed.bars
    previous = earlier = None
    for i in range(lo, hi):
        if not c.inside(feed.clocks[i]):
            continue
        if previous is not None and earlier is not None:
            values[i] = previous if reading.use_native == "bar-delta" and feed.deltas else previous - earlier
        bar = bars[i]
        if feed.deltas is not None and reading.use_native != "none":
            delta = feed.deltas[i]
            value = delta.bar_delta if reading.use_native == "bar-delta" else delta.cumulative
        elif reading.source == "close":
            value = bar.close
        elif reading.source == "open":
            value = bar.open
        elif reading.source == "midpoint":
            value = (bar.high + bar.low) / 2
        else:
            assert reading.source == "typical"
            value = (bar.high + bar.low + bar.close) / 3
        earlier, previous = previous, value
    return lambda i, side: side * values.get(i, 0) < 0


def run_pass():
    runs = [r for r in load_runs() if r.config]
    vb, vd = load_volumetric()
    feeds = {"M5": Feed(load_bars(), None, [r for r in runs if r.series == "M5"]),
             "OFV5": Feed(vb, vd, [r for r in runs if r.series == "OFV5"])}
    with (HERE / "filtered_scores.csv").open("w", newline="") as output, (
            HERE / "filtered_differences.csv").open("w", newline="") as diagnostics:
        writer = csv.writer(output)
        differences = csv.writer(diagnostics)
        writer.writerow(("reading", "run", *score([], [])))
        differences.writerow(("run", "kind", "entry", "side", "keyed exit", "model exit"))
        for reading in READINGS:
            for r in runs:
                feed = feeds[r.series]
                gate = delta_checks(feed, r, reading) if r.config.RequireOppositeDelta else None
                replay = feed.simulate(r, EntryRule(), FINAL_EXIT, delta=gate)
                s = score(replay, r.trades)
                writer.writerow((reading.name, r.name, *s.values()))
                if reading == READINGS[0]:
                    if s["exact"] == s["reference"] == s["predicted"]:
                        assert [t.comparable for t in replay] == [t.comparable for t in r.trades], r.name
                    print(r.name, s, flush=True)
                    expected = {t.identity: t for t in r.trades}
                    actual = {t.identity: t for t in replay}
                    for identity in sorted(expected.keys() | actual.keys()):
                        a, b = expected.get(identity), actual.get(identity)
                        if a and b and a.comparable == b.comparable:
                            continue
                        differences.writerow((r.name, "different" if a and b else "missing" if a else "extra",
                                              *identity, (a.exit, a.exit_name) if a else "",
                                              (b.exit, b.exit_name) if b else ""))


if __name__ == "__main__":
    run_pass()
