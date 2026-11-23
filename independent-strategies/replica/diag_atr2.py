#!/usr/bin/env python3
"""Corrected ATR-scale test + entry census for the Strategy120a_LIC oracle.

Key correction vs diag_atr.py: the run clock is ET (data file is CT), so a run entry at
H:00 lands on the local bar that closes at H-1:00 (delta -59). The ATR the build used at
entry is the ATR of its 60-min bar closed at run H:00 = the local bar closed at H-1:00
(i.e. START H-2:00 ... no: local bar START = (H-1)h-1h = H-2:00, closing at H-1:00).
So for a run-10:00 entry the entry bar in local coordinates is the bar with START 08:00
(closes 09:00 local). diag_atr used START 09:00 (closes 10:00) - one bar late.

Tests:
  A. per-trade implied ATR (target: (xp-ep)/1.5; stop: (ep-xp)/4) vs local ATR variants
     at the CORRECT bar (start H-2:00) and at 1..3 bars before it.
  B. entry census: entries per session day in the local window; entry-bar distribution;
     per-year counts.
  C. sanity: how many session days in the local window had NO oracle entry.
"""
import csv, datetime, math, os

HERE = "/mnt/data/ats-strategies/independent-strategies/replica"
MIN1 = HERE + "/NQ_1min.csv"
ORACLE = "/mnt/data/ats-strategies-backtests/2026-11-17/runs/doc_Strategy120a_LIC/trades.csv"
OUT = HERE + "/diag_atr2_results.txt"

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

def build_60min(min1):
    buckets = {}
    for m, (o, h, l, c) in min1.items():
        if m.minute != 0 or m.hour == 16:
            continue
        b = buckets.get(m)
        if b is None:
            buckets[m] = [o, h, l, c]
        else:
            b[1] = max(b[1], h); b[2] = min(b[2], l); b[3] = c
    return [(s, *buckets[s]) for s in sorted(buckets)]

def session_day_of_start(s):
    return s.date() + datetime.timedelta(days=1) if s.hour >= 17 else s.date()

def atr_series(trs, period, kind):
    n = len(trs)
    out = [float("nan")] * n
    if kind == "wilder":
        if n <= period:
            return out
        out[period] = sum(trs[1:period + 1]) / period
        for j in range(period + 1, n):
            out[j] = (out[j - 1] * (period - 1) + trs[j]) / period
    else:
        for j in range(period - 1, n):
            w = trs[j - period + 1: j + 1]
            if all(x == x for x in w):  # no NaN (all finite by construction)
                out[j] = sum(w) / period
    return out

