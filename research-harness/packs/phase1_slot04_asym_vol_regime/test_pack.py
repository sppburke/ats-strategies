"""Self-contained checks on synthetic MNQ sessions. No real bars: nothing here says whether the strategy has an edge.

    python3 -B -m unittest -v test_pack.py
"""
from dataclasses import replace
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import numpy as np

from harness import data, lucid_bridge, registry
from harness.fleet_sim import (FLEET_COLUMNS, _NEW, _funded_day, precompute_generic_eval_outcomes,
                               precompute_generic_funded_paths, simulate_fleet_batch)
from harness.instruments import load_calendar, load_instrument
from harness.signals import compute_yardstick
from harness.stats import TrialLedger
import run_study
import strategy

MNQ = load_instrument("MNQ")
FULL = 1380


def synthetic_grid(start="2022-01-03", end="2023-09-29", seed=4, level=15_000.0):
    """MNQ-like sessions on the pinned CME calendar: half-days, thin-night gaps, tick prices and a leverage effect.

    Volatility is persistent and rises after a falling session. Variance per minute follows the usual pattern: quiet in
    Asia, busier in Europe, busiest at the US open, busy again at the close.
    """
    rng, calendar = np.random.default_rng(seed), load_calendar("cme_equity_index")
    days = np.arange(np.datetime64(start), np.datetime64(end) + 1)
    days = np.array([d for d in days if np.is_busday(d) and str(d) not in calendar.full_holidays])
    dates = [str(d) for d in days]
    ends = np.array([calendar.session_end(d) for d in dates])
    weight = np.zeros(FULL + 1)
    for first, last, w in ((1, 330, .30), (331, 480, .32), (481, 870, .62), (871, 875, 4.), (876, 930, .95), (931, 960, 5.2),
                           (961, 1020, 3.), (1021, 1140, 1.9), (1141, 1260, 1.6), (1261, 1320, 2.4), (1321, FULL, .35)):
        weight[first:last + 1] = w
    weight /= weight.sum()
    shape = (len(days), FULL + 1)
    O, H, L, C, V = (np.full(shape, np.nan) for _ in range(5))
    log_vol, price = 0.0, np.log(level)
    for d, last in enumerate(ends):
        sigma = 0.0125 * np.exp(log_vol) * np.sqrt(weight[1:last + 1])
        path = price + np.cumsum(sigma * rng.standard_t(5, last) * 0.775)
        opens = np.r_[price, path[:-1]]
        reach = 0.45 * sigma * np.abs(rng.normal(size=(2, last)))
        bars = (opens, np.maximum(opens, path) + reach[0], np.minimum(opens, path) - reach[1], path)
        for target, values in zip((O, H, L, C), bars):
            target[d, 1:last + 1] = np.round(np.exp(values) * 4) / 4
        V[d, 1:last + 1] = np.ceil(np.exp(rng.normal(0, .5, last)) * (30 + 320_000 * weight[1:last + 1]))
        gaps = rng.choice(np.arange(2, 860), 12, replace=False)         # quiet night minutes without a trade
        gaps = gaps[gaps < last]
        for values in (O, H, L, C, V):
            values[d, gaps] = np.nan
        shock = (path[-1] - price) / 0.0125 / np.exp(log_vol)
        log_vol = 0.97 * log_vol + 0.105 * (-0.7 * shock + 0.71 * rng.normal())
        price = path[-1]
    return data.BarGrid(days.astype(np.int64), dates, O, H, L, C, V, np.full(len(days), 61), ends, ends <= 1320)


GRID = synthetic_grid()
EVENTS = {arm: strategy.generate_events(GRID, MNQ, params) for arm, params in strategy.PARAM_GRID.items()}


def decisions(events):
    """The primary rows: the first row of each (day, minute)."""
    return events[np.r_[True, np.any(events[1:, :2] != events[:-1, :2], axis=1)]]


