"""Additional ratio offsets, smoothing initialization, and the component roles."""
from itertools import product
import sys

from refine import best
from screen import evaluate, ROUND4

SCALES = ("ratio half cap", "half centered", "half centered unclipped", "half to double",
          "unit centered", "ratio", "unit ratio", "fraction", "ATR quiet inverse")
WEIGHTS = ("compression and volume","compression .3 ATR .2","compression .2 ATR .3",
           "compression .2 ATR .4","compression .1 ATR .4","compression .4 ATR .4",
           "compression .4","April order","compression half ATR","compression .3 ATR .5",
           "equal","R4")
VOLUME = ("unit excess","half excess","double excess","positive",
          "unit root excess","bounded excess","ratio half cap")
ATR_MODES = (("current","SMA","SMA"), ("current","SMA","Wilder"),
             ("current","SMA","EMA"), ("prior","SMA","SMA"),
             ("current","EMA","SMA"), ("current","EMA","Wilder"))


def ratio_readings():
    for a,v,w in product(SCALES,VOLUME,WEIGHTS):
        yield dict(ROUND4,atr=f"{a}|current|SMA|SMA",volume=f"{v}|current|SMA",weights=w)
    for a,v,w,(before,avg,short) in product(
            ("ratio half cap","half centered","half to double","unit centered","positive","double excess"),
            ("unit excess","half excess","double excess"),
            WEIGHTS[:6],ATR_MODES[1:]):
        yield dict(ROUND4,atr=f"{a}|{before}|{avg}|{short}",volume=f"{v}|current|SMA",weights=w)


def roles():
    selected = list(best("intervention_scores.csv", 20)) + list(best("offset_scores.csv", 20))
    for r, v, t in product(selected,("SMA","EMA","Wilder"),("current","prior")):
        volume = f"{r['volume'].split('|')[0]}|{t}|{v}"
        yield dict(r,volume=volume)
    for r, c, a in product(selected,
                    ("flag","ratio deficit","scaled deficit","threshold deficit","flag with soft deficit"),
                    ("SMA","EMA")):
        yield dict(r,compression=f"{c}|current|{a}")
    for r, mode in product(selected[:20],
          ("EMA@ready","EMA@lookback","EMA@ready-zero","EMA@lookback-zero","EMA")):
        yield dict(r,smoother=mode)


if __name__ == "__main__":
    if sys.argv[1] == "offset":
        evaluate(ratio_readings(),"core","offset_scores.csv")
    else:
        evaluate(roles(),"all","roles_scores.csv")
