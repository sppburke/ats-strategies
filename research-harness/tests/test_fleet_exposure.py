"""Synthetic Phase 1 fill limits and simultaneous-account exposure."""

import unittest
from types import SimpleNamespace

import numpy as np

from harness import fleet_sim as fleet, lucid_bridge as lucid
from test_fleet_sim import Bars, policy


def _tables(bars, evaluation, funded=None, *, stop_first=True, **limits):
    def inputs(rows):
        events = np.asarray(rows, dtype=np.float64) if len(rows) else np.empty((0, 7))
        offsets = np.searchsorted(events[:, 0], np.arange(len(bars.A) + 1))
        native = (events[:, 2] == 3).astype(np.int8)
        return (*bars.bars, bars.end, bars.A, offsets, events, native,
                bars.entry, bars.timed, bars.stop, bars.shift)

    ev = fleet.precompute_generic_eval_outcomes(*inputs(evaluation), stop_first=stop_first, **limits)
    args = inputs(evaluation if funded is None else funded)
    return (*args[5:8], fleet.precompute_generic_funded_paths(*args, stop_first=stop_first), ev)


class DeploymentPricingCases:
    """Shared by the deployment-validation integration suite."""

    @staticmethod
    def _pricing_grid(bars):
        return SimpleNamespace(O=bars.bars[0], H=bars.bars[1], L=bars.bars[2], C=bars.bars[3],
                               days=bars.A, session_end=bars.end)

    def _price(self, bars, rows, scenario, p, **limits):
        grid = self._pricing_grid(bars)
        tape = lucid.build_phase1_tape(grid, bars.A, np.array(rows), mode="standalone")
        return bars.A, *lucid.price_roles(
            grid, bars.A, None, tape, scenario, p, eval_mode="same",
            strategy_fn=SimpleNamespace(**limits), warmup_end_date="2020-01-01",
        )

    @staticmethod
    def _costs(cap, *, low_only=False):
        entries = {"1-5": 1} if low_only else {"1-5": 1, "6-19": 3, "20-40": 5}
        profile = dict(rt_fee=1.50, entry_ticks=entries, exit_ticks=2)
        return lucid.deployment_cost_scenarios(profile, max_units_per_slot=cap)["base"]

    def test_simultaneous_mixed_tiers_and_exact_legacy_results(self):
        for continuing in (False, True):
            last = 2 if continuing else 1
            bars = Bars(last + 1)
            seq = np.arange(last + 1)
            bars.bar(0, 10)
            bars.bar(0, 11, high=10500.)
            # Slot 0 passes on 4 or 5 units. Only slot 1 has funds to launch next.
            rows = [(0, 10, 1, 1, 760, 0, 11)]
            if continuing:
                # Positive evaluation cash, unchanged room, too wide for funded.
                bars.bar(1, 10)
                bars.bar(1, 11, high=10005.)
                bars.bars[3, 1, 11] = 10005.
                rows.append((1, 10, 1, 1, 1000, 0, 11))
            bars.bar(last, 10)
            bars.bar(last, 11)
            for cap, stop, evaluation, funded, ticks in (
                (4, 760, 4, 1, 1), (5, 760, 5, 1, 3),
                (40, 220, 18, 1, 3), (40, 210, 19, 1, 5),
                (40, 105, 38, 2, 5), (40, 102, 39, 2, None),
            ):
                with self.subTest(continuing=continuing, total=evaluation + funded):
                    events = rows + [(last, 10, 1, 1, stop, 0, 11)]
                    p = policy(n_slots=5, stagger=1, opening_wallet=312.20, real_rt_fee=1.50)
                    args = self._price(bars, events, self._costs(cap), p)
                    if ticks is None:
                        with self.assertRaisesRegex(ValueError, "exceeds 40"):
                            fleet.simulate_fleet_batch(seq[None, :], *args, check_hedging=True)
                        continue
                    row = fleet.simulate_fleet_path(seq, *args, check_hedging=True)
                    self.assertEqual(row.eval_passes, 1)
                    self.assertEqual(row.retained_account_equity, -funded * (1.50 + 0.50 * (ticks + 2)))
                    low = self._price(bars, events, self._costs(cap, low_only=True), p)
                    if evaluation + funded == 5:
                        np.testing.assert_array_equal(row, fleet.simulate_fleet_batch(
                            seq[None, :], *low, check_hedging=True)[0])
                    else:
                        with self.assertRaisesRegex(ValueError, "Missing measured entry tier"):
                            fleet.simulate_fleet_path(seq, *low)

            p = policy(n_slots=5, stagger=1, opening_wallet=312.20)
            events = rows + [(last, 10, 1, 1, 105, 0, 11)]
            legacy = self._price(bars, events, lucid.SCENARIOS["base"], p)
            row = fleet.simulate_fleet_path(seq, *legacy, check_hedging=True)
            expected = dict(net_after_tax_cash=-312.20, total_eval_fees=312.20, zero_payouts=1.,
                            unused_payout_tickets=5., retained_account_equity=-2., eval_passes=1.,
                            funded_sessions=float(last))
            frozen = np.array([expected.get(field, 0.) for field in fleet.FLEET_COLUMNS])
            self.assertEqual(np.asarray(row).tobytes(), frozen.tobytes())
            zero = self._price(bars, events, dict(lucid.SCENARIOS["base"], tier_ticks=[0] * 4), p)
            np.testing.assert_array_equal(row, fleet.simulate_fleet_path(seq, *zero, check_hedging=True))

    def test_mixed_roles_group_same_native_slot_only_and_check_opposing_exposure(self):
        bars = Bars(2)
        bars.bar(0, 10)
        bars.bar(0, 11, high=10500.)
        for m in (1109, 1110, 1290, 1291):
            bars.bar(1, m)
        grid = self._pricing_grid(bars)
        first = (0, 10, 1, 1, 760, 0, 11)
        native = np.array([(1, 1109, 3, 1, 0, 0, 33.25)])
        stock = lucid._assemble_tape(2, native, None)
        p = policy(n_slots=5, stagger=1, opening_wallet=312.20, real_rt_fee=1.50)

        def replay(challenger, low_only=True):
            args = lucid.price_roles(
                grid, bars.A, stock, challenger, self._costs(5, low_only=low_only), p,
                eval_mode="challenger_eval_only", strategy_fn=None, warmup_end_date="2020-01-01",
            )
            return fleet.simulate_fleet_path(np.arange(2), bars.A, *args, check_hedging=True)

        # VBreak2 reaches 3 funded + 5 evaluation contracts. Generic code 3
        # at the same minute is a separate signal and remains in the first tier.
        common = lucid._assemble_tape(2, native, np.array([first]))
        with self.assertRaisesRegex(ValueError, "Missing measured entry tier"):
            replay(common)
        self.assertEqual(replay(common, False).retained_account_equity, -12.)
        for side in (1, -1):
            distinct = lucid._assemble_tape(2, None, np.array([first, (1, 1109, 3, side, 760, 0, 1291)]))
            if side == 1:
                self.assertEqual(replay(distinct).retained_account_equity, -9.)
            else:
                with self.assertRaises(fleet.OpposingExposureError):
                    replay(distinct)

    def test_measured_anchor_pooled_exit_and_subsequent_fill_eligibility(self):
        bars = Bars()
        p = policy(n_slots=5, start_funded=True, real_rt_fee=1.50)
        rows = [(0, 10, 1, 1, 40, 4, 13), (0, 11, 1, 1, 40, 4, 12)]
        for m in (10, 13):
            bars.bar(0, m)
        bars.bar(0, 12, high=10002.)
        costs = self._costs(1, low_only=True)
        # One tick of entry moves the target to 10001.25. Touch alone cannot
        # free the account. Each target hit earns (4-2)*$0.50 minus the fee.
        for high, cap, equity in ((10001.25, 0, -2.50), (10001.50, 0, -5.), (10001.50, 1, -2.50)):
            bars.bar(0, 11, high=high)
            args = self._price(bars, rows, costs, p, max_fills_per_day=cap)
            row = fleet.simulate_fleet_path(np.array([0]), *args, check_hedging=True)
            self.assertEqual(row.retained_account_equity, equity)


