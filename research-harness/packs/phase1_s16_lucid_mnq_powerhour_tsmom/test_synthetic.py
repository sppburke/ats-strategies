"""No market data or registry needed. Run python3 -B -m unittest -v test_synthetic."""

import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

import pack_env  # noqa: F401
from harness import lucid_bridge, registry, stats
from harness.data import BarGrid
from harness.fleet_sim import precompute_generic_funded_paths, simulate_fleet_batch
from harness.instruments import load_instrument
from harness.lucid_bridge import (
    SCENARIOS,
    assert_truncated_future_causal,
    build_phase1_tape,
    price_phase1_tape,
    validate_generic_events,
)
from harness.optimizer import assert_causal_strategy
from harness.signals import compute_yardstick
from harness.studies import FRICTION_VERSION
import run_study as study
from strategy import PARAM_GRID, generate_events


MNQ = load_instrument("MNQ")


def synthetic_grid(n=16):
    """Flat weekdays with a 20-point opening bar range and ten-session warmup."""
    dates = np.busday_offset("2020-01-06", np.arange(n))
    prices = np.full((n, 1381), 1000.0)
    prices[:, 0] = np.nan
    grid = BarGrid(
        dates.astype(np.int64),
        dates.astype(str).tolist(),
        *(prices.copy() for _ in range(4)),
        np.ones_like(prices),
        np.ones(n, dtype=np.int64),
        np.full(n, 1380, dtype=np.int64),
        np.zeros(n, dtype=bool),
    )
    grid.H[:, 931], grid.L[:, 931] = 1010, 990
    return grid


def afternoon(grid, day, move, fill):
    """Decide on 1000 + move, then gap to a flat path beginning at fill."""
    grid.C[day, 1291] = 1000 + move
    grid.H[day, 1291], grid.L[day, 1291] = 1000 + max(move, 0), 1000 + min(move, 0)
    for bars in (grid.O, grid.H, grid.L, grid.C):
        bars[day, 1292:] = fill


