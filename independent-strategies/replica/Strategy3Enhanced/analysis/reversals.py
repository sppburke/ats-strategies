"""Inspect every reversal whose new trade closed on the fill bar."""
from replay import (MIN_BARS, WARMUP, WINDOWS, ENTRY_RULES, EXIT_RULES, build_bars,
                    pfe, read_minutes, simulate, trades_for, REVERSE_NAME, STOP, TARGET)


def main():
    data = read_minutes()
    for name, interval, begin in WINDOWS:
        bars = build_bars(data, interval, 'aligned', begin)
        bar_index = {b.stamp: i for i, b in enumerate(bars)}
        direction = pfe(bars)
        real = trades_for(name)
        start = bars[(MIN_BARS if name == 'key' else WARMUP) + 1].stamp
        sim = simulate(bars, {'slope': direction}, ENTRY_RULES[0], EXIT_RULES[1])
        actual = {(t.entry, t.side) for t in real}
        extra = [t for t in sim if (t.entry, t.side) not in actual]
        print(name)
        for old, child in zip(real, real[1:]):
            if child.entry < start or old.exit_name != REVERSE_NAME or old.exit != child.entry or child.entry != child.exit:
                continue
            i = bar_index[child.entry]
            b = bars[i]
            below, above = b.open - b.low, b.high - b.open
            old_adverse, old_favorable = (below, above) if old.side == 1 else (above, below)
            new_adverse, new_favorable = old_favorable, old_adverse
            adverse_delta = (b.open - old.entry_price) * old.side
            old_bracket_hit = (adverse_delta - old_adverse <= -STOP, adverse_delta + old_favorable > TARGET)
            new_bracket_hit = (new_adverse >= STOP, new_favorable > TARGET)
            nearby = [str(t.entry.time()) for t in extra if t.entry.date() == child.entry.date() and t.entry > child.entry]
            next_day = [(str(t.entry.time()), t.side) for t in real if child.entry < t.entry and t.entry.date() == child.entry.date()][:3]
            print(b.stamp, 'old', old.side, old.pnl, 'new', child.exit_name, 'range near',
                  'high' if above <= below else 'low', 'old hit', old_bracket_hit, 'new hit', new_bracket_hit,
                  'slopes', direction[i:i+5], 'additional', nearby, 'actual later', next_day)


if __name__ == '__main__':
    main()
