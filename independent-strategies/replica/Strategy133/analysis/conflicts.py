"""Score two-band conflicts and structural re-entry readings."""
from collections import Counter
from itertools import product

from common import DOC, KEY, MINUTE_BARS, TICK_BARS, load_bars, load_trades
from entries import make_signals, predictions
from exits import ExitReading, market_signal
from refine import TRIGGER, PRICE
from state import ordered_mapping
from study import bands


def cases(bars, series, signals, trades, mapped):
    reading = ExitReading()
    signal_by_bar = {i: rules[TRIGGER] for i, rules, _, _ in signals}
    candidates = predictions(bars, signals, TRIGGER, PRICE)
    scores = Counter()
    for n, (t, (e, x)) in enumerate(zip(trades, mapped)):
        p = n-1
        prev = trades[p] if n else None
        pe, px = mapped[p] if n else (-1, -1)
        midpoint_exit = bool(prev and px > pe and market_signal(bars[px-1], prev.side, series[0][px-1], reading))
        analysis = []
        for j in range(max(0, px), e):
            if j not in signal_by_bar:
                continue
            a, b = signal_by_bar[j]
            if a or b:
                analysis.append((j-px, "both" if a and b else "long" if a else "short"))
        if analysis and len(analysis) > 1 and len(bars) < 300000:
            print("interval", t.n, "prior exit", None if prev is None else prev.exit,
                  "market exit requested", midpoint_exit, "candidates through actual signal", analysis)
    for dual, block in product(("long first", "short first", "skip"),
                                ("none", "continuous reversal", "preempted market", "prior signal reversal",
                                 "market pending opposite only", "closed beyond midpoint")):
        cursor = 0
        misses = []
        for n, (t, (e, x)) in enumerate(zip(trades, mapped)):
            p = n-1
            prev = trades[p] if n else None
            pe, px = mapped[p] if n else (-1, -1)
            midpoint_exit = bool(prev and px > pe and market_signal(bars[px-1], prev.side, series[0][px-1], reading))
            while cursor < len(candidates) and candidates[cursor][0] < px:
                cursor += 1
            current = cursor
            while current < len(candidates):
                i, f, side, ep = candidates[current]
                current += 1
                a, b = signal_by_bar[i]
                if a and b:
                    if dual == "skip":
                        continue
                    side = 1 if dual == "long first" else -1
                if prev and block != "none":
                    facing = side != prev.side
                    sel = 0 if side == 1 else 1
                    prior_signal = signal_by_bar.get(px-1, (False, False))[sel]
                    if block == "continuous reversal" and midpoint_exit and facing:
                        if all(signal_by_bar.get(k, (False, False))[sel] for k in range(px, i+1)):
                            continue
                    if block == "preempted market" and midpoint_exit and prev.exit == "Profit target" and i == px:
                        continue
                    if block == "prior signal reversal" and facing and i == px and prior_signal:
                        continue
                    if block == "market pending opposite only" and midpoint_exit and facing and i == px:
                        continue
                    if block == "closed beyond midpoint" and midpoint_exit and facing and i == px:
                        if side*(bars[i].c-series[0][i]) < 0:
                            continue
                if (bars[f].time, side, ep) == (t.et, t.side, t.ep):
                    scores[dual, block] += 1
                else:
                    misses.append((t.n, prev.exit if prev else None, px, i, f, e))
                break
        print("conflict", dual, block, scores[dual, block], "/", len(trades))
        if dual == "skip" and block in {"none", "continuous reversal"}:
            print("first misses", misses[:35])


def main():
    for bars, trades in (
        (load_bars(TICK_BARS), load_trades(DOC)),
        (load_bars(MINUTE_BARS, "2025-11-02 17:00", "2026-11-14"), load_trades(KEY)),
    ):
        series, mapped = bands(bars), ordered_mapping(bars, trades)
        print("oracle count", len(trades))
        cases(bars, series, make_signals(bars, series), trades, mapped)


if __name__ == "__main__":
    main()
