"""Measure pre-written entry state hypotheses and characterize false signals."""
from collections import Counter
from common import DOC, KEY, MINUTE_BARS, REENTRY_BARS, TICK_BARS, WIDTH_LOOKBACK, align, load_bars, load_trades
from entries import make_signals, predictions
from refine import PRICE, TRIGGER
from study import bands


def ordered_mapping(bars, trades):
    """On tied stamps, a compatible next-open fill identifies the entry bar."""
    from common import stamp_index
    stamps = stamp_index(bars)
    mapped = align(bars, trades)
    for i, (t, (e, x)) in enumerate(zip(trades, mapped)):
        at_open = [j for j in stamps[t.et] if bars[j].o == t.ep]
        if len(at_open) == 1:
            e = at_open[0]
        compatible_exit = [j for j in stamps[t.xt] if j >= e and bars[j].l <= t.xp <= bars[j].h]
        if len(compatible_exit) == 1:
            x = compatible_exit[0]
        mapped[i] = e, x
    return mapped


def state_properties(bars, series, i, side):
    m, u, l = series
    current = bars[i]
    prev_widths = [u[j]-l[j] for j in range(max(0, i-WIDTH_LOOKBACK), i)]
    prior_relative = [(u[j]-l[j])/m[j] for j in range(max(0, i-WIDTH_LOOKBACK), i)]
    current_width = u[i]-l[i]
    return {
        "close on origin side": (current.c-m[i])*side <= 0,
        "open on origin side": (current.o-m[i])*side <= 0,
        "last close on origin side": (bars[i-1].c-m[i-1])*side <= 0,
        "width <= previous lookback max": current_width <= max(prev_widths),
        "relative width <= previous lookback max": current_width/m[i] <= max(prior_relative),
    }


def state_filter(bars, series, i, side, policy, prev_side, prev_exit, prev_label):
    if policy == "block reversals on exit bar":
        return i > prev_exit or side == prev_side
    if policy == "block reversals within ReentryBars":
        return i - prev_exit >= REENTRY_BARS or side == prev_side
    if policy == "block reversals on mid exit bar":
        return prev_label != "MidBandExit" or i > prev_exit or side == prev_side
    if policy == "block reversals within ReentryBars after mid":
        return prev_label != "MidBandExit" or i - prev_exit >= REENTRY_BARS or side == prev_side
    if policy == "block reversals on profitable exit bar":
        return prev_label not in {"MidBandExit", "Profit target"} or i > prev_exit or side == prev_side
    if policy == "baseline":
        return True
    return state_properties(bars, series, i, side)[policy]


def main():
    for bars, trades in (
        (load_bars(TICK_BARS), load_trades(DOC)),
        (load_bars(MINUTE_BARS, "2025-11-02 17:00", "2026-11-14"), load_trades(KEY)),
    ):
        series = bands(bars)
        mapped = ordered_mapping(bars, trades)
        candidates = predictions(bars, make_signals(bars, series), TRIGGER, PRICE)
        cases = ["baseline", "block reversals on exit bar", "block reversals within ReentryBars",
                 "block reversals on mid exit bar", "block reversals within ReentryBars after mid",
                 "block reversals on profitable exit bar"]
        cases.extend(state_properties(bars, series, candidates[0][0], 1))
        print("oracle count", len(trades), "entry at open",
              sum(bars[e].o == t.ep for t, (e, _) in zip(trades, mapped)))
        print("exercise 0,1,2,... bars since previous exit",
              Counter(e-px for (e, _), (_, px) in zip(mapped[1:], mapped)).most_common(8))
        print("state counts and scores")
        for policy in cases:
            counts = Counter()
            cursor = 0
            for n, (t, (e, x)) in enumerate(zip(trades, mapped)):
                ps, prior = (1, None) if n == 0 else (trades[n-1].side, trades[n-1])
                px = -REENTRY_BARS if prior is None else mapped[n-1][1]
                label = "first" if prior is None else prior.exit
                while cursor < len(candidates) and candidates[cursor][0] < px:
                    cursor += 1
                for j in range(cursor, len(candidates)):
                    i, f, side, ep = candidates[j]
                    if state_filter(bars, series, i, side, policy, ps, px, label):
                        good = (bars[f].time, side, ep) == (t.et, t.side, t.ep)
                        counts["exact" if good else "miss"] += 1
                        if policy == "baseline" and i == px:
                            counts[("hit" if good else "miss", label, "same" if ps == side else "reverse")] += 1
                        if policy == "baseline" and not good and len(bars) < 300000:
                            m, u, l = (s[i] for s in series)
                            b = bars[i]
                            print("miss", t.n, label, px, i, f, e, "side prior/new", ps, side,
                                  "bar", (b.o,b.h,b.l,b.c), "bands", (round(l,2),round(m,2),round(u,2)),
                                  "previous holding", px-mapped[n-1][0] if n else None,
                                  "previous points (ticks)", (prior.xp-prior.ep)*ps if prior else None)
                        break
                else:
                    counts["missing"] += 1
            print(policy, dict(counts))


if __name__ == "__main__":
    main()
