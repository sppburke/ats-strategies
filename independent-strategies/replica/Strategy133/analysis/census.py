"""Describe both oracles without metadata or model assumptions."""
from collections import Counter
from datetime import date, datetime, timedelta
from statistics import median

from common import DOC, KEY, TICK_BARS, align, load_bars, load_trades, stamp_index


def timestamp(value):
    return datetime.fromisoformat(value)


def session(value):
    day = date.fromisoformat(value[:10])
    return day + timedelta(days=int(value[11:13]) >= 17)


def describe(trades):
    print(len(trades), trades[0].et, "to", trades[-1].et)
    print("qty, direction, entry:", Counter((t.qty, t.side, t.entry) for t in trades))
    print("exits:", Counter(t.exit for t in trades))
    print("silent hours omitted, entry hours:", sorted(Counter(t.et[11:13] for t in trades).items()))
    print("exit hours:", sorted(Counter(t.xt[11:13] for t in trades).items()))
    for label, keys in [
        ("weekday", [session(t.et).strftime("%a") for t in trades]),
        ("session", [session(t.et) for t in trades]),
        ("calendar date", [t.et[:10] for t in trades]),
    ]:
        counts = Counter(keys)
        print(label, len(counts), "min/median/max", min(counts.values()), median(counts.values()),
              max(counts.values()), sorted(counts.items()) if label == "weekday" else "")
    print("same stamp:", Counter(t.exit for t in trades if t.et == t.xt))
    for label, values in [
        ("holding seconds", [(timestamp(t.xt)-timestamp(t.et)).total_seconds() for t in trades]),
        ("flat seconds", [(timestamp(b.et)-timestamp(a.xt)).total_seconds() for a, b in zip(trades, trades[1:])]),
    ]:
        print(label, min(values), median(values), max(values))
    print("gross net", sum(t.pnl for t in trades), "wins", sum(t.pnl > 0 for t in trades),
          "points/dollars consistent", sum(t.pnl == (t.xp - t.ep) * t.side * 5 * t.qty for t in trades))
    for name in sorted({t.exit for t in trades}):
        subset = [t for t in trades if t.exit == name]
        ds = Counter((t.xp - t.ep) * t.side for t in subset)
        print(name, "pnl ticks range", min(ds), max(ds), "most common", ds.most_common(8))


def main():
    primary, secondary = load_trades(DOC), load_trades(KEY)
    for run in (primary, secondary):
        describe(run)
        print()
    bars = load_bars(TICK_BARS)
    stamps = stamp_index(bars)
    mapping = align(bars, primary)
    print("bars", len(bars), bars[0], bars[-1], "duplicate stamps", sum(len(v) > 1 for v in stamps.values()))
    print("unmatched or duplicate oracle entry timestamps",
          Counter(len(stamps.get(t.et, [])) for t in primary))
    print("unmatched or duplicate oracle exit timestamps",
          Counter(len(stamps.get(t.xt, [])) for t in primary))
    pairs = list(zip(primary, mapping))
    print("entry/exit outside mapped range",
          sum(e is not None and not bars[e].l <= t.ep <= bars[e].h for t, (e, _) in pairs),
          sum(x is not None and not bars[x].l <= t.xp <= bars[x].h for t, (_, x) in pairs))
    print("holding bars", Counter(x-e for e, x in mapping if e is not None and x is not None).most_common(20))
    print("reentry bars", Counter(e-px for (_, px), (e, _) in zip(mapping, mapping[1:])
                                  if e is not None and px is not None).most_common(20))
    print("entry equals open", sum(t.ep == bars[e].o for t, (e, _) in pairs if e is not None))
    print("market exits equal open", Counter((t.exit, t.xp == bars[x].o) for t, (_, x) in pairs
                                              if x is not None and t.exit not in {"Stop loss", "Profit target"}))
    for t, (e, x) in pairs[:12]:
        print(t.n, t.side, t.ep, t.xp, t.exit, e, x,
              tuple((b.o, b.h, b.l, b.c) for b in bars[e-2:e+1]))


if __name__ == "__main__":
    main()
