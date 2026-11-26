"""Score fixed readings against deduplicated actionable raw decisions."""
import csv
from itertools import product
from pathlib import Path

from data import load
from readings import Features, WEIGHTS, GATES
from study import setup

OUT = Path(__file__).resolve().parent

ROUND4 = dict(compression="scaled deficit|current|SMA", atr="root excess|current|SMA|SMA",
              volume="unit excess|current|SMA", weights="R4", smoother="EMA",
              gate="smooth rise", combine="linear")
FIELDS = tuple(ROUND4)

# Screen the default window profile and the near-zero compression probe first.
# All the other window profiles are scored in the follow-up.
SCREEN_COMP = ("zero", "flag", "ratio deficit", "scaled deficit", "threshold deficit")
SCREEN_ATR = ("positive", "unit excess", "root excess", "signed", "bounded excess",
              "root ratio excess", "ratio half cap", "double excess", "flag")
SCREEN_VOLUME = ("positive", "unit excess", "half excess", "double excess",
                 "bounded excess", "unit root excess", "log excess", "signed unit")
SCREEN_WEIGHTS = ("R4", "April order", "compression and volume", "compression and ATR",
                  "compression .4", "compression half volume", "compression half ATR",
                  "compression .3 ATR .2", "compression .2 ATR .3", "compression .2 ATR .4",
                  "compression .1 ATR .4", "compression .1 ATR .5", "equal")


def core():
    yield ROUND4
    for c,a,v,w in product(SCREEN_COMP,SCREEN_ATR,SCREEN_VOLUME,SCREEN_WEIGHTS):
        # Current compression is rare in this pass. The separate intervention
        # pass uses the full set of compression terms and altered thresholds.
        if c != "zero" and (a not in ("positive","root excess","unit excess") or
                            v not in ("unit excess","positive","bounded excess")):
            continue
        yield dict(ROUND4, compression=f"{c}|current|SMA", atr=f"{a}|current|SMA|SMA",
                   volume=f"{v}|current|SMA",weights=w)
    for a,v,avg,w in product(("positive","root excess","unit excess"),
                ("positive","unit excess","bounded excess"),("EMA","Wilder"),
                SCREEN_WEIGHTS):
        yield dict(ROUND4, atr=f"{a}|current|SMA|{avg}",
                   volume=f"{v}|current|SMA",weights=w)


def labels_for(frames, profiles, mode):
    output = []
    for frame, by_key in profiles.items():
        for key, p in by_key.items():
            if mode == "core" and not any(r.variant in ("raw","raw_comp005") for r in p.runs):
                continue
            point = []
            for level in sorted(p.positives.keys() | p.negatives.keys()):
                point.append((level,tuple(sorted(p.positives[level])),
                              tuple(sorted(p.negatives[level]))))
            output.append((frame,key,frames[frame],point,p.runs[0].warmup()))
    return output


def violations(reading, cases):
    scores = [0,0,0,0,0,0,0,0]
    gate = reading["gate"]
    gate_fn = GATES.get(gate)
    for frame,key,features,points,ready in cases:
        raw, smooth = features.prepare(key,reading)
        n = key[7]
        offset = 0 if frame == "S90" else 4
        for level,pos,neg in points:
            miss = extra = 0
            if gate == "smooth rise":
                miss = sum(smooth[i] <= level or smooth[i] <= smooth[i-1] for i in pos)
                extra = sum(smooth[i] > level and smooth[i] > smooth[i-1] for i in neg)
            elif gate == "smooth rise from ready":
                miss = sum(smooth[i] <= level or (i > ready and smooth[i] <= smooth[i-1]) for i in pos)
                extra = sum(smooth[i] > level and (i == ready or smooth[i] > smooth[i-1]) for i in neg)
            elif gate == "cross":
                miss = sum(smooth[i] <= level or smooth[i-1] > level for i in pos)
                extra = sum(smooth[i] > level >= smooth[i-1] for i in neg)
            elif gate == "raw level smooth rise":
                miss = sum(raw[i] <= level or smooth[i] <= smooth[i-1] for i in pos)
                extra = sum(raw[i] > level and smooth[i] > smooth[i-1] for i in neg)
            else:
                miss = sum(smooth[i] <= level or not gate_fn(smooth,raw,i,n) for i in pos)
                extra = sum(smooth[i] > level and gate_fn(smooth,raw,i,n) for i in neg)
            scores[offset] += miss
            scores[offset+1] += extra
            if level == 0.5:
                scores[offset+2] += miss
                scores[offset+3] += extra
    return scores


def evaluate(readings, mode, name):
    runs = load()
    x, profiles, _ = setup(runs)
    frames = {f:Features(v) for f,v in x.items()}
    cases = labels_for(frames, profiles, mode)
    with (OUT/name).open("w",newline="") as stream:
        log = csv.writer(stream)
        log.writerow((*FIELDS,"S90 misses","S90 extras","S90 0.5 misses","S90 0.5 extras",
                      "M2 misses","M2 extras","M2 0.5 misses","M2 0.5 extras","total"))
        for reading in dict.fromkeys(tuple(r[f] for f in FIELDS) for r in readings):
            result = violations(dict(zip(FIELDS,reading)),cases)
            total = sum(result[k] for k in (0,1,4,5))
            log.writerow((*reading,*result,total))


if __name__ == "__main__":
    evaluate(core(),"core","core_scores.csv")
