# SPDX-License-Identifier: 0BSD
import csv
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build_hourly_pnl import build, utc_timestamp


class HourlyInputTests(unittest.TestCase):
    def test_completed_hours_and_independent_crude_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, target = Path(tmp) / "trades.csv", Path(tmp) / "hours.csv"
            source.write_text("exit_time,instrument,pnl\n"
                              "2026-01-05T08:59:59-06:00,NQ,15\n"
                              "2026-01-05T15:00:00Z,CL 03-26,-4\n"
                              "2026-01-05T15:22:00Z,MCL,7\n"
                              "2026-01-05T17:00:00Z,NQ,100\n")
            start, end = map(utc_timestamp, ["2026-01-05T14:00:00Z", "2026-01-05T17:00:00Z"])
            for include_cl in (False, True):
                build(source, target, start, end, include_cl)
                with target.open() as handle:
                    rows = list(csv.DictReader(handle))
                self.assertEqual([r["hour_end_utc"][11:13] for r in rows], ["15", "16", "17"])
                self.assertEqual([Decimal(r["portfolio_pnl"]) for r in rows], [15, 3, 0])
                if include_cl:
                    self.assertEqual([Decimal(r["cl_pnl"]) for r in rows], [0, -4, 0])
                else:
                    self.assertEqual([r["cl_pnl"] for r in rows], [""] * 3)

    def test_invalid_input_preserves_previous_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, target = Path(tmp) / "trades.csv", Path(tmp) / "hours.csv"
            source.write_text("exit_time,instrument,pnl\n2026-01-05T14:00:00Z,CL,NaN\n")
            target.write_text("previous")
            with self.assertRaises(ValueError):
                build(source, target, utc_timestamp("2026-01-05T14:00Z"), utc_timestamp("2026-01-05T15:00Z"))
            self.assertEqual(target.read_text(), "previous")


if __name__ == "__main__":
    unittest.main()
