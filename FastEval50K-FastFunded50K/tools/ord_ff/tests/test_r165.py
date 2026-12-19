"""Run R165 histories through the funded v6 ordinary kit."""
import unittest

import test_ord  # Also locates the shared ordinary replay fixtures.
from r165_fixture import EvidenceCases


class FundedEvidence(EvidenceCases, unittest.TestCase):
    def start_history(self, partial):
        runner = test_ord.OrdinaryFunded()
        self.addCleanup(runner.doCleanups)
        runner.setUp()
        runner.begin("40" if partial else "1", debit="0.94", rt="1.88")
        return runner


if __name__ == "__main__":
    unittest.main(verbosity=2)
