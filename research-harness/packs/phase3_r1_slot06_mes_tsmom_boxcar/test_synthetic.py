"""Checks on synthetic bars only. From research-harness/:

    PYTHONPATH=src:. python3 -B -m unittest -v packs.phase3_r1_slot06_mes_tsmom_boxcar.test_synthetic
"""
from contextlib import redirect_stdout
from dataclasses import replace
from functools import lru_cache
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import numpy as np

from harness import lucid_bridge, prop_bridge, registry
from harness.instruments import load_instrument
from packs.phase3_r1_slot06_mes_tsmom_boxcar import run_study, strategy
from packs.phase3_r1_slot06_mes_tsmom_boxcar.run_study import GRID_LAYOUT, PARAM_GRID, SCOPE, SETTINGS, THRESHOLDS
from packs.phase3_r1_slot06_mes_tsmom_boxcar.strategy import day_moves, generate_events, usual_range
from packs.phase3_r1_slot06_mes_tsmom_boxcar.synthetic_power import (
    base_screen, calendar_grid, fill_bars, price, unadjusted_tail)

MES = load_instrument("MES")
# Sessions in both eras, with holidays, half-days and a clock change in each.
SPANS = (("2023-06-01", "2023-12-29"), ("2025-04-01", "2026-01-30"))
ROLLS = ("2025-06-16", "2025-09-15", "2025-12-15")
SCENARIOS = prop_bridge.resolve_economics("boxcar", "MES")["cost_scenarios"]


@lru_cache
def primary():
    return fill_bars(calendar_grid(SPANS), seed=1, effect=1.0)


@lru_cache
def secondary():
    """The same market from 2025-05-20 as an unadjusted contract: each roll at 00:00 UTC lifts later prices 50 points."""
    return unadjusted_tail(primary(), ROLLS)


def shifted(grid, points):
    return replace(grid, **{f: getattr(grid, f) + points for f in ("O", "H", "L", "C")})


class ReservationTests(unittest.TestCase):
    def test_design_matches_the_mission(self):
        design = run_study.build_design()
        self.assertEqual((design["phase"], design["firm"], design["symbol"]), ("phase3", "boxcar", "MES"))
        self.assertEqual(design["hypothesis_family"], "mes_intraday_tsmom_boxcar")
        self.assertEqual(design["arms"]["mode"], "standalone")
        self.assertEqual((MES.tick_size, MES.point_value), (0.25, 5.0))
        self.assertEqual((design["B"], design["blocks"], design["horizon"]), (1000, [21, 63], 252))
        self.assertEqual(design["required_minutes"], list(range(1290, 1321)))
        self.assertEqual(design["thresholds"], THRESHOLDS)
        self.assertEqual(len(PARAM_GRID), 4)
        self.assertEqual(design["era_bounds"], prop_bridge.INDEX_ERAS)
        self.assertEqual({k: len({p[k] for p in PARAM_GRID.values()}) for k in next(iter(PARAM_GRID.values()))},
                         {"min_move_pts": 2, "stop_frac": 2})
        economics = design["economics"]
        self.assertEqual([economics[k] for k in ("n_slots", "eval_fee", "max_micros", "base_rt_fee", "stress_rt_fee",
                                                 "default_slippage_ticks")], [5, 145.0, 40, 1.88, 3.30, 1.0])

    def test_printed_reservation_is_admitted_as_study_one(self):
        out = io.StringIO()
        with redirect_stdout(out):
            run_study.main(["--print-reservation"])
        spec = json.loads(out.getvalue())
        self.assertEqual(spec.keys(), {"mechanism_key", "hypothesis_family", "delta_min", "max_ruin_prob", "max_outlay",
                                       "params"})
        self.assertEqual(registry.params_digest(spec["params"]), registry.params_digest(run_study.build_design()))
        with tempfile.TemporaryDirectory() as tmp:
            ledger = registry.Phase1Registry(Path(tmp) / "phase3_multi_instrument.jsonl", phase="phase3")
            row = ledger.reserve(spec.pop("mechanism_key"), spec.pop("params"), pack_id="test", code_version="0" * 40,
                                 dataset_hashes={"synthetic": "0"}, require_design=True, **spec)
        self.assertEqual((row["study_s"], row["alpha_s"], row["prior_trials_total"]), (1, 0.05, 0))

    def test_runner_binds_printed_design_to_host_feeds_and_pack_paths(self):
        sha = "a" * 40
        result = dict(verdict="KEEP", lead=GRID_LAYOUT[0][0], evidence_coverage="PROVISIONAL_PARTIAL_CONFIRMATION",
                      restrictions=["PROVISIONAL_PARTIAL_CONFIRMATION"], actionable_change=False, study_s=1,
                      alpha_s=0.05, ledger_head="test", mnq_diagnostics={"test": {"aligned_sessions": 75}})
        out = io.StringIO()
        with mock.patch.dict(os.environ, HARNESS_STUDY_S="1", HARNESS_CODE_VERSION=sha), redirect_stdout(out), \
                mock.patch.object(run_study, "run_prop_study", return_value=result) as runner:
            run_study.main([])
        runner.assert_called_once_with(
            f"{run_study.PACK.name}-s1-{sha}", None, generate_events, PARAM_GRID, GRID_LAYOUT,
            study_s=1, ledger_path=run_study.PACK / "ledger/trials.jsonl",
            report_out=run_study.PACK / "reports/study_report.md", **SCOPE, **THRESHOLDS, **SETTINGS)
        self.assertEqual(json.loads(out.getvalue()), result)

    def test_scoring_stops_without_a_host_reservation(self):
        ledger = run_study.PACK / "ledger/trials.jsonl"
        before = ledger.read_bytes() if ledger.exists() else None
        env = dict(HARNESS_STUDY_S="1", HARNESS_CODE_VERSION="0" * 40, HARNESS_RESERVATION_ID="", HARNESS_PHASE="phase3")
        with mock.patch.dict(os.environ, env), self.assertRaisesRegex(ValueError, "requires an open host reservation"):
            run_study.main([])
        self.assertEqual(ledger.read_bytes() if ledger.exists() else None, before)


