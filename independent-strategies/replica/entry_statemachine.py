#!/usr/bin/env python3
"""Strategy120a - the entry rule is a time-gated, once-per-calendar-day state machine
(2026-11-24; supersedes the "entry signal not recoverable" conclusion of
STRATEGY120a_FINDINGS.md).

SPEC (published or UI-visible only - no build internals):
  * the author's post: "One Trade Per Day"; "built to enter at the 9:30 AM ET market open",
    read in the platform's time zone; on a Central platform set Entry Hour/Minute to 8:30
    (content/strategy-descriptions/2026-06-21-automated-trading-strategy-120-this/index.md:3,177-179)
  * the keyed build's parameter panel as any licensee sees it in the Strategy Analyzer:
    EntryHour 8, EntryMinute 30, AtrPeriod 14, StopAtrMult 4, TargetAtrMult 1.5,
    MaxBarsInTrade 5, EnableLong True, EnableShort False, FallbackStopTicks 640,
    FallbackTargetTicks 240, EnableRegimeFilter False, RegimeEmaPeriod 50.
MEASURED AGAINST: the licensee's own Strategy Analyzer run of the keyed build (oracle
trades.csv, 2026-11-17). The oracle only scores fixed readings of the spec; nothing is fitted.

CLOCK: NinjaTrader on a7-max runs on US Central and the 1-min file is Central, end-labeled.
NinjaTrader stamps a historical market-order fill at the close of the bar it fills in (the
bar after the signal bar), so an entry stamped E was signalled on the bar closing at E - 1h.
That 1-hour offset is fill-bar stamping, not a time-zone difference: exits and session closes
carry the same Central stamps (16:00; 12:15 on early closes).

THE RULE (V1L), evaluated in OnBarUpdate at each 60-min bar close:
    if flat and ToTime(Time[0]) >= 08:30 and Time[0].Date != lastEntryDate:
        stop   = Close[0] - StopAtrMult   * ATR(14)[0]      (rounded to tick)
        target = Close[0] + TargetAtrMult * ATR(14)[0]
        EnterLong(); lastEntryDate = Time[0].Date
  On a session's last bar NinjaTrader drops the entry (exit on session close) but the date is
  still used. Because the time test is a plain >= on the bar-close clock, it also passes on the
  18:00-23:00 evening bars, so a calendar date with no entry yet enters on the first bar of
  the evening session: every Sunday, and every day spent holding the previous evening's trade.

TESTS
  A  entry rule, conditional on the oracle's own position history (exit-model errors cannot
     propagate). After each oracle exit each variant predicts the next signal bar:
       V1L the rule above            V1  as V1L, ignoring the last-bar date use
       V2  a date is used up whenever the time test passes, even in a position
       V3  one entry per CME session  V0  no daily limit
  C  fill and exit model (entry fill = next open + 2 ticks; stop/target base)
  D  does MaxBarsInTrade = 5 ever bind?
  E  session-close exit price vs the last bar's close
  B  free-running simulation, trade by trade against the oracle
"""
import csv
import datetime as dt
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
MIN1 = os.path.join(HERE, "NQ_1min.csv")
ORACLE = "/mnt/data/ats-strategies-backtests/2026-11-17/runs/doc_Strategy120a_LIC/trades.csv"
H1 = dt.timedelta(hours=1)
TICK = 0.25
SLIP = 2 * TICK                    # Strategy Analyzer slippage: 2 ticks (market and stop orders)
POINT_VALUE = 20.0                 # NQ
ENTRY_T = dt.time(8, 30)           # panel: EntryHour 8, EntryMinute 30 (Central platform)
ATR_P, STOP_M, TGT_M = 14, 4.0, 1.5
WARMUP = 300                       # first bars of the local file: NT's ATR there carries 2019+ history
CLOSE = "Exit on session close"


def sday(t):
    """CME session day of a Central timestamp (the session opens at 17:00)."""
    return t.date() + dt.timedelta(days=1) if t.hour >= 17 else t.date()


def close_of_60(t):
    return t if t.minute == 0 else t.replace(minute=0) + H1


def rtick(x):
    return round(x / TICK) * TICK


