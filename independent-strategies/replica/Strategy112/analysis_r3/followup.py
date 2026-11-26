"""Check release-sensitive and bounded energy after the component screens."""
from itertools import product
import csv

from coordinates import (
    COMP, COMP_LEVEL, M_LEVEL, SMOOTH, baseline, lag, peak, positive, rising, sma,
)
from experiment import RUN_INFO, Track
from readings import BASE_D, SMOOTHERS, coil_and_release, direction_series, read_energy
from score import FIELDS, HERE
from math import sqrt


def energy_series(f):
    raw, *_ = baseline(f)
    yield "R2 RMS", raw
    coil = coil_and_release(f)
    for a_name, v_name in product(("ATR ratio","prior ATR ratio"),
                                  ("volume ratio","prior volume ratio")):
        a, v = f[a_name], f[v_name]
        vol = [positive(x-1) for x in v]
        bounded = [min(1,x) for x in vol]
        atr = [positive(x-1) for x in a]
        for name in ("hard coil","reciprocal coil","range deficit","range above cutoff"):
            c = coil[name]
            yield f"RMS with unit-bounded excess, {name}, {a_name}, {v_name}", [
                sqrt((x*x+y*y+z*z)/3) for x,y,z in zip(c,atr,bounded)]
        for c_name in ("hard coil","reciprocal coil","range deficit","range above cutoff"):
            c = coil[c_name]
            yield f"Maximum magnitude term, {c_name}, {a_name}, {v_name}", [
                max(x,y,z) for x,y,z in zip(c,atr,bounded)]
        if a_name != "ATR ratio" or v_name != "volume ratio":
            continue
        for c_name in ("hard coil","prior short coil peak","prior short mean coil",
                       "prior coil peak","range deficit","reciprocal coil"):
            c = coil[c_name]
            yield f"Bounded volume × relative ATR, boosted by 1 + {c_name}", [
                (1+x)*y*z for x,y,z in zip(c,a,bounded)]
            yield f"Bounded volume × relative ATR with Euclidean {c_name}", [
                sqrt((x*x+(y*z)**2)/2) for x,y,z in zip(c,a,bounded)]
        for c_name in ("hard coil","range deficit","reciprocal coil","range above cutoff"):
            c = coil[c_name]
            # CompressionThreshold supplies a full-scale change for all
            # three unitless deviations, then cap each coordinate at 1.
            yield f"RMS of cutoff-scaled bounded expansion and surge, {c_name}", [
                sqrt((x*x+min(1,y/COMP_LEVEL)**2+min(1,z/COMP_LEVEL)**2)/3)
                for x,y,z in zip(c,atr,vol)]


def reading_specs(t):
    for name,raw in energy_series(t.column):
        for smooth, mode, level in (
            ("WMA","raw or state rises","smoothed"),
            ("Wilder","state rises","smoothed"),
            ("EMA","state rises","smoothed"),
            ("WMA","state rises","smoothed"),
            ("WMA","raw or state rises","raw"),
            ("WMA","state rises","raw or smoothed"),
            ("WMA","state rises","mean of raw and smoothed"),
        ):
            if name == "R2 RMS" and level == "smoothed":
                continue  # Already in scores.csv.
            state, passes = read_energy(t,raw,smooth,mode)
            if level == "raw":
                state = raw
            elif level == "raw or smoothed":
                state = [max(x,y) for x,y in zip(raw,state)]
            elif level == "mean of raw and smoothed":
                state = [(x+y)/2 for x,y in zip(raw,state)]
            yield (name,smooth,mode,level), t.energy(state,passes)


def main():
    tracks = [Track(*spec) for spec in RUN_INFO]
    base = [t.summary(t.eligible()) for t in tracks]
    bank = [dict(reading_specs(t)) for t in tracks]
    directions = []
    for t in tracks:
        bank_d = dict(direction_series(t.column))
        directions.append({
            BASE_D[0]: t.base_direction,
            "Equal ROC percent, OBV vote, body / range": t.direction(
                SMOOTHERS["EMA"](bank_d["Equal ROC percent, OBV vote, body / range"],SMOOTH)),
        })
    rows = []
    with (HERE/"followup_scores.csv").open("w",newline="") as out:
        writer = csv.writer(out)
        writer.writerow(("magnitude","magnitude_smoother","momentum","level","direction",
                         *(f"{t.label}_{field}" for t in tracks for field in FIELDS)))
        for k, d in product(bank[0],directions[0]):
            score = tuple(t.summary(t.eligible(energy=m[k],direction=dm[d]))
                          for t,m,dm in zip(tracks,bank,directions))
            writer.writerow((*k,d,*score[0],*score[1]))
            rows.append((k,d,score))

    ranking = lambda row: (sum(r[0] for r in row[2]),sum(r[5] for r in row[2]),
                           min(r[6] for r in row[2]))
    best = sorted(rows,key=ranking,reverse=True)
    print(f"{len(rows)} complete readings across both runs.")
    print("Best unconditional in selection")
    for row in best[:8]:
        print(row)
    print("Best with fidelity constraints")
    for row in [row for row in best if all(r[5] >= b[5] and r[6] >= b[6] and r[7] == b[7]
                                            for r,b in zip(row[2],base))][:12]:
        print(row)


if __name__ == "__main__":
    main()
