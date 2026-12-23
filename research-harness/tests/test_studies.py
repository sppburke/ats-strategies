"""Study grids, trial registration and one small end-to-end run. Every price and quote is synthetic.

Run from the workspace root: scripts/sandbox.sh --mode=build -- python3 tests/test_studies.py -v
"""
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from harness import studies, tbbo
from harness.data import RESEARCH, BarGrid, QuarantineError
from harness.stats import CHANGE, INSUFFICIENT, KEEP, TrialLedger

SHA = "0" * 40
FORBIDDEN = re.compile(r"/home/|/Users/|\b" + "ch" + r"i1\b|\bDEMO\d|\b(\d{1,3}\.){3}\d{1,3}\b|"
                       r"\b[0-9a-f]{8}-([0-9a-f]{4}-){3}[0-9a-f]{12}\b|DEPLOY", re.IGNORECASE)


def synthetic_grid(dataset_id, seed, last_start="2024-01-02"):
    """Random-walk sessions: 140 in 2019 for the signals' history, then 256 from Era 1 start (2020-05-26) and Era 2."""
    days = np.concatenate([np.busday_offset(first, np.arange(n))
                           for first, n in (("2019-06-03", 140), ("2020-05-26", 256), (last_start, 256))])
    rng = np.random.default_rng(seed)
    close = 15000 + 0.25 * rng.integers(-24, 25, (days.size, 1380)).cumsum(axis=1)
    open_ = np.hstack([np.full((days.size, 1), 15000.0), close[:, :-1]])
    wick = 0.25 * rng.integers(0, 9, (2, *close.shape))
    high, low = np.maximum(open_, close) + wick[0], np.minimum(open_, close) - wick[1]
    bars = np.full((5, days.size, 1381), np.nan)
    bars[:, :, 1:] = open_, high, low, close, np.ones_like(close)
    return BarGrid(days.astype(np.int64), days.astype(str).tolist(), *bars, ref=np.ones(days.size, dtype=np.int64),
                   session_end=np.full(days.size, 1380), is_shortened=np.zeros(days.size, dtype=bool),
                   dataset_id=dataset_id, cutoff_utc=RESEARCH[1])