def load_bars():
    rows = []
    with open(MIN1) as f:
        r = csv.reader(f)
        next(r)                                        # this file does have a header
        for x in r:
            rows.append((dt.datetime.strptime(x[0], "%Y-%m-%d %H:%M"),
                         float(x[1]), float(x[2]), float(x[3]), float(x[4])))
    rows.sort()
    end = {}
    for t, *_ in rows:
        end[sday(t)] = t                               # last minute of each session
    buckets, order = {}, []
    for t, o, h, l, c in rows:
        k = close_of_60(t)
        e = end[sday(t)]
        if e.minute and e.hour < 15 and k > e:         # early close: NT ends the bar at the session end
            k = e
        b = buckets.get(k)
        if b is None:
            buckets[k] = [o, h, l, c]
            order.append(k)
        else:
            b[1] = max(b[1], h)
            b[2] = min(b[2], l)
            b[3] = c
    return [(k, *buckets[k]) for k in order]


def nt_atr(bars):
    """NinjaTrader 8's ATR: running average over min(CurrentBar+1, Period), then Wilder."""
    out = []
    for i, (_, o, h, l, c) in enumerate(bars):
        if i == 0:
            out.append(h - l)
            continue
        pc = bars[i - 1][4]
        tr = max(abs(l - pc), h - l, abs(h - pc))
        n = min(i + 1, ATR_P)
        out.append(((n - 1) * out[-1] + tr) / n)
    return out


def load_oracle():
    T = []
    with open(ORACLE) as f:
        for x in csv.reader(f):
            if not x or not x[0].strip().isdigit():
                continue                               # the dump has NO header: line 1 is trade #0
            T.append(dict(n=int(x[0]), ep=float(x[4]), xp=float(x[5]),
                          e=dt.datetime.strptime(x[6], "%Y-%m-%d %H:%M:%S.%f"),
                          x=dt.datetime.strptime(x[7], "%Y-%m-%d %H:%M:%S.%f"),
                          xs=x[9], pnl=float(x[10])))
    T.sort(key=lambda t: t["e"])
    return T


def simulate(bars, atr, lab, is_last, base="signal close", close_slip=SLIP, last_bar_uses_date=True):
    """Free-running 120a. Per bar: pending entry fills at the open; stop/target fill inside the
    bar (Standard fills; at the open if it gaps through; stop-first if both); OnBarUpdate runs
    (still long on a bar that ends in the session-close exit); then the session-close exit."""
    trades, pos, pending, last_date = [], None, None, None
    for j in range(1, len(bars)):
        k, o, h, l, c = bars[j]
        if pending is not None:
            s, pending = pending, None
            ep = o + SLIP
            B = bars[s][4] if base == "signal close" else ep
            pos = dict(s=s, f=j, ep=ep, stop=rtick(B - STOP_M * atr[s]), tgt=rtick(B + TGT_M * atr[s]))
        if pos is not None:
            stop, tgt, xp = pos["stop"], pos["tgt"], None
            if j > pos["f"] and o <= stop:
                xp, xs = o - SLIP, "Stop loss"
            elif j > pos["f"] and o >= tgt:
                xp, xs = o, "Profit target"
            elif l <= stop:
                xp, xs = stop - SLIP, "Stop loss"
            elif h >= tgt:
                xp, xs = tgt, "Profit target"
            if xp is not None:
                trades.append(dict(e=lab[pos["f"]], x=k, ep=pos["ep"], xp=xp, xs=xs))
                pos = None
        if (pos is None and pending is None
                and lab[j].time() >= ENTRY_T and lab[j].date() != last_date):
            if j in is_last:
                if last_bar_uses_date:
                    last_date = lab[j].date()          # EnterLong on the last bar: dropped, date used
            else:
                pending, last_date = j, lab[j].date()
        if pos is not None and j in is_last:
            trades.append(dict(e=lab[pos["f"]], x=k, ep=pos["ep"], xp=c - close_slip, xs=CLOSE))
            pos = None
    return trades


