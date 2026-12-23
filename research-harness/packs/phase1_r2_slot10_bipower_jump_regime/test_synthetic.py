"""Deterministic synthetic checks for the bipower jump-share reversion sleeve. No real bars are read.

    PYTHONPATH=<harness>/src:<this pack> python3 -B -m unittest -v test_synthetic

Hand-worked days are built from one-minute steps in ticks. From 02:00 CT the close alternates by +a on odd minutes and
-a on even ones, so a window holding one shock of K ticks has, up to the tiny log curvature,

    RV = 59 a^2 + K^2      BV = (pi / 2) * (57 a^2 + 2 a K)      ATR = (59 a + K) / 60
"""
from __future__ import annotations

from contextlib import redirect_stdout
import io
import json
import math
import os
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest import mock

import numpy as np

from harness import data, fleet_sim, lucid_bridge, registry
from harness.gate_b_verify import _sanitize_text
from harness.instruments import load_instrument
from harness.optimizer import GENERIC_EVENT_COLUMNS, assert_causal_strategy, simulate_generic_trades
from harness.stats import TrialLedger

import run_study
import strategy

TICK = 0.25
BASE_T = 40_000                                         # 10,000.00 in ticks
MNQ = load_instrument("MNQ")
LAST = data.LAST_M
PACK_ID = "phase1_r2_slot10_bipower_jump_regime"
SMALL_ERAS = {"era_a": ("2023-11-27", "2023-12-29"), "era_b": ("2024-01-02", "2024-02-23")}
SHA = "a" * 40


def build(dates: list[str], closes_t: np.ndarray) -> data.BarGrid:
    """A grid whose bars open at the previous close and span exactly open to close."""
    nd = len(dates)
    C = closes_t.astype(np.float64) * TICK
    O = np.empty_like(C)                                # noqa: E741
    O[:, 1:], O[:, 0] = C[:, :-1], np.nan
    H, L = np.fmax(O, C), np.fmin(O, C)
    V = np.full(C.shape, 100.0)
    end = np.array([data.cme_session_end(day) for day in dates], dtype=np.int64)
    for bars in (O, H, L, C, V):
        bars[:, 0] = np.nan
        for d in range(nd):
            bars[d, end[d] + 1:] = np.nan
    days = np.array(dates, dtype="datetime64[D]").astype(np.int64)
    return data.BarGrid(days, list(dates), O, H, L, C, V, ref=np.ones(nd, dtype=np.int64), session_end=end,
                        is_shortened=end <= data.CASH_LAST_M, dataset_id="synthetic")


def day_path(a: int, shocks: dict[int, int]) -> np.ndarray:
    """Closes in ticks: flat to 02:00 CT, then alternating steps with `shocks` replacing the step of their minute."""
    step = np.zeros(LAST + 1, dtype=np.int64)
    m = np.arange(LAST + 1)
    step[541:] = np.where(m[541:] % 2 == 1, a, -a)
    for minute, ticks in shocks.items():
        step[minute] = ticks
    return BASE_T + np.cumsum(step)


def one_day(a: int, shocks: dict[int, int], date: str = "2024-01-10") -> data.BarGrid:
    return build([date], day_path(a, shocks)[None, :])


def events(grid: data.BarGrid, arm: str = "rj234_ret100") -> list[tuple[int, ...]]:
    return [tuple(int(v) for v in row) for row in strategy.generate_events(grid, MNQ, strategy.PARAM_GRID[arm])]


def weekdays(first: str, last: str) -> list[str]:
    cal = data.load_calendar("cme_equity_index")
    span = np.arange(np.datetime64(first), np.datetime64(last) + 1)
    return [str(d) for d in span if np.is_busday(d) and str(d) not in cal.full_holidays]


def random_grid(seed: int = 7) -> data.BarGrid:
    """77 sessions with two half-days, stochastic bars and a partly reversing shock on two sessions in three."""
    dates = weekdays("2023-11-06", "2024-02-23")
    rng = np.random.default_rng(seed)
    step = np.rint(rng.normal(0.0, 9.0, size=(len(dates), LAST + 1))).astype(np.int64)
    step[:, 931:] = np.rint(step[:, 931:] * 2.5).astype(np.int64)
    for d in range(len(dates)):
        if d % 3 == 2:
            continue
        m, size = int(rng.integers(610, 830)), int(rng.integers(90, 260)) * int(rng.choice((-1, 1)))
        step[d, m] = size
        step[d, m + 1:m + 21] -= int(round(size * 0.02))
    return build(dates, BASE_T + np.cumsum(step, axis=1))


