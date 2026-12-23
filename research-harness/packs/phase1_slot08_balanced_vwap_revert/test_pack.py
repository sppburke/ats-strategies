"""Synthetic checks for slot 08. No real bar is read, and every ledger is written to a temporary folder.

    python3 -B -m unittest -v test_pack.py                 # everything
    python3 -B -m unittest -v test_pack.CausalityTests     # one independent part
"""
from __future__ import annotations

from contextlib import redirect_stdout
from copy import deepcopy
from dataclasses import replace
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from harness import data, lucid_bridge  # noqa: E402
from harness.fleet_sim import precompute_generic_funded_paths  # noqa: E402
from harness.instruments import load_calendar, load_instrument  # noqa: E402
from harness.signals import build_events, compute_yardstick  # noqa: E402
from harness.stats import TrialLedger  # noqa: E402

import run_study  # noqa: E402
import strategy  # noqa: E402

MNQ = load_instrument("MNQ")
ARMS = strategy.PARAM_GRID
MINUTES = np.arange(1, data.LAST_M + 1)
GRID: data.BarGrid


def session_dates(first: str, last: str) -> list[str]:
    holidays = load_calendar("cme_equity_index").full_holidays
    days = np.arange(np.datetime64(first), np.datetime64(last) + 1)
    return [str(day) for day in days[np.is_busday(days)] if str(day) not in holidays]


def grid_from_arrays(dates, ohlcv, dataset_id):
    """Build through the harness's own `build_grid`, so half-days, `ref` and session ends are the real calendar's."""
    ends = np.array([data.cme_session_end(date) for date in dates])
    keep = MINUTES[None, :] <= ends[:, None]
    opened = np.array(dates, dtype="datetime64[D]") - np.timedelta64(1, "D") + np.timedelta64(17 * 60, "m")
    stamps = opened[:, None] + MINUTES[None, :].astype("timedelta64[m]")
    bars = pd.DataFrame({name: values[keep] for name, values in zip(data.OHLCV, ohlcv)})
    return data.build_grid(pd.Series(stamps[keep]), bars, dataset_id, data.RESEARCH)


def synthetic_grid(seed=8, first="2023-06-01", last="2024-06-28", shift=0.0, dataset_id="synthetic_mnq"):
    """MNQ-like sessions: U-shaped volatility and volume, 65% balanced days with liquidity shocks, 35% trend days."""
    rng = np.random.default_rng(seed)
    dates = session_dates(first, last)
    nd, cash = len(dates), (MINUTES >= 931) & (MINUTES <= 1320)
    points = np.where(cash, 5.0 + 6.0 * np.exp(-(MINUTES - 931) / 45.0) + 2.0 * (MINUTES > 1290), 2.0)
    contracts = np.where(cash, 2500 + 6000 * np.exp(-(MINUTES - 931) / 40.0) + 3000 * (MINUTES > 1290), 250.0)
    balanced = rng.random(nd) < 0.65
    drift = np.where(balanced, 0.0, rng.choice([-1.0, 1.0], nd) * 0.16)
    shock_at, shock_side = rng.integers(1035, 1200, nd), rng.choice([-1.0, 1.0], nd)
    close = np.empty((nd, MINUTES.size))
    price, level = np.zeros(nd), 15_000.0 + np.cumsum(rng.normal(5.0, 120.0, nd))
    for i, m in enumerate(MINUTES):
        shocked = balanced & (m >= shock_at) & (m < shock_at + 14)
        pull = np.where(balanced & cash[i] & ~shocked, 0.012, 0.0)
        price = (price * (1 - pull) + points[i] * (rng.standard_normal(nd) + drift * cash[i])
                 + 1.1 * points[i] * shock_side * shocked)
        close[:, i] = level + price
    opened = np.column_stack([level, close[:, :-1]]) + 0.25 * rng.integers(-1, 2, close.shape)
    wick = 0.35 * points * rng.exponential(1.0, (2, *close.shape))
    high, low = np.maximum(opened, close) + wick[0], np.minimum(opened, close) - wick[1]
    volume = np.maximum(1, np.round(contracts * rng.lognormal(0.0, 0.35, close.shape)))
    # Rounding outward keeps every open and close inside its bar.
    ohlc = [np.round(opened * 4) / 4, np.ceil(high * 4) / 4, np.floor(low * 4) / 4, np.round(close * 4) / 4]
    return grid_from_arrays(dates, [*(p + shift for p in ohlc), volume], dataset_id)


