"""Print candidate inputs for flat bars with known direction in the opening windows."""
from energy import read_contexts, transform
from data import load
from coordinates import ema, sma

def main():
    for frame,(x,labels,run) in read_contexts(load()).items():
        print(frame)
        groups = {k:dict(v) for k,v in labels.items()}
        headers = list(groups)
        print("groups", headers)
        a = transform(x,"ATR","current positive")
        v = transform(x,"volume","current positive")
        cv = transform(x,"volume","current clipped")
        va = [t+u for t,u in zip(a,v)]
        cvs, vs, sm = ema(cv,5), ema(v,5), ema(va,5)
        warm = run.warmup()
        for i in sorted({i for g in groups.values() for i in g if warm <= i <= warm+230}):
            flags = "".join("+" if g.get(i) else "-" if i in g else "." for g in groups.values())
            if "+" in flags or flags.count("-") >= 4:
                print(i, flags,
                      *(f"{z[i]:5.2f}" for z in (x["range ratio"],a,v,vs,cvs,sm)),
                      *(f"{z[i]-z[i-1]:+5.2f}" for z in (a, v, vs, cvs, sm)))

if __name__ == "__main__":
    main()
