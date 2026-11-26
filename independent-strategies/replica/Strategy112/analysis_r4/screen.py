"""Score fixed one-coordinate readings against bars whose other gate is known.

A positive fill requires both gates. A flat no-fill bar constrains magnitude if
another market probe at the same direction setting reveals the same side, and
constrains direction if another market probe reveals a signal at the same
magnitude setting. A lowered gate supplies a negative at the default threshold
only when the comparison is justified by the level-gate reading.
"""
import csv
from collections import defaultdict
from itertools import product
from math import sqrt
from operator import add

from coordinates import build, sign, sma, ema, wma, wilder, peak, lag, clip, COMP_LEVEL, SMOOTH, STRUCTURE, ROC
from data import load
from probe_constraints import observed


SMOOTHERS = {"raw": lambda a, n: a, "SMA": sma, "EMA": ema, "WMA": wma, "Wilder": wilder}
OUT = __import__("pathlib").Path(__file__).resolve().parent


def masks(data, size):
    """Pack bar booleans into one integer for intersection counts."""
    b = bytearray(size)
    for i in data:
        b[i] = 1
    return int.from_bytes(b, "little")


def labels(runs, frame):
    return {v: (r, {s: observed(r, s) for s in (1,-1)})
            for (f, v), r in runs.items()
            if f == frame and v.startswith("raw") and r.status == "ok"}


def samples(runs, frame, n):
    r = labels(runs, frame)
    mag = defaultdict(lambda: (set(), set(), set()))
    direction = defaultdict(lambda: (set(), set(), set(), set()))
    for run, signs in r.values():
        smooth, comp = run.p("StateSmoothBars"), run.p("CompressionThreshold")
        m, d = run.p("MagnitudeThreshold"), run.p("DirectionThreshold")
        positive, negative, any_flat = mag[smooth, comp, m]
        for s in (1,-1):
            y, no = signs[s]
            positive.update(y)
            any_flat.update(no)
            for other, obs in r.values():
                if other.p("StateSmoothBars") != smooth or other.p("DirectionThreshold") < d:
                    continue
                # Skip the other side at bars where this run actually took a trade.
                negative.update((no - signs[-s][0]) & obs[s][0])
        pos_long, pos_short, not_long, not_short = direction[smooth, d]
        pos_long.update(signs[1][0])
        pos_short.update(signs[-1][0])
        not_long.update(signs[-1][0])
        not_short.update(signs[1][0])
        # Learn direction from weaker direction-threshold probes when magnitude
        # settings match. In the higher-threshold run, either side would fill.
        for other, obs in r.values():
            if (other.p("StateSmoothBars"), other.p("CompressionThreshold"),
                    other.p("MagnitudeThreshold")) != (smooth, comp, m):
                continue
            not_long.update(signs[1][1] & (obs[1][0] | obs[-1][0]))
            not_short.update(signs[-1][1] & (obs[1][0] | obs[-1][0]))
    for pos, neg, any_flat in mag.values():
        assert not pos & neg
    for (smooth, d), (pl, ps, nl, ns) in direction.items():
        assert not pl & nl and not ps & ns, (frame, smooth, d)
    return ({k: tuple(masks(x,n) for x in v) for k,v in mag.items()},
            {k: tuple(masks(x,n) for x in v) for k,v in direction.items()})


def contexts(runs):
    frames = {}
    for frame in ("S90","M2"):
        raw = runs[frame,"raw"]
        latest = max(raw.history.at[r.trades[-1].exit] for r in runs.values()
                     if r.frame == frame and r.trades) + 1
        bars = raw.history.bars[:latest]
        frames[frame] = build(bars), samples(runs, frame, latest), raw.warmup()
    return frames


def momentum(raw, smooth, level, rule):
    prev = lag(smooth)
    raw_prev = lag(raw)
    if rule == "level":
        return (a > level for a in smooth)
    if rule == "smooth rise":
        return (a > level and a > b for a,b in zip(smooth,prev))
    if rule == "raw rise":
        return (a > level and r > p for a,r,p in zip(smooth,raw,raw_prev))
    if rule == "either rise":
        return (a > level and (a > b or r > p) for a,b,r,p in zip(smooth,prev,raw,raw_prev))
    if rule == "both rise":
        return (a > level and a > b and r > p for a,b,r,p in zip(smooth,prev,raw,raw_prev))
    if rule == "cross":
        return (a > level and b <= level for a,b in zip(smooth,prev))
    if rule == "raw over smooth":
        return (a > level and r > a for a,r in zip(smooth,raw))
    if rule == "raw smooth cross":
        return (a > level and r > a and p <= b for a,b,r,p in zip(smooth,prev,raw,raw_prev))
    if rule == "raw level smooth rise":
        return (r > level and a > b for a,b,r in zip(smooth,prev,raw))
    if rule == "dual level":
        return (a > level and r > level and (a > b or r > p)
                for a,b,r,p in zip(smooth,prev,raw,raw_prev))
    raise ValueError(rule)


