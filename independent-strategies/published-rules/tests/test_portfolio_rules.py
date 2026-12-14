"""Run offline with: python -m unittest discover -s tests -p test_portfolio_rules.py"""

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from datetime import date
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "portfolio_rules.py"
SPEC = importlib.util.spec_from_file_location("published_portfolio_rules", SCRIPT)
rules = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = rules
SPEC.loader.exec_module(rules)


def ts(value):
    return rules.timestamp(value)


def roster(strategy, *, front=True, eligible=True, start="2026-01-01T00:00:00-06:00"):
    return rules.RosterRow(ts(start), strategy, ts(start), eligible, front)


def daily(strategy, day, net, profits=None, losses=None, trades=1, available=None):
    return rules.DailyRow(strategy, date.fromisoformat(day), ts(available or day + "T16:05:00-06:00"),
                          net, max(net, 0) if profits is None else profits,
                          max(-net, 0) if losses is None else losses, trades)


class SelectionTests(unittest.TestCase):
    def test_a3_a4_ascending_rank_and_distinct_week_requirement(self):
        days = ["2026-02-06", "2026-02-13", "2026-02-20", "2026-02-27"]
        rows = []
        for day in days:
            rows.extend([daily("small", day, 1, 2, 1), daily("large", day, 10, 11, 1),
                         daily("low_pf", day, 2, 20, 18)])
        for day, net in zip(days, [1, 1, -100, 1]):
            rows.append(daily("negative_net", day, net))
        rows += [daily("short_history", day, 0.5, 1.5, 1) for day in days[1:]]
        rows += [daily("too_young", days[-1], 0.1, 1.1, 1)]
        rows += [daily("not_eligible", day, 0.1, 1.1, 1) for day in days]
        universe = [roster(s) for s in ["small", "large", "low_pf", "negative_net", "short_history"]]
        universe += [roster("too_young", start="2026-02-20T00:00:00-06:00"),
                     roster("not_eligible", eligible=False)]
        at = ts("2026-02-27T16:30:00-06:00")
        params = rules.SelectionParameters(top_k=3)
        a3 = rules.select_portfolio("a3", at, universe, rows, params)
        a4 = rules.select_portfolio("a4", at, universe, rows, params)
        self.assertEqual(a3["picks"], ["negative_net", "short_history", "small"])
        self.assertEqual(a4["picks"], ["negative_net", "low_pf", "small"])
        self.assertEqual(a3["period_start"], date(2026, 3, 2))
        self.assertEqual(a3["period_end"], date(2026, 3, 6))
        self.assertLess(a3["eligible_candidates"][0]["net"], 0)  # no invented positive-net filter

    def test_s1_uses_membership_and_data_at_declared_cutoff(self):
        at = ts("2026-02-27T18:00:00-06:00")
        universe = [roster("a"), roster("b"), roster("best_but_off", front=False), roster("future", front=False)]
        universe += [replace(roster("a"), effective_at=ts("2026-02-27T17:00:00-06:00"), front_page=False),
                     replace(roster("future"), effective_at=ts("2026-02-27T17:00:00-06:00"), front_page=True)]
        rows = [daily(s, "2026-02-26", 1) for s in ("a", "b", "best_but_off", "future")]
        rows += [daily("a", "2026-02-27", 0, trades=0), daily("b", "2026-02-27", -10)]
        # This completed result is published after the decision and must not change it.
        rows.append(daily("future", "2026-02-27", 100, available="2026-02-27T17:01:00-06:00"))
        report = rules.select_portfolio("s1", at, universe, rows, rules.SelectionParameters(min_trading_days=1))
        self.assertEqual(report["picks"], ["a"])
        self.assertEqual(report["cutoff"], ts("2026-02-27T16:30:00-06:00"))
        self.assertEqual(report["period_start"], date(2026, 3, 2))
        self.assertEqual([r["strategy"] for r in report["eligible_candidates"]], ["a", "b"])
        self.assertEqual(report["eligible_candidates"][0]["trading_days"], 1)

    def test_tie_break_is_stable_and_ids_remain_strings(self):
        rows = [daily(s, "2026-02-27", 1) for s in ("0", "00", "z")]
        universe = [roster(s) for s in ("z", "00", "0")]
        p = rules.SelectionParameters(min_trading_days=1, top_k=2)
        result = rules.select_portfolio("s1", ts("2026-02-27T16:30:00-06:00"), universe, reversed(rows), p)
        self.assertEqual(result["picks"], ["0", "00"])

    def test_cutoffs_before_close_weekends_and_dst(self):
        params = rules.SelectionParameters()
        self.assertEqual(rules.scheduled_cutoff("a3", ts("2026-02-27T16:29:00-06:00"), params),
                         ts("2026-02-20T16:30:00-06:00"))
        self.assertEqual(rules.scheduled_cutoff("s1", ts("2026-03-08T18:00:00-05:00"), params),
                         ts("2026-03-06T16:30:00-06:00"))
        self.assertEqual(rules.scheduled_cutoff("s1", ts("2026-03-09T16:30:00-05:00"), params),
                         ts("2026-03-09T16:30:00-05:00"))


