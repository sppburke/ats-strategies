#!/usr/bin/env python3
"""Strategy120a_LIC - corrected, consolidated replication (resolves the handoff's
'Next steps' 1-3).

CORRECTIONS vs the handoff / earlier scripts:
  (1) 60-min bars must aggregate ALL 60 one-minute bars of the hour. The earlier
      build_60min() kept only the :00-labeled 1-min bar, i.e. one 1-min bar per hour,
      which deflated the ATR by ~sqrt(60)/~... -> the '1.8x off' ATR was a bug.
  (2) The run's timestamps are US-EASTERN; the local NQ_1min.csv timestamps are
      US-CENTRAL. ET = CT + 1h EXACTLY all year (both zones shift on the same DST
      dates), so converting a run timestamp to the file's clock is a clean -1h.
      The handoff compared run ET times against the CT file with no shift, so it
      compared prices ~1h apart and concluded 'local does not match' (1/1219).

MODEL (validated below against the oracle):
  * entry at run time E (ET) executes at the CLOSE of the 60-min signal bar whose
    close is at (E - 1h) in CT.  entry price == that bar's close.
  * ATR = Wilder ATR(14) over the true 60-min bars, TR = max(H-L, |H-pC|, |L-pC|)
    (includes the cross-session gap); the value USED is the one AT the signal bar.
  * stop  = entry - 4.0*ATR ;  target = entry + 1.5*ATR   (EnableShort=False, long only).
  * exits replayed on 1-min CT bars after the entry: stop if low<=stop, target if
    high>=target (Standard fill resolution, fill at the level), else session close
    = close of the session's final 1-min bar (16:00 CT, or 15:59).
  * one entry per session day (verified: 2028 distinct session days for 2442 trades,
    at most 2 per day; the 19:00-ET entries are the globex-open bar 17:00-18:00 CT).

Output: replay120a_v2_results.txt
"""
import csv, datetime, math, os, bisect

HERE = os.path.dirname(os.path.abspath(__file__))
MIN1 = os.path.join(HERE, "NQ_1min.csv")
ORACLE = "/mnt/data/ats-strategies-backtests/2026-11-17/runs/doc_Strategy120a_LIC/trades.csv"
OUT = os.path.join(HERE, "replay120a_v2_results.txt")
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

def session_day_of_close(c):
    d = c.date()
    return d + datetime.timedelta(days=1) if c.hour >= 17 else d

