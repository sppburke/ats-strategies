"""Check the phase and contents of a carried window-boundary snapshot."""

import csv
from dataclasses import dataclass
from itertools import product

from context_pass import ContextFeed, SELECTED_EXIT
from engine import EntryRule, score
from inputs import load_runs
from market import HERE, Stats, load_bars, load_volumetric


SOURCES = ("change", "body", "force", "force_slope", "macd", "macd_slope", "hist",
           "hist_slope", "location", "body-volume", "change-volume", "carry-volume",
           "raw-force", "raw-body", "location-volume", "body-range-volume", "dmi")
POSITIONS = ("last", "last-minus-one", "last-minus-two", "first-out", "first-out-plus-one",
             "last-for-second", "last-for-first", "last-two", "last-with-first-out")


@dataclass(frozen=True)
class Snapshot:
    source: str
    anchor: str
    op: str
    scale: str = "common"

    @property
    def name(self):
        return f"{self.source}/{self.anchor}/{self.op}/{self.scale}"


def readings():
    for source, anchor in product(SOURCES, POSITIONS):
        yield Snapshot(source, anchor, "opposite")
    for source, comparison, where in product(
            ("change", "body", "location", "force_slope", "raw-force", "body-volume"),
            ("minus", "sum", "or", "and", "relative-sign", "close-cross"),
            ("last", "first-out", "last-for-second", "last-for-first", "last-two")):
        yield Snapshot(source, where, comparison)
    for source in ("native", "native-sign", "native-session", "native-extreme"):
        for anchor in POSITIONS:
            yield Snapshot("change", anchor, "opposite", source)
    for source in ("change", "body", "force_slope", "raw-force", "body-volume"):
        for anchor in POSITIONS:
            yield Snapshot(source, anchor, "same")


class BoundaryFeed(ContextFeed):
    def check(self, run, reading):
        contexts = self.contexts_for(run)
        stats = self.stats(run)
        source = reading.source
        if self.deltas is not None and reading.scale != "common":
            if reading.scale == "native-extreme":
                get = lambda i: self.deltas[i].minimum + self.deltas[i].maximum
            else:
                values = self.feature(reading.scale)[0]
                get = values.__getitem__
        elif source == "dmi":
            get = lambda i: stats[i].di_diff
        elif source == "change":
            get = lambda i: stats[i].move
        elif source in Stats._fields:
            get = lambda i: getattr(stats[i], source)
        else:
            get = self.feature(source)[0].__getitem__
        op, anchor = reading.op, reading.anchor
        price = self.bars

        def check(i, side):
            context = contexts.get(i)
            if not context or context[4] is None:
                return False
            before, start, _, _, prior, _, _ = context
            if anchor == "last":
                indices = before - 1,
            elif anchor == "last-minus-one":
                indices = before - 2,
            elif anchor == "last-minus-two":
                indices = before - 3,
            elif anchor == "first-out":
                indices = before,
            elif anchor == "first-out-plus-one":
                indices = before + 1,
            elif anchor == "last-for-second":
                indices = before - 2 + (i - start),
            elif anchor == "last-for-first":
                indices = before - 1 - (i - start),
            elif anchor == "last-two":
                indices = before - 1, before - 2
            else:
                assert anchor == "last-with-first-out"
                indices = before - 1, before
            if min(indices) < prior[0] or max(indices) > i:
                return False
            value = sum(map(get, indices)) * side
            if op == "opposite":
                return value < 0
            if op == "same":
                return value > 0
            active = side * get(i - 1)
            if op == "minus":
                return value - active < 0
            if op == "sum":
                return value + active < 0
            if op == "or":
                return min(value, active) < 0
            if op == "and":
                return max(value, active) < 0
            if op == "relative-sign":
                return value < 0 < active
            assert op == "close-cross"
            return value < 0 and side * (price[i - 1].close - price[before - 1].close) > 0

        return check


def run_pass():
    runs = [r for r in load_runs() if r.config]
    vb, vd = load_volumetric()
    feeds = {"M5": BoundaryFeed(load_bars(), None, [r for r in runs if r.series == "M5"], {}),
             "OFV5": BoundaryFeed(vb, vd, [r for r in runs if r.series == "OFV5"], {})}
    entry = EntryRule(scope="opening")
    controls = {r.name: score(feeds[r.series].simulate(r, exit_rule=SELECTED_EXIT), r.trades)
                for r in runs if not r.config.RequireOppositeDelta}
    empty = {r.name: score([], r.trades) for r in runs if not r.config.EnableTimeFilter and
             r.config.RequireOppositeDelta}
    rank = []
    candidates = {}
    with (HERE / "boundary_scores.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("reading", "run", *score([], [])))
        for reading in readings():
            errors = exact = 0
            for r in runs:
                if r.name in controls:
                    s = controls[r.name]
                elif r.name in empty:
                    s = empty[r.name]
                else:
                    f = feeds[r.series]
                    key = r.name, reading.source, reading.anchor, reading.op, (
                        reading.scale if f.deltas is not None else "common")
                    if key not in candidates:
                        model = f.simulate(r, entry, SELECTED_EXIT, delta=f.check(r, reading))
                        candidates[key] = score(model, r.trades)
                    s = candidates[key]
                writer.writerow((reading.name, r.name, *s.values()))
                if r.name in ("pr819_131_M5_1926_base", "pr819_131_M5_1926_adx0") or (
                        r.name.startswith("pr819") and ("start" in r.name or "end" in r.name)):
                    errors += s["extras"] + s["misses"]
                    exact += s["exact"]
            rank.append((errors, -exact, reading.name))
    for row in sorted(rank)[:35]:
        print(*row, flush=True)


if __name__ == "__main__":
    run_pass()
