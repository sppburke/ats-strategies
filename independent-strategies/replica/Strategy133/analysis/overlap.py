"""Fixed readings of conflicts between working bracket and manual exit."""
from collections import Counter
from itertools import product

from common import DOC, KEY, LIMIT_OFFSET, MINUTE_BARS, STOP_OFFSET, TICK_BARS, load_bars, load_trades
from entries import gate, make_signals
from exits import ExitReading, MID, TARGET, TARGET_TICKS, bracket, market_signal
from refine import TRIGGER
from state import ordered_mapping
from study import bands


def conflict(bars, series, pe, px, trade):
    if px == pe or not market_signal(bars[px-1], trade.side, series[0][px-1], ExitReading()):
        return ()
    b, s, ep = bars[px], trade.side, trade.ep
    target, stop = ep+s*TARGET_TICKS, ep-s*STOP_OFFSET
    best, worst = (b.h,b.l) if s == 1 else (b.l,b.h)
    target_hit = (best-target)*s > 0
    stop_hit = (worst-stop)*s <= 0
    actual_bracket = bracket(b, s, ep, stop, target, False, ExitReading())
    names = ["market requested"]
    if target_hit:
        names.append("target")
    if stop_hit:
        names.append("stop")
    if target_hit or stop_hit:
        names.append("either")
    if actual_bracket and actual_bracket[1] == TARGET:
        names.append("target path first")
    if (b.o-target)*s > 0:
        names.append("target at open")
    if (b.o-stop)*s <= 0:
        names.append("stop at open")
    return names


def session_id(bar):
    if bar.clock >= 1700:
        return bar.time[:10]
    from datetime import date, timedelta
    return str(date.fromisoformat(bar.time[:10])-timedelta(days=1))


def candidates_from_signals(signals):
    possible_entries = []
    for i, rules, _, _ in signals:
        go_long, go_short = rules[TRIGGER]
        if go_long != go_short:
            possible_entries.append((i, 1 if go_long else -1))
    return possible_entries


def test(bars, series, mapped, trades, candidates, tag, delay):
    cursor = 0
    scores = Counter()
    mismatches = []
    simple_signals = dict(candidates)
    _, upper, lower = series
    for n, (t, (e, x)) in enumerate(zip(trades, mapped)):
        prev = trades[n-1] if n else None
        pe, px = mapped[n-1] if n else (-1, -1)
        tags = conflict(bars, series, pe, px, prev) if prev else ()
        blocked = prev and tag in tags
        if blocked and delay == "opposing sole signal":
            blocked = simple_signals.get(px) == -prev.side
        if blocked and delay == "any sole signal":
            blocked = px in simple_signals
        if blocked and delay == "opposing even if dual":
            blocked = gate(bars[px]) and (
                bars[px].l <= lower[px] + LIMIT_OFFSET if prev.side == -1
                else bars[px].h >= upper[px] - LIMIT_OFFSET
            )
        origin = session_id(bars[px]) if prev else None
        while cursor < len(candidates) and candidates[cursor][0] < px:
            cursor += 1
        for i, side in candidates[cursor:]:
            if blocked and side != prev.side and origin == session_id(bars[i]):
                if delay != "initial bar" or i == px:
                    continue
            f = i+1
            match = (bars[f].time, side, bars[f].o) == (t.et, t.side, t.ep)
            scores["exact" if match else "miss"] += 1
            if not match:
                mismatches.append((t.n, i-px, e-px, None if prev is None else prev.exit, tags))
            break
    return scores, mismatches


def main():
    for bars, trades in (
        (load_bars(TICK_BARS), load_trades(DOC)),
        (load_bars(MINUTE_BARS, "2025-11-02 17:00", "2026-11-14"), load_trades(KEY)),
    ):
        print("oracle count", len(trades))
        series, mapped = bands(bars), ordered_mapping(bars, trades)
        entries = candidates_from_signals(make_signals(bars, series))
        variants = ["none", "market requested", "target", "stop", "either", "target path first",
                    "target at open", "stop at open"]
        for tag, delay in product(variants, ("initial bar", "window")):
            scores, misses = test(bars, series, mapped, trades, entries, tag, delay)
            print(tag, delay, dict(scores))
            if delay == "window" and tag in {"none", "target", "stop", "target path first"}:
                print("first misses", misses[:35])
        for tag, arm in product(
            ("market requested", "target", "stop", "either"),
            ("opposing sole signal", "any sole signal", "opposing even if dual"),
        ):
            scores, misses = test(bars, series, mapped, trades, entries, tag, arm)
            print(tag, arm, dict(scores))
            if tag == "target":
                print("first misses", misses[:35])


if __name__ == "__main__":
    main()
