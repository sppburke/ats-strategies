#!/usr/bin/env python3
"""Pin down the ATR of the Strategy120a_LIC build without its price series.

Method (handoff next step 1):
  * Every oracle "Profit target" exit implies the ATR used at entry: ATR_t = (xp - ep)/1.5
  * Every oracle "Stop loss" exit implies it too:                    ATR_t = (ep - xp)/4
  * For each such trade, t = entry bar = the 60-min bar that CLOSED at the entry timestamp
    (its start = entry time - 1h), on the session day of the entry.
  * Compare the implied ATR series with local ATR variants (Wilder vs SMA, 60-min vs 1-min
    based) by correlation, scale and residual spread. A clean scale factor with tiny
    residuals would identify the build's ATR semantics; no variant fitting would prove the
    price series itself differs (the entry-price offsets already show that).
Also reports, grouped by month:
  * entry price offset = oracle entry - local 1-min close at entry_time-1min
  * session-close exit price vs local close of the session's last 60-min bar
"""
import csv, datetime, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MIN1 = os.path.join(HERE, "NQ_1min.csv")
ORACLE = "/mnt/data/ats-strategies-backtests/2026-11-17/runs/doc_Strategy120a_LIC/trades.csv"
OUT = os.path.join(HERE, "diag_atr_results.txt")

def parse_dt(s, frac=False):
    fmt = "%Y-%m-%d %H:%M:%S.%f" if frac else "%Y-%m-%d %H:%M"
    return datetime.datetime.strptime(s, fmt)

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
        start = m.replace(minute=0)
        b = buckets.get(start)
        if b is None:
            buckets[start] = [o, h, l, c]
        else:
            b[1] = max(b[1], h); b[2] = min(b[2], l); b[3] = c
    return [(s, *buckets[s]) for s in sorted(buckets)]

def session_day_of(d):
    # CME ETH session: a 17:00 bar belongs to the NEXT calendar day's session
    return d + datetime.timedelta(days=1) if d.hour >= 17 else d

def atr_series(vals_tr, period, kind):
    """Wilder or SMA over a TR series (list of floats/NaN)."""
    n = len(vals_tr)
    out = [float("nan")] * n
    if kind == "wilder":
        i = period  # first valid index needs trs[1..period]
        if n <= i:
            return out
        out[i] = sum(vals_tr[1:period + 1]) / period
        for j in range(period + 1, n):
            if math.isnan(vals_tr[j]):
                out[j] = out[j - 1]
            else:
                out[j] = (out[j - 1] * (period - 1) + vals_tr[j]) / period
    else:  # sma
        for j in range(period - 1, n):
            w = vals_tr[j - period + 1: j + 1]
            out[j] = (sum(w) / period) if all(not math.isnan(x) for x in w) else float("nan")
    return out

def wilder_trs_60(bars):
    trs = []
    for i, (s, o, h, l, c) in enumerate(bars):
        if i == 0:
            trs.append(h - l)
        else:
            pc = bars[i - 1][4]
            trs.append(max(h - l, abs(h - pc), abs(l - pc)))
    return trs

