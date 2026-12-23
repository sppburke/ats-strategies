"""Opening noise-band trend with a volatility-scaled holding time. Standalone MNQ, Phase-1 slot 02.

At 09:00, 09:30, 10:00, 10:30 and 11:00 CT, go with the move from the cash open if it is larger than half of what is
normal for that time of day. One number, the volatility state `rho`, is fixed at 08:30 CT and scales the whole bracket:

    rho   = sqrt(5-day mean cash range / its 120-day median  *  tonight's overnight range / its 120-day median)
    reach = rho * 120-day median cash range * sqrt(minutes left to 15:00 CT / 390)       the range still expected today
    stop  = reach / 4,  target = 4 stops = reach
    hold  = minutes left to 15:00 CT * min(1, rho ** horizon_eta)

`horizon_eta` is the only free parameter. 0 is the fixed clock. -1 shortens the hold on hot days (rho > 1) and +1 shortens
it on quiet days (rho < 1), by the same factor for a day twice as hot or half as hot as normal. The arms emit the same
entries, stops and targets. Only the exit minute differs.

Every price used is a difference inside one session, so adding a constant to a session's bars changes nothing. Minutes are
grid columns: bar closes counted from 17:00 CT.
"""
import numpy as np

from harness.data import BarGrid
from harness.instruments import InstrumentSpec
from harness.optimizer import GENERIC_EVENT_COLUMNS

MECHANISM_KEY = "mnq_open_noise_band_trend_vol_scaled_hold_v1"
STUDY_MODE = "standalone"
THRESHOLDS = {"delta_min": 1500.0, "max_ruin_prob": 0.10, "max_outlay": 4500.0}
SLEEVES = {1: "OPEN_NOISE_BAND_TREND"}

CONTROL = "fixed_clock"
PARAM_GRID = {
    "hot_days_shorter": {"horizon_eta": -1.0},
    "fixed_clock": {"horizon_eta": 0.0},
    "quiet_days_shorter": {"horizon_eta": 1.0},
}
GRID_LAYOUT = ["hot_days_shorter", "fixed_clock", "quiet_days_shorter"]     # rising horizon_eta

# Session clock
OVERNIGHT_FIRST_M = 121                 # 19:01 CT, past 00:00 UTC in both CST and CDT, so a UTC roll cannot split it
CASH_OPEN_M = 931                       # 08:31 CT. This bar's open is the cash open
CASH_CLOSE_M = 1320                     # 15:00 CT, the latest exit
CASH_MINUTES = 390
DECISION_M = (960, 990, 1020, 1050, 1080)

# Look-backs, in completed full sessions
BAND_SESSIONS, FAST_SESSIONS, NORM_SESSIONS = 14, 5, 120
MIN_CASH_BARS, MIN_OVERNIGHT_BARS = 300, 400

# Fixed multiples
BAND_MULT = 0.5
RHO_MIN, RHO_MAX = 0.5, 2.0             # so no hold is cut by more than half
STOP_FRAC, TARGET_R = 0.25, 4
STOP_TICKS_MIN = 40                     # 10 points


def _prior(values: np.ndarray, valid: np.ndarray, n: int, stat) -> np.ndarray:
    """`stat` over the n latest valid sessions strictly before each day, NaN until there are n."""
    out = np.full(len(valid), np.nan)
    kept = values[valid]
    if len(kept) >= n:
        rolled = stat(np.lib.stride_tricks.sliding_window_view(kept, n), axis=1)
        before = np.cumsum(valid) - valid
        ready = before >= n
        out[ready] = rolled[before[ready] - n]
    return out


def _last_close(C: np.ndarray, m: int) -> np.ndarray:
    """Latest close printed from the cash open through minute m."""
    closes = C[:, CASH_OPEN_M:m + 1]
    last = np.where(np.isfinite(closes), np.arange(closes.shape[1]), 0).max(axis=1)
    return closes[np.arange(len(closes)), last]