def main():
    bars = load_bars()
    atr = nt_atr(bars)
    lab = [b[0] for b in bars]
    idx = {t: i for i, t in enumerate(lab)}
    sd = [sday(t) for t in lab]
    last_i = {}
    for i, d in enumerate(sd):
        last_i[d] = i
    is_last = set(last_i.values())
    T = load_oracle()
    print(f"oracle trades: {len(T)}  ({T[0]['e']} .. {T[-1]['e']})")
    print(f"oracle exit names: {dict(Counter(t['xs'] for t in T))}")
    print(f"60-min bars: {len(bars)}  ({lab[0]} .. {lab[-1]})")

    # ---- TEST A: entry rule, conditional on the oracle's own history -------------------
    ttest = lambda j: lab[j].time() >= ENTRY_T
    res = {v: Counter() for v in ("V1L", "V1", "V2", "V3", "V0")}
    misses = {v: [] for v in res}
    skipped = 0
    for a, b in zip(T, T[1:]):
        sa, sb, xa = idx.get(a["e"] - H1), idx.get(b["e"] - H1), idx.get(a["x"])
        if sa is None or sb is None or xa is None:
            skipped += 1
            continue
        d1 = lab[sa].date()
        d2 = d1
        for j in range(sa, xa):
            if ttest(j):
                d2 = lab[j].date()
        sess = sd[sa]
        lim = min(xa + 500, len(lab))

        def v1l():
            d = d1
            for j in range(xa, lim):
                if j == xa and a["xs"] == CLOSE:
                    continue                           # still long when OnBarUpdate ran on that bar
                if ttest(j) and lab[j].date() != d:
                    if j in is_last:
                        d = lab[j].date()
                        continue
                    return j
            return None

        def first(pred):
            return next((j for j in range(xa, lim) if j not in is_last and pred(j)), None)

        preds = {
            "V1L": v1l(),
            "V1": first(lambda j: ttest(j) and lab[j].date() != d1),
            "V2": first(lambda j: ttest(j) and lab[j].date() != d2),
            "V3": first(lambda j: ttest(j) and sd[j] != sess),
            "V0": first(ttest),
        }
        kind = ("globex" if lab[sb].hour >= 17 else
                "RTH-open" if lab[sb].time() == dt.time(9, 0) else "other")
        for v, p in preds.items():
            hit = p == sb
            res[v]["hit" if hit else "miss"] += 1
            res[v][("hit " if hit else "miss ") + kind] += 1
            if not hit and len(misses[v]) < 6:
                misses[v].append((str(a["e"])[:16], str(a["x"])[:16], a["xs"], str(b["e"])[:16],
                                  str(lab[p] + H1)[:16] if p is not None else None))
    pairs = res["V1"]["hit"] + res["V1"]["miss"]
    print(f"\nTEST A - predict each next entry from the oracle's own previous exit "
          f"({pairs} consecutive pairs in the local window; {skipped} outside it)")
    for v, r in res.items():
        tot = lambda kd: r["hit " + kd] + r["miss " + kd]
        print(f"  {v:3s}: {r['hit']:5d}/{pairs} exact ({r['hit'] / pairs:7.2%})   "
              f"globex {r['hit globex']}/{tot('globex')}   RTH-open {r['hit RTH-open']}/{tot('RTH-open')}   "
              f"other {r['hit other']}/{tot('other')}")
    for v in ("V1L", "V1"):
        if misses[v]:
            print(f"  {v} misses (prev entry, prev exit, exit type, oracle next entry, predicted):")
            for m in misses[v]:
                print("     ", m)

    # ---- TEST C: fill and exit model ---------------------------------------------------
    C, bad_fill, bad_stop = Counter(), [], []
    for t in T:
        s, x = idx.get(t["e"] - H1), idx.get(t["x"])
        if s is None or x is None or s < WARMUP or s + 1 >= len(bars):
            continue
        C["trades"] += 1
        f_ok = abs(t["ep"] - (bars[s + 1][1] + SLIP)) < 1e-6
        C["entry fill == next bar open + 2 ticks"] += f_ok
        if not f_ok:
            bad_fill.append((str(t["e"])[:16], t["ep"], bars[s + 1][1] + SLIP))
        Cl, A, ox = bars[s][4], atr[s], bars[x][1]
        for base, B in (("signal close", Cl), ("fill price", t["ep"])):
            if t["xs"] == "Profit target":
                lvl = rtick(B + TGT_M * A)
                exp = ox if (x > s + 1 and ox >= lvl) else lvl
                C[f"target  base={base:12s} exact"] += abs(t["xp"] - exp) < 1e-6
            elif t["xs"] == "Stop loss":
                lvl = rtick(B - STOP_M * A)
                exp = (ox if (x > s + 1 and ox <= lvl) else lvl) - SLIP
                ok = abs(t["xp"] - exp) < 1e-6
                C[f"stop    base={base:12s} exact"] += ok
                if base == "signal close" and not ok:
                    bad_stop.append((str(t["e"])[:16], str(t["x"])[:16], t["xp"], exp))
        C["n targets"] += t["xs"] == "Profit target"
        C["n stops"] += t["xs"] == "Stop loss"
    print(f"\nTEST C - fill and exit model ({C['trades']} trades after ATR warm-up)")
    for k in sorted(C):
        if k != "trades":
            print(f"  {k:48s} {C[k]}")
    print(f"  entry-fill misses (stamp, oracle ep, open+2t): {bad_fill[:14]}")
    print(f"  stop misses (entry, exit, oracle xp, model xp): {bad_stop}")

    # ---- TEST D: does MaxBarsInTrade = 5 bind? -------------------------------------------
    held = Counter()
    for t in T:
        f, x = idx.get(t["e"]), idx.get(t["x"])
        if f is not None and x is not None:
            held[x - f] += 1
    print(f"\nTEST D - bars from fill bar to exit bar ({sum(held.values())} trades): "
          f"held >5 bars: {sum(v for k, v in held.items() if k > 5)}   max held: {max(held)}")

    # ---- TEST E: session-close exit price ------------------------------------------------
    E = Counter()
    for t in T:
        x = idx.get(t["x"])
        if t["xs"] == CLOSE and x is not None:
            E[round((t["xp"] - bars[x][4]) / TICK)] += 1
    print(f"\nTEST E - session-close exit price minus the last bar's close, in ticks: "
          f"{dict(sorted(E.items()))}")

    # ---- TEST B: free-running simulation vs the oracle --------------------------------
    first = lab[WARMUP]
    O = [t for t in T if t["e"] >= first and idx.get(t["e"] - H1) is not None]
    oE = {t["e"]: t for t in O}
    pnl_o = sum(t["pnl"] for t in O)
    print(f"\nTEST B - free-running simulation vs oracle, entries from {first} "
          f"(oracle: {len(O)} trades, ${pnl_o:,.0f} before costs)")
    models = [
        ("other agent's exits (base = fill price), no close slippage", dict(base="fill price", close_slip=0.0)),
        ("this model (base = signal close, close slippage 2 ticks)", dict()),
    ]
    for name, kw in models:
        S = [t for t in simulate(bars, atr, lab, is_last, **kw) if t["e"] >= first]
        sE = {t["e"]: t for t in S}
        both = set(oE) & set(sE)
        ident = [e for e in both if sE[e]["x"] == oE[e]["x"] and sE[e]["xs"] == oE[e]["xs"]
                 and abs(sE[e]["xp"] - oE[e]["xp"]) < 1e-6 and abs(sE[e]["ep"] - oE[e]["ep"]) < 1e-6]
        pnl_s = sum((t["xp"] - t["ep"]) * POINT_VALUE for t in S)
        print(f"  [{name}]")
        print(f"     sim {len(S)} trades; shared entries {len(both)} "
              f"(recall {len(both) / len(O):.2%}, precision {len(both) / len(S):.2%}); "
              f"same exit bar {sum(sE[e]['x'] == oE[e]['x'] for e in both) / len(both):.2%}; "
              f"same exit type {sum(sE[e]['xs'] == oE[e]['xs'] for e in both) / len(both):.2%}; "
              f"trade fully identical {len(ident) / len(both):.2%}")
        print(f"     net P&L before costs: sim ${pnl_s:,.0f} vs oracle ${pnl_o:,.0f} "
              f"(diff ${pnl_s - pnl_o:,.0f})")
        if name.startswith("this"):
            odd = sorted(both - set(ident))
            print(f"     non-identical shared trades ({len(odd)}): (entry, oracle x/type/ep/xp, sim x/type/ep/xp)")
            for e in odd[:20]:
                a, s = oE[e], sE[e]
                print(f"       {str(e)[:16]} | {str(a['x'])[:16]} {a['xs'][:6]} {a['ep']} {a['xp']} "
                      f"| {str(s['x'])[:16]} {s['xs'][:6]} {s['ep']} {s['xp']}")
            print(f"     oracle-only entries: {[str(e)[:16] for e in sorted(set(oE) - set(sE))]}")
            print(f"     sim-only entries:    {[str(e)[:16] for e in sorted(set(sE) - set(oE))]}")


if __name__ == "__main__":
    main()
