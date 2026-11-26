"""Warmup readings scored on both variants, with a direction-free first-entry check."""
from collections import Counter
import csv
from pathlib import Path

from followup import flags_from_prices, load_daily_inputs, settlement_prices
from inputs import entry, load_hours, read_probes, window
from model import Market, warmups
from score import measure, write_scores

OUT = Path(__file__).resolve().parent


def main():
    probes = read_probes()
    bars = load_hours()
    _, settlement = load_daily_inputs()
    first = Counter()
    tally = {}
    for p in probes:
        market = Market(window(bars, p))
        bad = flags_from_prices(market, list(settlement_prices(market.daily, settlement)))
        for name, ready in warmups(market).items():
            run = market.run(p.variant, bad, ready, consume_skip=True)
            measure(tally.setdefault(name, Counter()), p, market, run)
            if p.variant == 'c' and p.stop is not None:
                first_observed = market.times[entry(p.rows[0])] if p.rows else p.stop
                first_scheduled = next(
                    j + 1 for j, _ in run.signals if not market.is_last[j])
                first[name] += first_scheduled == first_observed
    scores = write_scores(tally, OUT / 'warmup_scores.csv')
    with (OUT / 'warmup_first_entry.csv').open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['reading', 'first_120c_fill_bar_correct', 'first_120c_fill_bar_observed'])
        for name, _ in scores:
            writer.writerow([name, first[name], 93])
    print('Warmup readings:', len(scores))
    for name, counts in scores:
        print(name, first[name], counts['b_joint_windows'], counts['c_joint_windows'], sep='\t')


if __name__ == '__main__':
    main()
