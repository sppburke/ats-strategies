"""Validate exposed defaults and generate RESULT.json and the scored-reading table."""
import ast
import json
import re
from pathlib import Path

from characterize import ORACLES, PANEL, read_trades, selected_meta

HERE = Path(__file__).resolve().parent
WORK = HERE.parent
NAME = 'Strategy3EnhancedIndep'
PRIMARY, COMPARISON = 'doc', '30m'
MONTHS = {'JAN': '01', 'DEC': '12'}
G_NAMES = {
    'G1': 'After a same-bar reversal stop, suppress the new direction until an eligible opposite order',
    'G2': 'After any same-bar reversal bracket exit, suppress the new direction until an eligible opposite order',
    'G3': 'After a same-bar reversal stop, suppress the new direction until PFE slope changes',
    'G4': 'After a same-bar reversal stop, suppress only the first eligible signal',
    'G5': 'G3 only if the old target was reachable',
    'G6': 'Old target reachable and new side stops on reversal bar. Block its otherwise eligible PFE direction until another side is submitted or date changes',
}


def load(name):
    return json.loads((HERE / (name + '.json')).read_text())


def ratio(row):
    return f"{row.get('exact', 0)}/{row['total']}"


def display_instrument(raw):
    root, expiry = raw.split()
    return f'{root} {MONTHS[expiry[:3]]}-{expiry[3:]}'


def box_runs(panel):
    result = []
    for directory in ORACLES.values():
        meta = selected_meta(directory)
        assert {field: meta[field] for field in PANEL} == panel
        rows = read_trades(directory)
        assert rows[0][0] == '0'
        assert all(r[1] == rows[0][1] for r in rows)
        result.append({
            'class': NAME, 'instrument': display_instrument(rows[0][1]),
            'bar_type': meta['bar_type_applied'], 'bar_value': int(meta['bar_value_applied']),
            'from': meta['from_applied'], 'to': meta['to_applied'],
            'trading_hours': meta['TradingHoursInstance'], 'params': {},
            'compare_with': str(directory),
        })
    return result


def check_source(panel):
    source = (WORK / (NAME + '.cs')).read_text()
    assert 'namespace NinjaTrader.NinjaScript.Strategies' in source
    assert f'public class {NAME} : Strategy' in source and f'Name = "{NAME}";' in source
    defined = set(re.findall(r'public (?:bool|int|double) (\w+) \{ get; set; \}', source))
    assert defined == PANEL and source.count('[NinjaScriptProperty]') == len(PANEL)
    for field, value in panel.items():
        expected = str(value).lower() if isinstance(value, bool) else str(value)
        assert re.search(r'\b' + field + r' = ' + re.escape(expected) + r';', source)
    primary = selected_meta(ORACLES[PRIMARY])
    expected_analyzer = {
        'BarsRequiredToTrade': primary['BarsRequiredToTrade'],
        'Slippage': primary['Slippage'],
        'EntriesPerDirection': primary['EntriesPerDirection'],
        'EntryHandling': 'EntryHandling.' + primary['EntryHandling'],
        'OrderFillResolution': 'OrderFillResolution.' + primary['OrderFillResolution'],
        'MaximumBarsLookBack': 'MaximumBarsLookBack.' + primary['MaximumBarsLookBack'],
        'IsFillLimitOnTouch': str(primary['IsFillLimitOnTouch']).lower(),
        'IsExitOnSessionCloseStrategy': str(primary['IsExitOnSessionCloseStrategy']).lower(),
        'TimeInForce': 'TimeInForce.' + primary['TimeInForce'],
        'SetOrderQuantity': 'SetOrderQuantity.' + primary['SetOrderQuantity'],
        'IncludeCommission': str(primary['IncludeCommission']).lower(),
        'Calculate': 'Calculate.OnBarClose',
    }
    for field, expected in expected_analyzer.items():
        assert f'{field} = {expected};' in source
    for script in HERE.glob('*.py'):
        ast.parse(script.read_text(), filename=script.name)
    print('Static check passed for', len(PANEL), 'strategy panel defaults and',
          len(expected_analyzer), 'source-level Analyzer defaults. Python sources parsed.')


