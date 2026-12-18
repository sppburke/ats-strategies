"""THU_KIT=prev selects the original implementations. All dispatches are local stubs."""
from datetime import datetime
import fcntl
from pathlib import Path
import tempfile
import shutil
import subprocess
import sys
import unittest
from zoneinfo import ZoneInfo
from offline import B0, DETAIL, KIT, Local, RUN, VIEW, change, sample, write


def setUpModule():
    # Some distribution copies omit the Wednesday UI captures. Keep the same
    # assertions and replay the matching masked Thursday UI responses in a temp tree.
    old = sample.REFERENCE
    if not (old / "1216_flat_enable.txt").exists():
        td = tempfile.TemporaryDirectory()
        unittest.addModuleCleanup(td.cleanup)
        unittest.addModuleCleanup(setattr, sample, "REFERENCE", old)
        sample.REFERENCE = Path(td.name)
        for src in old.iterdir():
            if src.is_file():
                shutil.copyfile(src, sample.REFERENCE / src.name)
        for name in ("configure", "press_ok", "enable", "conf_ok", "inspect_on"):
            src = old.parents[1] / "private/rehearsal_fe_1217" / f"1217_flat_{name}.txt"
            if not src.exists():  # session change 17 Dec: deployed layout keeps the receipts beside the reference
                src = old / f"1217_flat_{name}.txt"
            shutil.copyfile(src, sample.REFERENCE / f"1216_flat_{name}.txt")


class SundayDiagnostics(unittest.TestCase):
    def test_full_current_run_only_for_v45(self):
        old, new = "1"*32, "2"*32
        start = ("log: 2026-12-20 17:03:21.787 startup DEMO MNQ MAR27, run={}, stateOk=True, "
                 "orders and prices connected=True, flat=True, recovery required=False \n")
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "startup.txt"
            path.write_text(f"nowUtc=2026-12-20T23:04:00Z\nlog.count=4\nhb1.run={new}\nhb2.run={new}\n"
                            + start.format(old) + "log: 2026-12-20 17:03:21.787 connection lost, orders Connecting, prices Connecting\n"
                            + "log: 2026-12-20 17:03:21.787 FastEval50K v45, module 11111111-2222-3333-4444-555555555555, Calculate=OnBarClose\n"
                            + start.format(new))
            for args, status in (([], 2), ([old], 2), ([new[:8]], 2), ([new], 0)):
                with self.subTest(args=args):
                    p = subprocess.run([sys.executable, "-IB", KIT / "cal_fe/diag_conn.py", path, *args],
                                       text=True, capture_output=True)
                    self.assertEqual(p.returncode, status, p.stdout)
                    if status == 0:
                        self.assertTrue(p.stdout.endswith("CONNECTING AT START: no\n"))


class Environment(Local):
    def test_settings(self):
        checker = KIT / "cal_fe/check_env.py"
        self.assertTrue(checker.is_file(), "B0 validator missing")
        def validate(data):
            self.env.write_text(data)
            return subprocess.run([sys.executable, "-IB", checker, self.env], capture_output=True).returncode
        self.assertEqual(validate(B0), 0)
        for line in B0.splitlines():
            self.assertNotEqual(validate(B0.replace(line+"\n", "")), 0, line)
            self.assertNotEqual(validate(B0 + line + "\n"), 0, line)
        for key, bad in dict(PREV_ROUTE="r1", BUILD="v43", H="/tmp/H", CH="/tmp/CH",
                             EVENING="2026-12-16", DAY="2026-12-19", PACE_UNTIL="18:23",
                             DRILL="18:28", ENTRY_LATEST="18:55:00", EXIT_LATEST="18:56:00",
                             START_BY="18:25:00", END_BY="18:55", WINDOW_OPEN="18:29:60",
                             BASE_EXEC="05", START_CASH="50565.080").items():
            line, = [s for s in B0.splitlines() if s.startswith(key + "=")]
            self.assertNotEqual(validate(B0.replace(line, key + "=" + bad)), 0, key)
        for data in ("EXTRA=x\n"+B0, B0.replace("v44", "'v44'"), B0.replace("v44", '"v44"'),
                     B0.replace("\n", "\r\n"), B0.replace("r2", "r2 "), B0.replace("b"*32, "<A11>"),
                     B0.replace("b"*32, "b"*31), B0.replace("b"*32, "B"*32),
                     B0.replace("12345678-", "12345678"), B0.replace("12345678-", "<MVID>"),
                     B0.replace("12345678-", "Z2345678-")):
            self.assertNotEqual(validate(data), 0, data)


