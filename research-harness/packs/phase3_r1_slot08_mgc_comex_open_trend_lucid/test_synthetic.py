"""Checks on synthetic bars only. From research-harness/:

HARNESS_STATE=... PYTHONPATH=src:. python3 -B -m unittest -v packs.phase3_r1_slot08_mgc_comex_open_trend_lucid.test_synthetic
"""
import contextlib
from copy import deepcopy
from dataclasses import replace
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import numpy as np
import pandas as pd

from harness import data, datasets, lucid_bridge, prop_bridge, registry, stats
from harness.data import OHLCV, build_instrument_grid, load_instrument_bars
from harness.fleet_sim import precompute_generic_eval_outcomes, precompute_generic_funded_paths
from harness.instruments import load_calendar
from harness.optimizer import assert_causal_strategy, simulate_generic_trades
from packs.phase3_r1_slot08_mgc_comex_open_trend_lucid import run_study
from packs.phase3_r1_slot08_mgc_comex_open_trend_lucid.run_study import PARAM_GRID, STUDY, THRESHOLDS, build_design
from packs.phase3_r1_slot08_mgc_comex_open_trend_lucid.strategy import (
    DECISIONS_M, EXIT_M, LOOKBACK, OPEN_FIRST_M, OPEN_LAST_M, generate_events)
from packs.phase3_r1_slot08_mgc_comex_open_trend_lucid.synthetic_power import MGC, make_mgc_grid, make_mnq_grid

PACK = Path(run_study.__file__).resolve().parent
WORKSPACE = PACK.parents[1]
TICK = MGC.tick_size
FEE, STRESS_FEE, SLIP = 2.58, 4.50, 2
LONG, SHORT = 1, -1
STOP, TARGET, TIMED = 1, 2, 3


def flat_grid(dates, price=2500.0):
    """Sessions in which nothing happens. Tests then draw the bars they need with `bar`."""
    calendar = load_calendar(MGC.calendar_name)
    days = np.array(dates, "datetime64[D]").astype(np.int64)
    end = np.array([calendar.session_end(d) for d in dates])
    minutes = np.arange(1381)
    px = np.where((minutes >= 1) & (minutes <= end[:, None]), price, np.nan)
    return data.BarGrid(days, list(dates), px.copy(), px.copy(), px.copy(), px.copy(), np.where(np.isfinite(px), 1.0, np.nan),
                        ref=np.ones(len(days), dtype=np.int64), session_end=end, is_shortened=end < 1380, symbol="MGC",
                        price_adjustment="back_adjusted")


def bar(grid, day, minute, opened, high, low, close):
    for prices, value in zip((grid.O, grid.H, grid.L, grid.C), (opened, high, low, close)):
        prices[day, minute] = value


def level(grid, day, first, last, price):
    for prices in (grid.O, grid.H, grid.L, grid.C):
        prices[day, first:last + 1] = price


def weekdays(first, count):
    calendar = load_calendar(MGC.calendar_name)
    days = (str(d) for d in np.arange(np.datetime64(first), np.datetime64(data.RESEARCH[0]) + 1))
    return [d for d in days if np.is_busday(d) and d not in calendar.full_holidays and not calendar.is_shortened(d)][:count]


