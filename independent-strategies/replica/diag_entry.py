#!/usr/bin/env python3
"""Entry-microstructure diagnostic for the Strategy120a_LIC oracle.

Questions:
 1. Entry timestamps: distribution over the hour (confirm 10:00 / 19:00 / mid-session).
 2. Where does the oracle entry price sit relative to the LOCAL 1-min data around the
    entry moment?
    - prev close at et-1min  (entry-at-bar-close model, previous session analysis)
    - next 1-min bar open at et (if the fill is the next bar's open with slippage)
    - inside [low,high] of the local 1-min bar at et-1min  /  at et
    - inside [min low, max high] of the local 5-min window et-5..et
 3. Are entry prices exactly on the 0.25 tick grid, and how far from the nearest local
    level (prev close / next open) in ticks.
 4. The non-on-the-hour entries (should be a handful).
Output: diag_entry_results.txt
"""
import csv, datetime, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
MIN1 = os.path.join(HERE, "NQ_1min.csv")
ORACLE = "/mnt/data/ats-strategies-backtests/2026-11-17/runs/doc_Strategy120a_LIC/trades.csv"
OUT = os.path.join(HERE, "diag_entry_results.txt")

def parse_dt(s, frac=False):
    return datetime.datetime.strptime(s, "%Y-%m-%d %H:%M:%S.%f" if frac else "%Y-%m-%d %H:%M")

def load_1min(path):
    bars = {}
    with open(path) as f:
        r = csv.reader(f); next(r)
        for row in r:
            ts = parse_dt(row[0])
            bars[ts] = (float(row[1]), float(row[2]), float(row[3]), float(row[4]))
    return bars

def main():
    min1 = load_1min(MIN1)
    dmin, dmax = min(min1), max(min1)
    # fast neighbor lookup
    tss = sorted(min1)
    import bisect
    def near(ts):
        i = bisect.bisect_left(tss, ts)
        out = []
        for j in range(max(0, i - 3), min(len(tss), i + 3)):
            t = tss[j]
            o, h, l, c = min1[t]
            out.append((t, o, h, l, c))
        return out

    rows = []
    with open(ORACLE) as f:
        r = csv.reader(f); next(r)
        for row in r:
            et = parse_dt(row[6], True)
            if not (dmin <= et <= dmax + datetime.timedelta(hours=2)):
                continue
            rows.append({"ep": float(row[4]), "et": et, "xs": row[9]})
    rows.sort(key=lambda t: t["et"])
    print(f"oracle trades in local window: {len(rows)}")

    lines = []
    by_hour = {}
    for t in rows:
        by_hour[t["et"].hour] = by_hour.get(t["et"].hour, 0) + 1
    lines.append("entries by hour of day: " + "  ".join(f"{h:02d}:{c}" for h, c in sorted(by_hour.items())))
    offhour = [t for t in rows if t["et"].minute != 0]
    for t in offhour:
        lines.append(f"  off-hour entry: {t['et']} ep={t['ep']}")

    n = len(rows)
    prev_close = next_open = inbar = inwin = 0
    d_prev = []; d_next = []
    tick_ok = 0
    samples = []
    for t in rows:
        ep = t["ep"]
        if abs(ep / 0.25 - round(ep / 0.25)) < 1e-6:
            tick_ok += 1
        et = t["et"]
        tm = et - datetime.timedelta(minutes=1)
        nb = near(tm)
        bar_at_tm = None; bar_at_et = None
        for (x, o, h, l, c) in nb:
            if x == tm: bar_at_tm = (o, h, l, c)
            if x == et: bar_at_et = (o, h, l, c)
        if bar_at_tm is not None:
            o, h, l, c = bar_at_tm
            d_prev.append(ep - c)
            if ep == c: prev_close += 1
            if l - 0.5 <= ep <= h + 0.5: inbar += 1
        if bar_at_et is not None:
            o, h, l, c = bar_at_et
            d_next.append(ep - o)
            if ep == o: next_open += 1
        else:
            # et bar missing (e.g. session end 16:00); use prev close
            d_next.append(float("nan"))
        # 5-min window around et
        wins = []
        for mm in range(-5, 1):
            x = et + datetime.timedelta(minutes=mm)
            if x in min1:
                o, h, l, c = min1[x]
                wins.append((h, l))
        if wins:
            wmin = min(l for h, l in wins); wmax = max(h for h, l in wins)
            if wmin - 0.5 <= ep <= wmax + 0.5:
                inwin += 1
        else:
            wins = None
        if len(samples) < 12:
            c_pm = bar_at_tm[3] if bar_at_tm else float("nan")
            c_ne = bar_at_et[0] if bar_at_et else float("nan")
            samples.append(f"  {et} ep={ep} prevclose={c_pm}(d={ep-c_pm if bar_at_tm else float('nan'):.2f}) nextopen={c_ne}(d={ep-c_ne if bar_at_et else float('nan'):.2f})")

    def dist(name, ds):
        ds = [d for d in ds if not math.isnan(d)]
        ds.sort()
        m = len(ds)
        if m == 0:
            return f"{name}: none"
        def q(p): return ds[int(m * p)]
        return (f"{name}: n={m} exact-match handled separately  |d|<=0.5: {sum(1 for d in ds if abs(d)<=0.5)}  "
                f"|d|<=1.25: {sum(1 for d in ds if abs(d)<=1.25)}  |d|<=5: {sum(1 for d in ds if abs(d)<=5)}  "
                f"median={q(0.5):8.2f} p10={q(0.1):8.2f} p90={q(0.9):8.2f} min={ds[0]:9.2f} max={ds[-1]:9.2f}")

    lines.append(f"entry prices on 0.25 grid: {tick_ok}/{n}")
    lines.append(f"ep == local close(et-1min): {prev_close}/{n}   ep == local open(et): {next_open}/{n}")
    lines.append(f"ep inside local 1min bar [low-0.5, high+0.5] at et-1min: {inbar}/{n}")
    lines.append(f"ep inside local 5-min window around et: {inwin}/{n}")
    lines.append(dist("d_prev = ep - close(et-1min)", d_prev))
    lines.append(dist("d_next = ep - open(et)", d_next))
    lines.append("samples:")
    lines.extend(samples)
    print("\n".join(lines))
    with open(OUT, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"wrote {OUT}")

if __name__ == "__main__":
    main()
