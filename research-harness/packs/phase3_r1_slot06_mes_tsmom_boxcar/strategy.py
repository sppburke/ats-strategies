"""MES last-half-hour momentum: hold the day's direction from 14:30 to 15:00 CT.

Baltussen, Da, Lammers and Martens (2021) find that the move from the previous stock-market close to 30 minutes before
the close predicts the last half hour. Dealers who are short gamma and leveraged ETFs have to buy after a rise and sell
after a fall. Every quantity here is a price difference, so adding a constant to all prices changes no decision.
"""
import numpy as np

from harness.data import BarGrid
from harness.instruments import InstrumentSpec, load_calendar, load_instrument
from harness.optimizer import GENERIC_EVENT_COLUMNS

SLEEVES = {1: "LAST_HALF_HOUR"}
DECISION_M = 1290                                       # bar closing 14:30 CT, 15:30 New York
CASH_CLOSE_M = 1320                                     # bar closing 15:00 CT, 16:00 New York
HALF_DAY_END, HALF_DAY_CASH_CLOSE_M = 1155, 1140        # futures stop at 12:15 CT, stocks at 12:00 CT
RANGE_SESSIONS = 20
MIN_STOP_TICKS = 16
_MES = load_instrument("MES")
_CALENDAR = load_calendar(_MES.calendar_name)
# Short futures-only holidays have no stock-market close. A missing regular
# session, in contrast, must never silently turn a one-day move into two days.
_CASH_DAYS = np.busdaycalendar(holidays=list(_CALENDAR.full_holidays) +
                              [d for d, m in _CALENDAR.early_closes.items() if m < HALF_DAY_END])


def _points(difference):
    """Snap differences (never levels) to the MES tick before comparisons and sums."""
    return np.rint(difference / _MES.tick_size) * _MES.tick_size


def _first_finite(values):
    """The first finite entry of each row, or NaN."""
    ok = np.isfinite(values)
    return np.where(ok.any(axis=1), values[np.arange(len(values)), ok.argmax(axis=1)], np.nan)


def _roll_offset(grid):
    """Running sum of the price step across 00:00 UTC.

    Proxy for rolls on the unadjusted feed. This also omits genuine gaps
    at that boundary. Leave the already adjusted primary series intact.
    """
    if grid.price_adjustment != "unadjusted":
        return np.zeros(len(grid.days))
    rows, near = np.arange(len(grid.days))[:, None], np.arange(30)
    midnight = grid.ref[:, None] + 59                   # `ref` is the bar closing at 23:01 UTC
    before, after = _first_finite(grid.C[rows, midnight - near]), _first_finite(grid.O[rows, midnight + 1 + near])
    return np.cumsum(np.nan_to_num(_points(after - before)))


def day_moves(grid: BarGrid) -> np.ndarray:
    """Points from the last stock-market close to 14:30 CT. NaN on short sessions and without a recent close."""
    if not len(grid.days):
        return np.empty(0)
    rows, offset = np.arange(len(grid.days)), _roll_offset(grid)
    full = grid.session_end >= CASH_CLOSE_M
    close = grid.C[rows, np.where(full, CASH_CLOSE_M, HALF_DAY_CASH_CLOSE_M)]
    dates = grid.days.astype("datetime64[D]")
    previous = np.busday_offset(dates, -1, roll="forward", busdaycal=_CASH_DAYS)
    prior = np.searchsorted(dates, previous)
    valid = (dates[prior] == previous) & (full[prior] | (grid.session_end[prior] == HALF_DAY_END))
    move = _points(grid.C[:, DECISION_M] - close[prior]) - (offset - offset[prior])
    return np.where(full & valid, move, np.nan)


def usual_range(grid: BarGrid) -> np.ndarray:
    """Mean high-low range in points of the last 20 complete final half hours before each session."""
    late = slice(DECISION_M + 1, CASH_CLOSE_M + 1)
    ranges = _points(grid.H[:, late].max(axis=1) - grid.L[:, late].min(axis=1))
    ok = np.isfinite(ranges) & (grid.session_end >= CASH_CLOSE_M)
    total, seen = np.r_[0.0, np.cumsum(ranges[ok])], np.cumsum(ok) - ok
    mean = (total[seen] - total[np.maximum(seen - RANGE_SESSIONS, 0)]) / RANGE_SESSIONS
    return np.where(seen >= RANGE_SESSIONS, mean, np.nan)


def generate_events(grid: BarGrid, instrument: InstrumentSpec, params: dict) -> np.ndarray:
    """At most one trade per full session.

    min_move_pts: trade only when the day has moved at least this far. Higher means fewer eligible sessions.
    stop_frac: stop distance as a share of the usual last-half-hour range. Higher means fewer stop-outs and smaller size.
    """
    if params.keys() != {"min_move_pts", "stop_frac"}:
        raise ValueError(f"Expected min_move_pts and stop_frac, not {sorted(params)}")
    min_move, stop_frac = float(params["min_move_pts"]), float(params["stop_frac"])
    if not (0 < min_move < np.inf and 0 < stop_frac < np.inf):
        raise ValueError("min_move_pts and stop_frac must be positive and finite")
    move, scale = day_moves(grid), usual_range(grid)
    days = np.flatnonzero(np.isfinite(move) & (np.abs(move) >= min_move) & np.isfinite(scale))
    events = np.zeros((len(days), len(GENERIC_EVENT_COLUMNS)), dtype=np.int64)
    events[:, 0], events[:, 1], events[:, 2] = days, DECISION_M, 1
    events[:, 3] = np.sign(move[days])
    events[:, 4] = np.maximum(MIN_STOP_TICKS, np.rint(stop_frac * scale[days] / instrument.tick_size))
    events[:, 6] = CASH_CLOSE_M
    return events
