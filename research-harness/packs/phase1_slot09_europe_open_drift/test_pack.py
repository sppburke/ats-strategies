"""Synthetic verification of the EU-COR pack. No real bars, and never the pack's own ledger.

    python3 -B -m unittest -v test_pack.py
"""
from __future__ import annotations

from dataclasses import replace
import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np
import pandas as pd

PACK = Path(__file__).resolve().parent
if str(PACK) not in sys.path:
    sys.path.insert(0, str(PACK))

import run_study  # noqa: E402
import strategy  # noqa: E402
from harness import data, lucid_bridge, registry, signals, stats  # noqa: E402
from harness.fleet_sim import precompute_generic_funded_paths  # noqa: E402
from harness.instruments import load_calendar, load_instrument  # noqa: E402

MNQ = load_instrument("MNQ")
TICK = MNQ.tick_size
FIRST, LAST = "2023-06-01", "2024-07-31"


def sessions(first: str, last: str) -> list[str]:
    """CME equity-index trading dates, taken from the harness's pinned calendar."""
    closed = load_calendar("cme_equity_index").full_holidays
    days = pd.bdate_range(first, last).strftime("%Y-%m-%d")
    return [day for day in days if day not in closed]


def synthetic_mnq(first: str = FIRST, last: str = LAST, seed: int = 9, shift: float = 0.0,
                  dataset_id: str = "synthetic_mnq") -> data.BarGrid:
    """MNQ-like 1-minute bars built by the harness's own `build_grid`, which rejects bars after a pinned close.

    Volatility and volume step up from Asia to Europe to the US with spikes at both cash opens, prices sit on
    quarter-point ticks, and 1.5% of Asian minutes print no bar, as in thin Globex trading.
    """
    rng = np.random.default_rng(seed)
    m = np.arange(1, data.LAST_M + 1)
    sigma = np.select([m <= 480, m <= 540, m <= 570, m <= 930, m <= 960, m <= 1320],
                      [2.2, 3.0, 6.0, 4.0, 11.0, 7.0], default=3.0)
    volume = np.select([m <= 480, m <= 540, m <= 570, m <= 930, m <= 960, m <= 1320],
                       [220, 420, 1500, 800, 9000, 4200], default=600).astype(float)
    frames, last_close = [], 15000.0
    for day in sessions(first, last):
        end = data.cme_session_end(day)
        regime = np.exp(rng.normal(0, 0.25))
        steps = rng.normal(0, 1, end) * sigma[:end] * regime
        steps[0] += rng.normal(0, 15)
        close = last_close + np.cumsum(steps)
        opened = np.r_[last_close + steps[0], close[:-1]] + rng.normal(0, 0.4, end)
        wick = np.abs(rng.normal(0, 0.6, (2, end))) * sigma[:end] * regime
        px = np.round(np.stack([opened, close]) / TICK) * TICK
        high = np.round((px.max(axis=0) + wick[0]) / TICK) * TICK
        low = np.round((px.min(axis=0) - wick[1]) / TICK) * TICK
        keep = ~((m[:end] > 1) & (m[:end] < 480) & (rng.random(end) < 0.015))
        start = pd.Timestamp(day) - pd.Timedelta(days=1) + pd.Timedelta(hours=17)
        frames.append(pd.DataFrame({
            "time": start + pd.to_timedelta(m[:end], unit="min"),
            "open": px[0], "high": high, "low": low, "close": px[1],
            "volume": np.maximum(1.0, np.round(volume[:end] * np.exp(rng.normal(0, 0.5, end)))),
        })[keep])
        last_close = float(px[1, -1])
    bars = pd.concat(frames, ignore_index=True)
    bars[["open", "high", "low", "close"]] += shift
    return data.build_grid(bars["time"], bars, dataset_id, data.RESEARCH)


