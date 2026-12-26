"""MNQ one-minute bars on a fixed session grid.

A trading date runs from 17:00 CT the evening before to 16:00 CT. Grid column `m` holds the bar that closes `m` minutes
after 17:00 CT, the count the C# `Clock` uses, and NaN marks a minute without a bar. Session ends come from the pinned
CME calendar, never from the bars.

`load_instrument_bars` builds the same grid for any instrument under configs/, counting from its own calendar's open.
"""
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
import os
from pathlib import Path
import struct
from threading import RLock
from typing import Literal
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from .instruments import CalendarSpec, InstrumentSpec, load_calendar, load_instrument

ROOT = Path(__file__).resolve().parents[2]
_DEFAULT_STATE = Path('/mnt/data/ats-strategies-backtests/2026-12-22-research-harness')
STATE_ROOT = (
    Path(os.environ['HARNESS_STATE'])
    if os.environ.get('HARNESS_STATE')
    else (_DEFAULT_STATE if (not (ROOT / 'data').exists() and _DEFAULT_STATE.exists()) else ROOT)
)
BACKTESTS_ROOT = Path(os.environ.get('HARNESS_BACKTESTS_DIR') or '/mnt/data/ats-strategies-backtests')
MARKET_DATA_ROOT = Path(os.environ.get('MARKET_DATA_ROOT') or '/mnt/data/market-data')
MARKET_DATA_HUB = Path(os.environ.get('MARKET_DATA_HUB') or str(MARKET_DATA_ROOT / 'local'))


def _resolve_hub_path(hub_rel: str, legacy: Path) -> Path:
    """Prefer canonical `/mnt/data/market-data/local/<hub_rel>` unless absent on disk."""
    candidate = MARKET_DATA_HUB / hub_rel
    return candidate if candidate.exists() else legacy


MNQ_PACK = ROOT / 'packs' / 'mnq_fast50k'
UNADJ_DEV = STATE_ROOT / 'data' / 'mnq_unadj_dev_2019_20260731.parquet'
NT_BACKADJ_DEV = STATE_ROOT / 'data' / 'mnq_nt_backadj_dev_2019_20260731.parquet'
DEV_TRAIN_DIR = STATE_ROOT / 'data' / 'dev_train'
UNADJ_TRAIN = DEV_TRAIN_DIR / 'mnq_unadj_train_2019_20231231.parquet'
NT_BACKADJ_TRAIN = DEV_TRAIN_DIR / 'mnq_nt_backadj_train_2019_20231231.parquet'
PASS1_DIR = STATE_ROOT / 'data' / 'dev_train_pass1'
UNADJ_PASS1 = PASS1_DIR / 'mnq_m1_dev_train_pass1.parquet'
NT_BACKADJ_PASS1 = PASS1_DIR / 'mnq_m1_nt_backadj_dev_train_pass1.parquet'
_LEGACY_NT_BACKADJ = BACKTESTS_ROOT / '2026-12-08-per-future' / 'data' / 'bars' / 'MNQ_m1.parquet'
NT_BACKADJ = (
    _LEGACY_NT_BACKADJ
    if os.environ.get('HARNESS_BACKTESTS_DIR')
    else _resolve_hub_path('futures/ninjatrader-1m/bars/MNQ_m1.parquet', _LEGACY_NT_BACKADJ)
)

CHICAGO = ZoneInfo('America/Chicago')
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
OHLCV = ['open', 'high', 'low', 'close', 'volume']
LAST_M = 1380                                           # bar closing 16:00 CT
CASH_LAST_M = 1320                                      # bar closing 15:00 CT

FIRST_SESSION = '2019-05-06'
# Horizons: the last trading date a loader admits, and the first UTC instant it does not.
PASS1_CUTOFF = ('2021-12-31', '2022-01-01T00:00:00Z')
TRAIN_CUTOFF = ('2023-12-31', '2024-01-01T00:00:00Z')
RESEARCH = ('2026-07-31', '2026-08-01T00:00:00Z')
PARITY = ('2026-12-08', '2026-12-08T23:00:00Z')
QUARANTINE_START = pd.Timestamp(RESEARCH[1])
_horizon_lock = RLock()
_development_horizons: list[tuple[str, str]] = []


def research_horizon(*, dev_train: bool | None = None, pass1_only: bool | None = None,
                     dev_only: bool = False) -> tuple[str, str]:
    """Select a data boundary independently of access to archived execution costs."""
    with _horizon_lock:
        scoped = min(_development_horizons, default=None)
    first = scoped == PASS1_CUTOFF or os.environ.get('HARNESS_PASS1_ONLY') == '1'
    if first and pass1_only is False:
        raise PermissionError('Cannot disable Pass 1 isolation')
    train = first or dev_only or scoped is not None or os.environ.get('HARNESS_DEV_TRAIN') == '1'
    if (train or pass1_only) and dev_train is False:
        raise PermissionError('Cannot set dev_train=False during development')
    if first or pass1_only:
        return PASS1_CUTOFF
    return TRAIN_CUTOFF if train or dev_train else RESEARCH


def train_dir(*, pass1_only: bool | None = None) -> Path:
    horizon = research_horizon(dev_train=True, pass1_only=pass1_only)
    return STATE_ROOT / 'data' / (PASS1_DIR.name if horizon == PASS1_CUTOFF else DEV_TRAIN_DIR.name)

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
    price_adjustment: str = 'unadjusted'


