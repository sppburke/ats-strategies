"""Opening range breakout at the US cash open."""

import numpy as np

from harness.data import BarGrid
from harness.instruments import InstrumentSpec, load_calendar
from harness.optimizer import GENERIC_EVENT_COLUMNS


SLEEVES = {1: "ORB"}


def generate_orb_events(grid: BarGrid, instrument: InstrumentSpec, params: dict) -> np.ndarray:
    """Emit the first close outside each session's opening range.

    Minutes are one-based. The entry window includes entry_end_m and stops
    before the flatten minute. A missing high or low invalidates the range.
    """
    if "start_m" in params:
        start_m = int(params["start_m"])
    else:
        calendar = load_calendar(instrument.calendar_name)
        start_m = 931 if calendar.overnight_session else 1

    or_minutes = int(params.get("or_minutes", 15))
    first_m = start_m + or_minutes
    entry_end_m = int(params.get("entry_end_m", first_m + 60))
    exit_m = int(params.get("exit_m", first_m + 150))
    stop_mult = float(params.get("stop_mult", 1.0))
    target_mult = float(params.get("target_mult", 2.0))
    if start_m < 1 or or_minutes < 1 or exit_m < 0 or stop_mult < 0 or target_mult < 0:
        raise ValueError("ORB needs positive minutes and nonnegative bracket multipliers")

    tick = instrument.tick_size
    events = []
    for day, session_end in enumerate(grid.session_end):
        flatten = min(exit_m or session_end, session_end)
        if first_m >= flatten:
            continue
        high = grid.H[day, start_m:first_m].max()
        low = grid.L[day, start_m:first_m].min()
        if not (np.isfinite(high) and np.isfinite(low)):
            continue
        high_t, low_t = round(float(high) / tick), round(float(low) / tick)
        width_t = high_t - low_t
        if width_t <= 0:
            continue

        for m in range(first_m, min(entry_end_m + 1, flatten)):
            close = grid.C[day, m]
            if not np.isfinite(close):
                continue
            close_t = round(float(close) / tick)
            if low_t <= close_t <= high_t:
                continue
            side = 1 if close_t > high_t else -1
            stop = round(width_t * stop_mult)
            target = round(width_t * target_mult)
            events.append((day, m, 1, side, stop, target, flatten))
            break

    return np.asarray(events, dtype=np.int64).reshape(-1, len(GENERIC_EVENT_COLUMNS))
