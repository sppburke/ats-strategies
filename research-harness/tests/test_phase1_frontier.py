"""Synthetic host-side design, evidence and ledger checks."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd

from harness import data, datasets, phase1_frontier as frontier, registry, stats


def _pack(path: Path) -> Path:
    for name in ("ledger", "reports"):
        (path / name).mkdir(parents=True)
    return path


def _trial(pack: Path, study: str, gains=None, *, arm="one", status="COMPLETED"):
    ledger = stats.TrialLedger(pack / "ledger/trials.jsonl")
    ledger.seed_prior_trials(registry.PRIOR_MNQ_TRIALS)
    tid = ledger.preregister(study, arm, {"k": 2}, "digest", "test")
    if status:
        ledger.complete(tid, {"chronological_delta": gains}, "PASS" if gains else "tested", status=status)
    return tid


def seed_synthetic(root: Path) -> dict:
    """Host proof fixture. HARNESS_STATE must name the caller's private temporary state."""
    packs = root / "packs"
    for series, count in (("s", 49), ("f", 14)):
        for i in range(1, count + 1):
            code = f"{series}{i:02d}"
            pack = _pack(packs / f"sr_{code}_mechanism")
            (pack / "RESULT.md").write_text("synthetic retrospective audit")
            if code == "f02":
                row = {"seq": 1, "prev": "0" * 64, "delta": {2: 1, 11: 2}}
                row["hash"] = stats._hash(row)
                (pack / "ledger/trials.jsonl").write_text(json.dumps(row) + "\n")
            elif code == "f11":
                for _ in range(21):
                    _trial(pack, code)
                for _ in range(42):
                    _trial(pack, code, status=None)
            else:
                _trial(pack, code)
    return frontier.seed([packs])


class FrontierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.history = Path(cls.enterClassContext(tempfile.TemporaryDirectory()))
        with patch.dict(os.environ, HARNESS_STATE=str(cls.history)):
            cls.inventory = seed_synthetic(cls.history)
            cls.seed_bytes = frontier._frontier().path.read_bytes()

    def setUp(self):
        self.state = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ, HARNESS_STATE=str(self.state), HARNESS_CODE_VERSION="test"))
        self.enterContext(patch.object(data, "STATE_ROOT", self.state))
        self.pack = _pack(self.state / "candidate")
        self.ledger = self.pack / "ledger/trials.jsonl"
        self.request = {"param_grid": {"one": {"k": 2}}, "arms": ["one"], "mode": "standalone",
                        "eval_mode": "same", "kill_rule": "all_dev_gates", "settings": {}}
        self.design = {"inputs": ["close"], "components": ["liquidity impulse"]}
        path = frontier._frontier().path
        path.parent.mkdir()
        path.write_bytes(self.seed_bytes)
        self.phase = registry.Phase1Registry()
        self.phase.init()
        self.inputs = self.enterContext(patch.object(frontier, "verify_inputs", return_value="digest"))

    def test_seed_minimum_provenance_and_incremental_reconciliation(self):
        self.assertEqual(self.inventory["sr_f02_mechanism"]["preregistration"], "POST_HOC")
        self.assertEqual(self.inventory["sr_f02_mechanism"]["format"], "F02_HASH_PREV")
        self.assertEqual(self.inventory["sr_f11_mechanism"]["open"], 42)
        self.assertEqual(self.inventory["sr_f11_mechanism"]["status"], "PARTIAL/OPEN_TRIALS")
        self.assertEqual(self.inventory["sr_s49_mechanism"]["status"], "CLOSED")
        with self.assertRaisesRegex(ValueError, "Incomplete historical inventory"):
            frontier.seed([self.state])
        root = self.history / "packs"
        frontier.seed([root])
        self.assertEqual(frontier._frontier().path.read_bytes(), self.seed_bytes)
        added = _pack(self.state / "sr_s50_new")
        (added / "RESULT.md").write_text("Rejected")
        _trial(added, "S50")
        self.assertEqual(frontier.seed([root, self.state])[added.name]["status"], "CLOSED")
        ledger = added / "ledger/trials.jsonl"
        ledger.write_bytes(b"")
        _trial(added, "replacement")
        with self.assertRaisesRegex(ValueError, "Historical chain changed"):
            frontier.seed([root, self.state])

    def test_shared_worktrees_keep_the_longest_verified_history_in_either_order(self):
        root = self.history / "packs"
        earlier, later = self.state / "first", self.state / "second"
        pack = _pack(earlier / "sr_r2_s02_shared")
        (pack / "RESULT.md").write_text("initial result")
        _trial(pack, "original")
        other = shutil.copytree(pack, later / pack.name)
        shutil.copytree(root / "sr_f02_mechanism", earlier / "sr_f02_mechanism")
        for folder in (earlier, later):
            _trial(_pack(folder / f"sr_{folder.name}_only"), "unique")
        inventory = frontier.seed([earlier, root, later])
        self.assertEqual(inventory[pack.name]["terminal"], 1)
        self.assertTrue({"sr_first_only", "sr_second_only"} <= inventory.keys())
        _trial(other, "extension")
        (other / "RESULT.md").write_text("completed result")
        latest = frontier.seed([root, later, earlier])[pack.name]
        self.assertEqual(latest["terminal"], 2)
        self.assertEqual(latest["files"]["RESULT.md"], frontier._sha(other / "RESULT.md"))
        pin = frontier._frontier().path.read_bytes()
        self.assertEqual(frontier.seed([root, earlier, later])[pack.name], latest)
        self.assertEqual(frontier._frontier().path.read_bytes(), pin)
        with self.assertRaisesRegex(ValueError, "Historical chain changed"):
            frontier.seed([root, earlier])
        _trial(pack, "conflicting")
        with self.assertRaisesRegex(ValueError, "Historical chain changed"):
            frontier.seed([root, earlier, later])
        _trial(pack, "longer but divergent")
        with self.assertRaisesRegex(ValueError, "Historical chain changed"):
            frontier.seed([root, earlier, later])
        self.assertEqual(frontier._frontier().path.read_bytes(), pin)

    def test_repeated_identifier_cannot_change_pack_name(self):
        root = self.history / "packs"
        shutil.copytree(root / "sr_s01_mechanism", self.state / "sr_s01_other")
        with self.assertRaisesRegex(ValueError, "Duplicate historical identifier"):
            frontier.seed([root, self.state])

    def test_discovery_refuses_previous_contents_and_completed_or_open_ledgers(self):
        for path in ("reports/study_report.md", "strategy.py", "ledger/notes", ".hidden"):
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "Clean discovery"):
                (self.pack / path).write_text("later outcomes")
                frontier.claim(self.pack, "new", self.design, unscored=True)
            (self.pack / path).unlink()
        tid = _trial(self.pack, "old", status=None)
        with self.assertRaisesRegex(ValueError, "Clean discovery"):
            frontier.claim(self.pack, "new", self.design)
        stats.TrialLedger(self.ledger).complete(tid, {}, "old")
        with self.assertRaisesRegex(ValueError, "Clean discovery"):
            frontier.claim(self.pack, "new", self.design)
        self.assertEqual(frontier._frontier().path.read_bytes(), self.seed_bytes)

    def test_discovery_rejects_extra_genesis_payload(self):
        row = stats.TrialLedger(self.ledger).seed_prior_trials(registry.PRIOR_MNQ_TRIALS)
        del row["entry_hash"]
        row["metrics"] = {"later": 10}
        row["entry_hash"] = stats._hash(row)
        self.ledger.write_text(json.dumps(row) + "\n")
        with self.assertRaisesRegex(ValueError, "Clean discovery"):
            frontier.claim(self.pack, "new", self.design)

    def test_registry_closures_cover_mechanisms_and_components_without_exposing_reasons(self):
        priors = (data.ROOT / "packs/DEV_TRAIN_PASS1_PRIORS.md").read_text()
        for family, reason in registry.CLOSED_FAMILIES.items():
            self.assertIn(f"`{family}`", priors)
            self.assertNotIn(reason, priors)
            with self.subTest(name=family), self.assertRaisesRegex(ValueError, "permanently closed"):
                frontier.claim(self.pack, family, self.design)
            alias = family.upper().replace("_", " - ")
            with self.subTest(component=alias), self.assertRaisesRegex(ValueError, "permanently closed"):
                frontier.claim(self.pack, "new", {**self.design, "components": ["other", alias]})
        with self.assertRaisesRegex(ValueError, "permanently closed"):
            frontier.claim(self.pack, "SPD-011 passive breakout limits",
                           {**self.design, "reopen_sha256": "0" * 64})
        with self.phase._locked() as (_, append):
            append(event="CLOSE_FAMILY", family="new_family", reason="private outcome")
        with self.assertRaisesRegex(ValueError, "permanently closed") as error:
            frontier.claim(self.pack, "new family", self.design)
        self.assertNotIn("private outcome", str(error.exception))
        raw = self.phase.path.read_bytes()
        self.phase.path.write_bytes(raw.replace(b"new_family", b"replaced"))
        with self.assertRaisesRegex(ValueError, "chain breaks"):
            frontier.claim(self.pack, "new family", self.design)
        self.assertEqual(frontier._frontier().path.read_bytes(), self.seed_bytes)

    def test_registry_alias_cannot_block_discovery_on_its_own_lock(self):
        path = frontier._frontier().path
        path.unlink()
        path.hardlink_to(self.phase.path)
        with self.assertRaisesRegex(ValueError, "Seed the verified frontier"):
            frontier.claim(self.pack, "new", self.design)

    def test_atomic_overlap_refusal(self):
        packs = [_pack(self.state / f"slot{i}") for i in range(2)]

        def reserve(i):
            try:
                return frontier.claim(packs[i], f"attempt {i}", self.design)
            except ValueError as exc:
                return str(exc)

        with ThreadPoolExecutor(max_workers=2) as pool:
            attempts = list(pool.map(reserve, range(2)))
        self.assertEqual(attempts.count("Overlapping active claim"), 1)
        claimed = [r for r in frontier._frontier()._rows() if r["event"] == "CLAIM"]
        self.assertEqual(len(claimed), 1)
        with self.assertRaisesRegex(ValueError, "Overlapping"):
            frontier.claim(self.pack, claimed[0]["mechanism"].upper(), {**self.design, "components": ["new"]})

    def test_changed_premise_requires_host_evidence_for_exact_history(self):
        with self.assertRaisesRegex(ValueError, "changed-premise evidence"):
            frontier.claim(self.pack, "s01", self.design)
        with self.assertRaisesRegex(ValueError, "incomplete"):
            frontier.claim(self.pack, "F11", self.design)
        proof = {"previous": {"sr_s01_mechanism": self.inventory["sr_s01_mechanism"]["head"]},
                 "mechanism": "s01", **self.design, "evidence": "Corrected publication audit",
                 "reason": "New pre-2022 observations now available"}
        raw = json.dumps(proof).encode()
        digest = hashlib.sha256(raw).hexdigest()
        path = self.state / "inputs/phase1_reopen" / f"{digest}.json"
        path.parent.mkdir(parents=True)
        path.write_bytes(raw + b" ")
        design = {**self.design, "reopen_sha256": digest}
        with self.assertRaisesRegex(ValueError, "Unverified"):
            frontier.claim(self.pack, "s01", design)
        path.write_bytes(raw)
        with self.assertRaisesRegex(ValueError, "Unverified"):
            frontier.claim(self.pack, "s02", design)
        self.assertTrue(frontier.claim(self.pack, "S01", design))

    def test_scored_requires_new_attributed_terminal_trial_and_unchanged_prefix(self):
        stats.TrialLedger(self.ledger).seed_prior_trials(registry.PRIOR_MNQ_TRIALS)
        claim_id = frontier.claim(self.pack, "new", self.design)
        with self.assertRaisesRegex(ValueError, "newly registered"):
            frontier.finish(self.pack, claim_id, 0)
        original = self.ledger.read_bytes()
        self.ledger.write_bytes(b"")
        stats.TrialLedger(self.ledger).seed_prior_trials({})
        _trial(self.pack, claim_id)
        with self.assertRaisesRegex(ValueError, "continue"):
            frontier.finish(self.pack, claim_id, 0)
        self.ledger.write_bytes(original)
        _trial(self.pack, "unrelated")
        with self.assertRaisesRegex(ValueError, "HARNESS_CLAIM_ID"):
            frontier.finish(self.pack, claim_id, 0)
        self.ledger.write_bytes(original)
        tid = _trial(self.pack, claim_id, status=None)
        with self.assertRaisesRegex(ValueError, "Open trials"):
            frontier.finish(self.pack, claim_id, 0)
        stats.TrialLedger(self.ledger).complete(tid, {}, "failed", status="FAILED")
        frontier.finish(self.pack, claim_id, 0)

    def test_genesis_only_interruption_and_unscored(self):
        claim_id = frontier.claim(self.pack, "test", self.design)
        stats.TrialLedger(self.ledger).seed_prior_trials({})
        with self.assertRaisesRegex(ValueError, "newly registered"):
            frontier.finish(self.pack, claim_id, 0)
        frontier.finish(self.pack, claim_id, 143)
        self.assertEqual(frontier._frontier()._rows()[-1]["event"], "INTERRUPTED")
        second = _pack(self.state / "survey")
        ref = frontier.claim(second, "survey", {**self.design, "components": ["lit"]}, unscored=True)
        frontier.finish(second, ref, 0)
        (second / "reports/FREEZE.json").write_text(json.dumps(self.request))
        with self.assertRaisesRegex(ValueError, "Unscored"):
            frontier.screen(second)

    def _screen(self, gains):
        ref = frontier.claim(self.pack, "day reversal", self.design)
        _trial(self.pack, ref)
        frontier.finish(self.pack, ref, 0)
        strategy = self.pack / "strategy.py"
        strategy.write_text("MODE='standalone'")
        (self.pack / "reports/FREEZE.json").write_text(json.dumps(self.request))
        self.assertEqual(frontier.screen(self.pack), ref)
        evidence = {**self.request, "strategy_sha256": frontier._sha(strategy), "pass1": {"one": gains}}
        (self.pack / "reports/PASS1.json").write_text(json.dumps(evidence))
        _trial(self.pack, ref, gains)
        return ref

    def test_screen_requires_matching_positive_trial_on_both_feeds(self):
        self._screen({"unadj": 10, "nt": 0})
        with self.assertRaisesRegex(ValueError, "both feeds"):
            frontier.freeze(self.pack)
        path = self.pack / "reports/PASS1.json"
        evidence = json.loads(path.read_bytes())
        evidence["pass1"]["one"]["nt"] = 1
        path.write_text(json.dumps(evidence))
        with self.assertRaisesRegex(ValueError, "terminal screening trial"):
            frontier.freeze(self.pack)

    def test_screen_rejects_pack_imports(self):
        (self.pack / "strategy.py").write_text("from worker_helper import run")
        (self.pack / "worker_helper.py").write_text("run = object()")
        with self.assertRaisesRegex(ValueError, "self-contained"):
            frontier._strategy_inputs(self.pack)

    def test_three_arms_require_multiple_distinct_claimed_components(self):
        grid = {"one": {"k": 2}, "two": {"k": 3}, "three": {"k": 4}}
        request = json.dumps({**self.request, "arms": list(grid), "param_grid": grid})
        for name, components in (("single", ["trend", " Trend "]), ("multi", ["shock", "reversal"])):
            pack = _pack(self.state / name)
            ref = frontier.claim(pack, name, {**self.design, "components": components})
            _trial(pack, ref)
            frontier.finish(pack, ref, 0)
            (pack / "strategy.py").write_text("MODE='standalone'")
            (pack / "reports/FREEZE.json").write_text(request)
            if name == "single":
                with self.assertRaisesRegex(ValueError, "multiple distinct components"):
                    frontier.screen(pack)
            else:
                self.assertEqual(frontier.screen(pack), ref)

    def test_joint_screen_includes_tested_arms_and_counts_retries_once(self):
        stats.TrialLedger(self.ledger).seed_prior_trials(registry.PRIOR_MNQ_TRIALS)
        ref = frontier.claim(self.pack, "new study", self.design)
        _trial(self.pack, ref, arm="one")
        _trial(self.pack, ref, arm="two", status="FAILED")
        _trial(self.pack, ref, arm="two")
        frontier.finish(self.pack, ref, 0)
        (self.pack / "strategy.py").write_text("MODE='standalone'")
        path = self.pack / "reports/FREEZE.json"
        for grid in ({"one": {"k": 2}}, {"one": {"k": 2}, "two": {"k": 1}}):
            path.write_text(json.dumps({**self.request, "param_grid": grid}))
            with self.assertRaisesRegex(ValueError, "every tested arm"):
                frontier.screen(self.pack)
        grid = {"one": {"k": 2}, "two": {"k": 2}}
        path.write_text(json.dumps({**self.request, "param_grid": grid}))
        self.assertEqual(frontier.screen(self.pack), ref)

    def test_failed_pass1_screen_is_terminal_with_verified_new_head(self):
        from harness import research_lab
        ref = frontier.claim(self.pack, "reversal", self.design)
        _trial(self.pack, ref)
        frontier.finish(self.pack, ref, 0)
        (self.pack / "strategy.py").write_text(
            'MODE = "standalone"\nEVAL_MODE = "same"\nPARAM_GRID = {"one": {"k": 2}}\n'
            'def generate_events(*args): raise AssertionError\n')
        (self.pack / "reports/FREEZE.json").write_text(json.dumps(self.request))
        frontier.screen(self.pack)
        before = frontier.ledger_snapshot(self.pack)
        with self.assertRaisesRegex(ValueError, "newly registered"):
            frontier.finish(self.pack, ref, 0)
        manifest = self.pack / "FREEZE_TRANSITION.json"
        negative = {"one": {"chronological_delta": {"unadj": 5, "nt": -1}}}
        with (patch.dict(os.environ, HARNESS_CLAIM_ID=ref, HARNESS_DEV_TRAIN="1", HARNESS_PASS1_ONLY="1",
                         HARNESS_FROZEN_VALIDATION_MANIFEST=str(manifest)),
              patch.object(research_lab, "_verified_inputs", return_value=({}, "digest")),
              patch.object(research_lab, "_train_grids", return_value=(None, None)),
              patch.object(research_lab, "_screen_pass1_chronological", return_value=negative),
              patch("sys.argv", ["harness.research_lab", "--screen-pass1"]), patch("builtins.print") as diagnostic):
            research_lab.main()
            self.assertIn("REJECTED", diagnostic.call_args.args[0])
        frontier.finish(self.pack, ref, 0)
        record = frontier._frontier()._rows()[-1]
        self.assertEqual(record["event"], "REJECTED")
        self.assertEqual(record["ledger"], frontier.ledger_snapshot(self.pack))
        self.assertNotEqual(record["ledger"]["head"], before["head"])
        self.assertEqual(record["ledger"]["open"], 0)
        self.assertEqual(record["outcomes"], {"FAIL": 1})
        self.assertFalse(manifest.exists())
        self.assertFalse((self.pack / "reports/PASS1.json").exists())

    def test_complete_rejection_is_terminal_and_requires_a_changed_premise(self):
        ref = self._screen({"unadj": 10, "nt": 4})
        frontier.freeze(self.pack)
        frontier.consume(self.pack)
        ledger = stats.TrialLedger(self.ledger)
        tid = ledger.preregister(ref, "one", {"k": 2}, "digest", "test")
        ledger.complete(tid, {}, "FAIL")
        (self.pack / "DEV_ADMISSION_RECEIPT.json").touch()
        path = self.pack / "reports/DEV_REJECTED.json"
        report = {"claim_id": ref, "ledger": {"head": "stale"}, "param_grid": {},
                  "selection": {"one": {"passed": False}}}
        path.write_text(json.dumps(report))
        with self.assertRaisesRegex(ValueError, "rejection evidence"):
            frontier.finish(self.pack, ref, 0)
        report["ledger"]["head"] = ledger.verify_chain()
        path.write_text(json.dumps(report))
        frontier.finish(self.pack, ref, 0)
        self.assertEqual(frontier.status()[self.pack.name]["status"], "REJECTED")
        with self.assertRaisesRegex(ValueError, "consumed"):
            frontier.verify_freeze(self.pack)
        with self.assertRaisesRegex(ValueError, "changed-premise"):
            frontier.claim(_pack(self.state / "retry"), "day reversal", self.design)

    def test_frozen_pass_two_is_single_use_and_pinned(self):
        ref = self._screen({"unadj": 10, "nt": 4})
        frozen = frontier.freeze(self.pack)
        path = self.pack / "FREEZE_TRANSITION.json"
        original = path.read_bytes()
        with self.assertRaisesRegex(ValueError, "consumed"):
            frontier.verify_freeze(self.pack)
        for field, value in (("param_grid", {}), ("mode", "composite"), ("eval_mode", "incumbent_v48"),
                             ("kill_rule", "bypass"), ("arms", []), ("claim_id", "other")):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "manifest"):
                path.write_text(json.dumps({**frozen, field: value}))
                frontier.consume(self.pack)
        path.write_bytes(original)
        strategy = self.pack / "strategy.py"
        code = strategy.read_bytes()
        strategy.write_bytes(code + b"\n")
        with self.assertRaisesRegex(ValueError, "strategy"):
            frontier.consume(self.pack)
        strategy.write_bytes(code)
        helper = self.pack / "helper.py"
        helper.write_text("x = 1")
        with self.assertRaisesRegex(ValueError, "strategy"):
            frontier.consume(self.pack)
        helper.unlink()
        initial = self.ledger.read_bytes()
        _trial(self.pack, ref)
        with self.assertRaisesRegex(ValueError, "ledger"):
            frontier.consume(self.pack)
        self.ledger.write_bytes(initial)
        self.assertEqual(frontier.consume(self.pack), ref)
        self.assertEqual(frontier.verify_freeze(self.pack, opening=True), frozen)
        with self.assertRaisesRegex(ValueError, "consumed"):
            frontier.verify_freeze(self.pack)
        with self.assertRaisesRegex(ValueError, "unused"):
            frontier.consume(self.pack)
        with self.assertRaisesRegex(ValueError, "newly registered"):
            frontier.finish(self.pack, ref, 0)
        _trial(self.pack, ref)
        receipt = self.pack / "DEV_ADMISSION_RECEIPT.json"
        receipt.write_bytes(b"")
        with self.assertRaisesRegex(ValueError, "Empty admission"):
            frontier.finish(self.pack, ref, 0)
        receipt.write_bytes(b'{"fixture":true}')
        frontier.finish(self.pack, ref, 0)
        self.assertEqual(frontier.verify_freeze(self.pack), frozen)
        self.assertEqual(frontier.status()["candidate"]["outcomes"], {"tested": 1})
        with self.assertRaisesRegex(ValueError, "consumed"):
            frontier.verify_freeze(self.pack, opening=True)
        receipt.write_bytes(b"{}")
        with self.assertRaisesRegex(ValueError, "receipt changed"):
            frontier.verify_freeze(self.pack)
        self.assertEqual(sum(r["event"] == "CLAIM" for r in frontier._frontier()._rows()), 1)


