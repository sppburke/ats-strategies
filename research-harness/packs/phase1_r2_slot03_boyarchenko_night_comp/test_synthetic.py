"""Deterministic checks of the NIGHT_LONG composite on synthetic bars. No market data is read."""
from contextlib import redirect_stdout
from copy import deepcopy
from dataclasses import replace
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import numpy as np
import pandas as pd

from harness import data, lucid_bridge, stats
from harness.fleet_sim import _NEW, _Account, _funded_day, eval_step_day
from harness.instruments import load_calendar, load_instrument
from harness.optimizer import assert_causal_strategy
from harness.registry import Phase1Registry, min_bootstrap_for_study, params_digest
from harness.signals import build_events, compute_yardstick
import run_study
import strategy
from strategy import ARM_POLICIES, GRID_LAYOUT, PARAM_GRID, RESERVATION_PARAMS, THRESHOLDS, generate_events

MNQ = load_instrument("MNQ")
CALENDAR = load_calendar("cme_equity_index")
ALL_DOWN, SHARP = PARAM_GRID["z000_cap900"], PARAM_GRID["z050_cap900"]
BASE = 10_000.0


def trading_dates(start, count):
    """The first `count` CME sessions from `start`, early closes included."""
    days = pd.bdate_range(start, periods=count + 20).strftime("%Y-%m-%d")
    return [day for day in days if day not in CALENDAR.full_holidays][:count]


def make_grid(dates, O, H, L, C, V):  # noqa: E741
    days = np.asarray(dates, dtype="datetime64[D]").astype(np.int64)
    end = np.array([CALENDAR.session_end(day) for day in dates], dtype=np.int64)
    for bars in (O, H, L, C, V):
        bars[:, 0] = np.nan
        for d, last in enumerate(end):
            bars[d, last + 1:] = np.nan
    return data.BarGrid(days, list(dates), O, H, L, C, V, ref=np.array([data._reference_minute(d) for d in days]),
                        session_end=end, is_shortened=end <= data.CASH_LAST_M)


def hand_grid(changes):
    """Flat sessions at 10,000 with a 100-point cash range that close the cash session `changes[d]` points from its open."""
    shape = (len(changes), data.LAST_M + 1)
    O, H, L, C = (np.full(shape, BASE) for _ in range(4))
    H[:, 1000], L[:, 1000] = BASE + 60, BASE - 40
    C[:, 1320] = BASE + np.asarray(changes, dtype=float)
    H[:, 1320], L[:, 1320] = np.maximum(O, C)[:, 1320], np.minimum(O, C)[:, 1320]
    return make_grid(trading_dates("2022-09-06", len(changes)), O, H, L, C, np.full(shape, 10.0))    # no early closes


def set_bar(grid, d, m, o, h, l, c):
    grid.O[d, m], grid.H[d, m], grid.L[d, m], grid.C[d, m] = o, h, l, c


def after_change(points):
    """Row 21 decides on session 20's change. Sessions 0-19 alternate +10 and -10, so sigma = sqrt(2000 / 19) = 10.26."""
    return hand_grid([10.0, -10.0] * 10 + [points, 0.0, 0.0])


def price_night(grid, scenario="base"):
    """The first night trade's row of engine paths (stop pts, exit bar, raw pts, reason, entry, exit), plus the tape."""
    A = compute_yardstick(grid)
    eo, E, flag, names = lucid_bridge.build_phase1_tape(grid, A, generate_events(grid, MNQ, ALL_DOWN), mode="standalone")
    P, ev, _ = lucid_bridge.price_phase1_tape(grid, A, eo, E, flag, names, lucid_bridge.SCENARIOS[scenario],
                                              warmup_end_date=grid.dates[0])
    return P[0], (A, eo, E, ev)


def random_grid(count=212, seed=7):
    """A tick-aligned random walk, quiet overnight and loud in cash hours, so VORB, VBreak2 and NIGHT_LONG all trade."""
    rng = np.random.default_rng(seed)
    shape = (count, data.LAST_M + 1)
    scale = np.where(np.arange(shape[1]) >= 931, 8.0, 2.5)
    steps = np.round(rng.normal(0.0, scale, shape) * 4) / 4
    C = 12_000.0 + np.cumsum(steps.ravel()).reshape(shape)
    O = C - steps  # noqa: E741
    wick = np.round(np.abs(rng.normal(0.0, scale / 2, (2, *shape))) * 4) / 4
    return make_grid(trading_dates("2021-01-04", count), O, np.maximum(O, C) + wick[0], np.minimum(O, C) - wick[1], C,
                     rng.integers(50, 500, shape).astype(float))


class CausalityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grid = random_grid()

    def test_suite_passes_for_every_arm(self):
        for arm, params in PARAM_GRID.items():
            with self.subTest(arm=arm):
                self.assertGreater(len(generate_events(self.grid, MNQ, params)), 20)
                receipt = lucid_bridge.verify_causality_suite(self.grid, MNQ, generate_events, params)
                self.assertGreaterEqual(receipt["perturbation_probes"], 5)
                self.assertGreaterEqual(receipt["nan_truncated_probes"], 5)

    def test_boundaries_around_the_signal_the_decision_and_the_exit(self):
        for params in (ALL_DOWN, SHARP):
            days = generate_events(self.grid, MNQ, params)[:, 0]
            for d in map(int, (days[0], days[len(days) // 2], days[-1])):
                for probe in [(d - 1, m) for m in (930, 931, 1319, 1320, 1380)] + [(d, m) for m in (1, 359, 360, 361, 600)]:
                    with self.subTest(params=params, probe=probe):
                        assert_causal_strategy(self.grid, MNQ, generate_events, params, probe_day=probe[0], probe_m=probe[1])
                        lucid_bridge.assert_truncated_future_causal(
                            self.grid, MNQ, generate_events, params, probe_day=probe[0], probe_m=probe[1])

    def test_peeking_versions_fail_the_same_suite(self):
        def asks_whether_the_exit_bar_exists(grid, instrument, params):
            events = generate_events(grid, instrument, params)
            return events[np.isfinite(grid.C[events[:, 0], 600])]

        def conditions_on_the_coming_cash_session(grid, instrument, params):
            events = generate_events(grid, instrument, params)
            return events[strategy.cash_changes(grid)[events[:, 0]] > -1e9]

        for peek in (asks_whether_the_exit_bar_exists, conditions_on_the_coming_cash_session):
            with self.subTest(peek=peek.__name__), self.assertRaisesRegex(AssertionError, "look-ahead"):
                lucid_bridge.verify_causality_suite(self.grid, MNQ, peek, ALL_DOWN)


class HandWorkedEventTests(unittest.TestCase):
    def test_01_down_day_gives_one_exact_event(self):
        # Median cash range 100 points x 0.30 = 30 points = 120 ticks. Decide at 23:00 CT, leave at 03:00 CT.
        events = generate_events(after_change(-4.0), MNQ, ALL_DOWN)
        np.testing.assert_array_equal(events, [[21, 360, 1, 1, 120, 0, 600]])
        self.assertEqual(events.dtype, np.int64)

    def test_02_threshold_is_half_a_trailing_deviation(self):
        # 0.5 x 10.26 = 5.13 points: -5.00 stays below it and -5.25 clears it. Flat and up days never trade.
        for change, all_down, sharp in ((-5.25, 1, 1), (-5.0, 1, 0), (-0.25, 1, 0), (0.0, 0, 0), (4.0, 0, 0)):
            grid = after_change(change)
            with self.subTest(change=change):
                self.assertEqual(len(generate_events(grid, MNQ, ALL_DOWN)), all_down)
                self.assertEqual(len(generate_events(grid, MNQ, SHARP)), sharp)

    def test_03_stop_never_drops_below_forty_ticks(self):
        grid = after_change(-4.0)
        grid.H[:, 1000], grid.L[:, 1000] = BASE + 10, BASE - 10    # 20-point range x 0.30 = 24 ticks
        self.assertEqual(generate_events(grid, MNQ, ALL_DOWN)[0, 4], 40)

    def test_04_early_closes(self):
        grid = after_change(-4.0)
        short_prior = replace(grid, session_end=grid.session_end.copy())
        short_prior.session_end[20] = 1140                         # no 15:00 CT close to measure
        self.assertEqual(len(generate_events(short_prior, MNQ, ALL_DOWN)), 0)
        short_today = replace(grid, session_end=grid.session_end.copy())
        short_today.session_end[21] = 915                          # an 08:15 CT close still leaves the whole night
        np.testing.assert_array_equal(generate_events(short_today, MNQ, ALL_DOWN), [[21, 360, 1, 1, 120, 0, 600]])

    def test_05_missing_signal_or_decision_bars_give_no_event(self):
        for name, d, m in (("O", 20, 931), ("C", 20, 1320), ("C", 21, 360)):
            grid = after_change(-4.0)
            getattr(grid, name)[d, m] = np.nan
            with self.subTest(bar=(name, d, m)):
                self.assertEqual(len(generate_events(grid, MNQ, ALL_DOWN)), 0)

    def test_06_a_dropped_session_is_not_replaced_by_an_older_one(self):
        # Rows 21, 23 and 25 fell 10 points, so rows 22, 24 and 26 trade. Without row 26, the next row must not use row 25.
        grid = hand_grid([10.0, -10.0] * 13 + [4.0, 0.0])
        self.assertEqual(generate_events(grid, MNQ, ALL_DOWN)[:, 0].tolist(), [22, 24, 26])
        keep = np.arange(len(grid.dates)) != 26
        cut = replace(grid, dates=[day for day, k in zip(grid.dates, keep) if k],
                      **{name: getattr(grid, name)[keep] for name in
                         ("days", "O", "H", "L", "C", "V", "ref", "session_end", "is_shortened")})
        self.assertEqual(generate_events(cut, MNQ, ALL_DOWN)[:, 0].tolist(), [22, 24])

    def test_07_sharper_threshold_keeps_a_subset_of_identical_rows(self):
        grid = random_grid()
        wide, sharp = (set(map(tuple, generate_events(grid, MNQ, p))) for p in (ALL_DOWN, SHARP))
        self.assertTrue(sharp < wide)

    def test_08_minutes_match_the_loader_in_winter_and_summer(self):
        # UTC open stamps through the production loader: 22:59, 02:59, 08:30 and 14:59 CT close at m = 360, 600, 931, 1320.
        stamps = ["2024-01-11T04:59Z", "2024-01-11T08:59Z", "2024-01-11T14:30Z", "2024-01-11T20:59Z",
                  "2024-07-11T03:59Z", "2024-07-11T07:59Z", "2024-07-11T13:30Z", "2024-07-11T19:59Z"]
        bars = pd.DataFrame({"ts": pd.to_datetime(stamps, utc=True), "open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0,
                             "volume": 1.0})
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "synthetic.parquet"
            bars.to_parquet(path, index=False)
            grid = data.load_unadj_dev(path)
        self.assertEqual(grid.dates, ["2024-01-11", "2024-07-11"])
        for row in grid.C:
            self.assertEqual(np.flatnonzero(np.isfinite(row)).tolist(), [360, 600, 931, 1320])


class HandWorkedFillTests(unittest.TestCase):
    def setUp(self):
        self.grid = after_change(-4.0)
        set_bar(self.grid, 21, 361, BASE + 1, BASE + 1, BASE, BASE)               # the fill, at 10,001.00

    def test_09_timed_exit(self):
        set_bar(self.grid, 21, 600, BASE, BASE + 13.5, BASE, BASE + 13.5)
        np.testing.assert_allclose(price_night(self.grid)[0], [30.0, 600, 12.5, 3, 10_001.0, 10_013.5])
        # Two ticks lost on each side: 10,001.50 to 10,013.00.
        np.testing.assert_allclose(price_night(self.grid, "track2_2tick")[0], [30.0, 600, 11.5, 3, 10_001.5, 10_013.0])

    def test_10_stop_and_gap_through_the_stop(self):
        touched = deepcopy(self.grid)
        set_bar(touched, 21, 400, BASE, BASE, BASE - 30, BASE - 20)               # low 9,970 is under the 9,971 stop
        np.testing.assert_allclose(price_night(touched)[0], [30.0, 400, -30.0, 1, 10_001.0, 9_971.0])
        set_bar(self.grid, 21, 400, BASE - 40, BASE - 35, BASE - 45, BASE - 40)   # opens below it, so the loss is larger
        np.testing.assert_allclose(price_night(self.grid)[0], [30.0, 400, -41.0, 1, 10_001.0, 9_960.0])

    def test_11_missing_exit_bar_is_carried_instead_of_failing_the_study(self):
        set_bar(self.grid, 21, 599, BASE, BASE + 7.25, BASE, BASE + 7.25)
        for name in "OHLCV":
            getattr(self.grid, name)[21, 600] = np.nan
        with self.assertRaisesRegex(ValueError, "Missing exit bar"):
            price_night(self.grid)
        carried, count = run_study.carry_exit_bar(self.grid)
        self.assertEqual((count, carried.V[21, 600]), (1, 0.0))
        self.assertIn("carried_0300ct_1", carried.dataset_id)
        np.testing.assert_allclose(price_night(carried)[0], [30.0, 600, 6.25, 3, 10_001.0, 10_007.25])
        for name in "OHLCV":                                                      # nothing traded all night: no fill either
            getattr(self.grid, name)[21, 361:601] = np.nan
        same, count = run_study.carry_exit_bar(self.grid)
        self.assertEqual((count, price_night(same)[0][0]), (0, 0.0))

    def test_12_carrying_a_bar_leaves_the_incumbent_untouched(self):
        grid = random_grid()
        for name in "OHLCV":
            getattr(grid, name)[130:200:7, 600] = np.nan
        carried, count = run_study.carry_exit_bar(grid)
        self.assertEqual(count, 10)
        np.testing.assert_array_equal(build_events(grid)[1], build_events(carried)[1])
        np.testing.assert_array_equal(compute_yardstick(grid), compute_yardstick(carried))

    def test_13_one_stopped_night_ends_a_fresh_evaluation(self):
        # floor(2,000 / 60) = 33 micros. Fees tighten the stop to 117 ticks: 33 x (58.50 + 1.00) = 1,963.50 dollars lost.
        set_bar(self.grid, 21, 400, BASE, BASE, BASE - 30, BASE - 20)
        A, eo, E, ev = price_night(self.grid)[1]
        cash, floor, status = ev.first[21]
        self.assertAlmostEqual(cash, -1_963.5)
        self.assertEqual((floor, status), (-2_000.0, 0.0))
        self.assertEqual(eval_step_day(22, cash, floor, A, eo, E, ev)[2], -1)     # 36.50 of room left: replaced next session


class HandWorkedPolicyTests(unittest.TestCase):
    """One funded day with 30-point stops: night +80, VORB +160, VBreak2 +10 points, as (P&L per micro) x 2 dollars."""

    E = np.array([[0, 360, 4, 1, 120, 0, 600], [0, 960, 2, 1, 120, 0, 0], [0, 1140, 3, 1, 120, 0, 0]], dtype=float)
    P = np.array([[30, 600, 80, 3, 0, 0], [30, 1000, 160, 2, 0, 0], [30, 1200, 10, 3, 0, 0]], dtype=float)

    def day(self, policy, state=_NEW, first=0):
        rows = slice(first, None)
        return _funded_day(0, np.array([0, 3 - first]), self.E[rows], self.P[rows], state, policy)[1]

    def test_14_first_payout_cycle_no_longer_chokes_vorb(self):
        # Night: 7.5% of 2,000 buys 2 micros, modeled 2 x (160 - 2) = 316, booked 318. 316 is over 300, so v9 stops there.
        # VORB: 2 more, modeled +636 to 952, booked 318 + 638 = 956. 952 is over 900, so only the uncapped arm goes on.
        # VBreak2: 7.5% of the 2,952 of room buys 3 micros, 3 x 19 = 57 more.
        policies, _ = lucid_bridge.resolve_arm_policies(PARAM_GRID, arm_policies=ARM_POLICIES)
        self.assertAlmostEqual(self.day(lucid_bridge.lucid_phase1_policy()), 318.0)
        for arm, net in (("z000_cap900", 956.0), ("z050_cap900", 956.0), ("z000_capoff", 1_013.0), ("z050_capoff", 1_013.0)):
            with self.subTest(arm=arm):
                self.assertAlmostEqual(self.day(policies[arm]), net)

    def test_15_repeat_cycles_keep_the_300_dollar_cap_and_still_choke(self):
        # After a payout every arm is v9 again: 10% of 2,400 buys 4 micros, 4 x 159 = 636 booked, then nothing.
        policies, _ = lucid_bridge.resolve_arm_policies(PARAM_GRID, arm_policies=ARM_POLICIES)
        paid = _Account(2_500.0, 100.0, 2_500.0, 0.0, 1, 0)
        for policy in (lucid_bridge.lucid_phase1_policy(), *policies.values()):
            self.assertAlmostEqual(self.day(policy, paid), 636.0)

    def test_16_the_looser_cap_also_changes_the_incumbent_without_any_night_trade(self):
        # VORB alone books 2 x 319 = 638, modeled 636. v9 stops there. The arms let VBreak2 add 3 x 19 = 57, so a gain
        # over v9 can't be credited to NIGHT_LONG alone.
        policies, _ = lucid_bridge.resolve_arm_policies(PARAM_GRID, arm_policies=ARM_POLICIES)
        self.assertAlmostEqual(self.day(lucid_bridge.lucid_phase1_policy(), first=1), 638.0)
        for policy in policies.values():
            self.assertAlmostEqual(self.day(policy, first=1), 695.0)

    def test_17_policies_change_only_the_first_cycle_cap(self):
        _, resolved = lucid_bridge.resolve_arm_policies(PARAM_GRID, arm_policies=ARM_POLICIES)
        _, incumbent = lucid_bridge.resolve_arm_policies({"v9": {}})
        for arm, policy in resolved.items():
            self.assertEqual(policy, incumbent["v9"] | {"f_day_cap_p1": PARAM_GRID[arm]["f_day_cap_p1"]})


class CompositeTapeTests(unittest.TestCase):
    def test_18_incumbent_is_unmodified_and_shares_no_bar_with_the_night(self):
        grid = random_grid()
        A = compute_yardstick(grid)
        _, incumbent, _, _ = lucid_bridge.build_phase1_tape(grid, A, None, mode="incumbent")
        eo, E, flag, names = lucid_bridge.build_phase1_tape(grid, A, generate_events(grid, MNQ, ALL_DOWN), mode="composite")
        self.assertEqual({int(code) for code in incumbent[:, 2]}, {2, 3})
        np.testing.assert_array_equal(E[flag == 1], incumbent)
        P, _, _ = lucid_bridge.price_phase1_tape(grid, A, eo, E, flag, names, lucid_bridge.SCENARIOS["base"],
                                                 warmup_end_date=grid.dates[0])
        self.assertTrue((P[flag == 0, 1] <= 600).all())
        self.assertGreaterEqual(incumbent[:, 1].min(), 944)


class StudyTests(unittest.TestCase):
    """Reserve in a temporary registry, then run the whole study through run_study.run, as Stage 2 does."""

    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.tmp = Path(folder.name)
        cls.registry = Phase1Registry(cls.tmp / "registry" / "phase1_lucid_mnq.jsonl")
        cls.reservation = cls.registry.reserve(
            strategy.MECHANISM_KEY, json.loads(json.dumps(RESERVATION_PARAMS)), pack_id="synthetic", slot=3,
            dataset_hashes={"synthetic": "0" * 64}, code_version="synthetic", **THRESHOLDS)
        env = {"HARNESS_STATE": str(cls.tmp), "HARNESS_STUDY_S": str(cls.reservation["study_s"]),
               "HARNESS_RESERVATION_ID": cls.reservation["reservation_id"], "HARNESS_CODE_VERSION": "synthetic"}
        patcher = mock.patch.dict(os.environ, env)
        patcher.start()
        cls.addClassCleanup(patcher.stop)

        cls.primary, cls.secondary = random_grid(), random_grid(seed=8)
        for name in "OHLCV":
            getattr(cls.primary, name)[150, 600] = np.nan
        dates = cls.primary.dates
        cls.settings = {
            "eras": {"era_a": (dates[125], dates[167]), "era_b": (dates[168], dates[211])}, "warmup_end_date": dates[125],
            "B": 4, "horizon": 20, "blocks": (5,), "allow_small_b_synthetic": True,
            "ledger_path": cls.tmp / "trials.jsonl", "report_out": cls.tmp / "decision.md"}
        cls.result = run_study.run(cls.primary, cls.secondary, cls.reservation["study_s"], **cls.settings)

    def test_19_reservation_round_trip(self):
        rebuilt = lucid_bridge.build_policy_reservation_payload(
            PARAM_GRID, GRID_LAYOUT, strategy.STUDY_MODE, arm_policies=ARM_POLICIES, fixed=strategy.FIXED)
        self.assertEqual(self.reservation["params_hash"], params_digest(rebuilt))
        out = io.StringIO()
        with redirect_stdout(out):
            run_study.main(["--print-reservation"])
        self.assertEqual(self.reservation["params_hash"], params_digest(json.loads(out.getvalue())))

    def test_20_a_different_policy_is_refused_before_any_trial(self):
        changed = deepcopy(ARM_POLICIES)
        changed["z000_cap900"]["f_day_cap_p1"] = 600.0
        ledger = self.tmp / "refused.jsonl"
        with self.assertRaisesRegex(ValueError, "disagree with open reservation"):
            run_study.run(self.primary, self.secondary, self.reservation["study_s"],
                          **self.settings | {"arm_policies": changed, "ledger_path": ledger})
        self.assertFalse(ledger.exists())

    def test_21_report_and_ledger(self):
        rows = [json.loads(line) for line in (self.tmp / "trials.jsonl").read_text().splitlines()]
        self.assertEqual([r["status"] for r in rows], ["GENESIS"] + ["PRE_REGISTERED"] * 4 + ["COMPLETED"] * 4)
        self.assertEqual((rows[0]["n_trials"], self.result["n_trials"]), (113_231, 113_235))
        self.assertEqual(stats.TrialLedger(self.tmp / "trials.jsonl").verify_chain(), self.result["ledger_head"])
        report = (self.tmp / "decision.md").read_text()
        for text in (*PARAM_GRID, self.result["ledger_head"], "off (0)", "$900.00", "carried_0300ct_1"):
            self.assertIn(text, report)
        self.assertEqual(self.result["carried_exit_bars"], {"primary": 1, "secondary": 0})
        for arm in PARAM_GRID:
            self.assertGreater(self.result["composite_overlap"][arm]["generic_trade_days"], 0)
            self.assertGreater(self.result["composite_overlap"][arm]["incumbent_trade_days"], 0)

    def test_22_main_uses_the_assigned_settings_and_prints_json(self):
        out = io.StringIO()
        with (mock.patch.dict(os.environ, {"HARNESS_STUDY_S": "10"}),
              mock.patch.object(run_study.data, "load_unadj_dev", return_value=self.primary),
              mock.patch.object(run_study.data, "load_nt_backadj", return_value=self.secondary) as secondary,
              mock.patch.object(run_study, "run_phase1_lucid_study", return_value=dict(self.result)) as study,
              redirect_stdout(out)):
            self.assertEqual(run_study.main([]), 0)
        secondary.assert_called_once_with("research")
        expected = {
            "study_s": 10, "B": 1100, "blocks": (21, 63), "warmup_end_date": "2020-05-26", "mode": "composite",
            "eras": {"era_2020_2023": ("2020-05-26", "2023-12-31"), "era_2024_2026": ("2024-01-01", "2026-07-31")},
            "incumbent_descendant": True, "arm_policies": ARM_POLICIES, "delta_min": 1250.0, "max_ruin_prob": 0.08,
            "max_outlay": 4500.0, "ledger_path": run_study.PACK / "ledger" / "trials.jsonl",
            "report_out": run_study.PACK / "reports" / "decision.md"}
        self.assertEqual({k: v for k, v in study.call_args.kwargs.items() if k != "secondary_grid"}, expected)
        self.assertEqual(min_bootstrap_for_study(10), 1100)
        printed = json.loads(out.getvalue(), parse_constant=lambda name: self.fail(f"{name} is not JSON"))
        self.assertEqual(len(printed["primary_base"]), 4 * 2)
        with mock.patch.dict(os.environ, {"HARNESS_STUDY_S": ""}), self.assertRaisesRegex(SystemExit, "HARNESS_STUDY_S"):
            run_study.main([])


if __name__ == "__main__":
    unittest.main()
