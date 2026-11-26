"""Fixed causal magnitude readings. No trade-derived coefficients or periods."""
from functools import lru_cache
from math import log, sqrt, tanh

from study import ema, lag, ratio, sma, wilder, wma

AVERAGES = {"SMA": sma, "EMA": ema, "Wilder": wilder, "WMA": wma}
WEIGHTS = {
    "R4": (.1,.2,.7), "April order": (.4,.3,.3),
    "compression and volume": (.3,.3,.4), "compression and ATR": (.3,.4,.3),
    "compression .4": (.4,.2,.4), "compression half volume": (.5,.2,.3),
    "compression half ATR": (.5,.3,.2), "compression .3 ATR .2": (.3,.2,.5),
    "compression .2 ATR .3": (.2,.3,.5), "compression .2 ATR .2": (.2,.2,.6),
    "compression .2 ATR .4": (.2,.4,.4), "compression .2 ATR .5": (.2,.5,.3),
    "compression .3 ATR .5": (.3,.5,.2),
    "compression .2 ATR .6": (.2,.6,.2),
    "compression .2 ATR .7": (.2,.7,.1),
    "compression .1 ATR .3": (.1,.3,.6),
    "compression .1 ATR .4": (.1,.4,.5), "compression .1 ATR .5": (.1,.5,.4),
    "compression .1 ATR .6": (.1,.6,.3), "compression .1 ATR .7": (.1,.7,.2),
    "compression .4 ATR .4": (.4,.4,.2),
    "compression .4 ATR .5": (.4,.5,.1),
    "compression .5 ATR .4": (.5,.4,.1),
    "compression .3 ATR .6": (.3,.6,.1),
    "equal": (1/3,1/3,1/3), "rank": (1/6,2/6,3/6), "sum": (1,1,1),
    "volume half": (1/4,1/4,1/2), "ATR half": (1/4,1/2,1/4),
    "compression half": (1/2,1/4,1/4),
    "volume half plus panel compression": (.4,1/4,1/2),
    "half compression on .2/.5": (.5,.2,.5),
    "half compression on .3/.4": (.5,.3,.4),
    "half compression on .3/.5": (.5,.3,.5),
    "panel compression on .2/.5": (.4,.2,.5),
    "panel compression on .3/.4": (.4,.3,.4),
    "panel compression on .3/.5": (.4,.3,.5),
    "half compression on R4": (.5,.2,.7),
    "panel compression on R4": (.4,.2,.7),
    "magnitude level compression on R4": (.3,.2,.7),
    "maximum half": (.5,.5,.5),
}

# The unit and its multiples define normalized scales and clips. The two
# difference forms use the same rolling denominator on both terms.
TRANSFORM = {
    "positive": lambda r: max(0.,r-1),
    "unit excess": lambda r: min(1.,max(0.,r-1)),
    "half excess": lambda r: min(1.,max(0.,(r-1)/2)),
    "double excess": lambda r: min(1.,max(0.,2*(r-1))),
    "signed": lambda r: r-1,
    "signed unit": lambda r: max(-1., min(1.,r-1)),
    "root excess": lambda r: sqrt(max(0.,r-1)),
    "unit root excess": lambda r: min(1.,sqrt(max(0.,r-1))),
    "tanh excess": lambda r: tanh(max(0.,r-1)),
    "root ratio excess": lambda r: max(0., sqrt(r)-1),
    "bounded excess": lambda r: max(0.,1-1/r) if r > 0 else 0.,
    "ratio": lambda r: r,
    "unit ratio": lambda r: min(1.,r),
    "ratio half cap": lambda r: min(1.,r/2),
    "fraction": lambda r: r/(1+r),
    "half centered": lambda r: min(1.,max(0.,r-.5)),
    "half centered unclipped": lambda r: max(0.,r-.5),
    "half to double": lambda r: min(1.,max(0.,(r-.5)/(2-.5))),
    "unit centered": lambda r: min(1.,max(0.,(r-1)/2+.5)),
    "uncapped half ratio": lambda r: r/2,
    "unit excess plus half": lambda r: min(1.,max(0.,r-1))+.5,
    "quiet ATR as half excess": lambda r: min(1.,abs(r-1)/2),
    "ATR quiet inverse": lambda r: max(0.,1-r),
    "log excess": lambda r: max(0.,log(r)) if r > 0 else 0.,
    "flag": lambda r: float(r>1),
    "square excess": lambda r: max(0.,r-1)**2,
    "unit square excess": lambda r: min(1.,max(0.,r-1)**2),
}
COIL = {
    "zero": lambda r,c: 0.,
    "flag": lambda r,c: float(r<c),
    "ratio deficit": lambda r,c: 1-r if r<c else 0.,
    "scaled deficit": lambda r,c: max(0.,1-r/c),
    "threshold deficit": lambda r,c: max(0.,c-r),
    "root scaled deficit": lambda r,c: sqrt(max(0.,1-r/c)),
    "inverse": lambda r,c: max(0.,min(1.,c/r)) if r else 1.,
    "root ratio deficit": lambda r,c: sqrt(1-r) if r<c else 0.,
    "flag with soft deficit": lambda r,c: 1. if r<c else max(0.,1-r),
}