class SignalTests(unittest.TestCase):
    def test_threshold_warmup_direction_and_policy_control(self):
        grid = synthetic_grid(17)
        for d, move in enumerate((15, 7, -7, 6.75, -10.75, 11, -11, 0), 9):
            afternoon(grid, d, move, 1000)
        self.assertEqual(set(PARAM_GRID), {"policy_only", "pm_z06", "pm_z10"})
        for arm, expected in [
            ("policy_only", []),
            ("pm_z06", [(10, 1), (11, -1), (13, -1), (14, 1), (15, -1)]),
            ("pm_z10", [(14, 1), (15, -1)]),
        ]:
            with self.subTest(arm=arm):
                events = generate_events(grid, MNQ, PARAM_GRID[arm])
                self.assertEqual(events.dtype, np.int64)
                self.assertEqual(events.shape, (len(expected), 7))
                validate_generic_events(events, grid)
                target = 30 if arm == "pm_z10" else 24
                self.assertEqual(
                    events.tolist(), [[d, 1291, 1, side, 12, target, 1320] for d, side in expected]
                )

    def test_short_sessions_missing_inputs_and_no_future_fill_check(self):
        grid = synthetic_grid(18)
        for d in range(10, 18):
            afternoon(grid, d, 12, 1012)
        grid.is_shortened[10] = True
        grid.session_end[11] = 1319
        grid.O[12, 931] = grid.C[13, 1291] = np.nan
        grid.O[14, 1290] = grid.O[15, 1291] = np.nan
        grid.C[16, 1291] = np.inf
        grid.O[17, 1292:] = np.nan
        for arm in ("pm_z06", "pm_z10"):
            self.assertEqual(generate_events(grid, MNQ, PARAM_GRID[arm])[:, 0].tolist(), [17])

    def test_tick_floor_and_rounding(self):
        grid = synthetic_grid(11)
        afternoon(grid, 10, 15, 1015)
        for width, stop, target in [(0, None, None), (1, 2, 5), (15, 9, 23), (17.5, 11, 28)]:
            grid.H[:10, 931], grid.L[:10, 931] = 1000 + width, 1000
            events = generate_events(grid, MNQ, PARAM_GRID["pm_z10"])
            if not width:
                self.assertEqual(len(events), 0)
            else:
                self.assertEqual(events[0, 4:6].tolist(), [stop, target])

    def test_only_twenty_prior_ranges(self):
        grid = synthetic_grid(31)
        # Ten old 200-point ranges drop out. Exactly ten 20-point and ten
        # 40-point ranges remain. The decision day's range is irrelevant.
        grid.H[:10, 931] = 1190
        grid.H[20:30, 931] = 1030
        grid.H[30, 931] = 1500
        afternoon(grid, 30, -16.5, 980)
        self.assertEqual(
            generate_events(grid, MNQ, PARAM_GRID["pm_z10"]).tolist(), [[30, 1291, 1, -1, 18, 45, 1320]]
        )

    def test_perturb_and_truncate_all_arms(self):
        grid = synthetic_grid()
        grid.is_shortened[3], grid.session_end[3] = True, 1140
        for bars in (grid.O, grid.H, grid.L, grid.C, grid.V):
            bars[3, 1141:] = np.nan
        for d in range(10, 16):
            afternoon(grid, d, 12 if d % 2 else -12, 1012)
        for arm, params in PARAM_GRID.items():
            for d, m in [
                (0, 931),
                (3, 1100),
                (10, 1290),
                (10, 1291),
                (10, 1292),
                (13, 1291),
                (15, 1291),
                (15, 1320),
            ]:
                with self.subTest(arm=arm, day=d, minute=m):
                    for check in (assert_causal_strategy, assert_truncated_future_causal):
                        check(grid, MNQ, generate_events, params, probe_day=d, probe_m=m)

    def test_lookahead_negative_control(self):
        def peeking(grid, instrument, params):
            events = generate_events(grid, instrument, params)
            return events[grid.C[events[:, 0], 1292] == 1012]

        grid = synthetic_grid(11)
        afternoon(grid, 10, 12, 1012)
        for check in (assert_causal_strategy, assert_truncated_future_causal):
            with self.assertRaisesRegex(AssertionError, "(?i)look-ahead"):
                check(grid, MNQ, peeking, PARAM_GRID["pm_z06"], probe_day=10, probe_m=1291)


