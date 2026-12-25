"""Synthetic MNQ checks. The bridge smoke test uses a disposable ledger only."""
from pathlib import Path
import tempfile
import unittest

import numpy as np

# Import the pack first to initialize the worker's Numba cache.
from strategy import ARM_POLICIES, GRID_LAYOUT, PARAM_GRID, generate_events
from harness.data import BarGrid, LAST_M
from harness.instruments import load_instrument
from harness.lucid_bridge import (
    SCENARIOS, assert_truncated_future_causal, build_phase1_tape, price_phase1_tape,
    run_phase1_lucid_study, verify_causality_suite,
)
from harness.optimizer import assert_causal_strategy
from harness.signals import compute_vorb_signals, compute_yardstick


MNQ = load_instrument("MNQ")


def grid_with_breakout(day=20, minute=993, side=1, width=32, extra=0):
    """Earlier IBs span 40 ticks. The decision closes one tick outside today's IB."""
    n = day + extra + 1
    dates = np.busday_offset("2021-01-04", np.arange(n))
    bars = np.full((5, n, LAST_M + 1), 100.0)
    bars[:, :, 0] = np.nan
    grid = BarGrid(dates.astype(np.int64), dates.astype(str).tolist(), *bars,
                   ref=np.ones(n, dtype=np.int64), session_end=np.full(n, LAST_M),
                   is_shortened=np.zeros(n, dtype=bool))
    grid.H[:, 931:991] = 105
    grid.L[:, 931:991] = 95
    low = 100 - (width // 2) * 0.25
    high = low + width * 0.25
    grid.H[day, 931:991] = high
    grid.L[day, 931:991] = low
    price = high + 0.25 if side == 1 else low - 0.25
    grid.C[day, minute] = price
    grid.H[day, minute] = max(100, price)
    grid.L[day, minute] = min(100, price)
    return grid


def shorten(grid, day):
    grid.session_end[day] = 1140
    grid.is_shortened[day] = True
    for field in (grid.O, grid.H, grid.L, grid.C, grid.V):
        field[day, 1141:] = np.nan


def events(grid, arm="nr4"):
    return generate_events(grid, MNQ, PARAM_GRID[arm])


class TestSignal(unittest.TestCase):
    def test_history_and_half_day(self):
        self.assertEqual(events(grid_with_breakout(day=19)).shape, (0, 7))
        grid = grid_with_breakout()
        shorten(grid, 20)
        # The breakout and the scheduled exit would both fit, but a half-day is ineligible.
        self.assertEqual(events(grid).shape, (0, 7))
        grid = grid_with_breakout(day=22)
        shorten(grid, 21)
        grid.V[20, 990] = np.nan
        self.assertEqual(events(grid)[0, 0], 22)
        grid.C[0, 931] = np.nan
        self.assertEqual(len(events(grid)), 0)

    def test_rank_and_strict_narrowest(self):
        grid = grid_with_breakout()
        # Seven 28-tick observations, one 32-tick observation, twelve at 40.
        grid.H[:7, 931:991] = 102
        grid.H[7, 931:991] = 103
        self.assertEqual(len(events(grid, "policy_only")), 0)
        self.assertEqual(len(events(grid, "nr7")), 1)
        grid.H[7, 931:991] = 102.75  # Eighth smallest is now 31.
        self.assertEqual(len(events(grid, "q40")), 0)
        grid = grid_with_breakout()
        grid.H[14, 931:991] = 103  # Tie six sessions back.
        self.assertEqual(len(events(grid, "nr7")), 0)
        self.assertEqual(len(events(grid, "nr4")), 1)
        grid.H[17, 931:991] = 103  # Tie three sessions back.
        self.assertEqual(len(events(grid, "nr4")), 0)
        self.assertEqual(len(events(grid, "q40")), 1)

    def test_risk_floor_ceiling_round_up(self):
        for width, stop in ((4, 2), (33, 9), (644, 160)):
            with self.subTest(width=width):
                grid = grid_with_breakout(width=width)
                grid.H[:20, 931:991] = 260
                np.testing.assert_array_equal(events(grid), [[20, 993, 1, 1, stop, 2 * stop, 1004]])

    def test_missing_bars_end_scan(self):
        for name in "OHLCV":
            for minute in (931, 990, 991, 1002, 1008):
                with self.subTest(name=name, minute=minute):
                    grid = grid_with_breakout(minute=1008)
                    getattr(grid, name)[20, minute] = np.nan
                    self.assertEqual(len(events(grid)), 0)

    def test_first_close_with_volume(self):
        grid = grid_with_breakout(minute=997, side=-1)
        grid.H[20, 993:996] = 105
        grid.C[20, 993] = 104  # Exact edge is insufficient.
        grid.C[20, 994] = 104.25
        grid.V[20, 994] = 99
        grid.C[20, 995] = 104.25
        grid.V[20, 931:961] = 99
        grid.V[20, 961:991] = 101
        np.testing.assert_array_equal(events(grid), [[20, 995, 1, 1, 8, 16, 1004]])

    def test_incumbent_windows(self):
        for lo, hi, exit_m in ((993, 1001, 1004), (1008, 1016, 1019),
                               (1023, 1031, 1034), (1038, 1095, 1105)):
            for m in (lo, hi):
                with self.subTest(m=m):
                    np.testing.assert_array_equal(events(grid_with_breakout(minute=m)),
                                                  [[20, m, 1, 1, 8, 16, exit_m]])
        for m in (991, 992, 1002, 1005, 1007, 1017, 1020, 1022, 1032, 1035, 1037, 1096):
            with self.subTest(m=m):
                self.assertEqual(len(events(grid_with_breakout(minute=m))), 0)

    def test_actual_vorb_before_and_after_decision(self):
        # Session zero misses VORB's reference during its initial 15-bar warm-up.
        grid = grid_with_breakout(day=121)
        grid.H[121, 931:946] = 101
        grid.L[121, 931:946] = 99
        grid.H[121, 1005] = grid.C[121, 1005] = 106
        self.assertEqual(compute_vorb_signals(grid)[0, 1], 1005)
        self.assertEqual(events(grid)[0, 1], 993)
        grid.C[121, 975] = 103
        self.assertEqual(compute_vorb_signals(grid)[0, 1], 975)
        self.assertEqual(len(events(grid)), 0)


class TestFundedFills(unittest.TestCase):
    def test_hand_worked_mnq_paths(self):
        # Track 2 adds two ticks to market executions. From a 105 or 95 open
        # the long fills at 105.50 and the short at 94.50. Risk is 8 ticks.
        # Each expected tuple is exit minute, reason, entry, exit, signed points,
        # then dollars for one micro at $2/point less the $1 round trip.
        cases = [
            ("long stop", 1, (994, 1, 105.50, 103.00, -2.50, -6.00)),
            ("short stop", -1, (994, 1, 94.50, 97.00, -2.50, -6.00)),
            ("long target", 1, (995, 2, 105.50, 109.50, 4.00, 7.00)),
            ("short target", -1, (995, 2, 94.50, 90.50, 4.00, 7.00)),
            ("long timed", 1, (1004, 3, 105.50, 106.75, 1.25, 1.50)),
            ("short timed", -1, (1004, 3, 94.50, 93.50, 1.00, 1.00)),
            ("gap", 1, (995, 1, 105.50, 101.50, -4.00, -9.00)),
            ("both", -1, (994, 1, 94.50, 97.00, -2.50, -6.00)),
        ]
        scenario = SCENARIOS["track2_2tick"]
        for label, side, expected in cases:
            with self.subTest(label=label):
                grid = grid_with_breakout(side=side)
                for field in (grid.O, grid.H, grid.L, grid.C):
                    field[20, 994:1005] = 105 if side == 1 else 95
                if label == "long stop":
                    grid.L[20, 994] = 103.50
                elif label == "short stop":
                    grid.H[20, 994] = 96.50
                elif label == "long target":
                    grid.H[20, 994:996] = (109.50, 109.75)  # Touch, then through.
                elif label == "short target":
                    grid.L[20, 994:996] = (90.50, 90.25)
                elif label == "long timed":
                    grid.H[20, 1004] = grid.C[20, 1004] = 107.25
                elif label == "short timed":
                    grid.L[20, 1004] = grid.C[20, 1004] = 93
                elif label == "gap":
                    grid.O[20, 995] = grid.L[20, 995] = 102
                elif label == "both":
                    grid.H[20, 994], grid.L[20, 994] = 97, 90
                ev = events(grid)
                self.assertEqual(ev.dtype, np.int64)
                np.testing.assert_array_equal(ev, [[20, 993, 1, side, 8, 16, 1004]])
                yardstick = compute_yardstick(grid)
                tape = build_phase1_tape(grid, yardstick, ev, mode="composite")
                paths, evaluation, counts = price_phase1_tape(
                    grid, yardstick, *tape, scenario, warmup_end_date=grid.dates[20])
                self.assertEqual(counts["n_filled_funded"], 1)
                minute, reason, entry, exit_price, points, net = expected
                np.testing.assert_array_equal(evaluation.fills, [[994, entry]])
                np.testing.assert_array_equal(paths, [[2.0, minute, points, reason, entry, exit_price]])
                self.assertEqual(paths[0, 2] * MNQ.point_value - scenario["rt_fee"], net)


class TestCausality(unittest.TestCase):
    def test_every_arm(self):
        grid = grid_with_breakout(extra=2)
        shorten(grid, 21)
        for arm, params in PARAM_GRID.items():
            with self.subTest(arm=arm):
                counts = verify_causality_suite(grid, MNQ, generate_events, params)
                self.assertEqual(counts, {"perturbation_probes": 6, "nan_truncated_probes": 6})

    def test_deliberate_next_bar_peeker_fails_both_probes(self):
        grid = grid_with_breakout(extra=1)

        def peeker(data, instrument, params):
            rows = generate_events(data, instrument, params).copy()
            if data.C[20, 994] != 100:
                rows[0, 3] *= -1
            return rows

        for check in (assert_causal_strategy, assert_truncated_future_causal):
            with self.subTest(check=check.__name__), self.assertRaisesRegex(AssertionError, "[Ll]ook-ahead"):
                check(grid, MNQ, peeker, PARAM_GRID["nr4"], probe_day=20, probe_m=993)


class TestBridge(unittest.TestCase):
    def test_disposable_synthetic_study(self):
        grid = grid_with_breakout(extra=9)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "synthetic.jsonl"
            result = run_phase1_lucid_study(
                "synthetic_nr4", grid, generate_events, PARAM_GRID, GRID_LAYOUT,
                mode="composite", eval_mode="same", arm_policies=ARM_POLICIES, study_s=1,
                eras={"toy": (grid.dates[20], grid.dates[-1])}, warmup_end_date=grid.dates[20],
                ledger_path=path, physics_path=Path(tmp) / "unused.json", git_sha="synthetic",
                delta_min=500.0, max_ruin_prob=1e-6, max_outlay=5000.0, outlay_budget=2500.0,
                blocks=(2,), horizon=5, B=4, allow_small_b_synthetic=True)
            self.assertTrue(path.is_file())
            self.assertTrue(result["ledger_head"])
            self.assertEqual(set(result["verdicts"]), set(PARAM_GRID))
            self.assertEqual({r["scenario"] for r in result["rows"]}, set(SCENARIOS))
            for arm in PARAM_GRID:
                self.assertEqual(result["composite_overlap"][arm]["generic_trade_days"],
                                 0 if arm == "policy_only" else 1)


if __name__ == "__main__":
    unittest.main()
