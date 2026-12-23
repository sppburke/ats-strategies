"""Deterministic synthetic checks for the Payout-1 cap-lift pack. No real bars, no writes outside temp folders.

The five classes are independent, so they can run in parallel:
    python3 -B -m unittest -v test_synthetic.PolicyArithmeticTests
"""
from __future__ import annotations

import contextlib
import inspect
import io
import json
import os
import tempfile
import unittest
from functools import lru_cache
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd

import run_study
import strategy
from harness import data, lucid_bridge, stats
from harness.fleet_sim import FLEET_COLUMNS, EvalOutcomes, FleetPolicy, _Account, _funded_day, simulate_fleet_path
from harness.instruments import load_instrument
from harness.optimizer import assert_causal_strategy
from harness.registry import PRIOR_MNQ_TRIALS, Phase1Registry, min_bootstrap_for_study, params_digest
from harness.signals import build_events, compute_yardstick

MNQ = load_instrument("MNQ")
ARMS = list(strategy.PARAM_GRID)
SHA = "0" * 40                                          # stands in for a committed code version
SYNTHETIC_ERAS = {"era_a": ("2023-11-15", "2023-12-29"), "era_b": ("2024-01-02", "2024-02-29")}
SYNTHETIC_WARMUP = "2023-11-15"
VORB, VBREAK2 = 2, 3


@lru_cache(maxsize=None)
def synthetic_grid(seed: int = 7) -> data.BarGrid:
    """About 200 sessions through the real grid builder: trends, midday reversals and chop, plus seeded noise.

    VORB needs 120 completed cash sessions before its first signal, so the eras start in November.
    """
    rng = np.random.default_rng(seed)
    holidays = {"2023-12-25", "2024-01-01"}
    minutes = np.arange(1, data.LAST_M + 1)
    stamps, frames, base = [], [], 16_000.0
    for day in pd.bdate_range("2023-05-15", "2024-02-29"):
        iso = day.strftime("%Y-%m-%d")
        if iso in holidays:
            continue
        kind = rng.choice(["trend", "reversal", "chop"], p=[0.70, 0.15, 0.15])
        side = rng.choice([-1.0, 1.0], p=[0.3, 0.7])
        knots = {"trend": [0, 0, 0, 200, 420, 430], "reversal": [0, 0, 0, 210, 60, 40], "chop": [0] * 6}[kind]
        path = base + side * np.interp(minutes, [1, 930, 946, 1095, 1290, 1380], knots)
        close = path + np.where(minutes < 931, 4.0, 9.0) * rng.standard_normal(minutes.size)
        close = np.round(close * 4) / 4
        opened = np.concatenate([[close[0]], close[:-1]])
        wick = np.round(rng.uniform(0.25, 5.0, minutes.size) * 4) / 4
        keep = minutes <= data.cme_session_end(iso)
        frames.append(pd.DataFrame({
            "open": opened, "high": np.maximum(opened, close) + wick, "low": np.minimum(opened, close) - wick,
            "close": close, "volume": np.full(minutes.size, 100.0)})[keep])
        stamps.append((day - pd.Timedelta(hours=7) + pd.to_timedelta(minutes, unit="min"))[keep])
        base = float(close[keep][-1])
    return data.build_grid(pd.DatetimeIndex(np.concatenate([s.values for s in stamps])),
                           pd.concat(frames, ignore_index=True), "synthetic", data.RESEARCH)


