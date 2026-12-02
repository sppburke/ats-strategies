"""Session-aligned NT Order Flow Volumetric bars from exported trade and quote columns.

Times are microseconds on the US Central wall clock. start/end are half-open
raw print indices; each bar's time is the displayed NT close stamp.
"""
import datetime as dt
import fcntl
import hashlib
import os
import tempfile
from pathlib import Path

import numpy as np
from numba import njit

MINUTE = 60_000_000
DAY = 1_440 * MINUTE
EPOCH = dt.date(1970, 1, 1)
COLUMNS = ('t', 'last', 'bid', 'ask', 'vol')
DEFAULT_DATA_ROOT = Path(__file__).resolve().parents[2] / 'data'
CACHE_ROOT = Path(__file__).resolve().parent / '.cache_121' / 'bars'
BAR_DTYPE = np.dtype([
    ('start', '<i8'), ('end', '<i8'), ('time', '<i8'), ('session', '<i4'),
    ('open', '<i4'), ('high', '<i4'), ('low', '<i4'), ('close', '<i4'),
    ('delta', '<i8'), ('delta_sl', '<i8'),
])
# Confirmed against the last observed print of each shortened session on both tapes.
EARLY_CLOSE_MINUTES = {
    (dt.date.fromisoformat(date) - EPOCH).days: minute for date, minute in {
        '2025-11-27': 720, '2025-11-28': 735, '2025-12-24': 735,
        '2026-01-19': 720, '2026-02-16': 720, '2026-04-03': 495,
        '2026-05-25': 720, '2026-06-19': 720, '2026-07-03': 720,
        '2026-09-07': 720, '2026-11-26': 720,
    }.items()
}


def load_ticks(data_root, market):
    folder = Path(data_root) / market.upper()
    tape = {name: np.load(folder / (name + '.npy'), mmap_mode='r', allow_pickle=False)
            for name in COLUMNS}
    n = len(tape['t'])
    if not n or any(col.ndim != 1 or len(col) != n for col in tape.values()):
        raise ValueError(f'{folder}: empty or inconsistent tick columns')
    return tape


def _sessions(times):
    offset = 7 * 60 * MINUTE
    first, last = (int(times[0]) + offset) // DAY, (int(times[-1]) + offset) // DAY
    days = np.arange(first, last + 2, dtype=np.int64)
    starts = times.searchsorted(days * DAY - offset)
    for day, start, end in zip(days[:-1], starts[:-1], starts[1:]):
        if start < end:
            yield int(day), int(start), int(end)


def _layout(times, kind, size):
    pieces = []
    for day, start, end in _sessions(times):
        if kind == 'tick':
            left = np.arange(start, end, size, dtype=np.int64)
            right = np.minimum(left + size, end)
            labels = times[right - 1]
        else:
            anchor = day * DAY - 7 * 60 * MINUTE
            close = day * DAY + EARLY_CLOSE_MINUTES.get(day, 16 * 60) * MINUTE
            step = size * MINUTE
            # Bins are left-closed. Empty bins generate no callback.
            first_slot = (int(times[start]) - anchor) // step
            last_slot = (int(times[end - 1]) - anchor) // step
            boundaries = anchor + np.arange(first_slot, last_slot + 2, dtype=np.int64) * step
            offsets = times[start:end].searchsorted(boundaries) + start
            present = offsets[1:] > offsets[:-1]
            left, right = offsets[:-1][present], offsets[1:][present]
            labels = np.minimum(boundaries[1:][present], close)
        bars = np.empty(len(left), dtype=BAR_DTYPE)
        bars['start'], bars['end'], bars['time'], bars['session'] = left, right, labels, day
        pieces.append(bars)
    return np.concatenate(pieces)


