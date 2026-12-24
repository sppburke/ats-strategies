"""Synthetic MNQ checks. Run as a module with --power for the longer design experiment."""
from contextlib import redirect_stdout
from dataclasses import replace
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from . import run_study as runner, strategy
from harness import data, fleet_sim, lucid_bridge, prop_bridge, registry, stats, studies
from harness.instruments import load_calendar, load_instrument
from harness.optimizer import GENERIC_EVENT_COLUMNS, assert_causal_strategy
from harness.signals import compute_yardstick

MNQ = load_instrument("MNQ")
CALENDAR = load_calendar(MNQ.calendar_name)
DAYS = np.arange(data.FIRST_SESSION, data.RESEARCH[1][:10], dtype="datetime64[D]")
DATES = [str(d) for d in DAYS[np.is_busday(DAYS)] if str(d) not in CALENDAR.full_holidays]
WARM = runner.WARMUP_SESSIONS
ARMS = runner.PARAM_GRID
INC = "incumbent_v9"


def synthetic_grid(dates, seed=812, drift=0.08):
    """Clustered daily volatility, rare direction changes and a busier cash session."""
    rng = np.random.default_rng(seed)
    n = len(dates)
    days = np.array(dates, dtype="datetime64[D]").astype(np.int64)
    end = np.array([data.cme_session_end(d) for d in dates])
    minute = np.arange(data.LAST_M + 1)
    weight = np.interp(minute, [0, 480, 900, 931, 1050, 1200, 1320, 1380],
                       [0.2, 0.35, 0.5, 2.0, 1.1, 0.9, 1.5, 0.4])
    weight[0] = 0
    weight /= np.linalg.norm(weight)
    logvol = rng.normal(size=n)
    for d in range(1, n):
        logvol[d] = 0.94 * logvol[d - 1] + np.sqrt(1 - 0.94**2) * logvol[d]
    sigma = 180 * np.exp(0.35 * logvol)
    sign = rng.choice([-1, 1]) * np.cumprod(np.where(rng.random(n) < 1 / 63, -1, 1))
    size = (n, len(minute))
    scale = sigma[:, None] * weight
    moves = scale * (rng.standard_t(6, size) * np.sqrt(2 / 3) + drift * sign[:, None] * weight)
    moves[minute > end[:, None]] = 0
    moves[:, 0] = rng.normal(size=n) * 0.12 * sigma
    close = 20000 + np.cumsum(moves).reshape(size)
    op = np.roll(close, 1, axis=1)
    hi = np.maximum(op, close) + 0.5 * scale * np.abs(rng.normal(size=size))
    lo = np.minimum(op, close) - 0.5 * scale * np.abs(rng.normal(size=size))
    volume = rng.poisson(10 + 1e5 * weight**2, size).astype(float)
    absent = (minute == 0) | (minute > end[:, None])
    for bars in (op, hi, lo, close):
        bars[:] = np.rint(bars / MNQ.tick_size) * MNQ.tick_size
        bars[absent] = np.nan
    volume[absent] = np.nan
    return data.BarGrid(days, dates, op, hi, lo, close, volume,
                        np.array([data._reference_minute(d) for d in days]), end, end <= data.CASH_LAST_M)


def shifted(grid, amount):
    prices = {field: getattr(grid, field) + amount for field in ("O", "H", "L", "C")}
    return replace(grid, **prices, dataset_id="synthetic_adjusted", price_adjustment="back_adjusted")