class SignalTests(unittest.TestCase):
    def history(self, width=20.0):
        """Twenty full sessions whose 07:20-12:25 CT range is exactly `width` dollars, then one signal day."""
        grid = flat_grid(weekdays("2024-02-20", LOOKBACK + 1))
        for day in range(LOOKBACK):
            bar(grid, day, 1000, 2500.0, 2500.0 + width / 2, 2500.0 - width / 2, 2500.0)
        bar(grid, LOOKBACK, 870, 2500.0, 2503.0, 2498.0, 2500.0)        # the opening range on the signal day
        return grid

    def test_window_minutes_match_the_new_york_clock_in_winter_and_summer(self):
        clock = {"08:21": OPEN_FIRST_M, "08:31": 871, "08:50": OPEN_LAST_M, "09:05": DECISIONS_M[0],
                 "11:20": DECISIONS_M[-1], "13:25": EXIT_M, "16:05": 1325}
        # Include both sides of the spring and autumn clock changes.
        for date in ("2024-01-10", "2024-03-08", "2024-03-11", "2024-07-10", "2024-11-01", "2024-11-04"):
            stamps = pd.DatetimeIndex([f"{date} {t}" for t in clock]).tz_localize("America/New_York")
            local = stamps.tz_convert("America/Chicago").tz_localize(None)
            bars = pd.DataFrame({name: np.full(len(clock), 2000.0) for name in OHLCV})
            grid = build_instrument_grid(local, bars, MGC, price_adjustment="back_adjusted")
            np.testing.assert_array_equal(np.flatnonzero(np.isfinite(grid.C[0])), sorted(clock.values()))
        # Decision minutes are five minutes past each quarter hour.
        self.assertTrue(np.all(DECISIONS_M % 15 == 5))

    def test_breakout_needs_a_decision_close_beyond_the_buffer(self):
        # Unit 200 ticks. The 5% buffer is 10 ticks, so the long trigger is above 2503.0 + 1.0 = 2504.0.
        grid = self.history()
        level(grid, LOOKBACK, 912, 912, 2509.0)         # beyond both buffers, but not at a decision close
        level(grid, LOOKBACK, 920, 920, 2504.0)         # exactly at the 5% trigger
        level(grid, LOOKBACK, 935, 935, 2504.1)         # one tick beyond it
        level(grid, LOOKBACK, 950, 950, 2506.1)         # one tick beyond the 15% trigger, 2503.0 + 3.0
        for arm, minute, stop in (("brk05_stp25", 935, 50), ("brk05_stp35", 935, 70),
                                  ("brk15_stp25", 950, 50), ("brk15_stp35", 950, 70)):
            events = generate_events(grid, MGC, PARAM_GRID[arm])
            self.assertEqual(events.tolist(), [[LOOKBACK, minute, 1, LONG, stop, 0, EXIT_M]], arm)
        level(grid, LOOKBACK, 905, 905, 2496.9)         # one tick below 2498.0 - 1.0: the first breakout wins
        self.assertEqual(generate_events(grid, MGC, PARAM_GRID["brk05_stp25"]).tolist(),
                         [[LOOKBACK, 905, 1, SHORT, 50, 0, EXIT_M]])

    def test_volatility_unit_needs_twenty_complete_sessions(self):
        params = PARAM_GRID["brk05_stp25"]
        grid = self.history()
        level(grid, LOOKBACK, 920, 920, 2510.0)
        self.assertEqual(len(generate_events(grid, MGC, params)), 1)
        gappy = deepcopy(grid)                          # 31 missing minutes make a session incomplete
        level(gappy, 3, 1100, 1130, np.nan)
        self.assertEqual(len(generate_events(gappy, MGC, params)), 0)

    def test_fractional_buffer_and_stop_round_up_at_window_boundaries(self):
        # The median of 10 x 100 and 10 x 101 ticks is 100.5 ticks.
        # 5% rounds up to 6 ticks, 25% to 26. The first eligible excess is 7 ticks.
        grid = self.history(width=10.0)
        grid.H[:10, 1000] += 0.1
        grid.H[-1, 860] = 2600.0                         # outside the opening range
        grid.H[-1, 861] = grid.H[-1, 890] = 2504.0
        grid.H[-1, 891] = 2600.0
        level(grid, -1, 905, 905, 2504.6)
        level(grid, -1, 1040, 1040, 2504.7)
        params = PARAM_GRID["brk05_stp25"]
        for excluded in (861, 890):
            grid.H[-1, excluded] = 2500.0
            self.assertEqual(generate_events(grid, MGC, params).tolist(),
                             [[LOOKBACK, 1040, 1, LONG, 26, 0, 1165]])
            grid.H[-1, excluded] = 2504.0
        level(grid, -1, 1040, 1040, 2504.6)
        level(grid, -1, 1055, 1055, 2530.0)
        self.assertEqual(generate_events(grid, MGC, params).shape, (0, 7))

    def test_current_session_coverage_cannot_gate_an_earlier_decision(self):
        grid = self.history()
        level(grid, -1, 905, 905, 2510.0)
        level(grid, -1, 862, 864, np.nan)                # 27 valid opening bars
        level(grid, -1, 906, 1380, np.nan)               # nothing observed after the decision
        level(grid, 0, 1100, 1129, np.nan)               # 275 prior window bars
        for arm, params in PARAM_GRID.items():
            self.assertEqual(generate_events(grid, MGC, params)[0, 1], 905, arm)

    def test_volatility_unit_is_the_median_of_full_sessions_only(self):
        dates = weekdays("2024-01-29", LOOKBACK + 1)
        grid = flat_grid(sorted([*dates, "2024-02-19"]))            # Presidents' Day, an early close, falls inside
        widths = dict(zip(dates, [10.0] * 10 + [30.0] * 9 + [100.0])) | {"2024-02-19": 500.0}
        for day, date in enumerate(grid.dates[:-1]):
            bar(grid, day, 1000, 2500.0, 2500.0 + widths[date], 2500.0, 2500.0)
        level(grid, -1, 905, 905, 2600.0)
        # The median is $20, or 200 ticks. The mean would be 235 ticks, and counting the holiday would give 300.
        self.assertEqual(generate_events(grid, MGC, PARAM_GRID["brk05_stp25"]).tolist(),
                         [[LOOKBACK + 1, 905, 1, LONG, 50, 0, EXIT_M]])

    def test_quiet_markets_keep_a_twenty_tick_stop(self):
        grid = self.history(width=4.0)                  # unit 40 ticks: the scaled stops would be 10 and 14
        level(grid, LOOKBACK, 905, 905, 2510.0)
        for params in PARAM_GRID.values():
            self.assertEqual(generate_events(grid, MGC, params)[0, 4], 20)

    def test_missing_bars_delay_or_cancel_a_signal(self):
        params = PARAM_GRID["brk05_stp25"]
        grid = self.history()
        level(grid, LOOKBACK, 900, 1200, 2510.0)
        level(grid, LOOKBACK, 905, 905, np.nan)         # no close at 08:05, so 08:20 decides
        self.assertEqual(generate_events(grid, MGC, params)[0, 1], 920)
        level(grid, LOOKBACK, 861, 864, np.nan)         # 26 of 30 opening minutes are not enough
        self.assertEqual(len(generate_events(grid, MGC, params)), 0)

    def test_event_contract_on_every_arm(self):
        grid = make_mgc_grid(11, theta=0.5)
        full_before = np.cumsum(~grid.is_shortened) - ~grid.is_shortened
        for arm, params in PARAM_GRID.items():
            events = generate_events(grid, MGC, params)
            day, decision, sleeve, side, stop, target, exit_m = events.T
            self.assertEqual(events.dtype, np.int64)
            self.assertGreater(len(events), 400, arm)
            self.assertEqual(len(np.unique(day)), len(day))
            self.assertFalse(grid.is_shortened[day].any())
            self.assertTrue(np.all(full_before[day] >= LOOKBACK))
            self.assertTrue(np.isin(decision, DECISIONS_M).all())
            self.assertEqual({*side}, {LONG, SHORT})
            self.assertGreaterEqual(stop.min(), 20)
            self.assertTrue(np.all((target == 0) & (sleeve == 1) & (exit_m > decision)))
            self.assertTrue(np.all(exit_m <= np.minimum(1325, grid.session_end[day])))
            lucid_bridge.validate_generic_events(events, grid)
        # The predicted directions: a larger buffer trades less often, a wider stop is hit less often.
        count = {arm: len(generate_events(grid, MGC, p)) for arm, p in PARAM_GRID.items()}
        self.assertGreater(count["brk05_stp25"], count["brk15_stp25"])
        stopped = {arm: np.mean(simulate_generic_trades(
            grid.O, grid.H, grid.L, grid.C, grid.session_end, generate_events(grid, MGC, p), TICK, 0,
            np.zeros((len(grid.days), 2)), False, True, False)[:, 5] == STOP) for arm, p in PARAM_GRID.items()}
        self.assertGreater(stopped["brk05_stp25"], stopped["brk05_stp35"])
        self.assertGreater(stopped["brk15_stp25"], stopped["brk15_stp35"])

    def test_long_and_short_rules_mirror_each_other(self):
        grid = make_mgc_grid(12, theta=0.5)
        mirrored = replace(grid, O=9000.0 - grid.O, H=9000.0 - grid.L, L=9000.0 - grid.H, C=9000.0 - grid.C)
        for params in PARAM_GRID.values():
            events, flipped = (generate_events(g, MGC, params) for g in (grid, mirrored))
            events[:, 3] *= -1
            np.testing.assert_array_equal(events, flipped)

    def test_levels_never_matter(self):
        # prop_bridge repeats the first shift on the real feed. Half-tick prices show that rounding is safe as well.
        for offset in (0.0, 0.05):
            grid = make_mgc_grid(13, theta=0.5, sessions=200)
            grid = replace(grid, **{k: getattr(grid, k) + offset for k in "OHLC"})
            for ticks in (12347, 1, -4321):
                moved = replace(grid, **{k: getattr(grid, k) + ticks * TICK for k in "OHLC"})
                for params in PARAM_GRID.values():
                    np.testing.assert_array_equal(generate_events(grid, MGC, params), generate_events(moved, MGC, params))


