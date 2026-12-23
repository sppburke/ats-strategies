"""Cross-asset execution, account and study regressions. Run with python3 tests/test_generic_optimizer.py."""

import json
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from harness import data, stats
from harness.account import DIRECT_ACCOUNT_COLUMNS, DirectAccountConfig, simulate_direct_account
from harness.fleet_sim import precompute_funded_paths
from harness.instruments import CalendarSpec, InstrumentSpec, load_calendar, load_instrument, round_trip_fee, to_ticks
from harness.optimizer import assert_causal_strategy, run_generic_study, simulate_generic_trades
from packs.example_orb.strategy import SLEEVES, generate_orb_events


class InstrumentTests(unittest.TestCase):
    def test_calendar_and_price_terms(self):
        for name, tick, value, overnight, start, length in [
                ("MNQ", .25, 2., True, 1020, 1380), ("ES", .25, 50., True, 1020, 1380),
                ("SPY_EQUITY", .01, 1., False, 570, 390)]:
            instrument = load_instrument(name)
            self.assertIsInstance(instrument, InstrumentSpec)
            self.assertEqual(instrument, load_instrument(data.ROOT / "configs" / "instruments" / f"{name}.json"))
            self.assertEqual((instrument.tick_size, instrument.point_value), (tick, value))
            calendar = load_calendar(instrument.calendar_name)
            self.assertIsInstance(calendar, CalendarSpec)
            self.assertEqual((calendar.overnight_session, calendar.open_minute_of_day()), (overnight, start))
            self.assertEqual(calendar.session_end("2024-11-22"), length)
            self.assertTrue(calendar.is_shortened("2024-11-29"))
            with self.assertRaises(ValueError):
                calendar.session_end("2024-12-25")

    def test_ticks_and_round_trip_fees(self):
        self.assertEqual(to_ticks(600.18, .01), 60018)
        self.assertEqual(to_ticks(-10., .25), -40)
        with self.assertRaises(ValueError):
            to_ticks(600.185, .01)
        self.assertEqual(round_trip_fee(load_instrument("MNQ"), 18000, 18200, 3), 3.)
        self.assertAlmostEqual(round_trip_fee(load_instrument("ES"), 5000, 5100, 2), 8.72)
        spy = load_instrument("SPY_EQUITY")
        self.assertAlmostEqual(round_trip_fee(spy, 500, 510, 100), 1. + 505 * 100 * .5 / 10000)
        self.assertEqual(round_trip_fee(spy, 500, 510, 100, fee_per_unit_rt=0., fee_bps_notional_rt=0.), 0.)

    @staticmethod
    def grid(name, *stamps):
        bars = pd.DataFrame({key: np.arange(len(stamps)) + 100. for key in data.OHLCV})
        return data.build_instrument_grid(pd.DatetimeIndex(stamps), bars, load_instrument(name))

    def test_equity_fridays_regular_hours_and_early_close(self):
        grid = self.grid("SPY_EQUITY", "2024-11-22 09:28", "2024-11-22 09:30", "2024-11-22 09:31",
                         "2024-11-22 16:00", "2024-11-22 16:01", "2024-11-23 11:00", "2024-11-29 13:00")
        self.assertEqual(grid.dates, ["2024-11-22", "2024-11-29"])
        self.assertEqual(grid.C.shape, (2, 391))
        np.testing.assert_array_equal(grid.session_end, [390, 210])
        np.testing.assert_array_equal(grid.is_shortened, [False, True])
        np.testing.assert_array_equal(np.argwhere(np.isfinite(grid.C)), [[0, 1], [0, 390], [1, 210]])
        np.testing.assert_array_equal(grid.C[np.isfinite(grid.C)], [102, 103, 106])
        with self.assertRaises(ValueError):
            self.grid("SPY_EQUITY", "2024-11-29 13:01")

    def test_cme_evening_belongs_to_following_session(self):
        grid = self.grid("ES", "2024-11-24 17:01", "2024-11-25 08:31", "2024-11-25 16:00",
                         "2024-11-25 16:01", "2024-11-25 17:01")
        self.assertEqual(grid.dates, ["2024-11-25", "2024-11-26"])
        self.assertEqual(grid.C.shape, (2, 1381))
        np.testing.assert_array_equal(np.argwhere(np.isfinite(grid.O)), [[0, 1], [0, 931], [0, 1380], [1, 1]])

    def test_quarantined_bar_refused_before_hours_filter(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "bars.csv"
            pd.DataFrame(dict(ts=["2026-07-31T13:30:00Z", data.RESEARCH[1]],
                              **{key: 100. for key in data.OHLCV})).to_csv(path, index=False)
            with self.assertRaises(data.QuarantineError):
                data.load_instrument_bars(path, load_instrument("SPY_EQUITY"))

            custom = Path(temp) / "custom_cutoff.csv"
            pd.DataFrame(dict(ts=["2024-03-08T14:30:00Z", "2024-03-08T15:30:00Z"],
                              **{key: 100. for key in data.OHLCV})).to_csv(custom, index=False)
            with self.assertRaises(data.QuarantineError):
                data.load_instrument_bars(custom, load_instrument("SPY_EQUITY"),
                                          horizon=("2024-03-08", "2024-03-08T15:00:00Z"))

            parity = Path(temp) / "parity_tail.csv"
            pd.DataFrame(dict(time=["2026-12-08 16:00:00", "2026-12-08 17:01:00"],
                              **{key: 5000. for key in data.OHLCV})).to_csv(parity, index=False)
            grid = data.load_instrument_bars(parity, load_instrument("ES"), time_col="time",
                                             timestamp_mode="close", horizon="parity")
            self.assertEqual(grid.dates, ["2026-12-08"])

    def test_mixed_dst_offset_csv_loads_cleanly(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "dst.csv"
            pd.DataFrame(dict(ts=["2024-03-08T09:30:00-05:00", "2024-03-11T09:30:00-04:00"],
                              **{key: 500. for key in data.OHLCV})).to_csv(path, index=False)
            grid = data.load_instrument_bars(path, load_instrument("SPY_EQUITY"))
            self.assertEqual(grid.dates, ["2024-03-08", "2024-03-11"])
            np.testing.assert_array_equal(np.argwhere(np.isfinite(grid.O)), [[0, 1], [1, 1]])

    def test_instrument_rejects_inverted_stress_fee_and_fractional_slippage(self):
        base = load_instrument("ES")
        with self.assertRaises(ValueError):
            replace(base, stress_fee_per_unit_rt=base.fee_per_unit_rt - 0.01)
        with self.assertRaises(ValueError):
            replace(base, default_slippage_ticks=0.5)

    @unittest.skipUnless(data.UNADJ_DEV.exists(), "MNQ development parquet is unavailable")
    def test_mnq_generic_grid_matches_every_legacy_bit(self):
        legacy = data.load_unadj_dev(drop_anomalies=False)
        grid = data.load_instrument_bars(data.UNADJ_DEV, load_instrument("MNQ"), dataset_id="unadj_dev")
        self.assertEqual(grid.dates, legacy.dates)
        for field in ("days", "O", "H", "L", "C", "V", "ref", "session_end", "is_shortened"):
            actual, expected = getattr(grid, field), getattr(legacy, field)
            self.assertEqual((actual.dtype, actual.shape), (expected.dtype, expected.shape))
            self.assertTrue(np.array_equal(actual.view(np.uint8), expected.view(np.uint8)), field)


def trade(*bars, side=1, stop=4, target=8, exit_m=0, tick=.25, slip=0., shift=0.,
          relative=False, stop_first=True, touch=False):
    """Decision at minute one. Each OHLC tuple starts a new minute after the decision."""
    prices = np.full((4, 1, 2 + len(bars)), np.nan)
    prices[:, 0, 2:] = np.asarray(bars).T
    events = np.array([[0, 1, 1, side, stop, target, exit_m]])
    return simulate_generic_trades(*prices, np.array([1 + len(bars)]), events, tick, float(slip),
                                   np.array([[0., shift]]), relative, stop_first, touch)[0]


class ExecutionTests(unittest.TestCase):
    def test_decimal_stop_and_negative_price_target(self):
        p = trade((600.18, 600.18, 599.98, 600.10), tick=.01, stop=20, target=0)
        self.assertEqual((p[5], p[4]), (1, -.20))
        self.assertAlmostEqual(p[3], 599.98)
        p = trade((-10., -9.89, -10., -9.95), tick=.01, target=10)
        self.assertEqual((p[5], p[4]), (2, .10))
        self.assertAlmostEqual(p[3], -9.90)

    def test_touch_requires_opt_in_and_limits_never_slip(self):
        bar = (100., 102.25, 100., 101.)
        self.assertEqual(trade(bar, slip=1)[5], 4)
        np.testing.assert_array_equal(trade(bar, slip=1, touch=True)[2:6], [100.25, 102.25, 2., 2])
        self.assertEqual(trade((100, 100, 97.75, 99), side=-1)[5], 2)

    def test_stop_gap_and_ambiguous_priority_in_both_directions(self):
        for side in (1, -1):
            gap = 100 - side * 7
            p = trade((100, 100, 100, 100), (gap,) * 4, side=side, slip=1)
            self.assertEqual((p[3], p[4], p[5]), (gap - side * .25, -7.5, 1))
            both = (100, 103, 97, 101)
            for first, why, gain in [(True, 1, -1.25), (False, 2, 2.)]:
                p = trade(both, side=side, slip=1, stop_first=first)
                self.assertEqual((p[7], p[5], p[4]), (1, why, gain))

    def test_shift_reanchors_orders_at_fill(self):
        for shift, relative in [(1., False), (.01, True)]:
            p = trade((100, 103.5, 100, 101), stop=6, shift=shift, relative=relative, slip=1)
            np.testing.assert_array_equal(p, [1, 2, 101.25, 103.25, 2, 2, 1.5, 0])
        p = trade((-100, -100, -104, -103), side=-1, stop=0, shift=.01, relative=True)
        self.assertEqual((p[2], p[3], p[5]), (-101., -103., 2))

    def test_nan_bars_scheduled_and_session_closes(self):
        missing, valid, later = (np.nan,) * 4, (100., 112., 88., 105.), (106., 108., 104., 107.)
        # Missing scheduled exit bar rolls causally forward to the next finite bar within the session.
        p = trade(missing, valid, missing, later, stop=0, target=0, exit_m=4, slip=2)
        np.testing.assert_array_equal(p, [1, 5, 100.5, 106.5, 6, 3, 0, 0])
        # Missing session endpoint bar refuses retrospective look-ahead close on an earlier bar.
        for scheduled in (0, 4):
            with self.assertRaisesRegex(ValueError, "Missing exit bar"):
                trade(missing, valid, missing, stop=0, target=0, exit_m=scheduled, slip=2)
        np.testing.assert_array_equal(trade(missing, valid, exit_m=2), np.zeros(8))
        with self.assertRaisesRegex(ValueError, "session_end"):
            trade(valid, exit_m=3)
        with self.assertRaises(ValueError):
            trade(valid, stop=1.5)
        with self.assertRaises(ValueError):
            trade(valid, slip=0.5)

    def test_mnq_whole_tick_parity_with_funded_paths(self):
        # Match the funded book's native VORB brackets. No path hits both orders.
        n = 6
        opens, H, L, C = np.full((4, n, 949), 18000.)
        H[0, 946], L[1, 946] = 18004., 17996.    # targets
        L[2, 947], H[3, 947] = 17997., 18003.    # stops
        C[4:, 948] = (18000.75, 17999.25)         # scheduled closes
        end, shifts = np.full(n, 948), np.zeros((n, 4))
        E = np.array([[d, 944, 2, (-1) ** d, 6, 12, 948] for d in range(n)], dtype=float)
        for slip in (0., 1., 2.):
            slips = np.full(4, slip)
            funded = precompute_funded_paths(opens, H, L, C, end, np.full(n, 100.), np.arange(n + 1),
                                              E, slips, slips, slips, shifts)
            paths = simulate_generic_trades(opens, H, L, C, end, E, .25, slip, shifts, False, True, False)
            self.assertTrue(paths[:, 0].all())
            self.assertFalse(paths[:, 7].any())
            np.testing.assert_array_equal(paths[:, 5], [2, 2, 1, 1, 3, 3])
            self.assertEqual(paths[:, [6, 1, 4, 5, 2, 3]].tobytes(), funded.tobytes())


class AccountTests(unittest.TestCase):
    def setUp(self):
        self.spy = load_instrument("SPY_EQUITY")
        self.cfg = DirectAccountConfig(opening_capital=1000., risk_frac_per_trade=.1,
                                       fee_per_unit_rt=0., fee_bps_notional_rt=0.)

    def account(self, trades, cfg=None, instrument=None, seq=((0,),)):
        # decision, side, flatten, entry, gross points, stop points
        events = np.array([[0, m, 1, s, 4, 8, 0] for m, s, *_ in trades])
        paths = np.array([[int(x > 0), x, o, o + s * pnl, pnl, 3, risk, 0]
                          for _, s, x, o, pnl, risk in trades])
        out = simulate_direct_account(seq, [0, len(events)], events, paths, [390],
                                      instrument or self.spy, cfg or self.cfg)
        return dict(zip(DIRECT_ACCOUNT_COLUMNS, out[0]))

    def test_annual_net_tax_conservation_and_futures_sizing(self):
        cfg = DirectAccountConfig(opening_capital=50_000., tax_rate=.25)
        # Risk permits 25. Margin permits 22, then 23 after the first gain.
        r = self.account([(1, 1, 4, 18000, 20, 10), (4, -1, 6, 18000, -5, 10)], cfg, load_instrument("MNQ"))
        profit = 22 * (20 * 2 - 1) + 23 * (-5 * 2 - 1)
        self.assertEqual(r["tax_escrow"], profit * .25)
        self.assertEqual(r["net_after_tax"], profit * .75)
        self.assertEqual(r["ending_equity"] + r["tax_escrow"], cfg.opening_capital + profit)
        self.assertEqual((r["trades"], r["worst_outlay"], r["max_drawdown"]), (2, 0, 253))

    def test_cash_rejects_shorts_and_requires_full_notional(self):
        with self.assertRaises(ValueError):
            DirectAccountConfig(account_type="cash")
        with self.assertRaises(ValueError):
            DirectAccountConfig(account_type="cash", allow_short=False, margin_notional_frac=0.5)
        with self.assertRaises(ValueError):
            DirectAccountConfig(account_type="other")
        cfg = replace(self.cfg, account_type="cash", allow_short=False)
        r = self.account([(1, -1, 5, 100, 10, 1), (2, 1, 6, 100, 10, 1)], cfg)
        self.assertEqual((r["trades"], r["net_after_tax"]), (1, 70.))

    def test_exact_float_boundaries_for_sizing_and_ruin(self):
        # ES: $50,000 * 0.45% = $225 exact risk budget for 18-tick ($225) stop -> 1 contract.
        es_cfg = DirectAccountConfig(opening_capital=50_000., risk_frac_per_trade=0.0045,
                                     fee_per_unit_rt=0., fee_bps_notional_rt=0.)
        r = self.account([(1, 1, 2, 5000., 2., 4.5)], es_cfg, load_instrument("ES"))
        self.assertEqual(r["trades"], 1)
        # SPY cash: exact boundary ratios for both small and large share counts.
        for cap, px, stop, max_u, expected in [
                (5_463.20, 546.32, 1.0, 100, 10),
                (102_000.0, 5.10, 0.04, 25_000, 20_000),
                (101_999.99, 5.10, 0.04, 25_000, 19_999),
                (134_400.0, 5.00, 0.07, 25_000, 19_200),
        ]:
            spy_cash = DirectAccountConfig(opening_capital=cap, risk_frac_per_trade=0.01 if max_u > 100 else 1.0,
                                           max_units=max_u, allow_short=False, account_type="cash",
                                           tax_rate=0.0, fee_per_unit_rt=0., fee_bps_notional_rt=0.)
            r = self.account([(1, 1, 2, px, 1., stop)], spy_cash, self.spy)
            self.assertAlmostEqual(r["net_after_tax"], float(expected))
        # Scheduled deadline at or before decision minute is rejected even if actual exit is later.
        E = np.array([[0, 2, 1, 1, 4, 8, 2]], dtype=float)
        P = np.array([[1., 5., 100., 101., 1., 3., 0.04, 0.]])
        with self.assertRaisesRegex(ValueError, "overnight"):
            simulate_direct_account([[0]], [0, 1], E, P, [390], self.spy, self.cfg)
        # SPY 1% drawdown limit on $10,000 hit cleanly after three decimal losses summing to $100.
        dd_cfg = DirectAccountConfig(opening_capital=10_000., risk_frac_per_trade=1.0, max_units=1,
                                     max_drawdown_frac=0.01, fee_per_unit_rt=0., fee_bps_notional_rt=0.)
        r = self.account([(1, 1, 2, 100., -30.80, 1.), (2, 1, 3, 100., -30.80, 1.),
                          (3, 1, 4, 100., -38.40, 1.), (4, 1, 5, 100., 500., 1.)], dd_cfg, self.spy)
        self.assertEqual((r["ruined"], r["trades"]), (1, 3))

    def test_notional_resizes_with_equity_and_price_and_charges_bps(self):
        r = self.account([(1, 1, 2, 100, 10, 1), (2, 1, 3, 200, 10, 1)])
        self.assertEqual(r["net_after_tax"], (20 + 12) * 10 * .7)
        cfg = replace(self.cfg, fee_per_unit_rt=None, fee_bps_notional_rt=None)
        r = self.account([(1, 1, 2, 100, 10, 1)], cfg)
        self.assertAlmostEqual(r["net_after_tax"], (200 - round_trip_fee(self.spy, 100, 110, 20)) * .7)

    def test_skip_unfilled_zero_risk_unaffordable_and_overlapping(self):
        r = self.account([(1, 1, 0, 100, 10, 1), (2, 1, 7, 100, 10, 0), (3, 1, 8, 3000, 10, 1),
                          (4, 1, 7, 100, 3, 40), (6, 1, 9, 100, 10, 1), (7, 1, 9, 100, 1, 40)])
        self.assertEqual((r["trades"], r["net_after_tax"]), (2, 5.6))

    def test_no_overnight_and_permanent_drawdown_latch(self):
        for end in (1, 391):
            with self.assertRaisesRegex(ValueError, "overnight"):
                self.account([(2, 1, end, 100, 1, 1)])
        for loss in (12.5, 55.):
            r = self.account([(1, 1, 2, 100, -loss, 1), (2, 1, 4, 100, 100, 1)], seq=[[0, 0, 0]])
            self.assertEqual((r["ruined"], r["trades"], r["tax_escrow"]), (1, 1, 0))
            self.assertEqual((r["worst_outlay"], r["net_after_tax"]), (20 * loss, -20 * loss))


def breakout_grid(instrument):
    """Twenty sessions with alternating sides, occasional losses and a two-sided bar."""
    calendar = load_calendar(instrument.calendar_name)
    length = calendar.regular_session_length_min
    first = 946 if calendar.overnight_session else 16
    tick = instrument.tick_size
    days = np.busday_offset("2024-01-22", np.arange(20))
    n = len(days)
    opens, H, L, C, V = np.full((5, n, length + 1), 500.)
    H[:, 1:first], L[:, 1:first] = 500 + 5 * tick, 500 - 5 * tick
    for d in range(n):
        side = (-1) ** d
        entry = 500 + side * 6 * tick
        move = -20 if d % 5 == 0 else 35
        final = entry + side * move * tick
        C[d, first], H[d, first], L[d, first] = entry, max(entry, 500), min(entry, 500)
        for bars in (opens, H, L, C):
            bars[d, first + 1:] = final
        opens[d, first + 1] = entry
        H[d, first + 1], L[d, first + 1] = max(entry, final), min(entry, final)
        if d == 7:
            H[d, first + 1], L[d, first + 1] = entry + 35 * tick, entry - 35 * tick
    return data.BarGrid(days.astype(np.int64), days.astype(str).tolist(), opens, H, L, C, V,
                        np.ones(n, dtype=np.int64), np.full(n, length), np.zeros(n, dtype=bool),
                        dataset_id="synthetic", cutoff_utc=data.RESEARCH[1], symbol=instrument.symbol,
                        price_adjustment="unadjusted")


def peek(grid, instrument, params):
    events = generate_orb_events(grid, instrument, params)
    events[:, 4] = np.rint(grid.C[events[:, 0], events[:, 1] + 1] / instrument.tick_size)
    return events


class StrategyTests(unittest.TestCase):
    def test_overnight_and_same_day_defaults_and_causal_boundary(self):
        for name, decision in [("ES", 946), ("MNQ", 946), ("SPY_EQUITY", 16)]:
            instrument = load_instrument(name)
            grid = breakout_grid(instrument)
            before = grid.C.copy()
            events = generate_orb_events(grid, instrument, {})
            self.assertEqual(len(events), len(grid.days))
            np.testing.assert_array_equal(events[:2], [[d, decision, 1, (-1)**d, 10, 20, decision + 150]
                                                       for d in range(2)])
            assert_causal_strategy(grid, instrument, generate_orb_events, {}, probe_day=0, probe_m=decision)
            with self.assertRaises(AssertionError):
                assert_causal_strategy(grid, instrument, peek, {}, probe_day=0, probe_m=decision)
            np.testing.assert_array_equal(grid.C, before)

    def test_orb_bracket_ticks_are_binary_representation_invariant(self):
        spy = load_instrument("SPY_EQUITY")
        grid = breakout_grid(spy)
        grid.H[0, 1:16], grid.L[0, 1:16], grid.C[0, 16] = 500.55, 500.00, 500.56
        grid.H[1, 1:16], grid.L[1, 1:16], grid.C[1, 16] = 500.59, 500.04, 500.60
        events = generate_orb_events(grid, spy, {"stop_mult": 0.5, "target_mult": 1.5})
        np.testing.assert_array_equal(events[0, 4:6], events[1, 4:6])

    def test_strict_break_inclusive_entry_end_and_early_flatten(self):
        spy = load_instrument("SPY_EQUITY")
        grid = breakout_grid(spy)
        grid.C[:, 16] = grid.H[:, 1]  # equality isn't a break
        grid.session_end[0] = 18
        events = generate_orb_events(grid, spy, {"entry_end_m": 17, "stop_mult": .5, "target_mult": 1.5})
        np.testing.assert_array_equal(events[0], [0, 17, 1, -1, 5, 15, 18])
        self.assertEqual(generate_orb_events(grid, spy, {"entry_end_m": 16}).shape, (0, 7))
        self.assertEqual(generate_orb_events(grid, spy, {"exit_m": 17}).shape, (0, 7))
        np.testing.assert_array_equal(generate_orb_events(grid, spy, {"exit_m": 0})[:, 6], grid.session_end)


class StudyTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def study(self, name="SPY_EQUITY", baseline="no_trade", **overrides):
        instrument = load_instrument(name)
        grid = breakout_grid(instrument)
        dates = grid.dates
        kwargs = dict(study_id="opening_range", grid=grid, instrument=instrument,
                      strategy_fn=generate_orb_events, sleeve_names=SLEEVES,
                      param_grid={"shorter": {"target_mult": 1.}, "longer": {"target_mult": 2.}},
                      grid_layout=[["shorter", "longer"]], baseline_key=baseline, account_cfg=DirectAccountConfig(),
                      eras={"early": (dates[0], dates[9]), "late": (dates[10], dates[-1])},
                      warmup_end_date=dates[2], ledger_path=self.root / "ledger.jsonl", delta_min=1.,
                      blocks=(2, 4), B=24, horizon=4, report_out=self.root / "decision.md",
                      allow_non_decision_unknown=True)
        if baseline == "no_trade":
            kwargs.update(max_ruin_prob=.05, max_outlay=5000.)
        return run_generic_study(**(kwargs | overrides))

    def ledger(self):
        return [json.loads(line) for line in (self.root / "ledger.jsonl").read_text().splitlines()]

    def check_study(self, result, baseline):
        rows = self.ledger()
        self.assertEqual([r["status"] for r in rows], ["GENESIS"] + ["PRE_REGISTERED"] * 2 + ["COMPLETED"] * 2)
        self.assertEqual([r["n_trials"] for r in rows], [0, 0, 0, 1, 2])
        self.assertEqual([r["trial_id"] for r in rows[1:3]], [r["trial_id"] for r in rows[3:]])
        self.assertEqual(rows[0]["prior_trials"], {})
        self.assertEqual(result["ledger_head"], stats.TrialLedger(self.root / "ledger.jsonl").verify_chain())
        self.assertEqual(result["n_trials"], 2)
        self.assertIn(result["verdict"], (stats.CHANGE, stats.KEEP, stats.INSUFFICIENT))
        self.assertEqual(result["ambiguous"]["longer"], 1)
        self.assertEqual(result["haircut"]["longer"]["early"]["ORB"]["n"], 8)
        cells = {(r["scenario"], r["era"], r["L"], r["arm"]): r
                 for r in result["rows"] if r["series"] == "primary"}
        for era, years in (("early", 2), ("late", 3)):
            for block in (2, 4):
                cand = cells["base", era, block, "longer"]
                base = cells["base", era, block, baseline]
                self.assertEqual(cand["years_per_replicate"], years)
                self.assertAlmostEqual(cand["delta"], cand["mean"] - base["mean"])
                self.assertTrue(0 < cand["p_adj"] <= 1)
                self.assertGreater(cand["mean"], 0)
                if baseline == "no_trade":
                    self.assertEqual(base["mean"], 0.)
        net = {s: row["mean"] for (s, e, L, a), row in cells.items() if (e, L, a) == ("early", 2, "longer")}
        self.assertGreater(net["target_first"], net["base"])
        self.assertLess(net["stress_fee"], net["base"])
        self.assertLess(net["slippage_2x"], net["slippage_1x"])
        report = (self.root / "decision.md").read_text()
        for token in [result["symbol"], result["verdict"], baseline, result["ledger_head"],
                      "## Realized half-edge haircut", "half_edge", *net]:
            self.assertIn(token, report)

    def test_es_futures(self):
        def after_registration(*args):
            self.assertEqual([r["status"] for r in self.ledger()], ["GENESIS"] + ["PRE_REGISTERED"] * 2)
            return simulate_generic_trades(*args)

        with patch("harness.optimizer.simulate_generic_trades", side_effect=after_registration):
            self.check_study(self.study("ES"), "no_trade")

    def test_es_incumbent(self):
        self.check_study(self.study("ES", baseline="shorter"), "shorter")

    def test_spy_equity(self):
        self.check_study(self.study(), "no_trade")

    def test_spy_incumbent_with_secondary(self):
        secondary = replace(breakout_grid(load_instrument("SPY_EQUITY")), dataset_id="other")
        result = self.study(baseline="shorter", secondary_grid=secondary, require_secondary=True,
                            relative_half_edge=False)
        self.check_study(result, "shorter")
        self.assertEqual(self.ledger()[3]["verdict"], "BASELINE")
        self.assertEqual(set(result["verdicts"]), {"longer"})
        self.assertTrue(any(r["series"] == "secondary" and r["delta"] > 0 for r in result["rows"]))

    def test_lookahead_quarantine_and_missing_limits_fail_before_registration(self):
        with self.assertRaises(AssertionError):
            self.study(strategy_fn=peek)
        with self.assertRaises(ValueError):
            self.study(max_outlay=None)
        future = breakout_grid(load_instrument("SPY_EQUITY"))
        future.dates[-1] = "2026-08-03"
        with self.assertRaises(data.QuarantineError):
            self.study(secondary_grid=future)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_required_missing_secondary_cannot_pass(self):
        result = self.study(require_secondary=True)
        self.assertEqual(result["verdict"], stats.INSUFFICIENT)
        self.assertIn("no secondary series confirmation", result["verdicts"][result["lead"]][1])

    def test_empty_arm_is_scored_as_cash(self):
        result = self.study(param_grid={"empty": {"entry_end_m": 1}}, grid_layout=[["empty"]])
        self.assertEqual(result["verdict"], stats.KEEP)
        self.assertTrue(all(r["delta"] == 0 for r in result["rows"]))
        self.assertEqual(result["haircut"]["empty"]["early"]["ORB"]["n"], 0)

    def test_failure_after_registration_closes_every_arm(self):
        def broken(grid, instrument, params):
            if params["target_mult"] == 2:
                raise RuntimeError("second arm failed")
            return generate_orb_events(grid, instrument, params)

        with self.assertRaisesRegex(RuntimeError, "second arm"):
            self.study(strategy_fn=broken)
        self.assertEqual([r["status"] for r in self.ledger()],
                         ["GENESIS", "PRE_REGISTERED", "PRE_REGISTERED", "FAILED", "FAILED"])
        stats.TrialLedger(self.root / "ledger.jsonl").verify_chain()

    def test_report_refuses_private_identifiers(self):
        with self.assertRaisesRegex(ValueError, "private"):
            self.study(study_id="DEMO1234")
        self.assertFalse((self.root / "decision.md").exists())
        self.assertFalse((self.root / "ledger.jsonl").exists())

    def test_inverted_account_fee_stress_refused_before_registration(self):
        with self.assertRaisesRegex(ValueError, "stress_fee_per_unit_rt"):
            self.study("ES", account_cfg=DirectAccountConfig(fee_per_unit_rt=10.0))
        self.assertFalse((self.root / "ledger.jsonl").exists())


if __name__ == "__main__":
    unittest.main()