M_RULES = ("level", "smooth rise", "raw rise", "either rise", "both rise", "cross",
           "raw over smooth", "raw smooth cross", "raw level smooth rise", "dual level")
C_TERMS = ("zero", "flag", "deficit", "scaled deficit", "cutoff deficit")
ATR_TERMS = ("current positive", "prior positive", "current signed", "prior signed", "zero")
VOL_TERMS = ("current positive", "prior positive", "current signed", "prior signed",
             "current clipped", "prior clipped")
M_COMBOS = ("equal", "RMS", "volume half", "volume rank", "maximum",
            "volume times ATR", "volume times relative ATR", "geometric",
            "volume plus ATR", "volume then compression")


def compress(ratios, level, reading):
    if reading == "zero":
        return [0.] * len(ratios)
    if reading == "flag":
        return [float(x < level) for x in ratios]
    if reading == "deficit":
        return [1-x if x < level else 0. for x in ratios]
    if reading == "scaled deficit":
        return [max(0., 1-x/level) for x in ratios]
    if reading == "cutoff deficit":
        return [max(0., level-x) for x in ratios]
    raise ValueError(reading)


def relative(f, name, reading):
    if reading == "zero":
        return [0.] * len(f[name + " ratio"])
    when, scale = reading.split()
    vals = f[("prior " if when == "prior" else "") + name + " ratio"]
    if scale == "positive":
        return [max(0., x-1) for x in vals]
    if scale == "signed":
        return [x-1 for x in vals]
    if scale == "clipped":
        return [max(0., min(1., x-1)) for x in vals]
    raise ValueError(reading)


MAG_FORM = {
    "equal": lambda c,a,v:(c+a+v)/3,
    "RMS": lambda c,a,v:sqrt((c*c+a*a+v*v)/3),
    "volume half": lambda c,a,v:(c+a+2*v)/4,
    "volume rank": lambda c,a,v:(c+2*a+3*v)/6,
    "maximum": max,
    "volume times ATR": lambda c,a,v:c+a*v,
    "volume times relative ATR": lambda c,a,v:c+(1+a)*v,
    "geometric": lambda c,a,v:(max(0.,(1+c)*(1+a)*(1+v))**(1/3))-1,
    "volume plus ATR": lambda c,a,v:c+a+v,
    "volume then compression": lambda c,a,v:(1+c)*(a+v)/2,
}


def magnitude(f, threshold, c, a, v, form):
    return list(map(MAG_FORM[form], compress(f["range ratio"], threshold, c),
                    relative(f,"ATR",a), relative(f,"volume",v)))


def smooth_values(values, method, n, start=0):
    if not start:
        return SMOOTHERS[method](values,n)
    return [0.]*start + SMOOTHERS[method](values[start:],n)


def screen_m(frames):
    # Cross orthogonal smoothers/decision rules with fixed earlier-round and
    # post-based combinations. The reduced product/geometric set requires
    # nonnegative excess inputs or signed relative inputs with a unit offset.
    combos = []
    for c,a,v,m in product(C_TERMS, ATR_TERMS, VOL_TERMS, M_COMBOS):
        if m in ("RMS", "maximum") and ("signed" in a or "signed" in v):
            continue
        if m in ("volume times ATR", "volume times relative ATR", "geometric") and (
                a not in ("current positive","current signed") or not v.startswith("current")):
            continue
        if a == "zero" and m not in ("equal","volume half","RMS","volume plus ATR"):
            continue
        combos.append((c,a,v,m))
    score_m_grid(frames, combos, tuple(SMOOTHERS), M_RULES, "magnitude_scores.csv")


def score_m_grid(frames, combos, methods, rules, path, starts=("bar zero",)):
    keys = list(product(methods, rules, starts))
    with (OUT/path).open("w", newline="") as stream:
        log = csv.writer(stream)
        log.writerow(["compression","ATR","volume","combination","smoother","decision","start",
                      "S90 missed","S90 false","M2 missed","M2 false","total violations"])
        for reading in combos:
            errs = []
            for f, (x, (mag, _), warmup) in frames.items():
                counts = {k:[0,0] for k in keys}
                cache, smooth_cache = {}, {}
                for (n, comp, threshold), (pos, neg, flat) in mag.items():
                    if comp not in cache:
                        cache[comp] = magnitude(x, comp, *reading)
                    raw = cache[comp]
                    end = max(pos.bit_length(), neg.bit_length()) // 8 + 1
                    for method, rule, start in keys:
                        sk = comp, method, n, start
                        if sk not in smooth_cache:
                            smooth_cache[sk] = smooth_values(raw, method, n, warmup if start == "eligible" else 0)
                        sm = smooth_cache[sk]
                        signal = int.from_bytes(bytes(momentum(raw[:end],sm[:end],threshold,rule)),"little")
                        counts[method,rule,start][0] += (pos & ~signal).bit_count()
                        counts[method,rule,start][1] += (neg & signal).bit_count()
                errs.append(counts)
            for key in keys:
                pair = errs[0][key] + errs[1][key]
                log.writerow([*reading,*key,*pair,sum(pair)])


