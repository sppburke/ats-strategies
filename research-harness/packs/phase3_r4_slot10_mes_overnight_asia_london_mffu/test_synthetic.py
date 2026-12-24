"""Synthetic checks for the MES overnight pack. No market data is read."""

import contextlib
from dataclasses import replace
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import numpy as np

from harness import data, lucid_bridge, mffu_sim, prop_bridge, registry
from harness.instruments import load_instrument
from harness.optimizer import assert_causal_strategy
from harness.signals import compute_yardstick
from packs.phase3_r4_slot10_mes_overnight_asia_london_mffu import power_study, run_study
from packs.phase3_r4_slot10_mes_overnight_asia_london_mffu.strategy import generate_events, overnight_features


MES = load_instrument("MES")
BELOW, DEEP = (run_study.ARMS[a] for a in run_study.LAYOUT)


def flat_grid(first, last):
    """Every bar at 5,000.00, so a test only has to write the bars it cares about."""
    dates, end = power_study.sessions_between(first, last)
    outside = (np.arange(1381)[None, :] > end[:, None]) | (np.arange(1381)[None, :] == 0)
    bars = [np.where(outside, np.nan, 5000.0) for _ in range(4)]
    return data.BarGrid(np.array(dates, dtype="datetime64[D]").astype(np.int64), dates, *bars,
                        np.where(outside, np.nan, 100.0), ref=np.ones(len(dates), dtype=np.int64), session_end=end,
                        is_shortened=end < 1380, symbol="MES", price_adjustment="back_adjusted")


def trade(bars, *, day=0, decision=120, exit_m=210, stop=48, target=0, grid=None, **scenario):
    """Fill one long on the MFFU funded path. Returns (entry, exit, reason, gross ticks)."""
    grid = grid or flat_grid("2024-03-04", "2024-03-08")
    for (field, m), price in bars.items():
        getattr(grid, field)[day, m] = price
    events = np.array([[day, decision, 1, 1, stop, target, exit_m]], dtype=np.int64)
    yard = compute_yardstick(grid)
    eo, E, flags, names = lucid_bridge.build_phase1_tape(grid, yard, events, mode="standalone")
    paths, _, _ = lucid_bridge.price_phase1_tape(
        grid, yard, eo, E, flags, names, dict(dict(rt_fee=1.90, slip_ticks=0), **scenario),
        warmup_end_date=grid.dates[0], max_exit_m=1325, max_micros=30, instrument=MES,
        news_flatten_m=mffu_sim.news_flatten_m(grid.dates, E, grid.O))
    return paths[0, 4], paths[0, 5], int(paths[0, 3]), round(paths[0, 2] / 0.25)


def staged_grid(final_move, width):
    """Twenty-one sessions of moves +40, -40 ticks, then one session with a chosen move. Mean 0, mean size 40."""
    grid = flat_grid("2024-01-29", "2024-02-28")
    for d in range(len(grid.dates)):
        move = final_move if d == 21 else (40 if d % 2 else -40)
        grid.C[d, 120] = 5000.0 + move * 0.25
        grid.H[d, 400], grid.L[d, 400] = 5000.0 + width * 0.25, 5000.0
        grid.H[d, 120], grid.L[d, 120] = max(5000.0, grid.C[d, 120]), 5000.0
    return grid


def decisions(grid, params, day=21):
    events = generate_events(grid, MES, params)
    return events[events[:, 0] == day].tolist()


def peeking_events(grid, instrument, params):
    """Reads the close ninety minutes after the decision."""
    close = grid.C.copy()
    close[:, 120] = grid.C[:, 210]
    return generate_events(replace(grid, C=close), instrument, params)


class HandWorkedTrades(unittest.TestCase):
    def test_timed_exit(self):
        bars = {("O", 121): 5000.25, ("C", 210): 5004.00}
        self.assertEqual(trade(bars), (5000.25, 5004.00, 3, 15))
        self.assertEqual(trade(bars, slip_ticks=2.0), (5000.75, 5003.50, 3, 11))

    def test_stop_fills_at_its_price(self):
        self.assertEqual(trade({("L", 140): 4988.00}), (5000.00, 4988.00, 1, -48))
        self.assertEqual(trade({("L", 140): 4988.25})[2:], (3, 0))

    def test_gap_through_the_stop_fills_at_the_open(self):
        self.assertEqual(trade({("O", 140): 4985.00, ("L", 140): 4984.00}), (5000.00, 4985.00, 1, -60))

    def test_target_needs_one_tick_through(self):
        self.assertEqual(trade({("H", 150): 5010.25}, target=40), (5000.00, 5010.00, 2, 40))
        self.assertEqual(trade({("H", 150): 5010.00}, target=40)[2:], (3, 0))

    def test_bar_touching_both_counts_the_stop_first(self):
        bars = {("H", 155): 5010.25, ("L", 155): 4988.00}
        self.assertEqual(trade(bars, target=40)[2:], (1, -48))
        self.assertEqual(trade(bars, target=40, stop_first=False)[2:], (2, 40))

    def test_half_day_trades_both_windows_and_lends_no_last_hour(self):
        grid = flat_grid("2024-06-03", "2024-07-05")
        half = grid.dates.index("2024-07-03")
        self.assertEqual(grid.session_end[half], 1155)
        self.assertEqual(trade({("C", 570): 5002.00}, grid=grid, day=half, decision=480, exit_m=570)[2:], (3, 8))
        grid.C[half - 1, 1380] = 4995.00
        move, _ = overnight_features(grid, 0.25)
        self.assertEqual(move[half:half + 3].tolist(), [-20.0, -20.0, -20.0])


