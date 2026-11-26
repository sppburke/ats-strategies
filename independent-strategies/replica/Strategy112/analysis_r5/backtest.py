"""Replay fixed signal readings through the inherited managed execution model."""
from collections import Counter
from itertools import product
import json
import sys

from data import load
from readings import Features, GATES
from refine import best
from replay import available, entry_fill, full_key, opportunity_groups, replay
from screen import OUT, FIELDS, ROUND4
from study import Inputs, signature, sign, sma


def passed(reading, raw, smooth, i, n, level, ready):
    gate = reading["gate"]
    if gate == "cross":
        return smooth[i] > level >= smooth[i-1]
    if gate == "raw level smooth rise":
        return raw[i] > level and smooth[i] > smooth[i-1]
    if gate == "smooth rise from ready" and i == ready:
        return smooth[i] > level
    return smooth[i] > level and GATES[gate](smooth,raw,i,n)


def signals(run, features, energy, reading):
    key = signature(run)
    x = features.x
    raw, smooth = energy
    d = x.direction(*key[4:8])
    level, limit = run.p("MagnitudeThreshold"), run.p("DirectionThreshold")
    regime_period = run.p("RegimePeriod")
    regime = sma(x.close, regime_period) if run.p("EnableRegimeFilter") else None
    trend = 1 if run.p("RegimeTrendFollow") else -1
    eligible = []
    ready = run.warmup()
    for i in range(ready, len(x.close)-1):
        if abs(d[i]) <= limit or not passed(reading, raw, smooth, i, key[7], level, ready):
            continue
        side = sign(d[i])
        if regime and i >= regime_period and side*trend*(x.close[i]-regime[i]) <= 0:
            continue
        eligible.append((i,side))
    return eligible


def fill_detail(trade):
    return {"entry":str(trade.entry), "side":"long" if trade.side>0 else "short",
            "entry_price":trade.entry_price / 4, "exit":str(trade.exit),
            "exit_price":trade.exit_price / 4, "exit_name":trade.exit_name,
            "pnl":trade.pnl, "mae":trade.mae, "mfe":trade.mfe}


def measure(run, decisions, predicted):
    expected = run.trades
    shared = sum((Counter(map(full_key,expected)) & Counter(map(full_key,predicted))).values())
    prefix = 0
    for candidate, observed in zip(predicted,expected):
        if full_key(candidate) != full_key(observed):
            break
        prefix += 1
    by_bar = dict(decisions)
    matches = early = missed = wrong_side = target_hits = 0
    first_conditional_residual = None
    for gap, i, side in opportunity_groups(run):
        target_hits += by_bar.get(i) == side and available(run,i,side)
        attempt = None
        for j in (*gap,i):
            s = by_bar.get(j)
            if s and available(run,j,s) and entry_fill(run,j,s) is not None:
                attempt = j, s
                break
        if attempt == (i,side):
            matches += 1
            continue
        if attempt is None:
            missed += 1
        elif attempt[0] < i:
            early += 1
        else:
            wrong_side += 1
        if first_conditional_residual is None:
            bar = run.history.bars[i]
            first_conditional_residual = {
                "keyed_decision_bar": i, "keyed_decision_time": str(bar.time),
                "keyed_side": "long" if side>0 else "short",
                "candidate_first_decision_bar": attempt[0] if attempt else None,
                "candidate_first_decision_time": str(run.history.bars[attempt[0]].time) if attempt else None,
                "candidate_first_side": ("long" if attempt[1]>0 else "short") if attempt else None,
            }
    return {
        "observed_trades":len(expected), "predicted_trades":len(predicted),
        "shared_with_excursions":shared, "matching_prefix_rows":prefix,
        "missing_executions":len(expected)-shared, "extra_executions":len(predicted)-shared,
        "conditional_next_exact":matches, "conditional_early":early,
        "conditional_missing":missed, "conditional_wrong_side":wrong_side,
        "observed_entry_bars_eligible":target_hits,
        "observed_last_exit":str(expected[-1].exit) if expected else None,
        "predicted_last_exit":str(predicted[-1].exit) if predicted else None,
        "first_observed_divergence":fill_detail(expected[prefix]) if prefix<len(expected) else None,
        "first_predicted_divergence":fill_detail(predicted[prefix]) if prefix<len(predicted) else None,
        "first_conditional_residual":first_conditional_residual,
    }


