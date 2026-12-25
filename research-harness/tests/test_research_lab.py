"""Unit tests for the shared development-slice research workbench (`harness.research_lab`)."""
from __future__ import annotations

from dataclasses import replace
import unittest

import numpy as np

from harness import data, instruments, research_lab


def _synthetic_grid(start: str, n_days: int, *, drift_pts: float = 12.0, dataset_id: str = "syn_lab") -> data.BarGrid:
    rng = np.random.default_rng(7)
    d0 = np.datetime64(start, "D")
    all_days = []
    cur = d0
    while len(all_days) < n_days:
        if (int(cur.astype(np.int64)) + 3) % 7 < 5:
            all_days.append(cur)
        cur = cur + np.timedelta64(1, "D")
    days = np.asarray(all_days, dtype="datetime64[D]").astype(np.int64)
    dates = [str(d) for d in all_days]
    nd = len(days)
    O = np.full((nd, data.LAST_M + 1), np.nan, dtype=np.float64)
    H = np.full_like(O, np.nan)
    L = np.full_like(O, np.nan)
    C = np.full_like(O, np.nan)
    V = np.full_like(O, np.nan)
    px = 12000.0
    for d in range(nd):
        px = round(max(4000.0, px + float(rng.normal(0.0, 20.0))) / 0.25) * 0.25
        for m in range(60, 1365):
            o = px
            step = (drift_pts / 30.0) if 930 <= m <= 975 else float(rng.normal(0.0, 1.5))
            c = round((o + step) / 0.25) * 0.25
            O[d, m] = o
            C[d, m] = c
            H[d, m] = max(o, c) + 2.0
            L[d, m] = min(o, c) - 2.0
            V[d, m] = 100.0
            px = c
    return data.BarGrid(
        days=days,
        dates=dates,
        O=O, H=H, L=L, C=C, V=V,
        ref=np.full(nd, 931, dtype=np.int64),
        session_end=np.full(nd, 1365, dtype=np.int64),
        is_shortened=np.zeros(nd, dtype=bool),
        dataset_id=dataset_id,
    )


def _morning_long(grid: data.BarGrid, _inst: instruments.InstrumentSpec, params: dict) -> np.ndarray:
    stop_t = int(params.get("stop_ticks", 40))
    targ_t = int(params.get("target_ticks", 80))
    rows = []
    for d in range(len(grid.dates)):
        if np.isfinite(grid.C[d, 930]) and grid.C[d, 930] > 0:
            rows.append((d, 930, 1, 1, stop_t, targ_t, 975))
    return np.asarray(rows, dtype=np.int64).reshape(-1, 7)


