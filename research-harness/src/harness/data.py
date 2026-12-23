"""MNQ one-minute bars on a fixed session grid.

A trading date runs from 17:00 CT the evening before to 16:00 CT. Grid column `m` holds the bar that closes `m` minutes
after 17:00 CT, the count the C# `Clock` uses, and NaN marks a minute without a bar. Session ends come from the pinned
CME calendar, never from the bars.

`load_instrument_bars` builds the same grid for any instrument under configs/, counting from its own calendar's open.
"""
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import os
from pathlib import Path
from typing import Literal
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from .instruments import InstrumentSpec, load_calendar

ROOT = Path(__file__).resolve().parents[2]
_DEFAULT_STATE = Path('/mnt/data/ats-strategies-backtests/2026-12-22-research-harness')
STATE_ROOT = (
    Path(os.environ['HARNESS_STATE'])
    if os.environ.get('HARNESS_STATE')
    else (_DEFAULT_STATE if (not (ROOT / 'data').exists() and _DEFAULT_STATE.exists()) else ROOT)
)
BACKTESTS_ROOT = Path(os.environ.get('HARNESS_BACKTESTS_DIR', '/mnt/data/ats-strategies-backtests'))
MNQ_PACK = ROOT / 'packs' / 'mnq_fast50k'
UNADJ_DEV = STATE_ROOT / 'data' / 'mnq_unadj_dev_2019_20260731.parquet'
NT_BACKADJ_DEV = STATE_ROOT / 'data' / 'mnq_nt_backadj_dev_2019_20260731.parquet'
NT_BACKADJ = BACKTESTS_ROOT / '2026-12-08-per-future' / 'data' / 'bars' / 'MNQ_m1.parquet'

CHICAGO = ZoneInfo('America/Chicago')
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
OHLCV = ['open', 'high', 'low', 'close', 'volume']
LAST_M = 1380                                           # bar closing 16:00 CT
CASH_LAST_M = 1320                                      # bar closing 15:00 CT

FIRST_SESSION = '2019-05-06'
# Horizons: the last trading date a loader admits, and the first UTC instant it does not.
RESEARCH = ('2026-07-31', '2026-08-01T00:00:00Z')
PARITY = ('2026-12-08', '2026-12-08T23:00:00Z')
QUARANTINE_START = pd.Timestamp(RESEARCH[1])

# Sessions with missing bars. They are dropped before any indicator state is built on them.
UNADJ_DEFECTS = ('2020-02-28', '2020-06-30')
NT_CORRUPT = ('2019-12-12', '2020-09-10', '2020-09-11', '2020-10-19', '2020-10-20', '2020-10-21', '2020-10-22',
              '2020-10-23', '2025-08-29', '2025-11-28', '2026-01-23', '2026-06-11')

# The 71 CME Equity Index early closes from FIRST_SESSION to PARITY, as minutes after 17:00 CT:
#   915 = 08:15 CT, Good Friday with a payrolls release     1140 = 12:00 CT, exchange holiday
#   930 = 08:30 CT, National Day of Mourning                1155 = 12:15 CT, day before or after a holiday
CME_HALF_DAYS = {
    '2019-05-27': 1140, '2019-07-03': 1155, '2019-07-04': 1140, '2019-09-02': 1140, '2019-11-28': 1140,
    '2019-11-29': 1155, '2019-12-24': 1155,

    '2020-01-20': 1140, '2020-02-17': 1140, '2020-05-25': 1140, '2020-07-03': 1140, '2020-09-07': 1140,
    '2020-11-26': 1140, '2020-11-27': 1155, '2020-12-24': 1155,

    '2021-01-18': 1140, '2021-02-15': 1140, '2021-04-02': 915, '2021-05-31': 1140, '2021-07-05': 1140,
    '2021-09-06': 1140, '2021-11-25': 1140, '2021-11-26': 1155,

    '2022-01-17': 1140, '2022-02-21': 1140, '2022-05-30': 1140, '2022-06-20': 1140, '2022-07-04': 1140,
    '2022-09-05': 1140, '2022-11-24': 1140, '2022-11-25': 1155,

    '2023-01-16': 1140, '2023-02-20': 1140, '2023-04-07': 915, '2023-05-29': 1140, '2023-06-19': 1140,
    '2023-07-03': 1155, '2023-07-04': 1140, '2023-09-04': 1140, '2023-11-23': 1140, '2023-11-24': 1155,

    '2024-01-15': 1140, '2024-02-19': 1140, '2024-05-27': 1140, '2024-06-19': 1140, '2024-07-03': 1155,
    '2024-07-04': 1140, '2024-09-02': 1140, '2024-11-28': 1140, '2024-11-29': 1155, '2024-12-24': 1155,

    '2025-01-09': 930, '2025-01-20': 1140, '2025-02-17': 1140, '2025-05-26': 1140, '2025-06-19': 1140,
    '2025-07-03': 1155, '2025-07-04': 1140, '2025-09-01': 1140, '2025-11-27': 1140, '2025-11-28': 1155,
    '2025-12-24': 1155,

    '2026-01-19': 1140, '2026-02-16': 1140, '2026-04-03': 915, '2026-05-25': 1140, '2026-06-19': 1140,
    '2026-07-03': 1140, '2026-09-07': 1140, '2026-11-26': 1140, '2026-11-27': 1155,
}


