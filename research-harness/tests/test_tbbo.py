"""Gate D: burst depletion, clock causality, window extraction, pinned fixtures and the live-calibration seam."""
import hashlib
import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from harness import tbbo
from harness.tbbo import (COVER_CLOCK, ENTRY_CLOCK, MS, NS, ROLL_DATES, ROLL_NS, SCHEMA, Tape,
                          build_execution_physics, calibrate_latency_bands, ct_ns, extract_tbbo_windows,
                          fixed_clock_dates, in_windows, merge_windows, query_causal_quote, read_live_calibration,
                          run_spd011_fixture, run_spd032_fixture, signal_boundaries)

T0 = 1_767_325_151_990_557_349  # 2026-01-02 03:39:11.990557349Z, the audited MNQH6 burst
BUY, SELL = 1, -1


def stage_synthetic_archive(state):
    path = state / "inputs" / "post2023_archive_fixtures.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({
        "SPD032_PUBLISHED": {
            "fixed_clock": {"N": 4, "future_entry_k": 3, "future_cover_k": 2, "p95_abs_round_trip_ticks": 4.5},
            "vorb_l1_coverage": [],
        },
        "SPD011_PUBLISHED": {"N": 4, "filled_k": 2, "filled_market_pnl_ticks": 2.0,
                             "missed_market_pnl_ticks": 6.0, "missed_to_filled_ratio": 3.0},
        "MEASURED_1": {"fee": 1.0, "vorb_ticks": 6.5, "vbreak2_ticks": 1.5,
                       "vorb_timed_ticks": 0.5, "vbreak2_timed_ticks": 2.5,
                       "vorb_stop_ticks": 0.0, "vbreak2_stop_ticks": 0.25},
        "MEASURED_6": {"fee": 1.0, "vorb_ticks": 7.5, "vbreak2_ticks": 2.0,
                       "vorb_timed_ticks": 0.75, "vbreak2_timed_ticks": 3.0,
                       "vorb_stop_ticks": 0.25, "vbreak2_stop_ticks": 0.5},
        "VORB_P90": 24,
        "MEASURED_1_VORB_LOW": 2.0,
        "MEASURED_1_VORB_HIGH": 11.0,
    }))
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    path.with_suffix(".json.sha256").write_text(f"{digest}  {path.name}\n")
    return path


def use_synthetic_archive(case, state=None):
    if state is None:
        state = Path(case.enterContext(tempfile.TemporaryDirectory()))
    case.enterContext(mock.patch.dict(os.environ, HARNESS_STATE=str(state)))
    return stage_synthetic_archive(state)


def synthetic_deployment_receipt(**overrides):
    return json.dumps({
        "candidate_commit": "a" * 40, "registration_sha256": "b" * 64,
        "pack_id": "fixture", "strategy_sha256": "c" * 64, "mode": "standalone", "eval_mode": "same",
        "locked_params": {"stop": 40}, "execution_config": {"max_fills_per_day": 1},
        "max_units_per_slot": 1, "deployment_mode": "broker_sim",
        "frozen_utc": "2026-12-01T18:00:00Z", "calibration_start_utc": "2026-12-20T18:00:00Z",
        "sources": [{"firm": "lucid", "alias": "fixture", "bot": "FastEval50K", "build": "v48"}],
        **overrides,
    }, sort_keys=True).encode()


def synthetic_deployment_physics(receipt, *, tiers=("1-5", "6-19", "20-40"), fee=1.0, entry=1.2, exit_ticks=0.5):
    def stat(count, value):
        return tbbo._slip_summary([value] * count)

    sizes = {}
    for tier in ("1-5", "6-19", "20-40"):
        count = 30 if tier in tiers else 0
        sizes[tier] = {"distinct_signals": count, "total_contracts": count * int(tier.split("-")[0]),
                       "sufficient": bool(count), "entry_slip_ticks": stat(count, entry)}
    n = 30 * len(tiers)
    slots = {}
    for slot in ("VORB", "VBreak2", "Night"):
        count = n if slot == "VORB" else 0
        slots[slot] = {"distinct_signals": count, "sufficient": bool(count), "entry_slip_ticks": stat(count, entry),
                       "exit_slip_ticks": stat(count, exit_ticks)}
    return {
        "schema_version": "execution_physics.v2", "deployment_mode": json.loads(receipt)["deployment_mode"],
        "deployment_id": hashlib.sha256(receipt).hexdigest(), "v48_distinct_trades": n,
        "status": "CALIBRATED" if n else "UNCALIBRATED",
        "min_required": 30, "min_slot_required": 10, "min_bucket_required": 10,
        "leg_slippage_ticks": {"entry": stat(n, entry), "exit": stat(n, exit_ticks)},
        "slot_strata": slots, "size_strata": sizes, "latency_ms": {},
        "mean_verified_rt_fee_usd": fee if n else None, "verified_rt_fee_n": n,
    }


def windows(*prints):
    """Window columns from (ts_event, side, price, size, bid_px, ask_px, bid_sz, ask_sz) in file order."""
    frame = pd.DataFrame(list(prints), columns=["ts_event_ns", "side", "price", "size", "bid_px", "ask_px",
                                                "bid_sz", "ask_sz"])
    return frame.assign(raw_ordinal=range(len(frame)), ts_recv_ns=frame["ts_event_ns"])


def signals(*rows):
    return pd.DataFrame([("VORB", *row) for row in rows], columns=["sleeve", "date", "side", "entry_ns", "exit_ns"])