class AfternoonExecutionTests(unittest.TestCase):
    def test_missing_fill_bar_and_no_late_entry(self):
        grid = synthetic_grid(12)
        afternoon(grid, 10, 11, 1012)
        afternoon(grid, 11, -11, 988)
        for bars in (grid.O, grid.H, grid.L, grid.C, grid.V):
            bars[10, 1292] = np.nan
            bars[11, 1292:1361] = np.nan
        grid.H[10, 1293] = 1019.75
        yard = compute_yardstick(grid)
        events = generate_events(grid, MNQ, PARAM_GRID["pm_z10"])
        self.assertEqual(len(events), 2)
        tape = build_phase1_tape(grid, yard, events, mode="standalone")
        paths, evaluation, _ = price_phase1_tape(
            grid, yard, *tape, SCENARIOS["base"], warmup_end_date=grid.dates[10]
        )
        np.testing.assert_array_equal(evaluation.fills[:, 0], [1293, -1])
        np.testing.assert_array_equal(paths[0], [3, 1293, 7.5, 2, 1012, 1019.5])
        np.testing.assert_array_equal(paths[1], np.zeros(6))

    def test_six_hand_worked_trades(self):
        # A=20, stop=3 pts, target=6. Long enters 1010 and short enters 990.
        grid = synthetic_grid()
        for d in range(10, 16):
            side = 1 if d % 2 == 0 else -1
            afternoon(grid, d, side * 8, 1000 + side * 10)
        grid.H[10, 1292] = 1016.25  # Long target through by one tick.
        grid.H[11, 1293] = 993  # Short stop on touch.
        grid.H[12, 1292] = 1016  # Target touch alone fails to fill.
        grid.C[12, 1320] = grid.H[12, 1320] = 1011.25
        grid.L[13, 1294] = 983.75  # Short target through by one tick.
        grid.O[14, 1295] = grid.L[14, 1295] = 1005  # Long gaps below stop.
        grid.H[15, 1292], grid.L[15, 1292] = 994, 983  # Dual touch, stop first.
        yard = compute_yardstick(grid)
        events = generate_events(grid, MNQ, PARAM_GRID["pm_z06"])
        tape = build_phase1_tape(grid, yard, events, mode="standalone")
        paths, evaluation, _ = price_phase1_tape(
            grid, yard, *tape, SCENARIOS["base"], warmup_end_date=grid.dates[10]
        )
        # Path columns are stop points, exit bar, gross points, reason, entry, exit.
        np.testing.assert_array_equal(evaluation.fills[:, 0], [1292] * 6)
        np.testing.assert_array_equal(
            paths,
            [
                [3, 1292, 6, 2, 1010, 1016],
                [3, 1293, -3, 1, 990, 993],
                [3, 1320, 1.25, 3, 1010, 1011.25],
                [3, 1294, 6, 2, 990, 984],
                [3, 1295, -5, 1, 1010, 1005],
                [3, 1292, -3, 1, 990, 993],
            ],
        )
        target_first, _, _ = price_phase1_tape(
            grid, yard, *tape, SCENARIOS["target_first"], warmup_end_date=grid.dates[10]
        )
        np.testing.assert_array_equal(target_first[-1], [3, 1292, 6, 2, 990, 984])

    def test_friction_v4_slippage_and_half_edge(self):
        self.assertEqual(FRICTION_VERSION, 4)
        grid = synthetic_grid(14)
        for d in range(10, 14):
            side = 1 if d % 2 == 0 else -1
            afternoon(grid, d, side * 8, 1000 + side * 10)
        # Two adverse ticks move both brackets by 0.5. The extra one-point
        # half-edge shift moves only the fill, leaving both brackets intact.
        grid.H[10, 1292], grid.L[11, 1292] = 1016.25, 983.75
        grid.H[10, 1293], grid.L[11, 1293] = 1016.75, 983.25
        grid.L[12, 1292], grid.H[13, 1292] = 1007.5, 992.5
        yard = compute_yardstick(grid)
        events = generate_events(grid, MNQ, PARAM_GRID["pm_z06"])
        eo, tape, flags, _ = build_phase1_tape(grid, yard, events, mode="standalone")
        slip = np.full(4, 2.0)
        for shift in (0.0, 1.0):
            paths = precompute_generic_funded_paths(
                grid.O,
                grid.H,
                grid.L,
                grid.C,
                grid.session_end,
                yard,
                eo,
                tape,
                flags,
                slip,
                slip,
                slip,
                np.full((14, 4), shift),
            )
            np.testing.assert_array_equal(
                paths,
                [
                    [3, 1293, 6 - shift, 2, 1010.5 + shift, 1016.5],
                    [3, 1293, 6 - shift, 2, 989.5 - shift, 983.5],
                    [3, 1292, -3.5 - shift, 1, 1010.5 + shift, 1007],
                    [3, 1292, -3.5 - shift, 1, 989.5 - shift, 993],
                ],
            )


def composite_grid(n):
    """Force an incumbent VBreak2 and an independent afternoon signal on each scored day."""
    grid = synthetic_grid(n)
    grid.H[:, 931], grid.L[:, 931] = 1060, 960
    for d in range(10, n):
        grid.C[d, 1260] = grid.H[d, 1260] = 1048
        grid.H[d, 1261] = 1041
        afternoon(grid, d, 56 if d % 3 else 40, 1000)
        if d % 7:
            grid.H[d, 1292] = 1040
        else:
            grid.L[d, 1292] = 984
    return grid


