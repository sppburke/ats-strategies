"""Fixed readings of the April coordinates, using the March feature definitions.

All periods and cutoffs here are the inherited values verified against both panels.
Unit scales, centering, clipping, and weights derived by counting terms are
mathematical definitions. There are no data-derived thresholds or weights.
"""
from collections import deque
from itertools import chain
from math import sqrt

from features import (
    ATR_MEAN, COMP, COMP_THRESHOLD, OBV, ROC, SMOOTH, VOL,
    added_directions, added_magnitudes, avg, clamp, directions, div, ema,
    final_directions, final_magnitudes, lag, later_directions, later_magnitudes,
    magnitudes, sign,
)
from replay import wilder

SMOOTHERS = {
    "raw": lambda x: x,
    "SMA": lambda x: avg(x, SMOOTH),
    "EMA": lambda x: ema(x, SMOOTH),
    "Wilder": lambda x: wilder(x, SMOOTH),
}


def rolling_peak(values, length):
    window = deque()
    for i, value in enumerate(values):
        while window and window[0][0] <= i - length:
            window.popleft()
        while window and window[-1][1] <= value:
            window.pop()
        window.append((i, value))
        yield window[0][1]


def normalize(values, length, kind):
    """Univariate state from a causal window including the current observation."""
    if kind == "rank":
        # Strategy 108 counts observations at or below the current observation.
        return [sum(x <= v for x in values[max(0, i-length+1):i+1]) / min(i+1, length)
                for i, v in enumerate(values)]
    if kind == "minmax":
        ceiling = rolling_peak(values, length)
        floor = rolling_peak([-v for v in values], length)
        return [div(v + lo, hi + lo, 0.5) for v, lo, hi in zip(values, floor, ceiling)]
    if kind != "z":
        raise ValueError(kind)
    means = avg(values, length)
    squares = avg([v * v for v in values], length)
    return [div(v-m, sqrt(max(0, q-m*m))) for v, m, q in zip(values, means, squares)]


def magnitude_bank(bars, f):
    """Generate one magnitude series at a time to limit memory."""
    yield from chain(magnitudes(f), added_magnitudes(f), later_magnitudes(f), final_magnitudes(f))

    ratio, a, v = (f[k] for k in ("comp", "atr", "volume"))
    unit_coil = [min(1, div(COMP_THRESHOLD, c, 1)) for c in ratio]
    hard_coil = [int(c < COMP_THRESHOLD) for c in ratio]
    v_excess = [max(0, x-1) for x in v]
    for co_name, coil in (
        ("threshold reciprocal", unit_coil),
        ("soft threshold reciprocal", [COMP_THRESHOLD/(COMP_THRESHOLD+c) for c in ratio]),
        ("unit soft reciprocal", [1/(1+c) for c in ratio]),
        ("prior StateSmoothBars peak threshold reciprocal", lag(list(rolling_peak(unit_coil, SMOOTH)), 1)),
        ("prior CompressionLookback peak threshold reciprocal", lag(list(rolling_peak(unit_coil, COMP)), 1)),
        ("prior CompressionLookback hard compression", lag(list(rolling_peak(hard_coil, COMP)), 1)),
        ("prior CompressionLookback mean threshold reciprocal", lag(avg(unit_coil, COMP), 1)),
        ("compression release from prior StateSmoothBars floor", [
            max(0, c + low) for c, low in zip(ratio, lag(list(rolling_peak([-c for c in ratio], SMOOTH)), 1))]),
    ):
        for v_name, vol in (
            ("relative volume", v),
            ("positive volume excess", v_excess),
            ("bounded positive volume excess", [max(0, min(1,x-1)) for x in v]),
            ("fraction of current volume above mean", [max(0, 1-div(1,x,1)) for x in v]),
        ):
            yield f"{co_name} × relative ATR × {v_name}", [c*x*y for c, x, y in zip(coil, a, vol)]

    # Compare rolling distribution coordinates with the ratio-to-mean definition.
    ranges = [b.high-b.low for b in bars]
    for kind in ("rank", "minmax", "z"):
        nr = normalize(ranges, COMP, kind)
        na = normalize(f["atr_value"], ATR_MEAN, kind)
        nv = normalize(f["volume_raw"], VOL, kind)
        if kind == "z":
            coil = [max(0,-x) for x in nr]
            atr = [max(0,x) for x in na]
            vol = [max(0,x) for x in nv]
            co = [1/(1+max(0,x)) for x in nr]
        else:
            coil = [1-x for x in nr]
            atr, vol, co = na, nv, coil
        for when, c in (
            ("current", coil),
            ("previous state peak", lag(list(rolling_peak(coil, SMOOTH)), 1)),
            ("previous compression-window peak", lag(list(rolling_peak(coil, COMP)), 1)),
            ("soft current", co),
        ):
            yield f"{kind} {when} compression × ATR × volume", [x*y*z for x,y,z in zip(c,atr,vol)]
            yield f"{kind} {when} compression, ATR and volume geometric mean", [
                (x*y*z)**(1/3) for x,y,z in zip(c,atr,vol)]
            yield f"{kind} {when} compression, ATR and volume mean", [(x+y+z)/3 for x,y,z in zip(c,atr,vol)]
        if kind != "z":
            yield f"{kind} calibrated volume and ATR with panel soft compression", [(x*y*z)**(1/3) for x,y,z in zip(unit_coil,atr,vol)]

    for smooth in ("SMA", "EMA"):
        transform = SMOOTHERS[smooth]
        c = transform(lag(list(rolling_peak(unit_coil, SMOOTH)), 1))
        atr = transform(a)
        vol = transform(v_excess)
        yield f"{smooth} inputs before recent compression × ATR × volume excess", [
            x*y*z for x,y,z in zip(c,atr,vol)]
        yield f"{smooth} ratios before current compression × ATR × volume excess", [
            min(1,div(COMP_THRESHOLD,x,1))*y*max(0,z-1)
            for x,y,z in zip(transform(ratio),atr,transform(v))]

    # Ablations localize whether magnitude is dominated by the release terms.
    yield "relative volume excess only", v_excess
    yield "relative ATR × relative volume excess", [x*y for x,y in zip(a,v_excess)]
    yield "relative ATR × relative volume", [x*y for x,y in zip(a,v)]
    yield "relative ATR plus volume excess, equal weights", [(x+y)/2 for x,y in zip(a,v_excess)]


