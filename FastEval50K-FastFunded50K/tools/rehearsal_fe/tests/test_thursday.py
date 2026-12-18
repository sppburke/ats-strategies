"""Offline A0a, runbook and DEMO removal checks. Optional kit root is prev/."""
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
from types import SimpleNamespace as NS
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[2]
H = (Path(sys.argv.pop(1)).resolve() if sys.argv[1:] else ROOT) / "rehearsal_fe"
JOB = H / "fp_5_remove_old_remove.py"


SubmissionReturns = runpy.run_path(str(Path(__file__).with_name("test_submission.py")))["SubmissionReturns"]
SubmissionReturns.source = H / "demo_reconcile2.py"


class Instructions(unittest.TestCase):
    def test_only_one_flat_procedure(self):
        book = (H / "RUNBOOK_fe.md").read_text().split("### A-abort")[0]
        steps = book[book.index("| A2"):]
        self.assertIn("FLAT_fe_checklist.md", steps)
        for command in ("enable_row.sh", "disable_row.sh", "reconcile.sh", "manual_on.ps1",
                        "manual_release.ps1", "fp_5_remove_old_remove.py", "--route r1"):
            self.assertNotIn(command, steps)

    def test_abort_in_session(self):
        abort = (H / "RUNBOOK_fe.md").read_text().split("### A-abort")[1].split("## B.")[0]
        self.assertNotIn("PushNotification", abort)
        self.assertIn("in the session", abort)
        self.assertIn("owner switches the row off", abort)

    def test_no_record_precedes_any_no_run_fallback(self):
        abort = (H / "RUNBOOK_fe.md").read_text().split("### A-abort")[1].split("## B.")[0]
        special = ("If A3 fails before its first record (records=0): confirm the row is off/absent "
                   "and refer to the owner (I153 1.6)")
        self.assertIn(special, abort.split("runs_check.py")[0])
        self.assertIn("ALL RUNS STOPPED", abort)
        self.assertIn("log.sha256", abort)

    def saved_pair(self):
        pair = (H / "1216_sr_a0a_142158.txt", H / "1216_sr_a0a_post_190342.txt")
        if all(f.exists() for f in pair):
            return pair
        # Replay the available masked predecessor sample with new acquisition times.
        ref = ROOT.parent / "private/rehearsal_fe_1217/1217_sr_a0a_143654.txt"
        if not ref.exists():  # session change 17 Dec: deployed layout keeps the receipt in rehearsal_fe
            ref = H / "1217_sr_a0a_143654.txt"
        fresh = Path(self.enterContext(tempfile.TemporaryDirectory())) / "fresh"
        fresh.write_text(ref.read_text().replace("2026-12-17T20:3", "2026-12-17T21:3"))
        return fresh, ref

    def test_a0a_reference_diagnostics(self):
        _, ref = self.saved_pair()
        with tempfile.TemporaryDirectory() as work:
            fresh = Path(work) / "read.txt"
            fresh.write_text(ref.read_text() + "different=1\nlog: extra\n")
            p = subprocess.run([sys.executable, "-IB", H / "a0a_check.py", fresh, ref],
                               capture_output=True, text=True)
        self.assertEqual(p.returncode, 1)
        for kind in ("key", "log"):
            self.assertIn("DIFF " + kind + " lines differ from reference read", p.stdout)
        self.assertNotIn("20:41", p.stdout)

    def test_a0a_saved_pair(self):
        p = subprocess.run([sys.executable, "-IB", H / "a0a_check.py",
                            *self.saved_pair()],
                           capture_output=True, text=True)
        self.assertEqual((p.returncode, p.stdout.strip()), (0, "A0A STATE UNCHANGED"))


