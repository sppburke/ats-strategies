"""Print all best-reading extra/missing entries and same-date trade histories."""
from collections import defaultdict

from replay import (MIN_BARS, WARMUP, WINDOWS, ENTRY_RULES, EXIT_RULES, build_bars,
                    pfe, read_minutes, simulate, trades_for)


def main():
    data = read_minutes()
    for name, period, first in WINDOWS:
        oracle = trades_for(name)
        bars = build_bars(data, period, 'aligned', first)
        signals = {'slope': pfe(bars)}
        sim = simulate(bars, signals, ENTRY_RULES[0], EXIT_RULES[1])
        start = bars[(MIN_BARS if name == 'key' else WARMUP) + 1].stamp
        ours = {(t.entry, t.side): t for t in sim if t.entry >= start}
        theirs = {(t.entry, t.side): t for t in oracle if t.entry >= start}
        affected = defaultdict(list)
        bar_at = {b.stamp: i for i, b in enumerate(bars)}
        for key in ours.keys() ^ theirs.keys():
            trade = ours.get(key) or theirs[key]
            affected[trade.entry.date()].append(trade)
        print(name, 'affected dates', len(affected), 'extra', len(ours.keys() - theirs.keys()),
              'missing', len(theirs.keys() - ours.keys()))
        for date, exceptions in sorted(affected.items()):
            print(date, 'observed last minute', data[date][-1][0] if date in data else None)
            running = 0
            for t in sorted(set(exceptions + [t for t in oracle if t.entry.date() == date])):
                status = 'extra' if (t.entry, t.side) not in theirs else 'missing' if (t.entry, t.side) not in ours else 'shared'
                if status == 'missing' and t not in exceptions:
                    continue
                j = bar_at.get(t.entry)
                if status != 'extra':
                    running += t.pnl
                print(' ', status, t.entry.time(), t.side, t.exit.time(), t.exit_name, t.pnl,
                      'oracle cumulative', running, 'signal',
                      (bars[j-1].stamp.time(), signals['slope'][j-1]) if j else None)


if __name__ == '__main__':
    main()
