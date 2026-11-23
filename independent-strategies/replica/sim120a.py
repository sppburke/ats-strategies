#!/usr/bin/env python3
"""Strategy120a_LIC oracle replication — mechanics validation + direction hypothesis test.

Oracle: /mnt/data/ats-strategies-backtests/2026-11-17/runs/doc_Strategy120a_LIC/trades.csv
(protected build run with the licensee key; NQ DEC26 merged; Minute 60; 2019-01-01 -> 2026-11-13;
Standard fills; Slippage 2 ticks; BarsRequiredToTrade 0; trading hours = instrument template
CME US Index Futures ETH, i.e. a 17:00 -> 16:00 CT globex session; platform clock US Central.)

Build parameter panel (from the audit's settings read-back, see protected_builds_surface.csv):
  AtrPeriod 14, EnableLong True, EnableShort False, EntryHour 8, EntryMinute 30,
  FallbackStopTicks 640, FallbackTargetTicks 240, MaxBarsInTrade 5 (NOT enforced as a close:
  oracle trades hold across session closes, so it is not a forced flat),
  RegimeEmaPeriod 50, StopAtrMult 4, TargetAtrMult 1.5, EnableRegimeFilter False.

Derived mechanics (validated in stage 1 below):
  * 60-minute bars start at 17:00 + 60k; a bar starting at S closes at S + 60 min
    (the final bar 15:00 closes at the session end 16:00).
  * Entry is the first bar each session whose bar-START time is >= 08:30 -> the 09:00 bar,
    so the oracle entry timestamp is 10:00 and the entry price is the close of the 1-min
    bar 09:59 of that session day. (NT8 Time[0] is the bar start; the published note
    'enters at the 9:30 open on a 60-minute bar' is the author's rounding of this.)
  * Long only. Stop = entry - 4 * ATR(14, Wilder, 60-min); target = entry + 1.5 * ATR(14).
    Fallbacks 640/240 ticks only while ATR is not yet available (first 14 bars of the run).
  * Stops/targets are evaluated on subsequent 60-min bars (and overnight bars) with
    Standard fill resolution: trigger if the bar's extreme crosses; fill at the trigger
    price unless the bar opens beyond it (then fill at the open).
  * Unknown: the per-day decision to enter at all (the core direction/permission signal).

Stage 1 validates the mechanics against the oracle on the locally available data window
(1-min NQ from 2022-12-11 -> 2026-11-13); stage 2 tests direction hypotheses on per-day
entry labels; stage 3 (if a hypothesis matches) replays full trades and diffs all fields.
"""
import csv, datetime, math, os, sys

REPLICA = os.path.dirname(os.path.abspath(__file__))
MIN1 = os.path.join(REPLICA, "NQ_1min.csv")
ORACLE = "/mnt/data/ats-strategies-backtests/2026-11-17/runs/doc_Strategy120a_LIC/trades.csv"

TICK = 0.25
ATR_PERIOD = 14
STOP_MULT = 4.0
TARGET_MULT = 1.5
FB_STOP_TICKS = 640
FB_TARGET_TICKS = 240

def parse_ts(s):
    return datetime.datetime.strptime(s, "%Y-%m-%d %H:%M")

def load_1min(path):
    """Return dict minute_ts -> (open, high, low, close)."""
    bars = {}
    with open(path) as f:
        r = csv.reader(f); next(r)
        for row in r:
            ts = parse_ts(row[0])
            bars[ts] = (float(row[1]), float(row[2]), float(row[3]), float(row[4]))
    return bars

def build_60min(min1):
    """Build 60-minute bars from 1-min bars. 60-min bars start on the hour (17:00 + 60k),
    so a 60-min bar starting at S is exactly the OHLC of the 1-min minutes S:00..S:59
    (the final 15:00 bar runs to the 16:00 session end = the same hour bucket)."""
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

def session_id_of(start):
    """Session day (trading day) for a bar start: bars 17:00-23:xx belong to the next
    calendar day; bars 00:00-15:xx belong to their own day. This matches the NT trading-day
    concept for a 17:00->16:00 session on a Central clock."""
    d = start.date()
    if start.hour >= 17:
        d = d + datetime.timedelta(days=1)
    return d

