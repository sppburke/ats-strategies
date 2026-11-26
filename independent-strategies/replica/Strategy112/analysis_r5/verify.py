"""Check source-panel parity and independently transcribe the C# decision path."""
from collections import deque
import csv
from math import sqrt
import re

from backtest import measure
from data import PANEL_FIELDS, load
from release import select
from replay import replay
from screen import OUT, labels_for, violations, FIELDS
from readings import Features
from study import setup, signature

READING = {
    "compression":"root scaled deficit|current|SMA", "atr":"root excess|current|SMA|SMA",
    "volume":"unit excess|current|SMA", "weights":"R4", "smoother":"EMA",
    "gate":"smooth rise", "combine":"cap",
}


def panel_check(runs):
    source = (OUT.parent/"Strategy112Indep.cs").read_text()
    props = set(re.findall(r"public (?:int|double|bool) (\w+) \{ get; set; \}",source))
    assert props == PANEL_FIELDS
    assert source.count("[NinjaScriptProperty]") == len(props)
    for frame in ("S90","M2"):
        base = runs[frame,"base"]
        for name in props:
            value = re.search(rf"^\s*{name}\s*=\s*(\d+(?:\.\d+)?|true|false);",source,re.M)[1]
            default = (value=="true") if value in ("true","false") else float(value)
            assert default == base.p(name), name
    bounds = dict((name,value) for value,name in re.findall(
        r'\[Range\(([^)]+)\)\]\s*\[Display\(Name = "(\w+)"',source))
    assert bounds["CompressionThreshold"] == "0.05, 1.0"
    assert bounds["DirectionThreshold"].split(",")[0] == "0.01"
    assert bounds["MagnitudeThreshold"].split(",")[0] == "0.01"
    assert bounds["StateSmoothBars"].split(",")[0] == "2"
    for literal in ("Math.Sqrt(Math.Max(0.0, 1.0 - rangeRatio / CompressionThreshold))",
                    "Math.Sqrt(Math.Max(0.0, atr[0] / atrMean - 1.0))",
                    "Math.Min(1.0, 0.1 * compression + 0.2 * atrExpansion + 0.7 * volumeSurge)",
                    "smoothMagnitude = EMA(magnitude, StateSmoothBars);",
                    "energy <= MagnitudeThreshold || energy <= smoothMagnitude[prior]"):
        assert literal in source, literal
    print("39 panel defaults and the four probed range bounds checked against both base captures.")


class Mean:
    def __init__(self, period):
        self.size = period
        self.samples = deque()
        self.sum = 0.

    def next(self, value):
        if len(self.samples) == self.size:
            self.sum -= self.samples.popleft()
        self.sum += value
        self.samples.append(value)
        return self.sum / len(self.samples)


def source_reading(bars, parameters):
    compression_n, atr_n, atr_avg_n, volume_n, roc_n, obv_n, body_n, smooth_n, level = parameters
    r_mean, a_mean, a_baseline = Mean(compression_n), Mean(atr_n), Mean(atr_avg_n)
    v_mean, o_mean, b_mean = Mean(volume_n), Mean(obv_n), Mean(body_n)
    k = 2.0 / (smooth_n+1)
    prior_close = bars[0].open * .25
    obv_value, energy, signed_direction = 0., 0., 0.
    for i,b in enumerate(bars):
        o,h,l,c = (b.open*.25,b.high*.25,b.low*.25,b.close*.25)
        span = h-l
        tr = max(span,abs(h-prior_close),abs(l-prior_close))
        range_mean = r_mean.next(span)
        range_ratio = span/range_mean if range_mean>0 else 1.
        compression = sqrt(max(0.,1-range_ratio/level))
        atr = a_mean.next(tr)
        baseline = a_baseline.next(atr)
        expansion = sqrt(max(0.,atr/baseline-1.)) if baseline>0 else 0.
        volume_mean = v_mean.next(b.volume)
        surge = max(0.,min(1.,b.volume/volume_mean-1)) if volume_mean>0 else 0.
        raw = min(1.,.1*compression+.2*expansion+.7*surge)
        if i:
            obv_value += (b.volume if c>prior_close else -b.volume if c<prior_close else 0)
        gap = obv_value-o_mean.next(obv_value)
        flow = 1 if gap>0 else -1 if gap<0 else 0
        body = b_mean.next(1 if c>o else -1 if c<o else 0)
        roc_close = bars[max(0,i-roc_n)].close*.25
        roc = max(-1.,min(1.,100.*(c-roc_close)/roc_close)) if roc_close>0 else 0.
        d = .5*roc+.3*flow+.2*body
        last = energy
        energy = raw if i==0 else k*raw+(1.-k)*energy
        signed_direction = d if i==0 else k*d+(1.-k)*signed_direction
        prior_close = c
        yield energy, last, signed_direction


def source_signals(run, bars, states):
    level, limit = run.p("MagnitudeThreshold"), run.p("DirectionThreshold")
    regime_period = run.p("RegimePeriod")
    regime = Mean(regime_period) if run.p("EnableRegimeFilter") else None
    trend = run.p("RegimeTrendFollow")
    ready = run.warmup()
    for i, ((energy,last,d),b) in enumerate(zip(states,bars)):
        current = b.close*.25
        average = regime.next(current) if regime else None
        if i < ready or i+1 == len(bars) or energy <= level or energy <= last or abs(d)<=limit:
            continue
        is_long = d>0
        if average is not None and i>=regime_period:
            gap = current-average
            if gap==0 or (gap>0)!=(is_long==trend):
                continue
        yield i,(1 if is_long else -1)


def calculate_selected_scores(runs):
    inputs, profiles, labels = setup(runs)
    features = {frame:Features(x) for frame,x in inputs.items()}
    result = violations(READING,labels_for(features,profiles,"all"))
    full = sum(result[k] for k in (0,1,4,5))
    with (OUT/"selected_decision_scores.csv").open("w",newline="") as stream:
        log = csv.writer(stream)
        log.writerow((*FIELDS,"S90 misses","S90 extras","S90 0.5 misses","S90 0.5 extras",
                      "M2 misses","M2 extras","M2 0.5 misses","M2 0.5 extras","total"))
        log.writerow((*(READING[f] for f in FIELDS),*result,full))
    print("Selected magnitude disagreements",full,"(per frame and threshold in selected_decision_scores.csv)")
    print("Observed raw positive rows with correct signed direction",
          sum(value for each in labels.values() for value in each.values()))


def main():
    runs = load()
    chosen = select(runs)
    assert chosen["reading"] == READING
    panel_check(runs)
    calculate_selected_scores(runs)
    profiles, compared = {}, 0
    for run in runs.values():
        if run.status not in ("ok","no_trades"):
            continue
        key = run.frame, signature(run)
        bars = run.history.bars
        if key not in profiles:
            profiles[key] = list(source_reading(bars,key[1]))
        signals = list(source_signals(run,bars,profiles[key]))
        score = measure(run,signals,replay(run,signals))
        expected = chosen["runs"][run.name]
        assert all(score[k] == expected[k] for k in score if k != "first_conditional_residual"), run.name
        if score["first_conditional_residual"]:
            assert all(v == expected["first_conditional_residual"][k]
                       for k,v in score["first_conditional_residual"].items()), run.name
        compared += 1
    print(f"Independent price-unit C# transcription matches full replay metrics for {compared} runs.")
    print(f"Checked {len(profiles)} distinct frame and window profiles.")
    print("Native NinjaTrader compilation and Analyzer replay were unavailable.")


if __name__ == "__main__":
    main()
