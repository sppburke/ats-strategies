"""Show every replay discrepancy and bar-path score without raw dataset copies."""
from collections import Counter

from replay import ORACLES, TARGET, CLOSE, Rule, Replay, build_bars, read_minutes, session, settings, trades

ORACLE = ORACLES["minute15"]
PERIOD = 15


def main():
    oracle, panel = trades(ORACLE), settings(ORACLE)
    bars = [b for b in build_bars([PERIOD])[PERIOD, "ETH"] if session(b.stamp).year >= 2023]
    model = Replay(bars, panel, oracle, int(panel["BarsRequiredToTrade"]))
    rule = Rule()
    signals, ids = model.read_signals(rule)
    _, _, misses = model.score_exits(rule, signals, 0)
    for row in oracle:
        if row[7] not in model.index:
            misses.append((*[row[i] for i in (0, 6, 2, 7, 4, 5, 9)], None))
    selected = {session(m[3]) for m in misses}
    local_minutes = [r for r in read_minutes() if session(r[0]) in selected]
    for n, entered, side, exited, ep, xp, label, predicted in misses:
        print(f"\ntrade {n}: {entered} to {exited}, side {side}, oracle {ep / 4} -> {xp / 4} {label}; replay {predicted}")
        i = model.index.get(exited)
        if i is None:
            print("unmapped exit; nearby bar labels:", [(b.stamp, b.last) for b in bars
                  if session(b.stamp) == session(exited) and abs(exited - b.stamp).total_seconds() < 5400])
            b = next(b for b in bars if b.last and session(b.stamp) == session(exited))
            print(f"final local bar {b.stamp}, slipped close {model.session_exit(b, side, rule) / 4}")
        else:
            b = bars[i]
            print(f"exit bar OHLC {[v / 4 for v in (b.open, b.high, b.low, b.close)]}; range-clamped session-close candidate {max(b.low, min(b.high, b.close - side * model.slip)) / 4}")
        levels = (ep + (model.target if label == TARGET else 0) * side, ep - model.stop * side)
        for stamp, o, h, l, c in local_minutes:
            seconds_before = (exited - stamp).total_seconds()
            if 0 <= seconds_before < (PERIOD * 60 if label == TARGET else 120):
                first = " target-level" if max(l * side, h * side) >= levels[0] * side else ""
                second = " stop-level" if min(l * side, h * side) <= levels[1] * side else ""
                print(f"  {stamp} {(o / 4, h / 4, l / 4, c / 4)}{first}{second}" if label == TARGET
                      else f"  {stamp} {(o / 4, h / 4, l / 4, c / 4)}")
    cases = Counter()
    market_exec = Counter()
    for row in oracle:
        entered, exited, side, ep, label = row[6], row[7], row[2], row[4], row[9]
        if label in ("MACD Exit", "Close position") and exited in model.index:
            f = model.index[exited]
            b = bars[f]
            if b.open * side <= ep * side - model.stop or b.open * side >= ep * side + model.target:
                market_exec[label] += 1
        if exited not in model.index:
            continue
        b = bars[model.index[exited]]
        o, h, l, c = b.open * side, max(b.high * side, b.low * side), min(b.high * side, b.low * side), b.close * side
        if h > ep * side + model.target and l <= ep * side - model.stop:
            cases[(entered == exited, h - o - (o - l), label)] += 1
            if h - o == o - l:
                print(f"equal-distance collision, trade {row[0]}, side {side}, oracle exit {label}")
    print("\ncollision oracle exits split by same entry bar and nearest path:",
          Counter({(same, "favorable nearer" if delta < 0 else "adverse nearer" if delta > 0 else "tie", label):
                   sum(value for (s, d, x), value in cases.items()
                       if (s, (d > 0) - (d < 0), x) == (same, (delta > 0) - (delta < 0), label))
                   for same, delta, label in cases}))
    print("market exits where opening price crosses a bracket level:", market_exec)


if __name__ == "__main__":
    main()