def reference_events(grid, quantile, frac):
    """The rules of design.md written again with plain slices, sharing no code with strategy.py."""
    rows, sessions, body = [], [], np.nan
    for d in range(len(grid.dates)):
        O, H, L, C = (getattr(grid, name)[d] for name in "OHLC")
        if not grid.is_shortened[d] and len(sessions) >= 257:
            means = [np.mean([s["rv"] for s in sessions[i - 4:i + 1]]) for i in range(len(sessions) - 253, len(sessions))]
            turbulent = np.mean(np.array(means[:-1]) < means[-1]) >= quantile
            stop = int(np.clip(frac * np.median([s["cash"] for s in sessions[-14:]]) * 4, 100, 400))
            plan = [(360, 600, 1, 1)] if body < 0 else []
            plan.append((900, 960, 3, -1) if turbulent else (960, 1320, 2, 1))
            for first, exit_m, sleeve, side in plan:
                printed = first + np.flatnonzero(np.isfinite(C[first:first + 16]))
                if len(printed):
                    rows.extend([d, printed[0], sleeve, side, ticks, 0, exit_m]
                                for ticks in ([stop, 150] if stop > 150 else [stop]))
        cash = np.isfinite(C[931:1321])
        if cash.any():
            body = C[931:1321][cash][-1] - O[931:1321][cash][0]
        if not grid.is_shortened[d]:
            filled = C.copy()
            for m in range(2, FULL + 1):
                filled[m] = filled[m] if np.isfinite(filled[m]) else filled[m - 1]
            sessions.append({"rv": np.sum(np.diff(np.log(filled[5::5])) ** 2),
                             "cash": np.nanmax(H[931:1321]) - np.nanmin(L[931:1321])})
    return np.array(rows, dtype=np.int64)


class SignalTests(unittest.TestCase):
    def test_grid_is_large_and_realistic(self):
        self.assertGreaterEqual(len(GRID.dates), 180)
        self.assertGreater(GRID.is_shortened.sum(), 0)
        full = ~GRID.is_shortened
        cash = np.nanmax(GRID.H[full, 931:1321], axis=1) - np.nanmin(GRID.L[full, 931:1321], axis=1)
        self.assertTrue(80 < np.median(cash) < 500, np.median(cash))

    def test_events_are_valid_for_every_arm(self):
        for arm, events in EVENTS.items():
            with self.subTest(arm=arm):
                lucid_bridge.validate_generic_events(events, GRID)
                d, m, sleeve, side, stop, target, exit_m = events.T
                self.assertEqual((events.dtype, events.shape[1]), (np.dtype(np.int64), 7))
                self.assertEqual(set(sleeve), {1, 2, 3}, "every sleeve trades")
                self.assertTrue(((stop >= 100) & (stop <= 400)).all() and (target == 0).all())
                self.assertTrue(np.isin(exit_m, (600, 960, 1320)).all())
                self.assertFalse(GRID.is_shortened[d].any())
                self.assertTrue(np.isfinite(GRID.O[d, m]).all() and np.isfinite(GRID.C[d, exit_m]).all())
                chosen = decisions(events)
                self.assertLessEqual(np.unique(chosen[:, 0], return_counts=True)[1].max(), 2)
                self.assertTrue(np.all(side == np.where(sleeve == 3, -1, 1)))
                self.assertGreater(len(np.unique(d)) / (len(GRID.dates) - 257), 0.9, "trades on nearly every session")

    def test_matches_an_independent_implementation(self):
        for arm, params in strategy.PARAM_GRID.items():
            with self.subTest(arm=arm):
                np.testing.assert_array_equal(EVENTS[arm], reference_events(GRID, *params.values()))

    def test_parameters_act_in_the_preregistered_direction(self):
        for frac in ("k20", "k30"):                     # a higher quantile turns short sessions into long ones
            low, high = (decisions(EVENTS[f"{q}_{frac}"]) for q in ("q67", "q80"))
            shorts_low, shorts_high = (set(ev[ev[:, 2] == 3, 0]) for ev in (low, high))
            longs_low, longs_high = (set(ev[ev[:, 2] == 2, 0]) for ev in (low, high))
            self.assertLess(shorts_high, shorts_low)
            self.assertEqual(longs_high - longs_low, shorts_low - shorts_high)
        for quantile in ("q67", "q80"):                 # a wider stop changes no decision
            tight, wide = (decisions(EVENTS[f"{quantile}_{frac}"]) for frac in ("k20", "k30"))
            np.testing.assert_array_equal(tight[:, [0, 1, 2, 3, 6]], wide[:, [0, 1, 2, 3, 6]])
            self.assertTrue((wide[:, 4] >= tight[:, 4]).all() and (wide[:, 4] > tight[:, 4]).any())

    def test_stop_arms_stay_distinct_at_every_plausible_range(self):
        """The clip must not merge the two stop arms, or each would be its own neighbour in the grid check."""
        full = ~GRID.is_shortened
        typical = np.median(np.nanmax(GRID.H[full, 931:1321], axis=1) - np.nanmin(GRID.L[full, 931:1321], axis=1))
        for points in (150, 200, 300, 400):
            scaled = replace(GRID, **{n: np.round(getattr(GRID, n) * points / typical * 4) / 4 for n in "OHLC"})
            tight, wide = (decisions(strategy.generate_events(scaled, MNQ, strategy.PARAM_GRID[arm]))[:, 4]
                           for arm in ("q67_k20", "q67_k30"))
            self.assertGreater(np.mean(wide > tight), 0.75, f"median cash range of {points} points")

    def test_rejects_bad_parameters(self):
        for bad in ({"turb_quantile": 1.0, "stop_frac": .3}, {"turb_quantile": .8, "stop_frac": 0.0}):
            with self.assertRaises(ValueError):
                strategy.generate_events(GRID, MNQ, bad)


