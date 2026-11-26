"""Check direct ATR baselines and nonlinear combinations at fixed scales."""
from itertools import product

from refine import best
from screen import evaluate, ROUND4

AR = ("half centered","half centered unclipped","ratio half cap","positive","unit excess","root excess")
VOL = ("unit excess","half excess","double excess","unit root excess","half centered","half to double")
WG = ("compression and volume","compression .3 ATR .2","compression .2 ATR .3",
      "compression .4","April order","R4")
C = "scaled deficit|current|SMA"


def readings():
    for a,v,w,mode in product(AR,VOL[:4],WG,("SMA:range","SMA:direct","Wilder:direct")):
        yield dict(ROUND4,atr=f"{a}|current|SMA|{mode}",volume=f"{v}|current|SMA",weights=w)
    for a,v,w,kind in product(
            ("ratio","ratio half cap","half centered","unit excess","root excess"),
            VOL[:3],WG,("ATR volume interaction","ATR level times volume",
                        "vol and ATR boost","coil boost")):
        yield dict(ROUND4,atr=f"{a}|current|SMA|SMA",
                   volume=f"{v}|current|SMA",weights=w,combine=kind)
    for a,v,w,mode in product(AR,VOL[-2:],WG,("SMA","Wilder")):
        yield dict(ROUND4,atr=f"{a}|current|SMA|{mode}",volume=f"{v}|current|SMA",weights=w)


def followup():
    leaders = list(best("special_core_scores.csv",14))
    for r,c in product(leaders, ("flag","ratio deficit","scaled deficit","threshold deficit")):
        yield dict(r,compression=f"{c}|current|SMA")
    for r in leaders:
        yield dict(r,smoother="EMA@ready")


if __name__ == "__main__":
    import sys
    if sys.argv[1] == "core":
        evaluate(readings(),"core","special_core_scores.csv")
    else:
        evaluate(followup(),"all","special_scores.csv")
