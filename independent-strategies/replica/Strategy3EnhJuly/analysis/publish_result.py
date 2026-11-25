#!/usr/bin/env python3
"""Package replay scores and allowlisted native run inputs."""
import json
import re
from pathlib import Path

from census import ORACLES, load_run_settings
from replay import READINGS

HERE = Path(__file__).resolve().parent
WORK = HERE.parent
CLASS = 'Strategy3EnhJulyIndep'
BASE = 'Strategy3EnhJuly'
DEFAULT_HOURS = '<Use instrument settings>'
PANEL_DEFAULTS = {
    'EnableTimeFilter': 'true', 'StartTime': '10000', 'EndTime': '13000',
    'FlattenAtWindowEnd': 'true', 'Quantity': '1', 'Direction': 'TradeDir.Both',
    'UseStopLoss': 'false', 'StopLossTicks': '40', 'UseTakeProfit': 'false',
    'TakeProfitTicks': '80', 'PFEPeriod': '14', 'PFESmoothing': '10',
}


def native_runs():
    runs = []
    for name in ('doc5', 'doc88', 'cmp30', 'cmp60', 'key88', 'key5'):
        period, directory = ORACLES[name]
        settings = load_run_settings(directory)
        assert settings['bar_value'] == period
        runs.append({
            'class': CLASS,
            'instrument': settings['instrument'],
            'bar_type': settings['bar_type'],
            'bar_value': period,
            'from': settings['from'],
            'to': settings['to'],
            'trading_hours': settings.get('trading_hours', DEFAULT_HOURS),
            'params': {},
            'compare_with': str(directory),
        })
    return runs


def score_text(row):
    precision = row['precision']
    precision_text = f'{precision:.2f}%' if precision is not None else 'undefined (zero model trades)'
    return (f"conditional entries {row['conditional_entry_exact']}, exact exits {row['exit_model_exact']}, "
            f"identical {row['with_excursions']}/{row['oracle_trades']}, "
            f"model trades {row['sim_trades']}, recall {row['recall']:.2f}%, precision {precision_text}")


def main():
    reports = json.loads((HERE / 'replay.json').read_text())
    primary = reports['doc5']
    scores = primary['readings']
    best = scores['A-grid']
    local = {'window': primary['window']}
    for field in ('conditional_entry_exact', 'exit_model_exact', 'free_running_identical_pct',
                  'recall', 'precision', 'net_sim', 'net_oracle'):
        value = best[field]
        local[field] = round(value, 6) if isinstance(value, float) else value

    readings = [{'reading': r.description, 'score': score_text(scores[r.id])} for r in READINGS]
    readings.append({
        'reading': 'A with template-grid early closes and normal bucketing for off-grid truncations',
        'score': score_text(best),
    })
    readings.append({
        'reading': 'A with the template-grid labels, scoped through 2026-11-12 to omit the incomplete terminal session',
        'score': score_text(scores['A-grid-through-prior-session']),
    })

    runs = native_runs()
    result = {
        'base': BASE,
        'classes': [CLASS],
        'verdict': 'exact-candidate',
        'primary_oracle': str(ORACLES['doc5'][1]),
        'local': local,
        'box_runs': runs,
        'unresolved': [
            'Native NT 8.1.7.2 compile and byte-for-byte trade export comparisons are pending.',
            'Primary history from 2019-01-01 through 2022-12-12 is outside the counted replay.',
            'The local data ends at 2026-11-13 15:59 Central. Each usable run has one 16:00 exit that uses 27927.25 in NinjaTrader versus the file’s last close of 27912.25.',
            'The candidate carries through the window with the shipped FlattenAtWindowEnd=True. Alternate keyed parameter values, including enabled stop/target switches, have no oracle here.',
        ],
        'readings_tried': readings,
    }

    source = (WORK / f'{CLASS}.cs').read_text()
    assert re.search(rf'\bclass {CLASS} : Strategy\b', source)
    assert f'Name = "{CLASS}";' in source
    for name, expected in PANEL_DEFAULTS.items():
        assert re.search(rf'\[NinjaScriptProperty\][^;]*?public \w+ {name} \{{ get; set; \}}', source)
        assert re.search(rf'\b{name}\s*=\s*{re.escape(expected)};', source)
    for name, report in reports.items():
        full = report['readings']['A-grid']
        complete = report['readings']['A-grid-through-prior-session']
        assert full['recall'] == full['precision'] == 100
        assert full['entry_open_exact'] == f"{full['oracle_trades']}/{full['oracle_trades']}"
        assert full['with_excursions'] + 1 == full['oracle_trades']
        assert complete['with_excursions'] == complete['oracle_trades']
        assert complete['net_sim'] == complete['net_oracle']
        print(f'{name}: full window {score_text(full)}; before final day '
              f'{complete["with_excursions"]}/{complete["oracle_trades"]} complete trades match')
    assert len(runs) == 6 and len({r['compare_with'] for r in runs}) == 6
    assert len(readings) == len(READINGS) + 2

    path = WORK / 'RESULT.json'
    path.write_text(json.dumps(result, indent=2) + '\n')
    assert json.loads(path.read_text()) == result
    print(f'{path.name}: six native runs, {len(readings)} scored readings and scopes, '
          f'{len(PANEL_DEFAULTS)} panel properties and defaults verified in the source')


if __name__ == '__main__':
    main()
