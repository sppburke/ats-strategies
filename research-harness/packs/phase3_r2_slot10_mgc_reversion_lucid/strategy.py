"""MGC intraday overextension reversion with a tight, volatility-scaled stop.

Fade a stretched New York session once the push stalls. Every quantity is a difference of whole ticks
measured from the session's first open, so adding a constant to a back-adjusted feed changes nothing.
Decisions use closed bars only. Minute m closes m minutes after 17:00 CT.
"""
import numpy as np
from numba import njit

from harness.data import BarGrid
from harness.instruments import InstrumentSpec
from harness.optimizer import GENERIC_EVENT_COLUMNS

SLEEVES = {1: "MGC_REVERT"}

# Fixed before any real bar was seen. HYPOTHESIS.md gives the reason for each one.
FIRST_DEC_M, LAST_DEC_M = 885, 1135                     # 07:45 and 11:55 CT
WINDOW_FIRST, WINDOW_LAST = 886, 1230                   # range window, 07:45 to 13:30 CT
# The simulator raises when a scheduled exit bar is missing, and a causal rule cannot look ahead for one.
# Exits therefore use these slots only, and run_study.py lists them all in required_minutes.
EXIT_SLOTS = (1020, 1080, 1140, 1195)                   # 10:00, 11:00, 12:00, 12:55 CT (before a 13:00 FOMC)
MIN_HOLD_M = 60
RANGE_SESSIONS, MIN_RANGE_SESSIONS = 20, 10
BUCKET_M, NOISE_BUCKETS = 5, 6                          # noise unit: mean of the last six 5-minute ranges
EXTREME_LOOKBACK_M, STALL_MIN_M, STALL_MAX_M = 60, 5, 30
STOP_NOISE_MULT = 1.0
STOP_MIN_TICKS, STOP_MAX_TICKS = 14, 37                 # 10 to 4 micros on a fresh $150 risk budget; 38 gives 3
MAX_CLIP = 2.0                                          # skip when the cap would more than halve the scaled stop
MIN_TARGET_R = 1.5                                      # room to VWAP, in stops
COOLDOWN_M, MAX_SIGNALS = 30, 3


@njit(cache=True)
def _whole_ticks(x, tick):
    """Half ticks always round up. Round-half-even would depend on the parity of an added constant."""
    return np.int64(np.floor(x / tick + 0.5))


