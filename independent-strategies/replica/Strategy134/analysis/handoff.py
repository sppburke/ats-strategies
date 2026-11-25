"""Generate the requested replay handoff from the allowlisted audit and local scores."""

import json
import re
from pathlib import Path

from common import AUDIT, HERE, PRIMARY

WORKSPACE = HERE.parent
CLASS = 'Strategy134Indep'
RESULT = WORKSPACE / 'RESULT.json'
INVENTORY = HERE / 'inventory.json'
REPLAY = HERE / 'window_replay.json'
MODELS = {name: HERE / f'model_{name}.json' for name in ('NQ', 'ES', 'YM', 'RTY')}
CONTRACT_MONTH = {'JAN': '01', 'DEC': '12'}
PANEL = dict(EnableTimeFilter=True, StartTime='173000', EndTime='224500', FlattenAtWindowEnd=True,
             Quantity='1', Direction='Both', SwingStrength='5')
ANALYZER = dict(MarketDataType='Last', IsStableSession=True, IncludeCommission=False,
                BacktestCommissionTemplate=None, MaximumBarsLookBack='TwoHundredFiftySix',
                BarsRequiredToTrade='20', OrderFillResolution='Standard', IsFillLimitOnTouch=False,
                Slippage='0', EntriesPerDirection='1', EntryHandling='AllEntries',
                IsExitOnSessionCloseStrategy=True, SetOrderQuantity='Strategy', TimeInForce='Gtc')


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def replay_config(item):
    s = item['settings']
    assert {name: s[name] for name in PANEL} == PANEL, item['run']
    assert {name: s[name] for name in ANALYZER} == ANALYZER, item['run']
    assert s['bar_type_applied'] == s['PART_editor'] == 'Minute', item['run']
    assert s['bar_value_applied'] == s['Value'] == '34', item['run']
    assert s['from_applied'] == s['From'] and s['to_applied'] == s['To'], item['run']
    [row_instrument] = item['instrument_rows']
    root, contract = row_instrument.split()
    instrument = f'{root} {CONTRACT_MONTH[contract[:3]]}-{contract[3:]}'
    assert s['instrument_applied'] == s['textBox'] and s['textBox'] in (instrument, '<ATSFIT>'), item['run']
    return {'class': CLASS, 'instrument': instrument, 'bar_type': s['PART_editor'],
            'bar_value': int(s['Value']), 'from': s['From'], 'to': s['To'],
            'trading_hours': s['TradingHoursInstance'], 'params': {}, 'compare_with': str(AUDIT / item['run'])}


def reading_scores(models, replays):
    result = []
    nq = models['NQ']
    for name, m in nq['entry'].items():
        next_hits = ' / '.join(f'{root} {v["entry"][name]["next_exact"]}/{v["entry"][name]["pairs"]}'
                               for root, v in models.items())
        f = nq['free'][name]
        score = (f'Conditional next entry {next_hits}; NQ signal coverage {m["coverage"]}/{m["trades"]}; '
                 f'NQ free-running with X02: {f["full"]} full of {f["candidate"]} simulated '
                 f'vs {f["oracle"]} oracle, net ${f["net_sim"]:,.2f}.')
        result.append(dict(reading=f'{name} {m["description"]}', score=score))
    for name, m in nq['exit'].items():
        exits = ' / '.join(f'{root} {v["exit"][name]["exact"]}/{v["exit"][name]["trades"]}'
                           for root, v in models.items())
        result.append(dict(reading=f'{name} {m["description"]}', score=f'Conditional exact exit {exits}.'))
    result.extend([
        dict(reading='Zero-slippage market fill at the fill bar open vs the signal bar close',
             score='NQ next open 164/164 entry and 164/164 exit. Signal close 29/164 exit.'),
        dict(reading='Market exit excursion includes exit open but excludes subsequent exit-bar range',
             score='NQ MAE and MFE exact together 164/164.'),
        dict(reading='Market exit excursion includes the full exit bar range',
             score='NQ MAE and MFE exact together 73/164.'),
        dict(reading='Half-open or closed end bound; all other rules fixed',
             score='Same 164/164 NQ full trades. Zero bars fall on either boundary across the four local series.'),
    ])
    for label in ('carry full local prehistory', 'start bars at recorded From date'):
        trials = [r for r in replays if r['label'] == label]
        text = ' / '.join(f'{r["instrument"]} {r["full"]} full of {r["trades"]} simulated '
                          f'vs {r["oracle"]} oracle' for r in trials)
        result.append(dict(reading=f'Replay start: {label}', score=text + '.'))
    return result