def scripted_grid(plan: dict[str, tuple[float, float]], *, up: float = 30.0, down: float = 20.0) -> data.BarGrid:
    """One hand-computable path per date: overnight move, first European half-hour move, then a flat hold window.

    The hold window sits at the decision price apart from one bar `up` points higher and one `down` points lower.
    """
    dates = sessions(min(plan), max(plan))
    nd, width = len(dates), data.LAST_M + 1
    O, H, L, C, V = (np.full((nd, width), np.nan) for _ in range(5))   # noqa: E741
    end = np.array([data.cme_session_end(day) for day in dates], dtype=np.int64)
    for i, day in enumerate(dates):
        overnight, opening = plan.get(day, (10.0, 8.0))
        start, stop = strategy.london_open_minute(day), int(end[i])
        path = np.full(width, 15000.0 + overnight + opening)
        path[1:start + 1] = np.linspace(15000.0, 15000.0 + overnight, start)
        path[start:start + 31] = np.linspace(15000.0 + overnight, 15000.0 + overnight + opening, 31)
        path = np.round(path / TICK) * TICK
        C[i, 1:stop + 1] = path[1:stop + 1]
        O[i, 1], O[i, 2:stop + 1] = 15000.0, path[1:stop]
        H[i, 1:stop + 1] = np.maximum(O[i, 1:stop + 1], C[i, 1:stop + 1])
        L[i, 1:stop + 1] = np.minimum(O[i, 1:stop + 1], C[i, 1:stop + 1])
        V[i, 1:stop + 1] = 500.0
        if stop > strategy.EXIT_M:
            H[i, start + 60] += up
            L[i, start + 90] -= down
    days = np.array(dates, dtype="datetime64[D]").astype(np.int64)
    return data.BarGrid(days, dates, O, H, L, C, V, ref=np.ones(nd, dtype=np.int64), session_end=end,
                        is_shortened=end <= data.CASH_LAST_M, dataset_id="scripted")


class SyntheticBarsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grid = synthetic_mnq()
        cls.events = {arm: strategy.generate_events(cls.grid, MNQ, params)
                      for arm, params in strategy.PARAM_GRID.items()}

    def test_grid_is_realistic(self):
        g = self.grid
        self.assertGreaterEqual(len(g.dates), 180)
        full = ~g.is_shortened
        self.assertTrue(np.isfinite(g.C[full][:, 931:1321]).all(), "finite RTH bars")
        self.assertGreater(np.isfinite(g.C[full][:, 1:931]).mean(), 0.98, "finite Globex bars")
        self.assertGreater(int(g.is_shortened.sum()), 5)
        anchors = {strategy.london_open_minute(day) for day in g.dates}
        self.assertEqual(anchors, {540, 600}, "sample must include US/EU clock-mismatch weeks")

    def test_preregistration_is_well_formed(self):
        layout = np.asarray(strategy.GRID_LAYOUT, dtype=object)
        self.assertTrue(1 < len(strategy.PARAM_GRID) <= 4 and layout.ndim <= 2)
        self.assertEqual(sorted(layout.flat), sorted(strategy.PARAM_GRID))
        for axis, key in enumerate(("open_impulse_k", "stop_range_mult")):
            values = np.vectorize(lambda arm: strategy.PARAM_GRID[arm][key])(layout)
            self.assertTrue((np.diff(values, axis=axis) > 0).all(), f"{key} must ascend along axis {axis}")
        for arm in strategy.PARAM_GRID:                 # an arm without a neighbour could never reach CHANGE
            coord = tuple(np.argwhere(layout == arm)[0])
            self.assertTrue(stats.adjacent_grid_check(np.ones(layout.shape), coord))
        self.assertNotIn(registry.normalize_mechanism_key(strategy.MECHANISM_KEY), registry.CLOSED_FAMILIES)
        self.assertEqual(set(strategy.THRESHOLDS), {"delta_min", "max_ruin_prob", "max_outlay"})

    def test_event_contract_and_zero_us_overlap(self):
        for arm, events in self.events.items():
            with self.subTest(arm=arm):
                self.assertEqual((events.dtype, events.shape[1]), (np.dtype(np.int64), 7))
                self.assertGreaterEqual(len(events), 25)
                lucid_bridge.validate_generic_events(events, self.grid)
                d, dec, sleeve, side, stop, target, exit_m = events.T
                self.assertEqual(len(np.unique(d)), len(d), "at most one entry per session")
                self.assertEqual(set(side.tolist()), {-1, 1})
                self.assertTrue((stop >= 2).all() and (target == 0).all() and (sleeve == 1).all())
                self.assertTrue((dec >= 540).all() and (exit_m <= 915).all() and (exit_m <= 1365).all())
                # The bridge's overlap figure counts shared days. Positions never coexist: flat before the first
                # minute at which either incumbent sleeve can fill.
                self.assertLess(exit_m.max(), min(signals.OPEN_FIRST_FILL, signals.MID_FIRST_FILL))
                self.assertFalse(self.grid.is_shortened[d].any())
                self.assertTrue(np.isfinite(self.grid.C[d, dec]).all() and np.isfinite(self.grid.C[d, exit_m]).all())
                self.assertEqual(run_study.missing_exit_days(self.grid, events), [])

    def test_parameters_act_monotonically(self):
        n = {arm: len(ev) for arm, ev in self.events.items()}
        self.assertEqual(n["k050_s050"], n["k050_s100"], "the stop multiple must not change which days trade")
        self.assertGreater(n["k050_s050"], n["k100_s050"], "a higher impulse threshold must trade less")
        loose, strict = (set(self.events[arm][:, 0].tolist()) for arm in ("k050_s050", "k100_s050"))
        self.assertLess(strict, loose)
        tight, wide = (self.events[arm][:, 4] for arm in ("k050_s050", "k050_s100"))
        self.assertTrue((wide >= 2 * tight - 1).all() and (wide > tight).all())

    def test_causality_suite_every_arm(self):
        for arm, params in strategy.PARAM_GRID.items():
            with self.subTest(arm=arm):
                receipt = lucid_bridge.verify_causality_suite(self.grid, MNQ, strategy.generate_events, params)
                self.assertGreaterEqual(receipt["perturbation_probes"], 6)
                self.assertGreaterEqual(receipt["nan_truncated_probes"], 6)

    def test_peeking_variant_fails_causality(self):
        def peeking(grid, instrument, params):
            events = strategy.generate_events(grid, instrument, params).copy()
            d, dec, exit_m = events[:, 0], events[:, 1], events[:, 6]
            events[:, 3] = np.where(grid.C[d, exit_m] > grid.C[d, dec], 1, -1)
            return events

        with self.assertRaises(AssertionError):
            lucid_bridge.verify_causality_suite(self.grid, MNQ, peeking, strategy.PARAM_GRID["k050_s050"])

    def test_events_survive_nan_and_back_adjustment(self):
        params = strategy.PARAM_GRID["k050_s100"]
        shifted = synthetic_mnq(shift=1234.25)
        np.testing.assert_array_equal(strategy.generate_events(shifted, MNQ, params), self.events["k050_s100"])
        blank = replace(self.grid, **{name: np.full_like(self.grid.C, np.nan) for name in "OHLCV"})
        self.assertEqual(strategy.generate_events(blank, MNQ, params).shape, (0, 7))

    def test_unknown_or_invalid_params_are_refused(self):
        for bad in ({"open_impulse_k": 0.5}, {"open_impulse_k": 0.5, "stop_range_mult": 0.0},
                    {"open_impulse_k": 0.5, "stop_range_mult": 1.0, "extra": 1}):
            with self.assertRaises((KeyError, ValueError)):
                strategy.generate_events(self.grid, MNQ, bad)