def power_history(seed, drift, draws=199):
    """One independent primary history. Use bridge pricing, paired cash and stepdown tests."""
    grid = synthetic_grid(DATES, seed=seed, drift=drift)
    design = runner.build_design()
    yard = compute_yardstick(grid)
    policy = lucid_bridge.lucid_phase1_policy()._replace(**studies.FLEETS["combined"])
    priced = {a: runner.price_base(grid, yard, p, design) for a, p in {INC: None, **ARMS}.items()}
    dates = np.array(grid.dates)
    passing = set(ARMS)
    rates, standard_errors, gains = [], [], []
    for start, stop in design["era_bounds"].values():
        idx = np.flatnonzero((dates >= start) & (dates <= stop) & (np.arange(len(dates)) >= WARM))
        for arm in ARMS:
            _, tape, paths, _ = priced[arm]
            filled = studies.one_micro_trades(tape, paths)
            rates.append(252 * np.isin(tape[filled, 0], idx).sum() / len(idx))
        for block in design["blocks"]:
            years = idx[stats.era_bootstrap_paths(len(idx), block, B=draws, seed=design["seed"])]
            cash, rows = {}, {}
            for arm, inputs in priced.items():
                cash[arm], rows[arm] = lucid_bridge._simulate_fleet_matrix(years, yard, *inputs, policy)
            cell = lucid_bridge._paired_cell(cash, rows, ARMS, 252, INC, include_incumbent_vs_zero=True)
            for arm in ARMS:
                row = cell[arm]
                for key in ("inc", "zero"):
                    if not (row[f"delta_vs_{key}"] >= runner.DELTA_MIN and row[f"adj_lower_vs_{key}"] > 0
                            and row[f"p_adj_vs_{key}"] <= registry.alpha_for_study(1)):
                        passing.discard(arm)
                standard_errors.append((cash[arm] - cash[INC]).mean(axis=1).std(ddof=1))
                gains.append(row["delta_vs_inc"])
    return bool(passing), min(rates), np.median(rates), np.median(standard_errors), np.median(gains)


def power_experiment():
    for drift in (0.0, 0.08):
        runs = np.array([power_history(20261224 + i, drift) for i in range(24)])
        print(dict(drift=drift, histories=len(runs), primary_pass=int(runs[:, 0].sum()),
                   min_rate=float(runs[:, 1].min()), median_rate=float(np.median(runs[:, 2])),
                   paired_se=float(np.median(runs[:, 3])), paired_gain=float(np.median(runs[:, 4]))),
              flush=True)


def trend_fixture(direction=1):
    """125 prior moves of eight ticks each, with four identical 400-tick ranges."""
    dates = [d for d in DATES if d not in data.CME_HALF_DAYS][:WARM + 1]
    grid = synthetic_grid(dates)
    for bars, value in [(grid.O, 1000), (grid.H, 1050), (grid.L, 950), (grid.C, 1000)]:
        bars[:, 1:] = value
    grid.C[:, strategy.EXIT_M] += 2 * direction
    return grid


