#!/usr/bin/env python3
"""Corrected ATR pinning for the Strategy120a_LIC build.

FIX vs diag_atr*.py: 60-min bars must aggregate ALL 60 one-minute bars of the hour,
not just the :00-labeled one (the earlier builder kept minute==0 only, which made
each '60-min bar' a single 1-min bar and deflated local ATR ~1.8x).

Clock model (established by the entry-price scan: oracle entry prices match the local
close 60 min before the run timestamp in 26% of trades and sit inside the local bar
range in 93%): the run platform clock is Eastern; the local file's timestamps are
Central (ET = CT + 1h always, both zones shift on the same date).

So for an oracle entry at run H:00 ET (= (H-1):00 CT local):
  * the run's entry bar  (H-1):00-(H):00 ET   ==  (H-2):00-(H-1):00 CT local
  * the ATR used = the 60-min ATR at that local bar
  * the entry price should be the local close at (H-1):00 CT  (end of that bar)

Oracle-implied ATR:  target exits (xp-ep)/1.5   stop exits (ep-xp)/4.0
Compare to local variants on TRUE 60-min bars (Wilder/SMA x period, TR with/without
gap terms), at the entry bar and 1..3 bars earlier.
"""
import csv, datetime, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
MIN1 = os.path.join(HERE, "NQ_1min.csv")
ORACLE = "/mnt/data/ats-strategies-backtests/2026-11-17/runs/doc_Strategy120a_LIC/trades.csv"
OUT = os.path.join(HERE, "diag_atr3_results.txt")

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

def build_60min_true(min1):
    """TRUE 60-min bars: every 1-min bar with hour H (H != 16) aggregates into the
    bar of hour H (its 60 members: labels H:00..H:59 or H:01..H:00 depending on
    labeling - either way all 60 fall in one hour bucket). Hour 16 belongs to the
    15:00 bar (session end 16:00)."""
    buckets = {}
    for m, (o, h, l, c) in min1.items():
        hour = m.hour
        if hour == 16:
            hour = 15
        start = m.replace(minute=0, second=0, microsecond=0)
        b = buckets.get(start)
        if b is None:
            buckets[start] = [o, h, l, c]   # file is time-ordered: first seen = open, last seen = close
        else:
            b[1] = max(b[1], h)
            b[2] = min(b[2], l)
            b[3] = c
    return [(s, *buckets[s]) for s in sorted(buckets)]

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
            out[j] = sum(w) / period
    return out

