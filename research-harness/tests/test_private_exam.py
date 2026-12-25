"""Unit and integration tests for 2019-2023 dev_train slicing and lead-only private_exam scoring."""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import tempfile
import unittest

import numpy as np
import pandas as pd

from harness import data, datasets, private_exam


def _make_synthetic_parquets(root: Path) -> tuple[Path, Path]:
    """Create minimal synthetic unadjusted (UTC open) and NT back-adjusted (CT close) parquets spanning 2023-2024."""
    u_rows = []
    n_rows = []
    for day in ("2023-12-28", "2023-12-29", "2024-01-02", "2024-01-03"):
        # Bar closing at 09:00 CT (m=960 after 17:00 CT prior day) -> opens at 08:59 CT = 14:59 UTC (CST)
        ts_open = pd.Timestamp(f"{day} 08:59:00", tz="America/Chicago").tz_convert("UTC")
        ts_close = pd.Timestamp(f"{day} 09:00:00")
        u_rows.append({"ts": ts_open, "open": 16000.0, "high": 16010.0, "low": 15995.0, "close": 16005.0, "volume": 100.0})
        n_rows.append({"time": ts_close, "open": 16000.0, "high": 16010.0, "low": 15995.0, "close": 16005.0, "volume": 100.0})
    u_path = root / data.UNADJ_DEV.name
    n_path = root / data.NT_BACKADJ_DEV.name
    pd.DataFrame(u_rows).to_parquet(u_path, index=False)
    pd.DataFrame(n_rows).to_parquet(n_path, index=False)
    return u_path, n_path


def _synthetic_exam_grid(dataset_id: str, start: str = "2023-07-03", n_days: int = 440, drift_pts: float = 0.0) -> data.BarGrid:
    """Synthetic BarGrid spanning late-2023 warmup through 2025-03 with exact whole-tick prices."""
    dates = pd.bdate_range(start, periods=n_days).strftime("%Y-%m-%d").tolist()
    days = np.array([np.datetime64(d).astype(np.int64) for d in dates], dtype=np.int64)
    O = np.full((n_days, 1381), np.nan)
    H = np.full((n_days, 1381), np.nan)
    L = np.full((n_days, 1381), np.nan)
    C = np.full((n_days, 1381), np.nan)
    V = np.full((n_days, 1381), np.nan)
    for d in range(n_days):
        base = 16000.0
        for m in (120, 121, 122, 125, 130, 944, 945, 1095, 1096, 1320):
            O[d, m] = base
            H[d, m] = base + 1.0
            L[d, m] = base - 1.0
            C[d, m] = base
            V[d, m] = 100.0
        # Controlled generic sleeve window at m=121..130 (decision 120, entry 121, delayed 122, exit 130).
        if drift_pts != 0.0:
            O[d, 121], H[d, 121], L[d, 121], C[d, 121] = base, base + max(drift_pts, 1.0), base - 1.0, base + drift_pts
            O[d, 122], H[d, 122], L[d, 122], C[d, 122] = base, base + max(drift_pts, 1.0), base - 1.0, base + drift_pts
            O[d, 130], H[d, 130], L[d, 130], C[d, 130] = base + drift_pts, base + drift_pts + 1.0, base + drift_pts - 1.0, base + drift_pts
        # Keep incumbent flat so incumbent_v9 generates zero trades/profit in this controlled fixture.
    return data.BarGrid(
        days=days,
        dates=dates,
        O=O, H=H, L=L, C=C, V=V,
        ref=np.full(n_days, 61, dtype=np.int64),
        session_end=np.full(n_days, 1380, dtype=np.int64),
        is_shortened=np.zeros(n_days, dtype=bool),
        dataset_id=dataset_id,
        cutoff_utc=data.RESEARCH[1],
        symbol="MNQ",
        price_adjustment="unadjusted",
    )


