"""Test whether the remaining discrepancies are in normalization or warm-up."""
from itertools import product
from math import tanh

from coordinates import lag, divide, sma, wma, ema, wilder
from energy import evaluate, read_contexts, WEIGHTS, TRANSFORMS
from data import load
import targeted  # register the same fixed clipping readings


TRANSFORMS.update({
    "tanh": lambda x:tanh(max(0.,x-1)),
    "symmetric": lambda x:max(0.,(x-1)/(x+1)),
    "compressed clipped": lambda x:min(1.,max(0.,x-1)*0.5),
})


def add_references(x, r):
    vol = x["volume"]
    volumes = {
        "ema": ema(vol,r.p("VolumeLookback")),
        "prior-ema": lag(ema(vol,r.p("VolumeLookback"))),
        "wma": wma(vol,r.p("VolumeLookback")),
        "prior-wma": lag(wma(vol,r.p("VolumeLookback"))),
    }
    x.update({name+" volume ratio":divide(vol, avg) for name,avg in volumes.items()})
    bars = r.history.bars[:len(vol)]
    prior = lag([b.close for b in bars])
    tr = [max(b.high-b.low,abs(b.high-p),abs(b.low-p)) for b,p in zip(bars,prior)]
    n, avg = r.p("ATRLookback"),r.p("ATRAvgLookback")
    for name, feature in (("SMA-ATR",sma(tr,n)),("EMA-ATR",ema(tr,n)),
                          ("Wilder-range",wilder(x["range"],n)),("true-range",tr)):
        x[name+" ATR ratio"] = divide(feature,sma(feature,avg))
    x["EMA-ref ATR ratio"] = divide(x["atr"],ema(x["atr"],avg))
    return x


CORE = (
    ("ratio deficit","prior positive","prior clipped","two volume votes and ATR","linear"),
    ("scaled deficit","current positive","current clipped","volume dominant","linear"),
    ("ratio deficit","current root","current clipped","volume dominant","linear"),
    ("scaled deficit","prior positive","current clipped","volume half","RMS"),
    ("ratio deficit","prior positive","prior clipped","volume half","RMS"),
    ("flag","prior positive","prior positive","mean","RMS"),
    ("scaled deficit","current positive","prior clipped","two volume votes","linear"),
)

def formulas():
    for c,a,v,w,form in CORE:
        for new_atr in ("current positive","prior positive","current root","SMA-ATR positive",
                        "EMA-ATR positive","Wilder-range positive","true-range positive","EMA-ref positive"):
            yield c,new_atr,v,w,form
        for reference, scale in product(("current","prior","ema","prior-ema","wma","prior-wma"),
                                        ("clipped","positive","signed","tanh","symmetric")):
            if form != "RMS" or scale != "signed":
                yield c,a,f"{reference} {scale}",w,form

if __name__ == "__main__":
    contexts = read_contexts(load())
    for x, _, r in contexts.values():
        add_references(x,r)
    evaluate(contexts, formulas(),("EMA","WMA"),("smooth rise","either rise","level"),
             "normalization_scores.csv")
    evaluate(contexts, CORE,("EMA","WMA","SMA"),("smooth rise","either rise","level"),
             "startup_scores.csv",("zero","eligible","coordinate lookback"))
