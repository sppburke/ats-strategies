"""Synthetic-only checks of the lunch-squeeze sleeve. Run: python3 -B -m unittest -v test_pack.py

No real bar is read. The synthetic year uses the pinned CME calendar, holidays and early closes included, and is built
by the same `build_grid` that places the real bars.
"""
from copy import deepcopy
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import numpy as np
import pandas as pd

import run_study
import strategy
from harness import lucid_bridge, registry
from harness.data import RESEARCH, BarGrid, build_grid, cme_session_end
from harness.instruments import load_calendar, load_instrument
from harness.optimizer import simulate_generic_trades
from harness.signals import compute_vbreak2_signals
from harness.stats import TrialLedger

MNQ = load_instrument("MNQ")
TICK = MNQ.tick_size


def synthetic_grid(sessions: int = 280, first: str = "2023-01-03", seed: int = 6, trend: float = 4e-5) -> BarGrid:
    """One-minute MNQ-like bars: U-shaped volatility, clustered days, random lunch quietness, thin overnight minutes.

    Half the afternoons trend by `trend` per minute, so any profit here is built in and says nothing about real MNQ.
    trend=0 is a random walk after 12:00 CT, on which the sleeve can only lose its costs.
    """
    rng = np.random.default_rng(seed)
    holidays = load_calendar("cme_equity_index").full_holidays
    m = np.arange(1, 1381)
    x = (m - 931) / 389.0                                # 0 at the cash open, 1 at the 15:00 CT close
    shape = np.where(m < 540, 0.25, np.where(m < 931, 0.45, np.where(m <= 1320, 0.62 + 1.1 * np.exp(-9 * x)
                                                                    + 0.45 * np.exp(-9 * (1 - x)), 0.35)))
    frames, day, price, log_vol = [], np.datetime64(first), 11_000.0, 0.0
    while len(frames) < sessions:
        date = str(day)
        if np.is_busday(day) and date not in holidays:
            log_vol = 0.93 * log_vol + rng.normal(0, 0.12)
            end = cme_session_end(date)
            sigma = 6.5e-4 * np.exp(log_vol) * shape
            sigma[1050:1140] *= np.exp(rng.normal(-0.1, 0.35))
            drift = np.zeros(1380)
            drift[1140:1320] = rng.choice([0, 0, 1, -1]) * trend
            close = price * np.exp(np.cumsum(sigma * rng.standard_normal(1380) + drift))
            opens = np.concatenate([[price], close[:-1]]) + TICK * rng.integers(-1, 2, 1380)
            wick = close[:, None] * sigma[:, None] * np.abs(rng.normal(0, 0.5, (1380, 2)))
            o, c = np.round(opens / TICK) * TICK, np.round(close / TICK) * TICK
            h = np.maximum(np.ceil((np.maximum(o, c) + wick[:, 0]) / TICK) * TICK, np.maximum(o, c))
            low = np.minimum(np.floor((np.minimum(o, c) - wick[:, 1]) / TICK) * TICK, np.minimum(o, c))
            volume = np.maximum(1, np.round(2_500 * shape ** 2 * rng.lognormal(0, 0.4, 1380)))
            keep = (m <= end) & ~((m > 1) & (m < 900) & (m != 61) & (rng.random(1380) < 0.02))
            keep &= ~(np.isin(m, [1066, 1097, 1177]) & (rng.random(1380) < 0.1))
            stamp = (day - 1).astype("datetime64[m]") + 17 * 60 + m
            frames.append(pd.DataFrame({"time": stamp, "open": o, "high": h, "low": low, "close": c,
                                        "volume": volume})[keep])
            price = float(c[end - 1])
        day += 1
    bars = pd.concat(frames, ignore_index=True)
    return build_grid(bars["time"], bars, "synthetic", RESEARCH)


