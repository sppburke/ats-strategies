"""Focused replay and reporting regressions. Run with python3 -B test_capacity_fixed.py."""
import sys
sys.dont_write_bytecode = True

from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

import os

HERE = Path(__file__).resolve().parent
cache = HERE / ".cache" / "tests"
cache.mkdir(parents=True, exist_ok=True)
os.environ["CAPACITY_CACHE_DIR"] = str(cache)
sys.path.insert(0, str(HERE / "lib_fixed"))
import capacity
import finals
import capsum
import book

capacity.CACHE_DIR = cache


class FeatureTests(unittest.TestCase):
    def bars(self, days, width):
        shape = (len(days), width)
        return {"days": days.to_numpy("datetime64[D]"), "O": np.ones(shape), "C": np.ones(shape),
                "H": np.ones(shape), "L": np.ones(shape), "V": np.full(shape, 25.), "U2": np.full(shape, 4.)}

    def profile(self, m):
        shape = m["O"].shape
        return {"v50": np.full(shape, 100.), "v25": np.full(shape, 80.), "u0": np.ones(shape)}

    def test_profiles_require_prior_observations(self):
        days = pd.date_range("2020-01-01", periods=22)
        m = self.bars(days, 2)
        # A missing observation delays support at just this clock minute.
        m["V"][0, 1] = m["U2"][0, 1] = np.nan
        day_bars = pd.DataFrame({"volume": 1000., "close": np.arange(len(days))}, index=days)
        with (patch.dict(capacity._MAT, NQ=m, MNQ=m), patch.dict(capacity._DAY, {}, clear=True),
              patch.object(capacity.bars, "daily", return_value=day_bars)):
            pr = capacity._build_profiles("NQ")
            df = capacity.daily("NQ")
            self.assertTrue(np.isnan(df.iloc[0]).all())
            self.assertTrue(np.isnan(df["sigma_D"].iloc[20]))
            self.assertAlmostEqual(df["sigma_D"].iloc[21], 4.)
            self.assertTrue(np.isnan(pr["v25"][:20]).all())
            np.testing.assert_array_equal(pr["v50"][20], [25., np.nan])
            np.testing.assert_array_equal(pr["u0"][21], [2., 2.])
            with patch.dict(capacity._PROF, NQ=pr, MNQ=pr):
                f = capacity.fill_features("NQ", [0, 20, 21], [0, 1, 1], "conservative")
                np.testing.assert_array_equal(f["supported"], [False, False, True])
                self.assertTrue(np.isnan(f["Vhat"][0]))

    def test_five_contiguous_completed_minutes(self):
        m = self.bars(pd.date_range("2020-03-03", periods=2), 10)
        m["O"][0, 3] = np.nan
        m["V"][0, 3] = m["U2"][0, 3] = np.nan
        with patch.dict(capacity._MAT, NQ=m), patch.dict(capacity._PROF, NQ=self.profile(m)):
            f = capacity._book_forecast("NQ", np.array([0, 0, 1]), np.array([8, 9, 0]), capacity.settings("base")[1])
        np.testing.assert_array_equal(f[0], [100., 25., 100.])
        np.testing.assert_array_equal(f[1], [1., 2., 1.])

    def test_cash_and_fast_windows_from_calendar(self):
        # Ordinary session, early close, Independence Day and the Carter day of mourning.
        days = pd.DatetimeIndex(["2024-01-05", "2024-11-29", "2024-07-04", "2025-01-09"])
        m = self.bars(days, capacity.NMIN)
        for d, last_end in enumerate((1380, 1155, 1140, 1203)):
            m["O"][d, last_end:] = np.nan
        m["U2"][:] = 1.
        with patch.dict(capacity._MAT, NQ=m), patch.dict(capacity._PROF, NQ=self.profile(m)):
            _, _, cash, fast = capacity._book_forecast("NQ", np.array([0,0,0,0,0,1,1,2,3]),
                                                np.array([929,930,936,1319,1320,1139,1140,930,930]),
                                                capacity.settings("base")[1])
        np.testing.assert_array_equal(cash, [False, True, True, True, False, True, False, False, False])
        np.testing.assert_array_equal(fast, [False, True, False, True, False, True, False, False, False])

    def test_family_quantiles_before_credit(self):
        days = pd.date_range("2020-01-01", periods=22)
        mini = self.bars(days, 1)
        micro = self.bars(days, 1)
        mini["V"][:, 0] = np.r_[np.repeat(300., 7), np.repeat(100., 15)]
        micro["V"][:, 0] = np.r_[np.repeat(100., 7), np.repeat(4100., 7), np.repeat(100., 8)]
        def daily_bars(root):
            v = mini if root == "NQ" else micro
            return pd.DataFrame({"volume": v["V"][:, 0], "close": np.arange(22)}, index=days)
        with (patch.dict(capacity._MAT, NQ=mini, MNQ=micro), patch.dict(capacity._DAY, {}, clear=True),
              patch.object(capacity.bars, "daily", daily_bars)):
            self.assertAlmostEqual(capacity.daily("NQ")["D50"].iloc[-1], 105.)
            with patch.dict(capacity._PROF, NQ=capacity._build_profiles("NQ"), MNQ=capacity._build_profiles("MNQ")):
                f = capacity.fill_features("MNQ", [21], [0], "base")
                self.assertTrue(f["supported"][0])
                self.assertEqual(f["family_Vhat"][0], 105.)
            combined = mini["V"][:21,0] + .05 * micro["V"][:21,0]
            self.assertEqual(np.median(combined), 305.)

    def test_next_bar_skips_gaps_and_crosses_sessions(self):
        m = self.bars(pd.date_range("2020-01-01", periods=2), 4)
        m["O"][0, 1:3] = m["O"][1, :2] = np.nan
        with patch.dict(capacity._MAT, NQ=m):
            di, k = capacity.next_indices("NQ", [0, 0, 1, -1], [0, 3, 3, -1])
        np.testing.assert_array_equal(di, [0, 1, -1, -1])
        np.testing.assert_array_equal(k, [3, 2, -1, -1])


class LocationTests(unittest.TestCase):
    def test_last_partial_bar_and_order_lifetime(self):
        days = np.array(["2024-01-05", "2024-01-08"], dtype="datetime64[D]")
        m = {key: np.full((2, 1380), np.nan) for key in ("O", "C", "L", "H")}
        for field in m:
            m[field][:, 1307:] = 26010
        m["days"] = days
        # The 73-minute primary series starts its 66-minute closing bar at 1314.
        # At this price the old relative tolerance also admitted the adjacent tick.
        m["O"][0, [1307, 1319]] = 26000.25
        m["O"][0, 1314] = 26000
        m["C"][0, [1316, 1322, 1333]] = 26005
        m["O"][0, 1325] = 26005
        m["C"][0, 1326] = 26006
        m["L"][0, [1316, 1320]] = 26000
        fri = "2024-01-05 16:00"
        sat = "2024-01-06 16:00"
        with patch.object(capacity, "matrices", return_value=m):
            near = []
            di, k, ok = capacity.locate("NQ", [fri, fri, sat], [26000.25, 26006, 26010], 73, "market", approx=near)
            # the second price is nowhere in the closing bar: placed at that bar's first minute and reported;
            # the Saturday stamp has no session and stays unmatched
            np.testing.assert_array_equal((di, k, ok), ([0, 0, -1], [1319, 1314, -1], [True, True, False]))
            self.assertEqual(near, [1])

            kinds = ["market", "market", "market", "stop", "limit", "market"]
            names = ["Close", "Close", "Exit on session close", "Stop1", "Target1", "Close"]
            entry = (np.zeros(6, int), np.array([1300, 1319, 1319, 1319, 1319, 1340]))
            _, k, _ = capacity.locate("NQ", [fri] * 6, [26000, 26005, 26005, 26004, 26004, 26005],
                                       73, kinds, exit_names=names, entry=entry)
            # the last exit's price occurs only before its entry (minute 1340): it is placed at the first
            # minute from the entry on (never before it), not at the earlier match
            np.testing.assert_array_equal(k, [1314, 1333, 1379, 1320, 1320, 1340])

    def test_applied_fill_resolution(self):
        meta = {"fill_resolution": "High", "bar_type": "Minute", "bar_value": 73, "base_settings": {
            "OrderFillResolutionType": "Minute", "OrderFillResolutionValue": 1}}
        self.assertEqual(capacity._fill_period(meta), 1)
        meta["base_settings"]["OrderFillResolution"] = "Standard"
        self.assertEqual(capacity._fill_period(meta, period=73), 1)
        prefix = "StrategyBasePropertyGridEditorPDEX_OrderFillResolution"
        meta["settings_actual"] = {prefix: "Standard"}
        self.assertEqual(capacity._fill_period(meta), 73)
        for unit, value in (("Minute", "5"), ("Tick", "1"), ("Second", "1")):
            meta["settings_actual"] = {prefix: "High", prefix + "Type": unit, prefix + "Value": value}
            with self.subTest(unit=unit, value=value), self.assertRaises(ValueError):
                capacity._fill_period(meta, period=1)
        for spec in ({"fill_resolution": "High"}, {"fill_resolution": "Unknown"}):
            with self.assertRaises(ValueError):
                capacity._fill_period(spec)

    def test_rejected_run_never_reads_capacity_trades(self):
        with (patch.object(capacity.parity, "valid", return_value="failed before starting"),
              patch.object(capacity.sel, "read_trades") as read):
            with self.assertRaises(ValueError):
                capacity.Trades("stale")
            read.assert_not_called()


