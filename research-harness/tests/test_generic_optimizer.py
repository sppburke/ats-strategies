"""Cross-asset execution, account and study regressions. Run with python3 tests/test_generic_optimizer.py."""

import calendar
import datetime as dt
import hashlib
import io
import json
import struct
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from harness import data, stats
from harness.account import DIRECT_ACCOUNT_COLUMNS, DirectAccountConfig, simulate_direct_account
from harness.fleet_sim import precompute_funded_paths
from harness.instruments import CalendarSpec, InstrumentSpec, load_calendar, load_instrument, round_trip_fee, to_ticks
from harness.optimizer import assert_causal_strategy, run_generic_study, simulate_generic_trades
from packs.example_orb.strategy import SLEEVES, generate_orb_events


class InstrumentTests(unittest.TestCase):
    def test_calendar_and_price_terms(self):
        for name, tick, value, overnight, start, length in [
                ("MNQ", .25, 2., True, 1020, 1380), ("ES", .25, 50., True, 1020, 1380),
                ("SPY_EQUITY", .01, 1., False, 570, 390)]:
            instrument = load_instrument(name)
            self.assertIsInstance(instrument, InstrumentSpec)
            self.assertEqual(instrument, load_instrument(data.ROOT / "configs" / "instruments" / f"{name}.json"))
            self.assertEqual((instrument.tick_size, instrument.point_value), (tick, value))
            calendar = load_calendar(instrument.calendar_name)
            self.assertIsInstance(calendar, CalendarSpec)
            self.assertEqual((calendar.overnight_session, calendar.open_minute_of_day()), (overnight, start))
            self.assertEqual(calendar.session_end("2024-11-22"), length)
            self.assertTrue(calendar.is_shortened("2024-11-29"))
            with self.assertRaises(ValueError):
                calendar.session_end("2024-12-25")

    def test_ticks_and_round_trip_fees(self):
        self.assertEqual(to_ticks(600.18, .01), 60018)
        self.assertEqual(to_ticks(-10., .25), -40)
        with self.assertRaises(ValueError):
            to_ticks(600.185, .01)
        self.assertEqual(round_trip_fee(load_instrument("MNQ"), 18000, 18200, 3), 3.)
        self.assertAlmostEqual(round_trip_fee(load_instrument("ES"), 5000, 5100, 2), 8.72)
        spy = load_instrument("SPY_EQUITY")
        self.assertAlmostEqual(round_trip_fee(spy, 500, 510, 100), 1. + 505 * 100 * .5 / 10000)
        self.assertEqual(round_trip_fee(spy, 500, 510, 100, fee_per_unit_rt=0., fee_bps_notional_rt=0.), 0.)

    @staticmethod
    def grid(name, *stamps):
        bars = pd.DataFrame({key: np.arange(len(stamps)) + 100. for key in data.OHLCV})
        return data.build_instrument_grid(pd.DatetimeIndex(stamps), bars, load_instrument(name))

    def test_equity_fridays_regular_hours_and_early_close(self):
        grid = self.grid("SPY_EQUITY", "2024-11-22 09:28", "2024-11-22 09:30", "2024-11-22 09:31",
                         "2024-11-22 16:00", "2024-11-22 16:01", "2024-11-23 11:00", "2024-11-29 13:00")
        self.assertEqual(grid.dates, ["2024-11-22", "2024-11-29"])
        self.assertEqual(grid.C.shape, (2, 391))
        np.testing.assert_array_equal(grid.session_end, [390, 210])
        np.testing.assert_array_equal(grid.is_shortened, [False, True])
        np.testing.assert_array_equal(np.argwhere(np.isfinite(grid.C)), [[0, 1], [0, 390], [1, 210]])
        np.testing.assert_array_equal(grid.C[np.isfinite(grid.C)], [102, 103, 106])
        with self.assertRaises(ValueError):
            self.grid("SPY_EQUITY", "2024-11-29 13:01")

    def test_cme_evening_belongs_to_following_session(self):
        grid = self.grid("ES", "2024-11-24 17:01", "2024-11-25 08:31", "2024-11-25 16:00",
                         "2024-11-25 16:01", "2024-11-25 17:01")
        self.assertEqual(grid.dates, ["2024-11-25", "2024-11-26"])
        self.assertEqual(grid.C.shape, (2, 1381))
        np.testing.assert_array_equal(np.argwhere(np.isfinite(grid.O)), [[0, 1], [0, 931], [0, 1380], [1, 1]])

    def test_quarantined_bar_refused_before_hours_filter(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "bars.csv"
            pd.DataFrame(dict(ts=["2026-07-31T13:30:00Z", data.RESEARCH[1]],
                              **{key: 100. for key in data.OHLCV})).to_csv(path, index=False)
            with self.assertRaises(data.QuarantineError):
                data.load_instrument_bars(path, load_instrument("SPY_EQUITY"))

            custom = Path(temp) / "custom_cutoff.csv"
            pd.DataFrame(dict(ts=["2024-03-08T14:30:00Z", "2024-03-08T15:30:00Z"],
                              **{key: 100. for key in data.OHLCV})).to_csv(custom, index=False)
            with self.assertRaises(data.QuarantineError):
                data.load_instrument_bars(custom, load_instrument("SPY_EQUITY"),
                                          horizon=("2024-03-08", "2024-03-08T15:00:00Z"))

            parity = Path(temp) / "parity_tail.csv"
            pd.DataFrame(dict(time=["2026-12-08 16:00:00", "2026-12-08 17:01:00"],
                              **{key: 5000. for key in data.OHLCV})).to_csv(parity, index=False)
            grid = data.load_instrument_bars(parity, load_instrument("ES"), time_col="time",
                                             timestamp_mode="close", horizon="parity")
            self.assertEqual(grid.dates, ["2026-12-08"])

    def test_mixed_dst_offset_csv_loads_cleanly(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "dst.csv"
            pd.DataFrame(dict(ts=["2024-03-08T09:30:00-05:00", "2024-03-11T09:30:00-04:00"],
                              **{key: 500. for key in data.OHLCV})).to_csv(path, index=False)
            grid = data.load_instrument_bars(path, load_instrument("SPY_EQUITY"))
            self.assertEqual(grid.dates, ["2024-03-08", "2024-03-11"])
            np.testing.assert_array_equal(np.argwhere(np.isfinite(grid.O)), [[0, 1], [1, 1]])

    def test_instrument_rejects_inverted_stress_fee_and_fractional_slippage(self):
        base = load_instrument("ES")
        with self.assertRaises(ValueError):
            replace(base, stress_fee_per_unit_rt=base.fee_per_unit_rt - 0.01)
        with self.assertRaises(ValueError):
            replace(base, default_slippage_ticks=0.5)

    @unittest.skipUnless(data.UNADJ_DEV.exists(), "MNQ development parquet is unavailable")
    def test_mnq_generic_grid_matches_every_legacy_bit(self):
        legacy = data.load_unadj_dev(drop_anomalies=False)
        grid = data.load_instrument_bars(data.UNADJ_DEV, load_instrument("MNQ"), dataset_id="unadj_dev")
        self.assertEqual(grid.dates, legacy.dates)
        for field in ("days", "O", "H", "L", "C", "V", "ref", "session_end", "is_shortened"):
            actual, expected = getattr(grid, field), getattr(legacy, field)
            self.assertEqual((actual.dtype, actual.shape), (expected.dtype, expected.shape))
            self.assertTrue(np.array_equal(actual.view(np.uint8), expected.view(np.uint8)), field)

    def test_phase3_instrument_configs_and_comex_metals_calendar(self):
        mes = load_instrument("MES")
        self.assertEqual(mes.effective_date, "2026-12-23")
        self.assertEqual(mes.calendar_name, "cme_equity_index")
        self.assertEqual((mes.tick_size, mes.point_value), (0.25, 5.0))
        self.assertEqual((mes.fee_per_unit_rt, mes.fee_bps_notional_rt, mes.stress_fee_per_unit_rt), (1.88, 0.0, 3.30))
        self.assertEqual((mes.default_slippage_ticks, mes.margin_per_unit, mes.margin_notional_frac), (1.0, 2796.05, 0.0))
        self.assertAlmostEqual(round_trip_fee(mes, 5500.0, 5510.0, 4), 7.52)

        mgc = load_instrument("MGC")
        self.assertEqual(mgc.effective_date, "2026-12-23")
        self.assertEqual(mgc.calendar_name, "cme_comex_metals")
        self.assertEqual((mgc.tick_size, mgc.point_value), (0.10, 10.0))
        self.assertEqual((mgc.fee_per_unit_rt, mgc.fee_bps_notional_rt, mgc.stress_fee_per_unit_rt), (2.58, 0.0, 4.50))
        self.assertEqual((mgc.default_slippage_ticks, mgc.margin_per_unit, mgc.margin_notional_frac), (2.0, 2481.60, 0.0))
        self.assertAlmostEqual(round_trip_fee(mgc, 2650.0, 2660.0, 3), 7.74)

        cal = load_calendar("cme_comex_metals")
        self.assertEqual((cal.first_date, cal.last_date), ("2023-05-15", "2026-12-08"))
        self.assertEqual((cal.timezone, cal.session_open_hhmm, cal.overnight_session, cal.regular_session_length_min),
                         ("America/Chicago", "17:00", True, 1380))
        self.assertEqual(len(cal.full_holidays), 9)
        self.assertEqual(len(cal.early_closes), 32)
        self.assertEqual(sum(1 for d in cal.early_closes if d <= data.RESEARCH[0]), 29)

        # Independently derive CME COMEX Metals full holidays & early closes from calendar rules.
        def nth(y, month, weekday, n):
            days = [w[weekday] for w in calendar.monthcalendar(y, month) if w[weekday]]
            return dt.date(y, month, days[n])

        def observed(day):
            return day + dt.timedelta(days={5: -1, 6: 1}.get(day.weekday(), 0))

        expected_full = {
            "2023-12-25",
            "2024-01-01", "2024-03-29", "2024-12-25",
            "2025-01-01", "2025-04-18", "2025-12-25",
            "2026-01-01", "2026-04-03",
        }
        expected_early = {}
        for y in range(2023, 2027):
            thanksgiving = nth(y, 11, 3, 3)
            for hol in (
                nth(y, 1, 0, 2), nth(y, 2, 0, 2), nth(y, 5, 0, -1),
                observed(dt.date(y, 6, 19)), observed(dt.date(y, 7, 4)),
                nth(y, 9, 0, 0), thanksgiving,
            ):
                iso = hol.isoformat()
                if cal.first_date <= iso <= cal.last_date:
                    expected_early[iso] = 1140 if hol.weekday() == 4 else 1230
            bf = thanksgiving + dt.timedelta(days=1)
            if cal.first_date <= bf.isoformat() <= cal.last_date:
                expected_early[bf.isoformat()] = 1185 if y == 2023 else 1245
            xmas_eve = dt.date(y, 12, 24)
            if xmas_eve.weekday() < 5 and xmas_eve != observed(dt.date(y, 12, 25)):
                if cal.first_date <= xmas_eve.isoformat() <= cal.last_date:
                    expected_early[xmas_eve.isoformat()] = 1185

        self.assertEqual(set(cal.full_holidays), expected_full)
        self.assertEqual(dict(cal.early_closes), expected_early)
        self.assertEqual(cal.session_end("2023-11-24"), 1185)
        self.assertEqual(cal.session_end("2024-11-29"), 1245)
        self.assertEqual(cal.session_end("2025-11-28"), 1245)
        self.assertEqual(cal.session_end("2026-11-27"), 1245)
        self.assertEqual(cal.session_end("2025-01-09"), 1380)
        self.assertFalse(cal.is_shortened("2025-01-09"))

        # Grid accepts MGC at 2023-11-24 12:45 CT and rejects 12:46 CT and full holiday 2024-12-25.
        ok = self.grid("MGC", "2023-11-24 12:45")
        self.assertEqual(ok.dates, ["2023-11-24"])
        self.assertEqual(int(ok.session_end[0]), 1185)
        with self.assertRaises(ValueError):
            self.grid("MGC", "2023-11-24 12:46")
        with self.assertRaises(ValueError):
            self.grid("MGC", "2024-12-25 10:00")

    def test_dormant_phase2_firm_contracts(self):
        firms_dir = data.ROOT / "configs" / "firms"
        mffu = json.loads((firms_dir / "myfundedfutures_50k.json").read_text(encoding="utf-8"))
        self.assertEqual(
            set(mffu.keys()),
            {"schema_version", "effective_date", "firm", "product", "dormant_phase",
             "provisional_fee", "provisional_cash_value_zero_basis", "eval", "funded", "strategy_v3_defaults"},
        )
        self.assertEqual(mffu["schema_version"], "1.0")
        self.assertEqual(mffu["effective_date"], "2026-12-23")
        self.assertEqual(mffu["firm"], "mffu")
        self.assertEqual(mffu["dormant_phase"], "phase2")
        self.assertIs(mffu["provisional_fee"], True)
        self.assertIs(mffu["provisional_cash_value_zero_basis"], True)

        ev = mffu["eval"]
        self.assertEqual(
            set(ev.keys()),
            {"fee_promo_usd", "fee_promo_as_of", "pass_profit_usd", "trailing_dd_usd", "floor_lock_usd",
             "max_micros", "published_rt_fee_usd", "eval_consistency_max_best_day_frac", "eval_min_trading_days"},
        )
        self.assertNotIn("eval_max_single_day_usd", ev)
        self.assertEqual(ev["fee_promo_usd"], 165.0)
        self.assertEqual(ev["fee_promo_as_of"], "2026-12-23")
        self.assertEqual(ev["pass_profit_usd"], 3000.0)
        self.assertEqual(ev["trailing_dd_usd"], 2000.0)
        self.assertEqual(ev["floor_lock_usd"], 100.0)
        self.assertEqual(ev["max_micros"], 30)
        self.assertEqual(ev["published_rt_fee_usd"], 1.90)
        self.assertEqual(ev["eval_consistency_max_best_day_frac"], 0.30)
        self.assertEqual(ev["eval_min_trading_days"], 4)

        fu = mffu["funded"]
        self.assertEqual(
            set(fu.keys()),
            {"buffer_usd", "trailing_dd_usd", "floor_lock_usd", "consistency_max_best_day_frac",
             "min_cycle_profit_usd", "min_request_usd", "trader_split", "max_funded_accounts",
             "tier1_news_restriction_min", "feed"},
        )
        self.assertEqual(fu["buffer_usd"], 2100.0)
        self.assertEqual(fu["trailing_dd_usd"], 2000.0)
        self.assertEqual(fu["floor_lock_usd"], 100.0)
        self.assertEqual(fu["consistency_max_best_day_frac"], 0.0)
        self.assertEqual(fu["min_cycle_profit_usd"], 500.0)
        self.assertEqual(fu["min_request_usd"], 500.0)
        self.assertEqual(fu["trader_split"], 0.90)
        self.assertEqual(fu["max_funded_accounts"], 3)
        self.assertEqual(fu["tier1_news_restriction_min"], 2)
        self.assertEqual(fu["feed"], "tradovate")

        sv3 = mffu["strategy_v3_defaults"]
        self.assertEqual(
            set(sv3.keys()),
            {"eval_class", "funded_class", "eval_bot_target_usd", "eval_risk_frac",
             "eval_daily_target_cap_usd", "eval_daily_target_cap_live_range_usd", "eval_daily_entry_stop_usd",
             "eval_max_entries_per_slot", "funded_preset", "funded_day_cap_usd", "funded_strategic_reserve_usd",
             "funded_enforce_tier1_news_blackout", "funded_tier1_news_pad_min", "funded_tier1_news_pad_min_range",
             "funded_news_schedule_valid_through", "safety_flat_ct"},
        )
        self.assertEqual(sv3["eval_class"], "FastEval50K_MFFU")
        self.assertEqual(sv3["funded_class"], "FastFunded50K_MFFU")
        self.assertEqual(sv3["eval_bot_target_usd"], 3035.0)
        self.assertEqual(sv3["eval_risk_frac"], 0.25)
        self.assertEqual(sv3["eval_daily_target_cap_usd"], 875.0)
        self.assertEqual(sv3["eval_daily_target_cap_live_range_usd"], [150.0, 890.0])
        self.assertEqual(sv3["eval_daily_entry_stop_usd"], 650.0)
        self.assertEqual(sv3["eval_max_entries_per_slot"], 1)
        self.assertEqual(sv3["funded_preset"], 21)
        self.assertEqual(sv3["funded_day_cap_usd"], 0.0)
        self.assertEqual(sv3["funded_strategic_reserve_usd"], 1500.0)
        self.assertIs(sv3["funded_enforce_tier1_news_blackout"], True)
        self.assertEqual(sv3["funded_tier1_news_pad_min"], 5)
        self.assertEqual(sv3["funded_tier1_news_pad_min_range"], [3, 30])
        self.assertEqual(sv3["funded_news_schedule_valid_through"], "2027-12-31")
        self.assertEqual(sv3["safety_flat_ct"], "15:05")

        # Existing BoxcarPrime dormant contract remains preserved with its provisional flags.
        boxcar = json.loads((firms_dir / "boxcarprime_50k.json").read_text(encoding="utf-8"))
        self.assertEqual(boxcar["firm"], "boxcar")
        self.assertIs(boxcar["provisional_fee"], True)
        self.assertIs(boxcar["provisional_post_payout5_reentry"], True)


class _TrackingRawFile(io.RawIOBase):
    """Unbuffered binary wrapper recording exact [start, end) byte intervals read from the OS handle."""

    def __init__(self, path: Path, log: list[tuple[int, int]]):
        self._fh = open(path, "rb", buffering=0)
        self._log = log

    def readable(self) -> bool:
        return True

    def seekable(self) -> bool:
        return True

    def tell(self) -> int:
        return self._fh.tell()

    def seek(self, offset: int, whence: int = io.SEEK_SET) -> int:
        return self._fh.seek(offset, whence)

    def read(self, size: int = -1) -> bytes:
        pos = self._fh.tell()
        chunk = self._fh.read(size)
        if chunk:
            self._log.append((pos, pos + len(chunk)))
        return chunk

    def readinto(self, b) -> int:
        pos = self._fh.tell()
        n = self._fh.readinto(b)
        if n:
            self._log.append((pos, pos + n))
        return n

    def close(self) -> None:
        try:
            self._fh.close()
        finally:
            super().close()


class ExtractInstrumentDevTests(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root = Path(td.name)

    def _track_opens(self, src: Path):
        opens: list[list[tuple[int, int]]] = []

        def opener(path: Path):
            log: list[tuple[int, int]] = []
            if Path(path) == src:  # The research loader also verifies the newly written output footer.
                opens.append(log)
            return _TrackingRawFile(Path(path), log)

        return opens, opener

    def test_parquet_exact_trailer_and_eligible_row_groups_only(self):
        src = self.root / "mes_split.parquet"
        dst = self.root / "phase3" / "mes_unadj_dev.parquet"
        manifest = self.root / "phase3" / "MANIFEST.sha256"

        pre_ts = [int(pd.Timestamp("2026-07-30T14:00:00Z").timestamp()),
                  int(pd.Timestamp("2026-07-31T20:00:00Z").timestamp())]
        post_ts = [int(pd.Timestamp("2026-08-03T14:00:00Z").timestamp()),
                   int(pd.Timestamp("2026-08-04T14:00:00Z").timestamp())]
        rg0 = pa.Table.from_pydict({"ts_sec": pa.array(pre_ts, type=pa.int64()),
                                    "open": [6000.0, 6001.0], "high": [6002.0, 6003.0],
                                    "low": [5999.0, 6000.0], "close": [6001.0, 6002.0], "volume": [10.0, 20.0]})
        rg1 = pa.Table.from_pydict({"ts_sec": pa.array(post_ts, type=pa.int64()),
                                    "open": [9999.0, 9998.0], "high": [9999.5, 9998.5],
                                    "low": [9998.5, 9997.5], "close": [9999.0, 9998.0], "volume": [99.0, 98.0]})
        with pq.ParquetWriter(src, rg0.schema) as writer:
            writer.write_table(rg0)
            writer.write_table(rg1)

        raw = src.read_bytes()
        footer_len, magic = struct.unpack("<I4s", raw[-8:])
        self.assertEqual(magic, b"PAR1")
        footer_start = len(raw) - footer_len - 8
        meta = pq.read_metadata(src)
        rg1_offsets = []
        for ci in range(meta.row_group(1).num_columns):
            col_meta = meta.row_group(1).column(ci)
            for off in (col_meta.dictionary_page_offset, col_meta.data_page_offset):
                if off is not None and off > 0:
                    rg1_offsets.append(off)
        rg1_start = min(rg1_offsets)
        self.assertLess(rg1_start, footer_start)

        opens, opener = self._track_opens(src)
        with patch.object(data, "_open_raw", side_effect=opener):
            res = data.extract_instrument_dev(
                src, "MES", dst, time_col="ts_sec", timestamp_mode="open",
                price_adjustment="unadjusted", manifest_path=manifest,
            )

        self.assertEqual(res["rows"], 2)
        self.assertEqual(res["sessions"], 2)
        self.assertEqual(res["last_date"], "2026-07-31")
        self.assertEqual(res["time_col"], "ts")
        self.assertEqual(res["sha256"], hashlib.sha256(dst.read_bytes()).hexdigest())
        self.assertIn(f"{res['sha256']}  {dst.name}", manifest.read_text(encoding="utf-8"))

        # Open #1 (metadata): strictly trailer + exact declared footer bytes (zero payload bytes).
        self.assertEqual(len(opens), 2)
        self.assertTrue(opens[0])
        self.assertTrue(all(s >= footer_start for s, _ in opens[0]), f"Metadata read escaped footer: {opens[0]}")
        # Open #2 (eligible row group 0): ZERO bytes read inside post-cutoff row group 1 [rg1_start, footer_start)!
        self.assertTrue(opens[1])
        for s, e in opens[1]:
            self.assertFalse(s < footer_start and e > rg1_start,
                             f"Read overlapped post-cutoff rg1 [{rg1_start}, {footer_start}): {(s, e)}")

        # Mixed row group spanning cutoff must raise ValueError with ZERO payload bytes read!
        mixed = self.root / "mes_mixed.parquet"
        pq.write_table(pa.concat_tables([rg0, rg1]), mixed)
        mixed_raw = mixed.read_bytes()
        m_flen, _ = struct.unpack("<I4s", mixed_raw[-8:])
        m_fstart = len(mixed_raw) - m_flen - 8
        opens_m, opener_m = self._track_opens(mixed)
        with patch.object(data, "_open_raw", side_effect=opener_m):
            with self.assertRaisesRegex(ValueError, "mixes pre- and post-cutoff"):
                data.extract_instrument_dev(mixed, "MES", self.root / "bad_mixed.parquet",
                                            time_col="ts_sec", timestamp_mode="open")
        self.assertEqual(len(opens_m), 1)
        self.assertTrue(all(s >= m_fstart for s, _ in opens_m[0]), f"Mixed RG touched payload: {opens_m[0]}")

        # Missing column statistics and string time_col must both raise ValueError with zero payload reads.
        no_stats = self.root / "no_stats.parquet"
        pq.write_table(rg0, no_stats, write_statistics=False)
        with self.assertRaisesRegex(ValueError, "lacks min/max statistics"):
            data.extract_instrument_dev(no_stats, "MES", self.root / "bad_ns.parquet",
                                        time_col="ts_sec", timestamp_mode="open")

        str_pq = self.root / "str_time.parquet"
        pd.DataFrame({"time": ["2026-07-30 09:30:00"], **{k: [6000.0] for k in data.OHLCV}}).to_parquet(str_pq, index=False)
        with self.assertRaisesRegex(ValueError, "unsupported Parquet"):
            data.extract_instrument_dev(str_pq, "MES", self.root / "bad_str.parquet",
                                        time_col="time", timestamp_mode="close")

        # Nested struct preceding ts_sec shifts physical Parquet leaf column index vs Arrow field index:
        # extractor must resolve physical leaf column by path and refuse mixed RG without touching payload!
        nested_pq = self.root / "mes_nested_mixed.parquet"
        nested_tbl = pa.Table.from_pydict({
            "instrument": pa.array([{"id1": 1, "id2": 2}, {"id1": 3, "id2": 4}],
                                   type=pa.struct([("id1", pa.int64()), ("id2", pa.int64())])),
            "ts_sec": pa.array([pre_ts[1], post_ts[0]], type=pa.int64()),
            "open": [6000.0, 9999.0], "high": [6001.0, 9999.5],
            "low": [5999.0, 9998.5], "close": [6000.5, 9999.0], "volume": [10.0, 99.0],
        })
        pq.write_table(nested_tbl, nested_pq)
        n_raw = nested_pq.read_bytes()
        n_flen, _ = struct.unpack("<I4s", n_raw[-8:])
        n_fstart = len(n_raw) - n_flen - 8
        opens_n, opener_n = self._track_opens(nested_pq)
        with patch.object(data, "_open_raw", side_effect=opener_n):
            with self.assertRaisesRegex(ValueError, "mixes pre- and post-cutoff"):
                data.extract_instrument_dev(nested_pq, "MES", self.root / "bad_nested.parquet",
                                            time_col="ts_sec", timestamp_mode="open")
        self.assertEqual(len(opens_n), 1)
        self.assertTrue(all(s >= n_fstart for s, _ in opens_n[0]), f"Nested mixed RG touched payload: {opens_n[0]}")

        # Naive timestamp Parquet extracts cleanly.
        naive_pq = self.root / "naive_ts.parquet"
        pd.DataFrame({"time": [pd.Timestamp("2026-07-30 09:30:00"), pd.Timestamp("2026-07-31 15:00:00")],
                      **{k: [6000.0, 6001.0] for k in data.OHLCV}}).to_parquet(naive_pq, index=False)
        res_n = data.extract_instrument_dev(naive_pq, "MES", self.root / "naive_out.parquet",
                                            time_col="time", timestamp_mode="close", price_adjustment="back_adjusted")
        self.assertEqual((res_n["rows"], res_n["sessions"], res_n["time_col"]), (2, 2, "time"))

    def test_csv_unbuffered_zero_post_cutoff_ohlcv_bytes_and_guards(self):
        cases = [
            (
                "mes_evening_open_trading_date_cutoff",
                "MES",
                "bar,time,open,high,low,close,volume\n"
                "1,2026-07-28 09:30:00.000,6000.00,6001.00,5999.00,6000.50,10\n"
                "2,2026-07-31 16:00:00.000,6001.00,6002.00,6000.00,6001.50,20\n"
                "3,2026-07-31 17:01:00.000,999999.00,999999.00,999999.00,999999.00,1\n",
                "time", "close", 2, 2,
            ),
            (
                "mgc_10byte_date_cutoff",
                "MGC",
                "time,open,high,low,close,volume\n"
                "2026-07-20 09:30:00,2600.0,2601.0,2599.0,2600.5,10\n"
                "2026-07-31 15:00:00,2601.0,2602.0,2600.0,2601.5,20\n"
                "2026-08-01,999999.0,999999.0,999999.0,999999.0,1\n",
                "time", "close", 2, 2,
            ),
            (
                "mgc_compact_8byte_iso_cutoff",
                "MGC",
                "time,open,high,low,close,volume\n"
                "2026-07-31 15:00:00,2601.0,2602.0,2600.0,2601.5,20\n"
                "20260801,999999.0,999999.0,999999.0,999999.0,1\n",
                "time", "close", 1, 1,
            ),
            (
                "empty_prior_cols_time_idx2",
                "MES",
                "c0,c1,time,open,high,low,close,volume\n"
                ",,2026-07-28 09:30:00,6000.00,6001.00,5999.00,6000.50,10\n"
                ",,2026-08-01,999999.00,999999.00,999999.00,999999.00,1\n",
                "time", "close", 1, 1,
            ),
            (
                "tz_aware_utc_cutoff",
                "MES",
                "ts,open,high,low,close,volume\n"
                "2026-07-31T20:00:00+00:00,6000.00,6001.00,5999.00,6000.50,10\n"
                "2026-08-01T00:00:00+00:00,999999.00,999999.00,999999.00,999999.00,1\n",
                "ts", "open", 1, 1,
            ),
        ]
        manifest = self.root / "csv_phase3" / "MANIFEST.sha256"
        for label, sym, body, tcol, tmode, exp_rows, exp_sess in cases:
            with self.subTest(case=label):
                src = self.root / f"{label}.csv"
                src.write_bytes(body.encode("utf-8"))
                sentinel_offset = body.encode("utf-8").index(b"999999")
                dst = self.root / "csv_phase3" / f"{label}.parquet"
                opens, opener = self._track_opens(src)
                with patch.object(data, "_open_raw", side_effect=opener):
                    res = data.extract_instrument_dev(
                        src, sym, dst, time_col=tcol, timestamp_mode=tmode,
                        price_adjustment="back_adjusted", manifest_path=manifest,
                    )
                self.assertEqual((res["rows"], res["sessions"]), (exp_rows, exp_sess))
                self.assertEqual(len(opens), 1)
                max_byte_read = max(e for _, e in opens[0])
                self.assertLessEqual(
                    max_byte_read, sentinel_offset,
                    f"{label}: read reached byte {max_byte_read} past OHLCV sentinel offset {sentinel_offset}",
                )
        # Manifest contains all 5 atomic entries with valid SHA-256 digests.
        mlines = [ln.strip() for ln in manifest.read_text(encoding="utf-8").splitlines() if ln.strip()]
        self.assertEqual(len(mlines), len(cases))

        # Guard rejections: ordered=False, non-monotonic timestamps, time_col after OHLCV, late/holiday bars & tmp cleanup.
        good_csv = self.root / "good.csv"
        good_csv.write_text("time,open,high,low,close,volume\n2026-07-30 09:30:00,2600,2601,2599,2600,10\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "ordered=True"):
            data.extract_instrument_dev(good_csv, "MGC", self.root / "unord.parquet", ordered=False)

        non_mono = self.root / "non_mono.csv"
        non_mono.write_text(
            "time,open,high,low,close,volume\n"
            "2026-07-30 09:35:00,2600,2601,2599,2600,10\n"
            "2026-07-30 09:30:00,2600,2601,2599,2600,10\n",
            encoding="utf-8",
        )
        with self.assertRaisesRegex(ValueError, "monotonically ordered"):
            data.extract_instrument_dev(non_mono, "MGC", self.root / "nm.parquet")

        bad_col_order = self.root / "bad_order.csv"
        bad_col_order.write_text("open,high,low,close,volume,time\n2600,2601,2599,2600,10,2026-07-30 09:30:00\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "must precede all OHLCV"):
            data.extract_instrument_dev(bad_col_order, "MGC", self.root / "bo.parquet")

        # Quoted CSV header or quoted data prefix must fail closed BEFORE reading post-cutoff OHLCV bytes!
        quoted_hdr = self.root / "quoted_hdr.csv"
        qhdr_body = (
            '"Contract, expiry",time,open,high,low,close,volume\n'
            'MES,2026-08-01,999999.00,999999.00,999999.00,999999.00,1\n'
        ).encode("utf-8")
        quoted_hdr.write_bytes(qhdr_body)
        qhdr_sentinel = qhdr_body.index(b"999999")
        opens_q, opener_q = self._track_opens(quoted_hdr)
        with patch.object(data, "_open_raw", side_effect=opener_q):
            with self.assertRaisesRegex(ValueError, "quoted CSV"):
                data.extract_instrument_dev(quoted_hdr, "MES", self.root / "qhdr.parquet")
        self.assertLessEqual(max(e for _, e in opens_q[0]), qhdr_sentinel)

        quoted_row = self.root / "quoted_row.csv"
        qrow_body = (
            "contract,time,open,high,low,close,volume\n"
            '"MES,Z6",2026-08-01,999999.00,999999.00,999999.00,999999.00,1\n'
        ).encode("utf-8")
        quoted_row.write_bytes(qrow_body)
        qrow_sentinel = qrow_body.index(b"999999")
        opens_qr, opener_qr = self._track_opens(quoted_row)
        with patch.object(data, "_open_raw", side_effect=opener_qr):
            with self.assertRaisesRegex(ValueError, "quoted CSV"):
                data.extract_instrument_dev(quoted_row, "MES", self.root / "qrow.parquet")
        self.assertLessEqual(max(e for _, e in opens_qr[0]), qrow_sentinel)

        # Late bar after MGC early close (2023-11-24 12:46 CT), regular-session late bar (2024-11-22 16:01 CT),
        # and full-holiday bar (2024-12-25) fail cleanly EVEN WHEN listed in `drop`, cleaning up tmp files!
        existing_dst = self.root / "keep_dst.parquet"
        existing_dst.write_bytes(b"PRIOR_SLICE")
        existing_man = self.root / "keep_man.sha256"
        existing_man.write_text("PRIOR_MANIFEST\n", encoding="utf-8")
        for tag, ts_bad, drop_days in (
            ("late_early_close", "2023-11-24 12:46:00", ()),
            ("late_early_close_dropped", "2023-11-24 12:46:00", ("2023-11-24",)),
            ("full_holiday", "2024-12-25 10:00:00", ()),
            ("full_holiday_dropped", "2024-12-25 10:00:00", ("2024-12-25",)),
            ("late_regular_close", "2024-11-22 16:01:00", ()),
        ):
            bad_cal = self.root / f"{tag}.csv"
            bad_cal.write_text(
                "time,open,high,low,close,volume\n"
                "2023-11-22 10:00:00,2600,2601,2599,2600,10\n"
                f"{ts_bad},2600,2601,2599,2600,10\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError, msg=tag):
                data.extract_instrument_dev(bad_cal, "MGC", existing_dst, drop=drop_days, manifest_path=existing_man)
            self.assertEqual(existing_dst.read_bytes(), b"PRIOR_SLICE")
            self.assertEqual(existing_man.read_text(encoding="utf-8"), "PRIOR_MANIFEST\n")
            self.assertEqual(list(self.root.glob("keep_dst.parquet.tmp.*")), [])


def trade(*bars, side=1, stop=4, target=8, exit_m=0, tick=.25, slip=0., shift=0.,
          relative=False, stop_first=True, touch=False):
    """Decision at minute one. Each OHLC tuple starts a new minute after the decision."""
    prices = np.full((4, 1, 2 + len(bars)), np.nan)
    prices[:, 0, 2:] = np.asarray(bars).T
    events = np.array([[0, 1, 1, side, stop, target, exit_m]])
    return simulate_generic_trades(*prices, np.array([1 + len(bars)]), events, tick, float(slip),
                                   np.array([[0., shift]]), relative, stop_first, touch)[0]


class ExecutionTests(unittest.TestCase):
    def test_decimal_stop_and_negative_price_target(self):
        p = trade((600.18, 600.18, 599.98, 600.10), tick=.01, stop=20, target=0)
        self.assertEqual((p[5], p[4]), (1, -.20))
        self.assertAlmostEqual(p[3], 599.98)
        p = trade((-10., -9.89, -10., -9.95), tick=.01, target=10)
        self.assertEqual((p[5], p[4]), (2, .10))
        self.assertAlmostEqual(p[3], -9.90)

    def test_touch_requires_opt_in_and_limits_never_slip(self):
        bar = (100., 102.25, 100., 101.)
        self.assertEqual(trade(bar, slip=1)[5], 4)
        np.testing.assert_array_equal(trade(bar, slip=1, touch=True)[2:6], [100.25, 102.25, 2., 2])
        self.assertEqual(trade((100, 100, 97.75, 99), side=-1)[5], 2)

    def test_stop_gap_and_ambiguous_priority_in_both_directions(self):
        for side in (1, -1):
            gap = 100 - side * 7
            p = trade((100, 100, 100, 100), (gap,) * 4, side=side, slip=1)
            self.assertEqual((p[3], p[4], p[5]), (gap - side * .25, -7.5, 1))
            both = (100, 103, 97, 101)
            for first, why, gain in [(True, 1, -1.25), (False, 2, 2.)]:
                p = trade(both, side=side, slip=1, stop_first=first)
                self.assertEqual((p[7], p[5], p[4]), (1, why, gain))

    def test_real_slip_reanchors_while_half_edge_stays_unshifted(self):
        # Real slippage re-anchors brackets to 100.25 -> target=102.25, stop=98.75.
        np.testing.assert_array_equal(
            trade((100, 102.5, 99.0, 101), stop=6, target=8, slip=1),
            [1, 2, 100.25, 102.25, 2.0, 2, 1.5, 0],
        )
        # Half-edge shift (absolute or relative) keeps brackets anchored at 100.25 and deducts 1.0 pt.
        for shift, relative in [(1., False), (.01, True)]:
            p = trade((100, 102.5, 99.0, 101), stop=6, target=8, shift=shift, relative=relative, slip=1)
            np.testing.assert_array_equal(p, [1, 2, 101.25, 102.25, 1.0, 2, 1.5, 0])
        p = trade((-100, -100, -102.25, -101.5), side=-1, stop=0, target=8, shift=.01, relative=True)
        np.testing.assert_array_equal(p, [1, 2, -101., -102., 1.0, 2, 0., 0])

        # Matched-order exit identity across stop, target, gap, scheduled, and session closes even when shift >= stop.
        for side in (1, -1):
            cases = [
                (((100, 103, 99.5, 101) if side > 0 else (100, 100.5, 97, 99),), dict(stop=4, target=8, exit_m=0)),
                (((100, 100.5, 98.5, 99.5) if side > 0 else (100, 101.5, 99.5, 100.5),), dict(stop=4, target=8, exit_m=0)),
                (((100, 100, 100, 100), (100 - side * 7,) * 4), dict(stop=4, target=8, exit_m=0)),
                (((100, 100.5, 99.5, 100.25), (100.25, 100.5, 99.5, 100.5)), dict(stop=4, target=8, exit_m=2)),
                (((100, 100.5, 99.5, 100.25),), dict(stop=4, target=8, exit_m=0)),
            ]
            for bars, kw in cases:
                base = trade(*bars, side=side, slip=1, shift=0., **kw)
                shifted = trade(*bars, side=side, slip=1, shift=2.0, **kw)  # 8 ticks > 4-tick stop
                np.testing.assert_array_equal(shifted[[0, 1, 3, 5, 6, 7]], base[[0, 1, 3, 5, 6, 7]])
                self.assertEqual(round(shifted[4] / 0.25), round(base[4] / 0.25) - 8)

        # Controlled five-point even-tick monotonicity fixture (st=100, -60-tick dip, close +20..+100 -> 10..50).
        stressed = []
        for gain in (20, 40, 60, 80, 100):
            p = trade((10000., 10000. + gain * 0.25, 10000. - 60 * 0.25, 10000. + gain * 0.25),
                      stop=100, target=0, tick=0.25, shift=0.5 * gain * 0.25)
            self.assertEqual(p[5], 4)
            stressed.append(round(p[4] / 0.25))
        self.assertEqual(stressed, [10, 20, 30, 40, 50])

    def test_nan_bars_scheduled_and_session_closes(self):
        missing, valid, later = (np.nan,) * 4, (100., 112., 88., 105.), (106., 108., 104., 107.)
        # Missing scheduled exit bar rolls causally forward to the next finite bar within the session.
        p = trade(missing, valid, missing, later, stop=0, target=0, exit_m=4, slip=2)
        np.testing.assert_array_equal(p, [1, 5, 100.5, 106.5, 6, 3, 0, 0])
        # Missing session endpoint bar refuses retrospective look-ahead close on an earlier bar.
        for scheduled in (0, 4):
            with self.assertRaisesRegex(ValueError, "Missing exit bar"):
                trade(missing, valid, missing, stop=0, target=0, exit_m=scheduled, slip=2)
        np.testing.assert_array_equal(trade(missing, valid, exit_m=2), np.zeros(8))
        with self.assertRaisesRegex(ValueError, "session_end"):
            trade(valid, exit_m=3)
        with self.assertRaises(ValueError):
            trade(valid, stop=1.5)
        with self.assertRaises(ValueError):
            trade(valid, slip=0.5)

    def test_mnq_whole_tick_parity_with_funded_paths(self):
        # Match the funded book's native VORB brackets. No path hits both orders.
        n = 6
        opens, H, L, C = np.full((4, n, 949), 18000.)
        H[0, 946], L[1, 946] = 18004., 17996.    # targets
        L[2, 947], H[3, 947] = 17997., 18003.    # stops
        C[4:, 948] = (18000.75, 17999.25)         # scheduled closes
        end, shifts = np.full(n, 948), np.zeros((n, 4))
        E = np.array([[d, 944, 2, (-1) ** d, 6, 12, 948] for d in range(n)], dtype=float)
        for slip in (0., 1., 2.):
            slips = np.full(4, slip)
            funded = precompute_funded_paths(opens, H, L, C, end, np.full(n, 100.), np.arange(n + 1),
                                              E, slips, slips, slips, shifts)
            paths = simulate_generic_trades(opens, H, L, C, end, E, .25, slip, shifts, False, True, False)
            self.assertTrue(paths[:, 0].all())
            self.assertFalse(paths[:, 7].any())
            np.testing.assert_array_equal(paths[:, 5], [2, 2, 1, 1, 3, 3])
            self.assertEqual(paths[:, [6, 1, 4, 5, 2, 3]].tobytes(), funded.tobytes())


class AccountTests(unittest.TestCase):
    def setUp(self):
        self.spy = load_instrument("SPY_EQUITY")
        self.cfg = DirectAccountConfig(opening_capital=1000., risk_frac_per_trade=.1,
                                       fee_per_unit_rt=0., fee_bps_notional_rt=0.)

    def account(self, trades, cfg=None, instrument=None, seq=((0,),)):
        # decision, side, flatten, entry, gross points, stop points
        events = np.array([[0, m, 1, s, 4, 8, 0] for m, s, *_ in trades])
        paths = np.array([[int(x > 0), x, o, o + s * pnl, pnl, 3, risk, 0]
                          for _, s, x, o, pnl, risk in trades])
        out = simulate_direct_account(seq, [0, len(events)], events, paths, [390],
                                      instrument or self.spy, cfg or self.cfg)
        return dict(zip(DIRECT_ACCOUNT_COLUMNS, out[0]))

    def test_annual_net_tax_conservation_and_futures_sizing(self):
        cfg = DirectAccountConfig(opening_capital=50_000., tax_rate=.25)
        # Risk permits 25. Margin permits 22, then 23 after the first gain.
        r = self.account([(1, 1, 4, 18000, 20, 10), (4, -1, 6, 18000, -5, 10)], cfg, load_instrument("MNQ"))
        profit = 22 * (20 * 2 - 1) + 23 * (-5 * 2 - 1)
        self.assertEqual(r["tax_escrow"], profit * .25)
        self.assertEqual(r["net_after_tax"], profit * .75)
        self.assertEqual(r["ending_equity"] + r["tax_escrow"], cfg.opening_capital + profit)
        self.assertEqual((r["trades"], r["worst_outlay"], r["max_drawdown"]), (2, 0, 253))

    def test_cash_rejects_shorts_and_requires_full_notional(self):
        with self.assertRaises(ValueError):
            DirectAccountConfig(account_type="cash")
        with self.assertRaises(ValueError):
            DirectAccountConfig(account_type="cash", allow_short=False, margin_notional_frac=0.5)
        with self.assertRaises(ValueError):
            DirectAccountConfig(account_type="other")
        cfg = replace(self.cfg, account_type="cash", allow_short=False)
        r = self.account([(1, -1, 5, 100, 10, 1), (2, 1, 6, 100, 10, 1)], cfg)
        self.assertEqual((r["trades"], r["net_after_tax"]), (1, 70.))

    def test_exact_float_boundaries_for_sizing_and_ruin(self):
        # ES: $50,000 * 0.45% = $225 exact risk budget for 18-tick ($225) stop -> 1 contract.
        es_cfg = DirectAccountConfig(opening_capital=50_000., risk_frac_per_trade=0.0045,
                                     fee_per_unit_rt=0., fee_bps_notional_rt=0.)
        r = self.account([(1, 1, 2, 5000., 2., 4.5)], es_cfg, load_instrument("ES"))
        self.assertEqual(r["trades"], 1)
        # SPY cash: exact boundary ratios for both small and large share counts.
        for cap, px, stop, max_u, expected in [
                (5_463.20, 546.32, 1.0, 100, 10),
                (102_000.0, 5.10, 0.04, 25_000, 20_000),
                (101_999.99, 5.10, 0.04, 25_000, 19_999),
                (134_400.0, 5.00, 0.07, 25_000, 19_200),
        ]:
            spy_cash = DirectAccountConfig(opening_capital=cap, risk_frac_per_trade=0.01 if max_u > 100 else 1.0,
                                           max_units=max_u, allow_short=False, account_type="cash",
                                           tax_rate=0.0, fee_per_unit_rt=0., fee_bps_notional_rt=0.)
            r = self.account([(1, 1, 2, px, 1., stop)], spy_cash, self.spy)
            self.assertAlmostEqual(r["net_after_tax"], float(expected))
        # Scheduled deadline at or before decision minute is rejected even if actual exit is later.
        E = np.array([[0, 2, 1, 1, 4, 8, 2]], dtype=float)
        P = np.array([[1., 5., 100., 101., 1., 3., 0.04, 0.]])
        with self.assertRaisesRegex(ValueError, "overnight"):
            simulate_direct_account([[0]], [0, 1], E, P, [390], self.spy, self.cfg)
        # SPY 1% drawdown limit on $10,000 hit cleanly after three decimal losses summing to $100.
        dd_cfg = DirectAccountConfig(opening_capital=10_000., risk_frac_per_trade=1.0, max_units=1,
                                     max_drawdown_frac=0.01, fee_per_unit_rt=0., fee_bps_notional_rt=0.)
        r = self.account([(1, 1, 2, 100., -30.80, 1.), (2, 1, 3, 100., -30.80, 1.),
                          (3, 1, 4, 100., -38.40, 1.), (4, 1, 5, 100., 500., 1.)], dd_cfg, self.spy)
        self.assertEqual((r["ruined"], r["trades"]), (1, 3))

    def test_notional_resizes_with_equity_and_price_and_charges_bps(self):
        r = self.account([(1, 1, 2, 100, 10, 1), (2, 1, 3, 200, 10, 1)])
        self.assertEqual(r["net_after_tax"], (20 + 12) * 10 * .7)
        cfg = replace(self.cfg, fee_per_unit_rt=None, fee_bps_notional_rt=None)
        r = self.account([(1, 1, 2, 100, 10, 1)], cfg)
        self.assertAlmostEqual(r["net_after_tax"], (200 - round_trip_fee(self.spy, 100, 110, 20)) * .7)

    def test_skip_unfilled_zero_risk_unaffordable_and_overlapping(self):
        r = self.account([(1, 1, 0, 100, 10, 1), (2, 1, 7, 100, 10, 0), (3, 1, 8, 3000, 10, 1),
                          (4, 1, 7, 100, 3, 40), (6, 1, 9, 100, 10, 1), (7, 1, 9, 100, 1, 40)])
        self.assertEqual((r["trades"], r["net_after_tax"]), (2, 5.6))

    def test_no_overnight_and_permanent_drawdown_latch(self):
        for end in (1, 391):
            with self.assertRaisesRegex(ValueError, "overnight"):
                self.account([(2, 1, end, 100, 1, 1)])
        for loss in (12.5, 55.):
            r = self.account([(1, 1, 2, 100, -loss, 1), (2, 1, 4, 100, 100, 1)], seq=[[0, 0, 0]])
            self.assertEqual((r["ruined"], r["trades"], r["tax_escrow"]), (1, 1, 0))
            self.assertEqual((r["worst_outlay"], r["net_after_tax"]), (20 * loss, -20 * loss))


def breakout_grid(instrument):
    """Twenty sessions with alternating sides, occasional losses and a two-sided bar."""
    calendar = load_calendar(instrument.calendar_name)
    length = calendar.regular_session_length_min
    first = 946 if calendar.overnight_session else 16
    tick = instrument.tick_size
    days = np.busday_offset("2024-01-22", np.arange(20))
    n = len(days)
    opens, H, L, C, V = np.full((5, n, length + 1), 500.)
    H[:, 1:first], L[:, 1:first] = 500 + 5 * tick, 500 - 5 * tick
    for d in range(n):
        side = (-1) ** d
        entry = 500 + side * 6 * tick
        move = -20 if d % 5 == 0 else 35
        final = entry + side * move * tick
        C[d, first], H[d, first], L[d, first] = entry, max(entry, 500), min(entry, 500)
        for bars in (opens, H, L, C):
            bars[d, first + 1:] = final
        opens[d, first + 1] = entry
        H[d, first + 1], L[d, first + 1] = max(entry, final), min(entry, final)
        if d == 7:
            H[d, first + 1], L[d, first + 1] = entry + 35 * tick, entry - 35 * tick
    return data.BarGrid(days.astype(np.int64), days.astype(str).tolist(), opens, H, L, C, V,
                        np.ones(n, dtype=np.int64), np.full(n, length), np.zeros(n, dtype=bool),
                        dataset_id="synthetic", cutoff_utc=data.RESEARCH[1], symbol=instrument.symbol,
                        price_adjustment="unadjusted")


def peek(grid, instrument, params):
    events = generate_orb_events(grid, instrument, params)
    events[:, 4] = np.rint(grid.C[events[:, 0], events[:, 1] + 1] / instrument.tick_size)
    return events


class StrategyTests(unittest.TestCase):
    def test_overnight_and_same_day_defaults_and_causal_boundary(self):
        for name, decision in [("ES", 946), ("MNQ", 946), ("SPY_EQUITY", 16)]:
            instrument = load_instrument(name)
            grid = breakout_grid(instrument)
            before = grid.C.copy()
            events = generate_orb_events(grid, instrument, {})
            self.assertEqual(len(events), len(grid.days))
            np.testing.assert_array_equal(events[:2], [[d, decision, 1, (-1)**d, 10, 20, decision + 150]
                                                       for d in range(2)])
            assert_causal_strategy(grid, instrument, generate_orb_events, {}, probe_day=0, probe_m=decision)
            with self.assertRaises(AssertionError):
                assert_causal_strategy(grid, instrument, peek, {}, probe_day=0, probe_m=decision)
            np.testing.assert_array_equal(grid.C, before)

    def test_orb_bracket_ticks_are_binary_representation_invariant(self):
        spy = load_instrument("SPY_EQUITY")
        grid = breakout_grid(spy)
        grid.H[0, 1:16], grid.L[0, 1:16], grid.C[0, 16] = 500.55, 500.00, 500.56
        grid.H[1, 1:16], grid.L[1, 1:16], grid.C[1, 16] = 500.59, 500.04, 500.60
        events = generate_orb_events(grid, spy, {"stop_mult": 0.5, "target_mult": 1.5})
        np.testing.assert_array_equal(events[0, 4:6], events[1, 4:6])

    def test_strict_break_inclusive_entry_end_and_early_flatten(self):
        spy = load_instrument("SPY_EQUITY")
        grid = breakout_grid(spy)
        grid.C[:, 16] = grid.H[:, 1]  # equality isn't a break
        grid.session_end[0] = 18
        events = generate_orb_events(grid, spy, {"entry_end_m": 17, "stop_mult": .5, "target_mult": 1.5})
        np.testing.assert_array_equal(events[0], [0, 17, 1, -1, 5, 15, 18])
        self.assertEqual(generate_orb_events(grid, spy, {"entry_end_m": 16}).shape, (0, 7))
        self.assertEqual(generate_orb_events(grid, spy, {"exit_m": 17}).shape, (0, 7))
        np.testing.assert_array_equal(generate_orb_events(grid, spy, {"exit_m": 0})[:, 6], grid.session_end)


class StudyTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def study(self, name="SPY_EQUITY", baseline="no_trade", **overrides):
        instrument = load_instrument(name)
        grid = breakout_grid(instrument)
        dates = grid.dates
        kwargs = dict(study_id="opening_range", grid=grid, instrument=instrument,
                      strategy_fn=generate_orb_events, sleeve_names=SLEEVES,
                      param_grid={"shorter": {"target_mult": 1.}, "longer": {"target_mult": 2.}},
                      grid_layout=[["shorter", "longer"]], baseline_key=baseline, account_cfg=DirectAccountConfig(),
                      eras={"early": (dates[0], dates[9]), "late": (dates[10], dates[-1])},
                      warmup_end_date=dates[2], ledger_path=self.root / "ledger.jsonl", delta_min=1.,
                      blocks=(2, 4), B=24, horizon=4, report_out=self.root / "decision.md",
                      allow_non_decision_unknown=True)
        if baseline == "no_trade":
            kwargs.update(max_ruin_prob=.05, max_outlay=5000.)
        return run_generic_study(**(kwargs | overrides))

    def ledger(self):
        return [json.loads(line) for line in (self.root / "ledger.jsonl").read_text().splitlines()]

    def check_study(self, result, baseline):
        rows = self.ledger()
        self.assertEqual([r["status"] for r in rows], ["GENESIS"] + ["PRE_REGISTERED"] * 2 + ["COMPLETED"] * 2)
        self.assertEqual([r["n_trials"] for r in rows], [0, 0, 0, 1, 2])
        self.assertEqual([r["trial_id"] for r in rows[1:3]], [r["trial_id"] for r in rows[3:]])
        self.assertEqual(rows[0]["prior_trials"], {})
        self.assertEqual(result["ledger_head"], stats.TrialLedger(self.root / "ledger.jsonl").verify_chain())
        self.assertEqual(result["n_trials"], 2)
        self.assertIn(result["verdict"], (stats.CHANGE, stats.KEEP, stats.INSUFFICIENT))
        self.assertEqual(result["ambiguous"]["longer"], 1)
        self.assertEqual(result["haircut"]["longer"]["early"]["ORB"]["n"], 8)
        cells = {(r["scenario"], r["era"], r["L"], r["arm"]): r
                 for r in result["rows"] if r["series"] == "primary"}
        for era, years in (("early", 2), ("late", 3)):
            for block in (2, 4):
                cand = cells["base", era, block, "longer"]
                base = cells["base", era, block, baseline]
                self.assertEqual(cand["years_per_replicate"], years)
                self.assertAlmostEqual(cand["delta"], cand["mean"] - base["mean"])
                self.assertTrue(0 < cand["p_adj"] <= 1)
                self.assertGreater(cand["mean"], 0)
                if baseline == "no_trade":
                    self.assertEqual(base["mean"], 0.)
        net = {s: row["mean"] for (s, e, L, a), row in cells.items() if (e, L, a) == ("early", 2, "longer")}
        self.assertGreater(net["target_first"], net["base"])
        self.assertLess(net["stress_fee"], net["base"])
        self.assertLess(net["slippage_2x"], net["slippage_1x"])
        report = (self.root / "decision.md").read_text()
        for token in [result["symbol"], result["verdict"], baseline, result["ledger_head"],
                      "## Realized half-edge haircut", "half_edge", *net]:
            self.assertIn(token, report)

    def test_es_futures(self):
        def after_registration(*args):
            self.assertEqual([r["status"] for r in self.ledger()], ["GENESIS"] + ["PRE_REGISTERED"] * 2)
            return simulate_generic_trades(*args)

        with patch("harness.optimizer.simulate_generic_trades", side_effect=after_registration):
            self.check_study(self.study("ES"), "no_trade")

    def test_es_incumbent(self):
        self.check_study(self.study("ES", baseline="shorter"), "shorter")

    def test_half_edge_execution(self):
        # 1. Breakout ES study with absolute half_edge: all 8 early trades pay causal whole-tick shift (40.0%).
        res = self.study("ES", relative_half_edge=False)
        self.check_study(res, "no_trade")
        cut = res["haircut"]["longer"]["early"]["ORB"]
        self.assertEqual((cut["n"], cut["raw_mean"], cut["shifted_mean"]), (8, 3.125, 1.875))
        self.assertAlmostEqual(cut["haircut_pct"], 40.0)
        report = (self.root / "decision.md").read_text()
        self.assertIn("| longer | early | ORB | 8 | 40.0% |", report)

        # 2. Direct ES study with 100-tick stop ($1,250/contract), -60-tick dip, +80-tick close:
        #    risk_frac_per_trade=0.03 on $50,000 ($1,500 budget) trades 1 contract; half_edge survives -60-tick dip.
        es = load_instrument("ES")
        tick = es.tick_size
        days = np.busday_offset("2024-01-22", np.arange(20))
        n = len(days)
        O, H, L, C, V = np.full((5, n, 1381), 5000.)
        H[:, 947] = C[:, 947] = 5000. + 80 * tick
        L[:, 947] = 5000. - 60 * tick
        grid = data.BarGrid(days.astype(np.int64), days.astype(str).tolist(), O, H, L, C, V,
                            np.ones(n, dtype=np.int64), np.full(n, 1380), np.zeros(n, dtype=bool),
                            dataset_id="es_dip", cutoff_utc=data.RESEARCH[1], symbol="ES",
                            price_adjustment="unadjusted")

        def dip_strat(g, inst, params):
            return np.array([[d, 946, 1, 1, params["stop"], 0, 947] for d in range(len(g.days))], dtype=np.int64)

        ledger_path = self.root / "es_dip_ledger.jsonl"
        rep_path = self.root / "es_dip_report.md"
        dates = grid.dates
        dip_res = run_generic_study(
            "es_half_edge_dip", grid, es, dip_strat, {1: "DIP"},
            {"s100": {"stop": 100}, "s120": {"stop": 120}}, [["s100", "s120"]],
            baseline_key="no_trade",
            account_cfg=DirectAccountConfig(opening_capital=50_000., risk_frac_per_trade=0.03, max_units=1),
            eras={"early": (dates[0], dates[9]), "late": (dates[10], dates[-1])},
            warmup_end_date=dates[2], ledger_path=ledger_path, delta_min=100.,
            blocks=(2, 4), B=24, horizon=4, max_ruin_prob=0.05, max_outlay=5000.,
            relative_half_edge=False, report_out=rep_path, allow_non_decision_unknown=True,
        )
        rows_l = [json.loads(line) for line in ledger_path.read_text().splitlines()]
        self.assertEqual([r["status"] for r in rows_l], ["GENESIS", "PRE_REGISTERED", "PRE_REGISTERED", "COMPLETED", "COMPLETED"])
        self.assertEqual(dip_res["ledger_head"], stats.TrialLedger(ledger_path).verify_chain())
        for era in ("early", "late"):
            he_cut = dip_res["haircut"]["s100"][era]["DIP"]
            self.assertEqual((he_cut["raw_mean"], he_cut["shifted_mean"]), (20.0, 10.0))
            self.assertAlmostEqual(he_cut["haircut_pct"], 50.0)
            row = next(r for r in dip_res["rows"] if (r["series"], r["scenario"], r["era"], r["L"], r["arm"])
                       == ("primary", "half_edge", era, 2, "s100"))
            self.assertGreater(row["mean"], 0.0)
            self.assertEqual(row["p_no_trades"], 0.0)

    def test_spy_equity(self):
        self.check_study(self.study(), "no_trade")

    def test_spy_incumbent_with_secondary(self):
        secondary = replace(breakout_grid(load_instrument("SPY_EQUITY")), dataset_id="other")
        result = self.study(baseline="shorter", secondary_grid=secondary, require_secondary=True,
                            relative_half_edge=False)
        self.check_study(result, "shorter")
        self.assertEqual(self.ledger()[3]["verdict"], "BASELINE")
        self.assertEqual(set(result["verdicts"]), {"longer"})
        self.assertTrue(any(r["series"] == "secondary" and r["delta"] > 0 for r in result["rows"]))

    def test_lookahead_quarantine_and_missing_limits_fail_before_registration(self):
        with self.assertRaises(AssertionError):
            self.study(strategy_fn=peek)
        with self.assertRaises(ValueError):
            self.study(max_outlay=None)
        future = breakout_grid(load_instrument("SPY_EQUITY"))
        future.dates[-1] = "2026-08-03"
        with self.assertRaises(data.QuarantineError):
            self.study(secondary_grid=future)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_required_missing_secondary_cannot_pass(self):
        result = self.study(require_secondary=True)
        self.assertEqual(result["verdict"], stats.INSUFFICIENT)
        self.assertIn("no secondary series confirmation", result["verdicts"][result["lead"]][1])

    def test_empty_arm_is_scored_as_cash(self):
        result = self.study(param_grid={"empty": {"entry_end_m": 1}}, grid_layout=[["empty"]])
        self.assertEqual(result["verdict"], stats.KEEP)
        self.assertTrue(all(r["delta"] == 0 for r in result["rows"]))
        self.assertEqual(result["haircut"]["empty"]["early"]["ORB"]["n"], 0)

    def test_failure_after_registration_closes_every_arm(self):
        def broken(grid, instrument, params):
            if params["target_mult"] == 2:
                raise RuntimeError("second arm failed")
            return generate_orb_events(grid, instrument, params)

        with self.assertRaisesRegex(RuntimeError, "second arm"):
            self.study(strategy_fn=broken)
        self.assertEqual([r["status"] for r in self.ledger()],
                         ["GENESIS", "PRE_REGISTERED", "PRE_REGISTERED", "FAILED", "FAILED"])
        stats.TrialLedger(self.root / "ledger.jsonl").verify_chain()

    def test_report_refuses_private_identifiers(self):
        with self.assertRaisesRegex(ValueError, "private"):
            self.study(study_id="DEMO1234")
        self.assertFalse((self.root / "decision.md").exists())
        self.assertFalse((self.root / "ledger.jsonl").exists())

    def test_inverted_account_fee_stress_refused_before_registration(self):
        with self.assertRaisesRegex(ValueError, "stress_fee_per_unit_rt"):
            self.study("ES", account_cfg=DirectAccountConfig(fee_per_unit_rt=10.0))
        self.assertFalse((self.root / "ledger.jsonl").exists())


if __name__ == "__main__":
    unittest.main()
