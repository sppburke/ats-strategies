"""Check setup zero handling and range-based profile interpretations."""
import json
from collections import Counter
from itertools import product
from math import sqrt
from pathlib import Path

from reference import TICK, captures, load_oracle, sign, tape
from cooldown_readings import absorption


def main():
    names = ("at_v1_keyed", "at_v1_oct", "at_v1_t1000", "at_v1_setup10", "at_v1_prof50",
             "at_v2_keyed", "at_v2_oct")
    runs = [r for r in captures() if r.name in names]
    data = tape(runs)
    results = {}
    for run in runs:
        cfg = run.settings
        bars, ladders = data[run.name]
        counts = Counter()
        rows = {int(r["barIdx"])-1:r for r in load_oracle(run)}
        variants = tuple(product(("both zeros included", "top zero included", "bottom zero included", "no zeros"),
                                 ("top first", "bottom first"), ("absolute extremes", "old close also inside")))
        memories = {v:[-cfg.setup_lookback-1,-cfg.setup_lookback-1] for v in variants}
        print(run.name)
        for i in range(2,len(bars)-1):
            b = bars[i]
            past = bars[max(1,i-cfg.setup_lookback):i]
            hi,lo = max(x.high for x in past),min(x.low for x in past)
            absorb = absorption(b,cfg.version)
            row = rows.get(i)
            for (zero, order, extra), memory in memories.items():
                out = ""
                for j in ((0,1) if order == "top first" else (1,0)):
                    side = 2*j-1
                    swept = b.high>hi if j==0 else b.low<lo
                    if extra == "old close also inside":
                        swept &= lo <= bars[i-1].close <= hi
                    delta = b.delta*side
                    accept_zero = zero in ("both zeros included", "top zero included" if j==0 else "bottom zero included")
                    if swept and (delta>0 or (delta==0 and accept_zero) or absorb==side) and i-memory[j]>cfg.setup_lookback:
                        out = "TOP" if j==0 else "BTM"
                        memory[j] = i
                        break
                if row:
                    counts[f"setup | {zero}, {order}, {extra}"] += out==row["setup"]
                    if order=="top first" and extra=="absolute extremes" and zero in ("no zeros","top zero included") and out!=row["setup"]:
                        print("setup",zero,i+1,repr(row["setup"]),repr(out),"delta",b.delta,"absorb",absorb)
            if row is None or run.name not in ("at_v1_keyed","at_v1_oct","at_v1_t1000","at_v1_prof50"):
                continue
            n=cfg.profile_bars
            if i<n+1:
                continue
            past = bars[i-n:i]
            h, l = max(x.high for x in past), min(x.low for x in past)
            t = [(x.high+x.low+x.close)/3 for x in past]
            v = sum(x.volume*q for x,q in zip(past,t))/sum(x.volume for x in past)
            mu = sum(t)/n
            sd = sqrt(sum((q-mu)**2 for q in t)/n)
            vw_sd = sqrt(sum((q-v)**2*x.volume for x,q in zip(past,t))/sum(x.volume for x in past))
            centers={"VWAP":v, "mean":mu, "range midpoint":(h+l)/2}
            limits={
                "R":(l,h), "T":(min(t),max(t)),
                "POC":(min(x.poc for x in past),max(x.poc for x in past)),
                "C":(min(x.close for x in past),max(x.close for x in past)),
            }
            for mode, coeff, center_mode, drift in product(limits, (0.05,0.10,0.15,0.20,0.25),
                        ("symmetric fraction", *centers), ("none","half std","half bar range","half average bar range","half VW std")):
                l0,h0=limits[mode]
                if center_mode=="symmetric fraction":
                    l1=l0+(h0-l0)*coeff
                    h1=h0-(h0-l0)*coeff
                else:
                    center = centers[center_mode]
                    l1=l0+(center-l0)*coeff
                    h1=h0-(h0-center)*coeff
                shift={"none":0,"half std":sd/2,"half VW std":vw_sd/2,"half bar range":(b.high-b.low)/2,
                       "half average bar range":sum(x.high-x.low for x in past)/n/2}[drift]
                l1 -= shift
                h1 += shift
                result = 1 if b.close>h1 else -1 if b.close<l1 else 0
                counts[f"valuePos | {mode}, trim {coeff}, {center_mode}, pad {drift}"] += result==int(row["valuePos"])
            ph, pl = limits["POC"][1], limits["POC"][0]
            ref = 1 if b.close>ph else -1 if b.close<pl else 0
            got = int(row["valuePos"])
            if i<300 and got!=ref and run.name=="at_v1_keyed":
                d=1 if b.close>v else -1
                print("profile",i+1,"oracle",got,"poc reading",ref,
                      "distances (prior high/low, prior POC bound, current POC, delta, vwap z)",
                      tuple(round(q,2) for q in (d*(b.close-(h if d>0 else l)),
                                                  d*(b.close-(ph if d>0 else pl)), d*(b.close-b.poc),
                                                  b.delta_share*d, abs((b.close-v)/sd))),
                      "bar range",round(b.high-b.low,2),
                      "ratio from extreme",round(((h-b.close) if d>0 else (b.close-l))/(h-l),4))
        results[run.name]=dict(sorted(counts.items()))
    Path("analysis/final_candidates.json").write_text(json.dumps(results,indent=2)+"\n")


if __name__ == "__main__":
    main()
