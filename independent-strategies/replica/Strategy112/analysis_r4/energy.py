"""Score energy hypotheses after substituting the zero-violation direction reading.

A row is one fixed formula, smoothing and gate, scored on both frames. The
weights are equal, rank-derived, or use the displayed 0.2/0.3/0.4 levels as
fixed round weights. They are hypotheses about undocumented combine arithmetic.
"""
import csv
from collections import defaultdict
from itertools import permutations, product
from math import sqrt, log1p

from coordinates import build, divide, ema, lag, peak, sma, wma
from data import load
from probe_constraints import observed
from screen import OUT, SMOOTHERS, direction

WEIGHTS = {
    "sum": (1,1,1),
    "mean": (1/3,1/3,1/3),
    "volume": (0,0,1),
    "ATR plus volume": (0,1,1),
    "volume rank": (1/6,2/6,3/6),
    "volume half": (1/4,1/4,1/2),
    "volume dominant": (0.1,0.2,0.7),
    "volume and ATR": (0.2,0.2,0.6),
}
for weights in sorted(set(permutations((0.5,0.3,0.2))) | set(permutations((0.4,0.3,0.3)))):
    WEIGHTS["/".join(map(str,weights))] = weights

COMPRESSIONS = {
    "zero": lambda x,c:0.0,
    "flag": lambda x,c:float(x<c),
    "ratio deficit": lambda x,c:1-x if x<c else 0.,
    "scaled deficit": lambda x,c:max(0.,1-x/c),
    "threshold deficit": lambda x,c:max(0.,c-x),
    "inverse": lambda x,c:min(1.,c/x) if x>0 else 1.,
}

TRANSFORMS = {
    "positive": lambda x:max(0.,x-1),
    "signed": lambda x:x-1,
    "clipped": lambda x:min(1.,max(0.,x-1)),
    "bounded": lambda x:max(0.,1-1/x) if x else 0.,
    "root": lambda x:sqrt(max(0.,x-1)),
    "log": lambda x:log1p(max(0.,x-1)),
    "vote": lambda x:float(x>1),
    "relative": lambda x:x,
    "zero": lambda x:0.,
}

RULES = (
    "level", "cross", "smooth rise", "raw rise", "either rise",
    "up over window", "raw over smooth", "raw level smooth rise", "recent cross",
)
PREFIX_RULES = {"raw rise", "either rise", "raw over smooth", "raw level smooth rise"}


def read_contexts(runs):
    output = {}
    for frame in ("S90","M2"):
        raw = runs[frame,"raw"]
        relevant = [r for r in runs.values() if r.frame == frame and r.variant.startswith("raw") and r.trades]
        end = max(r.history.at[r.trades[-1].exit] for r in relevant)
        x = build(raw.history.bars[:end+1])
        d = direction(x,"percent","sign","body vote","ROC then OBV weighted")
        cache = {}
        labels = defaultdict(lambda:(set(),set()))
        for r in relevant:
            c,m,t,n = (r.p(k) for k in ("CompressionThreshold","MagnitudeThreshold",
                                      "DirectionThreshold","StateSmoothBars"))
            if n not in cache:
                cache[n] = ema(d,n)
            ds = cache[n]
            yes, no = labels[c,m,n]
            for side in (1,-1):
                y, neg = observed(r,side)
                assert all(side * ds[i] > t for i in y), (r.name,side)
                yes.update(y)
                no.update(i for i in neg if side * ds[i] > t)
        for k,(yes,no) in labels.items():
            assert not yes & no, (frame,k,sorted(yes&no))
        output[frame] = x, {k:[(i, True) for i in sorted(y)] + [(i, False) for i in sorted(n)]
                            for k,(y,n) in labels.items()}, raw
    return output


def errors(raw, sm, ij, level, n, rule):
    if rule == "level":
        diff = ((sm[i]>level) != y for i,y in ij)
    elif rule == "cross":
        diff = ((sm[i]>level>=sm[i-1]) != y for i,y in ij)
    elif rule == "smooth rise":
        diff = ((sm[i]>level and sm[i]>sm[i-1]) != y for i,y in ij)
    elif rule == "raw rise":
        diff = ((sm[i]>level and raw[i]>raw[i-1]) != y for i,y in ij)
    elif rule == "either rise":
        diff = ((sm[i]>level and (sm[i]>sm[i-1] or raw[i]>raw[i-1])) != y for i,y in ij)
    elif rule == "up over window":
        diff = ((sm[i]>level and sm[i]>sm[i-n]) != y for i,y in ij)
    elif rule == "raw over smooth":
        diff = ((sm[i]>level and raw[i]>sm[i]) != y for i,y in ij)
    elif rule == "raw level smooth rise":
        diff = ((raw[i]>level and sm[i]>sm[i-1]) != y for i,y in ij)
    elif rule == "recent cross":
        diff = ((sm[i]>level and min(sm[i-n:i])<=level) != y for i,y in ij)
    else:
        raise ValueError(rule)
    miss = false = 0
    for (_, y), mismatch in zip(ij,diff):
        if mismatch:
            miss += y
            false += not y
    return miss,false