BASE = 15_000.0


def hand_grid():
    """Twelve sessions with an identical opening hour. The last one is rejected from its upper band at m = 1050.

    From 08:31 CT closes alternate at +60 and -60 points around BASE. Each bar spans both, so its typical price is +20
    or -20, VWAP stays near 0 and sigma near 20. Volume is constant.
    """
    dates = session_dates("2024-01-22", "2024-02-06")
    close = np.zeros((len(dates), MINUTES.size))
    swing = (MINUTES >= 931) & (MINUTES <= 1049)
    close[:, swing] = np.where(MINUTES[swing] % 2 == 1, 60.0, -60.0)
    close[-1, MINUTES >= 1050] = 38.0
    opened = np.column_stack([np.zeros(len(dates)), close[:, :-1]])
    prices = [opened, np.maximum(opened, close), np.minimum(opened, close), close]
    return grid_from_arrays(dates, [*(BASE + p for p in prices), np.full(close.shape, 100.0)], "hand_worked")


def reference_events(grid, z_entry, er_max):
    """The rules of design.md written a second time, from direct weighted moments instead of running sums."""
    rows, widths = [], []
    for d in range(len(grid.days)):
        if grid.is_shortened[d]:
            continue
        path = np.r_[grid.O[d, 931], grid.C[d, 931:991]]
        efficiency = abs(path[-1] - path[0]) / np.abs(np.diff(path)).sum()
        width = grid.H[d, 931:991].max() - grid.L[d, 931:991].min()
        past = widths[-20:]
        widths.append(width)
        if len(past) < 10 or efficiency > er_max or not 0.6 <= width / np.median(past) <= 1.5:
            continue
        bars = slice(931, 1231)
        typical = (grid.H[d, bars] + grid.L[d, bars] + grid.C[d, bars]) / 3
        weights = np.tril(np.broadcast_to(grid.V[d, bars], (300, 300)))         # row m sees bars 931..m
        weights = weights / weights.sum(axis=1, keepdims=True)
        vwaps = weights @ typical
        sigmas = np.sqrt((weights * (typical[None, :] - vwaps[:, None]) ** 2).sum(axis=1))
        touched, used, was_out, free = None, True, 0, 0
        for m, vwap, sigma in zip(range(931, 1231), vwaps, sigmas):
            gap = grid.C[d, m] - vwap
            if grid.L[d, m] <= vwap <= grid.H[d, m]:
                touched, used = m, False
            is_out = int(np.sign(gap)) if sigma > 0 and abs(gap) >= z_entry * sigma else 0
            if is_out == 0 and was_out * gap > 0 and not used and m >= max(1050, free) and m - touched <= 90:
                stop, target = int(sigma / 0.25 + 0.5), int(abs(gap) / 0.25 + 0.5)
                if stop >= 40 and target >= stop:
                    free, used = m + 60, True
                    rows.append((d, m, 1, -was_out, stop, target, free))
            was_out = is_out
    return np.array(rows, dtype=np.int64).reshape(-1, 7)


def setUpModule():
    global GRID
    GRID = synthetic_grid()