class SignalTests(unittest.TestCase):
    def test_hand_computed_warmup_score_stop_and_exit(self):
        self.assertEqual(GENERIC_EVENT_COLUMNS, ("day", "dec_m", "sleeve", "side",
                                                 "stop_ticks", "target_ticks", "exit_m"))
        expected = np.mean([8 * (t - 1) / (400 / np.sqrt(8 / np.pi) * np.sqrt(t)) for t in (21, 63, 126)])
        for side in (-1, 1):
            grid = trend_fixture(side)
            score, forecast = strategy.trend_strength(grid, MNQ.tick_size)
            np.testing.assert_allclose(score[-1], side * expected)
            np.testing.assert_equal(forecast[-1], 400)
            for params in ARMS.values():
                events = strategy.generate_events(grid, MNQ, params)
                stop = 80 if params["stop_frac"] == 0.2 else 120
                self.assertEqual(events.dtype, np.int64)
                np.testing.assert_array_equal(events, [[125, m, 1, side, stop, 0, 1320]
                                                       for m in (125, 485, 935, 1055)])

    def test_forecast_uses_only_prior_ranges_at_each_handover(self):
        grid = trend_fixture()
        grid.H[-2, 126] += 100
        grid.H[-1, 126] += 300
        forecast = strategy.range_forecasts(grid, MNQ.tick_size)
        extra = 400 * (1 + 1 / 5 + 1 / 22) / 3
        np.testing.assert_allclose(forecast[-1], [400 + extra, 400, 400, 400])
        grid.session_end[-2] = 1140
        np.testing.assert_allclose(strategy.range_forecasts(grid, MNQ.tick_size)[-1], 400)

    def test_short_history_and_missing_observations(self):
        grid = synthetic_grid(DATES[:10])
        self.assertEqual(strategy.generate_events(grid, MNQ, ARMS["t00_s20"]).shape, (0, 7))
        grid = trend_fixture()
        grid.C[-1, 121] = grid.C[-1, 485] = grid.O[-1, 935] = np.nan
        events = strategy.generate_events(grid, MNQ, ARMS["t00_s20"])
        np.testing.assert_array_equal(events[:, 1], [125, 1055])
        grid.C[-1, 1320] = np.nan
        # An exit hole is screened by the bridge. A signal cannot look for it.
        np.testing.assert_array_equal(strategy.generate_events(grid, MNQ, ARMS["t00_s20"]), events)
        clean = prop_bridge.screen_sessions(grid, max_exit_m=1365, required_minutes=runner.REQUIRED_MINUTES)
        self.assertEqual(len(clean.days), WARM)
        self.assertFalse(len(strategy.generate_events(clean, MNQ, ARMS["t00_s20"])))

    def test_stop_floor_and_no_direction(self):
        grid = trend_fixture()
        grid.H[:, 1:] = 1002
        grid.L[:, 1:] = 998
        for params in ARMS.values():
            events = strategy.generate_events(grid, MNQ, params)
            np.testing.assert_equal(events[:, 4], [40] * 4)
        grid.C[:, 1320] = 1000
        self.assertFalse(len(strategy.generate_events(grid, MNQ, ARMS["t00_s20"])))

    def test_invalid_controls(self):
        for threshold, scale in [(-1, 0.2), (0, 0), (np.nan, 1), (1, np.inf)]:
            with self.assertRaises(ValueError):
                strategy.generate_events(None, MNQ, dict(trend_min=threshold, stop_frac=scale))

    def test_short_sessions(self):
        for end in (915, 930, 1140, 1155):
            grid = trend_fixture()
            grid.session_end[-1] = end
            grid.is_shortened[-1] = True
            for bars in (grid.O, grid.H, grid.L, grid.C, grid.V):
                bars[-1, end + 1:] = np.nan
            events = strategy.generate_events(grid, MNQ, ARMS["t00_s20"])
            self.assertEqual(events[:, 1].tolist(), [125, 485] if end <= 930 else [125, 485, 935])
            self.assertTrue((events[:, 6] == end).all())
            lucid_bridge.validate_generic_events(events, grid)

    def test_stop_reopens_next_handover_with_updated_direction(self):
        grid = trend_fixture()
        # An abrupt fall after the first signal changes the sign at the second.
        # The second position then survives to the close, blocking the last two.
        for bars in (grid.O, grid.H, grid.L, grid.C):
            bars[-1, 126:] = 800
        grid.O[-1, 126] = grid.H[-1, 126] = 1000
        _, tape, paths, _ = runner.price_base(grid, compute_yardstick(grid), ARMS["t00_s20"],
                                             runner.build_design())
        np.testing.assert_equal(tape[:, 3], [1, -1, -1, -1])
        np.testing.assert_equal(studies.one_micro_trades(tape, paths), [0, 1])
        np.testing.assert_equal(paths[:2, 1:4], [[126, -20, 1], [1320, 0, 3]])

    def test_threshold_and_stop_monotonicity(self):
        grid = synthetic_grid(DATES[:WARM + 252])
        events = {a: strategy.generate_events(grid, MNQ, p) for a, p in ARMS.items()}
        for stop in ("20", "30"):
            low, high = (events[t + "_s" + stop] for t in ("t00", "t10"))
            self.assertLess(set(map(tuple, high)), set(map(tuple, low)))
        for trend in ("t00", "t10"):
            low, high = (events[trend + s] for s in ("_s20", "_s30"))
            np.testing.assert_array_equal(low[:, :4], high[:, :4])
            self.assertTrue((low[:, 4] <= high[:, 4]).all())

    def test_shift_invariance_and_causality_on_both_feeds(self):
        primary = synthetic_grid(DATES[:WARM + 48])
        # A different offset every session also checks for inter-session price leakage.
        secondary = shifted(primary, (np.arange(len(primary.days)) % 9 * 71)[:, None] * MNQ.tick_size)
        translated = shifted(secondary, 12347 * MNQ.tick_size)
        for arm, params in ARMS.items():
            original = params.copy()
            reference = strategy.generate_events(primary, MNQ, params)
            self.assertGreater(len(reference), 0)
            np.testing.assert_array_equal(reference, strategy.generate_events(translated, MNQ, params))
            for grid in (primary, secondary):
                with self.subTest(arm=arm, feed=grid.price_adjustment):
                    events = strategy.generate_events(grid, MNQ, params)
                    np.testing.assert_array_equal(reference, events)
                    self.assertTrue((events[:, 4] >= 40).all())
                    self.assertTrue((events[:, 5] == 0).all())
                    lucid_bridge.validate_generic_events(events, grid)
                    probes = lucid_bridge.verify_causality_suite(grid, MNQ, strategy.generate_events, params)
                    self.assertGreaterEqual(min(probes.values()), 5)
            self.assertEqual(original, params)

    def test_both_probes_reject_peeking(self):
        def peeking(grid, instrument, params):
            events = strategy.generate_events(grid, instrument, params)
            d, m = events[0, :2]
            if not np.isfinite(grid.C[d, m + 1]) or grid.C[d, m + 1] > grid.C[d, m]:
                events[0, 3] *= -1
            return events

        for probe in (assert_causal_strategy, lucid_bridge.assert_truncated_future_causal):
            with self.assertRaises(AssertionError):
                probe(trend_fixture(), MNQ, peeking, ARMS["t00_s20"], probe_day=125, probe_m=125)


