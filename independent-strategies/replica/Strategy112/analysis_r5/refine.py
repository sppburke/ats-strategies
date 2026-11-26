"""Screen causal alternatives for normalization, smoothing, and energy momentum."""
import csv
from itertools import product
import sys

from readings import WEIGHTS
from screen import evaluate, ROUND4, FIELDS, OUT

SMOOTHERS = ("EMA","SMA","WMA","Wilder")
MOMENTUM = ("smooth rise","raw rise","either rise","both rise","smooth window rise",
            "level","cross","raw level smooth rise")


def best(name, count):
    with (OUT/name).open(newline="") as stream:
        data = list(csv.DictReader(stream))
    seen = set()
    for row in sorted(data,key=lambda r:int(r["total"])):
        reading = {field:row[field] for field in FIELDS}
        sig = tuple(reading[f] for f in FIELDS)
        if sig in seen:
            continue
        yield reading
        seen.add(sig)
        if len(seen) == count:
            break


def variant():
    refs = [(r["atr"],r["volume"],r["weights"]) for r in best("core_scores.csv",24)]
    refs += [("ratio half cap|current|SMA|SMA", "unit excess|current|SMA", w) for w in WEIGHTS]
    for (a,v,w),m,g in product(dict.fromkeys(refs),SMOOTHERS,MOMENTUM):
        yield dict(ROUND4,atr=a,volume=v,weights=w,smoother=m,gate=g)
    for avg,a,v,w in product(("SMA","EMA","Wilder"),
                   ("ratio","unit ratio","ratio half cap","unit excess","root excess"),
                   ("unit excess","half excess","double excess"),
                   ("compression .2 ATR .3","compression and volume","compression .3 ATR .2",
                    "compression half ATR","compression .2 ATR .2","R4","compression .4")):
        yield dict(ROUND4,atr=f"{a}|current|SMA|{avg}",volume=f"{v}|current|SMA",weights=w)
    for a,v,w,t in product(("ratio half cap","unit excess","root excess","double excess","unit ratio"),
                    ("unit excess","bounded excess","positive","half excess"),
                    ("compression and volume","compression .3 ATR .2","compression .2 ATR .3",
                     "compression .4","R4","equal"),("cap","RMS","root","volume boost","ATR volume interaction")):
        yield dict(ROUND4,atr=f"{a}|current|SMA|SMA",volume=f"{v}|current|SMA",weights=w,combine=t)


def interventions():
    leaders = list(best("refine_scores.csv",12)) + list(best("core_scores.csv",8)) + [ROUND4]
    for r,c,t in product(leaders,
                       ("flag","ratio deficit","scaled deficit","threshold deficit","root scaled deficit",
                        "root ratio deficit","zero"),("current","prior")):
        yield dict(r,compression=f"{c}|{t}|SMA")
    for r,a,v in product(leaders[:12],("current","prior"),("current","prior")):
        pa = r["atr"].split("|")
        pv = r["volume"].split("|")
        pa[1] = a
        pv[1] = v
        yield dict(r,atr="|".join(pa),volume="|".join(pv))


if __name__ == "__main__":
    if sys.argv[1] == "screen":
        evaluate(variant(),"core","refine_scores.csv")
    else:
        evaluate(interventions(),"all","intervention_scores.csv")