def components(f, c, a, v, comp):
    return ([COMPRESSIONS[c](x,comp) for x in f["range ratio"]],
            transform(f,"ATR",a), transform(f,"volume",v))


def transform(f, component, reading):
    when, style = reading.split(maxsplit=1)
    x = f[("" if when=="current" else when+" ") + component + " ratio"]
    return list(map(TRANSFORMS[style],x))


def combination(p0,p1,p2,weights,form):
    a,b,c=WEIGHTS[weights]
    if form=="linear":
        return [a*x+b*y+c*z for x,y,z in zip(p0,p1,p2)]
    if form=="RMS":
        return [sqrt(a*x*x+b*y*y+c*z*z) for x,y,z in zip(p0,p1,p2)]
    if form=="root of sum":
        return [sqrt(max(0.,a*x+b*y+c*z)) for x,y,z in zip(p0,p1,p2)]
    raise ValueError(form)


def prepared_combos():
    for c, a, v, w in product(("zero","flag","ratio deficit","scaled deficit","threshold deficit"),
                              ("positive","clipped","zero"), ("clipped","vote","bounded","root","positive"),
                              ("mean","volume","volume half","volume dominant","volume and ATR",
                               "0.3/0.2/0.5","0.2/0.3/0.5","0.3/0.3/0.4","0.4/0.3/0.3","sum")):
        if w == "volume" and (c != "zero" or a != "zero"):
            continue
        if w != "volume" and a == "zero" and c == "zero":
            continue
        yield c,"current "+a,"current "+v,w,"linear"
    for c,a,v,w,form in product(("zero","ratio deficit","flag","scaled deficit"),
                   ("current positive","prior positive","current relative"),
                   ("current positive","prior positive","current clipped","current signed","current bounded","current vote"),
                   ("mean","volume half","0.3/0.3/0.4","0.4/0.3/0.3","0.3/0.2/0.5"),("RMS","root of sum","linear")):
        yield c,a,v,w,form


def evaluate(contexts, combos, methods, rules, file, starts=("zero",)):
    grid = list(product(methods,rules,starts))
    with (OUT/file).open("w",newline="") as stream:
        log = csv.writer(stream)
        log.writerow(["compression","ATR","volume","weights","form","smoothing","gate","startup",
                      "S90 missed","S90 false","M2 missed","M2 false","total violations"])
        for c,a,v,w,form in dict.fromkeys(combos):
            by_frame = []
            for f,(x,labels,run) in contexts.items():
                stats = {k:[0,0] for k in grid}
                raw_cache, smooth_cache = {}, {}
                for (comp,level,n),ij in labels.items():
                    if comp not in raw_cache:
                        raw_cache[comp] = combination(*components(x,c,a,v,comp),w,form)
                    raw = raw_cache[comp]
                    for method,rule,start in grid:
                        sk = comp, method, n, start
                        if sk not in smooth_cache:
                            source = raw
                            if start == "eligible":
                                ready = run.warmup()
                                source = [0.]*ready + raw[ready:]
                            elif start == "coordinate lookback":
                                ready = run.warmup() - int(run.analyzer["BarsRequiredToTrade"])
                                source = [0.]*ready + raw[ready:]
                            smooth_cache[sk] = SMOOTHERS[method](source,n)
                        result = errors(raw,smooth_cache[sk],ij,level,n,rule)
                        score = stats[method,rule,start]
                        score[0] += result[0]
                        score[1] += result[1]
                by_frame.append(stats)
            for key in grid:
                pair=by_frame[0][key]+by_frame[1][key]
                log.writerow([c,a,v,w,form,*key,*pair,sum(pair)])


if __name__ == "__main__":
    evaluate(read_contexts(load()),prepared_combos(),("EMA","SMA","WMA","Wilder","raw"),
             RULES,"energy_scores.csv")
