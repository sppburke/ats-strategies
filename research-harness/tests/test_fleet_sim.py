"""Deterministic Ledger 2/3 fixtures. All bars and session sequences are synthetic."""

import unittest

import numpy as np

from harness.fleet_sim import (
    FLEET_COLUMNS, EvalSpec, FleetPolicy, FundedSpec, diagnose_v9_stuck_accounts,
    eval_step_day, load_firm_spec, precompute_eval_outcomes, precompute_funded_paths,
    precompute_generic_eval_outcomes, precompute_generic_funded_paths,
    simulate_fleet_batch, simulate_fleet_path,
)


class Bars:
    def __init__(self, days=1, yard=100.):
        self.bars = np.full((4, days, 1381), np.nan)
        self.end = np.full(days, 1380)
        self.A = np.full(days, float(yard))
        self.events = []
        self.entry, self.timed, self.stop = np.zeros((3, 4))
        self.shift = np.zeros((days, 4))
        for d in range(days):
            self.bar(d, 1380)

    def bar(self, d, m, price=10000., high=None, low=None):
        self.bars[:, d, m] = (price, high if high is not None else price,
                              low if low is not None else price, price)

    def signal(self, d, m=944, typ=2, side=1, stop=400, target=1200):
        self.events.append((d, m, typ, side, stop, target, 0.))
        self.bar(d, m)

    def args(self):
        events = np.asarray(self.events, dtype=np.float64).reshape(-1, 7)
        eo = np.searchsorted(events[:, 0], np.arange(len(self.A) + 1))
        return (*self.bars, self.end, self.A, eo, events, self.entry, self.timed,
                self.stop, self.shift)


def market(*net, failed_eval=False):
    """Real v48 launches, controlled single-micro funded net dollars per event."""
    bars = Bars(len(net), 400.)
    for d in range(len(net)):
        bars.signal(d)
        bars.bar(d, 945, high=10000. if failed_eval else 10250.)
        bars.bar(d, 946, 9600.)
    args = bars.args()
    P = precompute_funded_paths(*args)
    P[:, 2] = (np.asarray(net) + 1.) / 2.
    return (*args[5:8], P, precompute_eval_outcomes(*args))


def policy(**changes):
    return FleetPolicy(reserves_5=np.zeros(5), stagger=0, canary_gate=False,
                       vps_monthly_usd=0.)._replace(**changes)


def run(data, sessions, p):
    seq = np.zeros(sessions, np.int64) if isinstance(sessions, int) else np.asarray(sessions)
    return simulate_fleet_path(seq, *data, p)


