"""Synthetic Phase 1 fill limits and simultaneous-account exposure."""

import unittest

import numpy as np

from harness import fleet_sim as fleet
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