def scorecards(replay, followup, cross):
    report = [
        '# Fixed readings and scores',
        '',
        'The 88-minute column uses the primary local window. The 30- and 60-minute columns use the 300-bar warm-up. Entry scores count the correct next bar and side. Exit scores require the correct name, bar and price.',
    ]
    readings = []

    def table(title, values):
        report.extend(['', '## ' + title, '', '| Reading | Primary 88m | NQ 30m | NQ 60m | Short 88m |',
                       '|---|---:|---:|---:|---:|'])
        for reading, scores in values:
            report.append('| ' + ' | '.join([reading] + scores) + ' |')
            readings.append({'reading': reading, 'score': ', '.join(f'{k} {s}' for k, s in zip(('primary 88m', '30m', '60m', 'short 88m'), scores))})

    names = ('doc', '30m', '60m', 'key')
    for section in ('entries', 'exits'):
        table('First-pass ' + section, [(reading, [ratio(replay[k][section][reading]) for k in names])
                                      for reading in replay[PRIMARY][section]])
    for name in G_NAMES:
        text = name + ' ' + G_NAMES[name]
        scores = []
        for k in names:
            s = followup[k]['readings'][name]
            scores.append(f"{ratio(s['conditional'])} conditional, {s['free']['identical']}/{s['free']['oracle']} full")
        readings.append({'reading': text, 'score': ', '.join(f'{k} {s}' for k, s in zip(names, scores))})
    report += ['', '## Aligned follow-up entry and free replay',
               '', '| Reading | Primary conditional | Primary shared / simulated / oracle | 30m conditional | 30m shared / simulated / oracle | 60m conditional | Short 88m conditional |',
               '|---|---:|---:|---:|---:|---:|---:|']
    for label, row in followup[PRIMARY]['readings'].items():
        entries = [followup[k]['readings'][label] for k in names]
        conditionals = [ratio(row['conditional']) for row in entries]
        free = [f"{r['free']['shared']} / {r['free']['sim']} / {r['free']['oracle']}" for r in entries]
        report.append(f'| {label} | {conditionals[0]} | {free[0]} | {conditionals[1]} | {free[1]} | {conditionals[2]} | {conditionals[3]} |')

    report += ['', '## Cross-instrument follow-up',
               '', '| Instrument | Reading | Conditional decision | Shared / simulated / oracle | Identical trades |',
               '|---|---|---:|---:|---:|']
    for label, market in cross.items():
        for rule, entry in market['readings'].items():
            f = entry['free']
            report.append(f"| {label} | {rule} | {ratio(entry['conditional'])} | {f['shared']} / {f['sim']} / {f['oracle']} | {f['identical']} |")

    align = ('regular', 'observed', 'observed+minute')
    groups = {}
    line_iterator = iter((HERE / 'replay.txt').read_text().splitlines())
    for line in line_iterator:
        line = line.strip()
        if line in names:
            next(line_iterator)
            groups[line] = {a: int(next(line_iterator).split()[3]) for a in align}
    table('Bar alignment, missing entry or exit stamps', [(a, [str(groups[k][a]) for k in names]) for a in align] + [
        ('A1 keep ordinary timestamps for irregular file interruptions',
         [str(followup[k]['unaligned']) for k in names])])
    excursion_rows = {}
    for line in (HERE / 'excursions.txt').read_text().splitlines():
        if 'M1 misses' in line:
            label, body = line.split(' ', 1)
            excursion_rows[label] = ast.literal_eval(body.split(' M1 misses', 1)[0])
    table('Excursion field scores', [(model, [f"{excursion_rows[k][model]}/{excursion_rows[k]['oracle']}" for k in names])
                                     for model in ('M1', 'M2', 'M3', 'M4')])

    report.extend(['', 'Per-run free simulation, including net P&L for every first-pass pairing, is in [replay.txt](replay.txt). Follow-up scoring is in [followup.txt](followup.txt) and [cross_instruments.txt](cross_instruments.txt).'])
    (HERE / 'scorecards.md').write_text('\n'.join(report) + '\n')
    return readings


def main():
    replay, followup, cross = (load(name) for name in ('replay', 'followup', 'cross_instruments'))
    best = followup[PRIMARY]['readings']['G6']
    free, exits = best['free'], followup[PRIMARY]['exits']
    panel = {name: value for name, value in selected_meta(ORACLES[PRIMARY]).items() if name in PANEL}
    check_source(panel)
    runs = box_runs(panel)
    assert len(runs) == 22
    readings = scorecards(replay, followup, cross)
    result = {
        'base': 'Strategy3Enhanced', 'classes': [NAME], 'verdict': 'partial',
        'primary_oracle': str(ORACLES[PRIMARY]),
        'local': {
            'window': f"{followup[PRIMARY]['start']} through 2026-11-13 16:00:00 US Central",
            'conditional_entry_exact': ratio(best['conditional']),
            'exit_model_exact': ratio(exits),
            'free_running_identical_pct': free['identical_pct'] * 100,
            'recall': free['recall'], 'precision': free['precision'],
            'net_sim': free['net_sim'], 'net_oracle': free['net_oracle'],
        },
        'box_runs': runs,
        'unresolved': [
            'NinjaTrader 8.1.7.2 compile and native exports are pending. Python output matches all locally scored NQ exports, including byte equality on the three full NQ comparison windows.',
            'No local data for 2019–2022 or the 300-bar warm-up in the primary window.',
            'The measured reversal order-collision reading leaves small ES, YM and RTY fit-run differences. Its exact native trigger and remaining fit instruments are unverified.',
            'Historical tests reject the published all-trade win pause. The real-time daily reset and positive-P&L counting are independent interpretations.',
            'The four disabled regime filters and proprietary chart behavior have exposed panel fields only.',
        ],
        'readings_tried': readings,
    }
    (WORK / 'RESULT.json').write_text(json.dumps(result, indent=2) + '\n')
    print(f"Generated {len(runs)} box runs and {len(readings)} scored readings.")
    print('Primary', result['local'])


if __name__ == '__main__':
    main()
