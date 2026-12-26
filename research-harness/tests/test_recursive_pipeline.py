"""Synthetic evidence only. Run HostFlow with PHASE1_HOST_TEST=1 on the sandbox host."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from threading import Event
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from harness import context, data, fleet_sim, lucid_bridge, phase1_frontier, private_exam, registry, research_lab, stats
from test_dev_plateau import plateau_receipt
from test_fleet_exposure import DeploymentPricingCases, _tables
from test_fleet_sim import Bars, policy
from test_private_exam import HOST_STRATEGY, _digest, _pins, _synthetic_exam_grid, write_registration
from test_registered_phase1 import STRATEGY
from test_phase1_frontier import _pack, _trial, seed_synthetic


def _discovery(pack, *, status="PASS", grade=True, pin=None, reproduction=False):
    """Use the real frozen batch and grading owners. Only the numerical exam fixture is synthetic."""
    pin = pin or registry.params_digest(pack)
    identity = dict(pack_id=pack, registration_sha256=pin, receipt_sha256=registry.params_digest([pack]),
                    is_reproduction=reproduction)
    with patch.dict(os.environ, HARNESS_PRIVATE_EXAM="1"):
        if not reproduction:
            batch = private_exam.freeze_exam_batch({pack: pin})
        with private_exam._locked_exam_ledger() as (_, append):
            start = append("EXAM_START", **identity)
        with private_exam._locked_exam_ledger() as (_, append):
            if status == "ABORTED":
                append("EXAM_FAILED", start_seq=start["seq"], **identity)
            elif status != "PENDING":
                p = .001 if status == "PASS" else .2
                arm = dict(bh_vs_inc=dict(p_raw=p), bh_vs_zero=dict(p_raw=p),
                           verdict="EXAM_PASS", marks={"fixture": True})
                append("EXAM_COMPLETE", start_seq=start["seq"], arms={"arm": arm}, **identity)
        if grade and not reproduction and status in ("PASS", "FAIL"):
            return private_exam.grade_exam_batch(batch)
    return None


def _full_metrics(gains, excess, *, base=0):
    cells = []
    for scenario in research_lab.MANDATORY_STRESSES:
        for feed, gain in zip(("unadj", "nt"), gains):
            for block in stats.BLOCKS:
                for seed in research_lab._SEEDS:
                    ruined = base if scenario == "base" else int(excess > 0)
                    if scenario != "base":
                        excess -= ruined
                    cells.append(dict(scenario=scenario, feed=feed, block=block, seed=seed, delta=gain,
                                      cand_ruins=ruined, stock_ruins=0, paths=2000))
    return research_lab.pass1_summary(cells)


class AccountingTests(unittest.TestCase):
    def setUp(self):
        self.state = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ, HARNESS_STATE=str(self.state), XDG_STATE_HOME=str(self.state / "xdg")))
        self.enterContext(patch.object(data, "STATE_ROOT", self.state))
        self.phase = registry.Phase1Registry()
        self.phase.init()
        self.chain = phase1_frontier._frontier()
        with self.chain._locked() as (_, append):
            append(event="GENESIS", phase=self.phase.name)
            append(event="SEED", packs={"old": dict(mechanism="old", code="old", status="CLOSED", head="0"*64)})
        self.enterContext(patch.object(phase1_frontier, "verify_inputs", return_value="inputs"))

    def _design(self, name, family, *, version="old", admitted=False, full=None,
                seconds=3600., failures=(), thought="prior_followup", survivor=False):
        # A small ledger fixture at the boundary after host verification, never a scoring callback.
        with self.chain._locked() as (_, append):
            ref = dict(claim_id=name, pack=name)
            append(event="CLAIM", **ref, attempt_id=name, mechanism=name, components=[name], design_id=name,
                   mechanism_family=family, pipeline_version=version, idea_source=thought)
            append(event="PASS1_DONE", **ref, ledger=dict(head="b"*64), full=full or {}, failures=list(failures))
            if admitted or survivor:
                append(event="FROZEN", **ref, full=full or {})
            if admitted:
                append(event="VALIDATED", **ref, receipt_sha256=registry.params_digest([name]), ledger=dict(head="a"*64))
        phase1_frontier.record_attempt(name, name, 0, seconds, token_count=100 if name.endswith("1") else None)

    def _cohort(self, version, admitted, *, missing=False):
        for i in range(20):
            name = f"{version}_{i}"
            self._design(name, version, version=version, admitted=i < admitted,
                         seconds=None if missing and i == 12 else 3600.)
            if i < 2:
                _discovery(name, status="FAIL" if i == 1 else "PASS")
            if i == 10:
                phase1_frontier.record_attempt("retry", version, 124, 120., pipeline_version=version)

    def test_disjoint_cohorts_rolling_denominators_and_retrospective(self):
        from test_papers import stage_synthetic_papers

        self._cohort("a", 2)
        self._cohort("b", 3)
        self._cohort("c", 2)
        self._cohort("d", 4, missing=True)
        self._cohort("e", 5)
        card = phase1_frontier.yield_scorecard()
        insufficient = "INSUFFICIENT_EVIDENCE"
        self.assertEqual([c["verdict"] for c in card["cohorts"]],
                         [insufficient, "KEEP", "REVERT_RECOMMENDED", insufficient, insufficient])
        self.assertEqual(len(card["rolling"]), 81)
        self.assertEqual(card["totals"]["completed_pass1"], 100)
        self.assertEqual(card["totals"]["attempts"], 105)
        first = card["cohorts"][0]
        self.assertEqual(first["dev_admissions_per_100_designs"], 10.)
        self.assertAlmostEqual(first["dev_admissions_per_100_worker_hours"], 200 / (20 + 120/3600))
        self.assertEqual(first["dev_admissions_per_10m_tokens"], 100000)
        self.assertEqual(first["measured_token_coverage"], 2/21)
        self.assertEqual(first["wasted_attempt_share"], 1/21)
        self.assertEqual(first["wasted_time_share"], 120/72120)
        self.assertEqual(first["exam_retention"], .5)
        self.assertEqual(card["cohorts"][3]["measured_wall_coverage"], 20/21)
        self.assertIsNone(next(a["wall_seconds"] for a in card["attempts"] if a["attempt_id"] == "d_12"))
        self.assertIsNone(card["attempts"][0]["token_count"])
        baseline = dict(first, wasted_time_share=0.)
        improved = dict(card["cohorts"][1], wasted_time_share=.05)
        self.assertEqual(phase1_frontier._verdict(improved, baseline), "REVERT_RECOMMENDED")
        self.assertEqual(phase1_frontier._verdict(dict(improved, wasted_time_share=.15),
                                           dict(baseline, wasted_time_share=.10)), "REVERT_RECOMMENDED")
        self.assertEqual(phase1_frontier._verdict(dict(improved, finalized_unique_examinations=1), baseline), insufficient)
        self.assertEqual(phase1_frontier._verdict(dict(improved, wasted_time_share=0., exam_retention=.4), baseline),
                         "REVERT_RECOMMENDED")
        directory = self.state / "registry/private_exam"
        self.assertEqual(json.loads((directory / "RESEARCH_YIELD_SCORECARD.json").read_bytes()), card)
        self.assertIn("REVERT_RECOMMENDED", (directory / "RESEARCH_YIELD_SCORECARD.md").read_text())
        stage_synthetic_papers(self.state / "papers", self.state / "inputs")
        for end in range(20, 101, 20):
            report = phase1_frontier.retrospective()
            self.assertEqual(report["through"], end)
            self.assertEqual(report["dominant_failure"], "timeout_wallclock")
            self.assertEqual(report["literature"]["hits"][0]["chunk_index"], 3)
            self.assertEqual(report["literature"]["hits"][0]["sha256"], "a"*64)
        self.assertIsNone(phase1_frontier.retrospective())
        self.assertEqual(len(list(directory.glob("RETROSPECTIVE_*.json"))), 5)

    def test_retrospective_query_allows_preflight_and_pins_original_scorecard(self):
        from test_papers import stage_synthetic_papers

        self._cohort("a", 2)
        stage_synthetic_papers(self.state / "papers", self.state / "inputs")
        head = phase1_frontier.yield_scorecard()["frontier_head"]
        card_path = self.state / "registry/private_exam/RESEARCH_YIELD_SCORECARD.json"
        digest = phase1_frontier._sha(card_path)
        started, release = Event(), Event()
        query = subprocess.check_output

        def slow_query(*args, **kwargs):
            started.set()
            release.wait(5)
            return query(*args, **kwargs)

        with patch.object(subprocess, "check_output", slow_query), ThreadPoolExecutor(1) as pool:
            review = pool.submit(phase1_frontier.retrospective)
            try:
                self.assertTrue(started.wait(5))
                start = time.monotonic()
                with self.assertRaisesRegex(ValueError, "Design already claimed"):
                    phase1_frontier.claim(self.state / "duplicate", "fresh", dict(components=["new"], inputs=["close"]),
                                          design_id="a_1")
                phase1_frontier.record_attempt("duplicate", "duplicate", 47, 1., design_id="a_1")
                self.assertLess(time.monotonic() - start, 2.)
                self.assertNotEqual(phase1_frontier.yield_scorecard()["frontier_head"], head)
                self.assertFalse(review.done())
            finally:
                release.set()
            report = review.result()
        self.assertEqual((report["frontier_head"], report["scorecard_sha256"]), (head, digest))
        self.assertIsNone(phase1_frontier.retrospective())

    def test_batch_only_reproduction_aborts_pending_duplicate_identity_and_tamper(self):
        for name in ("winner", "loser", "pending", "aborted", "ungraded", "alias"):
            self._design(name, "exam", admitted=True)
        _discovery("winner")
        _discovery("winner", status="FAIL", reproduction=True)
        _discovery("loser", status="FAIL")
        _discovery("pending", status="PENDING")
        _discovery("aborted", status="ABORTED")
        _discovery("ungraded", grade=False)
        _discovery("alias", pin=registry.params_digest("winner"))
        card = phase1_frontier.yield_scorecard()
        self.assertEqual(card["totals"]["finalized_unique_passes"], 1)
        self.assertEqual(card["totals"]["finalized_unique_examinations"], 2)
        self.assertEqual(card["totals"]["pending_exams"], 2)
        self.assertEqual(card["totals"]["aborted_exams"], 1)
        self.assertEqual(card["totals"]["pending_exam_coverage"], 2/6)
        self.assertNotIn("EXAM_", self.chain.path.read_text())
        path = private_exam.default_exam_ledger_path()
        path.write_bytes(path.read_bytes().replace(b'"EXAM_FAIL"', b'"EXAM_PASS"'))
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            phase1_frontier.yield_scorecard()

    def test_allocation_single_winning_arm_crossing_and_ties(self):
        # Mean 1000.125 beats 1000 even though the latter has a higher weaker-feed gain.
        crossing = {"weak": _full_metrics((2000.25, 0), 13), "balanced": _full_metrics((1000, 1000), 1)}
        self._design("cross", "cross", full=crossing)
        near = _full_metrics((800, 800), 2)
        for name in ("best", "abc", "zoo"):
            self._design(name, name, full={"near": near})
        self._design("best2", "best")
        self._design("last", "last", full={"ruin": _full_metrics((900, 900), 0, base=1)})
        self._design("unranked", "scout")
        self._design("closed", "account setting grids", full={"x": near})
        self.assertEqual(phase1_frontier.recommend_allocation(7), ["abc", "zoo", "best", "cross", "last", "scout", "UNASSIGNED"])
        families = phase1_frontier.yield_scorecard()["families"]
        self.assertIsNone(families["scout"]["score"])
        self.assertAlmostEqual(families["cross"]["score"], 2 - 13/84)
        self.assertAlmostEqual(families["abc"]["score"], 5 - 2/84)
        self._design("lit", "independent", full={"a": near}, thought="academic_paper")
        self.assertEqual(phase1_frontier.recommend_allocation(1), ["scout"])

    def test_distinct_typed_unlocks_cooling_and_private_freeze(self):
        for i in range(12):
            self._design(f"cold{i}", "cold")
        for i in range(2):
            name = f"miss{i}"
            self._design(name, "miss", admitted=True)
            _discovery(name, status="FAIL")
        self.assertEqual(phase1_frontier.recommend_allocation(3), ["UNASSIGNED"]*3)

        def claim(family, **flags):
            pack = self.state / family
            if not pack.exists():
                _pack(pack)
            return phase1_frontier.claim(pack, f"novel {family}", dict(components=[family+" tool"], inputs=["volume"]),
                                  mechanism_family=family, **flags)

        with self.assertRaisesRegex(ValueError, "COOLED"):
            claim("cold")
        with self.assertRaisesRegex(ValueError, "COOLED"):
            claim("cold", unlock_cooled=True, changed_premise="  ")
        self.assertTrue(claim("cold", unlock_cooled=True, changed_premise="new staged volume feature"))
        with self.assertRaisesRegex(ValueError, "META_OVERFIT_FROZEN"):
            claim("miss", unlock_cooled=True, changed_premise="new data")
        raw = json.dumps(dict(mechanism_family="miss", structural_autopsy="late entries", evidence="timing report")).encode()
        digest = hashlib.sha256(raw).hexdigest()
        artifact = self.state / "registry/private_exam/phase1_reopen" / f"{digest}.json"
        artifact.parent.mkdir(parents=True)
        for invalid in (None, b"{", raw + b" "):
            if invalid is not None:
                artifact.write_bytes(invalid)
            with self.assertRaisesRegex(ValueError, "structural autopsy") as refused:
                claim("miss", unlock_frozen=digest)
            self.assertEqual(refused.exception.code, 49)
        artifact.write_bytes(raw)
        with patch.dict(os.environ, HARNESS_PASS1_ONLY="1"):
            claim_id = claim("miss", unlock_frozen=digest)
        self.assertEqual(artifact.with_suffix(".used").read_text().strip(), claim_id)
        with self.assertRaisesRegex(ValueError, "reused structural autopsy"):
            claim("miss", unlock_frozen=digest)
        shared = self.chain.path.read_text()
        for marker in (digest, "premise_sha256", "META_OVERFIT_FROZEN", "structural_autopsy", "late entries"):
            self.assertNotIn(marker, shared)

    def test_private_writes_register_resolved_roots_once(self):
        roots = self.state / "xdg/ats-harness/private_state_roots"
        alias = self.state / "alias"
        alias.symlink_to(self.state, target_is_directory=True)
        with patch.dict(os.environ, HARNESS_STATE=str(alias)):
            phase1_frontier.yield_scorecard()
        phase1_frontier.yield_scorecard()
        other = self.state / "another"
        with patch.dict(os.environ, HARNESS_STATE=str(other), HARNESS_PRIVATE_EXAM="1"):
            private_exam.freeze_exam_batch({"fixture": "b" * 64})
        self.assertEqual(roots.read_text().splitlines(), [str(self.state.resolve()), str(other.resolve())])
        self.assertEqual(roots.stat().st_mode & 0o777, 0o600)

    def test_lock_disposition_recurrence_and_non_discovery_exclusions(self):
        for i in range(5):
            self._design(f"risk{i}", "risk", failures=("failed_delay", "failed_delay", "failed_exam"))
        pack = _pack(self.state / "next")
        design = dict(components=["clock"], inputs=["close"])
        with self.assertRaisesRegex(ValueError, "FORCED_MUTATION"):
            phase1_frontier.claim(pack, "new", design)
        active = [r for r in self.chain._rows() if r["event"] == "FORCED_MUTATION_REQUIRED"]
        self.assertEqual([r["cause"] for r in active], ["failed_delay"])
        with self.assertRaises(ValueError):
            phase1_frontier.dispose_mutation(active[0]["entry_hash"], "shared_harness_unlock", "")
        phase1_frontier.dispose_mutation(active[0]["entry_hash"], "pass1_prior_rule", "replay delay first")
        with self.assertRaises(ValueError):
            phase1_frontier.dispose_mutation(active[0]["entry_hash"], "pass1_prior_rule", "again")
        ref = phase1_frontier.claim(pack, "new", design, attempt_id="worker", pipeline_version="v4")
        _trial(pack, ref)
        phase1_frontier.finish(pack, ref, 0)
        phase1_frontier.record_attempt(pack, "worker", 0, 2.)
        with self.assertRaisesRegex(ValueError, "Duplicate attempt"):
            phase1_frontier.record_attempt(pack, "worker", 0, 2.)
        for i in range(5):
            phase1_frontier.record_attempt(pack, f"v{i}", 124, 100., validation=True)
        self.assertEqual(len([r for r in self.chain._rows() if r["event"] == "FORCED_MUTATION_REQUIRED"]), 1)
        for i in range(5):
            phase1_frontier.record_attempt(pack, f"d{i}", 47, 1.)
        self.assertEqual(self.chain._rows()[-1]["cause"], "duplicate_claim")
        self.assertEqual(phase1_frontier.status()[pack.name]["status"], "PASS1_DONE")

    def test_refusals_are_attributed_at_launch_even_when_receipts_arrive_later(self):
        for i in range(19):
            self._design(f"d{i}", "f")
        before_last = len(self.chain._rows())
        self._design("last", "f")
        phase1_frontier.record_attempt("duplicate", "duplicate", 47, 1., pipeline_version="old",
                                       dispatch_index=before_last)
        phase1_frontier.record_attempt("new", "new", 48, .5, pipeline_version="old", idea_source="bad")
        previous, current = phase1_frontier.yield_scorecard()["cohorts"]
        self.assertEqual(previous["wasted_attempts"], {"duplicate_claim": 1})
        self.assertEqual(current["wasted_attempts"], {"blocked_missing_spec": 1})

    def test_governance_refusal_stays_in_dispatch_cohort_after_retry_succeeds(self):
        self._cohort("a", 2)
        for i in range(19):
            name = f"b_{i}"
            self._design(name, "b", version="b", admitted=i < 3)
            if i < 2:
                _discovery(name)
        phase1_frontier.record_attempt("retry", "refused", 49, None, pipeline_version="b", design_id="retry")
        self._design("last", "b", version="b")
        self._design("retry", "b", version="b")
        card = phase1_frontier.yield_scorecard()
        _, first, second = card["cohorts"]
        self.assertEqual(first["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(first["measured_wall_coverage"], 20/21)
        self.assertEqual(first["wasted_attempts"], {})
        self.assertEqual(second["attempts"], 1)
        self.assertEqual(card["rolling"][-2]["measured_wall_coverage"], 20/21)

    def test_unscored_refusal_before_claim_is_excluded_from_decisions(self):
        phase1_frontier.main(["attempt", "test", "--attempt-id", "preflight", "--exit-code", "48",
                              "--wall-seconds", "1", "--unscored"])
        card = phase1_frontier.yield_scorecard()
        self.assertTrue(card["attempts"][0]["unscored"])
        self.assertEqual(card["totals"]["attempts"], 1)
        self.assertEqual(card["cohorts"], [])

    def test_scale_request_and_rollback_guard(self):
        pack = _pack(self.state / "scale")
        design = dict(components=["tape"], inputs=["close"])
        ref = phase1_frontier.claim(pack, "scale", design)
        _trial(pack, ref)
        (pack / "strategy.py").write_text("EVAL_RISK_SCALE_BPS = 5000")
        request = dict(mode="standalone", eval_mode="same", arms=["one"], param_grid={"one": {"k":2}},
                       kill_rule="all_dev_gates", settings={"eval_risk_scale_bps": 5000})
        (pack / "reports/FREEZE.json").write_text(json.dumps(request))
        phase1_frontier.finish(pack, ref, 0)
        phase1_frontier.screen(pack)
        gains = {"unadj": 1100., "nt": 1200.}
        evidence = {**request, "strategy_sha256": phase1_frontier._sha(pack / "strategy.py"), "pass1": {"one": gains}}
        (pack / "reports/PASS1.json").write_text(json.dumps(evidence))
        ledger = stats.TrialLedger(pack / "ledger/trials.jsonl")
        trial = ledger.preregister(ref, "one", {"k": 2}, "inputs", "fixture")
        ledger.complete(trial, {"chronological_delta": gains}, "PASS")
        with self.assertRaisesRegex(ValueError, "scale"):
            phase1_frontier.freeze(pack)
        with self.phase._locked() as (_, append):
            params = dict(execution_config=request["settings"])
            append(event="RESERVE", params=params, params_hash=registry.params_digest(params))
        with self.assertRaisesRegex(ValueError, "Incompatible"):
            phase1_frontier.check_rollback(self.state, set())
        phase1_frontier.check_rollback(self.state, {"eval_risk_scale_bps"})


class SplitScaleTests(unittest.TestCase):
    def test_legacy_fleet_bytes(self):
        bars = Bars(4)
        for d in range(4):
            bars.bar(d, 10)
            bars.bar(d, 11, high=10500. if d in (0, 3) else 10000.)
            bars.bar(d, 12, 9500. if d == 1 else 10000.)
        rows = [(d, 10, 1, 1, 200, 0, 12, 0, 0, 7500) for d in range(4)]
        paths = np.array([[0, 1, 2, 0, 1, 3, 0, 2, 2, 0] * 5, [0] * 50, [1] * 50])
        # Frozen from 6224db06 on the same synthetic mixed, winning and losing paths.
        expected = np.array([
            [-4470.8, 0, 0, 4370.799999999999, 100, 0, 529.1999999999998, 529.1999999999998, 0, 1561,
             0, 1, 25, 0, 26, 2, 0, 2, 0, 0, 0, 0, 122],
            [-1661.0000000000014, 0, 0, 1560.9999999999998, 100, 0, 3338.9999999999986, 3338.9999999999986,
             0, 780.5, 0, 1, 5, -20, 10, 0, 0, 0, 0, 0, 0, 9, 209],
            [-1192.7000000000016, 0, 0, 1092.7, 100, 0, 3807.2999999999984, 3807.2999999999984, 0, 312.2,
             0, 1, 0, 0, 0, 7, 0, 3, 0, 0, 0, 0, 0],
        ])
        for settings in ({}, {"eval_risk_scale_bps": None}):
            args = (*_tables(bars, rows, **settings), policy(n_slots=5, stagger=1, vps_monthly_usd=50.))
            batch = fleet_sim.simulate_fleet_batch(paths, *args, check_hedging=True)
            singles = np.array([fleet_sim.simulate_fleet_path(seq, *args, check_hedging=True) for seq in paths])
            self.assertEqual(batch.shape, (3, 23))
            self.assertEqual(batch.tobytes(), expected.tobytes())
            self.assertEqual(singles.tobytes(), expected.tobytes())

    def test_fresh_and_continuing_roles_preserve_funded_scale(self):
        bars = Bars(2, yard=500)
        for d in range(2):
            for m in (1109, 1110, 1290):
                bars.bar(d, m)
            bars.bar(d, 1291, 10001.)
        for m in (10, 12):
            bars.bar(1, m)
            bars.bar(1, m + 1, high=10002.)
        grid = DeploymentPricingCases._pricing_grid(bars)
        native = np.array([(d, 1109, 3, 1, 0, 0, 33.25) for d in range(2)])
        decisions = np.array([[0, 1109, 3, 1, 60, -1, -1, 1, 0, 7500]])
        generic = np.array([(1, m, 1, 1, 60, 4, m + 1, 0, 0, 7500) for m in (10, 12)])
        stock = lucid_bridge._assemble_tape(2, native, None)
        candidate = lucid_bridge._assemble_tape(2, native[:1], generic, decisions)
        args = (grid, bars.A, stock, candidate, lucid_bridge.SCENARIOS["base"], policy())
        settings = dict(strategy_fn=SimpleNamespace(max_fills_per_day=1), warmup_end_date="2019-12-31")
        # One dollar per contract. Native risk uses the 20% yardstick, generic risk the 60-tick stop.
        for role, fresh, funded in (("V00", [10, 10], 2), ("V10", [5, 33], 2),
                                    ("V01", [10, 10], 6), ("V11", [5, 33], 6)):
            with self.subTest(role=role):
                replay = lucid_bridge.price_roles(*args, **settings, eval_mode=lucid_bridge.ROLE_MODES[role], eval_risk_scale_bps=5000)
                eo, events, paths, ev, p = replay
                np.testing.assert_array_equal(ev.first[:, 0], fresh)
                for d in range(2):
                    cash = fleet_sim.eval_step_day(d, 100., -1900., bars.A, ev.eo, ev.E, ev)[0]
                    self.assertEqual(cash, 100 + fresh[d])
                row = fleet_sim.simulate_fleet_path(np.arange(2), bars.A, eo, events, paths, ev,
                                                p._replace(start_funded=True), check_hedging=True)
                self.assertEqual(row.retained_account_equity, funded)
        np.testing.assert_array_equal(candidate[1][:, 9], 7500)
        with self.assertRaisesRegex(ValueError, "Stock evaluations"):
            lucid_bridge.price_roles(*args, **settings, eval_mode="incumbent_v48", priced_stock=replay)
        for scale, expected in ((None, [7, 40]), (1, [0, 0]), (10000, [10, 40])):
            _, ev, _ = lucid_bridge.price_phase1_tape(
                grid, bars.A, *candidate, lucid_bridge.SCENARIOS["base"], warmup_end_date="2019-12-31",
                eval_risk_scale_bps=scale, instrument=lucid_bridge.load_instrument("MNQ"), max_fills_per_day=1,
            )
            np.testing.assert_array_equal(ev.first[:, 0], expected)
        for invalid in (0, -1, 10001, 0.5, 5000., True, "5000"):
            with self.subTest(invalid=invalid), self.assertRaisesRegex(ValueError, "eval_risk_scale_bps"):
                lucid_bridge.price_roles(*args, **settings, eval_mode="stock", eval_risk_scale_bps=invalid)

    def test_tiers_after_scaling_and_executed_exposure(self):
        pricing = DeploymentPricingCases()
        bars = Bars(2)
        bars.bar(0, 10)
        bars.bar(0, 11, high=10800.)
        for m in range(10, 19):
            bars.bar(1, m)
        p = policy(n_slots=5, stagger=1, opening_wallet=312.20, real_rt_fee=1.50)
        seq = np.arange(2)
        # Funded + fresh evaluation totals cross 6 -> 3, 20 -> 10 and 41 -> 21.
        for stop, funded, full, half in ((760, 1, 3, 1), (210, 1, 5, 3), (102, 2, None, 5)):
            rows = [(0, 10, 1, 1, 200, 0, 11), (1, 10, 1, 1, stop, 0, 11)]
            for scale, ticks in ((None, full), (5000, half)):
                with self.subTest(stop=stop, scale=scale):
                    args = pricing._price(bars, rows, pricing._costs(40), p, eval_risk_scale_bps=scale)
                    if ticks is None:
                        with self.assertRaisesRegex(ValueError, "exceeds 40"):
                            fleet_sim.simulate_fleet_batch(seq[None, :], *args, check_hedging=True)
                        continue
                    single = fleet_sim.simulate_fleet_path(seq, *args, check_hedging=True)
                    self.assertEqual(single.retained_account_equity, -funded * (1.50 + 0.50 * (ticks + 2)))
                    batch = fleet_sim.simulate_fleet_batch(seq[None, :], *args, check_hedging=True)
                    self.assertEqual(batch.tobytes(), np.asarray(single).tobytes())
        rows = [(0, 10, 1, 1, 40, 0, 11), (1, 10, 1, 1, 1, 0, 15), (1, 14, 2, -1, 1500, 0, 18)]
        p = p._replace(real_rt_fee=1.)
        for seqs in (seq, seq[None, :]):
            with self.assertRaises(fleet_sim.OpposingExposureError):
                fleet_sim.check_cross_account_hedging(seqs, *_tables(bars, rows), p)
            scaled = _tables(bars, rows, eval_risk_scale_bps=2500)
            self.assertTrue(fleet_sim.check_cross_account_hedging(seqs, *scaled, p))

    def test_stop_diagnostics_follow_first_fill_and_launch_group(self):
        bars = Bars(2)
        bars.bar(0, 10)
        bars.bar(0, 11, low=9700.)
        tables = _tables(bars, [(0, 10, 1, 1, 1000, 0, 11)])
        p = policy(n_slots=5, rebuy_cooldown=0)
        trace = fleet_sim.evaluation_diagnostics(np.array([0, 1, 0, 1]), *tables, p)
        self.assertEqual(trace, dict(fresh_stop_rooms=[4.] * 10, failure_streaks=[2], eval_passes=0, eval_fails=10))
        scaled = _tables(bars, [(0, 10, 1, 1, 1000, 0, 11)], eval_risk_scale_bps=5000)
        trace = fleet_sim.evaluation_diagnostics(np.array([0, 1]), *scaled, p)
        self.assertEqual(trace, dict(fresh_stop_rooms=[998.] * 5, failure_streaks=[], eval_passes=0, eval_fails=0))

    def _scaled_design(self, strategy_source=STRATEGY):
        pack = Path(self.enterContext(tempfile.TemporaryDirectory()))
        source = pack / "strategy.py"
        source.write_text(strategy_source + "\nEVAL_RISK_SCALE_BPS = 5000\n")
        strategy = private_exam.load_strategy_bytes(pack, _digest(source)).generate_events
        config = lucid_bridge.execution_config(strategy)
        self.assertEqual(config["eval_risk_scale_bps"], 5000)
        with self.assertRaisesRegex(ValueError, "differs"):
            lucid_bridge.execution_config(strategy, eval_risk_scale_bps=4999)
        receipt = plateau_receipt(pack, "test", {"stop": 40}, execution_config=config, strategy_sha256=_digest(source))
        receipt["mechanism"] = "test"
        (pack / "DEV_ADMISSION_RECEIPT.json").write_text(json.dumps(receipt))
        write_registration(pack)
        settings = dict(pack_dir=pack, **_pins(pack), mechanism_key="test", harness_revision="f" * 40,
                        param_grid=receipt["param_grid"], grid_layout=["test"], mode="composite",
                        exam_sha256="e" * 64, delta_min=500, max_ruin_prob=0.05, max_outlay=5000)
        return pack, receipt, settings, lucid_bridge._locked_phase1_design(**settings)

    def test_execution_scale_locked_through_plateau_and_reservation(self):
        pack, receipt, settings, design = self._scaled_design()
        self.assertEqual(lucid_bridge._registered_strategy(pack, design).eval_risk_scale_bps, 5000)
        with self.assertRaisesRegex(ValueError, "differs"):
            lucid_bridge._locked_phase1_design(**settings, eval_risk_scale_bps=4999)
        design["execution_config"]["eval_risk_scale_bps"] = 4999
        with self.assertRaisesRegex(ValueError, "execution settings"):
            lucid_bridge._registered_strategy(pack, design)
        receipt["execution_config"]["eval_risk_scale_bps"] = 4999
        with self.assertRaisesRegex(ValueError, "Plateau"):
            stats.verify_dev_plateau_evidence(pack, receipt)

    def test_deployment_replay_charges_registered_scale_and_rejects_changed_binding(self):
        from harness import datasets, studies

        pack, _, _, design = self._scaled_design(STRATEGY.replace("120, 1, -1,", "120, 1, 1,"))
        root = pack / "state"
        (root / "deployment").mkdir(parents=True)
        grid = _synthetic_exam_grid("synthetic", start="2023-09-01", n_days=180, incumbent_trend=True, drift_pts=120)
        hashes, checkout, snapshot = {"synthetic": "a" * 64}, "b" * 40, "c" * 64
        profile = dict(entry_ticks={"1-5": 1, "6-19": 2, "20-40": 3}, exit_ticks=1, rt_fee=1.20)
        publication = (dict(candidate_commit=checkout, max_units_per_slot=8), {"arm": "test"}, profile,
                       dict(snapshot_sha256=snapshot, deployment_mode="broker_sim"))
        price = lucid_bridge.price_roles
        observed = set()

        def capture(*args, **kwargs):
            result = price(*args, **kwargs)
            self.assertIsInstance(result[2], fleet_sim.TierPricing)
            observed.add((kwargs["eval_mode"], result[3].eval_risk_scale_bps))
            return result

        # Only external provenance, market inputs and the checkout are synthetic.
        with (patch.dict(os.environ, HARNESS_STATE=str(root), HARNESS_DEPLOYMENT_VALIDATION="1"),
              patch.object(data, "STATE_ROOT", root),
              patch.object(studies, "_deployment_inputs", return_value=publication),
              patch.object(studies, "_promotion_evidence", return_value=(pack, design, hashes, {}, checkout)),
              patch.object(studies, "_deployment_checkout", return_value=checkout),
              patch.object(datasets, "verified_exam_hashes", return_value=hashes),
              patch.object(lucid_bridge, "_registered_grids", return_value=dict(primary=grid, secondary=grid)),
              patch.object(lucid_bridge, "price_roles", side_effect=capture)):
            registry.Phase1Registry().init()
            decision = studies.run_deployment_cost_rescore("broker_sim", snapshot)
            self.assertEqual(observed, {("stock", 0), ("same", 5000)})
            self.assertEqual(decision["execution_config"], design["execution_config"])
            trial = json.loads((root / "deployment/trials.jsonl").read_text().splitlines()[1])
            self.assertEqual(trial["params"]["binding"]["design"]["execution_config"], decision["execution_config"])
            design["execution_config"]["eval_risk_scale_bps"] = 4999
            with self.assertRaisesRegex(ValueError, "different evidence"):
                studies.run_deployment_cost_rescore("broker_sim", snapshot)

    def test_callback_cannot_substitute_registered_scale(self):
        grid = _synthetic_exam_grid("fixture", start="2020-01-02", n_days=2)
        for native in (False, True):
            def generate(*args):
                if not native:
                    generate.eval_risk_scale_bps = 7500
                return np.empty((0, 7))

            def modify(*args):
                generate.eval_risk_scale_bps = 7500
                return {}

            generate.eval_risk_scale_bps = 5000
            if native:
                generate.modify_native_events = modify
            with self.subTest(native=native), self.assertRaisesRegex(ValueError, "execution settings"):
                lucid_bridge.build_challenger_tape(grid, np.full(2, 100.), generate, {}, mode="composite",
                                            instrument=lucid_bridge.load_instrument("MNQ"))


class ScoutTests(unittest.TestCase):
    @staticmethod
    def _grids():
        grids = []
        for label in ("unadj", "nt"):
            g = _synthetic_exam_grid(label, "2021-08-02", 115)
            ramp = 16_000 + np.clip(np.arange(925, 980) - 936, 0, 30)
            for bars, offset in ((g.O, 0), (g.C, 0), (g.H, 1), (g.L, -1)):
                bars[:, 925:980] = ramp + offset
            g.V[:, 925:980] = 100
            grids.append(g)
        return grids

    def exercise_funnel(self, pack):
        """Price four real synthetic arms, then inject one excess ruin into two verification cells."""
        from hashlib import sha256

        for subdir in ("reports", "ledger"):
            (pack / subdir).mkdir(parents=True)
        params = {"pass": {"stop": 40}, "miss1": {"stop": 44}, "miss2": {"stop": 45}, "reject": {"stop": 60}}
        source = HOST_STRATEGY.replace('{"a": {"stop": 40}}', repr(params)).replace(
            "930, 1, 1,", '930, 1, -1 if params["stop"] == 60 else 1,') + "\nEVAL_RISK_SCALE_BPS = 7500\n"
        (pack / "strategy.py").write_text(source)
        request = dict(mode="standalone", eval_mode="same", param_grid=params, arms=["pass"],
                       kill_rule="all_dev_gates", settings={"eval_risk_scale_bps": 7500})
        (pack / "reports/FREEZE.json").write_text(json.dumps(request))
        grids = self._grids()
        full = research_lab._screen_dev_train
        ledger = phase1_frontier._ledger
        checked = []
        expected = {"miss1": ("nt", "track2_4tick", 63, 1042), "miss2": ("unadj", "half_edge", 21, 2042)}

        def screen(*args, **kwargs):
            self.assertEqual(data.research_horizon(), data.PASS1_CUTOFF)
            self.assertTrue(all(g.dates[-1] <= "2021-12-31" for g in args[:2]))
            report = full(*args, **kwargs)
            if kwargs.get("full_arms") is not None:
                self.assertEqual(kwargs["full_arms"], {"pass", "miss1", "miss2"})
                for feed in report["feeds"].values():
                    self.assertEqual(set(feed["arms"]["reject"]), {"base"})
                    for block in stats.BLOCKS:
                        self.assertEqual(set(feed["romano_wolf_base"][block]), set(params))
                for arm, (feed, scenario, block, seed) in expected.items():
                    if seed == kwargs["seed"]:
                        cell = report["feeds"][feed]["arms"][arm][scenario][block]
                        cell.update(p_ruin=1 / cell["paths"], cand_ruins=1, ruin_ok=False)
                        checked.append(arm)
            return report

        env = dict(HARNESS_CLAIM_ID="synthetic-scout", HARNESS_CODE_VERSION="f" * 40, HARNESS_PASS1_ONLY="1")
        with (patch.dict(os.environ, **env), patch.object(data, "STATE_ROOT", pack.parent),
              patch.object(research_lab, "_train_grids", return_value=grids),
              patch.object(research_lab, "_verified_inputs", return_value=({"context": {}}, "synthetic")),
              patch.object(research_lab, "_screen_dev_train", screen),
              patch.object(stats, "romano_wolf_max_t", wraps=stats.romano_wolf_max_t) as joint,
              patch.object(fleet_sim, "check_cross_account_hedging", wraps=fleet_sim.check_cross_account_hedging) as guard):
            mod = private_exam.load_strategy_bytes(pack, sha256(source.encode()).hexdigest())
            for change in ({}, {"eval_risk_scale_bps": 8500}):
                with self.assertRaises(ValueError):
                    research_lab._validate_design({**request, "settings": change}, mod)
            scout = research_lab.scout_pass1(*grids, mod.generate_events, params, pack_dir=pack)
            self.assertFalse((pack / "reports/PASS1.json").exists())
            self.assertTrue(scout["pass"]["scout"]["promote_to_full"])
            self.assertFalse(scout["reject"]["scout"]["promote_to_full"])
            self.assertEqual(len(scout["pass"]["scout"]["feeds"]["nt"]["chronological"]["starts"]), 21)
            self.assertTrue(guard.called)
            joint.reset_mock()
            research_lab._screen_request(pack)
            widths = [call.args[0].shape for call in joint.call_args_list]
            self.assertEqual(widths.count((research_lab._B, 4)), 12)
            self.assertGreaterEqual(widths.count((200, 4)), 4)
        self.assertCountEqual(checked, expected)
        self.assertEqual(phase1_frontier.ledger_snapshot(pack)["open"], 0)
        batch = phase1_frontier.batch_evidence(ledger(pack), "synthetic-scout", params, "synthetic", "f" * 40)
        self.assertEqual({a for a, (_, passed) in batch.items() if passed}, {"pass"})
        self.assertIsNone(batch["reject"][0]["full"])
        self.assertEqual(batch["pass"][0]["design"]["execution_config"]["eval_risk_scale_bps"], 7500)
        self.assertEqual(len(batch["pass"][0]["full"]["cells"]), 84)
        report = json.loads((pack / "reports/NEAR_MISS_AUTOPSY.json").read_text())
        self.assertEqual(set(report["arms"]), set(expected))
        for arm, (feed, scenario, block, seed) in expected.items():
            forensic = report["arms"][arm]
            failed, = forensic["failed_cells"]
            self.assertEqual((failed["feed"], failed["scenario"], failed["block"], failed["seed"],
                              failed["cand_ruins"], failed["stock_ruins"]), (feed, scenario, block, seed, 1, 0))
            self.assertEqual((forensic["delay_count"], forensic["base_count"], forensic["historical_count"]), (2, 12, 84))
            self.assertIn("academic_pre2022.db", forensic["paper_query"])
            self.assertTrue(forensic["plateau"])
            self.assertIsNone(forensic["evaluation"]["nt"]["median_room"])
            self.assertGreater(forensic["evaluation"]["nt"]["pass_rate"], 0)
        return batch

    def test_preregistered_joint_scout(self):
        with tempfile.TemporaryDirectory() as td, patch.object(research_lab, "_B", 16):
            self.exercise_funnel(Path(td) / "pack")

    def test_genesis_precedes_callbacks_and_interruptions_close_all_arms(self):
        params = {"a": {"stop": 40}, "b": {"stop": 60}}
        u, n = self._grids()
        for family, prior in ((registry.MNQ_FAMILY, registry.PRIOR_MNQ_TRIALS),
                              ("MnQ-Incumbent", registry.PRIOR_MNQ_TRIALS),
                              ("Incumbent-Native", registry.PRIOR_MNQ_TRIALS), ("independent", {})):
            with (self.subTest(family=family), tempfile.TemporaryDirectory() as td,
                  patch.dict(os.environ, HARNESS_CLAIM_ID="s", HARNESS_CODE_VERSION="f" * 40)):
                pack = Path(td)

                def interrupted(grid, instrument, controls):
                    rows = phase1_frontier._ledger(pack)
                    self.assertEqual(rows[0]["prior_trials"], prior)
                    self.assertEqual([r["hypothesis_id"] for r in rows[1:]], list(params))
                    self.assertEqual({r["status"] for r in rows[1:]}, {"PRE_REGISTERED"})
                    self.assertLessEqual(grid.dates[-1], data.PASS1_CUTOFF[0])
                    self.assertEqual(data.research_horizon(), data.PASS1_CUTOFF)
                    self.assertIsNone(grid.C.base)
                    raise KeyboardInterrupt

                with self.assertRaises(KeyboardInterrupt):
                    research_lab.scout_pass1(u, n, interrupted, params, pack_dir=pack, hypothesis_family=family)
                rows = phase1_frontier._ledger(pack)
                self.assertEqual([r["status"] for r in rows[-2:]], ["FAILED", "FAILED"])
                self.assertEqual(phase1_frontier.ledger_snapshot(pack)["open"], 0)
                with self.assertRaisesRegex(ValueError, "must include every attempted arm"):
                    research_lab.scout_pass1(u, n, interrupted, {"a": params["a"]}, pack_dir=pack,
                                             hypothesis_family=family)
                wrong = registry.MNQ_FAMILY if not prior else "independent"
                with self.assertRaisesRegex(ValueError, "prior trials"):
                    research_lab.scout_pass1(u, n, interrupted, params, pack_dir=pack, hypothesis_family=wrong)
                self.assertEqual(rows, phase1_frontier._ledger(pack))

    def test_claimed_worker_must_use_its_assigned_ledger_and_host_screen(self):
        with patch.dict(os.environ, HARNESS_CLAIM_ID="claim", HARNESS_DEV_TRAIN="1", HARNESS_WORKER_PACK="assigned"):
            for helper in (research_lab.screen_dev_train, research_lab.screen_pass1_chronological,
                           research_lab.verify_candidate_full):
                with self.assertRaisesRegex(PermissionError, "scout_pass1"):
                    helper(None, None, None, {})
            with self.assertRaisesRegex(PermissionError, "assigned"):
                research_lab.scout_pass1(None, None, None, {}, pack_dir="elsewhere")
            with (patch.dict(os.environ, HARNESS_MECHANISM_FAMILY="MNQ-Incumbent"),
                  self.assertRaisesRegex(ValueError, "match its standalone claim")):
                research_lab.scout_pass1(None, None, None, {}, pack_dir=data.ROOT / "packs/assigned",
                                         hypothesis_family="novel")

    def test_opposing_exposure_rejects_only_offending_arm_and_preserves_trial_identity(self):
        with (tempfile.TemporaryDirectory() as td,
              patch.dict(os.environ, HARNESS_CLAIM_ID="opposing", HARNESS_CODE_VERSION="a" * 40)):
            pack = Path(td)
            (pack / "strategy.py").write_text(HOST_STRATEGY)
            strategy = private_exam.load_strategy_bytes(pack, _digest(pack / "strategy.py")).generate_events
            params = {"opposed": {"stop": 40}, "other": {"stop": 44}}
            grids = self._grids()
            with patch.object(fleet_sim, "check_cross_account_hedging",
                              side_effect=[fleet_sim.OpposingExposureError("opposing"), True, True]):
                report = research_lab.scout_pass1(*grids, strategy, params, pack_dir=pack)
            self.assertEqual(report["opposed"]["failure"], "failed_hedging")
            self.assertFalse(report["opposed"]["scout"]["promote_to_full"])
            self.assertTrue(report["other"]["scout"]["promote_to_full"])
            self.assertEqual(report["other"]["scout"]["selection_family"], sorted(params))
            with self.assertRaisesRegex(ValueError, "eval_mode changed"):
                research_lab.scout_pass1(*grids, strategy, params, pack_dir=pack, eval_mode="incumbent_v48")
            strategy.max_fills_per_day = 2
            strategy.fill_sleeves = (1,)
            with self.assertRaisesRegex(ValueError, "execution_config changed"):
                research_lab.scout_pass1(*grids, strategy, params, pack_dir=pack)
            self.assertEqual(phase1_frontier.ledger_snapshot(pack)["open"], 0)

    def test_miss_boundaries_denominators_and_missing_diagnostics(self):
        rows = [
            dict(feed=feed, scenario=name, block=block, seed=seed, paths=2000,
                 cand_ruins=0, stock_ruins=0, delta=750.0)
            for feed in ("unadj", "nt") for block in (21, 63) for seed in (42, 1042, 2042)
            for name in research_lab.MANDATORY_STRESSES
        ]
        for invalid in (rows[1:], [*rows[:-1], rows[0]], [*rows[:-1], dict(rows[-1], scenario="measured_1")],
                        [*rows[:-1], dict(rows[-1], paths=0)]):
            with self.assertRaises(ValueError):
                research_lab.pass1_summary(invalid)
        stressed = [row for row in rows if row["scenario"] != "base"]
        for count in range(14):
            if count:
                stressed[count - 1]["cand_ruins"] = 1
            result = research_lab.pass1_summary(rows)
            self.assertEqual(result["excess_cells"], count)
            self.assertIs(result["near_miss"], 1 <= count <= 12)
        stressed[0]["stock_ruins"] = 1
        for change in (dict(cand_ruins=1), dict(delta=749.9)):
            with patch.dict(rows[0], change):
                self.assertFalse(research_lab.pass1_summary(rows)["near_miss"])
        summary = research_lab._evaluation_summary(dict(
            fresh_stop_rooms=[299, 300, 500], failure_streaks=[2], eval_passes=2, eval_fails=2))
        self.assertAlmostEqual(summary["room_below_300_rate"], 1/3)
        self.assertEqual((summary["median_room"], summary["failure_streaks"], summary["pass_rate"]), (300, [2], 0.5))
        self.assertIsNone(research_lab._evaluation_summary(None))

    def test_earlier_nq_decisions_hide_inferred_close(self):
        nq = _synthetic_exam_grid("nq_pre2019", "2018-01-03", 8)
        nq.session_end[:] = 960
        nq.is_shortened[:] = True

        def strategy(g, inst, params):
            self.assertFalse(g.is_shortened.any())
            self.assertTrue((g.session_end == data.LAST_M).all())
            return np.array([[0, 930, 1, 1, 4, 8, 1315], [1, 980, 1, 1, 4, 8, 1315]])

        with (context.development_only(pass1_only=True),
              patch.object(research_lab, "one_micro_report", wraps=research_lab.one_micro_report) as micro):
            result = research_lab._nq_durability(nq, strategy, {})
        self.assertEqual(result["trades"], 1)
        self.assertEqual(micro.call_args.kwargs["rescaled_yard_pts"], 195)
        self.assertEqual(micro.call_args.kwargs["start_date"], "2011-01-01")
        self.assertEqual(micro.call_args.args[1][:, 6].tolist(), [960])


class PromptTests(unittest.TestCase):
    def test_pass1_custom_prompt_sources(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        ws = root / "checkout"
        scripts = ws / "scripts"
        scripts.mkdir(parents=True)
        launcher = shutil.copy2(data.ROOT / "scripts/run_phase1_worker.sh", scripts)
        cmd = [launcher, "--slot", "1", "--pack", "fresh", "--pass1-only", "--dry-run",
               "--mechanism", "fixture", "--params-json", '{"inputs":["close"],"components":["fixture"]}']

        def launch(path):
            return subprocess.run([*cmd, "--prompt-file", path], cwd=ws, text=True, capture_output=True, timeout=2)

        (root / "alias.md").symlink_to(ws / "README.md")
        for name in ("README.md", "../alias.md", "../research-harness/README.md", "packs/DEV_TRAIN_PRIORS.md",
                     "packs/mnq_fast50k/HANDOFF_TO_LIVE_OPS.md", "packs/older/RESULT.md",
                     "study_report.md", "V1_DECISION_REPORT.md", "DEV_ADMISSION_RECEIPT.sha256",
                     "DEV_REJECTED.json.bak", "REGISTRATION.md", "REGISTRATION.sha256",
                     "FREEZE_TRANSITION.json", "inputs/execution_physics.v2.json",
                     "deployment/replay.md", "private_exam/results.json", "registry/phase1_frontier.jsonl",
                     "packs/legacy/ledger/trials.jsonl", "studies/old/reports/nested/metrics.json",
                     "archive/post2023.json", "tests/fixtures/exam.json"):
            with self.subTest(path=name):
                path = ws / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("restricted")
                proc = launch(name)
                self.assertEqual(proc.returncode, 48, proc.stderr)
                self.assertIn("validation and private registry", proc.stderr)
        self.assertFalse((ws / "packs/fresh").exists())
        for path in (root / "custom prompt.md", ws / "PLAYBOOK.md", ws / "packs/DEV_TRAIN_PASS1_PRIORS.md"):
            path.write_text("discovery instructions")
            proc = launch(path)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("DRY_RUN STAGE1", proc.stdout)


def exercise_worker_cache(test, ws, env):
    """Probe the real parallel kernel in separate, resource-capped worker processes."""
    probe = """
