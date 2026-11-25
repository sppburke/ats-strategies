"""Feature and fill observations for the fixed Round 1 candidates."""
from collections import Counter
from math import sqrt

from common import (BAND_DEVIATION, BAND_PERIOD, DOC, KEY, LIMIT_OFFSET, MINUTE_BARS, TICK_BARS,
                    WIDTH_LOOKBACK, align, load_bars, load_trades)


def bands(bars):
    sums = squares = 0
    closes = [bar.c for bar in bars]
    middles, uppers, lowers = [], [], []
    for i, c in enumerate(closes):
        sums += c
        squares += c*c
        if i >= BAND_PERIOD:
            old = closes[i-BAND_PERIOD]
            sums -= old
            squares -= old*old
        n = min(i+1, BAND_PERIOD)
        mid = sums / n
        dev = BAND_DEVIATION * sqrt(max(0, (squares*n - sums*sums)/(n*n)))
        middles.append(mid)
        uppers.append(mid + dev)
        lowers.append(mid - dev)
    return middles, uppers, lowers


def conditions(bars, series, i):
    m, u, l = series
    bar, prev = bars[i], bars[i-1]
    return {
        "close outside": (bar.c <= l[i], bar.c >= u[i]),
        "wick outside": (bar.l <= l[i], bar.h >= u[i]),
        "whole outside": (bar.h <= l[i], bar.l >= u[i]),
        "close crosses out": (bar.c <= l[i] and prev.c > l[i-1], bar.c >= u[i] and prev.c < u[i-1]),
        "wick crosses out": (bar.l <= l[i] and prev.l > l[i-1], bar.h >= u[i] and prev.h < u[i-1]),
        "close crosses in": (bar.c >= l[i] and prev.c < l[i-1], bar.c <= u[i] and prev.c > u[i-1]),
        "wick rejects": (bar.l <= l[i] <= bar.c, bar.h >= u[i] >= bar.c),
        "previous close outside": (prev.c <= l[i-1], prev.c >= u[i-1]),
        "close below/above mid": (bar.c <= m[i], bar.c >= m[i]),
    }


def prices(bars, series, i, side):
    _, up, dn = series
    bar = bars[i]
    return {
        "close": bar.c,
        "outer band": round(dn[i] if side == 1 else up[i]),
        "wick": bar.l if side == 1 else bar.h,
        "previous close": bars[i-1].c,
    }


def study(bars, trades):
    s = bands(bars)
    mapped = align(bars, trades)
    agg = Counter()
    misses = []
    for t, (e, x) in zip(trades, mapped):
        if e is None or x is None:
            continue
        p = e - 1
        d = int(t.side < 0)
        agg["mapped"] += 1
        for j, label in ((p, "last bar"), (p-1, "two back")):
            for key, val in conditions(bars, s, j).items():
                agg[label, key] += val[d]
        for name, base in prices(bars, s, p, t.side).items():
            for direction, sign in (("marketable", 1), ("passive", -1)):
                limit = base + t.side*sign*LIMIT_OFFSET
                r = bars[e]
                reach = r.l < limit if t.side == 1 else r.h > limit
                price = min(r.o, limit) if t.side == 1 else max(r.o, limit)
                agg["fill", name, direction] += reach and price == t.ep
        if not conditions(bars, s, p)["wick outside"][d]:
            misses.append((t.n, t.side, e, x, bars[p], round(s[1][p], 2), round(s[2][p], 2)))
        if t.exit in {"Flatten", "MidBandExit"}:
            r = bars[x-1]
            m = s[0][x-1]
            agg[t.exit, "close reaches mid"] += t.side*(r.c-m) >= 0
            agg[t.exit, "wick reaches mid"] += t.side*((r.h if t.side == 1 else r.l)-m) >= 0
            agg[t.exit, "market at open"] += bars[x].o == t.xp
            agg[t.exit, "signal around midnight", r.time[11:16]] += 1
    for label in ("last bar", "two back", "fill", "MidBandExit", "Flatten"):
        print(label, {key[1:]: n for key, n in agg.items()
                      if isinstance(key, tuple) and key[0] == label
                      and (key[0] != "MidBandExit" or len(key) == 2)})
    print("mapped", agg["mapped"])
    print("wick misses", len(misses), misses[:10])
    print("first time gate bars", [(i, b.time) for i, b in enumerate(bars[:2000]) if b.clock == 2145][:5])
    for t, (e, x) in list(zip(trades, mapped))[:25]:
        if e is None:
            continue
        p = e - 1
        m, u, l = s
        w = u[p]-l[p]
        hist = [u[j]-l[j] for j in range(max(0, p-WIDTH_LOOKBACK+1), p+1)]
        print(t.n, t.side, e, x, "sig", bars[p].time, "OHLC", bars[p].o, bars[p].h, bars[p].l, bars[p].c,
              "bands", f"{l[p]:.2f}", f"{m[p]:.2f}", f"{u[p]:.2f}",
              "width/mean", round(w/(sum(hist)/len(hist)), 2), "open", bars[e].o, "ep", t.ep)


def main():
    study(load_bars(TICK_BARS), load_trades(DOC))
    print("\nMINUTE FILE")
    study(load_bars(MINUTE_BARS, "2025-11-02 17:00", "2026-11-14"), load_trades(KEY))


if __name__ == "__main__":
    main()