def main():
    print("loading local 1-min ...", flush=True)
    min1 = load_1min(MIN1)
    dmin, dmax = min(min1), max(min1)
    bars = build_60min(min1)
    starts = [b[0] for b in bars]
    close_at_start = {b[0]: b[4] for b in bars}
    bars_per_session_day = {}
    for s in starts:
        bars_per_session_day.setdefault(session_day_of(s), []).append(s)
    for k in bars_per_session_day:
        bars_per_session_day[k].sort()

    # ---- ATR variants on local data ----
    print("computing ATR variants ...", flush=True)
    tr60 = wilder_trs_60(bars)
    var = {
        "W60_14w": atr_series(tr60, 14, "wilder"),
        "W60_14s": atr_series(tr60, 14, "sma"),
        "W60_7s":  atr_series(tr60, 7,  "sma"),
        "W60_28s": atr_series(tr60, 28, "sma"),
    }
    # 1-minute-based TR, smoothed by 1-min Wilder/SMA
    tss = sorted(min1)
    tr1 = []
    for i, t in enumerate(tss):
        o, h, l, c = min1[t]
        if i == 0 or t.hour == 17 and (i == 0 or (tss[i - 1].date() != t.date() or tss[i - 1].hour >= 17)):
            tr1.append(h - l)  # session open bar: no prev close
        elif i == 0:
            tr1.append(h - l)
        else:
            po, ph, pl, pc = min1[tss[i - 1]]
            # same session? prev bar must be previous minute
            tr1.append(max(h - l, abs(h - pc), abs(l - pc)))
    var["W1_14w"] = atr_series(tr1, 14, "wilder")
    var["W1_14s"] = atr_series(tr1, 14, "sma")
    # index maps: 60-min bar start -> index in bars; 1-min ts -> index in tss
    i60 = {s: i for i, s in enumerate(starts)}
    i1 = {t: i for i, t in enumerate(tss)}

    # ---- oracle trades in local window ----
    rows = []
    with open(ORACLE) as f:
        r = csv.reader(f); next(r)
        for row in r:
            et = parse_dt(row[6], True)
            xt = parse_dt(row[7], True)
            if not (dmin <= et <= dmax + datetime.timedelta(hours=2)):
                continue
            rows.append({
                "ep": float(row[4]), "xp": float(row[5]),
                "et": et, "xt": xt, "xs": row[9],
            })
    rows.sort(key=lambda t: t["et"])
    print(f"oracle trades in local window: {len(rows)}")

    per_variant = {k: [] for k in var}          # (month, implied, local_at_entry)
    entry_offsets = []                           # (month, et, offset, ep, local_close)
    close_exits = []                             # (month, day, xp, local_last_close)
    n_implied = 0; n_stop = 0; n_target = 0; n_sessclose = 0; n_nohour = 0
    for t in rows:
        month = t["et"].strftime("%Y-%m")
        st = t["et"] - datetime.timedelta(hours=1)          # 60-min bar start
        j = i60.get(st)
        local_close = min1.get(t["et"] - datetime.timedelta(minutes=1), (None,) * 4)[3]
        if j is not None:
            entry_offsets.append((month, t["et"], t["ep"] - local_close if local_close else float("nan"), t["ep"], local_close))
        else:
            n_nohour += 1
        if t["xs"] == "Profit target":
            n_target += 1
            implied = (t["xp"] - t["ep"]) / 1.5
        elif t["xs"] == "Stop loss":
            n_stop += 1
            implied = (t["ep"] - t["xp"]) / 4.0
        elif t["xs"] == "Exit on session close":
            n_sessclose += 1
            day = session_day_of(t["et"])
            lasts = bars_per_session_day.get(day)
            if lasts:
                lc = close_at_start[lasts[-1]]
                close_exits.append((month, day, t["xp"], lc, t["xp"] - lc))
            continue
        else:
            continue
        if math.isnan(implied) or implied <= 0:
            continue
        n_implied += 1
        for k, ser in var.items():
            if k in ("W1_14w", "W1_14s"):
                tm = t["et"] - datetime.timedelta(minutes=1)
                ii = i1.get(tm)
                v = ser[ii] if ii is not None else float("nan")
            elif j is None:
                v = float("nan")
            else:
                v = ser[j]
            per_variant[k].append((month, implied, v))

    # ---- compare ----
    def stats(months_pairs):
        xs = [p[1] for p in months_pairs if not math.isnan(p[2])]
        return xs
    lines = []
    lines.append(f"oracle trades in local window: {len(rows)}  (target {n_target}, stop {n_stop}, session-close {n_sessclose}, implied {n_implied}, entry hour not on the hour {n_nohour})")
    lines.append("")
    for k in ("W60_14w", "W60_14s", "W60_7s", "W60_28s", "W1_14w", "W1_14s"):
        data = [(p[1], p[2]) for p in per_variant[k]]
        data = [(a, b) for a, b in data if not math.isnan(a) and not math.isnan(b) and a > 0 and b > 0]
        n = len(data)
        if n == 0:
            lines.append(f"{k:10s}: no paired data")
            continue
        a = [d[0] for d in data]; b = [d[1] for d in data]
        ma, mb = sum(a) / n, sum(b) / n
        cov = sum((x - ma) * (y - mb) for x, y in data)
        sa = math.sqrt(sum((x - ma) ** 2 for x in a)); sb = math.sqrt(sum((y - mb) ** 2 for y in b))
        corr = cov / (sa * sb) if sa and sb else float("nan")
        scale = sum(x * y for x, y in data) / sum(y * y for y in b)   # least squares implied = scale*local
        ratios = [x / y for x, y in data]
        rs = sorted(ratios)
        med = rs[n // 2]
        p10, p90 = rs[n // 10], rs[9 * n // 10]
        within5 = sum(1 for r in rs if abs(r - 1) < 0.05) / n
        within15 = sum(1 for r in rs if abs(r - 1) < 0.15) / n
        lines.append(f"{k:10s}: n={n:5d}  corr={corr:7.4f}  LS-scale(implied/local)={scale:7.4f}  "
                     f"ratio median={med:7.4f} p10={p10:7.4f} p90={p90:7.4f}  within5%={within5:.1%} within15%={within15:.1%}")

    # per-month stability of the implied/local ratio (best variant = Wilder 60)
    lines.append("")
    lines.append("implied / local(W60_14w) ratio by month:")
    bymonth = {}
    for m, imp, loc in per_variant["W60_14w"]:
        if not math.isnan(loc) and loc > 0:
            bymonth.setdefault(m, []).append(imp / loc)
    prev = None
    for m in sorted(bymonth):
        v = sorted(bymonth[m])
        med = v[len(v) // 2]
        lines.append(f"  {m}: n={len(v):4d}  ratio median={med:7.4f} p10={v[len(v)//10] if len(v)>9 else float('nan'):7.4f} p90={v[9*len(v)//10] if len(v)>9 else float('nan'):7.4f}")

    # entry offset by month
    lines.append("")
    lines.append("entry price offset (oracle - local 1-min close at entry-1min) by month:")
    offm = {}
    for m, et, off, ep, lc in entry_offsets:
        if not math.isnan(off):
            offm.setdefault(m, []).append(off)
    for m in sorted(offm):
        v = sorted(offm[m])
        n = len(v)
        lines.append(f"  {m}: n={n:4d}  offset median={v[n//2]:9.2f} min={v[0]:9.2f} max={v[-1]:9.2f}")

    # session-close exit offset by month
    lines.append("")
    lines.append("session-close exit offset (oracle - local close of session's last 60-min bar) by month:")
    cm = {}
    for m, day, xp, lc, off in close_exits:
        cm.setdefault(m, []).append(off)
    for m in sorted(cm):
        v = sorted(cm[m])
        n = len(v)
        lines.append(f"  {m}: n={n:4d}  offset median={v[n//2]:9.2f} min={v[0]:9.2f} max={v[-1]:9.2f}")

    with open(OUT, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"\nwrote {OUT}")

if __name__ == "__main__":
    main()