class Enable(Local):
    def setUp(self):
        super().setUp()
        self.enable_setup()

    def enable(self):
        return self.invoke("enable_cal.sh", "cal", self.env)

    def jobs(self):
        return [s for s in self.calls.read_text().splitlines() if s.endswith(".py")]

    def test_late_first_dispatch(self):
        self.set_clock("18:10:31")
        p = self.enable()
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(self.jobs(), [])

    def test_late_confirmation(self):
        write(self.d / "fp_3_enable_cal.py.clock", "2026-12-17T18:19:00")
        p = self.enable()
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(self.jobs(), ["fp_3_enable_cal.py"])
        self.assertIn("uncertain", p.stdout)

    def test_late_inspection(self):
        write(self.d / "conf_ok.py.clock", "2026-12-17T18:11:00")
        p = self.enable()
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(self.jobs(), ["fp_3_enable_cal.py", "conf_ok.py"])
        self.assertIn("uncertain", p.stdout)

    def test_late_return(self):
        write(self.d / "fp_3_inspect_on.py.clock", "2026-12-17T18:21:31")
        p = self.enable()
        self.assertNotEqual(p.returncode, 0)
        self.assertNotIn("ROW ON:", p.stdout)

    def test_inflight_no_retry(self):
        write(self.d / "fp_3_enable_cal.py.out", "[job.sh] still running after 570 s\n")
        p = self.enable()
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("in flight", p.stdout)
        self.assertNotEqual(self.enable().returncode, 0)
        self.assertEqual(self.jobs(), ["fp_3_enable_cal.py"])

    def test_transport_failure_after_notice(self):
        write(self.d / "transport", "255")
        p = self.enable()
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("uncertain", p.stdout)
        self.assertEqual(self.jobs(), ["fp_3_enable_cal.py"])

    def test_unconfirmed_clean_result(self):
        write(self.d / "fp_3_enable_cal.py.out", "enabled accounts: ['DEMO']\n[exit 0]\n")
        write(self.d / "conf_ok.py.out", "windows 0\n[exit 0]\n")
        p = self.enable()
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("uncertain", p.stdout)
        self.assertEqual(self.jobs(), ["fp_3_enable_cal.py"])

    def test_notice_and_queued_job_deadline(self):
        p = self.enable()
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("ROW ON: cal", p.stdout)
        self.assertEqual(self.jobs(), ["fp_3_enable_cal.py", "conf_ok.py", "fp_3_inspect_on.py"])
        cutoff = int(datetime(2026, 12, 17, 18, 21, 30, tzinfo=ZoneInfo("America/Chicago")).timestamp())
        for name, limit in zip(self.jobs(), (570, 100, 570)):
            path = self.d / (name + ".sent")
            self.assertTrue(path.is_file())
            self.assertIn(f"time.time() + {limit} + 5 >= {cutoff}", path.read_text().splitlines()[2])
        self.assertNotEqual(self.enable().returncode, 0)
        self.assertEqual(len(self.jobs()), 3)