def build_grid(closed_ct: pd.Series | pd.DatetimeIndex, bars: pd.DataFrame, dataset_id: str,
               horizon: tuple[str, str], drop: Iterable[str] = (), *, price_adjustment: str = 'unadjusted') -> BarGrid:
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
                   cutoff_utc=cutoff_utc, price_adjustment=price_adjustment)


def _reference_minute(day: int) -> int:
    """Column of the bar closing at 23:01 UTC on the evening before `day`, whose open is VORB's reference price."""
    ct = (EPOCH + timedelta(days=int(day) - 1, hours=23, minutes=1)).astimezone(CHICAGO)
    return ct.hour * 60 + ct.minute - 1020


def _open_raw(path: Path):
    """Unbuffered binary file handle (zero BufferedReader read-ahead) for byte-bounded extraction."""
    return open(path, 'rb', buffering=0)


def _write_manifest_entry(manifest_path: str | Path, filename: str, digest: str) -> None:
    """Atomically upsert one `<sha256>  <filename>` entry in `manifest_path`."""
    mpath = Path(manifest_path)
    mpath.parent.mkdir(parents=True, exist_ok=True)
    existing = (
        [ln for ln in mpath.read_text(encoding='utf-8').splitlines() if ln.strip() and not ln.endswith(f'  {filename}')]
        if mpath.exists()
        else []
    )
    existing.append(f'{digest}  {filename}')
    _publish_manifest(mpath, existing)


def _publish_manifest(mpath: Path, lines: list[str]) -> None:
    """Publish the full inventory only after all staged outputs have been written."""
    mtmp = mpath.with_suffix(mpath.suffix + f'.tmp.{os.getpid()}')
    try:
        mtmp.write_text('\n'.join(lines) + '\n', encoding='utf-8')
        os.replace(mtmp, mpath)
    except BaseException:
        mtmp.unlink(missing_ok=True)
        raise


def _closed_local_trading_days(closed_local: pd.Series | pd.DatetimeIndex, cal: CalendarSpec) -> np.ndarray:
    """Trading dates as int64 days since 1970-01-01 from naive closing stamps in `cal.timezone`."""
    stamp = closed_local.to_numpy().astype('datetime64[m]').astype(np.int64)
    if cal.overnight_session:
        return (stamp - (cal.open_minute_of_day() + 1)) // 1440 + 1
    return stamp // 1440


def extract_nt_backadj_dev(source: str | Path = NT_BACKADJ, out_path: str | Path = NT_BACKADJ_DEV,
                           manifest_path: str | Path | None = None) -> dict:
    """Write a physically separate pre-cutoff (< 2026-08-01) NinjaTrader back-adjusted MNQ slice."""
    src = Path(source)
    dst = Path(out_path)
    bars = pd.read_parquet(src, columns=['time', *OHLCV])
    stamp = pd.to_datetime(bars['time']).to_numpy().astype('datetime64[m]').astype(np.int64)
    day = (stamp - 1021) // 1440 + 1
    cutoff_day = np.datetime64(RESEARCH[0]).astype(np.int64)
    dev = bars.loc[day <= cutoff_day].copy()
    if dev.empty:
        raise ValueError(f'No pre-cutoff sessions found in {src}')
    grid = build_grid(dev['time'], dev, 'nt_backadj', RESEARCH, drop=NT_CORRUPT)
    if max(grid.dates) > RESEARCH[0]:
        raise QuarantineError(f'Extracted dev slice exceeds {RESEARCH[0]}')
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_suffix(dst.suffix + f'.tmp.{os.getpid()}')
    try:
        dev.to_parquet(tmp, index=False)
        os.replace(tmp, dst)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
    digest = hashlib.sha256(dst.read_bytes()).hexdigest()
    if manifest_path is not None:
        _write_manifest_entry(manifest_path, dst.name, digest)
    return {'path': str(dst), 'sha256': digest, 'rows': len(dev), 'sessions': len(grid.dates), 'last_date': grid.dates[-1]}


def _read_mnq(src: Path, horizon: tuple[str, str], *, nt: bool) -> tuple[pd.DataFrame, pd.DatetimeIndex]:
    time_col = 'time' if nt else 'ts'
    check_parquet_bounds(src, horizon, time_col=time_col, timestamp_mode='close' if nt else 'open')
    bars = pd.read_parquet(src, columns=[time_col, *OHLCV])
    stamps = pd.DatetimeIndex(bars[time_col])
    if nt:
        closed_ct = stamps if stamps.tz is None else stamps.tz_convert(CHICAGO).tz_localize(None)
    else:
        refuse_quarantined(stamps)
        # Shift as an instant before dropping the zone so DST cannot move a bar.
        closed_ct = (stamps + pd.Timedelta(minutes=1)).tz_convert(CHICAGO).tz_localize(None)
    days = _closed_local_trading_days(closed_ct, load_calendar('cme_equity_index'))
    if closed_ct.hasnans or (days > np.datetime64(horizon[0]).astype(np.int64)).any():
        raise QuarantineError(f'{src} contains invalid bars or bars beyond {horizon[0]}')
    return bars, closed_ct


def load_nt_backadj(mode: Literal['parity', 'research'], path: str | Path | None = None) -> BarGrid:
    """Parity alone reads the raw NT8 feed. Research requires a physically bounded staged slice."""
    if mode not in ('parity', 'research'):
        raise ValueError(f"mode must be 'parity' or 'research', not {mode!r}")
    if mode == 'parity':
        if research_horizon() != RESEARCH:
            raise PermissionError('Parity is unavailable during development')
        src = NT_BACKADJ if path is None else Path(path)
        bars = pd.read_parquet(src, columns=['time', *OHLCV])
        return build_grid(bars['time'], bars, 'nt_backadj', PARITY, price_adjustment='back_adjusted')
    if research_horizon() != RESEARCH:
        return load_nt_backadj_train(path)
    bars, closed_ct = _read_mnq(NT_BACKADJ_DEV if path is None else Path(path), RESEARCH, nt=True)
    return build_grid(closed_ct, bars, 'nt_backadj', RESEARCH, drop=NT_CORRUPT, price_adjustment='back_adjusted')