class PricingTests(unittest.TestCase):
    def test_anchored_impact_preserves_one_lot_and_yscale(self):
        f = {"Vhat": np.array([100., 100.]), "sigma": np.array([20., 10.]),
             "kI": 1., "Y": 1., "J1": np.array([1., 3.])}
        np.testing.assert_allclose(capacity._impact(f, 1, True), [0., 0.])
        np.testing.assert_allclose(capacity._impact(f, 4, True, .5), [1., 1.5])
        np.testing.assert_allclose(capacity._impact(f, 4), [4., 6.])

    def replay(self, scenario="conservative", *, entry_kind="market", next_bars=(25.,), end=None,
               warmup=False, entry_price=99.75, exit_name="Target1", extra_market=False, next_volume=100):
        """A target touches 100 at the close. Its next bar trades at 98 in the following session."""
        cal = pd.date_range("2024-01-02", periods=2)
        shape = (2, capacity.NMIN)
        m = {key: np.full(shape, np.nan) for key in ("O", "H", "L", "C", "V", "U2")}
        m["days"] = cal.to_numpy("datetime64[D]")
        profiles = {key: np.full(shape, 1.) for key in ("v50", "v25", "u0")}
        def bar(d, k, o, h, lo, volume, forecast, sigma):
            for key, v in {"O": o, "H": h, "L": lo, "C": o, "V": volume, "U2": sigma**2}.items():
                m[key][d, k] = v
            for key in ("v50", "v25"):
                profiles[key][d, k] = forecast
            profiles["u0"][d, k] = sigma
        bar(0, capacity.NMIN-2, 99.75, 100.25, 99.5, 200, 500, 2)
        bar(0, capacity.NMIN-1, 100, 100, 99.5, 100, 500, 1)
        for k, forecast in enumerate(next_bars, start=1):
            bar(1, k, 98, 99, 97, next_volume, forecast, 10)
        if warmup:
            profiles["u0"][0, :] = np.nan
        t = pd.DataFrame({"t_in": [pd.Timestamp("2024-01-02 15:59")], "t_out": [pd.Timestamp("2024-01-02 16:00")],
                          "entry": [entry_price], "exit": [100.], "ticks": [1.], "dir": [1], "exit_name": [exit_name]})
        day = pd.DataFrame({"sigma_D": 1., "D25": 10000., "D50": 10000.}, index=cal)
        if extra_market:
            t = pd.concat([t, t.assign(exit_name="Close")], ignore_index=True)
        meta = {"instrument": "NQ", "bar_value": 1}
        # Fallback clips are priced on demand when a contract size is requested.
        for fixture in (patch.object(capacity.parity, "valid", return_value=None),
                        patch.object(capacity.parity, "meta", return_value=meta),
                        patch.object(capacity.sel, "calendar", return_value=cal if end is None else cal[:1]),
                        patch.object(capacity, "matrices", return_value=m),
                        patch.object(capacity, "profiles", return_value=profiles),
                        patch.object(capacity, "daily", return_value=day)):
            self.enterContext(fixture)
        return capacity.Trades("fixture", scenario, trades=t, end=end, entry_kind=entry_kind)

    def test_passive_rule_and_touch_on_both_sides(self):
        f = dict(H=np.full(4, 100.), L=np.full(4, 97.75), Vreal=np.full(4, 800.), wcap=np.full(4, 100.), kp=1.)
        # Ten bins, with two touches and two prints one tick through.
        prices = [100., 97.75, 99.75, 98.]
        sides = np.array([-1, 1, -1, 1])
        for scenario, expected in (("sel", [5, 5, 20, 20]), ("base", [5, 5, 20, 20]),
                                   ("conservative", [0, 0, 2, 2]), ("stress_cons", [0, 0, 2, 2])):
            name, sh, _ = capacity.settings(scenario)
            actual = capacity._passive_room(f, prices, sides, sh, capacity.P["instruments"]["NQ"][name])
            np.testing.assert_array_equal(actual, expected)

    def test_fallback_cost_cap_gap_and_overnight_settlement(self):
        tr = self.replay(next_bars=(2000.,), next_volume=2000.)
        ce, cx, filled, _, over = tr.cost(3)
        self.assertEqual(filled[0], 0)
        self.assertFalse(over[0])
        # All three fit the next open's immediate cap and pay its eight ticks of adverse drift.
        expected = 8 + 8 * 1.5 / 2 + 2.2 * 1.75 * 10 * np.sqrt(3/2000) + .7
        self.assertAlmostEqual(cx[0], expected)
        np.testing.assert_allclose(tr.daily_net(3)[0], [1-ce[0], -expected])
        narrowed = self.replay(end="2024-01-02", next_bars=(2000.,), next_volume=2000.)
        np.testing.assert_allclose(narrowed.daily_net(3)[0], [1-ce[0]])

    def test_fallback_carries_infinite_impact_and_terminal_is_unresolved(self):
        tr = self.replay(next_bars=(0., 2000.), next_volume=2000.)
        cost = tr.cost(3)
        same_open = self.replay(next_bars=(2000.,), next_volume=2000.)
        self.assertAlmostEqual(cost[1][0], same_open.cost(3)[1][0])
        self.assertTrue(cost[4][0])
        for remaining in ((), (0.,), (25.,)):
            tr = self.replay(next_bars=remaining)
            self.assertTrue(np.isnan(tr.cost(3)[1][0]))
            # The unresolved trade, including any executed child, contributes no sessions.
            np.testing.assert_array_equal(tr.daily_net(3)[0], [0., 0.])
            self.assertEqual(tr.unresolved_trades, 1)

    def test_missing_fallback_history_depends_on_size(self):
        tr = self.replay("base", next_bars=(np.nan,), extra_market=True)
        # Two lots fill passively. The third needs the observed bar without a forecast.
        np.testing.assert_array_equal(tr.supported(2), [True, True])
        np.testing.assert_array_equal(tr.supported(3), [False, True])
        cv, _ = capacity.curve("fixture", sizes=[2, 3], trades_obj=tr)
        np.testing.assert_array_equal(cv["trades"], [2, 2])
        np.testing.assert_array_equal(cv["unsupported fills"], [0, 1])
        np.testing.assert_array_equal(cv["unsupported trades"], [0, 1])
        np.testing.assert_array_equal(cv["unresolved trades"], [0, 1])
        d, c, *_ = tr.daily_net(3)
        self.assertTrue(np.isfinite(c[1]))
        self.assertTrue(np.isnan(c[0]))
        np.testing.assert_allclose(d, [1 - c[1], 0.])
        self.assertAlmostEqual(cv["cost/trade"].iloc[1], c[1])
        terminal = self.replay("base", next_bars=(), extra_market=True)
        cv, _ = capacity.curve("fixture", sizes=[3], trades_obj=terminal)
        self.assertEqual((cv["trades"][0], cv["unsupported fills"][0], cv["unresolved trades"][0]), (2, 0, 1))
        self.assertAlmostEqual(cv["usd/day"][0], cv["net/trade"][0] * 3 * 5. / len(terminal.cal))

    def test_stop_and_partial_limit_entries(self):
        market = self.replay("base", exit_name="Close")
        stop = self.replay("base", entry_kind="stop", exit_name="Close")
        self.assertAlmostEqual(stop.cost(1)[0][0] - market.cost(1)[0][0], .15 * 2)
        limit = self.replay("base", entry_kind="limit", exit_name="Close")
        # The four-bin entry bar traded 200 lots; the realized worked cap allows six.
        self.assertEqual(limit.entry_quantity(10)[0], 6)
        self.assertAlmostEqual(limit.cost(10)[0][0], .6 * .5)
        self.assertAlmostEqual(limit.gross(10)[0], .6)
        self.assertAlmostEqual(limit.cost(10)[1][0], .6 * market.cost(6)[1][0])
        unfilled = self.replay(entry_kind="limit", entry_price=99.5, next_bars=())
        self.assertEqual(unfilled.entry_quantity(10)[0], 0)
        np.testing.assert_array_equal(unfilled.daily_net(10)[0], [0., 0.])

    def test_unsupported_history_vs_unmatched_price(self):
        idle = self.replay(end="2024-01-01")
        row = capacity.curve("fixture", sizes=[1], trades_obj=idle)[0].iloc[0]
        self.assertEqual(row["usd/day"], 0.)
        self.assertTrue(np.isnan(row["sharpe"]))
        unsupported = self.replay(warmup=True)
        self.assertEqual((unsupported.unsupported_trades, unsupported.unsupported_fills, len(unsupported.t)), (1, 2, 0))
        np.testing.assert_array_equal(unsupported.daily_net(1)[0], [0., 0.])
        # a market price found nowhere in its bar: the fill is placed at the bar's first minute and counted
        near = self.replay(entry_price=200.)
        self.assertEqual((near.unsupported_fills, near.unmatched_fills, len(near.t)), (0, 0, 1))
        self.assertGreaterEqual(near.approx_fills, 1)
        self.assertTrue(np.isfinite(near.daily_net(1)[0][0]))


