"""Payout-1 buffer-build daily-cap lift on unmodified VORB + VBreak2 (policy-only composite study).

No new market signal. The tape is the incumbent's own. The only thing that changes is the funded account's
daily profit cap, and only while that account has zero approved payouts:

    cap(account) = f_day_cap_p1      if account.paid == 0     (the arm)
                   300.0             if account.paid >= 1     (unmodified v9)

`fleet_sim._funded_day` evaluates that switch at each session open, from the account's own payout count.
"""
from __future__ import annotations

from typing import Any

import numpy as np

from harness import lucid_bridge
from harness.data import BarGrid
from harness.instruments import InstrumentSpec
from harness.optimizer import GENERIC_EVENT_COLUMNS

PACK_ID = "phase1_r2_slot01_p1_cap_lift"
MECHANISM_KEY = "lucid_p1_buffer_build_payout_count_switched_day_cap_lift_v1"
STUDY_MODE = "composite"

# No sleeve is added, so the composite tape is exactly VORB (2) + VBreak2 (3).
SLEEVES: dict[int, str] = {}

# One monotone parameter. 0.0 is the engine's "off", an infinite cap, so it sits at the loose end of the axis.
PARAM_GRID: dict[str, dict[str, float]] = {
    "p1cap_0600": {"f_day_cap_p1": 600.0},
    "p1cap_0900": {"f_day_cap_p1": 900.0},
    "p1cap_1200": {"f_day_cap_p1": 1200.0},
    "p1cap_off": {"f_day_cap_p1": 0.0},
}
GRID_LAYOUT: list[str] = ["p1cap_0600", "p1cap_0900", "p1cap_1200", "p1cap_off"]

# Every other funded control stays at its v9 value. Plain JSON types only: this dict is hashed into the reservation.
FIXED: dict[str, Any] = {
    "reserves_5": [2000.0, 2000.0, 2000.0, 2000.0, 2000.0],
    "min_request": 500.0,
    "f_day_cap_repeat": 300.0,
    "f_risk1": 0.075,
    "f_risk2": 0.10,
}

ARM_POLICIES: dict[str, dict[str, Any]] = {
    arm: {
        "reserves_5": list(FIXED["reserves_5"]),
        "min_request": FIXED["min_request"],
        "f_day_cap_p1": params["f_day_cap_p1"],
        "f_day_cap_repeat": FIXED["f_day_cap_repeat"],
        "f_risk1": FIXED["f_risk1"],
        "f_risk2": FIXED["f_risk2"],
    }
    for arm, params in PARAM_GRID.items()
}

THRESHOLDS: dict[str, float] = {"delta_min": 500.0, "max_ruin_prob": 0.05, "max_outlay": 4500.0}

# Exactly what the host must pass as --params-json, so both sides hash the same policies.
RESERVATION_PARAMS: dict[str, Any] = lucid_bridge.build_policy_reservation_payload(
    PARAM_GRID, GRID_LAYOUT, STUDY_MODE, arm_policies=ARM_POLICIES, fixed=FIXED
)


def generate_events(grid: BarGrid, instrument: InstrumentSpec, params: dict) -> np.ndarray:
    """Policy-only: no generic events in any arm, so no bar is read and nothing can look ahead."""
    return np.empty((0, len(GENERIC_EVENT_COLUMNS)), dtype=np.int64)