class ResearchLabTests(unittest.TestCase):
    def test_one_micro_report_and_rescaled_ranking(self) -> None:
        g = _synthetic_grid("2018-01-02", 140, drift_pts=18.0)
        mnq = instruments.load_instrument("MNQ")
        ev = _morning_long(g, mnq, {"stop_ticks": 40, "target_ticks": 80})
        rep = research_lab.one_micro_report(g, ev, instrument=mnq)
        self.assertGreater(rep["trades"], 100)
        self.assertGreater(rep["sum_r"], 0.0)
        self.assertGreater(rep["sharpe"], 0.0)
        self.assertEqual(rep["total_years"], 1)
        self.assertIn("active_day_overlap_with_incumbent", rep)
        rep_scaled = research_lab.one_micro_report(g, ev, instrument=mnq, rescaled_yard_pts=195.0)
        self.assertEqual(rep_scaled["trades"], rep["trades"])
        rep_empty = research_lab.one_micro_report(g, np.zeros((0, 7), dtype=np.int64), instrument=mnq)
        self.assertEqual(rep_empty["trades"], 0)
        self.assertEqual(rep_empty["sum_r"], 0.0)
        with self.assertRaises(ValueError):
            research_lab.one_micro_report(g, ev, instrument=mnq, rescaled_yard_pts=0.0)
        with self.assertRaises(ValueError):
            research_lab.one_micro_report(g, ev, instrument=mnq, slip_ticks=-1.0)
        with self.assertRaises(ValueError):
            research_lab.one_micro_report(g, ev, instrument=mnq, rt_fee=-0.5)

    def test_one_micro_report_rescales_slippage_and_fees_consistently(self) -> None:
        mnq = instruments.load_instrument("MNQ")
        base = _synthetic_grid("2018-01-02", 40, drift_pts=0.0, dataset_id="syn_scale")
        # Construct exact 4x price-scaled twin with exact 0.25-aligned bars and proportional stops/targets.
        low = replace(
            base,
            O=np.round(base.O) * 0.25,
            H=np.round(base.H) * 0.25,
            L=np.round(base.L) * 0.25,
            C=np.round(base.C) * 0.25,
        )
        high = replace(low, O=low.O * 4.0, H=low.H * 4.0, L=low.L * 4.0, C=low.C * 4.0)
        # Force deterministic target hit (day 25), stop hit (day 26), and timed exit (day 27) on both grids.
        for g, mult in ((low, 1.0), (high, 4.0)):
            # Day 25: entry at 1000*mult, stop 10*mult (40*mult ticks), target 20*mult (80*mult ticks), hit target.
            g.O[25, 931] = 1000.0 * mult
            g.H[25, 931] = 1021.0 * mult
            g.L[25, 931] = 999.0 * mult
            g.C[25, 931] = 1020.0 * mult
            # Day 26: hit stop on bar 931.
            g.O[26, 931] = 1000.0 * mult
            g.H[26, 931] = 1001.0 * mult
            g.L[26, 931] = 989.0 * mult
            g.C[26, 931] = 990.0 * mult
            # Day 27: timed exit flat at bar 932 close (+5*mult pts = +0.5R gross).
            g.O[27, 931] = 1000.0 * mult
            g.H[27, 931] = 1005.0 * mult
            g.L[27, 931] = 995.0 * mult
            g.C[27, 931] = 1002.0 * mult
            g.O[27, 932] = 1002.0 * mult
            g.H[27, 932] = 1006.0 * mult
            g.L[27, 932] = 999.0 * mult
            g.C[27, 932] = 1005.0 * mult

        ev_low = np.array([
            [25, 930, 1, 1, 40, 80, 935],
            [26, 930, 1, 1, 40, 80, 935],
            [27, 930, 1, 1, 40, 80, 932],
        ], dtype=np.int64)
        ev_high = np.array([
            [25, 930, 1, 1, 160, 320, 935],
            [26, 930, 1, 1, 160, 320, 935],
            [27, 930, 1, 1, 160, 320, 932],
        ], dtype=np.int64)

        r_low = research_lab.one_micro_report(
            low, ev_low, instrument=mnq, rt_fee=1.0, slip_ticks=1.0,
            rescaled_yard_pts=195.0, include_incumbent_overlap=False,
        )
        r_high = research_lab.one_micro_report(
            high, ev_high, instrument=mnq, rt_fee=1.0, slip_ticks=1.0,
            rescaled_yard_pts=195.0, include_incumbent_overlap=False,
        )
        # Exact scale invariance across 4x price levels once fees AND slippage are rescaled to yard=195.
        self.assertAlmostEqual(r_low["sum_r"], r_high["sum_r"], places=9)

        # Verify exact target (1 slipped leg) vs stop/timed (2 slipped legs) algebraic deduction on day 25-27.
        r_zero_slip = research_lab.one_micro_report(
            low, ev_low, instrument=mnq, rt_fee=1.0, slip_ticks=0.0,
            rescaled_yard_pts=195.0, include_incumbent_overlap=False,
        )
        A_low = research_lab.signals.compute_yardstick(low)
        expected_slip_r = sum(
            (legs * 0.25) / (195.0 / float(A_low[d])) / 10.0
            for d, legs in ((25, 1.0), (26, 2.0), (27, 2.0))
        )
        self.assertAlmostEqual(r_zero_slip["sum_r"] - r_low["sum_r"], expected_slip_r, places=9)

        # Unrescaled mode keeps higher friction drag on the 4x smaller-price grid.
        raw_low = research_lab.one_micro_report(
            low, ev_low, instrument=mnq, rt_fee=1.0, slip_ticks=1.0,
            rescaled_yard_pts=None, include_incumbent_overlap=False,
        )
        raw_high = research_lab.one_micro_report(
            high, ev_high, instrument=mnq, rt_fee=1.0, slip_ticks=1.0,
            rescaled_yard_pts=None, include_incumbent_overlap=False,
        )
        self.assertLess(raw_low["sum_r"], raw_high["sum_r"] - 0.05)

    def test_screen_dev_train_and_verify_candidate_full(self) -> None:
        g1 = _synthetic_grid("2019-11-01", 320, drift_pts=25.0, dataset_id="syn_u")
        g2 = _synthetic_grid("2019-11-01", 320, drift_pts=25.0, dataset_id="syn_n")
        research_lab.DEV_SPLITS["2020-2023"] = (g1.dates[50], g1.dates[-1])
        research_lab.DEV_SPLITS["2020-2021"] = (g1.dates[50], g1.dates[180])
        research_lab.DEV_SPLITS["2022-2023"] = (g1.dates[181], g1.dates[-1])
        try:
            with self.assertRaises(ValueError):
                research_lab.screen_dev_train(g1, g2, _morning_long, {"a": {}}, split="bogus")
            with self.assertRaises(ValueError):
                research_lab.screen_dev_train(g1, g2, _morning_long, {"a": {}}, mode="bogus")
            with self.assertRaises(ValueError):
                research_lab.screen_dev_train(g1, g2, _morning_long, {"a": {}}, eval_mode="bogus")
            screen = research_lab.screen_dev_train(
                g1, g2, _morning_long,
                {"a": {"stop_ticks": 40, "target_ticks": 80}, "b": {"stop_ticks": 60, "target_ticks": 120}},
                mode="standalone", eval_mode="same", split="2020-2023", warmup_end_date=g1.dates[45],
                scenarios=("base",), blocks=(21,), B=16, seed=42, horizon=60, bootstrap_stride=21,
            )
            self.assertIn("a", screen["feeds"]["unadj"]["arms"])
            self.assertIn("b", screen["feeds"]["nt"]["romano_wolf_base"][21])

            full = research_lab.verify_candidate_full(
                g1, g2, _morning_long, {"stop_ticks": 40, "target_ticks": 80},
                mode="standalone", eval_mode="same", warmup_end_date=g1.dates[45],
                B=16, seeds=(42, 43), horizon=60, bootstrap_stride=21,
                stresses=("base", "list_223"),
            )
            self.assertGreaterEqual(full["causality"]["unadj"]["perturbation_probes"], 5)
            self.assertIn("2020-2021", full["halves_21start"]["unadj"])
            self.assertIn("delay_symmetric", full)
            self.assertEqual(full["delay_symmetric"], {})
            self.assertIn("solvency_all_ok", full)
            for s in (42, 43):
                for feed_name in ("unadj", "nt"):
                    for sc_name in ("base", "list_223"):
                        self.assertEqual(
                            set(full["seeds"][s]["feeds"][feed_name]["arms"]["cand"][sc_name].keys()),
                            {21, 63},
                        )

            def _surgical_incumbent(g, _ins, _prm):
                _, inc = research_lab.signals.build_events(g, include_s6=False)
                rows = [(int(r[0]), int(r[1]), int(r[2]), int(r[3]), 40, 80, 1095 if int(r[2]) == 2 else 1290) for r in inc]
                return np.asarray(rows, dtype=np.int64).reshape(-1, 7)

            full_surg = research_lab.verify_candidate_full(
                g1, g2, _surgical_incumbent, {},
                mode="standalone", eval_mode="same", warmup_end_date=g1.dates[45],
                B=16, seeds=(42,), horizon=60, bootstrap_stride=21, stresses=("base",),
            )
            self.assertIn("unadj", full_surg["delay_symmetric"])
            self.assertGreater(full_surg["delay_symmetric"]["unadj"]["preserved_incumbent_entries"], 0)
        finally:
            research_lab.DEV_SPLITS["2020-2021"] = ("2020-01-01", "2021-12-31")
            research_lab.DEV_SPLITS["2022-2023"] = ("2022-01-01", "2023-12-31")
            research_lab.DEV_SPLITS["2020-2023"] = ("2020-01-01", "2023-12-31")

    def test_baseline_cache_distinguishes_modified_grids_and_bounds_size(self) -> None:
        base = _synthetic_grid("2019-11-01", 80, drift_pts=10.0, dataset_id="syn_cache")
        window = (base.dates[20], base.dates[-1])
        research_lab._BASELINE_CACHE.clear()
        seen_yards = []
        for mult in (1.0, 1.5, 2.0, 2.5, 3.0, 3.5):
            # Build transient replaced grids in a loop (where Python reuses freed object id()).
            mod = replace(base, O=base.O * mult, H=base.H * mult, L=base.L * mult, C=base.C * mult)
            entry = research_lab._get_baseline(mod, window, base.dates[15], ("base",), (21,), 8, 42, 30, 21)
            seen_yards.append(float(np.nanmedian(entry["A"][entry["idx"]])))
        # Every scaled grid must compute its own distinct yardstick instead of hitting a stale id() entry.
        for a, b in zip(seen_yards, seen_yards[1:]):
            self.assertGreater(b, a * 1.1)
        self.assertLessEqual(len(research_lab._BASELINE_CACHE), research_lab._MAX_BASELINE_CACHE)
        # Volume-only, ref-only, is_shortened-only, and dates-only changes must also produce distinct keys.
        k0 = research_lab._grid_fingerprint(base)
        self.assertNotEqual(k0, research_lab._grid_fingerprint(replace(base, V=base.V * 2.0)))
        self.assertNotEqual(k0, research_lab._grid_fingerprint(replace(base, ref=base.ref + 1)))
        self.assertNotEqual(k0, research_lab._grid_fingerprint(replace(base, is_shortened=~base.is_shortened)))
        shifted_dates = list(base.dates)
        shifted_dates[0] = "2019-10-31"
        self.assertNotEqual(k0, research_lab._grid_fingerprint(replace(base, dates=shifted_dates)))


if __name__ == "__main__":
    unittest.main()