class BridgeTests(unittest.TestCase):
    def test_reservation_and_bootstrap_design(self):
        payload = json.loads(json.dumps(study.reservation(), allow_nan=False))
        arms = ["policy_only", "pm_z06", "pm_z10"]
        self.assertEqual(list(PARAM_GRID), arms)
        policy = dict(
            canary_gate=False,
            stagger=0,
            rebuy_cooldown=126,
            stop_after_fails=3,
            f_day_cap_p1=1500.0,
            f_day_cap_repeat=950.0,
            min_request=1500.0,
            f_risk1=0.075,
            f_risk2=0.125,
            reserves_5=[2000.0, 2000.0, 2000.0, 2000.0, 0.0],
        )
        self.assertEqual(study.ARM_POLICIES, {a: policy for a in arms})
        expected = lucid_bridge.build_policy_reservation_payload(
            PARAM_GRID,
            arms,
            "composite",
            arm_policies={a: policy for a in arms},
            horizon=252,
            bootstrap_stride=21,
            outlay_budget=2500.0,
            max_outlay=5000.0,
            eval_mode=study.EVAL_MODE,
            fixed=payload["fixed"],
        )
        self.assertEqual(payload, expected)
        fixed = payload["fixed"]
        self.assertEqual((fixed["study_s"], fixed["B"], fixed["blocks"]), (17, 6000, [21, 63]))
        self.assertEqual((fixed["max_ruin_prob"], fixed["max_outlay"]), (1e-6, 5000.0))
        self.assertEqual(registry.alpha_for_study(study.STUDY_S), 0.1 / (17 * 18))
        self.assertGreaterEqual(study.B, registry.min_bootstrap_for_study(study.STUDY_S))
        for n, k in [(939, 45), (675, 33)]:
            registry.check_bootstrap_memory(study.B, n, study.HORIZON, study.STRIDE)
            self.assertLessEqual(study.B * k * study.HORIZON * 8, 2**30)
            for block in study.BLOCKS:
                paths = stats.era_bootstrap_paths(n, block, study.HORIZON, study.STRIDE, 3, study.SEED)
                self.assertEqual(paths.shape, (3, k, 252))
                np.testing.assert_array_equal(paths[:, 1:, :-21], paths[:, :-1, 21:])
        with self.assertRaises(ValueError):
            registry.check_bootstrap_memory(study.B, 939, study.HORIZON, 1)

    def test_policy_only_and_composite_pricing(self):
        grid = composite_grid(12)
        yard = compute_yardstick(grid)
        inc = build_phase1_tape(grid, yard, None, mode="incumbent")

        def tape(arm):
            return build_phase1_tape(
                grid, yard, generate_events(grid, MNQ, PARAM_GRID[arm]), mode="composite"
            )

        control = tape("policy_only")
        for x, y in zip(control[:3], inc[:3]):
            np.testing.assert_array_equal(x, y)
        self.assertEqual(control[3], inc[3])
        self.assertEqual(inc[1][:, 2].tolist(), [3, 3])
        combined = tape("pm_z06")
        flags = combined[2].astype(bool)
        np.testing.assert_array_equal(combined[1][flags], inc[1])
        self.assertEqual(combined[1][~flags, 2].tolist(), [4, 4])
        for world in ("base", "half_edge", "track2_2tick"):

            def price(t, incumbent_only=False):
                return price_phase1_tape(
                    grid,
                    yard,
                    *t,
                    SCENARIOS[world],
                    warmup_end_date=grid.dates[10],
                    eval_incumbent_only=incumbent_only,
                )[:2]

            inc_paths, inc_eval = price(inc)
            all_paths, both_eval = price(combined)
            funded_paths, restricted_eval = price(combined, True)
            np.testing.assert_array_equal(all_paths[flags], inc_paths)
            np.testing.assert_array_equal(both_eval.fills[flags], inc_eval.fills)
            np.testing.assert_array_equal(all_paths, funded_paths)
            np.testing.assert_array_equal(restricted_eval.first, inc_eval.first)
            np.testing.assert_array_equal(restricted_eval.fills[~flags, 0], [-1, -1])
            np.testing.assert_array_equal(both_eval.fills[~flags, 0], [1292, 1292])
            self.assertTrue(np.all(inc_paths[:, 1] < 1292))
            if world == "base":
                np.testing.assert_array_equal(all_paths[~flags, 2], [30.0, 30.0])
            if world == "half_edge":
                # Day 11 loses half of the prior trade's 30 points at entry.
                np.testing.assert_array_equal(all_paths[~flags, 2], [30.0, 15.0])

    def test_two_era_synthetic_bridge(self):
        grid = composite_grid(136)
        eras = dict(
            zip(study.ERAS, [(grid.dates[10], grid.dates[72]), (grid.dates[73], grid.dates[-1])])
        )
        # A duplicate grid checks pairing across feeds. It supplies no independent evidence.
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.dict(
                os.environ,
                {
                    "HARNESS_RESERVATION_ID": "",
                    "HARNESS_CODE_VERSION": "",
                    "HARNESS_STUDY_S": "",
                },
            ),
        ):
            ledger = Path(tmp) / "trials.jsonl"
            result = lucid_bridge.run_phase1_lucid_study(
                "synthetic_only",
                grid,
                generate_events,
                PARAM_GRID,
                study.GRID_LAYOUT,
                secondary_grid=grid,
                mode="composite",
                eval_mode=study.EVAL_MODE,
                eras=eras,
                warmup_end_date=grid.dates[10],
                blocks=study.BLOCKS,
                horizon=study.HORIZON,
                bootstrap_stride=study.STRIDE,
                seed=study.SEED,
                B=6,
                allow_small_b_synthetic=True,
                study_s=study.STUDY_S,
                arm_policies=study.ARM_POLICIES,
                incumbent_descendant=True,
                max_outlay=study.MAX_OUTLAY,
                outlay_budget=study.OUTLAY_BUDGET,
                max_ruin_prob=study.MAX_RUIN_PROB,
                delta_min=study.DELTA_MIN,
                git_sha="synthetic_only",
                ledger_path=ledger,
                physics_path=Path(tmp) / "missing.json",
            )
            self.assertEqual(result["ledger_head"], stats.TrialLedger(ledger).verify_chain())
            self.assertEqual(result["n_trials"], sum(registry.PRIOR_MNQ_TRIALS.values()) + 3)
            self.assertEqual(result["execution_physics_status"], "UNCALIBRATED")
            self.assertEqual(result["arm_policies"], study.reservation()["arm_policies"])
            self.assertEqual(result["composite_overlap"]["policy_only"]["generic_trade_days"], 0)
        cells = {}
        for row in result["rows"]:
            cells.setdefault((row["series"], row["scenario"], row["era"], row["L"]), {})[row["arm"]] = (
                row
            )
        for era in eras:
            for world in SCENARIOS:
                cell = cells["primary", world, era, 21]
                self.assertEqual(set(cell), {*PARAM_GRID, "incumbent_v9", "no_trade"})
                for arm in PARAM_GRID:
                    self.assertAlmostEqual(cell[arm]["delta_vs_zero"], cell[arm]["mean"])
                    self.assertAlmostEqual(
                        cell[arm]["delta_vs_inc"], cell[arm]["mean"] - cell["incumbent_v9"]["mean"]
                    )
                    self.assertAlmostEqual(cell[arm]["mean_per_day"], cell[arm]["mean"] / 252)
            for arm in PARAM_GRID:
                self.assertEqual(
                    cells["primary", "base", era, 21][arm]["mean"],
                    cells["secondary", "base", era, 21][arm]["mean"],
                )
                self.assertIn("p_adj_vs_inc", cells["primary", "base", era, 63][arm])
        self.assertTrue(all(study.admission_vetoes(result).values()))  # B=6 cannot clear alpha.

        # Independently replay the first cell on the same six redraws. The policy
        # control gets the incumbent tape and the sleeve's five-slot fleet policy.
        first = cells["primary", "base", next(iter(eras)), 21]
        years = 10 + stats.era_bootstrap_paths(63, 21, 252, 21, 6, study.SEED)
        yard = compute_yardstick(grid)
        cash = {}
        for arm in ("incumbent_v9", "policy_only", "pm_z06"):
            sleeve = arm == "pm_z06"
            tape = build_phase1_tape(
                grid,
                yard,
                generate_events(grid, MNQ, PARAM_GRID[arm]) if sleeve else None,
                mode="composite" if sleeve else "incumbent",
            )
            funded, evaluation, _ = price_phase1_tape(
                grid,
                yard,
                *tape,
                SCENARIOS["base"],
                warmup_end_date=grid.dates[10],
                eval_incumbent_only=sleeve and study.EVAL_MODE == "incumbent_v48",
            )
            policy = lucid_bridge.lucid_phase1_policy(**study.ARM_POLICIES.get(arm, {}))
            self.assertEqual(policy.n_slots, 5)
            out = simulate_fleet_batch(
                years.reshape(-1, 252), yard, *tape[:2], funded, evaluation, policy
            )
            if arm != "incumbent_v9":
                from fast_sync import batch

                grouped = batch(years.reshape(-1, 252), yard, *tape[:2], funded, evaluation, policy)
                np.testing.assert_allclose(grouped, out[:, [0, 7, 10, 16]], rtol=0, atol=1e-8)
            cash[arm] = out[:, 0].reshape(years.shape[:2])
            self.assertAlmostEqual(cash[arm].mean(), first[arm]["mean"])
        for anchor in ("incumbent_v9", "policy_only"):
            paired = stats.paired_bootstrap_summary(cash["pm_z06"], cash[anchor])
            self.assertAlmostEqual(
                paired["expected_delta"], first["pm_z06"]["mean"] - first[anchor]["mean"]
            )
            if anchor == "incumbent_v9":
                np.testing.assert_allclose(paired["ci90_expected_delta"], first["pm_z06"]["ci90_vs_inc"])


