"""MGC opening-range continuation. All distances are measured in ticks."""
import numpy as np

from harness.data import BarGrid
from harness.instruments import InstrumentSpec
from harness.optimizer import GENERIC_EVENT_COLUMNS

SLEEVES = {1: "COMEX_OPEN_TREND"}

# The fixed design. Minutes label bar closes after 17:00 CT.
OPEN_FIRST_M, OPEN_LAST_M = 861, 890        # 07:20-07:50 CT, the floor open and the 07:30 releases
DECISIONS_M = np.arange(905, 1041, 15)      # 08:05, 08:20 ... 10:20 CT
EXIT_M = 1165                               # 12:25 CT, before the 12:29-12:30 settlement window
LOOKBACK = 20                               # completed full sessions behind the volatility unit
MIN_OPEN_BARS, MIN_WINDOW_BARS = 27, 275    # 90% of the 30 opening minutes and of the 305 to the exit
MIN_STOP_TICKS = 20                         # $20 per micro


def _ticks(distance, tick_size):
    """Round a difference once, absorbing floating-point noise at half-tick ties."""
    return np.floor(distance / tick_size + 0.5 + 1e-8)


def _prior_median(ranges, complete):
    """Map each session to its most recent LOOKBACK eligible predecessors."""
    before = np.cumsum(complete) - complete
    unit = np.full(len(before), np.nan)
    known = before >= LOOKBACK
    if known.any():
        windows = np.lib.stride_tricks.sliding_window_view(ranges[complete], LOOKBACK)
        unit[known] = np.median(windows, axis=1)[before[known] - LOOKBACK]
    return unit


def generate_events(grid: BarGrid, instrument: InstrumentSpec, params: dict) -> np.ndarray:
    """Enter on the next available open after the first qualifying close of a full session."""
    break_k, stop_k = float(params["break_k"]), float(params["stop_k"])
    if not (0 <= break_k < 1 and 0 < stop_k < 1):
        raise ValueError("break_k and stop_k are fractions of the volatility unit")
    tick = instrument.tick_size
    window = slice(OPEN_FIRST_M, EXIT_M + 1)
    high, low = grid.H[:, window], grid.L[:, window]
    seen = np.isfinite(high) & np.isfinite(low)
    high, low = np.where(seen, high, -np.inf), np.where(seen, low, np.inf)

    # Only the lagged median can use the entire 305-minute window.
    full = ~grid.is_shortened & (grid.session_end >= EXIT_M)
    complete = full & (seen.sum(axis=1) >= MIN_WINDOW_BARS)
    unit = _prior_median(_ticks(high.max(axis=1) - low.min(axis=1), tick), complete)

    opening = slice(0, OPEN_LAST_M - OPEN_FIRST_M + 1)
    tradable = full & (seen[:, opening].sum(axis=1) >= MIN_OPEN_BARS) & (unit > 0)
    buffer = np.ceil(break_k * unit[:, None] - 1e-9)
    closes = grid.C[:, DECISIONS_M]
    up = _ticks(closes - high[:, opening].max(axis=1, keepdims=True), tick)
    down = _ticks(low[:, opening].min(axis=1, keepdims=True) - closes, tick)
    side = np.where(up > buffer, 1, np.where(down > buffer, -1, 0))
    side[~(tradable[:, None] & np.isfinite(closes))] = 0

    day = np.flatnonzero(side.any(axis=1))
    first = (side[day] != 0).argmax(axis=1)
    events = np.zeros((len(day), len(GENERIC_EVENT_COLUMNS)), dtype=np.int64)
    events[:, 0], events[:, 1], events[:, 2], events[:, 3] = day, DECISIONS_M[first], 1, side[day, first]
    events[:, 4] = np.maximum(MIN_STOP_TICKS, np.ceil(stop_k * unit[day] - 1e-9))
    events[:, 6] = EXIT_M                                       # target_ticks stays 0: winners are not capped
    return events
