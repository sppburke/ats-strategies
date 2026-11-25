"""Print observed collision cases and the first subsequent eligible order."""
from collections import defaultdict

from audit import RUNS, STOP, trades
from replay import (DAILY_LIMIT, TRADE_CAP, collision_features, last_bar,
                    load_bars, permits, slopes, State)


def main():
    nq = {}
    for run in RUNS:
        if run.number in (3, 4, 13):
            continue
        series = load_bars(run, nq)
        if not series:
            continue
        history = trades(run.oracle / "trades.csv")
        opened = {t.entry: t for t in history}
        ended = defaultdict(list)
        for t in history:
            ended[t.exit].append(t)
        direction = slopes(series)
        state = State(run.market, "R1", "C1")
        print(run.label)
        for i, bar in enumerate(series[:-1]):
            side = direction[i]
            closes = ended[bar.time]
            state.advance(bar.time, bar.time in opened, closes, bar, side)
            feature = collision_features(closes, bar, state.tick)
            if not feature or feature["new_exit"] != STOP or not feature["target_reached"]:
                continue
            next_signal = next((j for j in range(i, len(series)-1)
                                if permits(series[j].time, direction[j])
                                and not last_bar(series, j)
                                and series[j].time.date() == bar.time.date()), None)
            if next_signal is None:
                outcome = "end"
            elif round(state.pnl, 2) <= -DAILY_LIMIT or state.count >= TRADE_CAP:
                outcome = "risk"
            else:
                following = series[next_signal + 1].time
                hit = opened.get(following)
                outcome = ("OK" if hit and hit.side == direction[next_signal] else "BLOCK")
                outcome += f" {following:%H:%M} {direction[next_signal]:+}"
            print(f" {bar.time} {outcome:<16} signal {side:+} "
                  f"allowed {int(permits(bar.time, side))} old {feature['old_side']:+} "
                  f"distance target {feature['target_from_open']:+4} new stop {feature['new_stop_from_open']:+3} "
                  f"old stop reached {int(feature['stop_reached'])} "
                  f"favored first {int(feature['favorable_first'])} pnl {state.pnl:.2f} "
                  f"O {bar.open:g} H {bar.high:g} L {bar.low:g} C {bar.close:g}")


if __name__ == "__main__":
    main()
