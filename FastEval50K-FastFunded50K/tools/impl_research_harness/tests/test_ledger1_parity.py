"""Deterministic Ledger 1 fixtures. No market data or external services."""

import unittest

import numpy as np

from harness.sim_core import LiveDualBookState, run_eval_chain, run_funded_chain


class Bars:
    """Sparse sessions with a default flat endpoint and explicit decision bars."""

    def __init__(self, days=1, yard=100.0, end=1380):
        self.ohlc = np.full((4, days, 1381), np.nan)
        self.ends = np.full(days, end, dtype=np.int64)
        self.yard = np.full(days, float(yard))
        self.exceptions = np.zeros(days, dtype=np.bool_)
        self.events = []
        for d in range(days):
            self.bar(d, end)

    def bar(self, d, m, o=100.0, h=None, l=None, c=None):
        self.ohlc[:, d, m] = (o, o if h is None else h, o if l is None else l,
                              o if c is None else c)

    def signal(self, d, m, side=1, typ=2, stop=4, target=4):
        self.bar(d, m)
        self.events.append((d, m, typ, side, stop, target, 0.0))

    def inputs(self):
        events = np.asarray(self.events, dtype=np.float64).reshape(-1, 7)
        days = len(self.ends)
        offsets = np.searchsorted(events[:, 0], np.arange(days + 1))
        return (*self.ohlc, self.ends, self.yard, offsets, events, 0, days)

    def evaluation(self, *, v3=False, touch=False):
        return run_eval_chain(
            *self.inputs(), 3000.0 if v3 else 3025.0, 2000.0, 100.0,
            1000.0 if v3 else 300.0, 60.0, 30, 40, 2.0, 0.2, 0.3, 0.2,
            1350 if v3 else 1325, v3, touch)

    def funded(self, *, v5=False, max_micros=40):
        return run_funded_chain(
            *self.inputs(), 2000.0, 100.0, max_micros, 2.0, 0.3, 0.2,
            1350 if v5 else 1325, 0.075, 0.10, 1e9 if v5 else 0.20,
            300.0, 2000.0, 400.0, 100.0, not v5, False, self.exceptions)