def tape(*trades: tuple[int, float, float], days: int = 1) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The same trades each day as (sleeve, stop points, gross points), each closed before the next decision."""
    E, P = [], []
    for d in range(days):
        for k, (sleeve, stop, points) in enumerate(trades):
            E.append((d, 960 + 30 * k, sleeve, 1, 0, 0, 0))
            P.append((stop, 980 + 30 * k, points, 2, 0, 0))
    eo = np.arange(days + 1, dtype=np.int64) * len(trades)
    return eo, np.array(E, dtype=np.float64), np.array(P, dtype=np.float64)


def policies() -> dict[str, FleetPolicy]:
    arms, _ = lucid_bridge.resolve_arm_policies(strategy.PARAM_GRID, arm_policies=strategy.ARM_POLICIES)
    return {"incumbent_v9": lucid_bridge.lucid_phase1_policy(), **arms}


def by_arm(day_tape, state: _Account) -> dict[str, tuple]:
    eo, E, P = day_tape
    return {arm: _funded_day(0, eo, E, P, state, policy)[:3] for arm, policy in policies().items()}


class CausalityTests(unittest.TestCase):
    def test_every_arm_passes_both_probe_families(self):
        grid = synthetic_grid()
        self.assertTrue(grid.is_shortened.any())
        for arm, params in strategy.PARAM_GRID.items():
            with self.subTest(arm):
                receipt = lucid_bridge.verify_causality_suite(grid, MNQ, strategy.generate_events, params)
                self.assertGreaterEqual(receipt["perturbation_probes"], 5)
                self.assertGreaterEqual(receipt["nan_truncated_probes"], 5)

    def test_the_incumbent_tape_the_policies_act_on_is_causal(self):
        """An empty event list passes trivially, so probe the VORB + VBreak2 decisions as well."""
        def incumbent(grid, instrument, params):
            return build_events(grid)[1].astype(np.int64)

        sleeves = incumbent(synthetic_grid(), MNQ, {})[:, 2]
        self.assertGreater((sleeves == VORB).sum(), 20)
        self.assertGreater((sleeves == VBREAK2).sum(), 20)
        lucid_bridge.verify_causality_suite(synthetic_grid(), MNQ, incumbent, {})

    def test_the_suite_rejects_peeking_strategies(self):
        def reads_a_later_close(grid, instrument, params):
            return np.array([(d, 960, 1, 1, 1 + int(np.nan_to_num(grid.C[d, 1000])) % 97, 0, 1100)
                             for d in range(len(grid.days))], dtype=np.int64)

        def checks_that_the_exit_bar_exists(grid, instrument, params):
            return np.array([(d, 960, 1, 1, 40, 0, 1100) for d in range(len(grid.days))
                             if np.isfinite(grid.C[d, 1100])], dtype=np.int64).reshape(-1, 7)

        grid = synthetic_grid()
        with self.assertRaisesRegex(AssertionError, "Look-ahead"):
            lucid_bridge.verify_causality_suite(grid, MNQ, reads_a_later_close, {})
        # Moving later bars does not expose this one. Removing them does.
        assert_causal_strategy(grid, MNQ, checks_that_the_exit_bar_exists, {}, probe_day=60, probe_m=960)
        with self.assertRaisesRegex(AssertionError, "Truncated-future"):
            lucid_bridge.verify_causality_suite(grid, MNQ, checks_that_the_exit_bar_exists, {})

    def test_the_cap_switch_uses_only_settled_history(self):
        """Changing every later session leaves the account's state through day 3 untouched."""
        eo, E, P = tape((VORB, 60.0, 120.0), (VBREAK2, 40.0, 80.0), days=8)
        later = P.copy()
        later[eo[4]:, 2] = -later[eo[4]:, 0]
        for arm, policy in policies().items():
            states = []
            for paths in (P, later):
                state = _Account(3000.0, 100.0, 0.0, 240.0, 0, 0)
                for d in range(4):
                    state = _funded_day(d, eo, E, paths, state, policy)[0]
                states.append(state)
            self.assertEqual(*states, arm)


