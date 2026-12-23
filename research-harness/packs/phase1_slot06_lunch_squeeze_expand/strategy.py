"""NY-lunch volatility squeeze -> afternoon expansion breakout, a causal MNQ sleeve (Phase 1, slot 06).

One decision per session at most, everything on closed one-minute bars (`Calculate.OnBarClose`):

1. Morning range  M = high - low of the bars closing 08:31-10:30 CT  (m = 931..1050).
2. Lunch box      W = high - low of the bars closing 10:31-12:00 CT  (m = 1051..1140).
3. Squeeze        rank of W / M among the last `LOOKBACK` completed full sessions <= `squeeze_q`.
                  Ranking against its own history removes the deterministic intraday U-shape: lunch is always
                  quieter than the morning, and only an unusually quiet lunch counts.
4. Side           fixed at 12:00 CT: the sign of the session's move since the 17:00 CT open.
5. Trigger        first close in 12:01-13:45 CT (m = 1141..1245) beyond the box edge on that side, by at least
                  `BREAK_FRAC` and at most `CHASE_FRAC` box widths. A first close beyond the chase limit spends the
                  session: price jumped, so the entry would no longer be near the box that defines the risk.
6. Exits          hard stop `stop_frac` box widths inside the broken edge, no profit target, flat at 15:00 CT.

Prices become whole ticks before any comparison. No other instrument, no prior-day range, no VWAP, no 30-minute bar.
"""
from __future__ import annotations

import numpy as np
from numba import njit

from harness.data import BarGrid
from harness.instruments import InstrumentSpec
from harness.optimizer import GENERIC_EVENT_COLUMNS

MECHANISM_KEY = "mnq_lunch_range_squeeze_afternoon_expansion_v1"
STUDY_MODE = "composite"
SLEEVE_ID = 1
SLEEVES = {SLEEVE_ID: "LUNCH_SQUEEZE"}

# Fixed by design, never swept. Minutes are BarGrid columns: minutes after 17:00 CT of the bar's close.
MORNING_FIRST_M, MORNING_LAST_M = 931, 1050             # 08:31-10:30 CT, 120 bars
BOX_FIRST_M, BOX_LAST_M = 1051, 1140                    # 10:31-12:00 CT, 90 bars
TRIGGER_LAST_M = 1245                                   # 13:45 CT
EXIT_M = 1320                                           # 15:00 CT cash close, well inside the 15:45 CT (1365) limit
LOOKBACK = 60                                           # completed full sessions that define a normal W / M
MIN_BAR_FRAC = 0.90                                     # share of a window's bars that must exist
BREAK_FRAC, CHASE_FRAC = 0.05, 0.50                     # accepted penetration beyond the edge, in box widths
MIN_STOP_TICKS = 40                                     # 10 points: keeps a $3.30 round trip under a sixth of the risk

FIXED = {
    "morning_m": [MORNING_FIRST_M, MORNING_LAST_M], "box_m": [BOX_FIRST_M, BOX_LAST_M],
    "trigger_last_m": TRIGGER_LAST_M, "exit_m": EXIT_M, "lookback": LOOKBACK, "min_bar_frac": MIN_BAR_FRAC,
    "break_frac": BREAK_FRAC, "chase_frac": CHASE_FRAC, "min_stop_ticks": MIN_STOP_TICKS, "target_ticks": 0,
}

# Two monotonic parameters, four arms. Rows: a looser squeeze trades more often. Columns: a wider stop is hit less often.
PARAM_GRID = {
    "q35_s075": {"squeeze_q": 0.35, "stop_frac": 0.75},
    "q35_s100": {"squeeze_q": 0.35, "stop_frac": 1.00},
    "q50_s075": {"squeeze_q": 0.50, "stop_frac": 0.75},
    "q50_s100": {"squeeze_q": 0.50, "stop_frac": 1.00},
}
GRID_LAYOUT = [["q35_s075", "q35_s100"], ["q50_s075", "q50_s100"]]
THRESHOLDS = {"delta_min": 1500.0, "max_ruin_prob": 0.10, "max_outlay": 4500.0}