class CapacityLevelTests(unittest.TestCase):
    @staticmethod
    def trade(one_cost=2.5):
        g = np.array([8., 12., 8., 12.])
        cal = pd.bdate_range("2024-03-01", periods=4)

        def daily_net(n):
            c = np.full(4, one_cost + .5 * (n - 1))
            over = np.array([n == 4, False, False, False])
            return g - c, c, np.ones(4), np.zeros(4, bool), over

        return SimpleNamespace(root="NQ", cal=cal, col=np.arange(4), t=pd.DataFrame({"ticks": g}),
                               xkind=np.array(["market"] * 4), e={"cap": np.ones(4)},
                               e_ok=np.ones(4, bool), x_ok=np.ones(4, bool),
                               sh={"target_rule": "through"}, unsupported_fills=0, unsupported_trades=0,
                               unmatched_fills=0, gross=lambda n: g, entry_quantity=lambda n: np.full(4, n),
                               daily_net=daily_net, supported=lambda n: np.ones(4, bool))

    def test_sparse_curve_contiguous_capacity_and_thresholds(self):
        cv, _ = capacity.curve("fixture", sizes=[1, 5], trades_obj=self.trade())
        lv = capacity.levels(cv)
        # One in four exits breaches at size four only. Size five is extrapolation.
        self.assertEqual(cv["N"].tolist(), [1, 5])
        self.assertEqual(lv["max feasible N"], 3)
        self.assertEqual(lv["N max usd/day"], 3)
        self.assertEqual((lv["profit optimum entry>cap"], lv["profit optimum exit>cap"]), (0., 0.))
        self.assertEqual((lv["first infeasible N"], lv["first infeasible entry>cap"], lv["first infeasible exit>cap"]),
                         (4, 0., .25))
        self.assertEqual(lv["spec N cost/gross <= 20%"], 0)
        self.assertEqual(lv["spec first N cost/gross >= 20%"], 1)
        self.assertEqual(lv["added by size N <= 10%"], 2)
        self.assertEqual(lv["spec N net/gross Sharpe >= 90%"], 0)
        self.assertEqual(capacity.levels(cv, max_over_cap=.25)["N max usd/day"], 5)
        self.assertEqual(capacity.curve("fixture", sizes=[4], trades_obj=self.trade())[0].iloc[0]["exit>cap"], .25)

    def test_negative_edge_has_zero_profit_optimum(self):
        cv, _ = capacity.curve("fixture", sizes=[1, 5], trades_obj=self.trade(one_cost=15.))
        lv = capacity.levels(cv)
        self.assertEqual((lv["N max usd/day"], lv["max usd/day"]), (0, 0.))

    def test_invalid_run_propagates_in_curve_levels_and_report(self):
        trade = self.trade(one_cost=np.nan)
        trade.unsupported_fills, trade.unsupported_trades = 2, 1
        raw = trade.daily_net
        trade.daily_net = lambda n: (np.zeros(4), *raw(n)[1:])
        with patch.object(capacity, "Trades", return_value=trade):
            result = capacity.report("fixture", scenarios=(("sel", 1.),), sizes=[1])["sel"]
        row, lv = result["curve"].iloc[0], result["levels"]
        self.assertEqual(result["unsupported fills"], 2)
        self.assertEqual(result["target_rule"], "through")
        self.assertEqual(row["unresolved trades"], 4)
        np.testing.assert_array_equal(row[["usd/day", "sharpe", "cost/trade"]], [0., 0., 0.])
        self.assertEqual(lv["max usd/day"], 0.)
        self.assertEqual(lv["first infeasible N"], 1)
        self.assertTrue(np.isnan(lv["first infeasible exit>cap"]))
        self.assertEqual(lv["profit optimum entry>cap"], 0.)
        self.assertEqual(lv["spec deployment N"], 0)

    def test_missing_fallback_retains_entered_benchmark(self):
        tr = self.trade(one_cost=0.)
        keep = np.array([True, True, True, False])
        tr.supported = lambda n: np.ones(4, bool) if n == 1 else keep
        original = tr.daily_net

        def daily_net(n):
            d, c, f, oe, ox = original(n)
            d[~tr.supported(n)] = 0.  # priced ledger excludes the unsupported trade
            c[~tr.supported(n)] = np.nan
            return d, c, f, oe, ox
        tr.daily_net = daily_net
        cv, _ = capacity.curve("fixture", sizes=(1, 2), trades_obj=tr)
        row = cv.iloc[1]
        self.assertEqual((row["unsupported fills"], row["unsupported trades"], row["unresolved trades"]), (1, 1, 1))
        self.assertEqual(row["trades"], 4)
        self.assertAlmostEqual(row["gross/trade"], 28 / 3)
        self.assertAlmostEqual(row["gross sharpe"], capacity._sharpe([8, 12, 8, 0]))
        self.assertAlmostEqual(row["added/one net"], .5 / (28 / 3))
        self.assertEqual(capacity.levels(cv)["spec N net/gross Sharpe >= 90%"], 1)

    def test_unassignable_day_has_undefined_gross_sharpe(self):
        trade = self.trade()
        trade.col[-1] = -1
        row = capacity.curve("fixture", sizes=[1], trades_obj=trade)[0].iloc[0]
        self.assertTrue(np.isnan(row["gross sharpe"]))
        self.assertTrue(np.isnan(row["net/gross sharpe"]))


