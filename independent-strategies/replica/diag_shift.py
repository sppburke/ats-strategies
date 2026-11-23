#!/usr/bin/env python3
"""Which local 1-min level does each oracle entry price actually sit on?

For every oracle entry in the local window, test candidate local levels:
  L0: close(et-1min)      run and local on the same clock, entry at bar close
  L1: open(et)            same clock, entry at next bar open
  L2: close(et-71min)     run clock 1h AHEAD of local file (EST vs CT): run 10:00 = local 09:00
  L3: close(et+59min)     run clock 1h BEHIND local file (CT vs EST): run 10:00 = local 11:00
  L4: close(et-131min)    2h ahead
  L5: close(et+119min)    2h behind
Report per candidate: how many entries fall within 0/1/5/25 points of the level.
Also dump full local tape for 3 example days so the relationship is visible.
"""
import csv, datetime, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
MIN1 = os.path.join(HERE, "NQ_1min.csv")
ORACLE = "/mnt/data/ats-strategies-backtests/2026-11-17/runs/doc_Strategy120a_LIC/trades.csv"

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
    rows = []
    with open(ORACLE) as f:
        r = csv.reader(f); next(r)
        for row in r:
            et = parse_dt(row[6], True)
            if not (dmin <= et <= dmax + datetime.timedelta(hours=2)):
                continue
            rows.append({"ep": float(row[4]), "et": et, "xs": row[9]})
    rows.sort(key=lambda t: t["et"])
    print(f"entries: {len(rows)}")

    cands = {
        "L0 close(et-1m) same clock":  -1,
        "L1 open(et)      same clock": None,
        "L2 close(et-71m) run+1h":     -71,
        "L3 close(et+59m) run-1h":      59,
        "L4 close(et-131m) run+2h":   -131,
        "L5 close(et+119m) run-2h":    119,
    }
    stats = {k: [0, 0, 0, 0, 0] for k in cands}  # n, |d|<=0.25, <=1.25, <=5, <=25
    for t in rows:
        et = t["et"]
        for k, off in cands.items():
            if off is None:
                lev = min1.get(et)
                lev = lev[0] if lev else None
            else:
                b = min1.get(et + datetime.timedelta(minutes=off))
                lev = b[3] if b else None
            if lev is None:
                continue
            d = t["ep"] - lev
            s = stats[k]
            s[0] += 1
            a = abs(d)
            if a <= 0.25: s[1] += 1
            if a <= 1.25: s[2] += 1
            if a <= 5.0:  s[3] += 1
            if a <= 25.0: s[4] += 1
    for k in cands:
        s = stats[k]
        n = s[0] or 1
        print(f"{k:32s} n={s[0]:5d}  |d|<=0.25: {s[1]:5d} ({s[1]/n:5.1%})  "
              f"<=1.25: {s[2]:5d} ({s[2]/n:5.1%})  <=5: {s[3]:5d} ({s[3]/n:5.1%})  <=25: {s[4]:5d} ({s[4]/n:5.1%})")

    # tape dumps for three example days (local 07:00-12:30)
    for day in ("2022-12-13", "2024-06-05", "2025-09-15"):
        print(f"\n--- local tape {day} ---")
        for t in rows:
            if t["et"].strftime("%Y-%m-%d") == day and t["et"].hour == 10:
                print(f"  oracle entry {t['et']} ep={t['ep']}")
        d = datetime.date.fromisoformat(day)
        for hh in range(7, 13):
            for mm in (59,) if hh < 12 else (0, 59):
                ts = datetime.datetime.combine(d, datetime.time(hh, mm))
                if ts in min1:
                    o, h, l, c = min1[ts]
                    tag = " <-- 09:59" if (hh, mm) == (9, 59) else (" <-- 10:00" if (hh, mm) == (10, 0) else "")
                    if (hh, mm) in ((9, 59), (10, 0), (10, 59), (11, 59), (7, 59), (8, 59)) or tag:
                        print(f"  {hh:02d}:{mm:02d} o={o} h={h} l={l} c={c}{tag}")
                elif (hh, mm) == (10, 59):
                    pass

if __name__ == "__main__":
    main()
