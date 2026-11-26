"""Fixed readings of the April description and the corresponding panel terms.

Unit offsets and divisors count ratios or coordinates. There are no fitted
thresholds, lookbacks, coefficients, or instrument/date-dependent choices.
"""
from itertools import product
from math import sqrt

from coordinates import (
    COMP, COMP_LEVEL, D_LEVEL, M_LEVEL, REGIME, SMOOTH, baseline, clip, ema, greater,
    lag, peak, positive, rising, sign, sma, wilder, wma,
)
from experiment import mask

SMOOTHERS = {"raw": lambda x,n: x, "SMA": sma, "EMA": ema, "WMA": wma, "Wilder": wilder}
BASE_M = ("R2 RMS", "WMA", "state rises")
BASE_D = ("R2 equal ROC percent, OBV vote, body vote", "EMA")


def read_energy(t, raw, smoothing, momentum):
    state = SMOOTHERS[smoothing](raw, SMOOTH)
    if momentum == "state rises":
        pass_ = rising(state)
    elif momentum == "raw rises":
        pass_ = rising(raw)
    elif momentum == "raw or state rises":
        pass_ = [a or b for a,b in zip(rising(raw), rising(state))]
    elif momentum == "raw above state":
        pass_ = greater(raw,state)
    elif momentum == "raw above prior state":
        pass_ = greater(raw,lag(state))
    elif momentum == "state above prior state window":
        pass_ = greater(state,lag(sma(state,SMOOTH)))
    elif momentum == "raw above prior volume-scaled state":
        # Compare energy to its own preceding state after scaling out volume.
        volume = t.column["volume ratio"]
        pass_ = greater([x/v if v else 0 for x,v in zip(raw,volume)],
                        lag([x/v if v else 0 for x,v in zip(state,volume)]))
    elif momentum == "volume gate":
        pass_ = [True]*len(raw)
    else:
        raise ValueError(momentum)
    return state, pass_


def coil_and_release(f):
    cr = f["range ratio"]
    hard = [float(x < COMP_LEVEL) for x in cr]
    soft = [min(1, COMP_LEVEL/x) if x else 1 for x in cr]
    linear = [positive(1-x) for x in cr]
    low = lag(peak([-x for x in cr],SMOOTH))
    coil = {
        "hard coil": hard,
        "reciprocal coil": soft,
        "range deficit": linear,
        "prior coil peak": lag(peak(soft,COMP)),
        "prior short coil peak": lag(peak(soft,SMOOTH)),
        "prior short mean coil": lag(sma(soft,SMOOTH)),
        "short release": [positive(x+y) for x,y in zip(cr,low)],
        "range above cutoff": [positive(1-COMP_LEVEL/x) if x else 0 for x in cr],
        "range excess": [positive(x-1) for x in cr],
    }
    return coil


def magnitude_series(f):
    base, *_ = baseline(f)
    yield "R2 RMS", base

    # Volume-dominant ablations and the explicit ratio-to-mean coordinates.
    coil = coil_and_release(f)
    a_ratio = f["ATR ratio"]
    for v_name, a_name in (("volume ratio","ATR ratio"),
                           ("prior volume ratio","prior ATR ratio")):
        volume = f[v_name]
        excess = [positive(x-1) for x in volume]
        limited = [min(1,x) for x in excess]
        fractional = [x/y if y else 0 for x,y in zip(excess,volume)]
        a = f[a_name]
        a_excess = [positive(x-1) for x in a]
        for typ, v in (("excess",excess),("clipped excess",limited),("fractional excess",fractional)):
            yield f"{v_name} {typ} only", v
            yield f"{a_name} × {v_name} {typ}", [x*y for x,y in zip(a,v)]
            yield f"min({a_name}, {v_name} {typ})", [min(x,y) for x,y in zip(a,v)]

        for c_name, c in coil.items():
            for label, v in (("clipped excess", limited),("excess",excess)):
                yield f"{c_name} × {a_name} × {v_name} {label}", [
                    x*y*z for x,y,z in zip(c,a,v)]
            yield f"{c_name}, {a_name} expansion, {v_name} excess arithmetic mean", [
                (x+y+z)/3 for x,y,z in zip(c,a_excess,excess)]
            yield f"{c_name}, {a_name} expansion, {v_name} excess RMS", [
                sqrt((x*x+y*y+z*z)/3) for x,y,z in zip(c,a_excess,excess)]
        yield f"ATR deviation and {v_name} excess RMS, hard compression", [
            sqrt((c*c+(x-1)**2+y*y)/3) for c,x,y in zip(coil["hard coil"],a,excess)]

    # Interpret "when any one is missing" as a product on a common bounded scale.
    a_bounded = [x/(1+x) for x in a_ratio]
    v_bounded = [positive(1-1/x) if x else 0 for x in f["volume ratio"]]
    for name in ("reciprocal coil","prior coil peak","short release","range above cutoff"):
        c = coil[name]
        yield f"{name}, bounded ATR, fractional volume geometric mean", [
            (min(1,x)*y*z)**(1/3) for x,y,z in zip(c,a_bounded,v_bounded)]