def direction_parts(f, roc, flow, structure):
    roc_values = f["ROC"]
    if roc == "ATR scaled":
        r = list(map(clip,f["ATR scaled ROC"]))
    elif roc == "March scale":
        r = [clip(x / 0.20) for x in roc_values]
    elif roc == "percent":
        r = list(map(clip,roc_values))
    elif roc == "sign":
        r = list(map(sign,roc_values))
    elif roc == "zero":
        r = [0.] * len(roc_values)
    else:
        raise ValueError(roc)
    obv = f["OBV gap"]
    if flow == "sign":
        o = list(map(sign,obv))
    elif flow == "zero":
        o = [0.] * len(obv)
    elif flow == "volume scaled":
        o = [clip(x/v) if v else 0. for x,v in zip(obv,f["volume"])]
    elif flow == "OBV relative":
        o = [clip(x/abs(c-x)) if c != x else 0. for x,c in zip(obv,f["OBV"])]
    else:
        raise ValueError(flow)
    if structure == "zero":
        b = [0.] * len(obv)
    else:
        b = f[structure]
    return r,o,b


D_FORM = {
    "equal": lambda r,o,b:(r+o+b)/3,
    "ROC half": lambda r,o,b:(2*r+o+b)/4,
    "OBV half": lambda r,o,b:(r+2*o+b)/4,
    "ROC rank": lambda r,o,b:(3*r+2*o+b)/6,
    "OBV rank": lambda r,o,b:(2*r+3*o+b)/6,
    "ROC then structure": lambda r,o,b:(3*r+o+2*b)/6,
    "OBV + ROC": lambda r,o,b:(r+o)/2,
    "ROC then OBV weighted": lambda r,o,b:r/2+0.3*o+0.2*b,
}


def direction(f, roc, flow, structure, form):
    return list(map(D_FORM[form], *direction_parts(f,roc,flow,structure)))


def screen_d(frames):
    rocs = ("percent","March scale","ATR scaled","sign","zero")
    flows = ("sign","volume scaled","OBV relative","zero")
    structures = ("body vote","body fraction","body / range","bar location",
                  "window location","close vote","extreme vote","zero")
    with (OUT/"direction_scores.csv").open("w", newline="") as stream:
        log = csv.writer(stream)
        log.writerow(["ROC","OBV","structure","combination","smoother","start","decision",
                      "S90 missed","S90 false","M2 missed","M2 false","total violations"])
        for reading in product(rocs,flows,structures,D_FORM):
            rules = list(product(SMOOTHERS, ("bar zero", "eligible"), ("level","cross")))
            errs = []
            for frame, (f, (_, d), warm) in frames.items():
                raw = direction(f,*reading)
                counts = {k:[0,0] for k in rules}
                sm_cache = {}
                for (n, level), (pl,ps,nl,ns) in d.items():
                    for method, start, rule in rules:
                        sk = method,n,start
                        if sk not in sm_cache:
                            sm_cache[sk] = smooth_values(raw,method,n,warm if start == "eligible" else 0)
                        sm = sm_cache[sk]
                        if rule == "level":
                            long = int.from_bytes(bytes(x>level for x in sm),"little")
                            short = int.from_bytes(bytes(x<-level for x in sm),"little")
                        else:
                            prev = lag(sm)
                            long = int.from_bytes(bytes(x>level>=p for x,p in zip(sm,prev)),"little")
                            short = int.from_bytes(bytes(x<-level<=p for x,p in zip(sm,prev)),"little")
                        counts[method,start,rule][0] += (pl & ~long).bit_count()+(ps & ~short).bit_count()
                        counts[method,start,rule][1] += (nl & long).bit_count()+(ns & short).bit_count()
                errs.append(counts)
            for key in rules:
                pair = errs[0][key] + errs[1][key]
                log.writerow([*reading,*key,*pair,sum(pair)])


if __name__ == "__main__":
    import sys
    {"m":screen_m,"d":screen_d}[sys.argv[1]](contexts(load()))