class FinalsTests(unittest.TestCase):
    def evaluate_daily(self, daily, ranges, supported=None):
        d = np.asarray(daily, dtype=float)
        cal = pd.date_range("2024-01-02", periods=len(d))
        one = np.ones(len(d))
        keep = one > 0 if supported is None else np.asarray(supported, bool)
        # daily_net returns the priced ledger and retains a nonfinite *trade* cost.
        costs = np.where(np.isfinite(d), 0., np.nan)
        ledger = np.where(np.isfinite(d), d, 0.)
        trade = SimpleNamespace(
            root="NQ", t=pd.DataFrame({"exit_name": ["Market"] * len(d)}),
            col=np.arange(len(d)), cal=cal, e_ok=one > 0, x_ok=one > 0,
            unsupported_fills=0, unsupported_trades=0, unmatched_fills=0,
            daily_net=lambda n: (ledger, costs, one, one > 1, one > 1),
            supported=lambda n: keep, entry_quantity=lambda n: one, gross=lambda n: np.where(np.isfinite(d), d, 4.),
        )
        with (patch.object(finals.parity, "valid", return_value=None),
              patch.object(finals.capacity, "Trades", return_value=trade),
              patch.object(finals.sel, "avg_range", return_value=np.array(ranges)) as avg_range):
            out = finals.evaluate("fixture", costs=("sel",))
        avg_range.assert_called_once_with("NQ", cal)
        return out

    def test_traded_zero_net_day_and_norm_sharpe(self):
        out = self.evaluate_daily([1, 0, 2], [2, 1, 1])
        m = out["sel"]
        self.assertEqual((m["trades"], m["traded_days"], m["days_traded"]), (3, 3, 1.))
        self.assertTrue(all(np.isposinf(m[key]) for key in ("calmar", "pf", "sortino")))
        normal = np.array([.5, 0., 2.])
        expected = normal.mean() / normal.std(ddof=1) * np.sqrt(finals.sel.ANN)
        self.assertAlmostEqual(m["sharpe_norm"], expected)
        self.assertNotAlmostEqual(m["sharpe_norm"], m["sharpe"])
        self.assertIn("norm", finals.HEAD.split())
        self.assertEqual(finals.line("fixture", out).split()[finals.HEAD.split().index("norm")],
                         f"{expected:.2f}")
        constant = self.evaluate_daily([1, 1], [1, 1])["sel"]
        self.assertTrue(np.isposinf(constant["sharpe"]))
        zero = self.evaluate_daily([0, 0], [1, 1])["sel"]
        self.assertTrue(all(np.isnan(zero[key]) for key in ("calmar", "pf", "sortino", "sharpe")))

    def test_unresolved_day_invalidates_final_metrics(self):
        out = self.evaluate_daily([1, np.nan, 2], [1, 1, 2])
        m = out["sel"]
        self.assertEqual(m["unresolved_trades"], 1)
        np.testing.assert_array_equal(out["_daily"], [5., 0., 10.])
        self.assertEqual((m["trades"], m["priced_trades"], m["unresolved_gross_ticks"]), (3, 2, 4.))
        self.assertEqual((m["usd/day"], m["total"], m["maxdd"]), (5., 15., 0.))
        self.assertAlmostEqual(m["sharpe"], capacity._sharpe(out["_daily"]))
        self.assertAlmostEqual(m["recent_sharpe"], m["sharpe"])
        np.testing.assert_allclose(m["by_year"][2024], [15., m["sharpe"]])

    def test_range_history_missing(self):
        m = self.evaluate_daily([1, 0, 2], [1, np.nan, 2])["sel"]
        self.assertTrue(np.isfinite(m["sharpe"]))
        self.assertTrue(np.isnan(m["sharpe_norm"]))

    def test_unsupported_fallback_preserves_count_and_unknown_net(self):
        out = self.evaluate_daily([1, np.nan, 2], [1, 1, 1], supported=[True, False, True])
        m = out["sel"]
        self.assertEqual((m["trades"], m["traded_days"], out["exits"]), (3, 2, {"Market": 3}))
        self.assertEqual((m["unsupported_fills"], m["unsupported_trades"], m["unresolved_trades"]), (1, 1, 1))
        self.assertEqual((m["priced_trades"], m["unresolved_gross_ticks"]), (2, 4.))
        self.assertEqual((m["gross/trade"], m["cost/trade"], m["net/trade"], m["usd/day"]), (1.5, 0., 1.5, 5.))

    def test_rejected_run_never_reads_final_trades(self):
        with (patch.object(finals.parity, "valid", return_value="failed run"),
              patch.object(finals.capacity, "Trades") as read):
            with self.assertRaises(ValueError):
                finals.evaluate("stale")
            read.assert_not_called()


class CacheTests(unittest.TestCase):
    def test_legacy_cache_is_ignored_and_v2_reused(self):
        with TemporaryDirectory(dir=capacity.CACHE_DIR) as temp, patch.object(capacity, "CACHE_DIR", temp):
            np.savez(Path(temp) / "NQ_mat.npz", marker=[1])
            fresh = {"marker": np.array([2])}
            with patch.object(capacity, "_build_matrices", return_value=fresh) as build:
                for _ in range(2):
                    with patch.dict(capacity._MAT, clear=True):
                        np.testing.assert_array_equal(capacity.matrices("NQ")["marker"], [2])
                build.assert_called_once_with("NQ")
            self.assertTrue((Path(temp) / "NQ_mat_v2.npz").is_file())


class CalendarRegressionTests(unittest.TestCase):
    def test_cash_open_independent_of_last_bar(self):
        days = pd.DatetimeIndex(['2026-11-09'])
        shape = (1, capacity.NMIN)
        m = {p: np.full(shape, 1.) for p in ('O', 'H', 'L', 'C', 'U2')}
        m['V'] = np.full(shape, 6000.)
        m['days'] = days.to_numpy('datetime64[D]')
        pr = {'u0': np.ones(shape), 'v50': m['V'], 'v25': m['V']}
        day = pd.DataFrame({'D50': [10000.], 'D25': [10000.], 'sigma_D': [8.]}, index=days)
        with (patch.object(capacity, 'matrices', return_value=m), patch.object(capacity, 'profiles', return_value=pr),
              patch.object(capacity, 'daily', return_value=day)):
            before = capacity.fill_features('NQ', [0], [capacity.K_CASH0], 'base')
            cut = {p: a.copy() for p, a in m.items() if p in ('O', 'H', 'L', 'C', 'U2', 'V', 'days')}
            for p in ('O', 'H', 'L', 'C', 'U2', 'V'):
                cut[p][0, -1] = np.nan
            with patch.object(capacity, 'matrices', return_value=cut):
                after = capacity.fill_features('NQ', [0], [capacity.K_CASH0], 'base')
        self.assertEqual(tuple(after[p][0] for p in ('S', 'wcap')), tuple(before[p][0] for p in ('S', 'wcap')))
        self.assertTrue(np.isnan(after['next_open']).all())
        self.assertEqual((after['cash'][0], after['fast'][0], after['S'][0]), (True, True, 2.5))

    def test_clock_exit_without_its_minute_uses_latest_earlier_bar(self):
        # Changed 2026-11-29 (after the fix round): a missing deadline bar no longer leaves the exit unmatched.
        # Its cost inputs come from the latest EARLIER minute with a bar, and the fill is counted as approximated.
        day = np.array(['2026-11-09'], dtype='datetime64[D]')
        m = {'days': day, 'O': np.full((1, capacity.NMIN), 100.)}
        m['O'][0, -1] = np.nan
        m['O'][0, -3] = np.nan
        stamps = ['2026-11-09 15:00', '2026-11-09 16:00']
        near = []
        with patch.object(capacity, 'matrices', return_value=m):
            d, k, ok = capacity.locate('NQ', stamps, [100., 100.], 73, 'market',
                                       exit_names=['Exit on session close'] * 2, approx=near)
        np.testing.assert_array_equal((d, k, ok), ([0, 0], [1319, capacity.NMIN - 2], [True, True]))
        self.assertEqual(near, [1])

    def test_clock_exit_never_uses_a_later_or_pre_entry_bar(self):
        day = np.array(['2026-11-09'], dtype='datetime64[D]')
        m = {'days': day, 'O': np.full((1, capacity.NMIN), 100.)}
        m['O'][0, 1300:1320] = np.nan                       # deadline 15:00 (minute 1319) and the 19 minutes before it
        stamps = ['2026-11-09 15:00', '2026-11-09 15:00']
        near = []
        with patch.object(capacity, 'matrices', return_value=m):
            # first exit: entered at minute 1290, bars exist at 1290..1299 -> 1299 (bars after 1319 are never used)
            # second exit: entered at minute 1305, no bar between the entry and the deadline -> unmatched
            d, k, ok = capacity.locate('NQ', stamps, [100., 100.], 73, 'market', exit_names=['Exit on session close'] * 2,
                                       entry=(np.array([0, 0]), np.array([1290, 1305])), approx=near)
        np.testing.assert_array_equal((d, k, ok), ([0, -1], [1299, -1], [True, False]))
        self.assertEqual(near, [0])


