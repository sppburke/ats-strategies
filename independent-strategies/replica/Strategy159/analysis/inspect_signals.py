"""Evaluate source predicates on the oracle's signal and market-exit bars."""
from bisect import bisect_left
from collections import Counter
from statistics import median

from replay import (ARCHIVE, BB_MULT, BREAKOUT, DEAD_ZONE, KEY, MARKET_NAMES, READINGS,
                    WINDOW_START, conditioned_schedule, indicators, levels, oracle, parse_bars)


def snapshot(feat):
    c, fast, slow, df, ds, a, rsi, mac, avg, mid, sd, hi, lo, _, _ = feat
    z = (c - mid) / sd if sd else 0.0
    momentum = 1 if mac > max(avg, 0) else -1 if mac < min(avg, 0) else 0
    ema = 1 if c > fast > slow else -1 if c < fast < slow else 0
    breakout = 1 if c > hi else -1 if c < lo else 0
    return rsi, z, momentum, ema, breakout, a, c


def main():
    bars = parse_bars()
    index = {row[0]: j for j, row in enumerate(bars)}
    start = bisect_left([b[0] for b in bars], WINDOW_START)
    feat = [None] * start + indicators(bars[start:])
    trades = oracle(KEY)
    selected = (0, 1, 4, 6, 13)
    schedules = [
        conditioned_schedule(READINGS[k], bars, feat, index, trades, start + 73)
        for k in selected
    ]
    census = Counter()
    def alerts(schedule):
        raw, allocated, flatten = schedule
        return f"{raw}/{''.join(o[0][0]+o[0][-1] for o in allocated)}" + ("F" if flatten else "")

    print("Trade, label, entry, exit, exit label | entry RSI z MACD EMA priorBreakout | exit RSI z MACD EMA"
          " | entry source variants A B E G N")
    for t in trades:
        s, x = index[t["e"]] - 1, index[t["x"]] - 1
        rsi, z, mac, ema, brk, atr, c = snapshot(feat[s])
        xr, xz, xm, xe, *_ = snapshot(feat[x])
        side, tag = t["side"], t["es"][:-4] if t["side"] == 1 else t["es"][:-5]
        print(f"{t['n']:02d} {t['es']:10s} {t['e']:%F %R} {t['x']:%R}"
              f" {t['xs']:13s} | {rsi:5.1f} {z:+5.2f} {mac:+d} {ema:+d} {brk:+d}"
              f" | {xr:5.1f} {xz:+5.2f} {xm:+d} {xe:+d}"
              f" | {' '.join(alerts(v[s]) for v in schedules)}")
        census[tag, "entry"] += 1
        census[tag, "in RSI 20..80"] += 20 < rsi < 80
        census[tag, "reversion RSI tail (<30 or >70)"] += (rsi < 30 if side == 1 else rsi > 70)
        census[tag, "correct reversion z sign"] += z * side < 0
        census[tag, "outside literal no-trade zone"] += abs(z) > DEAD_ZONE * BB_MULT
        census[tag, "outside 2 stdev"] += abs(z) >= BB_MULT / 10
        census[tag, "in alignment on EMA and MACD"] += mac == ema == side
        census[tag, "prior breakout"] += brk == side
        if t["xs"] not in MARKET_NAMES.values():
            f = tuple(round(v, 4) for v in feat[s][:11])
            print("   protective order price, signal-close levels, exit-preceding levels, "
                  "one bar before entry inputs:", t["xp"],
                  levels(ARCHIVE, t["es"], side, feat[s]), levels(ARCHIVE, t["es"], side, feat[x]), f)
            if t["xs"] == "Profit target":
                for j in range(s, x + 1):
                    _, _, _, _, _, _, _, _, _, mid, sd, *_ = feat[j]
                    print(f"   target candidate {bars[j][0]:%R}, mid={mid:.4f},"
                          f" literal target={mid + side * 0.5 * BB_MULT * sd:.4f},"
                          f" tenths target={mid + side * sd:.4f}, {bars[j][1:]}")
    print("Census by signal family:")
    for (tag, name), count in sorted(census.items()):
        print(f"  {tag:5s} {name}: {count}")


if __name__ == "__main__":
    main()
