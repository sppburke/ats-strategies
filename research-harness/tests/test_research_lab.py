"""Unit tests for the shared development-slice research workbench (`harness.research_lab`)."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from harness import context, data, datasets, fleet_sim, instruments, lucid_bridge, research_lab, registry, stats
from test_tbbo import use_synthetic_archive


def _synthetic_grid(start: str, n_days: int, *, drift_pts: float = 12.0, dataset_id: str = "syn_lab") -> data.BarGrid:
    rng = np.random.default_rng(7)
    d0 = np.datetime64(start, "D")
    all_days = []
    cur = d0
    while len(all_days) < n_days:
        if (int(cur.astype(np.int64)) + 3) % 7 < 5:
            all_days.append(cur)
        cur = cur + np.timedelta64(1, "D")
    days = np.asarray(all_days, dtype="datetime64[D]").astype(np.int64)
    dates = [str(d) for d in all_days]
    nd = len(days)
    O = np.full((nd, data.LAST_M + 1), np.nan, dtype=np.float64)
    H = np.full_like(O, np.nan)
    L = np.full_like(O, np.nan)
    C = np.full_like(O, np.nan)
    V = np.full_like(O, np.nan)
    px = 12000.0
    for d in range(nd):
        px = round(max(4000.0, px + float(rng.normal(0.0, 20.0))) / 0.25) * 0.25
        for m in range(60, 1365):
            o = px
            step = (drift_pts / 30.0) if 930 <= m <= 975 else float(rng.normal(0.0, 1.5))
            c = round((o + step) / 0.25) * 0.25
            O[d, m] = o
            C[d, m] = c
            H[d, m] = max(o, c) + 2.0
            L[d, m] = min(o, c) - 2.0
            V[d, m] = 100.0
            px = c
    return data.BarGrid(
        days=days,
        dates=dates,
        O=O, H=H, L=L, C=C, V=V,
        ref=np.full(nd, 931, dtype=np.int64),
        session_end=np.full(nd, 1365, dtype=np.int64),
        is_shortened=np.zeros(nd, dtype=bool),
        dataset_id=dataset_id,
    )


def _morning_long(grid: data.BarGrid, _inst: instruments.InstrumentSpec, params: dict) -> np.ndarray:
    stop_t = int(params.get("stop_ticks", 40))
    targ_t = int(params.get("target_ticks", 80))
    rows = []
    for d in range(len(grid.dates)):
        if np.isfinite(grid.C[d, 930]) and grid.C[d, 930] > 0:
            rows.append((d, 930, 1, 1, stop_t, targ_t, 975))
    return np.asarray(rows, dtype=np.int64).reshape(-1, 7)


def _vbreak2_grid():
    # Ten warm-up sessions, then one 1110 long per day with a loss on the first scored day.
    g = _synthetic_grid("2019-12-18", 110)
    for bars, value in ((g.O, 16000), (g.H, 16001), (g.L, 15999), (g.C, 16000)):
        bars[:, 1:1366] = value
        bars[:, 1108:1115] += 60
    g.V[:, 1:1366] = 100
    g.H[:, 1113] += 16
    g.H[10, 1113] -= 16
    g.L[10, 1113] -= 10
    return g


def _vbreak2_modifier(*, additions=()):
    def generate_events(grid, instrument, params):
        return np.array([(d, m, 1, 1, 40, 80, m + 5) for d in range(len(grid.days)) for m in additions
                         if np.isfinite(grid.C[d, m])], dtype=np.int64).reshape(-1, 7)

    def modify_native_events(grid, A, eo_inc, E_inc, params):
        return {tuple(r[:4]): dict(stop_ticks=40, target_ticks=params["target"], risk_scale_bps=5000)
                for r in E_inc if r[2] == research_lab.signals.VBREAK2}

    generate_events.modify_native_events = modify_native_events
    return generate_events


class ResearchLabTests(unittest.TestCase):
    def test_exposure_in_one_base_block_excludes_only_its_unavailable_series(self):
        from test_recursive_pipeline import ScoutTests

        params = {"opposed": {"stop_ticks": 40}, "other": {"stop_ticks": 44}}
        opposing = set()
        simulate = lucid_bridge._simulate_fleet_matrix

        def reject_first_block(years, A, eo, events, *tables):
            if not opposing and len(events) and events[0, 2] == 1 and events[0, 4] == 40:
                raise fleet_sim.OpposingExposureError("opposing")
            return simulate(years, A, eo, events, *tables)

        with patch.object(lucid_bridge, "_simulate_fleet_matrix", reject_first_block):
            report = research_lab._screen_dev_train(*ScoutTests._grids(), _morning_long, params, B=16,
                                                    pass1_only=True, opposing=opposing)
        self.assertEqual(opposing, {"opposed"})
        for label, feed in report["feeds"].items():
            for block in stats.BLOCKS:
                expected = {"other"} if (label, block) == ("unadj", 21) else set(params)
                self.assertEqual(set(feed["romano_wolf_base"][block]), expected)

    def test_exposure_veto_keeps_paired_scout_and_full_selection_families(self):
        from test_recursive_pipeline import ScoutTests

        params = {"list": {"stop_ticks": 40}, "stress": {"stop_ticks": 44}, "pass": {"stop_ticks": 45}}
        price = lucid_bridge.price_roles

        def price_roles(grid, A, stock, tape, scenario, policy, **kwargs):
            if stock is None:
                stop = tape[1][0, 4]
                if ((stop == 40 and scenario is lucid_bridge.SCENARIOS["list_223"])
                        or (stop == 44 and scenario is lucid_bridge.SCENARIOS["half_edge"])):
                    raise fleet_sim.OpposingExposureError("opposing")
            return price(grid, A, stock, tape, scenario, policy, **kwargs)

        with (patch.object(research_lab, "_B", 16), patch.object(lucid_bridge, "price_roles", price_roles),
              patch.object(stats, "romano_wolf_max_t", wraps=stats.romano_wolf_max_t) as joint):
            results = research_lab.screen_pass1_chronological(
                *ScoutTests._grids(), _morning_long, params, mode="standalone", eval_mode="same",
                verify_promotions=True,
            )
        self.assertFalse(results["list"]["scout"]["promote_to_full"])
        self.assertTrue(results["stress"]["scout"]["promote_to_full"])
        for arm in ("list", "stress"):
            self.assertEqual(results[arm]["failure"], "failed_hedging")
            self.assertIsNone(results[arm]["full"])
        self.assertTrue(research_lab._pass1_ok(results["pass"], params["pass"]))
        shapes = [call.args[0].shape for call in joint.call_args_list]
        self.assertEqual(shapes.count((200, 3)), 4)
        self.assertEqual(shapes.count((16, 3)), 12)
        for seed in results["pass"]["full"]["romano_wolf_base"].values():
            for feed in seed.values():
                for block in stats.BLOCKS:
                    self.assertEqual(set(feed[block]), set(params))

    def test_delay_and_plateau_exposure_preserve_completed_near_miss_autopsies(self):
        from test_private_exam import HOST_STRATEGY
        from test_recursive_pipeline import ScoutTests

        params = {"delay": {"stop": 40}, "plateau": {"stop": 44}, "pass": {"stop": 45}}
        screen = research_lab._screen_dev_train

        def reject_diagnostic(u, n, strategy, grid, **kwargs):
            if ((kwargs.get("delay") and grid == {"cand": params["delay"]})
                    or grid == stats.dev_plateau_neighbors(params["plateau"])):
                raise fleet_sim.OpposingExposureError("opposing")
            result = screen(u, n, strategy, grid, **kwargs)
            if kwargs.get("full_arms") and kwargs["seed"] == 1042:
                for arm in ("delay", "plateau"):
                    cell = result["feeds"]["nt"]["arms"][arm]["track2_4tick"][63]
                    cell.update(p_ruin=1 / cell["paths"], cand_ruins=1, ruin_ok=False)
            return result

        with (tempfile.TemporaryDirectory() as td, patch.object(research_lab, "_B", 16),
              patch.dict(os.environ, HARNESS_CLAIM_ID="test", HARNESS_PASS1_ONLY="1", HARNESS_DEV_TRAIN="1",
                         HARNESS_CODE_VERSION="f" * 40),
              patch.object(research_lab, "_train_grids", return_value=ScoutTests._grids()),
              patch.object(research_lab, "_verified_inputs", return_value=({}, "synthetic")),
              patch.object(research_lab, "_screen_dev_train", reject_diagnostic)):
            pack = Path(td)
            (pack / "reports").mkdir()
            (pack / "strategy.py").write_text(HOST_STRATEGY.replace('{"a": {"stop": 40}}', repr(params)))
            request = dict(mode="standalone", eval_mode="same", param_grid=params, arms=["pass"],
                           kill_rule="all_dev_gates", settings={})
            (pack / "reports/FREEZE.json").write_text(json.dumps(request))
            research_lab._screen_request(pack)
            frontier = research_lab.phase1_frontier
            batch = frontier.batch_evidence(frontier._ledger(pack), "test", params, "synthetic", "f" * 40)
            self.assertEqual({arm for arm, (_, passed) in batch.items() if passed}, {"pass"})
            self.assertEqual(frontier.ledger_snapshot(pack)["open"], 0)
            arms = json.loads((pack / "reports/NEAR_MISS_AUTOPSY.json").read_text())["arms"]
            self.assertEqual(set(arms), {"delay", "plateau"})
            for arm, report in arms.items():
                self.assertEqual(batch[arm][0]["failure"], "failed_hedging")
                self.assertEqual(report["failure"], "failed_hedging")
                self.assertEqual(report["historical_count"], 84)
                failed, = report["failed_cells"]
                self.assertEqual((failed["feed"], failed["scenario"], failed["block"], failed["seed"]),
                                 ("nt", "track2_4tick", 63, 1042))
            self.assertIsNone(arms["delay"]["delay"])
            self.assertEqual(arms["delay"]["delay_count"], 0)
            self.assertEqual(set(arms["delay"]["evaluation"]), {"unadj", "nt"})
            self.assertIsNotNone(arms["delay"]["evaluation"]["unadj"])
            self.assertIsNotNone(arms["delay"]["evaluation"]["nt"])
            self.assertTrue(arms["delay"]["plateau"])
            self.assertIsNone(arms["plateau"]["plateau"])
            self.assertEqual(arms["plateau"]["delay_count"], 2)

    def test_late_symmetric_delay_exposure_preserves_delay_base_and_eval_diagnostics(self):
        from test_private_exam import HOST_STRATEGY
        from test_recursive_pipeline import ScoutTests

        for alias in ("MNQIncumbent", "IncumbentNative", "mnq_incumbent", "Incumbent-Native"):
            self.assertEqual(research_lab.registry.discovery_family(alias), research_lab.registry.MNQ_FAMILY)
            with self.assertRaises(ValueError):
                research_lab.registry.check_prior_trials(alias, 0)

        grids = ScoutTests._grids()
        params = {"sym": {"stop": 40}}
        with tempfile.TemporaryDirectory() as td:
            pack = Path(td)
            (pack / "reports").mkdir()
            (pack / "strategy.py").write_text(HOST_STRATEGY.replace('{"a": {"stop": 40}}', repr(params)))
            strategy = research_lab.private_exam.load_strategy_bytes(
                pack, hashlib.sha256((pack / "strategy.py").read_bytes()).hexdigest()
            ).generate_events
            screen = research_lab._screen_dev_train
            sim_orig = lucid_bridge._simulate_fleet_matrix
            sym_calls = {"n": 0}

            def with_preserved(u, n, fn, grid, **kwargs):
                res = screen(u, n, fn, grid, **kwargs)
                if kwargs.get("delay"):
                    for f in res["feeds"].values():
                        f["preserved_incumbent_entries"]["cand"] = 1
                elif kwargs.get("full_arms") and kwargs["seed"] == 1042:
                    cell = res["feeds"]["nt"]["arms"]["sym"]["track2_4tick"][63]
                    cell.update(p_ruin=1 / cell["paths"], cand_ruins=1, ruin_ok=False)
                return res

            def fail_cand_sym(*args, **kwargs):
                sym_calls["n"] += 1
                # Second call inside symmetric-delay loop is the candidate matrix; raise on first unadj symmetric candidate call.
                if sym_calls["n"] == 3:
                    raise fleet_sim.OpposingExposureError("late symmetric opposing")
                return sim_orig(*args, **kwargs)

            with (patch.object(research_lab, "_B", 16),
                  patch.dict(os.environ, HARNESS_CLAIM_ID="late_sym", HARNESS_PASS1_ONLY="1",
                             HARNESS_DEV_TRAIN="1", HARNESS_CODE_VERSION="f" * 40),
                  patch.object(research_lab, "_screen_dev_train", with_preserved)):
                opposing = set()
                settings = dict(mode="standalone", eval_mode="same", warmup_end_date="2019-12-31",
                                split="2020-2021", B=16, horizon=60, bootstrap_stride=21,
                                cutoff=data.PASS1_CUTOFF[0])
                screens = {
                    int(s): with_preserved(*grids, strategy, params, scenarios=research_lab.MANDATORY_STRESSES,
                                           seed=int(s), full_arms={"sym"}, opposing=opposing, **settings)
                    for s in research_lab._SEEDS
                }
                delay_res = with_preserved(*grids, strategy, {"cand": params["sym"]}, delay=True,
                                           scenarios=("base",), blocks=(21,), seed=research_lab._SEEDS[0], **settings)
                with (patch.object(research_lab, "_screen_dev_train", return_value=delay_res),
                      patch.object(lucid_bridge, "_simulate_fleet_matrix", side_effect=fail_cand_sym)):
                    res = research_lab._verify_arm(*grids, strategy, dict(params["sym"]), "sym", screens,
                                                   allow_partial_exposure=True, **settings)
                self.assertFalse(res["zero_cross_account_hedging"])
                self.assertFalse(res["solvency_all_ok"])
                self.assertIsNotNone(res["delay_base"])
                self.assertEqual(set(res["evaluation"]), {"unadj", "nt"})
                full = research_lab._full_pass1(res, "sym")
                self.assertGreaterEqual(len(full["delay"]), 2)
                self.assertEqual(sum(1 for row in full["delay"] if row["scenario"] == "delay_base"), 2)
                metrics = {"sym": {"full": full, "failure": "failed_hedging",
                                   "clock_shift": {}, "neighbors": []}}
                autopsy = research_lab.near_miss_autopsy(pack, metrics)["sym"]
                self.assertEqual(autopsy["historical_count"], 84)
                self.assertGreaterEqual(autopsy["delay_count"], 2)
                self.assertIsNotNone(autopsy["evaluation"]["unadj"])
                self.assertIsNotNone(autopsy["evaluation"]["nt"])

    def test_vbreak2_only_pass1_clock_shifts_preserve_open_and_native_advantage(self):
        grid = _vbreak2_grid()
        grid.V[:, 1:4] = [10, 20, 30]
        fn = _vbreak2_modifier()
        params = {"target": 52}
        for shift in (-1, 1):
            moved = research_lab._shift_clock(grid, shift)
            for key in ("O", "H", "L", "C", "V"):
                source, result = getattr(grid, key), getattr(moved, key)
                np.testing.assert_array_equal(result[:, 1], source[:, 1])
                np.testing.assert_array_equal(result[:, 1109:1116], source[:, 1109 - shift:1116 - shift])
                self.assertTrue(np.isnan(result[:, 1366:]).all())
            if shift == 1:
                self.assertTrue(np.isnan(moved.V[:, 2]).all())
                np.testing.assert_array_equal(moved.V[:, 3], 20)
            else:
                np.testing.assert_array_equal(moved.V[:, 2], 30)
            _, stock = research_lab.signals.build_events(moved)
            self.assertEqual(len(stock), 109)
            np.testing.assert_array_equal(stock[:, 1:4], np.tile([1110, 3, 1], (109, 1)))
            lucid_bridge.assert_truncated_future_causal(
                moved, instruments.load_instrument("MNQ"), fn, params, probe_day=10, probe_m=1110)
        metrics = research_lab.screen_pass1_chronological(
            grid, replace(grid, dataset_id="syn_nt"), fn, {"native": params}, mode="composite", eval_mode="same",
        )["native"]
        for shift in ("-1", "1"):
            for feed in ("unadj", "nt"):
                self.assertGreater(metrics["clock_shift"][shift][feed], 0)
        self.assertTrue(research_lab._pass1_ok(metrics, params))

    def test_frozen_admission_binds_trials_code_selection_and_parameters(self) -> None:
        with tempfile.TemporaryDirectory() as td, patch.dict(os.environ, HARNESS_CODE_VERSION="f" * 40):
            pack = Path(td) / "synthetic"
            (pack / "ledger").mkdir(parents=True)
            (pack / "reports").mkdir()
            strategy = pack / "strategy.py"
            strategy.write_text(
                'MODE = "standalone"\nEVAL_MODE = "same"\nPARAM_GRID = {"a": {"stop": 40}}\n'
                'def generate_events(grid, instrument, params): raise AssertionError\n',
                encoding="utf-8",
            )
            ledger = stats.TrialLedger(pack / "ledger/trials.jsonl")
            ledger.seed_prior_trials(registry.PRIOR_MNQ_TRIALS)
            design = dict(param_grid={"a": {"stop": 40}}, arms=["a"], mode="standalone", eval_mode="same",
                          kill_rule="all_dev_gates", settings={})
            (pack / "reports/FREEZE.json").write_text(json.dumps(design), encoding="utf-8")
            manifest = pack / "FREEZE_TRANSITION.json"
            target = pack / "DEV_ADMISSION_RECEIPT.json"
            target.touch()
            gains = {"unadj": 1.0, "nt": 1.0}
            neighbors = [
                {"perturbation": name, "params": {"stop": stop},
                 "feeds": {k: dict(window=list(stats.DEV_PLATEAU_WINDOW), stock=1., no_trade=2.) for k in gains}}
                for name, stop in (("stop:-15%", 34), ("stop:+15%", 46))
            ]
            first = {"a": {"chronological_delta": gains, "neighbors": neighbors,
                           "clock_shift": {"-1": gains, "1": gains},
                           "romano_wolf_base": {k: {"21": 0.1, "63": 0.1} for k in gains}}}
            inputs = {"bars": dict(zip(datasets.PASS1_BARS, ("a" * 64, "b" * 64))), "context": {}}
            dataset_id = registry.params_digest([inputs["bars"], inputs["context"]])
            outcome = {"param_grid": design["param_grid"], "solvency_all_ok": True,
                       "selection": {"a": {"passed": True, "zero_cross_account_hedging": True}}}
            trial = {"a": ({"evidence_sha256": "a" * 64}, True)}
            os.environ.update(HARNESS_DEV_TRAIN="1", HARNESS_PASS1_ONLY="1", HARNESS_CLAIM_ID="claim",
                              HARNESS_FROZEN_VALIDATION_MANIFEST=str(manifest))
            with (patch.object(research_lab, "_verified_inputs", return_value=(inputs, dataset_id)),
                  patch.object(research_lab, "_train_grids", return_value=(None, None)),
                  patch.object(research_lab, "_screen_pass1_chronological", return_value=first),
                  patch.object(research_lab, "_selection", return_value=(outcome, trial)) as score):
                research_lab._screen_request(pack)
                frozen = dict(json.loads((pack / "reports/PASS1.json").read_bytes()), claim_id="claim",
                              trial_head=ledger.verify_chain(), trial_count=1, mechanism="synthetic",
                              pass1_data=dataset_id, revision="f" * 40)
                manifest.write_text(json.dumps(frozen), encoding="utf-8")
                os.environ["HARNESS_PASS1_ONLY"] = "0"
                with self.assertRaises(PermissionError):
                    research_lab.screen_dev_train(None, None, None, {})
                with patch.object(research_lab.phase1_frontier, "verify_freeze", return_value=frozen):
                    rejected = shutil.copytree(pack, Path(td) / "rejected" / pack.name)
                    negative = dict(outcome, param_grid={}, selection={"a": {"passed": False}})
                    failed = {"a": ({"evidence_sha256": "b" * 64}, False)}
                    with (patch.object(research_lab, "_selection", return_value=(negative, failed)),
                          patch.dict(os.environ, HARNESS_FROZEN_VALIDATION_MANIFEST=str(rejected / manifest.name)),
                          patch("sys.argv", ["harness.research_lab"]), patch("builtins.print") as diagnostic):
                        research_lab.main()
                        self.assertIn("REJECTED", diagnostic.call_args.args[0])
                    self.assertFalse((rejected / target.name).read_bytes())
                    rejection = json.loads((rejected / "reports/DEV_REJECTED.json").read_bytes())
                    self.assertEqual(rejection["ledger"]["open"], 0)
                    self.assertEqual(rejection["param_grid"], {})
                    receipt = research_lab.build_dev_admission_receipt(pack)
                    self.assertEqual(receipt["ledger"]["head"], ledger.verify_chain())
                    self.assertEqual(receipt["ledger"]["terminal"], 2)
                    self.assertTrue(stats.verify_dev_plateau_evidence(pack, receipt))
                    self.assertEqual(receipt["ledger"]["prior_trials"], 113231)
                    self.assertEqual(receipt["settings"]["scenarios"], list(research_lab.MANDATORY_STRESSES))
                    with self.assertRaises(ValueError):
                        research_lab.build_dev_admission_receipt(pack)
                    os.environ.update(HARNESS_DEV_TRAIN="0", HARNESS_PRIVATE_EXAM="1")
                    os.environ.pop("HARNESS_FROZEN_VALIDATION_MANIFEST")
                    registration = pack / "REGISTRATION.md"
                    registration.write_text("Frozen primary a", encoding="utf-8")
                    lock = pack / "REGISTRATION.sha256"

                    def pins():
                        def sha(path):
                            return hashlib.sha256(path.read_bytes()).hexdigest()
                        lock.write_text("".join(f"{sha(p)}  {p.name}\n" for p in (strategy, target, registration)))
                        return dict(receipt_sha256=sha(target), registration_sha256=sha(lock))

                    locked = pins()
                    self.assertEqual(research_lab.verify_dev_admission_receipt(pack, **locked), receipt)
                    self.assertEqual(score.call_count, 2)
                    for key, value in (("code_version", "0" * 40), ("solvency_all_ok", False),
                                       ("dataset_hashes", {}), ("selection", {}), ("ledger", {})):
                        target.write_text(json.dumps(receipt | {key: value}), encoding="utf-8")
                        with self.assertRaises(ValueError):
                            research_lab.verify_dev_admission_receipt(pack, **pins())
                    with self.assertRaisesRegex(ValueError, "pins"):
                        research_lab.verify_dev_admission_receipt(pack, **locked)

    def test_registration_marks_reject_each_failing_cell(self) -> None:
        design = dict(param_grid={"a": {"stop": 40}}, arms=["a"], mode="standalone", eval_mode="same",
                      kill_rule="all_dev_gates", settings={})
        module = SimpleNamespace(MODE="standalone", EVAL_MODE="same", PARAM_GRID=design["param_grid"])
        research_lab._validate_design(design, module)
        for k, v in (("param_grid", {"a": {"stop": 41}}), ("arms", []), ("mode", "composite"),
                     ("eval_mode", "incumbent_v48"), ("kill_rule", "none"), ("settings", {"B": 2})):
            with self.assertRaises(ValueError):
                research_lab._validate_design(design | {k: v}, module)
        module.PARAM_GRID = {"a": {"x": 1, "y": 1, "z": 1}}
        with self.assertRaisesRegex(ValueError, "two numeric"):
            research_lab._validate_design(design | {"param_grid": module.PARAM_GRID}, module)
        cell = dict(mean=1600, incumbent_mean=100, delta=1500, p=0.04, ruin_ok=True,
                    p_ruin=0.0002, incumbent_p_ruin=0.001, worst5_outlay=5000)
        self.assertTrue(research_lab._cell_ok(cell, "base"))
        for change in (dict(mean=1599, delta=1499), dict(p=0.040001), dict(p_ruin=0.000201),
                       dict(p=float("nan")), dict(incumbent_p_ruin=0), dict(ruin_ok=False)):
            self.assertFalse(research_lab._cell_ok(cell | change, "base"))
        self.assertFalse(research_lab._cell_ok(cell | {"p_ruin": 0.001}, "target_first"))
        self.assertTrue(research_lab._cell_ok(cell | {"p_ruin": 0.001}, "half_edge"))
        self.assertFalse(research_lab._cell_ok(cell | {"p_ruin": 0.0011, "incumbent_p_ruin": 1}, "measured_1"))
        self.assertEqual(len(research_lab._worked_trades()), 6)

    def test_delay_insolvency_and_symmetric_retention(self) -> None:
        g = _synthetic_grid("2021-01-04", 290, dataset_id="dual")
        seen = []

        def surgical(grid, _inst, _params):
            seen.append(grid.dates[-1])
            self.assertLessEqual(grid.dates[-1], "2021-12-31")
            self.assertEqual(data.research_horizon(), data.PASS1_CUTOFF)
            self.assertEqual(grid.price_adjustment, "back_adjusted")
            self.assertIsNone(grid.C.base)
            _, inc = research_lab.signals.build_events(grid, include_s6=False)
            rows = [(*map(int, r[:4]), 40, 80, 1095 if int(r[2]) == 2 else 1290) for r in inc]
            return np.asarray(rows, dtype=np.int64).reshape(-1, 7)

        grid = replace(g, price_adjustment="back_adjusted")
        with patch.dict(os.environ, HARNESS_PASS1_ONLY="1"):
            full = research_lab.verify_candidate_full(grid, grid, surgical, {}, B=8, seeds=(42,),
                                                      horizon=60, stresses=("base",))
        self.assertTrue(seen)
        self.assertEqual(set(full["delay_symmetric"]), {"unadj", "nt"})
        self.assertEqual(set(full["halves_21start"]["unadj"]), {"2020-2021"})
        self.assertEqual(set(full["preserved_counts"]), {"unadj", "nt"})
        for label in ("unadj", "nt"):
            self.assertGreater(full["preserved_counts"][label], 0)
        with patch.object(research_lab, "_get_baseline", wraps=research_lab._get_baseline) as baseline:
            research_lab.screen_dev_train(grid, grid, surgical, {"a": {}}, split="2020-2023",
                                          cutoff="2021-12-31", B=8, horizon=60)
        for call in baseline.call_args_list:
            self.assertLessEqual(call.args[0].dates[-1], "2021-12-31")

        cell = dict(mean=1600, incumbent_mean=100, delta=1500, p=0.04, ruin_ok=True,
                    p_ruin=0.0, incumbent_p_ruin=0.0, worst5_outlay=5000)
        for name in ("delay_base", "delay_symmetric"):
            self.assertTrue(research_lab._cell_ok(cell, name))
            for change in (dict(p_ruin=1e-14), dict(p_ruin=0.00021, incumbent_p_ruin=0.01),
                           dict(worst5_outlay=5000.01), dict(mean=100, delta=0), dict(mean=-1, delta=-101)):
                self.assertFalse(research_lab._cell_ok(cell | change, name))
        feeds = ("unadj", "nt")
        full["solvency_all_ok"], full["ruin_violations"] = True, []
        full["halves_21start"] = {
            label: {k: dict(cand=1600, incumbent=100, delta=1500) for k in ("2020-2021", "2022-2023")}
            for label in feeds
        }
        prices = {name: {21: cell, 63: cell} for name in research_lab.MANDATORY_STRESSES}
        full["seeds"] = {seed: {"feeds": {k: {"arms": {"a": prices}} for k in feeds}} for seed in (42, 1042, 2042)}
        for label in feeds:
            full["delay_base"]["feeds"][label]["arms"]["cand"]["base"][21] = cell.copy()
            full["delay_symmetric"][label] = cell.copy()
        self.assertTrue(research_lab._historical_ok(full, "a"))
        for label, halves in full["halves_21start"].items():
            for half, cash in halves.items():
                for cand, incumbent in ((-100, -400), (0, -400), (100, 100)):
                    with (self.subTest(feed=label, half=half, cand=cand),
                          patch.dict(cash, cand=cand, incumbent=incumbent, delta=cand - incumbent)):
                        self.assertFalse(research_lab._historical_ok(full, "a"))
        for delayed in (full["delay_base"]["feeds"]["nt"]["arms"]["cand"]["base"][21],
                        full["delay_symmetric"]["nt"]):
            with patch.dict(delayed, p_ruin=0.0001):
                self.assertFalse(research_lab._historical_ok(full, "a"))
        full["solvency_all_ok"] = False
        self.assertFalse(research_lab._historical_ok(full, "a"))

    def test_measured_reproduction_uses_development_context(self) -> None:
        use_synthetic_archive(self)
        grid = _synthetic_grid("2021-02-01", 2)
        with tempfile.TemporaryDirectory() as td, patch.object(data, "STATE_ROOT", Path(td)), patch.dict(
            os.environ, HARNESS_PRIVATE_EXAM="1", HARNESS_DEV_TRAIN="0", HARNESS_PASS1_ONLY="0",
        ):
            pack = Path(td)
            path = pack / "strategy.py"
            path.write_text(
                "from harness import context\n"
                "def generate_events(grid, instrument, params):\n"
                "    assert context.load_daily_context(grid)['test_value'].tolist() == [1, 1]\n",
                encoding="utf-8",
            )
            for train, value in ((True, 1), (False, 2)):
                folder = context.context_root(dev_train=train)
                folder.mkdir(parents=True, exist_ok=True)
                pd.DataFrame({"date": grid.dates, "test_value": value}).to_parquet(folder / "daily_context.parquet")
            receipt = dict(strategy_sha256=hashlib.sha256(path.read_bytes()).hexdigest(), param_grid={"a": {}},
                           mode="standalone", eval_mode="same", dataset_hashes={"training": "synthetic"})
            seeds = []
            fail = False

            def measured(g1, g2, callback, params, *, scenarios, seed, **kwargs):
                self.assertEqual(scenarios, ("measured_1",))
                self.assertEqual(kwargs["blocks"], (21, 63))
                self.assertEqual(os.environ["HARNESS_DEV_TRAIN"], "0")
                self.assertEqual(pool.submit(getattr, lucid_bridge, "MEASURED_1").result().vorb_ticks, 6.5)
                with self.assertRaises(PermissionError):
                    context.context_root(dev_train=False)
                seeds.append(seed)
                feeds = {}
                for label, g in (("unadj", g1), ("nt", g2)):
                    pool.submit(callback, g, None, params["a"]).result()
                    cell = dict(mean=100, incumbent_mean=100, delta=0, p=1.0, p_ruin=0,
                                incumbent_p_ruin=0, worst5_outlay=5000, ruin_ok=True)
                    feeds[label] = {"arms": {"a": {"measured_1": {21: cell, 63: cell.copy()}}}}
                if fail and seed == 2042:
                    feeds["nt"]["arms"]["a"]["measured_1"][63]["p_ruin"] = 0.0001
                return {"feeds": feeds}

            with (ThreadPoolExecutor(max_workers=1) as pool,
                  patch.object(research_lab, "verify_dev_admission_receipt", return_value=receipt),
                  patch.object(research_lab, "_verified_inputs", return_value=(receipt["dataset_hashes"], "id")),
                  patch.object(research_lab, "_train_grids", return_value=(grid, grid)),
                  patch.object(research_lab, "_screen_dev_train", side_effect=measured)):
                pins = dict(registration_sha256="a" * 64, receipt_sha256="b" * 64)
                proof = research_lab.verify_post_freeze_measured_cost(pack, **pins)
                self.assertEqual(len(proof["measured_cost"]), 64)
                self.assertEqual(seeds, [42, 1042, 2042])
                fail = True
                with self.assertRaisesRegex(ValueError, "measured-cost gate"):
                    research_lab.verify_post_freeze_measured_cost(pack, **pins)
            self.assertEqual(context.load_daily_context(grid)["test_value"].tolist(), [2, 2])

    def test_one_micro_report_and_rescaled_ranking(self) -> None:
        g = _synthetic_grid("2018-01-02", 140, drift_pts=18.0)
        mnq = instruments.load_instrument("MNQ")
        ev = _morning_long(g, mnq, {"stop_ticks": 40, "target_ticks": 80})
        rep = research_lab.one_micro_report(g, ev, instrument=mnq)
        self.assertGreater(rep["trades"], 100)
        self.assertGreater(rep["sum_r"], 0.0)
        self.assertGreater(rep["sharpe"], 0.0)
        self.assertEqual(rep["total_years"], 1)
        self.assertIn("active_day_overlap_with_incumbent", rep)
        rep_scaled = research_lab.one_micro_report(g, ev, instrument=mnq, rescaled_yard_pts=195.0)
        self.assertEqual(rep_scaled["trades"], rep["trades"])
        rep_empty = research_lab.one_micro_report(g, np.zeros((0, 7), dtype=np.int64), instrument=mnq)
        self.assertEqual(rep_empty["trades"], 0)
        self.assertEqual(rep_empty["sum_r"], 0.0)
        with self.assertRaises(ValueError):
            research_lab.one_micro_report(g, ev, instrument=mnq, rescaled_yard_pts=0.0)
        with self.assertRaises(ValueError):
            research_lab.one_micro_report(g, ev, instrument=mnq, slip_ticks=-1.0)
        with self.assertRaises(ValueError):
            research_lab.one_micro_report(g, ev, instrument=mnq, rt_fee=-0.5)

    def test_one_micro_report_rescales_slippage_and_fees_consistently(self) -> None:
        mnq = instruments.load_instrument("MNQ")
        base = _synthetic_grid("2018-01-02", 40, drift_pts=0.0, dataset_id="syn_scale")
        # Construct exact 4x price-scaled twin with exact 0.25-aligned bars and proportional stops/targets.
        low = replace(
            base,
            O=np.round(base.O) * 0.25,
            H=np.round(base.H) * 0.25,
            L=np.round(base.L) * 0.25,
            C=np.round(base.C) * 0.25,
        )
        high = replace(low, O=low.O * 4.0, H=low.H * 4.0, L=low.L * 4.0, C=low.C * 4.0)
        # Force deterministic target hit (day 25), stop hit (day 26), and timed exit (day 27) on both grids.
        for g, mult in ((low, 1.0), (high, 4.0)):
            # Day 25: entry at 1000*mult, stop 10*mult (40*mult ticks), target 20*mult (80*mult ticks), hit target.
            g.O[25, 931] = 1000.0 * mult
            g.H[25, 931] = 1021.0 * mult
            g.L[25, 931] = 999.0 * mult
            g.C[25, 931] = 1020.0 * mult
            # Day 26: hit stop on bar 931.
            g.O[26, 931] = 1000.0 * mult
            g.H[26, 931] = 1001.0 * mult
            g.L[26, 931] = 989.0 * mult
            g.C[26, 931] = 990.0 * mult
            # Day 27: timed exit flat at bar 932 close (+5*mult pts = +0.5R gross).
            g.O[27, 931] = 1000.0 * mult
            g.H[27, 931] = 1005.0 * mult
            g.L[27, 931] = 995.0 * mult
            g.C[27, 931] = 1002.0 * mult
            g.O[27, 932] = 1002.0 * mult
            g.H[27, 932] = 1006.0 * mult
            g.L[27, 932] = 999.0 * mult
            g.C[27, 932] = 1005.0 * mult

        ev_low = np.array([
            [25, 930, 1, 1, 40, 80, 935],
            [26, 930, 1, 1, 40, 80, 935],
            [27, 930, 1, 1, 40, 80, 932],
        ], dtype=np.int64)
        ev_high = np.array([
            [25, 930, 1, 1, 160, 320, 935],
            [26, 930, 1, 1, 160, 320, 935],
            [27, 930, 1, 1, 160, 320, 932],
        ], dtype=np.int64)

        r_low = research_lab.one_micro_report(
            low, ev_low, instrument=mnq, rt_fee=1.0, slip_ticks=1.0,
            rescaled_yard_pts=195.0, include_incumbent_overlap=False,
        )
        r_high = research_lab.one_micro_report(
            high, ev_high, instrument=mnq, rt_fee=1.0, slip_ticks=1.0,
            rescaled_yard_pts=195.0, include_incumbent_overlap=False,
        )
        # Exact scale invariance across 4x price levels once fees AND slippage are rescaled to yard=195.
        self.assertAlmostEqual(r_low["sum_r"], r_high["sum_r"], places=9)

        # Verify exact target (1 slipped leg) vs stop/timed (2 slipped legs) algebraic deduction on day 25-27.
        r_zero_slip = research_lab.one_micro_report(
            low, ev_low, instrument=mnq, rt_fee=1.0, slip_ticks=0.0,
            rescaled_yard_pts=195.0, include_incumbent_overlap=False,
        )
        A_low = research_lab.signals.compute_yardstick(low)
        expected_slip_r = sum(
            (legs * 0.25) / (195.0 / float(A_low[d])) / 10.0
            for d, legs in ((25, 1.0), (26, 2.0), (27, 2.0))
        )
        self.assertAlmostEqual(r_zero_slip["sum_r"] - r_low["sum_r"], expected_slip_r, places=9)

        # Unrescaled mode keeps higher friction drag on the 4x smaller-price grid.
        raw_low = research_lab.one_micro_report(
            low, ev_low, instrument=mnq, rt_fee=1.0, slip_ticks=1.0,
            rescaled_yard_pts=None, include_incumbent_overlap=False,
        )
        raw_high = research_lab.one_micro_report(
            high, ev_high, instrument=mnq, rt_fee=1.0, slip_ticks=1.0,
            rescaled_yard_pts=None, include_incumbent_overlap=False,
        )
        self.assertLess(raw_low["sum_r"], raw_high["sum_r"] - 0.05)

    def test_screen_dev_train_and_verify_candidate_full(self) -> None:
        g1 = _synthetic_grid("2019-11-01", 320, drift_pts=25.0, dataset_id="syn_u")
        g2 = _synthetic_grid("2019-11-01", 320, drift_pts=25.0, dataset_id="syn_n")
        research_lab.DEV_SPLITS["2020-2023"] = (g1.dates[50], g1.dates[-1])
        research_lab.DEV_SPLITS["2020-2021"] = (g1.dates[50], g1.dates[180])
        research_lab.DEV_SPLITS["2022-2023"] = (g1.dates[181], g1.dates[-1])
        try:
            with self.assertRaises(ValueError):
                research_lab.screen_dev_train(g1, g2, _morning_long, {"a": {}}, split="bogus")
            with self.assertRaises(ValueError):
                research_lab.screen_dev_train(g1, g2, _morning_long, {"a": {}}, mode="bogus")
            with self.assertRaises(ValueError):
                research_lab.screen_dev_train(g1, g2, _morning_long, {"a": {}}, eval_mode="bogus")
            screen = research_lab.screen_dev_train(
                g1, g2, _morning_long,
                {"a": {"stop_ticks": 40, "target_ticks": 80}, "b": {"stop_ticks": 60, "target_ticks": 120}},
                mode="standalone", eval_mode="same", split="2020-2023", warmup_end_date=g1.dates[45],
                scenarios=("base",), blocks=(21,), B=16, seed=42, horizon=60, bootstrap_stride=21,
            )
            self.assertIn("a", screen["feeds"]["unadj"]["arms"])
            self.assertIn("b", screen["feeds"]["nt"]["romano_wolf_base"][21])

            full = research_lab.verify_candidate_full(
                g1, g2, _morning_long, {"stop_ticks": 40, "target_ticks": 80},
                mode="standalone", eval_mode="same", warmup_end_date=g1.dates[45],
                B=16, seeds=(42, 43), horizon=60, bootstrap_stride=21,
                stresses=("base", "list_223"),
            )
            self.assertGreaterEqual(full["causality"]["unadj"]["perturbation_probes"], 5)
            self.assertIn("2020-2021", full["halves_21start"]["unadj"])
            self.assertIn("delay_symmetric", full)
            self.assertEqual(full["delay_symmetric"], {})
            self.assertIn("solvency_all_ok", full)
            for s in (42, 43):
                for feed_name in ("unadj", "nt"):
                    for sc_name in ("base", "list_223"):
                        self.assertEqual(
                            set(full["seeds"][s]["feeds"][feed_name]["arms"]["cand"][sc_name].keys()),
                            {21, 63},
                        )

            def _surgical_incumbent(g, _ins, _prm):
                _, inc = research_lab.signals.build_events(g, include_s6=False)
                rows = [(int(r[0]), int(r[1]), int(r[2]), int(r[3]), 40, 80, 1095 if int(r[2]) == 2 else 1290) for r in inc]
                return np.asarray(rows, dtype=np.int64).reshape(-1, 7)

            full_surg = research_lab.verify_candidate_full(
                g1, g2, _surgical_incumbent, {},
                mode="standalone", eval_mode="same", warmup_end_date=g1.dates[45],
                B=16, seeds=(42,), horizon=60, bootstrap_stride=21, stresses=("base",),
            )
            self.assertIn("unadj", full_surg["delay_symmetric"])
            self.assertGreater(full_surg["delay_symmetric"]["unadj"]["preserved_incumbent_entries"], 0)
        finally:
            research_lab.DEV_SPLITS["2020-2021"] = ("2020-01-01", "2021-12-31")
            research_lab.DEV_SPLITS["2022-2023"] = ("2022-01-01", "2023-12-31")
            research_lab.DEV_SPLITS["2020-2023"] = ("2020-01-01", "2023-12-31")

    def test_baseline_cache_distinguishes_modified_grids_and_bounds_size(self) -> None:
        base = _synthetic_grid("2019-11-01", 80, drift_pts=10.0, dataset_id="syn_cache")
        window = (base.dates[20], base.dates[-1])
        research_lab._BASELINE_CACHE.clear()
        seen_yards = []
        for mult in (1.0, 1.5, 2.0, 2.5, 3.0, 3.5):
            # Build transient replaced grids in a loop (where Python reuses freed object id()).
            mod = replace(base, O=base.O * mult, H=base.H * mult, L=base.L * mult, C=base.C * mult)
            entry = research_lab._get_baseline(mod, window, base.dates[15], ("base",), (21,), 8, 42, 30, 21)
            seen_yards.append(float(np.nanmedian(entry["A"][entry["idx"]])))
        # Every scaled grid must compute its own distinct yardstick instead of hitting a stale id() entry.
        for a, b in zip(seen_yards, seen_yards[1:]):
            self.assertGreater(b, a * 1.1)
        self.assertLessEqual(len(research_lab._BASELINE_CACHE), research_lab._MAX_BASELINE_CACHE)
        # Volume-only, ref-only, is_shortened-only, and dates-only changes must also produce distinct keys.
        k0 = research_lab._grid_fingerprint(base)
        self.assertNotEqual(k0, research_lab._grid_fingerprint(replace(base, V=base.V * 2.0)))
        self.assertNotEqual(k0, research_lab._grid_fingerprint(replace(base, ref=base.ref + 1)))
        self.assertNotEqual(k0, research_lab._grid_fingerprint(replace(base, is_shortened=~base.is_shortened)))
        shifted_dates = list(base.dates)
        shifted_dates[0] = "2019-10-31"
        self.assertNotEqual(k0, research_lab._grid_fingerprint(replace(base, dates=shifted_dates)))


class DiagnosticsTests(unittest.TestCase):
    def test_annual_native_and_capped_composite_use_complete_challenger(self):
        grid = _vbreak2_grid()
        for mode, additions, cap, scope, generic_per_day in (
            ("same", (), 0, (), 0),
            ("incumbent_v48", (1150, 1170), 1, (), 0),
            ("challenger_eval_only", (1150, 1170), 1, (4,), 1),
        ):
            with self.subTest(mode=mode):
                fn = _vbreak2_modifier(additions=additions)
                fn.max_fills_per_day, fn.fill_sleeves = cap, scope
                full = research_lab.verify_candidate_full(
                    grid, grid, fn, {"target": 52}, mode="composite", eval_mode=mode,
                    B=8, seeds=(42,), horizon=60, stresses=("base",), pass1_only=True,
                )
                # Half-risk native trades gain 13 or lose 10 points, flat generics pay only the half-point fee.
                trades = 100 * (1 + generic_per_day)
                wins, losses = 99 * 0.625, 0.525 + 100 * 0.05 * generic_per_day
                for feed in ("unadj", "nt"):
                    row = full["annual"][feed]["2020"]
                    self.assertEqual(row["trades"], trades)
                    self.assertAlmostEqual(row["mean_r"], (wins - losses) / trades)
                    self.assertAlmostEqual(row["profit_factor"], wins / losses)
                    self.assertAlmostEqual(row["max_dd_r"], 0.525 + 0.05 * generic_per_day)
                    self.assertEqual(row["active_day_overlap_with_incumbent"], 1.0)

    def test_one_micro_opening_loss_unit_and_scaled_returns_and_empty_windows(self):
        grid = _synthetic_grid("2021-01-04", 2)
        grid.O[:, 931] = grid.C[:, 931] = 10_000
        grid.H[:, 931] = [10_000, 10_002.25]
        grid.L[:, 931] = [9_999, 10_000]
        rows = np.array([(0, 930, 1, 1, 4, 8, 931, 0, 0, 5_000), (1, 930, 1, 1, 4, 8, 931, 0, 0, 2_500)])

        def report(events, **kwargs):
            return research_lab.one_micro_report(grid, events, slip_ticks=0, rt_fee=0,
                                                  include_incumbent_overlap=False, **kwargs)

        weighted = report(rows)
        self.assertEqual(weighted["max_dd_r"], 0.5)
        self.assertEqual(weighted["sum_r"], 0.0)
        self.assertEqual(weighted["mean_r"], 0.0)
        self.assertEqual(weighted["r_per_year"], 0.0)
        self.assertEqual(weighted["unit_sum_r"], 1.0)
        self.assertEqual(weighted["unit_mean_r"], 0.5)
        self.assertEqual(weighted["unit_r_per_year"], 126.0)
        self.assertEqual(weighted["by_year"]["2021"]["unit_sum_r"], 1.0)
        unscaled = report(rows[:, :7])
        self.assertEqual(unscaled["max_dd_r"], 1.0)
        for k in ("sum_r", "mean_r", "r_per_year"):
            self.assertEqual(unscaled[k], weighted["unit_" + k])
        for empty in (report([]), report(rows[:0]), report(rows, end_date="2020-12-31")):
            for k in ("trades", "max_dd_r", "unit_sum_r", "unit_mean_r", "unit_r_per_year"):
                self.assertEqual(empty[k], 0)

    def test_named_fleet_metrics_resolved_rate_and_joint_ruin(self):
        fields = lucid_bridge.FLEET_COLUMNS
        self.assertEqual(len(fields), 23)
        out = np.arange(4 * len(fields), dtype=float).reshape(4, -1)
        for name, values in {
            "eval_passes": [0, 1, 0, 3], "eval_fails": [0, 0, 1, 3],
            "ruined": [1, 1, 0, 1], "zero_payouts": [1, 0, 1, 0], "payout_count": [0, 1, 0, 2],
            "total_net_payouts_settled": [0, 0, 0, 2000], "pending_receivables_at_end": [0, 1000, 0, 0],
        }.items():
            out[:, fields.index(name)] = values
        args = (np.zeros((2, 2, 126), dtype=int), None, None, None, None, None, lucid_bridge.lucid_phase1_policy())
        with patch.object(lucid_bridge, "simulate_fleet_batch", return_value=out) as simulate:
            cash, row = lucid_bridge._simulate_fleet_matrix(*args)
            self.assertTrue(simulate.call_args.kwargs["check_hedging"])
        self.assertIsNone(cash.base)
        self.assertFalse(np.shares_memory(cash, out))
        np.testing.assert_array_equal(cash, out[:, 0].reshape(2, 2))
        cell = research_lab._comparison(cash, row, cash, row, "base")
        for name, values in zip(fields, out.T):
            self.assertEqual(cell[name], values.mean())
        self.assertEqual(cell["pass_rate"], 0.5)
        self.assertEqual(cell["passes_per_slot_year"], 0.4)
        self.assertEqual(cell["p_ruin"], 0.75)
        self.assertEqual(cell["p_ruin_before_first_approval"], 0.25)
        self.assertEqual(cell["p_ruin_after_first_approval"], 0.5)
        self.assertEqual(cell["p_zero_bank_settlements"], 0.75)
        self.assertEqual(cell["p_ruin_without_bank_settlement"], 0.5)
        self.assertEqual(cell["p_ruin_with_bank_settlement"], 0.25)
        _, none = lucid_bridge._simulate_fleet_matrix(*args, simulate=lambda *_: np.zeros_like(out))
        self.assertIsNone(none["pass_rate"])
        self.assertEqual(none["passes_per_slot_year"], 0.0)

    def test_paired_start_dates_and_rolling_dispersion(self):
        dates = pd.bdate_range("2020-01-02", periods=276).strftime("%Y-%m-%d").tolist()
        grid = SimpleNamespace(dates=dates)
        challenger, stock = (None, None, None, None, 2), (None, None, None, None, 1)

        def by_start(paths, *args, check_hedging):
            self.assertTrue(check_hedging)
            return paths[:, :1] * args[-1]

        with patch.object(lucid_bridge, "simulate_fleet_batch", by_start):
            paired = lucid_bridge._paired_chronological(
                grid, None, challenger, stock, dates[2], dates[274], rolling=True)
            annual = lucid_bridge._yearly_diagnostics(grid, None, *stock, np.isin(np.arange(276), np.arange(2, 275)))
            short = lucid_bridge._paired_chronological(
                grid, None, challenger, stock, dates[0], dates[39], rolling=True)
        self.assertEqual(paired["starts"], [
            {"start_date": dates[d], "end_date": dates[d + 252], "cand": 2 * d, "incumbent": d, "delta": d}
            for d in range(2, 23)
        ])
        self.assertEqual((paired["cand"], paired["incumbent"], paired["delta"]), (24, 12, 12))
        self.assertEqual(paired["percentiles"]["delta"], {"p05": 3, "p25": 7, "p50": 12, "p75": 17, "p95": 21})
        rolling = paired["rolling_252"]
        self.assertEqual(rolling["count"], 22)
        self.assertEqual(rolling["delta"]["max"], 23)
        self.assertEqual(rolling["delta"]["std"], np.arange(2, 24).std())
        self.assertEqual(annual["rolling_252"], {"count": 22, **rolling["incumbent"]})
        self.assertEqual(annual["cohort_means"], [2])
        self.assertEqual(len(short["starts"]), 10)
        self.assertEqual(short["rolling_252"]["count"], 0)

    def test_baseline_cache_two_feeds_three_seeds_reuse_and_byte_limit(self):
        research_lab._BASELINE_CACHE.clear()
        self.addCleanup(research_lab._BASELINE_CACHE.clear)
        grids = [_synthetic_grid("2019-01-02", 150, drift_pts=i, dataset_id=f"feed{i}") for i in (8, 12)]
        scenarios = research_lab.MANDATORY_STRESSES
        cash_by_seed = {}

        def baseline(grid, seed):
            return research_lab._get_baseline(grid, (grid.dates[50], grid.dates[-1]), grid.dates[49],
                                              scenarios, stats.BLOCKS, 16, seed, stats.HORIZON, 21)

        with patch.object(lucid_bridge, "price_phase1_tape", wraps=lucid_bridge.price_phase1_tape) as price:
            for seed in research_lab._SEEDS:
                for grid in grids:
                    base = baseline(grid, seed)
                    cash = base["scenarios"]["base"]["per_L"][21]["cash"]
                    self.assertIsNone(cash.base)
                    cash_by_seed[grid.dataset_id, seed] = cash
            self.assertEqual(price.call_count, len(grids) * len(scenarios))
        self.assertEqual(len(research_lab._BASELINE_CACHE), 6)
        retained = research_lab._baseline_cache_bytes()
        self.assertGreaterEqual(retained, sum(g.O.nbytes * 4 for g in grids))
        self.assertLess(retained, research_lab._MAX_BASELINE_BYTES)
        with patch.object(lucid_bridge, "_simulate_fleet_matrix", side_effect=AssertionError("Cache miss")):
            for seed in research_lab._SEEDS:
                for grid in grids:
                    base = baseline(grid, seed)
                    actual = base["scenarios"]["base"]["per_L"][21]["cash"]
                    self.assertIs(actual, cash_by_seed[grid.dataset_id, seed])
        self.assertEqual(research_lab._baseline_cache_bytes(), retained)
        with patch.object(research_lab, "_MAX_BASELINE_BYTES", retained - 1):
            baseline(grids[-1], research_lab._SEEDS[-1])
            self.assertLess(research_lab._baseline_cache_bytes(), retained)


if __name__ == "__main__":
    unittest.main()
