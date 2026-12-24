"""Synthetic checks only: no market data, no host registry writes, nothing written to this pack's ledger.

From research-harness/:
    HARNESS_STATE=... PYTHONPATH=src:. python3 -B -m unittest -v packs.phase3_r1_slot03_mes_open_trend_mffu.test_synthetic
"""
from contextlib import redirect_stdout
from copy import deepcopy
from dataclasses import replace
import inspect
import io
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
from harness.instruments import load_instrument
from harness.optimizer import GENERIC_EVENT_COLUMNS
from packs.phase3_r1_slot03_mes_open_trend_mffu import run_study
from packs.phase3_r1_slot03_mes_open_trend_mffu.run_study import GRID_LAYOUT, PARAM_GRID, build_design
from packs.phase3_r1_slot03_mes_open_trend_mffu.strategy import generate_events
from packs.phase3_r1_slot03_mes_open_trend_mffu.synthetic_power import _slice, five_minute, synthetic_grid

MES = load_instrument("MES")
DAY, DEC, SLEEVE, SIDE, STOP, TARGET, EXIT = range(len(GENERIC_EVENT_COLUMNS))
# Host variables that would bind a run to a real reservation.
CLEAN = dict(HARNESS_RESERVATION_ID="", HARNESS_STUDY_S="1", HARNESS_PHASE="phase3")


def flat_grid(dates_from="2026-01-02", n=30, level=6000.0):
    """Full synthetic sessions pinned to one price, for bars placed by hand."""
    grid = synthetic_grid(first=dates_from, last="2026-07-31", full=True)
    grid = _slice(grid, np.arange(len(grid.dates)) < n)
    arrays = {f: np.where(np.isfinite(getattr(grid, f)), level, np.nan) for f in "OHLC"}
    return replace(grid, **arrays)


def bar(grid, d, m, o, h, l, c):
    grid.O[d, m], grid.H[d, m], grid.L[d, m], grid.C[d, m] = o, h, l, c


def priced(grid, events, slip=0, stop_first=True):
    """Funded paths from the harness engine: exit minute, points, reason (1 stop, 2 target, 3 time), entry, exit."""
    yard = np.ones(len(grid.days))
    eo, E, flags, names = lucid.build_phase1_tape(grid, yard, np.array(events, dtype=np.int64), mode="standalone")
    scenario = dict(rt_fee=1.90, slip_ticks=slip, half_edge=False, stop_first=stop_first)
    paths, _, _ = lucid.price_phase1_tape(
        grid, yard, eo, E, flags, names, scenario, warmup_end_date=grid.dates[0], max_exit_m=mffu_sim.SAFETY_FLAT,
        max_micros=30, instrument=MES, news_flatten_m=mffu_sim.news_flatten_m(grid.dates, E, grid.O))
    return paths


def reference_events(grid, params):
    """The rule restated one bar at a time, sharing no code with strategy.py."""
    t = lambda x: int(np.floor(x / 0.25 + 0.5))
    ranges, out = [], []
    for d in range(len(grid.days)):
        end = int(grid.session_end[d])
        cash = [m for m in range(931, 1321) if np.isfinite(grid.C[d, m])]
        scale = float(np.median(ranges[-20:])) if len(ranges) >= 10 else None
        opening = range(931, 931 + params["or_minutes"])
        if scale is not None and end >= params["exit_m"] and all(np.isfinite(grid.C[d, m]) for m in opening):
            top, bottom = max(t(grid.H[d, m]) for m in opening), min(t(grid.L[d, m]) for m in opening)
            for m in range(opening[-1] + 1, params["last_entry_m"] + 1):
                c = grid.C[d, m]
                if not np.isfinite(c):
                    continue
                side = 1 if t(c) - top > params["buffer_frac"] * scale else (
                    -1 if bottom - t(c) > params["buffer_frac"] * scale else 0)
                if side:
                    stop = max(params["min_stop_ticks"], int(np.floor(params["stop_frac"] * scale + 0.5)))
                    out.append((d, m, 1, side, stop, 0, params["exit_m"]))
                    break
        if cash:
            ranges.append(max(t(grid.H[d, m]) for m in cash) - min(t(grid.L[d, m]) for m in cash))
    return np.array(out, dtype=np.int64).reshape(-1, 7)


class StrategyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grid = synthetic_grid(first="2024-10-01", last="2025-12-31", drift=1.0, seed=3)
        cls.events = {a: generate_events(cls.grid, MES, p) for a, p in PARAM_GRID.items()}

    def test_matches_independent_reference(self):
        for arm, params in PARAM_GRID.items():
            expected = reference_events(self.grid, params)
            self.assertGreater(len(expected), 100)
            np.testing.assert_array_equal(self.events[arm], expected, arm)

    def test_event_contract(self):
        for arm, ev in self.events.items():
            end = self.grid.session_end[ev[:, DAY]]
            self.assertEqual(ev.dtype, np.int64)
            self.assertTrue((ev[:, STOP] >= 16).all() and (ev[:, TARGET] == 0).all(), arm)
            self.assertTrue((ev[:, EXIT] == 1320).all() and (ev[:, EXIT] <= np.minimum(1325, end)).all(), arm)
            self.assertTrue((ev[:, DEC] >= 961).all() and (ev[:, DEC] <= 1140).all(), arm)
            self.assertEqual(len(np.unique(ev[:, DAY])), len(ev), "at most one entry per session")
            self.assertEqual(set(ev[:, SIDE]), {-1, 1})
            lucid.validate_generic_events(ev, self.grid, max_exit_m=mffu_sim.SAFETY_FLAT)

    def test_no_entry_on_early_closes_and_before_ten_sessions(self):
        short = np.flatnonzero(self.grid.is_shortened)
        self.assertGreater(len(short), 0)
        for ev in self.events.values():
            self.assertFalse(np.isin(ev[:, DAY], short).any())
            self.assertGreaterEqual(ev[:, DAY].min(), 10)

    def test_parameters_act_in_the_registered_direction(self):
        for i, row in enumerate(GRID_LAYOUT):
            narrow, wide = (self.events[a] for a in row)
            np.testing.assert_array_equal(narrow[:, :STOP], wide[:, :STOP])     # stop_frac moves the stop only
            self.assertTrue((narrow[:, STOP] <= wide[:, STOP]).all() and (narrow[:, STOP] < wide[:, STOP]).any())
        for j in range(2):
            low, high = self.events[GRID_LAYOUT[0][j]], self.events[GRID_LAYOUT[1][j]]
            self.assertTrue(set(high[:, DAY]) < set(low[:, DAY]))               # a wider buffer trades fewer days
            first = dict(zip(low[:, DAY], low[:, DEC]))
            self.assertTrue(all(first[d] <= m for d, m in zip(high[:, DAY], high[:, DEC])))

    def test_power_study_bars_keep_the_prices(self):
        merged, raw = five_minute(self.grid), self.grid
        after = slice(961, 1326)
        for name, extreme in (("H", np.max), ("L", np.min)):
            full = np.isfinite(getattr(raw, name)[:, after]).all(axis=1)
            np.testing.assert_array_equal(np.nanmax(merged.H[full][:, after], axis=1) if name == "H" else
                                          np.nanmin(merged.L[full][:, after], axis=1),
                                          extreme(getattr(raw, name)[full][:, after], axis=1))
        np.testing.assert_array_equal(merged.O[:, 965], raw.O[:, 961])
        np.testing.assert_array_equal(merged.C[:, 1320], raw.C[:, 1320])
        np.testing.assert_array_equal(merged.C[:, :961], raw.C[:, :961])
        self.assertGreater(len(generate_events(merged, MES, PARAM_GRID["b05_s25"])), 100)

    def test_missing_opening_bar_blocks_the_session(self):
        ev = self.events["b05_s25"]
        d = int(ev[len(ev) // 2, DAY])
        hole = deepcopy(self.grid)
        for a in (hole.O, hole.H, hole.L, hole.C):
            a[d, 945] = np.nan
        self.assertNotIn(d, generate_events(hole, MES, PARAM_GRID["b05_s25"])[:, DAY])

    def test_params_are_not_mutated_and_bad_controls_are_refused(self):
        params = deepcopy(PARAM_GRID["b05_s25"])
        generate_events(self.grid, MES, params)
        self.assertEqual(params, PARAM_GRID["b05_s25"])
        for bad in (dict(target_ticks=8), dict(min_stop_ticks=8), dict(exit_m=1326), dict(stop_frac=0.0)):
            with self.assertRaises(ValueError):
                generate_events(self.grid, MES, dict(params, **bad))


class CausalityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.primary = synthetic_grid(first="2025-01-02", last="2025-12-31", drift=1.0, seed=5)
        cls.secondary = replace(synthetic_grid(first="2025-05-01", last="2025-12-31", drift=1.0, seed=6),
                                price_adjustment="unadjusted")

    def test_suite_on_both_feeds(self):
        for grid in (self.primary, self.secondary):
            for arm, params in PARAM_GRID.items():
                receipt = lucid.verify_causality_suite(grid, MES, generate_events, params)
                self.assertGreaterEqual(receipt["nan_truncated_probes"], 5, arm)

    def test_decision_boundary_probes(self):
        params = PARAM_GRID["b15_s40"]
        ev = generate_events(self.primary, MES, params)
        for d, m in ev[[0, len(ev) // 3, -1]][:, [DAY, DEC]]:
            for probe in (m - 1, m, m + 1):
                for check in (lucid.assert_causal_strategy, lucid.assert_truncated_future_causal):
                    check(self.primary, MES, generate_events, params, probe_day=int(d), probe_m=int(probe))

    def test_peeking_variants_fail(self):
        def next_close(grid, instrument, params):
            """Decides on the close of the following bar."""
            ev = generate_events(grid, instrument, params)
            ev[:, DEC] -= 1
            return ev

        def full_day_scale(grid, instrument, params):
            """Drops sessions whose own cash range ends up small, known only at the close."""
            ev = generate_events(grid, instrument, params)
            span = np.nanmax(grid.H[ev[:, DAY], 931:1321], axis=1) - np.nanmin(grid.L[ev[:, DAY], 931:1321], axis=1)
            return ev[span > np.nanmedian(span)]

        for peek in (next_close, full_day_scale):
            with self.subTest(peek.__name__), self.assertRaises(AssertionError), warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)         # sessions emptied by the truncation probe
                lucid.verify_causality_suite(self.primary, MES, peek, PARAM_GRID["b05_s25"])

    def test_additive_shift_invariance(self):
        """The bridge's own shift, a negative one, and prices that fall exactly between ticks."""
        halves = replace(self.primary, **{f: getattr(self.primary, f) + 0.125 for f in "OHLC"})
        for grid in (self.primary, halves):
            for params in PARAM_GRID.values():
                base = generate_events(grid, MES, params)
                for ticks in (12347, -8191):
                    moved = replace(grid, **{f: getattr(grid, f) + ticks * MES.tick_size for f in "OHLC"})
                    np.testing.assert_array_equal(generate_events(moved, MES, params), base)

    def test_percentage_rule_would_fail_the_shift_check(self):
        def percent(grid, instrument, params):
            ev = generate_events(grid, instrument, params)
            move = grid.C[ev[:, DAY], ev[:, DEC]] / grid.O[ev[:, DAY], 931] - 1
            return ev[np.abs(move) > 0.004]

        params = PARAM_GRID["b05_s25"]
        moved = replace(self.primary, **{f: getattr(self.primary, f) + 12347 * MES.tick_size for f in "OHLC"})
        self.assertFalse(np.array_equal(percent(self.primary, MES, params), percent(moved, MES, params)))


class HandWorkedTrades(unittest.TestCase):
    """Entry decided at m=1000 fills at the open of m=1001. One tick is 0.25 points."""

    @classmethod
    def setUpClass(cls):
        cls.flat = flat_grid()

    def setUp(self):
        self.grid, self.d = deepcopy(self.flat), 12
        self.assertFalse(self.grid.is_shortened[self.d])

    def trade(self, side=1, stop=40, target=0, exit_m=1320, d=None):
        return [(self.d if d is None else d, 1000, 1, side, stop, target, exit_m)]

    def check(self, row, exit_m, points, reason, entry, exit_px):
        np.testing.assert_allclose(row[[1, 2, 3, 4, 5]], [exit_m, points, reason, entry, exit_px], atol=1e-9)

    def test_1_long_stopped_at_the_stop_price(self):
        bar(self.grid, self.d, 1100, 6000, 6001, 5989, 5992)            # 10-point stop is 5990
        self.check(priced(self.grid, self.trade())[0], 1100, -10.0, 1, 6000, 5990)

    def test_2_gap_through_the_stop_fills_at_the_open(self):
        bar(self.grid, self.d, 1100, 5985, 5986, 5980, 5984)
        self.check(priced(self.grid, self.trade())[0], 1100, -15.0, 1, 6000, 5985)

    def test_3_uncapped_winner_exits_at_the_1500_ct_close(self):
        bar(self.grid, self.d, 1200, 6000, 6300, 6000, 6000)            # a 300-point spike must not be taken as a target
        bar(self.grid, self.d, 1320, 6000, 6047, 6000, 6046.5)
        self.check(priced(self.grid, self.trade())[0], 1320, 46.5, 3, 6000, 6046.5)

    def test_4_short_with_one_tick_of_slippage_each_way(self):
        bar(self.grid, self.d, 1320, 6000, 6000, 5979, 5980)
        row = priced(self.grid, self.trade(side=-1), slip=1)[0]
        self.check(row, 1320, 19.5, 3, 5999.75, 5980.25)
        self.assertAlmostEqual(row[2] * MES.point_value - 1.90, 95.60)  # one contract after the MFFU fee

    def test_5_bar_touching_stop_and_target_counts_the_stop_first(self):
        bar(self.grid, self.d, 1100, 6000, 6011, 5989, 6000)
        both = self.trade(target=40)                                    # a target here only to exercise the tie rule
        self.check(priced(self.grid, both)[0], 1100, -10.0, 1, 6000, 5990)
        self.check(priced(self.grid, both, stop_first=False)[0], 1100, 10.0, 2, 6000, 6010)

    def test_6_early_close_exits_at_the_calendar_end(self):
        d = int(np.flatnonzero(self.grid.session_end == 1140)[0])       # exchange holiday, 12:00 CT
        bar(self.grid, d, 1140, 6000, 6006, 6000, 6005)
        self.check(priced(self.grid, self.trade(d=d, exit_m=1140))[0], 1140, 5.0, 3, 6000, 6005)

    def test_funded_position_is_flat_before_fomc_and_later_entries_are_blocked(self):
        grid = synthetic_grid(first="2026-01-02", last="2026-03-31", full=True, seed=1)
        d = grid.dates.index("2026-01-28")                              # statement at 13:00 CT, m=1200
        early, late = (d, 1000, 1, 1, 4000, 0, 1320), (d, 1194, 1, 1, 4000, 0, 1320)
        self.assertEqual(priced(grid, [early])[0, 1], 1195)
        self.assertEqual(priced(grid, [late])[0, 0], 0)                 # no fill


class ReservationTests(unittest.TestCase):
    def test_print_reservation_matches_the_host_contract(self):
        env = {**os.environ, "HARNESS_STUDY_S": ""}
        root = Path(run_study.__file__).resolve().parents[2]
        env["PYTHONPATH"] = f"{root / 'src'}{os.pathsep}{root}"
        out = subprocess.run([sys.executable, "-B", run_study.__file__, "--print-reservation"], env=env, check=True,
                             capture_output=True, text=True).stdout
        spec = json.loads(out)
        self.assertEqual(list(spec), ["mechanism_key", "hypothesis_family", "delta_min", "max_ruin_prob", "max_outlay",
                                      "params"])
        self.assertEqual(registry.params_digest(spec["params"]), registry.params_digest(build_design()))
        self.assertNotIn(spec["hypothesis_family"], registry.CLOSED_FAMILIES)

        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, HARNESS_STATE=tmp, **CLEAN):
            ledger = Path(tmp) / "trials.jsonl"
            row = registry.Phase1Registry(phase="phase3").reserve(
                spec["mechanism_key"], spec["params"], pack_id=run_study.PACK.name, dataset_hashes={"bars": "0"},
                code_version="synthetic", hypothesis_family=spec["hypothesis_family"], require_design=True,
                pack_ledger_path=ledger,
                **{k: spec[k] for k in ("delta_min", "max_ruin_prob", "max_outlay")})
            self.assertEqual((row["study_s"], row["alpha_s"], row["prior_trials_total"]), (1, 0.05, 0))
            os.environ["HARNESS_RESERVATION_ID"] = row["reservation_id"]
            with mock.patch.object(datasets, "verified_dataset_hashes", return_value={"bars": "0"}):
                info = prop_bridge._verify_reservation(build_design(), 1, "synthetic", ledger)
            self.assertEqual(info["reservation_id"], row["reservation_id"])

    def test_design_is_the_preregistered_one(self):
        d = build_design()
        self.assertEqual((d["phase"], d["firm"], d["symbol"], d["arms"]["mode"]), ("phase3", "mffu", "MES", "standalone"))
        self.assertEqual(d["era_bounds"], prop_bridge.INDEX_ERAS)
        self.assertGreaterEqual(d["B"], registry.min_bootstrap_for_study(1))
        self.assertEqual((d["economics"]["base_rt_fee"], d["economics"]["stress_rt_fee"]), (1.90, 3.30))
        self.assertEqual((d["economics"]["default_slippage_ticks"], d["economics"]["max_micros"],
                          d["economics"]["max_exit_m"]), (1.0, 30, 1325))
        self.assertEqual(sorted(sum(GRID_LAYOUT, [])), sorted(PARAM_GRID))
        varying = {k for k in PARAM_GRID["b05_s25"] if len({p[k] for p in PARAM_GRID.values()}) > 1}
        self.assertEqual(varying, {"buffer_frac", "stop_frac"})
        self.assertNotIn("eval_mode", inspect.getsource(run_study))

    def test_main_binds_the_reserved_arguments(self):
        """What the real run passes must rebuild the reserved design, digest for digest."""
        seen = {}

        def capture(study_id, grid, strategy_fn, param_grid, layout, *, study_s, ledger_path, report_out, **kw):
            seen.update(grid=grid, fn=strategy_fn, s=study_s, ledger=Path(ledger_path), report=Path(report_out),
                        design=prop_bridge.build_prop_reservation_payload(param_grid, layout, **kw))
            return dict.fromkeys(("study_id", "lead", "verdict", "evidence_coverage", "restrictions",
                                  "actionable_change", "alpha_s", "ledger_head"))

        with mock.patch.dict(os.environ, CLEAN), mock.patch.object(run_study, "run_prop_study", capture), \
                redirect_stdout(io.StringIO()):
            self.assertEqual(run_study.main([]), 0)
        self.assertIsNone(seen["grid"])
        self.assertIs(seen["fn"], generate_events)
        self.assertEqual(seen["s"], 1)
        self.assertEqual((seen["ledger"], seen["report"]),
                         (run_study.PACK / "ledger/trials.jsonl", run_study.PACK / "reports/study_report.md"))
        self.assertEqual(registry.params_digest(seen["design"]), registry.params_digest(build_design()))


class EndToEndTests(unittest.TestCase):
    """The complete bridge on synthetic feeds: causality, shift check, pricing, verdict, diagnostics, ledger, report."""

    def test_full_study(self):
        primary = synthetic_grid(first="2024-06-03", last="2026-07-31", drift=1.0, seed=11, full=True)
        dates = np.asarray(primary.dates)
        secondary = _slice(primary, dates >= "2025-04-01", price_adjustment="unadjusted", dataset_id="synthetic_unadj")
        mnq = synthetic_grid("MNQ", first="2024-06-03", last="2026-07-31", drift=1.0, seed=11, full=True,
                             price_adjustment="unadjusted", dataset_id="synthetic_mnq")
        options = dict(run_study.OPTIONS, B=20, horizon=63, blocks=(21, 42),
                       eras={"era_a": ("2024-07-15", "2025-05-31"), "era_b": ("2025-06-01", "2026-07-31")})
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, CLEAN):
            sha = os.environ.get("HARNESS_CODE_VERSION") or "synthetic"
            ledger, report = Path(tmp) / "trials.jsonl", Path(tmp) / "report.md"
            result = prop_bridge.run_prop_study(
                "synthetic-selftest", primary, generate_events, PARAM_GRID, GRID_LAYOUT, study_s=1, ledger_path=ledger,
                report_out=report, secondary_grid=secondary, mnq_grid=mnq, git_sha=sha, allow_small_b_synthetic=True,
                **run_study.IDENTITY, **options)
            text = report.read_text(encoding="utf-8")
            self.assertEqual(stats.TrialLedger(ledger).verify_chain(), result["ledger_head"])
        self.assertEqual(result["alpha_s"], 0.05)
        self.assertEqual(result["n_trials"], len(PARAM_GRID))
        self.assertFalse(result["actionable_change"])
        for tag in ("PROVISIONAL_PARTIAL_CONFIRMATION", "PROVISIONAL_INCOMPLETE_NEWS", "SYNTHETIC"):
            self.assertIn(tag, result["restrictions"])
            self.assertIn(tag, text)
        for arm in PARAM_GRID:
            diag = result["mnq_diagnostics"][arm]
            self.assertGreater(diag["aligned_sessions"], 400)
            self.assertGreater(diag["candidate_days"], 0)
            self.assertIn("jaccard", diag)
        scenarios = {r["scenario"] for r in result["rows"]}
        self.assertLessEqual({"base", "half_edge", "stress_fee", "track2_1x", "track2_2x", "target_first"}, scenarios)


if __name__ == "__main__":
    unittest.main()