class SwingTests(unittest.TestCase):
    @staticmethod
    def pf_fixture():
        def trade(identity, entry, exit_, pnl):
            return rules.Trade("s", ts("2026-02-02T" + entry + "-06:00"),
                               ts("2026-02-02T" + exit_ + "-06:00"), pnl, identity)
        return [trade("one", "00:00:00", "00:01:00", 10), trade("two", "00:02:00", "00:03:00", -5),
                trade("three", "00:04:00", "00:05:00", 20), trade("loss", "00:06:00", "00:07:00", -30),
                trade("simultaneous", "00:07:00", "00:10:00", 100),
                trade("after_loss", "00:08:00", "00:09:00", 100),
                trade("after_recovery", "00:11:00", "00:12:00", -1)]

    def test_pf_gate_is_causal_and_observes_skipped_trades(self):
        params = rules.SwingParameters(min_age_days=0, min_closed_trades=0, eligible_pf_min=0,
                                       eligible_pf_max=10, pf_window=2, pf_min_readings=2)
        result = rules.simulate_swing(ts("2026-02-02T00:11:00-06:00"), [roster("s")], [],
                                      self.pf_fixture(), params)
        by_id = {r["trade_id"]: r for r in result["entry_decisions"]}
        self.assertFalse(by_id["loss"]["pf_copy"])
        self.assertFalse(by_id["simultaneous"]["pf_copy"])
        self.assertTrue(by_id["after_loss"]["pf_copy"])
        self.assertFalse(by_id["after_recovery"]["pf_copy"])
        self.assertEqual(by_id["after_loss"]["prior_closed_trades"], 4)
        self.assertIsNone(by_id["after_recovery"]["realized_pnl"])
        self.assertEqual(result["summary"]["pf_swing"]["net"], 100)
        self.assertEqual(result["summary"]["pf_swing"]["entries"], 1)

    def test_future_trade_results_do_not_change_any_asof_output(self):
        params = rules.SwingParameters(min_age_days=0, min_closed_trades=0, eligible_pf_min=0,
                                       eligible_pf_max=10, pf_window=2, pf_min_readings=2)
        at = ts("2026-02-02T00:08:00-06:00")
        original = self.pf_fixture()
        changed = [replace(t, pnl=-999999) if t.exit_time > at else t for t in original]
        first = rules.simulate_swing(at, [roster("s")], [], original, params)
        second = rules.simulate_swing(at, [roster("s")], [], changed, params)
        self.assertEqual(first, second)

    def test_dip_gate_waits_for_daily_close_and_uses_previous_sd(self):
        def trade(identity, entry, exit_, pnl):
            return rules.Trade("s", ts(entry + "-06:00"), ts(exit_ + "-06:00"), pnl, identity)
        trades = [trade("day1", "2026-03-02T10:00", "2026-03-02T11:00", 10),
                  trade("day2", "2026-03-03T10:00", "2026-03-03T11:00", -10),
                  trade("loss", "2026-03-04T11:00", "2026-03-04T12:00", -30),
                  trade("after_dip", "2026-03-04T12:01", "2026-03-04T12:02", 0),
                  trade("recovery", "2026-03-05T11:00", "2026-03-05T12:00", 40),
                  trade("before_daily", "2026-03-05T12:01", "2026-03-05T12:02", 0),
                  trade("at_daily", "2026-03-05T16:05", "2026-03-05T16:05", 0),
                  trade("after_daily", "2026-03-05T16:06", "2026-03-05T16:07", 0)]
        rows = [daily("s", d, net) for d, net in zip(
            ["2026-03-02", "2026-03-03", "2026-03-04", "2026-03-05"], [10, -10, -30, 40])]
        params = rules.SwingParameters(min_age_days=0, min_closed_trades=0, eligible_pf_min=0,
                                       eligible_pf_max=100, sd_min_days=2)
        result = rules.simulate_swing(ts("2026-03-05T16:10:00-06:00"), [roster("s")], rows, trades, params)
        decisions = {r["trade_id"]: r for r in result["entry_decisions"]}
        self.assertFalse(decisions["loss"]["dip_copy"])
        for identity in ("after_dip", "recovery", "before_daily", "at_daily"):
            self.assertTrue(decisions[identity]["dip_copy"], identity)
        self.assertFalse(decisions["after_daily"]["dip_copy"])

    def test_strict_trade_count_and_point_in_time_eligibility(self):
        params = rules.SwingParameters(min_age_days=0, min_closed_trades=4, eligible_pf_min=0,
                                       eligible_pf_max=10, pf_window=2, pf_min_readings=2)
        result = rules.simulate_swing(ts("2026-02-02T00:12:00-06:00"), [roster("s")], [],
                                      self.pf_fixture(), params)
        decisions = {r["trade_id"]: r for r in result["entry_decisions"]}
        self.assertFalse(decisions["after_loss"]["eligible"])  # exactly 4 is not >4
        universe = [roster("s"), replace(roster("s"), effective_at=ts("2026-02-02T00:08:00-06:00"),
                                         eligible=False)]
        result = rules.simulate_swing(ts("2026-02-02T00:12:00-06:00"), universe, [], self.pf_fixture(),
                                      replace(params, min_closed_trades=0))
        self.assertFalse(next(r for r in result["entry_decisions"] if r["trade_id"] == "after_loss")["pf_copy"])