# These definitions also apply to the end-to-end replay.
GATES = {
    "smooth rise": lambda m,r,i,n: m[i] > m[i-1],
    "smooth rise from ready": lambda m,r,i,n: m[i] > m[i-1],
    "raw rise": lambda m,r,i,n: r[i] > r[i-1],
    "either rise": lambda m,r,i,n: m[i] > m[i-1] or r[i] > r[i-1],
    "both rise": lambda m,r,i,n: m[i] > m[i-1] and r[i] > r[i-1],
    "smooth window rise": lambda m,r,i,n: m[i] > m[i-n],
    "raw above smoother": lambda m,r,i,n: r[i] > m[i],
    "level": lambda m,r,i,n: True,
}


class Features:
    def __init__(self, inputs):
        self.x = inputs

    @lru_cache(maxsize=None)
    def component(self, tag, spec, p, q=0):
        if tag == "C":
            transform, before, avg = spec.split("|")
            rr = ratio(self.x.range, AVERAGES[avg](self.x.range, p))
            return [COIL[transform](r,q) for r in (lag(rr) if before == "prior" else rr)]
        transform, before, avg, *inner = spec.split("|")
        if tag == "A":
            mode, _, reference = inner[0].partition(":")
            source = self.x.range if reference == "range" else self.x.tr
            values = AVERAGES[mode](source, p)
            baseline = AVERAGES[avg](source if reference == "direct" else values, q)
        else:
            values = self.x.volume
            baseline = AVERAGES[avg](values, p)
        if before == "prior":
            baseline = lag(baseline)
        if before == "delta":
            return [TRANSFORM[transform](1+(v-t)/a if a else 1)
                    for v,t,a in zip(values,lag(values),baseline)]
        if before == "SMA z":
            period = q if tag == "A" else p
            square = sma([v*v for v in values],period)
            deviation = [sqrt(max(0.,s-a*a)) for s,a in zip(square,baseline)]
            return [TRANSFORM[transform](1+(v-a)/sd if sd else 1.)
                    for v,a,sd in zip(values,baseline,deviation)]
        return list(map(TRANSFORM[transform], ratio(values,baseline)))

    def raw(self, key, reading):
        c_n, a_n, b_n, v_n, *_, threshold = key
        c = self.component("C",reading["compression"],c_n,threshold)
        a = self.component("A",reading["atr"],a_n,b_n)
        v = self.component("V",reading["volume"],v_n)
        x,y,z = WEIGHTS[reading["weights"]]
        combine = reading.get("combine","linear")
        if combine in ("linear", "cap after smoothing"):
            return [x*i+y*j+z*k for i,j,k in zip(c,a,v)]
        if combine == "cap":
            return [min(1.,x*i+y*j+z*k) for i,j,k in zip(c,a,v)]
        if combine == "RMS":
            return [sqrt(x*i*i+y*j*j+z*k*k) for i,j,k in zip(c,a,v)]
        if combine == "capped RMS":
            return [min(1.,sqrt(x*i*i+y*j*j+z*k*k)) for i,j,k in zip(c,a,v)]
        if combine == "norm of weighted":
            return [min(1.,sqrt((x*i)**2+(y*j)**2+(z*k)**2)) for i,j,k in zip(c,a,v)]
        if combine == "root":
            return [sqrt(max(0.,x*i+y*j+z*k)) for i,j,k in zip(c,a,v)]
        if combine == "volume boost":
            return [x*i + (y*j+z)*k for i,j,k in zip(c,a,v)]
        if combine == "ATR volume interaction":
            return [x*i + y*j + z*j*k for i,j,k in zip(c,a,v)]
        if combine == "vol and ATR boost":
            return [x*i + y*j + z*(1+j)*k for i,j,k in zip(c,a,v)]
        if combine == "ATR level times volume":
            return [min(1.,x*i + y*j + z*j*k) for i,j,k in zip(c,a,v)]
        if combine == "coil boost":
            return [x*i + (1+i)*(y*j+z*k) for i,j,k in zip(c,a,v)]
        if combine == "compression or ATR":
            return [max(x*i,y*j)+z*k for i,j,k in zip(c,a,v)]
        if combine == "compression or combined expansion":
            return [max(x*i,y*j+z*k) for i,j,k in zip(c,a,v)]
        raise ValueError(combine)

    def prepare(self, key, reading):
        raw = self.raw(key, reading)
        n = key[7]
        mode, _, start = reading["smoother"].partition("@")
        if start:
            i = max(key[:8]) + (20 if start.startswith("ready") else 0)
            if start.endswith("zero"):
                raw = [0.] * i + raw[i:]
                smooth = AVERAGES[mode](raw,n)
            else:
                smooth = [0.] * i + AVERAGES[mode](raw[i:],n)
        else:
            smooth = AVERAGES[mode](raw,n)
        if reading["combine"] == "cap after smoothing":
            smooth = [min(1.,v) for v in smooth]
        return raw, smooth
