"""Host admission and registered Phase-1 decision gates on synthetic records."""
from contextlib import chdir
from copy import deepcopy
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import DEFAULT, patch

import numpy as np
import pandas as pd

from harness import data, datasets, lucid_bridge as lucid, phase1_frontier, private_exam, prop_bridge, registry, stats, studies
from test_dev_plateau import plateau_receipt
from test_private_exam import HOST_STRATEGY, _digest, _pins, _synthetic_exam_grid, write_registration
from test_tbbo import use_synthetic_archive


# Alternating clean days let the first funded account reach a bank payout
# and unlock the other slots. A one-tick short is eligible only for funded.
STRATEGY = """
import numpy as np
MODE = "composite"
EVAL_MODE = "same"
MAX_FILLS_PER_DAY = 1
FILL_SLEEVES = (4, 5)
PARAM_GRID = {"test": {"stop": 40}}

def generate_events(grid, instrument, params):
    rows = []
    for day in np.flatnonzero(np.isfinite(grid.C[:, 120])):
        if day % 2:
            rows.append((day, 120, 1, -1, 1, 80, 130))
        rows.append((day, 120, 2, 1, params["stop"], 160, 130))
    return np.array(rows, dtype=np.int64).reshape(-1, 7)

def modify_native_events(grid, A, eo_inc, E_inc, params):
    return {tuple(event[:4]): {"keep": False} for event in E_inc}
"""


