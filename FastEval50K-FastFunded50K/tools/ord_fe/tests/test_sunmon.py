"""Same offline regressions for SUNMON_KIT=prev and the working tree."""
import json
import os
from pathlib import Path
import subprocess
import time
import sys
import shutil
import tempfile
import unittest
from unittest.mock import patch
import fixture
import sunday_fixture as sun
import test_ord as ordinary

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "impl_recrec"), str(ROOT / "session_off/tests")]
import test_verify_record_recovery as recovery
import test_session as session

KIT = Path(os.environ.get("SUNMON_KIT", Path(__file__).resolve().parents[2])).resolve()
ORD = KIT / "ord_fe"
BOOK = (ORD / "RUNBOOK_ord_fe.md").read_text()
WEEK = ordinary.WEEK.split("\n", 1)[1] + "2026-12-25 closed\n"


class OrdinaryChanges(unittest.TestCase):
    def setUp(self):
        self.t = t = ordinary.Ordinary()
        self.addCleanup(t.doCleanups)
        with patch.object(ordinary, "ROOT", ORD):
            t.setUp()
        self.p, self.r = t.root, t.r
        self.call = t.call

    def setup_row(self):
        with patch.object(fixture, "FIRST", sun.DAY), patch.object(fixture, "START", sun.START):
            self.f = fixture.Fixture(self.p)
        self.addCleanup(self.f.conn.close)
        self.f.save(sun.START)
        self.call("bash", "row_setup.sh", "run", "50565.08", "1", "1.88", "0.94", "2")
        (self.p / "week").write_text(WEEK)
        sun.transition(self.r, self.f)

    def schedule(self, code=0):
        self.call("bash", "schedule.sh", "run", "week", code=code)

    def enable(self, code=0):
        self.call("bash", "enable_row.sh", "run", fixture.MVID, code=code)

    def begin(self):
        self.setup_row()
        self.schedule()
        self.enable()

    def test_v45_first_ordinary_stop_after_recovery(self):
        self.begin()
        self.f.burst("stop")
        self.t.f = self.f
        self.assertAlmostEqual(self.f.cash, 50520.32)
        self.assertTrue(self.t.check(day=sun.DAY)["reconciled"])

    def test_v45_schedule_receipts(self):
        self.setup_row()
        flat = self.r / "transition"
        for pattern, old, new in (
                ("sunday_sr.txt", "run="+sun.R3, "run="+sun.R1),
                ("1218_flat_configure.txt", "'DrillTimes': ''", "'DrillTimes': '18:30'"),
                ("1218_sr_a4_*", "2026-12-18 profit -22.38", "2026-12-18 profit -22.50"),
                ("1218_sr_a4_*", "rec.modelProfit=-22.38", "rec.modelProfit=-22.50"),
                ("1218_sr_a8_*", "manualHold=True", "manualHold=False"),
                ("1218_a10_*", "gate kept: True", "gate kept: False"),
                ("1218_sr_a11_*", sun.BANNER, sun.OLD),
                ("1218_sr_a12_*", "hb2.run="+sun.R2, "hb2.run="+sun.R1),
                ("1218_a12b_*", "new orders 0", "new orders 1"),
                ("1218_a13_*", "271 -> 270", "271 -> 271"),
                ("post_sr.txt", "hb2.held=False", "hb2.held=True"),
                ("post_tf.txt", "27455", "27456"),
                ("post_rows.txt", "rows 270", "rows 271")):
            with self.subTest(pattern=pattern, field=old):
                path, = flat.glob(pattern)
                original = path.read_text()
                self.assertIn(old, original)
                path.write_text(original.replace(old, new))
                self.schedule(2)
                self.assertFalse((self.p/"units").exists())
                path.write_text(original)
        self.schedule()

    def test_v45_no_missing_or_extra_run(self):
        self.setup_row()
        path, = (self.r/"transition").glob("1218_sr_a11_*")
        contents = path.read_text()
        path.unlink()
        self.schedule(2)
        sun.put(path, contents)
        sun.put(path.with_name("1218_sr_a11_171500.txt"), contents)
        self.schedule(2)

    def test_v45_post_schedule_changes(self):
        self.setup_row()
        self.schedule()
        for path, old, new in (
                (self.r/"manual_ids.json", "{}", '{"789101":"789101_1"}'),
                (self.r/"transition/post_sr.txt", "hb2.run="+sun.R2, "hb2.run="+sun.R1),
                (self.r/"first_signal.txt", "17:59", "17:45"),
                (self.p/"install_fe/target.env", "v45", "v44"),
                (self.p/"install_fe/10_loaded_mvid.txt", fixture.MVID, "a"+fixture.MVID[1:]),
                (self.p/"install_fe/10_seed_output_verified.txt", "v45", "v44"),
                (self.p/"install_fe/pins.env", "V45=", "V45=0")):
            original = path.read_text()
            self.assertIn(old, original)
            path.write_text(original.replace(old, new))
            self.enable(2)
            self.assertFalse((self.r/"attempt.json").exists())
            path.write_text(original)
        self.call("bash", "enable_row.sh", "run", "a"+fixture.MVID[1:], code=2)
        self.assertEqual(len(self.t.calls()), 2)

    def test_v45_early_late_and_guard_slip(self):
        self.setup_row()
        self.schedule()
        for at in ("17:02:00", "17:29:59", "17:40:00", "17:59:00", "23:00:00"):
            (self.p/"time").write_text("2026-12-20T"+at)
            self.enable(2)
        (self.p/"time").write_text("2026-12-20T17:39:59")
        (self.p/"guard.sh").write_text("printf 2026-12-20T17:40:01 > time\nexit 1\n")
        self.enable(2)
        self.assertFalse((self.r/"attempt.json").exists())
        self.assertEqual(len(self.t.calls()), 2)

    def test_v45_limits_and_one_attempt(self):
        self.setup_row()
        self.schedule()
        script = self.p/"job.sh"
        script.write_text('echo "$2" >> limits\n' + script.read_text())
        (self.p/"case").write_text("notice")
        self.enable()
        limits = list(map(int, (self.p/"limits").read_text().splitlines()))
        self.assertEqual(len(limits), 4)
        self.assertLess(sum(limits) + 4*(115+10) + 10 + 180, 19*60)
        self.enable(2)
        self.assertEqual(self.t.calls().count("fp_3_enable.py"), 1)

    def test_v45_late_start_no_pin_or_retry(self):
        self.setup_row()
        self.schedule()
        script = self.p/"job.sh"
        script.write_text(script.read_text().replace("exec ", "") +
                          'if [[ $1 == *demo_reconcile2.py ]]; then printf 2026-12-20T17:57:00 >time; fi\n')
        self.enable(2)
        self.enable(2)
        self.assertFalse((self.r/"pin.json").exists())
        self.assertEqual(self.t.calls().count("fp_3_enable.py"), 1)

    def test_v45_pin_binds_startup_and_install(self):
        self.begin()
        sr = self.r/"startup.state"
        sun.receipt(sr, self.f.log, fixture.RID, "17:39")
        for path, old, new in (
                (sr, "yardstick 555.63", "yardstick 555.61"),
                (sr, "v45,", "v44,"),
                (sr, "rec.dayPnl=0", "rec.dayPnl=1"),
                (self.r/"attempt.json", "17:38", "17:37"),
                (self.r/"settings.json", '"0.94"', '"0.95"'),
                (self.r/"evidence.json", '"complete": true', '"complete": false'),
                (self.r/"pin.json", '"floor": -2000', '"floor": -1999'),
                (self.p/"install_fe/10_eval_base_output_verified.txt", "v45,", "v44,")):
            original = path.read_text()
            self.assertIn(old, original)
            path.write_text(original.replace(old, new))
            self.call("python3", "-IB", "startup_pin.py", self.r, fixture.MVID, code=1)
            path.write_text(original)
        sun.receipt(sr, self.f.log + [self.f.log[-5]], fixture.RID, "17:39")
        self.call("python3", "-IB", "startup_pin.py", self.r, fixture.MVID, code=1)

    def test_v45_monday_fallback(self):
        self.setup_row()
        self.r = self.r.rename(self.p/"run_20261221_one")
        directory = self.r/"transition"
        for key in ("tf", "rows", "sr"):
            data = (directory/f"post_{key}.txt").read_text()
            sun.put(directory/f"monday_{key}.txt", data.replace("2026-12-20T23:25", "2026-12-21T21:25"))
        sun.put(self.r/"first_signal.txt", (self.r/"first_signal.txt").read_text().replace("12-20", "12-21"))
        (self.p/"week").write_text(WEEK.split("2026-12-21 16:00\n")[1]+"2026-12-26 closed\n2026-12-27 closed\n2026-12-28 16:00\n")
        (self.p/"time").write_text("2026-12-21T16:40")
        self.call("bash", "schedule.sh", self.r, "week")
        logs = self.f.log
        current = [l.replace("2026-12-20 17:38", "2026-12-21 17:03").replace("session 2026-12-21,", "session 2026-12-22,")
                   for l in logs[-7:]]
        current.insert(4, "2026-12-21 17:03:00.000 prior confirmed close 2026-12-21 profit -22.38")
        logs[-7:] = current
        self.f.day = "2026-12-22"
        self.f.save("2026-12-21T17:03")
        self.call("bash", "enable_row.sh", self.r, fixture.MVID)
        self.shutdown(self.f.day)

    def test_m2_saved_startup_matches_once(self):
        self.begin()
        source = self.p / "startup_pin.py"
        self.assertTrue(source.is_file())
        sr = self.r / "startup.state"
        sun.receipt(sr, self.f.log, fixture.RID, "17:39")
        self.assertEqual(self.call("python3", "-IB", source, self.r, fixture.MVID), fixture.RID)
        self.call("python3", "-IB", source, self.r, "b"+fixture.MVID[1:], code=1)
        sr.write_text(sr.read_text().replace(fixture.RID, fixture.RID[:8]+"d"*24))
        self.call("python3", "-IB", source, self.r, fixture.MVID, code=1)

    def test_m4_final_ord_to_shutdown(self):
        self.begin()
        self.shutdown(sun.DAY)

    def shutdown(self, day):
        for at in ("08:31", "08:35", "11:20", "14:35"):
            self.f.save(day + "T" + at)
            self.assertIn("ORD OK", self.call("python3", "-IB", "controller.py", "poll", self.r))
        self.call("python3", "-IB", "monitor.py", self.r, "midday")
        desktop = session.SessionTest()
        self.addCleanup(desktop.doCleanups)
        with patch.object(session, "KIT", KIT / "session_off"):
            desktop.setUp()
        rows = json.loads((self.p / "view.json").read_text())["rows"]
        text = ""
        for tab in ("Orders", "Positions", "Executions", "Accounts"):
            n = len(rows[tab])
            text += f"{tab}: grid rows {n}, other accounts 0, DEMO rows {n}\n"
            for row in rows[tab]:
                row.pop("Account display name", None)
                text += "    " + repr(row).replace(fixture.NAME, "DEMO") + "\n"
        text += "SUMMARY: DEMO orders 12, non-terminal 0 | DEMO positions 0 | DEMO executions 7 | cash 50542.70\nRESULT: COMPLETE\n[exit 0]\n"
        desktop.stub("before", text)
        desktop.stub("after", text)
        def operation(mode, tag="ord_one"):
            return subprocess.run(["bash", f"session_off/session_{mode}_fe.sh", self.r, tag, fixture.RID],
                                  cwd=desktop.root, env=dict(os.environ, TMPDIR=str(desktop.root)), timeout=20,
                                  capture_output=True, text=True)
        for mode in ("off", "remove"):
            result = operation(mode)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            history = (self.r / f"ord_one_{mode}_history.json").read_text()
            self.assertIn("747786120007_1", history)
            self.assertNotIn(fixture.NAME, history)
        (desktop.root / "calls").write_text("")
        desktop.stub("before", text.replace("27455", "27456"))
        self.assertNotEqual(operation("off", "ord_one_r2").returncode, 0)
        self.assertNotIn("disable", (desktop.root / "calls").read_text())

    def test_s2_positive_execution_fee_stop(self):
        (self.p / "time").write_text(sun.START)
        (self.p / "case").write_text("ok")
        result = self.call("bash", "row_setup.sh", "run", "50565.08", "1", "1.88", "-1", "2", code=2)
        self.assertIn("cash-only", result)
        self.assertFalse((self.p / "calls").exists())
        self.assertFalse(self.r.exists())

    def test_s4_no_plan(self):
        self.setup_row()
        (self.r / "expected_replacement.json").unlink()
        self.schedule(2)
        self.assertFalse((self.p / "units").exists())

    def test_s4_changed_accepted_plan(self):
        self.setup_row()
        self.schedule()
        path = self.r / "expected_replacement.json"
        path.write_text(path.read_text().replace('"liveStatus": "trading"', '"liveStatus": "FAILED"'))
        self.enable(2)
        self.assertEqual(len(self.t.calls()), 2)

    def test_s5_missing_manual_at_schedule(self):
        self.setup_row()
        (self.r / "manual_ids.json").unlink()
        self.schedule(2)
        self.assertFalse((self.p / "units").exists())

    def test_s5_invalid_manual_at_schedule(self):
        self.setup_row()
        (self.r / "manual_ids.json").write_text("[]")
        self.schedule(2)

    def test_s5_missing_manual_at_final(self):
        self.begin()
        (self.r / "manual_ids.json").unlink()
        self.fail_final()
        self.assertEqual(self.t.calls().count("demo_reconcile2.py"), 1)

    def fail_final(self):
        self.f.save(sun.DAY + "T14:35")
        self.assertIn("ORD ATTENTION midday", self.t.poll())
        self.assertEqual(self.t.poll(), "")
        path = self.r / (sun.DAY + "_midday/evidence.json")
        if path.exists():
            self.assertFalse(json.loads(path.read_text())["reconciled"])

    def test_s5_archive_write_failure(self):
        self.begin()
        # Inject only a local archive failure. Keep all account checks intact.
        path = self.p / "controller.py"
        path.write_text(path.read_text().replace("def write(path, data):",
            'def write(path, data):\n    if path.name == "history.before.json": raise OSError()'))
        self.fail_final()

    def test_s7_python_guard_diagnostic(self):
        (self.p / "time").write_text(sun.START)
        (self.p / "case").write_text("ok")
        (self.p / "guard.sh").write_text('echo failure >&2\nexit 1\n')
        (self.p / "box.sh").write_text("touch dispatched\nexit 1\n")
        self.call("bash", "row_setup.sh", "run", "50565.08", "1", "1", "0.45", "2", code=2)
        self.assertFalse((self.p / "dispatched").exists())

    def test_s7_shell_guard_raw_bytes(self):
        (self.p / "job.sh").write_text("touch dispatched\n")
        for data in ("echo", "echo failure >&2", "printf '\\0'", "printf ' '"):
            (self.p / "guard.sh").write_text(data + "\nexit 1\n")
            self.call("bash", "box.sh", "demo_reconcile2.py", code=8)
            self.assertFalse((self.p / "dispatched").exists())

    def test_m1_budgets_and_monitor(self):
        self.begin()
        path = self.p / "job.sh"
        path.write_text('echo "$2" >> limits\n' + path.read_text())
        for slot, at, available in (("morning", "08:33:55", 245), ("night", "08:37:55", 425)):
            self.f.save(sun.DAY + "T" + at)
            self.assertIn("ORD OK " + slot, self.t.poll())
            self.assertLess(int((self.p / "limits").read_text().splitlines()[-1]) + 115, available)
        self.call("python3", "-IB", "monitor.py", "run", "night")
        self.f.save(sun.DAY + "T11:20")
        self.t.poll()
        self.f.save(sun.DAY + "T14:35")
        self.assertIn("ORD OK midday", self.t.poll())
        self.call("python3", "-IB", "monitor.py", "run", "midday")
        (self.r / (sun.DAY + "_midday/history.before.json")).write_text("{}")
        self.call("python3", "-IB", "monitor.py", "run", "midday", code=2)

    def test_m1_guard_crosses_admission_deadline(self):
        self.begin()
        self.f.save(sun.DAY + "T08:33:59")
        (self.p / "guard.sh").write_text(f'echo {sun.DAY}T08:34:00 | tr -d "\\n" >time\nexit 1\n')
        count = len(self.t.calls())
        self.assertIn("ORD ATTENTION morning", self.t.poll())
        self.assertEqual(len(self.t.calls()), count)
        self.assertEqual(self.t.poll(), "")

    def test_m1_monitor_waits_for_final_publication(self):
        self.begin()
        for at in ("08:31", "08:35", "11:20", "14:35"):
            self.f.save(sun.DAY + "T" + at)
            self.t.poll()
        sent = self.r / (sun.DAY + "_midday/sent")
        saved = sent.read_text()
        sent.unlink()
        (self.p / "time").write_text(sun.DAY + "T14:40:00")
        count = len(self.t.calls())
        with subprocess.Popen(["python3", "-IB", "monitor.py", "run", "midday"], cwd=self.p,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as watcher:
            try:
                time.sleep(.5)
                self.assertIsNone(watcher.poll())
                sent.write_text(saved)
                output, _ = watcher.communicate(timeout=5)
                self.assertEqual(watcher.returncode, 0)
                self.assertEqual(output.splitlines()[-1], "ORD OK midday")
            finally:
                if watcher.poll() is None:
                    watcher.kill()
        self.assertEqual(len(self.t.calls()), count)

    def test_s5_partial_summary_without_archive(self):
        self.begin()
        self.f.save(sun.DAY + "T14:35")
        folder = self.r / (sun.DAY + "_midday")
        folder.mkdir()
        (folder / "summary.txt").write_text("ORD OK midday\n")
        self.assertIn("ORD ATTENTION midday", self.t.poll())
        self.assertEqual(self.t.calls().count("demo_reconcile2.py"), 1)

    def test_m1_late_completion(self):
        self.begin()
        self.f.save(sun.DAY + "T08:31")
        path = self.p / "job.sh"
        path.write_text(path.read_text().replace("exec ", "") + f"printf {sun.DAY}T08:38:00 > time\n")
        self.assertIn("ORD ATTENTION morning", self.t.poll())
        self.assertEqual(self.t.calls().count("demo_reconcile2.py"), 2)
        self.assertEqual(self.t.poll(), "")


def startup_change(case):
    def check(self):
        self.setup_row()
        self.schedule()
        f = self.f
        if case == "predecessor":
            f.log = [l.replace("c"*32, "c"*8 + "d"*24) for l in f.log]
        elif case == "flat_missing":
            del f.log[-15:-7]
        elif case == "flat_extra":
            f.log[-7:-7] = [l.replace(sun.R2, "b"*32) for l in f.log[-15:-7]]
        elif case == "flat_order":
            f.log.insert(-8, f.log[-8][:24]+"order unexpected")
        elif case == "flat_cash":
            f.log.insert(-8, f.log[-8][:24]+"USD CashValue #1 50541 UTC 2026-12-20T23:15:00.0000000Z")
        elif case == "r2_stop":
            f.log[-8] = f.log[-8].replace("validated=True", "validated=False")
        elif case == "no_roll":
            f.log = [l for l in f.log if "prior confirmed close" not in l]
        elif case == "second_roll":
            f.log.insert(-3, f.log[-3][:24]+"prior confirmed close 2026-12-18 profit -22.38")
        elif case == "wrong_build":
            f.log[-5] = f.log[-5].replace("v45,", "v44,")
        elif case == "wrong_module":
            f.log[-5] = f.log[-5].replace(fixture.MVID, "b"+fixture.MVID[1:])
        elif case == "repeated":
            f.log.append(f.log[-5])
        elif case == "activity":
            f.log.append(f.log[-1][:24]+"exit wanted: end of the slot")
        elif case == "current_order":
            f.order("789104", "Extra", 2, 0, 1, 0, fixture.datetime.fromisoformat("2026-12-20T17:10"), limit=25000)
        elif case == "inventory":
            f.order("789104", "Extra", 2, 0, 1, 0, fixture.datetime.fromisoformat("2026-12-17T08:00"), limit=25000)
        elif case == "same_count_wrong_id":
            f.orders[-2][0] = f.fills[-1][8] = "789199"
            f.fills[-1][9] = "789199_1"
        elif case == "historical_order":
            f.orders[-1][8] += 1
        elif case == "historical_fill":
            f.fills[-1][0] += 10
        elif case == "cash":
            f.model += 1
            f.cash += 1
            f.log = [l.replace("50542.70, model -22.38", "50543.70, model -21.38").replace("room 1977.62", "room 1978.62") for l in f.log]
        elif case == "floor":
            f.floor += 1
            f.log = [l.replace("floor -2000.00, room 1977.62", "floor -1999.00, room 1976.62") for l in f.log]
        elif case == "day_pnl":
            f.pnl = .004
        elif case == "model":
            f.model += .004
        f.save(sun.START)
        if case == "confirmed":
            rec, = f.folder.glob("FastEval50K/*.txt")
            rec.write_text(rec.read_text().replace(f"confirmedProfit={f.cash-fixture.BASE_CASH}", "confirmedProfit=-22.384"))
        self.enable(2)
        self.assertFalse((self.r / "pin.json").exists())
        self.assertTrue(json.loads((self.r / "evidence.json").read_text())["issues"])
    return check


for case in ("flat_missing", "flat_extra", "flat_order", "flat_cash", "r2_stop", "no_roll", "second_roll",
             "wrong_build", "wrong_module", "repeated", "activity", "current_order", "predecessor", "inventory", "same_count_wrong_id", "historical_order", "historical_fill",
             "cash", "floor", "day_pnl", "model", "confirmed"):
    setattr(OrdinaryChanges, "test_s4_" + case, startup_change(case))


class Diagnostics(unittest.TestCase):
    def diagnostic(self, ids, want, code, problem=False):
        lines = []
        for rid in ids:
            lines.append(f"log: 2026-12-20 17:02:00.000 startup DEMO MNQ 03-27, run={rid}, stateOk=True, orders and prices connected=True, flat=True, recovery required=False ")
            if problem and rid != want:
                lines.append("log: 2026-12-20 17:02:00.100 order or price connection unavailable")
        with tempfile.NamedTemporaryFile(mode="w") as f:
            f.write(f"nowUtc=2026-12-20T23:02:00Z\nlog.count={len(lines)}\n" + "\n".join(lines) + "\n")
            f.flush()
            r = subprocess.run(["python3", "-IB", KIT / "cal_fe/diag_conn.py", f.name, want],
                               capture_output=True, text=True)
        self.assertEqual(r.returncode, code, r.stdout)
        self.assertNotIn("a"*32, r.stdout)

    def test_s6_wrong_suffix(self):
        self.diagnostic(["a"*32], "a"*8 + "b"*24, 2)

    def test_s6_prefix_not_selector(self):
        self.diagnostic(["a"*32], "a"*8, 2)

    def test_s6_duplicate_startup(self):
        self.diagnostic(["a"*32]*2, "a"*32, 2)

    def test_s6_isolated_connection_history(self):
        self.diagnostic(["a"*8 + "b"*24, "a"*32], "a"*32, 0, True)


class Runbook(unittest.TestCase):
    def test_s1_reverify_with_real_verifier(self):
        self.assertIn("## Sunday re-verification", BOOK)
        script = BOOK.split("## Sunday re-verification")[1].split("```bash\n")[1].split("```")[0]
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            for name in ("cal_fe", "drills", "ord_fe"):
                (base / name).mkdir()
            for name in ("impl_recrec", "rehearsal_fe"):
                (base / name).symlink_to(ROOT / name)
            fx = recovery.build_synthetic_case(base / "cal_fe")
            receipt = base / "impl_recswap/recswap/receipt-good"
            receipt.mkdir(parents=True)
            for name in ("m4_rows", "pre_sr", "post_sr", "post_tf", "post_rows"):
                (receipt / (name+".txt")).write_text("old")
            plan = receipt / "expected_replacement.json"
            rc, _, _ = recovery.run_cli("plan", "--cal-run", str(fx["cal_run"]), "--b8-report", str(fx["b8"]),
                                         "--out-json", str(plan))
            self.assertEqual(rc, 0)
            (base / "drills/box_ps.sh").write_text(f'cat "{fx["post_sr"]}"\n')
            shutil.copy(fx["post_tf"], base / "tabs_full.py")
            shutil.copy(fx["post_rows"], base / "fp_5_remove_old_check.py")
            (base / "ord_fe/box.sh").write_text('cat "${1##*/}"\n')
            script = script.replace("/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot", temp)
            self.assertNotIn("/mnt/data", script)
            def verify():
                return subprocess.run(["bash", "-c", script], cwd=base, capture_output=True, text=True,
                                      env=dict(os.environ, SWAP_RECEIPT=receipt.name), timeout=6)
            result = verify()
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), "VERDICT RECORD_RECOVERY: PASS")
            fresh, = (base / "ord_fe").glob("sunday-verify-*")
            self.assertEqual(fresh.stat().st_mode & 0o077, 0)
            self.assertEqual((receipt / "post_rows.txt").read_text(), "old")
            (base / "fp_5_remove_old_check.py").write_text("DEMO FastEval50K rows: 0 | rows 270\nenabled accounts: []\n[exit 0]\n")
            self.assertNotEqual(verify().returncode, 0)

    def test_s1_fresh_inputs(self):
        section = BOOK.split("## One-micro start")[0]
        for word in ("VERDICT RECORD_RECOVERY: PASS", "impl_recswap/recswap/receipt-", "expected_replacement.json",
                     "mktemp -d", "state_read.ps1", "tabs_full.py", "fp_5_remove_old_check.py",
                     "impl_recrec/verify_record_recovery.py", '--expected "$EXPECTED"', '--post-sr "$POST_SR"',
                     '--post-tf "$POST_TF"', '--post-rows "$POST_ROWS"'):
            self.assertIn(word, section)
        self.assertNotIn("check_rows.sh", section)

    def test_m2_fresh_shell(self):
        block = BOOK.split("## Monday 21 Dec shutdown")[1].split("1. Wait")[0]
        for word in ('ONE="$B/ord_fe/run_20261220_one"', "10_loaded_mvid.txt", "ats-ord-c0be648cacc1.timer",
                     'is-active', "startup.state", "startup_pin.py", 'PREV_RUN=$('):
            self.assertIn(word, block)
        self.assertNotIn("state_read.ps1", block)

    def test_m3_handoff(self):
        section = BOOK.split("## Monday 21 Dec shutdown")[1].split("## Change from 1")[0]
        self.assertNotIn("$D1", section)
        self.assertNotIn("check_rows.sh", section)
        self.assertIn('ord_one "$PREV_RUN"', section)
        self.assertIn("D1-0", section)

    def test_m1_supervision(self):
        for word in ("08:34", "08:38", "14:40", 'monitor.py" "$ONE" night', 'monitor.py" "$ONE" midday'):
            self.assertIn(word, BOOK)


if __name__ == "__main__":
    unittest.main(verbosity=2)