class MorningRegression(Local):
    def test_marker_only_before(self):
        self.evidence("before").write_text("command exit 0\n[exit 0]\n")
        self.assert_fail(self.morning())

    def test_bad_after_account(self):
        change(self.evidence("after"), "Simulation", "other")
        self.assert_fail(self.morning())

    def test_disable_without_verdict(self):
        change(self.evidence("disable"), "DEMO off\n", "")
        self.assert_fail(self.morning())

    def test_disable_contradiction(self):
        change(self.evidence("disable"), "enabled accounts: []", "enabled accounts: ['DEMO']")
        self.assert_fail(self.morning())

    def test_inspection_truncated(self):
        change(self.evidence("inspect"), "271 rows", "270 rows")
        self.assert_fail(self.morning())

    def test_moving_heartbeat(self):
        change(self.evidence("state"), "hb1.held=False", "hb1.held=True")
        self.assert_fail(self.morning())

    def test_no_first_box_time(self):
        change(self.evidence("state"), "nowUtc=", "lost=")
        self.assert_fail(self.morning())

    def test_missing_heartbeat_flag(self):
        change(self.evidence("state"), "hb1.validated=True\n", "")
        self.assert_fail(self.morning())

    def test_truncated_log(self):
        change(self.evidence("state"), "log.sent=2", "log.sent=1")
        self.assert_fail(self.morning())

    def test_stopped_count_mismatch(self):
        change(self.evidence("runs"), "1 runs", "2 runs")
        self.assert_fail(self.morning())

    def test_final_missing_tabs(self):
        self.view.write_text("SUMMARY:" + VIEW.split("SUMMARY:")[1])
        self.assert_fail(self.morning())

    def test_final_wrong_cash(self):
        change(self.view, "$50,560.00", "$50,560.01")
        self.assert_fail(self.morning())

    def test_final_working_order(self):
        change(self.view, "Filled", "Working")
        self.assert_fail(self.morning())

    def test_missing_full_cal(self):
        change(self.c / "tools/reconcile.sh", '> "$file"', '> /dev/null')
        self.assert_fail(self.morning())

    def test_lost_cal_rows(self):
        change(self.d / "database", "   exec ['exit'] | time 2\n", "")
        self.assert_fail(self.morning())

    def test_missing_watch(self):
        (self.r / "state.json").unlink()
        self.assert_fail(self.morning())
        self.assertEqual(self.calls.read_text(), "")

    def test_invalid_run(self):
        write(self.r / "state.json", '{"run_seen":"'+RUN+'"}')
        self.assert_fail(self.morning())
        self.assertEqual(self.calls.read_text(), "")

    def test_lock(self):
        with (self.r / ".morning.lock").open("w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.assertEqual(self.morning().returncode, 2)
            self.assertEqual(self.calls.read_text(), "")

    def test_retry_atomic_acceptance(self):
        self.view.write_text("RESULT: UNRESOLVED\n")
        self.assert_fail(self.morning())
        failed, = self.attempts()
        previous = (failed / "morning_summary.txt").read_bytes()
        self.assertEqual(self.morning("poll").returncode, 2)
        for pattern in ("morning_sr_*_final.txt", "morning_tf_*.txt", "morning_reconcile_*.txt", "*_reconcile_CAL_*"):
            self.assertFalse(list(self.r.glob(pattern)))
        inode = self.r.stat().st_ino
        self.view.write_text(VIEW)
        self.assert_pass(self.morning())
        self.assertNotEqual(inode, self.r.stat().st_ino)
        self.assertEqual(len(self.attempts()), 2)
        self.assertEqual(previous, (failed / "morning_summary.txt").read_bytes())
        self.assertFalse((self.r / "morning_failed").exists())
        for pattern in ("morning_sr_*_final.txt", "morning_tf_*.txt", "morning_reconcile_*.txt",
                        "*_reconcile_CAL_*", "morning_summary.txt", "morning_sr_*_final.txt.stopped.txt"):
            match, = self.r.glob(pattern)
            self.assertTrue(match.is_file() and not match.is_symlink())
        self.assertIn(str(self.r / DETAIL), (self.r / "morning_summary.txt").read_text())
        saved = self.calls.read_bytes()
        for args in ([], ["poll"]):
            self.assertEqual(self.morning(*args).returncode, 2)
        self.assertEqual(saved, self.calls.read_bytes())

    def test_failed_exchange_publishes_nothing(self):
        path = self.c / "morning.py"
        if path.exists():
            change(path, "if exchange(-100,", "if exchange(-1000,")
            change(path, "os.fsencode(stage),", "os.fsencode('missing-stage'),")
        self.assert_fail(self.morning())
        for pattern in ("morning_sr_*", "morning_tf_*", "*_reconcile_CAL_*", "morning_done"):
            self.assertFalse(list(self.r.glob(pattern)))

    def test_already_done(self):
        self.assert_pass(self.morning())
        self.assertEqual(self.morning().returncode, 2)

    def test_only_friday_window(self):
        for when in ("2026-12-17T12:00:00", "2026-12-18T08:39:59", "2026-12-18T17:51:00", "2026-12-19T12:00:00"):
            self.clock.write_text(when)
            self.assertEqual(self.morning("poll").returncode, 2, when)
        self.assertNotIn("state", self.calls.read_text())

    def test_late_poll_reserve(self):
        self.clock.write_text("2026-12-18T17:45:00")
        self.assertEqual(self.morning("poll").returncode, 2)
        self.assertEqual(self.calls.read_text().splitlines(), ["guard", "state", "guard"])
        self.assertFalse((self.r / "morning_done").exists())

    def test_guard_overlap_evening_mode(self):
        self.clock.write_text("2026-12-18T07:20:00")
        self.assertEqual(self.morning().returncode, 2)
        self.assertNotIn("inspect", self.calls.read_text())

    def test_guard_whitespace(self):
        self.guard.write_text("echo ' ' >&2\nexit 1\n")
        self.assertEqual(self.morning("poll").returncode, 2)
        self.assertEqual(self.calls.read_text(), "")

    def test_guard_error(self):
        self.guard.write_text("exit 2\n")
        self.assertEqual(self.morning().returncode, 2)
        self.assertEqual(self.calls.read_text(), "")

    def test_each_remote_requires_guard(self):
        for step in ("state", "inspect", "view"):
            self.calls.write_text("")
            self.guard.write_text(f'grep -qx {step} calls && exit 0\nexit 1\n')
            self.assertEqual(self.morning("poll").returncode, 2)
            self.assertEqual(self.calls.read_text().splitlines()[-1], step)
            self.assertFalse((self.r / "morning_done").exists())
        self.guard.write_text("echo guard >> calls\nexit 1\n")
        self.calls.write_text("")
        self.clock.write_text("2026-12-18T08:40:00")
        self.assert_pass(self.morning("poll"))
        self.assertEqual(self.calls.read_text().splitlines(),
                         "guard state guard inspect guard state guard view guard reconcile".split())


class Chain(Local):
    def setUp(self):
        super().setUp()
        self.chain_setup()

    def chain(self):
        return self.invoke("chain_b8.sh", self.r)

    def failure(self):
        p = self.chain()
        self.assertNotEqual(p.returncode, 0, p.stderr)
        self.assertTrue(list(self.find.glob("FINDING_cal_b8_*")))
        self.assertEqual(self.calls.read_text(), "")

    def test_pack_and_immutable_draft(self):
        original = self.draft.read_bytes()
        p = self.chain()
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(self.draft.read_bytes(), original)
        self.assertFalse(self.draft.with_name("R149_cal_evidence.final.md").exists())
        self.assertEqual((self.pack / "ref/FastEval50K_v44.cs").read_text(), "v44")
        self.assertFalse((self.pack / "ref/cal_fe/run_20261217").exists())
        receipt, = (self.pack / "run").glob("FINDING_cal_*_END")
        self.assertEqual(receipt.read_bytes(), self.end.read_bytes())
        for src in self.h.glob("1217_cal_*.txt"):
            self.assertEqual((self.pack / "run" / src.name).read_bytes(), src.read_bytes())
        prompt = self.pack / "R149_cal_evidence.final.md"
        self.assertIn(str(prompt), self.calls.read_text())
        self.assertNotIn("old-runner", self.calls.read_text())
        for word in ("2026-12-17", "2026-12-18", RUN, receipt.name, "_reconcile_CAL_", "_reconcile_FLAT_",
                     "basename", "FastEval50K_v44.cs", "eight historical orders"):
            self.assertIn(word, prompt.read_text())
        self.assertNotIn("v43", prompt.read_text())

    def test_wrong_end_date(self):
        change(self.end, "2026-12-17", "2026-12-16")
        self.failure()

    def test_duplicate_end(self):
        write(self.find / self.end.name, self.end.read_text())
        self.failure()

    def test_no_setup_receipt(self):
        (self.h / "1217_cal_configure.txt").unlink()
        self.failure()

    def test_no_inspection_receipt(self):
        (self.h / "1217_cal_inspect_on.txt").unlink()
        self.failure()

    def test_missing_reference(self):
        (self.w / "reports/R139_calfe.md").unlink()
        self.failure()

    def test_copy_failure(self):
        # Force the same single copy to fail in either implementation.
        path = self.c / "pack_b8.py"
        if path.exists():
            change(path, "    shutil.copy2(src, dest)",
                   '    if src.name == "CHANGES.md": raise OSError("synthetic copy failure")\n'
                   '    shutil.copy2(src, dest)')
        write(self.d / "bin/cp", '#!/bin/bash\n[[ "$*" != *CHANGES.md* ]] || exit 7\nexec /usr/bin/cp "$@"\n', True)
        self.failure()

    def test_missing_database_detail(self):
        (self.r / DETAIL).unlink()
        self.failure()

    def test_existing_pack(self):
        self.pack.mkdir()
        self.failure()

    def test_bad_pin(self):
        self.pin.write_text("V44=" + "f"*64 + "\n")
        self.failure()

    def test_empty_prompt(self):
        self.draft.write_text("")
        self.failure()

    def test_runner_failure(self):
        self.runner.write_text("exit 4\n")
        self.failure()

    def test_runner_no_report(self):
        self.runner.write_text("exit 0\n")
        self.failure()

    def test_failure_signal(self):
        (self.r / "morning_summary.txt").unlink()
        (self.r / "morning_done").unlink()
        write(self.r / "morning_failed", "RESULT: OWNER DECIDES\n")
        self.no_wait()

    def test_wait_timeout(self):
        (self.r / "morning_summary.txt").unlink()
        (self.r / "morning_done").unlink()
        path = self.c / "chain_b8.sh"
        path.write_text(path.read_text().replace("SECONDS >= 90000", "SECONDS >= 0"))
        self.no_wait()

    def test_full_supervised_handoff(self):
        # Start the chain fixture over with actual B6 and B7 controller output.
        for pattern in ("morning_*", "cal_b6_*", "*_reconcile_CAL_*"):
            for path in self.r.glob(pattern):
                path.unlink()
        case = sample.SessionTest()
        self.addCleanup(case.doCleanups)
        case.setUp()
        case.evidence.mkdir()
        # An earlier all-numeric run prefix is masked in the session runs receipt.
        first = sample.STATE[sample.STATE.index("log: "):].replace(RUN, "12345678" + "b"*24)
        state = sample.STATE.replace("log.count=2", "log.count=4").replace("log.sent=2\n", "log.sent=4\n" + first)
        case.stub("state", state)
        shutil.copy(self.r / "state.json", case.evidence)
        steps = ["before", "state", "disable", "inspect", "state", "after"]
        case.invoke("off", [s for step in steps for s in ("guard", step)], True, "cal_b6")
        for path in case.evidence.glob("cal_b6_*"):
            shutil.copy(path, self.r)
        self.assert_pass(self.morning())
        result = self.chain()
        self.assertEqual(result.returncode, 0, result.stderr)
        shutil.copy(self.r / "morning_summary.txt", case.evidence)
        shutil.copy(self.report, case.root / "report.md")
        case.invoke("remove", [s for step in sample.REMOVE for s in ("guard", step)], True, "cal_m4")

    def no_wait(self):
        # Stop the old infinite waiter on the very first sleep.
        write(self.d / "bin/sleep", '#!/bin/bash\necho sleep >> ../calls\nkill -TERM "$PPID"\n', True)
        self.failure()


class Instructions(unittest.TestCase):
    def setUp(self):
        self.book = (KIT / "cal_fe/RUNBOOK_cal_fe.md").read_text()

    def test_b0_and_deadline(self):
        self.assertIn('python3 -IB "$C/check_env.py" "$R/cal.env"', self.book)
        self.assertIn("18:21:30", self.book)

    def test_actual_end_in_plan_and_runbook(self):
        for text in (self.book, (KIT / "PLAN_1217_thursday.md").read_text()
                     if (KIT / "PLAN_1217_thursday.md").exists() else ""):
            self.assertIn("<date> <time> CT calibration watch: NORMAL:", text)
            self.assertNotIn("body starts", text)

    def test_fee_stop(self):
        for word in ("nonzero execution", "install_1215/12_reconcile.txt:4,36-37", "stopped review", "Do not retry"):
            self.assertIn(word, self.book)

    def test_retry_and_guard(self):
        self.assertIn("supervised chain restart", self.book)
        self.assertIn("Never repeat B6", self.book)
        self.assertNotIn("2026-12-18 *:00/10:00", self.book)
        self.assertIn("08:40-17:50", self.book)


if __name__ == "__main__":
    unittest.main()
