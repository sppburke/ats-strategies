"""Read-only inputs. Metadata projections use an explicit whitelist."""
import csv
import re
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from pathlib import Path

REPLICATION = Path('/mnt/data/ats-strategies-backtests/2026-11-24-replication')
DATA = REPLICATION / '_data'
PROBES = DATA / 'probes819'
FIVE = DATA / 'bardump/NQ_Minute5_20190101.csv'
ONE_EARLY = DATA / 'bardump/NQ_Minute1_20190101.csv'
ONE_LATE = Path('/mnt/data/ats-strategies/independent-strategies/replica/NQ_1min.csv')
AUDIT = REPLICATION.parent / '2026-11-17/runs'
ENTRY_TIME = time(8, 30)
HOUR = timedelta(hours=1)
DAY = timedelta(days=1)
ATR_PERIOD = 14
PERIOD = 10
STOP_MULT = 4
TARGET_MULT = 1.5
FALLBACK_STOP = 640
FALLBACK_TARGET = 240
TICK = 0.25
SLIP = 2 * TICK
POINT_VALUE = 20.0  # NQ, entry_statemachine.py in the 120a research.

PANEL = {
    'AtrPeriod': '14', 'StopAtrMult': '4', 'TargetAtrMult': '1.5',
    'MaxBarsInTrade': '5', 'EntryHour': '8', 'EntryMinute': '30',
    'EnableLong': True, 'EnableShort': False, 'FallbackStopTicks': '640',
    'FallbackTargetTicks': '240', 'EnableRegimeFilter': False, 'RegimeEmaPeriod': '50',
    'DStochPeriod': '10',
}
ENGINE = {
    'Value': '60', 'TradingHoursInstance': '<Use instrument settings>',
    'IsTickReplay': False, 'IncludeCommission': False, 'BarsRequiredToTrade': '0',
    'OrderFillResolution': 'Standard', 'IsFillLimitOnTouch': False, 'Slippage': '2',
    'MaximumBarsLookBack': 'TwoHundredFiftySix', 'IsExitOnSessionCloseStrategy': True,
}

STOP_LINE = re.compile(
    r"Error on calling 'OnBarUpdate' method on bar (\d+): "
    r"Strategy 'Strategy120[bc]_LIC/-1': You must use the overload that has a "
    r"'BarsInProgress' parameter when calling the (\w+)\(\) method"
)


def scalar(source, literal_field):
    # Match only the requested field and an expected scalar form.
    assert not any(term in literal_field.lower() for term in ('licen', 'key', 'fp'))
    match = re.search(
        r'"' + re.escape(literal_field) + r'"\s*:\s*(?:"([^"\\]*)"|(true|false|\d+))',
        source,
    )
    if not match:
        return None
    value = match[1] if match[1] is not None else match[2]
    return {'true': True, 'false': False}.get(value, value)


def stop_details(source):
    # Localize the exact whitelisted field. Extract the allowed diagnostic only.
    field = re.search(r'"ntlog_errors"\s*:\s*\[([\s\S]*?)\]', source)
    assert field is not None
    matches = set(STOP_LINE.findall(field[1]))
    assert len(matches) <= 1
    if matches:
        stop, method = matches.pop()
        return int(stop), method
    return None, None


def session_day(stamp):
    return stamp.date() + DAY if stamp.hour >= 17 else stamp.date()


@dataclass
class Bar:
    end: datetime
    open: float
    high: float
    low: float
    close: float

    @property
    def session(self):
        return session_day(self.end)


def source_bars(path):
    with path.open(newline='') as stream:
        for row in csv.DictReader(stream):
            yield Bar(datetime.fromisoformat(row['time']), *(float(row[k]) for k in
                      ('open', 'high', 'low', 'close')))


def merge(bar, item):
    bar.high = max(bar.high, item.high)
    bar.low = min(bar.low, item.low)
    bar.close = item.close


def aggregate_hours(source):
    hourly = []
    actual_end = {}
    for item in source:
        actual_end[item.session] = item.end
        end = item.end
        if end.minute or end.second:
            end = end.replace(minute=0, second=0) + HOUR
        if hourly and hourly[-1].end == end:
            merge(hourly[-1], item)
        else:
            hourly.append(Bar(end, item.open, item.high, item.low, item.close))
    for item in hourly:
        end = actual_end[item.session]
        if end.hour < 16 and item.end > end:
            item.end = end
    return hourly


def aggregate_sessions(hourly):
    daily = []
    indices = []
    for item in hourly:
        if not daily or daily[-1].session != item.session:
            daily.append(Bar(item.end, item.open, item.high, item.low, item.close))
        else:
            merge(daily[-1], item)
            daily[-1].end = item.end
        indices.append(len(daily) - 1)
    return daily, indices


def load_hours(source='five'):
    if source == 'five':
        return aggregate_hours(source_bars(FIVE))
    assert source == 'one'
    return aggregate_hours(stitched_minutes())


def stitched_minutes():
    # Prefer the later dump from its first complete session in the overlap.
    cut = date(2022, 12, 12)
    for bar in source_bars(ONE_EARLY):
        if bar.session >= cut:
            break
        yield bar
    yield from source_bars(ONE_LATE)


def read_rows(path):
    if not path.exists():
        return []
    with path.open(newline='') as stream:
        return list(csv.reader(stream))


def entry(row):
    return datetime.fromisoformat(row[6])


@dataclass
class Probe:
    name: str
    variant: str
    start: date
    end: date
    stop: int | None
    method: str | None
    rows: list
    summary_count: int


def read_probes():
    result = []
    for variant in 'bc':
        for folder in sorted(PROBES.glob(f'pr819_120{variant}_w??????')):
            source = (folder / 'meta.json').read_text(encoding='utf-8-sig')
            panel = dict(PANEL)
            panel['EnableDStochFilter' if variant == 'b' else 'EnableDStochFlip'] = True
            for field, value in panel.items():
                assert scalar(source, f'Strategy120{variant}_LICPropertyGridEditorPDEX_{field}') == value, (folder.name, field)
            for field, value in ENGINE.items():
                prefix = {
                    'Value': 'BarsPeriodPropertyGridEditorPDEX_PDEX_',
                    'MaximumBarsLookBack': 'NinjaScriptBasePropertyGridEditorPDEX_',
                }.get(field, 'StrategyBasePropertyGridEditorPDEX_')
                actual = scalar(source, prefix + field)
                assert actual == value, (folder.name, field, actual)
            start, end = [
                datetime.strptime(scalar(source, p + '_applied'), '%m/%d/%Y').date()
                for p in ('from', 'to')
            ]
            stop, method = stop_details(source)
            rows = read_rows(folder / 'trades.csv')
            assert int(scalar(source, 'trades_dumped')) == len(rows)
            result.append(Probe(folder.name, variant, start, end, stop, method, rows,
                                int(scalar(source, 'summary_total_trades'))))
    assert len(result) == 188
    return result


def window(bars, probe, boundary='session'):
    if boundary == 'session':
        return [bar for bar in bars if probe.start <= bar.session <= probe.end]
    assert boundary == 'calendar'
    return [bar for bar in bars if probe.start <= bar.end.date() <= probe.end]
