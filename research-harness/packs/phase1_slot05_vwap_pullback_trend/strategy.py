"""RTH session-VWAP pullback continuation on MNQ, a composite sleeve for the LucidPro bridge.

Every input is a closed one-minute cash bar from 08:31 CT (m = 931) on. The only state is session VWAP, its
volume-weighted sigma, and that sigma's own history. In order:

  TREND     a close at least trend_z * max(sigma, sigma_ref) away from VWAP arms that side
  PULLBACK  a later close back inside VWAP + pull_z * sigma (mirrored for shorts)
  RESUME    the first close beyond the previous five bars' extreme decides, once per session

A close more than FAIL_Z * sigma through VWAP cancels the trend. The stop sits at that same level.
"""
import numpy as np
from numba import njit

from harness.data import BarGrid
from harness.instruments import InstrumentSpec

MECHANISM_KEY = "rth_session_vwap_sigma_pullback_continuation_v1"
STUDY_MODE = "composite"
SLEEVES = {1: "VWAP_PULLBACK"}
THRESHOLDS = {"delta_min": 1500.0, "max_ruin_prob": 0.10, "max_outlay": 4500.0}

# The two searched parameters. Raising trend_z can only remove signal days, raising pull_z can only add them.
PARAM_GRID = {
    "tz150_pz050": {"trend_z": 1.50, "pull_z": 0.50},
    "tz150_pz100": {"trend_z": 1.50, "pull_z": 1.00},
    "tz200_pz050": {"trend_z": 2.00, "pull_z": 0.50},
    "tz200_pz100": {"trend_z": 2.00, "pull_z": 1.00},
}
GRID_LAYOUT = [["tz150_pz050", "tz150_pz100"],          # rows: trend_z, columns: pull_z
               ["tz200_pz050", "tz200_pz100"]]

# Frozen before any real bar was read. design.md section 5 gives the reason for each; none may be tuned in Stage 2.
RTH_FIRST_M = 931                                       # bar closing 08:31 CT
ARM_FIRST_M = 960                                       # 09:00 CT: thirty cash bars behind the first sigma used
DECISION_FIRST_M, DECISION_LAST_M = 1050, 1230          # 10:30 to 13:30 CT
EXIT_M = 1290                                           # 14:30 CT, before the closed last-half-hour family begins
REF_SESSIONS, REF_MIN_SESSIONS = 20, 10
RESUME_BARS = 5
FAIL_Z = 0.25
STOP_MIN_TICKS, STOP_MAX_TICKS = 80, 400                # 20 to 100 points; VORB caps its risk at 100 too
TARGET_STOPS = 2                                        # target distance in stops, the incumbents' funded ratio


@njit(cache=True)
def session_vwap_sigma(H, L, C, V):
    """Cash-session VWAP of (H+L+C)/3 and its volume-weighted sigma, by day and minutes since RTH_FIRST_M.

    West's weighted recurrence, which stays accurate at index price levels. A minute without a bar carries the last
    value forward, as an unchanged NinjaTrader series would.
    """
    shape = (len(C), DECISION_LAST_M - RTH_FIRST_M + 1)
    vwap, sigma = np.full(shape, np.nan), np.full(shape, np.nan)
    for d in range(shape[0]):
        volume = mean = spread = 0.0
        for j in range(shape[1]):
            m = RTH_FIRST_M + j
            x, v = (H[d, m] + L[d, m] + C[d, m]) / 3.0, V[d, m]
            if np.isfinite(x) and np.isfinite(v) and v > 0:
                if volume == 0:
                    mean = x                            # exact: x * v / v can miss x, and a sigma of NaN would follow
                volume += v
                step = x - mean
                mean += step * v / volume
                spread += v * step * (x - mean)
            if volume > 0:
                vwap[d, j], sigma[d, j] = mean, np.sqrt(max(spread, 0.0) / volume)
    return vwap, sigma