class FamilyHeadroomTests(unittest.TestCase):
    def features(self, root, scenario, mini_forecast, micro_forecast, mini_volume, micro_volume, micro_fast=False):
        day = pd.DatetimeIndex(["2024-01-03"])
        matrices, profiles = {}, {}
        for book, forecast, volume in (("NQ", mini_forecast, mini_volume), ("MNQ", micro_forecast, micro_volume)):
            m = {k: np.ones((1, 8)) for k in ("O", "L", "H", "C", "U2")}
            m["days"] = day.to_numpy("datetime64[D]")
            m["V"] = np.full((1, 8), float(forecast))
            m["V"][0, -1] = volume
            if book == "MNQ" and micro_fast:
                m["U2"][0, 2:7] = 9.
            matrices[book] = m
            profiles[book] = {"v25": np.full((1, 8), float(forecast)), "v50": np.full((1, 8), float(forecast)),
                              "u0": np.ones((1, 8))}
        daily = pd.DataFrame({"sigma_D": [1.], "D25": [10000.], "D50": [10000.]}, index=day)
        with (patch.dict(capacity._MAT, matrices), patch.dict(capacity._PROF, profiles),
              patch.object(capacity, "daily", return_value=daily)):
            return capacity.fill_features(root, [0], [7], scenario)

    def test_zero_credit_micro_fast_limits_mini(self):
        f = self.features("NQ", "conservative", 2000, 20000, 2000, 20000, micro_fast=True)
        self.assertFalse(f["fast"][0])
        self.assertEqual(f["family_Vhat"][0], 2000)
        np.testing.assert_array_equal([f["cap"][0], f["wcap"][0]], [3, 15])

    def test_passive_family_throttle_caps_each_books_credit(self):
        name, sh, _ = capacity.settings("base")
        ins = capacity.P["instruments"]["MNQ"][name]
        # Surplus mini prints cannot fund the micro forecast shortfall, and vice versa.
        for mini_volume, micro_volume, expected, instant in ((6000, 10000, 180, 45), (20, 50000, 306, 76)):
            with self.subTest(mini_volume=mini_volume, micro_volume=micro_volume):
                f = self.features("MNQ", "base", 100, 20000, mini_volume, micro_volume)
                self.assertEqual(f["wcap"][0], 330)
                room = capacity._passive_room(f, np.array([1.]), np.array([-1]), sh, ins)
                self.assertEqual(room[0], expected)
                self.assertEqual(f["ireal"][0], instant)


class ImpactCoverageTests(unittest.TestCase):
    def test_undefined_daily_impact_and_zero_minute_volume(self):
        days = pd.bdate_range("2024-03-04", periods=6)
        m = {key: np.ones((len(days), 1)) for key in ("O", "C", "H", "L", "V", "U2")}
        m["days"] = days.to_numpy("datetime64[D]")
        profile = {key: np.ones_like(m["O"]) for key in ("v25", "v50", "u0")}
        profile["v25"][-1] = 0.
        daily = pd.DataFrame({"D25": [0., 0., -1., np.inf, 100., 100.],
                              "sigma_D": [2., 0., 2., 2., 0., 2.]}, index=days)
        with (patch.object(capacity, "matrices", return_value=m),
              patch.object(capacity, "profiles", return_value=profile),
              patch.object(capacity, "daily", return_value=daily)):
            f = capacity.fill_features("NQ", np.arange(len(days)), np.zeros(len(days), int), "conservative")
        np.testing.assert_array_equal(f["supported"], [False, False, False, False, True, True])
        self.assertTrue(np.isnan(f["J1"][:4]).all())
        self.assertEqual(f["J1"][4], 0.)
        self.assertEqual(f["cap"][5], 0.)
        for anchored in (False, True):
            impact = capacity._impact(f, 1, anchored)
            self.assertTrue(np.isnan(impact[[0, 1, 2, 3, 5]]).all())
            self.assertTrue(np.isfinite(impact[4]))
            np.testing.assert_array_equal(capacity._impact(f, 0, anchored), np.zeros(len(days)))


class OrderingTests(unittest.TestCase):
    def replay_ordering(self, scenario="conservative", name="Target1", *, missing_exit=False,
                        same_minute=False, unfilled=False):
        cal = pd.date_range("2026-11-09", periods=2)
        shape = (len(cal), 5)
        mat = {p: np.full(shape, v) for p, v in (
            ("O", 100.), ("H", 101.), ("L", 99.), ("C", 100.), ("V", 5000.), ("U2", 1.))}
        mat["days"] = cal.to_numpy("datetime64[D]")
        pr = {"v50": mat["V"].copy(), "v25": mat["V"].copy(), "u0": mat["U2"].copy()}
        if unfilled:
            mat["V"][0, 1] = 0.
        mini = dict(pr, v50=pr["v50"].copy(), v25=pr["v25"].copy())
        if missing_exit == "family":
            mini["v50"][0, 2] = mini["v25"][0, 2] = np.nan
        elif missing_exit:
            pr["u0"][0, 2] = np.nan
        day = pd.DataFrame({"sigma_D": 1., "D25": 10000., "D50": 10000.}, index=cal)
        t = pd.DataFrame({"entry": [100.], "exit": [100.], "ticks": [0.], "dir": [1],
                          "t_in": [pd.Timestamp("2026-11-08 17:02")],
                          "t_out": [pd.Timestamp("2026-11-08 17:02" if same_minute else "2026-11-08 17:03")],
                          "exit_name": [name]})
        for fixture in (patch.object(capacity.parity, "valid", return_value=None),
              patch.object(capacity.parity, "meta", return_value={"instrument": "NQ", "bar_value": 1}),
              patch.object(capacity.sel, "calendar", return_value=cal),
              patch.object(capacity, "matrices", return_value=mat),
              patch.object(capacity, "profiles", side_effect=lambda root: mini if root == "NQ" else pr),
              patch.object(capacity, "daily", return_value=day)):
            self.enterContext(fixture)
        return capacity.Trades("fixture", scenario, trades=t, root="MNQ",
                               entry_kind="limit" if unfilled else "market")

    def test_missing_exit_forecast_preserves_entered_position(self):
        for name in ("Close", "Stop1", "Target1"):
            with self.subTest(name=name):
                priced = self.replay_ordering(name=name)
                missing = self.replay_ordering(name=name, missing_exit=True)
                self.assertEqual(len(missing.t), 1)
                np.testing.assert_array_equal(missing.entry_quantity(1), [1])
                np.testing.assert_array_equal(missing.cost(1)[0], priced.cost(1)[0])
                np.testing.assert_allclose(missing.cost(1)[1], priced.cost(1)[1])
                np.testing.assert_allclose(missing.daily_net(1)[0], priced.daily_net(1)[0])
                with (patch.object(finals.parity, "valid", return_value=None),
                      patch.object(finals.capacity, "Trades", return_value=missing),
                      patch.object(finals.sel, "avg_range", return_value=np.ones(2))):
                    row = finals.evaluate("fixture", costs=("conservative",))["conservative"]
                self.assertEqual((row["trades"], row["unsupported_fills"], row["unsupported_trades"],
                                  row["unresolved_trades"]), (1, 0, 0, 0))
                self.assertEqual(row["forecast_fallback_fills"], 1)

    def test_missing_family_exit_forecast_invalidates_settled_debit(self):
        trade = self.replay_ordering("base", name="Close", missing_exit="family")
        self.assertEqual(len(trade.t), 1)
        self.assertTrue(np.isfinite(trade.x["sigma"][0]) and np.isfinite(trade.x["J1"][0]))
        self.assertTrue(trade.supported(1)[0])
        self.assertTrue(np.isfinite(trade.cost(1)[1][0]))
        self.assertTrue(np.isfinite(trade.daily_net(1)[0]).all())
        self.assertEqual(trade.forecast_fallback_fills, 1)

    def test_unfilled_entry_needs_no_exit_coverage(self):
        trade = self.replay_ordering(missing_exit=True, unfilled=True)
        np.testing.assert_array_equal(trade.entry_quantity(1), [0])
        np.testing.assert_array_equal(trade.supported(1), [True])
        np.testing.assert_array_equal(trade.daily_net(1)[0], [0., 0.])
        row = capacity.curve("fixture", sizes=[1], trades_obj=trade)[0].iloc[0]
        self.assertEqual((row["unsupported fills"], row["unsupported trades"]), (0, 0))

    def test_same_minute_target_has_no_known_post_entry_flow(self):
        for scenario in capacity.SCENARIOS:
            with self.subTest(scenario=scenario):
                later = self.replay_ordering(scenario)
                same = self.replay_ordering(scenario, same_minute=True)
                self.assertEqual(later.cost(1)[2][0], 1.)
                self.assertEqual(same.cost(1)[2][0], 0.)