class NativeBracketTests(unittest.TestCase):
    def test_target_first_sensitivity_only_changes_overridden_native_brackets(self):
        bars = Bars()
        bars.bar(0, 1109)
        bars.bar(0, 1110, high=10050., low=9975.)
        raw = (0, 1109, 3, 1, 0, 0, 0)
        for stop, target in ((-1, -1), (177, 457), (20, 30)):
            row = (*raw, 0, 0, 10000, stop, target, -1)
            for first in (True, False):
                with self.subTest(stop=stop, target=target, stop_first=first):
                    *_, paths, ev = _tables(bars, [row], stop_first=first)
                    # The low is closer to the open. Unmodified VBreak2 stops
                    # at the 80-tick yardstick cap even under target-first.
                    points = -20. if stop != 20 else (-5. if first else 7.5)
                    self.assertEqual(paths[0, 2], points)
                    self.assertEqual(ev.first[0, 0], 40 * (2 * points - 1))


class FillCapTests(unittest.TestCase):
    def test_scopes_count_only_positive_fills_and_reset_per_account_and_day(self):
        bars = Bars()
        for m in range(8, 18):
            bars.bar(0, m, high=10002. if m in (12, 14, 16) else 10000.)
        rows = [
            (0, 8, 1, 1, 5000, 4, 9),  # No size on either book
            (0, 10, 1, 1, 40, 4, 12),
            (0, 11, 1, 1, 40, 4, 12),  # Still busy
            (0, 13, 1, 1, 40, 4, 14),
            (0, 15, 2, 1, 40, 4, 16),
        ]
        for cap, scope, count in ((0, (), 3), (1, (), 1), (1, (1,), 2), (2, (1, 2), 2)):
            with self.subTest(cap=cap, scope=scope):
                limits = dict(max_fills_per_day=cap, fill_sleeves=scope)
                tables = _tables(bars, rows, **limits)
                ev = tables[-1]
                # Each target pays $1 after fees for 40 evaluation or 7 funded micros.
                self.assertEqual(ev.first[0, 0], 40 * count)
                self.assertEqual(np.count_nonzero(ev.first_exit >= 0), count)
                self.assertEqual(fleet.eval_step_day(0, 500., -1500., bars.A, ev.eo, ev.E, ev)[0],
                                 500 + 40 * count)
                p = policy(n_slots=5, start_funded=True, **limits)
                seq = np.zeros(2, dtype=np.int64)
                one = fleet.simulate_fleet_path(seq, *tables, p, check_hedging=True)
                self.assertEqual(one.retained_account_equity, 5 * 2 * 7 * count)
                batch = fleet.simulate_fleet_batch(seq[None, :], *tables, p, check_hedging=True)
                np.testing.assert_array_equal(one, batch[0])

    def test_invalid_scope_and_limit(self):
        bars = Bars()
        rows = [(0, 10, 1, 1, 40, 4, 12)]
        for cap, scope in ((True, ()), (-1, ()), (1.5, ()), (1, (0,)), (1, (1, 1))):
            with self.subTest(cap=cap, scope=scope), self.assertRaises(ValueError):
                _tables(bars, rows, max_fills_per_day=cap, fill_sleeves=scope)