def load_oracle_entries(path, start, end):
    """Return list of dicts for oracle trades with entry time in [start, end)."""
    rows = []
    with open(path) as f:
        r = csv.reader(f); next(r)
        for row in r:
            # 0 idx, 1 instrument, 2 direction, 3 qty, 4 entry price, 5 exit price,
            # 6 entry time, 7 exit time, 8 entry signal, 9 exit signal, ...
            et = datetime.datetime.strptime(row[6], "%Y-%m-%d %H:%M:%S.%f")
            xt = datetime.datetime.strptime(row[7], "%Y-%m-%d %H:%M:%S.%f")
            rows.append({
                "dir": row[2], "qty": int(row[3]),
                "entry_price": float(row[4]), "exit_price": float(row[5]),
                "entry_t": et, "exit_t": xt,
                "entry_sig": row[8], "exit_sig": row[9],
            })
    rows = [t for t in rows if start <= t["entry_t"] < end]
    rows.sort(key=lambda t: t["entry_t"])
    return rows

# ---------------- indicators ----------------

def pfe(closes, period, smooth, i):
    """NT8 PFE at bar i: PFE_raw = 100 * |C[i]-C[i-period]| / sum_{k=0..period-1}|C[i-k]-C[i-k-1]|,
    then EMA-smoothed with `smooth` (the standard PFE: PFE[0] after smoothing; the raw value
    is seeded and EMA'd bar by bar). We compute the full smoothed series once."""
    n = len(closes)
    raw = [float("nan")] * n
    for i in range(n):
        if i < period + 1:
            continue
        num = abs(closes[i] - closes[i - period])
        den = 0.0
        for k in range(period):
            den += abs(closes[i - k] - closes[i - k - 1])
        raw[i] = 100.0 * num / den if den > 0 else 0.0
    # EMA smooth (period = smooth, NT8 EMA uses alpha = 2/(period+1))
    alpha = 2.0 / (smooth + 1)
    out = [float("nan")] * n
    prev = None
    started = False
    for i in range(n):
        if math.isnan(raw[i]):
            out[i] = prev if prev is not None else float("nan")
            continue
        if not started:
            prev = raw[i]; started = True
        else:
            prev = alpha * raw[i] + (1 - alpha) * prev
        out[i] = prev
    return out

def is_rising(series, i):
    if i < 1 or math.isnan(series[i]) or math.isnan(series[i - 1]):
        return False
    return series[i] > series[i - 1]

def ema_series(vals, period):
    """NT8 EMA: seeded at first value, alpha = 2/(period+1)."""
    n = len(vals)
    out = [float("nan")] * n
    alpha = 2.0 / (period + 1)
    prev = None
    for i in range(n):
        if math.isnan(vals[i]):
            out[i] = prev if prev is not None else float("nan")
            continue
        if prev is None:
            prev = vals[i]
        else:
            prev = alpha * vals[i] + (1 - alpha) * prev
        out[i] = prev
    return out

def atr_wilder(bars, period):
    """Wilder ATR over 60-min bars; first available at index `period` (needs period+1 closes
    for the first TR). ATR[i] valid for i >= period."""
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
    s = sum(trs[1:period + 1])
    out[period] = s / period
    for i in range(period + 1, n):
        out[i] = (out[i - 1] * (period - 1) + trs[i]) / period
    return out

def macd(closes, fast=12, slow=26, smooth=9):
    ef = ema_series(closes, fast)
    es = ema_series(closes, slow)
    line = [a - b if not (math.isnan(a) or math.isnan(b)) else float("nan") for a, b in zip(ef, es)]
    sig = ema_series(line, smooth)
    return line, sig

