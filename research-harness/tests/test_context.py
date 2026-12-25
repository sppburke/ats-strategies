"""Unit tests for firewalled, causality-enforced multi-layer context loading (`harness.context` + `harness.datasets`)."""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import numpy as np
import pandas as pd

from harness import context, data, datasets, instruments, lucid_bridge
from harness.optimizer import GENERIC_EVENT_COLUMNS


def _make_grid(dates: list[str], fill_minutes: tuple[int, ...] = (930, 931, 932, 933)) -> data.BarGrid:
    nd = len(dates)
    days = np.array(dates, dtype="datetime64[D]").astype(np.int64)
    O = np.full((nd, data.LAST_M + 1), np.nan, dtype=np.float64)
    H = np.full_like(O, np.nan)
    L = np.full_like(O, np.nan)
    C = np.full_like(O, np.nan)
    V = np.full_like(O, np.nan)
    for d in range(nd):
        for m in fill_minutes:
            O[d, m] = 15000.0 + d * 10 + m * 0.1
            H[d, m] = O[d, m] + 2.0
            L[d, m] = O[d, m] - 2.0
            C[d, m] = O[d, m] + 0.5
            V[d, m] = 100.0
    return data.BarGrid(
        days=days,
        dates=dates,
        O=O, H=H, L=L, C=C, V=V,
        ref=np.full(nd, 61, dtype=np.int64),
        session_end=np.full(nd, data.LAST_M, dtype=np.int64),
        is_shortened=np.zeros(nd, dtype=bool),
        dataset_id="test_ctx",
    )


def _write_manifest(folder: Path, files: list[Path]) -> None:
    lines = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}" for p in files]
    (folder / "MANIFEST.sha256").write_text("\n".join(lines) + "\n", encoding="utf-8")