def cme_session_end(day: str) -> int:
    """Calendar close in minutes after 17:00 CT: 915, 930, 1140 or 1155 on a pinned half-day, otherwise 1380."""
    if not FIRST_SESSION <= day <= PARITY[0]:
        raise ValueError(f'{day} is outside the verified CME calendar, {FIRST_SESSION} to {PARITY[0]}')
    return CME_HALF_DAYS.get(day, LAST_M)


def is_shortened_session(day: str) -> bool:
    """The C# `shortened` flag: the session is over by 15:00 CT."""
    return cme_session_end(day) <= CASH_LAST_M


class QuarantineError(AssertionError):
    """A bar from the quarantined holdout reached a research loader."""


def refuse_quarantined(ts_utc: pd.DatetimeIndex) -> None:
    """Raise unless every timestamp precedes 2026-08-01T00:00Z. Raised by hand, so `python -O` cannot strip it."""
    newest = ts_utc.max()
    if not newest < QUARANTINE_START:
        raise QuarantineError(f'newest bar {newest} is not before {QUARANTINE_START}')


@dataclass(frozen=True, slots=True)
class BarGrid:
    """Sessions by row, minutes after the open by column (column 0 is unused). MNQ has 1..1380 after 17:00 CT."""
    days: np.ndarray                                    # int64[nd], trading dates as days since 1970-01-01
    dates: list[str]                                    # the same dates as 'YYYY-MM-DD'
    O: np.ndarray                                       # float64[nd, full session + 1], as are H, L, C and V
    H: np.ndarray
    L: np.ndarray
    C: np.ndarray
    V: np.ndarray
    ref: np.ndarray                                     # int64[nd], column of the 23:01 UTC bar: 1 in CST, 61 in CDT
    session_end: np.ndarray                             # int64[nd], calendar close
    is_shortened: np.ndarray                            # bool[nd], the calendar closes early (MNQ: session_end <= 1320)
    dataset_id: str = 'synthetic'
    cutoff_utc: str = ''                                # first UTC instant the loader refused
    symbol: str = 'MNQ'
    price_adjustment: str = 'unadjusted'                # set by build_instrument_grid only, not by load_nt_backadj


def build_grid(closed_ct: pd.Series | pd.DatetimeIndex, bars: pd.DataFrame, dataset_id: str,
               horizon: tuple[str, str], drop: Iterable[str] = ()) -> BarGrid:
    """Place bars by their naive CT closing stamp, keeping weekday sessions up to the horizon and minutes 1..1380."""
    through, cutoff_utc = horizon
    stamp = closed_ct.to_numpy().astype('datetime64[m]').astype(np.int64)
    day = (stamp - 1021) // 1440 + 1                    # the bar closing 17:01 CT opens the next trading date
    minute = stamp - 1020 - (day - 1) * 1440            # 1..1440, where 1440 is the 17:00 maintenance minute
    keep = (minute <= LAST_M) & ((day + 3) % 7 < 5) & (day <= np.datetime64(through).astype(np.int64))
    keep &= ~np.isin(day, np.array(tuple(drop), dtype='datetime64[D]').astype(np.int64))

    days, row = np.unique(day[keep], return_inverse=True)
    column = minute[keep]
    dates = days.astype('datetime64[D]').astype(str).tolist()
    session_end = np.array([cme_session_end(date) for date in dates], dtype=np.int64)
    late = column > session_end[row]
    if late.any():
        raise ValueError(f'bars after the pinned session end on {sorted({dates[i] for i in row[late]})}')
    if np.unique(row * (LAST_M + 1) + column).size != column.size:
        raise ValueError(f'{dataset_id}: two bars share one session minute')

    def place(name: str) -> np.ndarray:
        values = np.full((days.size, LAST_M + 1), np.nan)
        values[row, column] = bars[name].to_numpy()[keep]
        return values

    return BarGrid(days, dates, *map(place, OHLCV), ref=np.array([_reference_minute(d) for d in days], dtype=np.int64),
                   session_end=session_end, is_shortened=session_end <= CASH_LAST_M, dataset_id=dataset_id,
                   cutoff_utc=cutoff_utc)


