"""Score active-history, value-area, and exhaustion alternatives."""
import json
from collections import Counter
from itertools import product
from math import sqrt, tanh
from pathlib import Path

from reference import TICK, captures, load_oracle, sign, tape
from last_readings import fmt
from refinements import letter


def token(bar, prior, cfg, variant):
    body = abs(bar.close - bar.open) / TICK
    if variant == "guard full step" and body < cfg.step_ticks and abs(bar.delta) < cfg.step_delta:
        return ""
    return letter(bar, prior, cfg)


def area(weights, target, mode):
    ranks = sorted(key for key, w in weights.items() if w)
    total = sum(weights.values())
    if mode in ("equal tails", "boundary tails"):
        lo, hi = ranks[0], ranks[-1]
        partial = 0
        for x in ranks:
            partial += weights[x]
            if partial >= total * (1-target) / 2:
                lo = x
                break
        partial = 0
        for x in reversed(ranks):
            partial += weights[x]
            if partial >= total * (1-target) / 2:
                hi = x
                break
        return lo, hi
    at = max(range(len(ranks)), key=lambda j: weights[ranks[j]])
    lo = hi = at
    volume = weights[ranks[at]]
    while volume < total * target and (lo > 0 or hi + 1 < len(ranks)):
        lower = weights[ranks[lo-1]] if lo else -1
        upper = weights[ranks[hi+1]] if hi + 1 < len(ranks) else -1
        if lower >= upper:
            lo -= 1
            volume += lower
        else:
            hi += 1
            volume += upper
    return ranks[lo], ranks[hi]


def main():
    names = ("at_v1_keyed", "at_v1_oct", "at_v1_t1000", "at_v1_step150", "at_v1_stept3",
             "at_v1_setup10", "at_v1_prof50", "at_v1_decay09", "at_v1_scale1", "at_v1_w20",
             "at_v2_keyed", "at_v2_oct")
    runs = [r for r in captures() if r.name in names]
    data = tape(runs)
    results = {}
    for run in runs:
        bars, ladders = data[run.name]
        counts = Counter()
        cfg = run.settings
        rows = load_oracle(run)
        by_index = {int(r["barIdx"])-1:r for r in rows}
        for variant, seed in product(("guard full step", "unguarded"), (0, 1, 2, 3, cfg.window + 1)):
            arg = 0.0
            for i in range(len(bars)-1):
                row = by_index.get(i)
                bar = bars[i]
                char = token(bar, bars[max(0, i-1)], cfg, variant)
                if row:
                    counts[f"barString | {variant}"] += (row["barString"] == char) / 5
                    counts[f"score | {variant}, seed {seed}"] += fmt(100*tanh(arg/cfg.arg_scale), 2) == row["score"]
                if i >= seed:
                    vote = 1 if char in ("B", "b") else -1 if char in ("S", "s") else 0
                    arg = cfg.arg_decay * arg + vote

        levels = Counter()
        for i, b in enumerate(bars):
            if i > 0:
                for tick, bid, ask in ladders[bars[i-1].id]:
                    levels[tick*TICK] += bid+ask
            size = cfg.profile_bars
            if i > size:
                for tick, bid, ask in ladders[bars[i-size-1].id]:
                    price = tick*TICK
                    levels[price] -= bid+ask
                    if not levels[price]:
                        del levels[price]
            row = by_index.get(i)
            if row is None:
                continue

            def check(column, reading, value):
                counts[column + " | " + reading] += row[column] == str(value)

            if i >= size+1 and run.name in ("at_v1_keyed", "at_v1_oct", "at_v1_prof50", "at_v1_t1000"):
                window = bars[i-size:i]
                weights = {"ladder": levels, "bar poc": Counter(), "bar typical": Counter(), "bar close": Counter()}
                for old in window:
                    weights["bar poc"][old.poc] += old.volume
                    weights["bar typical"][(old.high+old.low+old.close)/3] += old.volume
                    weights["bar close"][old.close] += old.volume
                for label, distribution in weights.items():
                    for frac, mode in product((0.6, 0.7, 0.8, 0.9, 1), ("equal tails", "expand from mode")):
                        low, high = area(distribution, frac, mode)
                        how = 1 if b.close > high else -1 if b.close < low else 0
                        check("valuePos", f"{label}, {frac} volume, {mode}", how)
                    lo, hi = min(distribution), max(distribution)
                    for pad in (cfg.step_ticks*TICK, cfg.step_ticks*TICK/2):
                        how = 1 if b.close > hi+pad else -1 if b.close < lo-pad else 0
                        check("valuePos", f"{label}, extrema plus {pad:g} points", how)
                for support in (window[1:]+[b], window):
                    lo, hi = min(x.poc for x in support), max(x.poc for x in support)
                    how = 1 if b.close > hi else -1 if b.close < lo else 0
                    check("valuePos", f"close vs POC extrema, offset {i-support[-1].id+bars[0].id}", how)

            if run.name not in ("at_v1_keyed", "at_v1_oct", "at_v1_t1000", "at_v1_setup10", "at_v2_keyed", "at_v2_oct"):
                continue
            lookback = cfg.setup_lookback
            past = bars[i-lookback:i]
            hi, lo = max(past, key=lambda x:x.high), min(past, key=lambda x:x.low)
            extreme = b.high > hi.high, b.low < lo.low
            for metric in ("bar delta", "bar delta share", "cumdelta", "close", "body", "poc", "delta since extreme", "distance from extreme"):
                for gate in ("sign", "sign of prior", "sign of mean", "vs prior", "vs mean", "vs same prior extreme", "vs other prior extreme", "opposite scored side"):
                    for combine in ("only", "absorb overrides", "absorb or", "delta and", "delta and, absorb overrides", "delta or"):
                        tags = []
                        for side, swept, pivot, other in zip((-1, 1), extreme, (hi,lo), (lo,hi)):
                            if not swept:
                                tags.append(False)
                                continue
                            def val(x):
                                return {"bar delta": x.delta, "bar delta share": x.delta_share,
                                        "cumdelta": x.cumdelta, "close":x.close, "body":x.close-x.open,"poc":x.poc,
                                        "delta since extreme": x.deltash if side < 0 else x.deltasl,
                                        "distance from extreme": x.location - 0.5}[metric]
                            d = val(b)
                            test = {"sign": d, "sign of prior":val(past[-1]),
                                    "sign of mean":sum(val(x) for x in past) / lookback,
                                    "vs prior":d-val(past[-1]), "vs mean":d-sum(val(x) for x in past)/lookback,
                                    "vs same prior extreme":d-val(pivot), "vs other prior extreme":d-val(other),
                                    "opposite scored side":-float(row["score"])}[gate]
                            ok = sign(test) == side
                            absorb = int(row["absorb"])
                            delta = sign(b.delta) == side
                            if combine.startswith("delta and"):
                                ok &= delta
                            if combine == "delta or":
                                ok |= delta
                            if combine.endswith("overrides") and absorb:
                                ok = absorb == side
                            if combine == "absorb or":
                                ok |= absorb == side
                            tags.append(ok)
                        check("setup", f"{metric} {gate}, {combine}", "TOP" if tags[0] else "BTM" if tags[1] else "")
        results[run.name] = {k: round(v) for k,v in sorted(counts.items())}
    Path("analysis/structural_readings.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
