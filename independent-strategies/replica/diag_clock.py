#!/usr/bin/env python3
"""Decisive clock/convention test for the Strategy120a_LIC oracle entry prices.

For each oracle entry (timestamp et, price ep, RUN clock unknown) scan lags L in
[-140, +140] min and check ep against the LOCAL 1-min CLOSE at (et - L).
Local file clock: CT (session 17:00->16:00 in-file).  Tolerances: 0.25 / 1.0 / 2.5.
The lag with the dominant exact/near count identifies the run clock (0=CT, 60=ET)
and the minute convention (0 = close of the 1-min bar ending exactly at the entry;
1 = the bar ending 1 min before, i.e. 'the previous minute').
"""
import csv, datetime

HERE = "/mnt/data/ats-strategies/.worktrees/120a/independent-strategies/replica"
MIN1 = HERE + "/NQ_1min.csv"
ORACLE = "/mnt/data/ats-strategies-backtests/2026-11-17/runs/doc_Strategy120a_LIC/trades.csv"

def parse_dt(s): return datetime.datetime.strptime(s, "%Y-%m-%d %H:%M")
def parse_ts(s): return datetime.datetime.strptime(s, "%Y-%m-%d %H:%M:%S.%f")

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
        et = parse_ts(row[6])
        if not (dmin <= et <= dmax + datetime.timedelta(hours=2)):
            continue
        rows.append((float(row[4]), et, row[9]))
rows.sort(key=lambda t: t[1])
print(f"entries: {len(rows)}")

# precompute per (lag, tol) counts
M = datetime.timedelta(minutes=1)
results = {}
for L in range(-140, 141):
    shift = M * L
    n = c025 = c10 = c25 = 0
    for ep, et, xs in rows:
        b = bars.get(et - shift)
        if b is None:
            continue
        n += 1
        d = abs(ep - b[3])
        if d <= 0.25: c025 += 1
        elif d <= 1.0: c10 += 1
        elif d <= 2.5: c25 += 1
    results[L] = (n, c025, c10, c25)

print("lag  n    <=0.25  <=1.0(cum)  <=2.5(cum)")
prev = 0
best = max(range(-140, 141), key=lambda L: results[L][2])
print(f"(best cumulative-<=1.0 lag = {best})")
for L in sorted(range(-140, 141), key=lambda L: -results[L][2])[:14]:
    n, a, b, c = results[L]
    print(f"{L:+4d} {n:5d} {a:6d} {b:10d} {c:10d}")
