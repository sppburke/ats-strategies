"""Time-bounded synthetic panel. All substitutions are scoped to generated inputs."""

import time
import tempfile
from pathlib import Path
from unittest.mock import patch
import numpy as np
import run_study as rs
from harness import lucid_bridge as bridge, stats
from synthetic import history, confirmation, ERAS, WARMUP
from fast_eval import eval_cache, synchronized
from fast_inc import incumbent
from reporting import write_report

WORLDS = ("base", *bridge.MANDATORY_STRESSES, "measured_1", "target_first")
PANEL = (
    [("Main", 73401 + i, 0.36) for i in range(7)]
    + [("Strong", 73408 + i, 0.48) for i in range(3)]
    + [("Null", 73411 + i, 0.0) for i in range(2)]
)
REFERENCE = stats.era_bootstrap_paths


def stratified(n, L, *, horizon, stride, B, seed, k):
    # Uniform random rotation of evenly spaced points on the full stride-21 grid.
    era = stats.circular_block_indices(n, L, n, B, seed)
    starts = np.arange(0, n, stride)
    shift = np.random.default_rng(seed + 10091 + n + L).integers(
        len(starts), size=(B, 1)
    )
    chosen = starts[(shift + np.arange(k) * len(starts) // k) % len(starts)]
    return era[
        np.arange(B)[:, None, None], (chosen[:, :, None] + np.arange(horizon)) % n
    ]


class Matrices:
    """Group synchronized lives, retaining exact bridge summaries and decision tests."""

    def __init__(self):
        self.ev = self.base = self.cache = None
        self.calls = self.checked = 0

    def __call__(self, years, A, eo, E, P, ev, p):
        if years.shape[2] != 252 or ev.whole_ticks or not np.all(ev.incumbent_flag):
            raise ValueError(
                "This synthetic shortcut requires the incumbent MNQ tape and 252 days"
            )
        if p.n_slots != 5 or not p.dual_book_payout_check or p.settlement_lag != 2:
            raise ValueError(
                "Expected five Lucid slots, dual-book checks and two-day settlement"
            )
        if not p.canary_gate and (p.stagger != 0 or p.rebuy_cooldown != 126):
            raise ValueError("Only synchronized cd126 candidates are supported")
        # In the incumbent-only branch of _walk_event the target-first flag
        # is gated on whole_ticks. Reuse after verifying identical pricing.
        key = (p.canary_gate, p.f_day_cap_p1, p.min_request)
        if not ev.stop_first:
            old, prev, arrays, rows = self.base
            if old is not years or not np.array_equal(P, prev):
                raise ValueError("Target-first tape differs from base")
            for a, b in zip(ev, arrays):
                if isinstance(a, np.ndarray):
                    if a is not b and not np.array_equal(a, b, equal_nan=True):
                        raise ValueError("Target-first evaluation differs from base")
            return rows[key]
        if self.ev is not ev or self.base[0] is not years:
            self.ev = ev
            self.cache = eval_cache(A, eo, E, ev)
            self.calls += 1
            if self.base is None or self.base[0] is not years:
                self.base = years, P, ev, {}
            print(
                "Matrix",
                self.calls,
                years.shape,
                round(time.monotonic() - START, 1),
                flush=True,
            )
        seq = years.reshape(-1, 252)
        fn = incumbent if p.canary_gate else synchronized
        out = fn(seq, A, eo, E, P, ev, p, self.cache)
        # Compare the same paired rows on the original contract at every cell.
        sample = seq[:: max(1, len(seq) // 12)]
        ref = bridge.simulate_fleet_batch(sample.copy(), A, eo, E, P, ev, p)[
            :, [0, 7, 10, 16]
        ]
        np.testing.assert_array_equal(out[:: max(1, len(seq) // 12)], ref)
        self.checked += len(sample)
        cash = out[:, 0].copy().reshape(years.shape[:2])
        row = stats.annual_outcomes(out[:, 0], out[:, 3], out[:, 2], 5000.0 - out[:, 1])
        row["mean_per_day"] = row["mean"] / 252
        if self.base[0] is years and self.base[1] is P:
            self.base[3][key] = (cash, row)
        return cash, row


def one(item, k):
    group, seed, trend = item
    if k not in (0, 3):
        raise ValueError("Choose full or three-start sampling")
    g = history(seed, trend)
    s = confirmation(g, seed)
    matrix = Matrices()

    def sample(*args, **kwargs):
        return stratified(*args, **kwargs, k=k)

    with (
        tempfile.TemporaryDirectory() as tmp,
        patch.object(bridge, "SCENARIOS", {w: bridge.SCENARIOS[w] for w in WORLDS}),
        patch.object(bridge, "_simulate_fleet_matrix", matrix),
        patch.object(stats, "era_bootstrap_paths", sample if k else REFERENCE),
    ):
        result = rs.run(g, s, ERAS, WARMUP, Path(tmp) / "trials.jsonl")
    return dict(
        group=group,
        seed=seed,
        trend=trend,
        starts_per_era=[k, k] if k else [43, 32],
        reference_paths_checked=matrix.checked,
        **result,
    )


START = time.monotonic()


def method(screen):
    text = """The 252-session outcome is whole-fleet bank cash after fees and tax. No trade earns $0.
This is a synthetic experiment on LucidPro $50K DLL_OFF with five slots. It uses the unchanged
FastEval50K v48 and FastFunded50K v9 events and no overlay. No market, holdout or live calibration
files enter the experiment. Gate D remains uncalibrated.

Each independent seed generates 180 warm-up and 900 + 668 scored weekday sessions.
The tick-rounded minute paths have random opening gaps, daily lognormal volatility, higher
cash-session variance, stochastic wicks and volume, and a common Gaussian direction per cash
session. Trend scales that direction in points per minute. The Main value 0.36 was calibrated
on incumbent pilot cash with these seeds, so its fit to the target is in-sample. Strong uses
0.48 and Null uses zero. The secondary feed applies synthetic quarterly price adjustments and
independent volume noise to the same underlying history. It tests feed sensitivity without
providing independent market confirmation.

FRICTION_VERSION = 4, B = 6,000, s = 13, α = 0.0005494505494505495, paired seed 20261222.
The bridge evaluates all four candidates against both baselines at blocks 21 and 63.
The main block has the eight requested scenarios and a secondary base check. The other
block tests primary base. The bridge tests a $500 minimum annual fleet gain, the worker
default. The $2,500 relative outlay allowance and $5,000 absolute ceiling apply to base.
The separate exact-zero veto covers every cell. At most two synchronized purchases of five
accounts each plus twelve $50 VPS bills cost $2,161 in base or $2,830 at the $223 list fee.
No candidate can exhaust its $5,000 wallet through these charges.

Full stride-21 int64 index matrices occupy 520,128,000 and 387,072,000 bytes.
At 939 and 675 sessions the bounds are 544,320,000 and 399,168,000 bytes, each below 1 GiB.
The synthetic adapter caches contiguous v48 evaluation prefixes and groups synchronous slots.
It uses the harness funded-day kernel and compares cash, low wallet, ruin and payouts with
the original simulator on a sample of paired paths per cell. For this incumbent-only tape,
the bridge's target-first switch is inactive in the legacy execution branch. The adapter
checks priced and evaluation arrays for identity before reusing base outcomes. The host
entry point uses the original bridge without these substitutions."""
    if screen:
        text += """

The time-limited screen uses all 6,000 circular era draws but samples three evenly spaced
starts after a uniform random rotation of each replicate's stride-21 grid. The starts are
paired across arms and scenarios. This approximation changes replicate uncertainty. The
separate full checks use the original harness bootstrap with every start. The 15-minute
budget precluded all 12 full checks. Only completed histories are reported."""
    return text


def main(screen=False):
    records = []
    audits = []
    # run_study sets an independent hard alarm. Save only completed histories.
    for item in PANEL:
        records.append(one(item, 3 if screen else 0))
        write_report(records, time.monotonic() - START, method(screen))
    if screen:
        for index in (0, 10, 7):
            audits.append(one(PANEL[index], 0))
            write_report(records, time.monotonic() - START, method(True), audits)
