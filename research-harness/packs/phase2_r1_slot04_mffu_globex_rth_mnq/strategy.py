"""Dual-session handoff trend for MNQ on MyFundedFutures Rapid EOD.

Follow a pre-handoff trend only if it survives removing its largest favorable
five-minute step and the next half hour confirms it. Two observations per
sleeve are opportunities. MFFU permits one eval submission per sleeve each
day. Funded accounts can take another opportunity once flat.

Every quantity is a price difference in points or a count of signs, so adding a constant to all prices changes nothing.
"""
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from zoneinfo import ZoneInfo

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

from harness.data import BarGrid
from harness.instruments import InstrumentSpec

GLOBEX, RTH = 1, 2
SLEEVES = {GLOBEX: "GLOBEX_HANDOFF", RTH: "RTH_HANDOFF"}

# Minutes count from the 17:00 CT open, and the bar at minute m closes m minutes later.
GLOBEX_EXIT_M = 865                                     # 07:25 CT, before every 07:30 CT US release
RTH_EXIT_M = 1320                                       # 15:00 CT cash close, inside the 15:05 CT firm deadline
LOOKS = (                                               # sleeve, exchange clock of the handoff, timed exit
    (GLOBEX, "Asia/Hong_Kong", (9, 30), GLOBEX_EXIT_M),
    (GLOBEX, "Europe/London", (8, 0), GLOBEX_EXIT_M),
    (RTH, "America/Chicago", (8, 30), RTH_EXIT_M),
    (RTH, "Europe/London", (16, 30), RTH_EXIT_M),       # the European close hands the tape to US-only trading
)
LOOK_DELAY_M = 30                                       # let the first half hour of the new session trade
BUCKET_M = 5                                            # path steps, long enough to outweigh bid-ask bounce
RANGE_SESSIONS, RANGE_MIN_SESSIONS = 20, 10
MIN_WINDOW_FILL = 0.5                                   # a holding window needs half its bars to count as history
MIN_STOP_TICKS = 40

# A stricter continuity floor admits fewer signals. Larger fractions widen the stop.
PARAM_GRID = {
    "c00_s35": {"min_continuity": 0.0, "stop_frac": 0.35},
    "c00_s50": {"min_continuity": 0.0, "stop_frac": 0.50},
    "c05_s35": {"min_continuity": 0.5, "stop_frac": 0.35},
    "c05_s50": {"min_continuity": 0.5, "stop_frac": 0.50},
}
GRID_LAYOUT = [["c00_s35", "c00_s50"], ["c05_s35", "c05_s50"]]


@lru_cache(maxsize=None)
def look_minutes(date: str) -> tuple[int, ...]:
    """Decision minute of each look. Exchange clocks move with daylight saving time, so they differ by season."""
    day = datetime.fromisoformat(date)
    opened = (day - timedelta(days=1)).replace(hour=17, tzinfo=ZoneInfo("America/Chicago")).astimezone(timezone.utc)
    clocks = (day.replace(hour=h, minute=m, tzinfo=ZoneInfo(zone)) for _, zone, (h, m), _ in LOOKS)
    return tuple(int((clock.astimezone(timezone.utc) - opened).total_seconds()) // 60 + LOOK_DELAY_M
                 for clock in clocks)


