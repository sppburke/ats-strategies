"""Synthetic checks. Run as a module with --power for the longer planning experiment."""
import contextlib
from dataclasses import replace
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from . import run_study, strategy
from harness import data, lucid_bridge, mffu_sim, optimizer, prop_bridge, registry, signals, stats
from harness.instruments import load_calendar, load_instrument

MNQ = load_instrument("MNQ")
CALENDAR = load_calendar(MNQ.calendar_name)
INCUMBENT = "incumbent_mffu_v3"


def trading_dates(first, until):
    days = np.arange(first, until, dtype="datetime64[D]")
    return days[np.is_busday(days, holidays=sorted(CALENDAR.full_holidays))].astype(str).tolist()


def flat_grid(dates):
    days = np.array(dates, dtype="datetime64[D]").astype(np.int64)
    end = np.array([CALENDAR.session_end(d) for d in dates], dtype=np.int64)
    minutes = np.arange(data.LAST_M + 1)
    active = (minutes > 0) & (minutes <= end[:, None])
    prices = np.where(active, 15000., np.nan)
    return data.BarGrid(days, dates, prices.copy(), prices.copy(), prices.copy(), prices,
                        np.where(active, 100., np.nan),
                        np.array([data._reference_minute(int(d)) for d in days], dtype=np.int64),
                        end, end < data.LAST_M, dataset_id="synthetic_mnq")


def noisy_grid(dates, seed, drift):
    """Tick bars with persistent volatility and a hidden day-specific direction."""
    grid = flat_grid(dates)
    rng = np.random.default_rng(seed)
    n = len(dates)
    minute = np.arange(1, data.LAST_M + 1)
    sigma = np.select([minute <= 540, minute <= 865, minute <= 930, minute <= 990,
                       minute <= 1260, minute <= 1320], [1.5, 2.5, 4., 8., 4.5, 6.], default=2.5)
    scale = rng.normal(size=n)
    for i in range(1, n):
        scale[i] = .9 * scale[i - 1] + np.sqrt(.19) * scale[i]
    scale = np.exp(.3 * scale[:, None])
    # Each segment gets the same latent direction. Its total drift is a
    # multiple of that segment's diffusion SD, before tick rounding.
    drift_rate = np.zeros_like(sigma)
    for section in (minute <= 865, (minute > 930) & (minute <= 1320)):
        drift_rate[section] = np.linalg.norm(sigma[section]) / section.sum()
    delta = rng.normal(size=(n, len(minute))) * sigma
    delta += drift * rng.normal(size=(n, 1)) * drift_rate
    shock_days = np.flatnonzero(rng.random(n) < .1)
    delta[shock_days, rng.integers(0, 1320, len(shock_days))] += rng.normal(0, 35, len(shock_days))
    delta = np.rint(delta * scale / MNQ.tick_size) * MNQ.tick_size
    # Stitch the sessions together with a random maintenance gap.
    delta[~np.isfinite(grid.C[:, 1:])] = 0
    gap = np.rint(rng.normal(0, 12, n) / MNQ.tick_size) * MNQ.tick_size
    net = delta.sum(axis=1)
    start = 15000 + np.cumsum(gap) + np.cumsum(net) - net
    close = start[:, None] + np.cumsum(delta, axis=1)
    opens = close - delta
    high = np.maximum(opens, close)
    low = np.minimum(opens, close)
    for values, sign in ((high, 1), (low, -1)):
        wick = np.abs(rng.normal(size=delta.shape)) * .45 * scale * sigma
        values += sign * np.rint(wick / MNQ.tick_size) * MNQ.tick_size
    for bars, values in zip((grid.O, grid.H, grid.L, grid.C), (opens, high, low, close)):
        np.copyto(bars[:, 1:], values, where=np.isfinite(bars[:, 1:]))
    grid.V[:, 1:] *= sigma
    return grid


