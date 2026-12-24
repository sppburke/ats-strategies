"""Tests on synthetic bars and a temporary registry. No market data, and nothing is written to the pack.

    HARNESS_STATE=... PYTHONPATH=src:. python3 -B -m unittest -v packs.phase3_r1_slot09_mgc_donchian_trend_mffu.test_synthetic
"""

from dataclasses import replace
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import warnings

import numpy as np

from harness import datasets, lucid_bridge as lucid, mffu_sim, prop_bridge, registry, stats
from harness.data import BarGrid
from harness.instruments import load_calendar, load_instrument
from harness.optimizer import assert_causal_strategy
from harness.signals import compute_yardstick
from harness.studies import one_micro_trades
from packs.phase3_r1_slot09_mgc_donchian_trend_mffu import run_study, strategy
from packs.phase3_r1_slot09_mgc_donchian_trend_mffu.run_study import CONTROLS, GRID_LAYOUT, PARAM_GRID, build_design
from packs.phase3_r1_slot09_mgc_donchian_trend_mffu.strategy import generate_events
from packs.phase3_r1_slot09_mgc_donchian_trend_mffu.synthetic import make_grid, trading_dates


MGC = load_instrument("MGC")
SCENARIOS = prop_bridge.resolve_economics("mffu", "MGC")["cost_scenarios"]
FEE = 2.58
ERA_BREAK = int(list(prop_bridge.GOLD_ERAS.values())[1][0][:4])
STUDY_WINDOW = dict(start=f"{ERA_BREAK - 1}-08-01", end=f"{ERA_BREAK}-04-15")


def by_session(events):
    return {(int(e[0]), int(e[2])): e for e in events}


class SignalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grid = make_grid(11, 0.5)
        cls.events = {arm: generate_events(cls.grid, MGC, p) for arm, p in PARAM_GRID.items()}

    def test_every_event_respects_the_firm_and_the_calendar(self):
        for arm, events in self.events.items():
            with self.subTest(arm):
                day, dec, sleeve, side, stop, target, exit_m = events.T
                self.assertEqual(events.dtype, np.int64)
                self.assertGreater(len(events), 500)
                self.assertEqual(len(by_session(events)), len(events), "one London and one COMEX entry per session")
                self.assertGreaterEqual(day.min(), strategy.SCALE_SESSIONS)
                self.assertTrue((stop >= 20).all() and (target == 0).all() and np.isin(side, (-1, 1)).all())
                np.testing.assert_array_equal(exit_m, np.minimum(1325, self.grid.session_end[day]))
                self.assertTrue((dec < exit_m).all())
                opens = np.array([strategy.london_open_minute(self.grid.dates[d]) for d in day])
                london = sleeve == 1
                self.assertTrue(((dec > opens) & (dec <= 860))[london].all())
                self.assertTrue(((dec > 875) & (dec <= 1110))[~london].all())
                self.assertTrue(self.grid.is_shortened[day].any(), "early closes are traded too")

    def test_decisions_avoid_both_release_windows(self):
        """A next-bar open has the same timestamp as the decision close. Delayed fills are tested separately."""
        for events in self.events.values():
            decisions = events[:, 1]
            for release in (870, 1200):
                self.assertFalse(((decisions >= release - 6) & (decisions <= release + 5)).any())

    def test_both_parameters_are_monotonic(self):
        for stop in (20, 30):
            narrow, wide = (by_session(self.events[f"{kind}_stop{stop}"]) for kind in ("day", "prior"))
            self.assertLess(len(wide), len(narrow))
            self.assertTrue(all(key in narrow and narrow[key][1] <= e[1] for key, e in wide.items()))
        for kind in ("day", "prior"):
            tight, loose = self.events[f"{kind}_stop20"], self.events[f"{kind}_stop30"]
            np.testing.assert_array_equal(np.delete(tight, 4, axis=1), np.delete(loose, 4, axis=1))
            self.assertTrue((tight[:, 4] < loose[:, 4]).all())

    def test_absolute_price_level_is_irrelevant(self):
        for ticks in (12347, -150_000, 2000.5):
            moved = replace(self.grid, **{k: getattr(self.grid, k) + ticks * MGC.tick_size for k in "OHLC"})
            for arm, p in PARAM_GRID.items():
                np.testing.assert_array_equal(generate_events(moved, MGC, p), self.events[arm])

    def test_stop_is_rounded_half_up_in_whole_ticks_with_a_floor(self):
        self.assertEqual(strategy.stop_ticks(np.full(20, 200.0), 20), 40)
        self.assertEqual(strategy.stop_ticks(np.repeat([202.0, 203.0], 10), 20), 41)        # 40.5
        self.assertEqual(strategy.stop_ticks(np.full(20, 60.0), 30), 20)                    # 18 is below the floor

    def test_london_open_tracks_both_clock_changes(self):
        for date, minute in {"2024-01-10": 540, "2024-03-12": 600, "2024-04-02": 540,
                             "2024-10-29": 600, "2024-11-05": 540}.items():
            self.assertEqual(strategy.london_open_minute(date), minute, date)

    def test_a_channel_with_most_bars_missing_is_not_traded(self):
        day = int(self.events["day_stop20"][5, 0])
        holes = replace(self.grid, **{k: getattr(self.grid, k).copy() for k in "OHLC"})
        for bars in (holes.O, holes.H, holes.L, holes.C):
            bars[day, 2:480] = np.nan
        remaining = by_session(generate_events(holes, MGC, PARAM_GRID["day_stop20"]))
        self.assertNotIn((day, 1), remaining)

    def test_missing_lows_do_not_count_as_channel_observations(self):
        grid = scripted("2024-03-05", BREAK)
        grid.L[-1, 1:300] = np.nan
        result = generate_events(grid, MGC, PARAM_GRID["day_stop20"])
        self.assertEqual((result.shape, result.dtype), ((0, 7), np.int64))

    def test_only_a_close_beyond_the_frozen_extreme_counts(self):
        grid = scripted("2024-03-05", {
            540: (20_000, 20_050, 20_000, 20_050),
            541: (20_050, 20_080, 20_040, 20_050),  # wick and close on the boundary
            542: (20_050, 20_051, 20_050, 20_051),
            875: (20_051, 20_100, 20_050, 20_100),
            876: (20_100, 20_101, 20_099, 20_101),
        })
        np.testing.assert_array_equal(generate_events(grid, MGC, PARAM_GRID["day_stop20"]),
                                      [[20, 542, 1, 1, 40, 0, 1325], [20, 876, 2, 1, 40, 0, 1325]])
        np.testing.assert_array_equal(generate_events(grid, MGC, PARAM_GRID["prior_stop30"]),
                                      [[20, 876, 2, 1, 60, 0, 1325]])

    def test_unregistered_parameters_are_refused(self):
        for params in ({}, {"channel_sessions": 0}, {"channel_sessions": -1, "stop_pct": 20},
                       {"channel_sessions": 0, "stop_pct": 20.0}, {"channel_sessions": 0, "stop_pct": 20, "x": 1}):
            with self.assertRaises(ValueError):
                generate_events(self.grid, MGC, params)


class CausalityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Holds the October clock-mismatch week, Thanksgiving, Christmas Eve and the era boundary.
        cls.grid = make_grid(12, 0.5, start="2024-09-16", end="2025-01-24")

    def probes(self, events):
        for sleeve in (1, 2):
            for e in events[events[:, 2] == sleeve][[0, -1]]:
                yield from ((int(e[0]), int(e[1]) + step) for step in (-1, 0, 1))
        short = int(np.flatnonzero(self.grid.is_shortened)[0])
        mismatch = next(d for d, date in enumerate(self.grid.dates) if strategy.london_open_minute(date) == 600)
        yield from ((short, 700), (short, int(self.grid.session_end[short]) - 1), (mismatch, 600), (mismatch, 601))
        yield from ((0, 1), (len(self.grid.dates) - 1, 1379))

    def test_every_arm_ignores_the_future(self):
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            for arm, p in PARAM_GRID.items():
                with self.subTest(arm):
                    receipt = lucid.verify_causality_suite(self.grid, MGC, generate_events, p)
                    self.assertGreaterEqual(min(receipt.values()), 5)
                    for day, m in self.probes(generate_events(self.grid, MGC, p)):
                        assert_causal_strategy(self.grid, MGC, generate_events, p, probe_day=day, probe_m=m)
                        lucid.assert_truncated_future_causal(self.grid, MGC, generate_events, p, probe_day=day, probe_m=m)

    def test_a_strategy_that_reads_the_exit_price_is_caught(self):
        def peek(grid, instrument, params):
            events = generate_events(grid, instrument, params)
            day, dec, exit_m = events[:, 0], events[:, 1], events[:, 6]
            events[:, 3] = np.where(grid.C[day, exit_m] > grid.C[day, dec], 1, -1)
            return events
        with self.assertRaises(AssertionError):
            lucid.verify_causality_suite(self.grid, MGC, peek, PARAM_GRID["day_stop20"])

    def test_a_strategy_that_checks_whether_a_later_bar_exists_is_caught(self):
        """Moving later prices cannot expose this one. Removing the bars does."""
        def peek(grid, instrument, params):
            events = generate_events(grid, instrument, params)
            return events[np.isfinite(grid.C[events[:, 0], events[:, 6]])]
        p = PARAM_GRID["day_stop20"]
        day, m = map(int, generate_events(self.grid, MGC, p)[3, :2])
        assert_causal_strategy(self.grid, MGC, peek, p, probe_day=day, probe_m=m)
        with self.assertRaisesRegex(AssertionError, "Truncated-future"):
            lucid.assert_truncated_future_causal(self.grid, MGC, peek, p, probe_day=day, probe_m=m)


def scripted(date: str, bars: dict[int, tuple]) -> BarGrid:
    """Twenty flat sessions at 20,000 ticks ($2,000.0) with a 200-tick range, then `date` with the given bars.

    On `date` the Asia session spans 19,970 to 20,030. bars maps a minute to its open, high, low and close in ticks,
    and each close carries forward until the next listed minute.
    """
    dates = trading_dates("MGC", str(np.datetime64(date) - 45), date)[-21:]
    end = np.array([load_calendar(MGC.calendar_name).session_end(d) for d in dates], dtype=np.int64)
    O = np.where(np.arange(1381) <= end[:, None], 20_000.0, np.nan)
    O[:, 0] = np.nan
    H, L, C = O.copy(), O.copy(), O.copy()
    H[:-1, 700], L[:-1, 700] = 20_100, 19_900
    H[-1, 100], L[-1, 200] = 20_030, 19_970
    for m, bar in sorted(bars.items()):
        for prices, value in zip((O, H, L, C), bar):
            prices[-1, m + 1:end[-1] + 1] = bar[3]
            prices[-1, m] = value
    O, H, L, C = (np.round(a) * MGC.tick_size for a in (O, H, L, C))
    days = np.array(dates, dtype="datetime64[D]").astype(np.int64)
    return BarGrid(days, dates, O, H, L, C, np.ones_like(O), ref=np.ones(21, dtype=np.int64), session_end=end,
                   is_shortened=end < 1380, symbol="MGC", dataset_id="scripted", price_adjustment="back_adjusted")


# The 03:00 close at 20,035 is above the Asia high of 20,030. The next bar opens at 20,036.
BREAK = {600: (20_000, 20_035, 20_000, 20_035), 601: (20_036, 20_040, 20_030, 20_040)}