class InputAndCliTests(unittest.TestCase):
    def test_invalid_input_is_rejected(self):
        with self.assertRaises(ValueError):
            ts("2026-02-27T16:30:00")
        bad = daily("s", "2026-02-27", 1, available="2026-02-27T12:00:00-06:00")
        with self.assertRaisesRegex(ValueError, "before its session close"):
            rules.select_portfolio("s1", ts("2026-02-27T16:30:00-06:00"), [roster("s")], [bad])
        good = daily("s", "2026-02-27", 1)
        with self.assertRaisesRegex(ValueError, "duplicate daily"):
            rules.select_portfolio("s1", ts("2026-02-27T16:30:00-06:00"), [roster("s")], [good, good])

    def test_csv_cli_roundtrip(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "roster.csv").write_text(
                "effective_at,strategy,started_at,eligible,front_page\n"
                "2026-01-01T00:00:00-06:00,s,2026-01-01T00:00:00-06:00,true,true\n")
            (root / "daily.csv").write_text(
                "strategy,session_date,available_at,net,gross_profit,gross_loss,trades\n"
                "s,2026-02-27,2026-02-27T16:05:00-06:00,5,5,0,1\n")
            (root / "trades.csv").write_text(
                "strategy,entry_time,exit_time,pnl,trade_id\n"
                "s,2026-02-27T10:00:00-06:00,2026-02-27T11:00:00-06:00,5,t1\n")
            common = ["--as-of", "2026-02-27T16:30:00-06:00", "--roster", str(root / "roster.csv"),
                      "--daily", str(root / "daily.csv")]
            result = subprocess.run([sys.executable, str(SCRIPT), "s1", *common, "--min-trading-days", "1"],
                                    check=True, capture_output=True, text=True)
            self.assertEqual(json.loads(result.stdout)["picks"], ["s"])
            output = root / "report.json"
            subprocess.run([sys.executable, str(SCRIPT), "swing", *common, "--trades", str(root / "trades.csv"),
                            "--summary-only", "--output", str(output)], check=True, capture_output=True)
            report = json.loads(output.read_text())
            self.assertNotIn("entry_decisions", report)
            self.assertEqual(report["summary"]["always_on"]["profit_factor"], "inf")
            self.assertEqual(report["summary"]["always_on"]["net"], 5)


if __name__ == "__main__":
    unittest.main()
