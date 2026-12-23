"""Checks strategy.py and run_study.py on synthetic MNQ bars. Run: python3 -B -m unittest -v test_pack.py"""
from contextlib import redirect_stdout
from dataclasses import replace
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from harness import lucid_bridge, registry, sim_core  # noqa: E402
from harness.data import LAST_M, BarGrid, _reference_minute, cme_session_end  # noqa: E402
from harness.instruments import load_instrument  # noqa: E402
import run_study  # noqa: E402
import strategy  # noqa: E402
from strategy import CONTROL, DECISION_M, GRID_LAYOUT, PARAM_GRID, THRESHOLDS, generate_events  # noqa: E402

MNQ = load_instrument("MNQ")
SYNTHETIC = dict(allow_small_b_synthetic=True, allow_non_decision_unknown=True, B=4, horizon=20, blocks=(5,))
DAY, DEC, SLEEVE, SIDE, STOP, TARGET, EXIT = range(7)


def synthetic_grid(seed=7):
    """310 sessions on real CME dates: 160 of warm-up, then 75 in each canonical era. Every price is on the tick.

    Volatility clusters across days and is U-shaped within them. A few minutes are missing, on the tape and at decisions.
    """
    rng = np.random.default_rng(seed)
    dates = []
    for start, n in (("2019-09-16", 160), ("2023-06-05", 75), ("2024-10-01", 75)):
        full = [d for d in pd.bdate_range(start, periods=n + 12).strftime("%Y-%m-%d") if cme_session_end(d) not in (915, 930)]
        dates += full[:n]
    nd, m = len(dates), np.arange(LAST_M + 1)
    end = np.array([cme_session_end(d) for d in dates])

    state = np.zeros(nd)
    for d in range(1, nd):
        state[d] = 0.9 * state[d - 1] + 0.16 * rng.standard_normal()
    cash = np.maximum(m - 930, 0)
    shape = np.where(m < 931, 0.35, 0.75 + 1.9 * np.exp(-cash / 25) + 0.6 * np.exp(-(1320 - np.minimum(m, 1320)) / 25))
    sigma = 7.5 * np.exp(state + 0.15 * rng.standard_normal(nd))[:, None] * shape
    trend = rng.choice([-1.0, 0.0, 1.0], nd)[:, None] * (cash > 0) * 0.05
    step = sigma * (trend + rng.standard_t(5, (nd, LAST_M + 1)) * np.sqrt(3 / 5))
    step[:, 0] = 0.0

    ticks = np.rint((12000.0 + np.cumsum(step, axis=1) + 40 * np.cumsum(rng.standard_normal(nd))[:, None]) * 4)
    close = ticks / 4
    open_ = np.column_stack([close[:, 0], close[:, :-1]])
    wick = np.rint(np.abs(rng.standard_normal((2, nd, LAST_M + 1))) * sigma * 2) / 4
    high, low = np.maximum(open_, close) + wick[0], np.minimum(open_, close) - wick[1]
    volume = np.rint(400 * shape * rng.uniform(0.5, 1.5, (nd, LAST_M + 1))) + 1

    gone = (m == 0) | (m > end[:, None]) | ((m < 900) & (rng.random((nd, LAST_M + 1)) < 0.02))
    gone[200, 990] = gone[215, 1005] = gone[230, 960] = True
    for bars in (open_, high, low, close, volume):
        bars[gone] = np.nan
    days = np.array(dates, dtype="datetime64[D]").astype(np.int64)
    return BarGrid(days, dates, open_, high, low, close, volume, session_end=end, is_shortened=end <= 1320,
                   ref=np.array([_reference_minute(d) for d in days]), dataset_id="synthetic_mnq",
                   cutoff_utc="2026-08-01T00:00:00Z")


GRID = synthetic_grid()
EVENTS = {arm: generate_events(GRID, MNQ, params) for arm, params in PARAM_GRID.items()}


