"""Unit and integration tests for optional 10-column causal breakeven/trailing stops and risk_scale_bps."""
from __future__ import annotations

import unittest

import numpy as np

from harness import account, data, fleet_sim, instruments, lucid_bridge, mffu_sim, optimizer, private_exam, research_lab


def _blank_grid(n_days: int = 3, start: str = "2020-05-01") -> data.BarGrid:
    d0 = np.datetime64(start, "D")
    all_days = [d0 + np.timedelta64(i, "D") for i in range(n_days)]
    days = np.asarray(all_days, dtype="datetime64[D]").astype(np.int64)
    dates = [str(d) for d in all_days]
    O = np.full((n_days, data.LAST_M + 1), np.nan, dtype=np.float64)
    H = np.full_like(O, np.nan)
    L = np.full_like(O, np.nan)
    C = np.full_like(O, np.nan)
    V = np.full_like(O, np.nan)
    return data.BarGrid(
        days=days, dates=dates, O=O, H=H, L=L, C=C, V=V,
        ref=np.full(n_days, 931, dtype=np.int64),
        session_end=np.full(n_days, 1365, dtype=np.int64),
        is_shortened=np.zeros(n_days, dtype=bool),
        dataset_id="syn_dyn",
    )


def _set_bar(g: data.BarGrid, d: int, m: int, o: float, h: float, lo: float, c: float) -> None:
    g.O[d, m], g.H[d, m], g.L[d, m], g.C[d, m], g.V[d, m] = o, h, lo, c, 100.0


