"""Test the two remaining early misses with Round 2 energy units held fixed."""
from itertools import product
from math import sqrt
import csv

from coordinates import COMP, COMP_LEVEL, SMOOTH, ema, lag, peak, positive, sma
from experiment import RUN_INFO, Track
from readings import BASE_D, coil_and_release, direction_series, read_energy
from score import FIELDS, HERE


def definitions(t):
    f = t.column
    a = [positive(x-1) for x in f["prior ATR ratio"]]
    v = [positive(x-1) for x in f["prior volume ratio"]]
    ratio = f["range ratio"]
    co = coil_and_release(f)
    deficit = co["range deficit"]
    options = {
        "current range deficit": deficit,
        "current compression cutoff reciprocal": co["reciprocal coil"],
        "current fractional deficit × CompressionThreshold": [COMP_LEVEL*x for x in deficit],
        "prior short mean deficit": lag(sma(deficit, SMOOTH)),
        "prior short peak deficit": lag(peak(deficit, SMOOTH)),
        "current range deficit vs prior SMA": [
            positive(1-r/m) if m else 0 for r,m in zip(f["range"],lag(sma(f["range"],COMP)))],
        "compression threshold fraction when bar is below average": [COMP_LEVEL if x<1 else 0 for x in ratio],
        "current squared range deficit": [x*x for x in deficit],
        "same-bar signed deviation from ATR mean plus hard compression": co["hard coil"],
    }
    for name,c in options.items():
        atr = a
        if name.startswith("same-bar"):
            atr = [x-1 for x in f["ATR ratio"]]
        raw = [sqrt((x*x+y*y+z*z)/3) for x,y,z in zip(c,atr,v)]
        for mode in ("state rises","raw or state rises"):
            state, passed = read_energy(t, raw, "WMA", mode)
            if name == "current range deficit" and mode == "state rises":
                continue  # Already in scores.csv.
            yield (name,mode), t.energy(state,passed)


def main():
    tracks = [Track(*spec) for spec in RUN_INFO]
    bank = [dict(definitions(t)) for t in tracks]
    dirs = []
    for t in tracks:
        d = dict(direction_series(t.column))
        dirs.append({BASE_D[0]: t.base_direction, **{
            name: t.direction(ema(d[name],SMOOTH))
            for name in ("Equal ROC percent, OBV vote, body / range",
                         "Equal ROC percent, OBV vote, close vote")
        }})
    base = [t.summary(t.eligible()) for t in tracks]
    rows = []
    with (HERE/"residual_scores.csv").open("w",newline="") as out:
        writer = csv.writer(out)
        writer.writerow(("RMS_compression_input","momentum","direction",
                         *(f"{t.label}_{field}" for t in tracks for field in FIELDS)))
        for k,d in product(bank[0],dirs[0]):
            scores = tuple(t.summary(t.eligible(energy=m[k],direction=dm[d]))
                           for t,m,dm in zip(tracks,bank,dirs))
            writer.writerow((*k,d,*scores[0],*scores[1]))
            rows.append((k,d,scores))
    print(f"{len(rows)} complete readings across both runs.")
    print("Best with fidelity constraints")
    for row in sorted(rows,key=lambda r: (sum(s[0] for s in r[2]),sum(s[5] for s in r[2])),reverse=True):
        if all(r[5] >= b[5] and r[6] >= b[6] and r[7] == b[7] for r,b in zip(row[2],base)):
            print(row)
    print("Promote both early misses")
    for row in rows:
        if row[2][0][6]>=3 and row[2][1][6]>=2:
            print(row)


if __name__ == "__main__":
    main()
