"""Synthetic inputs only. No files, broker, account identity or platform needed."""
from contextlib import redirect_stdout
from io import StringIO
import json
import unittest

from payout_check import main


def example():
    before = dict(format=9, mode="funded", FundedVersion=11, start=5_000_000,
                  floor=10_000, status="", confirmedProfit=465_000,
                  modelProfit=464_950, dayPnl=92_950, recoveryRequired=0,
                  pendingSignal="", pendingDate="", lastEod="2026-12-11",
                  confirmedDate="2026-12-11", modelDate="2026-12-11",
                  dayPnlDate="2026-12-11")
    return dict(phase="posted", payout=1, request=50_000, cycle_open=5_000_000,
                daily=[[f"2026-12-{day:02d}", 93_000] for day in range(7, 12)],
                nt_before=5_465_000, firm_before=5_465_000, before=before,
                posted_debit=50_000, nt_after=5_415_000, firm_after=5_415_000,
                after=dict(before, confirmedProfit=415_000, modelProfit=414_950))


def plan(payout, nets, request=50_000):
    obj = example()
    for key in ("after", "nt_after", "firm_after", "posted_debit"):
        del obj[key]
    start = 5_000_000 if payout == 1 else 5_410_000
    value = start + sum(nets)
    obj.update(phase="plan", payout=payout, cycle_open=start, request=request,
               firm_before=value, nt_before=value)
    obj["daily"] = [[f"2026-12-{d:02d}", n] for d, n in enumerate(nets, 12 - len(nets))]
    obj["before"].update(confirmedProfit=value - 5_000_000,
                         modelProfit=value - 5_000_000, dayPnl=nets[-1])
    return obj


class PayoutCheckTests(unittest.TestCase):
    def verdict(self, data, code, contains):
        raw = data if isinstance(data, str) else json.dumps(data)
        output = StringIO()
        with redirect_stdout(output):
            actual = main(StringIO(raw))
        self.assertEqual(actual, code, output.getvalue())
        self.assertIn(contains, output.getvalue())
        self.assertNotIn("PRIVATE_TEST_TOKEN", output.getvalue())

    def test_posted_preserves_model_gap_and_daily(self):
        self.verdict(example(), 0, "POSTED arithmetic matches only")

    def test_first_threshold_and_reserve(self):
        self.verdict(plan(1, [92_000] * 5), 0, "PLAN arithmetic matches only")
        self.verdict(plan(1, [91_999] + [92_000] * 4), 1, "buffer and reserve")
        obj = plan(1, [92_000] * 5)
        obj["before"]["modelProfit"] -= 1
        obj["before"]["dayPnl"] -= 1
        self.verdict(obj, 1, "buffer and reserve")

    def test_cycle_minimum_and_best_day_with_losses(self):
        self.verdict(plan(2, [20_000, 20_000, -1_000, 11_000]), 0, "PLAN")
        self.verdict(plan(2, [20_001, 19_999, -1_000, 11_000]), 1, "best day")
        self.verdict(plan(2, [10_000] * 4 + [9_999]), 1, "cycle profit")

    def test_request_caps_and_sequence(self):
        for n, cap in ((1, 200_000), (2, 250_000), (5, 250_000)):
            with self.subTest(n=n):
                self.verdict(plan(n, [122_000] * 5, cap), 0, "PLAN")
                self.verdict(plan(n, [122_000] * 5, cap + 1), 1, "request bounds")
        self.verdict(plan(1, [93_000] * 5, 49_999), 1, "request bounds")
        for n in (0, 6):
            self.verdict(plan(n, [93_000] * 5), 1, "sequence")

    def test_cash_sources_and_posted_debit(self):
        for key in ("firm_before", "nt_before", "firm_after", "nt_after"):
            obj = example()
            obj[key] += 1
            self.verdict(obj, 1, "cash")
        self.verdict(dict(example(), posted_debit=45_000), 1, "debit")
        self.verdict(dict(example(), nt_after=5_365_000, firm_after=5_365_000),
                     1, "posted cash")

    def test_cycles_and_dates(self):
        self.verdict(dict(example(), cycle_open=5_000_001), 1, "cycle opening")
        obj = example()
        obj["daily"][0][1] += 1
        self.verdict(obj, 1, "cycle cash bridge")
        for date_string, reason in (("2026-12-10", "duplicate"),
                                    ("2026-12-08", "unordered"),
                                    ("2026-12-14", "cycle end")):
            obj = example()
            obj["daily"][-1][0] = date_string
            self.verdict(obj, 1, reason)
        obj = example()
        obj["before"]["confirmedDate"] = "2026-12-10"
        self.verdict(obj, 1, "record dates")

    def test_invalid_record_or_pending_work(self):
        for key, value in (("format", 8), ("mode", "evaluation"), ("FundedVersion", 10),
                           ("floor", 9_999), ("start", 5_000_001), ("status", "STUCK"),
                           ("status", "FAILED"), ("status", "RECOVERY"),
                           ("recoveryRequired", 1), ("pendingDate", "2026-12-11"),
                           ("pendingSignal", "PRIVATE_TEST_TOKEN")):
            for which in ("before", "after"):
                with self.subTest(which=which, key=key):
                    obj = example()
                    obj[which][key] = value
                    self.verdict(obj, 1, "record identity")

    def test_only_two_changes_and_exactly_once(self):
        obj = example()
        for r in (obj["before"], obj["after"]):
            r["dayPnl"] = 0
        self.verdict(obj, 1, "model versus daily result")
        for key, value in (("dayPnl", 0), ("confirmedProfit", 365_000),
                           ("modelProfit", 415_000), ("modelProfit", 464_950)):
            obj = example()
            obj["after"][key] = value
            self.verdict(obj, 1, "candidate record")
        obj = example()
        for k in ("lastEod", "confirmedDate", "modelDate", "dayPnlDate"):
            obj["after"][k] = "2026-12-14"
        self.verdict(obj, 1, "candidate record")

    def test_strict_private_input(self):
        missing = example()
        del missing["after"]["pendingDate"]
        extra = example()
        extra["before"]["account"] = "PRIVATE_TEST_TOKEN"
        duplicate = json.dumps(example()).replace('"floor":', '"floor": 10000, "floor":', 1)
        for data in (missing, extra, duplicate, "PRIVATE_TEST_TOKEN", "[]",
                     dict(example(), phase="plan"), dict(example(), daily=[]),
                     dict(example(), daily=[["2026-02-30", 10]]),
                     dict(example(), request=True), dict(example(), request=50_000.0),
                     dict(example(), nt_after=float("nan"))):
            self.verdict(data, 2, "HOLD - invalid input")


if __name__ == "__main__":
    unittest.main()