@njit(cache=True)
def _events(O, H, L, C, V, session_end, shortened, tick, stretch_min, target_r, slots):
    nd, width = C.shape
    out = np.empty((nd * MAX_SIGNALS, 7), dtype=np.int64)
    k = done = 0
    ranges = np.zeros(RANGE_SESSIONS, dtype=np.int64)   # completed full sessions, as a ring
    hi, lo, cl = np.zeros(width, np.int64), np.zeros(width, np.int64), np.zeros(width, np.int64)
    ok = np.zeros(width, np.bool_)
    for d in range(nd):
        if shortened[d]:
            continue                                    # holiday sessions neither trade nor set a range
        end = min(int(session_end[d]), WINDOW_LAST)
        history = min(done, RANGE_SESSIONS)
        scale = ranges[:history].sum() / history if history >= MIN_RANGE_SESSIONS else 0.0
        have_ref, ref = False, 0
        pv = vol = 0.0
        w_hi, w_lo, w_n = 0, 0, 0
        signals, next_m = 0, FIRST_DEC_M
        for m in range(1, end + 1):
            ok[m] = np.isfinite(O[d, m]) and np.isfinite(H[d, m]) and np.isfinite(L[d, m]) and np.isfinite(C[d, m])
            if not ok[m]:
                continue
            if not have_ref:
                ref, have_ref = _whole_ticks(O[d, m], tick), True
            hi[m], lo[m] = _whole_ticks(H[d, m], tick) - ref, _whole_ticks(L[d, m], tick) - ref
            cl[m] = _whole_ticks(C[d, m], tick) - ref
            v = V[d, m]
            if np.isfinite(v) and v > 0:
                pv += (hi[m] + lo[m] + cl[m]) * v
                vol += v
            if WINDOW_FIRST <= m <= WINDOW_LAST:
                w_hi = hi[m] if w_n == 0 else max(w_hi, hi[m])
                w_lo = lo[m] if w_n == 0 else min(w_lo, lo[m])
                w_n += 1
            if (m % BUCKET_M or m < next_m or m > LAST_DEC_M or signals >= MAX_SIGNALS
                    or scale <= 0 or vol <= 0):
                continue

            gap = cl[m] - pv / (3.0 * vol)              # signed distance from session VWAP, in ticks
            side = -1 if gap > 0 else 1
            room = abs(gap)
            if room < stretch_min * scale:
                continue

            total = last_range = 0
            full = True
            for b in range(NOISE_BUCKETS):
                b_hi = b_lo = n = 0
                for j in range(m - (b + 1) * BUCKET_M + 1, m - b * BUCKET_M + 1):
                    if ok[j]:
                        b_hi = hi[j] if n == 0 else max(b_hi, hi[j])
                        b_lo = lo[j] if n == 0 else min(b_lo, lo[j])
                        n += 1
                if n == 0:
                    full = False
                    break
                total += b_hi - b_lo
                if b == 0:
                    last_range = b_hi - b_lo
            if not full or total <= 0 or not ok[m - BUCKET_M]:
                continue
            noise = total / NOISE_BUCKETS

            # Exhaustion: the push set its extreme 5 to 30 minutes ago, volatility is not expanding and
            # the last five minutes closed back toward VWAP.
            best, best_m = 0, -1
            for j in range(m - EXTREME_LOOKBACK_M + 1, m + 1):
                if ok[j]:
                    reach = hi[j] if side < 0 else -lo[j]
                    if best_m < 0 or reach >= best:
                        best, best_m = reach, j
            if not STALL_MIN_M <= m - best_m <= STALL_MAX_M:
                continue
            if last_range > noise or side * (cl[m] - cl[m - BUCKET_M]) <= 0:
                continue

            wide = STOP_NOISE_MULT * noise
            if wide > MAX_CLIP * STOP_MAX_TICKS:
                continue
            stop = min(max(np.int64(np.floor(wide + 0.5)), STOP_MIN_TICKS), STOP_MAX_TICKS)
            if room < MIN_TARGET_R * stop:
                continue
            target = np.int64(np.floor(min(target_r * stop, room)))
            exit_m = 0
            for s in slots:
                if s - m >= MIN_HOLD_M:
                    exit_m = s
                    break
            if exit_m == 0:
                continue
            out[k] = d, m, 1, side, stop, target, exit_m
            k += 1
            signals += 1
            next_m = m + COOLDOWN_M
        if w_n and w_hi > w_lo:
            ranges[done % RANGE_SESSIONS] = w_hi - w_lo
            done += 1
    return out[:k]


def generate_events(grid: BarGrid, instrument: InstrumentSpec, params: dict) -> np.ndarray:
    """Counter-trend decisions as int64 rows in GENERIC_EVENT_COLUMNS order.

    stretch_min  distance from session VWAP, as a share of the 20-session mean window range
    target_r     profit target in stops, never beyond VWAP
    """
    stretch_min, target_r = float(params["stretch_min"]), float(params["target_r"])
    if not stretch_min > 0 or not target_r >= MIN_TARGET_R:
        raise ValueError(f"Expected stretch_min > 0 and target_r >= {MIN_TARGET_R}")
    events = _events(grid.O, grid.H, grid.L, grid.C, grid.V, np.asarray(grid.session_end, dtype=np.int64),
                     np.asarray(grid.is_shortened, dtype=np.bool_), float(instrument.tick_size),
                     stretch_min, target_r, np.array(EXIT_SLOTS, dtype=np.int64))
    return events.astype(np.int64).reshape(-1, len(GENERIC_EVENT_COLUMNS))
