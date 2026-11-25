"""Verify deliverable configuration and collect replay scores for the box handoff."""
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

from census import ORACLES, read_trades, settings
from properties import GROUPS
from replay import HERE

ROOT = HERE.parent
ARCHIVE_INDICATOR = Path('/mnt/data/ats-strategies/independent-strategies/DoubleStochasticsinput.cs')
STRATEGY = 'Strategy4455Indep'
PRIMARY = 'doc5'
ANALYZER = {
    'Calculate': 'Calculate.OnBarClose',
    'BarsRequiredToTrade': '50',
    'OrderFillResolution': 'OrderFillResolution.Standard',
    'IsFillLimitOnTouch': 'false',
    'Slippage': '2',
    'EntriesPerDirection': '1',
    'EntryHandling': 'EntryHandling.AllEntries',
    'MaximumBarsLookBack': 'MaximumBarsLookBack.TwoHundredFiftySix',
    'IsExitOnSessionCloseStrategy': 'true',
    'TimeInForce': 'TimeInForce.Gtc',
    'IncludeCommission': 'false',
    'SetOrderQuantity': 'SetOrderQuantity.Strategy',
    'DefaultQuantity': '1',
}


def check_source():
    source = (ROOT / (STRATEGY + '.cs')).read_text()
    panel = settings(ORACLES[PRIMARY])
    names = {field.split(':')[0] for _, fields in GROUPS for field in fields.split()}
    props = set(re.findall(r'\[NinjaScriptProperty\]\s*(?:\[[^\n]+\]\s*)*public \w+ (\w+) \{ get; set; }', source))
    assert names == props, (names - props, props - names)
    assert 'namespace NinjaTrader.NinjaScript.Strategies' in source
    assert f'public class {STRATEGY} : Strategy' in source
    assert source.count('{') == source.count('}')
    expected = dict(ANALYZER, Name=f'"{STRATEGY}"')
    for name in names:
        value = panel[name]
        if name == 'SessionStartTime':
            assert value == '08:30 AM'
            value = 'DateTime.MinValue.Add(new TimeSpan(8, 30, 0))'
        elif name == 'SessionEndTime':
            assert value == '03:00 PM'
            value = 'DateTime.MinValue.Add(new TimeSpan(15, 0, 0))'
        expected[name] = str(value).lower() if isinstance(value, bool) else value
    for name, value in expected.items():
        assert re.search(r'\b' + re.escape(name) + r'\s*=\s*' + re.escape(value) + ';', source), name
    for name in ('Long', 'Short', 'MACD Exit'):
        assert f' = "{name}";' in source
    ind = (ROOT / ARCHIVE_INDICATOR.name).read_bytes()
    assert ind == ARCHIVE_INDICATOR.read_bytes()
    print(f'Static source checks passed for {len(names)} panel properties and {len(ANALYZER)} Analyzer defaults')
    print('Bundled indicator equal to archive, SHA-256', hashlib.sha256(ind).hexdigest())


def make_box_runs():
    runs = []
    panel_names = {field.split(':')[0] for _, fields in GROUPS for field in fields.split()}
    primary_panel = settings(ORACLES[PRIMARY])
    for name, path in ORACLES.items():
        panel = settings(path)
        assert all(panel.get(key) == primary_panel[key] for key in panel_names), name
        runs.append({'class': STRATEGY, 'instrument': panel['textBox'], 'bar_type': panel['PART_editor'],
                     'bar_value': int(panel['Value']), 'from': panel['From'], 'to': panel['To'],
                     'trading_hours': panel['TradingHoursInstance'], 'params': {}, 'compare_with': str(path)})
    return runs


def main():
    check_source()
    replay = json.loads((HERE / 'scores.json').read_text())
    excursions = json.loads((HERE / 'excursions.json').read_text())
    scores = defaultdict(dict)
    for name, kind, reading, score in replay['readings']:
        scores[f'{kind}: {reading}'][name] = score
    for name, readings in excursions.items():
        for reading, counts in readings.items():
            if reading != 'export':
                total = replay['results'][name]['shared']
                scores[f'excursions: {reading}'][name] = f"{counts['both']}/{total} exact MAE and MFE"
    oracle_exits = {name: len(read_trades(path)) for name, path in ORACLES.items()}
    assert oracle_exits == {'doc5': 3814, 'cmp15': 740, 'key5': 562}
    print('Verified complete oracle counts', oracle_exits)
    cmp_csv = (HERE / 'cmp15_simulated_trades.csv').read_bytes()
    assert cmp_csv == (ORACLES['cmp15'] / 'trades.csv').read_bytes()
    assert excursions['cmp15']['export']['byte_exact']
    print('Independent 15-minute CSV equals oracle, SHA-256', hashlib.sha256(cmp_csv).hexdigest())

    local = replay['results'][PRIMARY]
    full_match = excursions[PRIMARY]['include-session-close']['all_trade_fields']
    union = local['oracle'] + local['sim'] - local['shared']
    assert full_match == local['identical'] == local['oracle'] and local['sim'] - local['oracle'] == 3
    entry_precision = local['shared'] / local['sim']
    entry_recall = local['shared'] / local['oracle']
    result = {
        'base': 'Strategy4455',
        'classes': [STRATEGY],
        'verdict': 'partial',
        'primary_oracle': str(ORACLES[PRIMARY]),
        'local': {
            'window': local['window'],
            'conditional_entry_exact': local['conditional_entry_exact'],
            'exit_model_exact': local['exit_model_exact'],
            'free_running_identical_pct': round(100 * full_match / union, 6),
            'recall': entry_recall,
            'precision': entry_precision,
            'net_sim': local['net_sim'],
            'net_oracle': local['net_oracle'],
        },
        'box_runs': make_box_runs(),
        'unresolved': [
            'Both 5-minute oracles omit three longs on the October 19, 2026 trading session that pass every published condition on the local bars. The cause is undetermined.',
            'The primary oracle history before 2022-12-12 19:10 CT is outside the scored local window.',
            'Native NT 8.1.7.2 compilation and full-window Strategy Analyzer comparisons are pending.',
            'The keyed behavior of the disabled optional controls is unmeasured.',
        ],
        'readings_tried': [
            {'reading': reading, 'score': ' | '.join(f'{name} {runs[name]}' for name in ORACLES)}
            for reading, runs in scores.items()
        ],
    }
    (ROOT / 'RESULT.json').write_text(json.dumps(result, indent=2) + '\n')
    print(f'Wrote RESULT.json with {len(scores)} scored readings across {len(ORACLES)} audits')
    print(f'Primary exact rows {full_match}/{union}, recall {entry_recall:.4%}, precision {entry_precision:.4%}')


if __name__ == '__main__':
    main()
