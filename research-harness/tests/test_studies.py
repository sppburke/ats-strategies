"""Study grids, trial registration and one small end-to-end run. Every price and quote is synthetic.

Run from the workspace root: scripts/sandbox.sh --mode=build -- python3 tests/test_studies.py -v
"""
import hashlib
import json
import os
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

from harness import data, datasets, fleet_sim as fleet, studies, tbbo
from harness.data import RESEARCH, BarGrid, QuarantineError
from harness.instruments import load_instrument, to_ticks
from harness.stats import CHANGE, INSUFFICIENT, KEEP, TrialLedger
from test_tbbo import use_synthetic_archive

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


class QuoteInputTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        folder = self.root / "data"
        folder.mkdir()
        windows, signals, buckets = synthetic_tbbo(folder)
        self.enterContext(mock.patch.multiple(data, STATE_ROOT=self.root, MNQ_PACK=self.root))
        self.enterContext(mock.patch.multiple(tbbo, WINDOWS=windows.rename(folder / tbbo.WINDOWS.name),
                                              BOUNDARIES=signals.rename(folder / tbbo.BOUNDARIES.name),
                                              BBO_1S=buckets, PHYSICS=self.root / "execution_physics.json"))
        self._publish_quotes()

    def _publish_quotes(self):
        (self.root / "HANDOFF_TO_LIVE_OPS.md").write_text("".join(
            f"{hashlib.sha256(path.read_bytes()).hexdigest()}  data/{path.name}\n"
            for path in (tbbo.WINDOWS, tbbo.BOUNDARIES)))

    def test_all_quote_clocks_checked_before_hash_or_payload(self):
        for path, columns in ((tbbo.WINDOWS, ("ts_event_ns", "ts_recv_ns")),
                              (tbbo.BOUNDARIES, ("entry_ns", "exit_ns", "date"))):
            original = path.read_bytes()
            frame = pd.read_parquet(path)
            for column in columns:
                with self.subTest(column=column):
                    bad = frame.copy()
                    bad.loc[len(bad) - 1, column] = "2026-08-01" if column == "date" else pd.Timestamp(RESEARCH[1]).value
                    bad.to_parquet(path, row_group_size=2, index=False)
                    with mock.patch.object(hashlib, "file_digest", side_effect=AssertionError("hashed payload")), \
                            mock.patch.object(pq, "read_table", side_effect=AssertionError("read payload")):
                        with self.assertRaisesRegex(QuarantineError, column):
                            datasets.verified_quote_hashes("phase1")
                        with self.assertRaisesRegex(QuarantineError, column):
                            studies.run_gate_d(tbbo.WINDOWS, tbbo.BOUNDARIES, tbbo.BBO_1S)
            path.write_bytes(original)

    def test_unbounded_quotes_and_raw_buckets_are_refused(self):
        windows = pd.read_parquet(tbbo.WINDOWS)
        next_open = pd.Timestamp(RESEARCH[0] + " 17:00", tz=data.CHICAGO)
        self.assertLess(next_open, pd.Timestamp(RESEARCH[1]))
        windows.assign(ts_event_ns=next_open.value).to_parquet(tbbo.WINDOWS)
        with self.assertRaisesRegex(QuarantineError, "ts_event_ns"):
            datasets.verified_quote_hashes("phase2")
        windows.to_parquet(tbbo.WINDOWS, write_statistics=False)
        with self.assertRaisesRegex(ValueError, "min/max"):
            datasets.verified_quote_hashes("phase2")
        windows.drop(columns="ts_recv_ns").to_parquet(tbbo.WINDOWS)
        with self.assertRaisesRegex(ValueError, "ts_recv_ns"):
            datasets.verified_quote_hashes("phase1")
        use_synthetic_archive(self)
        pq.write_table(pa.table({"ts_sec": [pd.Timestamp(RESEARCH[1]).value // tbbo.NS]}), tbbo.BBO_1S)
        with mock.patch.object(pq, "read_table", side_effect=AssertionError("read payload")):
            with self.assertRaisesRegex(QuarantineError, "ts_sec"):
                tbbo.run_spd032_fixture(windows, tbbo.BBO_1S, None)

    def test_all_reuses_only_a_current_gate_d_build_before_studies(self):
        use_synthetic_archive(self)
        folder = self.root / "data"
        for column, name in (("ts", data.UNADJ_DEV.name), ("time", data.NT_BACKADJ_DEV.name)):
            path = folder / name
            pq.write_table(pa.table({column: [pd.Timestamp("2026-01-05T15:00Z")]}), path)
            data._write_manifest_entry(folder / "MANIFEST.sha256", name, hashlib.sha256(path.read_bytes()).hexdigest())
        self.enterContext(mock.patch.object(studies, "REPORTS", self.root))
        with mock.patch.object(sys, "argv", ["studies", "gate-d"]), \
                mock.patch.object(studies, "_vorb_bracket_pnl_by_date", return_value={}):
            studies.main()
        receipt = self.root / studies.OUTPUTS["gate-d"]
        original = receipt.read_bytes()
        tbbo.BBO_1S.unlink()
        revised = pd.read_parquet(tbbo.WINDOWS)
        revised["bid_sz"] += 1
        self.enterContext(mock.patch.object(sys, "argv", ["studies", "all"]))
        self.enterContext(mock.patch.object(pq, "read_table", side_effect=AssertionError("read payload")))
        with mock.patch.object(studies, "checkpoint") as checkpoint, \
                mock.patch.object(studies, "generate_decision_report") as render:
            studies.main()
            self.assertEqual(checkpoint.call_count, 3)
            self.assertEqual(render.call_args.kwargs["gate_d"]["spd032"], json.loads(original)["spd032"])
            self.assertEqual(receipt.read_bytes(), original)

        self.enterContext(mock.patch.object(studies, "checkpoint", side_effect=AssertionError("started study")))
        receipt.unlink()
        with self.assertRaisesRegex(ValueError, "Missing Gate D"):
            studies.main()
        bad = json.loads(original)
        bad["spd032"] = {}
        studies.write_json(receipt, bad)
        with self.assertRaisesRegex(ValueError, "checksum"):
            studies.main()
        bad.pop("receipt_sha256")
        bad.pop("ladder")
        bad["receipt_sha256"] = studies.params_digest(bad)
        studies.write_json(receipt, bad)
        with self.assertRaisesRegex(ValueError, "schema"):
            studies.main()
        receipt.write_bytes(original)
        revised.to_parquet(tbbo.WINDOWS, index=False)
        self._publish_quotes()
        with self.assertRaisesRegex(ValueError, "Stale Gate D"):
            studies.main()


class GridTests(unittest.TestCase):
    def setUp(self):
        self.archive = use_synthetic_archive(self)

    def test_incomplete_measured_legs_cannot_inherit_default_costs(self):
        payload = json.loads(self.archive.read_bytes())
        for change in ({}, {"vorb_stop_ticks": float("nan")}):
            payload["MEASURED_1"].pop("vorb_stop_ticks", None)
            payload["MEASURED_1"].update(change)
            self.archive.write_text(json.dumps(payload))
            digest = hashlib.sha256(self.archive.read_bytes()).hexdigest()
            self.archive.with_suffix(".json.sha256").write_text(f"{digest}  {self.archive.name}\n")
            with self.assertRaisesRegex(ValueError, "per-leg costs"):
                _ = studies.MEASURED_1

    def test_pricing_rejects_changed_or_missing_archive_after_authorized_use(self):
        from harness import lucid_bridge
        self.assertEqual(lucid_bridge.MEASURED_1.vorb_ticks, 6.5)
        self.archive.write_text(self.archive.read_text().replace("6.5", "8.5"))
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            _ = studies.MEASURED_1
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            _ = lucid_bridge.MEASURED_1
        self.archive.unlink()
        with self.assertRaisesRegex(ValueError, "Missing"):
            _ = lucid_bridge.MEASURED_1
        self.assertEqual(studies.first_rung(3), 3)

    def test_development_denies_archive_even_after_authorized_use(self):
        from harness import lucid_bridge
        self.assertIs(lucid_bridge.MEASURED_1, studies.SCENARIOS["measured_1"])
        self.assertIs(studies.MEASURED_1, studies.q3_rungs()["measured_1"])
        for flag in ("HARNESS_DEV_TRAIN", "HARNESS_PASS1_ONLY"):
            with mock.patch.dict(os.environ, {flag: "1"}):
                for name in ("MEASURED_1", "MEASURED_6", "MEASURED_1_VORB_LOW", "MEASURED_1_VORB_HIGH",
                             "MEASURED_RUNGS", "VORB_P90", "SCENARIOS"):
                    with self.assertRaises(PermissionError):
                        getattr(studies, name)
                with self.assertRaises(PermissionError):
                    _ = lucid_bridge.MEASURED_1
                with self.assertRaises(PermissionError):
                    studies.q3_rungs()
                self.assertEqual(studies.first_rung(3), 3)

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
        tail = ticks.pop("ticks_24_vorb")
        self.assertEqual((tail.vorb_ticks, tail.vbreak2_ticks, tail.vorb_entry_only), (24, 0, True))
        self.assertEqual([(rung.vorb_ticks, rung.vbreak2_ticks) for rung in ticks.values()],
                         [(n, n) for n in (0, 1, 2, 3, 4, 6, 8, 10, 12)])
        self.assertEqual(set(measured), {"measured_1", "measured_1_vorb_low", "measured_1_vorb_high", "measured_6"})
        self.assertEqual({rung.fee for rung in measured.values()}, {1.0})
        self.assertEqual(
            (measured["measured_1"].vorb_ticks, measured["measured_1"].vbreak2_ticks,
             measured["measured_1"].vorb_timed_ticks, measured["measured_1"].vbreak2_timed_ticks,
             measured["measured_1"].vorb_stop_ticks, measured["measured_1"].vbreak2_stop_ticks),
            (6.5, 1.5, 0.5, 2.5, 0.0, 0.25),
        )
        self.assertEqual(
            (measured["measured_6"].vorb_ticks, measured["measured_6"].vbreak2_ticks,
             measured["measured_6"].vorb_timed_ticks, measured["measured_6"].vbreak2_timed_ticks,
             measured["measured_6"].vorb_stop_ticks, measured["measured_6"].vbreak2_stop_ticks),
            (7.5, 2.0, 0.75, 3.0, 0.25, 0.5),
        )
        self.assertEqual(measured["measured_1_vorb_low"].vorb_ticks, 2.0)
        self.assertEqual(measured["measured_1_vorb_high"].vorb_ticks, 11.0)
        for edge in ("measured_1_vorb_low", "measured_1_vorb_high"):
            self.assertEqual(
                (measured[edge].vbreak2_ticks, measured[edge].vorb_timed_ticks, measured[edge].vbreak2_timed_ticks,
                 measured[edge].vorb_stop_ticks, measured[edge].vbreak2_stop_ticks),
                (1.5, 0.5, 2.5, 0.0, 0.25),
            )


class RuleTests(unittest.TestCase):
    def setUp(self):
        use_synthetic_archive(self)

    def test_one_micro_account_skips_unfilled_and_overlapping_signals(self):
        E = np.array([[0, 950, 2], [0, 960, 3], [0, 1200, 3], [1, 950, 2], [2, 950, 2]], dtype=float)
        paths = np.array([[50, 1000], [50, 1010], [50, 1290], [0, 0], [50, 1000]], dtype=float)
        self.assertEqual(studies.one_micro_trades(E, paths).tolist(), [0, 2, 4])

    def test_round_trip_ticks_vorb_entry_only_never_charges_exit_slip(self):
        market = SimpleNamespace(E=np.array([[0, 950, 2], [1, 1140, 3]], dtype=float))
        paths = np.array([[50, 1000, 0, 1], [50, 1200, 0, 1]], dtype=float)  # why=1 (stop, not target=2)
        tail = studies.q3_rungs()["ticks_24_vorb"]
        self.assertEqual(studies.round_trip_ticks(market, tail, paths, np.array([0])), 24.0)
        self.assertEqual(studies.round_trip_ticks(market, tail, paths, np.array([0, 1])), 12.0)

    def test_leg_slip_arrays_and_round_trip_ticks_per_leg(self):
        # Explicit 0.0 override must not fall back to entry ticks, and _leg_slip_arrays preserves defaults.
        e_m1, t_m1, s_m1 = studies._leg_slip_arrays(studies.MEASURED_1)
        np.testing.assert_allclose(e_m1, [0.0, 0.0, 6.5, 1.5])
        np.testing.assert_allclose(t_m1, [0.0, 0.0, 0.5, 2.5])
        np.testing.assert_allclose(s_m1, [0.0, 0.0, 0.0, 0.25])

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
        expected = [6.5 + 0.0, 6.5 + 0.0, 6.5 + 0.5, 1.5 + 0.25, 1.5 + 0.0, 1.5 + 2.5]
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
        self.assertEqual([studies.first_rung(x, True) for x in (-1.0, 4.5, 12.5, 27, np.nan)], [0, 6, 24, None, None])
        self.assertIsNone(studies.first_rung(12.5, False))
        self.assertEqual([studies.zone(x) for x in (10, 10.1, 15.1, np.nan)], ["run", "pause", "stop", "unmeasured"])


class LedgerTests(unittest.TestCase):
    def test_open_registration_from_before_instrument_terms_resumes_unchanged(self):
        # Historical open v2 and v3 registrations must stay intact and distinct under FRICTION_VERSION=4.
        legacy_v2 = {
            "policy": {
                "reserves_5": [2000., 2000., 2000., 2000., 0.], "min_request": 500.,
                "qualifying_days_req": 0, "payout_downtime_sessions": 1, "post_p5_close_firm": True,
                "sibling_closure_on_p5": True, "sync_law3_max_pause": 10, "f_min1_cap_frac": 0.2,
                "stuck_room_mode": 0, "stuck_room_fixed": 400., "stuck_room_mult": 5.,
                "internal_cost_per_micro": 2., "opening_wallet": 5000., "vps_monthly_usd": 50.,
                "tax_rate": 0.39, "tax_deduct_fees": True, "settlement_lag": 2, "canary_gate": True,
                "stagger": 3, "rebuy_cooldown": 3, "freeze_after_fails": 2, "freeze_sessions": 5,
                "stop_after_fails": 3, "inactivity_sessions": 21, "start_funded": False,
                "dual_book_payout_check": False, "f_day_cap_p1": 300., "f_day_cap_repeat": 300.,
                "f_risk1": 0.075, "f_risk2": 0.10,
            },
            "fleets": {"lucid": {"n_slots": 5, "lucid_eval_fee": 156.10},
                       "boxcar": {"n_slots": 5, "lucid_eval_fee": 145.},
                       "combined": {"n_slots": 10, "lucid_eval_fee": 156.10, "boxcar_eval_fee": 145.}},
            "B": 8, "seed": 20261222, "blocks": [21, 63], "horizon": 252, "friction_version": 2,
        }
        legacy_v3 = {**legacy_v2, "friction_version": 3}
        years = {(studies.SCORED[0], studies.MAIN_BLOCK): np.zeros((8, 1, 252))}
        inputs = {"unadj_dev": SimpleNamespace(grid=SimpleNamespace(cutoff_utc=RESEARCH[1]), years=years)}
        with tempfile.TemporaryDirectory() as folder:
            ledger = TrialLedger(Path(folder) / "trials.jsonl")
            ledger.seed_prior_trials()
            trial_v2 = ledger.preregister("Q1", "baseline", legacy_v2, "unadj_dev < 2026-08-01T00:00:00Z", SHA)
            trial_v3 = ledger.preregister("Q1", "baseline", legacy_v3, "unadj_dev < 2026-08-01T00:00:00Z", SHA)
            before = ledger.path.read_bytes()
            arms = {"baseline": studies._setup(studies.fleet_policy())}
            v4 = studies.register_trials(ledger, "Q1", arms, inputs, "f" * 40)
            self.assertNotIn(v4["baseline"], (trial_v2, trial_v3))
            after_v4 = ledger.path.read_bytes()
            self.assertTrue(after_v4.startswith(before))
            # Repeating registration under FRICTION_VERSION=4 resumes v4 cleanly without appending.
            self.assertEqual(studies.register_trials(ledger, "Q1", arms, inputs, "e" * 40), v4)
            self.assertEqual(ledger.path.read_bytes(), after_v4)
            studies.close_trials(ledger, v4, lambda arm: ({}, KEEP))
            rows = studies.ledger_rows(ledger)
            self.assertEqual(rows[1]["params"]["friction_version"], 2)
            self.assertEqual(rows[2]["params"]["friction_version"], 3)
            self.assertEqual(rows[3]["params"]["friction_version"], studies.FRICTION_VERSION)
            self.assertEqual([r["status"] for r in rows if r.get("trial_id") == trial_v2], ["PRE_REGISTERED"])
            self.assertEqual([r["status"] for r in rows if r.get("trial_id") == trial_v3], ["PRE_REGISTERED"])
            self.assertEqual([r["status"] for r in rows if r.get("trial_id") == v4["baseline"]],
                             ["PRE_REGISTERED", "COMPLETED"])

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


class PropExecutionTests(unittest.TestCase):
    @staticmethod
    def tape(n, price, end=4):
        bars = np.full((4, n, end + 1), price, dtype=float)
        events = np.column_stack((np.arange(n), np.tile([1, 1, 1, 3, 5, end], (n, 1)))).astype(float)
        return (*bars, np.full(n, end), np.full(n, 400.), np.arange(n + 1), events, np.zeros(n, np.int8),
                np.zeros(4), np.zeros(4), np.zeros(4), np.zeros((n, 4)))

    def test_legacy_phase1_fractional_pricing_and_fleet_cash(self):
        args = self.tape(24, 15000.)
        _, H, _, C, _, A, eo, E, _, entry, timed, stop, shift = args
        H[:, 3] = C[:, 3] = 15125.
        E[:, 4:] = (200, 0, 3)
        costs = (1.75, 2.69, 0.25)
        entry[1], timed[1], stop[1] = costs
        # Zero-shift real slippage stays strictly fill-anchored at $3,050 eval cash.
        ev_slip_only = fleet.precompute_generic_eval_outcomes(*args)
        np.testing.assert_array_equal(ev_slip_only.first[0], [3050., -2000., 1.])

        shift[:, 1] = 0.127
        P = fleet.precompute_generic_funded_paths(*args)
        ev = fleet.precompute_generic_eval_outcomes(*args)
        np.testing.assert_array_equal(P[0], [50., 3., 123.76299999999901, 3., 15000.5645, 15124.3275])
        # Uncapped dynamic target (20 micros, 307 ticks = 76.75 pts -> shifted 15077.3145) penetrated by 15125 -> $3,050.
        self.assertAlmostEqual(ev.first[0, 0], 3050.0)
        np.testing.assert_array_equal(ev.first[0, 1:], [-2000., 1.])
        policy = studies.fleet_policy(reserves=(2000.,) * 5, n_slots=5, dual_book_payout_check=True)
        out = fleet.simulate_fleet_batch(np.arange(24)[None, :], A, eo, E, P, ev, policy)
        np.testing.assert_array_equal(out[0], [
            2633.081705999978, 5022.894599999966, 0., 624.4, 50., 1715.4128939999869, 7633.081705999978,
            4843.9, 0., 0., 0., 0., 17., 10936.247999999905, 4., 0., 3., 0., 0., 0., 0., 0., 35.,
        ])
        # Valid intervening bar (high=15077.25 > unshifted 15077.1875, < shifted 15077.3145; close=15000) misses target.
        miss_args = self.tape(24, 15000.)
        miss_args[1][:, 3] = 15077.25
        miss_args[3][:, 3] = 15000.
        miss_args[7][:, 4:] = (200, 0, 3)
        miss_args[9][1], miss_args[10][1], miss_args[11][1] = costs
        miss_args[12][:, 1] = 0.127
        ev_miss = fleet.precompute_generic_eval_outcomes(*miss_args)
        self.assertAlmostEqual(ev_miss.first[0, 0], -69.48)
        np.testing.assert_array_equal(ev_miss.first[0, 1:], [-2000., 0.])
        # Finite native target (307 ticks) clamps submitted limit at unshifted 15077.1875 -> $3,044.92.
        cap_args = self.tape(24, 15000.)
        cap_args[1][:, 3] = cap_args[3][:, 3] = 15125.
        cap_args[7][:, 4:] = (200, 307, 3)
        cap_args[9][1], cap_args[10][1], cap_args[11][1] = costs
        cap_args[12][:, 1] = 0.127
        ev_cap = fleet.precompute_generic_eval_outcomes(*cap_args)
        self.assertAlmostEqual(ev_cap.first[0, 0], 3044.92)
        np.testing.assert_array_equal(ev_cap.first[0, 1:], [-2000., 1.])

    def test_six_hand_worked_trades_on_both_books(self):
        for symbol, price, dollars in (("MNQ", 15000., 0.50), ("MES", 5000., 1.25), ("MGC", 2567.7, 1.)):
            with self.subTest(symbol=symbol):
                spec = load_instrument(symbol)
                tick = spec.tick_size
                args = self.tape(6, price)
                O, H, L, C, end, A, eo, E = args[:8]
                L[0, 2] = 2567.4 if symbol == "MGC" else price - 3 * tick
                H[1, 2] = price + 6 * tick
                O[2, 3] = L[2, 3] = price - 8 * tick
                H[3, 2], L[3, 2] = price + 6 * tick, L[0, 2]
                C[4, 4] = H[4, 4] = price + 2 * tick
                end[5], E[5, 3] = 3, -1
                C[5, 3] = L[5, 3] = price - tick
                P = fleet.precompute_generic_funded_paths(*args, instrument=spec, max_micros=3)
                ev = fleet.precompute_generic_eval_outcomes(*args, instrument=spec, max_micros=3)
                deltas = np.array([-3, 5, -8, -3, 2, 1])
                np.testing.assert_array_equal(P[:, 1], [2, 2, 3, 2, 4, 3])
                np.testing.assert_array_equal(P[:, 2], deltas * tick)
                np.testing.assert_array_equal(P[:, 3], [1, 2, 1, 1, 3, 3])
                self.assertEqual(to_ticks(P[0, 5], tick), to_ticks(L[0, 2], tick))
                expected = 3 * (deltas * dollars - spec.fee_per_unit_rt)
                np.testing.assert_array_equal(ev.first[:, 0], expected)
                pol = studies.fleet_policy(start_funded=True, real_rt_fee=spec.fee_per_unit_rt)
                out = fleet.simulate_fleet_batch(np.arange(6)[:, None], A, eo, E, P, ev, pol)
                np.testing.assert_array_equal(out[:, fleet.FLEET_COLUMNS.index("retained_account_equity")], expected)
                target = fleet.precompute_generic_funded_paths(*args, instrument=spec, stop_first=False)
                self.assertEqual(target[3, 2], 5 * tick)

    def test_fractional_shift_and_whole_tick_distances(self):
        spec = load_instrument("MGC")
        args = self.tape(1, 2567.7)
        E, _, entry, timed, stop, shift = args[7:]
        E[0, 4], shift[0, 1], entry[1], timed[1], stop[1] = 10, 0.16, 1, 3, 2
        P = fleet.precompute_generic_funded_paths(*args, instrument=spec)
        self.assertEqual([to_ticks(px, 0.1) for px in P[0, 4:]], [25680, 25674])
        self.assertEqual(to_ticks(P[0, 2], 0.1), -6)
        for field in (E[:, 4], E[:, 5], entry, timed, stop):
            field[0] += 0.5
            for price in (fleet.precompute_generic_funded_paths, fleet.precompute_generic_eval_outcomes):
                with self.assertRaises(ValueError):
                    price(*args, instrument=spec)
            field[0] -= 0.5

    def test_incumbent_ambiguous_bar_target_first_sensitivity(self):
        args = self.tape(1, 100., end=1096)
        _, high, low, _, _, _, _, events, flags = args[:9]
        events[0, 1:] = (944, 2, 1, 4, 4, 0)
        flags[0] = 1
        high[0, 945], low[0, 945] = 102., 99.
        spec = load_instrument("MNQ")
        legacy = fleet.precompute_funded_paths(*args[:8], *args[9:])
        np.testing.assert_array_equal(legacy[0], [1., 945., -1., 1., 100., 99.])
        for first, expected in ((True, legacy), (False, [[1., 945., 1., 2., 100., 101.]])):
            paths = fleet.precompute_generic_funded_paths(*args, instrument=spec, stop_first=first)
            np.testing.assert_array_equal(paths, expected)
            ev = fleet.precompute_generic_eval_outcomes(*args, instrument=spec, stop_first=first)
            self.assertEqual(ev.first[0, 0], 8 * ((-2. if first else 2.) - 1.))
        np.testing.assert_array_equal(fleet.precompute_generic_funded_paths(*args, stop_first=False), legacy)

    def test_whole_tick_target_gaps_fill_at_the_limit(self):
        args = self.tape(2, 100.)
        O, H, L, C = args[:4]
        args[7][:, 5] = 4
        args[7][1, 3] = -1
        O[:, 3], H[:, 3], L[:, 3], C[:, 3] = [103., 97.], [104., 98.], [102., 96.], [103., 97.]
        spec = load_instrument("MES")
        paths = fleet.precompute_generic_funded_paths(*args, instrument=spec)
        np.testing.assert_array_equal(paths[:, 1:], [[3., 1., 2., 100., 101.], [3., 1., 2., 100., 99.]])
        ev = fleet.precompute_generic_eval_outcomes(*args, instrument=spec, max_micros=1)
        np.testing.assert_array_equal(ev.first[:, 0], [5. - spec.fee_per_unit_rt] * 2)
        legacy = fleet.precompute_generic_funded_paths(*args)
        np.testing.assert_array_equal(legacy[:, 5], [102., 98.])

    def test_dollar_risk_and_firm_limit_on_funded_replay(self):
        for symbol, contracts in (("MNQ", 40), ("MES", 20), ("MGC", 25)):
            with self.subTest(symbol=symbol):
                spec = load_instrument(symbol)
                args = self.tape(1, 5000.)
                _, H, _, C, _, A, eo, E = args[:8]
                E[0, 4:6] = (6, 0)
                H[0, 4] = C[0, 4] = 5000. + 10 * spec.tick_size
                P = fleet.precompute_generic_funded_paths(*args, instrument=spec)
                ev = fleet.precompute_generic_eval_outcomes(*args, instrument=spec)
                policy = studies.fleet_policy(start_funded=True, real_rt_fee=spec.fee_per_unit_rt)
                result = fleet.simulate_fleet_path(np.array([0]), A, eo, E, P, ev, policy)
                net = 10 * (spec.tick_size * spec.point_value) - spec.fee_per_unit_rt
                self.assertEqual(result.retained_account_equity, contracts * net)
                with self.assertRaisesRegex(ValueError, "execution terms"):
                    fleet.simulate_fleet_path(np.array([0]), A, eo, E, P, ev, policy, max_micros=3)

    def test_firm_and_news_ceiling_apply_to_both_event_types(self):
        args = self.tape(5, 15000., end=1155)
        E, flags = args[7:9]
        flags[:2] = 1
        E[:2, 1:] = (944, 2, 1, 400, 0, 0)
        args[-1][:, 2] = 0.18
        terms = dict(instrument=load_instrument("MNQ"), max_exit_m=1100,
                     news_flatten_m=np.array([980, 1155, 980, 1155, 0]))
        P = fleet.precompute_generic_funded_paths(*args, **terms)
        ev = fleet.precompute_generic_eval_outcomes(*args, **terms)
        np.testing.assert_array_equal(ev.cutoff_m, [980, 1096, 980, 1100, 0])
        np.testing.assert_array_equal(P[:, 1], ev.cutoff_m)
        self.assertEqual(ev.fills[4, 0], -1)

    def test_adjustment_provenance_survives_loaders(self):
        bars = pd.DataFrame({"time": [pd.Timestamp("2026-07-30 09:30")],
                             "ts": [pd.Timestamp("2026-07-30 14:29Z")],
                             **{col: [5000.] for col in data.OHLCV}})
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bars.parquet"
            bars.to_parquet(path)
            self.assertEqual(data.load_nt_backadj("research", path).price_adjustment, "back_adjusted")
            self.assertEqual(data.load_unadj_dev(path).price_adjustment, "unadjusted")
            for adjustment in ("back_adjusted", "unadjusted"):
                grid = data.load_instrument_bars(path, load_instrument("MES"), price_adjustment=adjustment)
                self.assertEqual(grid.price_adjustment, adjustment)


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
        use_synthetic_archive(self)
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
                # Legacy, version-2, and version-3 checkpoints must all be regenerated under FRICTION_VERSION=4.
                legacy_q1_path = reports / studies.OUTPUTS["q1"]
                legacy_design = {k: v for k, v in studies.design(8).items() if k != "friction_version"}
                studies.write_json(legacy_q1_path, {"design": legacy_design, "rows": []})
                stale_q2_path = reports / studies.OUTPUTS["q2"]
                studies.write_json(stale_q2_path, {"design": {**studies.design(8), "friction_version": 2}, "rows": []})
                stale_q3_path = reports / studies.OUTPUTS["q3"]
                studies.write_json(stale_q3_path, {"design": {**studies.design(8), "friction_version": 3}, "rows": []})
                ran_after_stale = set()
                results = {}
                for name, run in (("q1", studies.run_q1_study), ("q2", studies.run_q2_study), ("q3", studies.run_q3_study)):
                    out = reports / studies.OUTPUTS[name]

                    def _exec(run_fn=run, nm=name):
                        ran_after_stale.add(nm)
                        return run_fn(self.inputs, ledger, SHA)

                    results[name] = studies.checkpoint(out, 8, _exec)
                    self.assertEqual(results[name]["design"]["friction_version"], studies.FRICTION_VERSION)
                    saved = studies.checkpoint(out, 8, lambda: self.fail("a finished study ran again"))
                    self.assertEqual(saved, results[name])
                self.assertEqual(ran_after_stale, {"q1", "q2", "q3"})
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
                with mock.patch.object(studies, "_scenarios", return_value=orig_scenarios):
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
                    self.assertLess(rung["ticks_24_vorb", era, "lucid"]["round_trip_ticks"], 24.0)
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
                "`fixed_2000_r500`", "`0.20/fixed_$400`", "`ticks_24_vorb`", "2026-08-01Z",
                "Funded-path stops and fixed strategy targets (measured in the table below) stay anchored to the "
                "unshifted entry, while dynamic evaluation pass-line ceilings require the extra causal shift distance "
                "clamped by any unshifted strategy native target",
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
                # 1a. Legacy design missing friction_version
                bad_q1 = json.loads(orig_q1)
                bad_q1["design"].pop("friction_version")
                (reports / studies.OUTPUTS["q1"]).write_text(json.dumps(bad_q1))
                with self.assertRaises(ValueError):
                    studies.generate_decision_report(reports, ledger, out=refused_out)
                self.assertFalse(refused_out.exists())
                # 1b. Stale friction_version=2 and friction_version=3 receipts rejected without writing output
                for stale_ver in (2, 3):
                    bad_q1_stale = json.loads(orig_q1)
                    bad_q1_stale["design"]["friction_version"] = stale_ver
                    (reports / studies.OUTPUTS["q1"]).write_text(json.dumps(bad_q1_stale))
                    with self.assertRaises(ValueError):
                        studies.generate_decision_report(reports, ledger, out=refused_out)
                    self.assertFalse(refused_out.exists())
                (reports / studies.OUTPUTS["q1"]).write_text(orig_q1)

                # 2. Mixed bootstrap count B across otherwise complete current-version receipts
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