class BurstDepletionTests(unittest.TestCase):
    def test_real_tape_burst_empties_both_sides(self):
        frozen = (25606.75, 25607.00, 3, 8)
        tape = Tape(windows(
            (T0 - 5 * MS, "B", 25607.00, 1, 25606.75, 25607.00, 3, 9),
            (T0, "A", 25606.75, 3, *frozen),
            *[(T0, "B", 25607.00, 1, *frozen)] * 8,
        ))
        # Subtracting only the last print would still promise seven contracts on the ask and three on the bid.
        self.assertEqual(tape.deplete(9, 9, BUY), (7, None))
        self.assertEqual(tape.deplete(9, 9, SELL), (3, None))
        for side in (BUY, SELL):
            quote = query_causal_quote(tape, T0, "ts_event", side, 1)
            self.assertEqual((quote.residual_bid, quote.residual_ask), (0, 0))
            self.assertTrue(quote.unmodelable_without_MBP10)
            self.assertIsNone(quote.executable_px)

    def test_a_new_snapshot_in_the_same_nanosecond_starts_a_new_burst(self):
        tape = windows((T0, "B", 100.00, 10, 99.75, 100.00, 5, 10), (T0, "B", 100.25, 1, 100.00, 100.25, 4, 7))
        quote = query_causal_quote(tape, T0, "ts_event", BUY, 6)
        self.assertEqual((quote.status, quote.executable_px, quote.residual_ask), ("OK", 100.25, 6))

    def test_sweep_through_l1_is_unmodelable(self):
        tape = windows((T0, "B", 100.25, 2, 99.75, 100.00, 5, 50))
        buy = query_causal_quote(tape, T0, "ts_event", BUY, 1)
        self.assertEqual((buy.status, buy.residual_ask, buy.executable_px), ("UNMODELABLE_SWEPT_L1", 0, None))
        self.assertTrue(buy.unmodelable_without_MBP10)
        self.assertEqual(query_causal_quote(tape, T0, "ts_event", SELL, 5).executable_px, 99.75)

    def test_a_buy_printed_below_the_ask_is_ambiguous_for_buyers_only(self):
        tape = windows((T0, "B", 100.00, 1, 99.75, 100.25, 5, 5))
        self.assertEqual(query_causal_quote(tape, T0, "ts_event", BUY, 1).status, "UNMODELABLE_AMBIGUOUS_PRINT")
        self.assertEqual(query_causal_quote(tape, T0, "ts_event", SELL, 1).status, "OK")

    def test_crossed_and_auction_quotes_are_unmodelable(self):
        opening_cross = windows((T0, "N", 25500.00, 10, 25558.00, 25380.50, 4, 4))
        auction_in_burst = windows((T0, "N", 100.00, 1, 99.75, 100.00, 9, 9), (T0, "B", 100.00, 1, 99.75, 100.00, 9, 9))
        no_ask = windows((T0, "B", 100.00, 1, 99.75, np.nan, 9, 9))
        for tape in (opening_cross, auction_in_burst, no_ask):
            quote = query_causal_quote(tape, T0, "ts_event", BUY, 1)
            self.assertEqual(quote.status, "UNMODELABLE_CROSSED_OR_AUCTION")
            self.assertTrue(quote.unmodelable_without_MBP10)
            self.assertIsNone(quote.executable_px)

    def test_synchronized_accounts_share_one_book(self):
        tape = windows((T0, "B", 100.00, 3, 99.75, 100.00, 9, 10), (T0, "B", 100.00, 1, 99.75, 100.00, 9, 10))
        one_account = query_causal_quote(tape, T0, "ts_event", BUY, 4)
        two_accounts = query_causal_quote(tape, T0, "ts_event", BUY, 8)
        self.assertEqual((one_account.status, one_account.executable_px, one_account.residual_ask), ("OK", 100.00, 6))
        self.assertTrue(two_accounts.unmodelable_without_MBP10)
        self.assertIsNone(two_accounts.executable_px)


class CausalClockTests(unittest.TestCase):
    def test_a_record_still_in_flight_is_invisible_to_the_received_clock(self):
        tape = windows(
            (T0, "B", 100.00, 1, 99.75, 100.00, 9, 9),
            (T0 + 100, "B", 101.00, 1, 100.75, 101.00, 9, 9),
        ).assign(ts_recv_ns=[T0 + 50, T0 + 150])

        def ask_seen(clock_mode, **kwargs):
            return query_causal_quote(tape, T0 + 120, clock_mode, BUY, 1, **kwargs).executable_px

        self.assertEqual(ask_seen("ts_event"), 101.00)
        self.assertEqual(ask_seen("ts_recv"), 100.00)
        self.assertEqual(ask_seen("ts_event_plus_delay", feed_delay_ns=20), 101.00)
        self.assertEqual(ask_seen("ts_event_plus_delay", feed_delay_ns=21), 100.00)

    def test_stale_quotes_and_missing_windows_are_told_apart(self):
        tape = windows((T0, "B", 100.00, 1, 99.75, 100.00, 9, 9))
        for ts_ns, status in ((T0 - 1, "MISSING_WINDOW"), (T0 + 5 * NS, "OK"), (T0 + 5 * NS + 1, "STALE_QUOTE"),
                              (T0 + 61 * NS, "MISSING_WINDOW")):
            quote = query_causal_quote(tape, ts_ns, "ts_event", BUY, 1)
            self.assertEqual(quote.status, status)
            self.assertFalse(quote.unmodelable_without_MBP10)

    def test_a_reordered_tape_is_refused(self):
        tape = windows((T0, "B", 100.00, 1, 99.75, 100.00, 9, 9), (T0, "A", 99.75, 1, 99.75, 100.00, 9, 9))
        with self.assertRaises(ValueError):
            Tape(tape.iloc[::-1])


