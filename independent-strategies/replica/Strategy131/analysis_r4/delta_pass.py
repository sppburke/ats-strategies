"""Evaluate fixed time-window delta interpretations against every valid run."""

import csv
import json
from dataclasses import dataclass
from itertools import accumulate, product

from engine import EntryRule, ExitRule, Feed, score
from inputs import compare_exports, load_runs
from market import HERE, load_bars, load_volumetric, sign


PROXIES = ("body-volume", "change-volume", "carry-volume", "location-volume",
           "body-range-volume", "raw-force", "raw-body", "change", "body",
           "body-sign", "change-sign")


@dataclass(frozen=True)
class Reading:
    proxy: str
    feed: str
    anchor: str
    placement: str
    polarity: int
    scope: str

    @property
    def label(self):
        return "/".join((self.proxy, self.feed, self.anchor, self.placement,
                         "opposite" if self.polarity < 0 else "same", self.scope))


class DeltaFeed(Feed):
    def __init__(self, bars, deltas, runs):
        super().__init__(bars, deltas, runs)
        self.features = {}
        self.coordinates = {}

    def feature(self, name):
        if name in self.features:
            return self.features[name]
        if name in ("native", "native-sign", "native-session"):
            if name == "native":
                values = [d.bar_delta for d in self.deltas]
            elif name == "native-sign":
                values = [sign(d.bar_delta) for d in self.deltas]
            else:
                values = [d.cumulative for d in self.deltas]
        else:
            values = []
            previous = self.bars[0].close
            direction = 0
            for bar in self.bars:
                body = bar.close - bar.open
                change = bar.close - previous
                previous = bar.close
                direction = sign(change) or direction
                spread = bar.high - bar.low
                if name == "body-volume":
                    value = sign(body) * bar.volume
                elif name == "change-volume":
                    value = sign(change) * bar.volume
                elif name == "carry-volume":
                    value = direction * bar.volume
                elif name == "location-volume":
                    value = ((2 * bar.close - bar.high - bar.low) * bar.volume / spread) if spread else 0
                elif name == "body-range-volume":
                    value = body * bar.volume / spread if spread else 0
                elif name == "raw-force":
                    value = change * bar.volume
                elif name == "raw-body":
                    value = body * bar.volume
                elif name == "change":
                    value = change
                elif name == "body":
                    value = body
                elif name == "body-sign":
                    value = sign(body)
                else:
                    assert name == "change-sign", name
                    value = sign(change)
                values.append(value)
        feature = values, list(accumulate(values, initial=0))
        self.features[name] = feature
        return feature

    def coordinate(self, run):
        c = run.config
        lo, hi = self.run_bars[run.name]
        key = lo, hi, c.EnableTimeFilter, c.StartTime, c.EndTime
        if key in self.coordinates:
            return self.coordinates[key]
        inside = [c.inside(t) for t in self.clocks[lo:hi]]
        outside_start = window_start = session_start = calendar_start = lo
        # Every potential signal in opening/carry is kept, including ADX 0.
        # Current inside bars are also kept for ungated continuous readings.
        coords = {}
        for i in range(lo, hi):
            was_inside = inside[i - lo - 1] if i > lo else True
            now_inside = inside[i - lo]
            if i in self.first:
                session_start = i
            if i == lo or self.stamps[i].date() != self.stamps[i - 1].date():
                calendar_start = i
            if not now_inside:
                if was_inside:
                    outside_start = i
            elif not was_inside:
                window_start = i
            coords[i] = (now_inside, outside_start, window_start, session_start, calendar_start)
        self.coordinates[key] = coords
        return coords

    def delta_filter(self, run, reading):
        c = run.config
        if reading.anchor == "bypass":
            return lambda i, side: True
        if reading.anchor == "deny":
            return lambda i, side: False
        if reading.anchor == "r3":
            r3 = lambda i, side: self.deltas is None or (
                self.deltas[i].minimum < 0 if side > 0 else self.deltas[i].maximum > 0)
            return lambda i, side: (not c.EnableTimeFilter or bool(self.slot(i, c))) and r3(i, side)
        if reading.anchor == "opening-only":
            return lambda i, side: bool(self.slot(i, c))
        if not c.EnableTimeFilter:
            return lambda i, side: False

        feature = reading.proxy
        if self.deltas is not None and reading.feed != "common":
            feature = reading.feed
        values, prefix = self.feature(feature)
        coords = self.coordinate(run)
        anchor, placement, polarity = reading.anchor, reading.placement, reading.polarity

        def allows(i, side):
            first_slot = self.slot(i, c) if reading.scope == "opening" else None
            if reading.scope == "opening" and not first_slot:
                return False
            now_inside, out, start, session, calendar = coords[i]

            def delta_at(j):
                cur_inside, before, opened, sess, day = coords[j]
                if anchor == "bar":
                    return values[j]
                if anchor == "masked-bar":
                    return 0 if cur_inside else values[j]
                if anchor == "outside":
                    return 0 if cur_inside else prefix[j + 1] - prefix[before]
                if anchor == "outside-session":
                    return 0 if cur_inside else prefix[j + 1] - prefix[max(before, sess)]
                if anchor == "outside-calendar":
                    return 0 if cur_inside else prefix[j + 1] - prefix[max(before, day)]
                if anchor == "session":
                    return prefix[j + 1] - prefix[sess]
                if anchor == "calendar":
                    return prefix[j + 1] - prefix[day]
                if anchor == "window":
                    return prefix[j + 1] - prefix[opened] if cur_inside else 0
                if anchor == "from-end":
                    return prefix[j + 1] - prefix[before]
                raise ValueError(anchor)

            if placement == "pre-window":
                if start <= out or coords[start - 1][0]:
                    return False
                delta = delta_at(start - 1)
            elif placement == "diff01":
                delta = delta_at(i) - delta_at(i - 1)
            elif placement == "diff02":
                delta = delta_at(i) - delta_at(i - 2)
            elif placement == "diff12":
                delta = delta_at(i - 1) - delta_at(i - 2)
            else:
                delta = delta_at(i - int(placement))
            return side * polarity * delta > 0
        return allows


