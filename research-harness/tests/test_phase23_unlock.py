"""Portable prop study checks on synthetic session grids."""
from dataclasses import asdict, replace
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from harness import data, fleet_sim as fleet, lucid_bridge, mffu_sim as sim, prop_bridge as prop, registry, stats
from harness.instruments import load_instrument
from test_tbbo import use_synthetic_archive


def grid(symbol, dates, adjusted=False):
    n = len(dates)
    base = np.full((n, 1381), 2567.7 if symbol == "MGC" else 18000.)
    days = np.asarray(dates, dtype="datetime64[D]").astype(np.int64)
    return data.BarGrid(days, dates, base, base + 1, base - 1, base.copy(), base.copy(),
                        np.full(n, 61), np.full(n, 1380), np.zeros(n, bool), symbol=symbol,
                        price_adjustment="back_adjusted" if adjusted else "unadjusted")


def strategy(grid, instrument, params):
    return np.asarray([(d, 970, 1, 1, params["stop"], 80, 1365) for d in range(len(grid.days))
                       if np.isfinite(grid.C[d, 970])], dtype=np.int64).reshape(-1, 7)


ARMS = {"near": {"stop": 40}, "far": {"stop": 60}}
CAPS = dict(delta_min=500., max_ruin_prob=.05, max_outlay=5000.)