class SignalTests(unittest.TestCase):
    def test_events_obey_the_execution_contract(self):
        for grid in (primary(), secondary()):
            for arm, params in PARAM_GRID.items():
                with self.subTest(arm=arm, feed=grid.price_adjustment):
                    events = generate_events(grid, MES, params)
                    self.assertGreater(len(events), 50)
                    self.assertEqual(events.dtype, np.int64)
                    lucid_bridge.validate_generic_events(events, grid, max_exit_m=1320)
                    self.assertEqual(len(np.unique(events[:, 0])), len(events))
                    self.assertFalse(grid.is_shortened[events[:, 0]].any())
                    self.assertTrue((events[:, 4] >= 16).all() and (events[:, 5] == 0).all())
                    self.assertTrue((events[:, 6] <= np.minimum(1320, grid.session_end[events[:, 0]])).all())
                    self.assertEqual(set(events[:, 3]), {-1, 1})

    def test_each_parameter_acts_in_its_registered_direction(self):
        grid = primary()
        tape = {arm: generate_events(grid, MES, p) for arm, p in PARAM_GRID.items()}
        for tight, wide in GRID_LAYOUT:
            np.testing.assert_array_equal(tape[tight][:, :4], tape[wide][:, :4])
            self.assertTrue((tape[wide][:, 4] >= tape[tight][:, 4]).all())
            self.assertGreater(tape[wide][:, 4].mean(), tape[tight][:, 4].mean())
        small, large = (set(tape[row[0]][:, 0]) for row in GRID_LAYOUT)
        self.assertLess(large, small)

    def test_adding_a_constant_changes_nothing(self):
        for grid in (primary(), secondary()):
            for params in PARAM_GRID.values():
                for ticks in (12347, -9001):
                    np.testing.assert_array_equal(generate_events(shifted(grid, ticks * MES.tick_size), MES, params),
                                                  generate_events(grid, MES, params))

    def test_threshold_and_stop_rounding_are_invariant_even_at_a_float_boundary(self):
        grid = calendar_grid((("2025-04-21", "2025-05-23"),))
        grid = replace(grid, **{k: np.full_like(grid.C, 4090.0) for k in ("O", "H", "L", "C")})
        grid.H[:, 1310] += 8.25  # half of 33 ticks rounds to 16 (nearest even)
        grid.C[-3:, 1290] += [14.75, -15, 15]
        grid.H[-1, 1290] += 15
        grid.H[-3, 1290] += 14.75
        grid.L[-2, 1290] -= 15
        for shift in (0.0, 0.1, 0.4, 12347 * MES.tick_size):
            events = generate_events(shifted(grid, shift), MES, PARAM_GRID["move15_stop050"])
            np.testing.assert_array_equal(events, [[23, 1290, 1, -1, 16, 0, 1320], [24, 1290, 1, 1, 16, 0, 1320]])
        grid.H[:, 1310] = 4090.25
        self.assertTrue((generate_events(grid, MES, PARAM_GRID["move15_stop080"])[:, 4] == 16).all())
        self.assertEqual(generate_events(grid, MES, PARAM_GRID["move25_stop080"]).shape, (0, 7))

    def test_an_interior_missing_low_is_screened_and_the_next_day_cannot_use_a_stale_close(self):
        raw = replace(primary(), L=primary().L.copy())
        raw.L[raw.dates.index("2023-10-02"), 1300] = np.nan
        screened = prop_bridge.screen_sessions(raw, max_exit_m=1365, required_minutes=SETTINGS["required_minutes"])
        self.assertNotIn("2023-10-02", screened.dates)
        moves = day_moves(screened)
        self.assertTrue(np.isnan(moves[screened.dates.index("2023-10-03")]))
        self.assertTrue(np.isfinite(moves[screened.dates.index("2023-10-04")]))

    def test_a_contract_roll_is_not_a_market_move(self):
        smooth = secondary()
        smooth = replace(smooth, **{f: getattr(primary(), f)[-len(smooth.days):] for f in ("O", "H", "L", "C")})
        np.testing.assert_array_equal(day_moves(secondary()), day_moves(smooth))
        with mock.patch.object(strategy, "_roll_offset", lambda grid: np.zeros(len(grid.days))):
            wrong = np.flatnonzero(np.nan_to_num(day_moves(secondary()) - day_moves(smooth)))
        self.assertEqual([smooth.dates[d] for d in wrong], list(ROLLS))

    def test_the_reference_is_the_last_stock_market_close(self):
        grid = primary()
        moves, day = dict(zip(grid.dates, day_moves(grid))), grid.dates.index
        for today, last, minute in (("2023-06-14", "2023-06-13", 1320),         # an ordinary day
                                    ("2023-09-05", "2023-09-01", 1320),         # stocks were shut on Labor Day
                                    ("2023-11-27", "2023-11-24", 1140)):        # half-day after Thanksgiving
            self.assertEqual(moves[today], grid.C[day(today), 1290] - grid.C[day(last), minute])
        self.assertTrue(np.isnan([moves["2023-09-04"], moves["2023-11-24"], moves[grid.dates[0]]]).all())
        # The second span starts 15 months after the first, so its first session has no recent close.
        self.assertTrue(np.isnan(moves["2025-04-01"]) and np.isfinite(moves["2025-04-02"]))

    def test_usual_range_uses_only_the_previous_twenty_full_sessions(self):
        grid = primary()
        ranges = grid.H[:, 1291:1321].max(axis=1) - grid.L[:, 1291:1321].min(axis=1)
        for day, value in enumerate(usual_range(grid)):
            history = [ranges[d] for d in range(day) if not grid.is_shortened[d]][-20:]
            if len(history) < 20:
                self.assertTrue(np.isnan(value))
            else:
                self.assertAlmostEqual(value, np.mean(history), places=9)

    def test_bad_parameters_are_refused(self):
        for params in ({"min_move_pts": 15.0}, {"min_move_pts": 15.0, "stop_frac": 0.0},
                       {"min_move_pts": np.inf, "stop_frac": 0.8}, {"min_move_pts": 25.0, "stop_frac": np.nan},
                       {"min_move_pts": 15.0, "stop_frac": 0.5, "target": 1}):
            with self.assertRaises(ValueError):
                generate_events(primary(), MES, params)


