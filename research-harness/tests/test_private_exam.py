"""Unit and integration tests for 2019-2023 dev_train slicing and lead-only private_exam scoring."""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

import numpy as np
import pandas as pd

from harness import data, datasets, lucid_bridge, private_exam


def _make_synthetic_parquets(root: Path) -> tuple[Path, Path]:
    """Create minimal synthetic unadjusted (UTC open) and NT back-adjusted (CT close) parquets spanning 2023-2024."""
    u_rows = []
    n_rows = []
    for day in ("2023-12-28", "2023-12-29", "2024-01-02", "2024-01-03"):
        ts_open = pd.Timestamp(f"{day} 08:59:00", tz="America/Chicago").tz_convert("UTC")
        ts_close = pd.Timestamp(f"{day} 09:00:00")
        u_rows.append({"ts": ts_open, "open": 16000.0, "high": 16010.0, "low": 15995.0, "close": 16005.0, "volume": 100.0})
        n_rows.append({"time": ts_close, "open": 16000.0, "high": 16010.0, "low": 15995.0, "close": 16005.0, "volume": 100.0})
    u_path = root / data.UNADJ_DEV.name
    n_path = root / data.NT_BACKADJ_DEV.name
    pd.DataFrame(u_rows).to_parquet(u_path, index=False)
    pd.DataFrame(n_rows).to_parquet(n_path, index=False)
    return u_path, n_path


def _synthetic_exam_grid(
    dataset_id: str,
    start: str = "2023-07-03",
    n_days: int = 440,
    drift_pts: float = 0.0,
    incumbent_trend: bool = False,
) -> data.BarGrid:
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
        for m in (61, 120, 121, 122, 125, 130, 931, 944, 945, 960, 961, 1095, 1096, 1320):
            O[d, m] = base
            H[d, m] = base + 1.0
            L[d, m] = base - 1.0
            C[d, m] = base
            V[d, m] = 100.0
        if drift_pts != 0.0:
            O[d, 121], H[d, 121], L[d, 121], C[d, 121] = base, base + max(drift_pts, 1.0), base - 1.0, base + drift_pts
            O[d, 122], H[d, 122], L[d, 122], C[d, 122] = base, base + max(drift_pts, 1.0), base - 1.0, base + drift_pts
            O[d, 130], H[d, 130], L[d, 130], C[d, 130] = base + drift_pts, base + drift_pts + 1.0, base + drift_pts - 1.0, base + drift_pts
        if incumbent_trend:
            # Populate full session so compute_yardstick > 0 and VORB fires cleanly on m=960 -> fill m=961 -> target hit.
            O[d, 1:] = base
            H[d, 1:] = base + 1.0
            L[d, 1:] = base - 1.0
            C[d, 1:] = base
            V[d, 1:] = 100.0
            if drift_pts != 0.0:
                O[d, 121], H[d, 121], L[d, 121], C[d, 121] = base, base + max(drift_pts, 1.0), base - 1.0, base + drift_pts
                O[d, 122], H[d, 122], L[d, 122], C[d, 122] = base, base + max(drift_pts, 1.0), base - 1.0, base + drift_pts
                O[d, 130], H[d, 130], L[d, 130], C[d, 130] = base + drift_pts, base + drift_pts + 1.0, base + drift_pts - 1.0, base + drift_pts
            O[d, 960], H[d, 960], L[d, 960], C[d, 960] = base, base + 8.0, base - 1.0, base + 8.0
            O[d, 961], H[d, 961], L[d, 961], C[d, 961] = base + 8.0, base + 180.0, base + 7.5, base + 170.0
            H[d, 1110], L[d, 1110] = base + 120.0, base - 120.0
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


def _write_locked_pack(pack_dir: Path, strategy_code: str) -> None:
    pack_dir.mkdir(parents=True, exist_ok=True)
    reg = pack_dir / "REGISTRATION.md"
    strat = pack_dir / "strategy.py"
    reg.write_text("# Locked Candidate\n", encoding="utf-8")
    strat.write_text(strategy_code, encoding="utf-8")
    (pack_dir / "REGISTRATION.sha256").write_text(
        f"{hashlib.sha256(reg.read_bytes()).hexdigest()}  REGISTRATION.md\n"
        f"{hashlib.sha256(strat.read_bytes()).hexdigest()}  strategy.py\n",
        encoding="utf-8",
    )