class InputTests(unittest.TestCase):
    def test_verified_manifest_schema_and_actual_values(self):
        state = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(data, "STATE_ROOT", state))
        self.enterContext(patch.dict(os.environ, HARNESS_STATE=str(state)))
        bars = data.train_dir(pass1_only=True)
        ctx = datasets.context_dir(dev_train=True, pass1_only=True)
        bars.mkdir(parents=True)
        ctx.mkdir(parents=True)
        values = {k: [1.] for k in data.OHLCV}
        values["volume"] = [float("inf")]
        pd.DataFrame({"ts": pd.to_datetime(["2021-06-07 14:00Z"]), **values}).to_parquet(bars / data.UNADJ_PASS1.name)
        pd.DataFrame({"time": pd.to_datetime(["2021-06-07 09:01"]), **values}).to_parquet(bars / data.NT_BACKADJ_PASS1.name)
        pd.DataFrame({"date": ["2021-06-07", "2021-06-08"], "eod_vixtlt": [float("nan"), 2.],
                      "is_fomc": [0., 1.]}).to_parquet(ctx / "daily_context.parquet")
        for folder in (bars, ctx):
            (folder / "MANIFEST.sha256").write_text("".join(
                f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}\n" for f in folder.glob("*.parquet")))
        self.assertTrue(frontier.verify_inputs(["close", "is_fomc"], pass1_only=True))
        for column in ("missing", "volume", "eod_vixtlt", "cross_es_1m.close"):
            with self.subTest(column=column), self.assertRaises(ValueError):
                frontier.verify_inputs([column], pass1_only=True)
        (ctx / "MANIFEST.sha256").write_text("0" * 64 + "  daily_context.parquet\n")
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            frontier.verify_inputs(["is_fomc"], pass1_only=True)


if __name__ == "__main__":
    unittest.main()