class ExecutionTests(unittest.TestCase):
    def test_firm_contracts(self):
        lucid = load_firm_spec("lucidpro_50k_dll_off.json")
        box = load_firm_spec("boxcar")
        self.assertIsInstance(lucid.eval, EvalSpec)
        self.assertIsInstance(box.funded, FundedSpec)
        self.assertTrue(box.provisional_fee and box.provisional_post_payout5_reentry)
        self.assertEqual(lucid.funded, box.funded)
        self.assertEqual(lucid.funded.max_request_caps_usd, (2000.,) + (2500.,) * 4)
        self.assertEqual((lucid.eval.fee_usd, box.eval.fee_usd), (156.10, 145.))

    def test_reanchored_targets_stops_gaps_and_timed_exits(self):
        b = Bars(7)
        b.entry[2], b.timed[2], b.stop[2] = 2, 4, 3
        b.shift[1:6, 2] = 1.25
        b.shift[6, 2] = 35.0
        for d in range(7):
            b.signal(d, side=-1 if d in (2, 4) else 1)
            b.bar(d, 946)  # Missing minute 945
        b.bar(0, 946, high=10061.)
        b.bar(1, 946, high=10060.5)
        b.bar(1, 947, high=10060.75)
        b.bar(2, 946, low=9939.25)
        b.bar(3, 946, low=9971.75)
        b.bar(3, 947, low=9970.5)
        b.bar(4, 947, 10080.)
        b.bar(5, 1095)
        b.bar(5, 1098, 10004.)
        b.bar(6, 946, 10000., high=10001., low=9995.)
        b.bar(6, 947, 10000., high=10060.75, low=9999.)
        paths = precompute_funded_paths(*b.args())
        np.testing.assert_allclose(paths, [
            [30, 946, 60, 2, 10000.5, 10060.5],
            [30, 947, 58.75, 2, 10001.75, 10060.5],
            [30, 946, 58.75, 2, 9998.25, 9939.5],
            [30, 947, -32., 1, 10001.75, 9969.75],
            [30, 947, -82.5, 1, 9998.25, 10080.75],
            [30, 1098, 1.25, 3, 10001.75, 10003.],
            [30, 947, 25., 2, 10035.5, 10060.5],
        ])
        self.assertEqual(precompute_funded_paths(*b.args(), True)[1, 1], 946)

    def test_gap_improvement_short_cap_and_busy_bar(self):
        b = Bars(2, 500.)
        b.signal(0)
        b.signal(0, 945)
        b.bar(0, 946, 10225., low=10222.)
        b.signal(1, 1109, 3, -1)
        b.bar(1, 1110)
        b.bar(1, 1111, 9900., high=9904.)
        args = b.args()
        P = precompute_funded_paths(*args)
        np.testing.assert_array_equal(P[[0, 2], :4], [[100, 946, 222, 2], [97.5, 1111, 96, 2]])
        self.assertGreater(P[1, 0], 0)
        P[0, 2] = 10.
        P[1, 2] = 100.
        result = run((*args[5:8], P, None), 1, policy(start_funded=True))
        self.assertEqual(result.retained_account_equity, 19.)

    def test_eval_aim_cash_pass_and_unclipped_gap(self):
        b = Bars(4, 200.)
        b.entry[3], b.stop[3] = 1., 4.
        for d in range(4):
            b.signal(d, 1109, 3)
            b.bar(d, 1110)
        # 25 micros, 246-tick target anchored to slip-adjusted 10000.25 -> 10061.75. A touch alone cannot pass.
        b.bar(0, 1110, high=10062.)
        b.bar(1, 1110, high=10061.75)
        b.bar(2, 1111, 9900.)
        b.bar(3, 1290)
        b.bar(3, 1291, 10060.75)  # Exactly $3,000 cash on a timed exit with shift=0
        ev_slip = precompute_eval_outcomes(*b.args())
        np.testing.assert_allclose(ev_slip.first[:, 0], [3050., -37.5, -5087.5, 3000.])
        np.testing.assert_array_equal(ev_slip.first[:, 2], [1, 0, -1, 1])
        costly = precompute_eval_outcomes(*b.args(), False, 3.30, 2.)
        self.assertEqual(costly.first[3, 2], 0)

        # Adding half_edge shift moves the dynamic $3,025 pass target from 10061.75 to 10063.75 (nt=457 >> 246+8),
        # so high=10062.0 no longer fills and falls through to close paying -2.0 pts, while penetration passes at $3,050.
        b.shift[:, 3] = 2.
        ev_half = precompute_eval_outcomes(*b.args())
        np.testing.assert_allclose(ev_half.first[:, 0], [-137.5, -137.5, -5187.5, 2900.])
        np.testing.assert_array_equal(ev_half.first[:, 2], [0, 0, -1, 0])
        b.bar(0, 1110, high=10063.75)  # exact touch on shifted dynamic limit still misses
        self.assertEqual(tuple(precompute_eval_outcomes(*b.args()).first[0]), (-137.5, -2000., 0.))
        b.bar(0, 1110, high=10064.)  # 1-tick penetration hits shifted limit -> $3,050 pass
        self.assertEqual(tuple(precompute_eval_outcomes(*b.args()).first[0]), (3050., -2000., 1.))
        b.bar(3, 1291, 10062.75)
        self.assertEqual(precompute_eval_outcomes(*b.args()).first[3, 2], 1)

        # Non-gap stop stays strictly unshifted at 9961.25 (st=156 ticks from 10000.25 anchor; 4-tick slip -> 9960.25).
        st_b = Bars(2, 200.)
        st_b.entry[3], st_b.stop[3] = 1., 4.
        for d in range(2):
            st_b.signal(d, 1109, 3)
            st_b.bar(d, 1290)
            st_b.bar(d, 1291, 10000.)
        st_b.bar(0, 1110, 10000., high=10001., low=9961.50)  # survives stop -> timed exit
        st_b.bar(1, 1110, 10000., high=10001., low=9961.25)  # hits exact unshifted stop trigger
        ev_st_base = precompute_eval_outcomes(*st_b.args())
        self.assertEqual((ev_st_base.first[0, 2], ev_st_base.first[1, 0], ev_st_base.first[1, 2]), (0., -2025., -1.))
        st_b.shift[:, 3] = 2.
        ev_st_half = precompute_eval_outcomes(*st_b.args())
        self.assertEqual((ev_st_half.first[0, 2], ev_st_half.first[1, 0], ev_st_half.first[1, 2]), (0., -2125., -1.))

        # Finite strategy native target clamping across long/short, whole-tick/fractional, all 3 regimes + boundaries.
        from harness.instruments import load_instrument
        mnq = load_instrument("MNQ")
        # 20 micros (st=200), tg_aim=307 ticks, shift=8 ticks -> shifted dynamic aim=315 ticks.
        # Test nt in (200 < 307, 307 == tg_aim, 311 in (307, 315), 315 == tg_aim+h, 330 > 315) for both sides & modes.
        for inst in (mnq, None):
            for side in (1, -1):
                for nt_val, eff_dist in ((200, 200), (307, 307), (311, 311), (315, 315), (330, 315)):
                    with self.subTest(whole_ticks=inst is not None, side=side, nt=nt_val):
                        c_b = Bars(1, 200.)
                        c_b.bar(0, 10, 10000.)
                        # Bar penetrates well past max(nt, 315) so ordinary target fill triggers at exact tgp.
                        ext = 10000. + side * 400 * 0.25
                        c_b.bar(0, 11, 10000., high=max(10000., ext), low=min(10000., ext))
                        c_b.bar(0, 20, 10000.)
                        Ec = np.array([[0, 10, 1, side, 200, nt_val, 20]], dtype=np.float64)
                        z = np.zeros(2)
                        sh = np.array([[0., 2.0]])  # 8 ticks
                        ev_c = precompute_generic_eval_outcomes(
                            *c_b.bars, c_b.end, c_b.A, np.array([0, 1]), Ec, np.zeros(1, np.int8),
                            z, z, z, sh, instrument=inst)
                        expected_cash = 20 * ((eff_dist - 8) * 0.50 - 1.0)
                        self.assertAlmostEqual(ev_c.first[0, 0], expected_cash)
                # Gap-through-native-target preserves whole-tick fill at tgp vs fractional gap improvement max(tgp, lo).
                gb = Bars(1, 200.)
                gb.bar(0, 10, 10000.)
                gb.bar(0, 11, 10000.)
                gap_open = 10000. + side * 320 * 0.25
                gap_wick = 10000. + side * 316 * 0.25
                gb.bar(0, 12, gap_open, high=max(gap_open, gap_wick), low=min(gap_open, gap_wick))
                gb.bar(0, 20, 10000.)
                Eg = np.array([[0, 10, 1, side, 200, 307, 20]], dtype=np.float64)
                z = np.zeros(2)
                sh = np.array([[0., 2.0]])  # 8 ticks; native limit clamped at 307 ticks from anchor
                ev_g = precompute_generic_eval_outcomes(
                    *gb.bars, gb.end, gb.A, np.array([0, 1]), Eg, np.zeros(1, np.int8),
                    z, z, z, sh, instrument=inst)
                expected_gap_dist = 307 if inst is not None else 316
                self.assertAlmostEqual(ev_g.first[0, 0], 20 * ((expected_gap_dist - 8) * 0.50 - 1.0))

    def test_half_edge_unshifted_anchor_invariants_and_monotonicity(self):
        from harness.instruments import load_instrument, to_ticks

        mnq = load_instrument("MNQ")
        # 1. EvalOutcomes keeps 2-column fills and 1D anchor_px across legacy and generic modes, including masked rows.
        b = Bars(4, 200.)
        for d in range(4):
            b.signal(d, 944 if d < 3 else 1080, 2, 1 if d != 1 else -1, 80, 160)
            b.bar(d, 945, 10000., high=10045., low=9985.)
            b.bar(d, 1095, 10005.)
            b.bar(d, 1096, 10005.)
        b.bar(0, 945, 10000., high=10045., low=9999.)  # target hit
        b.bar(1, 945, 10000., high=10025., low=9995.)  # short stop hit
        b.bar(2, 945, 10000., high=10010., low=9995.)  # timed exit at 1096
        b.entry[2], b.timed[2], b.stop[2] = 2., 1., 1.
        p_base = precompute_funded_paths(*b.args())
        b.shift[:, 2] = 25.0  # > 20-pt stop: must never trigger spurious entry-bar stop-out
        args_half = b.args()
        p_half = precompute_funded_paths(*args_half)
        np.testing.assert_array_equal(p_half[:, [0, 1, 3, 5]], p_base[:, [0, 1, 3, 5]])
        for k in range(3):
            self.assertAlmostEqual(p_half[k, 2], p_base[k, 2] - 25.0)
        self.assertEqual(p_half[3, 0], 0.0)

        ev_leg = precompute_eval_outcomes(*args_half)
        self.assertEqual(ev_leg.fills.shape, (4, 2))
        self.assertEqual(ev_leg.anchor_px.shape, (4,))
        self.assertEqual((ev_leg.fills[3, 0], ev_leg.fills[3, 1], ev_leg.anchor_px[3]), (-1.0, 0.0, 0.0))
        self.assertEqual(ev_leg.anchor_px[0], 10000.5)
        self.assertEqual(ev_leg.fills[0, 1], 10025.5)

        # 2. Generic whole-tick and fractional modes match base exits with exact integer-tick deduction (h >= st).
        g = Bars(5, 200.)
        E = np.array([
            [0, 10, 1, 1, 20, 40, 20],   # long target
            [1, 10, 1, -1, 20, 40, 20],  # short stop
            [2, 10, 1, 1, 20, 40, 20],   # long gap stop
            [3, 10, 1, -1, 20, 40, 20],  # short timed exit
            [4, 10, 1, 1, 20, 40, 20],   # unfilled (no bar after dec)
        ], dtype=np.float64)
        eo = np.arange(6, dtype=np.int64)
        fl = np.zeros(5, dtype=np.int8)
        for d in range(4):
            g.bar(d, 10, 10000.)
            g.bar(d, 11, 10000., high=10002., low=9998.)
            g.bar(d, 20, 10000.)
        g.bar(0, 11, 10000., high=10011., low=9996.)
        g.bar(1, 11, 10000., high=10005.5, low=9999.)
        g.bar(2, 12, 9980.)
        g.bar(3, 20, 9997.)
        g.bar(4, 10, 10000.)
        g.bars[:, 4, 11:] = np.nan
        slip_e, slip_t, slip_s = np.array([0., 1.]), np.array([0., 1.]), np.array([0., 2.])
        zero_s = np.zeros((5, 2))
        big_s = np.full((5, 2), 6.0)  # 24 ticks > 20-tick stop
        for inst in (mnq, None):
            pb = precompute_generic_funded_paths(*g.bars, g.end, g.A, eo, E, fl, slip_e, slip_t, slip_s, zero_s, instrument=inst)
            ph = precompute_generic_funded_paths(*g.bars, g.end, g.A, eo, E, fl, slip_e, slip_t, slip_s, big_s, instrument=inst)
            evh = precompute_generic_eval_outcomes(*g.bars, g.end, g.A, eo, E, fl, slip_e, slip_t, slip_s, big_s, instrument=inst)
            self.assertEqual(evh.fills.shape, (5, 2))
            self.assertEqual(evh.anchor_px.shape, (5,))
            self.assertEqual((evh.fills[4, 0], evh.fills[4, 1], evh.anchor_px[4]), (-1.0, 0.0, 0.0))
            np.testing.assert_array_equal(ph[:4, [0, 1, 3, 5]], pb[:4, [0, 1, 3, 5]])
            for k in range(4):
                if inst is not None:
                    self.assertEqual(to_ticks(ph[k, 2], 0.25), to_ticks(pb[k, 2], 0.25) - 24)
                else:
                    self.assertAlmostEqual(ph[k, 2], pb[k, 2] - 6.0)

        # 3. Five-point even-tick monotonicity fixture (st=100, -60-tick dip, close +20..+100 -> stressed 10..50).
        gains = (20, 40, 60, 80, 100)
        stressed = []
        for gain in gains:
            m = Bars(1, 200.)
            m.bar(0, 10, 10000.)
            m.bar(0, 11, 10000., high=10000. + gain * 0.25, low=10000. - 60 * 0.25)
            m.bars[3, 0, 11] = 10000. + gain * 0.25
            Em = np.array([[0, 10, 1, 1, 100, 0, 11]], dtype=np.float64)
            z = np.zeros(2)
            sh = np.array([[0., 0.5 * gain * 0.25]])
            pm = precompute_generic_funded_paths(*m.bars, m.end, m.A, np.array([0, 1]), Em, np.zeros(1, np.int8),
                                                 z, z, z, sh, instrument=mnq)
            self.assertEqual(pm[0, 3], 3.0)
            stressed.append(to_ticks(pm[0, 2], 0.25))
        self.assertEqual(stressed, [10, 20, 30, 40, 50])

        # 4. Real slippage (track2_1x/2x, measured_1) remains fill-anchored, and multi-day eval_step_day
        #    truthfully recalculates day-2 target from day-1 post-haircut cash.
        s = Bars(2, 100.)
        for d in range(2):
            s.signal(d, 944, 2, 1, 400, 1200)
            s.bar(d, 945, 10000., high=10010., low=9999.)
            s.bar(d, 1095, 10000.)
        s.bar(0, 1096, 10010.5)
        s.bar(1, 945, 10000., high=10037.25, low=9999.)
        s.bar(1, 1096, 10010.)
        ev0 = precompute_eval_outcomes(*s.args())
        c0_b, f0_b, st0_b = ev0.first[0]
        self.assertEqual(st0_b, 0.0)
        s.shift[:, 2] = 2.0
        ev1 = precompute_eval_outcomes(*s.args())
        c0_h, f0_h, st0_h = ev1.first[0]
        self.assertLess(c0_h, c0_b)
        # Base day 1 target is 37.0 pts (fills at 10037.0 on high=10037.25 -> pass, $3,069);
        # post-haircut day 1 needs 156 ticks above 10002.0 -> 10041.0 (falls through on 10037.25 -> open, $1,023;
        # penetrates on 10041.75 -> fills at 10041.0 -> pass, $3,069).
        res_b = eval_step_day(1, c0_b, f0_b, *s.args()[5:8], ev0)
        res_h = eval_step_day(1, c0_h, f0_h, *s.args()[5:8], ev1)
        self.assertEqual((res_b[0], res_b[2]), (3069.0, 1))
        self.assertEqual((res_h[0], res_h[2]), (1023.0, 0))
        s.bar(1, 945, 10000., high=10041.75, low=9999.)
        ev1_pass = precompute_eval_outcomes(*s.args())
        res_h_pass = eval_step_day(1, c0_h, f0_h, *s.args()[5:8], ev1_pass)
        self.assertEqual((res_h_pass[0], res_h_pass[2]), (3069.0, 1))
        # Real measured_1 entry slip (6.85 ticks = 1.7125 pts) moves tgp to 10041.7125 (needs high > 10041.7125).
        ms = Bars(1, 300.)
        ms.entry[2], ms.timed[2], ms.stop[2] = 6.85, 0.57, 0.0
        ms.signal(0, 944, 2, 1, 80, 320)
        ms.bar(0, 945, 10000., high=10041.5, low=9999.)
        self.assertEqual(precompute_funded_paths(*ms.args())[0, 3], 3.)
        ms.bar(0, 945, 10000., high=10042., low=9999.)
        pm1 = precompute_funded_paths(*ms.args())
        self.assertEqual(pm1[0, 3], 2.)
        self.assertAlmostEqual(pm1[0, 2], 40.)

        # 5. Controlled evaluation days-to-pass monotonicity across gains 40..200 ticks (st=100, -60t dip, h=0.5*g).
        pass_days = []
        for gain in (40, 80, 120, 160, 200):
            eg = Bars(1, 200.)
            eg.bar(0, 10, 10000.)
            eg.bar(0, 11, 10000., high=10000. + gain * 0.25, low=10000. - 60 * 0.25)
            eg.bars[3, 0, 11] = 10000. + gain * 0.25
            Ee = np.array([[0, 10, 1, 1, 100, 0, 11]], dtype=np.float64)
            z = np.zeros(2)
            sh = np.array([[0., 0.5 * gain * 0.25]])
            eve = precompute_generic_eval_outcomes(
                *eg.bars, eg.end, eg.A, np.array([0, 1]), Ee, np.zeros(1, np.int8), z, z, z, sh, instrument=mnq)
            c, f, st, days = 0.0, -2000.0, 0, 0
            while st == 0 and days < 25:
                c, f, st = eval_step_day(0, c, f, eg.A, np.array([0, 1]), Ee, eve)
                days += 1
            self.assertEqual(st, 1)
            pass_days.append(days)
        self.assertEqual(pass_days, [9, 4, 3, 2, 2])

        # 6. Negative-price generic whole-tick evaluation targets use distance-based has_tg (long and short).
        for side in (1, -1):
            ng = Bars(1, 200.)
            ng.bar(0, 10, -100.)
            ext = -100. + side * 400 * 0.25
            ng.bar(0, 11, -100., high=max(-100., ext), low=min(-100., ext))
            ng.bar(0, 20, -100.)
            En = np.array([[0, 10, 1, side, 200, 0, 20]], dtype=np.float64)
            z = np.zeros(2)
            sh = np.array([[0., 2.0]])
            evn = precompute_generic_eval_outcomes(
                *ng.bars, ng.end, ng.A, np.array([0, 1]), En, np.zeros(1, np.int8), z, z, z, sh, instrument=mnq)
            self.assertEqual(tuple(evn.first[0]), (3050., -2000., 1.))

    def test_continuation_replays_sampled_day_with_confirmed_cash(self):
        b = Bars(3)
        for d in range(3):
            b.signal(d)
            b.bar(d, 945)
            b.bar(d, 1095)
        b.bar(0, 1096, 10010.5)  # 33 micros, cash +660, model +627
        b.bar(1, 946, 9800.)
        b.bar(2, 945, high=10037.25)  # Reconciled target 37, stale model 37.5
        args = b.args()
        ev = precompute_eval_outcomes(*args)
        self.assertEqual(tuple(ev.first[0]), (660., -1340., 0.))
        self.assertEqual(eval_step_day(2, 660., -1340., *args[5:8], ev)[2], 1)
        data = (*args[5:8], precompute_funded_paths(*args), ev)
        self.assertEqual(run(data, [0, 1], policy()).eval_fails, 1)
        self.assertEqual(run(data, [0, 2], policy()).eval_passes, 1)

    def test_model_day_cap_and_verified_cash(self):
        b = Bars(1, 400.)
        b.signal(0)
        b.bar(0, 945, high=10201.)
        b.signal(0, 1109, 3)
        b.bar(0, 1110, high=10100.)
        args = b.args()
        P = precompute_funded_paths(*args)
        P[:, 2] = [150.75, 10.]
        data = (*args[5:8], P, None)
        # $300.50 cash, $299.50 model allows the second trade.
        self.assertEqual(run(data, 1, policy(start_funded=True)).retained_account_equity, 319.50)
        P[0, 2] = 151.
        p = policy(start_funded=True, real_rt_fee=2.90)
        self.assertAlmostEqual(run(data, 1, p).retained_account_equity, 299.10)