def validate_source():
    source = (WORKSPACE / (CLASS + '.cs')).read_text(encoding='utf-8')
    assert f'public class {CLASS} : Strategy' in source and f'Name = "{CLASS}";' in source
    props = re.findall(r'public (?:int|bool|TradeDir) (\w+) \{ get; set; \}', source)
    assert set(props) == set(PANEL) and source.count('[NinjaScriptProperty]') == len(PANEL)
    for key, value in PANEL.items():
        token = ('TradeDir.' + value if key == 'Direction' else str(value).lower())
        assert f'{key} = {token};' in source
    for token in ('Calculate = Calculate.OnBarClose;', 'EntriesPerDirection = 1;', 'Slippage = 0;',
                  'EntryHandling = EntryHandling.AllEntries;', 'IsExitOnSessionCloseStrategy = true;',
                  'IsFillLimitOnTouch = false;', 'OrderFillResolution = OrderFillResolution.Standard;',
                  'MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;',
                  'BarsRequiredToTrade = 20;', 'TimeInForce = TimeInForce.Gtc;'):
        assert token in source, token


def main():
    inventory = read_json(INVENTORY)
    models = {name: read_json(path) for name, path in MODELS.items()}
    replays = read_json(REPLAY)
    n = models['NQ']
    e = n['entry']['E10']
    x = n['exit']['X02']
    f = n['free']['E10']
    validate_source()
    assert len(inventory) == 20
    assert e['next_exact'] == e['pairs'] == 163
    assert x['exact'] == x['trades'] == f['full'] == f['candidate'] == f['oracle'] == 164
    assert f['net_sim'] == f['net_oracle'] == 25915
    native = [r for r in replays if r['label'] == 'start bars at recorded From date']
    assert len(native) == 4 and all(r['csv_bytes_equal'] for r in native)
    box_runs = list(map(replay_config, inventory))
    out = {
        'base': 'Strategy134',
        'classes': [CLASS],
        'verdict': 'blocked',
        'primary_oracle': PRIMARY.name,
        'local': {
            'window': '01/01/2023 to 11/13/2026, NQ 12-26 Minute 34, US Central',
            'conditional_entry_exact': f'{e["next_exact"]}/{e["pairs"]}',
            'exit_model_exact': f'{x["exact"]}/{x["trades"]}',
            'free_running_identical_pct': 100 * f['full'] / f['oracle'],
            'recall': f['recall'],
            'precision': f['precision'],
            'net_sim': f['net_sim'],
            'net_oracle': f['net_oracle'],
        },
        'box_runs': box_runs,
        'unresolved': [
            'The archived replay-format report inadvertently surfaced a license fingerprint in tool output. '
            'The hard rule voids this run. The local technical result is an exact candidate.',
            'Native NT 8.1.7.2 compile and SHA-256 parity of the 368-row primary export are unverified. '
            'The local files cover 164 primary rows and exclude the earlier 204.',
            'Non-default panel settings and fit contracts outside NQ, ES, YM and RTY have no local validation. '
            'RTY has 18 oracle trades before the warmed local window.',
        ],
        'readings_tried': reading_scores(models, replays),
    }
    RESULT.write_text(json.dumps(out, indent=2) + '\n', encoding='utf-8')
    print(f'Checked {len(PANEL)} source defaults, {len(box_runs)} replay configurations, '
          f'{len(out["readings_tried"])} recorded readings and {len(native)} equal CSV hashes.')
    print(f'Wrote {RESULT.relative_to(Path.cwd())}.')


if __name__ == '__main__':
    main()