@njit(cache=True)
def reference_sigma(sigma, shortened):
    """Median sigma at the same minute over the last 20 earlier full sessions, NaN until there are ten."""
    ref = np.full(sigma.shape, np.nan)
    ring = np.empty((REF_SESSIONS, sigma.shape[1]))
    seen = 0
    for d in range(len(sigma)):
        kept = min(seen, REF_SESSIONS)
        if kept >= REF_MIN_SESSIONS:
            for j in range(sigma.shape[1]):
                ref[d, j] = np.median(ring[:kept, j])
        if not shortened[d] and np.isfinite(sigma[d, 0]):   # anchored at 08:31, so carried to the end
            ring[seen % REF_SESSIONS] = sigma[d]
            seen += 1
    return ref


@njit(cache=True)
def _signals(O, H, L, C, vwap, sigma, ref, session_end, shortened, trend_z, pull_z, tick):
    out = np.empty((len(C), 7), dtype=np.int64)         # a session decides once at most
    k = 0
    highs, lows = np.empty(RESUME_BARS), np.empty(RESUME_BARS)
    for d in range(len(C)):
        if shortened[d] or session_end[d] < EXIT_M or not np.isfinite(vwap[d, 0]):
            continue                                    # half-day, or no 08:31 bar to anchor VWAP on
        side, bars, cash_open = 0, 0, 0.0
        pulled_back = False
        for m in range(RTH_FIRST_M, DECISION_LAST_M + 1):
            o, h, l, c = O[d, m], H[d, m], L[d, m], C[d, m]
            j = m - RTH_FIRST_M
            mean, sd, usual = vwap[d, j], sigma[d, j], ref[d, j]
            if not (np.isfinite(o) and np.isfinite(h) and np.isfinite(l) and np.isfinite(c) and np.isfinite(mean)):
                continue
            if bars == 0:
                cash_open = o
            away = c - mean

            if side != 0 and side * away < -FAIL_Z * sd:
                side, pulled_back = 0, False
            if side != 0 and bars >= RESUME_BARS and (c > highs.max() if side > 0 else c < lows.min()):
                # One resumption per pullback, spent here even when the clock or the filters refuse the trade.
                if (pulled_back and m >= DECISION_FIRST_M and side * away > 0
                        and side * (mean - cash_open) > 0):
                    stop = int(np.ceil((side * away + FAIL_Z * sd) / tick - 1e-9))
                    stop = min(max(stop, STOP_MIN_TICKS), STOP_MAX_TICKS)
                    row = out[k]
                    row[0], row[1], row[2], row[3] = d, m, 1, side
                    row[4], row[5], row[6] = stop, TARGET_STOPS * stop, EXIT_M
                    k += 1
                    break
                pulled_back = False
            if side != 0 and side * away <= pull_z * sd:
                pulled_back = True
            if m >= ARM_FIRST_M and usual > 0 and sd > 0 and abs(away) >= trend_z * max(sd, usual):
                side = 1 if away > 0 else -1            # usual is NaN, and never > 0, until the history exists

            highs[bars % RESUME_BARS], lows[bars % RESUME_BARS] = h, l
            bars += 1
    return out[:k]


def generate_events(grid: BarGrid, instrument: InstrumentSpec, params: dict) -> np.ndarray:
    """At most one decision per full session, as int64 rows in GENERIC_EVENT_COLUMNS order."""
    trend_z, pull_z = float(params["trend_z"]), float(params["pull_z"])
    if not 0 < pull_z < trend_z:
        raise ValueError("Expected 0 < pull_z < trend_z, or the trend bar would be its own pullback")
    shortened = np.asarray(grid.is_shortened, dtype=np.bool_)
    vwap, sigma = session_vwap_sigma(grid.H, grid.L, grid.C, grid.V)
    return _signals(grid.O, grid.H, grid.L, grid.C, vwap, sigma, reference_sigma(sigma, shortened),
                    grid.session_end, shortened, trend_z, pull_z, instrument.tick_size)