class HandWorkedTests(unittest.TestCase):
    """History days: overnight +10, opening +8, hold range 30 + 20 = 50. So typical = 8 and span = 50 points."""

    PLAN = {
        "2023-11-06": (10.0, 8.0),
        "2024-02-19": (12.0, 40.0),                     # Presidents' Day, 12:00 CT close: never traded
        "2024-03-04": (12.0, 5.0),                      # 5 >= 0.5 x 8 but 5 < 1.0 x 8
        "2024-03-05": (12.0, -10.0),                    # Europe rejects the overnight move
        "2024-03-06": (-12.0, -10.0),                   # confirmed decline
        "2024-03-07": (12.0, 10.0),                     # confirmed rally
        "2024-03-11": (12.0, 10.0),                     # US clocks moved, London opens at 03:00 CT
    }

    @classmethod
    def setUpClass(cls):
        cls.grid = scripted_grid(cls.PLAN)
        cls.row = {day: i for i, day in enumerate(cls.grid.dates)}

    def on(self, day, arm):
        events = strategy.generate_events(self.grid, MNQ, strategy.PARAM_GRID[arm])
        return events[events[:, 0] == self.row[day], 1:].tolist()

    def test_calendar_anchor(self):
        self.assertEqual([strategy.london_open_minute(x) for x in ("2024-01-15", "2024-03-11", "2024-07-15",
                                                                   "2024-10-28", "2024-11-04")],
                         [540, 600, 540, 600, 540])

    def test_signal_rows(self):
        half, full = int(0.5 * 50 / TICK), int(1.0 * 50 / TICK)
        for arm, stop in (("k050_s050", half), ("k050_s100", full), ("k100_s050", half), ("k100_s100", full)):
            with self.subTest(arm=arm):
                self.assertEqual(self.on("2024-03-07", arm), [[570, 1, 1, stop, 0, 865]])
                self.assertEqual(self.on("2024-03-06", arm), [[570, 1, -1, stop, 0, 865]])
                self.assertEqual(self.on("2024-03-11", arm), [[630, 1, 1, stop, 0, 865]])
                self.assertEqual(self.on("2024-03-05", arm), [])
                self.assertEqual(self.on("2024-02-19", arm), [])
        self.assertEqual(self.on("2024-03-04", "k050_s050"), [[570, 1, 1, half, 0, 865]])
        self.assertEqual(self.on("2024-03-04", "k100_s050"), [])

    def test_engine_fills_timed_exit_and_stop(self):
        """Long at the 02:31 CT open. A 25-point stop survives the 20-point dip; a 10-point stop does not."""
        d = self.row["2024-03-07"]
        price = 15000.0 + 12.0 + 10.0
        for stop_pts, reason, exit_px, exit_m in ((25.0, 3.0, price, 865.0), (10.0, 1.0, price - 10.0, 630.0)):
            event = np.array([[d, 570, 1, 1, stop_pts / TICK, 0, 865]], dtype=np.float64)
            eo = np.searchsorted(event[:, 0], np.arange(len(self.grid.dates) + 1)).astype(np.int64)
            zero = np.zeros(2)
            path = precompute_generic_funded_paths(
                self.grid.O, self.grid.H, self.grid.L, self.grid.C, self.grid.session_end,
                np.ones(len(self.grid.dates)), eo, event, np.zeros(1, dtype=np.int8), zero, zero, zero,
                np.zeros((len(self.grid.dates), 2)), False, True, 1365)[0]
            self.assertEqual(path.tolist(), [stop_pts, exit_m, exit_px - price, reason, price, exit_px])

    def test_missing_exit_bar_is_reported(self):
        holed = replace(self.grid, **{name: getattr(self.grid, name).copy() for name in "OHLCV"})
        for name in "OHLCV":
            getattr(holed, name)[self.row["2024-03-07"], strategy.EXIT_M] = np.nan
        events = strategy.generate_events(holed, MNQ, strategy.PARAM_GRID["k050_s050"])
        self.assertEqual(run_study.missing_exit_days(holed, events), ["2024-03-07"])