def shifted(grid: data.BarGrid) -> data.BarGrid:
    """The same bars 1,500 points higher, the way a back-adjusted series sits above the contract that traded."""
    return replace(grid, O=grid.O + 1500.0, H=grid.H + 1500.0, L=grid.L + 1500.0, C=grid.C + 1500.0,
                   dataset_id="synthetic_shifted")


def reserve(state: Path, params) -> tuple[registry.Phase1Registry, dict]:
    reg = registry.Phase1Registry(state / "registry" / "phase1_lucid_mnq.jsonl")
    row = reg.reserve(strategy.MECHANISM_KEY, params, pack_id=PACK_ID, dataset_hashes={"synthetic": "0" * 64},
                      code_version=SHA, slot=10, pack_ledger_path=state / "ledger" / "trials.jsonl",
                      **strategy.THRESHOLDS)
    return reg, row


def host_env(state: Path, row: dict) -> dict[str, str]:
    """What sandbox.sh exports to a reserved sweep."""
    return {"HARNESS_STATE": str(state), "HARNESS_RESERVATION_ID": row["reservation_id"],
            "HARNESS_STUDY_S": str(row["study_s"]), "HARNESS_CODE_VERSION": SHA}


class MeasureTests(unittest.TestCase):
    def test_bipower_split_matches_the_formula_and_a_brute_force_window(self):
        a, K = 8, 84
        grid = one_day(a, {700: -K})
        f = strategy._window_features(grid)
        k = 701 - strategy.FIXED["first_dec_m"]
        rv, bv = 59 * a**2 + K**2, math.pi / 2 * (57 * a**2 + 2 * a * K)
        self.assertAlmostEqual(f["rj"][0, k], 1 - bv / rv, delta=2e-3)
        self.assertAlmostEqual(f["atr"][0, k] / TICK, (59 * a + K) / 60, places=9)
        self.assertEqual(f["age"][0, k], 1)

        noisy = random_grid()
        g = strategy._window_features(noisy)
        rng = np.random.default_rng(1)
        for d, m in zip(rng.integers(0, len(noisy.dates), 60), rng.integers(600, 841, 60)):
            r = np.diff(np.log(noisy.C[d, m - 60:m + 1]))
            self.assertEqual(len(r), 60)
            self.assertAlmostEqual(g["rj"][d, m - 600], strategy.jump_share(r)[2], places=9)

    def test_thresholds_are_the_99_and_999_critical_values(self):
        scale = math.sqrt((math.pi**2 / 4 + math.pi - 5) / strategy.FIXED["window_returns"])
        self.assertAlmostEqual(2.32635 * scale, 0.234, delta=5e-4)
        self.assertAlmostEqual(3.09023 * scale, 0.311, delta=5e-4)

    def test_back_adjustment_shift_leaves_decisions_alone(self):
        grid = random_grid()
        raw, adj = (strategy.generate_events(g, MNQ, strategy.PARAM_GRID["rj234_ret100"]) for g in (grid, shifted(grid)))
        self.assertGreater(len(raw), 20)
        np.testing.assert_array_equal(raw, adj)


