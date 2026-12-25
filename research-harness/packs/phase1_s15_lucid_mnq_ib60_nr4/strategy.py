"""MNQ initial-balance breakouts between incumbent decision windows."""

import os
import tempfile

import numpy as np

# Numba reads this at import. The design worker can mount its usual cache read-only.
if not os.access(os.environ.get("NUMBA_CACHE_DIR", ""), os.W_OK | os.X_OK):
    os.environ["NUMBA_CACHE_DIR"] = tempfile.mkdtemp(prefix="ib60-numba-", dir="/tmp")

from harness.data import BarGrid
from harness.instruments import InstrumentSpec
from harness.optimizer import GENERIC_EVENT_COLUMNS
from harness.signals import compute_vorb_signals


SLEEVES = {1: "IB60"}
PARAM_GRID = {
    "policy_only": {"nr": 0},
    "q40": {"nr": 1},
    "nr4": {"nr": 4},
    "nr7": {"nr": 7},
}
GRID_LAYOUT = list(PARAM_GRID)
ARM_POLICIES = {
    arm: dict(
        canary_gate=False, stagger=0, rebuy_cooldown=126, stop_after_fails=3,
        f_day_cap_p1=1500.0, f_day_cap_repeat=950.0, min_request=2000.0,
        f_risk1=0.075, f_risk2=0.125, reserves_5=[2000, 2000, 2000, 2000, 0],
    )
    for arm in PARAM_GRID
}

IB = slice(931, 991)  # closes 08:31 through 09:30 CT
# First decision, last decision (inclusive), scheduled exit. Leave room for
# quarter-hour VORB decisions and delayed entries, then exit before VBreak2.
WINDOWS = ((993, 1001, 1004), (1008, 1016, 1019), (1023, 1031, 1034), (1038, 1095, 1105))


def generate_events(grid: BarGrid, instrument: InstrumentSpec, params: dict) -> np.ndarray:
    """Emit the first volume-confirmed eligible close per session, in whole ticks."""
    if grid.symbol != "MNQ" or instrument.symbol != "MNQ" or instrument.tick_size != 0.25:
        raise ValueError("IB60 requires MNQ bars and the MNQ tick size")
    if params not in PARAM_GRID.values():
        raise ValueError("Unknown IB60 arm")
    nr = params["nr"]
    empty = np.empty((0, len(GENERIC_EVENT_COLUMNS)), dtype=np.int64)
    if nr == 0:
        return empty

    tick = instrument.tick_size
    bars = (grid.O, grid.H, grid.L, grid.C, grid.V)
    valid = ~grid.is_shortened & (grid.session_end >= IB.stop - 1)
    for field in bars:
        valid &= np.isfinite(field[:, IB]).all(axis=1)
    high = grid.H[:, IB].max(axis=1)
    low = grid.L[:, IB].min(axis=1)
    width = np.rint((high - low) / tick)
    days = np.flatnonzero(valid & (width > 0))
    if len(days) <= 20:
        return empty

    # Each row ends at the current IB. Rank only the 20 preceding complete
    # ranges. Ties pass the eighth order statistic but fail the strict NR test.
    ranges = np.lib.stride_tricks.sliding_window_view(width[days], 21)
    prior, today = ranges[:, :-1], ranges[:, -1]
    eligible = today <= np.partition(prior, 7, axis=1)[:, 7]
    if nr > 1:
        eligible &= today < prior[:, -(nr - 1):].min(axis=1)
    days = days[20:][eligible]
    if not len(days):
        return empty

    # Include skipped minutes in the gap check. A missing bar invalidates only
    # that close and all later decisions in its session.
    minutes = np.arange(IB.stop, WINDOWS[-1][1] + 1)
    exits = np.zeros_like(minutes)
    for first, last, deadline in WINDOWS:
        exits[(minutes >= first) & (minutes <= last)] = deadline
    scan = np.ix_(days, minutes)
    complete = np.ones((len(days), len(minutes)), dtype=bool)
    for field in bars:
        complete &= np.isfinite(field[scan])
    possible = np.logical_and.accumulate(complete, axis=1)
    possible &= (exits > 0) & (exits <= grid.session_end[days, None])

    # The incumbent emits at most one VORB per day. Only a decision already
    # known by this close can veto it, including one in a skipped minute.
    vorb = compute_vorb_signals(grid)
    first_vorb = np.full(len(grid.days), np.inf)
    first_vorb[vorb[:, 0].astype(np.int64)] = vorb[:, 1]
    possible &= minutes < first_vorb[days, None]
    possible &= grid.V[scan] >= np.median(grid.V[days, IB], axis=1)[:, None]
    up = grid.C[scan] >= high[days, None] + tick
    down = grid.C[scan] <= low[days, None] - tick
    possible &= up | down

    rows = np.flatnonzero(possible.any(axis=1))
    cols = possible[rows].argmax(axis=1)
    traded = days[rows]
    side = np.where(up[rows, cols], 1, -1)
    stop = np.clip(np.ceil(width[traded] / 4), 2, 160).astype(np.int64)
    return np.column_stack((traded, minutes[cols], np.ones_like(traded), side,
                            stop, 2 * stop, exits[cols])).astype(np.int64, copy=False)