import json, os, resource, time
import numpy as np
from harness import fleet_sim as sim
start = time.monotonic()
rows = sim.simulate_fleet_batch(
    np.zeros((4, 6), np.int64), np.array([400.]), np.array([0, 1]),
    np.array([[0., 944, 2, 1, 200, 400, 1365]]), np.array([[50., 946, 50.5, 2., 10000., 10050.5]]),
    None, sim.FleetPolicy(start_funded=True))
elapsed = time.monotonic() - start
cache = sim._fleet_batch.stats
assert rows.shape == (4, 23)
print(json.dumps([os.environ["NUMBA_CACHE_DIR"], sum(cache.cache_hits.values()),
                  sum(cache.cache_misses.values()), rows.tobytes().hex(), elapsed,
                  resource.getrusage(resource.RUSAGE_SELF).ru_maxrss]))
"""

    def run(name):
        cmd = [ws / "scripts/sandbox.sh", "--mode=agent", "--worker-pack", name, "--", "python3", "-B", "-c", probe]
        proc = subprocess.run(cmd, cwd=ws, env=env, capture_output=True, text=True, timeout=180)
        test.assertEqual(proc.returncode, 0, proc.stderr)
        path, hits, misses, output, wall, memory = json.loads(proc.stdout)
        test.assertLess(memory, 8 * 1024**2)  # Linux reports peak resident memory in KiB.
        test.assertEqual(Path(path).parent, Path(env["HARNESS_STATE"]) / ".build/workers" / name / "numba")
        return Path(path), (hits, misses), output, wall

    def check_sweep_cache(key):
        cmd = [ws / "scripts/sandbox.sh", "--mode=sweep", "--allow-high-load", "--", "printenv", "NUMBA_CACHE_DIR"]
        proc = subprocess.run(cmd, cwd=ws, env=env, capture_output=True, text=True, timeout=60)
        test.assertEqual(proc.returncode, 0, proc.stderr)
        path = Path(proc.stdout.strip())
        test.assertEqual(path, Path(env["HARNESS_STATE"]) / ".cache/numba" / key)
        test.assertTrue(path.is_dir())

    cold = run("cache_one")
    warm = run("cache_one")
    other = run("cache_two")
    check_sweep_cache(cold[0].name)
    dependency = ws / "src/harness/sim_core.py"
    source = dependency.read_bytes()
    try:
        dependency.write_bytes(source + b"\n# synthetic dependency revision\n")
        changed = run("cache_one")
        check_sweep_cache(changed[0].name)
    finally:
        dependency.write_bytes(source)
    firm = ws / "configs/firms/lucidpro_50k_dll_off.json"
    source = firm.read_bytes()
    try:
        firm.write_bytes(source + b"\n")
        revised_firm = run("cache_one")
    finally:
        firm.write_bytes(source)
    test.assertNotEqual(revised_firm[0].name, cold[0].name)
    test.assertEqual(warm[0], cold[0])
    test.assertEqual(warm[1], (1, 0))
    test.assertLess(warm[3], cold[3])
    test.assertEqual(other[0].name, cold[0].name)
    test.assertNotEqual(other[0], cold[0])
    test.assertNotEqual(changed[0].name, cold[0].name)
    for run_result in (cold, other, changed, revised_firm):
        test.assertEqual(run_result[1], (0, 1))
        test.assertEqual(run_result[2], warm[2])


def exercise_launcher(test, root, ws, state, env, previous):
    """Make real host-side admissions and refusals against an isolated copy of the staged fixtures."""
    external = root / "publication"
    active = root / "alternate"
    shutil.copytree(state, active)
    meminfo = root / "meminfo"
    meminfo.write_text("MemAvailable: 10485760 kB\n")
    empty = root / "empty_claude"
    empty.mkdir()
    env = dict(env, HARNESS_STATE=str(active), HARNESS_MEMINFO_PATH=str(meminfo),
               HARNESS_MIN_DISK_FREE_GIB="1", CLAUDE_HOME=str(empty), OPENBLAS_NUM_THREADS="1",
               NUMBA_NUM_THREADS="4", ATS_TELEMETRY_ENV=str(root / "unused"),
               ATS_DEPLOYMENT_DIR=str(external / "deployment"))
    env.pop("HARNESS_AGENT_MIN_MEM_GIB", None)
    scripts = ws / "scripts"
    launcher, sandbox = scripts / "run_phase1_worker.sh", scripts / "sandbox.sh"
    runner = scripts / "claude"
    cards = [str(base / "registry/private_exam" / f"RESEARCH_YIELD_SCORECARD.{ext}")
             for base in (active, state / "synthetic_default", ws, external) for ext in ("json", "md")]
    for path in map(Path, cards):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("synthetic private scorecard")
    cards.extend(str(previous / "registry/private_exam" / f"RESEARCH_YIELD_SCORECARD.{ext}") for ext in ("json", "md"))
    masked = f"from pathlib import Path\nassert not any(Path(p).exists() for p in {cards!r})\n"
    runner.write_text("#!/usr/bin/env python3\nfrom pathlib import Path\nimport os, sys\n"
                      "Path('reports/runner_call').touch()\n" + masked +
                      "assert not os.environ['HARNESS_CODE_VERSION'] and not os.environ['HARNESS_REVISION']\n"
                      "assert 'synthetic private scorecard' not in sys.stdin.read()\n"
                      "if Path.cwd().name == 'timed_out': sys.exit(124)\nprint('worker_ok')\n")
    runner.chmod(0o700)

    for mode, options in (("quick", []), ("build", []), ("sweep", []), ("sweep", ["--private-exam"])):
        check = masked
        if options:
            check = ("from pathlib import Path\n"
                     f"assert all(Path(p).read_text() == 'synthetic private scorecard' for p in {cards[:2]!r})\n"
                     f"assert not any(Path(p).exists() for p in {cards[2:]!r})\n")
        cmd = [sandbox, f"--mode={mode}", "--allow-high-load", *options, "--", "python3", "-B", "-c", check]
        proc = subprocess.run(cmd, cwd=ws, env=env, text=True, capture_output=True, timeout=60)
        test.assertEqual(proc.returncode, 0, proc.stderr)

    def attempts(rows):
        return [r for r in rows if r["event"] == "ATTEMPT"]

    def launch(name, *extra, error=None, unscored=True, **settings):
        before = attempts(phase1_frontier._frontier()._rows())
        cmd = [launcher, "--phase", "phase1", "--slot", "1", "--dev-train", "--pass1-only",
               "--runner", "claude", "--concurrency", "2", "--pack", name,
               "--pipeline-version=v3_recursive", "--idea-source", "component_synthesis",
               "--mechanism-family", "launch", "--mechanism", name, "--component", "noise_band_events",
               "--params-json", json.dumps({"inputs": ["close"], "components": [name]}), *extra]
        if unscored:
            cmd.append("--unscored")
        start = time.monotonic()
        proc = subprocess.run(cmd, cwd=ws, env=dict(env, **settings), text=True, capture_output=True, timeout=60)
        elapsed = time.monotonic() - start
        if error:
            test.assertNotEqual(proc.returncode, 0)
            test.assertIn(error, proc.stderr)
            test.assertLess(elapsed, 2., (name, proc.stderr))
            test.assertFalse((ws / "packs" / name / "reports/runner_call").exists())
        else:
            test.assertEqual(proc.returncode, 124 if name == "timed_out" else 0, proc.stderr)
            test.assertTrue((ws / "packs" / name / "reports/runner_call").exists())
        rows = attempts(phase1_frontier._frontier()._rows())
        test.assertEqual(len(rows), len(before) + 1)
        last = rows[-1]
        test.assertEqual((last["dispatch_pack"], last["exit_code"]), (name, proc.returncode))
        test.assertEqual(last["unscored"], unscored)
        test.assertGreater(last["wall_seconds"], 0.)
        test.assertLessEqual(last["wall_seconds"], elapsed)
        return last

    with patch.dict(os.environ, HARNESS_STATE=str(active)):
        meminfo.write_text("MemAvailable: 7340032 kB\n")
        launch("default_mem", error="< 8.00 GiB")
        meminfo.write_text("MemAvailable: 10485760 kB\n")
        launch("env_mem", error="< 12.00 GiB", HARNESS_AGENT_MIN_MEM_GIB="12")
        launch("disk", error="BLOCKED_DISK_HEADROOM", HARNESS_MIN_DISK_FREE_GIB="999999")
        missing = launch("missing", "--component", "missing", unscored=False, error="Unknown Pass-1 component")
        test.assertEqual(missing["failure_code"], "blocked_missing_spec")
        for name, flag, value, error in (
            ("no_spec", "--params-json", "{}", "requires --mechanism"),
            ("bad_idea", "--idea-source", "invalid", "Invalid idea source"),
            ("private_prompt", "--prompt-file", cards[0], "private registry files"),
        ):
            test.assertEqual(launch(name, flag, value, error=error)["failure_code"], "blocked_missing_spec")
        for parent in ("dev_train_pass1", "context/dev_train_pass1"):
            manifest = active / "data" / parent / "MANIFEST.sha256"
            previous = manifest.read_bytes()
            try:
                manifest.write_bytes(b"0" * 64 + previous[64:])
                launch("bad_manifest", error="SHA-256 mismatch")
            finally:
                manifest.write_bytes(previous)
        required, = [r for r in phase1_frontier._frontier()._rows() if r["event"] == "FORCED_MUTATION_REQUIRED"]
        test.assertEqual(required["cause"], "blocked_infra")
        launch("unresolved", error="FORCED_MUTATION_REQUIRED")
        phase1_frontier.dispose_mutation(required["entry_hash"], "preflight_guard", "fixture manifest audit")
        ok = launch("resumed", "--token-count", "120", "--min-mem-gib=10", HARNESS_AGENT_MIN_MEM_GIB="12",
                    HARNESS_CODE_VERSION="unverified\nnot-a-mount")
        test.assertEqual((ok["token_count"], ok["mechanism_family"], ok["idea_source"]),
                         (120, "launch", "component_synthesis"))
        duplicate = launch("duplicate", "--design-id", ok["design_id"], error="already claimed")
        test.assertEqual(duplicate["failure_code"], "duplicate_claim")
        test.assertEqual(launch("timed_out")["failure_code"], "timeout_wallclock")
        launch("validation_prompt", "--prompt-file", str(ws / "packs/DEV_TRAIN_PRIORS.md"),
               error="validation and private registry")
    exercise_worker_cache(test, ws, env)


@unittest.skipUnless(os.environ.get("PHASE1_HOST_TEST") == "1", "Requires the Linux sandbox host")
class HostFlow(unittest.TestCase):
    def test_recursive_pipeline(self):
        from test_papers import stage_synthetic_papers
        from test_phase1_orchestration import HostFlow as Fixtures
        from test_private_exam import NATIVE_STRATEGY, make_synthetic_feeds

        fixture = Fixtures()
        root = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="recursive_", dir=data.ROOT)))
        ws, state = root / "checkout", root / "state"
        self.enterContext(patch.dict(os.environ, HARNESS_STATE=str(state), XDG_STATE_HOME=str(root / "xdg")))
        self.enterContext(patch.object(data, "STATE_ROOT", state))
        u, n = make_synthetic_feeds(state / "data", native=True)
        fixture._stage_quotes(state / "data")
        fixture._prepare_checkout(ws, state)
        for name in ("PLAYBOOK.md", "packs/DEV_TRAIN_PASS1_PRIORS.md", "packs/DEV_TRAIN_PRIORS.md"):
            shutil.copy2(data.ROOT / name, ws / name)
        data.extract_mnq_dev_train(u, n, state / "data/dev_train")
        daily = state / "data/dev_train/context/daily_context.parquet"
        daily.parent.mkdir()
        dates = data.load_unadj_train().dates
        pd.DataFrame(dict(date=dates, synthetic=range(len(dates)))).to_parquet(daily)
        data._write_manifest_entry(daily.parent / "MANIFEST.sha256", daily.name, _digest(daily))
        data.extract_mnq_pass1()
        context.extract_pass1_context()
        stage_synthetic_papers(root / "library", state / "inputs")
        seed_synthetic(root / "past")
        registry.Phase1Registry().init()
        scripts = ws / "scripts"
        sandbox = scripts / "sandbox.sh"
        sandbox.write_text(sandbox.read_text().replace(f'DEFAULT_STATE="{data._DEFAULT_STATE}"',
                                                      f'DEFAULT_STATE="{state}/synthetic_default"'))
        revision = subprocess.check_output(["git", "-C", data.ROOT, "log", "-1", "--format=%H",
                                            "--", "src", "configs", "scripts"], text=True).strip()
        git = root / "git"
        git.write_text(f'#!/bin/sh\ncase "$3" in log|rev-parse) echo {revision};; status) ;; *) exit 2;; esac\n')
        git.chmod(0o700)
        env = dict(os.environ, PATH=f"{root}:{scripts}:{os.environ['PATH']}", PYTHONPATH=str(ws / "src"),
                   HARNESS_AGENT_CONCURRENCY="2", ATS_TELEMETRY_ENV=str(root / "unused"),
                   OPENBLAS_NUM_THREADS="1", NUMBA_NUM_THREADS="4", CLAUDE_HOME=str(root / "empty_claude"))
        # This prior custom root remains visible through the read-only root mount even in worker modes.
        previous = Path(self.enterContext(tempfile.TemporaryDirectory(dir="/var/tmp")))
        with patch.dict(os.environ, HARNESS_STATE=str(previous)):
            phase1_frontier.yield_scorecard()
        exercise_launcher(self, root, ws, state, env, previous)

        def run(*cmd):
            proc = subprocess.run(cmd, cwd=ws, env=env, text=True, capture_output=True, timeout=1200)
            self.assertEqual(proc.returncode, 0, (proc.stdout, proc.stderr))
            return proc.stdout

        run(sys.executable, "-B", "-m", "harness.phase1_frontier", "scorecard")
        strategy = NATIVE_STRATEGY + f'''
EVAL_RISK_SCALE_BPS = 9000
from pathlib import Path
import os
from harness import data
if os.environ.get('HARNESS_PRIVATE_EXAM') != '1':
    for root in (data.ROOT, data.STATE_ROOT, data.STATE_ROOT / "synthetic_default", Path({str(previous)!r})):
        for ext in ("json", "md"):
            assert not (root / "registry/private_exam" / ("RESEARCH_YIELD_SCORECARD." + ext)).exists()
'''
        pack = ws / "packs/scaled"
        runner = scripts / "claude"
        runner.write_text(f"""#!/usr/bin/env python3