def med(vals):
    v = sorted(vals)
    return v[len(v) // 2] if v else float("nan")

def main():
    print("loading ...", flush=True)
    min1 = load_1min(MIN1)
    dmin, dmax = min(min1), max(min1)
    bars = build_60min_true(min1)
    starts = [b[0] for b in bars]
    i60 = {s: i for i, s in enumerate(starts)}
    n = len(bars)
    tr_gap = []
    tr_hl = []
    for i, (s, o, h, l, c) in enumerate(bars):
        hl = h - l
        tr_hl.append(hl)
        if i == 0:
            tr_gap.append(hl)
        else:
            pc = bars[i - 1][4]
            tr_gap.append(max(hl, abs(h - pc), abs(l - pc)))
    variants = {
        "Wilder14(gap)":  atr_series(tr_gap, 14, "wilder"),
        "SMA14(gap)":     atr_series(tr_gap, 14, "sma"),
        "Wilder14(H-L)":  atr_series(tr_hl, 14, "wilder"),
        "Wilder7(gap)":   atr_series(tr_gap, 7, "wilder"),
        "Wilder28(gap)":  atr_series(tr_gap, 28, "wilder"),
        "Wilder50(gap)":  atr_series(tr_gap, 50, "wilder"),
    }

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

    def entry_idx(et):
        """local 60-min bar whose END is the run entry moment:
        run H:00 ET entry -> local bar ending (H-1):00 CT -> hour bucket (H-2).
        For H=10: hour 8.  For H=19: hour 17."""
        h = (et.hour - 2) % 24
        st = datetime.datetime.combine(et.date(), datetime.time(h, 0))
        if et.hour in (0, 1):
            st = datetime.datetime.combine(et.date() - datetime.timedelta(days=1), datetime.time(17 if h == 21 else h, 0))
        return i60.get(st)

    lines = []
    # per-variant scale test
    for k in variants:
        pairs = []
        for t in rows:
            if t["xs"] == "Profit target":
                imp = (t["xp"] - t["ep"]) / 1.5
            elif t["xs"] == "Stop loss":
                imp = (t["ep"] - t["xp"]) / 4.0
            else:
                continue
            if not imp or imp != imp or imp <= 0:
                continue
            i = entry_idx(t["et"])
            if i is None:
                continue
            v = variants[k][i]
            if v != v or v <= 0:
                continue
            pairs.append((imp, v))
        m = len(pairs)
        if m == 0:
            lines.append(f"{k:16s}: no pairs"); continue
        a = [p[0] for p in pairs]; b = [p[1] for p in pairs]
        ma, mb = sum(a) / m, sum(b) / m
        sa = math.sqrt(sum((x - ma) ** 2 for x in a)); sb = math.sqrt(sum((y - mb) ** 2 for y in b))
        corr = sum((x - ma) * (y - mb) for x, y in pairs) / (sa * sb)
        scale = sum(x * y for x, y in pairs) / sum(y * y for y in b)
        rs = sorted(x / y for x, y in pairs)
        w5 = sum(1 for r in rs if abs(r - 1) < 0.05) / m
        w10 = sum(1 for r in rs if abs(r - 1) < 0.10) / m
        w15 = sum(1 for r in rs if abs(r - 1) < 0.15) / m
        lines.append(f"{k:16s}: n={m:4d}  corr={corr:7.4f}  LS={scale:7.4f}  "
                     f"ratio med={rs[m//2]:7.4f} p10={rs[m//10]:7.4f} p90={rs[9*m//10]:7.4f}  "
                     f"w5={w5:.1%} w10={w10:.1%} w15={w15:.1%}")
    # ATR at 1..3 bars before the entry bar (in case the build uses a prior bar's ATR)
    for off in (1, 2, 3):
        pairs = []
        for t in rows:
            if t["xs"] == "Profit target":
                imp = (t["xp"] - t["ep"]) / 1.5
            elif t["xs"] == "Stop loss":
                imp = (t["ep"] - t["xp"]) / 4.0
            else:
                continue
            if not imp or imp <= 0:
                continue
            i = entry_idx(t["et"])
            if i is None or i - off < 14:
                continue
            v = variants["Wilder14(gap)"][i - off]
            if v != v or v <= 0:
                continue
            pairs.append((imp, v))
        m = len(pairs)
        a = [p[0] for p in pairs]; b = [p[1] for p in pairs]
        ma, mb = sum(a) / m, sum(b) / m
        sa = math.sqrt(sum((x - ma) ** 2 for x in a)); sb = math.sqrt(sum((y - mb) ** 2 for y in b))
        corr = sum((x - ma) * (y - mb) for x, y in pairs) / (sa * sb) if sa and sb else 0
        rs = sorted(x / y for x, y in pairs)
        lines.append(f"Wilder14({off} earlier): n={m:4d}  corr={corr:7.4f}  ratio med={rs[m//2]:7.4f} "
                     f"p10={rs[m//10]:7.4f} p90={rs[9*m//10]:7.4f}")

    # per-year medians: implied vs local Wilder14(gap)
    lines.append("")
    lines.append("year   implied_ATR_med  local_Wilder14_med  ratio  (oracle exits vs true 60-min local ATR)")
    imp_y = {}; loc_y = {}
    for t in rows:
        if t["xs"] == "Profit target":
            imp = (t["xp"] - t["ep"]) / 1.5
        elif t["xs"] == "Stop loss":
            imp = (t["ep"] - t["xp"]) / 4.0
        else:
            continue
        if not imp or imp <= 0:
            continue
        i = entry_idx(t["et"])
        if i is None:
            continue
        v = variants["Wilder14(gap)"][i]
        imp_y.setdefault(t["et"].year, []).append(imp)
        if v == v and v > 0:
            loc_y.setdefault(t["et"].year, []).append(v)
    for y in sorted(imp_y):
        im = med(imp_y[y])
        lg = med(loc_y.get(y, []))
        lines.append(f"{y}     {im:10.2f}     {lg:10.2f}     {im/lg:6.3f}" if lg else f"{y}     {im:10.2f}     (no local)")

    # entry-price check with the true bars and the ET/CT clock model:
    # ep vs close of the local 60-min entry bar (should equal ep if series identical)
    ok = 0; near1 = 0; near5 = 0; cnt = 0
    for t in rows:
        i = entry_idx(t["et"])
        if i is None:
            continue
        c = bars[i][4]
        cnt += 1
        d = t["ep"] - c
        if abs(d) <= 0.25:
            ok += 1
        if abs(d) <= 1.25:
            near1 += 1
        if abs(d) <= 5.0:
            near5 += 1
    lines.append("")
    lines.append(f"entry price vs local TRUE 60-min entry-bar close: n={cnt}  exact={ok}  <=1.25={near1}  <=5={near5}")

    with open(OUT, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"\nwrote {OUT}")

if __name__ == "__main__":
    main()