class SignalTests(unittest.TestCase):
    def test_synthetic_grid_is_realistic(self):
        self.assertGreaterEqual(len(GRID.days), 180)
        self.assertTrue(GRID.is_shortened.any())
        for d, end in enumerate(GRID.session_end):
            for bars in (GRID.O, GRID.H, GRID.L, GRID.C, GRID.V):
                self.assertTrue(np.isfinite(bars[d, 1:end + 1]).all())
        self.assertTrue(np.nanmin(GRID.V) >= 1)
        self.assertTrue((GRID.H[:, 1:] >= np.fmax(GRID.O, GRID.C)[:, 1:])[np.isfinite(GRID.H[:, 1:])].all())
        self.assertTrue((GRID.L[:, 1:] <= np.fmin(GRID.O, GRID.C)[:, 1:])[np.isfinite(GRID.L[:, 1:])].all())

    def test_hand_worked_event_for_every_arm(self):
        # Through m = 1049 the typical prices are +40 once (08:31 opens at 0), +20 59 times and -20 59 times. VWAP is
        # 40/119 = 0.34, sigma = sqrt(48800/119 - 0.11) = 20.25, and the +60 close is 2.95 sigma out.
        # At m = 1050 the typical price is (60 + 38 + 38)/3 = 45.33, VWAP = 85.33/120 = 0.711 and
        # sigma = sqrt(50855.1/120 - 0.51) = 20.574. The +38 close is 37.289 points out, 1.81 sigma: back inside.
        # The stop is 20.574/0.25 = 82.3 -> 82 ticks and the target 37.289/0.25 = 149.2 -> 149 ticks.
        grid = hand_grid()
        for arm, params in ARMS.items():
            with self.subTest(arm=arm):
                np.testing.assert_array_equal(strategy.generate_events(grid, MNQ, params),
                                              [(len(grid.days) - 1, 1050, 1, -1, 82, 149, 1110)])

    def test_matches_independent_reference(self):
        for arm, params in ARMS.items():
            with self.subTest(arm=arm):
                expected = reference_events(GRID, **params)
                self.assertGreater(len(expected), 0)
                np.testing.assert_array_equal(strategy.generate_events(GRID, MNQ, params), expected)

    def test_parameters_are_monotonic(self):
        rows = {arm: set(map(tuple, strategy.generate_events(GRID, MNQ, p).tolist())) for arm, p in ARMS.items()}
        for loose, strict in strategy.GRID_LAYOUT:
            self.assertLess(rows[strict], rows[loose])                  # a stricter balance test only removes days
        for loose, strict in zip(*strategy.GRID_LAYOUT):
            self.assertLess(len(rows[strict]), len(rows[loose]))        # a higher band is reached less often

    def test_reads_only_cash_bars_up_to_1330(self):
        # Overnight levels, the open gap and everything after 13:30 CT are out of reach, on every session.
        other = deepcopy(GRID)
        for bars in (other.O, other.H, other.L, other.C, other.V):
            bars[:, :strategy.OPEN_FIRST_M] = bars[:, :strategy.OPEN_FIRST_M] * 1.9 + 777.0
            bars[:, strategy.ENTRY_LAST_M + 1:] = np.nan
        for params in ARMS.values():
            np.testing.assert_array_equal(strategy.generate_events(other, MNQ, params),
                                          strategy.generate_events(GRID, MNQ, params))

    def test_back_adjustment_and_mirror(self):
        shifts = 0.25 * np.random.default_rng(1).integers(-8000, 8000, (len(GRID.days), 1))
        shifted, mirrored = deepcopy(GRID), deepcopy(GRID)
        for bars in (shifted.O, shifted.H, shifted.L, shifted.C):
            bars += shifts
        mirrored = replace(mirrored, O=30_000 - GRID.O, H=30_000 - GRID.L, L=30_000 - GRID.H, C=30_000 - GRID.C)
        for params in ARMS.values():
            events = strategy.generate_events(GRID, MNQ, params)
            np.testing.assert_array_equal(strategy.generate_events(shifted, MNQ, params), events)
            flipped = strategy.generate_events(mirrored, MNQ, params)
            flipped[:, 3] *= -1
            np.testing.assert_array_equal(flipped, events)

    def test_missing_bars(self):
        holes = deepcopy(GRID)
        gone = np.random.default_rng(2).random(GRID.C.shape) < 0.03
        for bars in (holes.O, holes.H, holes.L, holes.C, holes.V):
            bars[gone] = np.nan
        holes.V[np.random.default_rng(3).random(GRID.V.shape) < 0.02] = 0.0
        for params in ARMS.values():
            events = lucid_bridge.validate_generic_events(strategy.generate_events(holes, MNQ, params), holes)
            self.assertGreater(len(events), 0)
            self.assertFalse(gone[events[:, 0], events[:, 1]].any())
        empty = deepcopy(GRID)
        for bars in (empty.O, empty.H, empty.L, empty.C, empty.V):
            bars[:] = np.nan
        self.assertEqual(strategy.generate_events(empty, MNQ, ARMS["z200_er16"]).shape, (0, 7))

    def test_refuses_other_instruments_and_parameters(self):
        good = ARMS["z200_er16"]
        for instrument, params in ((load_instrument("ES"), good), (MNQ, {"z_entry": 2.0}), (MNQ, good | {"hold": 30}),
                                   (MNQ, good | {"z_entry": float("nan")}), (MNQ, good | {"er_max": 0.0})):
            with self.assertRaises(ValueError):
                strategy.generate_events(GRID, instrument, params)