@njit(cache=True)
def _raw_bars(bars, last, bid, ask, vol, carry_mode, reset_on_retest):
    direction = 0
    for bar in bars:
        start, end = bar['start'], bar['end']
        high, low = last[start], last[start]
        delta = low_delta = 0
        for i in range(start, end):
            price = last[i]
            if price >= ask[i]:
                direction = 1
            elif price <= bid[i]:
                direction = -1
            elif carry_mode == 1:
                direction = 0
            elif carry_mode == 2 and i > 0:
                if price > last[i - 1]:
                    direction = 1
                elif price < last[i - 1]:
                    direction = -1
            delta += direction * vol[i]
            high = max(high, price)
            if price < low or i == start or (reset_on_retest and price == low):
                low = price
                # Native DeltaSl excludes the print that last touched the low.
                low_delta = delta
        bar['open'], bar['high'], bar['low'], bar['close'] = last[start], high, low, last[end - 1]
        bar['delta'], bar['delta_sl'] = delta, delta - low_delta


@njit(cache=True)
def _combine(bars, atoms):
    j = 0
    for bar in bars:
        start, end = bar['start'], bar['end']
        if atoms[j]['start'] != start:
            raise ValueError('bar does not begin on an atomic boundary')
        low, high, delta, delta_sl = atoms[j]['low'], atoms[j]['high'], 0, 0
        bar['open'] = atoms[j]['open']
        while j < len(atoms) and atoms[j]['start'] < end:
            a = atoms[j]
            if a['low'] <= low:
                low = a['low']
                delta_sl = a['delta_sl']
            else:
                delta_sl += a['delta']
            high = max(high, a['high'])
            delta += a['delta']
            j += 1
        if atoms[j - 1]['end'] != end:
            raise ValueError('bar does not end on an atomic boundary')
        bar['close'], bar['high'], bar['low'] = atoms[j - 1]['close'], high, low
        bar['delta'], bar['delta_sl'] = delta, delta_sl


def _source_tag(folder):
    identity = [str(folder.resolve())]
    for name in COLUMNS:
        stat = (folder / (name + '.npy')).stat()
        identity.append((name, stat.st_ino, stat.st_size, stat.st_mtime_ns))
    return hashlib.sha256(repr(identity).encode()).hexdigest()[:16]


def get_bars(data_root, market, kind, size, inside='carry', low_mode='retest'):
    """Build or mmap a bar table. Subsequent reads reuse the same tape fingerprint.

    The nondefault conventions are for native calibration. Production uses
    the prior aggressor for inside-spread prints and the most recent low.
    """
    market = market.upper()
    kind = kind.lower()
    modes = {'carry': 0, 'omit': 1, 'updown': 2}
    if kind not in ('tick', 'minute') or int(size) != size or int(size) <= 0:
        raise ValueError('positive integer bar size and kind tick/minute required')
    if inside not in modes or low_mode not in ('retest', 'first'):
        raise ValueError('unknown delta convention')
    size = int(size)
    tag = _source_tag(Path(data_root) / market)
    CACHE_ROOT.mkdir(parents=True, exist_ok=True)
    stem = f'v1-{market}-{tag}-{kind}{size}-{inside}-{low_mode}'
    path = CACHE_ROOT / (stem + '.npy')
    if not path.exists():
        with (CACHE_ROOT / (stem + '.lock')).open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            if not path.exists():
                tape = load_ticks(data_root, market)
                bars = _layout(tape['t'], kind, size)
                # All configured minute bars and round hundred-tick bars are
                # exact unions of these reusable units, including session tails.
                unit = 1 if kind == 'minute' else 100
                if size > unit and size % unit == 0 and low_mode == 'retest':
                    atoms = get_bars(data_root, market, kind, unit, inside, low_mode)
                    _combine(bars, atoms)
                else:
                    _raw_bars(bars, tape['last'], tape['bid'], tape['ask'], tape['vol'],
                              modes[inside], low_mode == 'retest')
                with tempfile.NamedTemporaryFile(dir=CACHE_ROOT, delete=False) as out:
                    tmp = out.name
                    try:
                        np.save(out, bars, allow_pickle=False)
                        out.close()
                        os.replace(tmp, path)
                    finally:
                        if os.path.exists(tmp):
                            os.unlink(tmp)
    return np.load(path, mmap_mode='r', allow_pickle=False)
