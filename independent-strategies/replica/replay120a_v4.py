#!/usr/bin/env python3
"""Strategy120a_LIC - FINAL pinned replay (v4).

PINNED CONVENTIONS (see STRATEGY120a_FINDINGS.md):
  * trades.csv timestamps: run clock R.  Local file timestamps: file clock F.
    F = R - 1h, year-round (both US zones, shared DST dates).
  * Entry stamped at R=E executes at the close of the 60-min entry bar (R: E-1h..E),
    price = that bar's close (the 2-tick entry slippage accounts for the residual
    ~0.75pt median).
  * ATR_used = Wilder ATR(14) over the 60-min bars, TR = max(H-L,|H-pC|,|L-pC|),
    value on the bar PRECEDING the entry bar (bar R: E-2h..E-1h).
  * stop = ep - 4.0*ATR ; target = ep + 1.5*ATR (long only).
  * exits on subsequent 60-min bars (Standard fill resolution): fill at the level when
    the extreme crosses, at the open when the open is beyond; both-crossed bar:
    stop-first and target-first tested.  Session close: close of the session's final
    60-min bar (file 15:00-16:00 normally; 12:00/12:15 on early closes).
  * the build re-enters on the same session day after a position has closed.
"""
import csv, datetime, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
MIN1 = os.path.join(HERE, "NQ_1min.csv")
ORACLE = "/mnt/data/ats-strategies-backtests/2026-11-17/runs/doc_Strategy120a_LIC/trades.csv"
OUT = os.path.join(HERE, "replay120a_v4_results.txt")
STOP_MULT, TARGET_MULT = 4.0, 1.5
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
    bars = build_60min_endlabeled(min1)
    close_idx = {b[0]: i for i, b in enumerate(bars)}
    n = len(bars)
    atr = wilder_atr(bars, 14)
    last_of_session = {}
    for i, b in enumerate(bars):
        last_of_session[session_day_of_close(b[0])] = i
    print(f"1-min {len(min1)}  60-min {n}")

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
    print(f"oracle trades in window: {len(rows)}")
    lines = []

    def replay(t, a_off, stop_first):
        i = close_idx.get(t["et"] - H1)          # entry bar (file clock)
        if i is None or i - a_off < 14:
            return None
        a = atr[i - a_off]
        if a != a or a <= 0:
            return None
        stop = t["ep"] - STOP_MULT * a
        target = t["ep"] + TARGET_MULT * a
        sday = session_day_of_close(bars[i][0])
        last_i = last_of_session.get(sday)
        if last_i is None or last_i <= i:
            last_i = n - 1
        for j in range(i + 1, min(last_i + 1, n)):
            k, o, h, l, c = bars[j]
            stop_hit = o <= stop or l <= stop
            tgt_hit = o >= target or h >= target
            if not stop_hit and not tgt_hit:
                continue
            if stop_hit and tgt_hit:
                if stop_first:
                    rtype, rprice = "Stop loss", (o if o <= stop else stop)
                else:
                    rtype, rprice = "Profit target", (o if o >= target else target)
            elif stop_hit:
                rtype, rprice = "Stop loss", (o if o <= stop else stop)
            else:
                rtype, rprice = "Profit target", (o if o >= target else target)
            return (rtype, k, rprice)
        k, o, h, l, c = bars[last_i]
        return ("Exit on session close", k, c)

    # per-trade verification ledger for the pinned config (ATR @ entry bar, stop-first)
    import os as _os
    led = _os.path.join(HERE, "replay120a_v4_ledger.csv")
    with open(led, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["entry_stamp_run", "entry_stamp_file", "oracle_ep", "replay_entry_bar_close", "ep_diff_pts",
                    "oracle_atr_implied", "local_atr_entry_bar", "atr_ratio",
                    "oracle_exit", "replay_exit", "oracle_exit_stamp", "replay_exit_bar_close_file",
                    "oracle_xp", "replay_xp", "xp_diff_pts", "type_ok", "bar_ok", "price_ok_1.25", "price_ok_5"])
        for t in rows:
            r = replay(t, 0, True)
            i = close_idx.get(t["et"] - H1)
            if r is None or i is None or i < 15:
                continue
            rtype, rclose, rprice = r
            a = atr[i]
            k, o, h, l, c = bars[i]
            if t["xs"] == "Profit target":
                imp = (t["xp"] - t["ep"]) / TARGET_MULT
            elif t["xs"] == "Stop loss":
                imp = (t["ep"] - t["xp"]) / STOP_MULT
            else:
                imp = float("nan")
            w.writerow([t["et"].strftime("%Y-%m-%d %H:%M"), (t["et"] - H1).strftime("%Y-%m-%d %H:%M"),
                        f"{t['ep']:.2f}", f"{c:.2f}", f"{t['ep']-c:.2f}",
                        f"{imp:.2f}" if imp == imp else "", f"{a:.2f}",
                        f"{imp/a:.4f}" if (imp == imp and a > 0) else "",
                        t["xs"], rtype, t["xt"].strftime("%Y-%m-%d %H:%M"),
                        rclose.strftime("%Y-%m-%d %H:%M"),
                        f"{t['xp']:.2f}", f"{rprice:.2f}", f"{rprice-t['xp']:.2f}",
                        int(rtype == t["xs"]), int(rclose == t["xt"]),
                        int(abs(rprice - t["xp"]) <= 1.25), int(abs(rprice - t["xp"]) <= 5.0)])
    lines.insert(0, f"per-trade ledger: {led}")

    for a_off, name in ((1, "ATR @ bar before entry"), (0, "ATR @ entry bar")):
        for stop_first in (True, False):
            n_rep = ok_type = ok_bar = ok_p1 = ok_p5 = ok_all = 0
            type_stat = {}
            by_year = {}
            for t in rows:
                r = replay(t, a_off, stop_first)
                if r is None:
                    continue
                rtype, rclose, rprice = r
                n_rep += 1
                type_stat[rtype] = type_stat.get(rtype, 0) + 1
                tmatch = (rtype == t["xs"])
                bmatch = (rclose == t["xt"])                # exit stamp is on the file clock (pinned: 379/380 session-close prices = file close at the stamp)
                p1 = abs(rprice - t["xp"]) <= 1.25
                p5 = abs(rprice - t["xp"]) <= 5.0
                ok_type += tmatch; ok_bar += bmatch; ok_p1 += p1; ok_p5 += p5
                ok_all += (tmatch and bmatch and p1)
                y = t["et"].year
                d = by_year.setdefault(y, [0, 0])
                d[0] += 1; d[1] += tmatch
            lines.append(f"== {name} | {'stop-first' if stop_first else 'target-first'} ==")
            lines.append(f"replayed {n_rep}")
            lines.append(f"  exit TYPE match:       {ok_type:5d} ({ok_type/n_rep:5.1%})")
            lines.append(f"  exit SAME 60-min bar:  {ok_bar:5d} ({ok_bar/n_rep:5.1%})")
            lines.append(f"  exit PRICE +-1.25:     {ok_p1:5d} ({ok_p1/n_rep:5.1%})")
            lines.append(f"  exit PRICE +-5.0:      {ok_p5:5d} ({ok_p5/n_rep:5.1%})")
            lines.append(f"  all (type+bar+price):  {ok_all:5d} ({ok_all/n_rep:5.1%})")
            lines.append(f"  replayed types: {type_stat}")
            lines.append("  year    n   type-match")
            for y in sorted(by_year):
                d = by_year[y]
                lines.append(f"  {y}   {d[0]:4d}   {d[1]:4d} ({d[1]/d[0]:5.1%})")
            lines.append("")

    with open(OUT, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"wrote {OUT}")

if __name__ == "__main__":
    main()