class ResidualSettlementTests(unittest.TestCase):
    def replay_carry(self, *, end=None, exit_name='Target1', later_profile=True, missing_exit_session=False):
        dates = pd.bdate_range('2024-01-02', periods=3)
        shape = (len(dates), capacity.NMIN)
        m = {key: np.full(shape, np.nan) for key in ('O', 'H', 'L', 'C', 'V', 'U2')}
        m['days'] = dates.to_numpy('datetime64[D]')
        p = {key: np.full(shape, 150.) for key in ('v50', 'v25')}
        p['u0'] = np.ones(shape)
        def bar(day, k, o, c, volume=150):
            for key, val in dict(O=o, H=max(o, c), L=min(o, c), C=c, V=volume, U2=1.).items():
                m[key][day, k] = val
        # At the target minute there is no passive flow. Each following open has one lot of headroom.
        bar(0, 1378, 99, 99)
        bar(0, 1379, 100, 99, 0)
        bar(1, 1, 98, 98)
        bar(1, 2, 96, 95)
        bar(2, 1, 90, 90)
        if not later_profile:
            p['v50'][1, 2] = np.nan
        market = exit_name == 'Close'
        t = pd.DataFrame(dict(t_in=[pd.Timestamp('2024-01-02 15:59')],
                              t_out=[pd.Timestamp('2024-01-02 17:02' if market else '2024-01-02 16:00')],
                              entry=[99.], exit=[98. if market else 100.], ticks=[-4. if market else 4.],
                              dir=[1], exit_name=[exit_name]))
        day = pd.DataFrame({'sigma_D': 0., 'D25': 10000., 'D50': 10000.}, index=dates)
        if missing_exit_session:
            m = {key: value[[0, 2]] for key, value in m.items()}
            p = {key: value[[0, 2]] for key, value in p.items()}
        for pch in (patch.object(capacity.parity, 'valid', return_value=None),
                    patch.object(capacity.parity, 'meta', return_value={'instrument':'NQ','bar_value':1}),
                    patch.object(capacity.sel, 'calendar', return_value=dates if end is None else dates[:1]),
                    patch.object(capacity, 'matrices', return_value=m),
                    patch.object(capacity, 'profiles', return_value=p),
                    patch.object(capacity, 'daily', return_value=day)):
            self.enterContext(pch)
        return capacity.Trades('fixture', 'sel', trades=t, end=end)

    def test_liquidation_slices_and_marks_each_session(self):
        tr = self.replay_carry()
        ce, cx, filled, _, over = tr.cost(3)
        # The clips exit at 98, 96 and 90 against target 100; each lot pays 3.5 ticks to cross.
        self.assertAlmostEqual(cx[0], ((2+4+10)*4)/3 + 3.5)
        self.assertEqual((filled[0], over[0]), (0., True))
        daily, costs, *_ = tr.daily_net(3)
        np.testing.assert_allclose(daily, [-ce[0], (98+96+95-3*99)*4/3-2*3.5/3, (90-95)*4/3-3.5/3])
        self.assertAlmostEqual(daily.sum(), 4-costs[0])

    def test_post_window_fallback_not_backdated(self):
        tr = self.replay_carry(end='2024-01-02')
        ce = tr.cost(1)[0][0]
        # Entry and day-one close both 99. The day-two sale affects lifetime trade cost only.
        np.testing.assert_allclose(tr.daily_net(1)[0], [-ce])
        self.assertAlmostEqual(tr.cost(1)[1][0], 8+3.5)

    def test_market_entry_charge_on_entry_session(self):
        tr = self.replay_carry(exit_name='Close')
        ce, cx, *_ = tr.cost(1)
        np.testing.assert_allclose(tr.daily_net(1)[0], [-ce[0], -4-cx[0], 0.])

    def test_missing_realized_room_is_size_specific_and_preserves_earlier_mark(self):
        tr = self.replay_carry()
        capacity.matrices(tr.root)['V'][1, 2] = np.nan
        np.testing.assert_array_equal(tr.supported(1), [True])
        np.testing.assert_array_equal(tr.supported(2), [True])
        ce, cx, *_ = tr.cost(2)
        self.assertAlmostEqual(cx[0], ((100-98) + (100-90))*4/2 + 3.5)
        np.testing.assert_allclose(tr.daily_net(2)[0], [-ce[0], (98+95-2*99)*4/2-3.5/2,
                                                       (90-95)*4/2-3.5/2])
        self.assertEqual(tr.skipped_opens, 1)

    def test_children_keep_parent_floor_until_next_session(self):
        tr = self.replay_carry()
        day = capacity.daily(tr.root)
        day['sigma_D'] = 1000.
        j1 = tr.sh['parent_impact_y'] * 1000 / 100
        # sel anchors the first lot in each episode. The second sales clip shares its parent's impact.
        impact = (2**1.5 - 2) * j1 / 3
        self.assertAlmostEqual(tr.cost(3)[1][0], (2+4+10)*4/3 + 3.5 + impact)

    def test_missing_exit_session_keeps_prior_mark(self):
        tr = self.replay_carry(exit_name='Close', missing_exit_session=True)
        ce, cx, *_ = tr.cost(1)
        self.assertTrue(np.isfinite(ce[0]) and np.isnan(cx[0]))
        np.testing.assert_array_equal(tr.daily_net(1)[0], [0., 0., 0.])
        self.assertEqual(tr.unresolved_trades, 1)