def synthetic_tbbo(folder):
    """tbbo.py's cache for two sessions: around every boundary, five prints whose one-tick quote rises a tick each."""
    clocks = {"VORB": (tbbo.ENTRY_CLOCK, tbbo.COVER_CLOCK), "VBreak2": (1140, 1290)}
    signals = pd.DataFrame([(series, sleeve, date, 1, *(tbbo.ct_ns(date, minute) for minute in minutes))
                            for series in ("unadj_dev", "nt_backadj") for sleeve, minutes in clocks.items()
                            for date in ("2026-01-05", "2026-01-06")],
                           columns=["dataset", "sleeve", "date", "side", "entry_ns", "exit_ns"])
    anchors = sorted({*signals["entry_ns"], *signals["exit_ns"]})
    at, ask = np.array([(ns + delay * tbbo.MS, 400 + step) for ns in anchors
                        for step, delay in enumerate((-10, 50, 400, 900, 1900))]).T
    windows = pd.DataFrame({"raw_ordinal": np.arange(at.size), "ts_event_ns": at, "ts_recv_ns": at, "size": 1,
                            "side": "B", "price": ask / 4, "bid_px": ask / 4 - 0.25, "ask_px": ask / 4,
                            "bid_sz": 9, "ask_sz": 9})
    buckets = pd.DataFrame({"ts_sec": [ns // tbbo.NS for ns in anchors], "bid_px": 100.0, "ask_px": 100.25})
    paths = [folder / name for name in ("windows.parquet", "boundaries.parquet", "bbo.parquet")]
    for path, frame in zip(paths, (windows, signals, buckets)):
        pq.write_table(pa.Table.from_pandas(frame, preserve_index=False), path)
    return paths


GATE_AC = {
    "status": "PASS",
    "gate_a": {"v3_summary": {"trades": 3853}, "v3_cs_vs_ref": {
        "status": "PASS", "driver_rows": 3853, "fields_compared_count": 53942, "diffs_count": 0}},
    "gate_c": {"common_sessions": 1714, "vorb": {"both_days": 1477, "exact_minute_side_match": 1380},
               "vbreak2": {"both_days": 1182, "exact_minute_side_match": 1173},
               "jan_may_2026_spd031": {"mnqh6": {"sessions": 50, "aligned_disagree_gt_1tick": 10},
                                       "mnqm6": {"sessions": 51, "aligned_disagree_gt_1tick": 13},
                                       "total_aligned_disagreements_gt_1tick": 23, "vorb_diff_count": 3}}}


class GridTests(unittest.TestCase):
    def test_q1_has_21_policies_around_the_production_baseline(self):
        policies = studies.q1_policies()
        self.assertEqual(len(policies), 21)
        self.assertEqual({arm for line in studies.Q1_LAYOUT for arm in line} | {studies.NO_DRAIN}, set(policies))
        kept = {arm: (policy.reserves_5.tolist(), policy.min_request) for arm, policy in policies.items()}
        self.assertEqual(studies.Q1_BASELINE, "fixed_2000_r500")
        self.assertEqual(kept["fixed_2000_r500"], ([2000, 2000, 2000, 2000, 0], 500))
        self.assertEqual(kept["fixed_2000_rmax"], ([2000, 2000, 2000, 2000, 0], -1))
        self.assertEqual(kept["fixed_2000_no_p5_drain"], ([2000] * 5, 500))
        self.assertEqual(kept["dynamic_0_1k_0_r500"], ([0, 1000, 1000, 1000, 0], 500))
        self.assertEqual({reserves[4] for arm, (reserves, _) in kept.items() if arm != studies.NO_DRAIN}, {0})

    def test_q2_has_15_cells_around_v9(self):
        cells = studies.q2_policies()
        self.assertEqual(sorted(cells), sorted(arm for line in studies.Q2_LAYOUT for arm in line))
        self.assertEqual(len(cells), 15)
        self.assertEqual(studies.Q2_BASELINE, "0.20/fixed_$400")
        for arm, room, expected in ((studies.Q2_BASELINE, "stuck_room_fixed", (0.20, 0, 400)),
                                    ("0.33/scaled_5x_vorb_risk", "stuck_room_mult", (0.33, 1, 5)),
                                    ("0.00/fixed_$750", "stuck_room_fixed", (0, 0, 750))):
            cell = cells[arm]
            self.assertEqual((cell.f_min1_cap_frac, cell.stuck_room_mode, getattr(cell, room)), expected)

    def test_q3_tracks_never_mix_fees_and_ticks(self):
        rungs = studies.q3_rungs()
        self.assertEqual(len(rungs), 19)
        self.assertEqual(len(studies.SCENARIOS), 9)
        self.assertIn("measured_1", studies.SCENARIOS)
        self.assertIn("measured_6", studies.SCENARIOS)
        self.assertEqual(studies.stats.STRESSES, ("half_edge", "all_in_3.30", "track2_2tick", "track2_4tick"))
        fees = [rung for name, rung in rungs.items() if name.startswith("fee")]
        ticks = {name: rung for name, rung in rungs.items() if name.startswith("ticks")}
        measured = {name: rung for name, rung in rungs.items() if name.startswith("measured_")}
        self.assertEqual([(rung.fee, rung.vorb_ticks) for rung in fees], [(fee, 0) for fee in (1, 1.5, 2, 2.9, 3.3)])
        self.assertEqual({rung.fee for rung in ticks.values()}, {1})
        tail = ticks.pop("ticks_26_vorb")
        self.assertEqual((tail.vorb_ticks, tail.vbreak2_ticks, tail.vorb_entry_only), (26, 0, True))
        self.assertEqual([(rung.vorb_ticks, rung.vbreak2_ticks) for rung in ticks.values()],
                         [(n, n) for n in (0, 1, 2, 3, 4, 6, 8, 10, 12)])
        self.assertEqual(set(measured), {"measured_1", "measured_1_vorb_low", "measured_1_vorb_high", "measured_6"})
        self.assertEqual({rung.fee for rung in measured.values()}, {1.0})
        self.assertEqual(
            (measured["measured_1"].vorb_ticks, measured["measured_1"].vbreak2_ticks,
             measured["measured_1"].vorb_timed_ticks, measured["measured_1"].vbreak2_timed_ticks,
             measured["measured_1"].vorb_stop_ticks, measured["measured_1"].vbreak2_stop_ticks),
            (6.85, 1.71, 0.57, 2.73, 0.0, 0.22),
        )
        self.assertEqual(
            (measured["measured_6"].vorb_ticks, measured["measured_6"].vbreak2_ticks,
             measured["measured_6"].vorb_timed_ticks, measured["measured_6"].vbreak2_timed_ticks,
             measured["measured_6"].vorb_stop_ticks, measured["measured_6"].vbreak2_stop_ticks),
            (7.52, 2.18, 0.89, 3.02, 0.39, 0.55),
        )
        self.assertEqual(measured["measured_1_vorb_low"].vorb_ticks, 1.80)
        self.assertEqual(measured["measured_1_vorb_high"].vorb_ticks, 11.80)
        for edge in ("measured_1_vorb_low", "measured_1_vorb_high"):
            self.assertEqual(
                (measured[edge].vbreak2_ticks, measured[edge].vorb_timed_ticks, measured[edge].vbreak2_timed_ticks,
                 measured[edge].vorb_stop_ticks, measured[edge].vbreak2_stop_ticks),
                (1.71, 0.57, 2.73, 0.0, 0.22),
            )


class RuleTests(unittest.TestCase):
    def test_one_micro_account_skips_unfilled_and_overlapping_signals(self):
        E = np.array([[0, 950, 2], [0, 960, 3], [0, 1200, 3], [1, 950, 2], [2, 950, 2]], dtype=float)
        paths = np.array([[50, 1000], [50, 1010], [50, 1290], [0, 0], [50, 1000]], dtype=float)
        self.assertEqual(studies.one_micro_trades(E, paths).tolist(), [0, 2, 4])

    def test_round_trip_ticks_vorb_entry_only_never_charges_exit_slip(self):
        # Single stopped VORB trade under vorb_entry_only=True must measure exactly 26.0 ticks (not 52.0);
        # adding a stopped VBreak2 trade must yield (26 + 0) / 2 = 13.0.
        market = SimpleNamespace(E=np.array([[0, 950, 2], [1, 1140, 3]], dtype=float))
        paths = np.array([[50, 1000, 0, 1], [50, 1200, 0, 1]], dtype=float)  # why=1 (stop, not target=2)
        tail = studies.q3_rungs()["ticks_26_vorb"]
        self.assertEqual(studies.round_trip_ticks(market, tail, paths, np.array([0])), 26.0)
        self.assertEqual(studies.round_trip_ticks(market, tail, paths, np.array([0, 1])), 13.0)

    def test_leg_slip_arrays_and_round_trip_ticks_per_leg(self):
        # Explicit 0.0 override must not fall back to entry ticks, and _leg_slip_arrays preserves defaults.
        e_m1, t_m1, s_m1 = studies._leg_slip_arrays(studies.MEASURED_1)
        np.testing.assert_allclose(e_m1, [0.0, 0.0, 6.85, 1.71])
        np.testing.assert_allclose(t_m1, [0.0, 0.0, 0.57, 2.73])
        np.testing.assert_allclose(s_m1, [0.0, 0.0, 0.0, 0.22])

        # Default inheritance and explicit 0.0 override when vorb_entry_only=False.
        custom = studies.Friction(1.0, 5.0, 3.0, vorb_stop_ticks=0.0, vbreak2_timed_ticks=0.0)
        e_c, t_c, s_c = studies._leg_slip_arrays(custom)
        np.testing.assert_allclose(e_c, [0.0, 0.0, 5.0, 3.0])
        np.testing.assert_allclose(t_c, [0.0, 0.0, 5.0, 0.0])
        np.testing.assert_allclose(s_c, [0.0, 0.0, 0.0, 3.0])

        # _execution must forward (entry_t, timed_t, stop_t) in exact fleet_sim order.
        grid = SimpleNamespace(O=1, H=2, L=3, C=4, session_end=5)
        market_ex = SimpleNamespace(grid=grid, A=6, eo=7, E=8, h_pts=np.zeros((2, 4)))
        ex = studies._execution(market_ex, studies.MEASURED_1)
        np.testing.assert_allclose(ex[8], e_m1)
        np.testing.assert_allclose(ex[9], t_m1)
        np.testing.assert_allclose(ex[10], s_m1)

        # Six trades covering VORB & VBreak2 across all three exit reasons (1=stop, 2=target->0, 3=timed).
        market = SimpleNamespace(E=np.array([
            [0, 950, 2], [1, 950, 2], [2, 950, 2],
            [3, 1140, 3], [4, 1140, 3], [5, 1140, 3],
        ], dtype=float))
        paths = np.array([
            [50, 1000, 0, 1], [50, 1000, 0, 2], [50, 1000, 0, 3],
            [50, 1200, 0, 1], [50, 1200, 0, 2], [50, 1200, 0, 3],
        ], dtype=float)
        expected = [6.85 + 0.0, 6.85 + 0.0, 6.85 + 0.57, 1.71 + 0.22, 1.71 + 0.0, 1.71 + 2.73]
        for idx, exp in enumerate(expected):
            self.assertAlmostEqual(studies.round_trip_ticks(market, studies.MEASURED_1, paths, np.array([idx])), exp)
        self.assertAlmostEqual(
            studies.round_trip_ticks(market, studies.MEASURED_1, paths, np.arange(6)),
            sum(expected) / len(expected),
        )

    def test_thresholds_interpolate_and_never_extrapolate(self):
        ladder = [{"round_trip_ticks": x, "mean": cash, "pass_rate": 0.5 - x / 100, "p_ruin": x / 100}
                  for x, cash in ((0.0, 100.0), (12.0, 40.0), (14.0, -20.0))]
        found = studies.operating_thresholds(ladder)
        self.assertEqual(found["half_cash_ticks"], 10.0)
        self.assertAlmostEqual(found["breakeven_ticks"], 12 + 2 * 40 / 60)
        self.assertAlmostEqual(found["at_marker"][10]["pass_rate"], 0.40)
        self.assertTrue(np.isnan(found["at_marker"][15]["mean"]))
        self.assertIsNone(studies.first_below([0, 5], [9, 8], 0))

    def test_observed_ticks_map_to_rungs_and_zones(self):
        self.assertEqual([studies.first_rung(x, True) for x in (-1.0, 4.5, 12.5, 27, np.nan)], [0, 6, 26, None, None])
        self.assertIsNone(studies.first_rung(12.5, False))
        self.assertEqual([studies.zone(x) for x in (10, 10.1, 15.1, np.nan)], ["run", "pause", "stop", "unmeasured"])


class LedgerTests(unittest.TestCase):
    def test_registering_twice_adds_nothing_and_a_new_design_does(self):
        def inputs(B):
            years = {(studies.SCORED[0], studies.MAIN_BLOCK): np.zeros((B, 1, 252))}
            return {"unadj_dev": SimpleNamespace(grid=SimpleNamespace(cutoff_utc=RESEARCH[1]), years=years)}

        arms = {arm: studies._setup(policy) for arm, policy in studies.q1_policies().items()}
        with tempfile.TemporaryDirectory() as folder:
            ledger = TrialLedger(Path(folder) / "trials.jsonl")
            trials = studies.register_trials(ledger, "Q1", arms, inputs(8), SHA)
            self.assertEqual(len(set(trials.values())), 21)
            self.assertEqual(studies.register_trials(ledger, "Q1", arms, inputs(8), "f" * 40), trials)
            self.assertEqual(len(studies.ledger_rows(ledger)), 1 + 21)
            for _ in range(2):  # a resumed study closes only what is still open
                studies.close_trials(ledger, trials, lambda arm: ({}, KEEP))
            rows = studies.ledger_rows(ledger)
            self.assertEqual((len(rows), rows[0]["n_trials"], rows[-1]["n_trials"]), (1 + 21 + 21, 36_380, 36_401))
            # A post-completion rerun (e.g. after a code change) registers fresh trials rather than silently reusing closed rows.
            rerun = studies.register_trials(ledger, "Q1", arms, inputs(8), "1" * 40)
            self.assertFalse(set(rerun.values()) & set(trials.values()))
            other = studies.register_trials(ledger, "Q1", arms, inputs(9), SHA)
            self.assertFalse(set(other.values()) & set(trials.values()))


class StudyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        grids = synthetic_grid("unadj_dev", 1), synthetic_grid("nt_backadj", 2)
        cls.inputs = studies.prepare_era_inputs(B=8, grids=grids)

    def test_quarantined_sessions_are_refused(self):
        with self.assertRaises(QuarantineError):
            studies.prepare_era_inputs(B=8, grids=(synthetic_grid("nt_backadj", 1, last_start="2025-08-15"),))

    def test_half_edge_shift_starts_with_the_first_scored_session(self):
        market = self.inputs["unadj_dev"]
        scored = np.array(market.grid.dates) >= "2020-05-26"
        self.assertEqual(market.h_pts.shape, (652, 4))
        self.assertTrue((market.h_pts[~scored] == 0).all() and (market.h_pts[scored] >= 0).all())
        self.assertEqual({key: years.shape for key, years in market.years.items()},
                         {(era, L): (8, 2, 252) for era in studies.SCORED for L in (21, 63)})

    def test_studies_checkpoint_and_render_a_clean_report(self):
        with tempfile.TemporaryDirectory() as folder:
            reports = Path(folder)
            physics = reports / "execution_physics.json"
            drift = reports / "drift_missing.json"
            # Verify raw drift stays absent/inaccessible while studies read outcome-blind execution_physics.v1.
            tbbo.write_execution_physics(
                reports / "empty_src.json" if (reports / "empty_src.json").write_text(json.dumps({"sessions": []})) else reports / "empty_src.json",
                physics,
            )
            (reports / "empty_src.json").unlink()
            with mock.patch.object(tbbo, "PHYSICS", physics), mock.patch.object(tbbo, "DRIFT", drift):
                ledger = TrialLedger(reports / "trials.jsonl")
                # Pre-SPD-082 legacy checkpoint (missing friction_version) must be invalidated and regenerated.
                legacy_q1_path = reports / studies.OUTPUTS["q1"]
                legacy_design = {k: v for k, v in studies.design(8).items() if k != "friction_version"}
                studies.write_json(legacy_q1_path, {"design": legacy_design, "rows": []})
                ran_after_legacy = False
                results = {}
                for name, run in (("q1", studies.run_q1_study), ("q2", studies.run_q2_study), ("q3", studies.run_q3_study)):
                    out = reports / studies.OUTPUTS[name]

                    def _exec(run_fn=run, nm=name):
                        nonlocal ran_after_legacy
                        if nm == "q1":
                            ran_after_legacy = True
                        return run_fn(self.inputs, ledger, SHA)

                    results[name] = studies.checkpoint(out, 8, _exec)
                    self.assertEqual(results[name]["design"]["friction_version"], studies.FRICTION_VERSION)
                    saved = studies.checkpoint(out, 8, lambda: self.fail("a finished study ran again"))
                    self.assertEqual(saved, results[name])
                self.assertTrue(ran_after_legacy)
                rows = studies.ledger_rows(ledger)
                # 21 Q1 + 15 Q2 + 19 Q3 = 55 synthetic trials -> 1 + 2 * 55 = 111 ledger entries -> 36,435 cumulative.
                self.assertEqual((len(rows), rows[-1]["n_trials"]), (1 + 2 * 55, 36_380 + 55))

                # 2 series x 9 worlds x 2 eras x L=21 (36), plus primary base L=63 x 2 eras (2) = 38 cells, for three fleets.
                for name, arms in (("q1", 21), ("q2", 15)):
                    self.assertEqual(len(results[name]["rows"]), arms * 3 * 38)
                    verdicts = {line["verdict"] for line in results[name]["summary"].values()}
                    self.assertLessEqual(verdicts, {KEEP, INSUFFICIENT, CHANGE})
                self.assertEqual(len(results["q1"]["rows"]), 2_394)
                self.assertEqual(len(results["q2"]["rows"]), 1_710)
                # 2 series x 2 eras x 3 fleets x (19 rungs + 5 half-edge fee rungs) = 288 Q3 rows.
                self.assertEqual(len(results["q3"]["rows"]), 288)
                self.assertEqual(len(results["q2"]["decomposition"]), 4)

                # Adding diagnostic measured_1/measured_6 to SCENARIOS must leave Q1/Q2 verdicts identical to the original 7-scenario set.
                orig_scenarios = {k: v for k, v in studies.SCENARIOS.items() if not k.startswith("measured_")}
                self.assertEqual(len(orig_scenarios), 7)
                with mock.patch.object(studies, "SCENARIOS", orig_scenarios):
                    l_orig = TrialLedger(reports / "trials_orig.jsonl")
                    q1_orig = studies.run_q1_study(self.inputs, l_orig, SHA)
                    q2_orig = studies.run_q2_study(self.inputs, l_orig, SHA)
                self.assertEqual(results["q1"]["summary"], q1_orig["summary"])
                self.assertEqual(results["q2"]["summary"], q2_orig["summary"])

                rung = {(row["rung"], row["era"], row["fleet"]): row for row in results["q3"]["rows"]
                        if row["series"] == "unadj_dev" and not row["half_edge"]}
                for era in studies.SCORED:
                    self.assertEqual(rung["ticks_0", era, "lucid"]["mean"], rung["fee_1.00", era, "lucid"]["mean"])
                    self.assertTrue(12 < rung["ticks_12", era, "lucid"]["round_trip_ticks"] < 24)
                    self.assertLess(rung["ticks_26_vorb", era, "lucid"]["round_trip_ticks"], 26.0)
                    self.assertTrue(0 < rung["measured_1", era, "lucid"]["round_trip_ticks"] < rung["measured_6", era, "lucid"]["round_trip_ticks"])
                    self.assertLess(
                        rung["measured_1_vorb_low", era, "lucid"]["round_trip_ticks"],
                        rung["measured_1_vorb_high", era, "lucid"]["round_trip_ticks"],
                    )

                (reports / "gate_a_c_receipt.json").write_text(json.dumps(GATE_AC))
                studies.write_json(reports / studies.OUTPUTS["gate-d"], studies.run_gate_d(*synthetic_tbbo(reports)))
                report = studies.generate_decision_report(reports, ledger)
                self.assertEqual((reports / studies.OUTPUTS["report"]).read_text(), report)
                self.assertIsNone(FORBIDDEN.search(report))
            for text in (
                "`BLOCKED_AWAITING_NT8_EXPORT`", "`UNCALIBRATED`", "36,380", "36,435", ledger.verify_chain(),
                "`fixed_2000_r500`", "`0.20/fixed_$400`", "`ticks_26_vorb`", "2026-08-01Z",
                "Measured per-leg slippage (Jan–May 2026 archive", "`measured_1`", "`measured_1_vorb_low`",
                "`measured_1_vorb_high`", "`measured_6`",
            ):
                self.assertIn(text, report)

            # generate_decision_report must fail closed (without writing out) on legacy, mixed-B, or incomplete receipts.
            orig_q1 = (reports / studies.OUTPUTS["q1"]).read_text()
            orig_q2 = (reports / studies.OUTPUTS["q2"]).read_text()
            orig_q3 = (reports / studies.OUTPUTS["q3"]).read_text()
            refused_out = reports / "refused_report.md"
            try:
                # 1. Legacy design missing friction_version
                bad_q1 = json.loads(orig_q1)
                bad_q1["design"].pop("friction_version")
                (reports / studies.OUTPUTS["q1"]).write_text(json.dumps(bad_q1))
                with self.assertRaises(ValueError):
                    studies.generate_decision_report(reports, ledger, out=refused_out)
                self.assertFalse(refused_out.exists())
                (reports / studies.OUTPUTS["q1"]).write_text(orig_q1)

                # 2. Mixed bootstrap count B across otherwise complete version-2 receipts
                bad_q2 = json.loads(orig_q2)
                bad_q2["design"] = studies.design(10)
                (reports / studies.OUTPUTS["q2"]).write_text(json.dumps(bad_q2))
                with self.assertRaises(ValueError):
                    studies.generate_decision_report(reports, ledger, out=refused_out)
                self.assertFalse(refused_out.exists())
                (reports / studies.OUTPUTS["q2"]).write_text(orig_q2)

                # 3. Missing required scenario row in q1 and missing measured rung in q3
                bad_q1_rows = json.loads(orig_q1)
                bad_q1_rows["rows"] = [r for r in bad_q1_rows["rows"] if r["scenario"] != "measured_1"]
                (reports / studies.OUTPUTS["q1"]).write_text(json.dumps(bad_q1_rows))
                with self.assertRaises(ValueError):
                    studies.generate_decision_report(reports, ledger, out=refused_out)
                self.assertFalse(refused_out.exists())
                (reports / studies.OUTPUTS["q1"]).write_text(orig_q1)

                bad_q3_rows = json.loads(orig_q3)
                bad_q3_rows["rows"] = [r for r in bad_q3_rows["rows"] if r["rung"] != "measured_6"]
                (reports / studies.OUTPUTS["q3"]).write_text(json.dumps(bad_q3_rows))
                with self.assertRaises(ValueError):
                    studies.generate_decision_report(reports, ledger, out=refused_out)
                self.assertFalse(refused_out.exists())
            finally:
                (reports / studies.OUTPUTS["q1"]).write_text(orig_q1)
                (reports / studies.OUTPUTS["q2"]).write_text(orig_q2)
                (reports / studies.OUTPUTS["q3"]).write_text(orig_q3)

            leak = {"status": "FAIL", "checks": {"host": {"status": "192.0.2.1"}}}
            (reports / "gate_b_manifest.json").write_text(json.dumps(leak))
            with self.assertRaises(ValueError):
                studies.generate_decision_report(reports, ledger)


if __name__ == "__main__":
    unittest.main()
