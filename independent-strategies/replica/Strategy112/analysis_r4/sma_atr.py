"""Combine simple ATR with the fixed compression and clipped-volume readings."""
from itertools import product
from energy import evaluate, read_contexts
from data import load
from followup import add_references

def readings():
    return product(
        ("ratio deficit","threshold deficit","scaled deficit","flag"),
        ("SMA-ATR positive","SMA-ATR root","SMA-ATR clipped"),
        ("prior clipped","current clipped","prior bounded"),
        ("two volume votes","volume dominant","volume and ATR","volume half"),
        ("linear","RMS"),
    )

if __name__ == "__main__":
    frames = read_contexts(load())
    for x,_,run in frames.values():
        add_references(x,run)
    evaluate(frames,readings(),("EMA",),("smooth rise","either rise"),"sma_atr_scores.csv")
