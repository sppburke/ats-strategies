"""Evaluate fixed volume clipping, component transforms, and series startup."""
from itertools import product
from energy import evaluate, read_contexts, WEIGHTS, TRANSFORMS
from data import load

WEIGHTS.update({
    "two volume votes": (1/6,1/6,2/3),
    "two volume votes and ATR": (0,1/3,2/3),
    "two volume votes and compression": (1/3,0,2/3),
    "volume four ATR one": (0,1/5,4/5),
    "quarter volume penalty": (0.05,0.2,0.75),
})
TRANSFORMS.update({
    "half clamped excess": lambda x:min(1.,max(0.,x-1)/2),
    "double clamped excess": lambda x:min(1.,2*max(0.,x-1)),
    "uncentered capped": lambda x:min(1.,x),
    "signed clipped": lambda x:max(-1.,min(1.,x-1)),
})

def combos():
    for c,a,v,w,form in product(
            ("zero","ratio deficit","scaled deficit","flag","threshold deficit"),
            ("prior positive","current positive","current clipped","current root"),
            ("prior clipped","current clipped","current half clamped excess","prior half clamped excess",
             "current double clamped excess","prior double clamped excess","current bounded",
             "prior bounded","prior signed clipped"),
            ("volume dominant","two volume votes","two volume votes and ATR","volume four ATR one",
             "quarter volume penalty","sum"), ("linear","RMS")):
        if form == "RMS" and v.endswith("signed clipped"):
            continue
        yield c,a,v,w,form

if __name__ == "__main__":
    evaluate(read_contexts(load()),combos(),("EMA","WMA"),
             ("smooth rise","either rise","up over window","level"),"clipping_scores.csv")
