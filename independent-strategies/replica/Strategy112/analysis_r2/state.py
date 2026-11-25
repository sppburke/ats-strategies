"""Check the RMS coordinate near the remaining momentum and magnitude misses."""
from itertools import product
from math import sqrt
import json

from audit import RUNS
from features import COMP_THRESHOLD, MAG_THRESHOLD, SMOOTH, avg, lag
from readings import direction_bank
from refine import EXTRA_SMOOTHERS, SELECTED_D, read_direction
from score import DEFAULT_WARMUP, HERE, Track, mask_for


def magnitude_bank(f):
    for coil_name, comp in (
        ("hard compression", [float(x < COMP_THRESHOLD) for x in f["comp"]]),
        ("linear compression below cutoff", [max(0, 1 - x/COMP_THRESHOLD) for x in f["comp"]]),
        ("positive compression deficit", [max(0, 1 - x) for x in f["comp"]]),
        ("threshold reciprocal compression", [min(1, COMP_THRESHOLD/x) if x else 1 for x in f["comp"]]),
    ):
        for a, v in product(("atr","atr_prior"), ("volume","volume_prior")):
            label = f"{coil_name}, {a}, {v} excess (RMS)"
            yield label, [sqrt((c*c+max(0,x-1)**2+max(0,y-1)**2)/3)
                          for c,x,y in zip(comp,f[a],f[v])]


def magnitude_gate(raw, smooth, mode):
    state = EXTRA_SMOOTHERS[smooth](raw)
    if mode == "rising smooth magnitude":
        compare_with, source = lag(state,1), state
    elif mode == "rising raw magnitude":
        compare_with, source = lag(raw,1), raw
    elif mode == "raw magnitude above smoothed magnitude":
        compare_with, source = state, raw
    elif mode == "raw magnitude above previous smoothed magnitude":
        compare_with, source = lag(state,1), raw
    elif mode == "smooth magnitude above preceding state-window mean":
        compare_with, source = lag(avg(state,SMOOTH),1), state
    elif mode == "volume above mean":
        compare_with, source = [0]*len(raw), [1]*len(raw)
    else:
        raise ValueError(mode)
    return [3 if m > MAG_THRESHOLD and x > y else 0 for m,x,y in zip(state,source,compare_with)]


def main():
    tracks = []
    for args in RUNS:
        t = Track(*args)
        for name, raw in magnitude_bank(t.f):
            for smooth, mode in product(("SMA","EMA","WMA","Wilder"), (
                "rising smooth magnitude", "rising raw magnitude", "raw magnitude above smoothed magnitude",
                "raw magnitude above previous smoothed magnitude", "smooth magnitude above preceding state-window mean",
                "volume above mean",
            )):
                t.masks_m[name,smooth,mode] = mask_for(magnitude_gate(raw,smooth,mode))
        names = {SELECTED_D, "raw ROC percent, OBV vote, vote (descending rank weights)"}
        for name, raw in direction_bank(t.bars,t.f):
            if name in names:
                for smooth in ("SMA","EMA","WMA"):
                    t.masks_d[name,smooth] = mask_for(read_direction(raw,smooth))
        t.f = None
        tracks.append(t)
    rows = []
    for m,d in product(tracks[0].masks_m,tracks[0].masks_d):
        if any("omitted" in x for x in m) or d[0]=="both quadrants enabled":
            continue
        row = {"magnitude":m, "direction":d, "warmup":DEFAULT_WARMUP, "state_transition":False}
        for t in tracks:
            row[t.label] = t.score(t.entry_mask(m,d,DEFAULT_WARMUP))
        rows.append(row)
    with (HERE/"state_scores.json").open("w") as stream:
        json.dump(rows,stream,separators=(",",":"))
        stream.write("\n")
    print(len(rows),"fixed readings scored")
    for row in sorted(rows,key=lambda r:(r["Sec90"]["first_exact"] and r["Min2"]["first_exact"],
                                          r["Sec90"]["f1"]+r["Min2"]["f1"]),reverse=True)[:12]:
        print(row)


if __name__ == "__main__":
    main()