class Removal(unittest.TestCase):
    """Exercise the job through _run(), replacing only the external UI, DB and scan inputs."""
    def setUp(self):
        self.assertEqual(JOB.read_text().splitlines()[0], "# timeout=300")
        self.events = []
        self.windows = {}
        self.before_click = {}
        self.error = False
        self.selected = True
        self.removed = True
        self.cc = NS(handle=1, set_focus=lambda: None, process_id=lambda: 7, is_enabled=lambda: True)
        self.menu = NS(element_info=NS(name="Remove"), is_enabled=lambda: True,
                       iface_invoke=NS(Invoke=self.invoke), click_input=lambda: self.events.append("retry"))
        self.popup = NS(descendants=lambda control_type: [self.menu] if control_type == "MenuItem" else [])
        ntui = NS(control_center=lambda: self.cc, texts=lambda w, limit: w.words[:limit])
        modules = {"ntui": ntui, "win32gui": NS(GetForegroundWindow=lambda: 1),
                   "pywinauto": NS(Desktop=lambda **kw: None),
                   "pywinauto.keyboard": NS(send_keys=self.events.append)}
        self.enterContext(patch.dict(sys.modules, modules))
        self.enterContext(redirect_stdout(StringIO()))
        self.enterContext(redirect_stderr(StringIO()))
        path = sys.path[:]
        self.addCleanup(setattr, sys, "path", path)
        with patch("sqlite3.connect") as connect:
            connect.return_value.execute.return_value = [("DEMO1234", "DEMO1234")]
            g = runpy.run_path(str(JOB))["_run"].__globals__
        self.g = g
        row = g["Row"]
        rows = [row(0, "DEMO1234", "FastEval50K", "MNQ MAR27", False),
                row(1, "DEMO1234", "VORB Open", "MNQ MAR27", False)]
        rows.extend(row(i, "Playback", "", "", False) for i in range(2, 271))
        def audit(cc, phase):
            seen = rows[1:] if phase.startswith("After") and self.removed else rows
            return None, ({r.index: r for r in seen}, {}, len(seen), None)
        g.update(time=Mock(), audit=audit,
                 open_menu=lambda *args: ({1: self.cc}, {2: self.popup, **self.before_click}, [self.menu], object()),
                 selection_is_only=lambda *args: self.selected,
                 visible_windows=lambda *args: {1: self.cc, **(self.windows if self.events else {2: self.popup, **self.before_click})})

    def invoke(self):
        self.events.append("invoke")
        if self.error:
            raise RuntimeError("UIA failed after dispatch")

    def dialog(self, title, text, button, has_menu=False):
        b = NS(element_info=NS(name=button), click_input=lambda: self.events.append(button))
        return NS(window_text=lambda: title, words=[text],
                  descendants=lambda control_type: [b] if control_type == "Button" else
                  ([self.menu] if has_menu and control_type == "MenuItem" else []))

    def expect_stop(self, events):
        with self.assertRaises(self.g["Stop"]):
            self.g["_run"]()
        self.assertEqual(self.events, events)

    def test_no_dialog_verified_removal(self):
        self.g["_run"]()
        self.assertEqual(self.events, ["invoke"])

    def test_no_grid_change(self):
        self.removed = False
        self.expect_stop(["invoke"])

    def test_invoke_exception_after_dispatch(self):
        self.error = True
        self.expect_stop(["invoke"])

    def test_generic_remove_yes(self):
        self.windows[3] = self.dialog("Remove", "Remove selected strategy?", "Yes")
        self.expect_stop(["invoke"])

    def test_wrong_row_ok(self):
        self.windows[3] = self.dialog("NinjaTrader", "Remove VORB Open / DEMO1234 / MNQ MAR27?", "OK")
        self.expect_stop(["invoke"])

    def test_unrelated_dialog_no_escape(self):
        self.windows[3] = self.dialog("Error", "Attention", "OK")
        self.expect_stop(["invoke"])

    def test_multiple_windows_no_partial_confirmation(self):
        self.windows[3] = self.dialog("Remove", "Remove FastEval50K on DEMO1234 / MNQ MAR27?", "Yes")
        self.windows[4] = self.dialog("Warning", "Stop", "OK")
        self.expect_stop(["invoke"])

    def test_dialog_with_menu_item(self):
        self.windows[3] = self.dialog("Warning", "Stop", "OK", has_menu=True)
        self.expect_stop(["invoke"])

    def test_dialog_alongside_menu(self):
        self.before_click[3] = self.dialog("Error", "Stop", "OK")
        self.expect_stop([])

    def test_selection_changed(self):
        self.selected = False
        self.expect_stop([])


sys.path.insert(0, str(Path(__file__).parent))
from test_sunday import Sunday
Sunday.kit = H.parent

if __name__ == "__main__":
    unittest.main(verbosity=2)