class PolicyArithmeticTests(unittest.TestCase):
    """Worked by hand at $2 modeled and $1 verified cost per micro, $2 per point.

    Micros = floor(risk fraction * room / (2 * stop points)), and room = cash - floor.
    """

    P1_CLIMB = _Account(3000.0, 100.0, 0.0, 240.0, 0, 0)    # floor locked, no payout yet
    AFTER_P1 = _Account(3000.0, 100.0, 2000.0, 240.0, 1, 0)  # the same book after one payout

    def test_1_arms_emit_no_events_and_keep_the_incumbent_tape(self):
        grid = synthetic_grid()
        A = compute_yardstick(grid)
        incumbent = lucid_bridge.build_phase1_tape(grid, A, None, mode="incumbent")
        for arm, params in strategy.PARAM_GRID.items():
            events = strategy.generate_events(grid, MNQ, params)
            self.assertEqual((events.shape, events.dtype), ((0, 7), np.dtype(np.int64)))
            composite = lucid_bridge.build_phase1_tape(grid, A, events, mode=strategy.STUDY_MODE)
            for ours, theirs in zip(composite[:3], incumbent[:3]):
                np.testing.assert_array_equal(ours, theirs, arm)
            self.assertEqual(composite[3], {2: "VORB", 3: "VBreak2"})

    def test_2_only_the_p1_cap_differs_from_the_incumbent(self):
        incumbent = lucid_bridge.lucid_phase1_policy()
        self.assertEqual((incumbent.f_day_cap_p1, incumbent.f_day_cap_repeat), (300.0, 300.0))
        for arm in ARMS:
            policy = policies()[arm]
            changed = {f for f in FleetPolicy._fields
                       if not np.array_equal(getattr(policy, f), getattr(incumbent, f))}
            self.assertEqual(changed, {"f_day_cap_p1"}, arm)
            self.assertEqual(policy.f_day_cap_p1, strategy.PARAM_GRID[arm]["f_day_cap_p1"])

    def test_3_the_lift_applies_before_payout_1_and_never_after(self):
        # VORB: room 2,900, 10% = 290, risk 120, 2 micros, +120 pts: +476 modeled, +478 verified. That is over 300.
        # VBreak2: room 3,376, 337.6 / 80 = 4 micros, +80 pts: +636 verified.
        day = tape((VORB, 60.0, 120.0), (VBREAK2, 40.0, 80.0))
        before, after = by_arm(day, self.P1_CLIMB), by_arm(day, self.AFTER_P1)
        self.assertEqual(before["incumbent_v9"][1], 478.0)
        for arm in ARMS:
            self.assertEqual(before[arm][1], 478.0 + 636.0, arm)
        self.assertEqual({net for _, net, _ in after.values()}, {478.0})

    def test_4_each_looser_cap_admits_exactly_one_more_trade(self):
        # Modeled day P&L after each trade: 396, 708, 1,020, 1,332, 1,722, on 2, 4, 4, 4 and 5 micros.
        day = tape((VORB, 60.0, 100.0), *[(VBREAK2, 40.0, 40.0)] * 4)
        got = by_arm(day, self.P1_CLIMB)
        self.assertEqual({arm: net for arm, (_, net, _) in got.items()},
                         {"incumbent_v9": 398.0, "p1cap_0600": 714.0, "p1cap_0900": 1030.0,
                          "p1cap_1200": 1346.0, "p1cap_off": 1741.0})
        # Only the uncapped day reaches 4,600. The modeled book is the lower one: 4,722 - 2,100 - 2,000 = 622.
        self.assertEqual({arm: amount for arm, (_, _, amount) in got.items() if amount}, {"p1cap_off": 622.0})
        self.assertEqual((got["p1cap_off"][0].paid, got["p1cap_off"][0].cash), (1, 4741.0 - 622.0))

    def test_5_the_extra_trade_can_lose_and_then_the_lift_costs_money(self):
        # Four micros stopped at -40 pts give back 4 * (80 + 1) = 324 of the 478.
        got = by_arm(tape((VORB, 60.0, 120.0), (VBREAK2, 40.0, -40.0)), self.P1_CLIMB)
        self.assertEqual(got["incumbent_v9"][1], 478.0)
        self.assertEqual({got[arm][1] for arm in ARMS}, {154.0})

    def test_6_a_first_win_under_300_is_treated_alike_by_every_arm(self):
        # A new account: room 2,000, 7.5% = 150, 1 micro, +238 modeled. Every arm then takes VBreak2 on 2 micros.
        got = by_arm(tape((VORB, 60.0, 120.0), (VBREAK2, 40.0, 80.0)), _Account(0.0, -2000.0, 0.0, 0.0, 0, 0))
        self.assertEqual({net for _, net, _ in got.values()}, {239.0 + 318.0})

    def test_7_an_uncapped_day_can_trip_the_40_percent_rule(self):
        # From 2,500, five full wins make 3,022. Cash of 5,522 clears 4,600, but 3,022 > 40% * 5,522 = 2,208.80.
        day = tape((VORB, 60.0, 120.0), *[(VBREAK2, 40.0, 80.0)] * 4)
        got = by_arm(day, _Account(2500.0, 100.0, 0.0, 240.0, 0, 0))
        self.assertEqual({arm: (net, amount) for arm, (_, net, amount) in got.items()},
                         {"incumbent_v9": (478.0, 0.0), "p1cap_0600": (955.0, 0.0), "p1cap_0900": (955.0, 0.0),
                          "p1cap_1200": (1591.0, 0.0), "p1cap_off": (3022.0, 0.0)})
        self.assertGreater(got["p1cap_off"][0].cash, 4600.0)

    def test_8_the_40_percent_rule_can_never_delay_payout_1_at_600_or_900(self):
        """Worst case without a gap through the target: P&L just under the cap, then one full-size 2R win.

        Sweeps the opening cash and the first win. At 1,200 some of those days do delay the payout, and test 7 has
        a longer uncapped one.
        """
        delayed = dict.fromkeys(ARMS, 0)
        for opening in (*range(100, 4600, 50), 4599):
            floor = min(opening - 2000.0, 100.0)
            for first in (*range(0, 1200, 60), 599, 899, 1199):
                # A one-point stop always sizes 40 micros, so these points book exactly `first` modeled dollars.
                day = tape((VORB, 1.0, (first / 40 + 2.0) / 2.0), (VBREAK2, 10.0, 20.0))
                for arm, (state, net, amount) in by_arm(
                        day, _Account(float(opening), floor, 0.0, 0.0, 0, 0)).items():
                    if arm in delayed and net > 0.40 * max(4600.0, state.cash + amount) + 1e-9:
                        delayed[arm] += 1
        self.assertEqual((delayed["p1cap_0600"], delayed["p1cap_0900"]), (0, 0))
        self.assertGreater(delayed["p1cap_1200"], 0)

    def test_9_hand_worked_sessions_to_payout_1(self):
        # Winning days of VORB +120 (60 stop) then VBreak2 +80 (40 stop). End-of-day verified cash:
        #   v9   557 1114 1671 2228 2785 3263 3741 4458 5175  paid on day 9
        #   600  557 1114 1671 2228 2785 3740 4457 5174       paid on day 8
        #   900  557 1114 1671 2228 2785 3740 5252            paid on day 7, as at 1,200 and uncapped
        eo, E, P = tape((VORB, 60.0, 120.0), (VBREAK2, 40.0, 80.0), days=30)
        arms = policies()
        sessions = {arm: int(run_study.p1_lives(np.array([0]), 30, eo, E, P, policy, arms["incumbent_v9"])[0, 0])
                    for arm, policy in arms.items()}
        self.assertEqual(sessions, {"incumbent_v9": 9, "p1cap_0600": 8, "p1cap_0900": 7,
                                    "p1cap_1200": 7, "p1cap_off": 7})

    def test_10_a_faster_payout_1_opens_the_other_four_slots_sooner(self):
        """The first payout settles two sessions later and releases slot 2. Evaluations here pass on launch day.

        So Payout 1 falls on session index 9, 8 or 7 and slot 2 is bought on index 11, 10 or 9.
        """
        eo, E, P = tape((VORB, 60.0, 120.0), (VBREAK2, 40.0, 80.0), days=30)
        blank = np.zeros((30, 1381))
        passes = EvalOutcomes(np.tile([3025.0, -2000.0, 1.0], (30, 1)), blank, blank, blank, blank,
                              np.full(30, 1380, dtype=np.int64), np.full((len(E), 2), -1.0), np.zeros(4), np.zeros(4),
                              False, 1.0, 2.0, True, True, np.ones(len(E), dtype=np.int8),
                              np.full(len(E), -1, dtype=np.int64))
        fee = FLEET_COLUMNS.index("total_eval_fees")
        bought = {arm: [round(simulate_fleet_path(np.arange(h), np.ones(30), eo, E, P, passes, policy)[fee] / 156.10)
                        for h in (9, 10, 11, 12)]
                  for arm, policy in policies().items()}
        self.assertEqual(bought, {"incumbent_v9": [1, 1, 1, 2], "p1cap_0600": [1, 1, 2, 2],
                                  "p1cap_0900": [1, 2, 2, 2], "p1cap_1200": [1, 2, 2, 2], "p1cap_off": [1, 2, 2, 2]})