class RobustFillTests(unittest.TestCase):
    def test_breached_child_before_exhaustion_stays_in_exit_share(self):
        tr = self.replay("conservative", next_bars=(25.,))
        row = capacity.curve("fixture", sizes=[3], trades_obj=tr)[0].iloc[0]
        self.assertEqual((row["priced_trades"], row["unresolved_trades"], row["usd/day"]), (0, 1, 0.))
        self.assertEqual((row["over_limit_children"], row["exit>cap"]), (1, 1.))

    def test_excluded_warmup_entries_prove_no_feasible_size(self):
        tr = self.replay("base", warmup=True)
        cv, _ = capacity.curve("fixture", sizes=[1, 5], trades_obj=tr)
        diagnostic = capacity.levels(cv)
        self.assertEqual((diagnostic["max feasible N"], diagnostic["spec deployment N"]), (0, 0))
        self.assertEqual(diagnostic["feasibility bound"], "no priced trades")

    def test_incomplete_sample_with_zero_downside_or_negative_gross(self):
        m = FinalsTests().evaluate_daily([1., np.nan, 2.], [1., 1., 1.])["sel"]
        for key in ("calmar", "pf", "sortino"):
            self.assertEqual(m[key], 0.)

        template = self.replay("conservative", next_bars=(), extra_market=True)
        tr = capacity.Trades("fixture", "conservative", trades=template.t.assign(ticks=-2.))
        cv, _ = capacity.curve("fixture", sizes=[1], trades_obj=tr)
        row = cv.iloc[0]
        self.assertEqual(row["unresolved_trades"], 1)
        self.assertEqual(row["cost/gross"], row["cost/trade"] / -2.)

    def replay(self, *args, **kwargs):
        fixture = PricingTests()
        self.addCleanup(fixture.doCleanups)
        return fixture.replay(*args, **kwargs)

    def test_forecast_fallback_keeps_both_books_exit_volume_and_exit_prices(self):
        template = self.replay("base")
        micro = capacity.matrices("MNQ")
        mini = {k: v.copy() for k, v in micro.items() if k in ("O", "H", "L", "C", "V", "U2", "days")}
        mp = capacity.profiles("MNQ")
        fp = {k: v.copy() for k, v in mp.items()}
        entry, exit_min = (0, capacity.NMIN - 2), (1, 960)
        for tape in (micro, mini):
            for name, value in dict(O=99., H=102., L=98., C=100., U2=1.).items():
                tape[name][exit_min] = value
        micro["V"][entry], mini["V"][entry] = 20000., 100.
        micro["V"][exit_min], mini["V"][exit_min] = 50000., 10.
        mp["v50"][entry], fp["v50"][entry] = 20000., 100.
        mp["u0"][exit_min] = np.nan
        capacity.daily("MNQ")["sigma_D"] = [2000., 1.]
        trade = template.t.assign(t_out=pd.Timestamp("2024-01-03 09:01"), exit_name="Stop1")
        with (patch.object(capacity, "matrices", side_effect={"MNQ": micro, "NQ": mini}.__getitem__),
              patch.object(capacity, "profiles", side_effect={"MNQ": mp, "NQ": fp}.__getitem__)):
            tr = capacity.Trades("fixture", "base", trades=trade, root="MNQ")
            self.assertTrue(tr.e_ok[0] and tr.x_ok[0])
            # Entry is extended/normal. Exit is cash, has its own prints and little mini volume.
            for k in ("S", "cash", "fast", "J1", "kappa", "kI", "kp", "sigma", "Vhat", "family_Vhat", "cap", "wcap"):
                with self.subTest(field=k):
                    self.assertEqual(tr.x[k][0], tr.e[k][0])
            self.assertEqual(tr.x["S"][0], 6.)
            self.assertEqual(tuple(tr.x[k][0] for k in ("Vreal", "O", "H", "L")), (50000., 99., 102., 98.))
            # Family realized capacity uses 10 mini plus .05 * 20,000 micro contracts.
            self.assertEqual((tr.x["ireal"][0], tr.x["wreal"][0]), (75., 303.))
            for n in (1, 7):
                ce, cx, *_ = tr.cost(n)
                expected = 6/2 + 1.5 + .15*2 + 1.15*2000*np.sqrt(.1*n/10000.)
                self.assertAlmostEqual(cx[0], expected)
                self.assertTrue(np.isfinite(ce[0]))
                self.assertEqual(tr.forecast_fallback_fills, 1)

    def test_forced_children_charge_own_open_and_count_only_reached_minutes(self):
        template = self.replay("sel", next_bars=(np.nan, 25., 25., 2000., np.nan), next_volume=2000.)
        mat = capacity.matrices("NQ")
        mat["V"][0, -1] = 0.   # no passive target quantity
        mat["O"][1, 1:6] = [200., 99., 97., 65., 10.]
        tr = capacity.Trades("fixture", "sel", trades=template.t)
        for n, expected_cx, forced in ((2, (4+12)/2 + 3.5, 2), (1, 4 + 3.5, 1)):
            ce, cx, passive, _, over = tr.cost(n)
            self.assertAlmostEqual(cx[0], expected_cx)
            self.assertEqual((passive[0], over[0]), (0., True))
            np.testing.assert_allclose(tr.daily_net(n)[0], [1-ce[0], -expected_cx])
            self.assertEqual((tr.skipped_opens, tr.over_limit_children), (1, forced))
            row = capacity.curve("fixture", sizes=[n], trades_obj=tr)[0].iloc[0]
            self.assertEqual((row["exit>cap"], row["skipped_opens"], row["over_limit_children"]), (1., 1, forced))

        # First observed headroom covers the whole order, but its sigma is missing.
        # The forced child at the next, thinner open must independently flag the exit.
        template = self.replay("sel", next_bars=(2000., 25.), next_volume=2000.)
        capacity.matrices("NQ")["V"][0, -1] = 0.
        capacity.profiles("NQ")["u0"][1, 1] = np.nan
        tr = capacity.Trades("fixture", "sel", trades=template.t)
        self.assertGreaterEqual(capacity.fill_features("NQ", [1], [1], "sel")["ireal"][0], 1)
        _, _, _, _, over = tr.cost(1)
        self.assertEqual((tr.skipped_opens, tr.over_limit_children, over[0]), (1, 1, True))

    def test_missing_passive_volume_cancels_entry_or_forces_target_remainder(self):
        template = self.replay("base", next_bars=(2000.,), next_volume=2000.)
        tape = capacity.matrices("NQ")
        tape["V"][0, -1] = np.nan
        exit_missing = capacity.Trades("fixture", "base", trades=template.t)
        _, cx, fraction, *_ = exit_missing.cost(1)
        self.assertTrue(np.isfinite(cx[0]))
        self.assertEqual((fraction[0], exit_missing.missing_passive_fills, exit_missing.unresolved_trades), (0., 1, 0))
        tape["V"][0, -2] = np.nan
        entry_missing = capacity.Trades("fixture", "base", trades=template.t, entry_kind="limit")
        self.assertEqual(entry_missing.entry_quantity(1)[0], 0)
        np.testing.assert_array_equal(entry_missing.daily_net(1)[0], [0., 0.])
        self.assertEqual((entry_missing.missing_passive_fills, entry_missing.unresolved_trades), (1, 0))

    def test_flat_recent_window_has_a_finite_recent_sharpe(self):
        for years in ([2024, 2025, 2025], [2021, 2022, 2023]):
            with self.subTest(years=years):
                result = finals.metrics(np.zeros(3), 5., years, 3, 0., 0.)
                self.assertEqual(result["recent_sharpe"], 0.)

    def test_missing_settlement_marks_use_session_open_then_preceding_mark(self):
        for gap, expected_mark in (("close", 96.), ("all prints", 99.), ("whole session", 99.)):
            with self.subTest(gap=gap):
                fixture = ResidualSettlementTests()
                self.addCleanup(fixture.doCleanups)
                template = fixture.replay_carry(exit_name="Close", missing_exit_session=(gap == "whole session"))
                # Enter on day one at 99, hold all of day two, flatten at 90 on day three.
                t = template.t.assign(t_out=pd.Timestamp("2024-01-03 17:02"), exit=90., ticks=-36.)
                tape = capacity.matrices("NQ")
                if gap != "whole session":
                    tape["C"][1, :] = np.nan
                    if gap == "all prints":
                        tape["O"][1, :] = np.nan
                tr = capacity.Trades("fixture", "sel", trades=t)
                ce, cx, *_ = tr.cost(1)
                np.testing.assert_allclose(tr.daily_net(1)[0], [-ce[0], (expected_mark-99)*4,
                                                               (90-expected_mark)*4 - cx[0]])
                self.assertEqual(tr.settlement_fallback_days, 1)
                row = capacity.curve("fixture", sizes=[1], trades_obj=tr)[0].iloc[0]
                self.assertEqual(row["settlement_fallback_days"], 1)

    def test_unmatched_exit_excluded_alongside_earlier_and_later_resolved_trades(self):
        template = self.replay("sel", exit_name="Close", next_bars=(1000., 1000.))
        first = template.t
        # The bad stop cannot be located in its recorded minute, but its entry is known.
        missing = first.assign(exit_name="Stop1", exit=50., ticks=-199.)
        later = first.assign(t_in=pd.Timestamp("2024-01-02 17:02"), t_out=pd.Timestamp("2024-01-02 17:03"),
                             entry=98., exit=98., ticks=6.)
        clean = capacity.Trades("fixture", "sel", trades=pd.concat([first, later]))
        tr = capacity.Trades("fixture", "sel", trades=pd.concat([first, missing, later]))
        for n in (1, 3):
            d, c, *_ = tr.daily_net(n)
            expected, clean_cost, *_ = clean.daily_net(n)
            # its entry goes to the market in the same minute and on the same side as the first trade's: the two are one order for impact (2026-12-01), so the first one's cost is a little higher
            np.testing.assert_allclose(d, expected, atol=.25)
            np.testing.assert_allclose(c[[0, 2]], clean_cost, atol=.25)
            self.assertTrue(np.isnan(c[1]))
            self.assertEqual((tr.unresolved_trades, tr.unresolved_gross_ticks), (1, -199*n))
        with (patch.object(capacity, "Trades", return_value=tr), patch.object(finals.sel, "avg_range", return_value=[1., 1.]),
              patch.object(book, "trades_obj", return_value=tr)):
            out = finals.evaluate("fixture", costs=["sel"])["sel"]
            self.assertEqual((out["trades"], out["priced_trades"], out["unresolved_gross_ticks"]), (3, 2, -199.))
            self.assertAlmostEqual(out["gross/trade"], 3.5)
            self.assertAlmostEqual(out["cost/trade"], clean.daily_net(1)[1].mean(), delta=.25)
            for k in ("usd/day", "sharpe", "recent_sharpe", "maxdd"):
                self.assertTrue(np.isfinite(out[k]), k)
            summary = capsum.summary("fixture", scenarios=[("sel", 1.)], top=2)["sel"]
            self.assertEqual(summary["unresolved_trades"], 1)
            portfolio = book.book(["fixture"], sizes={"fixture": 3})
            counts = portfolio["counts"]["fixture"]
            self.assertEqual((counts["priced_trades"], counts["unresolved_trades"], counts["unresolved_gross_ticks"]),
                             (2, 1, -597.))
            np.testing.assert_allclose(portfolio["total"], expected*3*5., atol=.25*3*5)
            self.assertTrue(np.isfinite(list(portfolio["total_stats"].values())).all())