class CausalityTests(unittest.TestCase):
    def test_every_arm_passes_the_harness_suite(self):
        grid = make_mgc_grid(21, theta=0.5)
        for arm, params in PARAM_GRID.items():
            with self.subTest(arm):
                receipt = lucid_bridge.verify_causality_suite(grid, MGC, generate_events, params)
                self.assertGreaterEqual(min(receipt.values()), 6)

    def test_every_arm_at_the_window_edges(self):
        grid = make_mgc_grid(22, theta=0.5, sessions=60)
        shortened = np.flatnonzero(grid.is_shortened)
        self.assertGreaterEqual(len(shortened), 3)
        for arm, params in PARAM_GRID.items():
            events = generate_events(grid, MGC, params)
            decided = events[[0, len(events) // 2, -1], :2]
            probes = [(d, m + step) for d, m in decided for step in (-1, 0, 1)]
            probes += [(d, m) for d in (0, int(shortened[-1]), 40, 59) for m in (1, 860, 890, 1040, 1139)]
            for day, minute in probes:
                with self.subTest(arm=arm, day=day, minute=minute):
                    probe = dict(probe_day=int(day), probe_m=int(minute))
                    assert_causal_strategy(grid, MGC, generate_events, params, **probe)
                    lucid_bridge.assert_truncated_future_causal(grid, MGC, generate_events, params, **probe)

    def test_peeking_strategies_fail(self):
        grid = make_mgc_grid(23, theta=0.5, sessions=120)
        params = PARAM_GRID["brk05_stp25"]

        def next_close(grid, instrument, params):
            return generate_events(replace(grid, C=np.roll(grid.C, -1, axis=1)), instrument, params)

        def todays_range(grid, instrument, params):
            events = generate_events(grid, instrument, params)
            floor = slice(OPEN_FIRST_M, EXIT_M + 1)
            width = np.nanmax(grid.H[events[:, 0], floor], axis=1) - np.nanmin(grid.L[events[:, 0], floor], axis=1)
            events[:, 4] = np.maximum(20, np.rint(params["stop_k"] * width / instrument.tick_size))
            return events

        def exit_bar_exists(grid, instrument, params):
            events = generate_events(grid, instrument, params)
            return events[np.isfinite(grid.C[events[:, 0], EXIT_M])]

        for peek in (next_close, todays_range, exit_bar_exists):
            with self.subTest(peek.__name__), self.assertRaises(AssertionError):
                lucid_bridge.verify_causality_suite(grid, MGC, peek, params)
        # Moving later bars cannot catch a rule that only asks whether they exist. Removing them does.
        day, minute = (int(x) for x in generate_events(grid, MGC, params)[5, :2])
        assert_causal_strategy(grid, MGC, exit_bar_exists, params, probe_day=day, probe_m=minute)
        with self.assertRaises(AssertionError):
            lucid_bridge.assert_truncated_future_causal(grid, MGC, exit_bar_exists, params,
                                                        probe_day=day, probe_m=minute)

    def test_percentage_rules_fail_the_shift_check(self):
        grid = make_mgc_grid(24, theta=0.5, sessions=200)

        def percent_stop(grid, instrument, params):
            events = generate_events(grid, instrument, params)
            events[:, 4] = np.rint(0.002 * grid.C[events[:, 0], events[:, 1]] / instrument.tick_size)
            return events

        moved = replace(grid, **{k: getattr(grid, k) + 12347 * TICK for k in "OHLC"})
        params = PARAM_GRID["brk05_stp25"]
        self.assertFalse(np.array_equal(percent_stop(grid, MGC, params), percent_stop(moved, MGC, params)))


class HandWorkedTradeTests(unittest.TestCase):
    """One MGC tick is $0.10 and pays $1.00 per micro. Every trade is priced by both engines."""

    def price(self, grid, side, stop, target=0, exit_m=EXIT_M, slip=0, stop_first=True, day=0, decision=905):
        event = np.array([[day, decision, 1, side, stop, target, exit_m]], dtype=np.int64)
        generic = simulate_generic_trades(grid.O, grid.H, grid.L, grid.C, grid.session_end, event, TICK, slip,
                                          np.zeros((len(grid.days), 2)), False, stop_first, False)[0]
        eo = np.searchsorted(event[:, 0], np.arange(len(grid.days) + 1))
        slips, zero = np.full(4, float(slip)), np.zeros((len(grid.days), 4))
        fleet = precompute_generic_funded_paths(
            grid.O, grid.H, grid.L, grid.C, grid.session_end, np.ones(len(grid.days)), eo, event.astype(float),
            np.zeros(1, np.int8), slips, slips, slips, zero, False, stop_first, instrument=MGC, max_micros=40)[0]
        exit_bar, points, reason, entry, exit_px = fleet[1:]
        np.testing.assert_allclose((exit_bar, entry, exit_px, points), (generic[1], generic[2], generic[3], generic[4]), atol=1e-9)
        self.assertEqual(reason, generic[5])
        ticks = points / TICK
        self.assertAlmostEqual(ticks, round(ticks), places=6)
        return int(exit_bar), round(entry, 1), round(exit_px, 1), round(ticks), int(reason)

    def test_long_stop_on_an_exact_touch(self):
        # Fill 2567.7, 3-tick stop at 2567.4, low 2567.4. Loses 3 ticks, $3.00, and $5.58 after the fee.
        self.assertGreater(2567.4, 2567.7 - 3 * TICK)       # in floats the low stays above the stop
        grid = flat_grid(["2024-08-28"], 2567.7)
        bar(grid, 0, 907, 2567.7, 2567.7, 2567.4, 2567.6)
        trade = self.price(grid, LONG, 3)
        self.assertEqual(trade, (907, 2567.7, 2567.4, -3, STOP))
        self.assertAlmostEqual(trade[3] - FEE, -5.58)

    def test_generated_stop_and_fill_remain_exact_under_back_adjustment(self):
        # The last 20 days span 8.0 points apiece. A 5-tick breakout clears
        # the 4-tick buffer, and the 20-tick stop loses $22.58 with the fee.
        grid = flat_grid(weekdays("2024-02-20", LOOKBACK + 1), 2567.0)
        grid.H[:LOOKBACK, 1000] = 2575.0
        level(grid, -1, 905, 905, 2567.5)
        bar(grid, -1, 906, 2567.7, 2567.8, 2565.7, 2566.0)
        for shift in (0.0, 12347 * TICK):
            shifted = replace(grid, **{k: getattr(grid, k) + shift for k in "OHLC"})
            event, = generate_events(shifted, MGC, PARAM_GRID["brk05_stp25"])
            day, minute, _, side, stop, target, exit_m = event
            self.assertEqual(event.tolist(), [LOOKBACK, 905, 1, LONG, 20, 0, 1165])
            trade = self.price(shifted, side, stop, target, exit_m, day=day, decision=minute)
            self.assertEqual(trade, (906, round(2567.7 + shift, 1), round(2565.7 + shift, 1), -20, STOP))
            self.assertAlmostEqual(trade[3] - FEE, -22.58)

    def test_long_survives_one_tick_above_the_stop(self):
        # Low 2567.5 misses the 2567.4 stop. The 12:25 close at 2571.2 makes 35 ticks, $32.42 after the fee.
        grid = flat_grid(["2024-08-28"], 2567.7)
        bar(grid, 0, 907, 2567.7, 2567.7, 2567.5, 2567.6)
        level(grid, 0, 1165, 1165, 2571.2)
        trade = self.price(grid, LONG, 3)
        self.assertEqual(trade, (1165, 2567.7, 2571.2, 35, TIMED))
        self.assertAlmostEqual(trade[3] - FEE, 32.42)

    def test_short_stop_on_an_exact_touch(self):
        # Fill 2567.4, 3-tick stop at 2567.7, high 2567.7.
        self.assertLess(2567.7, 2567.4 + 3 * TICK)
        grid = flat_grid(["2024-08-28"], 2567.4)
        bar(grid, 0, 930, 2567.4, 2567.7, 2567.4, 2567.4)
        self.assertEqual(self.price(grid, SHORT, 3), (930, 2567.4, 2567.7, -3, STOP))

    def test_timed_exit_with_default_slippage(self):
        # Open 2650.3 fills at 2650.5. The 12:25 close 2661.9 fills at 2661.7, for 112 ticks.
        grid = flat_grid(["2024-10-16"], 2650.3)
        level(grid, 0, 1165, 1380, 2661.9)
        trade = self.price(grid, LONG, 60, slip=SLIP)
        self.assertEqual(trade, (1165, 2650.5, 2661.7, 112, TIMED))
        self.assertAlmostEqual(trade[3] - FEE, 109.42)
        self.assertAlmostEqual(trade[3] - STRESS_FEE, 107.50)

    def test_gap_through_a_short_stop(self):
        # Open 3301.2 fills at 3301.0, stop 3305.0. The bar opens at 3307.3 and fills at 3307.5: 65 ticks, not 40.
        grid = flat_grid(["2025-04-14"], 3301.2)
        level(grid, 0, 950, 1380, 3307.3)
        trade = self.price(grid, SHORT, 40, slip=SLIP)
        self.assertEqual(trade, (950, 3301.0, 3307.5, -65, STOP))
        self.assertAlmostEqual(trade[3] - FEE, -67.58)

    def test_bar_touching_stop_and_target(self):
        # Fill 2700.0, stop 2697.0, target 2705.0. One bar spans 2696.8 to 2705.1.
        grid = flat_grid(["2024-10-16"], 2700.0)
        bar(grid, 0, 940, 2700.0, 2705.1, 2696.8, 2700.0)
        self.assertEqual(self.price(grid, LONG, 30, target=50), (940, 2700.0, 2697.0, -30, STOP))
        self.assertEqual(self.price(grid, LONG, 30, target=50, stop_first=False), (940, 2700.0, 2705.0, 50, TARGET))

    def test_target_needs_one_tick_through_and_zero_means_none(self):
        grid = flat_grid(["2024-10-16"], 2700.0)
        bar(grid, 0, 940, 2700.0, 2705.0, 2700.0, 2700.0)       # an exact touch does not fill
        bar(grid, 0, 960, 2700.0, 2705.1, 2700.0, 2700.0)
        level(grid, 0, 1165, 1165, 2731.4)
        self.assertEqual(self.price(grid, LONG, 30, target=50), (960, 2700.0, 2705.0, 50, TARGET))
        self.assertEqual(self.price(grid, LONG, 30), (1165, 2700.0, 2731.4, 314, TIMED))

    def test_entry_bar_can_stop_and_a_missing_bar_delays_the_fill(self):
        grid = flat_grid(["2024-10-16"], 2700.0)
        level(grid, 0, 906, 906, np.nan)
        bar(grid, 0, 907, 2700.6, 2700.6, 2698.1, 2700.0)       # 25 ticks below the 2700.6 fill
        self.assertEqual(self.price(grid, LONG, 25), (907, 2700.6, 2698.1, -25, STOP))

    def test_half_day_exits_at_the_early_close(self):
        # COMEX closed at 12:00 CT on 2025-07-04, minute 1140. The strategy skips the day, the engine must still end it.
        grid = flat_grid(["2025-07-03", "2025-07-04"], 3340.0)
        level(grid, 1, 1140, 1140, 3343.3)
        self.assertEqual(self.price(grid, LONG, 30, exit_m=1140, day=1), (1140, 3340.0, 3343.3, 33, TIMED))
        self.assertTrue(grid.is_shortened[1])

    def test_missing_exit_bar_is_an_error(self):
        grid = flat_grid(["2024-10-16"], 2700.0)
        level(grid, 0, 1165, 1380, np.nan)
        with self.assertRaises(ValueError):
            self.price(grid, LONG, 30)

    def test_first_evaluation_trade_in_dollars(self):
        # A 100-tick stop risks $100 per micro, so $2,000 of room buys 20 micros with $51.60 in fees. That leaves
        # room for a 97-tick stop. With no strategy target, the $3,025 goal needs ceil(3076.60 / 20) = 154 ticks.
        def first_day(grid):
            event = np.array([[0, 905, 1, LONG, 100, 0, EXIT_M]], dtype=float)
            zeros = np.zeros(4)
            return precompute_generic_eval_outcomes(
                grid.O, grid.H, grid.L, grid.C, grid.session_end, np.ones(1), np.array([0, 1]), event, np.zeros(1, np.int8),
                zeros, zeros, zeros, np.zeros((1, 4)), real_rt_fee=FEE, instrument=MGC, max_micros=40).first[0]

        winner = flat_grid(["2024-10-16"], 2700.0)
        bar(winner, 0, 1000, 2700.0, 2715.5, 2700.0, 2715.0)    # one tick through 2715.4
        np.testing.assert_allclose(first_day(winner), (154 * 20 - 51.60, -2000.0, 1))
        loser = flat_grid(["2024-10-16"], 2700.0)
        bar(loser, 0, 1000, 2700.0, 2700.0, 2690.3, 2695.0)     # an exact touch of the 97-tick stop
        np.testing.assert_allclose(first_day(loser), (-97 * 20 - 51.60, -2000.0, 0))


class DesignTests(unittest.TestCase):
    def test_registered_design(self):
        design = build_design()
        self.assertEqual([design[k] for k in ("phase", "firm", "symbol", "hypothesis_family")],
                         ["phase3", "lucid", "MGC", "mgc_comex_open_trend"])
        self.assertEqual(design["arms"]["mode"], "standalone")
        self.assertNotIn("eval_mode", design["arms"])
        self.assertEqual(design["arms"]["grid_layout"], run_study.GRID_LAYOUT)
        self.assertEqual(design["required_minutes"], [861, 890, 1165, 1325])
        self.assertEqual(design["feeds"], {"primary": "phase3/mgc_nt_backadj_dev_2023_20260731.parquet",
                                           "mnq": "mnq_unadj_dev_2019_20260731.parquet"})
        self.assertEqual((TICK, MGC.point_value, MGC.default_slippage_ticks), (0.1, 10, SLIP))
        self.assertEqual(design["era_bounds"], {"era_2023_2024": ("2023-05-14", "2024-12-31"),
                                                "era_2025_2026": ("2025-01-01", "2026-07-31")})
        self.assertEqual(design["economics"]["max_micros"], 40)
        self.assertEqual(design["economics"]["n_slots"], 5)
        self.assertGreaterEqual(design["B"], registry.min_bootstrap_for_study(1))
        self.assertEqual((design["blocks"], design["horizon"]), ([21, 63], 252))
        worlds = {k: (v["rt_fee"], v["slip_ticks"]) for k, v in design["cost_scenarios"].items()}
        self.assertEqual(worlds["base"], (FEE, 0))
        self.assertEqual(worlds["stress_fee"], (STRESS_FEE, 0))
        self.assertEqual((worlds["track2_1x"], worlds["track2_2x"]), ((FEE, SLIP), (FEE, 2 * SLIP)))
        self.assertEqual(registry.alpha_for_study(1), 0.05)
        largest = max(int(np.busday_count(a, np.datetime64(b) + 1)) for a, b in design["era_bounds"].values())
        registry.check_bootstrap_memory(design["B"], largest, design["horizon"], design["bootstrap_stride"])

    def test_diversification_matches_dates_and_distinguishes_a_scratch_from_no_trade(self):
        # Each series has a different extra date. MNQ loses on the 4th and 5th.
        gold = {"2024-01-02": 999, "2024-01-03": 0, "2024-01-04": 12, "2024-01-05": None}
        mnq = {"2024-01-05": -10, "2024-01-04": -2, "2024-01-03": 8, "2024-01-08": -999}
        result = prop_bridge.diversification(gold, mnq)
        self.assertEqual([result[k] for k in ("aligned_sessions", "candidate_days", "mnq_days",
                                              "overlap_days", "mnq_losing_days")], [3, 2, 3, 2, 2])
        self.assertEqual(result["overlap_rate"], 1)
        self.assertAlmostEqual(result["jaccard"], 2 / 3)
        self.assertEqual(result["cond_pnl_on_mnq_losing_days"], 6)
        self.assertAlmostEqual(result["daily_net_corr"], np.corrcoef([0, 12, 0], [8, -2, -10])[0, 1])

    def test_printed_reservation_keeps_the_digest(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(run_study.main(["--print-reservation"]), 0)
        printed = json.loads(out.getvalue())
        self.assertEqual({k: v for k, v in printed.items() if k != "params"},
                         {"mechanism_key": STUDY["mechanism_key"], "hypothesis_family": "mgc_comex_open_trend", **THRESHOLDS})
        self.assertEqual(registry.params_digest(printed["params"]), registry.params_digest(build_design()))

    def test_screening_drops_the_sessions_the_engine_cannot_exit(self):
        grid = make_mgc_grid(31, sessions=150)
        full = np.flatnonzero(~grid.is_shortened)
        no_1325, no_exit = full[30:37], full[60]
        for prices in (grid.O, grid.H, grid.L, grid.C):
            prices[no_1325, 1325] = prices[no_exit, EXIT_M] = np.nan
        kept = prop_bridge.screen_sessions(grid, max_exit_m=lucid_bridge.MAX_EXIT_M, required_minutes=STUDY["required_minutes"])
        self.assertEqual(set(grid.dates) - set(kept.dates), {grid.dates[d] for d in (*no_1325, no_exit)})
        self.assertEqual(kept.is_shortened.sum(), grid.is_shortened.sum())


def stage_bars(grid, path, utc_open_stamps=False):
    """Write a grid the way its real file is stamped: Chicago closes for MGC, UTC opens for unadjusted MNQ."""
    row, minute = np.nonzero(np.isfinite(grid.C))
    closed = pd.DatetimeIndex(((grid.days[row] - 1) * 1440 + 1020 + minute).astype("datetime64[m]"))
    bars = pd.DataFrame({name: getattr(grid, field)[row, minute] for name, field in zip(OHLCV, "OHLCV")})
    if utc_open_stamps:
        bars["ts"] = closed.tz_localize("America/Chicago").tz_convert("UTC") - pd.Timedelta(minutes=1)
    else:
        bars["time"] = closed
    path.parent.mkdir(parents=True, exist_ok=True)
    bars.to_parquet(path, index=False)


# The reservation call that scripts/sandbox.sh makes on the host, with the study's own printed design as the spec.
HOST_RESERVE = """
import json, os, sys
from harness.datasets import verified_dataset_hashes
from harness.registry import Phase1Registry
spec, pack, ledger, sha = json.loads(sys.argv[1]), *sys.argv[2:]
reg = Phase1Registry(phase="phase3")
reg.init()
row = reg.reserve(spec["mechanism_key"], spec["params"], pack_id=pack, dataset_hashes=verified_dataset_hashes("phase3"),
                  quote_hashes={}, code_version=sha, hypothesis_family=spec["hypothesis_family"], require_design=True,
                  delta_min=spec["delta_min"], max_ruin_prob=spec["max_ruin_prob"], max_outlay=spec["max_outlay"],
                  slot=8, pack_ledger_path=ledger, owner_pid=os.getpid())
print(json.dumps(row))
"""


class ReservationHandshakeTests(unittest.TestCase):
    """The whole Stage-2 path on staged synthetic files: reserve, load, verify, score, close the ledger, report.

    A copy of the pack runs in a temporary workspace, so the real registry and the real pack ledger stay untouched.
    """
    SHA = "0123456789abcdef0123456789abcdef01234567"

    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.folder.cleanup)
        root = Path(cls.folder.name)
        cls.state, cls.pack = root / "state", root / "ws/packs" / PACK.name
        cls.pack.mkdir(parents=True)
        for name in ("__init__.py", "strategy.py", "run_study.py"):
            shutil.copy(PACK / name, cls.pack / name)
        cls.ledger, cls.report = cls.pack / "ledger/trials.jsonl", cls.pack / "reports/study_report.md"

        cls.mgc = make_mgc_grid(41, theta=0.5)
        full = np.flatnonzero(~cls.mgc.is_shortened)
        cls.defective = [cls.mgc.dates[d] for d in full[100:800:100]]
        rows = np.isin(cls.mgc.dates, cls.defective)
        for prices in (cls.mgc.O, cls.mgc.H, cls.mgc.L, cls.mgc.C, cls.mgc.V):
            prices[rows, 1325] = np.nan
        bars, phase3 = cls.state / "data", cls.state / "data/phase3"
        stage_bars(cls.mgc, phase3 / datasets.PHASE3_BARS[2])
        mnq = make_mnq_grid(41)
        cls.mnq_missing = mnq.dates[155]
        level(mnq, 155, 1096, 1096, np.nan)              # MNQ-only screening failure
        cls.mnq_dates = [d for d in mnq.dates if d != cls.mnq_missing]
        stage_bars(mnq, bars / data.UNADJ_DEV.name, utc_open_stamps=True)
        for path in (bars / data.NT_BACKADJ_DEV.name, *(phase3 / name for name in datasets.PHASE3_BARS[:2])):
            path.write_bytes(b"hashed for the manifest, never opened by an MGC study")
        for folder in (bars, phase3):
            lines = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}" for p in sorted(folder.glob("*.parquet"))]
            (folder / "MANIFEST.sha256").write_text("\n".join(lines) + "\n")

        cls.env = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")} | {
            "HARNESS_STATE": str(cls.state), "HARNESS_PHASE": "phase3",
            "PYTHONPATH": f"{WORKSPACE / 'src'}{os.pathsep}{root / 'ws'}"}
        printed = cls.run_python(cls.pack / "run_study.py", "--print-reservation")
        cls.spec = json.loads(printed.stdout)
        reserved = cls.run_python("-c", HOST_RESERVE, printed.stdout, PACK.name, cls.ledger, cls.SHA)
        cls.reservation = json.loads(reserved.stdout)
        cls.env |= {"HARNESS_STUDY_S": str(cls.reservation["study_s"]), "HARNESS_CODE_VERSION": cls.SHA,
                    "HARNESS_RESERVATION_ID": cls.reservation["reservation_id"]}
        cls.study = cls.run_python(cls.pack / "run_study.py")

    @classmethod
    def run_python(cls, *args, check=True):
        done = subprocess.run([sys.executable, "-B", *map(str, args)], env=cls.env, cwd=cls.folder.name,
                              capture_output=True, text=True, timeout=600)
        if check and done.returncode:
            raise AssertionError(done.stderr)
        return done

    def test_first_study_of_a_new_family(self):
        self.assertEqual((self.reservation["study_s"], self.reservation["alpha_s"]), (1, 0.05))
        self.assertEqual(self.reservation["prior_trials_total"], 0)
        self.assertEqual(self.reservation["params_hash"], registry.params_digest(build_design()))

    def test_staged_file_loads_as_the_same_grid(self):
        loaded = load_instrument_bars(self.state / "data/phase3" / datasets.PHASE3_BARS[2], MGC, time_col="time",
                                      timestamp_mode="close", price_adjustment="back_adjusted")
        self.assertEqual(loaded.dates, self.mgc.dates)
        for name in "OHLC":
            np.testing.assert_array_equal(getattr(loaded, name)[:, 1:], getattr(self.mgc, name)[:, 1:])

    def test_study_scores_and_closes_its_ledger(self):
        printed = json.loads(self.study.stdout)
        self.assertEqual(printed["evidence_coverage"], "PROVISIONAL_SINGLE_FEED")
        self.assertFalse(printed["actionable_change"])
        self.assertEqual(printed["ledger_head"], stats.TrialLedger(self.ledger).verify_chain())
        rows = [json.loads(line) for line in self.ledger.read_text().splitlines()]
        self.assertEqual(rows[0]["n_trials"], 0)
        self.assertEqual([r["status"] for r in rows[1:]], ["PRE_REGISTERED"] * 4 + ["COMPLETED"] * 4)
        self.assertEqual(rows[-1]["n_trials"], 4)
        self.assertEqual(rows[1]["params"]["reservation_id"], self.reservation["reservation_id"])

    def test_report_has_the_diagnostics_and_the_screened_sessions(self):
        blocks = [json.loads(part.split("```")[0]) for part in self.report.read_text().split("```json")[1:]]
        report = {k: v for block in blocks for k, v in block.items()}
        self.assertEqual(report["dropped"]["primary"], self.defective)
        self.assertEqual(report["dropped"]["mnq"], [self.mnq_missing])
        self.assertEqual(report["session_counts"]["primary"]["scored"].keys(), prop_bridge.GOLD_ERAS.keys())
        self.assertEqual(report["mnq_diagnostics"], json.loads(self.study.stdout)["mnq_diagnostics"])
        warmup = STUDY["warmup_sessions"]
        gold = prop_bridge.screen_sessions(self.mgc, max_exit_m=lucid_bridge.MAX_EXIT_M,
                                           required_minutes=STUDY["required_minutes"])
        common = set(gold.dates[warmup:]) & set(self.mnq_dates[warmup:])
        self.assertLess(len(common), min(len(gold.dates), len(self.mnq_dates)) - warmup)
        for arm, params in PARAM_GRID.items():
            aligned = report["mnq_diagnostics"][arm]
            events = generate_events(gold, MGC, params)
            expected = sum(gold.dates[d] in common for d in events[:, 0])
            self.assertEqual(aligned["aligned_sessions"], len(common))
            self.assertEqual(aligned["candidate_days"], expected)
            self.assertGreater(aligned["overlap_days"], 100)
            self.assertIsNotNone(aligned["daily_net_corr"])
            self.assertIsNotNone(aligned["cond_pnl_on_mnq_losing_days"])

    def test_a_reservation_scores_once(self):
        before = self.ledger.read_bytes()
        again = self.run_python(self.pack / "run_study.py", check=False)
        self.assertNotEqual(again.returncode, 0)
        self.assertIn("already used in this ledger", again.stderr)
        self.assertEqual(self.ledger.read_bytes(), before)

    def test_any_change_to_the_design_is_refused(self):
        def verify(design, study_s=1, sha=self.SHA, ledger=self.pack / "ledger/unused.jsonl"):
            with (mock.patch.dict(os.environ, self.env),
                  mock.patch.object(registry.Phase1Registry, "get_open_reservation", lambda *_: dict(reserved)),
                  mock.patch.object(datasets, "verified_dataset_hashes", lambda _: reserved["dataset_hashes"])):
                return prop_bridge._verify_reservation(design, study_s, sha, ledger)

        reserved = {**self.reservation, "pack_ledger_path": str((self.pack / "ledger/unused.jsonl").resolve())}
        self.assertEqual(verify(build_design())["reservation_id"], self.reservation["reservation_id"])
        wider, lower = deepcopy(build_design()), deepcopy(build_design())     # the payload shares PARAM_GRID
        wider["arms"]["param_grid"]["brk05_stp35"]["stop_k"] = 0.40
        lower["thresholds"]["delta_min"] = 500.0
        for change in (dict(design=wider), dict(design=lower), dict(design=build_design(), study_s=2),
                       dict(design=build_design(), sha="f" * 40),
                       dict(design=build_design(), ledger=self.pack / "ledger/second.jsonl")):
            with self.subTest(list(change)), self.assertRaises(ValueError):
                verify(**change)


if __name__ == "__main__":
    unittest.main()
