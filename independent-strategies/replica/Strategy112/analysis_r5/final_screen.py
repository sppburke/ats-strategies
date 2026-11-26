"""Check centered and half-share readings plus the initial momentum state."""
from itertools import product

from refine import best
from screen import ROUND4, evaluate


def core():
    leader = list(best("offset_scores.csv", 12)) + list(best("special_core_scores.csv", 12))
    for r,g,m in product(leader,("smooth rise","smooth rise from ready"),
                      ("EMA","EMA@ready","EMA@ready-zero","EMA@lookback","WMA","SMA","Wilder")):
        yield dict(r,gate=g,smoother=m)
    for a,v,w,inner in product(
            ("half centered", "half centered unclipped", "half to double", "ratio half cap",
             "uncapped half ratio", "unit excess plus half", "root excess", "quiet ATR as half excess"),
            ("unit excess", "half centered", "double excess"),
            ("volume half","ATR half","compression half"),("SMA","Wilder","SMA:direct")):
        yield dict(ROUND4,atr=f"{a}|current|SMA|{inner}",volume=f"{v}|current|SMA",weights=w)


def full():
    leaders = list(best("final_core_scores.csv",16))
    for r,c in product(leaders,("flag","ratio deficit","scaled deficit","threshold deficit","root scaled deficit")):
        yield dict(r,compression=f"{c}|current|SMA")


if __name__ == "__main__":
    import sys
    if sys.argv[1] == "core":
        evaluate(core(),"core","final_core_scores.csv")
    else:
        evaluate(full(),"all","final_full_scores.csv")
