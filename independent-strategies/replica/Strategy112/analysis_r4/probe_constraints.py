"""Inspect observable signals at fills and absent signals when the oracle is flat."""
from data import load, RECORDS
from coordinates import build, baseline
from replay import opportunity_groups, available, entry_fill

def observed(run, side):
    if not available(run, run.warmup(), side):
        return set(), set()
    yes, no = set(), set()
    for gap, i, actual in opportunity_groups(run):
        no.update(j for j in gap if entry_fill(run, j, side) is not None)
        (yes if actual == side else no).add(i)
    return yes, no

def describe(values):
    a = sorted(values)
    return " ".join(f"{a[i]:.4g}" for i in (0, len(a)//10, len(a)//2, len(a)*9//10, -1))

def main():
    runs = load()
    for f in RECORDS:
        raw = runs[f, "raw"]
        bars = raw.history.bars
        features = build(bars[:max(raw.history.at[r.trades[-1].exit] for r in runs.values()
                                   if r.frame == f and r.trades)+1])
        m, s, d, ds = baseline(features)
        for v in ("raw", "raw_long", "raw_short", "raw_comp005", "raw_comp1",
                  "raw_mag001", "raw_dir001", "raw_smooth2", "raw_smooth10"):
            r = runs[f, v]
            yes = [(i, side) for _, i, side in opportunity_groups(r)]
            print(f, v, "first bars", yes[:5])
            for name in ("volume ratio", "prior volume ratio", "range ratio", "ATR ratio",
                         "ROC", "OBV gap", "body vote", "body / range", "bar location"):
                a = features[name]
                polarity = name in ("ROC", "OBV gap", "body vote", "body / range", "bar location")
                print(name, describe([a[i]*side if polarity else a[i] for i,side in yes]),
                      f"rising {sum(a[i]>a[i-1] for i,_ in yes)}/{len(yes)}")
            print("baseline m", describe([s[i] for i,_ in yes]), "direction",
                  describe([side*ds[i] for i,side in yes]))
        for side, side_variant in ((1,"raw_long"),(-1,"raw_short")):
            yr, nr = observed(raw, side)
            ys, ns = observed(runs[f,side_variant], side)
            print(f, side_variant, "same-side conflicts", len(yr & ns), len(ys & nr),
                  sorted(yr & ns)[:5], sorted(ys & nr)[:5])
        for v in ("raw_mag001", "raw_dir001", "raw_comp005", "raw_comp1"):
            for side in (1,-1):
                yr,nr = observed(raw, side)
                yv,nv = observed(runs[f,v], side)
                cmp = sorted(yr & nv)
                print(f, v, side, "raw positive variant negative", len(cmp), cmp[:10],
                      "variant positive raw negative", len(yv & nr), sorted(yv & nr)[:6])
        print(f, "first-window inputs")
        for i in sorted({j for v in ("raw", "raw_mag001", "raw_dir001", "raw_smooth2", "raw_smooth10")
                         for _, j, side in list(opportunity_groups(runs[f,v]))[:8]}):
            print(i, bars[i].time, *(round(features[n][i],3) for n in
                      ("range ratio","ATR ratio","volume ratio","prior volume ratio","ROC",
                       "OBV gap","body vote")), round(m[i],3),round(s[i],3),round(ds[i],3))

if __name__ == "__main__":
    main()