class StudySmokeTests(unittest.TestCase):
    def test_end_to_end_synthetic_study(self):
        grid = synthetic_mnq()
        secondary = synthetic_mnq(shift=2000.0, dataset_id="synthetic_mnq_backadj")
        eras = {"synthetic_2023": ("2023-09-01", "2023-12-31"), "synthetic_2024": ("2024-01-01", "2024-07-31")}
        with tempfile.TemporaryDirectory() as folder:
            ledger, report = Path(folder) / "ledger" / "trials.jsonl", Path(folder) / "reports" / "decision.md"
            result = lucid_bridge.run_phase1_lucid_study(
                "synthetic_smoke_slot09", grid, strategy.generate_events, strategy.PARAM_GRID, strategy.GRID_LAYOUT,
                study_s=4, eras=eras, warmup_end_date="2023-09-01", ledger_path=ledger, mode=strategy.STUDY_MODE,
                secondary_grid=secondary, blocks=(5,), B=4, horizon=20,
                reserves_5=lucid_bridge.UNMODIFIED_V9_RESERVES, report_out=report,
                allow_small_b_synthetic=True, allow_non_decision_unknown=True, **strategy.THRESHOLDS)
            self.assertEqual(stats.TrialLedger(ledger).verify_chain(), result["ledger_head"])
            self.assertIn("Lead arm", report.read_text(encoding="utf-8"))
        self.assertEqual(set(result["verdicts"]), set(strategy.PARAM_GRID))
        self.assertEqual(result["n_trials"], sum(registry.PRIOR_MNQ_TRIALS.values()) + len(strategy.PARAM_GRID))
        self.assertTrue(all(v["verdict"] in (stats.KEEP, stats.INSUFFICIENT, stats.CHANGE)
                            for v in result["verdicts"].values()))
        for arm in strategy.PARAM_GRID:
            self.assertGreater(result["composite_overlap"][arm]["generic_trade_days"], 0)
        self.assertTrue(all(np.isfinite(r["mean"]) for r in result["rows"]))
        print("\nsmoke:", json.dumps({"verdict": result["verdict"], "lead": result["lead"],
                                      "overlap": result["composite_overlap"][result["lead"]]}))


if __name__ == "__main__":
    unittest.main(verbosity=2)