def path_state(grid: BarGrid, looks: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Confirmed side and standardized sign imbalance before each regional handoff."""
    handoff = looks - LOOK_DELAY_M
    last = int(handoff.max())
    rows = np.arange(len(looks))[:, None]
    # Use the last traded close in each completed five-minute bucket. An
    # empty bucket invalidates this and subsequent paths from the 17:00 open.
    buckets = grid.C[:, 1:last + 1].reshape(len(looks), -1, BUCKET_M)
    valid = np.isfinite(buckets)
    last_idx = BUCKET_M - 1 - valid[:, :, ::-1].argmax(axis=2)
    closes = np.take_along_axis(buckets, last_idx[:, :, None], axis=2)[:, :, 0]
    closes[~valid.any(axis=2)] = np.nan
    steps = np.diff(closes, axis=1, prepend=grid.O[:, 1:2])
    # Every cumulative statistic is read at the handoff, before confirmation.
    idx = (rows, handoff // BUCKET_M - 1)
    balance = np.cumsum(np.sign(steps), axis=1)[idx]
    moves = np.cumsum(steps != 0, axis=1)[idx]
    largest_up = np.maximum.accumulate(steps, axis=1)[idx]
    largest_down = np.minimum.accumulate(steps, axis=1)[idx]
    anchor = grid.C[rows, handoff]
    decision = grid.C[rows, looks]
    prior = anchor - grid.O[:, 1:2]
    side = np.sign(prior)
    largest = np.where(side > 0, largest_up, -largest_down)
    confirmed = (np.isfinite(decision) & np.isfinite(anchor) &
                 (np.abs(prior) > largest) & (side * (decision - anchor) > 0))
    return np.where(confirmed, side, 0), side * balance / np.sqrt(np.maximum(moves, 1))


def typical_range(grid: BarGrid, first_m: np.ndarray, last_m: int) -> np.ndarray:
    """Median high-low range of the holding window over the last 20 earlier sessions that had one."""
    ranges = np.full(len(grid.days), np.nan)
    for first in np.unique(first_m):
        rows = np.flatnonzero((first_m == first) & (grid.session_end >= last_m))
        high, low = grid.H[rows, first:last_m + 1], grid.L[rows, first:last_m + 1]
        traded = np.isfinite(high) & np.isfinite(low)
        enough = traded.mean(axis=1) >= MIN_WINDOW_FILL
        spread = np.where(traded, high, -np.inf).max(axis=1) - np.where(traded, low, np.inf).min(axis=1)
        ranges[rows[enough]] = spread[enough]
    known = np.isfinite(ranges)
    history = ranges[known]
    medians = np.full(len(history) + 1, np.nan)         # medians[n] uses at most 20 of the first n valid windows
    for n in range(RANGE_MIN_SESSIONS, min(RANGE_SESSIONS, len(history) + 1)):
        medians[n] = np.median(history[:n])
    if len(history) >= RANGE_SESSIONS:
        medians[RANGE_SESSIONS:] = np.median(sliding_window_view(history, RANGE_SESSIONS), axis=1)
    return medians[np.cumsum(known) - known]            # windows strictly before each session


def generate_events(grid: BarGrid, instrument: InstrumentSpec, params: dict) -> np.ndarray:
    """Emit GENERIC_EVENT_COLUMNS. Zero native target leaves the eval target to v3."""
    if set(params) != {"min_continuity", "stop_frac"}:
        raise ValueError("Expected only min_continuity and stop_frac")
    min_continuity, stop_frac = float(params["min_continuity"]), float(params["stop_frac"])
    if not (0 <= min_continuity < np.inf and 0 < stop_frac < np.inf):
        raise ValueError("Expected finite min_continuity >= 0 and a finite positive stop_frac")
    looks = np.array([look_minutes(date) for date in grid.dates], dtype=np.int64).reshape(-1, len(LOOKS))
    if not len(looks):
        return np.empty((0, 7), dtype=np.int64)
    side, continuity = path_state(grid, looks)
    events = []
    for k, (sleeve, _, _, exit_m) in enumerate(LOOKS):
        dec_m = looks[:, k]
        typical = typical_range(grid, dec_m + 1, exit_m)
        ready = (grid.session_end >= exit_m) & np.isfinite(typical)
        day = np.flatnonzero(ready & (side[:, k] != 0) & (continuity[:, k] >= min_continuity))
        stop = np.maximum(MIN_STOP_TICKS, np.rint(stop_frac * typical[day] / instrument.tick_size))
        block = np.empty((len(day), 7), dtype=np.int64)
        block[:, 0], block[:, 1], block[:, 2] = day, dec_m[day], sleeve
        block[:, 3], block[:, 4], block[:, 5], block[:, 6] = side[day, k], stop, 0, exit_m
        events.append(block)
    events = np.concatenate(events)
    return events[np.lexsort((events[:, 1], events[:, 0]))]