class RegistrationTests(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(chdir(root))
        use_synthetic_archive(self, root)
        self.pack = root / "packs" / "candidate"
        self.pack.mkdir(parents=True)
        self.path = self.pack / "ledger/trials.jsonl"
        self.hashes = {"synthetic": "a" * 64}
        self.enterContext(patch.object(data, "STATE_ROOT", root))
        self.enterContext(patch.object(datasets, "verified_dataset_hashes", return_value=self.hashes))
        self.version = self.enterContext(patch.object(studies, "code_version", wraps=studies.code_version))
        self.version.return_value = "f" * 40
        self.registry = registry.Phase1Registry()
        self.enterContext(patch.dict(os.environ, HARNESS_PHASE="phase1", HARNESS_WORKER_PACK=self.pack.name,
                                     HARNESS_CODE_VERSION="f" * 40, HARNESS_REVISION="", HARNESS_RESERVATION_ID="",
                                     HARNESS_STUDY_S="", HARNESS_PRIVATE_EXAM=""))

    def prepare(self, *, alter=None, pass_exam=True, start_seq=None):
        (self.pack / "strategy.py").write_text(STRATEGY)
        config = dict(modify_native_events=True, max_fills_per_day=1, fill_sleeves=[4, 5])
        receipt = plateau_receipt(self.pack, "test", {"stop": 40}, execution_config=config,
                                  strategy_sha256=_digest(self.pack / "strategy.py"), alter=alter,
                                  revision=studies.code_version(harness_only=True))
        self._register(receipt, pass_exam=pass_exam, start_seq=start_seq)

    def _register(self, receipt, *, pass_exam=True, start_seq=None):
        receipt["mechanism"] = "test"
        (self.pack / "DEV_ADMISSION_RECEIPT.json").write_text(json.dumps(receipt))
        write_registration(self.pack)
        pins = _pins(self.pack)
        with patch.dict(os.environ, HARNESS_PRIVATE_EXAM="1"):
            batch = private_exam.freeze_exam_batch({self.pack.name: pins["registration_sha256"]})
            arm = {"verdict": "EXAM_PASS" if pass_exam else "EXAM_FAIL", "marks": {"test": pass_exam},
                   "bh_vs_inc": {"p_raw": 0.001}, "bh_vs_zero": {"p_raw": 0.001}}
            identity = dict(pack_id=self.pack.name, is_reproduction=False, **pins)
            with private_exam._locked_exam_ledger() as (_, append):
                start = append("EXAM_START", **identity, dataset_hashes=datasets.verified_exam_hashes())
            with private_exam._locked_exam_ledger() as (_, append):
                append("EXAM_COMPLETE", **identity, start_seq=start_seq or start["seq"], arms={"test": arm})
            private_exam.grade_exam_batch(batch)
        self.settings = dict(pack_dir=self.pack, **pins, param_grid=receipt["param_grid"], grid_layout=["test"],
                             mode=receipt["mode"],
                             mechanism_key="test", delta_min=500, max_ruin_prob=0.05, max_outlay=5000)
        self.design = lucid.build_phase1_reservation_payload(**self.settings)

    def reserve(self, *, hashes=None):
        row = self.registry.reserve("test", self.design, pack_id=self.pack.name, pack_ledger_path=self.path,
                                    code_version=os.environ["HARNESS_CODE_VERSION"],
                                    dataset_hashes=datasets.verified_exam_hashes() if hashes is None else hashes,
                                    **self.design["thresholds"])
        self.enterContext(patch.dict(os.environ, HARNESS_STUDY_S=str(row["study_s"]),
                                     HARNESS_RESERVATION_ID=row["reservation_id"]))
        self.settings.update(study_s=row["study_s"], ledger_path=self.path)
        return row["reservation_id"]

    def score(self, **changes):
        args = {"primary_grid": None, "strategy_fn": None, **self.settings, **changes}
        return lucid.run_phase1_lucid_study("registered", **args)

    def test_requires_a_passing_private_grade(self):
        with self.assertRaisesRegex(ValueError, "passing private exam"):
            self.prepare(pass_exam=False)

    def test_independent_discovery_preserves_history_and_spends_incumbent_alpha(self):
        from harness import research_lab

        source = self.pack / "strategy.py"
        source.write_text(HOST_STRATEGY.replace('"a"', '"test"'))
        strategy = private_exam.load_strategy_bytes(self.pack, _digest(source))
        grid = _synthetic_exam_grid("scout", "2021-08-02", 105, incumbent_trend=True)
        with patch.dict(os.environ, HARNESS_CLAIM_ID="synthetic", HARNESS_WORKER_PACK=""):
            research_lab.scout_pass1(grid, grid, strategy.generate_events, strategy.PARAM_GRID, pack_dir=self.pack,
                                     hypothesis_family="Independent-Signal")
        self.assertEqual(phase1_frontier.ledger_snapshot(self.pack)["prior_trials"], 0)
        receipt = plateau_receipt(self.pack, "test", strategy.PARAM_GRID["test"], mode=strategy.MODE,
                                  execution_config=lucid.execution_config(strategy.generate_events),
                                  strategy_sha256=_digest(source))
        receipt["settings"] = {"hypothesis_family": "independent_signal"}
        self._register(receipt)
        before = self.path.read_bytes()
        with patch.dict(self.design, discovery_family="other"), self.assertRaisesRegex(ValueError, "Host design"):
            self.reserve()
        rid = self.reserve()
        reservation = self.registry.get_open_reservation(rid)
        self.assertEqual(reservation["hypothesis_family"], registry.MNQ_FAMILY)
        self.assertEqual(reservation["prior_trials_total"], 113_231)
        self.assertEqual(reservation["study_s"], registry.INITIAL_STUDY_S)
        grid = _synthetic_exam_grid("synthetic", "2023-09-01", 180, incumbent_trend=True)
        grids = {"primary": grid, "secondary": replace(grid, price_adjustment="back_adjusted")}
        with patch.object(prop_bridge, "_load_grids", return_value=grids):
            result = lucid.run_registered_phase1()
        self.assertTrue(self.path.read_bytes().startswith(before))
        trial, terminal = phase1_frontier._ledger(self.pack)[-2:]
        self.assertEqual(terminal["status"], "COMPLETED")
        self.assertEqual(trial["params"]["prior_trials_total"], 113_231)
        self.assertEqual(trial["params"]["design"]["discovery_family"], "independent signal")
        self.assertEqual(result["alpha_s"], registry.alpha_for_study(reservation["study_s"]))

    def test_discovery_requires_its_matching_exam_start(self):
        with self.assertRaisesRegex(ValueError, "passing private exam"):
            self.prepare(start_seq=1)

    def test_pack_only_commit_allowed_but_simulator_commit_invalidates_receipt(self):
        checkout = Path.cwd() / "checkout"
        checkout.mkdir()
        self.enterContext(patch.object(studies, "ROOT", checkout))
        self.version.return_value = DEFAULT

        def git(*args, stream=None):
            subprocess.run(["git", "-C", checkout, *args], input=stream, check=True, capture_output=True, text=True)

        git("init", "-q")
        history = ""
        for i, path in enumerate(("src/sim.py", "packs/candidate/strategy.py", "src/sim.py"), 1):
            history += (f"commit refs/heads/fixture\ncommitter Test <test@local> {i} +0000\ndata 1\n{i}\n"
                        f"M 100644 inline {path}\ndata 1\n{i}\n\n")
        git("fast-import", "--quiet", stream=history)
        git("checkout", "-q", "--detach", "fixture~2")
        self.prepare()
        frozen = self.design["harness_revision"]
        git("checkout", "-q", "--detach", "fixture")
        self.registry.init()
        with patch.dict(os.environ, HARNESS_CODE_VERSION=studies.code_version()), self.assertRaisesRegex(
                ValueError, "Harness revision"):
            self.reserve()
        self.assertEqual(self.registry.status()["total_reservations"], 0)
        git("checkout", "-q", "--detach", "fixture~1")
        self.assertNotEqual(studies.code_version(), frozen)
        with patch.dict(os.environ, HARNESS_CODE_VERSION=studies.code_version()):
            self.reserve()
            with patch.object(private_exam, "load_strategy_bytes", side_effect=RuntimeError("verified")), \
                    self.assertRaisesRegex(RuntimeError, "verified"):
                self.score()
            git("checkout", "-q", "--detach", "fixture")
            with self.assertRaisesRegex(ValueError, "Harness revision"):
                self.score()

    def test_refreshed_exam_inputs_refused_at_reservation_and_scoring(self):
        layer = datasets.context_dir(dev_train=False) / "daily_context.parquet"
        layer.parent.mkdir(parents=True)

        def write_context(value):
            pd.DataFrame({"date": ["2024-01-02"], "value": [value]}).to_parquet(layer)
            data._write_manifest_entry(layer.parent / "MANIFEST.sha256", layer.name, _digest(layer))

        write_context(1)
        self.prepare()
        self.registry.init()
        approved = datasets.verified_exam_hashes()
        with self.assertRaisesRegex(ValueError, "dataset_hashes"):
            self.reserve(hashes=self.hashes)
        with patch.dict(self.hashes, synthetic="b" * 64), self.assertRaisesRegex(ValueError, "dataset_hashes"):
            self.reserve()
        write_context(2)
        for hashes in (None, approved):
            with self.assertRaisesRegex(ValueError, "dataset_hashes"):
                self.reserve(hashes=hashes)
        self.assertEqual(self.registry.status()["total_reservations"], 0)
        write_context(1)
        rid = self.reserve()
        self.assertEqual(self.registry.get_open_reservation(rid)["dataset_hashes"], approved)
        write_context(2)
        with (patch.object(private_exam, "load_strategy_bytes", side_effect=AssertionError),
              self.assertRaisesRegex(ValueError, "dataset_hashes")):
            self.score()

    def test_registered_launch_requires_design_before_pack_or_reservation(self):
        root = Path.cwd()
        scripts = root / "scripts"
        scripts.mkdir()
        harness = Path(__file__).resolve().parents[1]
        launcher = scripts / "run_phase1_worker.sh"
        shutil.copyfile(harness / "scripts" / launcher.name, launcher)
        (root / "src").symlink_to(harness / "src")
        self.registry.init()
        for args in ([], ["--params-json", '{"historical":true}']):
            for flags in ([], ["--dry-run"]):
                run = subprocess.run(["bash", launcher, "--slot", "1", "--pack", "missing", "--mechanism", "test",
                                      "--study-script", "registered", *args, *flags], capture_output=True, text=True)
                self.assertNotEqual(run.returncode, 0)
                self.assertIn("registered Phase-1 design", run.stderr)
                self.assertFalse((root / "packs/missing").exists())
                self.assertEqual(self.registry.status()["total_reservations"], 0)

    def test_verified_manifest_is_not_enough_without_complete_plateau(self):
        def mixed(metrics):
            metrics["neighbors"][0]["feeds"]["nt"]["window"][0] = "2021-01-01"

        for alter in (lambda metrics: metrics["neighbors"].pop(), mixed):
            with self.subTest(alter=alter), self.assertRaisesRegex(ValueError, "plateau"):
                self.pack = self.pack.parent / f"case{len(list(self.pack.parent.iterdir()))}"
                self.pack.mkdir()
                self.prepare(alter=alter)

    def test_host_reconstructs_the_full_dispatch_without_importing_strategy(self):
        with patch.object(private_exam, "load_strategy_bytes", side_effect=AssertionError):
            self.prepare()
            lucid.verify_phase1_dispatch(self.pack, json.loads(json.dumps(self.design)))
            for field in ("execution_config", "plateau_sha256", "exam_sha256", "feeds", "role", "cost_scenarios"):
                with self.subTest(field=field), self.assertRaises(ValueError):
                    lucid.verify_phase1_dispatch(self.pack, {**self.design, field: None})

    def test_direct_reservation_cannot_substitute_the_private_grade_or_pack(self):
        self.prepare()
        self.registry.init()
        with patch.dict(self.design, exam_sha256="0" * 64), self.assertRaisesRegex(ValueError, "Host design"):
            self.reserve()
        with patch.dict(self.design), self.assertRaisesRegex(ValueError, "registered study runner"):
            del self.design["runner"]
            self.reserve()
        with self.assertRaisesRegex(ValueError, "registered study runner"):
            self.registry.reserve("test", {}, pack_id=self.pack.name, pack_ledger_path=self.path,
                                  code_version="f" * 40, dataset_hashes=self.hashes, **self.design["thresholds"])
        for ledger in (None, self.pack / "ledger/other.jsonl", self.pack.parent / "other/ledger/trials.jsonl"):
            with self.subTest(ledger=ledger), self.assertRaisesRegex(ValueError, "pack ledger"):
                self.registry.reserve("test", self.design, pack_id=self.pack.name, pack_ledger_path=ledger,
                                      code_version="f" * 40, dataset_hashes=self.hashes, **self.design["thresholds"])
        self.assertEqual(self.registry.status()["total_reservations"], 0)

    def test_registered_worker_cannot_request_private_exam_mount(self):
        sandbox = Path(__file__).resolve().parents[1] / "scripts/sandbox.sh"
        run = subprocess.run(["bash", sandbox, "--mode=sweep", "--worker-pack", self.pack.name,
                              "--reserve-spec", "{}", "--private-exam", "--", "true"],
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 2)
        self.assertIn("cannot mount --private-exam", run.stderr)

    def test_preflight_denies_substitution_and_reuse_before_callbacks(self):
        self.prepare()
        rid = self.reserve()
        before = self.path.read_bytes()
        with (patch.object(private_exam, "load_strategy_bytes", side_effect=AssertionError),
              patch.object(prop_bridge, "_load_grids", side_effect=AssertionError)):
            for changes in (
                dict(blocks=(21,)), dict(blocks=(63,)), dict(eras=dict(list(prop_bridge.INDEX_ERAS.items())[:1])),
                dict(warmup_end_date="2021-01-01"), dict(horizon=251), dict(bootstrap_stride=21), dict(B=999),
                dict(B=1001), dict(seed=8), dict(outlay_budget=1), dict(delta_min=1), dict(max_outlay=1),
                dict(max_ruin_prob=0.25), dict(eval_mode="incumbent_v48"), dict(mode="standalone"),
                dict(incumbent_descendant=False), dict(allow_small_b_synthetic=True), dict(git_sha="a" * 40),
                dict(param_grid={"test": {"stop": 42}}), dict(grid_layout=["test", "test"]),
                dict(arm_policies={"test": {"stagger": 1}}), dict(ledger_path=self.pack / "ledger/other.jsonl"),
                dict(primary_grid=object()), dict(secondary_grid=object()), dict(strategy_fn=object()),
                dict(receipt_sha256="0" * 64), dict(registration_sha256="0" * 64), dict(mechanism_key="other"),
            ):
                with self.subTest(changes=changes), self.assertRaises(ValueError):
                    self.score(**changes)
            for name in ("HARNESS_PHASE", "HARNESS_WORKER_PACK", "HARNESS_CODE_VERSION", "HARNESS_RESERVATION_ID"):
                with self.subTest(name=name), patch.dict(os.environ, {name: "different"}), self.assertRaises(ValueError):
                    self.score()
            with patch.object(datasets, "verified_dataset_hashes", return_value={}), self.assertRaisesRegex(
                    ValueError, "dataset_hashes"):
                self.score()
            for name in ("REGISTRATION.sha256", "strategy.py", "DEV_ADMISSION_RECEIPT.json"):
                path = self.pack / name
                original = path.read_bytes()
                path.write_bytes(original + b" ")
                with self.subTest(name=name), self.assertRaises(ValueError):
                    self.score()
                path.write_bytes(original)
            self.assertEqual(self.path.read_bytes(), before)
            ledger = stats.TrialLedger(self.path)
            tid = ledger.preregister("prior", "test", {"reservation_id": rid}, "synthetic", "f" * 40)
            ledger.complete(tid, {}, "FAILED", status="FAILED")
            with self.assertRaisesRegex(ValueError, "already used"):
                self.score()

    def test_registered_hedging_fails_and_closes_the_trial(self):
        self.prepare()
        rid = self.reserve()
        grid = _synthetic_exam_grid("synthetic", start="2023-09-01", n_days=180, incumbent_trend=True, drift_pts=120)
        grids = {"primary": grid, "secondary": replace(grid, price_adjustment="back_adjusted")}
        with (patch.object(prop_bridge, "_load_grids", return_value=grids),
              patch.object(private_exam, "_read_ledger_rows", side_effect=AssertionError),
              self.assertRaisesRegex(ValueError, "cross-account exposure")):
            lucid.run_registered_phase1()
        rows = stats._verified_rows(self.path.read_bytes())
        self.assertEqual(rows[-1]["status"], "FAILED")
        self.assertEqual(rows[-2]["params"]["reservation_id"], rid)
        self.assertEqual(rows[-2]["params"]["pack_ledger_path_sha256"],
                         hashlib.sha256(str(self.path.resolve()).encode()).hexdigest())
        self.assertNotIn(str(self.path), self.path.read_text())
        self.assertEqual(phase1_frontier.ledger_snapshot(self.pack)["open"], 0)
        self.assertFalse((self.pack / "reports/study_report.md").exists())


class DecisionTests(unittest.TestCase):
    def setUp(self):
        self.cells = {}
        self.eras = tuple(prop_bridge.INDEX_ERAS)
        for era in self.eras:
            for scenario in ("base", "target_first", *lucid.MANDATORY_STRESSES):
                for length in stats.BLOCKS if scenario in ("base", "target_first") else (21,):
                    row = dict(mean=2000, p_ruin=0, worst5_outlay=1000)
                    for key in ("inc", "zero"):
                        row.update({f"delta_vs_{key}": 1000, f"ci90_vs_{key}": (800, 1200),
                                    f"adj_lower_vs_{key}": 800, f"p_adj_vs_{key}": 0.001})
                    self.cells["primary", scenario, era, length] = {
                        "test": row, "stock": dict(p_ruin=0, worst5_outlay=1200), "no_trade": {},
                    }
            self.cells["secondary", "base", era, 21] = deepcopy(self.cells["primary", "base", era, 21])

    def verdict(self, arms=("test",), layout=None, *, locked=True, max_outlay=5000, budget=0):
        return lucid._study_verdicts(
            self.cells, arms, np.array(arms if layout is None else layout), self.eras, stats.BLOCKS,
            lucid.MANDATORY_STRESSES, registry.alpha_for_study(4), 500, 0.05, max_outlay, budget, True, "stock",
            require_secondary=True, locked_design={"plateau_sha256": "a" * 64} if locked else None,
        )[1]["test"][0]

    def test_only_one_arm_one_cell_can_use_the_plateau(self):
        self.assertEqual(self.verdict(), stats.CHANGE)
        self.assertEqual(self.verdict(locked=False), stats.INSUFFICIENT)
        self.assertEqual(self.verdict(layout=["test", "test"]), stats.INSUFFICIENT)
        for cell in self.cells.values():
            cell["second"] = {**cell["test"], "delta_vs_inc": -1}
        self.assertEqual(self.verdict(("test", "second")), stats.INSUFFICIENT)

    def test_each_primary_block_uses_its_own_outlay_limits(self):
        for scenario in ("base", "target_first"):
            for length in stats.BLOCKS:
                cell = self.cells["primary", scenario, self.eras[0], length]
                for stock, budget, cap, limit in ((1100, 0, 2000, 1100), (1200, 1300, 2000, 1300),
                                                  (1500, 0, 1400, 1400)):
                    with (self.subTest(scenario=scenario, length=length, limit=limit),
                          patch.dict(cell["stock"], worst5_outlay=stock),
                          patch.dict(cell["test"], worst5_outlay=limit + 0.005)):
                        self.assertEqual(self.verdict(max_outlay=cap, budget=budget), stats.CHANGE)
                        cell["test"]["worst5_outlay"] = limit + 0.006
                        self.assertNotEqual(self.verdict(max_outlay=cap, budget=budget), stats.CHANGE)

    def test_dual_comparisons_secondary_stresses_and_risk_remain_binding(self):
        for feed, scenario, length, key, value in (
            ("primary", "base", 63, "p_adj_vs_inc", np.nextafter(0.005, 1)),
            ("primary", "base", 21, "p_adj_vs_zero", np.nextafter(0.005, 1)),
            ("primary", "target_first", 63, "adj_lower_vs_zero", 0),
            ("primary", "base", 21, "p_ruin", 0.0001),
            ("primary", "base", 63, "p_ruin", 0.0001),
            ("primary", "base", 21, "worst5_outlay", 1201),
            ("secondary", "base", 21, "delta_vs_inc", -1),
            ("primary", "half_edge", 21, "mean", -1),
            ("primary", "list_223", 21, "p_ruin", 0.002),
            ("primary", "track2_4tick", 21, "worst5_outlay", 5001),
        ):
            with self.subTest(feed=feed, scenario=scenario, key=key, length=length):
                cell = self.cells[feed, scenario, self.eras[1], length]["test"]
                with patch.dict(cell, {key: value}):
                    self.assertNotEqual(self.verdict(), stats.CHANGE)
