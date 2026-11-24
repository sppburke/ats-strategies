#!/usr/bin/env python3
"""sim120a_v2: full stateful simulation of Strategy120a_LIC on the local NQ 1-min
window, with a PLUGGABLE entry-signal function (handoff step 3).

Convention (pinned): run clock R = file clock F + 1h (year-round).
  * session day (F clock): bars F 17:00 (prev day) .. F 16:00; final bar close 16:00.
  * a run entry stamped R=E executes at the close of the 60-min F bar with close
    instant E-1h; price = that bar's close.
  * ATR_used = Wilder ATR(14) over 60-min F bars (TR incl. session gap) AT the entry bar.
  * stop = entry - 4*ATR ; target = entry + 1.5*ATR.  Long only.
  * after entering on bar j (at its close):
      - optional same-bar exit (close vs target/stop) - controlled by flag
      - subsequent bars: stop if low<=stop (fill at stop, or open if open<=stop);
        target if high>=target (fill at target, or open if open>=target);
        both on one bar: stop first (also tested target first)
      - session close: exit at close of the session's final F bar
  * re-entry: after a position exits on bar j, the next bar may enter again if the
    signal is true (one position at a time).  First entry of a session day: the
    build clearly can enter on the 17:00/18:00 F-close bars (globex) - the oracle's
    19:00-R entries.  Signal is checked on EVERY bar of the session from bar 0.

Candidate signal functions (evaluated at bar i, all using bar i's closed values):
  S0 always (upper bound = 100% of bars after first tradeable bar)
  S1 PFE(14,10) rising            (Strategy3 rule)
  S2 PFE(14,10) rising AND close>EMA50
  S3 close>EMA50
  S4 PFE(14,10) > 50
  S5 PFE14 raw rising
  S6 MACD(12,26,9) line>signal
  S7 close>prev close
  S8 ATR rising
  S9 close>EMA50 AND close>prev close

For each signal: simulate and compare the set of entry bars (and entry prices) and
exit events against the oracle, restricted to the local window.  Report entry-set
F1 plus, among the entries that match, the exit-type/price match rate.
"""
import csv, datetime, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
MIN1 = os.path.join(HERE, "NQ_1min.csv")
ORACLE = "/mnt/data/ats-strategies-backtests/2026-11-17/runs/doc_Strategy120a_LIC/trades.csv"
OUT = os.path.join(HERE, "sim120a_v2_results.txt")
STOP_MULT, TARGET_MULT = 4.0, 1.5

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

