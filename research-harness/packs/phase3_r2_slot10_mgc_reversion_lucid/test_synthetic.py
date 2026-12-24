"""Synthetic checks for the MGC reversion pack. No real bar is read.

Run from research-harness/ with PYTHONPATH=src:. and HARNESS_STATE set. The classes are independent, so they can run
in parallel: python3 -B -m unittest packs.phase3_r2_slot10_mgc_reversion_lucid.test_synthetic.SignalTests
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

import numpy as np

from harness import lucid_bridge as lucid, prop_bridge, registry, stats
from harness.data import BarGrid
from harness.gate_b_verify import _sanitize_text
from harness.instruments import load_instrument
from harness.sim_core import _funded_size
from harness.studies import one_micro_trades
from packs.phase3_r2_slot10_mgc_reversion_lucid import run_study, strategy, synthetic

MGC = load_instrument("MGC")
ARMS = run_study.PARAM_GRID


def shifted(grid, ticks):
    return replace(grid, **{k: getattr(grid, k) + ticks * MGC.tick_size for k in "OHLC"})


def flat_grid(n, base=20_000, start="2023-05-15"):
    """Every bar at `base` ticks with volume 1000."""
    dates = synthetic.session_dates("MGC", start, n)
    px = np.full((n, 1381), float(base))
    px[:, 0] = np.nan
    volume = np.where(np.isfinite(px), 1000.0, np.nan)
    end = np.full(n, 1380)
    return dict(days=np.array(dates, dtype="datetime64[D]").astype(np.int64), dates=dates, O=px, H=px.copy(), L=px.copy(),
                C=px.copy(), V=volume, ref=np.ones(n, dtype=np.int64), session_end=end,
                is_shortened=np.zeros(n, dtype=bool), symbol="MGC", price_adjustment="back_adjusted")


def in_points(fields):
    return BarGrid(**{k: np.round(v * MGC.tick_size, 10) if k in "OHLC" else v for k, v in fields.items()})


class ContractTests(unittest.TestCase):
    def test_design_is_small_and_monotonic(self):
        design = run_study.build_design()
        self.assertEqual(design["era_bounds"], prop_bridge.GOLD_ERAS)
        self.assertEqual((design["B"], design["horizon"], design["blocks"]), (2000, 252, [21, 63]))
        self.assertEqual(design["economics"]["eval_fee"], 156.10)
        self.assertEqual((design["economics"]["n_slots"], design["economics"]["max_micros"]), (5, 40))
        self.assertEqual((design["economics"]["base_rt_fee"], design["economics"]["stress_rt_fee"]), (2.58, 4.50))
        self.assertEqual(design["cost_scenarios"]["track2_2x"]["slip_ticks"], 4)
        self.assertLessEqual(len(ARMS), 4)
        self.assertEqual({len(p) for p in ARMS.values()}, {2})
        # A missing scheduled exit bar aborts the study, so the runner has to screen for every slot.
        self.assertLessEqual(set(strategy.EXIT_SLOTS), set(design["required_minutes"]))

    def test_fresh_family_reserves_as_study_one(self):
        spec = run_study.reservation()
        with tempfile.TemporaryDirectory() as tmp:
            reg = registry.Phase1Registry(Path(tmp) / "phase3_multi_instrument.jsonl", phase="phase3")
            row = reg.reserve(spec["mechanism_key"], json.loads(json.dumps(spec["params"])), pack_id="synthetic",
                              dataset_hashes={"synthetic": "0"}, code_version="a" * 40, require_design=True,
                              hypothesis_family=spec["hypothesis_family"], **run_study.THRESHOLDS)
        self.assertEqual((row["study_s"], row["alpha_s"], row["prior_trials_total"]), (1, 0.05, 0))
        self.assertEqual(row["params_hash"], registry.params_digest(run_study.build_design()))

    def test_print_reservation(self):
        out = subprocess.run([sys.executable, "-B", run_study.__file__, "--print-reservation"], check=True,
                             capture_output=True, text=True, cwd=tempfile.gettempdir()).stdout
        self.assertEqual(json.loads(out), json.loads(json.dumps(run_study.reservation())))

    def test_main_uses_the_host_study_number(self):
        env = {"HARNESS_STUDY_S": "1", "HARNESS_CODE_VERSION": "0123456789abcdef" * 2 + "01234567"}
        result = dict.fromkeys(("verdict", "lead", "actionable_change", "restrictions", "ledger_head"))
        with mock.patch.dict(os.environ, env), mock.patch.object(sys, "argv", ["run_study.py"]), \
                mock.patch.object(run_study, "run_prop_study", return_value=result) as run:
            self.assertEqual(run_study.main(), 0)
        (study_id, grid, *_), kwargs = run.call_args
        self.assertIsNone(grid)
        self.assertEqual(_sanitize_text(study_id), study_id)
        self.assertEqual((kwargs["study_s"], kwargs["B"], kwargs["symbol"]), (1, 2000, "MGC"))


class SignalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grid = synthetic.mgc_grid(260, share=0.4, seed=11, start="2023-10-02", steps=6)
        cls.events = {a: strategy.generate_events(cls.grid, MGC, p) for a, p in ARMS.items()}

    def test_event_bounds(self):
        for arm, ev in self.events.items():
            with self.subTest(arm):
                self.assertGreater(len(ev), 50)
                self.assertEqual(ev.dtype, np.int64)
                day, dec, _, side, stop, target, exit_m = ev.T
                self.assertTrue(((dec >= 885) & (dec <= 1135)).all())
                self.assertTrue(((stop >= 14) & (stop <= 37)).all())
                self.assertTrue((target >= 1.5 * stop - 1).all() and (target <= ARMS[arm]["target_r"] * stop).all())
                self.assertTrue(np.isin(exit_m, strategy.EXIT_SLOTS).all() and (exit_m - dec >= 60).all())
                self.assertFalse(self.grid.is_shortened[day].any())
                self.assertLessEqual(np.bincount(day).max(), strategy.MAX_SIGNALS)
                same = np.diff(day) == 0
                self.assertTrue((np.diff(dec)[same] >= strategy.COOLDOWN_M).all())
                self.assertEqual(set(side), {-1, 1})
                lucid.validate_generic_events(ev, self.grid)
                for d, m, s in zip(day, dec, side):     # recompute VWAP independently, in points
                    b = slice(1, m + 1)
                    typical = (self.grid.H[d, b] + self.grid.L[d, b] + self.grid.C[d, b]) / 3
                    vwap = np.average(typical, weights=self.grid.V[d, b])
                    self.assertEqual(s, -np.sign(self.grid.C[d, m] - vwap))

    def test_parameters_are_monotonic(self):
        n = {a: len(e) for a, e in self.events.items()}
        self.assertGreater(n["s20_r2"], n["s30_r2"])
        near, far = self.events["s20_r2"], self.events["s20_r3"]
        np.testing.assert_array_equal(near[:, :5], far[:, :5])
        self.assertTrue((far[:, 5] >= near[:, 5]).all() and (far[:, 5] > near[:, 5]).any())

    def test_shift_invariance(self):
        for arm, params in ARMS.items():
            for ticks in (12_347, -7_001, 1):
                with self.subTest(arm=arm, ticks=ticks):
                    moved = strategy.generate_events(shifted(self.grid, ticks), MGC, params)
                    np.testing.assert_array_equal(moved, self.events[arm])

    def test_causality_on_every_arm(self):
        for arm, params in ARMS.items():
            with self.subTest(arm):
                probes = lucid.verify_causality_suite(self.grid, MGC, strategy.generate_events, params)
                self.assertGreaterEqual(probes["nan_truncated_probes"], 5)
                ev = self.events[arm]
                for d, m in ev[[3, -3], :2]:
                    for probe in (m - 1, m, m + 1):
                        lucid.assert_causal_strategy(self.grid, MGC, strategy.generate_events, params,
                                                     probe_day=int(d), probe_m=int(probe))
                        lucid.assert_truncated_future_causal(self.grid, MGC, strategy.generate_events, params,
                                                             probe_day=int(d), probe_m=int(probe))

    def test_peeking_version_is_caught(self):
        def peek(grid, instrument, params):
            ev = strategy.generate_events(grid, instrument, params)
            later = grid.C[ev[:, 0], ev[:, 1] + 5]
            return ev[ev[:, 3] * (later - grid.C[ev[:, 0], ev[:, 1]]) > 0]

        d, m = self.events["s30_r2"][len(self.events["s30_r2"]) // 2, :2]
        with self.assertRaises(AssertionError):
            for probe in (m - 1, m, m + 1):
                lucid.assert_causal_strategy(self.grid, MGC, peek, ARMS["s30_r2"], probe_day=int(d), probe_m=int(probe))
                lucid.assert_truncated_future_causal(self.grid, MGC, peek, ARMS["s30_r2"], probe_day=int(d), probe_m=int(probe))

    def test_missing_bars_and_volume(self):
        grid = replace(self.grid, **{k: getattr(self.grid, k).copy() for k in "OHLCV"})
        gone = np.random.default_rng(5).random(grid.C.shape) < 0.05
        for k in "OHLCV":
            getattr(grid, k)[gone] = np.nan
        ev = strategy.generate_events(grid, MGC, ARMS["s30_r2"])
        self.assertGreater(len(ev), 50)
        self.assertFalse(gone[ev[:, 0], ev[:, 1]].any())
        grid.V[:] = np.nan
        self.assertEqual(len(strategy.generate_events(grid, MGC, ARMS["s30_r2"])), 0)


class HandTests(unittest.TestCase):
    def signal_session(self):
        """Eleven sessions with a 200-tick range, then +100 ticks by minute 990 and a slow fade."""
        f = flat_grid(12)
        f["H"][:11, 1000] += 100
        f["L"][:11, 1000] -= 100
        close = np.zeros(1381)
        close[941:991] = 2 * np.arange(1, 51)
        close[991:1001] = 100 - np.array([2, 3, 4, 5, 6, 7, 8, 9, 10, 11])
        close[1001:] = 89
        opened = np.r_[0, close[:-1]]
        for k, v in dict(O=opened, H=np.maximum(opened, close), L=np.minimum(opened, close), C=close).items():
            f[k][11, 1:] = 20_000 + v[1:]
        f["V"][11, 941:] = 1.0
        return in_points(f)

    def test_signal_by_hand(self):
        # At 09:40 CT (minute 1000) the close is +89 against a VWAP near 0 and a 200-tick scale: stretch 0.445.
        # The six 5-minute ranges are 5, 6, 10, 10, 10, 10, a noise unit of 8.5, so the 14-tick floor binds.
        grid = self.signal_session()
        for arm, target in (("s30_r2", 28), ("s30_r3", 42)):
            np.testing.assert_array_equal(strategy.generate_events(grid, MGC, ARMS[arm]),
                                          [[11, 1000, 1, -1, 14, target, 1080]])
        self.assertEqual(len(strategy.generate_events(grid, MGC, {"stretch_min": 0.45, "target_r": 2.0})), 0)

    def test_no_trade_on_a_short_session(self):
        grid = self.signal_session()
        short = np.arange(12) == 11
        grid = replace(grid, is_shortened=short, session_end=np.where(short, 1230, 1380))
        self.assertEqual(len(strategy.generate_events(grid, MGC, ARMS["s30_r2"])), 0)

    def trade(self, bars, *, slip=2, stop_first=True, end=1380, exit_m=1080):
        """Long, 20-tick stop, 40-tick target. Minute 1001 opens at 2000.0. Returns ticks, reason, exit minute."""
        f = flat_grid(1)
        for m, ohlc in bars.items():
            for k, v in zip("OHLC", ohlc):
                f[k][0, m] = round(v / MGC.tick_size)
        f["session_end"][:] = end
        grid = in_points(f)
        tape = lucid.build_phase1_tape(grid, np.ones(1), np.array([[0, 1000, 1, 1, 20, 40, exit_m]]), mode="standalone")
        P, _, _ = lucid.price_phase1_tape(grid, np.ones(1), *tape, dict(rt_fee=2.58, slip_ticks=slip, stop_first=stop_first),
                                          warmup_end_date=grid.dates[0], max_micros=40, instrument=MGC)
        return round(P[0, 2] / MGC.tick_size), int(P[0, 3]), int(P[0, 1])

    def test_six_trades_by_hand(self):
        # Two ticks of slippage fill the entry at 2000.2, so the stop is 1998.2 and the target 2004.2.
        both = {1005: (2000.0, 2004.3, 1998.2, 2000.0)}
        self.assertEqual(self.trade({1005: (2000.0, 2004.3, 2000.0, 2004.0)}), (40, 2, 1005))       # target, no slip
        self.assertEqual(self.trade({1005: (2000.0, 2004.2, 2000.0, 2004.0)}), (-4, 3, 1080))       # touched, not through
        self.assertEqual(self.trade({1005: (2000.0, 2000.0, 1998.2, 1999.0)}), (-22, 1, 1005))      # stop, 1998.0
        self.assertEqual(self.trade({1005: (1997.0, 1997.5, 1996.0, 1997.0)}), (-34, 1, 1005))      # gap, 1996.8
        self.assertEqual(self.trade(both), (-22, 1, 1005))
        self.assertEqual(self.trade(both, stop_first=False), (40, 2, 1005))
        self.assertEqual(self.trade({1080: (2000.0, 2001.0, 2000.0, 2001.0)}), (6, 3, 1080))        # timed, 2000.8
        self.assertEqual(self.trade({1070: (2000.0, 2001.0, 2000.0, 2001.0)}, end=1070, exit_m=1070), (6, 3, 1070))

    def test_contract_scaling(self):
        def micros(stop, room=2000.0, risk=0.075):
            return _funded_size(stop * 0.1, np.inf, 0.0, room, risk, 0.20, 100.0, 40, 2.0, 2.58, 0.1, 10.0)[0]

        self.assertEqual([micros(s) for s in (14, 25, 37, 38, 75, 100, 150)], [10, 6, 4, 3, 2, 1, 1])
        self.assertEqual(micros(37, room=2900.0, risk=0.10), 7)


class NullTests(unittest.TestCase):
    def test_no_edge_without_reversion(self):
        ticks = []
        for seed in range(301, 307):
            grid = synthetic.mgc_grid(share=0.0, seed=seed)
            yard = np.ones(len(grid.days))
            tape = lucid.build_phase1_tape(grid, yard, strategy.generate_events(grid, MGC, ARMS["s30_r3"]), mode="standalone")
            P, _, _ = lucid.price_phase1_tape(grid, yard, *tape, dict(rt_fee=2.58, slip_ticks=0),
                                              warmup_end_date=grid.dates[20], max_micros=40, instrument=MGC)
            ticks.append(np.rint(P[one_micro_trades(tape[1], P), 2] / MGC.tick_size))
        ticks = np.concatenate(ticks)
        self.assertGreater(len(ticks), 3000)
        self.assertLess(abs(ticks.mean()), 4 * ticks.std() / len(ticks) ** 0.5)


class StudyTests(unittest.TestCase):
    def test_full_runner(self):
        """Causality, shift check, every cost scenario, ledger, report and MNQ diagnostics, on a small B."""
        grid = synthetic.mgc_grid(share=0.8, seed=21, steps=4)
        for k in "OHLCV":                               # one session without an exit bar must be screened out
            getattr(grid, k)[300, 1080] = np.nan
        self.assertFalse(grid.is_shortened[300])
        env = {k: "" for k in ("HARNESS_RESERVATION_ID", "HARNESS_STUDY_S", "HARNESS_CODE_VERSION")}
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, env):
            ledger, report = Path(tmp) / "trials.jsonl", Path(tmp) / "report.md"
            r = prop_bridge.run_prop_study(
                "synthetic_mgc_reversion", grid, strategy.generate_events, ARMS, run_study.GRID_LAYOUT, study_s=1,
                mnq_grid=synthetic.mnq_grid(), ledger_path=ledger, report_out=report, git_sha="synthetic",
                allow_small_b_synthetic=True, **run_study.SCOPE, **run_study.THRESHOLDS, **{**run_study.CONTROLS, "B": 20})
            self.assertEqual(stats.TrialLedger(ledger).verify_chain(), r["ledger_head"])
            self.assertIn("MNQ diversification", report.read_text())
        self.assertEqual((r["n_trials"], r["alpha_s"], r["evidence_coverage"]), (4, 0.05, "PROVISIONAL_SINGLE_FEED"))
        self.assertFalse(r["actionable_change"])
        self.assertIn(grid.dates[300], r["dropped"]["primary"])
        for arm in ARMS:
            self.assertGreater(r["mnq_diagnostics"][arm]["aligned_sessions"], 700)
            self.assertIn("cond_pnl_on_mnq_losing_days", r["mnq_diagnostics"][arm])
        self.assertEqual({row["scenario"] for row in r["rows"]}, set(r["design"]["cost_scenarios"]))


if __name__ == "__main__":
    unittest.main()