class HandWorkedSignalTests(unittest.TestCase):
    """Every expected row is worked out by hand from the step pattern."""

    def test_down_shock_is_bought_at_the_first_close_that_stops_falling(self):
        # K = 400, a = 8. Decision 701. ATR = (472 + 400) / 60 = 14.53, 3 ATR = 43.6 -> 44. Displacement 400 - 8 = 392.
        grid = one_day(8, {700: -400})
        self.assertEqual(events(grid, "rj311_ret100"), [(0, 701, 1, 1, 44, 392, 928)])
        self.assertEqual(events(grid, "rj311_ret050"), [(0, 701, 1, 1, 44, 196, 928)])

    def test_up_shock_is_sold(self):
        self.assertEqual(events(one_day(8, {701: 400})), [(0, 702, 1, -1, 44, 392, 928)])

    def test_axis_one_separates_a_marginal_jump(self):
        # K = 84: RJ = 1 - 1.5708 * (57 + 21) / (59 + 110.25) = 0.276. 3 ATR = 27.8 -> the 40-tick floor.
        grid = one_day(8, {700: -84})
        self.assertEqual(events(grid, "rj234_ret050"), [(0, 701, 1, 1, 40, 38, 928)])
        self.assertEqual(events(grid, "rj311_ret050"), [])

    def test_same_move_without_a_jump_is_left_alone(self):
        # 400 ticks in fifty equal steps: RV = 60 * 64, BV = (pi / 2) * 59 * 64, so RJ = 0. A continuous trend.
        self.assertEqual(events(one_day(8, {m: -8 for m in range(680, 730)})), [])

    def test_waits_out_an_extension_but_not_past_five_minutes(self):
        # 701 extends by 8, 702 turns: decision 702, displacement 400 + 8 - 8 = 400, ATR unchanged.
        self.assertEqual(events(one_day(8, {700: -400, 701: -8, 702: 8})), [(0, 702, 1, 1, 44, 400, 928)])
        gradual = {700: -400, **{m: -8 for m in range(701, 707)}, 707: 8}
        self.assertEqual(events(one_day(8, gradual)), [])

    def test_no_trade_once_the_price_is_back(self):
        self.assertEqual(events(one_day(8, {700: -400, 701: 368})), [])     # 32 ticks left, below the 40 minimum

    def test_decision_window_and_one_trade_per_session(self):
        self.assertEqual(events(one_day(8, {838: -400})), [(0, 839, 1, 1, 44, 392, 928)])
        self.assertEqual(events(one_day(8, {840: -400})), [])               # its first turn is 07:01 CT
        self.assertEqual(events(one_day(8, {870: -400})), [])               # the 08:30 ET release bar
        twice = one_day(8, {700: -400, 800: -900})
        self.assertEqual([e[1] for e in events(twice)], [701])

    def test_missing_bar_in_the_window_blocks_the_trade(self):
        grid = one_day(8, {700: -400})
        for bars in (grid.O, grid.H, grid.L, grid.C, grid.V):
            bars[0, 660] = np.nan
        self.assertEqual(events(grid), [])

    def test_short_session_exits_at_its_own_close(self):
        # Good Friday with a payrolls release: the exchange closes at 08:15 CT, minute 915.
        self.assertEqual(events(one_day(8, {700: -400}, "2021-04-02")), [(0, 701, 1, 1, 44, 392, 915)])

    def test_never_overlaps_the_incumbent(self):
        grid = random_grid()
        ev = strategy.generate_events(grid, MNQ, strategy.PARAM_GRID["rj234_ret100"])
        checked = lucid_bridge.validate_generic_events(ev, grid)
        self.assertEqual(checked.dtype, np.int64)
        self.assertEqual(checked.shape[1], len(GENERIC_EVENT_COLUMNS))
        self.assertTrue((ev[:, 1] >= 600).all() and (ev[:, 1] <= 840).all())
        self.assertTrue((ev[:, 6] <= np.minimum(928, grid.session_end[ev[:, 0]])).all())
        self.assertLess(int(ev[:, 6].max()), 944)                           # VORB can first decide at 944
        self.assertEqual(len(np.unique(ev[:, 0])), len(ev))


