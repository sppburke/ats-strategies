"""Compare end-to-end signal readings and emit the selected replay for each export."""
import csv
from collections import Counter
from dataclasses import dataclass, asdict
from itertools import product
import json

from data import load
from coordinates import build, baseline, ema
from replay import available, entry_fill, full_key, opportunity_groups, replay
from screen import direction, momentum, SMOOTHERS
from energy import components, errors
from interactions import combine as combination
from followup import add_references  # also registers the fixed normalization readings
from market import CLOSE

OUT = __import__("pathlib").Path(__file__).resolve().parent


@dataclass(frozen=True)
class Reading:
    origin: str
    compression: str
    atr: str
    volume: str
    weights: str
    form: str
    smoothing: str
    gate: str
    startup: str
    direction: str
    volume_gate: bool = False


ROUND3 = Reading("Round 3", "flag", "prior positive", "prior positive", "mean", "RMS",
                 "WMA", "either rise", "zero", "Round 3", True)
REWEIGHTED = Reading("Round 3 with weighted direction", "flag", "prior positive",
                     "prior positive", "mean", "RMS", "WMA", "either rise",
                     "zero", "weighted EMA", True)


def read_best(path, n):
    with (OUT / path).open(newline="") as stream:
        rows = [r for r in csv.reader(stream)][1:]
    # Sort deterministic tie breaks across equivalent momentum rules. Prefer
    # simpler rise tests before the equivalent raw-vs-EMA expression.
    rows.sort(key=lambda r: (int(r[-1]), r[6] != "smooth rise", r[:-4]))
    picked = []
    for row in rows:
        origin = path.removesuffix("_scores.csv")
        reading = Reading(origin, *row[:8], "weighted EMA")
        if reading.gate == "raw over smooth" and reading.smoothing == "EMA":
            continue
        picked.append(reading)
        if len(picked) == n:
            break
    return picked


def prepare(runs):
    frames = {}
    for f in ("S90","M2"):
        run = runs[f,"base"]
        bars = run.history.bars
        x = add_references(build(bars),run)
        _,_,round3,_ = baseline(x)
        dw = direction(x,"percent","sign","body vote","ROC then OBV weighted")
        periods = {r.p("StateSmoothBars") for r in runs.values() if r.frame == f and r.trades}
        ds = {(key,n): ema(d,n) for key,d in (("Round 3",round3),("weighted EMA",dw)) for n in periods}
        frames[f] = x,ds
    return frames


def decide(run, x, ds, reading):
    c = run.p("CompressionThreshold")
    n = run.p("StateSmoothBars")
    level, limit = run.p("MagnitudeThreshold"), run.p("DirectionThreshold")
    raw = combination(*components(x,reading.compression,reading.atr,reading.volume,c),
                      reading.weights,reading.form)
    bias = int(run.analyzer["BarsRequiredToTrade"])
    ready = {"eligible":run.warmup(), "coordinate lookback":run.warmup()-bias}.get(reading.startup,0)
    source = [0.]*ready + raw[ready:] if ready else raw
    m = SMOOTHERS[reading.smoothing](source,n)
    if reading.gate in ("up over window","recent cross"):
        verdict = [False] * n
        for i in range(n,len(m)):
            verdict.append(errors(raw,m,[(i,True)],level,n,reading.gate) == (0,0))
    else:
        verdict = momentum(raw,m,level,reading.gate)
    d = ds[reading.direction,n]
    regime = x["regime SMA"]
    contrarian = not run.p("RegimeTrendFollow")
    regime_period = run.p("RegimePeriod")
    use_regime = run.p("EnableRegimeFilter")
    signals = []
    for i, passed in enumerate(verdict):
        if not passed or abs(d[i]) <= limit:
            continue
        if reading.volume_gate and x["volume ratio"][i] <= 1:
            continue
        sign = 1 if d[i]>0 else -1
        if use_regime and i >= regime_period:
            side_ok = sign * regime[i] * (1 if contrarian else -1) > 0
            if not side_ok:
                continue
        signals.append((i,sign))
    return signals