class BookCoverageTests(unittest.TestCase):
    def test_unknown_session_preserved_and_calendar_gap_is_zero(self):
        days = pd.date_range('2024-01-08', periods=5)
        inputs = {'a': pd.Series([4., np.nan, 5.], index=days[[0, 2, 4]]),
                  'b': pd.Series([2., 3., 4., 5.], index=days[1:])}
        with patch.object(book, 'daily', side_effect=lambda rid, sc, n: inputs[rid]):
            report = book.book(['a', 'b'])
        np.testing.assert_array_equal(report['common']['a'], [0., np.nan, 0., 5.])
        np.testing.assert_array_equal(report['total'], [2., np.nan, 4., 10.])
        for stats in (report['stats']['a'], report['total_stats'], report['recent_total'], report['by_year'][2024]):
            self.assertTrue(np.isnan(stats['usd/day']))
        self.assertTrue(report['corr'].loc['a'].isna().all())
        self.assertEqual(report['stats']['b']['usd/day'], 3.5)

    def test_all_unknown_sessions_still_have_a_calendar(self):
        days = pd.date_range('2024-01-08', periods=3)
        with patch.object(book, 'daily', return_value=pd.Series(np.nan, index=days)):
            report = book.book(['unknown'])
        self.assertEqual(len(report['common']), 3)
        self.assertTrue(report['total'].isna().all())
        self.assertTrue(np.isnan(report['total_stats']['usd/day']))


class SummaryCoverageTests(unittest.TestCase):
    def test_unresolved_one_lot_is_not_zero_size(self):
        # No subsequent bar to exit a known target remainder.
        fixture = PricingTests()
        self.addCleanup(fixture.doCleanups)
        tr = fixture.replay("conservative", next_bars=())
        with patch.object(capacity, "Trades", return_value=tr):
            metrics = capsum.summary("fixture", scenarios=[("conservative", 1.)])["conservative"]
        for metric in ("N_profit", "usd/day at N_profit", "aum at N_profit", "N90", "N67", "N participation"):
            with self.subTest(metric=metric):
                self.assertEqual(metrics[metric], 0.)
        self.assertIn("most net USD/day at N=0", capsum.text("fixture", {"conservative": metrics}))


    def test_known_threshold_breach_survives_later_unknown(self):
        cv, tr = capacity.curve("fixture", trades_obj=CapacityLevelTests.trade(), sizes=[1, 2])
        replay = cv.attrs["_row_at_size"]

        def row(n):
            r = replay(n)
            r["sharpe"] = 1.0 if n == 1 else .8 if n == 2 else np.nan
            if n >= 3:
                r["usd/day"] = np.nan
            if n == 2:
                r["entry>cap"], r["exit>cap"] = .2, np.nan
            return r

        grid = pd.DataFrame(row(n) for n in capsum.SHOW)
        grid.attrs["_row_at_size"] = row
        with patch.object(capacity, "curve", return_value=(grid, tr)):
            result = capsum.summary("fixture", scenarios=[("base", 1.)])["base"]
        self.assertEqual(result["N90"], 1)
        self.assertEqual(result["N participation"], 1)
        self.assertTrue(np.isnan(result["N67"]))
        self.assertTrue(np.isnan(result["N_profit"]))


class OpenObligationTests(unittest.TestCase):
    def test_marked_profit_does_not_make_unresolved_exit_deployable(self):
        tr = CapacityLevelTests.trade()
        original = tr.daily_net

        def marked(n):
            days, costs, *other = original(n)
            # The selected dates have observable marks, but a mandatory
            # post-window liquidation has no executable terminal price.
            costs[0] = np.nan
            return days, costs, *other

        tr.daily_net = marked
        with patch.object(capacity, "Trades", return_value=tr):
            curve = capacity.curve("fixture", sizes=[1, 2])[0]
            summary = capsum.summary("fixture", scenarios=[("base", 1.)], top=2)["base"]
        row = curve.iloc[0]
        self.assertTrue(np.isfinite(row[["usd/day", "sharpe", "entry>cap", "exit>cap"]]).all())
        self.assertEqual(row["unresolved trades"], 1)
        levels = capacity.levels(curve)
        for metric in ("N max usd/day", "max feasible N", "spec deployment N"):
            with self.subTest(metric=metric):
                self.assertEqual(levels[metric], 0)
        self.assertEqual(levels["first infeasible N"], 1)
        self.assertEqual(summary["N participation"], 0)
        for metric in ("N_profit", "N90", "N67", "aum at N_profit"):
            with self.subTest(metric=metric):
                self.assertTrue(np.isfinite(summary[metric]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