def main():
    print("loading ...", flush=True)
    min1 = load_1min(MIN1)
    tss = sorted(min1)
    lo, hi = min(min1), max(min1)
    bars60 = build_60min_endlabeled(min1)
    close_idx = {b[0]: i for i, b in enumerate(bars60)}
    atr = wilder_atr(bars60, 14)
    print(f"1-min {len(tss)}  60-min {len(bars60)}  ATR valid from idx 14")

    rows = []
    with open(ORACLE) as f:
        r = csv.reader(f); next(r)
        for row in r:
            et = datetime.datetime.strptime(row[6], "%Y-%m-%d %H:%M:%S.%f")
            xt = datetime.datetime.strptime(row[7], "%Y-%m-%d %H:%M:%S.%f")
            if not (lo <= et <= hi + datetime.timedelta(hours=2)):
                continue
            rows.append({"ep": float(row[4]), "xp": float(row[5]),
                         "et": et, "xt": xt, "xs": row[9]})
    rows.sort(key=lambda t: t["et"])
    print(f"oracle trades in local window: {len(rows)}")
    lines = []

    def et2ct(t):  # run Eastern -> file Central
        return t - datetime.timedelta(hours=1)

    # ---------- (1) entry price + ATR validation ----------
    ep_err, atr_ratio = [], []
    n_valid = 0
    for t in rows:
        e_ct = et2ct(t["et"])
        i = close_idx.get(e_ct)
        if i is None or i < 14:
            continue
        c = bars60[i][4]                 # entry price = signal bar close
        a = atr[i]
        if a != a or a <= 0:
            continue
        n_valid += 1
        ep_err.append(t["ep"] - c)
        if t["xs"] == "Profit target":
            imp = (t["xp"] - t["ep"]) / TARGET_MULT
        elif t["xs"] == "Stop loss":
            imp = (t["ep"] - t["xp"]) / STOP_MULT
        else:
            continue
        if imp > 0:
            atr_ratio.append(imp / a)

    def med(v):
        v = sorted(x for x in v if x == x)
        return v[len(v)//2] if v else float("nan")
    ae = sorted(abs(x) for x in ep_err)
    m = len(ae)
    ar = sorted(atr_ratio)
    na = len(ar)
    lines.append("== (1) ENTRY PRICE + ATR (run ET -> file CT, true 60-min bars, Wilder ATR(14) at signal bar) ==")
    lines.append(f"trades with a valid signal bar: {n_valid}")
    lines.append(f"entry price - signal bar close:  median |err|={med(ae):.2f}  "
                 f"p10={ae[m//10]:.2f} p90={ae[9*m//10]:.2f}  "
                 f"|err|<=1: {sum(1 for x in ae if x<=1)/m:.1%}  <=5: {sum(1 for x in ae if x<=5)/m:.1%}  "
                 f"<=25: {sum(1 for x in ae if x<=25)/m:.1%}")
    lines.append(f"implied ATR / local ATR:         median={med(ar):.4f}  p10={ar[na//10]:.4f} p90={ar[9*na//10]:.4f}  "
                 f"within 5%: {sum(1 for x in ar if abs(x-1)<0.05)/na:.1%}  within 10%: {sum(1 for x in ar if abs(x-1)<0.10)/na:.1%}")

    # ---------- (2) full exit replay ----------
    def bars_between(a, b):
        i = bisect.bisect_right(tss, a); j = bisect.bisect_left(tss, b)
        return tss[i:j]

    n_rep = 0
    ok_type = ok_time = ok_price = 0
    type_stat = {}
    mism = []
    for t in rows:
        e_ct = et2ct(t["et"])
        x_ct = et2ct(t["xt"])
        i = close_idx.get(e_ct)
        if i is None or i < 14:
            continue
        a = atr[i]
        if a != a or a <= 0:
            continue
        n_rep += 1
        stop = t["ep"] - STOP_MULT * a
        target = t["ep"] + TARGET_MULT * a
        seg = bars_between(e_ct, e_ct + datetime.timedelta(hours=30))
        stop_hit = target_hit = None
        for tb in seg:
            o, h, l, c = min1[tb]
            if stop_hit is None and l <= stop:
                stop_hit = (tb, stop)
            if target_hit is None and h >= target:
                target_hit = (tb, target)
            if stop_hit and target_hit:
                break
        if stop_hit and (target_hit is None or stop_hit[0] <= target_hit[0]):
            rtype, rtime, rprice = "Stop loss", stop_hit[0], stop_hit[1]
        elif target_hit:
            rtype, rtime, rprice = "Profit target", target_hit[0], target_hit[1]
        else:
            # session close: final 1-min bar of the session
            sday = session_day_of_close(e_ct)
            last = None
            for cand in (datetime.datetime.combine(sday, datetime.time(16, 0)),
                         datetime.datetime.combine(sday, datetime.time(15, 59))):
                if cand in min1 and cand > e_ct:
                    last = cand; break
            if last is None:
                k = bisect.bisect_right(tss, datetime.datetime.combine(sday, datetime.time(16, 0)))
                if k > bisect.bisect_right(tss, e_ct):
                    last = tss[k-1]
            rtype = "Exit on session close"
            rtime = last
            rprice = min1[last][3] if last else float("nan")
        type_stat[rtype] = type_stat.get(rtype, 0) + 1
        tmatch = (rtype == t["xs"])
        tmatch_t = (rtime is not None and abs((rtime - x_ct).total_seconds()) <= 90)
        pmatch = (rprice == rprice and abs(rprice - t["xp"]) <= 1.25)
        ok_type += tmatch; ok_time += tmatch_t; ok_price += pmatch
        if not (tmatch and tmatch_t and pmatch) and len(mism) < 10:
            mism.append(f"  {t['et']} oracle[{t['xs']}@{t['xp']:.2f}@{t['xt']}] -> replay[{rtype}@{rprice:.2f}@{rtime}]")

    lines.append("")
    lines.append("== (2) FULL EXIT REPLAY (pinned ATR; run ET -> file CT) ==")
    lines.append(f"trades replayed: {n_rep}")
    lines.append(f"exit TYPE match:   {ok_type}/{n_rep}  ({ok_type/n_rep:.1%})")
    lines.append(f"exit TIME +-90s:   {ok_time}/{n_rep}  ({ok_time/n_rep:.1%})")
    lines.append(f"exit PRICE +-1.25: {ok_price}/{n_rep}  ({ok_price/n_rep:.1%})")
    lines.append(f"replayed type counts: {type_stat}")
    lines.append("first mismatches (oracle -> replay):")
    lines.extend(mism)

    with open(OUT, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"wrote {OUT}")

if __name__ == "__main__":
    main()
