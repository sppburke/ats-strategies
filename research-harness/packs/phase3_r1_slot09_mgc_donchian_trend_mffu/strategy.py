"""Trade the first close outside the frozen pre-London and pre-COMEX gold ranges.

Compare prices by their distance in ticks. The engine fills at the next available open and
applies the Tier-1 calendar to funded trades independently of the evaluation.
"""

from datetime import datetime
from functools import lru_cache
from zoneinfo import ZoneInfo

import numpy as np

from harness.data import BarGrid
from harness.instruments import InstrumentSpec
from harness.optimizer import GENERIC_EVENT_COLUMNS


SLEEVES = {1: "LONDON", 2: "COMEX"}
PARAMS = ("channel_sessions", "stop_pct")

# Bar-close minutes after 17:00 Chicago.
LONDON_LAST_M = 860         # 07:20 CT
COMEX_HANDOFF_M = 875       # 07:35 CT, include the first five minutes after 07:30 data
COMEX_LAST_M = 1110         # 11:30 CT
SAFETY_FLAT_M = 1325        # 15:05, the firm's flat time

SCALE_SESSIONS = 20         # sessions in the volatility scale, which is therefore undefined for the first 20
MIN_STOP_TICKS = 20
MIN_COVERAGE = 0.5          # a channel needs a bar in at least half of today's minutes before the handoff

_LONDON, _CHICAGO = ZoneInfo("Europe/London"), ZoneInfo("America/Chicago")


@lru_cache(maxsize=None)
def london_open_minute(date: str) -> int:
    """08:00 in London as minutes after 17:00 in Chicago: 540, or 600 while only one side is on summer time."""
    opening = datetime.fromisoformat(date).replace(hour=8, tzinfo=_LONDON).astimezone(_CHICAGO)
    return opening.hour * 60 + opening.minute + 420


def stop_ticks(ranges: np.ndarray, stop_pct: int) -> int:
    """stop_pct percent of the median range, rounded half up in integers, and never below MIN_STOP_TICKS."""
    ordered = np.sort(ranges).astype(np.int64)
    twice_median = int(ordered[(len(ordered) - 1) // 2] + ordered[len(ordered) // 2])
    return max(MIN_STOP_TICKS, (stop_pct * twice_median + 100) // 200)


def generate_events(grid: BarGrid, instrument: InstrumentSpec, params: dict) -> np.ndarray:
    """At most one London and one COMEX decision per session, in GENERIC_EVENT_COLUMNS order."""
    if set(params) != set(PARAMS):
        raise ValueError(f"Expected exactly {PARAMS}")
    memory, stop_pct = params["channel_sessions"], params["stop_pct"]
    if type(memory) is not int or type(stop_pct) is not int or memory < 0 or not 0 < stop_pct <= 100:
        raise ValueError("channel_sessions must be an integer >= 0 and stop_pct an integer in 1..100")

    tick = instrument.tick_size
    valid = np.isfinite(grid.H) & np.isfinite(grid.L)
    valid[:, 0] = False
    valid &= np.arange(valid.shape[1]) <= grid.session_end[:, None]
    # Full-session extrema enter only through slices ending strictly before day.
    # Empty rows are possible when the causality suite truncates the future.
    day_high = np.max(grid.H, axis=1, where=valid, initial=-np.inf)
    day_low = np.min(grid.L, axis=1, where=valid, initial=np.inf)
    ranges = np.rint((day_high - day_low) / tick)

    events = []
    for day in range(max(SCALE_SESSIONS, memory), len(grid.dates)):
        recent = ranges[day - SCALE_SESSIONS:day]
        if not (np.isfinite(recent) & (recent > 0)).all():
            continue
        stop = stop_ticks(recent, stop_pct)
        exit_m = min(SAFETY_FLAT_M, int(grid.session_end[day]))
        old_high = day_high[day - memory:day].max(initial=-np.inf)
        old_low = day_low[day - memory:day].min(initial=np.inf)

        for sleeve, handoff, last in ((1, london_open_minute(grid.dates[day]), LONDON_LAST_M),
                                      (2, COMEX_HANDOFF_M, COMEX_LAST_M)):
            last = min(last, exit_m - 1)
            prefix = slice(1, handoff + 1)
            observed = valid[day, prefix]
            if last <= handoff or observed.mean() < MIN_COVERAGE:
                continue
            top = max(old_high, grid.H[day, prefix][observed].max())
            bottom = min(old_low, grid.L[day, prefix][observed].min())
            window = grid.C[day, handoff + 1:last + 1]
            above = np.rint((window - top) / tick) >= 1
            below = np.rint((bottom - window) / tick) >= 1
            broken = np.flatnonzero(np.isfinite(window) & (above | below))
            if len(broken):
                m = handoff + 1 + int(broken[0])
                side = 1 if above[broken[0]] else -1
                events.append((day, m, sleeve, side, stop, 0, exit_m))

    return np.asarray(events, dtype=np.int64).reshape(-1, len(GENERIC_EVENT_COLUMNS))