import hashlib, json, os, sys
from pathlib import Path
from harness import data, private_exam, research_lab
assert 'Pass 1' in sys.stdin.read()
assert not (data.ROOT / '.git').exists()
assert os.environ['HARNESS_CODE_VERSION'] == os.environ['HARNESS_REVISION']
assert os.environ['HARNESS_MECHANISM_FAMILY'] == 'scaled'
Path('strategy.py').write_text({strategy!r})
mod = private_exam.load_strategy_bytes(Path.cwd(), hashlib.sha256(Path('strategy.py').read_bytes()).hexdigest())
scout = research_lab.scout_pass1(data.load_unadj_train(), data.load_nt_backadj_train(), mod.generate_events,
                                 mod.PARAM_GRID, pack_dir=Path.cwd(), mode=mod.MODE, eval_mode=mod.EVAL_MODE,
                                 hypothesis_family='Incumbent-Native')
assert scout['native']['scout']['promote_to_full']
request = dict(mode=mod.MODE, eval_mode=mod.EVAL_MODE, param_grid=mod.PARAM_GRID, arms=['native'],
               kill_rule='all_dev_gates', settings=dict(eval_risk_scale_bps=9000))
Path('reports/FREEZE.json').write_text(json.dumps(request))
print('ready')
""")
        runner.chmod(0o700)
        launch = [scripts / "run_phase1_worker.sh", "--slot", "2", "--dev-train", "--pack", pack.name,
                  "--concurrency", "2"]
        run(*launch, "--pass1-only", "--runner", "claude", "--mechanism", "scaled",
            "--params-json", '{"inputs":["close"],"components":["range"]}', "--idea-source", "academic_paper")
        transition = json.loads((pack / "FREEZE_TRANSITION.json").read_bytes())
        self.assertEqual(phase1_frontier._ledger(pack)[1]["git_sha"], revision)
        self.assertEqual(transition["revision"], revision)
        self.assertEqual(transition["settings"]["eval_risk_scale_bps"], 9000)
        run(*launch, "--validate-frozen")
        receipt = json.loads((pack / "DEV_ADMISSION_RECEIPT.json").read_bytes())
        self.assertEqual(receipt["execution_config"]["eval_risk_scale_bps"], 9000)
        self.assertEqual(receipt["pass1"]["native"]["full"]["base_ruins"], 0)
        write_registration(pack)
        pins = _pins(pack)
        grade = f"""
