"""Score fixed order-placement and exit readings against both trade exports."""
from collections import Counter
from itertools import product
from market import (
    COOLDOWN, PRIMARY, SECONDARY, TICK,
    census, entry_origins, load_bars, load_trades, replay_exit, session_ends,
)


def main():
    bars = load_bars()
    idx = {b.time: i for i, b in enumerate(bars)}
    ends = session_ends(bars)
    trades = load_trades(PRIMARY)
    print("PRIMARY")
    census(trades)
    print("\nSECONDARY")
    census(load_trades(SECONDARY))
    print(f"\nPrimary dump {len(bars)} bars [{bars[0].time}, {bars[-1].time}], completed sessions {len(ends)}")
    print(f"Primary timestamps present: entries {sum(t.entry in idx for t in trades)}, exits {sum(t.exit in idx for t in trades)}")
    times = [(idx[t.entry], idx[t.exit]) for t in trades]
    print("First/last entry bar", times[0][0], times[-1][0])
    print("First-bar point residuals (entry - open)", dict(Counter((t.entry_price - bars[e].open) * TICK for t, (e, x) in zip(trades, times))))

    print("\nConditional limit placement: exact entry bar, side and fill price from >=1 possible placement")
    for touch, improved, only_next in product((False, True), repeat=3):
        a = [entry_origins(bars, e, t, touch, improved, 1 if only_next else None)
             for t, (e, _) in zip(trades, times)]
        print(f"touch={touch} improve={improved} next_only={only_next}",
              f"{sum(bool(x) for x in a)}/{len(trades)} candidates",
              f"unique={sum(len(x) == 1 for x in a)}",
              f"same side counts={dict(Counter(t.side for t, op in zip(trades, a) if op))}")
    open_base = [entry_origins(bars, e, t, price_base="open") for t, (e, _) in zip(trades, times)]
    print(f"signal open base, strict improve: {sum(bool(x) for x in open_base)}/{len(trades)}")
    origins = [entry_origins(bars, e, t, improve=False, lifetime=1) for t, (e, _) in zip(trades, times)]
    print("Next-open improvement price counterexample rows",
          [t.n for t,(e,_) in zip(trades,times) if not entry_origins(bars,e,t,lifetime=1)])
    usable = []
    for prev, t, (e, x), op in zip([None, *trades], trades, times, origins):
        asof = 0 if prev is None else idx[prev.exit]
        after_loss = prev is not None and prev.pnl < 0
        eligible = [j for j in op if j >= asof]
        cooldown = [j for j in eligible if not after_loss or j >= asof + COOLDOWN]
        usable.append((eligible, cooldown))
        print(f"#{t.n:02d} {'L' if t.side == 1 else 'S'} fill={e:5d} out={x:5d} {t.entry} "
              f"origins={[(j, e-j) for j in op]} eligible={eligible} cooled={cooldown}"
              + (f" bar={bars[e]} prior={bars[e-1].close*TICK}" if not op else ""))
    print("Placement feasible flat / exit +10 if loss:",
          sum(bool(a) for a, _ in usable), sum(bool(b) for _, b in usable))
    gaps = Counter(times[j][0] - times[j-1][1] for j, t in enumerate(trades) if j and trades[j-1].pnl < 0)
    print("bars between losing exit and next entry", dict(sorted(gaps.items())))

    print("\nExit models on oracle entries: exit name, close timestamp and price exact")
    readings = [
        ("fill, near path, clamp, no max hold", {}),
        ("fill, far path", {"order": "far"}),
        ("fill, candle path", {"order": "candle"}),
        ("fill, always high first", {"order": "high"}),
        ("fill, always low first", {"order": "low"}),
        ("fill, stop first, full range", {"order": "all"}),
        ("fill, target first, full range", {"order": "target"}),
        ("fill, full slippage", {"clamp": False}),
        ("fill, clamp, stop gap at stop level", {"stop_gap": "level"}),
        ("fill, suppress entry-bar stops/targets", {"same_bar": False}),
        ("fill, target fill on touch", {"target_touch": True}),
        ("fill, close exit no slippage", {"close_slip": False}),
        ("fill, enforce 240 minutes", {"max_hold": True}),
        ("submission close, any feasible origin", {"base": "from_origin"}),
    ]
    for reading, settings in readings:
        fields = Counter()
        misses = []
        for t, (e, x) in zip(trades, times):
            kwargs = dict(settings)
            bases = ([bars[j].close for j in entry_origins(bars,e,t,improve=False)]
                     if kwargs.pop("base", None) == "from_origin" else [None])
            expected = (x, t.exit_name, t.exit_price)
            predicted = [replay_exit(bars, ends, e, t.side, t.entry_price, base=base, **kwargs) for base in bases]
            if expected in predicted:
                fields["exact"] += 1
                fields[t.exit_name] += 1
            else:
                misses.append((t.n, expected, predicted))
            fields["name"] += any(p and p[1] == expected[1] for p in predicted)
            fields["bar"] += any(p and p[0] == expected[0] for p in predicted)
            fields["price"] += any(p and p[2] == expected[2] for p in predicted)
        print(f"{reading}: {fields['exact']}/{len(trades)} {dict(fields)}")
        if reading.startswith("fill, near"):
            print("  mismatches (row, expected, predicted)", misses)

    close = trades[-1]
    e, x = times[-1]
    print("Session-close expected stamp, fill, OHLC in ticks", close.exit, close.exit_price, bars[x])
    print("Tradeable bars after last exit", len(bars)-x-1)
    print("Session gaps",
          dict(Counter((bars[i].time.strftime("%H:%M"), bars[i+1].time.strftime("%H:%M")) for i in ends)))


if __name__ == "__main__":
    main()
