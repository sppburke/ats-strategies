"""Test the unchanged default readings on the three other available fit series."""
import json
from pathlib import Path

from characterize import DATA
from followup import READINGS, TIES
from replay import WARMUP, build_bars, conditional_entries, conditional_exits, pfe, read_minutes, score, simulate, trades_for

INSTRUMENTS = [('ES', .25, 50), ('YM', 1, 5), ('RTY', .1, 50)]
OUT = Path(__file__).resolve().parent


def main():
    output = {}
    for name, tick, point in INSTRUMENTS:
        oracle = trades_for('fit_' + name, tick)
        data = read_minutes(DATA.with_name(name + '_1min.csv'), tick)
        bars = build_bars(data, 88, 'aligned')
        signals = {'slope': pfe(bars, tick_size=tick)}
        start = bars[WARMUP + 1].stamp
        print(name, 'scoring from', start, 'until', bars[-1].stamp)
        oracle = [t for t in oracle if t.entry <= bars[-1].stamp]
        summary = {'start': str(start), 'end': str(bars[-1].stamp), 'readings': {}}
        for label, rule in READINGS:
            conditional, _ = conditional_entries(bars, signals, oracle, rule, WARMUP)
            simulated = simulate(bars, signals, rule, TIES, tick * point)
            free = score(simulated, oracle, start)
            print(label, dict(conditional), free)
            summary['readings'][label] = {'conditional': dict(conditional), 'free': free}
            if label == 'G6':
                ours = {(t.entry, t.side) for t in simulated if t.entry >= start}
                theirs = {(t.entry, t.side) for t in oracle if t.entry >= start}
                print('G6 extra', sorted(ours-theirs), 'missing', sorted(theirs-ours))
        count, misses = conditional_exits(bars, oracle, TIES, WARMUP + 1, signals['slope'], READINGS[0][1])
        print('exit and fill', dict(count))
        for trade, guess, _ in misses[:4]:
            print('exit miss', trade, 'predicted',
                  (bars[guess[0]].stamp, guess[1], guess[2]) if guess else None)
        summary['exits'] = dict(count)
        output[name] = summary
    (OUT / 'cross_instruments.json').write_text(json.dumps(output, indent=2) + '\n')


if __name__ == '__main__':
    main()