class FleetTests(unittest.TestCase):
    def assertConserved(self, r, opening):
        self.assertAlmostEqual(r.ending_wallet + r.tax_escrow + r.owner_withdrawals,
                               opening + r.total_net_payouts_settled - r.total_eval_fees
                               - r.total_vps_fees, delta=1e-6)
        self.assertAlmostEqual(r.net_after_tax_cash,
                               r.ending_wallet - opening + r.owner_withdrawals, delta=1e-6)

    def test_both_firms_cash_tax_and_pending(self):
        data = market(200.)
        for deduct in (True, False):
            for days, pending in ((18, 5400.), (21, 0.)):
                with self.subTest(deduct=deduct, days=days):
                    p = policy(n_slots=10, tax_deduct_fees=deduct, vps_monthly_usd=50.)
                    r = run(data, days, p)
                    self.assertConserved(r, 5000.)
                    fees = 5 * (156.10 + 145.)
                    self.assertAlmostEqual(r.total_eval_fees, fees)
                    self.assertEqual(r.total_vps_fees, 50. if days == 21 else 0.)
                    self.assertEqual(r.pending_receivables_at_end, pending)
                    self.assertEqual(r.total_net_payouts_settled, 9900. - pending)
                    self.assertAlmostEqual(r.tax_escrow, .39 * (9900. - pending - fees * deduct))
                    self.assertEqual(r.payout_count, 20)

    def test_lag_canary_and_bank_only_purchases(self):
        data = market(200.)
        p = policy(opening_wallet=156.10, tax_deduct_fees=False)
        for days in (14, 15):
            r = run(data, days, p)
            self.assertEqual(r.pending_receivables_at_end, 450.)
            self.assertEqual((r.ending_wallet, r.tax_escrow, r.ruined), (0., 0., 0))
        r = run(data, 16, p)
        self.assertEqual((r.total_net_payouts_settled, r.tax_escrow, r.ending_wallet),
                         (450., 175.50, 274.50))
        for gate, opening, expected in ((True, 5000., 5), (False, 156.10, 2)):
            q = p._replace(n_slots=5, canary_gate=gate, opening_wallet=opening)
            self.assertEqual(run(data, 15, q).eval_passes, 1)
            self.assertEqual(run(data, 16, q).eval_passes, expected)

    def test_rebuy_waits_for_pending_cash_after_account_loss(self):
        data = market(200., -3000.)
        p = policy(opening_wallet=156.10, tax_deduct_fees=False, payout_downtime_sessions=0,
                   rebuy_cooldown=0, settlement_lag=3)
        seq = [0] * 14 + [1, 0]
        r = run(data, seq, p)
        self.assertEqual((r.eval_passes, r.ruined, r.pending_receivables_at_end), (1, 0, 450.))
        r = run(data, seq + [0], p)
        self.assertEqual(r.eval_passes, 2)
        self.assertAlmostEqual(r.ending_wallet, 274.50 - 156.10)
        self.assertAlmostEqual(r.peak_20s_rebuy_draw, 156.10)

    def test_reconciliation_and_qualifying_days_reset(self):
        data = market(200.)
        p = policy(payout_downtime_sessions=0)
        self.assertEqual(run(data, 17, p).payout_count, 2)
        self.assertEqual(run(data, 17, p._replace(payout_downtime_sessions=1)).payout_count, 1)
        q = p._replace(qualifying_days_req=5)
        self.assertEqual(run(data, 18, q).payout_count, 1)
        self.assertEqual(run(data, 19, q).payout_count, 2)

    def test_canary_stagger_and_independent_firm_closure(self):
        data = market(200.)
        p = policy(n_slots=10, canary_gate=True, stagger=3, payout_downtime_sessions=0)
        # Canary cash clears at j=15, expansion then starts every three sessions.
        self.assertEqual(run(data, 18, p).eval_passes, 2)
        self.assertEqual(run(data, 19, p).eval_passes, 3)
        # With no pause the Lucid leader closes its firm at j=25. The first
        # Boxcar evaluation can still start as scheduled at j=27.
        q = p._replace(sync_law3_max_pause=0)
        r = run(data, 28, q)
        self.assertEqual((r.eval_passes, r.sibling_closures, r.unused_payout_tickets), (6, 4, 5))
        self.assertConserved(r, 5000.)

    def test_real_cash_best_day_and_cycle_minimum(self):
        data = market(2000., 500., 250., 100.)
        p = policy(start_funded=True, settlement_lag=0, qualifying_days_req=0)
        # The first $2,000 day must comprise at most 40% of the cycle.
        before = [0, 1, 1, 1, 1, 1]
        self.assertEqual(run(data, before, p).payout_count, 0)
        at_limit = run(data, before + [2], p)
        self.assertEqual(at_limit.total_net_payouts_settled, 1800.)
        self.assertEqual(at_limit.retained_account_equity, 3000.)
        self.assertEqual(run(data, before + [2] + [3] * 4, p).payout_count, 1)

    def test_five_payout_limit_and_reentry_cooldown(self):
        data = market(200.)
        p = policy(payout_downtime_sessions=0)
        r = run(data, 252, p._replace(min_request=-1.))
        self.assertEqual((r.payout_count, r.eval_passes, r.total_net_payouts_settled), (5, 1, 10800.))
        self.assertEqual((r.unused_payout_tickets, r.retained_account_equity), (0, 0.))
        q = p._replace(post_p5_close_firm=False)
        self.assertEqual(run(data, 36, q).eval_passes, 1)
        self.assertEqual(run(data, 37, q).eval_passes, 2)
        self.assertEqual(run(data, 37, p).eval_passes, 1)

    def test_leader_pause_then_firm_closure_with_unpaid_sibling(self):
        data = market(200.)
        p = policy(n_slots=5, stagger=20, payout_downtime_sessions=0)
        # Leader P4 at j=22, then ten paused sessions, P5 at j=35.
        before = run(data, 35, p)
        self.assertEqual((before.sync_pause_sessions, before.payout_count), (10, 5))
        r = run(data, 36, p)
        self.assertEqual((r.payout_count, r.sibling_closures, r.unused_payout_tickets), (6, 1, 0))
        self.assertEqual(r.pending_receivables_at_end, 540.)
        keep = run(data, 36, p._replace(sibling_closure_on_p5=False))
        self.assertEqual((keep.sibling_closures, keep.unused_payout_tickets), (0, 4))
        self.assertEqual(run(data, 100, p).eval_passes, 2)
        early = run(data, 26, p._replace(sync_law3_max_pause=0))
        self.assertEqual((early.payout_count, early.sibling_closures), (5, 1))

    def test_failure_cohorts_freeze_stop_and_ruin(self):
        data = market(0., failed_eval=True)
        p = policy(n_slots=5)
        first = run(data, 1, p)
        self.assertEqual((first.eval_fails, first.failed_attempts), (5, 1))
        # Launches at 0, 4, 10. The second cohort freezes sessions 5..9.
        self.assertEqual(run(data, 4, p).eval_fails, 5)
        self.assertEqual(run(data, 10, p).eval_fails, 10)
        r = run(data, 252, p)
        self.assertEqual((r.eval_fails, r.failed_attempts, r.ruined), (15, 3, 0))
        self.assertAlmostEqual(r.peak_20s_rebuy_draw, 1561.)
        self.assertEqual(run(data, 252, p._replace(stop_after_fails=4)).failed_attempts, 4)
        poor = run(data, 2, p._replace(opening_wallet=156.10))
        self.assertEqual((poor.ruined, poor.zero_payouts), (1, 1))

    def test_shared_noncontiguous_sequence_and_parallel_identity(self):
        data = market(200., -60., 90.)
        seqs = np.array([[0, 2, 1, 2, 0, 1, 0], [2, 1, 0, 0, 1, 1, 1]])
        p = policy(n_slots=5)
        batch = simulate_fleet_batch(seqs, *data, p)
        self.assertEqual(batch.shape, (2, len(FLEET_COLUMNS)))
        for row, seq in zip(batch, seqs):
            one = run(data, seq, p._replace(n_slots=1))
            five = run(data, seq, p)
            np.testing.assert_allclose(row, five)
            self.assertEqual(five.retained_account_equity, 5 * one.retained_account_equity)
            self.assertEqual(five.funded_sessions, 5 * one.funded_sessions)
        self.assertNotEqual(*batch[:, FLEET_COLUMNS.index("retained_account_equity")])
        r = run(data, 252, p)
        self.assertEqual((r.payout_count, r.sibling_closures), (25, 0))

    def test_start_funded_and_scaled_retirement(self):
        data = market(-1300., 100.)
        data[0][1] = 50. / .30
        data[3][1, 0] = 50.
        p = policy(start_funded=True, stuck_room_mode=1, vps_monthly_usd=0.,
                   tax_rate=0., payout_downtime_sessions=0)
        # $700 room remains. Low risk retires below $500, high below $1,000.
        low, high = run(data, [0, 1], p), run(data, [0, 0], p)
        self.assertEqual((low.stuck_retirements, low.retained_account_equity), (0, -1200.))
        self.assertEqual((high.stuck_retirements, high.unused_payout_tickets), (1, 0))
        fixed = run(data, [0, 0], p._replace(stuck_room_mode=0))
        self.assertEqual((fixed.stuck_retirements, fixed.retained_account_equity), (0, -1300.))
        compat = run(market(200.), 252, p)
        self.assertEqual((compat.total_eval_fees, compat.total_vps_fees, compat.tax_escrow),
                         (0., 0., 0.))
        self.assertEqual((compat.payout_count, compat.funded_sessions), (5, 25))
        self.assertEqual(compat.net_after_tax_cash, compat.total_net_payouts_settled)
        # Configured taxes, VPS fees, and downtime stay active when start_funded=True.
        taxed = run(market(200.), 35, policy(start_funded=True, vps_monthly_usd=50.,
                                             tax_rate=.39, payout_downtime_sessions=1))
        self.assertEqual(taxed.total_vps_fees, 50.)
        self.assertGreater(taxed.tax_escrow, 0.)

    def test_request_reserve_and_minimum_micro_controls(self):
        data = market(200.)
        p = policy(start_funded=True, settlement_lag=0, tax_rate=0., payout_downtime_sessions=0)
        dynamic = p._replace(reserves_5=np.array([0., 1000., 1000., 1000., 0.]))
        self.assertEqual(run(data, 16, dynamic).payout_count, 1)
        self.assertEqual(run(data, 16, p).payout_count, 2)
        self.assertEqual(run(data, 13, p._replace(min_request=1000.)).payout_count, 0)
        self.assertEqual(run(data, 13, p._replace(f_min1_cap_frac=0.)).retained_account_equity, 0.)
        drain = p._replace(reserves_5=np.array([2000., 2000., 2000., 2000., 0.]))
        retain = p._replace(reserves_5=np.full(5, 2000.))
        self.assertGreater(run(data, 100, drain).net_after_tax_cash,
                           run(data, 100, retain).net_after_tax_cash)

    def test_fractional_half_edge_penetration_canary_cap_and_vps_insolvency(self):
        # 1a. Fractional real entry slippage re-anchors target: 10000.10 + 40 = 10040.10 fills at high=10040.25.
        b = Bars(1, 300.)
        b.entry[2] = 0.4
        b.signal(0, 944, 2, 1, 80, 320)
        b.bar(0, 945, 10000., high=10040.25, low=9999.)
        P = precompute_funded_paths(*b.args())
        self.assertEqual(P[0, 3], 2.)
        self.assertAlmostEqual(P[0, 2], 40.)
        # 1b. Fractional half-edge shift keeps target anchored at 10040.0 and deducts 0.10 from gross.
        b_he = Bars(1, 300.)
        b_he.shift[0, 2] = 0.10
        b_he.signal(0, 944, 2, 1, 80, 320)
        b_he.bar(0, 945, 10000., high=10040.25, low=9999.)
        P_he = precompute_funded_paths(*b_he.args())
        self.assertEqual((P_he[0, 3], P_he[0, 5]), (2., 10040.))
        self.assertAlmostEqual(P_he[0, 2], 39.90)
        # 2. Canary gate caps cumulative Phase-1 purchases at 4 even when eval passes reset streak.
        data = market(3100., -2100.)  # day 0 passes eval; day 1 kills funded account with no payout
        p = policy(n_slots=5, canary_gate=True, rebuy_cooldown=0, opening_wallet=5000.)
        r = run(data, [0, 1] * 6, p)
        self.assertEqual(r.eval_passes, 4)
        self.assertAlmostEqual(r.total_eval_fees, 4 * 156.10)
        # 3. VPS debit pushing wallet below zero latches permanent ruin.
        r_vps = run(market(0.), 42, policy(n_slots=1, opening_wallet=200., vps_monthly_usd=50.))
        self.assertEqual(r_vps.ruined, 1.)
        self.assertLess(r_vps.min_wallet, 0.)

    def test_eval_and_funded_inactivity_and_fee_mismatch(self):
        args = Bars().args()
        data = (*args[5:8], precompute_funded_paths(*args), precompute_eval_outcomes(*args))
        for funded in (False, True):
            p = policy(start_funded=funded)
            self.assertEqual(run(data, 20, p).inactivity_closures, 0)
            r = run(data, 21, p)
            self.assertEqual((r.inactivity_closures, r.eval_fails), (1, int(not funded)))
        with self.assertRaises(ValueError):
            run(data, 1, policy(real_rt_fee=3.30))

    def test_252_session_batch_conservation(self):
        data = market(200., 0., -300., 125.)
        # Circular blocks, including wrapping from the last index back to zero.
        starts = np.random.default_rng(42).integers(4, size=(16, 12, 1))
        seqs = ((starts + np.arange(21)) % 4).reshape(16, 252)
        p = policy(n_slots=10, stagger=3, canary_gate=True, vps_monthly_usd=50.)
        batch = simulate_fleet_batch(seqs, *data, p)
        for result, seq in zip(batch, seqs):
            r = run(data, seq, p)
            self.assertConserved(r, 5000.)
            np.testing.assert_array_equal(result, r)