class DecisionRule(unittest.TestCase):
    def test_threshold_boundaries(self):
        for move, below, deep in ((1, 0, 0), (0, 2, 0), (-19, 2, 0), (-20, 2, 2), (-90, 2, 2)):
            grid = staged_grid(move, 100)
            counts = [len(decisions(grid, p)) for p in (BELOW, DEEP)]
            with self.subTest(move=move):
                # Day 21 looks back over sessions 1..20: ten moves of +40 and ten of -40.
                self.assertEqual(counts, [below, deep])

    def test_event_rows_and_stop_clamp(self):
        for width, stop in ((100, 48), (150, 60), (250, 76)):
            with self.subTest(width=width):
                self.assertEqual(decisions(staged_grid(-50, width), BELOW),
                                 [[21, 120, 1, 1, stop, 0, 210], [21, 480, 2, 1, stop, 0, 570]])

    def test_deeper_discount_and_wider_stop_are_monotonic(self):
        grid = power_study.synthetic_grid(3, first="2023-01-01", last="2023-12-31")
        previous = None
        for discount in (0.0, 0.25, 0.5, 1.0):
            days = {tuple(e) for e in generate_events(grid, MES, dict(BELOW, discount=discount)).tolist()}
            if previous is not None:
                self.assertLess(days, previous)
            previous = days
        stops = [generate_events(grid, MES, dict(BELOW, stop_frac=f))[:, 4] for f in (0.3, 0.4, 0.6, 0.9)]
        for narrow, wide in zip(stops, stops[1:]):
            self.assertTrue((narrow <= wide).all())
        self.assertTrue(all(48 <= s.min() and s.max() <= 76 for s in stops))

    def test_no_overlap_with_us_news_or_cash_hours(self):
        grid = power_study.synthetic_grid(4, first="2025-11-01")
        events = generate_events(grid, MES, BELOW)
        self.assertLessEqual(events[:, 6].max(), 570)
        self.assertTrue((mffu_sim.news_flatten_m(grid.dates, events, grid.O) > events[:, 6]).all())


class CausalityAndInvariance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grid = power_study.synthetic_grid(5, first="2023-01-01", last="2023-08-31")

    def probes(self):
        events = generate_events(self.grid, MES, DEEP)
        first, last = int(events[0, 0]), int(events[-1, 0])
        half = int(np.flatnonzero(self.grid.is_shortened)[-1])
        end = len(self.grid.dates) - 1
        return [(first, 119), (first, 120), (first, 121), (last, 480), (last, 569), (half, 120), (0, 700), (end, 120)]

    def test_no_arm_sees_a_later_bar(self):
        for params in (BELOW, DEEP):
            for day, m in self.probes():
                with self.subTest(params=params["discount"], day=day, m=m):
                    assert_causal_strategy(self.grid, MES, generate_events, params, probe_day=day, probe_m=m)
                    lucid_bridge.assert_truncated_future_causal(self.grid, MES, generate_events, params,
                                                                probe_day=day, probe_m=m)

    def test_a_peeking_version_fails_both_probes(self):
        day, m = map(int, peeking_events(self.grid, MES, BELOW)[0, :2])
        with self.assertRaises(AssertionError):
            assert_causal_strategy(self.grid, MES, peeking_events, BELOW, probe_day=day, probe_m=m)
        with self.assertRaises(AssertionError):
            lucid_bridge.assert_truncated_future_causal(self.grid, MES, peeking_events, BELOW, probe_day=day, probe_m=m)

    def test_whole_tick_shifts_change_nothing(self):
        def moved(points):
            return replace(self.grid, **{k: getattr(self.grid, k) + points for k in ("O", "H", "L", "C")})

        for params in (BELOW, DEEP):
            base = generate_events(self.grid, MES, params)
            self.assertGreater(len(base), 40)
            for ticks in (12_347, -12_347):
                np.testing.assert_array_equal(base, generate_events(moved(ticks * 0.25), MES, params))
            # Half-tick levels are where a round-half-to-even rule would break.
            np.testing.assert_array_equal(generate_events(moved(0.125), MES, params),
                                          generate_events(moved(0.125 + 12_347 * 0.25), MES, params))

    def test_contract_rolls_do_not_change_decisions(self):
        primary = power_study.synthetic_grid(6, first="2025-03-01")
        raw = power_study.unadjusted_twin(primary)
        self.assertGreater(np.abs(np.diff(raw.O[:, 1] - primary.O[-len(raw.dates):, 1])).max(), 50)

        def by_date(grid):
            return {(grid.dates[e[0]], *e[1:]) for e in generate_events(grid, MES, BELOW).tolist()}

        warm = raw.dates[21]
        self.assertEqual({e for e in by_date(primary) if e[0] >= warm}, by_date(raw))


