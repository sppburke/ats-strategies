"""Audit threshold monotonicity, direction saturation, and the restored regime gate."""
import csv
from collections import Counter
from itertools import product

from coordinates import build, clip, ema, lag, sign, sma
from data import load
from energy import OUT
from probe_constraints import observed
from replay import opportunity_groups
from screen import contexts, direction, samples, masks


def threshold_audit(runs):
    for frame in ("S90","M2"):
        raw = runs[frame, "raw"]
        consecutive = []
        trades = raw.trades
        for a,b in zip(trades,trades[1:]):
            if a.side == b.side and raw.history.at[b.entry] == raw.history.at[a.entry]+1:
                consecutive.append((str(a.entry),str(b.entry),"long" if a.side == 1 else "short"))
        print(frame, "consecutive same-side raw signals", len(consecutive), consecutive[:3])
        for variant in ("raw_mag001", "raw_dir001"):
            r = runs[frame, variant]
            lower, extra = 0,0
            for side in (1,-1):
                y0,n0 = observed(raw, side)
                y1,n1 = observed(r, side)
                lower += len(y0 & n1)
                extra += len(y1 & n0)
            print(frame, variant, "both-flat default-only", lower, "both-flat lowered-only",extra,
                  "cutoffs", str(raw.trades[-1].exit), str(r.trades[-1].exit))


def direction_audit(runs, results):
    output = []
    for frame, (x,(_, labels),warm) in contexts(runs).items():
        roc, flow, body = x["ROC"],list(map(sign,x["OBV gap"])),x["body vote"]
        direct = {
            "ROC clip": [0.5*clip(a)+0.3*b+0.2*c for a,b,c in zip(roc,flow,body)],
            "combined clip": [clip(0.5*a+0.3*b+0.2*c) for a,b,c in zip(roc,flow,body)],
            "no clip": [0.5*a+0.3*b+0.2*c for a,b,c in zip(roc,flow,body)],
        }
        totals = Counter()
        for (n,t),(pl,ps,nl,ns) in labels.items():
            for (name,raw), start in product(direct.items(),("zero","eligible zero padded")):
                src = raw if start == "zero" else [0.]*warm+raw[warm:]
                d = ema(src,n)
                lp = int.from_bytes(bytes(v>t for v in d),"little")
                sp = int.from_bytes(bytes(v<-t for v in d),"little")
                totals[name,start,"missed"] += (pl & ~lp).bit_count() + (ps & ~sp).bit_count()
                totals[name,start,"false"] += (nl & lp).bit_count() + (ns & sp).bit_count()
        print(frame,"direction statements",
              sum((pl|ps).bit_count() for pl,ps,_,_ in labels.values()),
              sum(nl.bit_count()+ns.bit_count() for _,_,nl,ns in labels.values()))
        output.append(totals)
    for formula,start in product(("ROC clip","combined clip","no clip"),("zero","eligible zero padded")):
        pair = [x[formula,start,k] for x in output for k in ("missed","false")]
        results.writerow(["direction", formula, start, *pair])


def regime_audit(runs, results):
    outputs = []
    for frame in ("S90","M2"):
        raw = runs[frame,"raw"]
        history = raw.history
        relevant = [r for r in runs.values() if r.frame == frame and r.variant in ("base","market")]
        last = max(history.at[r.trades[-1].exit] for r in relevant)
        period = raw.p("RegimePeriod")
        closes = [b.close for b in history.bars[:last+1]]
        average = sma(closes,period)
        references = {"SMA current":average,"SMA prior":lag(average),"EMA":ema(closes,period),
                      "lagged price":lag(closes,period)}
        positives, negatives = set(),set()
        for r in relevant:
            for s,v in ((1,"raw_long"),(-1,"raw_short")):
                other_positive = observed(raw,s)[0] | observed(runs[frame,v],s)[0]
                yes,no = observed(r,s)
                positives.update((i,s) for i in yes)
                negatives.update((i,s) for i in (no & other_positive))
        assert not positives&negatives
        print(frame, "regime statements", len(positives), len(negatives))
        scores = {}
        for (name, ref), start, side_rule in product(references.items(),(0,period-1,period),
                                                       ("contrarian","trend-follow")):
            polarity = 1 if side_rule == "contrarian" else -1
            def allow(i,s):
                return i < start or polarity*s*(ref[i]-closes[i])>0
            scores[name,start,side_rule] = (
                sum(not allow(i,s) for i,s in positives),
                sum(allow(i,s) for i,s in negatives),
            )
        outputs.append(scores)
    for (name,start,side_rule),pair in outputs[0].items():
        results.writerow(["restored regime",name,f"{start} {side_rule}",
                          *pair,*outputs[1][name,start,side_rule]])


if __name__ == "__main__":
    runs = load()
    threshold_audit(runs)
    with (OUT/"state_scores.csv").open("w",newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["family","formula","mode","S90 missed","S90 false","M2 missed","M2 false"])
        direction_audit(runs,writer)
        regime_audit(runs,writer)
