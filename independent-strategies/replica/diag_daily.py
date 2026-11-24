#!/usr/bin/env python3
"""Daily / multi-timeframe entry-signal battery for Strategy120a_LIC (step 3).

Labels: per 60-min bar i (file clock), label = 1 iff the oracle has an entry
stamped at run time = (file close of bar i) + 1h.  The build enters on the first
qualifying bar of a session; the per-bar labels capture both the primary 10:00-R
(09:00-F-close) entries and re-entries.

Daily reference values (computed on 60-min bars):
  prevclose_s = close of the session bar immediately before bar i's session
                (i.e. the last bar of the previous session day)
  sessopen    = close of the first bar of i's session day (the 17:00-F bar)
  dclose      = close of the last bar of i's session day (forward-looking: the
                CLOSE of that day) - used only for 'daily bar' variants where the
                rule is evaluated on a completed daily bar (yesterday).
  PFE on a 'daily' series = PFE over the closes of the daily final bars (each
  session day's close), periods 14/10 etc.
"""
import csv, datetime, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
MIN1 = os.path.join(HERE, "NQ_1min.csv")
ORACLE = "/mnt/data/ats-strategies-backtests/2026-11-17/runs/doc_Strategy120a_LIC/trades.csv"
OUT = os.path.join(HERE, "diag_daily_results.txt")
H1 = datetime.timedelta(hours=1)

def load_1min(path):
    bars = {}
    with open(path) as f:
        r = csv.reader(f); next(r)
        for row in r:
            ts = datetime.datetime.strptime(row[0], "%Y-%m-%d %H:%M")
            bars[ts] = (float(row[1]), float(row[2]), float(row[3]), float(row[4]))
    return bars

def close_of_60(label):
    return label if label.minute == 0 else label.replace(minute=0) + H1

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

def session_day_of_close(c):
    d = c.date()
    return d + datetime.timedelta(days=1) if c.hour >= 17 else d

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

    # daily series: for each session day, the day's close (final bar) and open (first bar close)
    sessions = {}
    for i, b in enumerate(bars):
        sessions.setdefault(session_day_of_close(b[0]), []).append(i)
    days = sorted(sessions)
    day_of = {}
    prev_day_close = {}   # bar i -> close of the last bar of the PREVIOUS session day
    sess_open = {}        # bar i -> close of the first bar of i's session day
    for d, idxs in sessions.items():
        for i in idxs:
            sess_open[i] = bars[idxs[0]][4]
    for a, b in zip(days, days[1:]):
        prev_day_close_of_d = {}
        for i in sessions[b]:
            prev_day_close[i] = bars[sessions[a][-1]][4]
    # daily PFE/EMA over the daily closes
    dclose = {d: bars[sessions[d][-1]][4] for d in days if len(sessions[d]) >= 3}
    day_seq = sorted(dclose)
    dc = [dclose[d] for d in day_seq]
    dpfe = pfe_raw(dc, 14)
    dpfe_s = ema(dpfe, 10)
    dema50 = ema(dc, 50)
    day_pfe = {day_seq[i]: v for i, v in enumerate(dpfe)}
    day_pfe_s = {day_seq[i]: v for i, v in enumerate(dpfe_s)}
    day_ema50 = {day_seq[i]: v for i, v in enumerate(dema50)}

    # labels
    labels = {}
    with open(ORACLE) as f:
        r = csv.reader(f); next(r)
        for row in r:
            et = datetime.datetime.strptime(row[6], "%Y-%m-%d %H:%M:%S.%f")
            if not (lo <= et <= hi + datetime.timedelta(hours=2)):
                continue
            i = close_idx.get(et - H1)
            if i is None:
                continue
            labels[i] = True
    L = len(labels)
    uni = list(range(60, n))
    print(f"labels: {L} of {len(uni)} bars ({L/len(uni):.1%}); days {len(days)}")

    def rising(s, i):
        return i > 0 and s[i] == s[i] and s[i-1] == s[i-1] and s[i] > s[i-1]

    SIGS = {
        "always":                          lambda i: True,
        "D1 close>prev day close":         lambda i: i in prev_day_close and closes[i] > prev_day_close[i],
        "D2 open>prev day close":          lambda i: i in prev_day_close and bars[i][1] > prev_day_close[i],
        "D3 close>session open":           lambda i: closes[i] > sess_open.get(i, 0) if i in sess_open else False,
        "D4 day-PFE14(10) rising":         lambda i: False,  # filled below (daily-level)
        "D5 close>dEMA50(yesterday)":      lambda i: False,
        "D6 close>prev & >sessopen":       lambda i: i in prev_day_close and i in sess_open and closes[i] > prev_day_close[i] and closes[i] > sess_open[i],
        "D7 5-day avg > prev close":       lambda i: i in prev_day_close and i >= 20 and sum(closes[i-4:i+1]) / 5 > prev_day_close[i],
    }
    # daily-level rules: evaluate on the previous COMPLETED day for bar i
    def prev_day_of_bar(i):
        d = session_day_of_close(bars[i][0])
        pos = days.index(d) if d in days else None
        return days[pos - 1] if (pos is not None and pos > 0) else None
    day_pos = {d: k for k, d in enumerate(days)}
    def d4(i):
        """daily PFE(14,10) on the completed daily series: yesterday's value > the day before's."""
        d = prev_day_of_bar(i)
        if d is None:
            return False
        k = day_pos.get(d)
        if k is None or k < 1:
            return False
        a = dpfe_s[k]; b = dpfe_s[k - 1]
        return a == a and b == b and a > b
    SIGS["D4 day-PFE14(10) rising"] = d4
    def d5(i):
        d = prev_day_of_bar(i)
        if d is None or d not in day_ema50:
            return False
        e = day_ema50[d]
        return e == e and closes[i] > e
    SIGS["D5 close>dEMA50(yesterday)"] = d5
    def d8(i):
        """yesterday's daily close > the day before's daily close (daily momentum)"""
        d = prev_day_of_bar(i)
        if d is None:
            return False
        k = day_pos.get(d)
        if k is None or k < 1:
            return False
        return dc[k] > dc[k - 1]
    SIGS["D8 daily close rising"] = d8

    lines = [f"labels {L}/{len(uni)}"]
    for name, fn in SIGS.items():
        tp = fp = fn_ = tn = 0
        for i in uni:
            try:
                p = bool(fn(i))
            except Exception:
                p = False
            t = i in labels
            if p and t: tp += 1
            elif p: fp += 1
            elif t: fn_ += 1
            else: tn += 1
        prec = tp / (tp + fp) if tp + fp else float("nan")
        rec = tp / (tp + fn_) if tp + fn_ else float("nan")
        f1 = 2 * prec * rec / (prec + rec) if (prec == prec and rec == rec and prec + rec) else float("nan")
        lines.append(f"{name:30s} prec={prec:5.1%} rec={rec:5.1%} F1={f1:5.1%} (tp={tp} fp={fp} fn={fn_})")
    with open(OUT, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"wrote {OUT}")

if __name__ == "__main__":
    main()