def measure(run, signals, predicted):
    expected = run.trades
    first = predicted[0] if predicted else None
    actual_set = Counter(map(full_key, expected))
    sim_set = Counter(map(full_key, predicted))
    executions = sum((Counter(t.execution_key for t in predicted) &
                      Counter(t.execution_key for t in expected)).values())
    full = sum((actual_set & sim_set).values())
    prefix = 0
    for a,b in zip(predicted,expected):
        if full_key(a) != full_key(b):
            break
        prefix += 1
    groups = list(opportunity_groups(run))
    by_index = dict(signals)
    match_decisions = premature = missed = wrong_side = 0
    target_hits = 0
    for opportunities, i, side in groups:
        target_hits += by_index.get(i) == side and available(run,i,side)
        for j in (*opportunities,i):
            candidate = by_index.get(j)
            if candidate and available(run,j,candidate) and entry_fill(run,j,candidate) is not None:
                if j < i:
                    premature += 1
                elif candidate == side:
                    match_decisions += 1
                else:
                    wrong_side += 1
                break
        else:
            missed += 1
    return {
        "observed_trades":len(expected),
        "predicted_trades":len(predicted),
        "shared_executions":executions,
        "shared_with_excursions":full,
        "matching_prefix_rows":prefix,
        "observed_entry_bars_eligible":target_hits,
        "conditional_next_exact":match_decisions,
        "conditional_early":premature,
        "conditional_wrong_side":wrong_side,
        "conditional_missing":missed,
        "observed_last_exit":str(expected[-1].exit),
        "predicted_last_exit":str(predicted[-1].exit) if predicted else None,
        "first_observed_divergence":str(expected[prefix].entry) if prefix<len(expected) else None,
        "first_predicted_divergence":str(predicted[prefix].entry) if prefix<len(predicted) else None,
    }


def model(runs, frames, reading):
    output = {}
    modeled = {}
    signal_cache = {}
    for key, r in runs.items():
        if not r.trades:
            continue
        signal_key = (r.frame, *(r.p(p) for p in ("CompressionThreshold", "StateSmoothBars",
            "MagnitudeThreshold", "DirectionThreshold", "EnableRegimeFilter", "RegimeTrendFollow",
            "RegimePeriod")))
        if signal_key not in signal_cache:
            signal_cache[signal_key] = decide(r,*frames[r.frame],reading)
        signals = signal_cache[signal_key]
        predicted = replay(r, signals)
        modeled[key] = predicted
        output[r.name] = measure(r,signals,predicted)
    return output,modeled


def summary(runs, metrics):
    base_keys = [runs[f,"base"].name for f in ("S90","M2")]
    raw_keys = [r.name for r in runs.values() if r.variant.startswith("raw") and r.trades]
    samples = [metrics[k] for k in raw_keys]
    return {
        "base_overlaps":[metrics[k]["shared_with_excursions"] for k in base_keys],
        "base_predicted":[metrics[k]["predicted_trades"] for k in base_keys],
        "raw_overlap":sum(s["shared_with_excursions"] for s in samples),
        "raw_conditional":sum(s["conditional_next_exact"] for s in samples),
        "raw_observed":sum(s["observed_trades"] for s in samples),
        "raw_predicted":sum(s["predicted_trades"] for s in samples),
    }


def replay_suite(runs, frames, readings, ledger):
    with (OUT/ledger).open("w") as stream:
        for reading in readings:
            metrics,_ = model(runs,frames,reading)
            headline = summary(runs,metrics)
            print(reading, headline, flush=True)
            print(json.dumps({"reading":asdict(reading),"summary":headline,"runs":metrics}),file=stream,flush=True)


if __name__ == "__main__":
    runs = load()
    import sys
    if len(sys.argv) == 1:
        replay_suite(runs,prepare(runs),[ROUND3,REWEIGHTED,
            *read_best("energy_scores.csv",12), *read_best("clipping_scores.csv",12),
            *read_best("normalization_scores.csv",10)], "replay_scores.jsonl")
    else:
        reading_list = read_best("sma_atr_scores.csv", 12) + read_best("interaction_scores.csv", 6)
        replay_suite(runs,prepare(runs),reading_list, "replay_followup_scores.jsonl")