class HandWorkedTradeTests(unittest.TestCase):
    """The median range is 200 ticks, so a 20% stop is 40 ticks. One tick on one MGC contract is $1.00."""

    def price(self, date, bars, world="base", arm="day_stop20"):
        grid = scripted(date, bars)
        events = generate_events(grid, MGC, PARAM_GRID[arm])
        self.assertEqual(len(events), 1)
        yard = compute_yardstick(grid)
        tape = eo, E, _, _ = lucid.build_phase1_tape(grid, yard, events, mode="standalone")
        paths, ev, _ = lucid.price_phase1_tape(
            grid, yard, *tape, SCENARIOS[world], warmup_end_date=grid.dates[0], max_exit_m=mffu_sim.SAFETY_FLAT,
            max_micros=30, instrument=MGC, news_flatten_m=mffu_sim.news_flatten_m(grid.dates, E, grid.O))
        return events[0], paths[0], (yard, eo, E, paths, ev)

    def check(self, date, bars, *, decision, fill, exit_m, exit_px, reason, dollars, world="base", arm="day_stop20"):
        event, path, _ = self.price(date, bars, world, arm)
        self.assertEqual(tuple(event[1:4]), decision)
        ticks = np.round(path[[0, 2, 4, 5]] / MGC.tick_size, 6)
        self.assertEqual((ticks[2], path[1], ticks[3], path[3]), (fill, exit_m, exit_px, reason))
        self.assertEqual(ticks[1], decision[2] * (exit_px - fill))
        self.assertAlmostEqual(ticks[1] * MGC.tick_size * MGC.point_value - FEE, dollars, places=9)

    def test_1_long_winner_held_to_the_flat_time(self):
        self.check("2024-03-05", BREAK | {1200: (20_040, 20_240, 20_040, 20_236)}, decision=(600, 1, 1),
                   fill=20_036, exit_m=1325, exit_px=20_236, reason=3, dollars=200 - FEE)

    def test_2_stop_hit_inside_a_bar(self):
        self.check("2024-03-05", BREAK | {650: (20_010, 20_010, 19_990, 19_992)}, decision=(600, 1, 1),
                   fill=20_036, exit_m=650, exit_px=19_996, reason=1, dollars=-40 - FEE)

    def test_3_gap_through_the_stop_fills_at_the_open(self):
        self.check("2024-03-05", BREAK | {700: (19_980, 19_985, 19_975, 19_980)}, decision=(600, 1, 1),
                   fill=20_036, exit_m=700, exit_px=19_980, reason=1, dollars=-56 - FEE)

    def test_4_short_from_the_comex_window(self):
        self.check("2024-03-05", {900: (20_000, 20_000, 19_965, 19_965), 901: (19_964, 19_966, 19_960, 19_960),
                                  1250: (19_960, 19_960, 19_860, 19_864)}, decision=(900, 2, -1),
                   fill=19_964, exit_m=1325, exit_px=19_864, reason=3, dollars=100 - FEE)

    def test_5_early_close_exits_at_the_last_bar(self):
        self.check("2024-05-27", BREAK | {1150: (20_040, 20_190, 20_040, 20_186)}, decision=(600, 1, 1),
                   fill=20_036, exit_m=1230, exit_px=20_186, reason=3, dollars=150 - FEE)

    def test_6_two_ticks_of_slippage_on_each_side(self):
        self.check("2024-03-05", BREAK | {1200: (20_040, 20_240, 20_040, 20_236)}, decision=(600, 1, 1),
                   fill=20_038, exit_m=1325, exit_px=20_234, reason=3, dollars=196 - FEE, world="track2_1x")

    def test_7_listed_fomc_day_is_flat_five_minutes_before(self):
        self.check("2026-06-17", BREAK | {1150: (20_040, 20_140, 20_040, 20_136), 1250: (20_136, 20_300, 20_136, 20_286)},
                   decision=(600, 1, 1), fill=20_036, exit_m=1195, exit_px=20_136, reason=3, dollars=100 - FEE)

    def test_8_evaluation_bar_touching_stop_and_target_counts_as_the_stop(self):
        """Risk 25% of $2,000 at $40 each: 12 contracts. $875 a day plus $2 internal cost each: a 75-tick target."""
        self.assertEqual(mffu_sim._eval_size(40, 0, 0.0, -2000.0, 0.0, 1.0, 2.0, FEE, 30), (12, 75))
        bars = BREAK | {620: (20_040, 20_120, 19_990, 20_050)}
        for world, dollars in (("base", 12 * (-40 - FEE)), ("target_first", 12 * (75 - FEE))):
            _, _, (yard, eo, E, _, ev) = self.price("2024-03-05", bars, world)
            state, status = mffu_sim._eval_day(20, yard, eo, E, ev, mffu_sim._NEW)
            self.assertAlmostEqual(state.confirmed_profit, dollars, places=9)
            self.assertEqual(status, 0)

    def test_9_funded_account_keeps_a_whole_trend_day_and_pays_it_out_uncapped(self):
        """1,000 ticks twice. 7.5% of $2,000 buys 3 contracts, then 10% of the room above the $100 floor buys 7."""
        _, _, (_, eo, E, paths, ev) = self.price("2024-03-05", BREAK | {1200: (20_040, 21_040, 20_040, 21_036)})
        state, paid = mffu_sim._funded_day(20, eo, E, paths, ev, mffu_sim._NEW)
        self.assertAlmostEqual(state.confirmed_profit, 3 * (1000 - FEE), places=9)
        self.assertEqual((state.floor, paid), (100.0, 0.0))
        state, paid = mffu_sim._funded_day(20, eo, E, paths, ev, state)
        self.assertAlmostEqual(paid, 10 * (1000 - FEE) - 3600, places=9)
        self.assertAlmostEqual(state.confirmed_profit, 3600.0, places=9)
        # After a payout, $3,500 of room at 10% buys eight micros. Repeat past five payouts.
        for count in range(2, 8):
            state, paid = mffu_sim._funded_day(20, eo, E, paths, ev, state)
            self.assertEqual(state.paid, count)
            self.assertAlmostEqual(paid, 8 * (1000 - FEE), places=9)
            self.assertAlmostEqual(state.confirmed_profit, 3600.0, places=9)

    def test_10_evaluation_needs_a_trade_through_the_limit(self):
        # Entry 20,036 ticks. Exactly 20,111 only touches the 75-tick target.
        # With no fill, the terminal 20,050 gives 14 ticks per contract.
        for high, gain in ((20_111, 14), (20_112, 75)):
            with self.subTest(high=high):
                bars = BREAK | {620: (20_040, high, 20_030, 20_050)}
                _, _, (yard, eo, E, _, ev) = self.price("2024-03-05", bars)
                state, status = mffu_sim._eval_day(20, yard, eo, E, ev, mffu_sim._NEW)
                self.assertEqual(status, 0)
                self.assertAlmostEqual(state.confirmed_profit, 12 * (gain - FEE), places=9)

    def test_11_missing_opens_cannot_delay_a_funded_fill_into_listed_news(self):
        # Simulate a known 07:30 release. A 07:20 signal cannot enter at 07:24.
        bars = {860: (20_000, 20_035, 20_000, 20_035),
                861: (np.nan,) * 4, 865: (20_036, 20_040, 20_030, 20_040)}
        with mock.patch.object(mffu_sim, "news_minutes", return_value=(870,)):
            event, path, (_, _, _, _, ev) = self.price("2024-03-05", bars)
            self.assertEqual(event[1], 860)
            self.assertEqual(ev.fills[0, 0], 865)  # evaluation has its own rules
            self.assertEqual(path[0], 0)          # funded order vetoed
            bars[864] = (20_036, 20_040, 20_030, 20_040)
            self.check("2024-03-05", bars, decision=(860, 1, 1), fill=20_036,
                       exit_m=865, exit_px=20_040, reason=3, dollars=4 - FEE)

    def test_12_an_open_london_position_excludes_a_second_comex_trade(self):
        grid = scripted("2024-03-05", BREAK | {900: (20_040, 20_060, 20_040, 20_060)})
        events = generate_events(grid, MGC, PARAM_GRID["day_stop20"])
        yard = compute_yardstick(grid)
        tape = eo, E, _, _ = lucid.build_phase1_tape(grid, yard, events, mode="standalone")
        paths, ev, _ = lucid.price_phase1_tape(
            grid, yard, *tape, SCENARIOS["base"], warmup_end_date=grid.dates[0],
            instrument=MGC, max_exit_m=1325, max_micros=30)
        self.assertEqual(len(events), 2)
        np.testing.assert_array_equal(one_micro_trades(E, paths), [0])
        account, _ = mffu_sim._funded_day(20, eo, E, paths, ev, mffu_sim._NEW)
        self.assertAlmostEqual(account.confirmed_profit, 3 * (24 - FEE), places=9)


