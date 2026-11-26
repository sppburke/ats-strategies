"""Score fixed delta readings referencing previous windows and pre-window bars."""

import csv
from collections import defaultdict
from dataclasses import dataclass
from datetime import timedelta
from itertools import accumulate, product

from delta_pass import DeltaFeed
from engine import EntryRule, ExitRule, score
from inputs import load_runs
from market import DATA, HERE, STEP, load_bars, load_volumetric, sign


SELECTED_EXIT = ExitRule(trigger="best-close", excursion="prior-bars", reversal="force")
CONTEXT_PROXIES = ("body-volume", "change-volume", "carry-volume", "location-volume",
                   "body-range-volume", "raw-force", "raw-body", "change", "body",
                   "body-sign", "change-sign", "minute-body", "minute-change")
ANCHORS = ("prior-window", "previous-end", "after-end", "since-previous-start",
           "outside", "outside-session", "outside-calendar", "outside-first",
           "outside-last", "outside-initial-two", "outside-final-two", "since-start",
           "window-shift", "previous-window-first", "pre-session", "prior-session",
           "previous-day")


@dataclass(frozen=True)
class ContextReading:
    proxy: str
    vol: str
    anchor: str
    operation: str
    polarity: int = -1

    @property
    def name(self):
        polarity = {1: "same", -1: "opposite"}[self.polarity]
        return f"{self.proxy}/{self.vol}/{self.anchor}/{self.operation}/{polarity}"


def load_minutes():
    minute_path = DATA / "bardump/NQ_Minute1_20190101.csv"
    features = {}
    counts = defaultdict(int)
    one = timedelta(minutes=1)
    step = STEP // one
    from datetime import datetime
    with minute_path.open(newline="") as handle:
        reader = csv.reader(handle)
        next(reader)
        previous = None
        for _, stamp, o, _, _, c, v in reader:
            end = datetime.fromisoformat(stamp)
            end += ((-end.minute) % step) * one
            close, start, v = float(c), float(o), int(v)
            a, b = features.get(end, (0, 0))
            features[end] = (a + sign(close - start) * v,
                             b + sign(close - (previous if previous is not None else start)) * v)
            counts[end] += 1
            previous = close
    return {t: v for t, v in features.items() if counts[t] == step}


class ContextFeed(DeltaFeed):
    def __init__(self, bars, deltas, runs, minutes):
        super().__init__(bars, deltas, runs)
        self.contexts = {}
        self.measurements = {}
        self.minutes = minutes

    def feature(self, name):
        if name in ("minute-body", "minute-change") and name not in self.features:
            column = int(name == "minute-change")
            default = self.feature("change-volume" if column else "body-volume")[0]
            values = [self.minutes[b.stamp][column] if b.stamp in self.minutes else default[i]
                      for i, b in enumerate(self.bars)]
            self.features[name] = values, list(accumulate(values, initial=0))
        return super().feature(name)

    def contexts_for(self, run):
        c = run.config
        lo, hi = self.run_bars[run.name]
        key = lo, hi, c.EnableTimeFilter, c.StartTime, c.EndTime
        if key in self.contexts:
            return self.contexts[key]
        starts = set(i for i in range(lo + c.BarsRequiredToTrade, hi - 1)
                     if c.inside(self.clocks[i]) and self.slot(i, c))
        prior_window = None
        prior_day = None
        prior_session = None
        outside_start = None
        window_start = None
        session = day = lo
        prev = c.inside(self.clocks[lo])
        if prev:
            window_start = lo
        else:
            outside_start = lo
        contexts = {}
        for i in range(lo + 1, hi):
            opened = c.inside(self.clocks[i])
            if i in self.first:
                prior_session = session, i
                session = i
            if self.stamps[i].date() != self.stamps[i - 1].date():
                prior_day = day, i
                day = i
            if opened and not prev:
                window_start = i
            elif not opened and prev:
                outside_start = i
                prior_window = window_start, i
            prev = opened
            if i in starts and outside_start is not None and window_start > outside_start:
                contexts[i] = outside_start, window_start, session, day, prior_window, prior_session, prior_day
        self.contexts[key] = contexts
        return contexts

    def measurement(self, run, feature, anchor, operation):
        contexts = self.contexts_for(run)
        cache_key = id(contexts), feature, anchor, operation
        if cache_key in self.measurements:
            return self.measurements[cache_key]
        values, prefix = self.feature(feature)
        measurements = {}
        for i, (before, start, session, day, prior, prior_session, prior_day) in contexts.items():
            overlap = max(before, session)
            segments = {
                "prior-window": prior,
                "previous-end": (before - 1, before),
                "after-end": (before, before + 1),
                "since-previous-start": (prior[0], start) if prior else None,
                "outside": (before, start),
                "outside-session": (overlap, start),
                "outside-calendar": (max(before, day), start),
                "outside-first": (before, before + 1),
                "outside-last": (start - 1, start),
                "outside-initial-two": (before, min(before + 2, start)),
                "outside-final-two": (max(before, start - 2), start),
                "since-start": (start, i + 1),
                "previous-window-first": (prior[0], prior[0] + 1) if prior else None,
                "pre-session": (before, session),
                "prior-session": prior_session,
                "previous-day": prior_day,
            }
            span = segments.get(anchor)
            if anchor == "window-shift":
                # Rank the current window's net change from the previous opening.
                span = (prior[0], i + 1) if prior else None
            if not span:
                continue
            a, b = span
            if 0 <= a < b:
                if operation == "sum":
                    value = prefix[b] - prefix[a]
                elif operation == "mean-signed-from-open":
                    opening = self.bars[a].open
                    value = sum(sign(self.bars[j].close - opening) * self.bars[j].volume
                                for j in range(a, b))
                elif operation == "extreme":
                    low = min(prefix[a:b+1]) - prefix[a]
                    high = max(prefix[a:b+1]) - prefix[a]
                    value = high + low
                elif operation == "terminal-less-current":
                    value = (prefix[b] - prefix[a]) / (b - a) - values[i]
                else:
                    raise ValueError(operation)
                measurements[i] = value
        self.measurements[cache_key] = measurements
        return measurements

    def classify(self, run, reading):
        feature = "native" if self.deltas is not None and reading.vol == "native" else reading.proxy
        value = self.measurement(run, feature, reading.anchor, reading.operation)
        return lambda i, side: side * reading.polarity * value.get(i, 0) > 0


