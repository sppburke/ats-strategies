#!/usr/bin/env python3
"""Entry-signal hypothesis test for Strategy120a_LIC (handoff step 3), on the
CORRECTED data (true 60-min bars, run clock R = file clock F + 1h).

Oracle entry classes (run clock R): 10:00 (dominant, the 09:00-10:00 R bar),
11:00-16:00 (later bars, re-entries after an intraday exit), 19:00 (globex
17:00-18:00 R bar), one at 05:00, two at 20:00.

A run entry at R H:00 is evaluated at the 60-min bar that CLOSES at F (H-1):00.
For each such bar we compute the local indicators and compare a battery of
candidate entry rules against the oracle's actual per-bar entry labels.
The per-BAR label (not per-day) is the correct unit: the build can enter on
multiple bars of one session day when a position has closed and re-formed.
"""
import csv, datetime, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
MIN1 = os.path.join(HERE, "NQ_1min.csv")
ORACLE = "/mnt/data/ats-strategies-backtests/2026-11-17/runs/doc_Strategy120a_LIC/trades.csv"
OUT = os.path.join(HERE, "diag_entry2_results.txt")

def load_1min(path):
    bars = {}
    with open(path) as f:
        r = csv.reader(f); next(r)
        for row in r:
            ts = datetime.datetime.strptime(row[0], "%Y-%m-%d %H:%M")
            bars[ts] = (float(row[1]), float(row[2]), float(row[3]), float(row[4]))
    return bars

def close_of_60(label):
    return label if label.minute == 0 else label.replace(minute=0) + datetime.timedelta(hours=1)

def build_60min_endlabeled(min1):
    buckets, order = {}, []
    for t in sorted(min1):
        o, h, l, c = min1[t]
        key = close_of_60(t)
        if key not in buckets:
            buckets[key] = [o, h, l, c]; order.append(key)
        else:
            b = buckets[key]; b[1] = max(b[1], h); b[2] = min(b[2], l); b[3] = c
    return [(k, *buckets[k]) for k in order]

def wilder_atr(bars, period=14):
    n = len(bars)
    trs = []
    for i, (k, o, h, l, c) in enumerate(bars):
        if i == 0: trs.append(h - l)
        else:
            pc = bars[i - 1][4]
            trs.append(max(h - l, abs(h - pc), abs(l - pc)))
    out = [float("nan")] * n
    if n <= period: return out
    out[period] = sum(trs[1:period + 1]) / period
    for j in range(period + 1, n):
        out[j] = (out[j - 1] * (period - 1) + trs[j]) / period
    return out

def pfe_raw(closes, period):
    n = len(closes)
    out = [float("nan")] * n
    for i in range(period + 1, n):
        num = abs(closes[i] - closes[i - period])
        den = sum(abs(closes[i - k] - closes[i - k - 1]) for k in range(period))
        out[i] = 100.0 * num / den if den > 0 else 0.0
    return out

def ema(vals, period):
    n = len(vals)
    out = [float("nan")] * n
    alpha = 2.0 / (period + 1)
    prev = None
    for i in range(n):
        v = vals[i]
        if v != v:
            out[i] = prev if prev is not None else float("nan")
            continue
        prev = v if prev is None else alpha * v + (1 - alpha) * prev
        out[i] = prev
    return out