class ContractTests(unittest.TestCase):
    def test_study_budget_and_thresholds(self):
        self.assertEqual(strategy.STUDY_MODE, "composite")
        self.assertEqual(sorted(strategy.GRID_LAYOUT), sorted(ARMS))
        self.assertLessEqual(len(ARMS), 4)
        self.assertEqual({k for p in strategy.PARAM_GRID.values() for k in p}, {"f_day_cap_p1"})
        # Ordered from tight to loose, with 0 read as no cap.
        caps = [strategy.PARAM_GRID[a]["f_day_cap_p1"] or np.inf for a in strategy.GRID_LAYOUT]
        self.assertEqual(caps, [600.0, 900.0, 1200.0, np.inf])
        self.assertEqual(strategy.THRESHOLDS, {"delta_min": 500.0, "max_ruin_prob": 0.05, "max_outlay": 4500.0})
        for policy in strategy.ARM_POLICIES.values():
            self.assertEqual({k: v for k, v in policy.items() if k != "f_day_cap_p1"}, strategy.FIXED)
        np.testing.assert_array_equal(strategy.FIXED["reserves_5"], lucid_bridge.UNMODIFIED_V9_RESERVES)

    def test_reservation_round_trip(self):
        """Host path: JSON on the command line, reserve, read back. The digest must survive all of it."""
        with tempfile.TemporaryDirectory() as tmp:
            reg = Phase1Registry(Path(tmp) / "registry" / "phase1_lucid_mnq.jsonl")
            reg.init()
            row = reserve(reg, Path(tmp) / "trials.jsonl")
            rebuilt = lucid_bridge.build_policy_reservation_payload(
                strategy.PARAM_GRID, strategy.GRID_LAYOUT, strategy.STUDY_MODE,
                arm_policies=strategy.ARM_POLICIES, fixed=strategy.FIXED)
            stored = reg.get_open_reservation(row["reservation_id"])
            self.assertEqual({params_digest(p) for p in (strategy.RESERVATION_PARAMS, rebuilt, stored["params"])},
                             {row["params_hash"]})
            self.assertEqual(stored["mechanism_key"], strategy.MECHANISM_KEY)
            self.assertNotIn(strategy.MECHANISM_KEY, reg.status()["closed_families"])
            with self.assertRaisesRegex(ValueError, "Duplicate cell"):
                reserve(reg, Path(tmp) / "other.jsonl")
            reg.verify_chain()

    def test_mechanism_key_is_new_in_the_host_registry(self):
        path = data.STATE_ROOT / "registry" / "phase1_lucid_mnq.jsonl"
        if not path.is_file():
            self.skipTest("host registry is not mounted")
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        used = {r["mechanism_key"] for r in rows if r["event"] == "RESERVE" and r["pack_id"] != strategy.PACK_ID}
        self.assertNotIn(strategy.MECHANISM_KEY, used | set(rows[0]["closed_families"]))


