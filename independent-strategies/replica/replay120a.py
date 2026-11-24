#!/usr/bin/env python3
"""Full mechanics replay of the Strategy120a_LIC oracle on the local NQ 1-min window,
using the pinned ATR semantics and an ET(run) <-> CT(file) clock conversion.

Model (established in diag_atr4.py):
  * run timestamps are US-Eastern; the local file timestamps are US-Central.
  * a run entry at time E_run executes at the CLOSE of the 60-min signal bar, i.e. at
    E_ct = E_run - (ET-CT offset).  The signal bar = the 60-min block closing at E_ct.
  * ATR = Wilder ATR(14) over 60-min bars (TR includes the cross-session gap), value at
    the signal bar.  stop = entry - 4*ATR; target = entry + 1.5*ATR.
  * exits evaluated on subsequent 1-min bars (Standard fill resolution):
      stop:   first 1-min bar with low  <= stop   -> exit at stop
      target: first 1-min bar with high >= target -> exit at target
      (if a bar touches both, the oracle's own exit signal is the arbiter; we record both)
      session close: last 1-min close of the session (15:59 CT bar, session 17:00->16:00)
  * one entry per session day; entries happen at the FIRST qualifying bar of the session
    (the signal itself is the unknown piece - we only replay the mechanics here, taking
    the oracle's entry times/prices as given).

Checks: for every oracle trade in the local window, does the replayed exit
(type / time / price) match the oracle?  This validates the whole exit machinery
independent of the entry signal.
"""
import csv, datetime, math, os, bisect

HERE = os.path.dirname(os.path.abspath(__file__))
MIN1 = os.path.join(HERE, "NQ_1min.csv")
ORACLE = "/mnt/data/ats-strategies-backtests/2026-11-17/runs/doc_Strategy120a_LIC/trades.csv"
OUT = os.path.join(HERE, "replay120a_results.txt")

TICK = 0.25
STOP_MULT = 4.0
TARGET_MULT = 1.5

def load_1min(path):
    bars = {}
    with open(path) as f:
        r = csv.reader(f); next(r)
        for row in r:
            ts = datetime.datetime.strptime(row[0], "%Y-%m-%d %H:%M")
            bars[ts] = (float(row[1]), float(row[2]), float(row[3]), float(row[4]))
    return bars

def close_of_60(label):
    if label.minute == 0:
        return label
    return label.replace(minute=0) + datetime.timedelta(hours=1)

def build_60min_endlabeled(min1):
    buckets = {}
    order = []
    for t in sorted(min1):
        o, h, l, c = min1[t]
        key = close_of_60(t)
        if key not in buckets:
            buckets[key] = [o, h, l, c]; order.append(key)
        else:
            b = buckets[key]
            b[1] = max(b[1], h); b[2] = min(b[2], l); b[3] = c
    return [(key, *buckets[key]) for key in order]

def wilder_atr(bars, period=14):
    n = len(bars)
    out = [float("nan")] * n
    if n <= period:
        return out
    trs = []
    for i, (k, o, h, l, c) in enumerate(bars):
        if i == 0:
            trs.append(h - l)
        else:
            pc = bars[i - 1][4]
            trs.append(max(h - l, abs(h - pc), abs(l - pc)))
    out[period] = sum(trs[1:period + 1]) / period
    for j in range(period + 1, n):
        out[j] = (out[j - 1] * (period - 1) + trs[j]) / period
    return out

def session_day_of_close(c):
    """CT session day for a bar that closes at c: closes 17:00-23:00 -> next day; 00:00-16:00 -> same."""
    d = c.date()
    return d + datetime.timedelta(days=1) if c.hour >= 17 else d