def main():
    print("loading ...", flush=True)
    min1 = load_1min(MIN1)
    dmin, dmax = min(min1), max(min1)
    bars = build_60min(min1)
    starts = [b[0] for b in bars]
    i60 = {s: i for i, s in enumerate(starts)}
    trs = []
    for i, (s, o, h, l, c) in enumerate(bars):
        if i == 0:
            trs.append(h - l)
        else:
            pc = bars[i - 1][4]
            trs.append(max(h - l, abs(h - pc), abs(l - pc)))
    var = {
        "W14": atr_series(trs, 14, "wilder"),
        "S14": atr_series(trs, 14, "sma"),
        "S14_5bars_ago": None,  # handled below by offset
        "W7":  atr_series(trs, 7, "wilder"),
        "W28": atr_series(trs, 28, "wilder"),
    }
    var["W14@1ago"] = var["W14"]  # offset applied at use time
    var["W14@2ago"] = var["W14"]
    var["W14@3ago"] = var["W14"]
    var["W14@4ago"] = var["W14"]
    OFFSETS = {"W14": 0, "S14": 0, "W7": 0, "W28": 0,
               "W14@1ago": 1, "W14@2ago": 2, "W14@3ago": 3, "W14@4ago": 4}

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

    # entry bar in local coords: run H:00 entry -> local bar START (H-2):00
    def entry_idx(t, off):
        et = t["et"]
        st = datetime.datetime.combine(et.date(), datetime.time((et.hour - 2) % 24, 0))
        if et.hour <= 2:  # run 19:00 entry -> local 17:00 start (same calendar day)
            st = datetime.datetime.combine(et.date(), datetime.time(17, 0)) if et.hour == 19 else st
        # for hour 19: (19-2)=17 same day. For hour 0/1 impossible (entries 10..20 only).
        return i60.get(st) if st else None

    # --- A: scale tests ---
    lines = []
    for k in ("W14", "S14", "W7", "W28", "W14@1ago", "W14@2ago", "W14@3ago", "W14@4ago"):
        pairs = []
        for t in rows:
            if t["xs"] == "Profit target":
                implied = (t["xp"] - t["ep"]) / 1.5
            elif t["xs"] == "Stop loss":
                implied = (t["ep"] - t["xp"]) / 4.0
            else:
                continue
            if not implied or implied != implied or implied <= 0:
                continue
            i = entry_idx(t, OFFSETS[k])
            if i is None:
                continue
            j = i - OFFSETS[k]
            v = var[k.split("@")[0]][j]
            if v != v or v <= 0:
                continue
            pairs.append((implied, v))
        n = len(pairs)
        if n == 0:
            lines.append(f"{k:10s}: no pairs")
            continue
        a = [p[0] for p in pairs]; b = [p[1] for p in pairs]
        ma, mb = sum(a) / n, sum(b) / n
        sa = math.sqrt(sum((x - ma) ** 2 for x in a)); sb = math.sqrt(sum((y - mb) ** 2 for y in b))
        cov = sum((x - ma) * (y - mb) for x, y in pairs)
        corr = cov / (sa * sb)
        scale = sum(x * y for x, y in pairs) / sum(y * y for y in b)
        rs = sorted(x / y for x, y in pairs)
        med = rs[n // 2]
        p10, p90 = rs[n // 10], rs[9 * n // 10]
        within5 = sum(1 for r in rs if abs(r - 1) < 0.05) / n
        within15 = sum(1 for r in rs if abs(r - 1) < 0.15) / n
        lines.append(f"{k:10s}: n={n:4d}  corr={corr:7.4f}  LS={scale:7.4f}  "
                     f"ratio med={med:7.4f} p10={p10:7.4f} p90={p90:7.4f}  "
                     f"w5={within5:.1%} w15={within15:.1%}")
    lines.append("")
    lines.append("per-month ratio (implied / local W14 at correct bar):")
    bymonth = {}
    for t in rows:
        if t["xs"] == "Profit target":
            implied = (t["xp"] - t["ep"]) / 1.5
        elif t["xs"] == "Stop loss":
            implied = (t["ep"] - t["xp"]) / 4.0
        else:
            continue
        if not implied or implied <= 0:
            continue
        i = entry_idx(t, 0)
        if i is None:
            continue
        v = var["W14"][i]
        if v != v or v <= 0:
            continue
        bymonth.setdefault(t["et"].strftime("%Y-%m"), []).append(implied / v)
    for m in sorted(bymonth):
        v = sorted(bymonth[m])
        n = len(v)
        lines.append(f"  {m}: n={n:3d}  med={v[n//2]:6.3f} p10={v[max(0,n//10)]:6.3f} p90={v[min(n-1,9*n//10)]:6.3f}")

    # --- B: entry census ---
    lines.append("")
    by_day = {}
    for t in rows:
        by_day.setdefault(t["et"].date(), []).append(t)
    multi = {d: v for d, v in by_day.items() if len(v) > 1}
    year_count = {}
    for d, v in by_day.items():
        year_count.setdefault(d.year, [0, 0])
        year_count[d.year][0] += 1
        year_count[d.year][1] += len(v)
    lines.append(f"session days with >=1 entry: {len(by_day)}; days with >1 entry: {len(multi)}")
    for d in sorted(multi)[:15]:
        lines.append(f"   {d}: " + ", ".join(f"{t['et'].strftime('%H:%M')}" for t in multi[d]))
    for y in sorted(year_count):
        lines.append(f"  {y}: days={year_count[y][0]:4d}  entries={year_count[y][1]:5d}")
    by_hour = {}
    for t in rows:
        by_hour[t["et"].strftime("%H:00")] = by_hour.get(t["et"].strftime("%H:00"), 0) + 1
    lines.append("entries by run-clock hour: " + "  ".join(f"{k}:{v}" for k, v in sorted(by_hour.items())))

    with open(OUT, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"wrote {OUT}")

if __name__ == "__main__":
    main()
