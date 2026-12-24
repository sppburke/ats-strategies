"""Long MES in two fixed overnight windows after a weak US close and early Globex start."""

import numpy as np

from harness.data import BarGrid
from harness.instruments import InstrumentSpec
from harness.optimizer import GENERIC_EVENT_COLUMNS


SLEEVES = {1: "ASIA", 2: "EUROPE"}
WINDOWS = ((1, 120, 210), (2, 480, 570))  # sleeve, decision, exit: 19:00-20:30 and 01:00-02:30 CT (20:00-21:30 and 02:00-03:30 ET)
SIGNAL_M, RANGE_LAST_M, CASH_CLOSE_M, FULL_SESSION_M = 120, 570, 1320, 1380
REQUIRED_MINUTES = (120, 210, 480, 570, 1320)


def _ticks(prices, tick_size):
    # np.rint sends halves to the even tick, which an odd whole-tick shift would flip.
    return np.floor(prices / tick_size + 0.5)


def overnight_features(grid: BarGrid, tick_size: float) -> tuple[np.ndarray, np.ndarray]:
    """Per session: the 15:00-to-19:00 CT move and the 17:00-to-02:30 CT range, both in ticks."""
    early = _ticks(grid.C[:, SIGNAL_M], tick_size) - _ticks(grid.O[:, 1], tick_size)
    late = _ticks(grid.C[:, FULL_SESSION_M], tick_size) - _ticks(grid.C[:, CASH_CLOSE_M], tick_size)

    move = np.full(len(grid.days), np.nan)
    last_hour = np.nan
    for d, end in enumerate(grid.session_end):
        # The 16:00-17:00 halt is left out: the unadjusted feed changes contract there, and a
        # quarterly roll would read as a rally of a few hundred ticks for the next 20 sessions.
        move[d] = last_hour + early[d]
        if end == FULL_SESSION_M:
            last_hour = late[d]

    high, low = (_ticks(p[:, 1:RANGE_LAST_M + 1], tick_size) for p in (grid.H, grid.L))
    top = np.where(np.isnan(high), -np.inf, high).max(axis=1)
    bottom = np.where(np.isnan(low), np.inf, low).min(axis=1)
    return move, top - bottom


def generate_events(grid: BarGrid, instrument: InstrumentSpec, params: dict) -> np.ndarray:
    """Buy both windows when the move is at least discount mean-absolute-moves below its own mean."""
    lookback, discount = int(params["lookback"]), float(params["discount"])
    stop_min, stop_max = int(params["stop_min"]), int(params["stop_max"])
    move, width = overnight_features(grid, instrument.tick_size)

    events = []
    for d in range(lookback, len(grid.days)):
        past_moves, past_widths = move[d - lookback:d], width[d - lookback:d]
        if not (np.isfinite(move[d]) and np.isfinite(past_moves).all() and np.isfinite(past_widths).all()):
            continue
        if lookback * move[d] > past_moves.sum() - discount * np.abs(past_moves).sum():
            continue
        raw_stop = np.floor(float(params["stop_frac"]) * past_widths.sum() / lookback + 0.5)
        stop = int(min(max(raw_stop, stop_min), stop_max))
        events += [(d, decision, sleeve, 1, stop, 0, exit_m) for sleeve, decision, exit_m in WINDOWS]
    return np.asarray(events, dtype=np.int64).reshape(-1, len(GENERIC_EVENT_COLUMNS))
