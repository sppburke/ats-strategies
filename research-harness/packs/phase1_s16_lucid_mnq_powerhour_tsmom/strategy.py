"""One MNQ time-series momentum decision per full session, after the 14:31 CT close."""

import numpy as np
import pack_env  # noqa: F401

from harness.data import BarGrid
from harness.instruments import InstrumentSpec
from harness.signals import CASH_FIRST_M, compute_yardstick


DEC_M = 1291
ENTRY_M = DEC_M + 1  # First eligible open, resolved by fleet_sim (skip missing bars).
EXIT_M = 1320  # 15:00 CT (16:00 ET) regular cash close — Gao-Han-Li-Zhou (2018) JFE last-half-hour exit, zero missing bars on both MNQ dev feeds.
SLEEVE = 1  # Remapped to 4 by the composite bridge.

PARAM_GRID = {
    "policy_only": {"enabled": False},
    "pm_z06": {"enabled": True, "threshold": 0.35, "stop_frac": 0.15, "target_r": 2.0},
    "pm_z10": {"enabled": True, "threshold": 0.55, "stop_frac": 0.15, "target_r": 2.5},
}


def generate_events(grid: BarGrid, instrument: InstrumentSpec, params: dict) -> np.ndarray:
    """Emit (day, dec_m, sleeve, side, stop_ticks, target_ticks, exit_m) in session order."""
    if instrument.symbol != "MNQ" or grid.symbol != "MNQ":
        raise ValueError("This sleeve requires MNQ")
    if not params["enabled"]:
        return np.empty((0, 7), dtype=np.int64)

    yard = compute_yardstick(grid)  # Median cash range of up to 20 prior sessions, min 10.
    move = grid.C[:, DEC_M] - grid.O[:, CASH_FIRST_M]
    eligible = (
        ~grid.is_shortened
        & (grid.session_end >= EXIT_M)
        & np.isfinite(yard)
        & (yard > 0)
        & np.isfinite(move)
        # Both incumbent flatten callbacks must be available by the decision.
        & np.isfinite(grid.O[:, DEC_M - 1])
        & np.isfinite(grid.O[:, DEC_M])
        & (np.abs(move) / np.where(yard > 0, yard, np.nan) >= params["threshold"])
    )
    days = np.flatnonzero(eligible)
    # Round each distance to nearest whole tick, with ties up. Size the target
    # from the actual stop so the two-tick floor applies to its risk basis too.
    stop = np.maximum(2, np.floor(yard[days] * params["stop_frac"] / instrument.tick_size + 0.5))
    target = np.floor(stop * params["target_r"] + 0.5)
    events = np.empty((len(days), 7), dtype=np.int64)
    events[:, 0], events[:, 1], events[:, 2] = days, DEC_M, SLEEVE
    events[:, 3], events[:, 4], events[:, 5] = np.sign(move[days]), stop, target
    events[:, 6] = EXIT_M
    return events
