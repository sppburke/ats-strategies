"""Unit and integration tests for 2019-2023 dev_train slicing and lead-only private_exam scoring."""
from __future__ import annotations

from functools import partial
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from harness import data, datasets, lucid_bridge, private_exam


HOST_STRATEGY = """
import numpy as np
from harness import context
MODE = "standalone"
EVAL_MODE = "same"
PARAM_GRID = {"a": {"stop": 40}}
def generate_events(grid, inst, params):
    if grid.dataset_id.endswith("train"):
        daily = context.load_daily_context(grid)
        assert np.array_equal(daily.synthetic.notna(), np.isfinite(grid.C).any(axis=1))
    rows = [(d, 930, 1, 1, params["stop"], 80, 975)
            for d in range(len(grid.dates)) if np.isfinite(grid.C[d, 930])]
    return np.array(rows, dtype=np.int64).reshape(-1, 7)
"""


def make_synthetic_feeds(root: Path, *, native=False, rally=25) -> tuple[Path, Path]:
    """Small positive, causal synthetic fixture spanning warm-up, both passes and both exam halves."""
    root.mkdir(parents=True, exist_ok=True)
    sessions = []
    for year in range(2019, 2027):
        dates = pd.bdate_range(max(data.FIRST_SESSION, f"{year}-01-01"), min(data.RESEARCH[0], f"{year}-12-31"))
        dates = dates[~dates.strftime("%Y-%m-%d").isin([*data.CME_HALF_DAYS, *data.UNADJ_DEFECTS, *data.NT_CORRUPT])]
        count = 25 if year == 2019 else 55 if year <= 2023 else 90
        if native:
            count = 125 if year == 2019 else 45 if year <= 2023 else 90
        sessions.extend(dates[np.linspace(0, len(dates) - 1, count, dtype=int)])
    m = np.r_[1, 61, 895:1381] if native else np.arange(925, 980)
    closed = pd.DatetimeIndex(sessions).repeat(len(m)) + pd.to_timedelta(np.tile(m - 420, len(sessions)), unit="m")
    opened = closed.tz_localize(data.CHICAGO).tz_convert("UTC") - pd.Timedelta(minutes=1)
    price = 16000.0 + np.tile(np.clip(m - 936, 0, 30), len(sessions))
    bars = pd.DataFrame(dict(open=price, high=price + 1, low=price - 1, close=price, volume=100.0))
    if native:
        # After a pre-cash rally, break the opening range at 960 and the prior range at 1110.
        minute = np.tile(m, len(sessions))
        price = 16000.0 + np.select([minute == 905, (minute >= 960) & (minute <= 963),
                                     (minute >= 1110) & (minute <= 1112)], [rally, 8, 60], 0)
        bars = pd.DataFrame(dict(open=price, high=price + 1, low=price - 1, close=price, volume=100.0))
        bars.loc[minute == 963, "high"] += 20
    u_src, n_src = root / data.UNADJ_DEV.name, root / data.NT_BACKADJ_DEV.name
    bars.assign(ts=opened).to_parquet(u_src, index=False)
    bars.assign(time=closed).to_parquet(n_src, index=False)
    for src in (u_src, n_src):
        data._write_manifest_entry(root / "MANIFEST.sha256", src.name, hashlib.sha256(src.read_bytes()).hexdigest())
    return u_src, n_src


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


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_registration(pack: Path) -> None:
    (pack / "REGISTRATION.md").write_text("# Locked Candidate\n", encoding="utf-8")
    files = ("REGISTRATION.md", "strategy.py", "DEV_ADMISSION_RECEIPT.json")
    (pack / "REGISTRATION.sha256").write_text("".join(f"{_digest(pack / f)}  {f}\n" for f in files))


def _write_locked_pack(pack_dir: Path, strategy_code: str) -> dict[str, str]:
    pack_dir.mkdir(parents=True, exist_ok=True)
    (pack_dir / "strategy.py").write_text(strategy_code, encoding="utf-8")
    (pack_dir / "DEV_ADMISSION_RECEIPT.json").write_text("{}")
    write_registration(pack_dir)
    return _pins(pack_dir)


def _pins(pack: Path) -> dict[str, str]:
    return {"registration_sha256": _digest(pack / "REGISTRATION.sha256"),
            "receipt_sha256": _digest(pack / "DEV_ADMISSION_RECEIPT.json")}


def _synthetic_admission(pack, **pins):
    manifest, mod = private_exam.load_verified_strategy(pack)
    return dict(mode=mod.MODE, eval_mode=mod.EVAL_MODE, param_grid=mod.PARAM_GRID,
                execution_config=lucid_bridge.execution_config(mod.generate_events), plateau_evidence={},
                strategy_sha256=manifest["strategy.py"], measured_cost="a" * 64)


def exercise_admitted_exam(pack: Path) -> None:
    """Host proof, after the real frozen validation and registration in an isolated synthetic checkout."""
    from harness import research_lab

    pins = _pins(pack)
    tc = unittest.TestCase()
    ledger = private_exam.default_exam_ledger_path()
    tc.assertFalse(ledger.exists())
    receipt = json.loads((pack / "DEV_ADMISSION_RECEIPT.json").read_bytes())
    delay = receipt["selection"]["a"]["delay_base"]["feeds"]["nt"]["arms"]["cand"]["base"]["21"]
    tc.assertTrue(research_lab._cell_ok(delay, "delay_base"))
    tc.assertFalse(research_lab._cell_ok({**delay, "p_ruin": 0.0003}, "delay_base"))
    screen = research_lab._screen_dev_train

    def negative_measured(*args, **kwargs):
        scored = screen(*args, **kwargs)
        cell = scored["feeds"]["nt"]["arms"]["a"]["measured_1"][63]
        cell.update(mean=cell["incumbent_mean"] - 1, delta=-1.0)
        return scored

    with (patch.object(data, "load_unadj_dev") as primary, patch.object(data, "load_nt_backadj") as secondary,
          patch.object(datasets, "verified_dataset_hashes") as exam_hashes):
        for name in pins:
            with tc.assertRaises(ValueError):
                private_exam.run_private_exam(pack, **{**pins, name: "0" * 64})
        with tc.assertRaises(TypeError):
            private_exam.run_private_exam(pack, primary_grid=data.load_unadj_train(), secondary_grid=data.load_nt_backadj_train())
        with tc.assertRaises(TypeError):
            private_exam.run_private_exam(pack)
        with (patch.object(research_lab, "verify_dev_admission_receipt", return_value=receipt),
              patch.object(research_lab, "_screen_dev_train", negative_measured),
              tc.assertRaisesRegex(ValueError, "measured-cost")):
            private_exam.run_private_exam(pack, **pins)
        for loader in (primary, secondary, exam_hashes):
            loader.assert_not_called()
    tc.assertFalse(ledger.exists())

    batch = private_exam.freeze_exam_batch({pack.name: pins["registration_sha256"]})
    result = private_exam.run_private_exam(pack, **pins)
    grade = private_exam.grade_exam_batch(batch)
    rows = private_exam._read_ledger_rows(ledger)
    tc.assertEqual([r["event"] for r in rows],
                   ["EXAM_BATCH_FROZEN", "EXAM_START", "EXAM_COMPLETE", "EXAM_BATCH_COMPLETE"])
    tc.assertEqual(rows[1]["receipt_sha256"], pins["receipt_sha256"])
    tc.assertEqual(len(rows[1]["measured_cost_sha256"]), 64)
    tc.assertEqual(rows[2]["arms"], result["arms"])
    tc.assertEqual(rows[2]["arms"]["a"]["verdict"], "EXAM_PASS")
    tc.assertTrue(rows[2]["arms"]["a"]["bh_fdr_passed"])
    tc.assertEqual(rows[3]["discoveries"], {pack.name: result["ledger_entry_hash"]})
    tc.assertEqual(grade["total_arms"], 1)
    tc.assertEqual(grade["passing"], grade["arms"])
    tc.assertEqual(grade["ledger_entry_hash"], private_exam.verify_private_exam_chain())
    print("PRIVATE_EXAM_OK")