class LiveDualBookTests(unittest.TestCase):
    def test_smaller_book_sizes_in_both_directions(self):
        for model, cash in ((100.0, 0.0), (0.0, 100.0)):
            with self.subTest(model=model):
                state = LiveDualBookState(model_profit=model, confirmed_profit=cash)
                self.assertEqual(state.x_sizing, 0.0)
                self.assertEqual(state.size(2, 1, 100.0, 400, 1200), (33, 117, 188))
                state.begin_day()
                self.assertEqual(state.model_profit, cash)
                self.assertEqual(state.floor, cash - 2000.0)

    def test_verified_fees_change_room_but_model_keeps_two_dollars(self):
        for fee, held, expected in ((1.0, 2.0, (33, 117, 188)),
                                    (2.90, 2.90, (33, 115, 190))):
            with self.subTest(fee=fee):
                state = LiveDualBookState(verified_round_turn=fee)
                self.assertEqual(state.room_cost, held)
                self.assertEqual(state.size(2, 1, 100.0, 400, 1200), expected)
                state.book_trade(110.0, 10, slippage=10.0)
                self.assertEqual((state.model_profit, state.day_pnl), (80.0, 80.0))
                self.assertAlmostEqual(state.confirmed_profit, 100.0 - 10 * fee)
                self.assertEqual(state.x_sizing, min(80.0, 100.0 - 10 * fee))

    def test_verified_room_rounding_and_funded_margin(self):
        # The rounding tolerance alone would permit a 100-tick stop.
        x = 52.90 - 2000.0 - 1e-10
        state = LiveDualBookState(verified_round_turn=2.90, model_profit=x, confirmed_profit=x)
        self.assertEqual(state.size(2, 1, 250.0 / 3, 400, 1200)[:2], (1, 99))
        for fee, qty in ((1.0, 4), (2.90, 3)):
            state = LiveDualBookState(funded=True, verified_round_turn=fee,
                                      model_profit=-1888.0, confirmed_profit=-1888.0)
            self.assertEqual(state.size(2, 1, 100.0, 2, 6), (qty, 2, 4))

    def test_funded_gate_uses_modeled_day_not_cash(self):
        favorable = LiveDualBookState(funded=True, verified_round_turn=1.0)
        favorable.book_trade(301.5, 1)
        self.assertEqual((favorable.day_pnl, favorable.confirmed_profit), (299.5, 300.5))
        self.assertIsNotNone(favorable.size(3, 1, 100.0))
        costly = LiveDualBookState(funded=True, verified_round_turn=2.90)
        costly.book_trade(302.0, 1)
        self.assertEqual(costly.day_pnl, 300.0)
        self.assertAlmostEqual(costly.confirmed_profit, 299.10)
        self.assertIsNone(costly.size(3, 1, 100.0))
        costly.begin_day()
        self.assertEqual(costly.day_pnl, 0.0)
        self.assertEqual(costly.model_profit, costly.confirmed_profit)
        self.assertAlmostEqual(costly.floor, -1700.90)
        self.assertTrue(costly.can_enter)

    def test_eval_aim_and_confirmed_cash_pass_are_distinct(self):
        state = LiveDualBookState(verified_round_turn=1.0)
        n, st, tg = state.size(3, 1, 200.0)
        self.assertEqual((n, st, tg), (25, 156, 246))
        self.assertEqual(n * (tg * 0.5 - 2.0), 3025.0)
        state.book_trade(3025.0, 25)
        self.assertEqual((state.model_profit, state.confirmed_profit), (2975.0, 3000.0))
        self.assertEqual(state.status, "PASSED")
        self.assertFalse(state.can_enter)
        costly = LiveDualBookState(verified_round_turn=2.90)
        costly.book_trade(3002.0, 1)
        self.assertEqual(costly.model_profit, 3000.0)
        self.assertTrue(costly.can_enter)

    def test_begin_day_room_thresholds_and_immediate_failure(self):
        for funded, room, expected in (
            (True, 400.0, ""), (True, 399.99, "STUCK"), (True, 59.99, "STUCK"),
            (False, 300.0, ""), (False, 299.99, "REPLACE"),
            (False, 60.0, "REPLACE"), (False, 59.99, "FAILED"),
        ):
            with self.subTest(funded=funded, room=room):
                state = LiveDualBookState(funded=funded)
                state.book_trade(room - 1998.0, 1)
                self.assertEqual(state.status, "")
                state.begin_day()
                self.assertEqual(state.status, expected)
                self.assertEqual(state.can_enter, not expected)
        for funded in (False, True):
            state = LiveDualBookState(funded=funded)
            state.book_trade(-1998.0, 1)
            self.assertEqual(state.status, "FAILED")
            state.begin_day()
            self.assertEqual(state.status, "FAILED")

    def test_vorb_two_hundred_dollar_single_micro_boundary(self):
        for room, expected in ((999.99, None), (1000.0, (1, 400, 800))):
            state = LiveDualBookState(funded=True, model_profit=room - 2000.0,
                                      confirmed_profit=room - 2000.0)
            self.assertEqual(state.size(2, 1, 400.0, 400, 1200), expected)

    def test_reconciled_payout_preserves_locked_floor_spread_and_day(self):
        state = LiveDualBookState(funded=True, floor=100.0, confirmed_profit=4650.0,
                                  model_profit=4649.50, day_pnl=929.50)
        self.assertEqual(50000.0 + state.confirmed_profit, 54650.0)
        state.reconcile_payout(500.0)
        self.assertEqual(50000.0 + state.confirmed_profit, 54150.0)
        self.assertEqual((state.confirmed_profit, state.model_profit), (4150.0, 4149.50))
        self.assertEqual(state.model_profit - state.confirmed_profit, -0.5)
        self.assertEqual((state.floor, state.day_pnl), (100.0, 929.50))
        self.assertFalse(state.can_enter)
        with self.assertRaises(ValueError):
            state.reconcile_payout(4050.0)
        self.assertEqual(state.confirmed_profit, 4150.0)

    def test_two_dollar_zero_slippage_matches_both_analyzer_chains(self):
        bars = Bars(2)
        bars.signal(0, 945, stop=40, target=20)
        bars.bar(0, 946, h=105.25)
        bars.signal(1, 945, side=-1, stop=40, target=20)
        bars.bar(1, 949, h=110.0)
        for funded, replay in ((False, bars.evaluation), (True, bars.funded)):
            with self.subTest(funded=funded):
                log, _, accounts = replay()
                self.assertEqual((len(log), accounts), (2, 1))
                state = LiveDualBookState(funded=funded, verified_round_turn=2.0)
                for day, row in enumerate(log):
                    state.begin_day(first=day == 0)
                    self.assertEqual(row[14], state.floor)
                    order = state.size(2, int(row[4]), row[15], 40, 20)
                    self.assertEqual(order, (row[5], row[12], row[13]))
                    gross = row[4] * (row[7] - row[6]) * row[5] * 2.0
                    state.book_trade(gross, int(row[5]))
                    self.assertEqual(state.model_profit, row[10])
                    self.assertEqual(state.confirmed_profit, row[10])


