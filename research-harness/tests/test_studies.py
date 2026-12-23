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
        fees = [rung for name, rung in rungs.items() if name.startswith("fee")]
        ticks = {name: rung for name, rung in rungs.items() if name.startswith("ticks")}
        self.assertEqual([(rung.fee, rung.vorb_ticks) for rung in fees], [(fee, 0) for fee in (1, 1.5, 2, 2.9, 3.3)])
        self.assertEqual({rung.fee for rung in ticks.values()}, {1})
        tail = ticks.pop("ticks_26_vorb")
        self.assertEqual((tail.vorb_ticks, tail.vbreak2_ticks, tail.vorb_entry_only), (26, 0, True))
        self.assertEqual([(rung.vorb_ticks, rung.vbreak2_ticks) for rung in ticks.values()],
                         [(n, n) for n in (0, 1, 2, 3, 4, 6, 8, 10, 12)])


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
                results = {}
                for name, run in (("q1", studies.run_q1_study), ("q2", studies.run_q2_study), ("q3", studies.run_q3_study)):
                    out = reports / studies.OUTPUTS[name]
                    results[name] = studies.checkpoint(out, 8, lambda: run(self.inputs, ledger, SHA))
                    saved = studies.checkpoint(out, 8, lambda: self.fail("a finished study ran again"))
                    self.assertEqual(saved, results[name])
                rows = studies.ledger_rows(ledger)
                self.assertEqual((len(rows), rows[-1]["n_trials"]), (1 + 2 * 51, 36_380 + 51))

                # 2 series x 7 worlds x 2 eras x L=21 (28), plus primary base L=63 x 2 eras (2) = 30 cells, for three fleets.
                for name, arms in (("q1", 21), ("q2", 15)):
                    self.assertEqual(len(results[name]["rows"]), arms * 3 * 30)
                    verdicts = {line["verdict"] for line in results[name]["summary"].values()}
                    self.assertLessEqual(verdicts, {KEEP, INSUFFICIENT, CHANGE})
                self.assertEqual(len(results["q2"]["decomposition"]), 4)
                rung = {(row["rung"], row["era"], row["fleet"]): row for row in results["q3"]["rows"]
                        if row["series"] == "unadj_dev" and not row["half_edge"]}
                for era in studies.SCORED:
                    self.assertEqual(rung["ticks_0", era, "lucid"]["mean"], rung["fee_1.00", era, "lucid"]["mean"])
                    self.assertTrue(12 < rung["ticks_12", era, "lucid"]["round_trip_ticks"] < 24)
                    self.assertLess(rung["ticks_26_vorb", era, "lucid"]["round_trip_ticks"], 26.0)

                (reports / "gate_a_c_receipt.json").write_text(json.dumps(GATE_AC))
                studies.write_json(reports / studies.OUTPUTS["gate-d"], studies.run_gate_d(*synthetic_tbbo(reports)))
                report = studies.generate_decision_report(reports, ledger)
                self.assertEqual((reports / studies.OUTPUTS["report"]).read_text(), report)
                self.assertIsNone(FORBIDDEN.search(report))
            for text in ("`BLOCKED_AWAITING_NT8_EXPORT`", "`UNCALIBRATED`", "36,380", "36,431", ledger.verify_chain(),
                         "`fixed_2000_r500`", "`0.20/fixed_$400`", "`ticks_26_vorb`", "2026-08-01Z"):
                self.assertIn(text, report)

            leak = {"status": "FAIL", "checks": {"host": {"status": "192.0.2.1"}}}
            (reports / "gate_b_manifest.json").write_text(json.dumps(leak))
            with self.assertRaises(ValueError):
                studies.generate_decision_report(reports, ledger)


if __name__ == "__main__":
    unittest.main()