def price(grid, events, scenario="base"):
    """The same incumbent and candidate tapes, fees and news limits as the prop bridge."""
    yard = signals.compute_yardstick(grid)
    tape = lucid_bridge.build_phase1_tape(grid, yard, events,
                                         mode="incumbent" if events is None else "standalone")
    design = run_study.build_design()
    economics = design["economics"]
    eo, decisions, _, _ = tape
    paths, ev, _ = lucid_bridge.price_phase1_tape(
        grid, yard, *tape, design["cost_scenarios"][scenario],
        warmup_end_date=grid.dates[min(design["warmup_sessions"], len(grid.dates) - 1)],
        max_exit_m=economics["max_exit_m"], max_micros=economics["max_micros"], instrument=MNQ,
        news_flatten_m=mffu_sim.news_flatten_m(grid.dates, decisions, grid.O))
    return yard, eo, decisions, paths, ev


def paired_cells(grid, draws, seed, scenario):
    """Planning only. Pair all arms with v3 and zero on both primary block lengths."""
    design = run_study.build_design()
    idx = np.arange(len(grid.days))
    dates = np.array(grid.dates)
    years = {}
    for i, (era, (start, stop)) in enumerate(design["era_bounds"].items()):
        active = idx[(idx >= design["warmup_sessions"]) & (dates >= start) & (dates <= stop)]
        for length in design["blocks"]:
            years[era, length] = active[stats.era_bootstrap_paths(len(active), length, B=draws, seed=seed + i)]
    cash = {key: {} for key in years}
    rows = {key: {} for key in years}
    for arm, params in {INCUMBENT: None, **strategy.PARAM_GRID}.items():
        events = None if params is None else strategy.generate_events(grid, MNQ, params)
        args = price(grid, events, scenario)
        for key, paths in years.items():
            cash[key][arm], rows[key][arm] = lucid_bridge._simulate_fleet_matrix(
                paths, *args, mffu_sim.MffuPolicy(), simulate=mffu_sim.simulate_mffu_batch)
    return cash, rows


def detectable(delta, alpha):
    """Recenter the paired bootstrap errors on each possible replicate mean."""
    errors = delta - delta.mean(axis=0)
    passed = np.zeros(delta.shape, dtype=bool)
    for i, center in enumerate(delta):
        test = stats.romano_wolf_max_t(errors + center)
        passed[i] = ((center >= run_study.THRESHOLDS["delta_min"]) &
                     (test["lower"] > 0) & (test["p_adj"] <= alpha))
    return passed


def power_experiment():
    """Plug-in power of the two cash comparisons only, separately by block length."""
    dates = trading_dates("2019-07-01", "2026-08-01")
    seed = run_study.build_design()["seed"]
    alpha = registry.alpha_for_study(1)
    arms = list(strategy.PARAM_GRID)
    for drift, sample, scenario in ((0., seed, "base"), (.35, seed, "base"), (.8, seed, "base"),
                                    (.35, seed, "track2_1x"), (.35, seed + 100, "base")):
        print("price seed", sample, "scenario", scenario, flush=True)
        grid = noisy_grid(dates, sample, drift)
        cash, rows = paired_cells(grid, 399, seed + 1, scenario)
        for length in stats.BLOCKS:
            tests = []
            for era in prop_bridge.INDEX_ERAS:
                fleet_cash = cash[era, length]
                values = np.column_stack([fleet_cash[arm].mean(axis=1) for arm in arms + [INCUMBENT]])
                vs_inc = detectable(values[:, :-1] - values[:, -1:], alpha)
                vs_zero = detectable(values, alpha)[:, :-1]
                tests.append(vs_inc & vs_zero)
                risks = rows[era, length]
                print(drift, length, era, "cash/ruin/outlay/no_payout",
                      {k: tuple(round(r[field], 4) for field in ("mean", "p_ruin", "worst5_outlay", "p_zero_payouts"))
                       for k, r in risks.items()}, flush=True)
            joint = np.logical_and.reduce(tests)
            print(drift, length, "by_arm", joint.sum(axis=0), "any", joint.any(axis=1).sum(), flush=True)


