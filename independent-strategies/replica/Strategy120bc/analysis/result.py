"""Build the probe-by-probe evidence and uncensored forecast for the native candidate."""
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path

from followup import flags_from_prices, load_daily_inputs, settlement_prices
from inputs import AUDIT, POINT_VALUE, REPLICATION, entry, load_hours, read_probes, window
from model import Market, stochastic, warmups
from score import comparable

OUT = Path(__file__).resolve().parent
WARMUP = 'daily-12-last-date-used'
MAX_BARS = 5  # Probe panel. Its native repair is a forecast beyond the keyed failure.
UNRESOLVED = [
    'Provider Daily OHLC and official settlement values are absent. An intraday settlement proxy '
    'matches 184 of 187 observed row-and-stop prefixes and misses three; the native candidate '
    'uses the provider daily series.',
    'The 2019-07 120c probe has zero rows and an empty error log. Its censoring point and '
    'whether it ran to completion are unknown.',
    'The probes distinguish rising from falling daily K. They do not resolve how tied K is treated.',
    'Only the default long base, enabled classifier switches and disabled EMA regime were probed. '
    'Native execution, post-stop exits and the 5-bar repair have not been measured in NinjaTrader here.',
]


def stamp(value):
    return value.isoformat(sep=' ', timespec='minutes')


def compact_trade(trade, market):
    return {
        'entry_ct': stamp(market.bars[trade.entry_bar].end),
        'exit_ct': stamp(market.bars[trade.exit_bar].end),
        'side': 'Long' if trade.side == 1 else 'Short',
        'entry_price': trade.entry_price,
        'exit_price': trade.exit_price,
        'exit_name': trade.exit_name,
    }


def compact_observed(row):
    e, x, side, ep, xp, exit_name = comparable(row)
    return {
        'entry_ct': stamp(e), 'exit_ct': stamp(x), 'side': side,
        'entry_price': ep, 'exit_price': xp, 'exit_name': exit_name,
    }


def signal_schedule(market, ready, through):
    """Calendar-date opportunities while flat, including a final-bar date reservation."""
    used = None
    for j, bar in enumerate(market.bars):
        if j >= through:
            break
        if ready[j] and market.entry_time[j] and bar.end.date() != used:
            used = bar.end.date()
            if not market.is_last[j] and j + 1 <= through:
                yield j


def surviving_sides(market, stop):
    bar = market.bars[stop]
    sides = []
    for side in (1, -1):
        pos = market.bracket(stop - 1, stop, side)
        if side == 1:
            remains_open = bar.low > pos.stop and bar.high <= pos.target
        else:
            remains_open = bar.high < pos.stop and bar.low >= pos.target
        if remains_open:
            sides.append('Long' if side == 1 else 'Short')
    return sides


def score_count():
    counts = {}
    for filename in ('classifier_scores.csv', 'followup_scores.csv', 'warmup_scores.csv'):
        with (OUT / filename).open(newline='') as stream:
            data = list(csv.DictReader(stream))
        assert len(data) == len({r['reading'] for r in data})
        assert all(r['b_windows'] == r['c_windows'] == '94' for r in data)
        counts[filename] = len(data)
    return counts