def session_state(grid: BarGrid) -> dict[str, np.ndarray]:
    """Per-day inputs known at 08:30 CT, plus the mask of completed sessions that later days may learn from."""
    overnight, cash = slice(OVERNIGHT_FIRST_M, CASH_OPEN_M), slice(CASH_OPEN_M, CASH_CLOSE_M + 1)
    overnight_ok = np.isfinite(grid.C[:, overnight]).sum(axis=1) >= MIN_OVERNIGHT_BARS
    cash_open = grid.O[:, CASH_OPEN_M]
    complete = (~grid.is_shortened & overnight_ok & np.isfinite(cash_open)
                & (np.isfinite(grid.C[:, cash]).sum(axis=1) >= MIN_CASH_BARS))

    # fmax and fmin skip missing minutes
    cash_range = np.fmax.reduce(grid.H[:, cash], axis=1) - np.fmin.reduce(grid.L[:, cash], axis=1)
    overnight_range = np.fmax.reduce(grid.H[:, overnight], axis=1) - np.fmin.reduce(grid.L[:, overnight], axis=1)
    fast = _prior(cash_range, complete, FAST_SESSIONS, np.mean)
    normal = _prior(cash_range, complete, NORM_SESSIONS, np.median)
    normal_overnight = _prior(overnight_range, complete, NORM_SESSIONS, np.median)
    with np.errstate(divide="ignore", invalid="ignore"):
        rho = np.clip(np.sqrt(fast / normal * (overnight_range / normal_overnight)), RHO_MIN, RHO_MAX)

    opens = grid.O[:, overnight]
    overnight_open = opens[np.arange(len(opens)), np.isfinite(opens).argmax(axis=1)]
    return {"complete": complete, "tradable": ~grid.is_shortened & overnight_ok, "cash_open": cash_open,
            "overnight_open": overnight_open, "rho": rho, "expected_range": rho * normal}


def generate_events(grid: BarGrid, instrument: InstrumentSpec, params: dict) -> np.ndarray:
    """int64 rows in GENERIC_EVENT_COLUMNS order, sorted by day and minute.

    Every decision minute that qualifies emits a row. The engine, like the live strategy, ignores rows that arrive while a
    position is open, so later rows matter only after an exit.
    """
    if instrument.symbol != "MNQ":
        raise ValueError("Phase 1 is locked to MNQ")
    eta = float(params["horizon_eta"])
    if not np.isfinite(eta):
        raise ValueError(f"horizon_eta must be finite, not {eta}")

    s = session_state(grid)
    hold_share = np.minimum(1.0, s["rho"] ** eta)
    # Against an overnight gap the band starts at the overnight open, so a gap has to be erased before it is traded.
    upper = np.maximum(s["cash_open"], s["overnight_open"])
    lower = np.minimum(s["cash_open"], s["overnight_open"])

    events = np.zeros((len(grid.days), len(DECISION_M), len(GENERIC_EVENT_COLUMNS)), dtype=np.int64)
    for k, m in enumerate(DECISION_M):
        close = grid.C[:, m]            # NaN without a bar at m: no callback, no decision
        band = BAND_MULT * _prior(np.abs(_last_close(grid.C, m) - s["cash_open"]), s["complete"], BAND_SESSIONS, np.mean)
        side = (close > upper + band).astype(np.int64) - (close < lower - band)
        d = np.flatnonzero((side != 0) & s["tradable"] & np.isfinite(s["expected_range"]))
        left = CASH_CLOSE_M - m
        stop = STOP_FRAC * s["expected_range"][d] * np.sqrt(left / CASH_MINUTES)
        stop_ticks = np.maximum(np.rint(stop / instrument.tick_size), STOP_TICKS_MIN).astype(np.int64)
        exit_m = m + np.floor(left * hold_share[d]).astype(np.int64)
        events[d, k] = np.column_stack([d, np.full_like(d, m), np.ones_like(d), side[d], stop_ticks,
                                        TARGET_R * stop_ticks, exit_m])
    return events[events[:, :, 1] > 0]