class PropStudies(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        use_synthetic_archive(self, self.root)
        self.dates = [str(d.date()) for year in (2023, 2025) for d in pd.bdate_range(f"{year}-05-19", periods=12)]

    def run_case(self, firm, symbol, fn=strategy, **options):
        phase = "phase2" if symbol == "MNQ" else "phase3"
        feeds = dict(mnq_grid=grid("MNQ", self.dates[1:])) if phase == "phase3" else {}
        if symbol != "MGC":
            feeds["secondary_grid"] = grid(symbol, self.dates if symbol == "MNQ" else self.dates[12:], symbol == "MNQ")
        name = f"{firm}_{symbol}"
        return prop.run_prop_study(
            name, grid(symbol, self.dates, symbol != "MNQ"), fn, ARMS, list(ARMS),
            phase=phase, firm=firm, symbol=symbol, study_s=4, B=4, blocks=(2, 4), horizon=21,
            ledger_path=self.root / f"{name}.jsonl", report_out=self.root / f"{name}.md",
            allow_small_b_synthetic=True, git_sha="b" * 40, warmup_sessions=1, **CAPS, **feeds, **options)

    def test_fleets_costs_and_reports(self):
        for symbol in ("MNQ", "MES", "MGC"):
            for firm in ("boxcar", "combined" if symbol == "MNQ" else "lucid", "mffu"):
                with self.subTest(symbol=symbol, firm=firm):
                    result = self.run_case(firm, symbol)
                    name = f"{firm}_{symbol}"
                    report = (self.root / f"{name}.md").read_text()
                    self.assertIn(result["ledger_head"], report)
                    self.assertEqual(result["ledger_head"], stats.TrialLedger(self.root / f"{name}.jsonl").verify_chain())
                    self.assertEqual(result["verdict"], "KEEP")
                    self.assertFalse(result["actionable_change"])
                    econ = result["design"]["economics"]
                    sc = result["design"]["cost_scenarios"]
                    self.assertEqual(econ["n_slots"], {"boxcar": 5, "combined": 10, "lucid": 5, "mffu": 3}[firm])
                    base = {"MNQ": 1., "MES": 1.88, "MGC": 2.58}[symbol]
                    self.assertEqual(sc["base"]["rt_fee"], max(base, 1.9 if firm == "mffu" else 1.))
                    self.assertEqual(sc["stress_fee"]["rt_fee"], 4.50 if symbol == "MGC" else 3.30)
                    self.assertEqual(sc["track2_1x"]["slip_ticks"], 1 if symbol == "MES" else 2)
                    self.assertEqual(sc["track2_2x"]["slip_ticks"], 2 * sc["track2_1x"]["slip_ticks"])
                    self.assertEqual("measured_1" in sc, symbol == "MNQ")
                    self.assertEqual({r["scenario"] for r in result["rows"]}, set(sc))
                    if firm == "mffu":
                        self.assertEqual(sc["base"]["eval_fee"], 165.)
                        self.assertIn("2026-12-23", econ["eval_fee_provenance"])
                        self.assertIn("PROVISIONAL_INCOMPLETE_NEWS", result["restrictions"])
                    elif firm == "boxcar":
                        self.assertEqual(econ["lucid_eval_fee"], 145.)
                        self.assertEqual(sc["promo_145"]["eval_fee"], 145.)
                        self.assertNotIn("list_223", sc)
                    else:
                        self.assertEqual([sc[s]["eval_fee"] for s in ("base", "promo_127", "list_223")], [156.10, 127., 223.])
                        if firm == "combined":
                            self.assertEqual(sc["list_223"]["boxcar_eval_fee"], 145.)
                    if symbol == "MNQ":
                        self.assertTrue(all("delta_vs_inc" in row for row in result["rows"] if row["arm"] in ARMS))
                    else:
                        self.assertEqual(result["mnq_diagnostics"]["near"]["aligned_sessions"], 22)
                        self.assertTrue(all("delta_vs_inc" not in row for row in result["rows"]))
                    if symbol == "MES":
                        self.assertEqual(result["evidence_coverage"], "PROVISIONAL_PARTIAL_CONFIRMATION")
                        counts = result["session_counts"]["confirmation"]
                        self.assertEqual(counts["era_2020_2023"]["aligned_sessions"], 0)
                        self.assertEqual(counts["era_2024_2026"]["first"], "2025-05-21")
                        self.assertEqual(counts["era_2024_2026"]["aligned_sessions"], 10)
                        self.assertEqual(result["session_counts"]["secondary"]["scored"],
                                         {era: row["aligned_sessions"] for era, row in counts.items()})
                        paired = [r for r in result["rows"] if r["series"] != "primary"]
                        self.assertEqual({r["series"] for r in paired}, {"primary_overlap", "secondary"})
                        self.assertEqual({r["era"] for r in paired}, {"era_2024_2026"})
                    if symbol == "MGC":
                        self.assertEqual(result["evidence_coverage"], "PROVISIONAL_SINGLE_FEED")
        self.assertTrue(prop.resolve_economics("lucid", "MNQ")["fee_verified"])

    def test_incumbent_joins_only_the_zero_adjustment(self):
        with patch.object(stats, "romano_wolf_max_t", wraps=stats.romano_wolf_max_t) as adjust:
            result = self.run_case("boxcar", "MNQ")
        widths = [call.args[0].shape[1] for call in adjust.call_args_list]
        self.assertEqual(widths, [len(ARMS), len(ARMS) + 1] * (len(widths) // 2))
        incumbent = next(r for r in result["rows"] if r["arm"] == "incumbent_v9")
        self.assertIn("p_adj_vs_zero", incumbent)
        self.assertNotIn("p_adj_vs_inc", incumbent)
        self.assertEqual(result["verdicts"].keys(), ARMS.keys())
        self.assertIn(result["lead"], ARMS)

    def test_gold_half_edge_uses_prior_whole_ticks(self):
        from harness.instruments import to_ticks

        g = grid("MGC", self.dates[:3], True)
        spec = load_instrument("MGC")
        yard = np.full(3, 400.)
        events = np.array([(d, 970, 1, 1, 100, 0, 971) for d in range(3)])
        tape = lucid_bridge.build_phase1_tape(g, yard, events, mode="standalone")
        for gains in ([43, 43], [42, 44]):
            with self.subTest(gains=gains):
                g.H[:2, 971] = g.C[:2, 971] = g.O[:2, 971] + np.array(gains) * spec.tick_size
                g.L[2, 971] = g.O[2, 971] - 80 * spec.tick_size
                g.H[2, 971] = g.C[2, 971] = g.O[2, 971] + 30 * spec.tick_size
                p_base, ev_base, _ = lucid_bridge.price_phase1_tape(
                    g, yard, *tape, lucid_bridge.SCENARIOS["base"], instrument=spec, warmup_end_date=g.dates[2])
                paths, ev, _ = lucid_bridge.price_phase1_tape(
                    g, yard, *tape, lucid_bridge.SCENARIOS["half_edge"], instrument=spec, warmup_end_date=g.dates[2])
                expected = (25677 + 22) * spec.tick_size
                self.assertEqual(ev.fills.shape, (3, 2))
                self.assertEqual(ev.anchor_px.shape, (3,))
                self.assertEqual(paths[2, 4], expected)
                self.assertEqual(ev.fills[2, 1], expected)
                self.assertEqual(ev.anchor_px[2], 25677 * spec.tick_size)
                # 80-tick dip survives the unshifted 100-tick stop (moved stop at -78 ticks would stop out).
                np.testing.assert_array_equal(paths[2, [0, 1, 3, 5]], p_base[2, [0, 1, 3, 5]])
                self.assertEqual(to_ticks(paths[2, 2], spec.tick_size), to_ticks(p_base[2, 2], spec.tick_size) - 22)
                st_base, _ = sim._eval_day(2, yard, tape[0], tape[1], ev_base, sim._NEW)
                st_half, _ = sim._eval_day(2, yard, tape[0], tape[1], ev, sim._NEW)
                # 5 contracts * 22 ticks * $1/tick = $110 exact deduction on MFFU evaluation replay.
                self.assertAlmostEqual(st_half.confirmed_profit, st_base.confirmed_profit - 110.0)

    def test_half_edge_execution(self):
        from harness.instruments import to_ticks

        mnq = load_instrument("MNQ")
        tick = mnq.tick_size
        # Include 2026-01-28 (FOMC 1200) so MFFU funded news blackout diverges causally from MFFU evaluation.
        dates = [str(d.date()) for d in pd.bdate_range("2023-05-19", periods=12)] + [
            str(d.date()) for d in pd.bdate_range("2026-01-19", periods=12)
        ]
        self.assertIn("2026-01-28", dates)
        fomc_d = dates.index("2026-01-28")

        def dip_grid(adjusted=False):
            g = grid("MNQ", dates, adjusted=adjusted)
            g.L[:, 1190] = g.O[:, 1190] - 60 * tick
            g.H[:, 1190] = g.C[:, 1190] = g.O[:, 1190] + 80 * tick
            g.O[:, 1191:1206] = g.H[:, 1191:1206] = g.L[:, 1191:1206] = g.C[:, 1191:1206] = g.C[:, 1190:1191]
            # Move FOMC day after minute 1195 so funded blackout (+80t) and eval (+160t) produce distinct causal shifts.
            g.O[fomc_d, 1196:1206] = g.H[fomc_d, 1196:1206] = g.L[fomc_d, 1196:1206] = g.C[fomc_d, 1196:1206] = (
                g.O[fomc_d, 1190] + 160 * tick
            )
            return g

        def dip_strat(g, instrument, params):
            return np.asarray([(d, 1189, 1, 1, params["stop"], 0, 1205) for d in range(len(g.days))
                               if np.isfinite(g.C[d, 1189])], dtype=np.int64).reshape(-1, 7)

        arms = {"s100": {"stop": 100}, "s120": {"stop": 120}}
        for firm in ("boxcar", "mffu"):
            with self.subTest(firm=firm):
                lpath = self.root / f"he_{firm}.jsonl"
                rpath = self.root / f"he_{firm}.md"
                res = prop.run_prop_study(
                    f"he_{firm}_mnq", dip_grid(False), dip_strat, arms, list(arms),
                    phase="phase2", firm=firm, symbol="MNQ", study_s=4, B=4, blocks=(2, 4), horizon=21,
                    secondary_grid=dip_grid(True), ledger_path=lpath, report_out=rpath,
                    allow_small_b_synthetic=True, git_sha="b" * 40, warmup_sessions=1, **CAPS,
                )
                self.assertEqual(res["ledger_head"], stats.TrialLedger(lpath).verify_chain())
                rows = [r for r in lpath.read_text().splitlines() if r.strip()]
                self.assertEqual(sum('"PRE_REGISTERED"' in r for r in rows), sum('"COMPLETED"' in r for r in rows))
                he_rows = [r for r in res["rows"] if r["series"] == "primary" and r["scenario"] == "half_edge" and r["arm"] == "s100"]
                self.assertEqual(len(he_rows), 2)

        # Direct MFFU verification: FOMC blackout flattens funded at 1195 while eval survives -60-tick dip under half_edge.
        g = dip_grid(False)
        yard = np.full(len(dates), 400.)
        E = dip_strat(g, mnq, {"stop": 100})
        tape = lucid_bridge.build_phase1_tape(g, yard, E, mode="standalone")
        eo, E_t = tape[0], tape[1]
        limits = sim.news_flatten_m(dates, E_t, g.O)
        self.assertEqual(limits[fomc_d], 1195)
        sc_base = {**lucid_bridge.SCENARIOS["base"], "rt_fee": 1.90}
        sc_half = {**lucid_bridge.SCENARIOS["half_edge"], "rt_fee": 1.90}
        p_b, ev_b, _ = lucid_bridge.price_phase1_tape(
            g, yard, *tape, sc_base, instrument=mnq, max_micros=30, max_exit_m=1325,
            news_flatten_m=limits, warmup_end_date=dates[1])
        p_h, ev_h, _ = lucid_bridge.price_phase1_tape(
            g, yard, *tape, sc_half, instrument=mnq, max_micros=30, max_exit_m=1325,
            news_flatten_m=limits, warmup_end_date=dates[1])
        self.assertEqual((int(p_h[fomc_d, 1]), int(ev_h.cutoff_m[fomc_d])), (1195, 1205))
        np.testing.assert_array_equal(p_h[1:, [0, 1, 3, 5]], p_b[1:, [0, 1, 3, 5]])
        self.assertTrue(all(to_ticks(p_h[d, 2], tick) == to_ticks(p_b[d, 2], tick) - 40 for d in range(1, len(dates))))
        # Next session reflects distinct causal histories: funded shift stays 40 ticks while eval shift rises to 42 ticks.
        self.assertEqual(to_ticks(p_h[fomc_d + 1, 4] - p_b[fomc_d + 1, 4], tick), 40)
        self.assertEqual(to_ticks(ev_h.fills[fomc_d + 1, 1] - ev_h.anchor_px[fomc_d + 1], tick), 42)
        st_b_next, _ = sim._eval_day(fomc_d + 1, yard, eo, E_t, ev_b, sim._NEW)
        st_h_next, _ = sim._eval_day(fomc_d + 1, yard, eo, E_t, ev_h, sim._NEW)
        self.assertAlmostEqual(st_h_next.confirmed_profit, st_b_next.confirmed_profit - 210.0)
        # Under half_edge (h=40t), 10-micro MFFU eval survives -60-tick dip and earns +$181/day (base +$381/day).
        st_b, _ = sim._eval_day(1, yard, eo, E_t, ev_b, sim._NEW)
        st_h, _ = sim._eval_day(1, yard, eo, E_t, ev_h, sim._NEW)
        self.assertAlmostEqual(st_b.confirmed_profit, 381.0)
        self.assertAlmostEqual(st_h.confirmed_profit, 181.0)
        batch_no_fail = sim.simulate_mffu_batch(np.full((1, 10), 1, dtype=np.int64), yard, eo, E_t, p_h, ev_h, sim.MffuPolicy())
        self.assertEqual(fleet.FleetResult(*batch_no_fail[0]).eval_fails, 0.0)
        # Observable simulate_mffu_batch pass where old moved stop (-94t) stops out on a -96t dip while unshifted (-100t) passes.
        g_pass = grid("MNQ", dates[:2], adjusted=False)
        g_pass.H[0, 1190] = g_pass.C[0, 1190] = g_pass.O[0, 1190] + 12 * tick
        g_pass.L[1, 1190] = g_pass.O[1, 1190] - 96 * tick
        g_pass.H[1, 1190] = g_pass.C[1, 1190] = g_pass.O[1, 1190] + 180 * tick
        g_pass.O[:, 1191:1206] = g_pass.H[:, 1191:1206] = g_pass.L[:, 1191:1206] = g_pass.C[:, 1191:1206] = g_pass.C[:, 1190:1191]
        y_pass = np.full(2, 400.)
        E_pass = dip_strat(g_pass, mnq, {"stop": 100})
        t_pass = lucid_bridge.build_phase1_tape(g_pass, y_pass, E_pass, mode="standalone")
        p_pass, ev_pass, _ = lucid_bridge.price_phase1_tape(
            g_pass, y_pass, *t_pass, sc_half, instrument=mnq, max_micros=30, max_exit_m=1325, warmup_end_date=dates[1])
        batch_pass = sim.simulate_mffu_batch(
            np.full((1, 5), 1, dtype=np.int64), y_pass, t_pass[0], t_pass[1], p_pass, ev_pass, sim.MffuPolicy())
        res_pass = fleet.FleetResult(*batch_pass[0])
        self.assertEqual((res_pass.eval_passes, res_pass.eval_fails), (3.0, 0.0))

        # Stateful Boxcar evaluation: 40 micros * (+80 - 40 = +40t -> $19/micro = $760/day) reaches $2,280 on day 3;
        # day-4 dynamic target moves to 42 + 40 = 82 ticks > 80 high, so it holds to timed exit (+$760 -> $3,040 pass).
        sc_box = lucid_bridge.SCENARIOS["half_edge"]
        p_box, ev_box, _ = lucid_bridge.price_phase1_tape(
            g, yard, *tape, sc_box, instrument=mnq, max_micros=40, max_exit_m=1365, warmup_end_date=dates[1])
        c, f, status = 0.0, -2000.0, 0
        for _ in range(3):
            c, f, status = fleet.eval_step_day(1, c, f, yard, eo, E_t, ev_box)
        self.assertEqual((c, f, status), (2280.0, 100.0, 0))
        c4, f4, status4 = fleet.eval_step_day(1, c, f, yard, eo, E_t, ev_box)
        self.assertEqual((c4, f4, status4), (3040.0, 100.0, 1))
        box_pol = fleet.FleetPolicy(n_slots=1, reserves_5=np.zeros(5), canary_gate=False, stagger=0,
                                    lucid_eval_fee=145., vps_monthly_usd=0.)
        box_res = fleet.simulate_fleet_path(np.full(24, 1, dtype=np.int64), yard, eo, E_t, p_box, ev_box, box_pol,
                                            instrument=mnq, max_micros=40)
        self.assertEqual((box_res.eval_passes, box_res.inactivity_closures, box_res.eval_fails), (1.0, 0.0, 0.0))

        # MyFundedFutures 250-tick-stop / 25-tick-shift ($50 haircut > $35 cushion) passes without stalling when
        # bars penetrate the shifted dynamic ceiling; finite native target still clamps at unshifted anchor + nt.
        g_m1 = grid("MNQ", dates[:2], adjusted=False)
        g_m1.H[0, 1190] = g_m1.C[0, 1190] = g_m1.O[0, 1190] + 50 * tick
        g_m1.H[1, 1190] = g_m1.C[1, 1190] = g_m1.O[1, 1190] + 429 * tick
        g_m1.O[:, 1191:1206] = g_m1.H[:, 1191:1206] = g_m1.L[:, 1191:1206] = g_m1.C[:, 1191:1206] = g_m1.C[:, 1190:1191]
        E_m1 = dip_strat(g_m1, mnq, {"stop": 250})
        t_m1 = lucid_bridge.build_phase1_tape(g_m1, y_pass, E_m1, mode="standalone")
        p_m1, ev_m1, _ = lucid_bridge.price_phase1_tape(
            g_m1, y_pass, *t_m1, sc_half, instrument=mnq, max_micros=30, max_exit_m=1325, warmup_end_date=dates[1])
        st_m1 = sim._NEW
        for day_i in range(4):
            st_m1, m1_status = sim._eval_day(1, y_pass, t_m1[0], t_m1[1], ev_m1, st_m1)
            if day_i == 2:
                self.assertAlmostEqual(st_m1.confirmed_profit, 2401.20)
        self.assertAlmostEqual(st_m1.confirmed_profit, 3035.60)
        self.assertEqual(m1_status, 1)
        m1_res = fleet.FleetResult(*sim.simulate_mffu_batch(
            np.full((1, 5), 1, dtype=np.int64), y_pass, t_m1[0], t_m1[1], p_m1, ev_m1, sim.MffuPolicy())[0])
        self.assertEqual((m1_res.eval_passes, m1_res.eval_fails), (3.0, 0.0))

        # Fresh-day $875 daily-cap penetration boundary (tg=442, shifted 467): touch 467 misses, 468 fills at $876.40,
        # 4-day sequence (n=4,4,4,5) reaches $3,037.20 (best_day $876.40 -> 28.86% <= 30%), and native nt=442 clamps.
        g_m2 = grid("MNQ", dates[:2], adjusted=False)
        g_m2.H[0, 1190] = g_m2.C[0, 1190] = g_m2.O[0, 1190] + 50 * tick
        g_m2.H[1, 1190] = g_m2.O[1, 1190] + 467 * tick
        g_m2.C[1, 1190] = g_m2.O[1, 1190] + 100 * tick
        g_m2.O[:, 1191:1206] = g_m2.H[:, 1191:1206] = g_m2.L[:, 1191:1206] = g_m2.C[:, 1191:1206] = g_m2.C[:, 1190:1191]
        E_m2 = dip_strat(g_m2, mnq, {"stop": 250})
        t_m2 = lucid_bridge.build_phase1_tape(g_m2, y_pass, E_m2, mode="standalone")
        _, ev_touch, _ = lucid_bridge.price_phase1_tape(
            g_m2, y_pass, *t_m2, sc_half, instrument=mnq, max_micros=30, max_exit_m=1325, warmup_end_date=dates[1])
        st_touch, _ = sim._eval_day(1, y_pass, t_m2[0], t_m2[1], ev_touch, sim._NEW)
        self.assertAlmostEqual(st_touch.confirmed_profit, 142.40)

        g_m2.H[1, 1190] = g_m2.O[1, 1190] + 468 * tick
        p_m2, ev_m2, _ = lucid_bridge.price_phase1_tape(
            g_m2, y_pass, *t_m2, sc_half, instrument=mnq, max_micros=30, max_exit_m=1325, warmup_end_date=dates[1])
        st_m2, m2_cash = sim._NEW, []
        for _ in range(4):
            st_m2, m2_status = sim._eval_day(1, y_pass, t_m2[0], t_m2[1], ev_m2, st_m2)
            m2_cash.append(round(st_m2.confirmed_profit, 2))
        self.assertEqual(m2_cash, [876.40, 1752.80, 2629.20, 3037.20])
        self.assertAlmostEqual(st_m2.best_day, 876.40)
        self.assertAlmostEqual(st_m2.best_day / st_m2.confirmed_profit, 876.40 / 3037.20)
        self.assertEqual(m2_status, 1)
        m2_res = fleet.FleetResult(*sim.simulate_mffu_batch(
            np.full((1, 5), 1, dtype=np.int64), y_pass, t_m2[0], t_m2[1], p_m2, ev_m2, sim.MffuPolicy())[0])
        self.assertEqual((m2_res.eval_passes, m2_res.eval_fails), (3.0, 0.0))

        E_m2_cap = E_m2.copy()
        E_m2_cap[:, 5] = 442.0
        t_m2_cap = lucid_bridge.build_phase1_tape(g_m2, y_pass, E_m2_cap, mode="standalone")
        _, ev_m2_cap, _ = lucid_bridge.price_phase1_tape(
            g_m2, y_pass, *t_m2_cap, sc_half, instrument=mnq, max_micros=30, max_exit_m=1325, warmup_end_date=dates[1])
        st_cap, _ = sim._eval_day(1, y_pass, t_m2_cap[0], t_m2_cap[1], ev_m2_cap, sim._NEW)
        self.assertAlmostEqual(st_cap.confirmed_profit, 826.40)

    def test_coverage_does_not_rewrite_verdict(self):
        for symbol, news, transfer in (("MGC", None, False), ("MES", None, False),
                                       ("MNQ", "INCOMPLETE_HISTORICAL_NEWS", False), ("MNQ", None, True)):
            design = dict(symbol=symbol, exploratory_transfer=transfer)
            self.assertFalse(prop._coverage(design, news, stats.CHANGE, False)["actionable_change"])
        with patch.object(lucid_bridge, "_study_verdicts", return_value=("near", {a: ("CHANGE", []) for a in ARMS})):
            result = self.run_case("boxcar", "MGC")
            self.assertEqual(result["verdict"], "CHANGE")
            self.assertFalse(result["actionable_change"])

    def test_screen_exits_calendar_and_holdout(self):
        g = grid("MGC", self.dates, True)
        for i, m in enumerate((1, 1380, 1325, 950)):
            g.C[i, m] = np.nan
        screened = prop.screen_sessions(g, max_exit_m=1325, required_minutes=(950,))
        self.assertEqual(screened.dates, self.dates[4:])
        self.assertEqual(screened.price_adjustment, "back_adjusted")
        with self.assertRaises(data.QuarantineError):
            prop.screen_sessions(replace(g, dates=["2026-08-01"]), max_exit_m=1325)

    def test_secondary_peek_and_price_levels(self):
        def peek(g, spec, p):
            events = strategy(g, spec, p)
            if g.price_adjustment == "unadjusted":
                events[:, 3] = np.where(np.isfinite(g.O[events[:, 0], 971]), 1, -1)
            return events

        with patch.object(lucid_bridge, "verify_causality_suite", wraps=lucid_bridge.verify_causality_suite) as check:
            with self.assertRaises(AssertionError):
                self.run_case("lucid", "MES", peek)
            self.assertEqual(check.call_count, 3)
        with self.assertRaisesRegex(ValueError, "relative_half_edge"):
            self.run_case("lucid", "MGC", relative_half_edge=True)

        def price_level(g, spec, p):
            events = strategy(g, spec, p)
            events[:, 3] = np.where(g.O[events[:, 0], 970] > 3000, 1, -1)
            return events

        with self.assertRaisesRegex(ValueError, "absolute price"):
            self.run_case("lucid", "MGC", price_level)

        def round_numbers(g, spec, p):
            events = strategy(g, spec, p)
            return events[g.O[events[:, 0], 970] % 100 == 0]

        with self.assertRaisesRegex(ValueError, "absolute price"):
            self.run_case("lucid", "MES", round_numbers)
        self.assertFalse(list(self.root.glob("*.jsonl")))

    def test_registered_controls(self):
        def mutate(g, spec, p):
            p["stop"] = 50
            return strategy(g, spec, p)

        with self.assertRaisesRegex(ValueError, "registered parameters"):
            self.run_case("lucid", "MGC", mutate)
        self.assertFalse(list(self.root.glob("*.jsonl")))
        kw = dict(phase="phase3", firm="lucid", symbol="MES", mechanism_key="test", **CAPS)
        arms = {str(i): dict(x=i // 2, y=i % 2) for i in range(4)}
        layout = [["0", "1"], ["2", "3"]]
        design = prop.build_prop_reservation_payload(arms, layout, eras={e: list(pair)
                                                     for e, pair in prop.INDEX_ERAS.items()}, **kw)
        self.assertEqual(design["era_bounds"], prop.INDEX_ERAS)
        with self.assertRaisesRegex(ValueError, "one free parameter"):
            prop.build_prop_reservation_payload(arms, layout, arm_policies={"0": {"f_risk1": .18}}, **kw)
        for stops in ((1, 1), (1, 3, 2)):
            vals = {str(i): {"stop": stop} for i, stop in enumerate(stops)}
            with self.assertRaises(ValueError):
                prop.build_prop_reservation_payload(vals, list(vals), **kw)

    def test_mirrored_cap_is_one_parameter(self):
        kw = dict(phase="phase2", firm="boxcar", symbol="MNQ", mechanism_key="cap", **CAPS)
        grid = {str(v): {"f_day_cap_p1": v} for v in (600, 900, 1200, 0)}
        design = prop.build_prop_reservation_payload(grid, list(grid), "composite", arm_policies=grid, **kw)
        self.assertEqual(design["arms"]["grid_layout"], ["600", "900", "1200", "0"])
        changed = {**grid, "900": {"f_day_cap_p1": 950}}
        with self.assertRaisesRegex(ValueError, "one free parameter"):
            prop.build_prop_reservation_payload(grid, list(grid), "composite", arm_policies=changed, **kw)

    def test_disabled_target_is_unbounded(self):
        kw = dict(phase="phase3", firm="lucid", symbol="MES", mechanism_key="targets", **CAPS)
        grid = {str(v): {"target_ticks": v} for v in (20, 40, 0)}
        prop.build_prop_reservation_payload(grid, list(grid), **kw)
        with self.assertRaisesRegex(ValueError, "monotonic"):
            prop.build_prop_reservation_payload(grid, ["0", "20", "40"], **kw)

    def test_nonoverlapping_trades_and_date_alignment(self):
        g = grid("MES", self.dates)
        events = np.array([[0, 10], [0, 11], [0, 20], [2, 20]])
        paths = np.array([[1, 20, 2], [1, 15, 100], [1, 21, -1], [1, 22, -1]])
        daily = prop._daily_net(g, [0, 1, 2], events, paths, 1.)
        a, b, c, extra = self.dates[:4]
        self.assertEqual(daily, {a: 3., b: None, c: -6.})
        diag = prop.diversification(daily, {extra: 1., c: 6., a: -3., b: None})
        self.assertEqual(diag["aligned_sessions"], 3)
        self.assertEqual(diag["overlap_rate"], 1.)
        self.assertEqual(diag["jaccard"], 1.)
        self.assertAlmostEqual(diag["daily_net_corr"], -1.)
        self.assertEqual(diag["cond_pnl_on_mnq_losing_days"], 3.)
        empty = prop.diversification({a: None}, {a: None})
        for key in ("daily_net_corr", "overlap_rate", "jaccard", "cond_pnl_on_mnq_losing_days"):
            self.assertIsNone(empty[key])

    def test_binding_before_loading_or_scoring(self):
        kw = dict(phase="phase3", firm="lucid", symbol="MES", mechanism_key="testing", B=2000,
                  seed=42, warmup_sessions=1, **CAPS)
        payload = prop.build_prop_reservation_payload(ARMS, list(ARMS), **kw)
        with patch.dict(os.environ, HARNESS_STATE=str(self.root)):
            reg = registry.Phase1Registry(phase="phase3")
            row = reg.reserve("testing", payload, pack_id="example", dataset_hashes={"bars": "a" * 64},
                              code_version="b" * 40, **CAPS)
            with patch.dict(os.environ, HARNESS_PHASE="phase3", HARNESS_STUDY_S=str(row["study_s"]),
                            HARNESS_RESERVATION_ID=row["reservation_id"]):
                for field, value in (("B", 2100), ("seed", 21), ("warmup_sessions", 2),
                                     ("firm", "boxcar"), ("outlay_budget", 1.), ("bootstrap_stride", 200)):
                    with self.subTest(field=field), self.assertRaisesRegex(ValueError, "params_hash"):
                        prop.run_prop_study("bind", None, strategy, ARMS, list(ARMS), study_s=row["study_s"],
                                            ledger_path=self.root / "unused", git_sha="b" * 40, **{**kw, field: value})
        self.assertFalse((self.root / "unused").exists())


def _tape(rows, *, days=1, fee=2., symbol="MNQ", dates=None, incumbent=False):
    """Rows specify day, decision, sleeve, stop ticks, and bar-close gain ticks."""
    inst = load_instrument(symbol)
    bars = np.full((4, days, 1381), 2000.)
    events = []
    for d, m, sleeve, stop, gain in rows:
        exit_m = (0 if incumbent else 1325) if dates else m + 1
        events.append((d, m, sleeve, 1, stop, 0, exit_m))
        bars[1 if gain >= 0 else 2, d, m + 1] += gain * inst.tick_size
        bars[3, d, m + 1] += gain * inst.tick_size
    E = np.asarray(events, dtype=np.float64).reshape(-1, 7)
    eo = np.searchsorted(E[:, 0], np.arange(days + 1))
    A = np.full(days, 400.)
    flags = np.full(len(E), int(incumbent), np.int8)
    slip = np.zeros(5)
    args = (*bars, np.full(days, 1380), A, eo, E, flags, slip, slip, slip, np.zeros((days, 5)))
    limits = sim.news_flatten_m(dates, E, bars[0]) if dates else None
    kw = dict(max_exit_m=1325, instrument=inst, max_micros=30)
    P = fleet.precompute_generic_funded_paths(*args, news_flatten_m=limits, **kw)
    ev = fleet.precompute_generic_eval_outcomes(*args, real_rt_fee=fee, **kw)
    return A, eo, E, P, ev


def _evaluate(rows, state=sim._NEW, **kw):
    A, eo, E, _, ev = _tape(rows, **kw)
    return sim._eval_day(0, A, eo, E, ev, state)


class MffuEvaluation(unittest.TestCase):
    @staticmethod
    def size(stop, x=0., floor=-2000., today=0., held=2.):
        return sim._eval_size(stop, 0, x, floor, today, .5, 2., held, 30)

    def test_risk_exception_and_dead_room_fit(self):
        self.assertEqual(self.size(1)[0], 0)
        self.assertEqual(self.size(2)[0], 30)
        self.assertEqual(self.size(200)[0], 5)
        self.assertEqual(self.size(1400)[0], 1)   # $700 = 35% of $2,000
        self.assertEqual(self.size(1401)[0], 0)
        self.assertEqual(self.size(6, -1930.)[0], 2)  # ($70 - $60) / ($3 + $2)
        self.assertEqual(self.size(6, -1930., held=3.30)[0], 1)
        self.assertEqual(self.size(6, -1936.)[0], 0)

    def test_cap_applies_only_if_remaining_day_strictly_smaller(self):
        self.assertEqual(self.size(20, 2950., 100.), (30, 10))  # $85 left
        self.assertEqual(self.size(100, 2805., 100., 645.), (13, 40))  # both $230
        self.assertEqual(self.size(100, today=645.), (7, 70))
        self.assertEqual(self.size(100, today=650.), (0, 0))
        self.assertEqual(self.size(20, 3035., 100.), (1, 54))  # $25 + $2

    def test_sleeve_submissions_daily_net_and_two_books(self):
        state, status = _evaluate([(0, 100, 1, 200, 120), (0, 110, 1, 200, 100),
                                   (0, 120, 2, 200, -40)], fee=1.9)
        self.assertEqual(status, 0)
        self.assertEqual(state.trade_days, 1)
        self.assertAlmostEqual(state.confirmed_profit, 181.)
        self.assertAlmostEqual(state.model_profit, 180.)
        self.assertAlmostEqual(state.best_day, 181.)  # fell from $290.50
        self.assertAlmostEqual(state.floor, -1819.)
        # A new session reconciles to confirmed profit and reopens the same sleeve.
        next_day, _ = _evaluate([(0, 100, 1, 200, 120)], state)
        self.assertEqual(next_day.trade_days, 2)
        self.assertEqual(next_day.model_profit, 471.)
        self.assertEqual(next_day.best_day, 290.)

    def test_entry_stop_checks_both_books(self):
        for gain, fee, confirmed, model in ((134, 3.3, 637., 650.), (133, 1.5, 650., 645.)):
            state, _ = _evaluate([(0, 100, 1, 100, gain), (0, 110, 2, 100, -80)], fee=fee)
            self.assertAlmostEqual(state.model_profit, model)
            self.assertAlmostEqual(state.confirmed_profit, confirmed)

    def test_submission_without_fill_consumes_only_its_own_sleeve(self):
        A, eo, E, _, ev = _tape([(0, 100, 1, 200, 100), (0, 110, 1, 200, 100), (0, 120, 2, 200, 120)])
        ev.O[0, 101] = np.nan
        ev.fills[0] = -1.
        state, _ = sim._eval_day(0, A, eo, E, ev, sim._NEW)
        self.assertEqual(state.confirmed_profit, 290.)

    def test_first_trade_pass_blocks_eligible_second_trade(self):
        state = sim._NEW._replace(confirmed_profit=2600., floor=100., trade_days=3, best_day=870.)
        rows = [(0, 100, 1, 200, 140), (0, 110, 2, 200, -200)]
        passed, status = _evaluate(rows, state)
        self.assertEqual((status, passed.confirmed_profit, passed.trade_days), (1, 3008., 4))
        for prior in (state._replace(trade_days=2), state._replace(best_day=920.)):
            failed, status = _evaluate(rows, prior)
            self.assertEqual(status, 0)
            self.assertLess(failed.confirmed_profit, 3000.)

    def test_abandonment_and_metal_tick_dollars(self):
        state = sim._NEW._replace(confirmed_profit=-1700.)
        self.assertEqual(_evaluate([], state)[1], 0)
        self.assertEqual(_evaluate([(0, 100, 1, 50, 0)], state)[1], -1)
        metal, _ = _evaluate([(0, 100, 1, 100, 50)], symbol="MGC", fee=2.58)
        self.assertAlmostEqual(metal.confirmed_profit, 5 * (50 - 2.58))


class MffuFunded(unittest.TestCase):
    def test_fee_drift_at_minimum_payout_on_both_books(self):
        gross = [50] * 10 + [121]
        rows = [(d, 100, 1, 800, 2 * dollars) for d, dollars in enumerate(gross)]
        _, eo, E, P, ev = _tape(rows, days=len(rows), fee=1.90)
        state = sim._NEW._replace(confirmed_profit=3500., floor=100.)
        requests = []
        for d in range(len(rows)):
            state, amount = sim._funded_day(d, eo, E, P, ev, state)
            requests.append(amount)
        self.assertEqual(requests, [0.] * 10 + [500.])
        self.assertAlmostEqual(state.confirmed_profit, 3600.10)

    def test_uncapped_day_risk_before_and_after_lock(self):
        _, eo, E, P, ev = _tape([(0, 100, 1, 100, 214), (0, 110, 2, 100, 214)])
        result, _ = sim._funded_day(0, eo, E, P, ev, sim._NEW)
        self.assertEqual(result.confirmed_profit, 630.)  # 3 + 3, even after $315
        locked = sim._NEW._replace(floor=100., confirmed_profit=2100.)
        result, _ = sim._funded_day(0, eo, E, P, ev, locked)
        self.assertEqual(result.confirmed_profit, 2940.)  # 4 + 4
        self.assertEqual(result.floor, 100.)

    def test_one_contract_risk_and_margin(self):
        _, eo, E, P, ev = _tape([(0, 100, 1, 800, 20)])
        for points, expected in ((200., 8.), (200.25, 0.)):
            P[0, 0] = points
            self.assertEqual(sim._funded_day(0, eo, E, P, ev, sim._NEW)[0].confirmed_profit, expected)
        # First trade gaps through its stop, leaving $112 or $111.50 for trade two.
        _, eo, E, P, ev = _tape([(0, 100, 1, 200, 0), (0, 110, 2, 20, 20)])
        for gross, expected in ((-1886., -1880.), (-1886.5, -1888.5)):
            P[0, 2] = gross / 2.
            self.assertEqual(sim._funded_day(0, eo, E, P, ev, sim._NEW)[0].confirmed_profit, expected)

    def test_repeat_request_uses_fresh_profit_no_count_limit(self):
        state, amount = sim._funded_day_end(sim._NEW, 4101., 4100.)
        self.assertEqual((amount, state.last_post_payout, state.paid), (500., 3601., 1))
        self.assertEqual(sim._funded_day_end(state, 4100., 4100.)[1], 0.)
        self.assertEqual(sim._funded_day_end(state, 4101., 4099.)[1], 0.)
        state, amount = sim._funded_day_end(state._replace(paid=5), 4101., 4101.)
        self.assertEqual((amount, state.paid, state.confirmed_profit), (501., 6, 3600.))
        self.assertEqual(sim._funded_day_end(state._replace(floor=3600.), 4200., 4200.)[1], 0.)
        at_minimum = 4100. - 1e-10
        paid, amount = sim._funded_day_end(state, at_minimum, 4101.)
        self.assertEqual((amount, paid.confirmed_profit), (500., 3600.))
        self.assertEqual(sim._funded_day_end(state, 4099.99, 4101.)[1], 0.)
        self.assertEqual(sim._funded_day_end(state._replace(floor=3600. - 1e-10), 4200., 4200.)[1], 0.)


class MffuNews(unittest.TestCase):
    def test_all_four_release_categories_and_inclusive_entry_boundaries(self):
        self.assertEqual(len(sim._NEWS), 56)
        for date, release in (("2026-01-28", 1200), ("2026-02-18", 1200),
                              ("2026-12-10", 870), ("2026-12-04", 870)):
            for incumbent in (False, True) if release == 1200 else (False,):
                rows = [(i, release + offset, 3, 100, 0) for i, offset in enumerate((-7, -6, 5, 6))]
                _, _, _, P, ev = _tape(rows, days=4, dates=[date] * 4, incumbent=incumbent)
                self.assertEqual(P[0, 1], release - 5)
                self.assertTrue(np.all(P[1:3, 0] == 0))
                self.assertGreater(P[3, 1], release + 5)
                self.assertLessEqual(P[3, 1], 1325)
                self.assertTrue(np.all(ev.fills[:, 0] > 0))  # funded only

    def test_missing_open_cannot_delay_entry_into_blackout(self):
        O = np.ones((1, 1381))
        O[0, 1194] = np.nan
        self.assertEqual(sim.news_flatten_m(["2026-01-28"], [[0, 1193]], O)[0], 0)

    def test_coverage_requires_all_categories_across_span(self):
        for begin, end in (("2019-05-06", "2026-07-31"), ("2026-01-28", "2026-02-18"),
                           ("2027-01-01", "2028-01-01")):
            self.assertEqual(sim.news_coverage_status(begin, end), "INCOMPLETE_HISTORICAL_NEWS")
        self.assertEqual(sim.news_coverage_status("2027-01-01", "2027-12-31"), "COMPLETE")


class MffuFleet(unittest.TestCase):
    def test_fees_pass_pending_bank_tax_and_annual_risk(self):
        policy = sim.MffuPolicy()
        self.assertFalse(asdict(policy)["fee_verified"])
        self.assertIn("2026-12-23", policy.eval_fee_provenance)
        self.assertEqual((policy.opening_wallet, policy.settlement_days), (5000., 2))
        with self.assertRaises(ValueError):
            sim.MffuPolicy(n_slots=4)
        tape = _tape([(0, 100, 1, 100, 160)], days=2)
        # Repeated bootstrap days count separately. Four evaluation sessions,
        # then one funded win and two quiet sessions for bank settlement.
        tape[3][0, 0], tape[3][0, 2] = 50., 2051.
        seq = np.array([[0, 0, 0, 0, 0, 1, 1], [1, 1, 0, 0, 0, 0, 0]])
        out = sim.simulate_mffu_batch(seq, *tape)
        settled, pending = [fleet.FleetResult(*row) for row in out]
        for row in (settled, pending):
            self.assertEqual((row.eval_passes, row.eval_fails, row.payout_count), (3, 0, 3))
            self.assertEqual((row.total_eval_fees, row.min_wallet), (495., 4505.))
        self.assertEqual(pending.pending_receivables_at_end, 1350.)
        self.assertEqual(pending.net_after_tax_cash, -495.)
        self.assertEqual(settled.total_net_payouts_settled, 1350.)
        self.assertAlmostEqual(settled.net_after_tax_cash, (1350. - 495.) * .61)
        risk = stats.annual_outcomes(out[:, 0], out[:, 16], out[:, 10], policy.opening_wallet - out[:, 7])
        self.assertEqual((risk["p_ruin"], risk["worst5_outlay"]), (0., 495.))

    def test_stuck_retirement_at_strictly_less_than_400(self):
        tape = _tape([(0, 100, 1, 100, 160)])
        policy = sim.MffuPolicy(opening_wallet=495.)
        for gross, fee, retired in ((-1598., 2., 0.), (-1598., 2. + 1e-10, 0.),
                                    (-1598., 2.01, 3.), (-1598.50, 2., 3.)):
            tape[3][0, 0], tape[3][0, 2] = 50., gross / 2.
            out = sim.simulate_mffu_batch(np.zeros((1, 5), np.int64), *tape[:4], tape[4]._replace(real_fee=fee), policy)
            row = fleet.FleetResult(*out[0])
            self.assertEqual(row.stuck_retirements, retired)
            self.assertEqual(row.ruined, float(retired > 0))

    def test_replacement_fees_and_wallet_exhaustion(self):
        tape = _tape([(0, 100, 1, 100, -100)])
        out = sim.simulate_mffu_batch(np.zeros((1, 40), np.int64), *tape,
                                      sim.MffuPolicy(opening_wallet=660., vps_monthly_usd=0.))
        row = fleet.FleetResult(*out[0])
        self.assertEqual((row.eval_fails, row.ruined, row.net_after_tax_cash), (4, 1., -660.))