class CausalityTests(unittest.TestCase):
    def test_every_arm_on_both_feeds(self):
        for grid in (primary(), secondary()):
            for arm, params in PARAM_GRID.items():
                with self.subTest(arm=arm, feed=grid.price_adjustment):
                    receipt = lucid_bridge.verify_causality_suite(grid, MES, generate_events, params)
                    self.assertGreaterEqual(min(receipt.values()), 5)

    def test_peeking_strategies_fail(self):
        def knows_direction(grid, instrument, params):
            events = generate_events(grid, instrument, params)
            events[:, 3] = np.where(grid.C[events[:, 0], 1320] >= grid.C[events[:, 0], 1290], 1, -1)
            return events

        def needs_the_exit_bar(grid, instrument, params):
            events = generate_events(grid, instrument, params)
            return events[np.isfinite(grid.C[events[:, 0], 1320])]

        for peek in (knows_direction, needs_the_exit_bar):
            with self.subTest(peek.__name__), self.assertRaisesRegex(AssertionError, "ook-ahead"):
                lucid_bridge.verify_causality_suite(primary(), MES, peek, PARAM_GRID["move15_stop050"])


class HandWorkedTradeTests(unittest.TestCase):
    """MES at 5,000.00 with a 20-tick (5.00 point) stop. One point is $5 and a round trip costs $1.88."""

    def trade(self, bars, side=1, scenario="base", engine_target=0):
        """bars: {minute: (open, high, low, close)}, flat at 5,000 elsewhere. Returns exit minute, reason and net dollars."""
        grid = calendar_grid((("2025-06-02", "2025-06-03"),))
        grid = replace(grid, **{f: np.full(grid.C.shape, 5000.0) for f in ("O", "H", "L", "C", "V")})
        for minute, values in bars.items():
            for prices, value in zip((grid.O, grid.H, grid.L, grid.C), values):
                prices[1, minute] = value
        events = np.array([[1, 1290, 1, side, 20, engine_target, 1320]])
        paths = price(grid, events, scenario)
        net = prop_bridge._daily_net(grid, [1], events, paths, SCENARIOS[scenario]["rt_fee"])["2025-06-03"]
        return int(paths[0, 1]), int(paths[0, 3]), round(net, 2)

    def test_long_held_to_the_cash_close(self):                                 # +6.25 points
        self.assertEqual(self.trade({1320: (5000, 5006.25, 5000, 5006.25)}), (1320, 3, 29.37))

    def test_short_with_one_tick_of_slippage_each_way(self):                    # 4,999.75 to 4,995.25
        self.assertEqual(self.trade({1320: (5000, 5000, 4995, 4995)}, side=-1, scenario="track2_1x"), (1320, 3, 20.62))

    def test_stop(self):                                                        # low touches 4,995.00 exactly
        self.assertEqual(self.trade({1300: (5000, 5000, 4995, 4998)}), (1300, 1, -26.88))

    def test_low_one_tick_above_the_stop(self):
        self.assertEqual(self.trade({1300: (5000, 5000, 4995.25, 4998)}), (1320, 3, -1.88))

    def test_gap_through_the_stop(self):                                        # 5,000.25 in, 4,991.75 out
        self.assertEqual(self.trade({1300: (4992, 4993, 4990, 4991)}, scenario="track2_1x"), (1300, 1, -44.38))

    def test_stop_on_the_entry_bar(self):
        self.assertEqual(self.trade({1291: (5000, 5001, 4994, 5001)}), (1291, 1, -26.88))

    def test_stop_beats_the_timed_exit_on_the_last_bar(self):
        self.assertEqual(self.trade({1320: (5000, 5010, 4994, 5010)}), (1320, 1, -26.88))

    def test_stress_fee(self):
        self.assertEqual(self.trade({1320: (5000, 5006.25, 5000, 5006.25)}, scenario="stress_fee"), (1320, 3, 27.95))

    def test_engine_only_target_must_trade_through_and_stop_has_priority(self):
        # Artificial bracket for engine verification only. Every registered signal has zero target.
        self.assertEqual(self.trade({1292: (5000, 5005, 5000, 5000)}, engine_target=20), (1320, 3, -1.88))
        self.assertEqual(self.trade({1292: (5000, 5005.25, 5000, 5000)}, engine_target=20), (1292, 2, 23.12))
        both = {1292: (5000, 5005.25, 4995, 5000)}
        self.assertEqual(self.trade(both, engine_target=20), (1292, 1, -26.88))
        self.assertEqual(self.trade(both, engine_target=20, scenario="target_first"), (1292, 2, 23.12))

    def test_half_day_never_trades_even_if_late_bars_are_supplied(self):
        grid = replace(primary(), C=primary().C.copy())
        d = grid.dates.index("2023-11-24")
        self.assertEqual(grid.session_end[d], 1155)
        grid.C[d, 1290] = grid.C[d - 2, 1320] + 100.0
        for params in PARAM_GRID.values():
            self.assertNotIn(d, generate_events(grid, MES, params)[:, 0])