def _score_synthetic(pack: Path, grid: data.BarGrid, **overrides):
    """No admission, data loading, or private registry access."""
    _, mod = private_exam.load_verified_strategy(pack)
    settings = dict(exam_window=(grid.dates[130], grid.dates[-1]), warmup_end_date=grid.dates[130],
                    exam_halves={"H1": (grid.dates[130], grid.dates[280]), "H2": (grid.dates[281], grid.dates[-1])},
                    B=64, seed=42)
    return private_exam._score_grids(
        strategy_fn=mod.generate_events, param_grid=mod.PARAM_GRID, mode=mod.MODE, eval_mode=mod.EVAL_MODE,
        p_grid=grid, s_grid=grid, **{**settings, **overrides},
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


NATIVE_STRATEGY = """
import numpy as np
MODE = "composite"
EVAL_MODE = "same"
PARAM_GRID = {"native": {"target": 60}}
MAX_FILLS_PER_DAY = 1
FILL_SLEEVES = (2, 3)

def generate_events(grid, instrument, params):
    return np.array([(d, 900, 1, 1, 40, 80, 915) for d in range(len(grid.days))
                     if np.isfinite(grid.C[d, 900])], dtype=np.int64).reshape(-1, 7)

def modify_native_events(grid, A, eo_inc, E_inc, params):
    return {tuple(r[:4]): ({"stop_ticks": 40, "target_ticks": params["target"], "risk_scale_bps": 9000}
                          if r[2] == 2 else {"keep": False}) for r in E_inc}
"""


class DevTrainAndPrivateExamTests(unittest.TestCase):
    def setUp(self):
        from test_tbbo import use_synthetic_archive
        use_synthetic_archive(self)

    def _assert_native_roles(self, grid, mod):
        from harness import fleet_sim, signals

        A = signals.compute_yardstick(grid)
        stock = lucid_bridge.build_phase1_tape(grid, A, None, mode="incumbent")
        _, original = signals.build_events(grid)
        self.assertEqual(set(original[:, 2]), {2, 3})
        challenger, _ = lucid_bridge.build_challenger_tape(
            grid, A, mod.generate_events, mod.PARAM_GRID["native"], mode=mod.MODE,
            instrument=lucid_bridge.load_instrument("MNQ"),
        )
        self.assertEqual(set(challenger[1][:, 2]), {2, 4})
        policy = lucid_bridge.lucid_phase1_policy()
        with self.assertRaisesRegex(ValueError, "uncapped"):
            lucid_bridge.price_roles(
                grid, A, stock, challenger, lucid_bridge.SCENARIOS["base"], policy._replace(max_fills_per_day=2),
                eval_mode="same", strategy_fn=mod.generate_events, warmup_end_date="2019-12-31",
            )
        day = len(A) - 1
        for mode, eval_codes, funded_codes, gain in (
            ("stock", [2, 3], [2, 3], 3.25),
            ("challenger_eval_only", [4, 2], [2, 3], 3.25),
            ("incumbent_v48", [2, 3], [4, 2], 15.0),
            ("same", [4, 2], [4, 2], 15.0),
        ):
            eo, E, P, ev, pol = lucid_bridge.price_roles(
                grid, A, stock, challenger, lucid_bridge.SCENARIOS["base"], policy,
                eval_mode=mode, strategy_fn=mod.generate_events, warmup_end_date="2019-12-31",
            )
            self.assertEqual(ev.E[ev.eo[day]:, 2].tolist(), eval_codes)
            self.assertEqual(E[eo[day]:, 2].tolist(), funded_codes)
            self.assertEqual(ev.max_fills_per_day, int(4 in eval_codes))
            self.assertEqual(pol.max_fills_per_day, int(4 in funded_codes))
            k = eo[day] + funded_codes.index(2)
            self.assertEqual(E[k, 6], 2.5)
            self.assertEqual((P[k, 1], P[k, 2], P[k, 3]), (963, gain, 2))
            self.assertTrue(fleet_sim.check_cross_account_hedging(np.arange(day - 30, day), A, eo, E, P, ev, pol))
        np.testing.assert_array_equal(stock[1], original)

    def test_native_single_arm_promotion(self):
        from harness import context, phase1_frontier as frontier, prop_bridge, registry, research_lab, stats
        from test_phase1_frontier import seed_synthetic
        from test_phase1_orchestration import HostFlow

        state = Path(os.environ["HARNESS_STATE"])
        root, pack = state / "data", state / "packs/native_case"
        u, n = make_synthetic_feeds(root, native=True)
        self.enterContext(patch.multiple(data, STATE_ROOT=state, MNQ_PACK=state / "packs/mnq_fast50k",
                                         UNADJ_DEV=u, NT_BACKADJ_DEV=n))
        revision = "a" * 40
        self.enterContext(patch.object(lucid_bridge.studies, "code_version", return_value=revision))
        self.enterContext(patch.dict(os.environ, HARNESS_CODE_VERSION=revision, HARNESS_PHASE="phase1"))
        # Keep the cold unit suite within the build sandbox. The registered study still uses its full alpha budget.
        self.enterContext(patch.object(research_lab, "_B", 64))
        HostFlow()._stage_quotes(root)
        HostFlow()._write_quote_handoff(state, state)
        data.extract_mnq_dev_train()
        data.extract_mnq_pass1()
        daily = root / "dev_train/context/daily_context.parquet"
        daily.parent.mkdir()
        pd.DataFrame({"date": ["2020-01-02", "2022-01-03"], "synthetic": [1, 2]}).to_parquet(daily)
        data._write_manifest_entry(daily.parent / "MANIFEST.sha256", daily.name, _digest(daily))
        context.extract_pass1_context()
        seed_synthetic(state / "history")
        reg = registry.Phase1Registry()
        reg.init()
        for folder in ("ledger", "reports"):
            (pack / folder).mkdir(parents=True)
        mechanism = "synthetic native"
        claim = frontier.claim(pack, mechanism, {"components": ["range"], "inputs": ["close"]})
        self.enterContext(patch.dict(os.environ, HARNESS_CLAIM_ID=claim))
        (pack / "strategy.py").write_text(NATIVE_STRATEGY)
        mod = private_exam.load_strategy_bytes(pack, _digest(pack / "strategy.py"))
        grid = mod.PARAM_GRID
        request = dict(mode=mod.MODE, eval_mode=mod.EVAL_MODE, arms=list(grid), param_grid=grid,
                       settings={}, kill_rule="all_dev_gates")
        (pack / "reports/FREEZE.json").write_text(json.dumps(request))
        ledger = stats.TrialLedger(pack / "ledger/trials.jsonl")
        ledger.seed_prior_trials(registry.PRIOR_MNQ_TRIALS)
        with patch.dict(os.environ, HARNESS_DEV_TRAIN="1", HARNESS_PASS1_ONLY="1"):
            trial = ledger.preregister(claim, "native", grid["native"], research_lab._verified_inputs()[1], revision)
            u1, n1 = data.load_unadj_train(), data.load_nt_backadj_train()
            self._assert_native_roles(u1, mod)
            report = research_lab.role_attribution_report(u1, n1, mod.generate_events, grid["native"], B=32)
            self.assertTrue(report["diagnostic_only"])
            for feed in report["feeds"].values():
                self.assertEqual(len(feed["chronological"]["V11"]["starts"]), 21)
                rows = feed["blocks"][21]
                self.assertGreater(rows["V11"]["mean"], 0)
                self.assertAlmostEqual(rows["eval_contribution"], rows["V10"]["mean"] - rows["V00"]["mean"])
                self.assertAlmostEqual(rows["funded_contribution"], rows["V01"]["mean"] - rows["V00"]["mean"])
                self.assertAlmostEqual(rows["interaction"], rows["V11"]["mean"] - rows["V10"]["mean"]
                                       - rows["V01"]["mean"] + rows["V00"]["mean"])
            ledger.complete(trial, report, "screen")
            frontier.finish(pack, claim, 0)
            frontier.screen(pack)
            research_lab._screen_request(pack)
            frozen = frontier.freeze(pack)
        frontier.consume(pack)
        (pack / "DEV_ADMISSION_RECEIPT.json").touch()
        with patch.dict(os.environ, HARNESS_DEV_TRAIN="1", HARNESS_PASS1_ONLY="0",
                        HARNESS_FROZEN_VALIDATION_MANIFEST=str(pack / "FREEZE_TRANSITION.json")):
            receipt = research_lab.build_dev_admission_receipt(pack)
        frontier.finish(pack, claim, 0)
        self.assertTrue(stats.verify_dev_plateau_evidence(pack, receipt))
        for case in ("missing", "mixed"):
            damaged = json.loads(json.dumps(receipt))
            neighbors = damaged["plateau_evidence"]["neighbors"]
            if case == "missing":
                neighbors.pop()
            else:
                neighbors[0]["feeds"]["nt"]["window"][1] = "2023-12-31"
            with self.assertRaises(ValueError):
                stats.verify_dev_plateau_evidence(pack, damaged)
        self.assertTrue(receipt["zero_cross_account_hedging"])
        write_registration(pack)
        pins = _pins(pack)
        with patch.dict(os.environ, HARNESS_PRIVATE_EXAM="1"):
            batch = private_exam.freeze_exam_batch({pack.name: pins["registration_sha256"]})
            exam = private_exam.run_private_exam(pack, **pins)
            self.assertEqual(exam["overall_verdict"], "EXAM_PASS", exam["arms"]["native"]["marks"])
            self.assertTrue(exam["arms"]["native"]["marks"]["zero_cross_account_hedging"])
            grade = private_exam.grade_exam_batch(batch)
            self.assertEqual(private_exam.verify_private_exam_chain(), grade["ledger_entry_hash"])

        kwargs = dict(pack_dir=pack, mechanism_key=mechanism, delta_min=500., max_ruin_prob=0.0002,
                      max_outlay=5000., outlay_budget=2500., **pins)
        design = lucid_bridge.build_phase1_reservation_payload(grid, list(grid), **kwargs)
        for changes in ({"blocks": (21,)}, {"eras": dict(list(prop_bridge.INDEX_ERAS.items())[:1])},
                        {"registration_sha256": "0" * 64}):
            with self.assertRaises(ValueError):
                lucid_bridge.build_phase1_reservation_payload(grid, list(grid), **(kwargs | changes))
        for evidence in (design, exam):
            self.assertEqual(evidence["strategy_sha256"], frozen["strategy_sha256"])
            self.assertEqual(evidence["plateau_sha256"], registry.params_digest(receipt["plateau_evidence"]))
            self.assertEqual(evidence["execution_config"],
                             dict(modify_native_events=True, max_fills_per_day=1, fill_sleeves=[2, 3]))
        self.assertEqual(design["exam_sha256"], grade["ledger_entry_hash"])
        reservation = reg.reserve(mechanism, design, pack_id=pack.name, code_version=revision,
                                  pack_ledger_path=ledger.path, dataset_hashes=datasets.verified_exam_hashes(),
                                  quote_hashes=datasets.verified_quote_hashes("phase1"), **design["thresholds"])
        rid = reservation["reservation_id"]
        dest = pack / "reports/study.md"
        with patch.dict(os.environ, HARNESS_RESERVATION_ID=rid, HARNESS_STUDY_S=str(reservation["study_s"])):
            def score(**changes):
                return lucid_bridge.run_phase1_lucid_study(
                    "native-s4", None, None, grid, list(grid), study_s=reservation["study_s"],
                    ledger_path=ledger.path, report_out=dest, **(kwargs | changes),
                )

            for changes in (dict(seed=13), dict(receipt_sha256="1" * 64), dict(eval_mode="incumbent_v48")):
                with self.assertRaises(ValueError):
                    score(**changes)
            self.assertEqual(ledger.verify_chain(), receipt["ledger"]["head"])
            result = score()
            with self.assertRaisesRegex(ValueError, "already used"):
                score()
        self.assertEqual(result["verdict"], "CHANGE (PROVISIONAL_RETROSPECTIVE)", result["verdicts"])
        self.assertEqual(result["lead"], "native")
        self.assertEqual(result["ledger_head"], ledger.verify_chain())
        reg.complete(rid, result["verdict"], {}, ledger_head=ledger.verify_chain())
        self.assertTrue(reg.verify_chain())
        self.assertFalse(reg.status()["open_reservations"])
        self.assertTrue(frontier._frontier().verify_chain())
        self.assertEqual(frontier.ledger_snapshot(pack)["open"], 0)
        opened, closed = frontier._ledger(pack)[-2:]
        self.assertEqual(opened["params"]["reservation_id"], rid)
        self.assertEqual(closed["verdict"], stats.CHANGE)
        self.assertEqual(closed["status"], "COMPLETED")
        doc = json.loads(dest.read_text().split("```json")[1].split("```")[0])
        for record in (doc, opened["params"], result):
            self.assertEqual(registry.params_digest(record["design"]), registry.params_digest(design))
            self.assertEqual(record["pack_ledger_path_sha256"],
                             hashlib.sha256(str(ledger.path.resolve()).encode()).hexdigest())
        cells = closed["metrics"]["primary_base"]
        self.assertEqual(doc["primary_base"], cells)
        self.assertEqual({(r["era"], r["L"]) for r in cells},
                         {(era, L) for era in prop_bridge.INDEX_ERAS for L in (21, 63)})
        for row in cells:
            self.assertEqual(row["arm"], "native")
            self.assertEqual(row["p_ruin"], 0)
            for baseline in ("inc", "zero"):
                self.assertGreaterEqual(row["delta_vs_" + baseline], 500.)
                self.assertLessEqual(row["p_adj_vs_" + baseline], registry.alpha_for_study(reservation["study_s"]))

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
                changed = out_dir / data.UNADJ_TRAIN.name
                pd.read_parquet(changed).assign(volume=999).to_parquet(changed, index=False)
                with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                    datasets.verified_train_hashes()
            finally:
                data.STATE_ROOT = old_state

    def test_manifest_verification_delay_and_bh(self):
        with tempfile.TemporaryDirectory() as td:
            pack = Path(td) / "pack_a"
            _write_locked_pack(pack, _CAUSAL_STRATEGY_SRC)
            verified = private_exam.verify_registration_manifest(pack)
            self.assertEqual(set(verified), {"REGISTRATION.md", "strategy.py", "DEV_ADMISSION_RECEIPT.json"})
            manifest = pack / "REGISTRATION.sha256"
            manifest.write_text("\n".join(manifest.read_text().splitlines()[:-1]))
            with self.assertRaisesRegex(ValueError, "must cover DEV_ADMISSION_RECEIPT.json"):
                private_exam.verify_registration_manifest(pack)
            write_registration(pack)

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

    def test_failed_admission_precedes_exam_inputs_and_start(self):
        with (tempfile.TemporaryDirectory() as td,
              patch.dict(os.environ, HARNESS_STATE=td, HARNESS_PRIVATE_EXAM="1"),
              patch.object(data, "load_unadj_dev") as primary,
              patch.object(data, "load_nt_backadj") as secondary,
              patch.object(datasets, "verified_dataset_hashes") as exam_hashes):
            pack = Path(td) / "candidate"
            pins = _write_locked_pack(pack, _CAUSAL_STRATEGY_SRC)
            with patch.dict(os.environ, HARNESS_DEV_TRAIN="1"), self.assertRaisesRegex(RuntimeError, "dev-train"):
                private_exam.run_private_exam(pack, **pins)
            with patch.dict(os.environ, HARNESS_PASS1_ONLY="1"), self.assertRaisesRegex(RuntimeError, "dev-train"):
                private_exam.run_private_exam(pack, **pins)
            with patch.dict(os.environ, HARNESS_PRIVATE_EXAM="0"), self.assertRaisesRegex(RuntimeError, "private-exam"):
                private_exam.run_private_exam(pack, **pins)
            grid = _synthetic_exam_grid("real_grid_type", n_days=1)
            for kw in ({"primary_grid": grid, "secondary_grid": grid}, {"require_manifest": False},
                       {"param_grid": {}}, {"mode": "composite"}, {"eval_mode": "same"},
                       {"strategy_fn": lambda *_: None}, {"max_base_ruin": 1.0}, {"exam_ledger_path": "untrusted"}):
                with self.subTest(kw=kw.keys()), self.assertRaises(TypeError):
                    private_exam.run_private_exam(pack, **pins, **kw)
            with self.assertRaises(TypeError):
                private_exam.run_private_exam(pack)
            with self.assertRaisesRegex(ValueError, "boolean"):
                private_exam.run_private_exam(pack, **pins, allow_reproduce="false")
            with self.assertRaises(ValueError):
                private_exam.run_private_exam(pack, **pins)
            with (patch("harness.research_lab.verify_post_freeze_measured_cost", side_effect=ValueError("measured")),
                  self.assertRaisesRegex(ValueError, "measured")):
                private_exam.run_private_exam(pack, **pins)
            original = _digest(pack / "strategy.py")
            _write_locked_pack(pack, 'raise AssertionError("Changed executable loaded")')
            with (patch("harness.research_lab.verify_post_freeze_measured_cost",
                        return_value={"strategy_sha256": original}),
                  self.assertRaisesRegex(ValueError, "lock changed")):
                private_exam.run_private_exam(pack, **pins)
            for loader in (primary, secondary, exam_hashes):
                loader.assert_not_called()
            self.assertFalse(private_exam.default_exam_ledger_path().exists())

    def test_synthetic_scoring_two_arms_peeker_and_decoupled_mode(self):
        with (tempfile.TemporaryDirectory() as td,
              patch.object(data, "load_unadj_dev", side_effect=AssertionError("market loader")),
              patch.object(data, "load_nt_backadj", side_effect=AssertionError("market loader"))):
            pack = Path(td) / "alpha_winner"
            _write_locked_pack(pack, _CAUSAL_STRATEGY_SRC)
            grid = _synthetic_exam_grid("unadj_fixture", drift_pts=45.0)
            res = _score_synthetic(pack, grid)
            self.assertEqual(res["overall_verdict"], "EXAM_PASS")
            self.assertEqual(res["passing_arms"], ["win"])
            self.assertEqual(res["arms"]["flat"]["verdict"], "EXAM_FAIL")
            self.assertTrue(res["arms"]["win"]["bh_fdr_passed"])
            self.assertFalse(res["arms"]["flat"]["bh_fdr_passed"])

            _write_locked_pack(pack, _PEEKING_STRATEGY_SRC)
            with self.assertRaises(AssertionError):
                _score_synthetic(pack, grid)

            _write_locked_pack(pack, _CAUSAL_STRATEGY_SRC.replace('EVAL_MODE = "same"', 'EVAL_MODE = "incumbent_v48"'))
            inc_grid = _synthetic_exam_grid("inc_fixture", drift_pts=45.0, incumbent_trend=True)
            dec_res = _score_synthetic(pack, inc_grid)
            self.assertGreater(dec_res["arms"]["win"]["primary_base_mean"], 0.0)
            self.assertLess(dec_res["arms"]["flat"]["primary_base_mean"], 0.0)
            self.assertFalse(private_exam.default_exam_ledger_path().exists())

    def test_frozen_batch_rejects_only_opposing_exposure(self):
        source = """
import numpy as np
MODE = "standalone"
EVAL_MODE = "same"
PARAM_GRID = {arms!r}
def generate_events(g, inst, params):
    rows = []
    for d in range(len(g.days)):
        if params["cross"] and np.isfinite(g.C[d, 61]):
            rows.append((d, 61, 1, 1, 1, 0, 65))
        if params["cross"] and np.isfinite(g.C[d, 62]):
            rows.append((d, 62, 2, -1, 40, 0, 65))
        if np.isfinite(g.C[d, 120]):
            rows.append((d, 120, 1, 1, 40, 120, 130))
    return np.asarray(rows, dtype=np.int64).reshape(-1, 7)
"""
        # Flat bars keep the funded one-tick long open while evaluation skips it and sells.
        grid = _synthetic_exam_grid("exposure", n_days=630, drift_pts=45.)
        for prices in (grid.O, grid.H, grid.L, grid.C):
            prices[:, 62:66] = 16000.
        root = Path(os.environ["HARNESS_STATE"])
        unsafe, safe = root / "unsafe", root / "safe"
        bad, good = {"cross": {"cross": True}}, {"win": {"cross": False}}
        first = _write_locked_pack(unsafe, source.format(arms=bad))
        second = _write_locked_pack(safe, source.format(arms=good))
        with (patch.dict(os.environ, HARNESS_PRIVATE_EXAM="1", HARNESS_CODE_VERSION="a" * 40),
              patch("harness.research_lab.verify_post_freeze_measured_cost", side_effect=_synthetic_admission),
              patch.object(data, "load_unadj_dev", return_value=grid),
              patch.object(data, "load_nt_backadj", return_value=grid),
              patch.object(datasets, "verified_dataset_hashes", return_value={}),
              patch.object(datasets, "verified_context_hashes", return_value={}),
              patch.object(private_exam, "_score_grids", partial(private_exam._score_grids, B=64))):
            batch = private_exam.freeze_exam_batch({unsafe.name: first["registration_sha256"],
                                                    safe.name: second["registration_sha256"]})
            rejected = private_exam.run_private_exam(unsafe, **first)
            self.assertEqual(rejected["overall_verdict"], "EXAM_FAIL")
            self.assertIsNone(rejected["lead"])
            self.assertFalse(rejected["arms"]["cross"]["admissible"])
            self.assertFalse(rejected["arms"]["cross"]["marks"]["zero_cross_account_hedging"])
            accepted = private_exam.run_private_exam(safe, **second)
            grade = private_exam.grade_exam_batch(batch)
            rows = private_exam._read_ledger_rows(private_exam.default_exam_ledger_path())
            self.assertEqual(rows[2]["event"], "EXAM_COMPLETE")
            self.assertEqual(rows[2]["arm_verdicts"], {"cross": "EXAM_FAIL"})
            self.assertEqual(rows[-1]["discoveries"], {unsafe.name: rejected["ledger_entry_hash"],
                                                       safe.name: accepted["ledger_entry_hash"]})
            self.assertEqual(grade["total_arms"], 2)
            self.assertEqual([g["arm"] for g in grade["passing"]], ["win"])
            arms = {g["arm"]: g for g in grade["arms"]}
            for correction in ("batch_bh_vs_inc", "batch_bh_vs_zero"):
                self.assertEqual(arms["cross"][correction]["p_raw"], 1.)
                self.assertEqual(arms["win"][correction]["threshold"], private_exam.EXAM_FDR / 2)

            with (patch.object(lucid_bridge, "_paired_chronological", side_effect=ValueError("invalid interval")),
                  self.assertRaisesRegex(ValueError, "invalid interval")):
                private_exam.run_private_exam(safe, **second, allow_reproduce=True)
            self.assertEqual(private_exam._read_ledger_rows(private_exam.default_exam_ledger_path())[-1]["event"],
                             "EXAM_FAILED")

        mixed = root / "mixed"
        _write_locked_pack(mixed, source.format(arms={**bad, **good}))
        result = _score_synthetic(mixed, grid)
        self.assertEqual(result["passing_arms"], ["win"])
        self.assertFalse(result["arms"]["cross"]["marks"]["zero_cross_account_hedging"])
        self.assertEqual(result["arms"]["win"]["bh_vs_inc"]["threshold"], private_exam.EXAM_FDR / 2)

    def test_private_ledger_duplicate_reproduction_abort_and_frozen_batch(self):
        def arm(p, passed):
            return {"verdict": "EXAM_PASS" if passed else "EXAM_FAIL", "marks": {"bh_fdr_passed": passed},
                    "bh_fdr_passed": passed, "bh_vs_inc": {"p_raw": p}, "bh_vs_zero": {"p_raw": p}}

        with (tempfile.TemporaryDirectory() as td,
              patch.dict(os.environ, HARNESS_STATE=td, HARNESS_PRIVATE_EXAM="1", HARNESS_CODE_VERSION="a" * 40),
              patch("harness.research_lab.verify_post_freeze_measured_cost", side_effect=_synthetic_admission),
              patch.object(data, "load_unadj_dev") as primary, patch.object(data, "load_nt_backadj") as secondary,
              patch.object(datasets, "verified_dataset_hashes", return_value={}) as bars,
              patch.object(datasets, "verified_context_hashes", return_value={}) as layers,
              patch.object(private_exam, "_score_grids") as score):
            ledger = private_exam.default_exam_ledger_path()
            one, two = Path(td) / "strong", Path(td) / "weak"
            first = _write_locked_pack(one, HOST_STRATEGY)
            second = _write_locked_pack(two, _CAUSAL_STRATEGY_SRC)
            with self.assertRaisesRegex(ValueError, "frozen batch membership"):
                private_exam.run_private_exam(one, **first)
            self.assertFalse(ledger.exists())
            for loader in (primary, secondary, bars, layers, score):
                loader.assert_not_called()
            batch = private_exam.freeze_exam_batch({one.name: first["registration_sha256"], two.name: second["registration_sha256"]})
            with self.assertRaisesRegex(ValueError, "unexamined"):
                private_exam.freeze_exam_batch({one.name: first["registration_sha256"]})
            with self.assertRaisesRegex(ValueError, "prior"):
                private_exam.run_private_exam(one, **first, allow_reproduce=True)
            changed = _synthetic_admission(one)
            changed["execution_config"]["max_fills_per_day"] = 1
            with patch("harness.research_lab.verify_post_freeze_measured_cost", return_value=changed):
                with self.assertRaisesRegex(ValueError, "does not match admitted"):
                    private_exam.run_private_exam(one, **first)
            primary.assert_not_called()
            score.return_value = {"arms": {"a": arm(0.001, True)}}
            strong = private_exam.run_private_exam(one, **first)
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                private_exam.run_private_exam(one, **first)
            repro = private_exam.run_private_exam(one, **first, allow_reproduce=True)
            self.assertTrue(repro["is_reproduction"])
            with self.assertRaisesRegex(ValueError, "incomplete"):
                private_exam.grade_exam_batch(batch)
            score.return_value = {"arms": {"win": arm(0.03, False), "flat": arm(0.90, False)}}
            weak = private_exam.run_private_exam(two, **second)
            grade = private_exam.grade_exam_batch(batch)
            self.assertEqual(grade["total_arms"], 3)
            self.assertEqual([g["arm"] for g in grade["passing"]], ["a"])
            rows = private_exam._read_ledger_rows(ledger)
            self.assertEqual(rows[-1]["discoveries"], {one.name: strong["ledger_entry_hash"], two.name: weak["ledger_entry_hash"]})
            self.assertEqual(rows[-2]["arms"], weak["arms"])
            self.assertEqual(private_exam.verify_private_exam_chain(), grade["ledger_entry_hash"])
            with self.assertRaisesRegex(ValueError, "already"):
                private_exam.grade_exam_batch(batch)

            score.side_effect = AssertionError("peeking")
            with self.assertRaisesRegex(AssertionError, "peeking"):
                private_exam.run_private_exam(one, **first, allow_reproduce=True)
            self.assertEqual([r["event"] for r in private_exam._read_ledger_rows(ledger)[-2:]], ["EXAM_START", "EXAM_FAILED"])
            ledger.write_text(ledger.read_text().replace("EXAM_PASS", "EXAM_FAIL", 1))
            with self.assertRaisesRegex(ValueError, "digest mismatch"):
                private_exam.verify_private_exam_chain()
            with self.assertRaisesRegex(ValueError, "digest mismatch"):
                private_exam.grade_exam_batch(batch)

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
            g2 = _synthetic_exam_grid("solv_fixture", drift_pts=45.0)
            res = _score_synthetic(pack, g2, B=32)
            marks = res["arms"]["win"]["marks"]
            self.assertTrue(marks["base_ruin_le_incumbent"])
            self.assertTrue(marks["stress_ruin_le_incumbent"])
            self.assertEqual(res["arms"]["win"]["primary_base_p_ruin"], 0.0)
            self.assertIn("incumbent_p_ruin", res["arms"]["win"]["stresses"]["list_223"])
            cells = res["arms"]["win"]["base_and_delay"]
            self.assertEqual(set(cells), {"primary_L21", "primary_L63", "secondary", "delay_base"})
            for cell in cells.values():
                self.assertEqual(cell["p_ruin"], 0.0)
                self.assertLessEqual(cell["worst5_outlay"], 5000.0)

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

            with (patch.object(lucid_bridge, "price_phase1_tape", _track_price),
                  patch.object(lucid_bridge, "_simulate_fleet_matrix", _inject_measured_ruin)):
                fail_res = _score_synthetic(pack, g2, B=32)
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
            grid = _synthetic_exam_grid("unadj_surg", drift_pts=45.0, incumbent_trend=True)
            res = _score_synthetic(pack, grid, B=32)
            arm = res["arms"]["surgical"]
            self.assertGreater(arm["preserved_incumbent_entries"], 100)
            self.assertIn("symmetric_delayed_base_mean", arm)
            self.assertIn("symmetric_delayed_delta_vs_inc", arm)
            self.assertTrue(arm["marks"]["delayed_entry_positive"])
            symmetric = arm["base_and_delay"]["delay_symmetric"]
            self.assertEqual(symmetric["mean"], arm["symmetric_delayed_base_mean"])
            self.assertIn("incumbent_p_ruin", symmetric)
            self.assertIn("worst5_outlay", symmetric)

            # Also verify symmetric delay path under decoupled EVAL_MODE = "incumbent_v48"
            # (allow +1-bar delayed native VORB fill on bar 962 so delayed v48 evaluations can pass).
            grid_v48 = _synthetic_exam_grid("unadj_surg_v48", start="2023-07-03", n_days=440, drift_pts=45.0, incumbent_trend=True)
            grid_v48.O[:, 962] = grid_v48.O[:, 961]
            grid_v48.H[:, 962] = grid_v48.H[:, 961]
            grid_v48.L[:, 962] = grid_v48.L[:, 961]
            grid_v48.C[:, 962] = grid_v48.C[:, 961]
            pack_v48 = Path(td) / "alpha_surgical_v48"
            _write_locked_pack(pack_v48, surgical_src.replace('EVAL_MODE = "same"', 'EVAL_MODE = "incumbent_v48"'))
            res_v48 = _score_synthetic(pack_v48, grid_v48, B=32)
            arm_v48 = res_v48["arms"]["surgical"]
            self.assertGreater(arm_v48["preserved_incumbent_entries"], 100)
            self.assertIn("symmetric_delayed_base_mean", arm_v48)
            self.assertTrue(arm_v48["marks"]["delayed_entry_positive"])

    @unittest.skipUnless(os.environ.get("PHASE1_HOST_TEST") == "1", "Set PHASE1_HOST_TEST=1 for host bwrap isolation proof")
    def test_dev_train_and_private_exam_sandbox_boundaries(self):
        import fcntl
        from datetime import datetime, timedelta, timezone
        from harness import context, registry, stats, studies
        from test_papers import stage_synthetic_papers
        from test_phase1_frontier import seed_synthetic
        from test_phase1_orchestration import HostFlow
        from test_tbbo import synthetic_deployment_receipt, synthetic_deployment_physics

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            ws, state = root / "checkout", root / "state"
            default = state / "synthetic_default"
            raw = state / "market_data"
            hub = state / "external_hub"
            legacy = state / "backtests"
            u_src, n_src = make_synthetic_feeds(state / "data")
            HostFlow()._stage_quotes(state / "data")
            HostFlow()._prepare_checkout(ws, state)
            priors = "DEV_TRAIN_PASS1_PRIORS.md"
            shutil.copyfile(data.ROOT / "packs" / priors, ws / "packs" / priors)
            sandbox = ws / "scripts/sandbox.sh"
            sandbox.write_text(sandbox.read_text().replace(f'DEFAULT_STATE="{data._DEFAULT_STATE}"',
                                                          f'DEFAULT_STATE="{default}"'))
            git = root / "git"
            git.write_text('#!/bin/sh\ncase "$3" in log|rev-parse) echo ' + 'a' * 40 + ';; status) ;; *) exit 2;; esac\n')
            git.chmod(0o700)
            env = {**os.environ, "HARNESS_STATE": str(state), "HARNESS_BACKTESTS_DIR": str(legacy),
                   "MARKET_DATA_ROOT": str(raw), "MARKET_DATA_HUB": str(hub), "PATH": f"{root}:{os.environ['PATH']}",
                   "PYTHONPATH": str(ws / "src"), "HARNESS_CODE_VERSION": "", "HARNESS_LOCK_DIR": str(state / ".locks"),
                   "HARNESS_DEPLOYMENT_VALIDATION": "1", "HARNESS_DEPLOYMENT_OWNER_PID": "123"}
            with patch.dict(os.environ, env), patch.object(data, "STATE_ROOT", state):
                seed_synthetic(root)
                stage_synthetic_papers(root / "library", state / "inputs")
                data.extract_mnq_dev_train(u_src, n_src)
                data.extract_mnq_pass1()
                folder = datasets.context_dir(dev_train=True)
                folder.mkdir()
                layer = folder / "daily_context.parquet"
                pd.DataFrame({"date": ["2020-01-02", "2022-01-03"], "eod_vix": [20.0, 21.0]}).to_parquet(layer)
                data._write_manifest_entry(folder / "MANIFEST.sha256", layer.name, _digest(layer))
                context.extract_pass1_context()

            private = Path("registry/private_exam/phase1_private_exam.jsonl")
            default.mkdir()
            # /tmp and /mnt/data are already hidden from workers. Keep a visible sibling as a control.
            external = Path(self.enterContext(tempfile.TemporaryDirectory(dir="/var/tmp")))
            publication = external / "publication"
            publication.mkdir()
            publication_alias = external / "alias"
            publication_alias.symlink_to(publication, target_is_directory=True)
            (publication / "control").touch()
            (publication / "legacy").mkdir()
            (publication / "legacy/execution_physics.json").symlink_to(publication / "previous/aggregate.json")
            promotion = {
                "ATS_EXECUTION_PHYSICS_DIR": str(publication_alias / "inputs"),
                "ATS_DEPLOYMENT_DIR": str(publication_alias / "deployment"),
                "ATS_EXECUTION_PHYSICS_OUT": str(publication_alias / "legacy/execution_physics.json"),
                "ATS_EXECUTION_PHYSICS_BROKER_SIM_OUT": str(publication_alias / "sim/snapshot.json"),
                "ATS_EXECUTION_PHYSICS_REAL_MONEY_OUT": str(publication_alias / "live/snapshot.json"),
                "ATS_RESEARCH_HARNESS_DIR": str(ws),
            }
            env.update(promotion, ATS_TELEMETRY_ENV=str(root / "unused"))
            service_env = external / "environment"
            service_env.write_text(
                f"UNRELATED_SERVICE_SETTING=$(touch {external / 'sourced'})\n"
                f"ATS_EXECUTION_PHYSICS_DIR='{publication_alias / 'inputs'}'\n"
                f'ATS_DEPLOYMENT_DIR="{publication_alias / "deployment"}"\n'
                + "\n".join(f"{key}={value}" for key, value in promotion.items() if key.endswith("_OUT"))
            )
            roots = (state, default, ws, publication)
            deployment = [str(base / name) for base in roots for name in (
                "inputs/execution_physics_broker_sim.json", "inputs/execution_physics_real_money.json",
                "deployment/deployment_broker_sim.json", "deployment/promotion_broker_sim.json",
                "deployment/ready_broker_sim.json", "deployment/decision_private.json", "deployment/trials.jsonl",
            )]
            legacy_physics = [str(base / "inputs/execution_physics.json") for base in roots]
            late = [base / private.parent / "late" for base in (state, default)]
            updates = ("inputs/execution_physics_real_money.json", "deployment/ready_real_money.json",
                       "previous/aggregate.json", "sim/snapshot.json", "live/snapshot.json")
            configured = [str(base / name) for base in (publication, publication_alias)
                          for name in (*updates, "inputs/execution_physics.json", "legacy/execution_physics.json")]
            publications = [publication / name for name in updates]

            def probe(mode, script, *options, active_state=state, initial=(), omit=None):
                hidden = deployment + configured
                probe_env = dict(env, HARNESS_STATE=str(active_state))
                if initial:
                    hidden += list(map(str, late))
                if "--dev-train" in options or "--private-exam" in options:
                    hidden += legacy_physics
                    for key in list(probe_env):
                        if key.startswith(("ATS_EXECUTION_PHYSICS_", "ATS_DEPLOYMENT_")) or key == "ATS_RESEARCH_HARNESS_DIR":
                            del probe_env[key]
                    probe_env["ATS_TELEMETRY_ENV"] = str(service_env)
                checks = f"""
import os
from pathlib import Path
assert "HARNESS_DEPLOYMENT_VALIDATION" not in os.environ and "HARNESS_DEPLOYMENT_OWNER_PID" not in os.environ
assert os.environ.keys().isdisjoint({[*promotion, 'ATS_TELEMETRY_ENV', 'UNRELATED_SERVICE_SETTING']!r})
assert not Path("{probe_env['ATS_TELEMETRY_ENV']}").is_file()
assert Path("{publication_alias / 'control'}").is_file()
print("ready", flush=True)
input()
assert not Path("{default / private}").exists()
for path in {hidden!r}:
    assert not Path(path).exists(), path
"""
                cmd = [sandbox, f"--mode={mode}", "--phase", "phase1", "--allow-high-load", *options,
                       "--", "python3", "-B", "-c", checks + script]
                if omit:
                    probe_env.pop(omit)
                if "--private-exam" in options:
                    probe_env["ACADEMIC_PAPERS_DB"] = deployment[0]
                with subprocess.Popen(cmd, cwd=ws, env=probe_env, text=True, stdin=subprocess.PIPE,
                                      stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
                    ready = proc.stdout.readline().strip()
                    if ready == "ready":
                        for marker in (*initial, *publications):
                            marker.parent.mkdir(parents=True, exist_ok=True)
                            pending = marker.with_suffix(".pending")
                            pending.touch()
                            pending.replace(marker)
                    _, error = proc.communicate("\n", timeout=60)
                    self.assertEqual((ready, proc.returncode), ("ready", 0), error)
                self.assertFalse((external / "sourced").exists())
                for marker in publications:
                    marker.unlink()

            probe("build", "", initial=late + list(map(Path, deployment)))
            for path in legacy_physics:
                Path(path).write_text("historical aggregate")
            (default / private).write_text("synthetic default marker")
            alias_state = root / "state_alias"
            alias_state.symlink_to(state, target_is_directory=True)
            raw.mkdir()
            markers = [raw / "raw_marker", hub / "hub_marker"]
            for alias in ("equities/alpaca", "futures/cme-1s"):
                target = state / Path(alias).name
                target.mkdir()
                markers.append(target / "alias_marker")
                dest = hub / alias
                dest.parent.mkdir(parents=True)
                dest.symlink_to(target, target_is_directory=True)
            for marker in markers:
                marker.write_text("synthetic")
            legacy_bar = legacy / "2026-12-08-per-future/data/bars/MNQ_m1.parquet"
            legacy_bar.parent.mkdir(parents=True)
            shutil.copyfile(n_src, legacy_bar)

            for seq, worker in enumerate(((), ("--worker-pack", "private_probe")), 1):
                probe("sweep", f"""
from harness import private_exam, tbbo
assert tbbo.archive_fixtures()["VORB_P90"] == 24
private_exam.freeze_exam_batch({{"synthetic_{seq}": "a" * 64}})
""", "--private-exam", *worker, active_state=alias_state if worker else state)
                self.assertEqual(len(private_exam._read_ledger_rows(state / private)), seq)
            private_exam.verify_private_exam_chain(state / private)

            masked = f"""
import os
from pathlib import Path
from harness import data
assert os.environ.get("HARNESS_PRIVATE_EXAM") != "1"
assert not Path("{state / private}").exists()
assert not Path("{default / private}").exists()
"""
            raw_hidden = f"""
assert not any(Path(p).exists() for p in {[str(p) for p in markers]!r})
assert not Path("{legacy_bar}").is_file()
"""
            probe("quick", masked + raw_hidden, omit="ATS_DEPLOYMENT_DIR")
            probe("agent", masked, "--worker-pack", "synthetic_probe", omit="ATS_EXECUTION_PHYSICS_DIR")
            probe("sweep", masked + raw_hidden)
            probe("build", masked + f"""
assert all(Path(p).is_file() for p in {[str(p) for p in markers]!r})
assert data.load_nt_backadj("parity").dates[-1] == "2026-07-31"
""")
            probe("agent", masked + raw_hidden + f"""
assert os.environ.get("HARNESS_DEV_TRAIN") == "1"
assert os.environ.get("HARNESS_PASS1_ONLY") == "1"
assert data.load_unadj_train().dates[-1] == "2021-12-31"
assert data.load_nt_backadj_train().dates[-1] == "2021-12-31"
assert not data.UNADJ_DEV.exists() and not data.NT_BACKADJ_DEV.exists()
assert not data.UNADJ_TRAIN.exists() and not data.NT_BACKADJ_TRAIN.exists()
assert not Path("{state / "data" / datasets.MNQ_QUOTES[0]}").exists()
""", "--worker-pack", "probe", "--dev-train", "--pass1-only", "--unscored",
                  "--mechanism", "isolation probe", "--params-json", '{"inputs":["close"],"components":["trend"]}')

            now = datetime.now(timezone.utc)
            receipt = synthetic_deployment_receipt(frozen_utc=(now - timedelta(days=30)).isoformat(),
                                                   calibration_start_utc=(now - timedelta(days=1)).isoformat())
            snapshot = state / "inputs/execution_physics_broker_sim.json"
            snapshot.write_text(json.dumps(synthetic_deployment_physics(receipt, tiers=("1-5",))))
            digest = _digest(snapshot)
            folder = state / "deployment"
            (folder / "deployment_broker_sim.json").write_bytes(receipt)
            binding = {"deployment_id": hashlib.sha256(receipt).hexdigest()}
            (folder / "promotion_broker_sim.json").write_text(json.dumps(dict(binding, reservation_id="missing")))
            (folder / "ready_broker_sim.json").write_text(json.dumps(dict(
                binding, deployment_mode="broker_sim", snapshot_sha256=digest, published_utc=now.isoformat(),
                evidence_session=studies._deployment_session(now))))
            launch = [sandbox, "--mode=sweep", "--phase", "phase1", "--deployment-validation", "--allow-high-load"]
            args = ["--", "env", "PYTHONPATH=src", "python3", "-B", "-m", "harness.studies", "deployment-cost",
                    "--deployment-mode", "broker_sim", "--snapshot-sha256", digest]
            for invalid in (["--", "true"], ["--private-exam", *args], ["--worker-pack", "probe", *args],
                            [*args, "--out", "extra"]):
                proc = subprocess.run(launch + invalid, cwd=ws, env=env, text=True, capture_output=True)
                self.assertEqual(proc.returncode, 2, proc.stderr)
            # Hold admission while staging a stranded trial with the actual supervisor's process ID.
            reg = registry.Phase1Registry(state / "registry/phase1_lucid_mnq.jsonl")
            ledger = stats.TrialLedger(folder / "trials.jsonl")
            ledger.seed_prior_trials(registry.PRIOR_MNQ_TRIALS)
            with (state / ".locks/sweep_slot_0.lock").open("a") as gate:
                fcntl.flock(gate, fcntl.LOCK_EX)
                with subprocess.Popen(launch + args, cwd=ws, env=env, text=True, stdout=subprocess.PIPE,
                                      stderr=subprocess.PIPE) as proc:
                    try:
                        reservation = reg.reserve(
                            "interrupted validation", {"validation_sha256": digest},
                            pack_id="probe", dataset_hashes={"fixture": digest}, code_version="a" * 40,
                            delta_min=1., max_ruin_prob=.01, max_outlay=100., pack_ledger_path=ledger.path,
                            owner_pid=proc.pid,
                        )
                        tid = ledger.preregister("deployment-fixture", "test", {}, digest, "a" * 40)
                        reg.bind_trials(reservation["reservation_id"], ledger.path, [tid])
                    finally:
                        fcntl.flock(gate, fcntl.LOCK_UN)
                    _, error = proc.communicate(timeout=60)
            # The real rescore can read the selected deployment but cannot invent a completed study.
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("completed Phase 1 study", error)
            self.assertFalse(reg.status()["open_reservations"])
            terminal = json.loads(ledger.path.read_text().splitlines()[-1])
            self.assertEqual((terminal["trial_id"], terminal["status"]), (tid, "FAILED"))
            self.assertEqual(ledger.verify_chain(), terminal["entry_hash"])


if __name__ == "__main__":
    unittest.main()
