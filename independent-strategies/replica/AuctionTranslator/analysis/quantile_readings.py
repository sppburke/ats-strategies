"""Compare fixed empirical price bands and alternative profile windows."""
import json
from collections import Counter
from itertools import product
from math import sqrt
from pathlib import Path

from reference import TICK, captures, load_oracle, tape


def quantile(values, q, mode):
    j = q * (len(values) - 1)
    lo = int(j)
    hi = min(lo + 1, len(values)-1)
    if mode == "linear":
        return values[lo] + (j-lo)*(values[hi]-values[lo])
    if mode == "nearest":
        return values[round(j)]
    return values[max(0, min(len(values)-1, int(q*len(values))))]


def main():
    runs = [r for r in captures() if r.name in ("at_v1_keyed","at_v1_oct","at_v1_prof50","at_v1_t1000")]
    data = tape(runs)
    output = {}
    for run in runs:
        bars, _ = data[run.name]
        n = run.settings.profile_bars
        tally = Counter()
        for row in load_oracle(run):
            i = int(row["barIdx"])-1
            if i < n+1:
                continue
            b = bars[i]
            want = int(row["valuePos"])
            window = bars[i-n:i]
            typical = [(x.high+x.low+x.close)/3 for x in window]
            vw = sum(p*x.volume for p,x in zip(typical,window))/sum(x.volume for x in window)
            avg=sum(typical)/n
            sd=sqrt(sum((x-avg)**2 for x in typical)/n)
            vwsd=sqrt(sum((p-vw)**2*x.volume for p,x in zip(typical,window))/sum(x.volume for x in window))

            def score(label, lo, hi, measure=b.close):
                pred=1 if measure>hi else -1 if measure<lo else 0
                tally["valuePos | "+label] += pred==want

            for lookback, end_offset, what in product((n-1,n,n+1,n//2), (0,1), ("span","poc","close","typical","mid","open/close")):
                end=i+end_offset
                support=bars[end-lookback:end]
                if what=="span":
                    low,high=sorted(x.low for x in support),sorted(x.high for x in support)
                elif what=="open/close":
                    low,high=sorted(min(x.close,x.open) for x in support),sorted(max(x.close,x.open) for x in support)
                else:
                    sample={"poc":lambda x:x.poc,"close":lambda x:x.close,
                            "typical":lambda x:(x.high+x.low+x.close)/3,"mid":lambda x:(x.high+x.low)/2}[what]
                    low=high=sorted(map(sample,support))
                lag=lookback-n if lookback!=n//2 else "half"
                for tail, q_mode in product((0,0.05,0.10,0.15,0.20,0.25),("linear","nearest","floor count")):
                    lo,hi=quantile(low,tail,q_mode),quantile(high,1-tail,q_mode)
                    score(f"{what}, depth offset {lag}, end offset {end_offset}, outer tails {tail} per side, {q_mode}",lo,hi)
            for center, stdev, cutoff in product(("vwap", "mean"), ("equal", "weighted"),
                    (1+0.6, 2-0.3, 3*0.6, 2-0.10, 2+0.10)):
                mu = vw if center=="vwap" else avg
                distance = (sd if stdev=="equal" else vwsd)*cutoff
                score(f"{center} +/- {cutoff:.2f} {stdev} std",mu-distance,mu+distance)
        output[run.name]=dict(sorted(tally.items()))
    Path("analysis/quantile_readings.json").write_text(json.dumps(output,indent=2)+"\n")


if __name__ == "__main__":
    main()
