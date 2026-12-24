"""Synthetic host reservations only. Every registry and pack path is temporary."""
import io
import json
import os
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
from pathlib import Path
from threading import Barrier
from unittest.mock import patch

from harness import prop_bridge, registry, stats


THRESHOLDS = {"delta_min": 500.0, "max_ruin_prob": 0.05, "max_outlay": 4000.0}


def design(phase, key, **overrides):
    return {
        "phase": phase, "firm": "boxcar", "symbol": "MES" if phase == "phase3" else "MNQ",
        "mechanism_key": key, "hypothesis_family": "mnq_incumbent",
        "arms": {"a": {"ticks": 3}}, "thresholds": THRESHOLDS, "feeds": ["primary", "secondary"],
        "era_bounds": {"early": ["2020-01-01", "2023-12-31"], "late": ["2024-01-01", "2026-07-31"]},
        "warmup_sessions": 5, "cost_scenarios": {"base": {"eval_fee": 145.0}},
        "horizon": 252, "B": 3000, "seed": 123, "bootstrap_stride": 252, "outlay_budget": 0.0,
        **overrides,
    }


def reserve(reg, key, params=None, **kw):
    if params is None:
        params = {"ticks": 3} if reg.phase == "phase1" else design(reg.phase, key)
    return reg.reserve(key, params, pack_id="pack", dataset_hashes={"bars": "a" * 64},
                       code_version="b" * 40, **THRESHOLDS, **kw)


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.state = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ, HARNESS_STATE=str(self.state)))
        self.one = registry.Phase1Registry()
        self.two = registry.Phase1Registry(phase="phase2")
        self.three = registry.Phase1Registry(phase="phase3_multi_instrument")

    def test_cli_defaults_aliases_and_runtime_state(self):
        with self.assertRaisesRegex(ValueError, "Unknown research phase"):
            registry.Phase1Registry(phase="phase4")
        with redirect_stdout(io.StringIO()), patch("harness.registry.Phase1Registry") as constructor:
            constructor.return_value.init.return_value = {}
            registry.main(["init"])
            constructor.assert_called_once_with(None, phase="phase1")
        self.assertFalse(self.state.joinpath("registry").exists())
        with redirect_stdout(io.StringIO()):
            registry.main(["--phase", "phase2", "init"])
            registry.main(["--phase", "phase3", "--path", str(self.state / "custom.jsonl"), "init"])
        self.assertEqual(self.two.path, self.state / "registry" / "phase2_multi_firm.jsonl")
        self.assertEqual(json.loads(self.two.path.read_text())["phase"], "phase2_multi_firm")
        self.assertEqual(json.loads((self.state / "custom.jsonl").read_text())["phase"], "phase3_multi_instrument")
        self.assertFalse(self.one.path.exists())
        self.assertFalse(self.three.path.exists())

    def test_phase_mismatch_rejected_on_every_operation(self):
        rid = reserve(self.one, "original")["reservation_id"]
        raw = self.one.path.read_bytes()
        wrong = registry.Phase1Registry(self.state / "copy.jsonl", phase="phase2")
        wrong.path.write_bytes(raw)
        for operation in (wrong.init, wrong.status, wrong.verify_chain, lambda: wrong.get_open_reservation(rid),
                          lambda: wrong._compute_state(self.one._rows()),
                          lambda: reserve(wrong, "new"), lambda: wrong.complete(rid, "KEEP", {}),
                          lambda: wrong.complete(rid, "FAILED", {}, status="FAILED"),
                          lambda: wrong.reconcile_abandoned(rid, force=True)):
            with self.subTest(operation=operation), self.assertRaisesRegex(ValueError, "phase mismatch"):
                operation()
            self.assertEqual(wrong.path.read_bytes(), raw)
        with self.assertRaisesRegex(ValueError, "phase mismatch"):
            registry.Phase1Registry(self.one.path, phase="phase3")
        self.two.path.write_bytes(raw)
        with self.assertRaisesRegex(ValueError, "phase mismatch"):
            reserve(self.one, "new")
        self.assertEqual(self.one.path.read_bytes(), raw)

    def test_aliased_registry_cannot_wait_on_its_own_lock(self):
        self.one.init()
        self.two.path.hardlink_to(self.one.path)
        with self.assertRaisesRegex(ValueError, "aliases"):
            reserve(self.one, "original")

    def test_closed_families_and_disabled_holdouts(self):
        self.assertEqual(self.one.init()["holdout"]["max_looks"], 1)
        for reg in self.two, self.three:
            genesis = reg.init()
            self.assertEqual(genesis["holdout"], {"enabled": False, "max_looks": 0, "role": "disabled_in_dev_cycle"})
            with self.assertRaisesRegex(ValueError, "disabled"):
                reg.unlock_holdout(owner_approval_token="", candidate_sha="", pack_id="", parity_receipts={})
            for closed in registry.CLOSED_FAMILIES:
                if closed == "phase1_cross_instrument_es_rty" and reg is self.three:
                    continue
                with self.assertRaisesRegex(ValueError, "permanently closed"):
                    reserve(reg, "candidate", family_tag=closed.upper())
            with self.assertRaisesRegex(ValueError, "permanently closed"):
                reserve(reg, "r173_rejected_mnq_rules")
            with self.assertRaisesRegex(ValueError, "permanently closed"):
                reserve(reg, "candidate", design(reg.phase, "candidate", hypothesis_family="r173_rejected_mnq_rules"))
            self.assertEqual(reg.status()["total_reservations"], 0)
        reserve(self.three, "candidate", family_tag="phase1_cross_instrument_es_rty")

    def test_shared_spending_includes_legacy_rows_and_failed_studies(self):
        for s in range(4, 13):
            row = reserve(self.one, f"historical {s}")
            self.assertEqual(row["study_s"], s)
            self.one.complete(row["reservation_id"], "KEEP", {})
        historical = self.one.path.read_bytes()
        self.assertNotIn(b"hypothesis_family", historical)
        self.assertEqual(self.two.init()["prior_trials_total"], 113_231)
        self.assertEqual(self.two.status()["next_s"], 13)
        row13 = reserve(self.two, "transfer")
        self.two.complete(row13["reservation_id"], "FAILED", {}, status="FAILED")
        self.assertEqual(self.one.path.read_bytes(), historical)
        self.assertEqual(self.one.status()["next_min_B"], 2100)
        row14 = reserve(self.one, "subsequent")
        self.assertTrue(self.one.path.read_bytes().startswith(historical))
        before = self.one.path.read_bytes()
        row15 = reserve(self.three, "transfer")
        for row, s, prefix in ((row13, 13, "p2s0013"), (row14, 14, "p1s0014"), (row15, 15, "p3s0015")):
            self.assertEqual(row["study_s"], s)
            self.assertTrue(row["reservation_id"].startswith(prefix))
            self.assertEqual(row["hypothesis_family"], "mnq_incumbent")
            self.assertEqual(row["prior_trials_total"], 113_231)
            self.assertEqual(row["alpha_s"], 0.10 / (s * (s + 1)))
        self.assertEqual(self.one.path.read_bytes(), before)
        self.assertEqual(self.one.status()["next_s"], 16)

    def test_concurrent_admission_and_cross_phase_pack_lock(self):
        start = Barrier(3)

        def admit(reg):
            start.wait()
            return reserve(reg, reg.phase)["study_s"]

        with ThreadPoolExecutor(max_workers=3) as pool:
            self.assertEqual(sorted(pool.map(admit, (self.one, self.two, self.three))), [4, 5, 6])
        pack = self.state / "pack.jsonl"
        reserve(self.two, "open", pack_ledger_path=pack)
        with self.assertRaisesRegex(ValueError, "active reservation"):
            reserve(self.three, "other", pack_ledger_path=pack)

    def test_distinct_family_requires_new_mechanism_and_spends_across_phases(self):
        reserve(self.one, "existing")
        for key in ("existing", "new"):
            params = design("phase2", key, hypothesis_family="independent", incumbent_descendant=key == "new")
            with self.assertRaises(ValueError):
                reserve(self.two, key, params)
        reserve(self.three, "other")
        row = reserve(self.two, "new", design("phase2", "new", hypothesis_family="independent"))
        self.assertEqual((row["study_s"], row["prior_trials_total"]), (1, 0))
        self.two.complete(row["reservation_id"], "KEEP", {})
        args = dict(param_grid={"a": {"ticks": 3}}, grid_layout=["a"], mechanism_key="new",
                    phase="phase3", firm="boxcar", symbol="MES", exploratory_transfer=True, **THRESHOLDS)
        before = self.three.verify_chain()
        default = prop_bridge.build_prop_reservation_payload(**args)
        self.assertEqual(default["hypothesis_family"], "mnq_incumbent")
        for family in (default["hypothesis_family"], "renamed"):
            with self.subTest(family=family), self.assertRaisesRegex(ValueError, "cannot change hypothesis_family"):
                reserve(self.three, "new", {**default, "hypothesis_family": family})
        self.assertEqual(self.three.verify_chain(), before)
        payload = prop_bridge.build_prop_reservation_payload(**args, hypothesis_family="independent")
        repeat = reserve(self.three, "new", payload)
        self.assertEqual((repeat["study_s"], repeat["prior_trials_total"]), (2, 0))
        self.assertEqual(repeat["alpha_s"], 0.10 / 6)
        self.assertEqual(repeat["hypothesis_family"], "independent")
        self.assertEqual(repeat["transfer_status"], "EXPLORATORY_TRANSFER")
        coverage = prop_bridge._coverage(payload, None, stats.CHANGE, False)
        self.assertIn("EXPLORATORY_TRANSFER", coverage["restrictions"])
        self.assertFalse(coverage["actionable_change"])
        transfer = reserve(self.three, "existing", design("phase3", "existing", exploratory_transfer=True))
        self.assertEqual(transfer["transfer_status"], "EXPLORATORY_TRANSFER")
        self.assertEqual(transfer["study_s"], 6)
        with self.assertRaisesRegex(ValueError, "mnq_incumbent"):
            reserve(self.one, "another", hypothesis_family="independent")

    def test_independent_family_retries_on_abandoned_pack_ledger(self):
        ledger = stats.TrialLedger(self.state / "pack.jsonl")
        params = design("phase2", "new", hypothesis_family="independent")
        first = reserve(self.two, "new", params, pack_ledger_path=ledger.path)
        self.assertEqual((first["study_s"], first["prior_trials_total"]), (1, 0))
        ledger.seed_prior_trials({})
        tid = ledger.preregister("s1", "a", params, "bars", "b" * 40)
        abandoned = self.two.reconcile_abandoned(first["reservation_id"])
        self.assertEqual(abandoned["reconciled"][0]["closed_pack_trials"], [tid])
        before = self.two.verify_chain(), ledger.verify_chain()
        with self.assertRaisesRegex(ValueError, "113,231"):
            reserve(self.two, "incumbent", pack_ledger_path=ledger.path)
        self.assertEqual((self.two.verify_chain(), ledger.verify_chain()), before)

        retry = reserve(self.two, "new", {**params, "seed": 456}, pack_ledger_path=ledger.path)
        self.assertEqual((retry["study_s"], retry["prior_trials_total"]), (2, 0))
        tid = ledger.preregister("s2", "a", retry["params"], "bars", "b" * 40)
        self.assertEqual(ledger.complete(tid, {}, "KEEP")["n_trials"], 2)
        self.two.complete(retry["reservation_id"], "KEEP", {}, ledger_head=ledger.verify_chain())
        self.assertEqual(self.two.status()["open_reservations"], [])

    def test_independent_family_rejects_incumbent_pack_before_reserving(self):
        ledger = stats.TrialLedger(self.state / "pack.jsonl")
        ledger.seed_prior_trials(registry.PRIOR_MNQ_TRIALS)
        self.three.init()
        before = self.three.verify_chain()
        params = design("phase3", "new", hypothesis_family="independent")
        with self.assertRaisesRegex(ValueError, "zero prior trials"):
            reserve(self.three, "new", params, pack_ledger_path=ledger.path)
        self.assertEqual(self.three.verify_chain(), before)

    def test_low_prior_trials_rejected(self):
        with patch.dict(registry.PRIOR_MNQ_TRIALS, {"low": 113_230}, clear=True):
            self.two.init()
        with self.assertRaisesRegex(ValueError, "113,231"):
            reserve(self.two, "candidate")
        self.assertEqual(self.two.status()["total_reservations"], 0)

    def test_minimal_reservations_share_spending_and_memory_checks(self):
        for reg, s in ((self.two, 4), (self.one, 5), (self.three, 6)):
            with self.assertRaisesRegex(ValueError, "MAX_BOOTSTRAP_INDEX_BYTES"):
                reserve(reg, "basic", {"B": 3000, "horizon": 252, "bootstrap_stride": 1})
            row = reserve(reg, "basic", {"ticks": 3})
            self.assertEqual(row["study_s"], s)
            self.assertEqual(reg.get_open_reservation(row["reservation_id"])["hypothesis_family"], "mnq_incumbent")

    def test_design_binding_and_pre_reservation_memory_limit(self):
        self.two.init()
        before = self.two.path.read_bytes()
        payload = design("phase2", "candidate")
        for field in payload:
            with self.subTest(field=field), self.assertRaises(ValueError):
                reserve(self.two, "candidate", {k: v for k, v in payload.items() if k != field}, require_design=True)
        for change in ({"B": 999}, {"bootstrap_stride": 0}, {"mechanism_key": "other"},
                       {"thresholds": {**THRESHOLDS, "delta_min": 50}}, {"phase": "phase3"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                reserve(self.two, "candidate", {**payload, **change})
        # 4 weekday sessions × 256 columns × 2**17 resamples × 8 bytes = 1 GiB.
        at_limit = design("phase2", "candidate", era_bounds={"era": ["2020-01-06", "2020-01-09"]},
                          B=2**17, horizon=256, bootstrap_stride=1)
        with self.assertRaisesRegex(ValueError, "MAX_BOOTSTRAP_INDEX_BYTES"):
            reserve(self.two, "candidate", {**at_limit, "B": 2**17 + 1})
        self.assertEqual(self.two.path.read_bytes(), before)
        quotes = {"quotes": "c" * 64}
        row = reserve(self.two, "candidate", at_limit, quote_hashes=quotes)
        self.assertEqual(row["study_s"], 4)
        opened = self.two.get_open_reservation(row["reservation_id"])
        self.assertEqual(opened["params"], at_limit)
        self.assertEqual(opened["params_hash"], registry.params_digest(at_limit))
        self.assertEqual(opened["dataset_hashes"], {"bars": "a" * 64})
        self.assertEqual(opened["quote_hashes"], quotes)
        with self.assertRaisesRegex(ValueError, "Duplicate cell"):
            reserve(self.two, "candidate", at_limit)
