"""Leverage-effect volatility-regime asymmetric participation on MNQ (Phase-1 slot 04).

State   Percentile of 5-session realized variance among its previous 252 values. Sessions before `d` only.
Night   Long 23:00 to 03:00 CT, only after a down US cash session (the dealer-inventory premium).
Calm    Long 09:00 to 15:00 CT. No opening-hour trade.
Turbulent   Short 08:00 to 09:00 CT, then flat for the rest of the cash session, where whipsaws do the damage.
Risk    Stop = stop_frac x the 14-session median cash range, clipped to 25..100 points. A stop wider than 37.5 points
        is followed by a 37.5-point row for the same decision. The account ledgers reach that row only when one micro
        no longer fits the wider stop, so a drawn-down funded account keeps trading smaller instead of going dormant.

Sides and stops come from finished sessions. Entries follow the clock: there is no breakout, band, VWAP or momentum
trigger. `m` is the BarGrid column, minutes after 17:00 CT of the bar's close, and every decision is made on a close.
"""
import numpy as np
from numba import njit

MECHANISM_KEY = "leverage_effect_rv_regime_scheduled_asymmetric_participation_v1"
STUDY_MODE = "standalone"
SLEEVES = {1: "NIGHT_LONG", 2: "CALM_DAY_LONG", 3: "TURBULENT_OPEN_SHORT"}

# Two monotonic parameters, two values each. Rows of the layout raise the quantile, columns widen the stop.
PARAM_GRID = {
    "q67_k20": {"turb_quantile": 0.67, "stop_frac": 0.20},
    "q67_k30": {"turb_quantile": 0.67, "stop_frac": 0.30},
    "q80_k20": {"turb_quantile": 0.80, "stop_frac": 0.20},
    "q80_k30": {"turb_quantile": 0.80, "stop_frac": 0.30},
}
GRID_LAYOUT = [["q67_k20", "q67_k30"],
               ["q80_k20", "q80_k30"]]
THRESHOLDS = {"delta_min": 1500.0, "max_ruin_prob": 0.10, "max_outlay": 4500.0}

# Fixed by the literature or by account arithmetic, never searched. design.md section 4 gives each source.
RV_SESSIONS, RV_LOOKBACK, RV_BAR = 5, 252, 5            # 5-minute returns, 5-session mean, one-year reference window
RANGE_SESSIONS = 14                                     # full sessions behind the median cash range
NIGHT_M, NIGHT_EXIT_M = 360, 600                        # 23:00 to 03:00 CT, the 00:00-04:00 ET hours
OPEN_M, OPEN_EXIT_M = 900, 960                          # 08:00 to 09:00 CT, the 09:00-10:00 ET hour
DAY_M, DAY_EXIT_M = 960, 1320                           # 09:00 to 15:00 CT
GRACE = 15                                              # minutes a scheduled entry waits for a bar that prints
CASH_FIRST_M, CASH_LAST_M = 931, 1320                   # bars closing 08:31 and 15:00 CT
MIN_STOP, MAX_STOP, FALLBACK_STOP = 100, 400, 150       # ticks: 25, 100 and 37.5 points


@njit(cache=True)
def _session_stats(O, H, L, C, d):
    """(bars, realized variance, cash range, cash close minus cash open) of one finished session."""
    bars = 0
    rv = last = prev = 0.0
    high, low, first = -np.inf, np.inf, np.nan
    body = np.nan
    for m in range(1, C.shape[1]):
        if np.isfinite(C[d, m]):
            bars += 1
            last = C[d, m]
            if CASH_FIRST_M <= m <= CASH_LAST_M:
                high, low = max(high, H[d, m]), min(low, L[d, m])
                if np.isnan(first):
                    first = O[d, m]
                body = last - first
        if m % RV_BAR == 0 and last > 0:
            if prev > 0:
                rv += np.log(last / prev) ** 2
            prev = last
    return bars, rv, high - low, body


@njit(cache=True)
def _enter(out, n, C, d, first_m, exit_m, sleeve, side, stop):
    """Decide on the first bar that prints at or just after `first_m`. A wide stop also gets a fallback row."""
    for m in range(first_m, first_m + GRACE + 1):
        if np.isfinite(C[d, m]):
            out[n] = np.array([d, m, sleeve, side, stop, 0, exit_m])
            if stop > FALLBACK_STOP:
                out[n + 1] = np.array([d, m, sleeve, side, FALLBACK_STOP, 0, exit_m])
                return n + 2
            return n + 1
    return n


@njit(cache=True)
def _events(O, H, L, C, shortened, turb_quantile, stop_frac, tick):
    nd = len(shortened)
    out = np.empty((4 * nd, 7), dtype=np.int64)         # at most two decisions a session, two rows each
    rv, state, cash = np.empty(nd), np.empty(nd), np.empty(nd)      # variance, its 5-session mean, cash range
    n = done = 0                                        # rows written, complete sessions finished before `d`
    prior_body = np.nan
    for d in range(nd):
        if done >= RV_SESSIONS + RV_LOOKBACK and not shortened[d]:
            now, back = state[done - 1], state[done - 1 - RV_LOOKBACK:done - 1]
            turbulent = (back < now).mean() >= turb_quantile
            width = stop_frac * np.median(cash[done - RANGE_SESSIONS:done]) / tick
            stop = int(min(max(width, MIN_STOP), MAX_STOP))
            if prior_body < 0:
                n = _enter(out, n, C, d, NIGHT_M, NIGHT_EXIT_M, 1, 1, stop)
            if turbulent:
                n = _enter(out, n, C, d, OPEN_M, OPEN_EXIT_M, 3, -1, stop)
            else:
                n = _enter(out, n, C, d, DAY_M, DAY_EXIT_M, 2, 1, stop)

        # The session is over: only later sessions see anything below.
        bars, variance, cash_range, body = _session_stats(O, H, L, C, d)
        if np.isfinite(body):
            prior_body = body
        if not shortened[d] and bars >= 690 and cash_range > 0:
            rv[done], cash[done] = variance, cash_range
            done += 1
            if done >= RV_SESSIONS:
                state[done - 1] = rv[done - RV_SESSIONS:done].mean()
    return out[:n]


def generate_events(grid, instrument, params) -> np.ndarray:
    """(N, 7) int64 rows: day_idx, decision_m, sleeve_id, side, stop_ticks, target_ticks, exit_m."""
    quantile, frac = float(params["turb_quantile"]), float(params["stop_frac"])
    if not (0 < quantile < 1 and 0 < frac <= 1):
        raise ValueError("turb_quantile must be in (0, 1) and stop_frac in (0, 1]")
    return _events(grid.O, grid.H, grid.L, grid.C, np.asarray(grid.is_shortened, dtype=np.bool_),
                   quantile, frac, float(instrument.tick_size))