def load_unadj_dev(path: str | Path | None = None, drop_anomalies: bool = True) -> BarGrid:
    """Databento's staged unadjusted front-month bars, stamped at the open in UTC."""
    if research_horizon() != RESEARCH:
        return load_unadj_train(path, drop_anomalies)
    bars, closed_ct = _read_mnq(UNADJ_DEV if path is None else Path(path), RESEARCH, nt=False)
    return build_grid(closed_ct, bars, 'unadj_dev', RESEARCH, drop=UNADJ_DEFECTS if drop_anomalies else (),
                      price_adjustment='unadjusted')


def _write_parquet_atomic(df: pd.DataFrame, dst: Path) -> str:
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_suffix(dst.suffix + f'.tmp.{os.getpid()}')
    try:
        df.to_parquet(tmp, index=False)
        os.replace(tmp, dst)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
    with dst.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def _extract_mnq_train(sources: tuple[Path, Path], dst_dir: Path, *, pass1_only: bool) -> dict:
    source_limit = TRAIN_CUTOFF if pass1_only else RESEARCH
    horizon = PASS1_CUTOFF if pass1_only else TRAIN_CUTOFF
    if source_limit > research_horizon():
        raise PermissionError('Development workers cannot stage broader source files')
    outputs = (UNADJ_PASS1, NT_BACKADJ_PASS1) if pass1_only else (UNADJ_TRAIN, NT_BACKADJ_TRAIN)
    manifest = dst_dir / 'MANIFEST.sha256'
    entries = []
    result = {}
    for feed, src, output in zip(('unadj', 'nt_backadj'), sources, outputs):
        nt = feed == 'nt_backadj'
        bars, closed_ct = _read_mnq(src, source_limit, nt=nt)
        days = _closed_local_trading_days(closed_ct, load_calendar('cme_equity_index'))
        keep = days <= np.datetime64(horizon[0]).astype(np.int64)
        train = bars.loc[keep]
        grid = build_grid(closed_ct[keep], train, feed + '_train', horizon,
                          drop=NT_CORRUPT if nt else UNADJ_DEFECTS,
                          price_adjustment='back_adjusted' if nt else 'unadjusted')
        if not grid.dates:
            raise ValueError(f'No sessions through {horizon[0]} found in {src}')
        dst = dst_dir / output.name
        digest = _write_parquet_atomic(train, dst)
        entries.append(f'{digest}  {dst.name}')
        result[feed] = {'path': str(dst), 'sha256': digest, 'rows': len(train),
                        'sessions': len(grid.dates), 'last_date': grid.dates[-1]}
    _publish_manifest(manifest, entries)
    return {**result, 'manifest': str(manifest)}


def extract_mnq_dev_train(
    unadj_src: str | Path | None = None,
    nt_src: str | Path | None = None,
    out_dir: str | Path | None = None,
) -> dict:
    """Extract physically separated 2019-2023 MNQ training slices from already bounded research files."""
    sources = (UNADJ_DEV if unadj_src is None else Path(unadj_src),
               NT_BACKADJ_DEV if nt_src is None else Path(nt_src))
    return _extract_mnq_train(sources, train_dir() if out_dir is None else Path(out_dir), pass1_only=False)


def extract_mnq_pass1() -> dict:
    """Physically split even mixed row groups, only from the two verified 2019-2023 training inputs."""
    from . import datasets

    datasets.verified_train_hashes(pass1_only=False)
    root = train_dir(pass1_only=False)
    sources = (root / UNADJ_TRAIN.name, root / NT_BACKADJ_TRAIN.name)
    result = _extract_mnq_train(sources, train_dir(pass1_only=True), pass1_only=True)
    datasets.verified_train_hashes(pass1_only=True)
    return result


def _train_source(path: str | Path | None, pass1_only: bool | None, *, nt: bool) -> tuple[Path, tuple[str, str]]:
    horizon = research_horizon(dev_train=True, pass1_only=pass1_only)
    if horizon == PASS1_CUTOFF:
        name = NT_BACKADJ_PASS1.name if nt else UNADJ_PASS1.name
    else:
        name = NT_BACKADJ_TRAIN.name if nt else UNADJ_TRAIN.name
    default = train_dir(pass1_only=pass1_only) / name
    src = default if path is None else Path(path)
    if _development_horizons and src != default:
        raise PermissionError('Cannot override staged development bars')
    return src, horizon


def load_unadj_train(path: str | Path | None = None, drop_anomalies: bool = True, *,
                     pass1_only: bool | None = None) -> BarGrid:
    """Staged unadjusted MNQ bars for the active development pass."""
    src, horizon = _train_source(path, pass1_only, nt=False)
    bars, closed_ct = _read_mnq(src, horizon, nt=False)
    return build_grid(closed_ct, bars, 'unadj_train', horizon, drop=UNADJ_DEFECTS if drop_anomalies else (),
                      price_adjustment='unadjusted')


