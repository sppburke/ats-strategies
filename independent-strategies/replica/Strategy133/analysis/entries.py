"""Conditional next-fill tests from each oracle exit, using fixed panel readings."""
from collections import Counter
from itertools import product

from common import (BARS_REQUIRED, DOC, END, ICE_MIN_BARS, KEY, LIMIT_OFFSET, MINUTE_BARS,
                    REENTRY_BARS, START, TICK_BARS, WIDTH_LOOKBACK, align, load_bars, load_trades)
from study import bands, conditions, prices


def gate(bar, mode="seconds"):
    if mode == "minute":
        return bar.clock >= START or bar.clock <= END
    if mode == "strict":
        return bar.time[11:19] >= "21:45:00" or bar.time[11:23] <= "00:00:00.000"
    if mode == "exclusive-start":
        return bar.time[11:19] > "21:45:00" or bar.time[11:19] <= "00:00:00"
    return bar.time[11:19] >= "21:45:00" or bar.time[11:19] <= "00:00:00"


def make_signals(bars, series, time_gate="seconds"):
    m, upper, lower = series
    signals = []
    for i, bar in enumerate(bars):
        if i < BARS_REQUIRED or not gate(bar, time_gate):
            continue
        rules = conditions(bars, series, i)
        for source, long_value, short_value in (("wick", bar.l, bar.h), ("close", bar.c, bar.c)):
            for base, band_i, round_band in (
                ("current raw", i, False), ("current rounded", i, True), ("previous raw", i-1, False),
            ):
                dn, up = lower[band_i], upper[band_i]
                if round_band:
                    dn, up = round(dn), round(up)
                rules[f"{source} within offset, {base}"] = (
                    long_value <= dn + LIMIT_OFFSET, short_value >= up - LIMIT_OFFSET
                )
            prev = bars[i-1]
            pl, ph = (prev.l, prev.h) if source == "wick" else (prev.c, prev.c)
            a, b = rules[f"{source} within offset, current raw"]
            rules[f"{source} crosses into offset"] = (
                a and pl > lower[i-1]+LIMIT_OFFSET, b and ph < upper[i-1]-LIMIT_OFFSET
            )
        widths = [upper[j]-lower[j] for j in range(max(0, i-WIDTH_LOOKBACK+1), i+1)]
        relative = [width / m[j] for width, j in zip(widths, range(max(0, i-WIDTH_LOOKBACK+1), i+1))]
        ice = {
            "ungated": True,
            "lookback max": widths[-1] <= max(widths),
            "min-to-max at 100%": widths[-1] <= min(widths) + (max(widths)-min(widths)),
            "mean width": widths[-1] <= sum(widths)/len(widths),
            "mean relative width": relative[-1] <= sum(relative)/len(relative),
            "percentile at 100%": True,
        }
        signals.append((i, rules, ice, {side: prices(bars, series, i, side) for side in (1, -1)}))
    return signals


def order_price(side, bar, limit):
    if limit is None:
        return bar.o
    if side == 1 and bar.l < limit:
        return min(bar.o, limit)
    if side == -1 and bar.h > limit:
        return max(bar.o, limit)
    return None


def predictions(bars, signals, trigger, price, width="ungated", priority=1, lifetime=1,
                fill_on_touch=False, renewal=False):
    """List the first actionable fill from each eligible close, independent of flat history."""
    candidates = []
    next_allowed = 0
    for i, rules, ice, bases in signals:
        if not ice[width] or i + 1 == len(bars) or i < next_allowed:
            continue
        go_long, go_short = rules[trigger]
        if not go_long and not go_short:
            continue
        side = priority if go_long and go_short else (1 if go_long else -1)
        limit = None
        if price != ("market", 0):
            base, shift = price
            limit = bases[side][base] + side * LIMIT_OFFSET * shift
        for j in range(i+1, min(i+lifetime+1, len(bars))):
            b = bars[j]
            ep = order_price(side, b, limit)
            if fill_on_touch and limit is not None and ep is None and (b.l if side == 1 else b.h) == limit:
                ep = limit
            if ep is not None:
                candidates.append((i, j, side, ep))
                if renewal:
                    next_allowed = j
                break
    return candidates


def compare(candidates, trades, mapping, cooldown=0, details=False):
    stats, timing, misses = Counter(), Counter(), []
    cursor = 0
    for k, (t, (e, x)) in enumerate(zip(trades, mapping)):
        prev = 0 if k == 0 else mapping[k-1][1]
        if e is None or prev is None:
            continue
        while cursor < len(candidates) and candidates[cursor][0] < prev+cooldown:
            cursor += 1
        if cursor >= len(candidates):
            stats["missing"] += 1
            continue
        i, j, side, ep = candidates[cursor]
        if e == j and t.side == side:
            stats["stamp and side"] += 1
            if ep == t.ep:
                stats["entry exact"] += 1
                continue
        elif e == j:
            stats["wrong side"] += 1
        else:
            stats["early" if j < e else "late"] += 1
            timing[j-e] += 1
        if details:
            misses.append((t.n, prev, e, j, i, t.side, side, t.ep, ep))
    return stats, timing, misses


def main():
    for dataset, trades in (
        (load_bars(TICK_BARS), load_trades(DOC)),
        (load_bars(MINUTE_BARS, "2025-11-02 17:00", "2026-11-14"), load_trades(KEY)),
    ):
        mapped = align(dataset, trades)
        series = bands(dataset)
        signals = make_signals(dataset, series)
        print("Oracle count", len(trades), "rows score includes first eligible fill")
        tests = []
        prices_to_test = [("market", 0)] + list(product(
            ("close", "outer band", "wick", "previous close"), (1, -1)
        ))
        for rule, price in product(signals[0][1], prices_to_test):
            c = predictions(dataset, signals, rule, price)
            report, _, _ = compare(c, trades, mapped)
            tests.append((report["entry exact"], rule, price))
            print("base", rule, price, dict(report))
        print("leading base reading", sorted(tests, reverse=True)[:12])
        _, rule, price = max(tests)
        for width, life, priority in product(signals[0][2], (1, REENTRY_BARS), (1, -1)):
            c = predictions(dataset, signals, rule, price, width, priority, life, renewal=life>1)
            report, _, _ = compare(c, trades, mapped)
            print("width, life, priority", width, life, priority, dict(report))
        for cooldown in (0, REENTRY_BARS-1, REENTRY_BARS):
            for gate_name in ("seconds", "minute", "strict", "exclusive-start"):
                series_signals = signals if gate_name == "seconds" else make_signals(dataset, series, gate_name)
                c = predictions(dataset, series_signals, rule, price)
                report, timing, misses = compare(c, trades, mapped, cooldown, details=True)
                print("cooldown, gate", cooldown, gate_name, dict(report), timing.most_common(8))
                if cooldown == 0 and gate_name == "seconds":
                    print("first misses", misses[:20])
        print()


if __name__ == "__main__":
    main()