class EventContractTests(unittest.TestCase):
    def test_every_arm(self):
        A = compute_yardstick(GRID)
        sessions = len(GRID.days)
        for arm, params in ARMS.items():
            with self.subTest(arm=arm):
                raw = strategy.generate_events(GRID, MNQ, params)
                self.assertEqual((raw.dtype, raw.ndim, raw.shape[1]), (np.dtype(np.int64), 2, 7))
                events = lucid_bridge.validate_generic_events(raw, GRID)
                d, dec, sleeve, side, stop, target, exit_m = events.T
                self.assertTrue(12 <= len(events) <= sessions, len(events))
                self.assertEqual(set(side), {-1, 1})
                self.assertEqual(set(sleeve), set(strategy.SLEEVES))
                self.assertTrue(((dec >= 1050) & (dec <= 1230)).all())
                self.assertTrue((exit_m <= 1290).all() and (exit_m <= GRID.session_end[d]).all())
                self.assertTrue((stop >= 40).all() and (stop <= 800).all() and (target >= stop).all())
                self.assertFalse(GRID.is_shortened[d].any())
                same_day = d[1:] == d[:-1]
                self.assertTrue((np.diff(d) >= 0).all() and (dec[1:] >= exit_m[:-1])[same_day].all())

                # Every decision becomes a priced trade in the funded engine.
                eo, E, flags, names = lucid_bridge.build_phase1_tape(GRID, A, raw, mode="standalone")
                P, _, info = lucid_bridge.price_phase1_tape(GRID, A, eo, E, flags, names,
                                                            lucid_bridge.SCENARIOS["track2_4tick"],
                                                            warmup_end_date="2023-06-15")
                self.assertTrue(np.isfinite(P).all())
                self.assertEqual(info["n_filled_funded"], len(events))
                self.assertTrue((P[:, 1] <= exit_m).all())

    def test_layout_and_thresholds(self):
        self.assertTrue(2 <= len(ARMS) <= 4)
        self.assertEqual(sorted(np.ravel(strategy.GRID_LAYOUT)), sorted(ARMS))
        self.assertEqual((strategy.STUDY_MODE, sorted(strategy.THRESHOLDS)),
                         ("composite", ["delta_min", "max_outlay", "max_ruin_prob"]))
        z = [[ARMS[a]["z_entry"] for a in row] for row in strategy.GRID_LAYOUT]
        er = [[ARMS[a]["er_max"] for a in row] for row in strategy.GRID_LAYOUT]
        self.assertTrue((np.diff(z, axis=0) > 0).all() and (np.diff(z, axis=1) == 0).all())
        self.assertTrue((np.diff(er, axis=1) < 0).all() and (np.diff(er, axis=0) == 0).all())


class CausalityTests(unittest.TestCase):
    def test_bridge_suite_for_every_arm(self):
        for arm, params in ARMS.items():
            with self.subTest(arm=arm):
                receipt = lucid_bridge.verify_causality_suite(GRID, MNQ, strategy.generate_events, params)
                self.assertGreaterEqual(min(receipt.values()), 6)

    def test_around_the_first_and_last_decision(self):
        for arm, params in ARMS.items():
            events = strategy.generate_events(GRID, MNQ, params)
            for day, minute in (events[0, :2], events[-1, :2]):
                for m in (minute - 1, minute, minute + 1):
                    with self.subTest(arm=arm, day=day, m=m):
                        for probe in (lucid_bridge.assert_causal_strategy, lucid_bridge.assert_truncated_future_causal):
                            probe(GRID, MNQ, strategy.generate_events, params, probe_day=int(day), probe_m=int(m))

    def test_a_peeking_version_fails(self):
        def peek(grid, instrument, params):
            events = strategy.generate_events(grid, instrument, params)
            d, m = events[:, 0], events[:, 1]
            return events[events[:, 3] * (grid.C[d, m + 1] - grid.C[d, m]) > 0]     # keep trades that start well

        with self.assertRaises(AssertionError):
            lucid_bridge.verify_causality_suite(GRID, MNQ, peek, ARMS["z200_er16"])