def main():
    bars = load_hours('one')
    probes = read_probes()
    _, settlement = load_daily_inputs()
    native_a_rows = read_rows_checked()
    native_a = {entry(row): row for row in native_a_rows}
    output, observations = {}, Counter()
    for p in probes:
        m = Market(window(bars, p))
        ready = warmups(m)[WARMUP]
        n = len(m.bars)
        baseline = m.run('a', [False] * n, [True] * n, censored=False)
        daily = list(settlement_prices(m.daily, settlement))
        bad = flags_from_prices(m, daily)
        daily_k = stochastic(daily)['K']
        clipped = m.run(p.variant, bad, ready, consume_skip=True)
        native = m.run(p.variant, bad, ready, censored=False, consume_skip=True, max_bars=MAX_BARS)
        assert not p.rows or p.stop is not None
        assert all(r[6] == r[7] and r[9] == 'Profit target' for r in p.rows)
        observed = [compact_observed(row) for row in p.rows]
        modeled = [compact_trade(t, m) for t in clipped.trades]
        through = p.stop
        same_cutoff = clipped.stop_bar == through if through is not None else None
        rows_agree = observed == modeled
        observed_times = {entry(r) for r in p.rows}
        inferred_skips = None
        constraints = []
        terminal_sides = None
        if through is not None:
            schedule = list(signal_schedule(m, ready, through))
            assert all(m.times[entry(row)] - 1 in schedule for row in p.rows)
            assert through - 1 in schedule
            possible_sides = surviving_sides(m, through)
            assert possible_sides
            if p.variant == 'b':
                assert 'Long' in possible_sides
            terminal_sides = ['Long'] if p.variant == 'b' else possible_sides
            if p.variant == 'b':
                inferred_skips = [
                    stamp(m.bars[j].end) for j in schedule
                    if j + 1 < through and m.bars[j + 1].end not in observed_times
                ]
            for j in schedule:
                side = None
                export_side = next((r[2] for r in p.rows if entry(r) == m.bars[j+1].end), None)
                if export_side is not None:
                    side = export_side
                elif j + 1 == through and len(terminal_sides) == 1:
                    side = terminal_sides[0]
                elif p.variant == 'b' and j + 1 < through:
                    side = 'Skip'
                if side is not None:
                    expected_bad = side in ('Skip', 'Short')
                    proxy_bad = bad[j]
                    observations[p.variant, 'constraint_total'] += 1
                    observations[p.variant, 'constraint_ok'] += expected_bad == proxy_bad
                    if expected_bad != proxy_bad:
                        i = m.sessions[j] - 1
                        constraints.append({
                            'signal_ct': stamp(m.bars[j].end),
                            'keyed_direction_inferred': side,
                            'proxy_bad': proxy_bad,
                            'proxy_k': round(daily_k[i], 6),
                            'proxy_previous_k': round(daily_k[i-1], 6),
                        })
        if through is not None:
            observations[p.variant, 'known'] += 1
            observations[p.variant, 'same_cutoff'] += same_cutoff
            observations[p.variant, 'joint'] += same_cutoff and rows_agree
        observations[p.variant, 'rows'] += len(observed)
        observations[p.variant, 'rows_found'] += sum(r in modeled for r in observed)
        observations[p.variant, 'rows_window'] += rows_agree
        baseline_before = [
            compact_trade(t, m) for t in baseline.trades if through is not None and t.entry_bar <= through
        ]
        forecast_before = [
            compact_trade(t, m) for t in native.trades if through is not None and t.exit_bar < through
        ]
        if same_cutoff and rows_agree:
            assert forecast_before == observed
        audited = []
        for index, row in enumerate(p.rows):
            fill = m.times[entry(row)]
            direction = 1 if row[2] == 'Long' else -1
            bracket = m.bracket(fill - 1, fill, direction)
            assert bracket.entry == float(row[4]) and bracket.target == float(row[5])
            points = direction * (bracket.target - bracket.entry)
            assert (int(row[0]), row[1], int(row[3]), row[15]) == (index, 'NQ DEC26', 1, 'Backtest')
            assert row[8] == ('BuyOpen' if direction == 1 else 'SellOpen')
            assert float(row[14]) == points
            assert float(row[10]) == float(row[13]) == POINT_VALUE * points
            assert float(row[11]) == float(row[12]) == 0
            a = native_a.get(entry(row))
            audited.append({
                'entry_ct': stamp(entry(row)),
                'same_time_audit_120a_side': a[2] if a else None,
                'matches_120a_audit_except_index': a is not None and a[1:] == row[1:],
            })
        output[p.name] = {
            'from': p.start.isoformat(),
            'through': p.end.isoformat(),
            'comparison': {
                'local_120a_first_trade': compact_trade(baseline.trades[0], m),
                'local_120a_total_trades': len(baseline.trades),
                'local_120a_fills_through_keyed_stop': (
                    None if through is None else [r['entry_ct'] for r in baseline_before]),
                'keyed_export_vs_full_native_120a_audit': audited,
                '120b_skipped_signal_times_inferred': inferred_skips,
            },
            'keyed': {
                'stop_bar_zero_based': through,
                'stop_bar_ct': stamp(m.bars[through].end) if through is not None else None,
                'failing_method': p.method,
                'terminal_sides_consistent_with_local_range': terminal_sides,
                'analyzer_summary_count': p.summary_count,
                'completed_trades': observed,
                'all_export_columns': p.rows,
            },
            'native_expectation': {
                'completes_without_keyed_exception': True,
                'keyed_completed_rows_target': p.rows if through is not None else None,
                'proxy_before_keyed_stop': forecast_before if through is not None else None,
                'proxy_native_full_window_total': len(native.trades),
                'proxy_native_full_window_long': sum(t.side == 1 for t in native.trades),
                'proxy_native_full_window_short': sum(t.side == -1 for t in native.trades),
                'proxy_reproduces_logged_stop': same_cutoff,
                'proxy_censored_stop_bar': clipped.stop_bar,
                'proxy_censored_stop_ct': (stamp(m.bars[clipped.stop_bar].end)
                                           if clipped.stop_bar is not None else None),
                'proxy_censored_completed_trades': modeled,
                'proxy_observed_prefix_matches': rows_agree,
                'proxy_direction_conflicts': constraints,
                'verification': ('censoring unknown' if through is None else
                                 'proxy agrees' if same_cutoff and rows_agree else 'proxy differs'),
            },
        }

    counts = score_count()
    result = {
        'base': 'Strategy120bc',
        'classes': ['Strategy120bIndep', 'Strategy120cIndep'],
        'verdict': 'partial',
        'expected_per_window': dict(sorted(output.items())),
        'unresolved': UNRESOLVED,
        'readings_scored': sum(counts.values()),
    }
    (OUT.parent / 'RESULT.json').write_text(json.dumps(result, indent=2) + '\n')
    write_window_table(output)
    print(counts)
    for variant in 'bc':
        print(variant, {key: value for (v, key), value in observations.items() if v == variant})