def streaming_twin(grid, eta):
    """strategy.py rewritten bar by bar, holding only what a NinjaTrader OnBarUpdate at OnBarClose would hold."""
    cash_ranges, overnight_ranges, moves = [], [], {m: [] for m in DECISION_M}
    rows = []
    for d in range(len(grid.dates)):
        on_high = cash_high = -np.inf
        on_low = cash_low = np.inf
        on_open = cash_open = last = rho = normal = None
        on_bars = cash_bars = 0
        today = {}
        for m in range(1, int(grid.session_end[d]) + 1):
            o, h, l, c = grid.O[d, m], grid.H[d, m], grid.L[d, m], grid.C[d, m]     # noqa: E741
            if np.isfinite(c):
                if 121 <= m <= 930:
                    on_open = o if on_open is None else on_open
                    on_high, on_low, on_bars = max(on_high, h), min(on_low, l), on_bars + 1
                elif 931 <= m <= 1320:
                    if m == 931:
                        cash_open = o
                        if len(cash_ranges) >= 120 and on_bars >= 400:
                            normal = np.median(cash_ranges[-120:])
                            ratio = np.mean(cash_ranges[-5:]) / normal
                            ratio *= (on_high - on_low) / np.median(overnight_ranges[-120:])
                            rho = min(max(np.sqrt(ratio), 0.5), 2.0)
                    cash_high, cash_low, cash_bars, last = max(cash_high, h), min(cash_low, l), cash_bars + 1, c
            if m not in DECISION_M or cash_open is None:
                continue
            today[m] = abs(last - cash_open)
            if not np.isfinite(c) or rho is None or grid.is_shortened[d]:
                continue
            band = 0.5 * np.mean(moves[m][-14:])
            side = int(c > max(cash_open, on_open) + band) - int(c < min(cash_open, on_open) - band)
            if side:
                left = 1320 - m
                stop = max(40, round(0.25 * rho * normal * np.sqrt(left / 390) / 0.25))
                rows.append((d, m, 1, side, stop, 4 * stop, m + int(left * min(1.0, rho ** eta))))
        if not grid.is_shortened[d] and cash_open is not None and cash_bars >= 300 and on_bars >= 400:
            cash_ranges.append(cash_high - cash_low)
            overnight_ranges.append(on_high - on_low)
            for m in DECISION_M:
                moves[m].append(today[m])
    return np.array(rows, dtype=np.int64)


