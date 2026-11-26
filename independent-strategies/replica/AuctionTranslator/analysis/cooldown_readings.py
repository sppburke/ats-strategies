"""Score stateful setup suppression and dynamic value boundaries."""
import json
from collections import Counter
from itertools import product
from math import sqrt
from pathlib import Path

from reference import TICK, captures, load_oracle, sign, tape


def absorption(bar, version):
    pressure = 0.10 if version == 2 else 0.30
    if bar.delta_share >= pressure and bar.location <= 0.40:
        return -1
    if bar.delta_share <= -pressure and bar.location >= 0.60:
        return 1
    return 0


def main():
    names = ("at_v1_keyed", "at_v1_oct", "at_v1_t1000", "at_v1_setup10", "at_v1_prof50",
             "at_v2_keyed", "at_v2_oct")
    runs = [r for r in captures() if r.name in names]
    data = tape(runs)
    results = {}
    for run in runs:
        cfg = run.settings
        bars, _ = data[run.name]
        rows = load_oracle(run)
        by_index = {int(r["barIdx"])-1:r for r in rows}
        counts = Counter()
        rules = tuple(product(("same side", "either side"), (0, cfg.setup_lookback-1, cfg.setup_lookback, cfg.setup_lookback+1),
                              ("sign", "absorb or", "absorb priority"), ("strict", "inclusive"),
                              ("historical", "first logged")))
        history = {r: [-len(bars), -len(bars)] for r in rules}
        for i in range(2,len(bars)-1):
            b, p = bars[i], bars[i-1]
            past = bars[max(1,i-cfg.setup_lookback):i]
            hi, lo = max(x.high for x in past), min(x.low for x in past)
            sweeps = {"strict":(b.high>hi, b.low<lo), "inclusive":(b.high>=hi,b.low<=lo)}
            absorb = absorption(b,cfg.version)
            flow = sign(b.delta)
            row = by_index.get(i)
            for rule, previous in history.items():
                kind, bars_between, gate, breakout, start = rule
                if start == "first logged" and i < cfg.window+2:
                    continue
                result = ""
                for j, side in enumerate((-1,1)):
                    swept = sweeps[breakout][j]
                    confirms = {
                        "sign": flow == side, "absorb or": flow == side or absorb == side,
                        "absorb priority": (absorb or flow) == side,
                    }[gate]
                    prior = previous[j] if kind == "same side" else max(previous)
                    if swept and confirms and i-prior > bars_between:
                        result = "TOP" if j == 0 else "BTM"
                        previous[j] = i
                        break
                if row:
                    counts["setup | "+", ".join(map(str,rule))] += result == row["setup"]

            if not row or i < cfg.profile_bars + 1 or run.name not in (
                    "at_v1_keyed","at_v1_oct","at_v1_prof50","at_v1_t1000"):
                continue
            window = bars[i-cfg.profile_bars:i]
            hist_high = max(x.high for x in window)
            hist_low = min(x.low for x in window)
            typical = [(x.high+x.low+x.close)/3 for x in window]
            mean = sum(typical)/len(typical)
            vwap = sum(q*x.volume for q,x in zip(typical,window))/sum(x.volume for x in window)
            std = sqrt(sum((x-mean)**2 for x in typical)/len(typical))
            vwstd = sqrt(sum((q-vwap)**2*x.volume for q,x in zip(typical,window))/sum(x.volume for x in window))
            atr = sum(max(x.high,bars[j-1].close)-min(x.low,bars[j-1].close) for j,x in
                      enumerate(window,i-len(window)))/len(window)
            bounds = {
                "high low": (hist_low,hist_high), "poc": (min(x.poc for x in window),max(x.poc for x in window)),
                "typical": (min(typical),max(typical)),
                "close": (min(x.close for x in window),max(x.close for x in window)),
                "average bar hi low": (sum(x.low for x in window)/len(window),sum(x.high for x in window)/len(window)),
            }
            for center, dispersion, k in product(("VWAP","mean"), ("std","VW std","ATR"), (0.5,1,1.5,2)):
                mu = vwap if center == "VWAP" else mean
                dev = {"std":std,"VW std":vwstd,"ATR":atr}[dispersion]
                bounds[f"{center} +/- {k} {dispersion}"] = (mu-k*dev,mu+k*dev)
            for a1,a2 in product(bounds,bounds):
                lo1,hi1 = bounds[a1]
                lo2,hi2 = bounds[a2]
                for merge, edges in (("intersection",(max(lo1,lo2),min(hi1,hi2))),
                                     ("union",(min(lo1,lo2),max(hi1,hi2)))):
                    low, high = edges
                    prediction = 1 if b.close>high else -1 if b.close<low else 0
                    counts[f"valuePos | {a1} and {a2}, {merge}"] += str(prediction)==row["valuePos"]
        results[run.name] = dict(sorted(counts.items()))
    Path("analysis/cooldown_readings.json").write_text(json.dumps(results,indent=2)+"\n")


if __name__ == "__main__":
    main()