class DiagnosticTests(unittest.TestCase):
    def test_v9_two_sleeve_freeze_recovery_and_retirement(self):
        # Sessions 0 and 3 leave $700 and $300 room respectively. On day 1,
        # both $200 VORB and $160 short VBreak2 exceed the $140 ceiling.
        A = np.array([400., 400., 200., 400.])
        eo = np.array([0, 1, 3, 4, 5])
        E = np.array([[0, 944, 2], [1, 944, 2], [1, 1109, 3], [2, 944, 2],
                      [3, 944, 2]], dtype=float)
        P = np.array([[100, 945, -649.5], [100, 945, 10], [80, 1110, 10],
                      [60, 945, 100.5], [100, 945, -849.5]])
        r = diagnose_v9_stuck_accounts(A, eo, E, P, [[0, 1, 2], [3, 1, 2]])
        self.assertEqual((r["pct_any_vorb_blocked"], r["pct_any_both_blocked"]), (50., 50.))
        self.assertEqual(r["mean_sessions_vorb_blocked"], .5)
        self.assertEqual(r["pct_retired_below_stuck_room"], 50.)
        self.assertEqual(r["pct_recovered_after_vorb_block"], 100.)
        self.assertEqual(r["mean_kept_stuck_vs_nonstuck"], (0., 0.))
        idle = diagnose_v9_stuck_accounts(A, eo, E, P, [[0, 1, 1]], inactivity_sessions=3)
        self.assertEqual(idle["pct_inactivity_closed"], 100.)
        self.assertEqual(idle["pct_recovered_after_vorb_block"], 0.)

    def test_chronological_starts_and_five_ticket_completion(self):
        data = market(*([200.] * 101))
        result = diagnose_v9_stuck_accounts(*data[:4], [0, 1], horizon=100)
        self.assertEqual(result["pct_completed_5_payouts"], 100.)
        self.assertEqual(result["pct_any_vorb_blocked"], 0.)
        p = policy(start_funded=True, reserves_5=np.full(5, 2000.))
        self.assertEqual(result["mean_kept_stuck_vs_nonstuck"][1],
                         run(data, 100, p).total_net_payouts_settled)


