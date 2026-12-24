"""Standalone MNQ trend. Reconsider the position at fixed session handovers.

The engine fills on the next available open, skips signals while occupied and
handles evaluation and funded sizing. No prices are compared across sessions.
"""
import numpy as np

from harness.data import BarGrid
from harness.instruments import InstrumentSpec

SLEEVES = {1: "SESSION_RELAY_TREND"}
# Bar closes in minutes from 17:00 Chicago. These fixed times approximate regional handovers.
RELAY_M = (125, 485, 935, 1055)  # 19:05, 01:05, 08:35, 10:35
ANCHOR_M = 121                  # after both the session open and UTC midnight
EXIT_M = 1320                   # US cash close, 15:00 CT
MIN_HOLD_M = 120                # scheduled minutes remaining at the decision
TREND_SESSIONS = (21, 63, 126)
VOL_SESSIONS = (1, 5, 22)
RANGE_PER_SIGMA = np.sqrt(8 / np.pi)
MIN_STOP_TICKS = 40


def session_moves(grid: BarGrid, tick: float) -> tuple[np.ndarray, np.ndarray]:
    """Return moves to each decision and to the scheduled close, in ticks.

    A finite decision close guarantees the first observed close is no later
    than the decision. Only subsequent sessions may use the completed move.
    """
    end = np.minimum(grid.session_end, EXIT_M)
    rows = np.arange(len(end))
    seen = np.isfinite(grid.C[:, ANCHOR_M:EXIT_M + 1])
    first = ANCHOR_M + seen.argmax(axis=1)
    anchor = np.where(seen.any(axis=1) & (first <= end), grid.C[rows, first], np.nan)
    partial = (grid.C[:, RELAY_M] - anchor[:, None]) / tick
    completed = (grid.C[rows, end] - anchor) / tick
    return partial, completed


def range_forecasts(grid: BarGrid, tick: float) -> np.ndarray:
    """Mean of last, weekly and monthly ranges from each next open through exit."""
    ranges = np.empty((len(grid.days), len(RELAY_M)))
    for j, relay in enumerate(RELAY_M):
        window = slice(relay + 1, EXIT_M + 1)
        top = np.fmax.reduce(grid.H[:, window], axis=1)
        bottom = np.fmin.reduce(grid.L[:, window], axis=1)
        ranges[:, j] = (top - bottom) / tick

    complete = ((grid.session_end >= EXIT_M) & np.isfinite(grid.C[:, EXIT_M])
                & np.isfinite(ranges).all(axis=1) & (ranges > 0).all(axis=1))
    # Cumulative sums indexed by number of usable rows strictly BEFORE today.
    before = np.cumsum(complete) - complete
    total = np.vstack([np.zeros(len(RELAY_M)), np.cumsum(ranges[complete], axis=0)])
    forecast = np.full_like(ranges, np.nan)
    ready = before >= max(VOL_SESSIONS)
    n = before[ready]
    forecast[ready] = sum((total[n] - total[n - span]) / span for span in VOL_SESSIONS) / len(VOL_SESSIONS)
    return forecast


def trend_strength(grid: BarGrid, tick: float) -> tuple[np.ndarray, np.ndarray]:
    """Each horizon contains T-1 prior moves and the causal part of today's move."""
    partial, moves = session_moves(grid, tick)
    forecast = range_forecasts(grid, tick)
    sigma = forecast[:, :1] / RANGE_PER_SIGMA
    valid = np.isfinite(moves)
    before = np.cumsum(valid) - valid
    total = np.r_[0.0, np.cumsum(moves[valid])]
    ready = before >= max(TREND_SESSIONS) - 1
    n = before[ready]
    strength = np.full_like(forecast, np.nan)
    strength[ready] = sum(
        ((total[n] - total[n - (span - 1)])[:, None] + partial[ready]) / (sigma[ready] * np.sqrt(span))
        for span in TREND_SESSIONS
    ) / len(TREND_SESSIONS)
    return strength, forecast


def generate_events(grid: BarGrid, instrument: InstrumentSpec, params: dict) -> np.ndarray:
    """Emit chronological int64 rows in GENERIC_EVENT_COLUMNS order."""
    trend_min, stop_frac = float(params["trend_min"]), float(params["stop_frac"])
    if not (0 <= trend_min < np.inf and 0 < stop_frac < np.inf):
        raise ValueError("Expected finite trend_min >= 0 and stop_frac > 0")

    strength, forecast = trend_strength(grid, instrument.tick_size)
    relay = np.array(RELAY_M)
    exit_m = np.minimum(EXIT_M, grid.session_end)
    active = (np.isfinite(strength) & (np.abs(strength) >= trend_min) & (strength != 0)
              & np.isfinite(grid.O[:, relay]) & (exit_m[:, None] - relay >= MIN_HOLD_M))
    day, j = np.nonzero(active)
    stop = np.maximum(MIN_STOP_TICKS, np.floor(stop_frac * forecast[day, j] + 0.5))
    side = np.sign(strength[day, j])
    return np.column_stack([day, relay[j], np.ones(len(day)), side, stop, np.zeros(len(day)),
                            exit_m[day]]).astype(np.int64)