class Strategy(unittest.TestCase):
    def test_causality_suite_every_arm(self):
        for arm, params in PARAM_GRID.items():
            with self.subTest(arm):
                self.assertGreaterEqual(lucid_bridge.verify_causality_suite(GRID, MNQ, generate_events, params)
                                        ["nan_truncated_probes"], 5)

    def test_causality_at_every_kind_of_minute(self):
        day = int(EVENTS[CONTROL][len(EVENTS[CONTROL]) // 3, DAY])
        for arm, params in PARAM_GRID.items():
            for m in (120, 930, 931, 960, 989, 990, 1080, 1320):
                with self.subTest(arm=arm, m=m):
                    lucid_bridge.assert_causal_strategy(GRID, MNQ, generate_events, params, probe_day=day, probe_m=m)
                    lucid_bridge.assert_truncated_future_causal(GRID, MNQ, generate_events, params, probe_day=day, probe_m=m)

    def test_suite_catches_a_strategy_that_peeks(self):
        def peeks(grid, instrument, params):
            events = generate_events(grid, instrument, params)
            later = grid.C[events[:, DAY], events[:, DEC] + 1] - grid.C[events[:, DAY], events[:, DEC]]
            return events[events[:, SIDE] * later > 0]                      # keep what the next bar confirms
        with self.assertRaises(AssertionError):
            lucid_bridge.verify_causality_suite(GRID, MNQ, peeks, PARAM_GRID[CONTROL])

    def test_events_valid_every_arm(self):
        scored = int((~GRID.is_shortened).sum()) - 120
        for arm, events in EVENTS.items():
            with self.subTest(arm):
                lucid_bridge.validate_generic_events(events, GRID)
                self.assertEqual((events.dtype, events.shape[1]), (np.int64, 7))
                self.assertTrue(np.isfinite(events.astype(float)).all())
                self.assertGreaterEqual(events[:, STOP].min(), 40)
                np.testing.assert_array_equal(events[:, TARGET], 4 * events[:, STOP])
                self.assertLessEqual(events[:, EXIT].max(), 1320)
                self.assertGreaterEqual((events[:, EXIT] - events[:, DEC]).min(), 120)
                self.assertFalse(GRID.is_shortened[events[:, DAY]].any())
                self.assertEqual(set(events[:, SIDE]), {-1, 1})
                traded_days = len(set(events[:, DAY]))
                self.assertTrue(0.5 * scored < traded_days <= scored, traded_days)

    def test_matches_bar_by_bar_twin(self):
        for arm, params in PARAM_GRID.items():
            with self.subTest(arm):
                np.testing.assert_array_equal(EVENTS[arm], streaming_twin(GRID, params["horizon_eta"]))

    def test_arms_differ_only_in_exit_and_cut_opposite_days(self):
        fixed, hot, quiet = (EVENTS[a] for a in (CONTROL, "hot_days_shorter", "quiet_days_shorter"))
        for other in (hot, quiet):
            np.testing.assert_array_equal(fixed[:, :EXIT], other[:, :EXIT])
        self.assertTrue((fixed[:, EXIT] == 1320).all())
        rho = strategy.session_state(GRID)["rho"][fixed[:, DAY]]
        np.testing.assert_array_equal(hot[rho <= 1, EXIT], 1320)
        np.testing.assert_array_equal(quiet[rho >= 1, EXIT], 1320)
        self.assertTrue((hot[rho > 1.05, EXIT] < 1320).all() and (quiet[rho < 0.95, EXIT] < 1320).all())
        self.assertGreater(min((rho > 1.05).sum(), (rho < 0.95).sum()), 50)

    def test_constant_added_to_a_session_changes_nothing(self):
        shift = (np.arange(len(GRID.dates)) // 40 * 250.0)[:, None]         # what back-adjustment does at each roll
        adjusted = replace(GRID, O=GRID.O + shift, H=GRID.H + shift, L=GRID.L + shift, C=GRID.C + shift)
        for arm, params in PARAM_GRID.items():
            np.testing.assert_array_equal(EVENTS[arm], generate_events(adjusted, MNQ, params))

    def test_no_decision_without_a_bar(self):
        for d, m in ((200, 990), (230, 960)):
            self.assertFalse(((EVENTS[CONTROL][:, DAY] == d) & (EVENTS[CONTROL][:, DEC] == m)).any())


class HandWorkedTrades(unittest.TestCase):
    """One long, decided at 09:00 CT and filled at 100.00, with a 40-tick stop at 90.00 and a 160-tick target at 140.00."""

    def exit_of(self, bars, exit_m=970):
        o, h, l, c = (np.full((1, LAST_M + 1), 100.0) for _ in range(4))        # noqa: E741
        for m, (bo, bh, bl, bc) in bars.items():
            o[0, m], h[0, m], l[0, m], c[0, m] = bo, bh, bl, bc
        grid = replace(GRID, days=GRID.days[:1], dates=GRID.dates[:1], O=o, H=h, L=l, C=c, V=o, ref=GRID.ref[:1],
                       session_end=np.array([LAST_M]), is_shortened=np.array([False]))
        A, events = np.full(1, 200.0), np.array([[0, 960, 1, 1, 40, 160, exit_m]])
        tape = lucid_bridge.build_phase1_tape(grid, A, events, mode="standalone")
        path = lucid_bridge.price_phase1_tape(grid, A, *tape, lucid_bridge.SCENARIOS["base"], warmup_end_date="2019-01-01")[0][0]
        return path[1], path[2], path[3]                                        # minute, points, reason

    def test_six_trades(self):
        for name, bars, expected in (
            ("stop", {963: (100, 100, 90, 95)}, (963, -10.0, 1)),
            ("gap through the stop", {963: (85, 86, 84, 85)}, (963, -15.0, 1)),
            ("target", {963: (100, 140.25, 100, 140)}, (963, 40.0, 2)),
            ("a touch is not a target fill", {963: (100, 140, 100, 139), 970: (100, 100, 100, 103)}, (970, 3.0, 3)),
            ("stop first when a bar holds both", {963: (100, 141, 89, 100)}, (963, -10.0, 1)),
            ("timed exit at the close", {970: (100, 104, 99, 103)}, (970, 3.0, 3)),
        ):
            with self.subTest(name):
                self.assertEqual(self.exit_of(bars), expected)


class Study(unittest.TestCase):
    def test_bridge_smoke(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = lucid_bridge.run_phase1_lucid_study(
                "slot02_smoke", GRID, generate_events, PARAM_GRID, GRID_LAYOUT, study_s=4, eras=run_study.ERAS,
                warmup_end_date=run_study.WARMUP_END, ledger_path=Path(tmp) / "trials.jsonl", mode="standalone",
                reserves_5=lucid_bridge.UNMODIFIED_V9_RESERVES, **THRESHOLDS, **SYNTHETIC)
        self.assertEqual(set(result["verdicts"]), set(PARAM_GRID))
        self.assertTrue(all(np.isfinite(r["mean"]) for r in result["rows"]))

    def test_stage2_script_under_a_host_reservation(self):
        """run_study.main() as the host runs it, on a tape where trading halts across one scheduled exit."""
        arm, A = "hot_days_shorter", np.full(len(GRID.dates), 200.0)

        def price(grid):
            tape = lucid_bridge.build_phase1_tape(grid, A, generate_events(grid, MNQ, PARAM_GRID[arm]), mode="standalone")
            return lucid_bridge.price_phase1_tape(grid, A, *tape, lucid_bridge.SCENARIOS["base"], warmup_end_date="2019-01-01")[0]
        reached = (price(GRID)[:, 3] == 3) & (EVENTS[arm][:, EXIT] < 1320) & (EVENTS[arm][:, DAY] > 160)
        d, exit_m = EVENTS[arm][reached][0][[DAY, EXIT]]
        halted = replace(GRID, **{k: getattr(GRID, k).copy() for k in "OHLCV"})
        for bars in (halted.O, halted.H, halted.L, halted.C, halted.V):
            bars[d, exit_m - 5:exit_m + 10] = np.nan
        with self.assertRaisesRegex(ValueError, "Missing exit bar"):            # why run_study drops the session
            price(halted)

        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "reports").mkdir()                                           # the launcher makes ledger/ and reports/
            host = registry.Phase1Registry(tmp / "registry" / "phase1_lucid_mnq.jsonl")
            row = host.reserve(strategy.MECHANISM_KEY, PARAM_GRID, pack_id="phase1_slot02_vol_scaled_hold", slot=2,
                               dataset_hashes={"synthetic": "0" * 64}, code_version="a" * 40,
                               pack_ledger_path=tmp / "ledger" / "trials.jsonl", **THRESHOLDS)
            env = {"HARNESS_STATE": str(tmp), "HARNESS_CODE_VERSION": "a" * 40, "HARNESS_STUDY_S": str(row["study_s"]),
                   "HARNESS_RESERVATION_ID": row["reservation_id"]}
            out = io.StringIO()
            with (mock.patch.dict(os.environ, env), mock.patch.object(run_study, "PACK", tmp), redirect_stdout(out),
                  mock.patch.object(run_study.data, "load_unadj_dev", lambda: halted),
                  mock.patch.object(run_study.data, "load_nt_backadj", lambda mode: GRID)):
                run_study.main()
            summary = json.loads(out.getvalue())
            self.assertEqual(json.loads((tmp / "reports" / "summary.json").read_text()), summary)
            self.assertIn("Phase-1 LucidPro", (tmp / "reports" / "decision.md").read_text())
            trials = [json.loads(line) for line in (tmp / "ledger" / "trials.jsonl").read_text().splitlines()]
        self.assertEqual([t["status"] for t in trials], ["GENESIS"] + ["PRE_REGISTERED"] * 3 + ["COMPLETED"] * 3)
        self.assertGreaterEqual(summary["B"], 1000)
        self.assertIn(GRID.dates[d], summary["sessions_dropped"]["primary"])
        self.assertEqual(summary["sessions_dropped"]["secondary"], [])
        # The contrast rebuilds the arms outside the bridge, so it has to land on the bridge's dollars.
        for era in run_study.ERAS:
            per_day = {a: summary["arms"][a][era]["mean_per_day"] for a in PARAM_GRID}
            for a, b in run_study.CONTRASTS:
                self.assertAlmostEqual(summary["horizon_contrasts"][f"{era}: {a} minus {b}"]["usd_per_day"],
                                       per_day[a] - per_day[b], places=1)

    def test_one_micro_fits_the_funded_risk_cap(self):
        """At a full $2,000 of room the funded account can always size the median trade, and the eval passes on it."""
        stop = float(np.median(EVENTS[CONTROL][:, STOP]))
        self.assertGreaterEqual(sim_core._funded_size(stop * 0.25, np.inf, 0.0, 2000.0, 0.075, 0.2, 100.0, 40, 2.0, 2.0)[0], 1)
        self.assertGreaterEqual(sim_core._eval_size(stop * 0.25, stop, np.inf, 0.0, -2000.0, 3025.0, 40, 2.0, 2.0)[0], 1)


if __name__ == "__main__":
    unittest.main()