def reserve(reg: Phase1Registry, ledger: Path) -> dict:
    return reg.reserve(strategy.MECHANISM_KEY, json.loads(json.dumps(strategy.RESERVATION_PARAMS)),
                       pack_id=strategy.PACK_ID, dataset_hashes={"synthetic": "0" * 64}, code_version=SHA,
                       slot=1, pack_ledger_path=ledger, **strategy.THRESHOLDS)


@contextlib.contextmanager
def host_reservation():
    """A temp state folder with one open reservation, and the environment that sandbox.sh would set."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        reg = Phase1Registry(root / "registry" / "phase1_lucid_mnq.jsonl")
        reg.init()
        row = reserve(reg, root / "ledger" / "trials.jsonl")
        with mock.patch.dict(os.environ, {
                "HARNESS_STATE": tmp, "HARNESS_STUDY_S": str(row["study_s"]), "HARNESS_CODE_VERSION": SHA,
                "HARNESS_RESERVATION_ID": row["reservation_id"]}):
            yield root, row


SMALL = dict(eras=SYNTHETIC_ERAS, warmup_end_date=SYNTHETIC_WARMUP, B=4, horizon=20, blocks=(5,),
             allow_small_b_synthetic=True)


class EndToEndTests(unittest.TestCase):
    def run_small(self, root: Path, study_s: int, **changes):
        kwargs = dict(study_s=study_s, ledger_path=root / "ledger" / "trials.jsonl", mode=strategy.STUDY_MODE,
                      secondary_grid=synthetic_grid(11), incumbent_descendant=True,
                      arm_policies=strategy.ARM_POLICIES, report_out=root / "reports" / "decision.md",
                      physics_path=root / "absent.json", **strategy.THRESHOLDS, **SMALL)
        return lucid_bridge.run_phase1_lucid_study(
            "synthetic-e2e", synthetic_grid(), strategy.generate_events, strategy.PARAM_GRID, strategy.GRID_LAYOUT,
            **{**kwargs, **changes})

    def test_reserved_study_writes_a_verified_ledger_and_report(self):
        with host_reservation() as (root, row):
            result = self.run_small(root, row["study_s"])
            ledger = root / "ledger" / "trials.jsonl"
            self.assertEqual(stats.TrialLedger(ledger).verify_chain(), result["ledger_head"])
            rows = [json.loads(line) for line in ledger.read_text(encoding="utf-8").splitlines()]
            self.assertEqual([r["status"] for r in rows], ["GENESIS"] + ["PRE_REGISTERED"] * 4 + ["COMPLETED"] * 4)
            self.assertEqual(rows[0]["n_trials"], 113_231)
            self.assertEqual(rows[-1]["n_trials"], sum(PRIOR_MNQ_TRIALS.values()) + 4)
            report = (root / "reports" / "decision.md").read_text(encoding="utf-8")
            for text in ("## Effective Funded Policies", "$600.00", "$900.00", "$1,200.00", "off (0)",
                         result["ledger_head"], *ARMS):
                self.assertIn(text, report)
            # The policies must reach the scorer. If arm_policies were dropped, every gain would be zero.
            gains = {arm: [abs(r["delta_vs_inc"]) for r in result["rows"] if r["arm"] == arm] for arm in ARMS}
            for arm in ARMS:
                self.assertGreater(max(gains[arm]), 0.0, arm)

    def test_a_policy_that_was_not_reserved_is_refused_before_any_trial(self):
        with host_reservation() as (root, row):
            changed = {**strategy.ARM_POLICIES,
                       "p1cap_0600": {**strategy.ARM_POLICIES["p1cap_0600"], "f_day_cap_p1": 700.0}}
            with self.assertRaisesRegex(ValueError, "disagree with open reservation"):
                self.run_small(root, row["study_s"], arm_policies=changed)
            with self.assertRaisesRegex(ValueError, "thresholds disagree"):
                self.run_small(root, row["study_s"], max_outlay=5000.0)
            self.assertFalse((root / "ledger" / "trials.jsonl").exists())


class RunStudyTests(unittest.TestCase):
    def test_main_sends_the_contracted_arguments_and_prints_one_json_document(self):
        real, sent = lucid_bridge.run_phase1_lucid_study, {}

        def small_study(*args, **kwargs):
            sent.update(inspect.signature(real).bind(*args, **kwargs).arguments)
            return real(*args, **{**kwargs, **SMALL, "ledger_path": root / "ledger" / "trials.jsonl",
                                  "report_out": root / "reports" / "decision.md"})

        out = io.StringIO()
        small_timing = mock.patch.object(
            run_study, "p1_timing", lambda grid, real_timing=run_study.p1_timing: real_timing(
                grid, SYNTHETIC_ERAS, warmup_end_date=SYNTHETIC_WARMUP, horizon=30))
        with host_reservation() as (root, row), small_timing, contextlib.redirect_stdout(out), \
                mock.patch.object(data, "load_unadj_dev", synthetic_grid), \
                mock.patch.object(data, "load_nt_backadj", lambda mode: synthetic_grid(11)), \
                mock.patch.object(lucid_bridge, "run_phase1_lucid_study", small_study):
            self.assertEqual(run_study.main(), 0)
        printed = json.loads(out.getvalue())

        self.assertEqual(sent["B"], min_bootstrap_for_study(row["study_s"]))
        self.assertEqual(sent["blocks"], (21, 63))
        self.assertEqual(sent["warmup_end_date"], "2020-05-26")
        self.assertEqual(sent["eras"], {"era_2020_2023": ("2020-05-26", "2023-12-31"),
                                        "era_2024_2026": ("2024-01-01", "2026-07-31")})
        self.assertIs(sent["incumbent_descendant"], True)
        self.assertIs(sent["arm_policies"], strategy.ARM_POLICIES)
        self.assertEqual({k: sent[k] for k in strategy.THRESHOLDS}, strategy.THRESHOLDS)
        self.assertEqual(sent["report_out"], run_study.PACK / "reports" / "decision.md")
        self.assertEqual(sent["ledger_path"], run_study.PACK / "ledger" / "trials.jsonl")
        self.assertIsNotNone(sent["secondary_grid"])

        self.assertEqual(list(printed["arms"]), ARMS)
        self.assertEqual(printed["mechanism_key"], strategy.MECHANISM_KEY)
        timing = printed["p1_timing_descriptive"]
        self.assertNotIn("error", timing)
        self.assertEqual(set(timing["era_a"]["arms"]), {"incumbent_v9", *ARMS})
        self.assertEqual(timing["era_a"]["arms"]["incumbent_v9"]["changed_sessions_per_life"], 0.0)

    def test_study_ten_needs_1100_resamples(self):
        self.assertEqual(min_bootstrap_for_study(10), 1100)
        self.assertLessEqual(1 / 1101, 0.10 / 110)

    def test_main_refuses_to_run_without_a_host_study_number(self):
        with mock.patch.dict(os.environ, {"HARNESS_STUDY_S": ""}), \
                mock.patch.object(data, "load_unadj_dev", side_effect=AssertionError("bars were opened")):
            with self.assertRaisesRegex(SystemExit, "HARNESS_STUDY_S"):
                run_study.main()


if __name__ == "__main__":
    unittest.main()