class ExtractionTests(unittest.TestCase):
    def test_overlapping_windows_merge(self):
        starts, ends = merge_windows([1100 * NS, 1000 * NS, 2000 * NS])
        self.assertEqual((starts // NS).tolist(), [940, 1940])
        self.assertEqual((ends // NS).tolist(), [1160, 2060])
        inside = in_windows(np.array([939, 940, 1050, 1160, 1161, 2000]) * NS, starts, ends)
        self.assertEqual(inside.tolist(), [False, True, True, True, False, True])

    def test_boundaries_follow_chicago_daylight_saving(self):
        def utc_ns(*moment):
            return int(datetime(*moment, tzinfo=timezone.utc).timestamp()) * NS

        grid = SimpleNamespace(dates=["2026-02-02", "2026-05-04"], dataset_id="synthetic")
        events = np.array([[0, 960, 2, -1, 0, 0, 0], [1, 1171, 3, 1, 0, 0, 0]], dtype=float)
        table = signal_boundaries(grid, events)
        self.assertEqual(table["sleeve"].tolist(), ["VORB", "VBreak2"])
        self.assertEqual(table["entry_ns"].tolist(), [utc_ns(2026, 2, 2, 15, 0), utc_ns(2026, 5, 4, 17, 31)])
        self.assertEqual(table["exit_ns"].tolist(), [utc_ns(2026, 2, 2, 17, 15), utc_ns(2026, 5, 4, 19, 30)])

    def test_fixed_clock_sample_is_the_pinned_96_dates(self):
        dates = fixed_clock_dates()
        self.assertEqual(len(dates), 99)
        self.assertEqual(len(set(dates) - set(ROLL_DATES)), 96)
        self.assertNotIn("2026-04-03", dates)

    def test_chunks_keep_file_order_front_month_and_windows(self):
        def chunk(*records):
            frame = pd.DataFrame(list(records), columns=["ts_event", "symbol"]).astype({"ts_event": "uint64"})
            frame = frame.assign(sequence=7, price=100.00, size=1, side="B", bid_px_00=99.75, ask_px_00=100.00,
                                 bid_sz_00=3, ask_sz_00=8)
            return frame.set_index(pd.Index(frame["ts_event"] + 500, name="ts_recv"))

        before, after = ROLL_NS - 10 * NS, ROLL_NS + 3600 * NS
        chunks = [
            chunk((before - 61 * NS, "MNQH6"), (before, "MNQH6"), (before, "MNQM6")),
            chunk((before, "MNQH6"), (ROLL_NS, "MNQH6"), (ROLL_NS, "MNQM6"), (after, "MNQM6")),
        ]
        store = SimpleNamespace(to_df=lambda **_: iter(chunks))
        databento = SimpleNamespace(DBNStore=SimpleNamespace(from_file=lambda source: store))
        with tempfile.TemporaryDirectory() as folder, mock.patch.dict(sys.modules, databento=databento):
            out = Path(folder) / "windows.parquet"
            receipt = extract_tbbo_windows([before, after], "unused.dbn", out)
            kept, schema = pq.read_table(out).to_pandas(), pq.read_schema(out)

        self.assertTrue(schema.equals(SCHEMA))
        self.assertEqual(receipt, {"records_streamed": 7, "rows_kept": 4, "windows": 2})
        self.assertEqual(kept["raw_ordinal"].tolist(), [1, 3, 5, 6])
        self.assertEqual(kept["symbol"].tolist(), ["MNQH6", "MNQH6", "MNQM6", "MNQM6"])
        self.assertEqual((kept["ts_recv_ns"] - kept["ts_event_ns"]).tolist(), [500] * 4)


class CalibrationTests(unittest.TestCase):
    def test_unsupported_sizes_are_counted_but_never_priced(self):
        entry, leave = ct_ns("2026-01-05", 960), ct_ns("2026-01-05", COVER_CLOCK)
        tape = windows(
            (entry - 10 * MS, "B", 100.00, 1, 99.75, 100.00, 9, 30),
            (entry + 50 * MS, "B", 100.25, 1, 100.00, 100.25, 9, 6),
        )
        bands = calibrate_latency_bands(tape, signals(("2026-01-05", 1, entry, leave), ("2026-03-17", 1, T0, T0)))
        self.assertEqual(set(bands["total_N"]), {1})  # the roll-date VORB signal is excluded
        outcomes = bands[["supported_k", "unmodelable_without_MBP10_k", "stale_k", "missing_k"]].sum(axis=1)
        self.assertEqual(outcomes.tolist(), bands["total_N"].tolist())

        cell = {(row["leg"], row["latency_ms"], row["size"]): row for row in bands.to_dict("records")}
        early, late = cell["entry", 0, 20], cell["entry", 100, 20]
        self.assertEqual((early["supported_k"], early["supported_only_median_ticks"]), (1, -1.0))
        self.assertEqual((late["supported_k"], late["unmodelable_without_MBP10_k"]), (0, 1))
        self.assertTrue(np.isnan(late["supported_only_p95_ticks"]))
        self.assertEqual(late["unconditional_l1_move_median_ticks"], 0.0)
        self.assertEqual(cell["scheduled_exit", 0, 1]["missing_k"], 1)


class PinnedFixtureTests(unittest.TestCase):
    def setUp(self):
        self.archive = use_synthetic_archive(self)

    def test_published_fixtures_hidden_before_input_access(self):
        self.assertEqual(tbbo.SPD011_PUBLISHED["missed_to_filled_ratio"], 3.0)
        self.assertEqual(tbbo.SPD032_PUBLISHED["fixed_clock"]["p95_abs_round_trip_ticks"], 4.5)
        self.archive.unlink()
        for flag in ("HARNESS_DEV_TRAIN", "HARNESS_PASS1_ONLY"):
            with mock.patch.dict(os.environ, {flag: "1"}):
                with self.assertRaises(PermissionError):
                    run_spd011_fixture(None, None)
                with self.assertRaises(PermissionError):
                    run_spd032_fixture(None, None, None)

    def test_archive_and_checksum_required_on_every_lookup(self):
        self.assertEqual(tbbo.archive_fixtures()["VORB_P90"], 24)
        checksum = self.archive.with_suffix(".json.sha256")
        checksum.unlink()
        with self.assertRaisesRegex(ValueError, "Missing"):
            tbbo.archive_fixtures()
        checksum.write_text("invalid")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            tbbo.archive_fixtures()
        self.archive.unlink()
        with self.assertRaisesRegex(ValueError, "Missing"):
            tbbo.archive_fixtures()

    def test_unreadable_archive_fails_closed(self):
        with mock.patch.object(Path, "read_bytes", side_effect=PermissionError):
            with self.assertRaises(PermissionError):
                tbbo.archive_fixtures()

    def test_spd032_future_buckets_and_coverage(self):
        prints, buckets = [], []
        for date in fixed_clock_dates():
            entry, cover = ct_ns(date, ENTRY_CLOCK), ct_ns(date, COVER_CLOCK)
            prints += [(entry + 100 * MS, "B", 100.25, 4, 100.00, 100.25, 9, 10)] * 2
            if date == "2026-01-06":  # one contract is left on the ask by 671 ms
                prints.append((entry + 600 * MS, "A", 100.00, 1, 100.00, 100.25, 9, 1))
            prints += [(entry + 900 * MS, "B", 101.25, 1, 101.00, 101.25, 9, 9),  # four ticks away, and too late
                       (cover + 50 * MS, "B", 100.25, 1, 100.00, 100.25, 9, 9)]
            buckets += [(entry // NS, 101.00, 101.25), (cover // NS, 100.00, 100.25)]
        vorb = signals(*((date, 1, ct_ns(date, ENTRY_CLOCK), ct_ns(date, COVER_CLOCK))
                         for date in ("2026-01-05", "2026-01-06", "2026-03-17")))
        with tempfile.TemporaryDirectory() as folder:
            bbo_1s = Path(folder) / "bbo.parquet"
            pq.write_table(pa.Table.from_pandas(pd.DataFrame(buckets, columns=["ts_sec", "bid_px", "ask_px"]), preserve_index=False), bbo_1s)
            result = run_spd032_fixture(windows(*prints), bbo_1s, vorb)

        self.assertEqual(result["fixed_clock"], {"N": 96, "future_entry_k": 96, "future_cover_k": 0,
                                                 "p95_abs_round_trip_ticks": 4.0})
        five = {row["basis"]: (row["k_671ms"], row["k_529_5ms"], row["k_paired"], row["N"])
                for row in result["vorb_l1_coverage"] if row["size"] == 5}
        self.assertEqual(five, {"raw": (1, 2, 1, 2), "last_print": (1, 2, 1, 2), "burst": (0, 0, 0, 2)})

    def test_spd011_missed_breakouts_out_earn_filled_limits(self):
        prints, rows = [], []
        for date, ask, next_print, exit_bid in (
            ("2026-01-05", 100.25, 99.75, 101.25),  # trades back through the 100.00 close: filled, +4 ticks
            ("2026-01-06", 101.00, 101.25, 111.00),  # runs away from it: missed, +40 ticks
        ):
            entry, leave = ct_ns(date, 960), ct_ns(date, COVER_CLOCK)
            prints += [
                (entry - 10 * MS, "B", 100.00, 1, 99.75, 100.00, 9, 9),
                (entry + 400 * MS, "B", ask, 1, ask - 0.25, ask, 9, 9),
                (entry + 900 * MS, "A", next_print, 1, next_print, next_print + 0.25, 9, 9),
                (leave + 100 * MS, "A", exit_bid, 1, exit_bid, exit_bid + 0.25, 9, 9),
            ]
            rows.append((date, 1, entry, leave))
        result = run_spd011_fixture(windows(*prints), signals(*rows))
        self.assertEqual((result["filled_k"], result["missed_k"]), (1, 1))
        self.assertEqual((result["filled_market_pnl_ticks"], result["missed_market_pnl_ticks"]), (4.0, 40.0))
        self.assertEqual(result["missed_to_filled_ratio"], 10.0)
        self.assertTrue(result["adverse_selection_confirmed"])


class DeploymentSnapshotTests(unittest.TestCase):
    def setUp(self):
        state = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.snapshot = state / "inputs/execution_physics_broker_sim.json"
        self.snapshot.parent.mkdir()
        self.receipt = synthetic_deployment_receipt()
        self.doc = synthetic_deployment_physics(self.receipt, tiers=("1-5",))
        self.enterContext(mock.patch.dict(os.environ, HARNESS_STATE=str(state), HARNESS_DEPLOYMENT_VALIDATION="1"))

    def read(self, doc, *, receipt=None, digest=None):
        payload = json.dumps(doc).encode()
        self.snapshot.write_bytes(payload)
        return tbbo._read_deployment_profile(self.snapshot, digest or hashlib.sha256(payload).hexdigest(),
                                              receipt or self.receipt)

    def test_qualified_coverage_and_adverse_rounding(self):
        for mode in ("broker_sim", "real_money"):
            receipt = synthetic_deployment_receipt(deployment_mode=mode)
            doc = synthetic_deployment_physics(receipt, tiers=("1-5",), fee=1.15, entry=1.1, exit_ticks=-2.5)
            self.assertEqual(self.read(doc, receipt=receipt),
                             {"rt_fee": 1.15, "entry_ticks": {"1-5": 2}, "exit_ticks": 0})
        doc = synthetic_deployment_physics(self.receipt)
        self.assertEqual(self.read(doc)["entry_ticks"], {"1-5": 2, "6-19": 2, "20-40": 2})
        with self.assertRaises(ValueError):
            self.read(synthetic_deployment_physics(self.receipt, tiers=()))
        doc["leg_slippage_ticks"]["exit"] = tbbo._slip_summary([])
        doc["slot_strata"]["VORB"]["exit_slip_ticks"] = tbbo._slip_summary([])
        with self.assertRaisesRegex(ValueError, "exit"):
            self.read(doc)

    def test_fee_and_latency_floor_and_pairing(self):
        for n in (0, 1, 9, 10, 31):
            stat = tbbo._slip_summary([10.] * n)
            disclosures = [
                {"verified_rt_fee_n": n},
                {"latency_ms": {"fill_latency": {"submit_to_fill": stat, "bar_close_to_fill": stat}}},
                *({"latency_ms": {"entry_dispatch": {stage: stat}}} for stage in tbbo._ENTRY_DISPATCH_STAGES),
            ]
            for change in disclosures:
                with self.subTest(n=n, change=change):
                    doc = self.doc | change
                    if n == 10:
                        self.assertEqual(self.read(doc)["rt_fee"], 1.0)
                    else:
                        with self.assertRaises(ValueError):
                            self.read(doc)
        suppressed = self.doc | {"verified_rt_fee_n": 0, "mean_verified_rt_fee_usd": None}
        tbbo._validate_deployment_physics(suppressed)
        with self.assertRaisesRegex(ValueError, "fees"):
            self.read(suppressed)
        ten = tbbo._slip_summary([10.] * 10)
        for lat in ({"entry_dispatch": {}}, {"entry_dispatch": {"unexpected": ten}},
                    {"fill_latency": {"submit_to_fill": ten}},
                    {"fill_latency": {"submit_to_fill": ten, "bar_close_to_fill": dict(ten, n=11)}},
                    {"entry_dispatch": {"barToSub": dict(ten, mean=float("nan"))}}):
            with self.subTest(lat=lat), self.assertRaises(ValueError):
                self.read(self.doc | {"latency_ms": lat})

    def test_no_small_activity_contracts_or_revealing_complements(self):
        for key, name in (("slot_strata", "VORB"), ("size_strata", "1-5")):
            for n in (0, 1, 9, 10, 20, 21, 29, 30):
                doc = synthetic_deployment_physics(self.receipt, tiers=("1-5",))
                group = doc[key][name]
                group.update(distinct_signals=n, sufficient=n >= 10, entry_slip_ticks=tbbo._slip_summary([]))
                if key == "size_strata":
                    group["total_contracts"] = n
                else:
                    group["exit_slip_ticks"] = tbbo._slip_summary([])
                with self.subTest(key=key, n=n):
                    if n in (0, 10, 20, 30):
                        tbbo._validate_deployment_physics(doc)
                    else:
                        with self.assertRaises(ValueError):
                            tbbo._validate_deployment_physics(doc)
            for metric in ("entry_slip_ticks", "exit_slip_ticks") if key == "slot_strata" else ("entry_slip_ticks",):
                doc[key][name][metric] = tbbo._slip_summary([1.] * 29)
                with self.assertRaisesRegex(ValueError, "Complementary"):
                    self.read(doc)
                doc[key][name][metric] = tbbo._slip_summary([])
        for tier, contracts in (("6-19", 1), ("1-5", 29), ("1-5", 151)):
            doc = synthetic_deployment_physics(self.receipt, tiers=("1-5",))
            doc["size_strata"][tier]["total_contracts"] = contracts
            with self.assertRaisesRegex(ValueError, "contract"):
                self.read(doc)

    def test_closed_contract_and_exact_receipt_binding(self):
        for change in ({"generated_utc": None}, {"total_booked_trades": 30}, {"source_sha256": "a" * 64},
                       {"deployment_mode": "unclassified"}, {"deployment_mode": "real_money"},
                       {"min_slot_required": 11}, {"min_required": 29}, {"verified_rt_fee_n": True},
                       {"deployment_id": "b" * 64}, {"mean_verified_rt_fee_usd": float("inf")}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.read(self.doc | change)
        for change in ({"max_units_per_slot": True}, {"candidate_commit": "a" * 39}, {"sources": []},
                       {"pack_id": "../elsewhere"}, {"strategy_sha256": "short"}, {"mode": "incumbent"},
                       {"eval_mode": "stock"},
                       {"sources": json.loads(self.receipt)["sources"] * 2},
                       {"execution_config": {}}, {"locked_params": []}, {"frozen_utc": "2026-12-21T18:00:00Z"},
                       {"calibration_start_utc": "2026-12-20T18:00:00"}):
            receipt = synthetic_deployment_receipt(**change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.read(synthetic_deployment_physics(receipt), receipt=receipt)
        with self.assertRaisesRegex(ValueError, "provenance"):
            self.read(self.doc, receipt=self.receipt + b" ")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            self.read(self.doc, digest="0" * 64)
        payload = b'{"verified_rt_fee_n":1,' + json.dumps(self.doc).encode()[1:]
        self.snapshot.write_bytes(payload)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            tbbo._read_deployment_profile(self.snapshot, hashlib.sha256(payload).hexdigest(), self.receipt)

    def test_legacy_diagnostics_and_restricted_modes(self):
        with mock.patch.dict(os.environ, HARNESS_DEPLOYMENT_VALIDATION="0"):
            drift = self.snapshot.parent / "drift.json"
            drift.write_text('{"sessions":[]}')
            raw = tbbo.read_live_calibration(drift)
            v1 = tbbo.write_execution_physics(drift, self.snapshot)
            self.assertEqual(tbbo.read_execution_physics(self.snapshot), v1)
            with self.assertRaises(PermissionError):
                self.read(self.doc)
            with self.assertRaises(ValueError):
                tbbo.read_execution_physics(self.snapshot)
        for legacy in (raw, v1):
            with self.assertRaisesRegex(ValueError, "v2"):
                self.read(legacy)
        for flag in ("HARNESS_DEV_TRAIN", "HARNESS_PASS1_ONLY", "HARNESS_PRIVATE_EXAM"):
            with self.subTest(flag=flag), mock.patch.dict(os.environ, {flag: "1"}):
                with self.assertRaises(PermissionError):
                    self.read(self.doc)
                with mock.patch.dict(os.environ, HARNESS_DEPLOYMENT_VALIDATION="0"):
                    for reader in (tbbo.read_live_calibration, tbbo.read_execution_physics, tbbo.build_execution_physics):
                        with self.assertRaises(PermissionError):
                            reader(self.snapshot)


class LiveCalibrationTests(unittest.TestCase):
    def test_empty_snapshot_is_uncalibrated(self):
        with tempfile.TemporaryDirectory() as folder:
            report = Path(folder) / "drift.json"
            report.write_text(json.dumps({"sessions": []}))
            live = read_live_calibration(report)
        self.assertEqual(live["status"], "UNCALIBRATED")
        self.assertEqual(live["v48_distinct_trades"], 0)
        self.assertEqual(live["min_required"], 30)

    def test_only_stamped_settled_v48_trades_count_and_only_once(self):
        def trade(signal_bar, status="MATCHED", settlement="CONFIRMED", qty=5):
            return {"slot": "VORB", "signalBar": signal_bar, "status": status, "settlement": settlement, "liveQty": qty}

        sessions = [
            {"alias": "a", "tradingDate": "2026-12-22", "trades": [trade("10:01")]},
            {"alias": "a", "tradingDate": "2026-12-28", "build": "v48", "trades": [
                trade("09:00", qty=5), trade("09:00", qty=5),  # one order, two fills
                trade("09:15", settlement="UNSETTLED"), trade("11:30", status="MISSED_BLOCKED")]},
            {"alias": "b", "tradingDate": "2026-12-28", "build": "v48", "trades": [
                trade("09:00", qty=5)]},  # synchronized sibling account on same signal -> must NOT double-count!
            {"alias": "a", "tradingDate": "2026-12-29", "trades": [trade("09:30")]},  # no build stamp
        ]
        with tempfile.TemporaryDirectory() as folder:
            report = Path(folder) / "drift.json"
            report.write_text(json.dumps({"sessions": sessions}))
            live = read_live_calibration(report)
            self.assertEqual(read_live_calibration(report, min_required=1)["status"], "CALIBRATED")
        self.assertEqual(live, {"status": "UNCALIBRATED", "total_booked_trades": 4, "v48_distinct_trades": 1,
                                "pre_v48_trades": 1, "unverified_trades": 2, "min_required": 30})

    def test_mixed_v48_plus_builds_qualify_and_pre_v48_rejected(self):
        def tr(bar, bot, build):
            return {"slot": "VORB", "signalBar": bar, "bot": bot, "build": build,
                    "status": "MATCHED", "settlement": "CONFIRMED", "liveQty": 5,
                    "entryVsNextOpenTicks": 1.0, "exitSlipTicks": 0.5, "liveExitReason": "FPX",
                    "liveActualFeeUSD": 5.0}

        sessions = [
            {"alias": "e1", "tradingDate": "2026-12-28", "bot": "FastEval50K", "trades": [tr("09:00", "FastEval50K", "v48")]},
            {"alias": "e1", "tradingDate": "2026-12-29", "bot": "FastEval50K", "trades": [tr("09:00", "FastEval50K", "v49")]},
            {"alias": "f1", "tradingDate": "2026-12-30", "bot": "FastFunded50K", "trades": [tr("09:00", "FastFunded50K", "v9")]},
            {"alias": "f1", "tradingDate": "2026-12-31", "bot": "FastFunded50K", "trades": [tr("09:00", "FastFunded50K", "v10")]},
            {"alias": "m1", "tradingDate": "2027-01-04", "bot": "FastEval50K_MFFU", "trades": [tr("09:00", "FastEval50K_MFFU", "v2")]},
            {"alias": "m2", "tradingDate": "2027-01-05", "bot": "FastFunded50K_MFFU", "trades": [tr("09:00", "FastFunded50K_MFFU", "v3")]},
            # Pre-v48/v9/v2 builds MUST be excluded!
            {"alias": "old1", "tradingDate": "2027-01-06", "bot": "FastEval50K", "trades": [tr("09:00", "FastEval50K", "v47")]},
            {"alias": "old2", "tradingDate": "2027-01-07", "bot": "FastFunded50K", "trades": [tr("09:00", "FastFunded50K", "v8")]},
            {"alias": "old3", "tradingDate": "2027-01-08", "bot": "FastEval50K_MFFU", "trades": [tr("09:00", "FastEval50K_MFFU", "v1")]},
        ]
        with tempfile.TemporaryDirectory() as folder:
            report = Path(folder) / "drift_mixed.json"
            report.write_text(json.dumps({"sessions": sessions}))
            live = read_live_calibration(report, min_required=6)
            self.assertEqual(live["v48_distinct_trades"], 6)
            self.assertEqual(live["unverified_trades"], 3)
            self.assertEqual(live["status"], "CALIBRATED")
            phys = build_execution_physics(report, min_required=6, min_slot_required=2, min_bucket_required=2, batch_size=6)
            self.assertEqual(phys["v48_distinct_trades"], 6)
            self.assertEqual(phys["status"], "CALIBRATED")
            self.assertEqual(set(phys["leg_slippage_ticks"].keys()), {"entry", "exit"})
            self.assertEqual(phys["leg_slippage_ticks"]["entry"]["n"], 6)
            self.assertEqual(phys["leg_slippage_ticks"]["exit"]["n"], 6)

    def test_cycle16_pooled_exit_batching_complementary_suppression_and_clock_gate(self):
        from harness.tbbo import write_execution_physics, read_execution_physics, _validate_execution_physics

        def make_signal(i, *, slot="VORB", qty=5, slip=1.0, exit_slip=0.5, reason="StopLoss",
                        bar="09:00", bound=25.0, sub_ms=420.0, bar_ms=520.0, ed=None, add_sib=False):
            day = (pd.Timestamp("2026-12-28") + pd.Timedelta(days=i)).strftime("%Y-%m-%d")
            tr = {
                "status": "MATCHED", "settlement": "CONFIRMED", "bot": "FastEval50K", "build": "v48",
                "slot": slot, "signalBar": bar, "liveQty": qty, "entryVsNextOpenTicks": slip,
                "exitSlipTicks": exit_slip, "liveExitReason": reason, "liveActualFeeUSD": float(qty),
                "submitToFillMs": sub_ms, "barCloseToFillMs": bar_ms,
                "clockOffsetMinMs": -bound if bound is not None else None,
                "clockOffsetMaxMs": bound if bound is not None else None,
                "clockOffsetBoundMs": bound,
            }
            if ed:
                tr["entryDispatchMs"] = dict(ed)
            rows = [{"alias": "e1", "tradingDate": day, "trades": [tr]}]
            if add_sib:
                rows.append({"alias": "e2", "tradingDate": day, "trades": [dict(tr)]})
            return rows

        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            out = tdp / "execution_physics.json"
            # 1. Sequential 0..45 trades produce strictly 2 distinct byte files (empty 0..29, batch 30..45).
            seen_bytes = set()
            sessions = []
            for k in range(1, 46):
                sessions.extend(make_signal(k, slot=("VORB" if k <= 15 else "VBreak2"), qty=(5 if k <= 15 else 10),
                                            reason=("StopLoss" if k % 2 else "ProfitTarget"),
                                            ed={"total": 18.0, "barToSub": 1.4}))
                drift = tdp / "drift.json"
                drift.write_text(json.dumps({"sessions": sessions}))
                write_execution_physics(drift, out)
                seen_bytes.add(out.read_bytes())
            self.assertEqual(len(seen_bytes), 2)
            doc = read_execution_physics(out)
            self.assertEqual(doc["v48_distinct_trades"], 30)
            self.assertEqual(doc["status"], "CALIBRATED")
            self.assertEqual(set(doc["leg_slippage_ticks"].keys()), {"entry", "exit"})
            self.assertEqual(doc["slot_strata"]["VORB"]["distinct_signals"], 15)
            self.assertTrue(doc["slot_strata"]["VORB"]["sufficient"])
            self.assertEqual(doc["slot_strata"]["VBreak2"]["distinct_signals"], 15)
            self.assertTrue(doc["slot_strata"]["VBreak2"]["sufficient"])
            self.assertEqual(doc["latency_ms"]["fill_latency"]["submit_to_fill"]["n"], 30)
            self.assertEqual(doc["latency_ms"]["entry_dispatch"]["total"]["n"], 30)

            # 2. 29 + 1 complementary suppression blocks singleton recovery on both size and slot views.
            s_29_1 = []
            for k in range(1, 31):
                s_29_1.extend(make_signal(k, slot=("VORB" if k <= 29 else "VBreak2"), qty=(5 if k <= 29 else 10),
                                          slip=(1.0 if k <= 29 else 7.0)))
            d_29_1 = tdp / "d_29_1.json"
            d_29_1.write_text(json.dumps({"sessions": s_29_1}))
            p_29_1 = build_execution_physics(d_29_1)
            self.assertEqual(p_29_1["size_strata"]["1-5"]["entry_slip_ticks"]["n"], 0)
            self.assertEqual(p_29_1["size_strata"]["6-19"]["entry_slip_ticks"]["n"], 0)
            self.assertEqual(p_29_1["slot_strata"]["VORB"]["entry_slip_ticks"]["n"], 0)
            self.assertEqual(p_29_1["slot_strata"]["VBreak2"]["entry_slip_ticks"]["n"], 0)

            # 3. Missing-exit sparse contributor (10 VBreak2 signals, only 1 measured exit) suppresses exit slip!
            s_sparse_x = []
            for k in range(1, 31):
                slot = "VORB" if k <= 20 else "VBreak2"
                ex_s = 0.5 if (slot == "VORB" or k == 21) else None
                s_sparse_x.extend(make_signal(k, slot=slot, exit_slip=ex_s))
            d_sx = tdp / "d_sx.json"
            d_sx.write_text(json.dumps({"sessions": s_sparse_x}))
            p_sx = build_execution_physics(d_sx)
            self.assertEqual(p_sx["slot_strata"]["VBreak2"]["exit_slip_ticks"]["n"], 0)
            self.assertEqual(p_sx["slot_strata"]["VORB"]["exit_slip_ticks"]["n"], 0)

            # 4. Out-of-range > 40 synchronized total excluded from 20-40; full-precision 50.00 vs 50.04 & 750ms clock gate.
            s_clk = []
            for k in range(1, 31):
                if k == 1:
                    s_clk.extend(make_signal(k, qty=30, add_sib=True, bound=50.0))   # 60 micros > 40, bound=50.00 OK
                elif k == 2:
                    s_clk.extend(make_signal(k, qty=5, bound=50.04))                 # 50.04 > 50.0 REJECTED
                elif k == 3:
                    s_clk.extend(make_signal(k, qty=5, bound=750.0))                 # 750.0 REJECTED
                else:
                    s_clk.extend(make_signal(k, qty=5, bound=25.0))                  # 27 trades OK
            d_clk = tdp / "d_clk.json"
            d_clk.write_text(json.dumps({"sessions": s_clk}))
            p_clk = build_execution_physics(d_clk)
            self.assertEqual(p_clk["size_strata"]["20-40"]["distinct_signals"], 0)
            self.assertEqual(p_clk["latency_ms"]["fill_latency"]["submit_to_fill"]["n"], 28)

            # 5. write_execution_physics rejects min_required=31 and replaces invalid legacy split-leg files.
            with self.assertRaises(ValueError):
                write_execution_physics(d_clk, tdp / "bad31.json", min_required=31)
            legacy_out = tdp / "legacy_split.json"
            legacy_doc = dict(p_clk)
            legacy_doc["leg_slippage_ticks"] = {
                "entry": p_clk["leg_slippage_ticks"]["entry"],
                "stop": p_clk["leg_slippage_ticks"]["exit"],
                "target": {"n": 0, "mean": None, "p50": None, "p95": None},
                "timed": {"n": 0, "mean": None, "p50": None, "p95": None},
            }
            legacy_out.write_text(json.dumps(legacy_doc))
            with self.assertRaises(ValueError):
                read_execution_physics(legacy_out)
            repaired = write_execution_physics(d_clk, legacy_out)
            self.assertEqual(set(repaired["leg_slippage_ticks"].keys()), {"entry", "exit"})
            _validate_execution_physics(read_execution_physics(legacy_out))

            # 6. Reader rejects diagnostic min_slot=1 file, sparse pooled exit suppressed,
            #    inconsistent empty/non-empty metadata rejected, missing barCloseToFillMs drops BOTH fill latencies!
            diag_29_1 = build_execution_physics(d_29_1, min_required=30, min_slot_required=1, min_bucket_required=1, batch_size=1)
            diag_path = tdp / "diag_min1.json"
            diag_path.write_text(json.dumps(diag_29_1))
            with self.assertRaises(ValueError):
                read_execution_physics(diag_path)

            s_sparse_pool = []
            for k in range(1, 31):
                s_sparse_pool.extend(make_signal(
                    k, slot="VORB", qty=5,
                    exit_slip=(1.25 if k == 1 else None),
                    bar_ms=(None if k == 2 else 520.0),
                ))
            d_sp = tdp / "d_sp.json"
            d_sp.write_text(json.dumps({"sessions": s_sparse_pool}))
            p_sp = build_execution_physics(d_sp)
            self.assertEqual(p_sp["leg_slippage_ticks"]["exit"]["n"], 0)
            self.assertEqual(p_sp["slot_strata"]["VORB"]["exit_slip_ticks"]["n"], 0)
            self.assertEqual(p_sp["latency_ms"]["fill_latency"]["submit_to_fill"]["n"], 29)
            self.assertEqual(p_sp["latency_ms"]["fill_latency"]["bar_close_to_fill"]["n"], 29)

            bad_empty = json.loads(json.dumps(read_execution_physics(tdp / "nonexistent.json")))
            bad_empty["slot_strata"]["VORB"]["entry_slip_ticks"] = {"n": 10, "mean": 1.0, "p50": 1.0, "p95": 1.0}
            with self.assertRaises(ValueError):
                _validate_execution_physics(bad_empty)
            bad_gen = dict(p_sp)
            bad_gen["generated_utc"] = {"nested": "bad"}
            with self.assertRaises(ValueError):
                _validate_execution_physics(bad_gen)

            # 7. exitVsExpectedTicks takes precedence (preserving 0.0) over exitSlipTicks; private timing fields rejected.
            s_fpx = []
            for k in range(1, 31):
                rows = make_signal(k, slot="VORB", qty=5, exit_slip=4.0)
                if k == 1:
                    rows[0]["trades"][0]["exitVsExpectedTicks"] = 0.0
                elif k == 2:
                    rows[0]["trades"][0]["exitVsExpectedTicks"] = 2.0
                elif k == 3:
                    rows[0]["trades"][0]["exitVsExpectedTicks"] = None
                s_fpx.extend(rows)
            d_fpx = tdp / "d_fpx.json"
            d_fpx.write_text(json.dumps({"sessions": s_fpx}))
            p_fpx = build_execution_physics(d_fpx)
            # k=1 -> 0.0, k=2 -> 2.0, k=3..30 -> 28 * 4.0 = 112.0 => mean = 114.0 / 30 = 3.8
            self.assertAlmostEqual(p_fpx["leg_slippage_ticks"]["exit"]["mean"], 3.8, places=6)
            for forbidden in ("fillToStopMs", "exitToFillMs", "missingWorkingStops"):
                bad_priv = json.loads(json.dumps(p_fpx))
                bad_priv[forbidden] = 1.0
                with self.assertRaises(ValueError):
                    _validate_execution_physics(bad_priv)

    def test_execution_physics_separates_broker_sim_and_real_money_modes(self):
        from datetime import date, timedelta
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)

            def _make_sessions(count, *, start_offset, mode=None):
                out = []
                for i in range(count):
                    day = (date(2027, 1, 1) + timedelta(days=start_offset + i)).isoformat()
                    sess = {
                        "tradingDate": day,
                        "bot": "FastEval50K",
                        "build": "v49",
                        "trades": [{
                            "slot": "VORB" if i % 2 == 0 else "VBreak2",
                            "status": "MATCHED",
                            "settlement": "CONFIRMED",
                            "signalBar": "09:00" if i % 2 == 0 else "11:30",
                            "liveEntryTime": f"{day} 09:00:00",
                            "liveQty": 1,
                            "entryVsNextOpenTicks": 1.0,
                            "exitVsExpectedTicks": 1.0,
                            "liveActualFeeUSD": 1.0,
                        }],
                    }
                    if mode is not None:
                        sess["tradingMode"] = mode
                    out.append(sess)
                return out

            mixed = tdp / "mixed.json"
            mixed.write_text(json.dumps({
                "sessions": _make_sessions(15, start_offset=0, mode="broker_sim")
                + _make_sessions(15, start_offset=20, mode="real_money")
            }))
            with self.assertRaises(ValueError):
                build_execution_physics(mixed)
            sim_only = build_execution_physics(mixed, trading_mode="broker_sim")
            real_only = build_execution_physics(mixed, trading_mode="real_money")
            self.assertEqual(sim_only["status"], "UNCALIBRATED")
            self.assertEqual(sim_only["v48_distinct_trades"], 0)
            self.assertEqual(real_only["status"], "UNCALIBRATED")
            self.assertEqual(real_only["v48_distinct_trades"], 0)

            unlabeled = tdp / "unlabeled.json"
            unlabeled.write_text(json.dumps({"sessions": _make_sessions(30, start_offset=0, mode=None)}))
            strict_unlabeled = build_execution_physics(unlabeled, trading_mode="real_money")
            self.assertEqual(strict_unlabeled["status"], "UNCALIBRATED")
            self.assertEqual(strict_unlabeled["v48_distinct_trades"], 0)

            pure_sim = tdp / "pure_sim.json"
            pure_sim.write_text(json.dumps({"sessions": _make_sessions(30, start_offset=0, mode="broker_sim")}))
            cal = build_execution_physics(pure_sim, trading_mode="broker_sim")
            self.assertEqual(cal["status"], "CALIBRATED")
            self.assertEqual(cal["v48_distinct_trades"], 30)

            # Writer never reuses a prior broker_sim snapshot for real_money or unlabeled inputs.
            from harness.tbbo import write_execution_physics
            out = tdp / "mode_physics.json"
            w_sim = write_execution_physics(pure_sim, out, trading_mode="broker_sim")
            self.assertEqual((w_sim["status"], w_sim["v48_distinct_trades"]), ("CALIBRATED", 30))
            after_mixed = write_execution_physics(mixed, out, trading_mode="real_money")
            self.assertEqual((after_mixed["status"], after_mixed["v48_distinct_trades"]), ("UNCALIBRATED", 0))
            write_execution_physics(pure_sim, out, trading_mode="broker_sim")
            after_unlabeled = write_execution_physics(unlabeled, out, trading_mode="real_money")
            self.assertEqual((after_unlabeled["status"], after_unlabeled["v48_distinct_trades"]), ("UNCALIBRATED", 0))
            write_execution_physics(pure_sim, out, trading_mode="broker_sim")
            pure_real = tdp / "pure_real.json"
            pure_real.write_text(json.dumps({"sessions": _make_sessions(30, start_offset=0, mode="real_money")}))
            w_real = write_execution_physics(pure_real, out, trading_mode="real_money")
            self.assertEqual((w_real["status"], w_real["v48_distinct_trades"]), ("CALIBRATED", 30))
            self.assertNotEqual(w_sim["source_sha256"], w_real["source_sha256"])

            # Mixed-mode rejection runs before pending/unsettled filtering when trading_mode=None.
            for status, settlement, extra_mode in (
                ("PENDING", "CONFIRMED", "real_money"),
                ("MATCHED", "UNSETTLED", "real_money"),
                ("PENDING", "CONFIRMED", None),
            ):
                extra = _make_sessions(1, start_offset=50, mode=extra_mode)
                extra[0]["trades"][0]["status"] = status
                extra[0]["trades"][0]["settlement"] = settlement
                mixed_pending = tdp / f"mixed_{status}_{settlement}_{extra_mode}.json"
                mixed_pending.write_text(json.dumps({
                    "sessions": _make_sessions(30, start_offset=0, mode="broker_sim") + extra
                }))
                with self.assertRaises(ValueError):
                    build_execution_physics(mixed_pending)
                filtered = build_execution_physics(mixed_pending, trading_mode="broker_sim")
                self.assertEqual((filtered["status"], filtered["v48_distinct_trades"]), ("CALIBRATED", 30))

            # Idle sessions and model-only MISSED_* rows do not trigger false mixed-mode errors.
            missed_sess = _make_sessions(1, start_offset=60, mode=None)
            missed_sess[0]["trades"][0]["status"] = "MISSED_BLOCKED"
            idle_sess = {"tradingDate": "2027-03-05", "idle": True, "trades": []}
            with_misses = tdp / "with_misses.json"
            with_misses.write_text(json.dumps({
                "sessions": _make_sessions(30, start_offset=0, mode="broker_sim") + missed_sess + [idle_sess]
            }))
            miss_cal = build_execution_physics(with_misses)
            self.assertEqual((miss_cal["status"], miss_cal["v48_distinct_trades"]), ("CALIBRATED", 30))


if __name__ == "__main__":
    unittest.main()