def simulate(runs, frames, reading):
    result = {}
    energy_cache = {}
    decision_cache = {}
    for _,run in runs.items():
        if run.status not in ("ok","no_trades"):
            continue
        key = run.frame, signature(run)
        if key not in energy_cache:
            energy_cache[key] = frames[run.frame].prepare(key[1],reading)
        decision_key = (key, *(run.p(p) for p in ("MagnitudeThreshold","DirectionThreshold",
                         "EnableRegimeFilter","RegimeTrendFollow","RegimePeriod")))
        if decision_key not in decision_cache:
            decision_cache[decision_key] = signals(run,frames[run.frame],energy_cache[key],reading)
        decisions = decision_cache[decision_key]
        stats = measure(run,decisions,replay(run,decisions))
        if stats["first_conditional_residual"] is not None:
            raw, smooth = energy_cache[key]
            direction = frames[run.frame].x.direction(*key[1][4:8])
            item = stats["first_conditional_residual"]
            item["magnitude_threshold"] = run.p("MagnitudeThreshold")
            item["direction_threshold"] = run.p("DirectionThreshold")
            for role in ("keyed","candidate_first"):
                i = item[role+"_decision_bar"]
                if i is not None:
                    item[role+"_raw_magnitude"] = raw[i]
                    item[role+"_smoothed_magnitude"] = smooth[i]
                    item[role+"_previous_smoothed_magnitude"] = smooth[i-1]
                    item[role+"_direction"] = direction[i]
        result[run.name] = stats
    return result


def summary(runs, result):
    raw = [result[r.name] for r in runs.values() if r.variant.startswith("raw") and r.name in result]
    base = [result[runs[f,"base"].name] for f in ("S90","M2")]
    return {
        "raw observed":sum(r["observed_trades"] for r in raw),
        "raw predicted":sum(r["predicted_trades"] for r in raw),
        "raw shared":sum(r["shared_with_excursions"] for r in raw),
        "raw conditional":sum(r["conditional_next_exact"] for r in raw),
        "raw exact":sum(r["predicted_trades"]==r["observed_trades"]==r["matching_prefix_rows"] for r in raw),
        "base observed":[r["observed_trades"] for r in base],
        "base predicted":[r["predicted_trades"] for r in base],
        "base shared":[r["shared_with_excursions"] for r in base],
        "base conditional":[r["conditional_next_exact"] for r in base],
    }


def frames_for(runs):
    return {f:Features(Inputs(runs[f,"base"].history.bars)) for f in ("S90","M2")}


def run_suite(readings, name):
    runs = load()
    frames = frames_for(runs)
    with (OUT/name).open("w") as output:
        for form in dict.fromkeys(tuple(r[f] for f in FIELDS) for r in readings):
            r = dict(zip(FIELDS,form))
            result = simulate(runs,frames,r)
            score = summary(runs,result)
            print(r,score,flush=True)
            print(json.dumps({"reading":r,"score":score,"runs":result}),file=output,flush=True)


def last_candidates():
    yield dict(ROUND4,combine="cap")
    for r in (list(best("roles_scores.csv",6)) + list(best("coil_scores.csv",6))
              + list(best("final_full_scores.csv",6)) + list(best("geometry_full_scores.csv",6))):
        if r["combine"] == "linear":
            yield dict(r,combine="cap")
        else:
            yield r
    for v in ("ratio deficit","scaled deficit","threshold deficit"):
        for a in ("root excess","positive"):
            yield dict(ROUND4,compression=f"{v}|current|SMA",atr=f"{a}|current|SMA|SMA",combine="cap")


def bounded_r4():
    yield dict(ROUND4,combine="cap after smoothing")
    for v,w in product(("ratio deficit","scaled deficit","root scaled deficit","root ratio deficit"),
                       ("R4","magnitude level compression on R4","panel compression on R4","half compression on R4")):
        yield dict(ROUND4,compression=f"{v}|current|SMA",weights=w,combine="cap")


if __name__ == "__main__":
    if sys.argv[1] == "baseline":
        run_suite([ROUND4,*best("intervention_scores.csv",10)],"replay_baseline.jsonl")
    elif sys.argv[1] == "capped":
        run_suite(last_candidates(),"replay_capped.jsonl")
    elif sys.argv[1] == "bounded":
        run_suite(bounded_r4(),"replay_bounded.jsonl")
    else:
        run_suite([*best("roles_scores.csv",12),*best("special_scores.csv",8),
                   *best("final_full_scores.csv",12),*best("coil_scores.csv",12)],
                  "replay_followup.jsonl")