def load_nt_backadj_train(path: str | Path | None = None, *, pass1_only: bool | None = None) -> BarGrid:
    """Staged back-adjusted MNQ bars for the active development pass."""
    src, horizon = _train_source(path, pass1_only, nt=True)
    bars, closed_ct = _read_mnq(src, horizon, nt=True)
    return build_grid(closed_ct, bars, 'nt_backadj_train', horizon, drop=NT_CORRUPT, price_adjustment='back_adjusted')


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
    day = _closed_local_trading_days(closed_local, cal)
    if cal.overnight_session:
        minute = stamp - open_min - (day - 1) * 1440
    else:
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
    limit = research_horizon()
    h = limit if horizon == 'research' else PARITY if horizon == 'parity' else horizon
    if horizon == 'parity':
        if limit != RESEARCH:
            raise PermissionError('Parity is unavailable during development')
    elif h[0] > limit[0] or (h[1] and h[1] > limit[1]):
        raise QuarantineError(f'Horizon exceeds allowed cutoff {limit[0]}')
    path, columns = Path(path), [time_col, *OHLCV]
    cal = load_calendar(instrument.calendar_name)
    if path.suffix == '.csv':
        bars = pd.read_csv(path, usecols=columns)
    else:
        if horizon != 'parity':
            check_parquet_bounds(path, h, time_col=time_col, timestamp_mode=timestamp_mode, cal=cal)
        bars = pq.read_table(path, columns=columns).to_pandas()
    if bars[time_col].dtype.kind in 'iuf':              # pandas would take epoch numbers for naive local time
        raise TypeError(f'{path.name}: {time_col} must hold dates, not numbers')

    zone = cal.zoneinfo()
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


def _read_parquet_metadata_exact(src: Path) -> pq.FileMetaData:
    """Read ONLY the 8-byte Parquet trailer and exact declared footer bytes (zero payload read-ahead)."""
    with _open_raw(src) as fh:
        fh.seek(0, os.SEEK_END)
        file_size = fh.tell()
        if file_size < 12:
            raise ValueError(f'{src.name}: file too small to be a valid Parquet file')
        fh.seek(file_size - 8, os.SEEK_SET)
        trailer = fh.read(8)
        if len(trailer) != 8:
            raise ValueError(f'{src.name}: truncated Parquet trailer')
        footer_len, magic = struct.unpack('<I4s', trailer)
        if magic != b'PAR1' or footer_len <= 0 or 4 + footer_len + 8 > file_size:
            raise ValueError(f'{src.name}: invalid Parquet footer bounds ({footer_len} / {file_size})')
        fh.seek(file_size - footer_len - 8, os.SEEK_SET)
        footer_bytes = fh.read(footer_len + 8)
        if len(footer_bytes) != footer_len + 8:
            raise ValueError(f'{src.name}: truncated Parquet footer')
    return pq.read_metadata(pa.BufferReader(b'PAR1' + footer_bytes))


def _parquet_bound_utc_and_day(val, *, is_int: bool, tz_name: str | None, cal: CalendarSpec,
                               timestamp_mode: Literal['open', 'close'],
                               source_zone: ZoneInfo | None = None) -> tuple[pd.Timestamp, int]:
    zone = cal.zoneinfo()
    if is_int:
        ts = pd.Timestamp(int(val), unit='s', tz='UTC')
    else:
        ts = pd.Timestamp(val)
        if tz_name:
            ts = ts.tz_localize('UTC') if ts.tzinfo is None else ts.tz_convert('UTC')
        else:
            if ts.tzinfo is not None:
                ts = ts.tz_convert('UTC')
            else:
                ts = ts.tz_localize(source_zone or zone, ambiguous='NaT')
                if pd.isna(ts):
                    raise ValueError(f'Ambiguous DST boundary timestamp {val!r} in {cal.timezone}')
    ts_utc = ts.tz_convert('UTC')
    closed = ts_utc + pd.Timedelta(seconds=60 if timestamp_mode == 'open' else 0)
    closed_local = closed.tz_convert(zone).tz_localize(None)
    day = int(_closed_local_trading_days(pd.DatetimeIndex([closed_local]), cal)[0])
    return ts_utc, day


def check_parquet_bounds(src: Path, horizon: tuple[str, str], *, time_col: str | None = None,
                         date_col: str | None = None, timestamp_mode: Literal['open', 'close'] = 'close',
                         cal: CalendarSpec | None = None, source_zone: ZoneInfo | None = None,
                         epoch_columns: dict[str, Literal['s', 'ns']] | None = None) -> None:
    """Admit staged files only when exact footer statistics bound every row group before any payload read."""
    meta = _read_parquet_metadata_exact(src)
    schema = meta.schema.to_arrow_schema()
    cal = cal or load_calendar('cme_equity_index')
    last_day = int(np.datetime64(horizon[0], 'D').astype(np.int64))
    cutoff = pd.Timestamp(horizon[1]) if horizon[1] else None
    if cutoff is not None and cutoff.tzinfo is None:
        cutoff = cutoff.tz_localize('UTC')
    epoch_columns = epoch_columns or {}
    columns = {c for c in (date_col, time_col) if c} | set(epoch_columns)
    columns.update(c for c in ('date', 'trade_date') if c in schema.names)
    prior_dates = {c for c in schema.names if c.startswith('prior_') and c.endswith(('_eod_date', '_pub_date'))}
    for name in columns | prior_dates:
        # Nested columns can shift the physical leaf index relative to the Arrow field.
        leaves = [i for i in range(len(meta.schema)) if meta.schema.column(i).path == name]
        if len(leaves) != 1 or schema.get_field_index(name) < 0:
            raise ValueError(f'{src.name}: missing or ambiguous time/date column {name!r}')
        field_type = schema.field(name).type
        if name == time_col and not pa.types.is_timestamp(field_type):
            raise ValueError(f'{src.name}: {name} must be a Parquet timestamp')
        if name in epoch_columns and not pa.types.is_integer(field_type):
            raise ValueError(f'{src.name}: {name} must be an integer epoch timestamp')
        for rg in range(meta.num_row_groups):
            group = meta.row_group(rg)
            if not group.num_rows or (name in prior_dates and pa.types.is_null(field_type)):
                continue
            stats = group.column(leaves[0]).statistics
            if name in prior_dates and stats is not None and stats.null_count == group.num_rows:
                continue
            if stats is None or not stats.has_min_max or (name in columns and stats.num_values != group.num_rows):
                raise ValueError(f'{src.name}: incomplete min/max statistics on {name} in row group {rg}')
            for bound in (stats.min, stats.max):
                if name == time_col or name in epoch_columns:
                    if name in epoch_columns:
                        bound = pd.Timestamp(bound, unit=epoch_columns[name], tz='UTC')
                    utc, day = _parquet_bound_utc_and_day(
                        bound, is_int=False, tz_name=field_type.tz if name == time_col else 'UTC',
                        cal=cal, timestamp_mode=timestamp_mode,
                        source_zone=source_zone,
                    )
                    if day <= last_day and (cutoff is None or utc < cutoff):
                        continue
                elif datetime.strptime(str(bound)[:10], '%Y-%m-%d').date().isoformat() <= horizon[0]:
                    continue
                raise QuarantineError(f'{src.name}: {name} exceeds allowed cutoff {horizon[0]}')