class DevTrainAndPrivateExamTests(unittest.TestCase):
    def test_extract_and_load_dev_train_enforces_2023_cutoff(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            u_src, n_src = _make_synthetic_parquets(root)
            out_dir = root / "data" / "dev_train"
            info = data.extract_mnq_dev_train(u_src, n_src, out_dir)
            self.assertEqual(info["unadj"]["last_date"], "2023-12-29")
            self.assertEqual(info["nt_backadj"]["last_date"], "2023-12-29")
            self.assertEqual(info["unadj"]["sessions"], 2)
            self.assertEqual(info["nt_backadj"]["sessions"], 2)

            u_grid = data.load_unadj_train(out_dir / data.UNADJ_TRAIN.name)
            n_grid = data.load_nt_backadj_train(out_dir / data.NT_BACKADJ_TRAIN.name)
            self.assertEqual(u_grid.dates, ["2023-12-28", "2023-12-29"])
            self.assertEqual(n_grid.dates, ["2023-12-28", "2023-12-29"])

            # Passing a 2024-containing file to train loaders MUST fail closed with QuarantineError.
            with self.assertRaises(data.QuarantineError):
                data.load_unadj_train(u_src)
            with self.assertRaises(data.QuarantineError):
                data.load_nt_backadj_train(n_src)

            # datasets.verified_train_hashes verifies both digests and fails on tamper.
            old_state = data.STATE_ROOT
            try:
                data.STATE_ROOT = root
                hashes = datasets.verified_train_hashes()
                self.assertEqual(set(hashes), set(datasets.TRAIN_BARS))
                (out_dir / data.UNADJ_TRAIN.name).write_bytes(b"corrupted")
                with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                    datasets.verified_train_hashes()
            finally:
                data.STATE_ROOT = old_state

    def test_manifest_verification_delay_and_bh(self):
        with tempfile.TemporaryDirectory() as td:
            pack = Path(td) / "pack_a"
            pack.mkdir()
            reg = pack / "REGISTRATION.md"
            strat = pack / "strategy.py"
            reg.write_text("# Locked\n", encoding="utf-8")
            strat.write_text("X = 1\n", encoding="utf-8")
            man = pack / "REGISTRATION.sha256"
            man.write_text(
                f"{hashlib.sha256(reg.read_bytes()).hexdigest()}  REGISTRATION.md\n"
                f"{hashlib.sha256(strat.read_bytes()).hexdigest()}  strategy.py\n",
                encoding="utf-8",
            )
            verified = private_exam.verify_registration_manifest(pack)
            self.assertEqual(set(verified), {"REGISTRATION.md", "strategy.py"})

            # Post-lock modification fails closed.
            strat.write_text("X = 2\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                private_exam.verify_registration_manifest(pack)

            # Path traversal fails closed.
            man.write_text(f"{'0'*64}  ../escape.py\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Invalid or duplicate path"):
                private_exam.verify_registration_manifest(pack)

        # Delayed entry drops events whose delayed decision hits exit_m.
        ev = np.array([[0, 120, 1, 1, 40, 80, 130], [1, 129, 1, 1, 40, 80, 130]], dtype=np.int64)
        shifted = private_exam.shift_events_entry_delay(ev, 1)
        self.assertEqual(shifted.tolist(), [[0, 121, 1, 1, 40, 80, 130]])

        # Step-up BH control.
        bh = private_exam.benjamini_hochberg([0.04, 0.005, 0.20, 0.015], q=0.05)
        self.assertEqual([r["passed"] for r in bh], [False, True, False, True])
        self.assertAlmostEqual(bh[1]["p_bh"], 0.02)
        self.assertAlmostEqual(bh[3]["p_bh"], 0.03)

    def test_private_exam_end_to_end_and_dev_train_refusal(self):
        with tempfile.TemporaryDirectory() as td:
            pack = Path(td) / "alpha_winner"
            pack.mkdir()
            (pack / "REGISTRATION.md").write_text("# Candidate\n", encoding="utf-8")
            (pack / "strategy.py").write_text("# causal\n", encoding="utf-8")
            (pack / "REGISTRATION.sha256").write_text(
                f"{hashlib.sha256((pack / 'REGISTRATION.md').read_bytes()).hexdigest()}  REGISTRATION.md\n"
                f"{hashlib.sha256((pack / 'strategy.py').read_bytes()).hexdigest()}  strategy.py\n",
                encoding="utf-8",
            )
            ledger = Path(td) / "private_exam.jsonl"
            grid = _synthetic_exam_grid("unadj_fixture", start="2023-07-03", n_days=440, drift_pts=45.0)

            def strat(g, inst, params):
                if not params["active"]:
                    return np.empty((0, 7), dtype=np.int64)
                rows = [
                    (d, 120, 1, 1, 40, 120, 130)
                    for d in range(len(g.dates))
                    if np.isfinite(g.C[d, 120])
                ]
                return np.asarray(rows, dtype=np.int64).reshape(-1, 7)

            # Refusal inside --dev-train worker environment.
            prev_env = os.environ.get("HARNESS_DEV_TRAIN")
            os.environ["HARNESS_DEV_TRAIN"] = "1"
            try:
                with self.assertRaisesRegex(RuntimeError, "dev-train"):
                    private_exam.run_private_exam(
                        pack, strategy_fn=strat, param_grid={"win": {"active": True}},
                        primary_grid=grid, secondary_grid=grid, exam_ledger_path=ledger,
                    )
            finally:
                if prev_env is None:
                    os.environ.pop("HARNESS_DEV_TRAIN", None)
                else:
                    os.environ["HARNESS_DEV_TRAIN"] = prev_env

            res = private_exam.run_private_exam(
                pack,
                strategy_fn=strat,
                param_grid={"win": {"active": True}, "flat": {"active": False}},
                mode="standalone",
                eval_mode="same",
                primary_grid=grid,
                secondary_grid=grid,
                exam_window=(grid.dates[130], grid.dates[-1]),
                exam_halves={"H1": (grid.dates[130], grid.dates[280]), "H2": (grid.dates[281], grid.dates[-1])},
                warmup_end_date=grid.dates[130],
                horizon=252,
                bootstrap_stride=21,
                blocks=(21, 63),
                B=64,
                seed=42,
                q_fdr=0.05,
                exam_ledger_path=ledger,
                git_sha="synthetic_exam_fixture",
            )
            self.assertEqual(res["overall_verdict"], "EXAM_PASS")
            self.assertEqual(res["passing_arms"], ["win"])
            self.assertEqual(res["arms"]["win"]["verdict"], "EXAM_PASS")
            self.assertEqual(res["arms"]["flat"]["verdict"], "EXAM_FAIL")
            self.assertTrue(all(res["arms"]["win"]["marks"].values()))
            head = private_exam.verify_private_exam_chain(ledger)
            self.assertEqual(head, res["ledger_entry_hash"])

    @unittest.skipUnless(os.environ.get("PHASE1_HOST_TEST") == "1", "Set PHASE1_HOST_TEST=1 for host bwrap isolation proof")
    def test_dev_train_sandbox_hides_2024_exam_quotes_and_private_ledger(self):
        import shutil
        import subprocess

        ws = Path(__file__).resolve().parents[1]
        pack = f"tmp_dev_train_iso_{os.getpid()}"
        pack_dir = ws / "packs" / pack
        try:
            with tempfile.TemporaryDirectory() as td:
                state = Path(td) / "state"
                (state / "data").mkdir(parents=True)
                (state / "registry" / "private_exam").mkdir(parents=True)
                u_src, n_src = _make_synthetic_parquets(state / "data")
                (state / "data" / "mnq_tbbo_windows_202601_05.parquet").write_bytes(b"SECRET_2026_QUOTES")
                (state / "registry" / "private_exam" / "phase1_private_exam.jsonl").write_text('{"secret":"exam"}\n')
                data.extract_mnq_dev_train(u_src, n_src, state / "data" / "dev_train")

                probe = (
                    "import os, sys\n"
                    "from harness import data\n"
                    "assert os.environ.get('HARNESS_DEV_TRAIN') == '1'\n"
                    "assert data.load_unadj_train().dates == ['2023-12-28', '2023-12-29']\n"
                    "assert data.load_nt_backadj_train().dates == ['2023-12-28', '2023-12-29']\n"
                    "for forbidden in sys.argv[1:]:\n"
                    "    assert not os.path.exists(forbidden), f'LEAKED: {forbidden}'\n"
                    "print('DEV_TRAIN_ISOLATION_OK')\n"
                )
                clean_env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
                clean_env["HARNESS_STATE"] = str(state)
                r = subprocess.run(
                    [
                        str(ws / "scripts" / "sandbox.sh"),
                        "--mode=agent", "--phase", "phase1", "--worker-pack", pack, "--dev-train", "--",
                        "python3", "-B", "-c", probe,
                        str(u_src),
                        str(n_src),
                        str(state / "data" / "mnq_tbbo_windows_202601_05.parquet"),
                        str(state / "registry" / "private_exam" / "phase1_private_exam.jsonl"),
                    ],
                    env=clean_env,
                    capture_output=True, text=True, check=True,
                )
                self.assertIn("DEV_TRAIN_ISOLATION_OK", r.stdout)
        finally:
            shutil.rmtree(pack_dir, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
