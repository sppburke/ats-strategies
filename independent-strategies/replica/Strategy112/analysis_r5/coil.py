"""Test a separately scaled compression contribution and direct window links."""
from itertools import product

from screen import ROUND4, evaluate

COMPRESSIONS = ("flag","ratio deficit","scaled deficit","threshold deficit","root ratio deficit",
                "root scaled deficit")
COMP_WEIGHTS = ("volume half plus panel compression","half compression on .2/.5",
                "half compression on .3/.4","half compression on .3/.5",
                "panel compression on .2/.5","panel compression on .3/.4",
                "panel compression on .3/.5","half compression on R4","panel compression on R4",
                "maximum half","compression and volume","compression .3 ATR .2")


def forms():
    pattern = [
        dict(ROUND4,atr="ratio half cap|current|SMA|SMA"),
        dict(ROUND4,atr="half centered unclipped|current|SMA|SMA"),
        dict(ROUND4,atr="half centered unclipped|current|SMA|SMA:direct"),
        ROUND4,
    ]
    for r,w,c in product(pattern,COMP_WEIGHTS,COMPRESSIONS):
        yield dict(r,weights=w,compression=f"{c}|current|SMA")
    for r,w,c,kind in product(pattern[:3],COMP_WEIGHTS[::2],COMPRESSIONS[1::2],
                           ("cap","compression or ATR","compression or combined expansion")):
        yield dict(r,weights=w,compression=f"{c}|current|SMA",combine=kind)
    yield ROUND4


if __name__ == "__main__":
    evaluate(forms(),"all","coil_scores.csv")
