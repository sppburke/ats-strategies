"""B6 and M4 use test_session's offline transport and clock."""
import json
import unittest
import test_session as fixture

RUN = fixture.RUN
SUMMARY = f"""calibration morning checks 2026-12-17 19:01:00 CT, run {RUN}, watch end: NORMAL, hold: -
row off: INSPECTION OK
stopped: VERDICT stopped: PASS | run {RUN}
ALL RUNS STOPPED
account: {fixture.SUMMARY}
CAL reconciliation: RECONCILED (evidence: /run/1217_reconcile_CAL_190000_1.txt)
B6: SESSION OFF OK: cal_b6
RESULT: ALL CHECKS PASSED
"""
VERIFIED = "RESULT: FEE MODEL VERIFIED: VerifiedRoundTurn=1.88 CashOnlyEntryPerMicro=0.94 CostPerMicro=2\n"


class Calibration(unittest.TestCase):
    def setUp(self):
        self.case = fixture.SessionTest()
        self.addCleanup(self.case.doCleanups)
        self.case.setUp()
        self.folder = self.case.evidence
        self.folder.mkdir()
        self.state = self.folder / "state.json"
        self.summary = self.folder / "morning_summary.txt"
        self.report = self.case.root / "report.md"
        self.state.write_text(json.dumps(dict(run=RUN, end=f"NORMAL: VERDICT cal_done: PASS | run {RUN}",
                                              entry={"id": "entry"}, hold=None)))
        self.summary.write_text(SUMMARY)
        self.report.write_text(VERIFIED)

    def check(self, mode, steps=(), success=False, suffix="_r2"):
        tag = ("cal_b6" if mode == "off" else "cal_m4") + suffix
        self.case.invoke(mode, [item for step in steps for item in ("guard", step)], success, tag)

    def test_b6_mismatch_before_disable(self):
        self.case.stub("state", fixture.STATE.replace(RUN, "b" * 32))
        self.check("off", ["before", "state"], suffix="")

    def test_b6_mismatched_first_sample(self):
        self.case.stub("state", fixture.STATE.replace(RUN, "b" * 32, 1))
        self.check("off", ["before", "state"])

    def test_b6_bad_end(self):
        self.state.write_text(json.dumps(dict(run=RUN, end=None)))
        self.check("off")

    def test_b6_no_state(self):
        self.state.unlink()
        self.check("off")

    def test_b6_hold(self):
        self.state.write_text(self.state.read_text().replace("null", '{"code":"BLIND"}'))
        self.check("off")

    def test_b6_valid(self):
        self.check("off", ["before", "state", "disable", "inspect", "state", "after"], True)

    def test_m4_run_mismatch(self):
        self.case.stub("state", fixture.STATE.replace(RUN, "b" * 32))
        self.check("remove", ["inspect", "state"])

    def test_m4_missing_b7(self):
        self.summary.unlink()
        self.check("remove", suffix="")

    def test_m4_wrong_b7_run(self):
        self.summary.write_text(SUMMARY.replace(RUN, "b" * 32))
        self.check("remove")

    def test_m4_rejected_b7(self):
        self.summary.write_text(SUMMARY + "RESULT: OWNER DECIDES\n")
        self.check("remove")

    def test_m4_missing_b8(self):
        self.report.unlink()
        self.check("remove")

    def test_m4_negative_b8(self):
        self.report.write_text("RESULT: NOT VERIFIED: debit unknown\n")
        self.check("remove")

    def test_m4_ambiguous_b8(self):
        self.report.write_text("RESULT: NOT VERIFIED: debit unknown\n" + VERIFIED)
        self.check("remove")

    def test_m4_truncated_b8(self):
        self.report.write_text("RESULT: FEE MODEL VERIFIED:\n")
        self.check("remove")

    def test_m4_and_retry_valid(self):
        self.check("remove", fixture.REMOVE, True)


if __name__ == "__main__":
    unittest.main()