def main():
    print("loading 1-min NQ ...", flush=True)
    min1 = load_1min(MIN1)
    dmin = min(min1); dmax = max(min1)
    print(f"  1-min window: {dmin} -> {dmax} ({len(min1)} bars)")

    print("building 60-min bars ...", flush=True)
    bars = build_60min(min1)
    starts = [b[0] for b in bars]
    print(f"  {len(bars)} 60-min bars, {starts[0]} -> {starts[-1]}")

    oracles = load_oracle_entries(ORACLE, dmin, dmax + datetime.timedelta(minutes=1))
    print(f"  oracle trades in window: {len(oracles)}")
    if not oracles:
        print("  no oracle trades in the local window; nothing to validate"); return

    closes = [b[4] for b in bars]
    highs = [b[2] for b in bars]
    lows = [b[3] for b in bars]
    pfe_s = pfe(closes, 14, 10, 0)
    atr = atr_wilder(bars, ATR_PERIOD)
    ema50 = ema_series(closes, 50)
    macd_line, macd_sig = macd(closes)

    # entry bar index per session day
    entry_bar_by_day = {}
    for idx, st in enumerate(starts):
        if st.hour == 9 and st.minute == 0:  # the 09:00 bar of each session day
            day = session_id_of(st)
            entry_bar_by_day[day] = idx

    # ---------- STAGE 1: mechanics validation ----------
    print("\nSTAGE 1: validate entry mechanics against the oracle")
    ok = bad = 0
    first_bad = None
    for t in oracles:
        day = t["entry_t"].date()
        if t["entry_t"].hour != 10 or t["entry_t"].minute != 0:
            # not on our predicted entry bar; could be a re-entry later? 120a = one trade/day
            bad += 1
            if first_bad is None: first_bad = ("entry time != 10:00", t)
            continue
        # expected entry price = 1-min close at 09:59 that day
        exp_ts = datetime.datetime.combine(day, datetime.time(9, 59))
        if exp_ts in min1:
            exp_price = min1[exp_ts][3]
            if abs(exp_price - t["entry_price"]) < 1e-9:
                ok += 1
            else:
                bad += 1
                if first_bad is None: first_bad = (f"entry price {t['entry_price']} != 1min close 09:59 {exp_price} on {day}", t)
        else:
            bad += 1
            if first_bad is None: first_bad = (f"no 1-min bar 09:59 on {day} (holiday?)", t)
        if t["dir"] != "Long":
            bad += 1
            if first_bad is None: first_bad = ("direction != Long", t)
    print(f"  entries matching 'long @ 10:00 at 1-min close 09:59': {ok}/{len(oracles)}")
    if first_bad:
        print("  first mismatch:", first_bad[0])

    # ---------- STAGE 2: per-day entry labels vs hypotheses ----------
    print("\nSTAGE 2: direction/permission hypotheses on per-day entry labels")
    days = sorted(entry_bar_by_day)
    label = {}
    for t in oracles:
        label[t["entry_t"].date()] = True
    for d in days:
        label.setdefault(d, False)
    n_days = len(days)
    n_enter = sum(label.values())
    print(f"  session days with a valid 09:00 bar: {n_days}; oracle entered on {n_enter}")

    def score(name, fn):
        hits = 0; wrong_pos = 0; wrong_neg = 0
        for d in days:
            i = entry_bar_by_day[d]
            pred = fn(i)
            truth = label[d]
            if pred and truth: hits += 1
            if pred and not truth: wrong_pos += 1
            if not pred and truth: wrong_neg += 1
        tp = hits; fp = wrong_pos; fn_ = wrong_neg
        tn = n_days - tp - fp - fn_
        acc = (tp + tn) / n_days if n_days else 0
        prec = tp / (tp + fp) if (tp + fp) else float("nan")
        rec = tp / (tp + fn_) if (tp + fn_) else float("nan")
        print(f"  {name:42s} acc={acc:5.1%} prec={prec:5.1%} rec={rec:5.1%}  (tp={tp} fp={fp} fn={fn_} tn={tn})")
        return acc, fp, fn_

    res = {}
    res["H1 PFE rising"] = score("H1: PFE(14,10) rising (Strategy3 rule)", lambda i: is_rising(pfe_s, i))
    res["H2 EMA50 slope > 0"] = score("H2: EMA50 slope > 0", lambda i: not math.isnan(ema50[i - 1]) and not math.isnan(ema50[i]) and ema50[i] > ema50[i - 1])
    res["H3 close > EMA50"] = score("H3: close > EMA50", lambda i: not math.isnan(ema50[i]) and closes[i] > ema50[i])
    res["H4 last bar up"] = score("H4: close > prev close", lambda i: i > 0 and closes[i] > closes[i - 1])
    res["H5 MACD > signal"] = score("H5: MACD line > signal", lambda i: not math.isnan(macd_line[i]) and not math.isnan(macd_sig[i]) and macd_line[i] > macd_sig[i])
    res["H6 always"] = score("H6: always enter", lambda i: True)
    res["H7 PFE rising & close>EMA50"] = score("H7: PFE rising AND close > EMA50", lambda i: is_rising(pfe_s, i) and not math.isnan(ema50[i]) and closes[i] > ema50[i])

    best = max(res, key=lambda k: res[k][0])
    print(f"\n  best: {best} {res[best]}")
    return res

if __name__ == "__main__":
    main()