class ContextLayerTests(unittest.TestCase):
    def test_daily_context_alignment_and_lookahead_refusal(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            grid = _make_grid(["2023-06-14", "2023-06-15", "2023-06-16"])
            df = pd.DataFrame({
                "date": ["2023-06-14", "2023-06-15", "2023-06-16"],
                "is_fomc": [1, 0, 0],
                "prior_vol_eod_date": ["2023-06-13", "2023-06-14", "2023-06-15"],
                "eod_vxn": [20.5, 19.8, 19.2],
            })
            df.to_parquet(tmp / "daily_context.parquet", index=False)

            with mock.patch.dict(os.environ, {"HARNESS_DEV_TRAIN": "1"}):
                out = context.load_daily_context(grid, context_dir=tmp)
                self.assertEqual(list(out["date"]), grid.dates)
                self.assertEqual(out["is_fomc"].tolist(), [1, 0, 0])
                np.testing.assert_allclose(out["eod_vxn"].to_numpy(), [20.5, 19.8, 19.2])

                # Lookahead in prior_*_eod_date must fail closed.
                bad = df.copy()
                bad.loc[1, "prior_vol_eod_date"] = "2023-06-15"
                bad.to_parquet(tmp / "daily_context.parquet", index=False)
                with self.assertRaisesRegex(ValueError, "Lookahead"):
                    context.load_daily_context(grid, context_dir=tmp)

                # Bond-holiday overnight lookahead (e.g., Veterans Day 2024-11-11 where equities/VIX traded
                # but Friday 2024-11-08 SOFR was not published until Tuesday morning 2024-11-12 08:00 ET)
                # must fail closed via prior_sofr_pub_date < date, and missing/null pub dates cannot bypass.
                vet_grid = _make_grid(["2023-10-10"])
                bad_holiday = pd.DataFrame({
                    "date": ["2023-10-10"],
                    "prior_vol_eod_date": ["2023-10-09"],
                    "prior_sofr_eod_date": ["2023-10-06"],
                    "prior_sofr_pub_date": ["2023-10-10"],
                    "rate_sofr": [5.31],
                })
                bad_holiday.to_parquet(tmp / "daily_context.parquet", index=False)
                with self.assertRaisesRegex(ValueError, "Lookahead"):
                    context.load_daily_context(vet_grid, context_dir=tmp)

                # Missing or null publication-date column when rate_sofr/cme_* values exist must fail closed.
                bad_missing_pub = bad_holiday.drop(columns=["prior_sofr_pub_date"])
                bad_missing_pub.to_parquet(tmp / "daily_context.parquet", index=False)
                with self.assertRaisesRegex(ValueError, "missing prior_sofr_pub_date"):
                    context.load_daily_context(vet_grid, context_dir=tmp)

                bad_null_cme_pub = pd.DataFrame({
                    "date": ["2023-10-10"],
                    "prior_cme_eod_date": ["2023-10-06"],
                    "prior_cme_pub_date": [None],
                    "cme_mnq_oi": [250000.0],
                })
                bad_null_cme_pub.to_parquet(tmp / "daily_context.parquet", index=False)
                with self.assertRaisesRegex(ValueError, "null prior_cme_pub_date"):
                    context.load_daily_context(vet_grid, context_dir=tmp)

                ok_pub = pd.DataFrame({
                    "date": ["2023-10-10"],
                    "prior_vol_eod_date": ["2023-10-09"],
                    "prior_sofr_eod_date": ["2023-10-05"],
                    "prior_sofr_pub_date": ["2023-10-06"],
                    "rate_sofr": [5.32],
                    "prior_cme_eod_date": ["2023-10-06"],
                    "prior_cme_pub_date": ["2023-10-09"],
                    "cme_mnq_oi": [250000.0],
                })
                ok_pub.to_parquet(tmp / "daily_context.parquet", index=False)
                out_ok = context.load_daily_context(vet_grid, context_dir=tmp)
                self.assertAlmostEqual(float(out_ok.loc[0, "rate_sofr"]), 5.32)

                # Explicit dev_train=False cannot override HARNESS_DEV_TRAIN=1.
                with self.assertRaises(PermissionError):
                    context.load_daily_context(grid, dev_train=False, context_dir=tmp)

    def test_cutoff_quarantine_enforcement(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            grid = _make_grid(["2023-06-15"])
            df = pd.DataFrame({"date": ["2023-06-15", "2024-01-02"], "is_fomc": [0, 0]})
            df.to_parquet(tmp / "daily_context.parquet", index=False)

            with mock.patch.dict(os.environ, {"HARNESS_DEV_TRAIN": "1"}):
                with self.assertRaises(data.QuarantineError):
                    context.load_daily_context(grid, context_dir=tmp)

            env_clean = {k: v for k, v in os.environ.items() if k != "HARNESS_DEV_TRAIN"}
            with mock.patch.dict(os.environ, env_clean, clear=True):
                out = context.load_daily_context(grid, context_dir=tmp)
                self.assertEqual(len(out), 1)

                holdout_df = pd.DataFrame({"date": ["2023-06-15", "2026-08-03"], "is_fomc": [0, 0]})
                holdout_df.to_parquet(tmp / "daily_context.parquet", index=False)
                with self.assertRaises(data.QuarantineError):
                    context.load_daily_context(grid, context_dir=tmp)

            # Spoofed date column with post-cutoff timestamp must fail closed too.
            spoof_zn = pd.DataFrame({
                "time": pd.to_datetime(["2024-01-02 08:31:00"]),
                "date": ["2023-12-29"],
                "close": [112.0],
            })
            spoof_zn.to_parquet(tmp / "cross_zn_1m.parquet", index=False)
            with mock.patch.dict(os.environ, {"HARNESS_DEV_TRAIN": "1"}):
                with self.assertRaises(data.QuarantineError):
                    context.load_minute_context(grid, "cross_zn_1m", columns=("close",), context_dir=tmp)

    def test_minute_context_alignment_and_causality_truncation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            grid = _make_grid(["2023-06-15", "2023-06-16"], fill_minutes=(930, 931, 932, 933))

            # Daily context fixture for future-day peeking test.
            pd.DataFrame({
                "date": ["2023-06-15", "2023-06-16"],
                "is_fomc": [0, 1],
            }).to_parquet(tmp / "daily_context.parquet", index=False)

            # QQQ order flow: 09:30 ET bar-open closes at 08:31 CT (m=931) via +1 minute shift.
            qqq = pd.DataFrame({
                "minute_et": pd.to_datetime(["2023-06-15 09:30:00", "2023-06-15 09:31:00"]),
                "date": ["2023-06-15", "2023-06-15"],
                "ofi": [0.42, -0.35],
            })
            qqq.to_parquet(tmp / "qqq_orderflow_1m.parquet", index=False)

            # Cross ZN: 08:31 CT bar-close stays at m=931 (0 shift).
            zn = pd.DataFrame({
                "time": pd.to_datetime(["2023-06-15 08:30:00", "2023-06-15 08:31:00"]),
                "date": ["2023-06-15", "2023-06-15"],
                "close": [112.5, 112.75],
            })
            zn.to_parquet(tmp / "cross_zn_1m.parquet", index=False)

            with mock.patch.dict(os.environ, {"HARNESS_DEV_TRAIN": "1"}):
                res_q = context.load_minute_context(grid, "qqq_orderflow_1m", columns=("ofi",), context_dir=tmp)
                self.assertTrue(np.isnan(res_q["ofi"][0, 930]))
                self.assertAlmostEqual(res_q["ofi"][0, 931], 0.42)
                self.assertAlmostEqual(res_q["ofi"][0, 932], -0.35)

                res_z = context.load_minute_context(grid, "cross_zn_1m", columns=("close",), context_dir=tmp)
                self.assertAlmostEqual(res_z["close"][0, 930], 112.5)
                self.assertAlmostEqual(res_z["close"][0, 931], 112.75)

                mnq = instruments.load_instrument("MNQ")

                def causal_strat(g: data.BarGrid, inst: instruments.InstrumentSpec, params: dict) -> np.ndarray:
                    ofi = context.load_minute_context(g, "qqq_orderflow_1m", columns=("ofi",), context_dir=tmp)["ofi"]
                    rows = []
                    if np.isfinite(ofi[0, 931]) and ofi[0, 931] > 0.0:
                        rows.append((0, 931, 1, 1, 20, 40, 1320))
                    return np.asarray(rows, dtype=np.int64).reshape(-1, len(GENERIC_EVENT_COLUMNS))

                def peeking_minute_strat(g: data.BarGrid, inst: instruments.InstrumentSpec, params: dict) -> np.ndarray:
                    ofi = context.load_minute_context(g, "qqq_orderflow_1m", columns=("ofi",), context_dir=tmp)["ofi"]
                    rows = []
                    if np.isfinite(ofi[0, 932]) and ofi[0, 932] < 0.0:
                        rows.append((0, 931, 1, 1, 20, 40, 1320))
                    return np.asarray(rows, dtype=np.int64).reshape(-1, len(GENERIC_EVENT_COLUMNS))

                def peeking_daily_strat(g: data.BarGrid, inst: instruments.InstrumentSpec, params: dict) -> np.ndarray:
                    dc = context.load_daily_context(g, context_dir=tmp)
                    rows = []
                    if pd.notna(dc.loc[1, "is_fomc"]) and dc.loc[1, "is_fomc"] == 1:
                        rows.append((0, 931, 1, 1, 20, 40, 1320))
                    return np.asarray(rows, dtype=np.int64).reshape(-1, len(GENERIC_EVENT_COLUMNS))

                lucid_bridge.verify_causality_suite(grid, mnq, causal_strat, {})
                with self.assertRaises(AssertionError):
                    lucid_bridge.verify_causality_suite(grid, mnq, peeking_minute_strat, {})
                with self.assertRaises(AssertionError):
                    lucid_bridge.verify_causality_suite(grid, mnq, peeking_daily_strat, {})

    def test_verified_context_hashes_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            with mock.patch.object(data, "STATE_ROOT", tmp):
                self.assertEqual(datasets.verified_context_hashes(dev_train=True), {})

                ctx = tmp / "data" / "dev_train" / "context"
                ctx.mkdir(parents=True)
                with self.assertRaisesRegex(ValueError, "Missing or invalid context manifest"):
                    datasets.verified_context_hashes(dev_train=True)

                f1 = ctx / "daily_context.parquet"
                f1.write_bytes(b"parquet-bytes")
                _write_manifest(ctx, [f1])
                hashes = datasets.verified_context_hashes(dev_train=True)
                self.assertEqual(set(hashes.keys()), {"daily_context.parquet"})

                f1.write_bytes(b"tampered-bytes")
                with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                    datasets.verified_context_hashes(dev_train=True)

                # Path traversal in manifest must fail closed.
                (ctx / "MANIFEST.sha256").write_text(
                    f"{hashlib.sha256(b'x').hexdigest()}  ../escape.parquet\n", encoding="utf-8"
                )
                with self.assertRaisesRegex(ValueError, "Invalid context entry"):
                    datasets.verified_context_hashes(dev_train=True)

    def test_pre2019_nq_grid_cutoff_and_alignment(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            df = pd.DataFrame({
                "ts_ct": pd.to_datetime(["2018-06-15 08:30:00", "2018-06-15 08:31:00"]),
                "open": [7200.0, 7205.0],
                "high": [7206.0, 7210.0],
                "low": [7199.0, 7204.0],
                "close": [7205.0, 7209.0],
                "volume": [500.0, 600.0],
                "trade_date": ["2018-06-15", "2018-06-15"],
            })
            df.to_parquet(tmp / "nq_pre2019_ohlcv_1m.parquet", index=False)
            g = context.load_pre2019_nq_grid(context_dir=tmp)
            self.assertEqual(g.dates, ["2018-06-15"])
            self.assertEqual(g.symbol, "NQ")
            self.assertAlmostEqual(g.C[0, 931], 7205.0)
            self.assertAlmostEqual(g.C[0, 932], 7209.0)

            bad = df.copy()
            bad.loc[0, "trade_date"] = "2019-01-02"
            bad.to_parquet(tmp / "nq_pre2019_ohlcv_1m.parquet", index=False)
            with self.assertRaises(data.QuarantineError):
                context.load_pre2019_nq_grid(context_dir=tmp)


if __name__ == "__main__":
    unittest.main()