class ReservationTests(unittest.TestCase):
    """The host's admission steps, replayed against a registry in a temporary folder."""

    SHA, HASHES = "a" * 40, {"phase3/mgc.parquet": "b" * 64}

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.pack = Path(folder.name) / run_study.PACK.name
        self.ledger = self.pack / "ledger/trials.jsonl"
        self.set_env(HARNESS_STATE=folder.name, HARNESS_PHASE="phase3", HARNESS_CODE_VERSION=self.SHA)
        hashes = mock.patch.object(datasets, "verified_dataset_hashes", return_value=self.HASHES)
        self.hashes = hashes.start()
        self.addCleanup(hashes.stop)
        self.registry = registry.Phase1Registry(phase="phase3")
        self.registry.init()

    def set_env(self, **values):
        env = mock.patch.dict(os.environ, values)
        env.start()
        self.addCleanup(env.stop)

    def reserve(self):
        """What the launcher and sandbox.sh do with the output of --print-reservation."""
        script = run_study.PACK / "run_study.py"
        printed = subprocess.run([sys.executable, "-B", script, "--print-reservation"], check=True, capture_output=True, text=True)
        spec = json.loads(printed.stdout)
        row = self.registry.reserve(
            spec["mechanism_key"], spec["params"], hypothesis_family=spec["hypothesis_family"], pack_id=self.pack.name,
            dataset_hashes=self.HASHES, code_version=self.SHA, require_design=True, slot=9, pack_ledger_path=self.ledger,
            **{k: float(spec[k]) for k in ("delta_min", "max_ruin_prob", "max_outlay")})
        self.set_env(HARNESS_RESERVATION_ID=row["reservation_id"], HARNESS_STUDY_S=str(row["study_s"]))
        return row

    def test_first_study_of_an_independent_family(self):
        row = self.reserve()
        self.assertEqual((row["study_s"], row["alpha_s"], row["min_B"], row["prior_trials_total"]), (1, 0.05, 1000, 0))
        self.assertEqual(row["hypothesis_family"], "mgc_donchian_mffu_trend")
        self.assertEqual(row["params_hash"], registry.params_digest(build_design()))
        self.assertGreaterEqual(CONTROLS["B"], row["min_B"])
        self.registry.verify_chain()
        with self.assertRaisesRegex(ValueError, "Duplicate cell"):
            self.reserve()

    def test_canonical_design_and_firm_contract(self):
        design = build_design()
        self.assertEqual((design["phase"], design["symbol"], design["firm"]), ("phase3", "MGC", "mffu"))
        self.assertEqual(design["era_bounds"], prop_bridge.GOLD_ERAS)
        self.assertEqual(set(design["feeds"]), {"primary", "mnq"})
        self.assertEqual(design["arms"], dict(param_grid=PARAM_GRID, grid_layout=GRID_LAYOUT, mode="standalone"))
        self.assertEqual(design["cost_scenarios"], SCENARIOS)
        self.assertEqual(design["blocks"], [21, 63])
        self.assertEqual(design["horizon"], 252)
        config = design["economics"]
        self.assertEqual((config["n_slots"], config["max_micros"], config["max_exit_m"]), (3, 30, 1325))
        self.assertEqual(mffu_sim.MFFU["strategy_v3_defaults"]["funded_day_cap_usd"], 0)
        self.assertEqual((MGC.tick_size, MGC.point_value), (0.1, 10.0))
        self.assertEqual((config["base_rt_fee"], config["stress_rt_fee"], config["default_slippage_ticks"]),
                         (FEE, 4.50, 2))
        max_sessions = max(len(trading_dates(s, start, end)) for s in ("MGC", "MNQ")
                           for start, end in design["era_bounds"].values())
        registry.check_bootstrap_memory(design["B"], max_sessions, design["horizon"], design["bootstrap_stride"])

    def test_scoring_requires_exactly_the_reserved_design(self):
        row, design = self.reserve(), build_design()
        info = prop_bridge._verify_reservation(design, 1, self.SHA, self.ledger)
        self.assertEqual(info["reservation_id"], row["reservation_id"])

        def refuse(why, changed=design, s=1, sha=self.SHA, ledger=self.ledger):
            with self.subTest(why), self.assertRaises(ValueError):
                prop_bridge._verify_reservation(changed, s, sha, ledger)

        tighter = {arm: p | {"stop_pct": p["stop_pct"] - 1} for arm, p in PARAM_GRID.items()}
        refuse("other stops", prop_bridge.build_prop_reservation_payload(tighter, GRID_LAYOUT, **CONTROLS))
        refuse("a lower bar", prop_bridge.build_prop_reservation_payload(PARAM_GRID, GRID_LAYOUT, **CONTROLS | {"delta_min": 1.0}))
        refuse("another study number", s=2)
        refuse("another commit", sha="c" * 40)
        refuse("another ledger", ledger=self.pack / "ledger/second.jsonl")
        self.hashes.return_value = {"phase3/mgc.parquet": "d" * 64}
        refuse("other bars")
        self.hashes.return_value = self.HASHES
        self.registry.complete(row["reservation_id"], "COMPLETED", {})
        refuse("a closed reservation")

    def test_reserved_run_registers_every_arm_and_closes_it_after_a_crash(self):
        """The real entry point, up to scoring. The bars are synthetic and scoring is replaced by a crash."""
        self.reserve()
        grids = dict(primary=make_grid(13, 0.5, **STUDY_WINDOW),
                     mnq=make_grid(14, symbol="MNQ", daily_ticks=(800.0, 900.0), **STUDY_WINDOW))
        with (mock.patch.object(run_study, "PACK", self.pack), mock.patch.object(sys, "argv", ["run_study.py"]),
              mock.patch.object(prop_bridge, "_load_grids", return_value=grids),
              mock.patch.object(prop_bridge, "_score", side_effect=RuntimeError("scoring reached"))):
            with self.assertRaisesRegex(RuntimeError, "scoring reached"):
                run_study.main()
        genesis, *rows = stats._verified_rows(self.ledger.read_bytes())
        self.assertEqual((genesis["n_trials"], [r["status"] for r in rows]), (0, ["PRE_REGISTERED"] * 4 + ["FAILED"] * 4))
        self.assertEqual({r["hypothesis_id"] for r in rows[:4]}, set(PARAM_GRID))
        self.assertTrue(all(r["params"]["study_s"] == 1 and r["git_sha"] == self.SHA for r in rows[:4]))


