"""NIGHT_LONG: long MNQ from 23:00 to 03:00 CT after a losing US cash session, beside unmodified VORB + VBreak2.

Grid minute m is the bar that closes m minutes after 17:00 CT:

    931  closes 08:31 CT, the first cash bar (its open is the 08:30 price)
    1320 closes 15:00 CT, the last cash bar
    360  closes 23:00 CT, the decision. The engine fills at the open of the next bar
    600  closes 03:00 CT, the timed exit, 330 minutes before the 08:30 CT cash open

HYPOTHESIS.md holds the mechanism, the predictions and the limits. The grid's second axis, f_day_cap_p1, is a funded
policy: generate_events never reads it, and ARM_POLICIES hands it to the fleet simulator.
"""
import numpy as np

from harness.data import CASH_LAST_M, BarGrid
from harness.instruments import InstrumentSpec, load_calendar
from harness.lucid_bridge import UNMODIFIED_V9_RESERVES, build_policy_reservation_payload
from harness.optimizer import GENERIC_EVENT_COLUMNS
from harness.signals import CASH_FIRST_M, compute_yardstick

MECHANISM_KEY = "mnq_overnight_inventory_drift_down_day_p1_cap_composite_v1"
STUDY_MODE = "composite"
SLEEVES = {1: "NIGHT_LONG"}

# down_z: how far the prior cash session must fall, in trailing standard deviations. 0.0 takes every down day.
# f_day_cap_p1: day profit in dollars that stops new funded entries before the first payout. 0.0 switches it off.
PARAM_GRID = {
    "z000_cap900": {"down_z": 0.0, "f_day_cap_p1": 900.0},
    "z000_capoff": {"down_z": 0.0, "f_day_cap_p1": 0.0},
    "z050_cap900": {"down_z": 0.5, "f_day_cap_p1": 900.0},
    "z050_capoff": {"down_z": 0.5, "f_day_cap_p1": 0.0},
}
GRID_LAYOUT = [["z000_cap900", "z000_capoff"], ["z050_cap900", "z050_capoff"]]

FIXED = {
    "dec_m": 360,
    "exit_m": 600,
    "cash_first_m": CASH_FIRST_M,
    "cash_last_m": CASH_LAST_M,
    "std_sessions": 20,
    "stop_yardstick_frac": 0.30,                        # VORB's own share of the same 20-session median cash range
    "min_stop_ticks": 40,
    "target_ticks": 0,
}

ARM_POLICIES = {
    arm: {
        "reserves_5": UNMODIFIED_V9_RESERVES.tolist(),
        "f_day_cap_p1": params["f_day_cap_p1"],
        "f_day_cap_repeat": 300.0,
    }
    for arm, params in PARAM_GRID.items()
}
THRESHOLDS = {"delta_min": 1250.0, "max_ruin_prob": 0.08, "max_outlay": 4500.0}

RESERVATION_PARAMS = build_policy_reservation_payload(
    PARAM_GRID, GRID_LAYOUT, STUDY_MODE, arm_policies=ARM_POLICIES, fixed=FIXED)


def cash_changes(grid: BarGrid) -> np.ndarray:
    """Each session's 08:30-15:00 CT change in points, NaN for an early close or a missing first or last cash bar.

    Points, not percent: NinjaTrader's back-adjustment moves price levels but not differences inside a session, so both
    feeds give the same signal.
    """
    change = grid.C[:, FIXED["cash_last_m"]] - grid.O[:, FIXED["cash_first_m"]]
    return np.where(grid.session_end >= FIXED["cash_last_m"], change, np.nan)


def follows_prior_session(grid: BarGrid, instrument: InstrumentSpec) -> np.ndarray:
    """False where the exchange traded a session between two grid rows, because the loader dropped it as defective."""
    holidays = sorted(load_calendar(instrument.calendar_name).full_holidays)
    dates = np.asarray(grid.dates, dtype="datetime64[D]")
    return np.concatenate([[False], np.busday_count(dates[:-1], dates[1:], holidays=holidays) == 1])


def generate_events(grid: BarGrid, instrument: InstrumentSpec, params: dict) -> np.ndarray:
    """One long per session whose prior cash session fell by at least down_z trailing standard deviations.

    The deviation covers the 20 complete cash sessions before the prior one, so a selloff cannot inflate its own denominator.
    No bar after dec_m is read, not even to ask whether it exists.
    """
    down_z = float(params["down_z"])
    dec_m, exit_m, lookback = FIXED["dec_m"], FIXED["exit_m"], FIXED["std_sessions"]
    change = cash_changes(grid)
    complete = np.flatnonzero(np.isfinite(change))
    adjacent = follows_prior_session(grid, instrument)
    yardstick = compute_yardstick(grid)                 # median cash range of up to 20 sessions before each day

    events = []
    for d in np.flatnonzero(adjacent):
        prior = d - 1
        history = complete[complete < prior][-lookback:]
        if (len(history) < lookback or not change[prior] < 0 or not yardstick[d] > 0
                or grid.session_end[d] < exit_m or not np.isfinite(grid.C[d, dec_m])):
            continue
        sigma = change[history].std(ddof=1)
        if not sigma > 0 or change[prior] > -down_z * sigma:
            continue
        stop = int(np.floor(FIXED["stop_yardstick_frac"] * yardstick[d] / instrument.tick_size + 1e-9))
        events.append((d, dec_m, 1, 1, max(FIXED["min_stop_ticks"], stop), FIXED["target_ticks"], exit_m))
    return np.asarray(events, dtype=np.int64).reshape(-1, len(GENERIC_EVENT_COLUMNS))