class CausalityTests(unittest.TestCase):
    def test_suite_passes_for_every_arm(self):
        for arm, params in strategy.PARAM_GRID.items():
            with self.subTest(arm=arm):
                receipt = lucid_bridge.verify_causality_suite(GRID, MNQ, strategy.generate_events, params)
                self.assertEqual(receipt, {"perturbation_probes": 6, "nan_truncated_probes": 6})

    def test_extra_probes_around_each_sleeve(self):
        params = strategy.PARAM_GRID["q67_k30"]
        chosen = decisions(EVENTS["q67_k30"])
        for sleeve in strategy.SLEEVES:
            day, minute = chosen[chosen[:, 2] == sleeve][-1, :2]
            for m in (minute - 1, minute, FULL - 1):
                lucid_bridge.assert_truncated_future_causal(GRID, MNQ, strategy.generate_events, params,
                                                            probe_day=int(day), probe_m=int(m))

    def test_a_peeking_strategy_fails(self):
        def peek(grid, instrument, params):
            events = strategy.generate_events(grid, instrument, params).copy()
            later = grid.C[events[:, 0], events[:, 6]] > grid.C[events[:, 0], events[:, 1]]
            events[:, 3] = np.where(later, 1, -1)
            return events

        with self.assertRaises(AssertionError):
            lucid_bridge.verify_causality_suite(GRID, MNQ, peek, strategy.PARAM_GRID["q80_k30"])


