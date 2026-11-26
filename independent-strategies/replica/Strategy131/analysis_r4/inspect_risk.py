"""Compare observed stops to the available OHLC price references."""

from collections import Counter, defaultdict

from engine import Feed
from inputs import load_runs
from market import load_bars, TICK


def main():
    run = next(r for r in load_runs() if r.name == "pr819_131_M5_1926_notime_nodelta")
    bars = load_bars()
    feed = Feed(bars, None, [run])
    anchors = Counter()
    examples = defaultdict(list)
    trail_stop = Counter()
    immediate = Counter()
    later = Counter()
    for t in run.trades:
        if t.exit_name != "Stop loss":
            continue
        e, x = feed.index[t.entry], feed.index[t.exit]
        fill_bar, exit_bar = bars[e], bars[x]
        if x == e:
            favorable = fill_bar.high if t.side > 0 else fill_bar.low
            immediate[t.mfe > 0, t.exit_price == fill_bar.open, t.mfe == abs(favorable - t.entry_price) * 20] += 1
        if t.points > -run.config.InitialStopTicks * TICK and e < x:
            for label, at in [("previous", bars[x - 1]), ("exit", exit_bar)]:
                for col in ("open", "high", "low", "close"):
                    if t.side * (getattr(at, col) - t.exit_price) == run.config.TrailDistanceTicks * TICK:
                        trail_stop[label, col] += 1
            if t.exit_price == exit_bar.open:
                anchors["exit-open"] += 1
            else:
                target = t.exit_price + t.side * run.config.TrailDistanceTicks * TICK
                keys = tuple((col, at - e) for at in range(e - 1, x + 1)
                             for col in ("open", "high", "low", "close") if getattr(bars[at], col) == target)
                for col in set(col for col, _ in keys):
                    anchors[col] += 1
                if not keys:
                    examples["unexplained"].append((t.entry, t.exit, t.points, target, bars[e:x+1]))
        if e < x:
            favorable = (lambda b: b.high) if t.side > 0 else (lambda b: b.low)
            prev_mfe = max(0, *(t.side * (favorable(b) - t.entry_price) * 20 for b in bars[e:x]))
            open_mfe = max(prev_mfe, t.side * (exit_bar.open - t.entry_price) * 20)
            full_mfe = max(open_mfe, t.side * (favorable(exit_bar) - t.entry_price) * 20)
            later[t.mfe == prev_mfe, t.mfe == open_mfe, t.mfe == full_mfe] += 1

    print("Same-bar stop (MFE positive, stop is open, MFE includes favorable extreme)", immediate)
    print("Later stop (MFE through prior bar, exit open, exit H/L)", later)
    print("Trail exact anchor on preceding or stop bar", trail_stop)
    print("Trail price other than exit open, by candidate anchor (overlap allowed)", anchors)
    for item in examples["unexplained"][:8]:
        print(item)


if __name__ == "__main__":
    main()