class HandWorkedExecutions(unittest.TestCase):
    """One MNQ, one tick of adverse slippage on entry, stops and timed exits. P&L is before fees."""

    @classmethod
    def setUpClass(cls):
        dates = ["2024-06-26", "2024-06-27", "2024-06-28", "2024-07-01", "2024-07-02", "2024-07-03"]
        end = np.array([data.cme_session_end(day) for day in dates])
        minutes = np.arange(1381)
        bars = np.where((minutes > 0) & (minutes <= end[:, None]), 100.0, np.nan)
        op, hi, lo, cl = (bars.copy() for _ in range(4))
        cl[:, 125] = hi[:, 125] = 101.0  # Signal close differs from the next open.
        hi[0, 126:128] = [120.25, 120.50]
        hi[1, 126] = 109.75
        op[2, 127], hi[2, 127], lo[2, 127], cl[2, 127] = 87, 88, 86, 87
        hi[3, 126], lo[3, 126] = 120.50, 90
        hi[4, 1320], cl[4, 1320] = 131, 130.25
        lo[5, 1155], cl[5, 1155] = 94, 94.75
        grid = data.BarGrid(np.array(dates, dtype="datetime64[D]").astype(np.int64), dates,
                            op, hi, lo, cl, bars, np.full(6, 61), end, end < 1380)
        # Positive targets exercise the engine only. The strategy emits zero.
        events = np.array([[d, 125, 1, side, 40, target, min(1320, end[d])]
                           for d, (side, target) in enumerate([(1, 80), (-1, 0), (1, 0),
                                                               (1, 80), (1, 0), (-1, 0)])])
        yard = np.full(6, 100.0)
        offsets, tape, flags, _ = lucid_bridge.build_phase1_tape(grid, yard, events, mode="standalone")
        slip = np.ones(4)
        cls.paths = fleet_sim.precompute_generic_funded_paths(
            op, hi, lo, cl, end, yard, offsets, tape, flags, slip, slip, slip, np.zeros((6, 4)),
            instrument=load_instrument("MNQ"))

    # Columns are stop points, exit minute, gross points, reason, entry price and exit price.
    def test_target_requires_penetration(self):
        np.testing.assert_array_equal(self.paths[0], [10, 127, 20, 2, 100.25, 120.25])

    def test_short_stop_on_entry_bar(self):
        np.testing.assert_array_equal(self.paths[1], [10, 126, -10.25, 1, 99.75, 110])

    def test_gap_through_long_stop(self):
        np.testing.assert_array_equal(self.paths[2], [10, 127, -13.5, 1, 100.25, 86.75])

    def test_stop_first_when_both_hit(self):
        np.testing.assert_array_equal(self.paths[3], [10, 126, -10.25, 1, 100.25, 90])

    def test_timed_exit_uncapped_beyond_two_r(self):
        np.testing.assert_array_equal(self.paths[4], [10, 1320, 29.75, 3, 100.25, 130])

    def test_half_day_short_exit(self):
        np.testing.assert_array_equal(self.paths[5], [10, 1155, 4.75, 3, 99.75, 95])