def _reference_minute(day: int) -> int:
    """Column of the bar closing at 23:01 UTC on the evening before `day`, whose open is VORB's reference price."""
    ct = (EPOCH + timedelta(days=int(day) - 1, hours=23, minutes=1)).astimezone(CHICAGO)
    return ct.hour * 60 + ct.minute - 1020


def extract_nt_backadj_dev(source: str | Path = NT_BACKADJ, out_path: str | Path = NT_BACKADJ_DEV,
                           manifest_path: str | Path | None = None) -> dict:
    """Write a physically separate pre-cutoff (< 2026-08-01) NinjaTrader back-adjusted MNQ slice."""
    import hashlib

    src = Path(source)
    dst = Path(out_path)
    bars = pd.read_parquet(src, columns=['time', *OHLCV])
    stamp = pd.to_datetime(bars['time']).to_numpy().astype('datetime64[m]').astype(np.int64)
    day = (stamp - 1021) // 1440 + 1
    cutoff_day = np.datetime64(RESEARCH[0]).astype(np.int64)
    dev = bars.loc[day <= cutoff_day].copy()
    if dev.empty:
        raise ValueError(f'No pre-cutoff sessions found in {src}')
    # Validate grid construction strictly before publishing.
    grid = build_grid(dev['time'], dev, 'nt_backadj', RESEARCH, drop=NT_CORRUPT)
    if max(grid.dates) > RESEARCH[0]:
        raise QuarantineError(f'Extracted dev slice exceeds {RESEARCH[0]}')
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_suffix(dst.suffix + f'.tmp.{os.getpid()}')
    dev.to_parquet(tmp, index=False)
    os.replace(tmp, dst)
    digest = hashlib.sha256(dst.read_bytes()).hexdigest()
    if manifest_path is not None:
        mpath = Path(manifest_path)
        existing = [ln for ln in mpath.read_text(encoding='utf-8').splitlines() if ln.strip() and not ln.endswith(f'  {dst.name}')] if mpath.exists() else []
        existing.append(f'{digest}  {dst.name}')
        mtmp = mpath.with_suffix(mpath.suffix + f'.tmp.{os.getpid()}')
        mtmp.write_text('\n'.join(existing) + '\n', encoding='utf-8')
        os.replace(mtmp, mpath)
    return {'path': str(dst), 'sha256': digest, 'rows': len(dev), 'sessions': len(grid.dates), 'last_date': grid.dates[-1]}


