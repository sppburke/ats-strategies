"""Fade failed breakouts of the MES opening range.

The opening range is the high and low of the bars closing 08:31 to 08:45 CT. From 08:46 to 11:30, a side is armed once
price trades beyond its edge by `probe_frac` of the median opening-range width of the last `lookback` sessions. The
first close back inside the range within `fail_window_min` confirms the failure, and the engine enters against the
breakout at the next open. The stop sits just past the failed extreme, held between `stop_floor_ticks` and
`stop_cap_ticks`. The target is the middle of the range, or the stop distance if that is further.

Every price is a whole number of ticks from the session's own 08:30 open, so adding a constant to the feed changes
nothing, and no price is ever compared across sessions. Minutes count from 17:00 CT: 931 closes 08:31 and 1110 closes
11:30.
"""
import numpy as np
from numba import njit

from harness.data import BarGrid
from harness.instruments import InstrumentSpec
from harness.optimizer import GENERIC_EVENT_COLUMNS

SLEEVES = {1: "ORB_FADE"}
CASH_OPEN_M = 931

# Fixed before any real bar was scored. They sit in every arm so that the reservation hash covers them.
FIXED = {
    "or_minutes": 15,           # 08:31 to 08:45 CT
    "last_decision_m": 1110,    # 11:30 CT
    "fail_window_min": 30,      # a breakout that holds longer than this was accepted, not failed
    "max_hold_min": 60,
    "lookback": 20,             # sessions in the median opening-range width
    "min_probe_ticks": 4,
    "calm_ceiling": 2.0,        # no trade when today's range exceeds this many medians
    "stop_pad_ticks": 2,        # beyond the failed extreme
    "stop_floor_ticks": 10,
    "max_per_session": 4,       # signals, so a bad day is at most four stops
}
PARAM_GRID = {
    f"p{round(100 * probe)}_c{cap}": {**FIXED, "probe_frac": probe, "stop_cap_ticks": cap}
    for probe in (0.10, 0.20) for cap in (16, 24)
}
GRID_LAYOUT = [["p10_c16", "p10_c24"], ["p20_c16", "p20_c24"]]

LATEST_EXIT_M = FIXED["last_decision_m"] + FIXED["max_hold_min"]
# Independent data-quality screen in prop_bridge. Every possible entry and
# scheduled exit must exist. The signal itself only sees bars through m.
REQUIRED_MINUTES = tuple(range(CASH_OPEN_M, LATEST_EXIT_M + 1))
WARMUP_SESSIONS = FIXED["lookback"] + 5  # a few sessions may have no opening range


def generate_events(grid: BarGrid, instrument: InstrumentSpec, params: dict) -> np.ndarray:
    """One int64 row per confirmed failure, in GENERIC_EVENT_COLUMNS order."""
    p = params
    counts = ("or_minutes", "last_decision_m", "fail_window_min", "max_hold_min", "lookback",
              "min_probe_ticks", "stop_pad_ticks", "stop_floor_ticks", "stop_cap_ticks", "max_per_session")
    if not (all(isinstance(p[k], (int, np.integer)) and p[k] > 0 for k in counts)
            and np.isfinite(p["probe_frac"]) and p["probe_frac"] > 0
            and np.isfinite(p["calm_ceiling"]) and p["calm_ceiling"] > 0
            and 10 <= p["stop_floor_ticks"] <= p["stop_cap_ticks"] <= 24
            and CASH_OPEN_M + p["or_minutes"] <= p["last_decision_m"] <= 1110
            and p["last_decision_m"] + p["max_hold_min"] <= 1365):
        raise ValueError("Invalid opening-range fade parameters")
    rows = _scan(grid.O, grid.H, grid.L, grid.C, grid.session_end, instrument.tick_size, p["or_minutes"],
                 p["last_decision_m"], p["fail_window_min"], p["max_hold_min"], p["lookback"], p["min_probe_ticks"],
                 p["calm_ceiling"], p["stop_pad_ticks"], p["stop_floor_ticks"], p["stop_cap_ticks"],
                 p["max_per_session"], p["probe_frac"])
    return rows.reshape(-1, len(GENERIC_EVENT_COLUMNS))


@njit(cache=True)
def _scan(O, H, L, C, session_end, tick, or_minutes, last_decision_m, fail_window, max_hold,  # noqa: E741
          lookback, min_probe, calm_ceiling, stop_pad, stop_floor, stop_cap, max_per_session, probe_frac):
    out = np.empty((len(O) * max_per_session, 7), dtype=np.int64)
    n = 0
    widths = np.empty(lookback)                         # opening-range widths of earlier sessions, as a ring
    seen = 0
    or_last = CASH_OPEN_M + or_minutes - 1
    for d in range(len(O)):
        if session_end[d] <= or_last:
            continue
        anchor = O[d, CASH_OPEN_M]
        top, bottom = 0, 0
        if not np.isfinite(anchor):
            continue
        complete = True
        for m in range(CASH_OPEN_M, or_last + 1):
            if not (np.isfinite(O[d, m]) and np.isfinite(H[d, m]) and np.isfinite(L[d, m]) and np.isfinite(C[d, m])):
                complete = False
                break
            top = max(top, int(np.rint((H[d, m] - anchor) / tick)))
            bottom = min(bottom, int(np.rint((L[d, m] - anchor) / tick)))
        width = top - bottom
        if not complete or width <= 0:
            continue
        ready = seen >= lookback
        median = np.median(widths) if ready else 0.0
        widths[seen % lookback] = width                 # half-days still teach the scale, but never trade
        seen += 1
        if not ready or session_end[d] < last_decision_m + max_hold or width > calm_ceiling * median:
            continue

        probe = max(min_probe, int(np.ceil(probe_frac * median - 1e-9)))
        middle = (top + bottom) / 2
        high_ext, low_ext = top, bottom                 # furthest trade beyond each edge since the last close inside
        high_armed, low_armed = 0, 0                    # minute the probe threshold was reached, 0 while unarmed
        taken = 0
        for m in range(or_last + 1, last_decision_m + 1):
            if not (np.isfinite(O[d, m]) and np.isfinite(H[d, m]) and np.isfinite(L[d, m]) and np.isfinite(C[d, m])):
                break  # no inference across a gap in a probe or its first inside close
            close = int(np.rint((C[d, m] - anchor) / tick))
            high_ext = max(high_ext, int(np.rint((H[d, m] - anchor) / tick)))
            low_ext = min(low_ext, int(np.rint((L[d, m] - anchor) / tick)))
            if high_armed == 0 and high_ext - top >= probe:
                high_armed = m
            if low_armed == 0 and bottom - low_ext >= probe:
                low_armed = m
            if not bottom < close < top:
                continue

            failed_high = high_armed > 0 and m - high_armed <= fail_window
            failed_low = low_armed > 0 and m - low_armed <= fail_window
            side, extreme = (-1, high_ext) if failed_high else (1, low_ext)
            high_ext, low_ext, high_armed, low_armed = top, bottom, 0, 0
            if failed_high == failed_low:               # neither side failed, or both did and they cancel
                continue
            room = side * (middle - close)              # ticks left to the middle of the range
            if room <= 0:
                continue
            stop = min(max(side * (close - extreme) + stop_pad, stop_floor), stop_cap)
            out[n] = d, m, 1, side, stop, max(int(room), stop), m + max_hold
            n += 1
            taken += 1
            if taken == max_per_session:
                break
    return out[:n].copy()
