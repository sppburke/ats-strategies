"""Check value-area location against profile ladders and bar distributions."""
import json
from collections import Counter
from itertools import product
from math import sqrt
from pathlib import Path

from reference import TICK, captures, load_oracle, sign, tape


def bounds(weight, width, mode):
    prices = sorted(x for x, w in weight.items() if w > 0)
    total = sum(weight[x] for x in prices)
    if mode == "equal volume tails":
        tails = []
        for order in (prices, prices[::-1]):
            tally = 0
            for x in order:
                tally += weight[x]
                if tally >= total * (1-width) / 2:
                    tails.append(x)
                    break
        return tails
    if mode == "densest volume bins":
        tally = 0
        core = []
        for x in sorted(prices, key=lambda p:(-weight[p], p)):
            core.append(x)
            tally += weight[x]
            if tally >= total * width:
                break
        return min(core), max(core)
    middle = max(range(len(prices)), key=lambda k:weight[prices[k]])
    left = right = middle
    tally = weight[prices[middle]]
    step = 2 if mode == "expand two bins" else 1
    while tally < total * width:
        lower = prices[max(0,left-step):left]
        upper = prices[right+1:right+step+1]
        if not lower and not upper:
            break
        lo_vol = sum(weight[x] for x in lower)
        hi_vol = sum(weight[x] for x in upper)
        if lower and (not upper or lo_vol >= hi_vol):
            left -= len(lower)
            tally += lo_vol
        else:
            right += len(upper)
            tally += hi_vol
    return prices[left], prices[right]


def main():
    runs = [r for r in captures() if r.name in ("at_v1_keyed","at_v1_oct","at_v1_prof50","at_v1_t1000")]
    data = tape(runs)
    output = {}
    for run in runs:
        bars, ladders = data[run.name]
        n = run.settings.profile_bars
        tally = Counter()
        ladders_held = Counter()
        observed = Counter()
        by_index = {int(r["barIdx"])-1:r for r in load_oracle(run)}
        for i,b in enumerate(bars):
            if i > 0:
                for p,v1,v2 in ladders[bars[i-1].id]:
                    if v1+v2:
                        ladders_held[p*TICK] += v1+v2
            if i > n:
                for p,v1,v2 in ladders[bars[i-n-1].id]:
                    price=p*TICK
                    if v1+v2:
                        ladders_held[price] -= v1+v2
                        if not ladders_held[price]:
                            del ladders_held[price]
            row = by_index.get(i)
            if row is None or i < n+1:
                continue
            want = int(row["valuePos"])
            observed[want] += 1
            window = bars[i-n:i]
            mid = [(x.high+x.low+x.close)/3 for x in window]
            vw = sum(x.volume*p for x,p in zip(window,mid))/sum(x.volume for x in window)
            ladder_vw = sum(price*w for price,w in ladders_held.items())/sum(ladders_held.values())
            ladder_sd = sqrt(sum(w*(price-ladder_vw)**2 for price,w in ladders_held.items())/sum(ladders_held.values()))
            mode = max(ladders_held,key=ladders_held.get)
            ma = sum(mid)/n
            pop = sqrt(sum((p-ma)**2 for p in mid)/n)
            vw_pop = sqrt(sum(x.volume*(p-vw)**2 for x,p in zip(window,mid))/sum(x.volume for x in window))
            loose = [(x.high-x.low) for x in window]
            aspread = sum(loose)/n

            def score(label, lo, hi, measure=b.close):
                val = 1 if measure > hi else -1 if measure < lo else 0
                tally["valuePos | "+label] += val==want

            for center, width_name, k in product(
                    ("VWAP","ladder VWAP","mean typical","ladder POC"),
                    ("profile sd","typical sd","weighted typical sd","mean bar range",
                     "sd plus half bar","sd plus average half bar"),
                    (0.6,1,1.5,2)):
                center_val={"VWAP":vw,"ladder VWAP":ladder_vw,"mean typical":ma,"ladder POC":mode}[center]
                width={"profile sd":ladder_sd,"typical sd":pop,"weighted typical sd":vw_pop,
                       "mean bar range":aspread,"sd plus half bar":pop+(b.high-b.low)/2,
                       "sd plus average half bar":pop+aspread/2}[width_name]*k
                score(f"{center} +/- {k} {width_name}", center_val-width,center_val+width)
            for width, mode in product((0.7,0.8,0.85,0.9,0.95),
                                       ("equal volume tails","expand one bin","expand two bins","densest volume bins")):
                lo,hi=bounds(ladders_held,width,mode)
                score(f"footprint {width} {mode}",lo,hi)
                score(f"footprint {width} {mode}, outside and more than one sigma",min(lo,vw-pop),max(hi,vw+pop))
            for cut in (0.10,0.20,0.30,0.50,0.60):
                cutoff=max(ladders_held.values())*cut
                region=[p for p,w in ladders_held.items() if w>=cutoff]
                score(f"footprint significant levels at {cut} of peak",min(region),max(region))

            for k in (0.5,1,1.5,2):
                # Adaptive envelope around the past typical prices' range.
                upper = max((x.high+x.low+x.close)/3+k*(x.high-x.low)/2 for x in window)
                lower = min((x.high+x.low+x.close)/3-k*(x.high-x.low)/2 for x in window)
                score(f"typical +/- {k} half range for each past bar",lower,upper)
        output[run.name]=dict(sorted(tally.items()))
    Path("analysis/value_readings.json").write_text(json.dumps(output,indent=2)+"\n")


if __name__ == "__main__":
    main()