class ExecutionTests(unittest.TestCase):
    """Trades worked out by hand on a flat 20,000.00 session, through the bridge's own ledgers."""

    def price(self, events, **bars):
        O = np.full((1, FULL + 1), 20_000.0)
        prices = {"O": O, "H": O + 1, "L": O - 1, "C": O.copy()}
        for name, changes in bars.items():
            for m, value in changes.items():
                prices[name][0, m] = value
        E = np.array(events, dtype=np.float64)
        common = (*prices.values(), np.array([FULL]), np.array([100.0]), np.array([0, len(E)]), E,
                  np.zeros(len(E), dtype=np.int8), *(np.zeros(4),) * 3, np.zeros((1, 4)))
        return E, precompute_generic_funded_paths(*common), precompute_generic_eval_outcomes(*common)

    def test_stop_gap_timed_and_target(self):
        long, short = [0, 960, 2, 1, 200, 0, 1320], [0, 960, 3, -1, 200, 0, 1320]
        cases = {   # raw points of one micro: a 200-tick stop is 50 points, entry is the open of m=961
            "long stop": (long, {"L": {1000: 19_940.0}}, 1000, -50.0),
            "gap through the stop": (long, {"O": {1000: 19_930.0}, "L": {1000: 19_925.0}}, 1000, -70.0),
            "long timed exit": (long, {"C": {1320: 20_080.0}, "H": {1320: 20_081.0}}, 1320, 80.0),
            "short stop": (short, {"H": {1100: 20_060.0}}, 1100, -50.0),
            "short timed exit": (short, {"C": {1320: 19_900.0}, "L": {1320: 19_899.0}}, 1320, 100.0),
        }
        for name, (event, bars, minute, points) in cases.items():
            with self.subTest(name):
                _, paths, _ = self.price([event], **bars)
                self.assertEqual((paths[0, 1], paths[0, 2]), (minute, points))
        # Evaluation: 20 micros, 49-point stop, 76.75-point goal. One long to +80 passes the account.
        _, _, evals = self.price([long], H={1010: 20_080.0})
        self.assertEqual(evals.first[0, 2], 1)
        self.assertAlmostEqual(evals.first[0, 0], 20 * (76.75 * 2 - 1))
        # A bar that reaches both counts as a loss. It leaves $20 of room, so the account is replaced next morning.
        _, _, both = self.price([long], H={1010: 20_080.0}, L={1010: 19_940.0})
        self.assertAlmostEqual(both.first[0, 0], 20 * (-49 * 2 - 1))
        self.assertEqual(both.first[0, 2], 0)

    def test_fallback_row_trades_only_when_the_primary_does_not_fit(self):
        rows = [[0, 960, 2, 1, 400, 0, 1320], [0, 960, 2, 1, 150, 0, 1320]]     # 100 points, then 37.5 points
        E, P, _ = self.price(rows, C={1320: 20_010.0}, H={1320: 20_011.0})
        policy, offsets = lucid_bridge.lucid_phase1_policy(), np.array([0, 2])
        for room, micros in ((2000.0, 1), (1000.0, 1), (990.0, 1), (400.0, 1)):
            account = _NEW._replace(cash=room - 2000.0)
            _, net, _, _, _, _ = _funded_day(0, offsets, E, P, account, policy)
            self.assertAlmostEqual(net, micros * (10 * 2 - 1), msg=f"room {room}")    # never both rows
            _, primary_only, _, _, _, _ = _funded_day(0, np.array([0, 1]), E[:1], P[:1], account, policy)
            self.assertEqual(primary_only > 0, room >= 1000, f"100 points fits from $1,000 of room, got {room}")

    def test_unpriceable_session_is_dropped_and_reported(self):
        day = int(EVENTS["q80_k30"][-1, 0])
        broken = replace(GRID, C=GRID.C.copy())
        broken.C[day, EVENTS["q80_k30"][-1, 6]] = np.nan
        cleaned, dropped = run_study.drop_unpriceable_sessions(broken, MNQ)
        self.assertEqual(dropped, [GRID.dates[day]])
        self.assertEqual(len(cleaned.dates), len(GRID.dates) - 1)
        self.assertEqual(run_study.drop_unpriceable_sessions(GRID, MNQ), (GRID, []))


