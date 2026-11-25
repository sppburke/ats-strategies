"""Shared inputs for the Strategy 134 measurements."""

import csv
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUDIT = Path('/mnt/data/ats-strategies-backtests/2026-11-17/runs')
DATA = HERE.parent.parent / '_data'
TARGET = 'Strategy134_Enhanced_LIC'
PRIMARY = AUDIT / ('doc_' + TARGET)
SHORT_RUN = AUDIT / ('key_' + TARGET + '_key')
FIT_PREFIX = 'fit2023_' + TARGET
PERIOD = 34
SESSION_OPEN = time(17)
SESSION_END = time(16)
WINDOW_START = time(17, 30)
WINDOW_END = time(22, 45)
SWING_STRENGTH = 5
BARS_REQUIRED = 20
WARMUP = 300
MINUTE = timedelta(minutes=1)
DAY = timedelta(days=1)
ENTRY_NAME = {1: 'BounceOffSupport', -1: 'RejectionFromResistance'}
EXIT_NAME = {1: 'ExitLong', -1: 'ExitShort'}
SESSION_EXIT = 'Exit on session close'


@dataclass(frozen=True)
class Trade:
    number: int
    instrument: str
    side: int
    quantity: int
    entry_price: float
    exit_price: float
    entry: datetime
    exit: datetime
    entry_name: str
    exit_name: str
    pnl: float
    commission: float
    mae: float
    mfe: float
    points: float
    mode: str


@dataclass(frozen=True)
class Bar:
    stamp: datetime
    o: float
    h: float
    l: float
    c: float
    volume: int
    last: bool


def oracle(run):
    with (run / 'trades.csv').open(newline='') as source:
        return [Trade(int(n), instrument, {'Long': 1, 'Short': -1}[side], int(q),
                      float(ep), float(xp), datetime.fromisoformat(et), datetime.fromisoformat(xt),
                      en, xn, float(pnl), float(comm), float(mae), float(mfe), float(points), mode)
                for n, instrument, side, q, ep, xp, et, xt, en, xn, pnl, comm, mae, mfe,
                points, mode in csv.reader(source)]


def session_start(stamp):
    start = datetime.combine(stamp.date(), SESSION_OPEN)
    return start if stamp > start else start - DAY


def grid_stamp(stamp):
    delta = (stamp - session_start(stamp)) // MINUTE
    return session_start(stamp) + ((delta + PERIOD - 1) // PERIOD) * PERIOD * MINUTE


def load_bars(instrument):
    """Aggregate end-labeled minutes by session. Cap the final bar at session end."""
    out = []
    pending = None
    last_minute = None
    current_session = None

    def finish_session():
        if pending is None:
            return
        normal_end = datetime.combine(current_session.date() + DAY, SESSION_END)
        # The normal export can end at 15:59. An earlier short session ends
        # at the observed last minute, as in the archived 120a reconstruction.
        end = normal_end if last_minute >= normal_end - MINUTE else last_minute
        out.append(Bar(min(pending[0], end), *pending[1:], True))

    with (DATA / f'{instrument}_1min.csv').open(newline='') as source:
        for stamp, o, h, l, c, v in csv.reader(source, strict=True):
            if stamp == 'time':
                continue
            t = datetime.fromisoformat(stamp)
            if t.time() > SESSION_END and t.time() <= SESSION_OPEN:
                continue
            start = session_start(t)
            if start != current_session:
                finish_session()
                current_session = start
                pending = None
            label = grid_stamp(t)
            high, low, close = float(h), float(l), float(c)
            if pending is None or label != pending[0]:
                if pending is not None:
                    out.append(Bar(*pending, False))
                pending = [label, float(o), high, low, close, int(v)]
            else:
                pending[2] = max(pending[2], high)
                pending[3] = min(pending[3], low)
                pending[4] = close
                pending[5] += int(v)
            last_minute = t
    finish_session()
    assert all(a.stamp < b.stamp for a, b in zip(out, out[1:]))
    return out


def in_window(stamp):
    return WINDOW_START <= stamp.time() < WINDOW_END