class MechanismTests(unittest.TestCase):
    def test_profit_appears_only_when_momentum_is_planted(self):
        for effect, expected in ((0.0, 0), (3.0, 1), (-3.0, -1)):
            grid = fill_bars(calendar_grid(), seed=7, effect=effect)
            events = generate_events(grid, MES, PARAM_GRID["move15_stop080"])
            ticks = price(grid, events)[:, 2] / MES.tick_size
            t = ticks.mean() / (ticks.std() / np.sqrt(len(ticks)))
            with self.subTest(effect=effect, t=round(t, 2)):
                self.assertEqual(np.sign(t) * (abs(t) > 3), expected)


class EndToEndTest(unittest.TestCase):
    def test_registered_study_on_synthetic_feeds(self):
        mnq = fill_bars(calendar_grid(SPANS, "MNQ"), seed=2, effect=0.0, level=17_000.0, daily_sd=230.0)
        mnq = replace(mnq, price_adjustment="unadjusted")
        # Force a missing MNQ date. Pairing by row number would now align the wrong trades.
        mnq.C[mnq.dates.index("2025-07-14"), 1095] = np.nan
        env = dict(HARNESS_RESERVATION_ID="", HARNESS_CODE_VERSION="", HARNESS_STUDY_S="1", HARNESS_PHASE="phase3")
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, env):
            report = Path(tmp) / "report.md"
            result = prop_bridge.run_prop_study(
                "synthetic", primary(), generate_events, PARAM_GRID, GRID_LAYOUT, study_s=1, git_sha="synthetic",
                ledger_path=Path(tmp) / "trials.jsonl", report_out=report, secondary_grid=secondary(), mnq_grid=mnq,
                allow_small_b_synthetic=True, **SCOPE, **THRESHOLDS, **{**SETTINGS, "B": 20})
            text = report.read_text()
        self.assertEqual((result["alpha_s"], result["n_trials"]), (0.05, 4))
        self.assertEqual(result["evidence_coverage"], "PROVISIONAL_PARTIAL_CONFIRMATION")
        self.assertEqual(result["restrictions"], ["PROVISIONAL_PARTIAL_CONFIRMATION", "SYNTHETIC"])
        self.assertFalse(result["actionable_change"])
        self.assertEqual(result["causality"].keys(), {"primary", "secondary"})
        self.assertEqual(result["dropped"]["mnq"], ["2025-07-14"])
        self.assertEqual(result["session_counts"]["confirmation"]["era_2020_2023"]["aligned_sessions"], 0)
        self.assertGreater(result["session_counts"]["confirmation"]["era_2024_2026"]["aligned_sessions"], 100)
        self.assertEqual(result["session_counts"]["confirmation"]["era_2024_2026"]["first"],
                         secondary().dates[SETTINGS["warmup_sessions"]])
        self.assertEqual({r["series"] for r in result["rows"]}, {"primary", "primary_overlap", "secondary"})
        self.assertEqual({r["arm"] for r in result["rows"]}, {"no_trade", *PARAM_GRID})
        self.assertEqual({r["scenario"] for r in result["rows"]}, set(SCENARIOS))
        self.assertEqual(result["mnq_diagnostics"].keys(), PARAM_GRID.keys())
        for diagnostics in result["mnq_diagnostics"].values():
            self.assertEqual(diagnostics["aligned_sessions"], len(primary().days) - SETTINGS["warmup_sessions"] - 1)
            self.assertGreater(diagnostics["mnq_days"], 0)
            self.assertIsNotNone(diagnostics["daily_net_corr"])
            self.assertGreater(diagnostics["mnq_losing_days"], 0)
            self.assertIsNotNone(diagnostics["cond_pnl_on_mnq_losing_days"])
            self.assertAlmostEqual(diagnostics["overlap_rate"], diagnostics["overlap_days"] / diagnostics["candidate_days"])
        self.assertIn("MNQ diversification", text)
        self.assertIn("PROVISIONAL_PARTIAL_CONFIRMATION", text)

        # The fast rejection in synthetic_power must give exactly the same base cash as the full study.
        design = result["design"]
        sessions, _ = prop_bridge._sessions({"primary": primary(), "secondary": secondary()}, design)
        policies, _ = lucid_bridge.resolve_arm_policies(PARAM_GRID)
        screen = base_screen(primary(), sessions["primary"], design, policies)
        for arm in PARAM_GRID:
            values = {r["era"]: r["mean"] for r in result["rows"]
                      if r["series"] == "primary" and r["scenario"] == "base" and r["L"] == 21 and r["arm"] == arm}
            self.assertEqual(screen[arm]["cash"], values)
            if not screen[arm]["eligible"]:
                self.assertFalse(result["verdicts"][arm]["verdict"].startswith("CHANGE"))


if __name__ == "__main__":
    unittest.main()