class StudyTests(unittest.TestCase):
    ERAS = {"era_a": ("2023-02-01", "2023-05-31"), "era_b": ("2023-06-01", "2023-09-29")}
    SMALL = dict(allow_small_b_synthetic=True, allow_non_decision_unknown=True, horizon=20, blocks=(5,))

    def test_lucid_study_smoke(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.dict(os.environ, {"HARNESS_STUDY_S": ""}):
            ledger, report = Path(folder) / "trials.jsonl", Path(folder) / "decision.md"
            result = lucid_bridge.run_phase1_lucid_study(
                "slot04-synthetic-smoke", GRID, strategy.generate_events, strategy.PARAM_GRID, strategy.GRID_LAYOUT,
                study_s=4, eras=self.ERAS, warmup_end_date="2023-02-01", ledger_path=ledger, mode=strategy.STUDY_MODE,
                reserves_5=lucid_bridge.UNMODIFIED_V9_RESERVES, B=4, report_out=report, **strategy.THRESHOLDS, **self.SMALL)
            self.assertEqual(set(result["verdicts"]), set(strategy.PARAM_GRID))
            self.assertEqual(result["ledger_head"], TrialLedger(ledger).verify_chain())
            self.assertIn(result["lead"], report.read_text())
            self.assertTrue(all(np.isfinite(r["mean"]) for r in result["rows"]))

    def test_run_study_end_to_end(self):
        secondary = replace(GRID, dataset_id="synthetic_2")
        with tempfile.TemporaryDirectory() as folder, mock.patch.dict(os.environ, {"HARNESS_STUDY_S": ""}):
            summary = run_study.run(GRID, secondary, study_s=4, B=4, out_dir=Path(folder), eras=self.ERAS,
                                    warmup_end="2023-02-01", lifecycle_options=dict(n_paths=20, horizon=40, block=5),
                                    **self.SMALL)
            self.assertNotIn("lifecycle_error", summary)
            self.assertTrue((Path(folder) / "reports" / "lifecycle.json").is_file())
        self.assertEqual(summary["dropped_sessions"], {"primary": [], "secondary": []})
        arm = summary["lifecycle"]["era_a"]["q80_k30"]
        self.assertGreater(arm["sleeves"]["CALM_DAY_LONG"]["n"], 0)
        self.assertTrue(0 <= arm["eval_pass_rate"] <= 1)

    def test_lifecycle_table_agrees_with_the_fleet_simulator(self):
        A = compute_yardstick(GRID)
        eo, E, flags, names = lucid_bridge.build_phase1_tape(GRID, A, EVENTS["q67_k30"], mode="standalone")
        P, ev, _ = lucid_bridge.price_phase1_tape(GRID, A, eo, E, flags, names, lucid_bridge.SCENARIOS["base"],
                                                  warmup_end_date="2023-02-01")
        paths = np.random.default_rng(0).integers(270, len(GRID.dates), size=(300, 252))
        policy = lucid_bridge.lucid_phase1_policy()
        single = policy._replace(n_slots=1, start_funded=True)
        fleet = simulate_fleet_batch(paths, A, eo, E, P, ev, single)
        payouts = run_study._funded_lives(paths, eo, E, P, policy)[:, 0]
        np.testing.assert_array_equal(payouts, fleet[:, FLEET_COLUMNS.index("payout_count")])
        self.assertGreater(payouts.sum(), 0)

    def test_stage_two_call_uses_the_canonical_settings(self):
        with mock.patch.dict(os.environ, {"HARNESS_STUDY_S": "13"}), \
                mock.patch.object(data, "load_unadj_dev", return_value="primary") as primary, \
                mock.patch.object(data, "load_nt_backadj", return_value="secondary") as secondary, \
                mock.patch.object(run_study, "run", return_value={}) as run, mock.patch("builtins.print"):
            run_study.main()
        primary.assert_called_once_with()
        secondary.assert_called_once_with("research")
        self.assertEqual(run.call_args.args, ("primary", "secondary"))
        self.assertEqual(run.call_args.kwargs, {"study_s": 13, "B": registry.min_bootstrap_for_study(13),
                                                "out_dir": Path(run_study.__file__).resolve().parent})
        self.assertEqual(run_study.ERAS, {"era_2020_2023": ("2020-05-26", "2023-12-31"),
                                          "era_2024_2026": ("2024-01-01", "2026-07-31")})
        self.assertEqual(run_study.WARMUP_END, "2020-05-26")
        self.assertEqual(strategy.STUDY_MODE, "standalone")
        layout = np.array(strategy.GRID_LAYOUT)
        self.assertEqual((layout.shape, set(layout.flat)), ((2, 2), set(strategy.PARAM_GRID)))


if __name__ == "__main__":
    unittest.main()