class HandWorkedFillTests(unittest.TestCase):
    """The pre-jump close is BASE_T + 8, so the close of 701, and the fill at the 702 open, is X = BASE_T + 8 - 392.

    Stop 44 ticks, half-way target 196 ticks.
    """

    X = (BASE_T - 384) * TICK

    def trade(self, edit=None, date: str = "2024-01-10", stop_first: bool = True) -> tuple[float, int, int, bool]:
        grid = one_day(8, {700: -400}, date)
        if edit:
            edit(grid, self.X)
        ev = strategy.generate_events(grid, MNQ, strategy.PARAM_GRID["rj311_ret050"])
        p = simulate_generic_trades(grid.O, grid.H, grid.L, grid.C, grid.session_end, ev, TICK, 0.0,
                                    np.zeros((1, 2)), False, stop_first, False)[0]
        self.assertEqual((p[0], p[2]), (1.0, self.X))
        return p[4], int(p[5]), int(p[1]), bool(p[7])

    def test_target_stop_gap_ambiguous_timed_and_half_day(self):
        def target(g, x): g.H[0, 710] = x + 197 * TICK                      # noqa: E704
        def touch(g, x): g.H[0, 710] = x + 196 * TICK                       # noqa: E704
        def stop(g, x): g.L[0, 710] = x - 44 * TICK                         # noqa: E704
        def gap(g, x): g.O[0, 710], g.L[0, 710] = x - 60 * TICK, x - 60 * TICK   # noqa: E704
        def both(g, x): target(g, x), stop(g, x)                            # noqa: E704

        self.assertEqual(self.trade(target), (49.0, 2, 710, False))         # +196 ticks
        self.assertEqual(self.trade(touch)[1], 3)                           # touching the limit is not a fill
        self.assertEqual(self.trade(stop), (-11.0, 1, 710, False))          # -44 ticks
        self.assertEqual(self.trade(gap), (-15.0, 1, 710, False))           # filled at the open, 60 ticks down
        self.assertEqual(self.trade(both), (-11.0, 1, 710, True))
        self.assertEqual(self.trade(both, stop_first=False), (49.0, 2, 710, True))
        self.assertEqual(self.trade(), (-2.0, 3, 928, False))               # minute 928 closes one -8 step below X
        self.assertEqual(self.trade(date="2021-04-02"), (0.0, 3, 915, False))


