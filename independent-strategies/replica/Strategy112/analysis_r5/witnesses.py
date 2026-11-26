"""Score the published gate variants and print paired intervention witnesses."""
import csv
from collections import Counter
from pathlib import Path

from data import load
from study import lag, ratio, setup, signature, sma, wilder

OUT = Path(__file__).resolve().parent


def main():
    runs = load()
    inputs, profiles, labels = setup(runs)
    with (OUT / "standalone_scores.csv").open("w", newline="") as stream:
        log = csv.writer(stream)
        log.writerow(("frame","scope","reading","missed","extra","positives","negatives"))
        for frame, x in inputs.items():
            raw = runs[frame,"raw"]
            c_n, a_n, b_n, v_n, *_ = signature(raw)
            ranges = ratio(x.range, sma(x.range, c_n))
            av = sma(x.volume, v_n)
            volume = ratio(x.volume, av)
            pv = ratio(x.volume, lag(av))
            ar = sma(x.tr, a_n)
            atr = ratio(ar, sma(ar, b_n))
            au = wilder(x.tr, a_n)
            wt = ratio(au, sma(au,b_n))
            tests = {
                "volume > current SMA": [v > 1 for v in volume],
                "volume > prior SMA": [v > 1 for v in pv],
                "volume rising": [u > v for u,v in zip(x.volume,lag(x.volume))],
                "volume ratio rising": [u > v for u,v in zip(volume,lag(volume))],
                "ATR SMA > reference": [a > 1 for a in atr],
                "ATR Wilder > reference": [a > 1 for a in wt],
                "ATR SMA ratio rising": [u > v for u,v in zip(atr,lag(atr))],
                "current hard compression": [r < raw.p("CompressionThreshold") for r in ranges],
            }
            group = profiles[frame][signature(raw)]
            for level in sorted(group.positives):
                pos, neg = group.positives[level], group.negatives[level]
                for desc, a in tests.items():
                    log.writerow((frame, level, desc, sum(not a[i] for i in pos),
                                  sum(a[i] for i in neg), len(pos), len(neg)))
            print(frame)
            for name in ("raw_comp005","raw_comp0.6","raw_comp0.8","raw_comp1",
                         "raw_CompressionLookback20","raw_CompressionLookback100"):
                run = runs[frame,name]
                a, b = labels[raw.name], labels[run.name]
                comp = run.p("CompressionThreshold")
                means = ratio(x.range, sma(x.range,run.p("CompressionLookback")))
                transitions = Counter((a[i],b[i]) for i in a.keys() & b.keys() if a[i] != b[i])
                print(name, dict(transitions), "bar, base, changed, current and prior ratios, relative volume, ATR SMA and Wilder ratios")
                for i in sorted(a.keys() & b.keys()):
                    if a[i] == b[i]:
                        continue
                    vals = [means[i], means[i-1], min(means[i-9:i+1]), volume[i], volume[i-1],atr[i],wt[i]]
                    history = [j-i for j in range(i-20,i+1) if means[j] < comp]
                    print(i,int(a[i]),int(b[i]),*(round(v,4) for v in vals),"recent crossings",history)


if __name__ == "__main__":
    main()
