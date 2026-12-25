"""Offline checks for the policy-only MNQ study using generated minute bars."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

import run_study as study  # Configure isolated state before importing the harness.
from harness import lucid_bridge as bridge, studies
from harness.registry import (
    check_bootstrap_memory,
    min_bootstrap_for_study,
    params_digest,
)
from strategy import generate_events
from synthetic import history


class DesignTests(unittest.TestCase):
    def test_two_by_two_policy_grid(self):
        layout = [["p1_0_m1500", "p1_0_m2000"], ["p1_1500_m1500", "p1_1500_m2000"]]
        self.assertEqual(study.LAYOUT, layout)
        self.assertEqual(study.GRID, {arm: {} for row in layout for arm in row})
        self.assertEqual(study.POLICIES.keys(), study.GRID.keys())
        resolved, _ = bridge.resolve_arm_policies(
            study.GRID, arm_policies=study.POLICIES
        )
        for i, cap in enumerate((0.0, 1500.0)):
            for j, request in enumerate((1500.0, 2000.0)):
                arm = layout[i][j]
                with self.subTest(arm=arm):
                    self.assertEqual(
                        study.POLICIES[arm],
                        dict(
                            f_day_cap_p1=cap,
                            min_request=request,
                            f_day_cap_repeat=950.0,
                            f_risk1=0.075,
                            f_risk2=0.125,
                            reserves_5=[2000.0] * 4 + [0.0],
                            canary_gate=False,
                            stagger=0,
                            rebuy_cooldown=126,
                            stop_after_fails=3,
                        ),
                    )
                    self.assertEqual(resolved[arm].n_slots, 5)
                    self.assertTrue(resolved[arm].dual_book_payout_check)
        np.testing.assert_array_equal(bridge.UNMODIFIED_V9_RESERVES, [2000.0] * 5)

    def test_bootstrap_design_and_memory(self):
        self.assertEqual(
            (study.S, study.B, study.HORIZON, study.STRIDE, study.BLOCKS),
            (13, 6000, 252, 21, (21, 63)),
        )
        self.assertEqual(
            (study.DELTA_MIN, study.MAX_OUTLAY, study.MAX_RUIN, study.BUDGET),
            (500.0, 5000.0, 1e-6, 2500.0),
        )
        self.assertGreaterEqual(study.B, min_bootstrap_for_study(study.S))
        self.assertEqual(study.INDEX_BYTES, {939: 544320000, 675: 399168000})
        for sessions in study.INDEX_BYTES:
            check_bootstrap_memory(study.B, sessions, study.HORIZON, study.STRIDE)
        with self.assertRaisesRegex(ValueError, "MAX_BOOTSTRAP_INDEX_BYTES"):
            check_bootstrap_memory(study.B, 939, study.HORIZON, 1)

    def test_canonical_payload(self):
        payload = study.reservation()
        fixed = payload["fixed"]
        self.assertEqual(studies.FRICTION_VERSION, 4)
        self.assertEqual(
            (fixed["phase"], fixed["firm"], fixed["symbol"], fixed["n_slots"]),
            ("phase1", "lucidpro_50k_dll_off", "MNQ", 5),
        )
        self.assertTrue(fixed["incumbent_descendant"])
        self.assertTrue(fixed["exact_zero_ruin_all_rows"])
        self.assertEqual(
            (fixed["B"], fixed["study_s"], fixed["friction_version"]), (6000, 13, 4)
        )
        self.assertEqual(fixed["eval_mode"], "same")
        self.assertEqual((fixed["seed"], fixed["blocks"]), (20261222, [21, 63]))
        self.assertEqual(
            (fixed["delta_min"], fixed["max_outlay"], fixed["max_ruin_prob"]),
            (500.0, 5000.0, 1e-6),
        )
        self.assertEqual(fixed["feeds"], ["unadj_dev", "nt_backadj_dev"])
        expected = bridge.build_policy_reservation_payload(
            study.GRID,
            study.LAYOUT,
            "composite",
            arm_policies=study.POLICIES,
            eval_mode="same",
            bootstrap_stride=21,
            horizon=252,
            outlay_budget=2500.0,
            max_outlay=5000.0,
            fixed=fixed,
        )
        self.assertEqual(payload, expected)
        self.assertEqual(params_digest(study.reservation()), params_digest(expected))
        self.assertNotEqual(
            params_digest(payload), params_digest(dict(expected, outlay_budget=0.0))
        )

    def test_exact_ruin_veto_is_arm_specific(self):
        a, b = study.LAYOUT[0]
        result = {"rows": [{"arm": a, "p_ruin": 0.0}, {"arm": b, "p_ruin": 1.0}]}
        self.assertTrue(study.zero_ruin(result, a))
        self.assertFalse(study.zero_ruin(result, b))
        self.assertFalse(study.zero_ruin(result, "missing"))
        stress = {"arm": a, "scenario": "track2_4tick"}
        result["rows"].append(stress)
        self.assertFalse(study.zero_ruin(result, a))
        for p in (1e-12, float("nan"), None):
            stress["p_ruin"] = p
            self.assertFalse(study.zero_ruin(result, a))
        stress["p_ruin"] = 0.0
        self.assertTrue(study.zero_ruin(result, a))


class TapeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grid = history(123, 0.2, n=340)
        cls.mnq = bridge.load_instrument("MNQ")

    def test_empty_overlay_preserves_incumbent_tape(self):
        grid = self.grid
        yardstick = bridge.compute_yardstick(grid)
        incumbent = bridge.build_phase1_tape(grid, yardstick, None, mode="incumbent")
        self.assertGreater(len(incumbent[1]), 0)
        for arm, params in study.GRID.items():
            with self.subTest(arm=arm):
                overlay = generate_events(grid, self.mnq, params)
                self.assertEqual(overlay.shape, (0, 7))
                self.assertEqual(overlay.dtype, np.int64)
                tape = bridge.build_phase1_tape(
                    grid, yardstick, overlay, mode="composite"
                )
                self.assertEqual(tape[3], incumbent[3])
                for actual, expected in zip(tape[:3], incumbent[:3]):
                    self.assertEqual(actual.dtype, expected.dtype)
                    self.assertEqual(actual.shape, expected.shape)
                    self.assertEqual(actual.tobytes(), expected.tobytes())

    def test_composite_at_incumbent_decision(self):
        def composite(grid, instrument, params):
            overlay = generate_events(grid, instrument, params)
            return bridge.build_phase1_tape(
                grid, bridge.compute_yardstick(grid), overlay, mode="composite"
            )[1]

        events = composite(self.grid, self.mnq, {})
        day, minute = events[len(events) // 2, :2].astype(int)
        for check in (
            bridge.assert_causal_strategy,
            bridge.assert_truncated_future_causal,
        ):
            with self.subTest(check=check.__name__):
                check(self.grid, self.mnq, composite, {}, probe_day=day, probe_m=minute)

    def test_lookahead_negative_control(self):
        # Deliberately read the next close, including when truncation makes it NaN.
        boundary = self.grid.C[0, 961]

        def leaky(grid, instrument, params):
            side = 1 if grid.C[0, 961] == boundary else -1
            return np.array([[0, 960, 1, side, 4, 8, 970]], dtype=np.int64)

        for check in (
            bridge.assert_causal_strategy,
            bridge.assert_truncated_future_causal,
        ):
            with self.subTest(check=check.__name__):
                check(
                    self.grid, self.mnq, generate_events, {}, probe_day=0, probe_m=960
                )
                with self.assertRaisesRegex(AssertionError, "[Ll]ook-ahead"):
                    check(self.grid, self.mnq, leaky, {}, probe_day=0, probe_m=960)

    def test_vorb_next_open_stop_slippage_and_target(self):
        grid = history(11, 0.0, n=2)
        for bars in (grid.O, grid.H, grid.L, grid.C):
            bars[:, 960] = 95.0
            bars[:, 961:963] = 100.0
        grid.L[0, 961] = 98.5
        grid.H[1, 961:963] = [102.0, 102.25]  # Touch, then one tick through.
        events = np.array([[d, 960, 2, 1, 4, 8, 1.0] for d in range(2)])

        def paths(scenario):
            return bridge.price_phase1_tape(
                grid,
                np.full(2, 100.0),
                np.arange(3),
                events,
                np.ones(2, dtype=np.int8),
                {2: "VORB"},
                bridge.SCENARIOS[scenario],
                warmup_end_date=grid.dates[0],
            )[0]

        # Stop distance, exit minute, points before fees, reason, entry and exit.
        np.testing.assert_array_equal(
            paths("base"),
            [[1.0, 961, -1.0, 1, 100.0, 99.0], [1.0, 962, 2.0, 2, 100.0, 102.0]],
        )
        # Two adverse ticks on the entry and two on the stop, with the stop anchored to the fill.
        np.testing.assert_array_equal(
            paths("track2_2tick")[0], [1.0, 961, -1.5, 1, 100.5, 99.0]
        )

    def test_screen_paths_are_paired_subsets_of_full_stride(self):
        from calibration import stratified, REFERENCE

        for n in (900, 668):
            for L in study.BLOCKS:
                kw = dict(B=7, horizon=252, stride=21, seed=study.SEED)
                full = REFERENCE(n, L, **kw)
                sample = stratified(n, L, k=3, **kw)
                self.assertEqual(sample.shape, (7, 3, 252))
                self.assertEqual(full.shape, (7, len(range(0, n, 21)), 252))
                for paths, chosen in zip(full, sample):
                    for seq in chosen:
                        self.assertTrue(np.any((paths == seq).all(axis=1)))

    def test_dual_feed_bridge(self):
        dates = self.grid.dates
        eras = {"early": (dates[180], dates[259]), "late": (dates[260], dates[-1])}
        with TemporaryDirectory() as tmp:
            result = study.run(
                self.grid,
                history(456, 0.2, n=340),
                eras,
                dates[180],
                Path(tmp) / "synthetic.jsonl",
                synthetic=True,
                B=2,
            )
            from calibration import Matrices, WORLDS
            from unittest.mock import patch

            check = Matrices()
            with (
                patch.object(
                    bridge, "SCENARIOS", {w: bridge.SCENARIOS[w] for w in WORLDS}
                ),
                patch.object(bridge, "_simulate_fleet_matrix", check),
            ):
                fast = study.run(
                    self.grid,
                    history(456, 0.2, n=340),
                    eras,
                    dates[180],
                    Path(tmp) / "accelerated.jsonl",
                    B=2,
                )
            self.assertCountEqual(
                fast["rows"], [r for r in result["rows"] if r["scenario"] in WORLDS]
            )
            self.assertEqual(fast["verdicts"], result["verdicts"])
            self.assertGreater(check.checked, 0)
        self.assertEqual(
            (result["mode"], result["eval_mode"], result["B"]), ("composite", "same", 2)
        )
        self.assertEqual(result["arm_policies"], study.reservation()["arm_policies"])
        self.assertEqual(result["n_trials"], 113231 + 4)
        self.assertTrue(result["dual_book_payout_check"])
        self.assertFalse(any(result["actionable_change"].values()))
        arms = [*study.GRID, "incumbent_v9", "no_trade"]
        worlds = [("primary", name, 21) for name in bridge.SCENARIOS]
        worlds.extend([("primary", "base", 63), ("secondary", "base", 21)])
        self.assertCountEqual(
            [
                (r["series"], r["scenario"], r["L"], r["era"], r["arm"])
                for r in result["rows"]
            ],
            [(*world, era, arm) for world in worlds for era in eras for arm in arms],
        )
        for arm in study.GRID:
            receipt = result["causality"][arm]
            self.assertGreaterEqual(receipt["perturbation_probes"], 6)
            self.assertGreaterEqual(receipt["nan_truncated_probes"], 6)
            self.assertEqual(result["composite_overlap"][arm]["generic_trade_days"], 0)
            self.assertGreater(
                result["composite_overlap"][arm]["incumbent_trade_days"], 0
            )
            self.assertEqual(
                result["exact_zero_ruin"][arm],
                all(r["p_ruin"] == 0.0 for r in result["rows"] if r["arm"] == arm),
            )


if __name__ == "__main__":
    unittest.main()