def readings():
    for anchor in ("bypass", "deny", "r3", "opening-only"):
        yield Reading("-", "-", anchor, "-", -1, "-")
    for proxy, mode, polarity in product(PROXIES, ("common", "native"), (-1, 1)):
        for anchor in ("bar", "session", "calendar", "window", "from-end"):
            for placement in ("0", "1", "2", "pre-window"):
                yield Reading(proxy, mode, anchor, placement, polarity, "opening")
        for anchor in ("masked-bar", "outside", "outside-session", "outside-calendar"):
            for placement in ("1", "2", "diff01", "diff02", "diff12", "pre-window"):
                yield Reading(proxy, mode, anchor, placement, polarity,
                              "opening" if placement == "pre-window" else "all")
    for mode, anchor, placement, polarity in product(
            ("native-sign", "native-session"), ("bar", "outside", "outside-session"),
            ("1", "2", "diff01", "diff02", "diff12", "pre-window"), (-1, 1)):
        yield Reading("body-volume", mode, anchor, placement, polarity, "opening")


def run_pass():
    all_runs = load_runs()
    runs = [r for r in all_runs if r.config]
    volume, deltas = load_volumetric()
    feeds = {"M5": DeltaFeed(load_bars(), None, [r for r in runs if r.series == "M5"]),
             "OFV5": DeltaFeed(volume, deltas, [r for r in runs if r.series == "OFV5"])}
    e, x = EntryRule(), ExitRule(trigger="best-close", excursion="prior-bars")
    no_delta = {r.name: score(feeds[r.series].simulate(r, e, x), r.trades)
                for r in runs if not r.config.RequireOppositeDelta}
    unique = [r for r in runs if r.config.RequireOppositeDelta and
              r.name not in ("ofctl_K131_M5_1926", "ofctl_K131_M5_2526", "vol_K131_2526",
                             "vol_K131_2608", "pr819_131_M5_1926_noflat",
                             "pr819f_131_M5_1926_long", "pr819f_131_M5_1926_short",
                             "pr819_131_M5_2526_base", "pr819_131_OFV5_2526_base",
                             "pr819_131_M5_2526_notime", "pr819_131_OFV5_2526_notime",
                             "pr819f_131_OFV5_2526_wide")]
    rank = []
    same_feed_scores = {}
    with (HERE / "delta_scores.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("reading", "run", *score([], [])))
        for reading in readings():
            scores = {}
            for r in runs:
                f = feeds[r.series]
                if r.name in no_delta:
                    s = no_delta[r.name]
                else:
                    cache_key = r.name, reading.proxy, reading.feed if f.deltas is not None else "common", (
                        reading.anchor, reading.placement, reading.polarity, reading.scope)
                    if cache_key not in same_feed_scores:
                        scope = {"opening": "opening", "all": "delta-near"}.get(reading.scope, "whole")
                        e = EntryRule(scope=scope)
                        d = f.delta_filter(r, reading)
                        if reading.anchor not in ("bypass", "r3") and not r.config.EnableTimeFilter:
                            model = []
                        else:
                            model = f.simulate(r, e, x, delta=d)
                        same_feed_scores[cache_key] = score(model, r.trades)
                    s = same_feed_scores[cache_key]
                scores[r.name] = s
                writer.writerow((reading.label, r.name, *s.values()))
            errors = sum(scores[r.name]["extras"] + scores[r.name]["misses"] for r in unique)
            exact = sum(scores[r.name]["exact"] for r in unique)
            rank.append((errors, -exact, reading.label))
    for row in sorted(rank)[:35]:
        print(*row, flush=True)
    (HERE / "export_hashes.json").write_text(json.dumps(compare_exports(all_runs), indent=2) + "\n")


if __name__ == "__main__":
    run_pass()