class FillTests(unittest.TestCase):
    """Six trades worked by hand, from the strategy's own event through the funded engine.

    The hand-worked event is short, filled at the 1051 open: +38. Its stop is +38 + 20.50 = +58.50 and its target is
    +38 - 37.25 = +0.75. Changing later bars cannot change the event.
    """

    def trade(self, *bars, slip=0.0, stop_first=True):
        grid = hand_grid()
        d = len(grid.days) - 1
        for m, o, h, l, c in bars:
            grid.O[d, m], grid.H[d, m], grid.L[d, m], grid.C[d, m] = BASE + o, BASE + h, BASE + l, BASE + c
        events = strategy.generate_events(grid, MNQ, ARMS["z200_er16"])
        self.assertEqual(events.tolist(), [[d, 1050, 1, -1, 82, 149, 1110]])
        A = np.full(len(grid.days), 200.0)
        eo, E, flags, _ = lucid_bridge.build_phase1_tape(grid, A, events, mode="standalone")
        slips = np.full(4, slip)
        P = precompute_generic_funded_paths(grid.O, grid.H, grid.L, grid.C, grid.session_end, A, eo, E, flags, slips,
                                            slips, slips, np.zeros((len(A), 4)), False, stop_first, 1365)
        return tuple(P[0, [3, 1, 2]])                   # reason (1 stop, 2 target, 3 time), minute, points

    def test_target_needs_a_trade_through(self):
        self.assertEqual(self.trade((1060, 38, 38, 0.50, 10)), (2, 1060, 37.25))
        self.assertEqual(self.trade((1060, 38, 38, 0.75, 38)), (3, 1110, 0.0))      # touched only

    def test_stop(self):
        self.assertEqual(self.trade((1055, 38, 58.50, 38, 50)), (1, 1055, -20.5))
        # Two ticks per leg. The bracket hangs from the actual fill, +37.50, so only the exit's half point adds up.
        self.assertEqual(self.trade((1055, 38, 58.50, 38, 50), slip=2.0), (1, 1055, -21.0))

    def test_gap_through_the_stop(self):
        self.assertEqual(self.trade((1056, 70, 72, 65, 66)), (1, 1056, -32.0))

    def test_bar_touching_both(self):
        both = (1057, 38, 60, 0, 30)
        self.assertEqual(self.trade(both), (1, 1057, -20.5))
        self.assertEqual(self.trade(both, stop_first=False), (2, 1057, 37.25))

    def test_timed_exit(self):
        self.assertEqual(self.trade((1110, 38, 38, 30, 30)), (3, 1110, 8.0))

    def test_half_day_is_skipped(self):
        grid = hand_grid()
        ends = grid.session_end.copy()
        ends[-1] = 1140
        half = replace(grid, session_end=ends, is_shortened=ends <= data.CASH_LAST_M)
        self.assertEqual(len(strategy.generate_events(half, MNQ, ARMS["z200_er16"])), 0)