def load_nt_backadj(mode: Literal['parity', 'research'], path: str | Path | None = None) -> BarGrid:
    """NinjaTrader's back-adjusted MNQ bars, stamped at the close in CT.

    'parity' keeps every raw session through 2026-12-08 and exists to reproduce NT8 and R173 results. 'research' stops
    before the quarantine and drops the corrupt sessions, preferring the physically separate dev-only slice when present.
    """
    if mode not in ('parity', 'research'):
        raise ValueError(f"mode must be 'parity' or 'research', not {mode!r}")
    if path is None:
        src = NT_BACKADJ_DEV if (mode == 'research' and NT_BACKADJ_DEV.exists()) else NT_BACKADJ
    else:
        src = Path(path)
    bars = pd.read_parquet(src, columns=['time', *OHLCV])
    if mode == 'parity':
        return build_grid(bars['time'], bars, 'nt_backadj', PARITY)
    if Path(src) == NT_BACKADJ_DEV:
        stamp = pd.to_datetime(bars['time']).to_numpy().astype('datetime64[m]').astype(np.int64)
        if ((stamp - 1021) // 1440 + 1 > np.datetime64(RESEARCH[0]).astype(np.int64)).any():
            raise QuarantineError(f'{src} contains bars beyond {RESEARCH[0]}')
    return build_grid(bars['time'], bars, 'nt_backadj', RESEARCH, drop=NT_CORRUPT)


def load_unadj_dev(path: str | Path = UNADJ_DEV, drop_anomalies: bool = True) -> BarGrid:
    """Databento's unadjusted front-month bars, stamped at the open in UTC; refuses anything from the quarantine."""
    bars = pd.read_parquet(path, columns=['ts', *OHLCV])
    opened = pd.DatetimeIndex(bars['ts'])
    refuse_quarantined(opened)
    # Shift to the close while still in UTC, then drop the zone before any date arithmetic, so DST cannot move a bar.
    closed_ct = (opened + pd.Timedelta(seconds=60)).tz_convert(CHICAGO).tz_localize(None)
    return build_grid(closed_ct, bars, 'unadj_dev', RESEARCH, drop=UNADJ_DEFECTS if drop_anomalies else ())


def load_bardump_csv(path: str | Path) -> BarGrid:
    """A BarDump export (bar,time,open,high,low,close,volume; close stamps in CT), with or without its header row."""
    with open(path, encoding='utf-8-sig') as export:
        first = [field.strip().lower() for field in export.readline().split(',')]
    titled = 'time' in first
    names = first if titled else ['bar', 'time', *OHLCV][-len(first):]
    bars = pd.read_csv(path, names=names, header=0 if titled else None, usecols=['time', *OHLCV], encoding='utf-8-sig')
    return build_grid(pd.to_datetime(bars['time']), bars, 'bardump', PARITY)


def write_bars_bin(grid: BarGrid, out_path: str | Path, max_date: str | None = None) -> int:
    """Write the C# driver's input up to and including `max_date`, and return the number of bars written.

    Each session is <i4 [day, session end, bar count] followed by <f8 [m, O, H, L, C, V] per bar. The end is the
    calendar's, so a session that merely lost its last bars is not mistaken for an early close.
    """
    written = 0
    with open(out_path, 'wb') as out:
        for i, date in enumerate(grid.dates):
            if max_date is not None and date > max_date:
                break
            m = np.flatnonzero(np.isfinite(grid.C[i]))
            np.array([grid.days[i], grid.session_end[i], m.size], dtype='<i4').tofile(out)
            prices = [values[i, m] for values in (grid.O, grid.H, grid.L, grid.C, grid.V)]
            np.column_stack([m, *prices]).astype('<f8').tofile(out)
            written += m.size
    return written


def build_instrument_grid(closed_local: pd.Series | pd.DatetimeIndex, bars: pd.DataFrame, instrument: InstrumentSpec, *,
                          horizon: tuple[str, str] = RESEARCH, drop: Iterable[str] = (), dataset_id: str | None = None,
                          price_adjustment: str = 'unadjusted', require_on_tick: bool = True) -> BarGrid:
    """`build_grid` for any instrument: place bars by their naive closing stamp in its calendar's local time.

    Bars outside the regular hours are dropped. A bar on a full holiday or after an early close is refused, because the
    file and the calendar then disagree, and so is an unadjusted price between two ticks.
    """
    cal = load_calendar(instrument.calendar_name)
    open_min, last_m, tick = cal.open_minute_of_day(), cal.regular_session_length_min, instrument.tick_size
    through, cutoff_utc = horizon
    dataset_id = dataset_id or f'{instrument.symbol}_{price_adjustment}'

    stamp = closed_local.to_numpy().astype('datetime64[m]').astype(np.int64)
    if cal.overnight_session:
        day = (stamp - (open_min + 1)) // 1440 + 1      # the first bar after the open starts the next trading date
        minute = stamp - open_min - (day - 1) * 1440
    else:
        day = stamp // 1440
        minute = stamp - day * 1440 - open_min          # below 1 before the open: as an index it would wrap to the end
    keep = (minute >= 1) & (minute <= last_m) & ((day + 3) % 7 < 5) & (day <= np.datetime64(through).astype(np.int64))
    keep &= ~np.isin(day, np.array(tuple(drop), dtype='datetime64[D]').astype(np.int64))

    days, row = np.unique(day[keep], return_inverse=True)
    column = minute[keep]
    dates = days.astype('datetime64[D]').astype(str).tolist()
    session_end = np.array([cal.session_end(date) for date in dates], dtype=np.int64)
    late = column > session_end[row]
    if late.any():
        raise ValueError(f'{dataset_id}: bars after the early close on {sorted({dates[i] for i in row[late]})}')
    if np.unique(row * (last_m + 1) + column).size != column.size:
        raise ValueError(f'{dataset_id}: two bars share one session minute')
    if require_on_tick and price_adjustment == 'unadjusted':
        price = bars[OHLCV[:4]].to_numpy(dtype=np.float64)[keep]
        off = np.abs(price - np.round(price / tick) * tick) > 1e-6 * tick
        if off.any():
            raise ValueError(f'{dataset_id}: {off.sum()} prices are not multiples of {tick}, such as {price[off][0]}')

    def place(name: str) -> np.ndarray:
        values = np.full((days.size, last_m + 1), np.nan)
        values[row, column] = bars[name].to_numpy()[keep]
        return values

    if cal.overnight_session and cal.timezone == 'America/Chicago':
        ref = np.array([_reference_minute(d) for d in days], dtype=np.int64)
    else:
        ref = np.ones(days.size, dtype=np.int64)
    return BarGrid(days, dates, *map(place, OHLCV), ref=ref, session_end=session_end, is_shortened=session_end < last_m,
                   dataset_id=dataset_id, cutoff_utc=cutoff_utc, symbol=instrument.symbol,
                   price_adjustment=price_adjustment)


def load_instrument_bars(path: str | Path, instrument: InstrumentSpec, *, time_col: str = 'ts',
                         timestamp_mode: Literal['open', 'close'] = 'open',
                         horizon: Literal['research', 'parity'] | tuple[str, str] = 'research',
                         drop: Iterable[str] = (), price_adjustment: str = 'unadjusted', require_on_tick: bool = True,
                         dataset_id: str | None = None) -> BarGrid:
    """One-minute bars from a .parquet or .csv file, each stamped at its open or at its close.

    A stamp with a zone is an instant. One without is read as the calendar's local time, whatever clock wrote it. A
    horizon that stops before the quarantine refuses a file holding any quarantined bar, before filtering anything.
    """
    if timestamp_mode not in ('open', 'close'):
        raise ValueError(f"timestamp_mode must be 'open' or 'close', not {timestamp_mode!r}")
    h = RESEARCH if horizon == 'research' else PARITY if horizon == 'parity' else horizon
    path, columns = Path(path), [time_col, *OHLCV]
    if path.suffix == '.csv':
        bars = pd.read_csv(path, usecols=columns)
    else:
        bars = pq.read_table(path, columns=columns).to_pandas()
    if bars[time_col].dtype.kind in 'iuf':              # pandas would take epoch numbers for naive local time
        raise TypeError(f'{path.name}: {time_col} must hold dates, not numbers')

    zone = load_calendar(instrument.calendar_name).zoneinfo()
    try:
        stamps = pd.DatetimeIndex(pd.to_datetime(bars[time_col]))
    except ValueError:
        stamps = pd.DatetimeIndex(pd.to_datetime(bars[time_col], utc=True))
    if stamps.tz is None:
        stamps = stamps.tz_localize(zone, ambiguous='NaT')
    stamps_utc = stamps.tz_convert('UTC')
    if h[1] <= RESEARCH[1]:
        refuse_quarantined(stamps_utc)
    if h[1] and horizon != 'parity':
        cutoff = pd.Timestamp(h[1])
        if cutoff.tzinfo is None:
            cutoff = cutoff.tz_localize('UTC')
        if not stamps_utc.max() < cutoff:
            raise QuarantineError(f'newest bar {stamps_utc.max()} is not before {cutoff}')
    # Shift to the close as an instant, then drop the zone before any date arithmetic, so DST cannot move a bar.
    closed = stamps + pd.Timedelta(seconds=60 if timestamp_mode == 'open' else 0)
    return build_instrument_grid(closed.tz_convert(zone).tz_localize(None), bars, instrument, horizon=h, drop=drop,
                                 dataset_id=dataset_id or path.stem, price_adjustment=price_adjustment,
                                 require_on_tick=require_on_tick)
