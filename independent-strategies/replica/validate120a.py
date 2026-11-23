#!/usr/bin/env python3
"""Stage 1b: validate Strategy120a_LIC exit economics against the oracle.

For each oracle trade (local window 2022-12-11..2026-11-13):
  * entry price == 1-min close at (entry_time - 1 min)      -> entry-at-bar-close model
  * ATR(14, Wilder) over 60-min bars, value at the ENTRY bar index
  * target exits: (exit - entry) / ATR  == 1.5   (TargetAtrMult)
  * stop exits:   (exit - entry) / ATR  == -4.0  (StopAtrMult)
  * session-close exits: exit time == last bar of the session (16:00 or the session end),
    price = last available 1-min close (15:59) or that bar's close
This validates ATR semantics (Wilder vs SMA, warmup, bar alignment) and the multipliers
independent of the entry signal.
"""
import csv, datetime, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MIN1 = os.path.join(HERE, "NQ_1min.csv")
ORACLE = "/mnt/data/ats-strategies-backtests/2026-11-17/runs/doc_Strategy120a_LIC/trades.csv"

def parse_ts(s):
    return datetime.datetime.strptime(s, "%Y-%m-%d %H:%M")

def load_1min(path):
    bars = {}
    with open(path) as f:
        r = csv.reader(f); next(r)
        for row in r:
            ts = parse_ts(row[0])
            bars[ts] = (float(row[1]), float(row[2]), float(row[3]), float(row[4]))
    return bars

def build_60min(min1):
    buckets = {}
    for m, (o, h, l, c) in min1.items():
        if m.minute != 0 or m.hour == 16:
            continue
        start = m.replace(minute=0)
        b = buckets.get(start)
        if b is None:
            buckets[start] = [o, h, l, c]
        else:
            b[1] = max(b[1], h); b[2] = min(b[2], l); b[3] = c
    out = []
    for start in sorted(buckets):
        o, h, l, c = buckets[start]
        out.append((start, o, h, l, c))
    return out

def atr_wilder_series(bars, period=14):
    n = len(bars)
    trs = [float("nan")] * n
    for i in range(n):
        h, l = bars[i][2], bars[i][3]
        if i == 0:
            trs[i] = h - l
        else:
            pc = bars[i - 1][4]
            trs[i] = max(h - l, abs(h - pc), abs(l - pc))
    out = [float("nan")] * n
    if n < period + 1:
        return out
    out[period] = sum(trs[1:period + 1]) / period
    for i in range(period + 1, n):
        out[i] = (out[i - 1] * (period - 1) + trs[i]) / period
    return out

def main():
    print("loading ...", flush=True)
    min1 = load_1min(MIN1)
    dmin = min(min1); dmax = max(min1)
    bars = build_60min(min1)
    start_index = {b[0]: i for i, b in enumerate(bars)}
    atr = atr_wilder_series(bars, 14)

    rows = []
    with open(ORACLE) as f:
        r = csv.reader(f); next(r)
        for row in r:
            et = datetime.datetime.strptime(row[6], "%Y-%m-%d %H:%M:%S.%f")
            xt = datetime.datetime.strptime(row[7], "%Y-%m-%d %H:%M:%S.%f")
            if not (dmin <= et <= dmax + datetime.timedelta(hours=1)):
                continue
            rows.append({
                "dir": row[2], "ep": float(row[4]), "xp": float(row[5]),
                "et": et, "xt": xt, "xs": row[9],
            })
    rows.sort(key=lambda t: t["et"])
    print(f"oracle trades in window: {len(rows)}")

    # --- entry price model ---
    ok = bad = 0
    bads = []
    for t in rows:
        probe = t["et"] - datetime.timedelta(minutes=1)  # 1-min bar timestamped :59
        if probe in min1:
            expect = min1[probe][3]
            if abs(expect - t["ep"]) < 1e-9:
                ok += 1
            else:
                bad += 1
                if len(bads) < 3:
                    bads.append((t["et"].isoformat(), t["ep"], expect))
        else:
            bad += 1
            if len(bads) < 3:
                bads.append((t["et"].isoformat(), t["ep"], "no 1min bar"))
    print(f"entry price == 1min close(entry_time-1min): {ok}/{len(rows)}")
    for b in bads:
        print("   bad:", b)

    # --- entry bar index (60-min bar that CLOSED at entry_time) ---
    # entry at H:00 => 60-min bar started at H-1:00
    def entry_bar_idx(t):
        st = t["et"] - datetime.timedelta(hours=1)
        return start_index.get(st)

    # --- exit ratios ---
    import collections
    ratios = collections.defaultdict(list)
    for t in rows:
        i = entry_bar_idx(t)
        if i is None or math.isnan(atr[i]):
            continue
        a = atr[i]
        if a <= 0:
            continue
        ratios[t["xs"]].append((t["ep"], t["xp"], a, (t["xp"] - t["ep"]) / a, t))

    for sig in ("Profit target", "Stop loss", "Exit on session close"):
        rs = ratios.get(sig, [])
        if not rs:
            print(sig, ": no samples")
            continue
        vals = [r[3] for r in rs]
        vals_s = sorted(vals)
        n = len(vals_s)
        print(f"{sig}: n={n}  ratio median={vals_s[n//2]:.4f} p10={vals_s[n//10]:.4f} p90={vals_s[9*n//10]:.4f} min={vals_s[0]:.4f} max={vals_s[-1]:.4f}")
        # how many are exactly the expected multiplier?
        if sig == "Profit target":
            m = 1.5
        elif sig == "Stop loss":
            m = -4.0
        else:
            m = None
        if m is not None:
            exact = sum(1 for v in vals if abs(v - m) < 1e-6)
            near = sum(1 for v in vals if abs(v - m) < 0.02)
            print(f"   exact == {m}: {exact}/{n}; within 2%: {near}/{n}")

if __name__ == "__main__":
    main()