def _read_parquet_bounded(src: Path, time_col: str, cal: CalendarSpec,
                          timestamp_mode: Literal['open', 'close']) -> tuple[pd.DataFrame, str]:
    """Read ONLY wholly pre-cutoff Parquet row groups; refuse mixed or unindexed row groups without touching payload."""
    meta = _read_parquet_metadata_exact(src)
    schema = meta.schema.to_arrow_schema()
    missing = [c for c in (time_col, *OHLCV) if c not in schema.names]
    if missing:
        raise ValueError(f'{src.name}: missing required columns {missing}')
    # Resolve the physical Parquet leaf column index by path (nested columns can shift leaf indices vs Arrow field indices).
    leaf_idxs = [i for i in range(len(meta.schema)) if meta.schema.column(i).path == time_col]
    if len(leaf_idxs) != 1:
        raise ValueError(f'{src.name}: {time_col!r} is not a unique top-level Parquet leaf column')
    leaf_idx = leaf_idxs[0]
    arrow_type = schema.field(schema.get_field_index(time_col)).type
    is_int = pa.types.is_integer(arrow_type)
    is_ts = pa.types.is_timestamp(arrow_type)
    if not (is_int or is_ts):
        raise ValueError(f'{src.name}: unsupported Parquet {time_col} type {arrow_type} for source-bounded extraction')
    tz_name = arrow_type.tz if is_ts else None

    cutoff_day = int(np.datetime64(RESEARCH[0]).astype(np.int64))
    eligible_rgs: list[int] = []
    for rg in range(meta.num_row_groups):
        stats = meta.row_group(rg).column(leaf_idx).statistics
        if stats is None or not stats.has_min_max:
            raise ValueError(f'{src.name}: row group {rg} lacks min/max statistics on {time_col}')
        min_utc, min_day = _parquet_bound_utc_and_day(
            stats.min, is_int=is_int, tz_name=tz_name, cal=cal, timestamp_mode=timestamp_mode
        )
        max_utc, max_day = _parquet_bound_utc_and_day(
            stats.max, is_int=is_int, tz_name=tz_name, cal=cal, timestamp_mode=timestamp_mode
        )
        min_ok = (min_utc < QUARANTINE_START) and (min_day <= cutoff_day)
        max_ok = (max_utc < QUARANTINE_START) and (max_day <= cutoff_day)
        if min_ok and max_ok:
            eligible_rgs.append(rg)
        elif (not min_ok) and (not max_ok):
            continue
        else:
            raise ValueError(
                f'{src.name}: row group {rg} mixes pre- and post-cutoff timestamps ({stats.min!r} .. {stats.max!r}); '
                f'extract from an ordered CSV or pre-split Parquet instead'
            )

    if not eligible_rgs:
        raise ValueError(f'No pre-cutoff rows found in {src}')

    with _open_raw(src) as fh:
        pf = pq.ParquetFile(fh, metadata=meta, pre_buffer=False)
        bars = pf.read_row_groups(eligible_rgs, columns=[time_col, *OHLCV]).to_pandas()

    if is_int:
        bars['ts'] = pd.to_datetime(bars[time_col], unit='s', utc=True)
        return bars[['ts', *OHLCV]], 'ts'
    return bars[[time_col, *OHLCV]], time_col