class CausalityTests(unittest.TestCase):
    def test_suite_and_every_decision_boundary(self):
        grid = random_grid()
        self.assertTrue(grid.is_shortened.any())
        for arm, params in strategy.PARAM_GRID.items():
            with self.subTest(arm=arm):
                receipt = lucid_bridge.verify_causality_suite(grid, MNQ, strategy.generate_events, params)
                self.assertGreaterEqual(min(receipt.values()), 5)
                ev = strategy.generate_events(grid, MNQ, params)
                self.assertGreater(len(ev), 10)
                for row in (ev[0], ev[len(ev) // 3], ev[-1]):
                    for m in (row[1] - 1, row[1], row[1] + 1, 927, 928):
                        probe = {"probe_day": int(row[0]), "probe_m": int(m)}
                        assert_causal_strategy(grid, MNQ, strategy.generate_events, params, **probe)
                        lucid_bridge.assert_truncated_future_causal(grid, MNQ, strategy.generate_events, params, **probe)

    def test_peeking_versions_fail(self):
        grid = random_grid()
        params = strategy.PARAM_GRID["rj234_ret100"]

        def reads_next_bar(g, instrument, p):
            ev = strategy.generate_events(g, instrument, p)
            ev[:, 5] = np.rint(np.nan_to_num(g.C[ev[:, 0], ev[:, 1] + 1]) / TICK).astype(np.int64)
            return ev

        def checks_exit_bar_exists(g, instrument, p):
            ev = strategy.generate_events(g, instrument, p)
            return ev[np.isfinite(g.C[ev[:, 0], ev[:, 6]])]

        for peek in (reads_next_bar, checks_exit_bar_exists):
            with self.subTest(peek=peek.__name__), self.assertRaises(AssertionError):
                lucid_bridge.verify_causality_suite(grid, MNQ, peek, params)


class PolicyTests(unittest.TestCase):
    def test_only_the_first_payout_cap_changes(self):
        policies, resolved = lucid_bridge.resolve_arm_policies(strategy.PARAM_GRID, arm_policies=strategy.ARM_POLICIES)
        incumbent = lucid_bridge.lucid_phase1_policy()
        self.assertEqual(set(resolved), set(strategy.PARAM_GRID))
        for policy in policies.values():
            self.assertEqual(policy.n_slots, 5)
            changed = [name for name in policy._fields if name != "reserves_5"
                       and getattr(policy, name) != getattr(incumbent, name)]
            self.assertEqual(changed, ["f_day_cap_p1"])
            self.assertEqual((policy.f_day_cap_p1, policy.f_day_cap_repeat), (0.0, 300.0))
            np.testing.assert_array_equal(policy.reserves_5, incumbent.reserves_5)

    def test_a_morning_win_no_longer_mutes_vorb_before_payout_one(self):
        # Sleeve: 11-point stop, $150 risk budget -> 6 micros, +49 points: 6 * (98 - 1) = $582 (modeled $576 > $300).
        # VORB: 50-point stop, 7.5% of $2,576 -> 1 micro, +20 points: 40 - 1 = $39.
        E = np.array([[0, 701, 4, 1, 44, 196, 928], [0, 950, 2, 1, 0, 0, 0]], dtype=np.float64)
        P = np.array([[11.0, 710, 49.0, 2, 0, 0], [50.0, 990, 20.0, 2, 0, 0]])
        eo = np.array([0, 2])
        arm = lucid_bridge.resolve_arm_policies(strategy.PARAM_GRID, arm_policies=strategy.ARM_POLICIES)[0]["rj311_ret050"]
        capped = fleet_sim._funded_day(0, eo, E, P, fleet_sim._NEW, lucid_bridge.lucid_phase1_policy())
        freed = fleet_sim._funded_day(0, eo, E, P, fleet_sim._NEW, arm)
        self.assertAlmostEqual(capped[1], 582.0)
        self.assertAlmostEqual(freed[1], 621.0)


class StudyTests(unittest.TestCase):
    def test_reservation_round_trip(self):
        # The host passes --params-json, so the payload has to survive JSON with its digest intact.
        wire = json.loads(json.dumps(strategy.RESERVATION_PARAMS))
        with TemporaryDirectory() as tmp:
            reg, row = reserve(Path(tmp), wire)
            rebuilt = lucid_bridge.build_policy_reservation_payload(
                strategy.PARAM_GRID, strategy.GRID_LAYOUT, strategy.STUDY_MODE,
                arm_policies=strategy.ARM_POLICIES, fixed=strategy.FIXED)
            info = reg.get_open_reservation(row["reservation_id"])
            self.assertEqual(info["params_hash"], registry.params_digest(rebuilt))
            self.assertEqual(info["params_hash"], registry.params_digest(info["params"]))
            self.assertEqual(info["mechanism_key"], strategy.MECHANISM_KEY)
            with self.assertRaisesRegex(ValueError, "Duplicate cell"):
                reserve(Path(tmp), wire)
            reg.verify_chain()

            with mock.patch.dict(os.environ, host_env(Path(tmp), row)):
                run_study.check_reservation()
                with mock.patch.dict(strategy.RESERVATION_PARAMS, fixed={**strategy.FIXED, "atr_stop_mult": 2.0}):
                    with self.assertRaisesRegex(SystemExit, "params_hash"):
                        run_study.check_reservation()

    def test_mechanism_is_new_to_the_live_registry(self):
        live = registry.Phase1Registry()
        if not live.path.is_file():
            self.skipTest("host registry not mounted")
        used = {r.get("mechanism_key") for r in live._rows()
                if r.get("pack_id") != PACK_ID}
        self.assertNotIn(registry.normalize_mechanism_key(strategy.MECHANISM_KEY), used)

    def test_preflight_stops_on_a_missing_exit_bar(self):
        grid = one_day(8, {700: -400})
        self.assertEqual(run_study.preflight({"primary": grid})["primary"]["rj311_ret100"], 1)
        grid.C[0, 928] = np.nan
        with self.assertRaisesRegex(SystemExit, "2024-01-10"):
            run_study.preflight({"primary": grid})

    def test_end_to_end_on_a_reserved_synthetic_study(self):
        grid = random_grid()
        with TemporaryDirectory() as tmp:
            state = Path(tmp)
            reg, row = reserve(state, json.loads(json.dumps(strategy.RESERVATION_PARAMS)))
            design = dict(
                study_s=row["study_s"], eras=SMALL_ERAS, warmup_end_date="2023-11-27",
                ledger_path=state / "ledger" / "trials.jsonl", mode=strategy.STUDY_MODE,
                secondary_grid=shifted(grid), blocks=(5,), B=4, horizon=20, incumbent_descendant=True,
                allow_small_b_synthetic=True, report_out=state / "decision.md", **strategy.THRESHOLDS)
            args = ("slot10-synthetic", grid, strategy.generate_events, strategy.PARAM_GRID, strategy.GRID_LAYOUT)
            with mock.patch.dict(os.environ, host_env(state, row)):
                with self.assertRaisesRegex(ValueError, "params_hash"):     # an unreserved policy is refused
                    lucid_bridge.run_phase1_lucid_study(*args, arm_policies=None, **design)
                self.assertFalse((state / "ledger" / "trials.jsonl").exists())         # and leaves no trial behind
                result = lucid_bridge.run_phase1_lucid_study(*args, arm_policies=strategy.ARM_POLICIES, **design)

            self.assertEqual(result["mode"], "composite")
            self.assertEqual(set(result["verdicts"]), set(strategy.PARAM_GRID))
            for arm, eff in result["arm_policies"].items():
                self.assertEqual((eff["f_day_cap_p1"], eff["f_day_cap_repeat"]), (0.0, 300.0))
                self.assertGreater(result["composite_overlap"][arm]["generic_trade_days"], 10)

            prior = sum(registry.PRIOR_MNQ_TRIALS.values())
            self.assertGreaterEqual(prior, 113_231)
            self.assertEqual(TrialLedger(state / "ledger" / "trials.jsonl").verify_chain(), result["ledger_head"])
            rows = [json.loads(line) for line in (state / "ledger" / "trials.jsonl").read_text().splitlines()]
            self.assertEqual([r["status"] for r in rows], ["GENESIS"] + ["PRE_REGISTERED"] * 4 + ["COMPLETED"] * 4)
            self.assertEqual((rows[0]["n_trials"], result["n_trials"]), (prior, prior + 4))

            report = (state / "decision.md").read_text()
            self.assertIn(result["ledger_head"], report)
            for arm in strategy.PARAM_GRID:
                self.assertIn(f"`{arm}`", report)

            reg.complete(row["reservation_id"], "COMPLETED", {"new_trials": 4}, ledger_head=result["ledger_head"])
            reg.verify_chain()


class RunnerTests(unittest.TestCase):
    """run_study.main() with synthetic loaders, small sizes and the real bridge."""

    def test_main_passes_the_contract_to_the_bridge(self):
        self.assertEqual(run_study.ERAS, {"era_2020_2023": ("2020-05-26", "2023-12-31"),
                                          "era_2024_2026": ("2024-01-01", "2026-07-31")})
        self.assertEqual((run_study.WARMUP_END_DATE, run_study.BLOCKS), ("2020-05-26", (21, 63)))
        self.assertEqual(run_study.PACK.name, PACK_ID)
        self.assertEqual(_sanitize_text(f"{PACK_ID}-s10"), f"{PACK_ID}-s10")
        self.assertEqual(registry.min_bootstrap_for_study(10), 1100)

        grid, real, seen = random_grid(), lucid_bridge.run_phase1_lucid_study, {}

        def small(*args, **kwargs):
            seen.update(kwargs)
            return real(*args, **kwargs, horizon=20, allow_small_b_synthetic=True)

        with TemporaryDirectory() as tmp:
            state, out = Path(tmp), io.StringIO()
            _, row = reserve(state, json.loads(json.dumps(strategy.RESERVATION_PARAMS)))
            with (mock.patch.dict(os.environ, host_env(state, row)),
                  mock.patch.multiple(run_study, PACK=state, ERAS=SMALL_ERAS, WARMUP_END_DATE="2023-11-27", BLOCKS=(5,)),
                  mock.patch.object(data, "load_unadj_dev", return_value=grid) as primary,
                  mock.patch.object(data, "load_nt_backadj", return_value=shifted(grid)) as secondary,
                  mock.patch.object(registry, "min_bootstrap_for_study", return_value=4) as min_b,
                  mock.patch.object(lucid_bridge, "run_phase1_lucid_study", side_effect=small),
                  redirect_stdout(out)):
                self.assertEqual(run_study.main(), 0)
            primary.assert_called_once_with()
            secondary.assert_called_once_with("research")
            min_b.assert_called_once_with(row["study_s"])
            self.assertTrue(seen["incumbent_descendant"])
            self.assertEqual(seen["arm_policies"], strategy.ARM_POLICIES)
            self.assertEqual(seen["mode"], "composite")
            self.assertEqual({k: seen[k] for k in strategy.THRESHOLDS}, strategy.THRESHOLDS)

            summary = json.loads(out.getvalue())
            self.assertEqual(set(summary["verdicts"]), set(strategy.PARAM_GRID))
            self.assertEqual(len(summary["delta_vs_inc_per_year"]), 8)      # four arms, two eras
            self.assertEqual(summary["events"]["primary"], summary["events"]["secondary"])
            self.assertEqual(TrialLedger(state / "ledger" / "trials.jsonl").verify_chain(), summary["ledger_head"])
            self.assertTrue((state / "reports" / "decision.md").is_file())


if __name__ == "__main__":
    unittest.main()
