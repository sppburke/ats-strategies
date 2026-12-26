"""Development sensitivity evidence on synthetic, append-only trial ledgers."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest

from harness import datasets, phase1_frontier, registry, stats
from test_stats import evidence


def plateau_receipt(pack, arm, params, *, strategy_sha256, execution_config,
                    mode="composite", eval_mode="same", revision="f" * 40, alter=None):
    """A discovery trial and its single validation. No market data or exam access."""
    settings = dict(strategy_sha256=strategy_sha256, mode=mode, eval_mode=eval_mode,
                    execution_config=execution_config)
    inputs = {"bars": dict(zip(datasets.PASS1_BARS, ("a" * 64, "b" * 64))), "context": {}}
    dataset_id = registry.params_digest([inputs["bars"], inputs["context"]])
    metrics = {
        "design": stats.dev_plateau_design(arm, params, **settings), "inputs": inputs,
        "neighbors": [
            {"perturbation": name, "params": neighbor, "feeds": {
                feed: dict(window=["2020-01-01", "2021-12-31"], stock=1.0, no_trade=2.0)
                for feed in ("unadj", "nt")
            }} for name, neighbor in stats.dev_plateau_neighbors(params).items()
        ],
    }
    if alter:
        alter(metrics)
    ledger = stats.TrialLedger(pack / "ledger/trials.jsonl")
    ledger.seed_prior_trials(registry.PRIOR_MNQ_TRIALS)
    trial = ledger.preregister("synthetic", arm, params, dataset_id, revision)
    terminal = ledger.complete(trial, metrics, "PASS")
    validation = ledger.preregister("synthetic", arm, params, "validation", revision)
    ledger.complete(validation, {"evidence_sha256": "c" * 64}, "PASS")
    return {
        **settings, "pack": pack.name, "claim_id": "synthetic", "code_version": revision,
        "arms": [arm], "param_grid": {arm: params}, "tested_param_grid": {arm: params},
        "pass1_data": dataset_id, "pass1": {arm: metrics}, "trial_head": terminal["entry_hash"],
        "ledger": phase1_frontier.ledger_snapshot(pack),
        "solvency_all_ok": True, "zero_cross_account_hedging": True,
        "plateau_evidence": {
            **metrics["design"], "inputs": inputs, "neighbors": metrics["neighbors"],
            "trial_id": trial, "entry_hash": terminal["entry_hash"],
        },
    }


class PlateauTests(unittest.TestCase):
    def fixture(self, alter=None, *, params=None):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        pack = Path(folder.name)
        receipt = plateau_receipt(
            pack, "one", {"stop": 30, "ratio": -2.0} if params is None else params,
            strategy_sha256="e" * 64, eval_mode="challenger_eval_only",
            execution_config=dict(modify_native_events=True, max_fills_per_day=1, fill_sleeves=[2]),
            alter=alter,
        )
        return pack, receipt

    def test_completed_trial_and_all_single_axis_neighbors(self):
        pack, receipt = self.fixture()
        neighbors = receipt["plateau_evidence"]["neighbors"]
        self.assertEqual([n["params"] for n in neighbors], [
            {"stop": 30, "ratio": -2.3}, {"stop": 30, "ratio": -1.7},
            {"stop": 26, "ratio": -2.0}, {"stop": 34, "ratio": -2.0},
        ])
        self.assertTrue(stats.verify_dev_plateau_evidence(pack, receipt))
        ledger = stats.TrialLedger(pack / "ledger/trials.jsonl")
        self.assertEqual(ledger.verify_chain(), receipt["ledger"]["head"])
        later = ledger.preregister("registered", "one", {"stop": 30}, "exam", "f" * 40)
        ledger.complete(later, {}, "FAIL")
        self.assertTrue(stats.verify_dev_plateau_evidence(pack, receipt))
        self.assertEqual(phase1_frontier.ledger_snapshot(pack)["open"], 0)
        self.assertEqual(stats.dev_plateau_neighbors({"ticks": 1}),
                         {"ticks:-15%": {"ticks": 0}, "ticks:+15%": {"ticks": 2}})
        for value in (0.0, float("inf"), True):
            with self.assertRaises(ValueError):
                stats.dev_plateau_neighbors({"value": value})

    def test_invalid_completed_trials_even_when_receipt_matches(self):
        changes = {
            "missing neighbor": lambda m: m["neighbors"].pop(),
            "duplicate": lambda m: m["neighbors"].__setitem__(1, m["neighbors"][0]),
            "second axis": lambda m: m["neighbors"][0]["params"].update(stop=31),
            "missing feed": lambda m: m["neighbors"][0]["feeds"].pop("nt"),
            "mixed windows": lambda m: m["neighbors"][1]["feeds"]["nt"].update(
                window=["2020-01-01", "2023-12-31"]),
            "missing control": lambda m: m["neighbors"][0]["feeds"]["unadj"].pop("no_trade"),
            "untested": lambda m: m["neighbors"][0]["feeds"]["nt"].update(no_trade=float("nan")),
            "infinite": lambda m: m["neighbors"][1]["feeds"]["unadj"].update(stock=float("inf")),
            "loss against stock": lambda m: m["neighbors"][2]["feeds"]["nt"].update(stock=-0.01),
            "loss against no trade": lambda m: m["neighbors"][3]["feeds"]["unadj"].update(no_trade=-0.01),
            "omitted axis": lambda m: m["design"].update(axes=["stop"]),
            "wrong rounding": lambda m: m["design"].update(rounding={"int": "floor"}),
            "wrong role": lambda m: m["design"].update(eval_mode="same"),
            "changed feed": lambda m: m["inputs"]["bars"].update({datasets.PASS1_BARS[0]: "f" * 64}),
        }
        for name, change in changes.items():
            with self.subTest(name=name):
                pack, receipt = self.fixture(change)
                with self.assertRaises(ValueError):
                    stats.verify_dev_plateau_evidence(pack, receipt)
        with self.assertRaises(ValueError):
            stats.verify_dev_plateau_evidence(*self.fixture(params={}))

    def test_no_substitution_of_receipt_trial_feed_or_execution(self):
        pack, receipt = self.fixture()
        for field, new in (
            ("trial_id", "different"), ("entry_hash", "a" * 64), ("strategy_sha256", "b" * 64),
            ("center", {"stop": 30}), ("arm", "different"), ("window", ["2019-01-01", "2021-12-31"]),
            ("execution_config", {"modify_native_events": False}), ("neighbors", []),
        ):
            with self.subTest(field=field), self.assertRaises(ValueError):
                altered = deepcopy(receipt)
                altered["plateau_evidence"][field] = new
                stats.verify_dev_plateau_evidence(pack, altered)
        for field, new in (
            ("code_version", "a" * 40), ("pass1_data", "different"), ("claim_id", "different"),
            ("plateau_evidence", {}), ("trial_head", "d" * 64), ("zero_cross_account_hedging", False),
            ("param_grid", {"one": {"stop": 30}, "two": {"stop": 31}}),
        ):
            with self.subTest(field=field), self.assertRaises(ValueError):
                stats.verify_dev_plateau_evidence(pack, receipt | {field: new})
        path = pack / "ledger/trials.jsonl"
        path.write_bytes(path.read_bytes().replace(b'"COMPLETED"', b'"FAILED"', 1))
        with self.assertRaisesRegex(ValueError, "chain"):
            stats.verify_dev_plateau_evidence(pack, receipt)

    def test_adjacent_grid_and_statistical_and_safety_gates_still_apply(self):
        self.assertTrue(stats.adjacent_grid_check([1, 2, 0], (1,)))
        self.assertFalse(stats.adjacent_grid_check([1, 2, -1], (1,)))
        self.assertFalse(stats.adjacent_grid_check([1], (0,)))
        pack, receipt = self.fixture(lambda m: m["neighbors"][0]["feeds"]["nt"].update(stock=0, no_trade=0))
        decision = evidence()
        decision["neighbors_ok"] = stats.verify_dev_plateau_evidence(pack, receipt)
        self.assertEqual(stats.evaluate_verdict(**decision)[0], stats.CHANGE)
        decision["unadj_dev"][stats.ERAS[1]][63]["adj_lower"] = 0
        self.assertEqual(stats.evaluate_verdict(**decision)[0], stats.INSUFFICIENT)
        decision["risk"][stats.ERAS[0]]["cand"]["p_ruin"] = 0.1
        self.assertEqual(stats.evaluate_verdict(**decision)[0], stats.KEEP)