from harness import private_exam as exam
pins = {pins!r}
batch = exam.freeze_exam_batch({{'scaled': pins['registration_sha256']}})
result = exam.run_private_exam('packs/scaled', **pins)
assert result['execution_config']['eval_risk_scale_bps'] == 9000
assert exam.grade_exam_batch(batch)['passing']
"""
        run(sandbox, "--mode=sweep", "--private-exam", "--allow-high-load", "--", "python3", "-B", "-c", grade)
        design = json.loads(run("python3", "-B", "-c", f"""
from harness import lucid_bridge
import json
payload = lucid_bridge.build_phase1_reservation_payload(
    {receipt['param_grid']!r}, ['native'], pack_dir='packs/scaled', mechanism_key='scaled',
    delta_min=500., max_ruin_prob=0.0002, max_outlay=5000., outlay_budget=2500., **{pins!r})
print(json.dumps(payload))
"""))
        run(scripts / "run_phase1_worker.sh", "--slot", "2", "--pack", pack.name, "--study-script", "registered",
            "--mechanism", "scaled", "--params-json", json.dumps(design), "--max-ruin", "0.0002")
        registered = phase1_frontier._ledger(pack)[-2]["params"]["design"]
        self.assertEqual(registered["execution_config"], receipt["execution_config"])
        self.assertIn("eval_risk_scale_bps=9000", (pack / "reports/study_report.md").read_text())
        self.assertEqual(phase1_frontier.ledger_snapshot(pack)["open"], 0)
        card = phase1_frontier.yield_scorecard()
        self.assertEqual(card["totals"]["finalized_unique_passes"], 1)
        self.assertEqual(card["totals"]["measured_wall_coverage"], 1)
        self.assertEqual(card["designs"][0]["design_id"], transition["design_id"])
        self.assertEqual(phase1_frontier.recommend_allocation(1), ["scaled"])
        with self.assertRaisesRegex(ValueError, "Incompatible"):
            phase1_frontier.check_rollback(ws / "packs", {"modify_native_events", "fill_sleeves", "max_fills_per_day"})
        phase1_frontier.check_rollback(ws / "packs", receipt["execution_config"])

        # Keep diagnostic failures separate from the admitted pack and charge the entire selection family.
        ScoutTests().exercise_funnel(root / "autopsy")
        from test_pass1_components import Causality, Masks

        ScoutTests("test_genesis_precedes_callbacks_and_interruptions_close_all_arms").debug()
        Masks("test_930_invariance_and_mask_prefixes").debug()
        Causality("test_pre2019_inferred_shortening_never_changes_events").debug()
        for case in (AccountingTests, SplitScaleTests):
            for method in unittest.defaultTestLoader.getTestCaseNames(case):
                case(method).debug()
