"""Synthetic only. Run from this pack with python3 -B -m unittest -v test_synthetic."""

import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

# A cold JIT build costs more than these tiny replays. Set NUMBA_DISABLE_JIT=0
# explicitly to exercise compiled kernels instead.
os.environ.setdefault("NUMBA_DISABLE_JIT", "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from harness import lucid_bridge as bridge
from harness.data import BarGrid, LAST_M
from harness.instruments import load_instrument
from harness.optimizer import assert_causal_strategy
from harness.registry import PRIOR_MNQ_TRIALS
from harness.signals import compute_vorb_signals, compute_yardstick
from harness.stats import TrialLedger
from harness.studies import one_micro_trades

from strategy import ARM_POLICIES, GRID_LAYOUT, PARAM_GRID, generate_events
from run_study import add_ablation, reservation_payload


MNQ = load_instrument("MNQ")
AM = slice(1022, 1052)
PM = slice(1263, 1293)


def synthetic_grid(n, *, name="synthetic"):
    # Every bar spans a point around 100, with positive volume and neutral CLV.
    days = np.busday_offset("2024-05-17", np.arange(n))
    fields = [np.full((n, LAST_M + 1), x) for x in (100., 100.5, 99.5, 100., 10.)]
    for field in fields:
        field[:, 0] = np.nan
    return BarGrid(days.astype(np.int64), days.astype(str).tolist(), *fields,
                   ref=np.full(n, 61), session_end=np.full(n, LAST_M),
                   is_shortened=np.zeros(n, dtype=bool), dataset_id=name)


def shorten(grid, d):
    grid.session_end[d] = 1140
    grid.is_shortened[d] = True
    for bars in (grid.O, grid.H, grid.L, grid.C, grid.V):
        bars[d, 1141:] = np.nan


def signal(grid, d, side=1, window=AM):
    grid.C[d, 960] = 100. + side * .25
    grid.C[d, window] = 100. + side * .25  # mean signed CLV = +/-0.5


def events(grid, arm="clv_08"):
    return generate_events(grid, MNQ, PARAM_GRID[arm])


class Signals(unittest.TestCase):
    def test_directions_exit_times_and_policy_control(self):
        g = synthetic_grid(4)
        for d, side in enumerate((1, -1, 1, 1)):
            signal(g, d, side)
            signal(g, d, side, PM)
        g.C[2, 960] = 100.       # no opening move
        g.C[3, 960] = 99.75      # opening move against the CLV
        expected = [[0, 1051, 1, 1, 16, 32, 1105], [0, 1292, 1, 1, 16, 32, 1360],
                    [1, 1051, 1, -1, 16, 32, 1105], [1, 1292, 1, -1, 16, 32, 1360]]
        for arm in ("clv_08", "clv_16"):
            ev = events(g, arm)
            self.assertEqual(ev.dtype, np.int64)
            np.testing.assert_array_equal(ev, expected)
            bridge.validate_generic_events(ev, g)
        g.C[0, AM] = g.H[0, AM]  # CLV of +1 is still below the control threshold
        self.assertEqual(events(g, "policy_only").shape, (0, 7))

    def test_signed_mean_and_inclusive_thresholds(self):
        g = synthetic_grid(4)
        g.C[:, 960] = 100.25
        # At range 5, +.50 and +1.00 above midpoint give CLV .2 and .4.
        # Twelve such bars and 18 neutral bars give means .08 and .16.
        g.H[:, AM], g.L[:, AM] = 102.5, 97.5
        g.C[0, 1040:1052] = 100.5
        g.C[1, 1040:1052] = 101.
        g.C[2, 1041:1052] = 100.5
        g.C[3, 1022:1037], g.C[3, 1037:1052] = 102.5, 97.5
        np.testing.assert_array_equal(events(g)[:, 0], [0, 1])
        np.testing.assert_array_equal(events(g, "clv_16")[:, 0], [1])

    def test_stop_rounds_up_and_caps(self):
        g = synthetic_grid(3)
        for d in range(3):
            signal(g, d)
        g.H[0, 1022] = 100.75  # 4 * (30.25/30) / .25 rounds up to 17
        g.H[1, AM], g.L[1, AM], g.C[1, AM] = 125., 75., 120.
        g.H[2, AM], g.L[2, AM] = 100.25, 100.
        np.testing.assert_array_equal(events(g)[:, 4:6], [[17, 34], [320, 640], [4, 8]])

    def test_missing_invalid_bars_and_calendar_limits(self):
        g = synthetic_grid(14)
        for d in range(14):
            signal(g, d)
            signal(g, d, window=PM)
        g.O[0, 931] = np.nan
        g.V[1, 945] = 0
        g.C[2, 960] = np.nan
        g.H[3, 1022] = np.nan
        g.V[4, 1051] = 0
        g.C[5, 1031] = g.H[5, 1031] = g.L[5, 1031] = 100.
        shorten(g, 6)  # noon close still leaves time for the AM trade, but it is blocked
        g.O[7, 1290] = np.nan
        g.C[8, 1291] = np.nan
        g.L[9, 1292] = np.nan
        g.session_end[10] = 1359
        g.session_end[11] = 1104
        g.C[12, 933] = 101.   # close above high
        g.O[13, 939] = 99.    # open below low
        np.testing.assert_array_equal(events(g)[:, :2],
                                      [[3, 1292], [4, 1292], [5, 1292],
                                       [7, 1051], [8, 1051], [9, 1051], [10, 1051]])

    def test_vorb_preempts_morning_only(self):
        # Let the actual incumbent build 120 completed cash sessions, then break out.
        g = synthetic_grid(122)
        signal(g, -1)
        signal(g, -1, window=PM)
        g.C[-1, 960] = g.H[-1, 960] = 102.
        np.testing.assert_array_equal(compute_vorb_signals(g)[:, :2], [[121, 960]])
        np.testing.assert_array_equal(events(g)[:, :2], [[121, 1292]])

    def test_causality_every_arm_and_peeking_control(self):
        g = synthetic_grid(3)
        for d in range(3):
            signal(g, d)
            signal(g, d, window=PM)
        shorten(g, 1)
        for arm, params in PARAM_GRID.items():
            for d, m in ((0, 1050), (0, 1051), (0, 1052), (1, 1051),
                         (2, 1291), (2, 1292), (2, 1293)):
                with self.subTest(arm=arm, session=d, minute=m):
                    for check in (assert_causal_strategy, bridge.assert_truncated_future_causal):
                        check(g, MNQ, generate_events, params, probe_day=d, probe_m=m)

        def peek(grid, instrument, params):
            ev = generate_events(grid, instrument, params).copy()
            ev[0, 3] = 1 if grid.C[0, 1052] == 100. else -1
            return ev

        for check in (assert_causal_strategy, bridge.assert_truncated_future_causal):
            with self.assertRaisesRegex(AssertionError, "look-ahead|Look-ahead"):
                check(g, MNQ, peek, PARAM_GRID["clv_08"], probe_day=0, probe_m=1051)


class LucidIntegration(unittest.TestCase):
    def test_frozen_design(self):
        payload = reservation_payload()
        self.assertEqual(payload["grid_layout"], ["clv_08", "clv_16", "policy_only"])
        self.assertEqual(payload["bootstrap_stride"], 21)
        self.assertEqual(payload["outlay_budget"], 2500.)
        self.assertEqual(payload["fixed"]["B"], 6000)
        self.assertEqual(payload["fixed"]["friction_version"], 4)
        for name, policy in payload["arm_policies"].items():
            self.assertEqual(policy, payload["arm_policies"]["policy_only"])
            self.assertFalse(policy["canary_gate"])
            self.assertEqual(policy["reserves_5"], [2000., 2000., 2000., 2000., 0.])
            self.assertEqual(policy["rebuy_cooldown"], 126)
            self.assertEqual(policy["stop_after_fails"], 3)
            self.assertEqual(policy["stagger"], 0)
            self.assertEqual(policy["min_request"], 2000.)
            self.assertEqual((policy["f_risk1"], policy["f_risk2"]), (.075, .125))
            self.assertEqual((policy["f_day_cap_p1"], policy["f_day_cap_repeat"]), (1500., 950.))

    def test_economic_gate_requires_both_eras_and_exact_zero_ruin(self):
        rows = [dict(series="primary",era=e,scenario=s,L=21,arm=a,mean=cash,
                     delta_vs_inc=cash-20.,p_ruin=0.)
                for e in (1,2) for s in ("base","half_edge")
                for a,cash in (("policy_only",30.),("clv_08",40.),("clv_16",50.))]
        result = {"rows":rows}
        add_ablation(result)
        self.assertEqual(result["sleeve_economic_gate"], {"clv_08":True, "clv_16":True})
        rows[-1]["p_ruin"] = 1e-12
        rows[-2]["mean"] = 30.
        add_ablation(result)
        self.assertEqual(result["sleeve_economic_gate"], {"clv_08":False, "clv_16":False})

    def test_composite_fits_around_vbreak2(self):
        g = synthetic_grid(11)
        g.H[:-1, 931] = 109.5  # ten 10-point cash ranges initialize incumbent sizing
        signal(g, -1)
        signal(g, -1, window=PM)
        g.C[-1, 1110] = g.H[-1, 1110] = 105.  # exceeds .45 of the prior range
        yardstick = compute_yardstick(g)
        tape = bridge.build_phase1_tape(g, yardstick, events(g), mode="composite")
        _, decisions, incumbent, _ = tape
        np.testing.assert_array_equal(incumbent, [0, 1, 0])
        np.testing.assert_array_equal(decisions[:, 1], [1051, 1110, 1292])
        paths, _, _ = bridge.price_phase1_tape(
            g, yardstick, *tape, bridge.SCENARIOS["base"], warmup_end_date=g.dates[0])
        np.testing.assert_array_equal(paths[:, 1], [1105, 1291, 1360])
        np.testing.assert_array_equal(one_micro_trades(decisions, paths), [0, 1, 2])

    def test_six_hand_priced_trades_and_no_half_day_trade(self):
        g = synthetic_grid(7)
        for d in (0, 1, 2, 3, 4, 6):
            signal(g, d)
        signal(g, 5, -1, PM)
        shorten(g, 6)

        # Next open 100, stop 4 points, target 8 points. MNQ pays $2/point.
        g.H[0, 1052], g.H[0, 1053] = 108., 108.25  # touch, then trade through
        g.L[1, 1052] = 96.                         # stop on entry bar
        g.O[2, 1053] = g.L[2, 1053] = 94.         # gap through 96
        g.H[3, 1052], g.L[3, 1052] = 108.25, 96.  # both hit, stop first
        g.C[4, 1105] = g.H[4, 1105] = 101.25      # scheduled close
        g.L[5, 1293] = 91.75                       # short reaches 92

        ev = events(g)
        np.testing.assert_array_equal(ev[:, 0], np.arange(6))
        yardstick = compute_yardstick(g)
        tape = bridge.build_phase1_tape(g, yardstick, ev, mode="standalone")

        def price(world):
            return bridge.price_phase1_tape(g, yardstick, *tape, bridge.SCENARIOS[world],
                                           warmup_end_date=g.dates[0], max_micros=1)

        paths, evaluation, _ = price("base")
        # Funded rows are stop distance, exit minute, signed points, reason, entry, exit.
        np.testing.assert_array_equal(paths, [[4, 1053, 8, 2, 100, 108],
                                              [4, 1052, -4, 1, 100, 96],
                                              [4, 1053, -6, 1, 100, 94],
                                              [4, 1052, -4, 1, 100, 96],
                                              [4, 1105, 1.25, 3, 100, 101.25],
                                              [4, 1293, 8, 2, 100, 92]])
        # One micro per fresh evaluation, less $1 round-trip. The half-day pays no fee.
        np.testing.assert_array_equal(evaluation.first[:, 0], [15, -9, -13, -9, 1.5, 15, 0])
        np.testing.assert_array_equal(price("target_first")[0][3], [4, 1052, 8, 2, 100, 108])

    def test_public_composite_study_in_temporary_ledger(self):
        g = synthetic_grid(16)
        for d in range(16):
            signal(g, d, 1 if d % 2 else -1)
        shorten(g, 6)
        secondary = synthetic_grid(16, name="synthetic_secondary")
        signal(secondary, 12, -1, PM)
        with TemporaryDirectory() as directory:
            ledger = Path(directory) / "trials.jsonl"
            result = bridge.run_phase1_lucid_study(
                "synthetic_clv", g, generate_events, PARAM_GRID, GRID_LAYOUT,
                study_s=13, mode="composite", eval_mode="same", arm_policies=ARM_POLICIES,
                eras={"toy": (g.dates[0], g.dates[-1])}, warmup_end_date=g.dates[0],
                secondary_grid=secondary, ledger_path=ledger, delta_min=250.,
                max_ruin_prob=1e-6, max_outlay=2500., outlay_budget=2500.,
                B=4, blocks=(2, 4), horizon=8, bootstrap_stride=2,
                allow_small_b_synthetic=True, allow_non_decision_unknown=True,
                physics_path=Path(directory) / "absent.json",
            )
            self.assertEqual(TrialLedger(path=ledger).verify_chain(), result["ledger_head"])
        self.assertEqual(result["n_trials"], sum(PRIOR_MNQ_TRIALS.values()) + len(PARAM_GRID))
        self.assertEqual(set(result["verdicts"]), set(PARAM_GRID))
        self.assertEqual(result["composite_overlap"]["clv_08"]["generic_trade_days"], 15)
        self.assertEqual(result["composite_overlap"]["policy_only"]["generic_trade_days"], 0)
        for arm in PARAM_GRID:
            self.assertGreaterEqual(result["causality"][arm]["perturbation_probes"], 6)
            self.assertGreaterEqual(result["causality"][arm]["nan_truncated_probes"], 6)
        rows = result["rows"]
        self.assertEqual({r["arm"] for r in rows}, {*PARAM_GRID, "incumbent_v9", "no_trade"})
        self.assertEqual({r["scenario"] for r in rows}, set(bridge.SCENARIOS))
        self.assertEqual({r["series"] for r in rows}, {"primary", "secondary"})
        for row in rows:
            if row["arm"] in PARAM_GRID:
                self.assertTrue(np.isfinite([row["delta_vs_inc"], row["delta_vs_zero"]]).all())


if __name__ == "__main__":
    unittest.main()
