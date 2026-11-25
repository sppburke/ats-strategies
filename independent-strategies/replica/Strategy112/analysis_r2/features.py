"""Standard indicators and fixed coordinate interpretations from the 112/108 posts."""
from itertools import accumulate
from math import sqrt

# April 112 panel. Boolean votes count one unit as in the March predecessor.
COMP, COMP_THRESHOLD = 50, 0.4
ATR, ATR_MEAN = 14, 50
VOL, ROC, OBV, STRUCTURE = 20, 20, 100, 5
MAG_THRESHOLD, DIR_THRESHOLD = 0.3, 0.2
SMOOTH, REGIME, BARS_REQUIRED = 5, 500, 20


def sign(x):
    return (x > 0) - (x < 0)


def clamp(x):
    return max(-1, min(1, x))


def div(x, y, default=0):
    return x / y if y else default


def avg(values, n):
    sums = list(accumulate(values, initial=0))
    return [(sums[i + 1] - sums[max(0, i + 1 - n)]) / min(i + 1, n)
            for i in range(len(values))]


def lag(values, n):
    return [values[max(0, i - n)] for i in range(len(values))]


def ema(values, n):
    a = 2 / (n + 1)
    out = [values[0]]
    for x in values[1:]:
        out.append(x*a + out[-1]*(1-a))
    return out


def build(bars):
    o = [b.open for b in bars]
    h = [b.high for b in bars]
    l = [b.low for b in bars]
    c = [b.close for b in bars]
    v = [b.volume for b in bars]
    r = [x-y for x, y in zip(h, l)]
    pc = lag(c, 1)
    tr = [max(a-b, abs(a-p), abs(b-p)) for a, b, p in zip(h, l, pc)]
    atr = []
    for i, x in enumerate(tr):
        n = min(i+1, ATR)
        atr.append(((n-1)*atr[-1] + x) / n if i else x)
    atr_avg = avg(atr, ATR_MEAN)
    vol_avg = avg(v, VOL)
    comp = [div(x, y, 1) for x,y in zip(r, avg(r, COMP))]
    dc = [n-p for n,p in zip(c, lag(c, ROC))]
    roc = [div(100*d, p) for d,p in zip(dc, lag(c, ROC))]
    obv = list(accumulate(sign(n-p)*q for n,p,q in zip(c, pc, v)))
    obv_delta = [n-p for n,p in zip(obv, avg(obv, OBV))]
    body = [a-b for a,b in zip(c,o)]
    recent_ranges = [max(h[max(0, i-STRUCTURE+1):i+1]) - min(l[max(0, i-STRUCTURE+1):i+1])
                     for i in range(len(bars))]
    structure_loc = [div(2*(x-min(l[max(0, i-STRUCTURE+1):i+1])), recent_ranges[i], 1)-1
                     for i,x in enumerate(c)]
    ph, pl = lag(h,1), lag(l,1)
    return {
        "structure_displacement": [div(x-p,r) for x,p,r in zip(c,lag(c,STRUCTURE-1),recent_ranges)],
        "atr_value": atr,
        "volume_raw": v,
        "atr_prior": [div(x,y,1) for x,y in zip(atr,lag(atr_avg,1))],
        "volume_prior": [div(x,y,1) for x,y in zip(v,lag(vol_avg,1))],
        "structure_extremes": avg([(sign(hi-prev_h)+sign(lo-prev_l))/2
                                    for hi,prev_h,lo,prev_l in zip(h,ph,l,pl)],STRUCTURE),
        "comp": comp,
        "atr": [div(x,y,1) for x,y in zip(atr,atr_avg)],
        "volume": [div(x,y,1) for x,y in zip(v,vol_avg)],
        "roc": roc,
        "roc_atr": [div(x,y) for x,y in zip(dc,atr)],
        "obv": obv_delta,
        "obv_vol": [div(x,y) for x,y in zip(obv_delta,vol_avg)],
        "structure_body": [div(b,r) for b,r in zip(avg(body, STRUCTURE), avg(r, STRUCTURE))],
        "structure_vote": avg([sign(x) for x in body], STRUCTURE),
        "structure_location": structure_loc,
        "structure_returns": avg([sign(a-b) for a,b in zip(c,pc)], STRUCTURE),
        "sma": [sign(m-x) for x,m in zip(c, avg(c, REGIME))],
        "ema": [sign(m-x) for x,m in zip(c, ema(c, REGIME))],
        "lookback": [sign(p-x) for x,p in zip(c,lag(c, REGIME))],
    }


