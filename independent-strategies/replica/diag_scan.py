#!/usr/bin/env python3
"""Brute-force the relationship between oracle entry prices and the local 1-min series.

For shift delta in -150..150 minutes:
  ep == close_local(et + delta - 1)   (bar-close fill model with a clock/alignment shift)
Count exact (0.25) and near (1.25) matches. Also test ep == open_local(et+delta)
and ep == high/low of the local 1-min bar at et+delta-1 (extreme-fill models).
"""
import csv, datetime

HERE = "/mnt/data/ats-strategies/independent-strategies/replica"
MIN1 = HERE + "/NQ_1min.csv"
ORACLE = "/mnt/data/ats-strategies-backtests/2026-11-17/runs/doc_Strategy120a_LIC/trades.csv"

def parse_dt(s, frac=False):
    return datetime.datetime.strptime(s, "%Y-%m-%d %H:%M:%S.%f" if frac else "%Y-%m-%d %H:%M")

bars = {}
with open(MIN1) as f:
    r = csv.reader(f); next(r)
    for row in r:
        ts = parse_dt(row[0])
        bars[ts] = (float(row[1]), float(row[2]), float(row[3]), float(row[4]))
dmin, dmax = min(bars), max(bars)

rows = []
with open(ORACLE) as f:
    r = csv.reader(f); next(r)
    for row in r:
        et = parse_dt(row[6], True)
        if not (dmin <= et <= dmax + datetime.timedelta(hours=2)):
            continue
        rows.append((float(row[4]), et))
rows.sort(key=lambda t: t[1])
print(f"entries: {len(rows)}")

M = datetime.timedelta(minutes=1)
best = []
for d in range(-150, 151):
    shift = datetime.timedelta(minutes=d)
    n = hit_c = hit_o = hit_hl = hit_h = hit_l = 0
    for ep, et in rows:
        t2 = et + shift
        b = bars.get(t2 - M)
        if b is None:
            b2 = bars.get(t2)
        else:
            b2 = b
        if b is None:
            continue
        n += 1
        o, h, l, c = b
        if abs(ep - c) <= 0.25: hit_c += 1
        b3 = bars.get(t2)
        if b3 is not None and abs(ep - b3[0]) <= 0.25: hit_o += 1
        if l - 0.25 <= ep <= h + 0.25: hit_hl += 1
        if abs(ep - h) <= 0.25: hit_h += 1
        if abs(ep - l) <= 0.25: hit_l += 1
    best.append((d, n, hit_c, hit_o, hit_hl, hit_h, hit_l))

print("delta  n    close  open  in[lo,hi]  high  low   (min)")
for d, n, hit_c, hit_o, hit_hl, hit_h, hit_l in best:
    if n > 500 and (hit_c > 20 or hit_o > 20 or hit_hl > 200):
        print(f"{d:+4d} {n:5d} {hit_c:5d} {hit_o:5d} {hit_hl:6d} {hit_h:5d} {hit_l:5d}")