def main():
    print("loading ...", flush=True)
    min1 = load_1min(MIN1)
    lo, hi = min(min1), max(min1)
    bars = build_60min_endlabeled(min1)
    close_idx = {b[0]: i for i, b in enumerate(bars)}
    n = len(bars)
    closes = [b[4] for b in bars]
    atr = wilder_atr(bars, 14)
    pfe14 = pfe_raw(closes, 14)
    pfe14s = ema(pfe14, 10)          # PFE(14,10) as used by Strategy3
    ema50 = ema(closes, 50)
    macd_line = ema(closes, 12)
    macd_slow = ema(closes, 26)
    line = [a - b if a == a and b == b else float("nan") for a, b in zip(macd_line, macd_slow)]
    sig = ema(line, 9)

    # oracle entry labels keyed by the file-time close of the entry bar
    labels = set()
    hours = {}
    with open(ORACLE) as f:
        r = csv.reader(f); next(r)
        for row in r:
            et = datetime.datetime.strptime(row[6], "%Y-%m-%d %H:%M:%S.%f")
            if not (lo <= et <= hi + datetime.timedelta(hours=2)):
                continue
            fclose = et - datetime.timedelta(hours=1)
            i = close_idx.get(fclose)
            if i is None:
                continue
            labels.add(i)
            hours.setdefault(fclose.hour, 0)
            hours[fclose.hour] += 1
    print(f"labeled entry bars (local window): {len(labels)}  by file-close hour: {dict(sorted(hours.items()))}")

    HYP = {
        "always":                      lambda i: True,
        "never":                       lambda i: False,
        "H1 PFE14(10) rising":         lambda i: i > 0 and pfe14s[i] == pfe14s[i] and pfe14s[i-1] == pfe14s[i-1] and pfe14s[i] > pfe14s[i-1],
        "H2 PFE14(10) rising&cl>EMA50":lambda i: (i > 0 and pfe14s[i] == pfe14s[i] and pfe14s[i-1] == pfe14s[i-1] and pfe14s[i] > pfe14s[i-1]
                                                 and ema50[i] == ema50[i] and closes[i] > ema50[i]),
        "H3 close>EMA50":              lambda i: ema50[i] == ema50[i] and closes[i] > ema50[i],
        "H4 PFE14(10) > 50":           lambda i: pfe14s[i] == pfe14s[i] and pfe14s[i] > 50,
        "H5 PFE14 raw rising":         lambda i: i > 0 and pfe14[i] == pfe14[i] and pfe14[i-1] == pfe14[i-1] and pfe14[i] > pfe14[i-1],
        "H6 MACD line>signal":         lambda i: line[i] == line[i] and sig[i] == sig[i] and line[i] > sig[i],
        "H7 close>prev close":         lambda i: i > 0 and closes[i] > closes[i-1],
        "H8 ATR rising":               lambda i: i > 14 and atr[i] == atr[i] and atr[i-1] == atr[i-1] and atr[i] > atr[i-1],
        "H9 cl>EMA50 & close>prev":    lambda i: i > 0 and ema50[i] == ema50[i] and closes[i] > ema50[i] and closes[i] > closes[i-1],
    }

    # universe: all 60-min bars in the window from bar 60 onward (indicators valid)
    uni = list(range(60, n))
    # restrict to bars that are 'tradeable' entry bars in the build: the 10:00-R bar
    # (F close 09:00) and other F-close hours 10..15, 18 (19:00 R) etc. The oracle only
    # enters at R hours {5,10..16,19,20} = F close hours {4,9..15,18,19}. We score over
    # all F bars but the label is 0/1 per bar.
    L = len(labels)
    lines = []
    lines.append(f"labeled bars: {L} of {len(uni)} candidate bars (label rate {L/len(uni):.1%})")
    for name, fn in HYP.items():
        tp = fp = fn_ = tn = 0
        for i in uni:
            p = bool(fn(i))
            t = i in labels
            if p and t: tp += 1
            elif p: fp += 1
            elif t: fn_ += 1
            else: tn += 1
        prec = tp / (tp + fp) if tp + fp else float("nan")
        rec = tp / (tp + fn_) if tp + fn_ else float("nan")
        acc = (tp + tn) / len(uni)
        f1 = 2 * prec * rec / (prec + rec) if (prec == prec and rec == rec and prec + rec) else float("nan")
        lines.append(f"{name:28s} acc={acc:5.1%}  prec={prec:5.1%}  rec={rec:5.1%}  F1={f1:5.1%}  (tp={tp} fp={fp} fn={fn_} tn={tn})")
    with open(OUT, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"wrote {OUT}")

if __name__ == "__main__":
    main()