def read_rows_checked():
    from inputs import read_rows
    a = AUDIT / 'doc_Strategy120a_LIC/trades.csv'
    independent = REPLICATION / '_provenance/results/indep_120a_NQ60_1124b/trades.csv'
    assert sha256(a.read_bytes()).digest() == sha256(independent.read_bytes()).digest()
    rows = read_rows(independent)
    assert len(rows) == 2443
    for variant in 'bc':
        audit = read_rows(AUDIT / f'doc_Strategy120{variant}_LIC/trades.csv')
        probe = read_rows(REPLICATION / f'_data/probes819/pr819_120{variant}_w201901/trades.csv')
        assert audit == probe and len(audit) == 1
    return rows


def write_window_table(output):
    with (OUT / 'windows.csv').open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow([
            'window', 'from', 'through', '120a_first_fill_ct', '120a_local_trade_count',
            'keyed_stop_bar', 'keyed_stop_ct', 'keyed_completed_trades',
            'inferred_b_skip_signals_ct', 'proxy_censored_stop', 'proxy_censored_trades',
            'proxy_native_total', 'proxy_native_longs', 'proxy_native_shorts', 'verification',
        ])
        def trade_labels(rows):
            return ' | '.join(f"{r['entry_ct']} {r['side']} {r['entry_price']:.2f}/{r['exit_price']:.2f}"
                              for r in rows)
        for name, value in sorted(output.items()):
            a, k, proxy = (value[k] for k in ('comparison', 'keyed', 'native_expectation'))
            writer.writerow([
                name, value['from'], value['through'], a['local_120a_first_trade']['entry_ct'],
                a['local_120a_total_trades'], k['stop_bar_zero_based'], k['stop_bar_ct'],
                trade_labels(k['completed_trades']), ' | '.join(a['120b_skipped_signal_times_inferred'] or []),
                proxy['proxy_censored_stop_bar'], trade_labels(proxy['proxy_censored_completed_trades']),
                proxy['proxy_native_full_window_total'], proxy['proxy_native_full_window_long'],
                proxy['proxy_native_full_window_short'], proxy['verification'],
            ])


if __name__ == '__main__':
    main()