def magnitude_readings(t):
    # Small predefined search on top of the Round 2 inputs.
    for name, raw in magnitude_series(t.column):
        if name == BASE_M[0]:
            transforms = product(("WMA","EMA","Wilder","SMA"), (
                "state rises", "raw rises", "raw or state rises", "raw above state",
                "raw above prior state", "state above prior state window",
                "raw above prior volume-scaled state", "volume gate",
            ))
        elif " only" in name or "prior coil peak" in name or "range above cutoff" in name:
            transforms = product(("raw","WMA","EMA","Wilder"), ("state rises","volume gate"))
        else:
            transforms = (("raw","volume gate"),("WMA","state rises"),("Wilder","state rises"))
        for smooth, mode in transforms:
            state, passed = read_energy(t,raw,smooth,mode)
            yield (name,smooth,mode), t.energy(state,passed)


def direction_series(f):
    _, _, base, _ = baseline(f)
    yield BASE_D[0], base
    flow = [sign(x) for x in f["OBV gap"]]
    yield "OBV vote alone", flow
    yield "OBV gap fraction of recent gross OBV movement", [
        clip(x/y) if y else 0 for x,y in zip(
            f["OBV gap"], sma([abs(x-y) for x,y in zip(f["OBV"],lag(f["OBV"]))],SMOOTH))]
    for r_name,r in (
        ("ROC percent", [clip(x) for x in f["ROC"]]),
        ("ROC divided by March gate 0.20", [clip(x/0.2) for x in f["ROC"]]),
        ("ATR-scaled ROC", [clip(x) for x in f["ATR scaled ROC"]]),
        ("ROC vote", [sign(x) for x in f["ROC"]]),
    ):
        for b_name in ("body vote","body fraction","body / range","bar location","close vote","extreme vote"):
            b = f[b_name]
            yield f"Equal {r_name}, OBV vote, {b_name}", [(x+y+z)/3 for x,y,z in zip(r,flow,b)]
            yield f"Rank-weighted {r_name}, OBV vote, {b_name}", [
                (3*x+2*y+z)/6 for x,y,z in zip(r,flow,b)]
    # Separate smoothing of persistent flow and local price action.
    smooth_flow = ema(flow, SMOOTH)
    for body in ("body vote","body fraction","close vote"):
        yield f"EMA OBV vote plus current ROC percent and {body}", [
            (clip(r)+o+b)/3 for r,o,b in zip(f["ROC"],smooth_flow,f[body])]
        yield f"Raw OBV vote plus EMA ROC percent and {body}", [
            (r+o+b)/3 for r,o,b in zip(ema([clip(x) for x in f["ROC"]],SMOOTH),flow,
                                        ema(f[body],SMOOTH))]


def direction_readings(t):
    for name, raw in direction_series(t.column):
        smoothers = ("raw","EMA","WMA","SMA","Wilder") if name.startswith(("R2","OBV")) else ("raw","EMA","WMA")
        for smooth in smoothers:
            values = SMOOTHERS[smooth](raw,SMOOTH)
            yield (name,smooth), t.direction(values)


def gate_readings(t):
    f = t.column
    yield "SMA current volume and ready-only contrarian SMA", {}
    yield "SMA prior volume", {"volume": mask([3 if v>1 else 0 for v in f["prior volume ratio"]])}
    yield "WMA current volume", {"volume": mask([3 if v>1 else 0 for v in f["volume WMA ratio"]])}
    yield "EMA current volume", {"volume": mask([3 if v>1 else 0 for v in f["volume EMA ratio"]])}
    yield "SMA current volume above 1 + MagnitudeThreshold", {
        "volume": mask([3 if v>1+M_LEVEL else 0 for v in f["volume ratio"]])}
    yield "SMA prior volume above 1 + MagnitudeThreshold", {
        "volume": mask([3 if v>1+M_LEVEL else 0 for v in f["prior volume ratio"]])}
    yield "Ready-only contrarian EMA", {"regime": t.regime("regime EMA",REGIME,False)}
    yield "Partial contrarian SMA", {"regime": t.regime("regime SMA",0,False)}
    yield "Price versus RegimePeriod close", {"regime": t.regime("regime price lag",REGIME,False)}
    yield "Trend-follow SMA control", {"regime": t.regime("regime SMA",REGIME,True)}
    yield "Regime off control", {"regime": -1}