def _read_csv_bounded(src: Path, time_col: str, cal: CalendarSpec,
                      timestamp_mode: Literal['open', 'close'], *, ordered: bool) -> tuple[pd.DataFrame, str]:
    """Read an ordered CSV unbuffered, evaluating ONLY the timestamp prefix before touching any OHLCV byte."""
    if not ordered:
        raise ValueError(f'{src.name}: source-bounded CSV extraction requires ordered=True')

    zone = cal.zoneinfo()
    open_min = cal.open_minute_of_day()
    overnight = cal.overnight_session
    cutoff_day = int(np.datetime64(RESEARCH[0]).astype(np.int64))
    quarantine_epoch = QUARANTINE_START.timestamp()
    shift_sec = 60 if timestamp_mode == 'open' else 0
    naive_epoch = datetime(1970, 1, 1)

    with _open_raw(src) as fh:
        # Read header line byte-by-byte so zero bytes of data row 0 are buffered.
        hdr_buf = bytearray()
        while True:
            ch = fh.read(1)
            if not ch or ch == b'\n':
                break
            hdr_buf.extend(ch)
        if hdr_buf.startswith(b'\xef\xbb\xbf'):
            del hdr_buf[:3]
        if b'"' in hdr_buf:
            raise ValueError(f'{src.name}: quoted CSV headers/fields are not supported by byte-bounded extraction')
        header = [field.strip() for field in bytes(hdr_buf).rstrip(b'\r\n').decode('utf-8').split(',')]
        missing = [c for c in (time_col, *OHLCV) if c not in header]
        if missing:
            raise ValueError(f'{src.name}: missing required columns {missing}')
        time_idx = header.index(time_col)
        ohlcv_idxs = [header.index(c) for c in OHLCV]
        if time_idx >= min(ohlcv_idxs):
            raise ValueError(f'{src.name}: {time_col} (col {time_idx}) must precede all OHLCV columns ({ohlcv_idxs})')
        rel_ohlcv = [idx - (time_idx + 1) for idx in ohlcv_idxs]
        max_rel = max(rel_ohlcv)
        # Shortest valid ISO-8601 prefix in Python 3.12 is 7 bytes (`YYYYWww`), so `time_idx + 7` cannot reach OHLCV.
        min_prefix = time_idx + 7
        need_commas = time_idx + 1

        ts_vals: list[datetime] = []
        o_vals: list[float] = []
        h_vals: list[float] = []
        l_vals: list[float] = []
        c_vals: list[float] = []
        v_vals: list[float] = []
        tz_aware_seen: bool | None = None
        prev_utc: float | None = None
        tz_cache: dict[tuple[int, int, int, int, int], tuple[float, bool]] = {}

        def _eval_stamp(ts_str: str) -> tuple[float, int, datetime, bool]:
            dt_obj = datetime.fromisoformat(ts_str)
            if dt_obj.tzinfo is not None:
                dt_utc = dt_obj.astimezone(timezone.utc)
                utc_sec = dt_utc.timestamp()
                closed_local = (dt_utc + timedelta(seconds=shift_sec)).astimezone(zone).replace(tzinfo=None)
                stamp_min = int((closed_local - naive_epoch).total_seconds()) // 60
                day = (stamp_min - (open_min + 1)) // 1440 + 1 if overnight else stamp_min // 1440
                return utc_sec, day, dt_utc, True
            key = (dt_obj.year, dt_obj.month, dt_obj.day, dt_obj.hour, dt_obj.minute // 30)
            cached = tz_cache.get(key)
            if cached is None:
                d0 = dt_obj.replace(tzinfo=zone, fold=0)
                d1 = dt_obj.replace(tzinfo=zone, fold=1)
                off0, off1 = d0.utcoffset(), d1.utcoffset()
                if off0 is None or off1 is None or off0 != off1:
                    tz_cache[key] = (0.0, True)
                    cached = (0.0, True)
                else:
                    # Check nonexistent spring-forward wall time too.
                    roundtrip = d0.astimezone(timezone.utc).astimezone(zone).replace(tzinfo=None)
                    bad = roundtrip != dt_obj
                    cached = (off0.total_seconds(), bad)
                    tz_cache[key] = cached
            off_sec, bad = cached
            if bad:
                raise ValueError(f'{src.name}: ambiguous or nonexistent local timestamp {ts_str!r} in {cal.timezone}')
            utc_sec = (dt_obj - naive_epoch).total_seconds() - off_sec
            if shift_sec:
                closed_local = datetime.fromtimestamp(utc_sec + shift_sec, tz=timezone.utc).astimezone(zone).replace(tzinfo=None)
            else:
                closed_local = dt_obj
            stamp_min = int((closed_local - naive_epoch).total_seconds()) // 60
            day = (stamp_min - (open_min + 1)) // 1440 + 1 if overnight else stamp_min // 1440
            return utc_sec, day, dt_obj, False

        carry = b''
        read = fh.read
        while True:
            # Handle any complete blank line already inside carry without touching further bytes.
            nl_c = carry.find(10)
            if nl_c != -1:
                short_line = carry[:nl_c].strip()
                carry = carry[nl_c + 1:]
                if not short_line:
                    continue
                raise ValueError(f'{src.name}: malformed short line before {time_col}: {short_line!r}')

            buf = bytearray(carry)
            carry = b''
            if 34 in buf:
                raise ValueError(f'{src.name}: quoted CSV fields are not supported by byte-bounded extraction')
            commas = buf.count(44)
            # Advance up to the comma immediately preceding `time_col` in bounded chunks that cannot cross
            # `time_col`'s minimum 7-byte ISO prefix (nor leak > min_prefix - 1 bytes past any blank line).
            hit_eof = False
            hit_nl = False
            while commas < time_idx:
                more = read((time_idx - commas) + 7)
                if not more:
                    hit_eof = True
                    break
                nl_m = more.find(10)
                if nl_m != -1:
                    part_m = more[:nl_m]
                    if 34 in part_m:
                        raise ValueError(f'{src.name}: quoted CSV fields are not supported by byte-bounded extraction')
                    buf.extend(part_m)
                    carry = more[nl_m + 1:]
                    hit_nl = True
                    break
                if 34 in more:
                    raise ValueError(f'{src.name}: quoted CSV fields are not supported by byte-bounded extraction')
                buf.extend(more)
                commas = buf.count(44)
            if hit_eof:
                if not buf.strip():
                    break
                raise ValueError(f'{src.name}: truncated line before {time_col}')
            if hit_nl:
                if not buf.strip():
                    continue
                raise ValueError(f'{src.name}: malformed line before {time_col}')
            if commas > time_idx:
                raise ValueError(f'{src.name}: malformed short timestamp field before closing comma')

            # Fill at most 7 bytes inside `time_col`; if hyphenated `YYYY-MM`, safely extend to 10 bytes (`YYYY-MM-DD`).
            ts_start = buf.rfind(44) + 1 if time_idx > 0 else 0
            ts_have = len(buf) - ts_start
            if ts_have < 7:
                more = read(7 - ts_have)
                if not more:
                    if not buf.strip():
                        break
                    raise ValueError(f'{src.name}: truncated timestamp field')
                nl_m = more.find(10)
                if nl_m != -1:
                    part_m = more[:nl_m]
                    if 34 in part_m:
                        raise ValueError(f'{src.name}: quoted CSV fields are not supported by byte-bounded extraction')
                    buf.extend(part_m)
                    carry = more[nl_m + 1:]
                    if not buf.strip():
                        continue
                    raise ValueError(f'{src.name}: truncated line inside {time_col}')
                if 34 in more:
                    raise ValueError(f'{src.name}: quoted CSV fields are not supported by byte-bounded extraction')
                buf.extend(more)
                commas = buf.count(44)
                if commas > time_idx:
                    raise ValueError(f'{src.name}: malformed short timestamp field before closing comma')
                ts_have = len(buf) - ts_start

            if (
                ts_have >= 7
                and ts_have < 10
                and buf[ts_start + 4] == 45
                and bytes(buf[ts_start:ts_start + 4]).isdigit()
                and bytes(buf[ts_start + 5:ts_start + 7]).isdigit()
            ):
                more = read(10 - ts_have)
                if not more:
                    raise ValueError(f'{src.name}: truncated timestamp field')
                nl_m = more.find(10)
                if nl_m != -1:
                    part_m = more[:nl_m]
                    if 34 in part_m:
                        raise ValueError(f'{src.name}: quoted CSV fields are not supported by byte-bounded extraction')
                    buf.extend(part_m)
                    carry = more[nl_m + 1:]
                    raise ValueError(f'{src.name}: truncated line inside {time_col}')
                if 34 in more:
                    raise ValueError(f'{src.name}: quoted CSV fields are not supported by byte-bounded extraction')
                buf.extend(more)
                commas = buf.count(44)
                if commas > time_idx:
                    raise ValueError(f'{src.name}: malformed short timestamp field before closing comma')

            # Step 1 byte at a time ONLY until `time_col`'s closing comma, strictly BEFORE byte 0 of OHLCV.
            buf_append = buf.append
            while commas < need_commas:
                ch = read(1)
                if not ch:
                    raise ValueError(f'{src.name}: truncated line inside {time_col}')
                b = ch[0]
                if b == 10:
                    raise ValueError(f'{src.name}: newline before closing comma of {time_col}')
                if b == 34:
                    raise ValueError(f'{src.name}: quoted CSV fields are not supported by byte-bounded extraction')
                buf_append(b)
                if b == 44:
                    commas += 1

            ts_str = bytes(buf[ts_start:-1]).decode('ascii').strip()
            utc_sec, day, dt_val, is_aware = _eval_stamp(ts_str)
            if tz_aware_seen is None:
                tz_aware_seen = is_aware
            elif tz_aware_seen != is_aware:
                raise ValueError(f'{src.name}: mixed naive and timezone-aware timestamps')
            if prev_utc is not None and utc_sec < prev_utc:
                raise ValueError(f'{src.name}: timestamps are not monotonically ordered at {ts_str!r}')

            # Cutoff boundary check BEFORE reading a single byte of OHLCV on EVERY row!
            if not (utc_sec < quarantine_epoch and day <= cutoff_day):
                break
            prev_utc = utc_sec

            # Admitted pre-cutoff row: read remainder up to '\n' in bounded `min_prefix` chunks
            # (carrying at most `min_prefix - 1` bytes of the next line's prefix, strictly before its OHLCV).
            rest = bytearray()
            while True:
                chunk = read(min_prefix)
                if not chunk:
                    break
                nl = chunk.find(10)
                if nl != -1:
                    rest.extend(chunk[:nl])
                    carry = chunk[nl + 1:]
                    break
                rest.extend(chunk)
            if 34 in rest:
                raise ValueError(f'{src.name}: quoted CSV fields are not supported by byte-bounded extraction')
            fields = bytes(rest).rstrip(b'\r').split(b',')
            if len(fields) <= max_rel:
                raise ValueError(f'{src.name}: missing OHLCV columns on row {ts_str!r}')

            ts_vals.append(dt_val)
            o_vals.append(float(fields[rel_ohlcv[0]]))
            h_vals.append(float(fields[rel_ohlcv[1]]))
            l_vals.append(float(fields[rel_ohlcv[2]]))
            c_vals.append(float(fields[rel_ohlcv[3]]))
            v_vals.append(float(fields[rel_ohlcv[4]]))

    if not ts_vals:
        raise ValueError(f'No pre-cutoff rows found in {src}')
    ts_col = pd.to_datetime(ts_vals, utc=True) if tz_aware_seen else pd.to_datetime(ts_vals)
    bars = pd.DataFrame({
        time_col: ts_col,
        'open': np.asarray(o_vals, dtype=np.float64),
        'high': np.asarray(h_vals, dtype=np.float64),
        'low': np.asarray(l_vals, dtype=np.float64),
        'close': np.asarray(c_vals, dtype=np.float64),
        'volume': np.asarray(v_vals, dtype=np.float64),
    })
    return bars, time_col


def extract_instrument_dev(source: str | Path, instrument: InstrumentSpec | str, out_path: str | Path, *,
                           time_col: str = 'time', timestamp_mode: Literal['open', 'close'] = 'close',
                           drop: Iterable[str] = (), price_adjustment: str = 'back_adjusted',
                           require_on_tick: bool = True, ordered: bool = True,
                           manifest_path: str | Path | None = None) -> dict:
    """Extract a physically separate pre-cutoff (< 2026-08-01Z, trading date <= 2026-07-31) dev slice.

    Reads Parquet via exact trailer/footer metadata + wholly eligible row groups only (refusing mixed row groups),
    and ordered CSVs via unbuffered timestamp-prefix admission stopping before any post-cutoff OHLCV byte.
    Validates the temporary Parquet output (unfiltered persisted timestamps + full research loader) before atomic
    publication and optional manifest update.
    """
    if timestamp_mode not in ('open', 'close'):
        raise ValueError(f"timestamp_mode must be 'open' or 'close', not {timestamp_mode!r}")
    spec = load_instrument(instrument) if isinstance(instrument, (str, Path)) else instrument
    cal = load_calendar(spec.calendar_name)
    src = Path(source)
    dst = Path(out_path)

    if src.suffix.lower() == '.csv':
        bars, out_time_col = _read_csv_bounded(src, time_col, cal, timestamp_mode, ordered=ordered)
    elif src.suffix.lower() == '.parquet':
        bars, out_time_col = _read_parquet_bounded(src, time_col, cal, timestamp_mode)
    else:
        raise ValueError(f'Unsupported source format {src.suffix!r} (expected .csv or .parquet)')

    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_suffix(dst.suffix + f'.tmp.{os.getpid()}')
    cutoff_day = int(np.datetime64(RESEARCH[0]).astype(np.int64))
    try:
        bars.to_parquet(tmp, index=False)
        # 1. Direct unfiltered persisted timestamp & trading-date verification across EVERY persisted row:
        raw_ts = pq.read_table(tmp, columns=[out_time_col]).to_pandas()[out_time_col]
        if raw_ts.empty:
            raise ValueError(f'Persisted temporary slice {tmp} is empty')
        stamps = pd.DatetimeIndex(pd.to_datetime(raw_ts))
        stamps_tz = stamps.tz_localize(cal.zoneinfo(), ambiguous='NaT') if stamps.tz is None else stamps
        if stamps_tz.isna().any():
            raise ValueError(f'Persisted temporary slice {tmp} contains ambiguous/NaT timestamps')
        refuse_quarantined(stamps_tz.tz_convert('UTC'))
        closed_local = (
            stamps_tz + pd.Timedelta(seconds=60 if timestamp_mode == 'open' else 0)
        ).tz_convert(cal.zoneinfo()).tz_localize(None)
        persisted_days = _closed_local_trading_days(closed_local, cal)
        if int(persisted_days.max()) > cutoff_day:
            raise QuarantineError(f'Persisted trading date exceeds {RESEARCH[0]}')
        # Unfiltered calendar check across EVERY persisted weekday bar (never bypassed by `drop`):
        # refuse full holidays and any overnight-session bar past its calendar session end (incl. > regular_session_length_min).
        if cal.overnight_session:
            stamp_m = closed_local.to_numpy().astype('datetime64[m]').astype(np.int64)
            persisted_min = stamp_m - cal.open_minute_of_day() - (persisted_days - 1) * 1440
            wkday_mask = (persisted_days + 3) % 7 < 5
            if wkday_mask.any():
                u_days, inv_u = np.unique(persisted_days[wkday_mask], return_inverse=True)
                u_dates = u_days.astype('datetime64[D]').astype(str).tolist()
                u_ends = np.array([cal.session_end(d) for d in u_dates], dtype=np.int64)
                late_u = persisted_min[wkday_mask] > u_ends[inv_u]
                if late_u.any():
                    raise ValueError(
                        f'{dst.name}: persisted bars after pinned session end on '
                        f'{sorted({u_dates[i] for i in inv_u[late_u]})}'
                    )
        # 2. Full research-horizon loader & calendar conflict verification (unfiltered by `drop` first!) before publication:
        drop_tuple = tuple(drop)
        full_grid = load_instrument_bars(
            tmp, spec, time_col=out_time_col, timestamp_mode=timestamp_mode, horizon='research',
            drop=(), price_adjustment=price_adjustment, require_on_tick=require_on_tick,
        )
        grid = (
            load_instrument_bars(
                tmp, spec, time_col=out_time_col, timestamp_mode=timestamp_mode, horizon='research',
                drop=drop_tuple, price_adjustment=price_adjustment, require_on_tick=require_on_tick,
            )
            if drop_tuple
            else full_grid
        )
        if not grid.dates or max(grid.dates) > RESEARCH[0]:
            raise QuarantineError(f'Loaded grid exceeds {RESEARCH[0]}')
        os.replace(tmp, dst)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise

    digest = hashlib.sha256(dst.read_bytes()).hexdigest()
    if manifest_path is not None:
        _write_manifest_entry(manifest_path, dst.name, digest)
    return {
        'path': str(dst),
        'sha256': digest,
        'rows': int(len(bars)),
        'sessions': int(len(grid.dates)),
        'first_date': grid.dates[0],
        'last_date': grid.dates[-1],
        'time_col': out_time_col,
    }