def session_day_of_close(c):
    d = c.date()
    return d + datetime.timedelta(days=1) if c.hour >= 17 else d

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
    pfe14s = ema(pfe14, 10)
    ema50 = ema(closes, 50)
    ml = [a - b if a == a and b == b else float("nan") for a, b in zip(ema(closes, 12), ema(closes, 26))]
    sig = ema(ml, 9)

    # session-day grouping and per-session bar lists
    sessions = {}
    for i, b in enumerate(bars):
        sessions.setdefault(session_day_of_close(b[0]), []).append(i)
    for k in sessions:
        sessions[k].sort()

    # oracle in window: entry bar index (file-time), price, exit
    orc = {}
    with open(ORACLE) as f:
        r = csv.reader(f); next(r)
        for row in r:
            et = datetime.datetime.strptime(row[6], "%Y-%m-%d %H:%M:%S.%f")
            if not (lo <= et <= hi + datetime.timedelta(hours=2)):
                continue
            i = close_idx.get(et - datetime.timedelta(hours=1))
            if i is None:
                continue
            orc[i] = {"ep": float(row[4]), "xp": float(row[5]), "xs": row[9],
                      "et": et, "xt": datetime.datetime.strptime(row[7], "%Y-%m-%d %H:%M:%S.%f")}
    print(f"oracle entry bars in window: {len(orc)}")

    def rising(s, i):
        return i > 0 and s[i] == s[i] and s[i-1] == s[i-1] and s[i] > s[i-1]

    SIGS = {
        "S0 always":                 lambda i: True,
        "S1 PFE14(10) rising":       lambda i: rising(pfe14s, i),
        "S2 PFE rising & cl>EMA50":  lambda i: rising(pfe14s, i) and ema50[i] == ema50[i] and closes[i] > ema50[i],
        "S3 close>EMA50":            lambda i: ema50[i] == ema50[i] and closes[i] > ema50[i],
        "S4 PFE14(10) > 50":         lambda i: pfe14s[i] == pfe14s[i] and pfe14s[i] > 50,
        "S5 PFE14 raw rising":       lambda i: rising(pfe14, i),
        "S6 MACD>signal":            lambda i: ml[i] == ml[i] and sig[i] == sig[i] and ml[i] > sig[i],
        "S7 close>prev":             lambda i: i > 0 and closes[i] > closes[i-1],
        "S8 ATR rising":             lambda i: i > 14 and atr[i] == atr[i] and atr[i-1] == atr[i-1] and atr[i] > atr[i-1],
        "S9 cl>EMA50 & cl>prev":     lambda i: i > 0 and ema50[i] == ema50[i] and closes[i] > ema50[i] and closes[i] > closes[i-1],
    }

    def simulate(fn, same_bar_exit=True):
        """Returns {entry_bar_i: (exit_bar_i_or_None, exit_type, exit_price)}"""
        out = {}
        for sday, idxs in sessions.items():
            pos = None   # (entry_i, stop, target)
            for k, i in enumerate(idxs):
                if pos is not None:
                    ei, stop, target = pos
                    K, o, h, l, c = bars[i]
                    exited = None
                    if i == ei and same_bar_exit:
                        if c >= target: exited = ("Profit target", i, c)
                        elif c <= stop: exited = ("Stop loss", i, c)
                    else:
                        stop_hit = (l <= stop)
                        tgt_hit = (h >= target)
                        if stop_hit and tgt_hit:
                            stop_fill = o if o <= stop else stop
                            tgt_fill = o if o >= target else target
                            # same bar: fill at whichever is hit first is unknowable; use stop (conservative)
                            exited = ("Stop loss", i, stop_fill)
                        elif stop_hit:
                            exited = ("Stop loss", i, (o if o <= stop else stop))
                        elif tgt_hit:
                            exited = ("Profit target", i, (o if o >= target else target))
                    if exited is None and i == idxs[-1]:
                        exited = ("Exit on session close", i, c)
                    if exited:
                        out[ei] = (i, exited[0], exited[2])
                        pos = None
                if pos is None:
                    if i >= 14 and fn(i):
                        a = atr[i]
                        if a == a and a > 0:
                            ep = closes[i]
                            pos = (i, ep - STOP_MULT * a, ep + TARGET_MULT * a)
        return out

    lines = []
    lines.append(f"oracle entry bars in window: {len(orc)}; total 60-min bars: {n}")
    for name, fn in SIGS.items():
        sim = simulate(fn)
        tp = fp = fn_ = 0
        for i in orc:
            if i in sim:
                tp += 1
            else:
                fn_ += 1
        for i in sim:
            if i not in orc:
                fp += 1
        prec = tp / (tp + fp) if tp + fp else float("nan")
        rec = tp / (tp + fn_) if tp + fn_ else float("nan")
        f1 = 2 * prec * rec / (prec + rec) if (prec == prec and rec == rec and prec + rec) else float("nan")
        # exit agreement among matched entries
        et_ok = ex_ok = 0
        for i, meta in orc.items():
            if i in sim:
                _, et, xp = sim[i]
                if et == meta["xs"]:
                    et_ok += 1
                if abs(xp - meta["xp"]) <= 1.25:
                    ex_ok += 1
        lines.append(f"{name:24s} entries tp={tp:4d} fp={fp:4d} fn={fn_:4d}  "
                     f"prec={prec:5.1%} rec={rec:5.1%} F1={f1:5.1%}   "
                     f"[matched: exit-type {et_ok}, exit-price {ex_ok}]")
    with open(OUT, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"wrote {OUT}")

if __name__ == "__main__":
    main()
