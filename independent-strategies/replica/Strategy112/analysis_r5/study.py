"""Observable signal constraints and causal series for the Round 5 profiles."""
from collections import defaultdict
from dataclasses import dataclass
from itertools import accumulate

from data import load
from replay import opportunity_groups

PERIODS = ("CompressionLookback", "ATRLookback", "ATRAvgLookback", "VolumeLookback",
           "ROCPeriod", "OBVSmaPeriod", "BarStructureLookback", "StateSmoothBars")
PROFILE = (*PERIODS, "CompressionThreshold")


def sign(value):
    return (value > 0) - (value < 0)


def lag(series, n=1):
    return [series[0]] * min(n, len(series)) + series[:-n]


def sma(values, period):
    sums = list(accumulate(values, initial=0))
    return [(sums[i+1] - sums[max(0, i+1-period)]) / min(i+1, period)
            for i in range(len(values))]


def ema(values, period):
    alpha = 2 / (period + 1)
    result = [values[0]]
    for value in values[1:]:
        result.append(alpha * value + (1 - alpha) * result[-1])
    return result


def wilder(values, period):
    result = [values[0]]
    for i, value in enumerate(values[1:], 1):
        n = min(i+1, period)
        result.append(((n-1) * result[-1] + value) / n)
    return result


def wma(values, period):
    result = []
    for i in range(len(values)):
        n = min(i+1, period)
        result.append(2 * sum((n-j) * values[i-j] for j in range(n)) / (n*(n+1)))
    return result


def ratio(x, y):
    return [v / base if base else 1.0 for v, base in zip(x, y)]


def signature(run):
    return tuple(run.p(key) for key in PROFILE)


class Inputs:
    def __init__(self, bars):
        self.bars = bars
        self.close = c = [b.close for b in bars]
        prev = lag(c)
        self.range = [b.high - b.low for b in bars]
        self.tr = [max(r, abs(b.high-p), abs(b.low-p)) for r,b,p in zip(self.range,bars,prev)]
        self.volume = [b.volume for b in bars]
        self.body = [sign(b.close - b.open) for b in bars]
        self.obv = list(accumulate(sign(v-p)*vol for v,p,vol in zip(c,prev,self.volume)))
        self.directions = {}

    def direction(self, roc, obv, structure, smoothing):
        key = roc, obv, structure, smoothing
        if key not in self.directions:
            move = [max(-1, min(1, 100 * (c-p) / p)) for c,p in zip(self.close, lag(self.close, roc))]
            raw = [0.50*m + 0.30*sign(o-a) + 0.20*s for m,o,a,s in
                   zip(move, self.obv, sma(self.obv,obv), sma(self.body,structure))]
            self.directions[key] = ema(raw,smoothing)
        return self.directions[key]

@dataclass
class Profile:
    positives: dict
    negatives: dict
    runs: list


def observations(run, direction):
    """One labeled decision per actionable probe bar before its terminal trade."""
    side_limit = run.p("DirectionThreshold")
    ends = run.history.ends
    enabled = {1: run.p("EnableLongs"), -1: run.p("EnableShorts")}

    def eligible(i):
        d = direction[i]
        return abs(d) > side_limit and enabled[sign(d)] and i not in ends

    for between, i, side in opportunity_groups(run):
        for j in between:
            if eligible(j):
                yield j, False
        if sign(direction[i]) != side or not eligible(i):
            raise ValueError(f"Direction disagreement at {run.name}, bar {i}")
        yield i, True


def setup(runs, max_bars=None):
    inputs = {}
    profiles = {}
    labels = {}
    for frame in ("S90", "M2"):
        raw = [r for r in runs.values() if r.frame == frame and r.status == "ok"
               and r.variant.startswith("raw")]
        end = max(r.history.at[r.trades[-1].exit] for r in raw)
        end = max_bars or end+1
        x = inputs[frame] = Inputs(raw[0].history.bars[:end])
        profile_by_key = profiles[frame] = {}
        for run in raw:
            key = signature(run)
            profile = profile_by_key.setdefault(key, Profile(defaultdict(set), defaultdict(set), []))
            profile.runs.append(run)
            level = run.p("MagnitudeThreshold")
            by_run = labels[run.name] = {}
            for i, positive in observations(run, x.direction(*key[4:8])):
                (profile.positives if positive else profile.negatives)[level].add(i)
                by_run[i] = positive
        for key, profile in profile_by_key.items():
            for level, a in profile.positives.items():
                b = profile.negatives[level]
                assert not a & b, (frame, key, level, sorted(a & b)[:10])
    return inputs, profiles, labels


def audit(runs, inputs, profiles, labels):
    for frame, by_key in profiles.items():
        raw = runs[frame,"raw"]
        x = inputs[frame]
        print(frame, "available bars", len(raw.history.bars), "labeled prefix bars", len(x.close))
        print("raw traded rows", sum(len(run.trades) for p in by_key.values() for run in p.runs))
        for p in by_key.values():
            levels = sorted(p.positives.keys() | p.negatives.keys())
            for low in levels:
                for high in levels:
                    if low < high:
                        paradox = p.negatives[low] & p.positives[high]
                        assert not paradox, (frame, low, high, sorted(paradox)[:20])
            for run in p.runs:
                pairs = labels[run.name]
                common = pairs.keys() & labels[raw.name].keys()
                diff = [i for i in sorted(common) if pairs[i] != labels[raw.name][i]]
                first = raw.history.at[run.trades[0].entry] - 1
                print(run.variant, len(run.trades), "first", first,
                      "last", run.trades[-1].exit, "labeled", len(pairs),
                      "vs raw on common", len(common), len(diff), diff[:4])
        from itertools import pairwise
        for side in (1,-1):
            both = [(raw.history.at[b.entry]-1,a,b) for a,b in pairwise(raw.trades)
                    if a.side == b.side == side and raw.history.at[b.entry]-raw.history.at[a.entry] == 1]
            print("adjacent same-side positives", side, len(both),
                  [(i,str(a.entry),str(b.entry)) for i,a,b in both[:1]])


if __name__ == "__main__":
    runs = load()
    audit(runs,*setup(runs))