class DynamicExitsAndRiskScaleTests(unittest.TestCase):
    def test_bit_exact_equivalence_7col_vs_10col_defaults(self) -> None:
        g = _blank_grid(2)
        for d in range(2):
            _set_bar(g, d, 940, 10000.0, 10002.0, 9998.0, 10000.0)
            _set_bar(g, d, 941, 10000.0, 10006.0, 9998.0, 10005.0)
            _set_bar(g, d, 942, 10005.0, 10012.0, 10003.0, 10010.0)
            _set_bar(g, d, 943, 10010.0, 10011.0, 9995.0, 9996.0)
            _set_bar(g, d, 950, 9996.0, 9998.0, 9994.0, 9995.0)
        mnq = instruments.load_instrument("MNQ")
        ev7 = np.array([[0, 940, 1, 1, 40, 80, 950], [1, 940, 1, -1, 40, 80, 950]], dtype=np.int64)
        ev10 = optimizer.normalize_generic_events(ev7, pad_extended=True)
        self.assertEqual(ev10.shape, (2, 10))
        self.assertEqual(ev10[:, 7:].tolist(), [[0, 0, 10000], [0, 0, 10000]])

        zero = np.zeros((2, 2), dtype=np.float64)
        p7 = optimizer.simulate_generic_trades(g.O, g.H, g.L, g.C, g.session_end, ev7, 0.25, 1.0, zero, False, True, False)
        p10 = optimizer.simulate_generic_trades(g.O, g.H, g.L, g.C, g.session_end, ev10, 0.25, 1.0, zero, False, True, False)
        np.testing.assert_array_equal(p7, p10)

        A = np.array([200.0, 200.0])
        for whole_inst in (None, mnq):
            eo7, E7, fl7, sn7 = lucid_bridge.build_phase1_tape(g, A, ev7, mode="standalone")
            eo10, E10, fl10, sn10 = lucid_bridge.build_phase1_tape(g, A, ev10, mode="standalone")
            P7, ev_o7, _ = lucid_bridge.price_phase1_tape(g, A, eo7, E7, fl7, sn7, lucid_bridge.SCENARIOS["base"], warmup_end_date="2020-05-01", instrument=whole_inst)
            P10, ev_o10, _ = lucid_bridge.price_phase1_tape(g, A, eo10, E10, fl10, sn10, lucid_bridge.SCENARIOS["base"], warmup_end_date="2020-05-01", instrument=whole_inst)
            np.testing.assert_array_equal(P7, P10)
            np.testing.assert_array_equal(ev_o7.first, ev_o10.first)

    def test_breakeven_is_strictly_bar_close_causal_no_intrabar_lookahead(self) -> None:
        # Bar 941 enters LONG at 10000.0 (slip=0), stop=40 ticks (9990.0), target=200 ticks (10050.0), be_trigger=20 ticks (+5 pts = 10005).
        # Day 0: bar 941 spikes high to 10008 (+32 ticks >= be_trigger) AND crashes to 9989 (below original stop 9990) on SAME bar -> MUST exit at original stop 9990 (no intrabar BE lookahead!).
        # Day 1: bar 941 closes at 10006 (+24 ticks >= be_trigger), arming BE=10000 for bar 942+. Bar 942 drops to 9998 -> MUST exit at BE 10000 (not 9990)!
        # Day 2 (SHORT mirror): enters SHORT at 10000, stop=10010, be_trigger=20 (9995). Bar 941 closes 9994 (arms BE=10000), bar 942 rallies to 10002 -> exits at 10000!
        g = _blank_grid(3)
        for d in range(3):
            _set_bar(g, d, 940, 10000.0, 10000.0, 10000.0, 10000.0)
            _set_bar(g, d, 945, 10000.0, 10000.0, 10000.0, 10000.0)
        _set_bar(g, 0, 941, 10000.0, 10008.0, 9989.0, 9991.0)
        _set_bar(g, 1, 941, 10000.0, 10007.0, 9999.0, 10006.0)
        _set_bar(g, 1, 942, 10005.0, 10005.0, 9998.0, 9999.0)
        _set_bar(g, 2, 941, 10000.0, 10001.0, 9993.0, 9994.0)
        _set_bar(g, 2, 942, 9995.0, 10002.0, 9995.0, 10001.0)

        ev = np.array([
            [0, 940, 1, 1, 40, 200, 945, 20, 0, 10000],
            [1, 940, 1, 1, 40, 200, 945, 20, 0, 10000],
            [2, 940, 1, -1, 40, 200, 945, 20, 0, 10000],
        ], dtype=np.int64)
        zero = np.zeros((3, 2), dtype=np.float64)
        p_opt = optimizer.simulate_generic_trades(g.O, g.H, g.L, g.C, g.session_end, ev, 0.25, 0.0, zero, False, True, False)
        self.assertEqual(p_opt[0, 1], 941.0)
        self.assertAlmostEqual(p_opt[0, 3], 9990.0)   # Original stop hit on entry bar (zero intrabar BE)
        self.assertEqual(p_opt[1, 1], 942.0)
        self.assertAlmostEqual(p_opt[1, 3], 10000.0)  # Breakeven stop hit on bar 942
        self.assertEqual(p_opt[2, 1], 942.0)
        self.assertAlmostEqual(p_opt[2, 3], 10000.0)  # Short breakeven stop hit on bar 942

        # Verify identical fills in fleet_sim (both float MNQ path and whole_ticks path) + half_edge unshifted anchor!
        A = np.array([200.0, 200.0, 200.0])
        mnq = instruments.load_instrument("MNQ")
        eo, E, fl, sn = lucid_bridge.build_phase1_tape(g, A, ev, mode="standalone")
        sc0 = dict(lucid_bridge.SCENARIOS["base"], slip_ticks=0.0)
        for inst in (None, mnq):
            P, _, _ = lucid_bridge.price_phase1_tape(g, A, eo, E, fl, sn, sc0, warmup_end_date="2020-05-01", instrument=inst)
            self.assertEqual(P[0, 1], 941.0)
            self.assertAlmostEqual(P[0, 5], 9990.0)
            self.assertEqual(P[1, 1], 942.0)
            self.assertAlmostEqual(P[1, 5], 10000.0)
            self.assertEqual(P[2, 1], 942.0)
            self.assertAlmostEqual(P[2, 5], 10000.0)

        # Half-edge entry shift (e.g., +2.0 pts) must keep BE trigger & BE stop anchored to unshifted 10000.0.
        shift = np.full((3, 2), 2.0, dtype=np.float64)
        P_he = fleet_sim.precompute_generic_funded_paths(
            g.O, g.H, g.L, g.C, g.session_end, A, eo, E, fl,
            np.zeros(2), np.zeros(2), np.zeros(2), shift, False, True, 1365,
        )
        self.assertEqual(P_he[1, 1], 942.0)
        self.assertAlmostEqual(P_he[1, 5], 10000.0)      # Unshifted BE exit price
        self.assertAlmostEqual(P_he[1, 2], -2.0)         # Entry shifted to 10002 -> net -2.0 pts

    def test_armed_and_continuous_trailing_stops_long_and_short(self) -> None:
        # Day 0 (LONG armed trail): stop=40 (9990), be_trigger=20 (10005), trail=16 (4 pts).
        #   941 closes 10002 (< 10005 -> NOT armed, stop stays 9990).
        #   942 closes 10010 (>= 10005 -> armed! best_cl=10010, stop ratchets to max(10000, 10010-4)=10006).
        #   943 closes 10014 (best_cl=10014 -> stop ratchets to 10010).
        #   944 closes 10012 (pullback, stays above 10010 -> stop MUST NOT loosen, stays 10010).
        #   945 low hits 10009 -> exits at 10010 (bar 945)!
        # Day 1 (SHORT continuous trail): stop=40 (10010), be_trigger=0, trail=20 (5 pts).
        #   941 closes 9992 (best_cl=9992 -> stop ratchets to 9997).
        #   942 high hits 9998 -> exits at 9997 (bar 942)!
        g = _blank_grid(2)
        for d in range(2):
            _set_bar(g, d, 940, 10000.0, 10000.0, 10000.0, 10000.0)
            _set_bar(g, d, 950, 10000.0, 10000.0, 10000.0, 10000.0)
        _set_bar(g, 0, 941, 10000.0, 10003.0, 9995.0, 10002.0)
        _set_bar(g, 0, 942, 10002.0, 10011.0, 10001.0, 10010.0)
        _set_bar(g, 0, 943, 10010.0, 10015.0, 10007.0, 10014.0)
        _set_bar(g, 0, 944, 10014.0, 10014.0, 10011.0, 10012.0)
        _set_bar(g, 0, 945, 10012.0, 10012.0, 10009.0, 10009.5)
        _set_bar(g, 1, 941, 10000.0, 10001.0, 9991.0, 9992.0)
        _set_bar(g, 1, 942, 9993.0, 9998.0, 9993.0, 9997.5)

        ev = np.array([
            [0, 940, 1, 1, 40, 400, 950, 20, 16, 10000],
            [1, 940, 1, -1, 40, 400, 950, 0, 20, 10000],
        ], dtype=np.int64)
        zero = np.zeros((2, 2), dtype=np.float64)
        p_opt = optimizer.simulate_generic_trades(g.O, g.H, g.L, g.C, g.session_end, ev, 0.25, 0.0, zero, False, True, False)
        self.assertEqual((p_opt[0, 1], p_opt[0, 3], p_opt[0, 5]), (945.0, 10010.0, 1.0))
        self.assertEqual((p_opt[1, 1], p_opt[1, 3], p_opt[1, 5]), (942.0, 9997.0, 1.0))

        A = np.array([200.0, 200.0])
        mnq = instruments.load_instrument("MNQ")
        eo, E, fl, sn = lucid_bridge.build_phase1_tape(g, A, ev, mode="standalone")
        sc0 = dict(lucid_bridge.SCENARIOS["base"], slip_ticks=0.0)
        for inst in (None, mnq):
            P, _, _ = lucid_bridge.price_phase1_tape(g, A, eo, E, fl, sn, sc0, warmup_end_date="2020-05-01", instrument=inst)
            self.assertEqual((P[0, 1], P[0, 5], P[0, 3]), (945.0, 10010.0, 1.0))
            self.assertEqual((P[1, 1], P[1, 5], P[1, 3]), (942.0, 9997.0, 1.0))

        # Adverse first bar close with pure trail (be=0, trail < stop) must NOT move stop through market.
        g_adv = _blank_grid(1)
        _set_bar(g_adv, 0, 940, 10000.0, 10000.0, 10000.0, 10000.0)
        _set_bar(g_adv, 0, 941, 10000.0, 10000.0, 9991.0, 9992.5)
        _set_bar(g_adv, 0, 942, 9993.0, 10011.0, 9992.0, 10010.0)
        _set_bar(g_adv, 0, 945, 10010.0, 10010.0, 10008.0, 10009.0)
        ev_adv = np.array([[0, 940, 1, 1, 40, 400, 945, 0, 16, 10000]], dtype=np.int64)
        p_adv = optimizer.simulate_generic_trades(g_adv.O, g_adv.H, g_adv.L, g_adv.C, g_adv.session_end, ev_adv, 0.25, 0.0, np.zeros((1, 2)), False, True, False)
        self.assertEqual((p_adv[0, 1], p_adv[0, 3], p_adv[0, 5]), (945.0, 10009.0, 3.0))
        eo_a, E_a, fl_a, sn_a = lucid_bridge.build_phase1_tape(g_adv, np.array([200.0]), ev_adv, mode="standalone")
        for inst in (None, mnq):
            P_a, _, _ = lucid_bridge.price_phase1_tape(g_adv, np.array([200.0]), eo_a, E_a, fl_a, sn_a, sc0, warmup_end_date="2020-05-01", instrument=inst)
            self.assertEqual((P_a[0, 1], P_a[0, 5], P_a[0, 3]), (945.0, 10009.0, 3.0))

    def test_risk_scale_bps_scales_funded_eval_mffu_and_direct_accounts_and_rejects_invalid(self) -> None:
        g = _blank_grid(2)
        for d in range(2):
            _set_bar(g, d, 940, 10000.0, 10000.0, 10000.0, 10000.0)
            _set_bar(g, d, 941, 10000.0, 10035.0, 9999.0, 10030.0)
            _set_bar(g, d, 945, 10030.0, 10030.0, 10030.0, 10030.0)
        A = np.array([200.0, 200.0])
        mnq = instruments.load_instrument("MNQ")
        # stop=40 ticks ($20/micro); on $2,000 funded room at 7.5% = $150 -> 7 micros at 10000 bps vs 3 micros at 5000 bps!
        ev_full = np.array([[0, 940, 1, 1, 40, 80, 945, 0, 0, 10000]], dtype=np.int64)
        ev_half = np.array([[0, 940, 1, 1, 40, 80, 945, 0, 0, 5000]], dtype=np.int64)
        sc0 = dict(lucid_bridge.SCENARIOS["base"], slip_ticks=0.0)
        pol = lucid_bridge.lucid_phase1_policy(eval_fee=sc0["eval_fee"], real_rt_fee=sc0["rt_fee"])

        eo_f, E_f, fl_f, sn_f = lucid_bridge.build_phase1_tape(g, A, ev_full, mode="standalone")
        P_f, evo_f, _ = lucid_bridge.price_phase1_tape(g, A, eo_f, E_f, fl_f, sn_f, sc0, warmup_end_date="2020-05-01")
        eo_h, E_h, fl_h, sn_h = lucid_bridge.build_phase1_tape(g, A, ev_half, mode="standalone")
        P_h, evo_h, _ = lucid_bridge.price_phase1_tape(g, A, eo_h, E_h, fl_h, sn_h, sc0, warmup_end_date="2020-05-01")

        # Funded day net PnL: 7 micros * ($40 - $1) = $273 vs 3 micros * ($40 - $1) = $117!
        _, net_f, _, _, _, _ = fleet_sim._funded_day(0, eo_f, E_f, P_f, fleet_sim._NEW, pol)
        _, net_h, _, _, _, _ = fleet_sim._funded_day(0, eo_h, E_h, P_h, fleet_sim._NEW, pol)
        self.assertAlmostEqual(net_f, 7 * (40.0 - 1.0))
        self.assertAlmostEqual(net_h, 3 * (40.0 - 1.0))

        # Eval day: full uses room=$2,000 / $20 = 40 micros (capped); half uses $1,000 / $20 = 40 -> test wider stop (200 ticks = $100/micro: full=20 vs half=10).
        ev_ef = np.array([[0, 940, 1, 1, 200, 80, 945, 0, 0, 10000]], dtype=np.int64)
        ev_eh = np.array([[0, 940, 1, 1, 200, 80, 945, 0, 0, 5000]], dtype=np.int64)
        eo_ef, E_ef, fl_ef, sn_ef = lucid_bridge.build_phase1_tape(g, A, ev_ef, mode="standalone")
        _, evo_ef, _ = lucid_bridge.price_phase1_tape(g, A, eo_ef, E_ef, fl_ef, sn_ef, sc0, warmup_end_date="2020-05-01")
        eo_eh, E_eh, fl_eh, sn_eh = lucid_bridge.build_phase1_tape(g, A, ev_eh, mode="standalone")
        _, evo_eh, _ = lucid_bridge.price_phase1_tape(g, A, eo_eh, E_eh, fl_eh, sn_eh, sc0, warmup_end_date="2020-05-01")
        self.assertAlmostEqual(evo_ef.first[0, 0], 20 * (40.0 - 1.0))
        self.assertAlmostEqual(evo_eh.first[0, 0], 10 * (40.0 - 1.0))

        # MFFU funded day scaling (7.5% of $2,000 = $150 -> 7 micros vs 3 micros).
        st_mf, _ = mffu_sim._funded_day(0, eo_f, E_f, P_f, evo_f, mffu_sim._NEW)
        st_mh, _ = mffu_sim._funded_day(0, eo_h, E_h, P_h, evo_h, mffu_sim._NEW)
        self.assertAlmostEqual(st_mf.confirmed_profit, 7 * (40.0 - 1.0))
        self.assertAlmostEqual(st_mh.confirmed_profit, 3 * (40.0 - 1.0))

        # Direct brokerage account scaling.
        zero = np.zeros((2, 2), dtype=np.float64)
        tp_f = optimizer.simulate_generic_trades(g.O, g.H, g.L, g.C, g.session_end, ev_full, 0.25, 0.0, zero, False, True, False)
        tp_h = optimizer.simulate_generic_trades(g.O, g.H, g.L, g.C, g.session_end, ev_half, 0.25, 0.0, zero, False, True, False)
        cfg = account.DirectAccountConfig(
            opening_capital=50_000.0, risk_frac_per_trade=0.01, max_units=100,
            tax_rate=0.0, fee_per_unit_rt=0.0, margin_per_unit=100.0,
        )
        res_f = account.simulate_direct_account(np.array([[0]], dtype=np.int64), eo_f, ev_full, tp_f, g.session_end, mnq, cfg)
        res_h = account.simulate_direct_account(np.array([[0]], dtype=np.int64), eo_h, ev_half, tp_h, g.session_end, mnq, cfg)
        self.assertAlmostEqual(res_f[0, 0], 25 * 40.0)  # $500 risk / $20 stop = 25 micros
        self.assertAlmostEqual(res_h[0, 0], 12 * 40.0)  # $250 risk / $20 stop = 12 micros

        # Invalid extended values must be rejected.
        for bad in (
            [[0, 940, 1, 1, 40, 80, 945, -1, 0, 10000]],
            [[0, 940, 1, 1, 40, 80, 945, 0, -1, 10000]],
            [[0, 940, 1, 1, 40, 80, 945, 0, 0, 0]],
            [[0, 940, 1, 1, 40, 80, 945, 0, 0, 10001]],
        ):
            with self.assertRaises(ValueError):
                optimizer.normalize_generic_events(np.array(bad, dtype=np.int64))
        with self.assertRaises(ValueError):
            optimizer.normalize_generic_events(np.zeros((1, 8), dtype=np.int64))

    def test_composite_mode_delay_and_causality_with_10col_events(self) -> None:
        g = _blank_grid(4)
        for d in range(4):
            for m in (61, 931, 940, 941, 942, 945, 960, 1365):
                _set_bar(g, d, m, 10000.0, 10005.0, 9998.0, 10003.0)
        mnq = instruments.load_instrument("MNQ")

        def strat10(grid, _inst, _params):
            rows = [(d, 940, 1, 1, 40, 120, 945, 12, 8, 5000) for d in range(len(grid.dates)) if np.isfinite(grid.C[d, 940])]
            return np.asarray(rows, dtype=np.int64).reshape(-1, 10)

        ev = strat10(g, mnq, {})
        delayed = private_exam.shift_events_entry_delay(ev, 1)
        self.assertEqual(delayed.shape, (4, 10))
        self.assertTrue(np.all(delayed[:, 1] == 941))
        self.assertTrue(np.all(delayed[:, 7:] == np.array([12, 8, 5000])))

        caus = lucid_bridge.verify_causality_suite(g, mnq, strat10, {})
        self.assertGreaterEqual(caus["perturbation_probes"], 5)

        A = np.full(4, 200.0)
        eo, E, fl, sn = lucid_bridge.build_phase1_tape(g, A, ev, mode="composite")
        self.assertEqual(E.shape[1], 10)
        P, evo, _ = lucid_bridge.price_phase1_tape(g, A, eo, E, fl, sn, lucid_bridge.SCENARIOS["base"], warmup_end_date="2020-05-01")
        self.assertEqual(len(P), len(E))
        self.assertEqual(evo.first.shape, (4, 3))

        rep = research_lab.one_micro_report(g, ev, instrument=mnq, include_incumbent_overlap=False)
        self.assertEqual(rep["trades"], 4)
        ev_full = ev.copy()
        ev_full[:, 9] = 10000
        rep_full = research_lab.one_micro_report(g, ev_full, instrument=mnq, include_incumbent_overlap=False)
        self.assertAlmostEqual(rep["sum_r"], 0.5 * rep_full["sum_r"], places=9)

        # Returning an empty (0, 7) array on a truncated grid must not falsely trigger look-ahead against (n, 10).
        def strat10_late(grid, _inst, _params):
            rows = [(d, 940, 1, 1, 40, 120, 945, 12, 8, 5000) for d in range(2, len(grid.dates)) if np.isfinite(grid.C[d, 940])]
            return np.asarray(rows, dtype=np.int64).reshape(-1, 10) if rows else np.empty((0, 7), dtype=np.int64)

        lucid_bridge.assert_truncated_future_causal(g, mnq, strat10_late, {}, probe_day=1, probe_m=940)


if __name__ == "__main__":
    unittest.main()