def direction_bank(bars, f):
    yield from chain(directions(f), added_directions(f), later_directions(f), final_directions(f))
    flow = [sign(x) for x in f["obv"]]
    roc = f["roc"]
    published_roc_threshold = 0.2  # Open March Strategy 108 G3LongRocThreshold.
    roc_series = (
        ("raw ROC percent", [clamp(x) for x in roc]),
        ("March threshold-scaled ROC", [clamp(x/published_roc_threshold) for x in roc]),
        ("ATR square-root-period ROC", [clamp(x/sqrt(ROC)) for x in f["roc_atr"]]),
        ("ROC sign", [sign(x) for x in roc]),
    )
    structures = ("vote", "body", "displacement", "location", "extremes", "returns")
    for roc_name, r in roc_series:
        for structure in structures:
            b = f[f"structure_{structure}"]
            for weights, func in (
                ("equal weights", lambda r,o,b: (r+o+b)/3),
                ("double primary ROC", lambda r,o,b: (2*r+o+b)/4),
                ("descending rank weights", lambda r,o,b: (3*r+2*o+b)/6),
            ):
                yield f"{roc_name}, OBV vote, {structure} ({weights})", [
                    func(x,y,z) for x,y,z in zip(r,flow,b)]
    for kind in ("rank", "minmax", "z"):
        r = normalize(roc, ROC, kind)
        o = normalize(f["obv"], OBV, kind)
        for structure in ("body", "displacement"):
            b = f[f"structure_{structure}"]
            if kind == "z":
                r0, o0 = [clamp(x) for x in r], [clamp(x) for x in o]
            else:
                r0, o0 = [2*x-1 for x in r], [2*x-1 for x in o]
            for flow_name, f0 in (("normalized OBV gap", o0), ("March OBV vote", flow)):
                yield f"{kind} ranked ROC, {flow_name}, {structure} (equal weights)", [
                    (x+y+z)/3 for x,y,z in zip(r0,f0,b)]
    for s in ("SMA", "EMA", "Wilder"):
        signs = [sign(x) for x in SMOOTHERS[s](f["obv"])]
        for structure in ("vote", "body", "displacement"):
            b = f[f"structure_{structure}"]
            yield f"raw ROC percent, {s} OBV gap vote, {structure} (equal weights)", [
                (x+y+z)/3 for x,y,z in zip(roc,signs,b)]
    for flow_name, o in (
        ("all secondary weight to OBV", flow),
        ("OBV vote on averaged gap", [sign(x) for x in avg(f["obv"], SMOOTH)]),
    ):
        yield f"OBV-only ablation ({flow_name})", o
    yield "ROC and OBV with equal weights, structure omitted", [(x+y)/2 for x,y in zip(roc,flow)]
    yield "ROC and OBV with double primary ROC, structure omitted", [(2*x+y)/3 for x,y in zip(roc,flow)]


def momentum_pass(mode, i, raw, smoothed, volume):
    if mode == "volume above mean":
        return True  # The shared March comparison is imposed by the market mask.
    if mode == "rising raw magnitude":
        return raw[i] > raw[i-1]
    if mode == "rising smooth magnitude":
        return smoothed[i] > smoothed[i-1]
    if mode == "raw magnitude above smoothed magnitude":
        return raw[i] > smoothed[i]
    if mode == "volume ratio rising":
        return volume[i] > volume[i-1]
    raise ValueError(mode)