def grid_missing_a_timed_exit():
    """GRID without the bar at one minute where a fade times out, and the date of that session."""
    raw = strategy.generate_events(GRID, MNQ, ARMS["z200_er16"])
    eo, E, flags, names = lucid_bridge.build_phase1_tape(GRID, None, raw, mode="standalone")
    P, _, _ = lucid_bridge.price_phase1_tape(GRID, np.full(len(GRID.days), 200.0), eo, E, flags, names,
                                             lucid_bridge.SCENARIOS["base"], warmup_end_date="2023-06-15")
    timed = np.flatnonzero((P[:, 3] == 3) & (P[:, 1] == E[:, 6]))
    d, m = int(E[timed[len(timed) // 2], 0]), int(E[timed[len(timed) // 2], 6])
    grid = deepcopy(GRID)
    for bars in (grid.O, grid.H, grid.L, grid.C, grid.V):
        bars[d, m] = np.nan
    return grid, grid.dates[d]


class IncompleteSessionTests(unittest.TestCase):
    def price(self, grid):
        raw = strategy.generate_events(grid, MNQ, ARMS["z200_er16"])
        eo, E, flags, names = lucid_bridge.build_phase1_tape(grid, None, raw, mode="standalone")
        return lucid_bridge.price_phase1_tape(grid, np.full(len(grid.days), 200.0), eo, E, flags, names,
                                              lucid_bridge.SCENARIOS["base"], warmup_end_date="2023-06-15")[0]

    def test_a_missing_exit_bar_crashes_the_engine_and_is_dropped(self):
        holed, date = grid_missing_a_timed_exit()
        with self.assertRaisesRegex(ValueError, "Missing exit bar"):
            self.price(holed)
        cleaned, dropped = run_study.drop_incomplete(holed)
        self.assertEqual((dropped, len(cleaned.days)), ([date], len(GRID.days) - 1))
        self.assertNotIn(date, cleaned.dates)
        self.assertIn("minus 1 incomplete", cleaned.dataset_id)
        self.assertTrue(np.isfinite(self.price(cleaned)).all())

    def test_complete_grids_are_untouched(self):
        self.assertIs(run_study.drop_incomplete(GRID)[0], GRID)        # half-days end early by design and stay


class StudyTests(unittest.TestCase):
    def test_synthetic_smoke_study(self):
        self.assertGreater(len(build_events(GRID)[1]), 0)      # the incumbent trades on these bars too
        with tempfile.TemporaryDirectory() as tmp:
            result = lucid_bridge.run_phase1_lucid_study(
                "slot08-synthetic-smoke", GRID, strategy.generate_events, strategy.PARAM_GRID, strategy.GRID_LAYOUT,
                study_s=4, eras={"synthetic_2023": ("2023-07-01", "2023-12-31"),
                                 "synthetic_2024": ("2024-01-01", "2024-06-28")},
                warmup_end_date="2023-07-01", ledger_path=Path(tmp) / "trials.jsonl", mode=strategy.STUDY_MODE,
                secondary_grid=synthetic_grid(shift=283.75, dataset_id="synthetic_backadj"),
                blocks=(5,), B=4, horizon=20, allow_small_b_synthetic=True, allow_non_decision_unknown=True,
                report_out=Path(tmp) / "decision.md", **strategy.THRESHOLDS)
            self.assertEqual(TrialLedger(Path(tmp) / "trials.jsonl").verify_chain(), result["ledger_head"])
            self.assertIn(result["lead"], (Path(tmp) / "decision.md").read_text(encoding="utf-8"))
        self.assertEqual(set(result["verdicts"]), set(ARMS))
        self.assertEqual((result["mode"], result["reserves_5"]), ("composite", [2000.0] * 5))
        for arm in ARMS:
            self.assertGreater(result["composite_overlap"][arm]["generic_trade_days"], 0)
        self.assertTrue(all(np.isfinite(r["mean"]) for r in result["rows"]))

    def test_run_study_script(self):
        """`run_study.main` end to end on the canonical eras. Only the bars, B and the commit check are replaced."""
        real, seen = lucid_bridge.run_phase1_lucid_study, {}

        def small(*args, **kwargs):
            seen.update(kwargs)
            return real(*args, **kwargs | {"B": 4, "allow_small_b_synthetic": True, "allow_non_decision_unknown": True})

        holed, date = grid_missing_a_timed_exit()
        env = {"HARNESS_STUDY_S": "5", "HARNESS_RESERVATION_ID": "", "HARNESS_CODE_VERSION": ""}
        printed = io.StringIO()
        with (tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, env),
              mock.patch.object(data, "load_unadj_dev", return_value=holed),
              mock.patch.object(data, "load_nt_backadj", return_value=GRID) as backadj,
              mock.patch.object(lucid_bridge, "run_phase1_lucid_study", side_effect=small), redirect_stdout(printed)):
            self.assertEqual(run_study.main(Path(tmp)), 0)
            self.assertTrue((Path(tmp) / "ledger" / "trials.jsonl").is_file())
            self.assertTrue((Path(tmp) / "reports" / "decision.md").is_file())
        backadj.assert_called_once_with("research")
        self.assertEqual((seen["study_s"], seen["B"], seen["mode"]), (5, 1000, "composite"))
        self.assertEqual({key: seen[key] for key in strategy.THRESHOLDS}, strategy.THRESHOLDS)
        self.assertEqual(seen["eras"], {"era_2020_2023": ("2020-05-26", "2023-12-31"),
                                        "era_2024_2026": ("2024-01-01", "2026-07-31")})
        summary = json.loads(printed.getvalue())
        self.assertEqual((summary["study_s"], set(summary["arms"])), (5, set(ARMS)))
        self.assertEqual(summary["dropped_sessions"], {"primary": [date], "secondary": []})
        self.assertEqual(run_study.PACK, Path(__file__).resolve().parent)


if __name__ == "__main__":
    unittest.main(verbosity=2)