class AdmissionTests(unittest.TestCase):
    def test_strict_increment_and_risk(self):
        arm = "pm_z06"
        cell = {
            "incumbent_v9": {"mean": 90.0},
            "policy_only": {"mean": 100.0},
            "no_trade": {"mean": 0.0},
            arm: {"mean": 101.0, "p_ruin": 0.0, "worst5_outlay": 2500.0},
        }
        self.assertTrue(study.passes_marginal(cell, arm))
        for ref in ("policy_only", "incumbent_v9", "no_trade"):
            with patch.dict(cell[ref], mean=101.0):
                self.assertFalse(study.passes_marginal(cell, arm))
        for bad in [
            dict(p_ruin=1e-15),
            dict(p_ruin=1.0),
            dict(worst5_outlay=2500.01),
            dict(mean=np.nan),
            dict(mean=-1.0),
        ]:
            with patch.dict(cell[arm], bad):
                self.assertFalse(study.passes_marginal(cell, arm))

    def test_stress_ruin_veto_is_arm_specific_and_preserves_verdict(self):
        means = {
            "no_trade": 0.0,
            "incumbent_v9": 10.0,
            "policy_only": 15.0,
            "pm_z06": 20.0,
            "pm_z10": 21.0,
        }
        result = {
            "verdicts": {arm: {"verdict": stats.CHANGE} for arm in PARAM_GRID},
            "rows": [
                dict(
                    series="primary",
                    era=era,
                    scenario=world,
                    L=block,
                    arm=arm,
                    mean=value,
                    worst5_outlay=2000.0,
                    p_ruin=0.0,
                )
                for era in study.ERAS
                for world, block in [("base", 21), ("base", 63), ("half_edge", 21), ("list_223", 21)]
                for arm, value in means.items()
            ],
        }
        self.assertEqual(study.admission_vetoes(result), {"pm_z06": [], "pm_z10": []})
        result["rows"][-1]["p_ruin"] = 1e-15
        vetoes = study.admission_vetoes(result)
        self.assertTrue(vetoes["pm_z10"])
        self.assertFalse(vetoes["pm_z06"])
        self.assertEqual(result["verdicts"]["pm_z10"]["verdict"], stats.CHANGE)


if __name__ == "__main__":
    unittest.main()