def ramp(grid, day, side=1):
    """One tick every five minutes, from the open through the calendar close."""
    end = grid.session_end[day]
    levels = 15000. + side * MNQ.tick_size * (np.arange(end + 1) // 5)
    grid.O[day, 1:end+1] = levels[:-1]
    grid.C[day, 1:end+1] = levels[1:]
    grid.H[day, 1:end+1] = np.maximum(levels[:-1], levels[1:])
    grid.L[day, 1:end+1] = np.minimum(levels[:-1], levels[1:])


class TestSignal(unittest.TestCase):
    def setUp(self):
        self.grid = flat_grid(trading_dates("2026-01-02", "2026-01-30"))
        self.params = strategy.PARAM_GRID["c00_s35"]

    def decisions(self, params=None):
        return strategy.generate_events(self.grid, MNQ, self.params if params is None else params)

    def test_clock_transitions(self):
        winter = (180, 570, 960, 1080)
        gap = (240, 630, 960, 1140)
        summer = (240, 570, 960, 1080)
        for date, expected in (("2025-03-07", winter), ("2025-03-10", gap), ("2025-03-31", summer),
                               ("2025-10-24", summer), ("2025-10-27", gap), ("2025-11-03", winter)):
            self.assertEqual(strategy.look_minutes(date), expected)

    def test_both_sleeves_and_signs(self):
        for side in (1, -1):
            ramp(self.grid, 10, side)
            for params in strategy.PARAM_GRID.values():
                events = self.decisions(params)
                self.assertEqual(events.dtype, np.int64)
                expected = [[10, m, sleeve, side, 40, 0, end] for m, sleeve, end in
                            [(180, 1, 865), (570, 1, 865), (960, 2, 1320), (1080, 2, 1320)]]
                np.testing.assert_array_equal(events, expected)
                lucid_bridge.validate_generic_events(events, self.grid, max_exit_m=1325)

    def test_flat_empty_warmup_and_invalid_params(self):
        self.assertEqual(self.decisions().shape, (0, len(optimizer.GENERIC_EVENT_COLUMNS)))
        ramp(self.grid, 9)
        self.assertEqual(len(self.decisions()), 0)
        self.grid = flat_grid([])
        self.assertEqual(self.decisions().shape, (0, 7))
        for bad in (dict(stop_frac=0), dict(min_continuity=-1), dict(min_continuity=np.inf),
                    dict(stop_frac=np.nan), dict(extra=1)):
            with self.assertRaises(ValueError):
                self.decisions(self.params | bad)

    def test_sparse_path_jump_and_confirmation(self):
        ramp(self.grid, 10)
        self.grid.C[10, 1:150] = 15000.  # A single jump explains the entire pre-handoff move.
        self.assertNotIn(180, self.decisions()[:, 1])
        for gap in (slice(1, 6), 150, 180):
            ramp(self.grid, 10)
            self.grid.C[10, gap] = np.nan
            self.assertNotIn(180, self.decisions()[:, 1])
        ramp(self.grid, 10)
        self.grid.C[10, 180] = self.grid.C[10, 150] - .25
        self.assertNotIn(180, self.decisions()[:, 1])
        ramp(self.grid, 10)
        self.grid.C[10, 5] = np.nan  # Last available observation within bucket is still known.
        self.assertIn(180, self.decisions()[:, 1])

    def test_threshold_and_stop_monotonicity(self):
        # Sixteen rises and fourteen falls give 2/sqrt(30), between the floors.
        ramp(self.grid, 10)
        steps = np.array([.5, -.25] * 14 + [.5, .5])
        self.grid.C[10, 5:151:5] = 15000. + steps.cumsum()
        self.grid.H[:10, 800] += 50
        narrow, wide, strict, _ = [self.decisions(p) for p in strategy.PARAM_GRID.values()]
        self.assertEqual(narrow[0, 1], 180)
        self.assertNotIn(180, strict[:, 1])
        np.testing.assert_array_equal(narrow[:, :4], wide[:, :4])
        self.assertEqual((narrow[0, 4], wide[0, 4]), (70, 100))
        self.assertTrue(np.all(narrow[:, 4] <= wide[:, 4]))

    def test_range_history_uses_last_twenty_valid_windows(self):
        grid = flat_grid(trading_dates("2026-01-02", "2026-03-02"))
        grid.H[:, 800] += np.arange(len(grid.days))
        grid.H[3, 181:801] = np.nan  # Too little of the window traded.
        width = strategy.typical_range(grid, np.full(len(grid.days), 181), 865)
        self.assertTrue(np.isnan(width[:11]).all())
        self.assertEqual(width[11], 5.5)
        self.assertEqual(width[30], 19.5)  # days 10..29
        grid.H[30, 800] += 500
        self.assertEqual(strategy.typical_range(grid, np.full(len(grid.days), 181), 865)[30], 19.5)

    def test_shortened_sessions_keep_only_eligible_globex(self):
        dates = trading_dates("2020-12-01", "2020-12-22") + ["2021-04-02", "2024-07-03", "2025-01-09", "2026-01-19"]
        self.grid = flat_grid(dates)
        self.assertEqual(set(self.grid.session_end[-4:]), {915, 930, 1140, 1155})
        for d in range(-4, 0):
            ramp(self.grid, d)
        events = self.decisions()
        self.assertEqual(len(events), 8)
        self.assertTrue(np.all(events[:, 2] == strategy.GLOBEX))
        self.assertTrue(np.all(events[:, 6] == 865))

    def test_causality_invariance_and_input_integrity(self):
        grid = noisy_grid(self.grid.dates, 934, .35)
        ramp(grid, 10)
        shifted = replace(grid, price_adjustment="back_adjusted",
                          **{k: getattr(grid, k) + 12347 * MNQ.tick_size for k in "OHLC"})
        for params in strategy.PARAM_GRID.values():
            saved = params.copy()
            expected = strategy.generate_events(grid, MNQ, params)
            self.assertGreater(len(expected), 0)
            actual = strategy.generate_events(shifted, MNQ, params)
            np.testing.assert_array_equal(expected, actual)
            counts = lucid_bridge.verify_causality_suite(grid, MNQ, strategy.generate_events, params)
            self.assertGreaterEqual(min(counts.values()), 6)
            for m in strategy.look_minutes(grid.dates[10]):
                lucid_bridge.assert_truncated_future_causal(grid, MNQ, strategy.generate_events, params,
                                                            probe_day=10, probe_m=m)
            self.assertEqual(saved, params)

    def test_negative_control_catches_a_peek(self):
        ramp(self.grid, 10)

        def peek(grid, instrument, params):
            events = strategy.generate_events(grid, instrument, params)
            if grid.C[10, 181] > grid.C[10, 180]:
                events[0, 3] *= -1
            return events

        with self.assertRaisesRegex(AssertionError, "Look-ahead"):
            optimizer.assert_causal_strategy(self.grid, MNQ, peek, self.params, probe_day=10, probe_m=180)


class TestMffuExecution(unittest.TestCase):
    def single_order(self, grid, decision=960, side=1, target=0, scenario="base"):
        """Replay a single synthetic RTH order from fresh MFFU accounts."""
        econ = prop_bridge.resolve_economics("mffu", "MNQ")
        end = min(1320, grid.session_end[0], econ["max_exit_m"])
        order = np.array([[0, decision, 2, side, 40, target, end]], dtype=np.int64)
        yard, offsets, events, paths, ev = price(grid, order, scenario)
        funded, _ = mffu_sim._funded_day(0, offsets, events, paths, ev, mffu_sim._NEW)
        evaluation, _ = mffu_sim._eval_day(0, yard, offsets, events, ev, mffu_sim._NEW)
        return paths[0], ev, funded.confirmed_profit, evaluation.confirmed_profit

    def test_hand_priced_trades(self):
        # Each 40-tick stop risks $20. A fresh $2,000 cushion buys 7 funded or
        # 25 eval micros at 7.5% or 25% risk. Net per micro = $2/point less $1.90.
        # A positive native target exercises the bracket even though our signal uses zero.
        # name, side, target ticks, exit minute, exit bar OHLC, reason, exit price, points, net
        cases = [
            ("target", 1, 32, 962, (15000, 15008.25, 15000, 15000), 2, 15008, 8, 14.10),
            ("stop", -1, 0, 962, (15000, 15010, 15000, 15000), 1, 15010, -10, -21.90),
            ("gap", 1, 0, 962, (14985, 14987, 14983, 14986), 1, 14985, -15, -31.90),
            ("both", 1, 32, 962, (15000, 15009, 14989, 15000), 1, 14990, -10, -21.90),
            ("timed", 1, 0, 1320, (15000, 15004, 14999, 15003), 3, 15003, 3, 4.10),
            ("early", -1, 0, 1140, (15000, 15001, 14997, 14998), 3, 14998, 2, 2.10),
        ]
        for name, side, target, minute, ohlc, reason, price, points, net in cases:
            with self.subTest(case=name):
                grid = flat_grid(["2026-01-19" if name == "early" else "2026-01-20"])
                if name == "target":
                    grid.H[0, 961] = 15008  # Touch alone leaves the limit unfilled.
                grid.O[0, minute], grid.H[0, minute], grid.L[0, minute], grid.C[0, minute] = ohlc
                path, ev, funded, evaluation = self.single_order(grid, side=side, target=target)
                np.testing.assert_array_equal(ev.fills[0], [961, 15000])
                np.testing.assert_array_equal(path, [10, minute, points, reason, 15000, price])
                self.assertAlmostEqual(funded, 7 * net)
                self.assertAlmostEqual(evaluation, 25 * net)
                if name == "both":
                    alternate = self.single_order(grid, target=target, scenario="target_first")[0]
                    np.testing.assert_array_equal(alternate, [10, 962, 8, 2, 15000, 15008])

    def test_tier1_funded_only_and_late_fill(self):
        # FOMC at 1200. Decisions from 1194 through 1205 are blocked.
        # A 1193 decision also loses eligibility if the 1194 open is missing.
        for decision, first_open, funded_exit in (
            (1193, 1194, 1195), (1193, 1195, 0), (1194, 1195, 0),
            (1200, 1201, 0), (1205, 1206, 0), (1206, 1207, 1320),
        ):
            with self.subTest(decision=decision, first_open=first_open):
                grid = flat_grid(["2026-01-28"])
                for bars in (grid.O, grid.H, grid.L, grid.C):
                    bars[0, decision + 1:first_open] = np.nan
                grid.H[0, 1195] = grid.C[0, 1195] = 15001
                grid.H[0, 1320] = grid.C[0, 1320] = 15003
                path, ev, funded, evaluation = self.single_order(grid, decision=decision)
                np.testing.assert_array_equal(ev.fills[0], [first_open, 15000])
                self.assertEqual(ev.cutoff_m[0], 1320)
                self.assertAlmostEqual(evaluation, 25 * 4.10)
                self.assertEqual(path[1], funded_exit)
                self.assertAlmostEqual(funded, 7 * {0: 0., 1195: 0.10, 1320: 4.10}[funded_exit])
                if not funded_exit:
                    np.testing.assert_array_equal(path, np.zeros(6))

    def test_after_a_stop_only_funded_can_reenter_the_same_sleeve(self):
        grid = flat_grid(["2026-01-20"])
        grid.L[0, 181] = 14990.
        grid.H[0, 865] = grid.C[0, 865] = 15005.
        orders = np.array([[0, m, 1, 1, 40, 0, 865] for m in (180, 570)])
        yard, offsets, events, paths, ev = price(grid, orders)
        evaluation, _ = mffu_sim._eval_day(0, yard, offsets, events, ev, mffu_sim._NEW)
        funded, _ = mffu_sim._funded_day(0, offsets, events, paths, ev, mffu_sim._NEW)
        self.assertAlmostEqual(evaluation.confirmed_profit, -25 * 21.90)
        self.assertAlmostEqual(funded.confirmed_profit, -7 * 21.90 + 6 * 8.10)

    def test_funded_rth_after_large_overnight_gain_and_repeat_payouts(self):
        grid = flat_grid(trading_dates("2026-01-02", "2026-01-23"))
        ramp(grid, 10)
        events = strategy.generate_events(grid, MNQ, strategy.PARAM_GRID["c00_s35"])
        yard, offsets, decisions, paths, ev = price(grid, events)
        self.assertEqual(len(events), 4)
        # The first and third decisions execute. The second and fourth overlap.
        # Funded size rises from 7 to 9 micros after the $466.20 overnight gain.
        state, amount = mffu_sim._funded_day(10, offsets, decisions, paths, ev, mffu_sim._NEW)
        overnight = 7 * (2 * 34.25 - 1.90)
        self.assertGreater(overnight, 300.)
        self.assertAlmostEqual(state.confirmed_profit, overnight + 9 * (2 * 18. - 1.90))
        self.assertEqual(amount, 0.)
        # Replaying a deliberately winning session tests lifecycle mechanics only.
        seq = np.full((1, 252), 10, dtype=np.int64)
        result = mffu_sim.simulate_mffu_batch(seq, yard, offsets, decisions, paths, ev)
        fleet = mffu_sim.fleet.FleetResult(*result[0])
        self.assertEqual(fleet.eval_passes, 3)
        self.assertGreater(fleet.payout_count, 3 * 5)
        self.assertGreater(fleet.total_net_payouts_settled, 0)


class TestStudy(unittest.TestCase):
    def test_planning_screen_requires_effect_size_and_significance(self):
        # Low-noise shifts pass for $2,000 but miss the dollar hurdle for
        # $1,499. High noise can spoil significance even on a larger gain.
        errors = np.arange(-50, 51, dtype=float)
        delta = np.column_stack([2000 + errors, 1499 + errors, 2000 + errors * 100])
        passed = detectable(delta, registry.alpha_for_study(1))
        np.testing.assert_array_equal(passed[50], [True, False, False])

    def test_print_reservation_and_scoring_use_identical_settings(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output), patch.object(run_study, "run_prop_study") as study:
            run_study.main(["--print-reservation"])
            study.assert_not_called()
            envelope = json.loads(output.getvalue())
            design = envelope.pop("params")
            self.assertEqual(envelope, dict(mechanism_key=run_study.MECHANISM_KEY,
                                            hypothesis_family=run_study.HYPOTHESIS_FAMILY, **run_study.THRESHOLDS))
            self.assertEqual(registry.params_digest(design), registry.params_digest(run_study.build_design()))
            self.assertEqual(design["arms"]["mode"], "standalone")
            self.assertEqual(design["required_minutes"], [865, 1320])
            self.assertEqual(set(design["era_bounds"]), set(prop_bridge.INDEX_ERAS))
            self.assertEqual((design["phase"], design["firm"], design["symbol"]), ("phase2", "mffu", "MNQ"))
            self.assertEqual([design["economics"][k] for k in ("n_slots", "max_micros", "max_exit_m")],
                             [3, 30, 1325])
            self.assertEqual(mffu_sim.MFFU["strategy_v3_defaults"]["funded_day_cap_usd"], 0)
            self.assertEqual(len(design["arms"]["param_grid"]), 4)
            self.assertGreaterEqual(design["B"], registry.min_bootstrap_for_study(1))
            study.return_value = dict(verdicts={}, lead="test", verdict="KEEP", actionable_change=False,
                                      restrictions=["PROVISIONAL_INCOMPLETE_NEWS"], ledger_head="test")
            with patch.dict(os.environ, HARNESS_STUDY_S="1", HARNESS_CODE_VERSION="synthetic"):
                run_study.main([])
        args, kwargs = study.call_args
        self.assertIn("synthetic", args[0])
        self.assertEqual(args[1:], (None, strategy.generate_events, strategy.PARAM_GRID, strategy.GRID_LAYOUT))
        self.assertEqual(kwargs.pop("study_s"), 1)
        self.assertEqual(kwargs.pop("ledger_path"), run_study.PACK / "ledger/trials.jsonl")
        self.assertEqual(kwargs.pop("report_out"), run_study.PACK / "reports/study_report.md")
        canonical = prop_bridge.build_prop_reservation_payload(*args[3:], **kwargs)
        self.assertEqual(registry.params_digest(canonical), registry.params_digest(design))

    def test_synthetic_bridge_both_feeds_eras_and_baselines(self):
        self.assertFalse(os.getenv("HARNESS_RESERVATION_ID"), "Synthetic checks require an unreserved process")
        dates = trading_dates("2019-07-01", "2020-05-01") + trading_dates("2026-01-02", "2026-05-01")
        grid = noisy_grid(dates, 815, .35)
        # Demonstrate common session screening on a missing timed exit and FOMC flatten bar.
        grid.C[0, 865] = np.nan
        grid.O[dates.index("2026-01-28"), 1195] = np.nan
        secondary = replace(grid, dataset_id="shifted_synthetic", price_adjustment="back_adjusted",
                            **{k: getattr(grid, k) + 12347 * MNQ.tick_size for k in "OHLC"})
        with tempfile.TemporaryDirectory() as folder:
            ledger, report = Path(folder) / "trials.jsonl", Path(folder) / "study_report.md"
            result = prop_bridge.run_prop_study(
                "synthetic_handoff", grid, strategy.generate_events, strategy.PARAM_GRID, strategy.GRID_LAYOUT,
                phase="phase2", firm="mffu", symbol="MNQ", study_s=1, ledger_path=ledger, report_out=report,
                secondary_grid=secondary, git_sha=os.getenv("HARNESS_CODE_VERSION") or "synthetic",
                allow_small_b_synthetic=True, **(run_study.SETTINGS | {"B": 8}))
            self.assertEqual(result["ledger_head"], stats.TrialLedger(ledger).verify_chain())
            self.assertIn("PROVISIONAL_INCOMPLETE_NEWS", report.read_text())
        self.assertEqual(result["n_trials"], 4)
        self.assertFalse(result["actionable_change"])
        self.assertEqual(set(result["restrictions"]), {"SYNTHETIC", "PROVISIONAL_INCOMPLETE_NEWS"})
        base_cash = {}
        for role in ("primary", "secondary"):
            self.assertEqual(result["dropped"][role], [dates[0], "2026-01-28"])
            for era in prop_bridge.INDEX_ERAS:
                base = {r["arm"]: r for r in result["rows"] if r["series"] == role and r["era"] == era
                        and r["scenario"] == "base" and r["L"] == 21}
                self.assertEqual(set(base), {INCUMBENT, "no_trade", *strategy.PARAM_GRID})
                for arm in strategy.PARAM_GRID:
                    base_cash[role, era, arm] = base[arm]["mean"]
                    self.assertAlmostEqual(base[arm]["delta_vs_inc"], base[arm]["mean"] - base[INCUMBENT]["mean"])
                    self.assertAlmostEqual(base[arm]["delta_vs_zero"], base[arm]["mean"])
                    self.assertEqual(base[arm]["mean"], base_cash["primary", era, arm])
        self.assertEqual({r["scenario"] for r in result["rows"]}, set(run_study.build_design()["cost_scenarios"]))


if __name__ == "__main__":
    if sys.argv[1:] == ["--power"]:
        power_experiment()
    else:
        unittest.main()