def context_readings():
    for proxy, vol, anchor in product(CONTEXT_PROXIES, ("common", "native"), ANCHORS):
        yield ContextReading(proxy, vol, anchor, "sum")
    for proxy, vol, anchor, component in product(
            ("body-volume", "change-volume", "location-volume", "raw-force", "change"),
            ("common", "native"), ("prior-window", "outside", "outside-session", "since-start"),
            ("terminal-less-current", "extreme")):
        yield ContextReading(proxy, vol, anchor, component)
    for vol, anchor in product(("common", "native"), ANCHORS):
        yield ContextReading("body-volume", vol, anchor, "sum", 1)
    for anchor in ANCHORS:
        yield ContextReading("body-volume", "common", anchor, "mean-signed-from-open")


def run_pass():
    runs = [r for r in load_runs() if r.config]
    volume, deltas = load_volumetric()
    minutes = load_minutes()
    feeds = {"M5": ContextFeed(load_bars(), None, [r for r in runs if r.series == "M5"], minutes),
             "OFV5": ContextFeed(volume, deltas, [r for r in runs if r.series == "OFV5"], minutes)}
    e = EntryRule(scope="opening")
    unchanged = {r.name: score(feeds[r.series].simulate(r, exit_rule=SELECTED_EXIT), r.trades)
                 for r in runs if not r.config.RequireOppositeDelta}
    unique = [r for r in runs if r.config.RequireOppositeDelta and (
              r.name in ("pr819_131_M5_1926_base", "pr819_131_M5_1926_adx0")
              or "start" in r.name or "end" in r.name)]
    no_trades = {r.name: score([], r.trades) for r in runs if not r.config.EnableTimeFilter}
    rank = []
    caches = {}
    with (HERE / "context_scores.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("reading", "run", *score([], [])))
        for reading in context_readings():
            scores = {}
            for r in runs:
                f = feeds[r.series]
                if r.name in unchanged:
                    s = unchanged[r.name]
                elif r.name in no_trades:
                    s = no_trades[r.name]
                else:
                    cache_key = r.name, (reading.proxy if f.deltas is None or reading.vol == "common"
                                         else "native"), reading.anchor, reading.operation, reading.polarity
                    if cache_key not in caches:
                        model = f.simulate(r, e, SELECTED_EXIT, delta=f.classify(r, reading))
                        caches[cache_key] = score(model, r.trades)
                    s = caches[cache_key]
                scores[r.name] = s
                writer.writerow((reading.name, r.name, *s.values()))
            errors = sum(scores[r.name]["extras"] + scores[r.name]["misses"] for r in unique)
            exact = sum(scores[r.name]["exact"] for r in unique)
            rank.append((errors, -exact, reading.name))
    for row in sorted(rank)[:35]:
        print(*row, flush=True)


if __name__ == "__main__":
    run_pass()