class CombinedStudyTests(unittest.TestCase):
    def test_reservation_matches_host_payload(self):
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            runner.main(["--print-reservation"])
        envelope = json.loads(stdout.getvalue())
        payload = envelope.pop("params")
        self.assertEqual(envelope, dict(mechanism_key=runner.MECHANISM_KEY,
                                        hypothesis_family=runner.HYPOTHESIS_FAMILY,
                                        **payload["thresholds"]))
        expected = prop_bridge.build_prop_reservation_payload(
            ARMS, runner.GRID_LAYOUT, mode="standalone", phase="phase2", firm="combined", symbol="MNQ",
            required_minutes=[1320], warmup_sessions=125, B=2000, **envelope)
        self.assertEqual(registry.params_digest(payload), registry.params_digest(expected))
        self.assertEqual(payload["era_bounds"], {k: list(v) for k, v in prop_bridge.INDEX_ERAS.items()})
        self.assertEqual(payload["blocks"], [21, 63])
        self.assertEqual(len(ARMS), 4)
        self.assertEqual(len(set().union(*ARMS.values())), 2)
        self.assertNotIn(runner.HYPOTHESIS_FAMILY, registry.CLOSED_FAMILIES)
        self.assertNotIn(runner.MECHANISM_KEY, registry.CLOSED_FAMILIES)
        self.assertGreaterEqual(payload["B"], registry.min_bootstrap_for_study(13))
        registry.check_bootstrap_memory(payload["B"], 1043, payload["horizon"], payload["bootstrap_stride"])
        econ = payload["economics"]
        self.assertEqual((econ["n_slots"], econ["lucid_eval_fee"], econ["boxcar_eval_fee"],
                          econ["max_micros"], econ["max_exit_m"]), (10, 156.10, 145, 40, 1365))

    def test_frequency_after_overlap_and_both_trend_directions(self):
        dates = [d for d in DATES if d < "2020"][-WARM:] + [d for d in DATES if "2020" <= d < "2022"]
        grid = synthetic_grid(dates, drift=0.0)
        design = runner.build_design()
        yard = compute_yardstick(grid)
        for arm, params in ARMS.items():
            with self.subTest(arm=arm):
                _, tape, paths, evaluation = runner.price_base(grid, yard, params, design)
                fills = studies.one_micro_trades(tape, paths)
                self.assertEqual(set(tape[fills, 3]), {-1, 1})
                self.assertLess(len(fills), len(tape))
                self.assertTrue((paths[fills, 1] <= tape[fills, 6]).all())
                self.assertEqual(evaluation.max_micros, 40)
                self.assertTrue(evaluation.generic_mode)
                self.assertFalse(evaluation.incumbent_flag.any())
                for start in (WARM, WARM + 252):
                    n = ((tape[fills, 0] >= start) & (tape[fills, 0] < start + 252)).sum()
                    self.assertGreaterEqual(n, 180)

    def test_synthetic_end_to_end(self):
        # Keep the exact CLI wiring. Substitute synthetic grids and a small B
        # only at the host boundary. No access to the pack ledger or data files.
        dates = [d for d in DATES if d < "2020"][-WARM:]
        for start, stop in prop_bridge.INDEX_ERAS.values():
            dates.extend([d for d in DATES if start <= d <= stop][:70])
        primary = synthetic_grid(dates)
        secondary = shifted(primary, 12347 * MNQ.tick_size)
        study = prop_bridge.run_prop_study
        result = {}

        def synthetic_bridge(study_id, grid, strategy_fn, arms, layout, **kwargs):
            self.assertIsNone(grid)
            self.assertEqual(study_id, runner.STUDY_ID)
            self.assertEqual(kwargs.pop("study_s"), 1)
            ledger = kwargs.pop("ledger_path")
            report = kwargs.pop("report_out")
            self.assertEqual(ledger, root / "ledger/trials.jsonl")
            self.assertEqual(report, root / "reports/study_report.md")
            self.assertNotIn("eval_mode", kwargs)
            self.assertEqual(prop_bridge.build_prop_reservation_payload(arms, layout, **kwargs),
                             runner.build_design())
            kwargs["B"] = 12
            result.update(study(study_id, primary, strategy_fn, arms, layout, study_s=1,
                                ledger_path=ledger, report_out=report, secondary_grid=secondary,
                                git_sha=os.getenv("HARNESS_CODE_VERSION") or "synthetic",
                                allow_small_b_synthetic=True, **kwargs))
            return result

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            stdout = io.StringIO()
            with (patch.object(runner, "PACK", root), patch.dict(os.environ, HARNESS_STUDY_S="1"),
                  patch.object(prop_bridge, "run_prop_study", side_effect=synthetic_bridge),
                  redirect_stdout(stdout)):
                runner.main([])
            self.assertEqual(json.loads(stdout.getvalue())["verdict"], result["verdict"])
            self.assertIn("SYNTHETIC", result["restrictions"])
            self.assertFalse(result["actionable_change"])
            self.assertEqual(result["n_trials"], 4)
            ledger = stats.TrialLedger(path=root / "ledger/trials.jsonl")
            self.assertEqual(ledger.verify_chain(), result["ledger_head"])
            report = (root / "reports/study_report.md").read_text()
            self.assertIn("joint_loss_days", report)
            self.assertIn("trades_per_year", report)
            self.assertIn("Base fleet cash gain per session after tax", report)
            self.assertEqual(set(result["causality"]), {"primary", "secondary"})
            self.assertEqual(set(result["verdicts"]), set(ARMS))
            for feed in ("primary", "secondary"):
                for era in prop_bridge.INDEX_ERAS:
                    for length in ([21, 63] if feed == "primary" else [21]):
                        rows = {r["arm"]: r for r in result["rows"]
                                if (r["series"], r["scenario"], r["era"], r["L"]) == (feed, "base", era, length)}
                        self.assertEqual(set(rows), {INC, "no_trade", *ARMS})
                        for arm in ARMS:
                            row = rows[arm]
                            for key, baseline in (("inc", INC), ("zero", "no_trade")):
                                self.assertAlmostEqual(row[f"delta_vs_{key}"], row["mean"] - rows[baseline]["mean"])
                                self.assertTrue(0 <= row[f"p_adj_vs_{key}"] <= 1)


if __name__ == "__main__":
    if sys.argv[1:] == ["--power"]:
        power_experiment()
    else:
        unittest.main()