class Reservation(unittest.TestCase):
    def test_printed_design_is_admitted_and_verified(self):
        printed = subprocess.run([sys.executable, "-B", str(run_study.PACK / "run_study.py"), "--print-reservation"],
                                 check=True, capture_output=True, text=True).stdout
        design = json.loads(printed)
        self.assertEqual(registry.params_digest(design), registry.params_digest(run_study.reservation()))
        with power_study.admitted({}) as (row, ledger):
            self.assertEqual((row["study_s"], row["alpha_s"], row["min_B"]), (1, 0.05, 1000))
            self.assertEqual(row["params_hash"], registry.params_digest(design))
            info = prop_bridge._verify_reservation(run_study.reservation(), 1, "0" * 40, ledger)
            self.assertEqual(info["reservation_id"], row["reservation_id"])
            with self.assertRaisesRegex(ValueError, "params_hash"):
                prop_bridge._verify_reservation(dict(run_study.reservation(), B=1000), 1, "0" * 40, ledger)

    def test_main_runs_the_host_bound_study(self):
        done = dict.fromkeys(("lead", "verdict", "actionable_change", "restrictions", "ledger_head"))
        with (mock.patch.object(run_study, "run_prop_study", return_value=done) as call,
              mock.patch.dict(os.environ, HARNESS_STUDY_S="1"), mock.patch.object(sys, "argv", ["run_study.py"]),
              contextlib.redirect_stdout(io.StringIO())):
            run_study.main()
        self.assertIsNone(call.call_args.args[1])
        self.assertEqual(call.call_args.kwargs["ledger_path"], run_study.PACK / "ledger" / "trials.jsonl")
        self.assertEqual((call.call_args.kwargs["study_s"], call.call_args.kwargs["B"]), (1, 2000))

    def test_design_matches_the_mission(self):
        design = run_study.reservation()
        self.assertEqual((design["firm"], design["symbol"], design["B"]), ("mffu", "MES", 2000))
        self.assertEqual(design["era_bounds"], prop_bridge.INDEX_ERAS)
        costs = design["cost_scenarios"]
        self.assertEqual([costs["base"]["rt_fee"], costs["stress_fee"]["rt_fee"]], [1.90, 3.30])
        self.assertEqual([costs[k]["slip_ticks"] for k in ("track2_1x", "track2_2x")], [1.0, 2.0])


class FullPipeline(unittest.TestCase):
    def test_merged_windows_price_like_minute_bars(self):
        minute = power_study.synthetic_grid(7, 20.0, first="2023-01-01", last="2024-06-30")
        gross = []
        for grid in (minute, power_study.merge_windows(minute)):
            events = generate_events(grid, MES, BELOW)
            yard = compute_yardstick(grid)
            eo, E, flags, names = lucid_bridge.build_phase1_tape(grid, yard, events, mode="standalone")
            paths, _, _ = lucid_bridge.price_phase1_tape(grid, yard, eo, E, flags, names, dict(rt_fee=1.9, slip_ticks=0),
                                                         warmup_end_date=grid.dates[21], instrument=MES, max_micros=30)
            gross.append(paths[:, 2] / 0.25)
        self.assertEqual(len(gross[0]), len(gross[1]))
        # A one-minute bar may open one tick beyond a stop. Nothing else can differ.
        self.assertLessEqual(np.abs(gross[0] - gross[1]).max(), 1)

    def test_run_prop_study_matches_the_power_scorer(self):
        feeds = power_study.synthetic_feeds(0, 20.0)
        with tempfile.TemporaryDirectory() as tmp:
            ledger, report = Path(tmp) / "trials.jsonl", Path(tmp) / "report.md"
            result = run_study.run("synthetic-full-pipeline", ledger, primary_grid=feeds["primary"], B=48,
                                   secondary_grid=feeds["secondary"], mnq_grid=feeds["mnq"], git_sha="synthetic",
                                   allow_small_b_synthetic=True, report_out=report)
            self.assertEqual(result["n_trials"], 2)
            self.assertEqual(result["ledger_head"], prop_bridge.stats.TrialLedger(ledger).verify_chain())
            self.assertIn("PROVISIONAL_PARTIAL_CONFIRMATION", report.read_text())
        self.assertTrue(power_study.compare(power_study.score(feeds, B=48), result)["identical"])
        self.assertLessEqual({"PROVISIONAL_PARTIAL_CONFIRMATION", "PROVISIONAL_INCOMPLETE_NEWS", "SYNTHETIC"},
                             set(result["restrictions"]))
        self.assertFalse(result["actionable_change"])
        self.assertGreater(result["session_counts"]["confirmation"]["era_2024_2026"]["aligned_sessions"], 250)
        self.assertEqual(result["session_counts"]["confirmation"]["era_2020_2023"]["aligned_sessions"], 0)


if __name__ == "__main__":
    unittest.main()
