"""Evaluate fixed vector norms and standardized or saturating coordinates."""
from itertools import product
import sys

from refine import best
from screen import ROUND4, evaluate

AVERAGE = ("SMA","Wilder")
C = ("scaled deficit","ratio deficit","flag")
A = ("positive","root excess","half centered unclipped","ratio half cap")
V = ("unit excess","positive","half excess","tanh excess")
WG = ("equal","compression .3 ATR .2","compression and volume","volume half","sum")


def core():
    for a,v,w,norm in product(A,V,WG,("RMS","capped RMS","norm of weighted")):
        yield dict(ROUND4,atr=f"{a}|current|SMA|SMA",
                   volume=f"{v}|current|SMA",weights=w,combine=norm)
    for a,v,w,ta,tv in product(A,("unit excess","half excess","tanh excess"),
                  WG[:-1],("current","SMA z"),("current","SMA z")):
        yield dict(ROUND4,atr=f"{a}|{ta}|SMA|SMA",volume=f"{v}|{tv}|SMA",weights=w)


def full():
    for r,c,inner in product(best("geometry_core_scores.csv",12),C,AVERAGE):
        atr = r["atr"].rsplit("|",1)[0] + "|" + inner
        yield dict(r,compression=f"{c}|current|SMA",atr=atr)


if __name__ == "__main__":
    if sys.argv[1] == "core":
        evaluate(core(),"core","geometry_core_scores.csv")
    else:
        evaluate(full(),"all","geometry_full_scores.csv")
