"""M4 with only the existing local session transport stubs. THU_KIT=prev for before."""
import hashlib
import json
import os
import subprocess
import unittest
import test_session as sample

RID = sample.RUN
OTHER = RID[:8] + "b"*24
LONG = "747786120007"


class Binding(unittest.TestCase):
    def setUp(self):
        self.case = sample.SessionTest()
        self.addCleanup(self.case.doCleanups)
        self.case.setUp()
        self.root, self.folder = self.case.root, self.case.evidence
        self.view = sample.VIEW.replace("1234567", LONG)
        self.case.stub("before", self.view)
        self.case.stub("after", self.view)

    def invoke(self, operation, tag, *expected):
        self.result = subprocess.run(["bash", f"session_off/session_{operation}_fe.sh", self.folder, tag, *expected],
                                     cwd=self.root, capture_output=True, text=True, timeout=20,
                                     env=dict(os.environ, TMPDIR=str(self.root)))
        self.assertNotIn(LONG, self.result.stdout + self.result.stderr)
        self.assertNotIn(sample.NUMBER, self.result.stdout + self.result.stderr)
        return (self.root / "calls").read_text().splitlines()

    def seed(self, run=RID):
        self.folder.mkdir()
        (self.folder / "state.json").write_text(json.dumps(dict(run=run)))
        (self.folder / "pin.json").write_text(json.dumps(dict(run=hashlib.sha256(json.dumps(run).encode()).hexdigest(),
                                                             day="2026-12-21")))

    def test_missing_folder(self):
        self.assertEqual(self.invoke("off", "ord_one"), [])
        self.assertFalse(self.folder.exists())

    def test_missing_expected(self):
        self.folder.mkdir()
        self.assertEqual(self.invoke("remove", "d1"), [])
        self.assertEqual(self.invoke("off", "ord_one"), [])

    def test_short_watch_id(self):
        self.seed(RID[:8])
        self.assertEqual(self.invoke("off", "d2"), [])

    def test_ordinary_pin_required(self):
        self.seed()
        self.assertEqual(self.invoke("off", "ord_one"), [])
        self.assertEqual(self.invoke("remove", "ord_one", OTHER), [])
        self.assertNotEqual(self.result.returncode, 0)

    def test_mismatch_before_off(self):
        self.seed(OTHER)
        calls = self.invoke("off", "d1")
        self.assertIn("state", calls)
        self.assertNotIn("disable", calls)
        self.assertNotEqual(self.result.returncode, 0)

    def test_mismatch_before_removal(self):
        self.seed(OTHER)
        calls = self.invoke("remove", "d2")
        self.assertIn("state", calls)
        self.assertNotIn("remove", calls)
        self.assertNotEqual(self.result.returncode, 0)

    def test_changed_watch_before_dispatch(self):
        self.seed()
        path = self.root / "guard.sh"
        path.write_text(path.read_text().replace("echo guard", f"""if grep -qx state calls; then
    sed -i 's/{RID}/{OTHER}/' 'private receipts/state.json'
fi
echo guard"""))
        self.assertNotIn("disable", self.invoke("off", "d2"))
        self.assertNotEqual(self.result.returncode, 0)

    def test_drift_id(self):
        self.seed()
        self.case.stub("after", self.view.replace(LONG, "747786120009"))
        self.invoke("off", "d1")
        self.assertNotEqual(self.result.returncode, 0)
        self.assertFalse((self.folder / "d1_off_result.txt").exists())

    def test_drift_price(self):
        self.seed()
        self.case.stub("before", self.view.replace("'Order ID':", "'Price': '26000', 'Order ID':"))
        self.case.stub("after", self.view.replace("'Order ID':", "'Price': '26001', 'Order ID':"))
        self.invoke("off", "d1")
        self.assertNotEqual(self.result.returncode, 0)

    def test_private_history(self):
        self.seed()
        for op in ("off", "remove"):
            self.invoke(op, "d1")
            self.assertEqual(self.result.returncode, 0, self.result.stdout)
            path = self.folder / f"d1_{op}_history.json"
            self.assertTrue(path.is_file())
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            text = path.read_text()
            self.assertIn(LONG + "_1", text)
            self.assertIn('"' + LONG + '"', text)
            for token in (sample.NUMBER, "private-token", "diagnostic", "[redacted]"):
                self.assertNotIn(token, text)
            for receipt in self.folder.glob("*.txt"):
                self.assertNotIn(LONG, receipt.read_text())

    def test_ordinary_explicit_id(self):
        self.seed()
        self.invoke("off", "ord_multi", RID)
        self.assertEqual(self.result.returncode, 0)
        self.assertTrue((self.folder / "ord_multi_off_history.json").is_file())

    def test_calibration_explicit_id(self):
        self.seed()
        (self.folder / "state.json").write_text(json.dumps(dict(run=RID, entry={"id":"one"}, hold=None,
            end=f"NORMAL: VERDICT cal_done: PASS | run {RID}")))
        self.assertEqual(self.invoke("off", "cal_b6", OTHER), [])
        self.invoke("off", "cal_b6", RID)
        self.assertEqual(self.result.returncode, 0)
        self.assertTrue((self.folder / "cal_b6_off_history.json").is_file())


if __name__ == "__main__":
    unittest.main(verbosity=2)