def magnitudes(f):
    """Each named normalization is fixed by a reading of 'coiled', 'expansion', 'surge'."""
    yield "hard compression × ATR ratio × volume ratio", [
        (c < COMP_THRESHOLD) * a * v for c,a,v in zip(f["comp"],f["atr"],f["volume"])]
    yield "soft cutoff × ATR ratio × volume ratio", [
        max(0, 1-c/COMP_THRESHOLD)*a*v for c,a,v in zip(f["comp"],f["atr"],f["volume"])]
    yield "bounded reciprocal compression × ATR ratio × volume ratio", [
        min(1,div(COMP_THRESHOLD,c,1))*a*v for c,a,v in zip(f["comp"],f["atr"],f["volume"])]
    yield "range deficit × ATR ratio × volume ratio", [
        max(0,1-c)*a*v for c,a,v in zip(f["comp"],f["atr"],f["volume"])]
    yield "bounded compression × bounded ATR excess × bounded volume excess", [
        min(1,div(COMP_THRESHOLD,c,1))*max(0,1-1/a)*max(0,1-1/v)
        if a>1 and v>1 else 0 for c,a,v in zip(f["comp"],f["atr"],f["volume"])]
    yield "reciprocal compression × ATR excess × volume excess", [
        min(1,div(COMP_THRESHOLD,c,1))*max(0,a-1)*max(0,v-1)
        for c,a,v in zip(f["comp"],f["atr"],f["volume"])]
    yield "geometric mean of reciprocal compression, ATR excess, volume excess", [
        (min(1,div(COMP_THRESHOLD,c,1))*max(0,a-1)*max(0,v-1))**(1/3)
        for c,a,v in zip(f["comp"],f["atr"],f["volume"])]
    yield "recent compression × ATR excess × volume excess", [
        max(0,1-c)*max(0,a-1)*max(0,v-1)
        for c,a,v in zip(lag(avg(f["comp"],SMOOTH),1),f["atr"],f["volume"])]
    yield "open-source compression gate and simple ATR and volume votes", [
        float(c<COMP_THRESHOLD and a>1 and v>1)
        for c,a,v in zip(f["comp"],f["atr"],f["volume"])]


def directions(f):
    """Equal votes follow 108's one-unit gate contributions."""
    yield "ROC sign + OBV sign + body vote", [
        (sign(r)+sign(o)+b)/3 for r,o,b in zip(f["roc"],f["obv"],f["structure_vote"])]
    yield "ROC % + OBV sign + body vote", [
        (clamp(r)+sign(o)+b)/3 for r,o,b in zip(f["roc"],f["obv"],f["structure_vote"])]
    yield "ATR-scaled ROC + OBV sign + body vote", [
        (clamp(r/sqrt(ROC))+sign(o)+b)/3
        for r,o,b in zip(f["roc_atr"],f["obv"],f["structure_vote"])]
    yield "ATR-scaled ROC + averaged OBV flow + relative body", [
        (clamp(r/sqrt(ROC))+clamp(o/OBV)+b)/3
        for r,o,b in zip(f["roc_atr"],f["obv_vol"],f["structure_body"])]
    yield "ROC sign + OBV sign + range location", [
        (sign(r)+sign(o)+b)/3 for r,o,b in zip(f["roc"],f["obv"],f["structure_location"])]
    yield "ROC sign + OBV sign + close-change vote", [
        (sign(r)+sign(o)+b)/3 for r,o,b in zip(f["roc"],f["obv"],f["structure_returns"])]
    yield "ATR-scaled ROC + OBV sign + range location", [
        (clamp(r/sqrt(ROC))+sign(o)+b)/3 for r,o,b in zip(f["roc_atr"],f["obv"],f["structure_location"])]


def added_magnitudes(f):
    # Equal weights are inherited from the predecessor's equal gate contributions.
    co = [min(1,div(COMP_THRESHOLD,x,1)) for x in f["comp"]]
    alt = [float(x<COMP_THRESHOLD) for x in f["comp"]]
    recent = [max(co[max(0,i-SMOOTH):i], default=co[i]) for i in range(len(co))]
    a = [max(0,x-1) for x in f["atr"]]
    v = [max(0,x-1) for x in f["volume"]]
    yield "reciprocal compression + ATR excess + volume excess (mean)", [
        (c+x+y)/3 for c,x,y in zip(co,a,v)]
    yield "bounded reciprocal compression + bounded ATR and volume excess (mean)", [
        (c+min(x,1)+min(y,1))/3 for c,x,y in zip(co,a,v)]
    yield "hard compression + ATR excess + volume excess (mean)", [
        (c+x+y)/3 for c,x,y in zip(alt,a,v)]
    yield "recent maximum compression + ATR excess + volume excess (mean)", [
        (c+x+y)/3 for c,x,y in zip(recent,a,v)]
    yield "reciprocal compression, ATR excess, volume excess (RMS)", [
        sqrt((c*c+x*x+y*y)/3) for c,x,y in zip(co,a,v)]
    yield "bounded reciprocal compression, bounded ATR and volume excess (RMS)", [
        sqrt((c*c+min(x,1)**2+min(y,1)**2)/3) for c,x,y in zip(co,a,v)]
    yield "hard compression, ATR excess, volume excess (RMS)", [
        sqrt((c*c+x*x+y*y)/3) for c,x,y in zip(alt,a,v)]