def main():
    print("loading ...", flush=True)
    min1 = load_1min(MIN1)
    tss = sorted(min1)
    dmin, dmax = min1 and (min(min1), max(min1))
    bars60 = build_60min_endlabeled(min1)
    close_idx = {b[0]: i for i, b in enumerate(bars60)}
    atr = wilder_atr(bars60, 14)
    print(f"1-min: {len(tss)}  60-min: {len(bars60)}")

    def bars_between(a, b):
        i = bisect.bisect_right(tss, a); j = bisect.bisect_left(tss, b)
        return tss[i:j]

    rows = []
    with open(ORACLE) as f:
        r = csv.reader(f); next(r)
        for row in r:
            et = datetime.datetime.strptime(row[6], "%Y-%m-%d %H:%M:%S.%f")
            xt = datetime.datetime.strptime(row[7], "%Y-%m-%d %H:%M:%S.%f")
            if not (dmin <= et <= dmax + datetime.timedelta(hours=2)):
                continue
            rows.append({"ep": float(row[4]), "xp": float(row[5]),
                         "et": et, "xt": xt, "xs": row[9]})
    rows.sort(key=lambda t: t["et"])
    print(f"oracle trades in local window: {len(rows)}")

    lines = []
    n_ok_type = n_ok_time = n_ok_price = 0
    n_done = 0
    type_stat = {}; mismatches = []
    for t in rows:
        et_run = t["et"]                      # ET wall time
        e_ct = et_run - datetime.timedelta(hours=1)   # CT wall time = entry execution = signal bar close
        i_sig = close_idx.get(e_ct)
        if i_sig is None:
            type_stat["no_signal_bar"] = type_stat.get("no_signal_bar", 0) + 1
            continue
        a = atr[i_sig]
        if a != a or a <= 0:
            type_stat["atr_warmup"] = type_stat.get("atr_warmup", 0) + 1
            continue
        n_done += 1
        stop = t["ep"] - STOP_MULT * a
        target = t["ep"] + TARGET_MULT * a
        # replay on 1-min bars strictly after e_ct
        seg = bars_between(e_ct, e_ct + datetime.timedelta(hours=26))
        stop_hit = target_hit = None
        hit = None
        for tb in seg:
            o, h, l, c = min1[tb]
            if stop_hit is None and l <= stop:
                stop_hit = (tb, stop)
            if target_hit is None and h >= target:
                target_hit = (tb, target)
            if stop_hit and target_hit:
                break
        # session close: last 1-min bar of the session containing e_ct
        # (the session's final bar is the one labeled 16:00, or 15:59 if the 16:00 bar is missing)
        sday = session_day_of_close(e_ct)
        sess_end = datetime.datetime.combine(sday, datetime.time(16, 0))
        last = None
        for cand in (datetime.datetime.combine(sday, datetime.time(16,0)), datetime.datetime.combine(sday, datetime.time(15,59))):
            if cand in min1 and cand > e_ct:
                last = cand
                break
        if last is None:
            i = bisect.bisect_right(tss, sess_end)
            j = bisect.bisect_right(tss, e_ct)
            if i > j:
                last = tss[i - 1]
        # decide replayed exit: earliest of stop/target; if oracle says session close and no hit before sess_end
        hit = None
        if stop_hit and (target_hit is None or stop_hit[0] < target_hit[0] or
                         (stop_hit[0] == target_hit[0] and t["xs"] == "Stop loss")):
            if stop_hit and (target_hit is None or stop_hit[0] <= target_hit[0]):
                hit = ("Stop loss", stop_hit[0], stop_hit[1])
        elif target_hit:
            hit = ("Profit target", target_hit[0], target_hit[1])
        if hit is None:
            hit = ("Exit on session close", last, (min1[last][3] if last else float("nan")))
        rtype, rtime, rprice = hit
        t_match = rtype == t["xs"]
        time_match = abs((rtime - t["xt"]).total_seconds()) <= 90 if rtime else False
        price_match = abs(rprice - t["xp"]) <= 1.25
        n_ok_type += t_match; n_ok_time += time_match; n_ok_price += price_match
        type_stat[rtype + " (replayed)"] = type_stat.get(rtype + " (replayed)", 0) + 1
        if not (t_match and time_match and price_match) and len(mismatches) < 12:
            mismatches.append(f"  {t['et']} {t['xs']}@{t['xp']:.2f} -> replay {rtype}@{rprice:.2f} t={rtime}")
    lines.append(f"trades replayed: {n_done}")
    lines.append(f"exit type match:      {n_ok_type}/{n_done}  ({n_ok_type/max(n_done,1):.1%})")
    lines.append(f"exit time  +-90s:     {n_ok_time}/{n_done}  ({n_ok_time/max(n_done,1):.1%})")
    lines.append(f"exit price <=1.25:    {n_ok_price}/{n_done}  ({n_ok_price/max(n_done,1):.1%})")
    lines.append(f"counts: {type_stat}")
    lines.append("first mismatches (oracle -> replay):")
    lines.extend(mismatches)
    with open(OUT, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"wrote {OUT}")

if __name__ == "__main__":
    main()