_CAUSAL_STRATEGY_SRC = """
import numpy as np
MODE = "standalone"
EVAL_MODE = "same"
PARAM_GRID = {"win": {"active": True}, "flat": {"active": False}}
def generate_events(g, inst, params):
    if not params["active"]:
        return np.empty((0, 7), dtype=np.int64)
    rows = [(d, 120, 1, 1, 40, 120, 130) for d in range(len(g.dates)) if np.isfinite(g.C[d, 120])]
    return np.asarray(rows, dtype=np.int64).reshape(-1, 7)
"""

_PEEKING_STRATEGY_SRC = """
import numpy as np
MODE = "standalone"
EVAL_MODE = "same"
PARAM_GRID = {"peek": {"active": True}}
def generate_events(g, inst, params):
    rows = []
    for d in range(len(g.dates)):
        if np.isfinite(g.C[d, 120]) and np.isfinite(g.C[d, 130]) and g.C[d, 130] > g.C[d, 120]:
            rows.append((d, 120, 1, 1, 40, 120, 130))
    return np.asarray(rows, dtype=np.int64).reshape(-1, 7)
"""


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

            with self.assertRaises(data.QuarantineError):
                data.load_unadj_train(u_src)
            with self.assertRaises(data.QuarantineError):
                data.load_nt_backadj_train(n_src)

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
            _write_locked_pack(pack, _CAUSAL_STRATEGY_SRC)
            verified = private_exam.verify_registration_manifest(pack)
            self.assertEqual(set(verified), {"REGISTRATION.md", "strategy.py"})

            (pack / "strategy.py").write_text("X = 2\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                private_exam.verify_registration_manifest(pack)

            (pack / "REGISTRATION.sha256").write_text(f"{'0'*64}  ../escape.py\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Invalid or duplicate path"):
                private_exam.verify_registration_manifest(pack)

        ev = np.array([[0, 120, 1, 1, 40, 80, 130], [1, 129, 1, 1, 40, 80, 130]], dtype=np.int64)
        self.assertEqual(private_exam.shift_events_entry_delay(ev, 1).tolist(), [[0, 121, 1, 1, 40, 80, 130]])

        # Surgical incumbent-key preservation: preserves at most one row per exact incumbent (day, dec_m, sleeve, side)
        # while shifting every brand-new entry and duplicate row +1 bar.
        inc_ev = np.array([[0, 960, 2, 1, 40, 80, 1095], [1, 1120, 3, -1, 40, 80, 1290]], dtype=np.int64)
        cand_ev = np.array([
            [0, 960, 2, 1, 40, 80, 1095],   # matches incumbent key -> preserved
            [0, 960, 2, 1, 40, 80, 1095],   # duplicate of same key -> delayed +1 bar
            [0, 1260, 4, 1, 40, 120, 1290], # brand-new sleeve -> delayed +1 bar
            [1, 1120, 3, 1, 40, 80, 1290],  # opposite side to incumbent -> delayed +1 bar
        ], dtype=np.int64)
        shifted, n_pres = private_exam.shift_new_events_entry_delay(cand_ev, inc_ev, 1)
        self.assertEqual(n_pres, 1)
        self.assertEqual(
            shifted[:, :4].tolist(),
            [[0, 960, 2, 1], [0, 961, 2, 1], [0, 1261, 4, 1], [1, 1121, 3, 1]],
        )

        # Symmetric tape shift moves both incumbent and generic rows +1 bar and drops generic rows reaching exit_m.
        g_small = _synthetic_exam_grid("sym_tape", start="2023-12-01", n_days=30, incumbent_trend=True)
        A_small = private_exam.compute_yardstick(g_small)
        ev_mix = np.array([[20, 120, 1, 1, 40, 80, 130], [20, 129, 1, 1, 40, 80, 130]], dtype=np.int64)
        tape_mix = lucid_bridge.build_phase1_tape(g_small, A_small, ev_mix, mode="composite")
        tape_del = private_exam.shift_tape_entry_delay(tape_mix, len(g_small.days), 1)
        gen_before = tape_mix[1][tape_mix[2] == 0]
        gen_after = tape_del[1][tape_del[2] == 0]
        inc_before = tape_mix[1][tape_mix[2] != 0]
        inc_after = tape_del[1][tape_del[2] != 0]
        self.assertEqual(len(gen_before), 2)
        self.assertEqual(len(gen_after), 1)
        self.assertEqual(int(gen_after[0, 1]), 121)
        self.assertEqual(len(inc_before), len(inc_after))
        self.assertTrue(np.all(inc_after[:, 1] == inc_before[:, 1] + 1))

        bh = private_exam.benjamini_hochberg([0.04, 0.005, 0.20, 0.015], q=0.05)
        self.assertEqual([r["passed"] for r in bh], [False, True, False, True])
        self.assertAlmostEqual(bh[1]["p_bh"], 0.02)
        self.assertAlmostEqual(bh[3]["p_bh"], 0.03)

    def test_private_exam_loads_verified_pack_guards_duplicates_aborts_and_decoupled_mode(self):
        with tempfile.TemporaryDirectory() as td:
            pack = Path(td) / "alpha_winner"
            _write_locked_pack(pack, _CAUSAL_STRATEGY_SRC)
            ledger = Path(td) / "private_exam.jsonl"
            grid = _synthetic_exam_grid("unadj_fixture", start="2023-07-03", n_days=440, drift_pts=45.0)
            common = dict(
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

            # Cannot override strategy_fn, param_grid, mode, or eval_mode when require_manifest=True.
            for kw in (
                {"strategy_fn": lambda g, i, p: np.empty((0, 7), np.int64)},
                {"param_grid": {"other": {"active": True}}},
                {"mode": "composite"},
                {"eval_mode": "incumbent_v48"},
            ):
                with self.assertRaisesRegex(ValueError, "Cannot override"):
                    private_exam.run_private_exam(pack, **kw, **common)

            # Missing MODE / EVAL_MODE / PARAM_GRID in verified strategy.py fails closed BEFORE writing EXAM_START.
            incomplete_pack = Path(td) / "alpha_missing_mode"
            _write_locked_pack(incomplete_pack, _CAUSAL_STRATEGY_SRC.replace('MODE = "standalone"\n', ""))
            with self.assertRaisesRegex(ValueError, "missing required constants"):
                private_exam.run_private_exam(incomplete_pack, **common)
            self.assertFalse(ledger.exists())

            # Refusal inside --dev-train worker environment.
            prev_env = os.environ.get("HARNESS_DEV_TRAIN")
            os.environ["HARNESS_DEV_TRAIN"] = "1"
            try:
                with self.assertRaisesRegex(RuntimeError, "dev-train"):
                    private_exam.run_private_exam(pack, **common)
            finally:
                if prev_env is None:
                    os.environ.pop("HARNESS_DEV_TRAIN", None)
                else:
                    os.environ["HARNESS_DEV_TRAIN"] = prev_env

            # End-to-end verified run loads generate_events & PARAM_GRID directly from verified strategy.py.
            res = private_exam.run_private_exam(pack, **common)
            self.assertEqual(res["overall_verdict"], "EXAM_PASS")
            self.assertEqual(res["passing_arms"], ["win"])
            self.assertEqual(res["arms"]["flat"]["verdict"], "EXAM_FAIL")
            self.assertEqual(private_exam.verify_private_exam_chain(ledger), res["ledger_entry_hash"])

            # Duplicate run on the exact same locked pack is refused unless allow_reproduce=True.
            with self.assertRaisesRegex(ValueError, "Duplicate private exam refused"):
                private_exam.run_private_exam(pack, **common)
            repro = private_exam.run_private_exam(pack, allow_reproduce=True, **common)
            self.assertEqual(repro["overall_verdict"], res["overall_verdict"])
            self.assertEqual(repro["arms"]["win"]["primary_base_mean"], res["arms"]["win"]["primary_base_mean"])

            # Cross-pack batch BH grading across multiple packs.
            batch = private_exam.grade_exam_batch([res, repro], q_fdr=0.05)
            self.assertEqual(batch["total_arms"], 4)
            self.assertEqual(len(batch["passing"]), 2)

            # Batch grading must never promote an arm that failed its own individual BH-FDR mark.
            all_non_bh = {k: True for k in res["arms"]["win"]["marks"] if k != "bh_fdr_passed"}
            weak_pack = {
                "pack_id": "weak_pack",
                "arms": {
                    "borderline": {
                        "marks": {**all_non_bh, "bh_fdr_passed": False},
                        "bh_vs_inc": {"p_raw": 0.03},
                        "bh_vs_zero": {"p_raw": 0.001},
                    },
                    "null_arm": {
                        "marks": {**all_non_bh, "bh_fdr_passed": False},
                        "bh_vs_inc": {"p_raw": 0.90},
                        "bh_vs_zero": {"p_raw": 0.90},
                    },
                },
            }
            strong_pack = {
                "pack_id": "strong_pack",
                "arms": {
                    "winner": {
                        "marks": {**all_non_bh, "bh_fdr_passed": True},
                        "bh_vs_inc": {"p_raw": 0.001},
                        "bh_vs_zero": {"p_raw": 0.001},
                    },
                },
            }
            strict_batch = private_exam.grade_exam_batch([weak_pack, strong_pack], q_fdr=0.05)
            by_arm = {(r["pack_id"], r["arm"]): r["batch_verdict"] for r in strict_batch["arms"]}
            self.assertEqual(by_arm[("strong_pack", "winner")], "EXAM_PASS")
            self.assertEqual(by_arm[("weak_pack", "borderline")], "EXAM_FAIL")
            self.assertEqual(by_arm[("weak_pack", "null_arm")], "EXAM_FAIL")

            # Peeking pack aborts causality AND records EXAM_START + EXAM_FAILED in hash-chained ledger.
            bad_pack = Path(td) / "alpha_peeker"
            _write_locked_pack(bad_pack, _PEEKING_STRATEGY_SRC)
            with self.assertRaises(AssertionError):
                private_exam.run_private_exam(bad_pack, **common)
            rows = private_exam._read_ledger_rows(ledger)
            self.assertEqual(rows[-2]["event"], "EXAM_START")
            self.assertEqual(rows[-1]["event"], "EXAM_FAILED")
            private_exam.verify_private_exam_chain(ledger)

            # mode="standalone" + eval_mode="incumbent_v48" uses composite tape with eval_incumbent_only + funded_generic_only.
            dec_pack = Path(td) / "alpha_decoupled"
            _write_locked_pack(dec_pack, _CAUSAL_STRATEGY_SRC.replace('EVAL_MODE = "same"', 'EVAL_MODE = "incumbent_v48"'))
            inc_grid = _synthetic_exam_grid("inc_fixture", start="2023-07-03", n_days=440, drift_pts=45.0, incumbent_trend=True)
            dec_res = private_exam.run_private_exam(
                dec_pack,
                **{**common, "primary_grid": inc_grid, "secondary_grid": inc_grid},
            )
            self.assertGreater(dec_res["arms"]["win"]["primary_base_mean"], 0.0)
            self.assertLess(dec_res["arms"]["flat"]["primary_base_mean"], 0.0)

    def test_causality_suite_catches_partial_window_peeker_and_solvency_marks_enforce_bounds(self):
        grid = _synthetic_exam_grid("peek_q1", start="2023-07-03", n_days=120, drift_pts=10.0)
        inst = lucid_bridge.load_instrument("MNQ")

        # Peeks strictly on sessions 10..25 (misses 0, mid_day=60, and nd-1=119, caught by quantile decision probes).
        def quarter_peeker(g, _inst, _params):
            rows = []
            for d in range(len(g.dates)):
                if not np.isfinite(g.C[d, 120]):
                    continue
                if 10 <= d <= 25:
                    if np.isfinite(g.C[d, 130]) and g.C[d, 130] > g.C[d, 120]:
                        rows.append((d, 120, 1, 1, 40, 120, 130))
                else:
                    rows.append((d, 120, 1, 1, 40, 120, 130))
            return np.asarray(rows, dtype=np.int64).reshape(-1, 7)

        with self.assertRaises(AssertionError):
            lucid_bridge.verify_causality_suite(grid, inst, quarter_peeker, {})

        # Rare auxiliary sleeve (sleeve_id=3 on days 37 & 41 among 120 causal sleeve_id=1 events)
        # peeking 5 bars ahead evades pooled quantiles but is caught by per-sleeve decision probes.
        def rare_sleeve_peeker(g, _inst, _params):
            rows = []
            for d in range(len(g.dates)):
                if np.isfinite(g.C[d, 120]):
                    rows.append((d, 120, 1, 1, 40, 120, 130))
                if d in (37, 41) and np.isfinite(g.C[d, 125]):
                    rows.append((d, 120, 3, 1, 40, 120, 130))
            return np.asarray(rows, dtype=np.int64).reshape(-1, 7)

        with self.assertRaises(AssertionError):
            lucid_bridge.verify_causality_suite(grid, inst, rare_sleeve_peeker, {})

        # Short-only look-ahead on the same sleeve_id=3 where longs dominate and stay strictly causal
        # (including first, median, and last sleeve_id=3 rows) must be caught by per-(sleeve, side) probes.
        def short_only_same_sleeve_peeker(g, _inst, _params):
            rows = []
            for d in range(len(g.dates)):
                if not np.isfinite(g.C[d, 120]):
                    continue
                if d in (13, 23, 34, 45, 78):
                    if np.isfinite(g.C[d, 130]):
                        rows.append((d, 120, 3, -1, 40, 120, 130))
                else:
                    rows.append((d, 120, 3, 1, 40, 120, 130))
            return np.asarray(rows, dtype=np.int64).reshape(-1, 7)

        with self.assertRaises(AssertionError):
            lucid_bridge.verify_causality_suite(grid, inst, short_only_same_sleeve_peeker, {})

        with tempfile.TemporaryDirectory() as td:
            pack = Path(td) / "alpha_solvency"
            _write_locked_pack(pack, _CAUSAL_STRATEGY_SRC)
            ledger = Path(td) / "solvency.jsonl"
            g2 = _synthetic_exam_grid("solv_fixture", start="2023-07-03", n_days=440, drift_pts=45.0)
            res = private_exam.run_private_exam(
                pack,
                primary_grid=g2,
                secondary_grid=g2,
                exam_window=(g2.dates[130], g2.dates[-1]),
                exam_halves={"H1": (g2.dates[130], g2.dates[280]), "H2": (g2.dates[281], g2.dates[-1])},
                warmup_end_date=g2.dates[130],
                horizon=252,
                bootstrap_stride=21,
                blocks=(21, 63),
                B=32,
                seed=42,
                q_fdr=0.05,
                exam_ledger_path=ledger,
                git_sha="synthetic_solv_fixture",
            )
            marks = res["arms"]["win"]["marks"]
            self.assertTrue(marks["base_ruin_le_incumbent"])
            self.assertTrue(marks["stress_ruin_le_incumbent"])
            self.assertEqual(res["arms"]["win"]["primary_base_p_ruin"], 0.0)
            self.assertIn("incumbent_p_ruin", res["arms"]["win"]["stresses"]["list_223"])
            with self.assertRaisesRegex(ValueError, "max_stress_ruin"):
                private_exam.run_private_exam(pack, max_stress_ruin=-0.1, exam_ledger_path=ledger, git_sha="bad")

            # Verify failing case: non-zero candidate ruin on measured_1 above stock fails stress_ruin_le_incumbent.
            orig_price = lucid_bridge.price_phase1_tape
            orig_sim = lucid_bridge._simulate_fleet_matrix
            measured_arm_calls = [0]
            in_measured = [False]

            def _track_price(*args, **kwargs):
                sc_arg = args[6] if len(args) > 6 else kwargs.get("scenario", {})
                in_measured[0] = sc_arg.get("friction") == "measured_1"
                return orig_price(*args, **kwargs)

            def _inject_measured_ruin(*args, **kwargs):
                cash, row = orig_sim(*args, **kwargs)
                if in_measured[0]:
                    measured_arm_calls[0] += 1
                    # Call 1 is incumbent_v9; call 2 is first candidate arm ("win").
                    if measured_arm_calls[0] == 2:
                        row = {**row, "p_ruin": 0.0005}
                return cash, row

            lucid_bridge.price_phase1_tape = _track_price
            lucid_bridge._simulate_fleet_matrix = _inject_measured_ruin
            try:
                fail_res = private_exam.run_private_exam(
                    pack,
                    primary_grid=g2,
                    secondary_grid=g2,
                    exam_window=(g2.dates[130], g2.dates[-1]),
                    exam_halves={"H1": (g2.dates[130], g2.dates[280]), "H2": (g2.dates[281], g2.dates[-1])},
                    warmup_end_date=g2.dates[130],
                    horizon=252,
                    bootstrap_stride=21,
                    blocks=(21, 63),
                    B=32,
                    seed=42,
                    q_fdr=0.05,
                    allow_reproduce=True,
                    exam_ledger_path=ledger,
                    git_sha="synthetic_solv_fail_fixture",
                )
            finally:
                lucid_bridge.price_phase1_tape = orig_price
                lucid_bridge._simulate_fleet_matrix = orig_sim
            self.assertEqual(fail_res["arms"]["win"]["verdict"], "EXAM_FAIL")
            self.assertFalse(fail_res["arms"]["win"]["marks"]["stress_ruin_le_incumbent"])

    def test_surgical_standalone_uses_symmetric_incumbent_delay_and_delays_new_entries(self):
        surgical_src = """
import numpy as np
from harness import signals
MODE = "standalone"
EVAL_MODE = "same"
PARAM_GRID = {"surgical": {"add_new": True}}
def generate_events(g, inst, params):
    _, inc = signals.build_events(g, include_s6=False)
    rows = []
    for r in inc:
        d, m, s, side = int(r[0]), int(r[1]), int(r[2]), int(r[3])
        if s == 2:
            rows.append((d, m, s, side, 40, 160, 1095))
    if params["add_new"]:
        for d in range(len(g.dates)):
            if np.isfinite(g.C[d, 120]):
                rows.append((d, 120, 4, 1, 40, 120, 130))
    return np.asarray(rows, dtype=np.int64).reshape(-1, 7)
"""
        with tempfile.TemporaryDirectory() as td:
            pack = Path(td) / "alpha_surgical"
            _write_locked_pack(pack, surgical_src)
            ledger = Path(td) / "private_exam_surg.jsonl"
            grid = _synthetic_exam_grid("unadj_surg", start="2023-07-03", n_days=440, drift_pts=45.0, incumbent_trend=True)
            res = private_exam.run_private_exam(
                pack,
                primary_grid=grid,
                secondary_grid=grid,
                exam_window=(grid.dates[130], grid.dates[-1]),
                exam_halves={"H1": (grid.dates[130], grid.dates[280]), "H2": (grid.dates[281], grid.dates[-1])},
                warmup_end_date=grid.dates[130],
                horizon=252,
                bootstrap_stride=21,
                blocks=(21, 63),
                B=32,
                seed=42,
                q_fdr=0.05,
                exam_ledger_path=ledger,
                git_sha="synthetic_surgical_fixture",
            )
            arm = res["arms"]["surgical"]
            self.assertGreater(arm["preserved_incumbent_entries"], 100)
            self.assertIn("symmetric_delayed_base_mean", arm)
            self.assertIn("symmetric_delayed_delta_vs_inc", arm)
            self.assertTrue(arm["marks"]["delayed_entry_positive"])

            # Also verify symmetric delay path under decoupled EVAL_MODE = "incumbent_v48"
            # (allow +1-bar delayed native VORB fill on bar 962 so delayed v48 evaluations can pass).
            grid_v48 = _synthetic_exam_grid("unadj_surg_v48", start="2023-07-03", n_days=440, drift_pts=45.0, incumbent_trend=True)
            grid_v48.O[:, 962] = grid_v48.O[:, 961]
            grid_v48.H[:, 962] = grid_v48.H[:, 961]
            grid_v48.L[:, 962] = grid_v48.L[:, 961]
            grid_v48.C[:, 962] = grid_v48.C[:, 961]
            pack_v48 = Path(td) / "alpha_surgical_v48"
            _write_locked_pack(pack_v48, surgical_src.replace('EVAL_MODE = "same"', 'EVAL_MODE = "incumbent_v48"'))
            res_v48 = private_exam.run_private_exam(
                pack_v48,
                primary_grid=grid_v48,
                secondary_grid=grid_v48,
                exam_window=(grid_v48.dates[130], grid_v48.dates[-1]),
                exam_halves={"H1": (grid_v48.dates[130], grid_v48.dates[280]), "H2": (grid_v48.dates[281], grid_v48.dates[-1])},
                warmup_end_date=grid_v48.dates[130],
                horizon=252,
                bootstrap_stride=21,
                blocks=(21, 63),
                B=32,
                seed=42,
                q_fdr=0.05,
                exam_ledger_path=ledger,
                git_sha="synthetic_surgical_v48_fixture",
            )
            arm_v48 = res_v48["arms"]["surgical"]
            self.assertGreater(arm_v48["preserved_incumbent_entries"], 100)
            self.assertIn("symmetric_delayed_base_mean", arm_v48)
            self.assertTrue(arm_v48["marks"]["delayed_entry_positive"])

    @unittest.skipUnless(os.environ.get("PHASE1_HOST_TEST") == "1", "Set PHASE1_HOST_TEST=1 for host bwrap isolation proof")
    def test_dev_train_and_private_exam_sandbox_boundaries(self):
        ws = Path(__file__).resolve().parents[1]
        pack = f"tmp_dev_train_iso_{os.getpid()}"
        pack_dir = ws / "packs" / pack
        try:
            with tempfile.TemporaryDirectory() as td:
                state = Path(td) / "state"
                (state / "data").mkdir(parents=True)
                u_src, n_src = _make_synthetic_parquets(state / "data")
                (state / "data" / "mnq_tbbo_windows_202601_05.parquet").write_bytes(b"SECRET_2026_QUOTES")
                (state / "data" / "mnq_tbbo_boundaries_202601_05.parquet").write_bytes(b"SECRET_2026_BOUNDS")
                (state / "data" / "MANIFEST.sha256").write_text(
                    f"{hashlib.sha256(u_src.read_bytes()).hexdigest()}  {u_src.name}\n"
                    f"{hashlib.sha256(n_src.read_bytes()).hexdigest()}  {n_src.name}\n",
                    encoding="utf-8",
                )
                data.extract_mnq_dev_train(u_src, n_src, state / "data" / "dev_train")
                clean_env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
                clean_env["HARNESS_STATE"] = str(state)

                # Two consecutive --mode=sweep --private-exam runs persist seq 1 -> seq 2 on the host.
                write_probe = (
                    "from harness import private_exam\n"
                    "p = private_exam.default_exam_ledger_path()\n"
                    "rec = private_exam._append_private_exam_record(p, {'event': 'TEST_PERSIST'})\n"
                    "print('SEQ', rec['seq'])\n"
                )
                for expected_seq in (1, 2):
                    r_sw = subprocess.run(
                        [
                            str(ws / "scripts" / "sandbox.sh"),
                            "--mode=sweep", "--allow-high-load", "--phase", "phase1", "--private-exam", "--",
                            "env", f"PYTHONPATH={ws / 'src'}", "python3", "-B", "-c", write_probe,
                        ],
                        env=clean_env, capture_output=True, text=True, check=True,
                    )
                    self.assertIn(f"SEQ {expected_seq}", r_sw.stdout)

                host_ledger = state / "registry" / "private_exam" / "phase1_private_exam.jsonl"
                self.assertTrue(host_ledger.is_file())
                self.assertEqual(len(private_exam._read_ledger_rows(host_ledger)), 2)
                private_exam.verify_private_exam_chain(host_ledger)

                # --dev-train agent reads 2019-2023 train slice ONLY; 2024+ dev bars, 2026 quotes, and host private exam ledger are invisible.
                iso_probe = (
                    "import os, sys\n"
                    "from harness import data\n"
                    "assert os.environ.get('HARNESS_DEV_TRAIN') == '1'\n"
                    "assert data.load_unadj_train().dates == ['2023-12-28', '2023-12-29']\n"
                    "assert data.load_nt_backadj_train().dates == ['2023-12-28', '2023-12-29']\n"
                    "for forbidden in sys.argv[1:]:\n"
                    "    assert not os.path.exists(forbidden), f'LEAKED: {forbidden}'\n"
                    "print('DEV_TRAIN_ISOLATION_OK')\n"
                )
                r = subprocess.run(
                    [
                        str(ws / "scripts" / "sandbox.sh"),
                        "--mode=agent", "--phase", "phase1", "--worker-pack", pack, "--dev-train", "--",
                        "python3", "-B", "-c", iso_probe,
                        str(u_src), str(n_src),
                        str(state / "data" / "mnq_tbbo_windows_202601_05.parquet"),
                        str(host_ledger),
                    ],
                    env=clean_env, capture_output=True, text=True, check=True,
                )
                self.assertIn("DEV_TRAIN_ISOLATION_OK", r.stdout)
        finally:
            shutil.rmtree(pack_dir, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
