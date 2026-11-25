"""Inspect remaining independent and conditioned discrepancies by contract."""
import argparse
from collections import defaultdict

from audit import RUNS, difference, trades
from replay import (State, collision_features, conditional, load_bars, permits, simulate,
                    slopes, tick, STOP_TICKS, TARGET_TICKS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("markets", nargs="*")
    parser.add_argument("--risk", default="R1")
    parser.add_argument("--collision", default="C8")
    opts = parser.parse_args()
    nq = {}
    for run in RUNS:
        if opts.markets and run.market not in opts.markets:
            continue
        if run.number in (3, 4, 13):
            continue
        series = load_bars(run, nq)
        if not series:
            continue
        oracle = trades(run.oracle / "trades.csv")
        candidate = trades(run.native)
        signal = slopes(series)
        extra, missed = conditional(run, series, signal, oracle, opts.risk, opts.collision)
        independent = simulate(run, series, signal, opts.risk, opts.collision)
        extra_free, missed_free = difference(independent, oracle)
        stats = State(run.market, opts.risk, opts.collision)
        opens = defaultdict(list)
        closes = defaultdict(list)
        index = {b.time: i for i, b in enumerate(series)}
        for t in oracle:
            opens[t.entry].append(t)
            closes[t.exit].append(t)
        raw = {}
        for bar, direction in zip(series, signal):
            stats.advance(bar.time, len(opens[bar.time]), closes[bar.time], bar, direction)
            raw[bar.time] = (stats.pnl, stats.cumulative - stats.baseline, stats.pnl_ticks)
        edge = {stamp for stamp, *_ in extra + missed}
        print(run.label, "conditional", len(extra), len(missed),
              "replay", extra_free.total(), missed_free.total())
        for stamp in sorted(edge):
            i = index[stamp]
            current = series[i - 1]
            print(" ", ("EXTRA" if any(row[0] == stamp for row in extra) else "") +
                  ("MISSED" if any(row[0] == stamp for row in missed) else ""), stamp, "after", current,
                  "slope", signal[i - 1], "pnl/day cum-diff ticks", raw[current.time])
            if closes[current.time]:
                print("   closed", closes[current.time])
            d = stamp.date()
            for session_bar in series[max(0, i - 9):i + 2]:
                feature = collision_features(closes[session_bar.time], session_bar, stats.tick)
                if feature is not None and session_bar.time.date() == d:
                    print("   collision", session_bar, feature)
            print("   oracle actions",
                  [(t.entry.time(), t.exit.time(), t.side, t.reason, repr(t.pnl))
                   for t in oracle if t.entry.date() == d])
            print("   native actions",
                  [(t.entry.time(), t.exit.time(), t.side, t.reason, repr(t.pnl))
                   for t in candidate if t.entry.date() == d])


if __name__ == "__main__":
    main()
