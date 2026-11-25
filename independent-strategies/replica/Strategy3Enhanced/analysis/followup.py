"""Score fill and managed reversal readings, keeping first-pass scores intact."""
import json
from pathlib import Path

from replay import (ENTRY_RULES, EXIT_RULES, MIN_BARS, WARMUP, WINDOWS, build_bars,
                    conditional_entries, conditional_exits, pfe, read_minutes, score,
                    simulate, trades_for)

OUT = Path(__file__).resolve().parent
CORE = ENTRY_RULES[0]
TIES = EXIT_RULES[1]
READINGS = [
    ('E1', CORE),
    ('E3', ENTRY_RULES[2]),
    ('E16', ENTRY_RULES[15]),
    ('G1', CORE._replace(reverse_gate='opposite-signal')),
    ('G2', CORE._replace(reverse_gate='any-bracket')),
    ('G3', CORE._replace(reverse_gate='slope-change')),
    ('G4', CORE._replace(reverse_gate='first-signal')),
    ('G5', CORE._replace(reverse_gate='old-target-slope')),
    ('G6', CORE._replace(reverse_gate='old-target-rejected')),
]
SELECTED = READINGS[-1][1]


def main():
    data = read_minutes()
    output = {}
    for name, period, first in WINDOWS:
        bars = build_bars(data, period, 'aligned', first)
        signals = {'slope': pfe(bars)}
        oracle = trades_for(name)
        warmup = MIN_BARS if name == 'key' else WARMUP
        first_signal = bars[warmup].stamp
        start = bars[warmup + 1].stamp
        bounds = {b.stamp for b in bars}
        local = [t for t in oracle if t.entry >= bars[0].stamp]
        absent = sum(t.entry not in bounds or t.exit not in bounds for t in local)
        print(name, 'first signal', first_signal, 'first fill cutoff', start,
              'dates thru', bars[-1].stamp, 'unaligned trades', absent)
        summary = {'start': str(start), 'unaligned': absent, 'readings': {}}
        for label, rule in READINGS:
            counts, _ = conditional_entries(bars, signals, oracle, rule, warmup)
            sim = simulate(bars, signals, rule, TIES)
            metrics = score(sim, oracle, start)
            print(label, dict(counts), metrics)
            summary['readings'][label] = {'conditional': dict(counts), 'free': metrics}
        counts, misses = conditional_exits(bars, oracle, TIES, warmup + 1, signals['slope'], CORE)
        print('aligned exits', dict(counts), 'misses', misses[:5])
        summary['exits'] = dict(counts)
        if first is not None:
            native_start = bars[MIN_BARS + 1].stamp
            summary['full'] = {}
            for label, rule in (READINGS[0], READINGS[-1]):
                full = score(simulate(bars, signals, rule, TIES), oracle, native_start)
                print(label, 'full run, independent startup', native_start, full)
                summary['full'][label] = full
        output[name] = summary
    (OUT / 'followup.json').write_text(json.dumps(output, indent=2) + '\n')


if __name__ == '__main__':
    main()
