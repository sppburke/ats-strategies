#!/usr/bin/env python3
"""Strategy120a_LIC - FINAL replay (v3): pinned ATR + exits on 60-min bars.

Convention (pinned in diag_atr4.py / replay120a_v2.py):
  * all trades.csv timestamps are on the run clock R; the local file clock is F = R - 1h.
  * entry stamped at R=E executes at the close of the 60-min bar (F: E-2h .. E-1h),
    i.e. file close instant F = E-1h.  entry price == that close (median err 0.75pt,
    98.4% within 5pt).  ATR_used = Wilder ATR(14) over the 60-min bars (TR includes the
    cross-session gap), value AT the entry bar (implied/local median 0.995, 98% within 5%).
  * stop = entry - 4.0*ATR ; target = entry + 1.5*ATR (long only).
  * stops/targets are evaluated on subsequent 60-min FILE bars with Standard fill
    resolution:  open beyond the level -> fill at open; extreme beyond -> fill at level.
    A 60-min bar that touches both uses an order (tested: stop-first vs target-first).
    The oracle stamps the exit at the triggering bar's close (file time).
  * session close = close of the session's final 60-min bar (file 15:00-16:00 on full
    days; the shorter final bar on early-close days).
"""
import csv, datetime, math, os, bisect

HERE = os.path.dirname(os.path.abspath(__file__))
MIN1 = os.path.join(HERE, "NQ_1min.csv")
ORACLE = "/mnt/data/ats-strategies-backtests/2026-11-17/runs/doc_Strategy120a_LIC/trades.csv"
OUT = os.path.join(HERE, "replay120a_v3_results.txt")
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
    lo, hi = min(min1), max(min1)
    bars60 = build_60min_endlabeled(min1)
    close_idx = {b[0]: i for i, b in enumerate(bars60)}
    atr = wilder_atr(bars60, 14)
    # per session day: the final 60-min bar index (last bar of the session)
    last_of_session = {}
    for i, b in enumerate(bars60):
        last_of_session[session_day_of_close(b[0])] = i
    print(f"1-min {len(min1)}  60-min {len(bars60)}")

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

    def et2ct(t):
        return t - datetime.timedelta(hours=1)

    def replay(t, stop_first):
        """Returns (type, exit_file_close_time, price) or (None, None, None)."""
        e_ct = et2ct(t["et"])
        i = close_idx.get(e_ct)
        if i is None or i < 14:
            return None
        a = atr[i]
        if a != a or a <= 0:
            return None
        stop = t["ep"] - STOP_MULT * a
        target = t["ep"] + TARGET_MULT * a
        sday = session_day_of_close(e_ct)
        last_i = last_of_session.get(sday)
        if last_i is None or last_i <= i:
            last_i = len(bars60) - 1
        for j in range(i + 1, min(last_i + 1, len(bars60))):
            k, o, h, l, c = bars60[j]
            stop_hit = o <= stop or l <= stop
            tgt_hit = o >= target or h >= target
            if not stop_hit and not tgt_hit:
                continue
            if stop_hit and tgt_hit:
                if stop_first:
                    rtype, rprice = ("Stop loss", o if o <= stop else stop)
                else:
                    rtype, rprice = ("Profit target", o if o >= target else target)
            elif stop_hit:
                rtype, rprice = "Stop loss", (o if o <= stop else stop)
            else:
                rtype, rprice = "Profit target", (o if o >= target else target)
            return (rtype, k, rprice)
        # session close on the session's final bar
        k, o, h, l, c = bars60[last_i]
        return ("Exit on session close", k, c)

    for label, stop_first in (("stop-first", True), ("target-first", False)):
        n_rep = 0
        ok_type = ok_time = ok_price = ok_all = 0
        type_stat = {}
        mism = []
        for t in rows:
            r = replay(t, stop_first)
            if r is None:
                continue
            rtype, rtime, rprice = r
            n_rep += 1
            type_stat[rtype] = type_stat.get(rtype, 0) + 1
            tmatch = (rtype == t["xs"])
            # oracle exit stamp is on run clock; file-time close of triggering bar
            tmatch_t = (rtime is not None and abs(((rtime + datetime.timedelta(hours=1)) - t["xt"]).total_seconds()) <= 300)
            pmatch = (rprice == rprice and abs(rprice - t["xp"]) <= 1.25)
            ok_type += tmatch; ok_time += tmatch_t; ok_price += pmatch
            ok_all += (tmatch and tmatch_t and pmatch)
            if not (tmatch and tmatch_t and pmatch) and len(mism) < 8:
                mism.append(f"    {t['et']} oracle[{t['xs']}@{t['xp']:.2f}@{t['xt']}] -> "
                            f"replay[{rtype}@{rprice:.2f}@{rtime}]")
        lines.append(f"== {label} ==")
        lines.append(f"trades replayed: {n_rep}")
        lines.append(f"exit TYPE match:        {ok_type}/{n_rep}  ({ok_type/n_rep:.1%})")
        lines.append(f"exit TIME (same 60min bar): {ok_time}/{n_rep}  ({ok_time/n_rep:.1%})")
        lines.append(f"exit PRICE +-1.25:      {ok_price}/{n_rep}  ({ok_price/n_rep:.1%})")
        lines.append(f"all three:              {ok_all}/{n_rep}  ({ok_all/n_rep:.1%})")
        lines.append(f"replayed type counts: {type_stat}")
        lines.append("first mismatches (oracle -> replay):")
        lines.extend(mism)
        lines.append("")

    with open(OUT, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"wrote {OUT}")

if __name__ == "__main__":
    main()
