#!/usr/bin/env python3
"""Decisive: correct 60-min bar construction (1-min file is labeled by END time,
first bar 17:01) + resolve which bar the build's ATR / entry price come from.

A 1-min bar labeled T belongs to the 60-min bar that CLOSES at the next on-the-hour
time at/after T:  close(T) = T if T.minute==0 else (T with minute 0) + 1h.
  label 17:01 -> closes 18:00 ; label 09:01..09:59 and 10:00 -> closes 10:00.
So the 60-min bar "09:00-10:00" (closes 10:00) = 1-min labels 09:01..09:59,10:00.

For each oracle trade (entry timestamp et):
  entry bar  = the 60-min bar that CLOSES at et  (bar close == entry time)
  prev bar   = the 60-min bar that closes 1h before
  implied ATR= (xp-ep)/1.5 (target) or (ep-xp)/4.0 (stop)
Compare implied ATR vs local Wilder ATR(14, gap TR) at {entry bar, prev bar, 2 before}
and entry price vs the close of {entry bar, prev bar}. The offset with median ratio
~1.0 / smallest price error is the build's actual reference.
"""
import csv, datetime, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
MIN1 = os.path.join(HERE, "NQ_1min.csv")
ORACLE = "/mnt/data/ats-strategies-backtests/2026-11-17/runs/doc_Strategy120a_LIC/trades.csv"
OUT = os.path.join(HERE, "diag_atr4_results.txt")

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

def close_of_60(label):
    if label.minute == 0:
        return label
    return label.replace(minute=0) + datetime.timedelta(hours=1)

def build_60min_endlabeled(min1):
    buckets = {}
    order = []
    for t in sorted(min1):
        o, h, l, c = min1[t]
        key = close_of_60(t)
        if key not in buckets:
            buckets[key] = [o, h, l, c]; order.append(key)
        else:
            b = buckets[key]
            b[1] = max(b[1], h); b[2] = min(b[2], l); b[3] = c
    out = []
    for key in order:
        o, h, l, c = buckets[key]
        out.append((key, o, h, l, c))   # labeled by CLOSE time
    return out

def wilder_atr(bars, period=14):
    n = len(bars)
    trs = []
    for i, (k, o, h, l, c) in enumerate(bars):
        if i == 0:
            trs.append(h - l)
        else:
            pc = bars[i - 1][4]
            trs.append(max(h - l, abs(h - pc), abs(l - pc)))
    out = [float("nan")] * n
    if n <= period:
        return out
    out[period] = sum(trs[1:period + 1]) / period
    for j in range(period + 1, n):
        out[j] = (out[j - 1] * (period - 1) + trs[j]) / period
    return out

def med(v):
    v = sorted(x for x in v if x == x and x > 0)
    return v[len(v) // 2] if v else float("nan")

def main():
    print("loading ...", flush=True)
    min1 = load_1min(MIN1)
    dmin, dmax = min(min1), max(min1)
    bars = build_60min_endlabeled(min1)
    n = len(bars)
    close_idx = {b[0]: i for i, b in enumerate(bars)}
    atr = wilder_atr(bars, 14)
    print(f"60-min bars: {n}  ({bars[0][0]} close .. {bars[-1][0]} close)")

    rows = []
    with open(ORACLE) as f:
        r = csv.reader(f); next(r)
        for row in r:
            et = parse_dt(row[6], True)
            if not (dmin <= et <= dmax + datetime.timedelta(hours=2)):
                continue
            rows.append({"ep": float(row[4]), "xp": float(row[5]), "et": et, "xs": row[9]})
    rows.sort(key=lambda t: t["et"])
    print(f"oracle trades in local window: {len(rows)}")

    lines = []
    # offsets relative to the bar that CLOSES at et: 0=entry bar, 1=prev, 2, 3
    for off in (0, 1, 2, 3):
        ratios = []; perr = []
        for t in rows:
            i = close_idx.get(t["et"])
            if i is None or i - off < 14:
                continue
            v = atr[i - off]
            if v != v or v <= 0:
                continue
            if t["xs"] == "Profit target":
                imp = (t["xp"] - t["ep"]) / 1.5
            elif t["xs"] == "Stop loss":
                imp = (t["ep"] - t["xp"]) / 4.0
            else:
                continue
            if imp <= 0:
                continue
            ratios.append(imp / v)
            # entry price vs the close of the bar at this offset
            perr.append(t["ep"] - bars[i - off][4])
        m = len(ratios)
        rmed = med(ratios); rp10 = sorted(x for x in ratios if x > 0); rp10 = rp10[len(rp10) // 10] if rp10 else float("nan")
        rp90 = rp10 if False else (sorted(ratios)[9 * m // 10] if m else float("nan"))
        ae = [abs(x) for x in perr]
        aem = med(ae)
        within5 = sum(1 for x in ae if x <= 5) / len(ae) if ae else 0
        within0 = sum(1 for x in ae if x <= 0.25) / len(ae) if ae else 0
        lines.append(f"ATR bar = entry bar {off} earlier: n={m:4d}  implied/local med={rmed:6.3f} "
                     f"p10={rp10:6.3f} p90={rp90:6.3f}   entryprice err med={aem:6.2f} "
                     f"|err|<=0.25: {within0:5.1%}  <=5: {within5:5.1%}")

    # per-year medians at off=1 (best so far) and off=0
    lines.append("")
    for off in (0, 1):
        by_y = {}
        for t in rows:
            i = close_idx.get(t["et"])
            if i is None or i - off < 14:
                continue
            v = atr[i - off]
            if v != v or v <= 0:
                continue
            if t["xs"] == "Profit target":
                imp = (t["xp"] - t["ep"]) / 1.5
            elif t["xs"] == "Stop loss":
                imp = (t["ep"] - t["xp"]) / 4.0
            else:
                continue
            if imp <= 0:
                continue
            by_y.setdefault(t["et"].year, []).append(imp / v)
        lines.append(f"year  (ATR bar {off} earlier) implied/local median ratio:")
        for y in sorted(by_y):
            lines.append(f"  {y}:  {med(by_y[y]):6.3f}   (n={len(by_y[y])})")
        lines.append("")

    with open(OUT, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"wrote {OUT}")

if __name__ == "__main__":
    main()