# The exact cell the host reserves in the Phase-1 registry (`--params-json`).
RESERVATION_PARAMS = {"param_grid": PARAM_GRID, "grid_layout": GRID_LAYOUT, "mode": STUDY_MODE, "fixed": FIXED}


@njit
def _window(H, L, C, d, first, last, tick):
    """High and low in ticks and the number of complete bars of one window."""
    high, low, bars = -1 << 60, 1 << 60, 0
    for m in range(first, last + 1):
        if np.isfinite(H[d, m]) and np.isfinite(L[d, m]) and np.isfinite(C[d, m]):
            high = max(high, int(np.floor(H[d, m] / tick + 0.5)))
            low = min(low, int(np.floor(L[d, m] / tick + 0.5)))
            bars += 1
    return high, low, bars


@njit
def _scan(O, H, L, C, session_end, shortened, tick, squeeze_q, stop_frac):
    out = np.empty((len(C), 7), dtype=np.int64)
    history = np.empty(LOOKBACK)                        # W / M of the last completed full sessions, as a ring
    seen = k = 0
    for d in range(len(C)):
        if shortened[d] or session_end[d] <= EXIT_M:    # known in advance from the exchange calendar
            continue
        mh, ml, mn = _window(H, L, C, d, MORNING_FIRST_M, MORNING_LAST_M, tick)
        bh, bl, bn = _window(H, L, C, d, BOX_FIRST_M, BOX_LAST_M, tick)
        if (mn < MIN_BAR_FRAC * (MORNING_LAST_M - MORNING_FIRST_M + 1)
                or bn < MIN_BAR_FRAC * (BOX_LAST_M - BOX_FIRST_M + 1)
                or mh <= ml or bh <= bl or not np.isfinite(C[d, BOX_LAST_M])):
            continue
        width = bh - bl
        ratio = width / (mh - ml)
        squeezed = False
        if seen >= LOOKBACK:
            below = 0
            for past in history:
                below += past <= ratio
            squeezed = below <= squeeze_q * LOOKBACK + 1e-9
        history[seen % LOOKBACK] = ratio                # joins the norm only for later sessions
        seen += 1
        if not squeezed:
            continue

        anchor = 0
        for m in range(1, MORNING_FIRST_M):             # the session's first open, so a contract roll cannot enter
            if np.isfinite(O[d, m]):
                anchor = int(np.floor(O[d, m] / tick + 0.5))
                break
        else:
            continue
        move = int(np.floor(C[d, BOX_LAST_M] / tick + 0.5)) - anchor
        if move == 0:
            continue
        side = 1 if move > 0 else -1
        edge = bh if side > 0 else bl
        for m in range(BOX_LAST_M + 1, TRIGGER_LAST_M + 1):
            if not np.isfinite(C[d, m]):
                continue
            beyond = side * (int(np.floor(C[d, m] / tick + 0.5)) - edge)
            if beyond < max(1.0, BREAK_FRAC * width):
                continue
            if beyond <= CHASE_FRAC * width:
                stop = max(MIN_STOP_TICKS, beyond + int(np.floor(stop_frac * width + 0.5)))
                out[k, 0], out[k, 1], out[k, 2], out[k, 3] = d, m, SLEEVE_ID, side
                out[k, 4], out[k, 5], out[k, 6] = stop, 0, EXIT_M
                k += 1
            break                                       # the first close beyond the edge settles the session
    return out[:k]


def generate_events(grid: BarGrid, instrument: InstrumentSpec, params: dict) -> np.ndarray:
    """At most one row per session: day, decision minute, sleeve, side, stop ticks, target ticks (0 = none), exit minute."""
    squeeze_q, stop_frac = float(params["squeeze_q"]), float(params["stop_frac"])
    if not (0 < squeeze_q <= 1 and stop_frac > 0):
        raise ValueError(f"squeeze_q must be in (0, 1] and stop_frac positive, got {squeeze_q} and {stop_frac}")
    events = _scan(grid.O, grid.H, grid.L, grid.C, grid.session_end, grid.is_shortened,
                   float(instrument.tick_size), squeeze_q, stop_frac)
    return events.reshape(-1, len(GENERIC_EVENT_COLUMNS))
