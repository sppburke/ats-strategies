"""Run R165 histories through the evaluation v45 ordinary kit."""
import unittest
from unittest.mock import patch

import fixture
import sunday_fixture as sunday
import test_ord
from r165_fixture import EvidenceCases

sunday_start = sunday.transition
MULTI_WEEK = """2026-12-23 16:00
2026-12-24 12:15
2026-12-25 closed
2026-12-26 closed
2026-12-27 closed
2026-12-28 16:00
2026-12-29 16:00
"""


def multi_start(folder, history):
    # Retain the v45 installation receipts. The multi-micro session starts Tuesday night.
    sunday_start(folder, history)
    first_signal = folder / "first_signal.txt"
    first_signal.write_text(first_signal.read_text().replace("12-20", "12-22"))
    history.day = "2026-12-23"
    history.log = [row.replace("2026-12-20 17:38", "2026-12-22 17:38")
                   .replace(sunday.DAY, history.day).replace("MaxMicros 1,", "MaxMicros 40,")
                   if row.startswith("2026-12-20 17:38") else row for row in history.log]
    history.save("2026-12-22T17:38:00")


class EvaluationEvidence(EvidenceCases, unittest.TestCase):
    def start_history(self, partial):
        runner = test_ord.Ordinary()
        self.addCleanup(runner.doCleanups)
        runner.setUp()
        week = MULTI_WEEK if partial else test_ord.WEEK.split("\n", 1)[1] + "2026-12-25 closed\n"
        with patch.object(fixture, "START", sunday.START), patch.object(fixture, "FIRST", sunday.DAY), \
                patch.object(test_ord, "START", sunday.START), \
                patch.object(sunday, "transition", multi_start if partial else sunday_start):
            runner.begin("40" if partial else "1", debit="0.94", rt="1.88", week=week)
        self.assertTrue(any(row[24:] == sunday.BANNER for row in runner.f.log))
        return runner


if __name__ == "__main__":
    unittest.main(verbosity=2)