class ExposureTests(unittest.TestCase):
    @staticmethod
    def _staggered():
        # Exactly two purchases. Only the first account is funded after day zero.
        return policy(n_slots=5, stagger=1, opening_wallet=312.20)

    @staticmethod
    def _same(side=-1, decision=14, continuing=False):
        day = 2 if continuing else 1
        bars = Bars(day + 1)
        rows = [(0, 10, 1, 1, 40, 0, 11)]
        bars.bar(0, 10)
        bars.bar(0, 11, high=10041.)
        if continuing:
            rows.append((1, 10, 1, 1, 40, 4, 11))
            bars.bar(1, 10)
            bars.bar(1, 11, high=10002.)
        for m in range(10, 19):
            bars.bar(day, m)
        # Funded takes the one-tick long through bar 15. Evaluation skips it.
        rows += [(day, 10, 1, 1, 1, 0, 15), (day, decision, 2, side, 40, 0, 18)]
        return _tables(bars, rows)

    def test_same_tape_inclusive_overlap_fresh_and_continuing_and_parallel(self):
        for continuing in (False, True):
            tables = self._same(continuing=continuing)
            p = self._staggered()
            seq = np.arange(len(tables[0]))
            unguarded = fleet.simulate_fleet_path(seq, *tables, p)
            self.assertEqual(unguarded.eval_passes, 1)
            self.assertEqual(unguarded.total_eval_fees, 312.20)
            with self.assertRaisesRegex(fleet.OpposingExposureError, "cross-account"):
                fleet.simulate_fleet_path(seq, *tables, p, check_hedging=True)
            # Only one of the many parallel paths reaches the conflict.
            batch = np.zeros((64, len(seq)), dtype=np.int64)
            batch[-1] = seq
            with self.assertRaisesRegex(fleet.OpposingExposureError, "cross-account"):
                fleet.check_cross_account_hedging(batch, *tables, p)

    def test_invalid_interval_is_not_an_opposing_exposure_verdict(self):
        tables = self._same()
        tables[3][1, 1] = 10  # Funded exit cannot be on the decision bar.
        seq = np.arange(2)
        for paths in (seq, seq[None, :]):
            with self.assertRaisesRegex(ValueError, "unverifiable") as failure:
                fleet.check_cross_account_hedging(paths, *tables, self._staggered())
            self.assertNotIsInstance(failure.exception, fleet.OpposingExposureError)

    def test_same_direction_or_separate_intervals_and_inactive_sibling_pass(self):
        seq = np.arange(2)
        for tables in (self._same(side=1), self._same(decision=15)):
            p = self._staggered()
            self.assertTrue(fleet.check_cross_account_hedging(seq, *tables, p))
            regular = fleet.simulate_fleet_path(seq, *tables, p)
            guarded = fleet.simulate_fleet_path(seq, *tables, p, check_hedging=True)
            self.assertEqual(guarded, regular)
        self.assertTrue(fleet.check_cross_account_hedging(seq, *self._same(), policy()))

    def test_two_evaluations_can_diverge_before_either_passes(self):
        bars = Bars(2)
        bars.bar(0, 10)
        bars.bar(0, 11, low=9979.)
        for m in range(10, 16):
            bars.bar(1, m)
        rows = [
            (0, 10, 1, 1, 80, 0, 11),
            (1, 10, 1, 1, 1000, 0, 15),
            (1, 12, 2, -1, 40, 0, 14),
        ]
        # The first slot has only $360 of room left, so it skips the $500
        # long and takes the short. The new slot holds the long through bar 15.
        tables = _tables(bars, rows, funded=[])
        self.assertEqual(tables[-1].first[0, 0], -1640)
        p = self._staggered()
        self.assertEqual(fleet.simulate_fleet_path(np.arange(2), *tables, p).eval_passes, 0)
        with self.assertRaisesRegex(ValueError, "cross-account"):
            fleet.check_cross_account_hedging(np.arange(2), *tables, p)

    def test_stock_on_either_book_and_unverifiable_funded_entry(self):
        bars = Bars(2)
        for d in range(2):
            bars.bar(d, 1109)
            bars.bar(d, 1110, high=10050. if d == 0 else 10000.)
            bars.bar(d, 1290)
            bars.bar(d, 1291)
        bars.bar(1, 1112)
        stock = [(d, 1109, 3, 1, 0, 0, 33.25) for d in range(2)]
        challenger = [stock[0], (1, 1109, 1, -1, 40, 0, 1112), (1, 1110, 2, 1, 40, 0, 1112)]
        for evaluation, funded in ((stock, challenger), (challenger, stock)):
            tables = _tables(bars, evaluation, funded)
            with self.assertRaisesRegex(ValueError, "cross-account"):
                fleet.check_cross_account_hedging(np.arange(2), *tables, self._staggered())
        tables = _tables(bars, stock)
        tables[3][1, 1] = np.nan
        with self.assertRaisesRegex(ValueError, "unverifiable"):
            fleet.check_cross_account_hedging(np.arange(2), *tables, self._staggered())
