"""Causal coordinates with the periods and thresholds read from the two panels."""
from collections import deque
from itertools import accumulate
from math import sqrt

from panel import RUN_NAMES, read_panel


panel = read_panel(RUN_NAMES[0])


def setting(name):
    return panel["Strategy", name]


COMP = int(setting("CompressionLookback"))
COMP_LEVEL = float(setting("CompressionThreshold"))
ATR = int(setting("ATRLookback"))
ATR_MEAN = int(setting("ATRAvgLookback"))
VOL = int(setting("VolumeLookback"))
ROC = int(setting("ROCPeriod"))
OBV = int(setting("OBVSmaPeriod"))
STRUCTURE = int(setting("BarStructureLookback"))
SMOOTH = int(setting("StateSmoothBars"))
REGIME = int(setting("RegimePeriod"))
M_LEVEL = float(setting("MagnitudeThreshold"))
D_LEVEL = float(setting("DirectionThreshold"))
BARS_REQUIRED = int(panel["Analyzer", "BarsRequiredToTrade"])
WARMUP = max(COMP, ATR, ATR_MEAN, VOL, ROC, OBV, STRUCTURE, SMOOTH) + BARS_REQUIRED


def sign(value):
    return (value > 0) - (value < 0)


def ratio(a, b, empty=0.0):
    return a/b if b else empty


def clip(value):
    return max(-1.0, min(1.0, value))


def positive(value):
    return max(0.0, value)


def sma(values, period):
    sums = list(accumulate(values, initial=0))
    return [(sums[i+1] - sums[max(0, i+1-period)])/min(i+1, period)
            for i in range(len(values))]


def ema(values, period):
    a = 2/(period+1)
    out = [values[0]]
    for value in values[1:]:
        out.append(a*value + (1-a)*out[-1])
    return out


def wilder(values, period):
    out = [values[0]]
    for i, value in enumerate(values[1:], 1):
        n = min(i+1, period)
        out.append(((n-1)*out[-1]+value)/n)
    return out


def wma(values, period):
    out = []
    for i in range(len(values)):
        n = min(i+1, period)
        out.append(sum((n-j)*values[i-j] for j in range(n))*2/(n*(n+1)))
    return out


def lag(values, period=1):
    return [values[0]]*period + values[:-period]


def peak(values, period):
    out, indices = [], deque()
    for i, value in enumerate(values):
        if indices and indices[0] <= i-period:
            indices.popleft()
        while indices and values[indices[-1]] <= value:
            indices.pop()
        indices.append(i)
        out.append(values[indices[0]])
    return out


def divide(values, baseline):
    return [ratio(a, b, 1.0) for a,b in zip(values, baseline)]


def subtract(values, baseline):
    return [a-b for a,b in zip(values, baseline)]


def rising(values):
    return [a > b for a,b in zip(values, lag(values))]


def greater(values, reference):
    return [a > b for a,b in zip(values, reference)]


def build(bars):
    c, o, h, l, vol = ([getattr(bar, name) for bar in bars]
                        for name in ("close", "open", "high", "low", "volume"))
    pc = lag(c)
    r = subtract(h,l)
    tr = [max(a-b, abs(a-p), abs(b-p)) for a,b,p in zip(h,l,pc)]
    atr = wilder(tr, ATR)
    obv = list(accumulate(sign(a-b)*v for a,b,v in zip(c,pc,vol)))
    body = subtract(c,o)
    move = subtract(c, lag(c,ROC))
    roc = [ratio(100*d,p) for d,p in zip(move,lag(c,ROC))]
    window_high, window_low = peak(h,STRUCTURE), peak([-x for x in l],STRUCTURE)
    volume_sma = sma(vol,VOL)
    return {
        "close": c, "range": r, "volume": vol, "atr": atr,
        "range ratio": divide(r,sma(r,COMP)),
        "ATR ratio": divide(atr,sma(atr,ATR_MEAN)),
        "prior ATR ratio": divide(atr,lag(sma(atr,ATR_MEAN))),
        "volume ratio": divide(vol,volume_sma),
        "prior volume ratio": divide(vol,lag(volume_sma)),
        "volume EMA ratio": divide(vol,ema(vol,VOL)),
        "volume WMA ratio": divide(vol,wma(vol,VOL)),
        "ROC": roc,
        "ATR scaled ROC": [ratio(d,a*sqrt(ROC)) for d,a in zip(move,atr)],
        "OBV gap": subtract(obv,sma(obv,OBV)),
        "OBV": obv,
        "body vote": sma([sign(x) for x in body],STRUCTURE),
        "body fraction": sma([ratio(x,y) for x,y in zip(body,r)],STRUCTURE),
        "body / range": divide(sma(body,STRUCTURE),sma(r,STRUCTURE)),
        "bar location": sma([ratio(2*x-a-b,a-b) for x,a,b in zip(c,h,l)],STRUCTURE),
        "window location": [ratio(2*x-a+b,a+b) for x,a,b in zip(c,window_high,window_low)],
        "close vote": sma([sign(x-y) for x,y in zip(c,pc)],STRUCTURE),
        "extreme vote": sma([(sign(a-b)+sign(x-y))/2 for a,b,x,y in zip(h,lag(h),l,lag(l))], STRUCTURE),
        "regime SMA": subtract(sma(c,REGIME),c),
        "regime EMA": subtract(ema(c,REGIME),c),
        "regime price lag": subtract(lag(c,REGIME),c),
    }


def baseline(f):
    compression = [float(c < COMP_LEVEL) for c in f["range ratio"]]
    a = [positive(x-1) for x in f["prior ATR ratio"]]
    v = [positive(x-1) for x in f["prior volume ratio"]]
    raw_m = [sqrt((x*x+y*y+z*z)/3) for x,y,z in zip(compression,a,v)]
    raw_d = [(clip(x)+sign(y)+z)/3 for x,y,z in zip(f["ROC"],f["OBV gap"],f["body vote"])]
    return raw_m, wma(raw_m, SMOOTH), raw_d, ema(raw_d, SMOOTH)