class FundedPolicyHookTests(unittest.TestCase):
    def test_default_identity_and_validation(self):
        data = market(200., -60., 90.)
        seq = np.array([0, 2, 1, 2, 0, 1, 0, 0, 2, 0] * 10, dtype=np.int64)
        # Pinned 23-column reference outputs exercising eval passes, canary unlock, 5-slot stagger,
        # all 5 payouts, Law #3 pauses, P5 sibling closures, tax escrow, and VPS fees.
        pre_change_raw_72a31d8 = (
            3278.7690000000002, 5859.0, 0.0, 156.1, 200.0, 2224.131, 5278.769, 1793.9,
            0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 5.0, 0.0, 0.0, 0.0, 0.0, 0.0, 63.0,
        )
        pre_change_p1_72a31d8 = (
            2248.966999999998, 4795.2, 0.0, 780.5, 200.0, 1565.733, 7248.966999999998,
            4659.290999999998, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 5.0, 0.0, 5.0, 0.0, 10.0,
            4.0, 0.0, 0.0, 189.0,
        )
        raw_default = FleetPolicy()
        explicit_v9 = raw_default._replace(
            f_day_cap_p1=300.0, f_day_cap_repeat=300.0, f_risk1=0.075, f_risk2=0.10
        )
        r_raw = simulate_fleet_path(seq, *data, raw_default)
        r_exp = simulate_fleet_path(seq, *data, explicit_v9)
        self.assertEqual(tuple(r_raw), pre_change_raw_72a31d8)
        self.assertEqual(r_raw, r_exp)

        # Independently constructed Phase-1 incumbent (5 slots, [2000]*5 reserves, dual-book) matches too.
        p1_inc = FleetPolicy(
            n_slots=5, reserves_5=np.full(5, 2000.0), lucid_eval_fee=156.10,
            real_rt_fee=1.0, opening_wallet=5000.0, dual_book_payout_check=True,
        )
        p1_exp = p1_inc._replace(
            f_day_cap_p1=300.0, f_day_cap_repeat=300.0, f_risk1=0.075, f_risk2=0.10
        )
        r_p1 = simulate_fleet_path(seq, *data, p1_inc)
        self.assertEqual(tuple(r_p1), pre_change_p1_72a31d8)
        self.assertEqual(r_p1, simulate_fleet_path(seq, *data, p1_exp))

        # Invalid caps and risk fractions fail closed in _validate.
        for bad in (
            dict(f_day_cap_p1=-1.0),
            dict(f_day_cap_p1=np.nan),
            dict(f_day_cap_p1=np.inf),
            dict(f_day_cap_repeat=-0.01),
            dict(f_day_cap_repeat=np.nan),
            dict(f_risk1=0.0),
            dict(f_risk1=-0.05),
            dict(f_risk1=1.01),
            dict(f_risk1=np.nan),
            dict(f_risk2=0.0),
            dict(f_risk2=1.5),
            dict(f_risk2=np.inf),
        ):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    run(data, 1, policy(**bad))

    def test_second_trade_blocked_at_300_and_executed_under_higher_or_disabled_cap(self):
        # Single session with two eligible trades (VORB at 944, VBreak2 at 1109).
        # Trade 1 yields modeled +$358 (1 micro * ($360 - $2)), >= $300 and < $500.
        # Trade 2 yields confirmed +$99 (1 micro * ($100 - $1)).
        b = Bars(1, 400.)
        b.signal(0, 944, 2)
        b.bar(0, 945, high=10201.)
        b.signal(0, 1109, 3)
        b.bar(0, 1110, high=10100.)
        args = b.args()
        P = precompute_funded_paths(*args)
        P[:, 2] = [180.0, 50.0]  # gross $360 and $100 per micro
        data = (*args[5:8], P, None)

        r_300 = run(data, 1, policy(start_funded=True, f_day_cap_p1=300.0))
        r_500 = run(data, 1, policy(start_funded=True, f_day_cap_p1=500.0))
        r_off = run(data, 1, policy(start_funded=True, f_day_cap_p1=0.0))
        # At $300 cap: Trade 2 is suppressed -> 1 micro * ($360 - $1) = $359.
        self.assertAlmostEqual(r_300.retained_account_equity, 359.0)
        # At $500 cap or disabled (0.0): Trade 2 executes -> $359 + $99 = $458.
        self.assertAlmostEqual(r_500.retained_account_equity, 458.0)
        self.assertAlmostEqual(r_off.retained_account_equity, 458.0)

        # Even if Trade 1 earns modeled $698 (>= $500, growing room to $2,698), disabled cap (0.0) still executes Trade 2
        # (2 micros at VBreak2's 44.25-pt native stop -> 2 * $99 = +$198 -> $699 + $198 = $897).
        P[0, 2] = 350.0  # gross $700, modeled $698, confirmed $699
        self.assertAlmostEqual(run(data, 1, policy(start_funded=True, f_day_cap_p1=500.0)).retained_account_equity, 699.0)
        self.assertAlmostEqual(run(data, 1, policy(start_funded=True, f_day_cap_p1=0.0)).retained_account_equity, 897.0)

    def test_first_payout_transitions_cap_while_floor_lock_alone_does_not_and_consistency_holds(self):
        # Day 0: two trades. Trade 1 earns +$2,200 gross (+$2,199 confirmed, +$2,198 modeled) -> locks floor at +$100!
        #        Trade 2 earns +$100 gross (+$99 confirmed). Total day 0 = +$2,298 (best = $2,298).
        # Day 1: two trades. Trade 1 earns +$400 gross (+$399 confirmed, +$398 modeled). Trade 2 earns +$100 gross (+$99).
        #        With paid == 0 and floor ALREADY locked at +$100, f_day_cap_p1=0.0 still allows Trade 2 (+$498 total).
        #        With paid == 1, f_day_cap_repeat=300.0 blocks Trade 2 (+$399 total).
        b = Bars(2, 400.)
        for d in (0, 1):
            b.signal(d, 944, 2)
            b.bar(d, 945, high=10201.)
            b.signal(d, 1109, 3)
            b.bar(d, 1110, high=10100.)
        args = b.args()
        P = precompute_funded_paths(*args)
        # Native caps yield $200 VORB and $88.50 VBreak2 risk per micro; at room=$2000..$6000 with
        # f_risk1=f_risk2=0.001, _funded_size falls back to 1 micro via min-1 (since risk <= 0.20 * room), making PnL exact per trade!
        P[:, 2] = [1100.0, 50.0, 200.0, 50.0]
        data = (*args[5:8], P, None)
        p = policy(
            start_funded=True, settlement_lag=0, payout_downtime_sessions=0,
            qualifying_days_req=0, tax_rate=0.0,
            f_day_cap_p1=0.0, f_day_cap_repeat=300.0,
            f_risk1=0.001, f_risk2=0.001,
        )
        # After [0]: cash=$2,298, floor=+$100 (LOCKED!), paid=0.
        r1 = run(data, [0], p)
        self.assertEqual(r1.payout_count, 0)
        self.assertAlmostEqual(r1.retained_account_equity, 2298.0)
        # After [0, 1]: floor was ALREADY locked entering day 1, yet paid==0 so f_day_cap_p1=0.0 STILL executes Trade 2!
        # Cash = 2298 + 498 = 2796; best = 2298 > 0.40 * 2796 = 1118.4 -> 40% consistency STILL blocks payout!
        r2 = run(data, [0, 1], p)
        self.assertEqual(r2.payout_count, 0)
        self.assertAlmostEqual(r2.retained_account_equity, 2796.0)
        # Keep running Day 1 (+$498/day) until cycle >= 2298 / 0.40 = 5745:
        # 2298 + 6*498 = 5286 (still blocked: 2298 > 0.40*5286=2114.4)
        # 2298 + 7*498 = 5784 (passes 40%: 2298 <= 2313.6! Payout 1 approves $2,000 cap -> cash=3784, paid=1!)
        r_before_p1 = run(data, [0] + [1] * 6, p)
        self.assertEqual(r_before_p1.payout_count, 0)
        self.assertAlmostEqual(r_before_p1.retained_account_equity, 5286.0)
        r_at_p1 = run(data, [0] + [1] * 7, p)
        self.assertEqual(r_at_p1.payout_count, 1)
        self.assertAlmostEqual(r_at_p1.total_net_payouts_settled, 1800.0)
        self.assertAlmostEqual(r_at_p1.retained_account_equity, 3784.0)
        # Next session [1] with paid == 1 now switches to f_day_cap_repeat=300.0 -> blocks Trade 2 (+$399 only, NOT +$498)!
        # Note 3784 + 399 = 4183 -> cycle=399 < 500 -> no P2 yet.
        r_after_p1 = run(data, [0] + [1] * 8, p)
        self.assertEqual(r_after_p1.payout_count, 1)
        self.assertAlmostEqual(r_after_p1.retained_account_equity, 3784.0 + 399.0)

    def test_risk_scaling_preserves_room_retirement_and_parallel_identity(self):
        # Stop = 50 pts ($100 risk/micro); at initial room = $2,000, f_risk1=0.075 -> 1 micro, f_risk1=0.15 -> 3 micros.
        b = Bars(2, 200.)
        b.signal(0, 944, 2, 1, 200, 1200)
        b.bar(0, 945, high=10100.)
        b.signal(1, 944, 2, 1, 200, 1200)
        b.bar(1, 945, high=10100.)
        args = b.args()
        P = precompute_funded_paths(*args)
        P[:, 0] = [50.0, 50.0]
        P[:, 2] = [100.0, 100.0]  # gross $200/micro, confirmed $199/micro
        data = (*args[5:8], P, None)

        # Pre-lock: f_risk1 scales quantity (floor(0.075*2000/100)=1 micro -> $199 vs floor(0.15*2000/100)=3 micros -> $597).
        r_lo = run(data, [0], policy(start_funded=True, f_risk1=0.075))
        r_hi = run(data, [0], policy(start_funded=True, f_risk1=0.15))
        self.assertAlmostEqual(r_lo.retained_account_equity, 199.0)
        self.assertAlmostEqual(r_hi.retained_account_equity, 597.0)

        # Post-lock (floor >= $100) uses f_risk2 independently of paid count.
        # Day 0 earns +$2,500 on 1 micro (floor locks at $100, room = $2,400, paid=0).
        P_lock = P.copy()
        P_lock[0, 2] = 1250.5  # 1 micro -> +$2,500 confirmed (floor=$100, room=$2,400)
        P_lock[1, 2] = 50.5    # +$100 confirmed per micro
        data_lock = (*args[5:8], P_lock, None)
        # Entering day 1: cash=2500, floor=100, room=2400. Stop=$100/micro;
        # f_risk2=0.05 -> floor(120/100)=1 micro (+$100); f_risk2=0.10 -> floor(240/100)=2 micros (+$200).
        r_r2_lo = run(data_lock, [0, 1], policy(start_funded=True, reserves_5=np.full(5, 2000.), f_risk1=0.075, f_risk2=0.05))
        r_r2_hi = run(data_lock, [0, 1], policy(start_funded=True, reserves_5=np.full(5, 2000.), f_risk1=0.075, f_risk2=0.10))
        self.assertAlmostEqual(r_r2_lo.retained_account_equity, 2600.0)
        self.assertAlmostEqual(r_r2_hi.retained_account_equity, 2700.0)

        P_ret = P.copy()
        P_ret[0, 2] = -849.5  # 1 micro at f_risk1=0.075 loses -$1,700 -> room=$300 < $400 -> retires on day 1!
        data_ret = (*args[5:8], P_ret, None)
        r_ret = run(data_ret, [0, 1], policy(start_funded=True, f_risk1=0.075, f_risk2=0.25))
        self.assertEqual(r_ret.stuck_retirements, 1.0)

        # Exact scalar == parallel batch identity on a 2-trade multi-session path where custom caps & risks
        # materially diverge from unmodified v9 defaults.
        bm = Bars(2, 400.)
        for d in (0, 1):
            bm.signal(d, 944, 2)
            bm.bar(d, 945, high=10201.)
            bm.signal(d, 1109, 3)
            bm.bar(d, 1110, high=10100.)
        margs = bm.args()
        Pm = precompute_funded_paths(*margs)
        Pm[:, 2] = [180.0, 50.0, 120.0, 40.0]
        mdata = (*margs[5:8], Pm, None)
        seqs = np.array([[0, 1, 0, 1, 0, 0, 1], [1, 0, 0, 1, 1, 0, 0]], dtype=np.int64)
        p_base = policy(n_slots=5, start_funded=True)
        p_custom = p_base._replace(
            f_day_cap_p1=0.0, f_day_cap_repeat=300.0, f_risk1=0.15, f_risk2=0.05
        )
        batch_base = simulate_fleet_batch(seqs, *mdata, p_base)
        batch_custom = simulate_fleet_batch(seqs, *mdata, p_custom)
        self.assertFalse(np.array_equal(batch_base, batch_custom))
        for row, seq in zip(batch_custom, seqs):
            np.testing.assert_array_equal(row, simulate_fleet_path(seq, *mdata, p_custom))

    def test_decoupled_eval_incumbent_only_and_funded_generic_only_masks(self):
        # Day 0: generic event at 935 (sleeve code 5) overlapping VORB at 944 (code 2).
        # Day 1: VORB at 944 used for multi-day eval_step_day continuation replay.
        b = Bars(2, 200.)
        for d in (0, 1):
            for m in (935, 936, 937, 944, 945, 946, 1095, 1096):
                b.bar(d, m, 10000.)
        b.bar(0, 936, 10000., high=10010., low=9900.)  # generic stop-out before VORB
        b.bar(0, 945, 10000., high=10025., low=9995.)
        b.bar(0, 1096, 10012.)                          # day 0 VORB timed exit -> partial eval progress
        b.bar(1, 945, 10000., high=10200., low=9995.)  # day 1 VORB continuation passes eval

        E_inc = np.array([[0, 944, 2, 1, 400, 1200, 0], [1, 944, 2, 1, 400, 1200, 0]], dtype=np.float64)
        eo_inc = np.array([0, 1, 2], dtype=np.int64)
        fl_inc = np.ones(2, dtype=np.int8)

        E_comb = np.array([
            [0, 935, 5, 1, 40, 80, 1000],
            [0, 944, 2, 1, 400, 1200, 0],
            [1, 944, 2, 1, 400, 1200, 0],
        ], dtype=np.float64)
        eo_comb = np.array([0, 2, 3], dtype=np.int64)
        fl_comb = np.array([0, 1, 1], dtype=np.int8)

        z6 = np.zeros(6)
        s6 = np.zeros((2, 6))
        P_inc = precompute_generic_funded_paths(*b.bars, b.end, b.A, eo_inc, E_inc, fl_inc, z6, z6, z6, s6)
        ev_inc = precompute_generic_eval_outcomes(*b.bars, b.end, b.A, eo_inc, E_inc, fl_inc, z6, z6, z6, s6)

        # eval_incumbent_only=True masks generic row 0 -> ev.first AND multi-day eval_step_day match incumbent bit-for-bit!
        ev_dec = precompute_generic_eval_outcomes(
            *b.bars, b.end, b.A, eo_comb, E_comb, fl_comb, z6, z6, z6, s6, eval_incumbent_only=True
        )
        self.assertEqual(ev_dec.fills[0, 0], -1.0)
        np.testing.assert_array_equal(ev_dec.first, ev_inc.first)
        c0, f0, st0 = ev_inc.first[0]
        self.assertEqual(st0, 0.0)
        self.assertEqual(
            eval_step_day(1, c0, f0, b.A, eo_comb, E_comb, ev_dec),
            eval_step_day(1, c0, f0, b.A, eo_inc, E_inc, ev_inc),
        )

        # funded_generic_only=True masks incumbent rows 1 & 2 while keeping generic row 0 active and len(P) == len(E).
        P_gen_only = precompute_generic_funded_paths(
            *b.bars, b.end, b.A, eo_comb, E_comb, fl_comb, z6, z6, z6, s6, funded_generic_only=True
        )
        self.assertEqual(len(P_gen_only), len(E_comb))
        self.assertGreater(P_gen_only[0, 0], 0.0)
        self.assertEqual(P_gen_only[1, 0], 0.0)
        self.assertEqual(P_gen_only[2, 0], 0.0)
        self.assertGreater(P_inc[0, 0], 0.0)

    def test_generic_missing_cutoff_rolls_causally_within_hard_cap(self):
        from harness.instruments import load_instrument

        mnq = load_instrument("MNQ")
        for inst in (None, mnq):
            with self.subTest(whole_ticks=inst is not None):
                # Day 0: entry at 380, scheduled exit 390 missing (NaN), next finite bar 392 closes +6 pts -> rolls to 392.
                # Day 1: entry at 380, scheduled exit 390 missing, next finite bar 392 gaps through stop -> stop hit (why=1).
                # Day 2: entry at 380, scheduled exit 390 missing, overlapping event at 391 blocked by rolled exit at 392.
                # Day 3: entry at 380, scheduled exit == max_exit_m (1365) missing -> raises (no rollover past hard cap).
                # Day 4: entry at 380, scheduled exit 390 and all bars through session_end missing -> raises (no look-ahead).
                b = Bars(5, 200.)
                for d in range(5):
                    b.bar(d, 379, 10000.)
                    b.bar(d, 380, 10000.)
                b.bars[:, 0, 392] = (10004., 10008., 10003., 10006.)
                b.bars[:, 1, 392] = (9980., 9982., 9978., 9981.)
                b.bars[:, 2, 392] = (10002., 10004., 10001., 10003.)
                b.bars[:, 2, 393] = (10010., 10012., 10009., 10010.)
                b.bars[:, 4, 1380] = np.nan

                z2 = np.zeros(2)
                t_slip = np.array([0., 1.])
                s_slip = np.array([0., 2.])
                sh = np.zeros((3, 2))
                E_ok = np.array([
                    [0, 379, 1, 1, 40, 80, 390],
                    [1, 379, 1, 1, 40, 80, 390],
                    [2, 379, 1, 1, 40, 80, 390],
                    [2, 391, 1, 1, 40, 80, 393],
                ], dtype=np.float64)
                eo_ok = np.array([0, 1, 2, 4], dtype=np.int64)
                fl_ok = np.zeros(4, dtype=np.int8)
                P = precompute_generic_funded_paths(
                    *(arr[:3] for arr in b.bars), b.end[:3], b.A[:3], eo_ok, E_ok, fl_ok,
                    z2, t_slip, s_slip, sh, instrument=inst,
                )
                # Day 0: timed exit on bar 392 at 10006.0 - 0.25 = 10005.75 (+5.75 pts).
                np.testing.assert_allclose(P[0, [1, 2, 3, 5]], [392., 5.75, 3., 10005.75])
                # Day 1: gap-through stop on bar 392 at 9980.0 - 0.50 = 9979.5 (-20.5 pts, why=1).
                np.testing.assert_allclose(P[1, [1, 2, 3, 5]], [392., -20.5, 1., 9979.5])
                # Day 2: eval_step_day respects busy=392 so event at dec=391 (< 392) is skipped.
                ev_ok = precompute_generic_eval_outcomes(
                    *(arr[:3] for arr in b.bars), b.end[:3], b.A[:3], eo_ok, E_ok, fl_ok,
                    z2, t_slip, s_slip, sh, instrument=inst,
                )
                ev_single = precompute_generic_eval_outcomes(
                    *(arr[:3] for arr in b.bars), b.end[:3], b.A[:3], np.array([0, 1, 2, 3], dtype=np.int64),
                    E_ok[:3], fl_ok[:3], z2, t_slip, s_slip, sh, instrument=inst,
                )
                np.testing.assert_array_equal(ev_ok.first[2], ev_single.first[2])

                # Day 3: missing bar at max_exit_m=1365 raises (even if bar 1366 exists).
                b.bar(3, 1366, 10001.)
                with self.assertRaisesRegex(ValueError, "Missing exit bar"):
                    precompute_generic_funded_paths(
                        *(arr[3:4] for arr in b.bars), b.end[3:4], b.A[3:4],
                        np.array([0, 1], dtype=np.int64), np.array([[0, 379, 1, 1, 40, 80, 1365]], dtype=np.float64),
                        np.zeros(1, dtype=np.int8), z2, t_slip, s_slip, np.zeros((1, 2)),
                        max_exit_m=1365, instrument=inst,
                    )

                # News flatten hard cap: missing bar at news_flatten_m=390 raises (even though bar 392 exists on day 0).
                with self.assertRaisesRegex(ValueError, "Missing exit bar"):
                    precompute_generic_funded_paths(
                        *(arr[:1] for arr in b.bars), b.end[:1], b.A[:1],
                        np.array([0, 1], dtype=np.int64), np.array([[0, 379, 1, 1, 40, 80, 390]], dtype=np.float64),
                        np.zeros(1, dtype=np.int8), z2, t_slip, s_slip, np.zeros((1, 2)),
                        news_flatten_m=np.array([390], dtype=np.int64), instrument=inst,
                    )

                # Day 4: no finite bar anywhere in [cutoff, session_end] raises (refuses backward look-ahead).
                with self.assertRaisesRegex(ValueError, "Missing exit bar"):
                    precompute_generic_funded_paths(
                        *(arr[4:5] for arr in b.bars), b.end[4:5], b.A[4:5],
                        np.array([0, 1], dtype=np.int64), np.array([[0, 379, 1, 1, 40, 80, 390]], dtype=np.float64),
                        np.zeros(1, dtype=np.int8), z2, t_slip, s_slip, np.zeros((1, 2)),
                        instrument=inst,
                    )


if __name__ == "__main__":
    unittest.main()
