"""Read magnitude as a bounded norm or as energy scaled by compression and ATR."""
from itertools import product
from math import sqrt

import energy
from coordinates import divide, lag, sma
from data import load
from followup import add_references

TRANSFORMS = energy.TRANSFORMS
original = energy.combination

TRANSFORMS["root ratio"] = lambda x:sqrt(max(0.,x))
TRANSFORMS["ratio squared"] = lambda x:x*x
TRANSFORMS["relative root excess"] = lambda x:sqrt(max(0.,x-1))/sqrt(x) if x>0 else 0.


def combine(c0,a0,v0,weight,form):
    c,a,v = energy.WEIGHTS[weight]
    if form == "ATR scales volume":
        return [c*x + v*y*z for x,y,z in zip(c0,a0,v0)]
    if form == "compression and ATR scale volume":
        return [(1+c*x)*v*y*z for x,y,z in zip(c0,a0,v0)]
    if form == "combined cap":
        return [min(1., c*x+a*y+v*z) for x,y,z in zip(c0,a0,v0)]
    if form == "weighted Euclidean":
        return [sqrt((c*x)**2+(a*y)**2+(v*z)**2) for x,y,z in zip(c0,a0,v0)]
    if form == "ATR scales and adds to volume":
        return [c*x + v*y*z+a*max(0.,y-1) for x,y,z in zip(c0,a0,v0)]
    return original(c0,a0,v0,weight,form)


def combos():
    for c,a,v,w,f in product(("flag","ratio deficit","scaled deficit"),
                  ("current relative","prior relative","SMA-ATR relative","current root ratio","current ratio squared"),
                  ("prior clipped","current clipped","current bounded","prior bounded"),
                  ("volume dominant","two volume votes","0.3/0.2/0.5"),
                  ("ATR scales volume","compression and ATR scale volume","ATR scales and adds to volume")):
        yield c,a,v,w,f
    for c,a,v,w,f in product(("flag","ratio deficit","scaled deficit"),
                  ("current positive","prior positive","current root","SMA-ATR positive","SMA-ATR root"),
                  ("prior clipped","current clipped","current root","current positive"),
                  ("volume dominant","two volume votes","mean","volume half"),
                  ("weighted Euclidean","combined cap")):
        yield c,a,v,w,f


if __name__ == "__main__":
    energy.combination = combine
    contexts = energy.read_contexts(load())
    for f,_,run in contexts.values():
        add_references(f,run)
    energy.evaluate(contexts,combos(),("EMA",),("smooth rise","either rise","level"),
                    "interaction_scores.csv")