class AnalyzerTests(unittest.TestCase):
    def test_same_bar_standard_path_and_touch(self):
        for side, high, low, touch, exit_price, why in (
            (1, 101.25, 98.50, False, 101.0, 2),
            (1, 101.25, 98.75, False, 99.0, 1),
            (-1, 101.25, 98.75, False, 99.0, 2),
            (-1, 101.00, 98.75, False, 101.0, 1),
            (1, 101.00, 99.50, False, 100.0, 3),
            (1, 101.00, 99.50, True, 101.0, 2),
            (-1, 100.50, 99.00, True, 99.0, 2),
        ):
            with self.subTest(side=side, h=high, l=low, touch=touch):
                bars = Bars()
                bars.signal(0, 945, side)
                bars.bar(0, 951, h=high, l=low)
                log, passes, accounts = bars.evaluation(touch=touch)
                self.assertEqual((passes, accounts), (0, 1))
                pnl = (side * (exit_price - 100.0) * 2 - 2) * 33
                np.testing.assert_array_equal(log, [[
                    0, 951, 0, 1380 if why == 3 else 951, side, 33, 100.0, exit_price,
                    2, 1, pnl, why, 4, 4, -2000.0, 100.0]])

    def test_gaps_and_pending_market_exit_priority(self):
        for side, o, h, l, price, why in (
            (1, 98.0, 102.0, 97.0, 98.0, 1),
            (-1, 102.0, 103.0, 98.0, 102.0, 1),
            (1, 103.0, 104.0, 102.0, 102.0, 2),
            (-1, 97.0, 98.0, 96.0, 98.0, 2),
            (1, 103.0, 104.0, 98.0, 101.0, 2),
        ):
            bars = Bars()
            bars.signal(0, 945, side)
            bars.bar(0, 946)
            bars.bar(0, 950, o, h, l)
            log, _, _ = bars.evaluation()
            self.assertEqual(tuple(log[0, [3, 7, 11]]), (950, price, why))
        bars = Bars()
        bars.signal(0, 945)
        bars.bar(0, 946)
        bars.bar(0, 1095)
        bars.bar(0, 1100, 97.0)
        log, _, _ = bars.evaluation()
        self.assertEqual(tuple(log[0, [3, 7, 11]]), (1100, 97.0, 3))

    def test_truncation_cancels_orders_but_never_invents_a_close(self):
        bars = Bars(2)
        bars.signal(0, 945)
        bars.bar(0, 946)
        bars.bar(0, 1095)
        bars.bar(0, 1380, np.nan)
        bars.yard[1] = 200.0
        bars.bar(1, 1, 103.0, 104.0, 102.0)
        log, _, _ = bars.evaluation()
        self.assertEqual(tuple(log[0, [0, 2, 3, 7, 11, 15]]), (0, 1, 1, 102.0, 2, 100.0))
        bars.exceptions[0] = True
        with self.assertRaisesRegex(ValueError, "Unsettled"):
            bars.funded()
        bars = Bars(2)
        bars.signal(0, 945)
        bars.bar(0, 1380, np.nan)
        self.assertEqual(bars.evaluation()[0].shape, (0, 16))
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            bars.funded()
        bars.exceptions[0] = True
        self.assertEqual(bars.funded()[0].shape, (0, 16))
        bars.bar(1, 1380, np.nan)
        bars.exceptions[1] = True
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            bars.funded()

    def test_session_close_uses_endpoint_close_even_on_entry_bar(self):
        bars = Bars(end=1140)
        bars.signal(0, 1110, typ=3)
        bars.bar(0, 1140, h=101.0, c=100.75)
        log, _, _ = bars.evaluation(v3=True)
        self.assertEqual(tuple(log[0, [1, 3, 7, 11]]), (1140, 1140, 100.75, 3))
        # The final cancellation callback clears the reservation before settlement.
        bars = Bars(end=1140)
        bars.signal(0, 1140, typ=3)
        self.assertEqual(bars.funded(v5=True)[0].shape, (0, 16))

    def test_decision_window_uses_intended_minute_even_across_missing_bars(self):
        bars = Bars(2)
        bars.signal(0, 1048)
        bars.bar(0, 1052, h=101.25)
        bars.signal(1, 1049)
        bars.bar(1, 1050, h=101.25)
        log, _, _ = bars.evaluation()
        np.testing.assert_array_equal(log[:, :4], [[0, 1052, 0, 1052]])

    def test_v3_night_flip_exits_without_reversing(self):
        bars = Bars()
        bars.signal(0, 59, typ=1)
        bars.bar(0, 60)
        bars.signal(0, 118, side=-1, typ=1)
        bars.bar(0, 119, 101.0)
        self.assertEqual(len(bars.evaluation()[0]), 0)
        log, _, _ = bars.evaluation(v3=True)
        self.assertEqual(len(log), 1)
        self.assertEqual(tuple(log[0, [1, 3, 5, 11, 12, 13]]), (60, 119, 40, 3, 80, 154))

    def test_three_thousand_at_close_passes_v3_only_in_analyzer(self):
        bars = Bars(yard=200.0)
        bars.signal(0, 1110, typ=3)
        bars.bar(0, 1111)
        bars.bar(0, 1380, h=161.0, c=161.0)
        for v3, expected in ((False, 0), (True, 1)):
            log, passes, accounts = bars.evaluation(v3=v3)
            self.assertEqual((log[0, 10], passes, accounts), (3000.0, expected, 1))

    def test_eval_pass_delay_and_next_day_abandonment(self):
        bars = Bars(yard=200.0)
        bars.signal(0, 1110, typ=3)
        bars.bar(0, 1111, h=161.75)
        bars.signal(0, 1140, typ=3)
        bars.signal(0, 1141, typ=3)
        bars.bar(0, 1142)
        log, passes, accounts = bars.evaluation()
        self.assertEqual((passes, accounts), (1, 2))
        np.testing.assert_array_equal(log[:, [1, 9, 10, 13]],
                                      [[1111, 1, 3025, 246], [1142, 2, -50, 246]])
        bars = Bars(2)
        bars.signal(0, 945, stop=104)
        bars.bar(0, 946, l=74.0)
        log, _, accounts = bars.evaluation()
        self.assertEqual((log[0, 10], accounts), (-1782, 2))

    def test_funded_lock_risk_switch_and_intraday_cap(self):
        bars = Bars(2)
        for d in range(2):
            bars.signal(d, 945, stop=40, target=120)
            bars.bar(d, 946)
            bars.bar(d, 947, 251.0)
            bars.signal(d, 1110, typ=3)
            bars.bar(d, 1111)
        log, payouts, accounts = bars.funded()
        self.assertEqual((accounts, payouts.shape), (1, (0, 4)))
        np.testing.assert_array_equal(log[:, [5, 10, 12, 13, 14]],
                                      [[7, 2100, 40, 80, -2000], [10, 5100, 40, 80, 100]])

    def test_legacy_uncapped_minimum_and_next_day_replacement(self):
        bars = Bars(2, yard=400.0)
        bars.signal(0, 945, stop=400, target=1200)
        bars.bar(0, 946, 2000.0)
        bars.bar(0, 947, 1449.0)
        bars.signal(1, 945, stop=400, target=1200)
        bars.bar(1, 946)
        self.assertEqual(len(bars.funded()[0]), 1)
        self.assertEqual(len(bars.funded(v5=True)[0]), 2)
        bars.bar(0, 947, 1199.0)
        log, _, accounts = bars.funded()
        self.assertEqual((accounts, log[1, 9], log[1, 14]), (2, 2, -2000.0))

    def test_funded_exception_and_final_settlement_reset_the_cycle(self):
        bars = Bars(6)
        for d in range(6):
            bars.signal(d, 945, stop=40, target=120)
            bars.bar(d, 946)
            bars.bar(d, 947, 1151.0)  # Gap nets exactly $2,100 on one micro.
        bars.bar(2, 1380, np.nan)
        bars.exceptions[2] = True
        log, payouts, accounts = bars.funded(max_micros=1)
        self.assertEqual(accounts, 1)
        np.testing.assert_array_equal(log[:, 10], [2100, 4200, 6300, 6400, 8500, 10600])
        np.testing.assert_array_equal(payouts, [[2, 1, 2000, 4300], [5, 1, 2500, 8100]])


if __name__ == "__main__":
    unittest.main()