def added_directions(f):
    r = f["roc"]
    o = f["obv"]
    body = f["structure_vote"]
    lval = f["structure_location"]
    returns = f["structure_returns"]
    for name, b, ob in (
        ("smoothed OBV difference sign + body vote", body, avg(o,SMOOTH)),
        ("smoothed OBV difference sign + close-change vote", returns, avg(o,SMOOTH)),
        ("smoothed OBV difference sign + range location", lval, avg(o,SMOOTH)),
    ):
        yield "ROC % + " + name, [(clamp(x)+sign(y)+z)/3 for x,y,z in zip(r,ob,b)]
    yield "ROC % + OBV sign + close-change vote", [
        (clamp(x)+sign(y)+z)/3 for x,y,z in zip(r,o,returns)]
    yield "ROC % + OBV sign + range location", [
        (clamp(x)+sign(y)+z)/3 for x,y,z in zip(r,o,lval)]
    yield "smoothed ROC % + smoothed OBV difference sign + close-change vote", [
        (clamp(x)+sign(y)+z)/3 for x,y,z in zip(avg(r,SMOOTH),avg(o,SMOOTH),returns)]


def later_magnitudes(f):
    co = [min(1,div(COMP_THRESHOLD,x,1)) for x in f["comp"]]
    alt = [float(x<COMP_THRESHOLD) for x in f["comp"]]
    recent = [max(co[max(0,i-SMOOTH):i], default=co[i]) for i in range(len(co))]
    a = [max(0,x-1) for x in f["atr"]]
    v = [max(0,x-1) for x in f["volume"]]
    yield "reciprocal compression × relative ATR × volume excess", [
        c*x*y for c,x,y in zip(co,f["atr"],v)]
    yield "recent maximum compression × relative ATR × volume excess", [
        c*x*y for c,x,y in zip(recent,f["atr"],v)]
    yield "hard compression, ATR excess, volume excess (Euclidean norm)", [
        sqrt(c*c+x*x+y*y) for c,x,y in zip(alt,a,v)]
    yield "hard compression, prior-window ATR and volume excess (RMS)", [
        sqrt((c*c+max(0,x-1)**2+max(0,y-1)**2)/3)
        for c,x,y in zip(alt,f["atr_prior"],f["volume_prior"])]
    yield "range/ATR expansion and volume excess plus recent compression (RMS)", [
        sqrt((c*c+max(x,r-1)**2+y*y)/3) for c,x,r,y in zip(recent,a,f["comp"],v)]
    yield "recent hard compression, ATR excess, volume excess (RMS)", [
        sqrt((c*c+x*x+y*y)/3) for c,x,y in zip(
            [max(alt[max(0,i-SMOOTH):i],default=alt[i]) for i in range(len(alt))],a,v)]


def later_directions(f):
    r, o = f["roc_atr"],f["obv"]
    for name in ("structure_extremes","structure_returns","structure_body"):
        yield "ATR-scaled ROC + OBV sign + " + name.removeprefix("structure_"), [
            (clamp(x/sqrt(ROC))+sign(y)+z)/3 for x,y,z in zip(r,o,f[name])]


def final_magnitudes(f):
    coil = [min(1,div(COMP_THRESHOLD,x,1)) for x in f["comp"]]
    peak = [max(coil[max(0,i-SMOOTH):i],default=coil[i]) for i in range(len(coil))]
    volume = [max(0,x-1) for x in f["volume"]]
    yield "prior mean compression × relative ATR × volume excess", [
        c*a*v for c,a,v in zip(lag(avg(coil,SMOOTH),1),f["atr"],volume)]
    yield "prior close compression × relative ATR × volume excess", [
        c*a*v for c,a,v in zip(lag(coil,1),f["atr"],volume)]
    yield "recent maximum compression × relative range × volume excess", [
        c*a*v for c,a,v in zip(peak,f["comp"],volume)]
    yield "recent maximum compression × relative ATR × bounded volume excess", [
        c*a*min(v,1) for c,a,v in zip(peak,f["atr"],volume)]
    yield "recent maximum compression × relative ATR × prior-window volume excess", [
        c*a*max(0,v-1) for c,a,v in zip(peak,f["atr"],f["volume_prior"])]
    yield "recent minimum compression × relative ATR × volume excess", [
        min(coil[max(0,i-SMOOTH):i],default=coil[i])*a*v
        for i,(a,v) in enumerate(zip(f["atr"],volume))]


def final_directions(f):
    yield "ATR-scaled ROC + OBV sign + recent close displacement", [
        (clamp(r/sqrt(ROC))+sign(o)+b)/3 for r,o,b in zip(f["roc_atr"],f["obv"],f["structure_displacement"])]
