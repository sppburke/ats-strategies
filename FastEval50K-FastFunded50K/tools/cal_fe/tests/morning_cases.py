"""Original B7 scenarios, with failed summaries now private to their attempts."""
import json
import unittest
from offline import Local, RUN, SAVED, VIEW, DETAIL, b6, change, write


class Morning(Local):
    def running(self):
        change(self.state, "hb2.held=False", "hb2.held=True")
        self.assertEqual(self.morning("poll").returncode, 2)
        self.assertFalse((self.r / "morning_done").exists())
        self.assertFalse((self.r / "morning_summary.txt").exists())

    def test_poll_while_running(self):
        self.running()

    def test_poll_stopped(self):
        self.assert_pass(self.morning("poll"))
        self.assertTrue(list(self.find.glob("FINDING_calm_*_MORNING")))

    def test_not_flat(self):
        self.view.write_text(VIEW.replace("Filled", "Working").replace("non-terminal 0", "non-terminal 1"))
        self.assert_fail(self.morning())
        self.assertIn("NOT FLAT", self.summary())
        self.assertIn("ask the owner in the session with options", self.summary())

    def test_reminder(self):
        self.running()
        note, = self.find.glob("FINDING_calm_*_REMINDER")
        self.assertIn("report in the session and ask the owner", note.read_text())

    def summary(self):
        return (self.attempts()[-1] / "morning_summary.txt").read_text()

    def evening_evidence(self):
        self.assertIn("ALL RUNS STOPPED", self.summary())
        self.assertIn("non-terminal 0 | DEMO positions 0 |", self.summary())

    def test_held_without_entry(self):
        state = dict(SAVED, entry=None, hold={"code": "MISSED"}, end="HELD MISSED: acknowledged, flat")
        write(self.r / "state.json", json.dumps(state))
        self.assert_fail(self.morning())
        self.evening_evidence()
        self.assertIn("no entry: no CAL reconciliation", self.summary())

    def test_manual_switch(self):
        change(self.state, "files.manual=0", "files.manual=1")
        self.assert_fail(self.morning())
        self.evening_evidence()
        self.assertIn("CAL reconciliation: RECONCILED", self.summary())

    def test_normal_cal_evidence(self):
        self.assert_pass(self.morning())
        self.evening_evidence()
        self.assertIn(f"CAL reconciliation: RECONCILED (evidence: {self.r / DETAIL})", self.summary())
        self.assertEqual((self.r / DETAIL).read_bytes(), (self.attempts()[0] / DETAIL).read_bytes())

    def test_b6_timeout(self):
        self.evidence("result").unlink()
        self.evidence("after").write_text("command exit 124\n")
        self.assert_fail(self.morning("poll"))

    def test_b6_absent(self):
        for path in self.r.glob("cal_b6_off_*"):
            path.unlink()
        self.assert_fail(self.morning())

    def test_b6_wrong_tag(self):
        change(self.evidence("result"), "cal_b6", "ord_one")
        self.assert_fail(self.morning("poll"))

    def test_b6_wrong_run(self):
        change(self.evidence("state"), RUN, "b"*32)
        self.assert_fail(self.morning("poll"))

    def test_b6_partial(self):
        self.evidence("after").unlink()
        self.assert_fail(self.morning("poll"))

    def test_b6_stale(self):
        write(self.r / "cal_b6_r2_off_before.txt", "command exit 124\n")
        self.assert_fail(self.morning("poll"))

    def test_b6_fresh(self):
        self.evidence("before").write_text("command exit 124\n")
        b6(self.r, "cal_b6_r2")
        self.assert_pass(self.morning("poll"))

    def test_b6_emergency(self):
        self.evidence("result").unlink()
        self.evidence("after").write_text("command exit 124\n")
        write(self.r / "cal_b6_emergency.txt", f"B6 EMERGENCY RESOLVED: {RUN}\n")
        self.assert_pass(self.morning("poll"))

    def test_b6_unresolved(self):
        self.evidence("result").unlink()
        write(self.r / "cal_b6_emergency.txt", "B6 EMERGENCY RESOLVED: other\n")
        self.assert_fail(self.morning("poll"))


if __name__ == "__main__":
    unittest.main()
