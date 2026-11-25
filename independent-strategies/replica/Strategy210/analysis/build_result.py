#!/usr/bin/env python3
"""Build RESULT.json from the audited settings and the final replay checks."""
import csv
import json
import re
from pathlib import Path

from data210 import RUNS, RUN_NAMES, panel
from write_sources import KEYS, literal

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FINAL = HERE / 'final_metrics.json'
EXIT_SCORES = HERE / 'flow_exit_scores.csv'
OUT = ROOT / 'RESULT.json'
SCRUB_SOURCE = re.compile(r'//[^\n]*|"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'')
READINGS = (
    ('Wilder ATR(14) on the signal, execution anchor, nearest tick, strict-through, stop-first',
     'A 2,575/2,575 and B 1,227/1,227 local long-window bracket exits exact. Full bracket matrix: analysis/bracket_scores.csv.'),
    ('Wilder high-low range (14) without previous-close gaps, signal sample, fill base',
     'A 2,249/2,575 and B 1,046/1,227 first-hit brackets for strict through and stop-first.'),
    ('Limit touch with the winning ATR and stop-first', 'A 2,560/2,575 and B 1,222/1,227 first-hit brackets.'),
    ('Target first on bars containing both brackets', 'A 2,574/2,575 and B 1,227/1,227 first-hit brackets.'),
    ('First signal matrix: last change, net displacement, EMA velocity, OLS slope and Reynolds ratios',
     'Best conditional counts A 1,079/5,689 and B 968/5,606. Per-reading results: analysis/entry_scores.csv.'),
    ('Window displacement with one-bar, square-root and Window ATR horizons and alternate Reynolds regimes',
     'Unfiltered drift A 2,417/5,689 and B 2,031/5,606 conditional. Per-reading results: analysis/displacement_scores.csv.'),
    ('ATR-normalized activity forms and Reynolds regime combinations',
     'Best is mean absolute close change divided by signal ATR(14): A 5,689/5,689 and B 5,604/5,606 before order conflicts. '
     'Some Reynolds conditions tie this rule. Per-reading scores: analysis/activity_scores.csv.'),
    ('Cross into the mean absolute change band', 'A 3,667/5,689 and B 3,926/5,606 conditional.'),
    ('Mean absolute change minimum alone or strict rather than inclusive bounds',
     'Ties baseline A and B at the audited values. Per-reading replay: analysis/replay_scores.csv.'),
    ('Strict Window displacement reversal and market exit before brackets',
     'All four conditional exit scores exact. A 5,690/5,690 and B 5,607/5,607 long, A 1,371/1,371 and B 1,342/1,342 short.'),
    ('Zero displacement also exits, market priority', 'A 5,573/5,690 and B 5,451/5,607 conditional exits.'),
    ('Bracket first, or opening bracket gap before market exit',
     'Bracket first A 5,156/5,690 and B 5,161/5,607. Gap only A 5,690/5,690 and B 5,606/5,607. Exit matrix: analysis/flow_exit_scores.csv.'),
    ('Eastern time conversion, and strict Central time edges',
     'Eastern A 4,680/5,689 and B 4,596/5,606 conditional. Strict Central A 5,460/5,689 and B 5,375/5,606.'),
    ('Permit entry at the daily realized loss limit', 'A adds 12 and B adds 5 simulated trades above baseline.'),
    ('Net realized loss versus symmetric realized P&L and gross realized losing trades',
     'The audited long B shows zero further entries under the net loss gate, versus 786 violations of a symmetric cap and 229 of a gross loss cap. See analysis/discrepancy.out.'),
    ('Calendar day or CME trading date reset', 'Equivalent with the audited daytime entry window.'),
    ('Baseline band without a competing-target re-entry rule',
     'A 5,690/5,690. B 5,606/5,607 modeled rows identical with two simulated-only entries. Both short windows exact.'),
    ('Suppress a qualifying historical re-entry when the old target competes, without consuming the slot',
     'B 5,605/5,606 conditional, with 5,607 matching rows and one extra simulated trade.'),
    ('Suppress a qualifying historical re-entry when the old target competes, and consume its daily slot',
     'A 5,690/5,690 and B 5,607/5,607 modeled long-window rows. Both short windows exact. Same-side and any-side restrictions tie. '
     'Full stop/target conflict scores: analysis/managed_conflict_scores.csv.'),
)


def verify_source(class_name, settings):
    source = (ROOT / f'{class_name}.cs').read_text()
    assert f'public class {class_name} : Strategy' in source and f'Name = "{class_name}";' in source
    assert 'namespace NinjaTrader.NinjaScript.Strategies' in source
    assert 'Calculate = Calculate.OnBarClose;' in source and 'BarsRequiredToTrade = 40;' in source
    assert f'EntriesPerDirection = {settings["EntriesPerDirection"]};' in source
    for prop in KEYS:
        if prop not in settings:
            continue
        assert re.search(r'\[NinjaScriptProperty\][^\n]*(?:\n[^\n]*?){1,4}\b' + prop + r'\s*\{ get; set; \}', source), prop
        assert f'{prop} = {literal(settings[prop])};' in source, prop
    for label in ('NS_FlowLong', 'NS_FlowShort', 'NS_FlowBreak'):
        assert f'"{label}"' in source
    stack = []
    pairs = {')': '(', '}': '{', ']': '['}
    for ch in SCRUB_SOURCE.sub('', source):
        if ch in pairs.values():
            stack.append(ch)
        elif ch in pairs:
            assert stack and stack.pop() == pairs[ch]
    assert not stack


def read_exit_counts():
    with EXIT_SCORES.open(newline='') as stream:
        return {r['run']: (int(r['all exact']), int(r['total'])) for r in csv.DictReader(stream)
                if r['flow break'] == 'strict reversal' and r['priority'] == 'market'}


def main():
    final = json.loads(FINAL.read_text())
    exit_counts = read_exit_counts()
    by_run, boxes = {}, []
    classes = ['Strategy210AIndep', 'Strategy210BIndep']
    for index, run in enumerate(RUN_NAMES):
        class_name = classes[index % len(classes)]
        p = panel(run)
        verify_source(class_name, p)
        m = final[run]
        x, n = exit_counts[run]
        assert x == n == m['oracle_trades'] == m['sim_trades'] == m['identical']
        assert m['conditional_entry_exact'] == f'{n - 1}/{n - 1}'
        assert m['recall'] == m['precision'] == 1.0 and m['net_sim'] == m['net_oracle']
        window = '2022-12-12 through 2026-11-13 US Central' if index < 2 else '2025-11-01 through 2026-11-13 US Central'
        keep = ('conditional_entry_exact', 'free_running_identical_pct', 'recall', 'precision', 'net_sim', 'net_oracle',
                'oracle_trades', 'sim_trades', 'shared_entries', 'identical')
        by_run[run] = {'window': window, 'exit_model_exact': f'{x}/{n}', **{k: m[k] for k in keep}}
        params = {k: (int(p[k]) if k in {'Window', 'LaminarRe', 'TurbulentRe', 'MaxTradesPerDay',
                                         'StartTime', 'EndTime', 'MaxPyramidContracts'} else
                      p[k] if k in {'ReverseSignals', 'CalendarCells'} else float(p[k]))
                  for k in KEYS if k in p}
        boxes.append({'class': class_name, 'instrument': p['textBox'], 'bar_type': p['PART_editor'],
                      'bar_value': int(p['Value']), 'from': p['From'], 'to': p['To'],
                      'trading_hours': p['TradingHoursInstance'], 'params': params, 'compare_with': str(RUNS / run)})
        print(run, f"{n} exact rows; {m['conditional_entry_exact']} next entries; ${m['net_sim']:,.0f}")
    result = {'base': 'Strategy210', 'classes': classes, 'verdict': 'exact-candidate',
              'primary_oracle': str(RUNS / RUN_NAMES[0]), 'local': by_run[RUN_NAMES[0]],
              'local_by_oracle': by_run, 'box_runs': boxes,
              'unresolved': [
                  'Native NinjaTrader 8.1.7.2 compilation and all four native trade-export comparisons are pending. The long-run segment before December 12, 2022 and export-only fields including MAE and MFE were outside the local comparison.',
                  'LaminarRe and TurbulentRe are informational in these classes. The four default-window oracles do not distinguish the active Reynolds formula or its parameter sensitivity.',
                  'The competing-target historical slot rule reproduces the March 8, 2024 B divergence. Native order traces are required to establish the managed-order mechanism and any same-side restriction.',
                  'The measured windows do not distinguish strict versus inclusive activity edges, the late entry-time edge, or platform calendar date versus CME date. Nondefault B calendar, pyramid, and reverse behavior is unverified.'
              ], 'readings_tried': [{'reading': name, 'score': score} for name, score in READINGS]}
    OUT.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    for source in HERE.glob('*.py'):
        compile(source.read_text(), str(source), 'exec')
    print('Panel defaults, configured class names, source delimiters, all finalist metrics and Python syntax verified.')
    print('Native NinjaTrader compilation is pending.')


if __name__ == '__main__':
    main()