class StudyTests(unittest.TestCase):
    def test_diversification_uses_intersecting_dates_and_zeroes_for_idle_days(self):
        candidate = {"2024-08-01": 10., "2024-08-02": -4., "2024-08-05": None,
                     "2024-08-06": 2., "2024-08-07": 100.}
        incumbent = {"2024-08-08": -100., "2024-08-06": 5., "2024-08-05": -4.,
                     "2024-08-02": -2., "2024-08-01": None}
        diag = prop_bridge.diversification(candidate, incumbent)
        self.assertEqual((diag["aligned_sessions"], diag["candidate_days"], diag["mnq_days"],
                          diag["overlap_days"], diag["mnq_losing_days"]), (4, 3, 3, 2, 2))
        self.assertEqual(diag["overlap_rate"], 2 / 3)
        self.assertEqual(diag["jaccard"], 0.5)
        self.assertEqual(diag["cond_pnl_on_mnq_losing_days"], -2.)
        self.assertAlmostEqual(diag["daily_net_corr"], np.corrcoef([10, -4, 0, 2], [0, -2, -4, 5])[0, 1])

    @mock.patch.dict(os.environ, HARNESS_RESERVATION_ID="", HARNESS_CODE_VERSION="")
    def test_full_synthetic_study_discloses_its_limits(self):
        primary = make_grid(15, 0.9, **STUDY_WINDOW)
        mnq = replace(make_grid(16, symbol="MNQ", daily_ticks=(800.0, 900.0), **STUDY_WINDOW),
                      price_adjustment="unadjusted")
        # Drop a different late date on each feed. Equal row counts cannot establish alignment.
        primary.O[-2, 1] = np.nan
        mnq.C[-3, 1325] = np.nan
        with tempfile.TemporaryDirectory() as folder:
            ledger, report = Path(folder) / "trials.jsonl", Path(folder) / "report.md"
            result = prop_bridge.run_prop_study(
                "synthetic", primary, generate_events, PARAM_GRID, GRID_LAYOUT, study_s=1, ledger_path=ledger,
                report_out=report, mnq_grid=mnq, git_sha="synthetic", allow_small_b_synthetic=True, **CONTROLS | {"B": 20})
            self.assertEqual(stats.TrialLedger(ledger).verify_chain(), result["ledger_head"])
            text = report.read_text(encoding="utf-8")

        self.assertEqual(result["restrictions"], ["PROVISIONAL_SINGLE_FEED", "PROVISIONAL_INCOMPLETE_NEWS", "SYNTHETIC"])
        self.assertFalse(result["actionable_change"])
        self.assertEqual((result["alpha_s"], result["n_trials"]), (0.05, 4))
        self.assertIn("PROVISIONAL_SINGLE_FEED", text)
        self.assertIn("PROVISIONAL_INCOMPLETE_NEWS", text)
        self.assertIn("mnq_diagnostics", text)
        self.assertEqual(set(result["causality"]["primary"]), set(PARAM_GRID))
        self.assertEqual(result["dropped"], {"primary": [primary.dates[-2]], "mnq": [mnq.dates[-3]]})
        self.assertEqual({row["era"] for row in result["rows"]}, set(prop_bridge.GOLD_ERAS))
        self.assertEqual({row["arm"] for row in result["rows"]}, {*PARAM_GRID, "no_trade"})
        self.assertEqual({row["scenario"] for row in result["rows"]}, set(SCENARIOS))
        self.assertEqual({row["L"] for row in result["rows"] if row["scenario"] == "base"}, {21, 63})
        warm = CONTROLS["warmup_sessions"]
        common = (set(primary.dates[warm:]) & set(mnq.dates[warm:])) - {primary.dates[-2], mnq.dates[-3]}
        for arm in PARAM_GRID:
            overlap = result["mnq_diagnostics"][arm]
            self.assertEqual(overlap["aligned_sessions"], len(common))
            self.assertGreater(overlap["candidate_days"], 50)
            self.assertIsNotNone(overlap["daily_net_corr"])
            self.assertIsNotNone(overlap["cond_pnl_on_mnq_losing_days"])


if __name__ == "__main__":
    unittest.main()