class OnBarClose:
    """The NinjaTrader handler in plain Python: one closed bar at a time, no access to anything later."""

    def __init__(self, squeeze_q, stop_frac):
        self.q, self.k, self.ratios, self.events = squeeze_q, stop_frac, [], []
        self.day = None

    def bar(self, day, tradable, m, o, h, l, c):  # noqa: E741
        t = [int(np.floor(v / TICK + 0.5)) for v in (o, h, l, c)]
        if day != self.day:
            self.day, self.anchor, self.side = day, t[0] if m < 931 else None, 0
            self.morning, self.box = [], []
        if not tradable:
            return
        if 931 <= m <= 1050:
            self.morning.append((t[1], t[2]))
        elif 1051 <= m <= 1140:
            self.box.append((t[1], t[2]))
            if m == 1140:
                self.noon(t[3])
        elif 1141 <= m <= 1245 and self.side:
            beyond = self.side * (t[3] - self.edge)
            if beyond >= max(1, 0.05 * self.width):
                if beyond <= 0.5 * self.width:
                    stop = max(40, beyond + int(np.floor(self.k * self.width + 0.5)))
                    self.events.append((day, m, 1, self.side, stop, 0, 1320))
                self.side = 0

    def noon(self, close):
        if len(self.morning) < 108 or len(self.box) < 81:
            return
        high, low = max(h for h, _ in self.box), min(x for _, x in self.box)
        span = max(h for h, _ in self.morning) - min(x for _, x in self.morning)
        self.width = high - low
        if span <= 0 or self.width <= 0:
            return
        ratio, past = self.width / span, self.ratios[-60:]
        self.ratios.append(ratio)
        if len(past) == 60 and sum(p <= ratio for p in past) <= self.q * 60 + 1e-9 and self.anchor is not None:
            self.side = int(np.sign(close - self.anchor))
            self.edge = high if self.side > 0 else low


def replay(grid, params):
    bot = OnBarClose(**params)
    for d in range(len(grid.days)):
        for m in np.flatnonzero(np.isfinite(grid.C[d])):
            bot.bar(d, not grid.is_shortened[d], int(m), grid.O[d, m], grid.H[d, m], grid.L[d, m], grid.C[d, m])
    return np.asarray(bot.events, dtype=np.int64).reshape(-1, 7)


def staged_grid(closes: dict[int, float], days: int = 61) -> BarGrid:
    """Sixty sessions with W / M = 200 / 400 ticks, then one whose lunch box is 100 ticks: 10,010.00 to 10,035.00.

    That last session opens at 10,000.00, so it is up at noon and may only buy. `closes` moves it after 12:00 CT.
    """
    c = np.full((days, 1381), 10_022.5)
    c[:, 0] = np.nan
    c[:, 1:931] = 10_000.0
    h, low = c.copy(), c.copy()
    h[:, 931:1051], low[:, 931:1051] = 10_050.0, 9_950.0
    h[:, 1051:1141], low[:, 1051:1141] = 10_047.5, 9_997.5
    h[-1, 1051:1141], low[-1, 1051:1141] = 10_035.0, 10_010.0
    for m, price in sorted(closes.items()):
        c[-1, m:], h[-1, m:], low[-1, m:] = price, price, price
    o = c.copy()
    dates = np.arange(np.datetime64("2024-01-02"), np.datetime64("2024-01-02") + days)
    return BarGrid(dates.astype(np.int64), dates.astype(str).tolist(), o, h, low, c, np.where(np.isfinite(c), 100.0, np.nan),
                   ref=np.ones(days, np.int64), session_end=np.full(days, 1380), is_shortened=np.zeros(days, bool))


class PackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grid = synthetic_grid()
        cls.events = {arm: strategy.generate_events(cls.grid, MNQ, p) for arm, p in strategy.PARAM_GRID.items()}

    def test_synthetic_grid_is_realistic(self):
        g = self.grid
        full = ~g.is_shortened
        self.assertGreaterEqual(len(g.days), 180)
        self.assertGreater(g.is_shortened.sum(), 5)
        self.assertLessEqual(max(g.dates), RESEARCH[0])
        self.assertGreater(np.isfinite(g.C[full][:, 931:1321]).mean(), 0.99)    # cash session
        self.assertGreater(np.isfinite(g.C[full][:, 1:931]).mean(), 0.95)       # Globex, with thin minutes missing
        self.assertGreater(np.nanmin(g.V), 0)
        ok = np.isfinite(g.C)
        self.assertTrue((g.L[ok] <= np.minimum(g.O, g.C)[ok]).all() and (g.H[ok] >= np.maximum(g.O, g.C)[ok]).all())
        cash = np.nanmax(g.H[full][:, 931:1321], axis=1) / np.nanmin(g.L[full][:, 931:1321], axis=1) - 1
        self.assertTrue(0.006 < np.median(cash) < 0.03, np.median(cash))

    def test_declared_study_card(self):
        self.assertEqual(strategy.STUDY_MODE, "composite")
        self.assertEqual(sorted(sum(strategy.GRID_LAYOUT, [])), sorted(strategy.PARAM_GRID))
        self.assertTrue(2 <= len(strategy.PARAM_GRID) <= 4)
        for i, q in enumerate((0.35, 0.50)):                                    # layout follows both parameters upward
            for j, k in enumerate((0.75, 1.00)):
                self.assertEqual(strategy.PARAM_GRID[strategy.GRID_LAYOUT[i][j]], {"squeeze_q": q, "stop_frac": k})
        closed = registry.Phase1Registry().status()["closed_families"] if registry.Phase1Registry().path.exists() else []
        self.assertNotIn(registry.normalize_mechanism_key(strategy.MECHANISM_KEY), closed)

    def test_causality_suite_every_arm(self):
        for arm, params in strategy.PARAM_GRID.items():
            with self.subTest(arm):
                receipt = lucid_bridge.verify_causality_suite(self.grid, MNQ, strategy.generate_events, params)
                self.assertGreaterEqual(receipt["perturbation_probes"], 5)
                self.assertEqual(receipt["nan_truncated_probes"], receipt["perturbation_probes"])
                for d, m in ((int(self.events[arm][0, 0]), 1140), (int(self.events[arm][-1, 0]), int(self.events[arm][-1, 1]))):
                    lucid_bridge.assert_causal_strategy(self.grid, MNQ, strategy.generate_events, params, probe_day=d, probe_m=m)
                    lucid_bridge.assert_truncated_future_causal(self.grid, MNQ, strategy.generate_events, params, probe_day=d, probe_m=m)

    def test_a_peeking_version_is_caught(self):
        def peeking(grid, instrument, params):
            ev = strategy.generate_events(grid, instrument, params)
            return ev[[grid.C[d, m + 1] >= grid.C[d, m] for d, m in ev[:, :2]]]     # keeps bars it cannot have seen
        with self.assertRaises(AssertionError):
            lucid_bridge.verify_causality_suite(self.grid, MNQ, peeking, strategy.PARAM_GRID["q50_s100"])

    def test_events_valid_every_arm(self):
        for arm, ev in self.events.items():
            with self.subTest(arm):
                self.assertEqual((ev.dtype, ev.shape[1]), (np.dtype(np.int64), 7))
                lucid_bridge.validate_generic_events(ev, self.grid)
                self.assertTrue(10 <= len(ev) <= 0.5 * len(self.grid.days), len(ev))
                self.assertEqual(set(ev[:, 3].tolist()), {-1, 1})
                self.assertGreaterEqual(ev[:, 4].min(), max(2, strategy.MIN_STOP_TICKS))
                self.assertTrue((ev[:, 5] == 0).all() and (ev[:, 6] <= lucid_bridge.MAX_EXIT_M).all())
                self.assertTrue(((ev[:, 1] >= 1141) & (ev[:, 1] <= 1245)).all())
                self.assertEqual(len(np.unique(ev[:, 0])), len(ev))
                self.assertFalse(self.grid.is_shortened[ev[:, 0]].any())
                paths = simulate_generic_trades(self.grid.O, self.grid.H, self.grid.L, self.grid.C, self.grid.session_end,
                                                ev, TICK, 2, np.zeros((len(self.grid.days), 2)), False, True, False)
                self.assertTrue(np.isfinite(paths).all() and (paths[:, 0] == 1).all())
                self.assertEqual(set(paths[:, 5].astype(int).tolist()), {1, 3})     # stops and timed exits both occur

    def test_bar_by_bar_replay_matches(self):
        for arm, params in strategy.PARAM_GRID.items():
            with self.subTest(arm):
                np.testing.assert_array_equal(replay(self.grid, params), self.events[arm])

    def test_arms_are_monotonic(self):
        ev = self.events
        for k in ("s075", "s100"):                                              # a looser squeeze only adds sessions
            tight, loose = ev[f"q35_{k}"], ev[f"q50_{k}"]
            self.assertLess(len(tight), len(loose))
            np.testing.assert_array_equal(tight, loose[np.isin(loose[:, 0], tight[:, 0])])
        for q in ("q35", "q50"):                                                # a wider stop changes only the stop
            np.testing.assert_array_equal(ev[f"{q}_s075"][:, [0, 1, 2, 3, 5, 6]], ev[f"{q}_s100"][:, [0, 1, 2, 3, 5, 6]])
            self.assertTrue((ev[f"{q}_s075"][:, 4] < ev[f"{q}_s100"][:, 4]).any())
            self.assertTrue((ev[f"{q}_s075"][:, 4] <= ev[f"{q}_s100"][:, 4]).all())

    def test_shares_no_input_with_the_closed_families(self):
        base = self.events["q50_s100"]
        shifted = deepcopy(self.grid)                                           # a back-adjusted feed
        for bars in (shifted.O, shifted.H, shifted.L, shifted.C):
            bars += 1_234.75
        np.testing.assert_array_equal(strategy.generate_events(shifted, MNQ, strategy.PARAM_GRID["q50_s100"]), base)

        d = int(base[len(base) // 2, 0])
        doubled = deepcopy(self.grid)                                           # every earlier session's range times two
        for bars in (doubled.O, doubled.H, doubled.L, doubled.C):
            start = self.grid.O[:d, [1]]
            bars[:d] = start + 2 * (bars[:d] - start)
        events = strategy.generate_events(doubled, MNQ, strategy.PARAM_GRID["q50_s100"])
        np.testing.assert_array_equal(events[events[:, 0] >= d], base[base[:, 0] >= d])
        before, after = compute_vbreak2_signals(self.grid), compute_vbreak2_signals(doubled)
        self.assertNotEqual(before[before[:, 0] == d].tobytes() + before[:, :4].tobytes(),
                            after[after[:, 0] == d].tobytes() + after[:, :4].tobytes())     # VBreak2 does read that range
        self.assertGreater(base[:, 1].min() + 1, 1050)                          # after VORB's last fill minute
        self.assertTrue((base[:, 1] % 30 != 0).mean() > 0.8)                    # not VBreak2's 30-minute closes

    def test_hand_worked_sessions(self):
        def run(closes, arm="q35_s100"):
            grid = staged_grid(closes)
            ev = strategy.generate_events(grid, MNQ, strategy.PARAM_GRID[arm])
            path = simulate_generic_trades(grid.O, grid.H, grid.L, grid.C, grid.session_end, ev, TICK, 0,
                                           np.zeros((len(grid.days), 2)), False, True, False)
            return ev.tolist(), path

        # Box 100 ticks, top 10,035.00. A close at 10,037.00 is 8 ticks out: stop 8 + 100 ticks = 27.00 points.
        ev, path = run({1150: 10_037.0, 1200: 10_060.0})
        self.assertEqual(ev, [[60, 1150, 1, 1, 108, 0, 1320]])
        self.assertEqual(path[0, [1, 2, 3, 4, 5]].tolist(), [1320, 10_037.0, 10_060.0, 23.0, 3])    # timed exit, 15:00 CT
        ev, path = run({1150: 10_037.0, 1200: 10_060.0}, "q35_s075")
        self.assertEqual(ev[0][4], 83)                                          # 8 + 75 ticks
        # 10,010.00 is exactly 108 ticks below the fill: stopped at the far edge of the box.
        self.assertEqual(run({1150: 10_037.0, 1200: 10_010.0})[1][0, [1, 3, 5]].tolist(), [1200, 10_010.0, 1])
        # A gap to 10,001.00 fills at the open, beyond the stop.
        self.assertEqual(run({1150: 10_037.0, 1200: 10_001.0})[1][0, [1, 3, 5]].tolist(), [1200, 10_001.0, 1])
        self.assertEqual(run({1150: 10_036.0})[0], [])                          # 4 ticks out: under 5% of the box
        self.assertEqual(run({1150: 10_047.75, 1160: 10_037.0})[0], [])         # 51 ticks out: jumped, session spent
        self.assertEqual(run({1150: 10_009.0, 1151: 9_990.0})[0], [])           # up at noon, so a downside break is ignored
        self.assertEqual(len(run({1245: 10_037.0})[0]), 1)                      # last trigger minute, 13:45 CT
        self.assertEqual(run({1246: 10_037.0})[0], [])
        self.assertEqual(run({1141: 10_037.0})[0][0][1], 1141)                  # first one

    def test_missing_data_and_short_days(self):
        closes = {1150: 10_037.0}
        for label, damage in {
            "shortened": lambda g: (g.is_shortened.__setitem__(-1, True), g.session_end.__setitem__(-1, 1155)),
            "no noon bar": lambda g: g.C[-1].__setitem__(1140, np.nan),
            "ten box bars missing": lambda g: [a[-1].__setitem__(slice(1060, 1070), np.nan) for a in (g.O, g.H, g.L, g.C, g.V)],
            "empty session": lambda g: [a[-1].__setitem__(slice(None), np.nan) for a in (g.O, g.H, g.L, g.C, g.V)],
        }.items():
            with self.subTest(label):
                grid = staged_grid(closes)
                damage(grid)
                self.assertEqual(len(strategy.generate_events(grid, MNQ, strategy.PARAM_GRID["q50_s100"])), 0)
        self.assertEqual(len(strategy.generate_events(staged_grid(closes, days=60), MNQ, strategy.PARAM_GRID["q50_s100"])), 0)

    def test_end_to_end_lucid_smoke(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(
                os.environ, {"HARNESS_STUDY_S": "", "HARNESS_RESERVATION_ID": ""}):
            secondary = synthetic_grid(seed=7)
            result = lucid_bridge.run_phase1_lucid_study(
                "phase1_slot06_synthetic_smoke", self.grid, strategy.generate_events, strategy.PARAM_GRID,
                strategy.GRID_LAYOUT, study_s=4, mode=strategy.STUDY_MODE, secondary_grid=secondary,
                eras={"synthetic_a": ("2023-07-10", "2023-10-13"), "synthetic_b": ("2023-10-16", "2024-02-02")},
                warmup_end_date="2023-07-10", ledger_path=Path(tmp) / "trials.jsonl", report_out=Path(tmp) / "decision.md",
                reserves_5=lucid_bridge.UNMODIFIED_V9_RESERVES, B=4, horizon=20, blocks=(5,),
                allow_small_b_synthetic=True, allow_non_decision_unknown=True, **strategy.THRESHOLDS)
            self.assertEqual(TrialLedger(Path(tmp) / "trials.jsonl").verify_chain(), result["ledger_head"])
            self.assertEqual(result["n_trials"], sum(registry.PRIOR_MNQ_TRIALS.values()) + len(strategy.PARAM_GRID))
            self.assertIn("Decisions", (Path(tmp) / "decision.md").read_text(encoding="utf-8"))
            self.assertEqual(set(result["verdicts"]), set(strategy.PARAM_GRID))
            self.assertTrue(all(np.isfinite(r["mean"]) for r in result["rows"]))
            for arm in strategy.PARAM_GRID:
                self.assertGreater(result["composite_overlap"][arm]["generic_trade_days"], 0)

            # run_study.py: the same call with the real loaders and the host's study number.
            with mock.patch.dict(os.environ, {"HARNESS_STUDY_S": "5"}), \
                    mock.patch.object(run_study.data, "load_unadj_dev", return_value=self.grid) as primary, \
                    mock.patch.object(run_study.data, "load_nt_backadj", return_value=secondary) as backadj, \
                    mock.patch.object(run_study.lucid_bridge, "run_phase1_lucid_study", return_value=result) as study, \
                    mock.patch("builtins.print") as printed:
                summary = run_study.main()
            primary.assert_called_once_with()
            backadj.assert_called_once_with("research")
            kw = study.call_args.kwargs
            pack = Path(run_study.__file__).resolve().parent
            self.assertEqual((kw["study_s"], kw["B"]), (5, registry.min_bootstrap_for_study(5)))
            self.assertEqual((kw["ledger_path"], kw["report_out"]), (pack / "ledger/trials.jsonl", pack / "reports/decision.md"))
            self.assertEqual(kw["eras"], {"era_2020_2023": ("2020-05-26", "2023-12-31"), "era_2024_2026": ("2024-01-01", "2026-07-31")})
            self.assertEqual((kw["warmup_end_date"], kw["mode"], kw["blocks"]), ("2020-05-26", "composite", (21, 63)))
            self.assertEqual({k: kw[k] for k in strategy.THRESHOLDS}, strategy.THRESHOLDS)
            self.assertIs(kw["reserves_5"], lucid_bridge.UNMODIFIED_V9_RESERVES)
            self.assertNotIn("allow_small_b_synthetic", kw)
            self.assertEqual(json.loads(printed.call_args.args[0])["lead"], summary["lead"])
            self.assertEqual({len(a["eras"]) for a in summary["arms"].values()}, {2})


if __name__ == "__main__":
    unittest.main()
