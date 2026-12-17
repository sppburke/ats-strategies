"""Offline only. Run both entry points with stubbed transport, time, guard and mask."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
KIT = Path(os.environ.get("THU_KIT", HERE.parents[1])).resolve() / "session_off"
REFERENCE = HERE.parents[1] / "rehearsal_fe"
# This isolated implementation folder has a read-only sibling production slots.py.
SLOTS = HERE.parents[1] / "ord_fe/slots.py"
if not SLOTS.exists():
    SLOTS = HERE.parents[2] / "ord_fe/slots.py"
WRAPPER = Path("/mnt/data/orderflox-research/box/a7/job.sh")
NUMBER = "876543210"
NAME = "DEMO" + NUMBER
TAG = "test_row"
SUMMARY = "SUMMARY: DEMO orders 1, non-terminal 0 | DEMO positions 0 | DEMO executions 1 | cash 50560.00"
VIEW = """Orders: grid rows 2, other accounts 1, DEMO rows 1
    {'ID': '1234567', 'State': 'Filled'}
Positions: grid rows 0, other accounts 0, DEMO rows 0
Executions: grid rows 1, other accounts 0, DEMO rows 1
    {'ID': '1234567_1', 'Order ID': '1234567'}
Accounts: grid rows 2, other accounts 1, DEMO rows 1
    {'Display name': 'DEMO', 'Connection': 'Simulation', 'Cash value': '$50,560.00'}
""" + SUMMARY + "\nRESULT: COMPLETE\n\n[exit 0]\n"
INSPECTION = "INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off"
INSPECT = INSPECTION + "\n[exit 0]\n"
DISABLE = "DEMO off\nDEMO final observed state: False\nenabled accounts: []\n[exit 0]\n"
CONFIRM = INSPECTION + "\nROW OFF: " + TAG + "\n"
REMOVED = """other DEMO rows: [('VORB Open', 'MNQ MAR27', False)]
RESULT: old DEMO FastEval50K row removed; rows 271 -> 270; every other row unchanged and off

[exit 0]
"""
CHECK = """DEMO FastEval50K rows: 0 | rows 270
DEMO inventory: [(1, 'VORB Open', 'MNQ MAR27', False)]
enabled accounts: []

[exit 0]
"""
RUN = "a" * 32
HB = f"""hb1.dispatchUtc=2026-12-18T00:49:59.1234567Z
hb1.lastCompletedAuditUtc=2026-12-18T00:49:59.2234567Z
hb1.completed=True
hb1.held=False
hb1.run={RUN}
hb1.manualHold=False
hb1.stateOk=True
hb1.validated=True
hb1.recoveryRequired=False
"""
SAMPLES = "nowUtc=2026-12-18T00:50:02Z\n" + HB + HB.replace("hb1.", "hb2.") + "nowUtc2=2026-12-18T00:50:09Z\n"
STATE = SAMPLES + f"""log.count=2
log.terminated=True
log.sha256={'b' * 64}
log.since=
log.sent=2
log: 2026-12-17 18:10:00.000 watchdog started, heartbeat C:\\demo\\{NAME}.txt.heartbeat, run={RUN}
log: 2026-12-17 18:50:00.000 watchdog stopped, recovery required=False , stateOk=True, validated=True, run={RUN}
"""
OFF = ["before", "state", "disable", "inspect", "state", "after"]
REMOVE = ["inspect", "state", "before", "remove", "check"]

# No desktop code is copied. The transport stub identifies the script by its
# content, so it can record and test the basename independently of the step.
SCRIPTS = {"tabs_full.py": "before", "fp_4_disable.py": "disable", "fp_3_inspect_off.py": "inspect",
           "fp_5_remove_old_remove.py": "remove", "fp_5_remove_old_check.py": "check"}
EMIT = r"""
echo "$step" >> calls
printf 'diagnostic %s %s\r\n' "$private" private-token >&2
sed "s/DEMO /$private /g" "$step.out"
exit "$(cat "$step.rc")"
"""
PUT = r"""
src=$1
step=$(sed -n '2s/^# //p' "$src")
if [[ $step == before ]] && grep -qx before calls; then step=after; fi
printf '%s %s %s %s\n' "$step" "$(stat -c %a "$src")" "$(stat -c %a "$(dirname "$src")")" "$src" >> jobs
printf '%s\n' "$step" > submitted
basename "$src" > submitted_name
printf '%s\n' "$(head -1 "$src")" > header
"""
TRANSPORT = r"""
if [[ $A7_TIMEOUT == 90 ]]; then
    [[ $(cat "$1") == "# synthetic full read ''" && $(stat -c %a "$1") == 600 ]] || exit 93
    echo "state $1" >> readers
    step=state
else
step=$(cat submitted)
case "$step" in
    inspect|disable) seconds=570 ;;
    before|after|remove|check) seconds=300 ;;
    *) exit 90 ;;
esac
[[ $(cat header) == "# timeout=$seconds" && $A7_TIMEOUT == $((seconds + 60)) ]] || exit 91
cp "$1" "wait_$(cat submitted_name)"
fi
"""
GUARD = r"""
echo guard >> calls
if [[ -f block_after ]] && grep -qx "$(cat block_after)" calls; then echo 0 > guard.rc; fi
cat guard.out
if [[ -f guard.err ]]; then cat guard.err >&2; fi
exit "$(cat guard.rc)"
"""


class SessionTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=HERE)
        self.addCleanup(tmp.cleanup)
        self.root = p = Path(tmp.name)
        self.evidence = p / "private receipts"
        kit = p / "session_off"
        h = p / "rehearsal_fe"
        h.mkdir()
        kit.mkdir()
        if (KIT / "history.py").is_file():
            shutil.copy(KIT / "history.py", kit)
        for script in KIT.glob("*.sh"):
            shutil.copy(script, kit)
        (p / "cal_fe").mkdir()
        for name in ("cal_eval.py", "evidence.py"):
            src = KIT.parent / "cal_fe" / name
            if src.exists():
                shutil.copy(src, p / "cal_fe")
        (p / "ord_fe").mkdir()
        shutil.copy(SLOTS, p / "ord_fe/slots.py")
        code = (KIT / "session_fe.py").read_text()
        for path, stub in (("box/guard.sh", "guard.sh"), ("box/a7/job.sh", "a7/job.sh"),
                           ("playback/mask.py", "mask.py")):
            code = code.replace("/mnt/data/orderflox-research/" + path, str(p / stub))
        self.assertNotIn("/mnt/data/orderflox-research/", code)
        code = code.replace("datetime.now(CT)", 'datetime.fromisoformat(Path("clock").read_text()).replace(tzinfo=CT)')
        (p / "clock").write_text("2026-12-17T18:50:00")
        code = re.sub(r"(?m)^REPORT = .*$", 'REPORT = HERE.parent / "report.md"', code)
        (kit / "session_fe.py").write_text(code)
        (p / "mask.py").write_text(
            'import sys\nsys.stdout.write(sys.stdin.read().replace("private-token", "masked"))\n')
        for name in ("runs_check.py", "log_grammar.py"):
            shutil.copy(REFERENCE / name, h)
        for name, step in SCRIPTS.items():
            header = (REFERENCE / name).read_text().splitlines()[0]
            (h / name).write_text(f"{header}\n# {step}\nraise SystemExit(92)\n")
        (h / "state_read.ps1").write_text("# synthetic full read '__SINCE__'\n")
        (p / "calls").touch()
        (p / "a7").mkdir()
        # Exercise the actual || true pipeline with a local put/run pair only.
        wrapper, count = re.subn(r"(?m)^S=/tmp/.*$", f"S={p}", WRAPPER.read_text())
        self.assertEqual(count, 1)
        self.assertNotIn("/tmp/claude-", wrapper)
        self.assertNotIn("/mnt/data/orderflox-research/", wrapper)
        (p / "a7/job.sh").write_text(wrapper)
        for file, stub in [
            (p / "a7/put.sh", PUT), (p / "a7/run.sh", TRANSPORT + EMIT), (p / "guard.sh", GUARD),
            (h / "box_ps.sh", '[[ $# == 3 && $1 == "$PWD/rehearsal_fe/state_read.ps1" && $2 == 90 && -z $3 ]] || exit 93\nstep=state\n' + EMIT),
        ]:
            file.write_text(f"#!/bin/bash\nset -eu\nprivate={NAME}\n" + stub)
            file.chmod(0o700)
        # I163a's nested wrapper must also use the stubbed job and mask. Log
        # its internal guard separately from the controller's calls.
        old = (REFERENCE / "disable_row.sh").read_text()
        old = re.sub(r"(?m)^S=/tmp/.*$", f"T={p}/a7; H={h}", old)
        old = old.replace("/mnt/data/orderflox-research/box/guard.sh", str(p / "inner_guard.sh"))
        old = old.replace("/mnt/data/orderflox-research/playback/mask.py", str(p / "mask.py"))
        self.assertNotIn("/mnt/data/", old.replace(str(p), ""))
        self.assertNotIn("/tmp/claude-", old)
        (p / "inner_guard.sh").write_text("touch old_wrapper\nexit 1\n")
        (h / "disable_row.sh").write_text(old)
        for step, data in dict(before=VIEW, after=VIEW, inspect=INSPECT, state=STATE, remove=REMOVED,
                               check=CHECK, disable=DISABLE, guard="").items():
            self.stub(step, data, int(step == "guard"))

    def stub(self, step, data, rc=0):
        (self.root / (step + ".out")).write_text(data)
        (self.root / (step + ".rc")).write_text(f"{rc}\n")
        if step == "confirm":
            mask = self.root / "mask.py"
            mask.write_text('import sys\ndata=sys.stdin.read().replace("private-token", "masked")\n'
                            'sys.stdout.write(open("confirm.out").read() if "ROW OFF: " in data else data)\n')

    def invoke(self, mode, steps, success=False, tag=TAG):
        p = self.root
        (p / "calls").write_text("")
        if tag.startswith(TAG):
            self.evidence.mkdir(exist_ok=True)
            (self.evidence / "state.json").write_text(json.dumps(dict(run=RUN)))
        expected = [] if tag.startswith("cal_") else [RUN]
        result = subprocess.run(["bash", f"session_off/session_{mode}_fe.sh", self.evidence, tag, *expected],
                                cwd=p, capture_output=True, text=True, timeout=15, env=dict(os.environ, TMPDIR=str(p)))
        files = [f for f in self.evidence.glob("*.txt") if f.name not in ("state.json", "morning_summary.txt")]
        for data in [result.stdout, result.stderr, *(f.read_text() for f in files)]:
            self.assertFalse(any(token in data for token in (NUMBER, "private-token")), "privacy failure")
        self.assertFalse(result.stderr)
        self.assertEqual(result.returncode, 0 if success else 1, result.stdout)
        if success:
            label = "SESSION OFF OK" if mode == "off" else "ROW REMOVED OK"
            self.assertEqual(result.stdout, f"{label}: {tag}\n")
        else:
            self.assertRegex(result.stdout, r"^STOP: [^\n]+\n$")
        if (p / "old_wrapper").exists() and "disable" in steps and "inspect" in steps:
            steps = steps.copy()
            del steps[steps.index("inspect") - 1]  # No separate guard inside the old pair.
        self.assertEqual((p / "calls").read_text().splitlines(), steps)
        for file in files:
            self.assertEqual(file.stat().st_mode & 0o077, 0)
            self.assertRegex(file.read_text(), r"^command exit \d+\n")
        return {f.stem.removeprefix(f"{tag}_{mode}_"): f.read_text() for f in files}

    def check(self, mode, steps, success=False, blocked=False):
        calls = [call for step in steps for call in ("guard", step)]
        if blocked:
            calls.append("guard")
        receipts = self.invoke(mode, calls, success)
        if success:
            expected = set(steps) | {"guard_" + step for step in steps} | {"runs"}
            if mode == "off":
                if (self.root / "old_wrapper").exists():
                    expected -= {"inspect", "guard_inspect"}
                else:
                    expected |= {"confirm", "result", "prestate", "guard_prestate"}
            self.assertEqual(set(receipts), expected)
            for step in expected:
                self.assertTrue(receipts[step].startswith("command exit %d\n" % step.startswith("guard_")))
                if step in steps and step != "disable":
                    self.assertIn("diagnostic DEMO masked", receipts[step])
            self.assertIn("ALL RUNS STOPPED (1 runs)", receipts["runs"])
        return receipts

    def test_off(self):
        self.check("off", OFF, True)

    def test_remove(self):
        self.check("remove", REMOVE, True)

    def test_missing_tab_header(self):
        self.stub("before", VIEW.replace("Positions: grid rows 0, other accounts 0, DEMO rows 0\n", ""))
        self.check("off", OFF[:1])
        self.check("remove", REMOVE[:3])

    def test_missing_rows(self):
        self.stub("before", VIEW.replace("    {'ID': '1234567', 'State': 'Filled'}\n", ""))
        self.check("off", OFF[:1])
        self.check("remove", REMOVE[:3])

    def test_post_view_missing_execution(self):
        self.stub("after", VIEW.replace("    {'ID': '1234567_1', 'Order ID': '1234567'}\n", ""))
        self.assertNotIn("result", self.check("off", OFF))

    def test_working_row_despite_flat_summary(self):
        self.stub("before", VIEW.replace("Filled", "Working"))
        self.check("off", OFF[:1])
        self.check("remove", REMOVE[:3])

    def test_position_row_despite_flat_summary(self):
        self.stub("after", VIEW.replace("Positions: grid rows 0, other accounts 0, DEMO rows 0",
                                        "Positions: grid rows 1, other accounts 0, DEMO rows 1\n    {'Quantity': '1'}"))
        self.check("off", OFF)

    def test_accounts_cash_disagrees(self):
        self.stub("before", VIEW.replace("$50,560.00", "$50,561.00"))
        self.check("off", OFF[:1])

    def test_duplicate_header(self):
        self.stub("before", "Orders: grid rows 1, other accounts 0, DEMO rows 1\n    {'State': 'Working'}\n" + VIEW)
        self.check("off", OFF[:1])

    def test_private_fresh_jobs(self):
        self.check("off", OFF, True)
        self.evidence = self.root / "removal receipts"
        self.check("remove", REMOVE, True)
        jobs = [line.split(" ", 3) for line in (self.root / "jobs").read_text().splitlines()]
        self.assertEqual([j[0] for j in jobs], [step for step in OFF + REMOVE if step != "state"])
        self.assertEqual(len({Path(j[3]).name for j in jobs}), len(jobs))
        for step, mode, directory, path in jobs:
            self.assertEqual((mode, directory), ("600", "700"))
            self.assertNotIn(Path(path).name, SCRIPTS)
            self.assertFalse(Path(path).exists())
            waiter = (self.root / ("wait_" + Path(path).name)).read_text()
            self.assertIn(Path(path).stem + ".done", waiter.split("Move-Item")[0])
        readers = (self.root / "readers").read_text().splitlines()
        self.assertEqual(len(set(readers)), 3)
        self.assertTrue(all(not Path(line.split(" ", 1)[1]).exists() for line in readers))
        self.assertFalse(list((self.root / "a7").glob(".wait_*")))

    def test_transport_255_after_valid_output(self):
        self.stub("before", VIEW, 255)
        self.assertIn("command exit 255", self.check("remove", REMOVE[:3])["before"])
        self.assertFalse(list((self.root / "a7").glob(".wait_*")))

    def test_second_view_timeout_no_success_receipt(self):
        self.stub("after", VIEW, 124)
        receipts = self.check("off", OFF)
        self.assertIn("command exit 124", receipts["after"])
        self.assertNotIn("result", receipts)

    def test_disable_two_exit_markers(self):
        self.stub("disable", "[exit 2]\n" + DISABLE)
        self.check("off", OFF[:3])

    def test_disable_unconfirmed_final_state(self):
        self.stub("disable", DISABLE.replace("False", "True"))
        self.check("off", OFF[:3])

    def test_post_disable_inspection_missing(self):
        self.stub("confirm", "ROW OFF: " + TAG + "\n")
        self.check("off", OFF[:4])

    def test_post_disable_inspection_truncated(self):
        self.stub("confirm", CONFIRM.replace(INSPECTION, "INSPECTION OK: 271 rows"))
        self.check("off", OFF[:4])

    def test_post_disable_inspection_bad_exit(self):
        self.stub("inspect", INSPECT.replace("[exit 0]", "[exit 3]"))
        self.check("off", OFF[:4])

    def test_post_disable_inspection_bad_verdict(self):
        self.stub("inspect", INSPECT.replace("271 rows", "270 rows"))
        self.check("off", OFF[:4])

    def test_post_disable_guard(self):
        (self.root / "block_after").write_text("disable\n")
        self.check("off", OFF[:3], blocked=True)

    def test_log_only_is_not_a_state_read(self):
        self.stub("state", STATE.removeprefix(SAMPLES))
        self.check("remove", REMOVE[:2])
        self.check("off", OFF[:2])

    def test_missing_second_box_time(self):
        self.stub("state", STATE.replace("nowUtc2=", "lost="))
        self.check("remove", REMOVE[:2])

    def test_box_times_too_close(self):
        self.stub("state", STATE.replace("00:50:09Z", "00:50:08Z"))
        self.check("remove", REMOVE[:2])

    def test_missing_heartbeat_flag(self):
        self.stub("state", STATE.replace("hb1.validated=True\n", ""))
        self.check("remove", REMOVE[:2])

    def test_moving_heartbeat(self):
        self.stub("state", STATE.replace("hb2.held=False", "hb2.held=True"))
        self.check("off", OFF[:5])
        self.check("remove", REMOVE[:2])

    def test_duplicate_heartbeat(self):
        self.stub("state", STATE + "hb1.completed=False\n")
        self.check("remove", REMOVE[:2])

    def test_guard_clock_error(self):
        (self.root / "guard.err").write_text("date: clock failed\n")
        for mode in ("off", "remove"):
            self.check(mode, [], blocked=True)

    def test_guard_raw_whitespace(self):
        self.stub("guard", "\r\n", 1)
        self.check("off", [], blocked=True)

    def test_guard_output_stripped_by_mask(self):
        self.stub("guard", "diagnostic", 1)
        (self.root / "mask.py").write_text('import sys\nsys.stdout.write(sys.stdin.read().replace("diagnostic", "").replace("private-token", ""))\n')
        self.check("remove", [], blocked=True)

    def test_guard_overlap_weekday(self):
        (self.root / "clock").write_text("2026-12-18T06:19:29")
        self.check("off", [], blocked=True)  # Include timeout's five-second kill grace.

    def test_guard_overlap_disable_pair(self):
        (self.root / "clock").write_text("2026-12-18T07:05:00")
        self.check("off", OFF[:2], blocked=True)

    def test_guard_overlap_saturday(self):
        (self.root / "clock").write_text("2026-12-19T09:45:00")
        self.check("remove", [], blocked=True)

    def test_disable_failure_privacy(self):
        self.stub("disable", "Before switch | enabled [(2, 'Playback101')] | unreadable [(5, 'Sim938')] | account 90123456.\n", 9)
        data = self.check("off", OFF[:3])["disable"]
        self.assertIn("unreadable", data)
        data += "".join(f.read_text() for f in (self.root / "rehearsal_fe").glob("*.txt"))
        self.assertNotRegex(data, r"Playback101|Sim938|90123456")

    def test_identifier_in_receipt_tag(self):
        for tag in ("Playback101", "Sim938", "cal_1234567"):
            self.assertFalse(self.invoke("off", [], tag=tag))

    def test_guard_failure_privacy_and_numeric_exceptions(self):
        keep = "50560.00 0.1234567 2026-12-17 18:50:00.1234567 0x12345678 abc123456 12345678-abcd-1234-5678-012345678912"
        self.stub("guard", "unreadable: Sim101 Playback777 account=12345\n" + keep + "\n", 2)
        data = self.check("remove", [], blocked=True)["guard_inspect"]
        self.assertNotRegex(data, r"Sim101|Playback777|account=12345")
        self.assertIn(keep, data)

    def test_success_receipt(self):
        receipts = self.check("off", OFF, True)
        self.assertEqual(receipts.get("result"), f"command exit 0\nSESSION OFF OK: {TAG}\n")

    def test_fresh_tag_after_resolved_pre_dispatch_stop(self):
        self.stub("before", VIEW.replace("non-terminal 0", "non-terminal 1"))
        saved = self.check("off", OFF[:1])
        self.stub("before", VIEW)
        self.assertEqual(saved, self.invoke("off", []))
        tag = TAG + "_r2"
        self.invoke("off", [c for step in OFF for c in ("guard", step)], True, tag)
        for step, data in saved.items():
            self.assertEqual((self.evidence / f"{TAG}_off_{step}.txt").read_text(), data)

    def test_calibration_retry_and_swap_instructions(self):
        book = (KIT.parent / "cal_fe/RUNBOOK_cal_fe.md").read_text()
        for expected in ("<tag>_r2", "cal_b6_r2", "before any dispatch", "never reuse or overwrite",
                         "bot/impl_recswap/recswap/RUNBOOK_record_swap.md", "from `bot/impl_recswap`",
                         "bash recswap/record_swap_fe.sh cal_recovery_20261218"):
            self.assertIn(expected, book, expected)

    def test_position(self):
        self.stub("before", VIEW.replace("positions 0", "positions 1"))
        self.check("off", OFF[:1])
        self.check("remove", REMOVE[:3])

    def test_working_order(self):
        self.stub("before", VIEW.replace("non-terminal 0", "non-terminal 1"))
        self.check("off", OFF[:1])
        self.check("remove", REMOVE[:3])

    def test_unresolved_even_with_clean_exit(self):
        self.stub("before", VIEW.replace("COMPLETE", "UNRESOLVED: partial"))
        self.check("off", OFF[:1])
        self.check("remove", REMOVE[:3])

    def test_conflicting_summary(self):
        self.stub("before", SUMMARY.replace("positions 0", "positions 1") + "\n" + VIEW)
        self.check("off", OFF[:1])

    def test_contradictory_result(self):
        self.stub("before", "   RESULT: UNRESOLVED\n" + VIEW)
        self.check("off", OFF[:1])

    def test_contradictory_position(self):
        self.stub("before", "   POSITION: open\n" + VIEW)
        self.check("off", OFF[:1])

    def test_two_exit_markers(self):
        self.stub("before", "[exit 2]\n" + VIEW)
        self.check("off", OFF[:1])

    def test_timeout_marker(self):
        self.stub("before", "[job.sh] still running\n" + VIEW)
        self.check("off", OFF[:1])

    def test_nonfinal_job_exit(self):
        self.stub("before", VIEW + "trailing output\n")
        self.check("off", OFF[:1])

    def test_transport_failure(self):
        self.stub("before", VIEW, 124)
        self.assertIn("command exit 124", self.check("off", OFF[:1])["before"])

    def test_disable_failed_even_with_marker(self):
        self.stub("disable", DISABLE, 9)
        self.assertIn("command exit 9", self.check("off", OFF[:3])["disable"])

    def test_disable_missing_marker(self):
        self.stub("confirm", INSPECTION + "\n")
        self.check("off", OFF[:4])

    def test_wrong_tag(self):
        self.stub("confirm", INSPECTION + "\nROW OFF: another\n")
        self.check("off", OFF[:4])

    def test_state_failure(self):
        self.stub("state", STATE, 7)
        self.assertNotIn("runs", self.check("off", OFF[:2]))
        self.assertNotIn("runs", self.check("remove", REMOVE[:2]))

    def test_open_run(self):
        self.stub("state", STATE.replace("=2\n", "=1\n").split("log: 2026-12-17 18:50")[0])
        for mode, steps in (("off", OFF[:5]), ("remove", REMOVE[:2])):
            runs = self.check(mode, steps)["runs"]
            self.assertIn("command exit 1", runs)
            self.assertIn("has no stop line", runs)

    def test_runs_marker_required(self):
        (self.root / "rehearsal_fe/runs_check.py").write_text("print('incomplete')\n")
        self.check("off", OFF[:5])

    def test_second_view_not_flat(self):
        self.stub("after", VIEW.replace("positions 0", "positions 1"))
        self.assertIn("positions 1", self.check("off", OFF)["after"])

    def test_second_view_working_order(self):
        self.stub("after", VIEW.replace("non-terminal 0", "non-terminal 1"))
        self.check("off", OFF)

    def test_guard_window(self):
        self.stub("guard", "blocked\n", 0)
        for mode in ("off", "remove"):
            self.check(mode, [], blocked=True)

    def test_guard_error(self):
        self.stub("guard", "", 2)
        for mode in ("off", "remove"):
            self.check(mode, [], blocked=True)

    def test_missing_guard(self):
        (self.root / "guard.sh").unlink()
        self.assertIn("command exit 127", self.invoke("off", [])["guard_before"])

    def test_guard_window_begins_before_action(self):
        (self.root / "block_after").write_text("before\n")
        self.check("off", OFF[:1], blocked=True)
        self.stub("guard", "", 1)
        self.check("remove", REMOVE[:3], blocked=True)

    def test_mask_failure_with_private_diagnostics(self):
        (self.root / "mask.py").write_text(
            f"import sys\nprint('{NAME}', file=sys.stderr)\nprint(sys.stdin.read())\nsys.exit(1)\n")
        for mode in ("off", "remove"):
            self.check(mode, [], blocked=True)

    def test_mask_fails_on_view(self):
        (self.root / "mask.py").write_text(
            'import sys\ndata=sys.stdin.read()\nprint(data.replace("private-token", "masked"))\n'
            'sys.exit(int("SUMMARY:" in data))\n')
        receipt = self.check("off", OFF[:1])["before"]
        self.assertIn("mask failed (exit 1), output withheld", receipt)

    def test_wrong_timeout_header(self):
        (self.root / "rehearsal_fe/fp_5_remove_old_remove.py").write_text("# timeout=30\n")
        self.check("remove", REMOVE[:3])

    def test_row_on(self):
        self.stub("inspect", INSPECT.replace("row 1 off", "row 1 on"))
        self.check("remove", REMOVE[:1])

    def test_removal_not_confirmed(self):
        self.stub("remove", REMOVED.replace("271 -> 270", "270 -> 269"))
        self.check("remove", REMOVE[:4])

    def test_removal_failed(self):
        self.stub("remove", REMOVED, 1)
        self.check("remove", REMOVE[:4])

    def test_wrong_count(self):
        self.stub("check", CHECK.replace("270", "269"))
        self.check("remove", REMOVE)

    def test_strategy_still_present(self):
        self.stub("check", CHECK.replace("rows: 0", "rows: 1"))
        self.check("remove", REMOVE)

    def test_enabled_account(self):
        self.stub("check", CHECK.replace("[]", "['" + NAME + "']"))
        self.check("remove", REMOVE)

    def test_extra_row(self):
        self.stub("check", CHECK.replace("False)]", "False), (2, 'Extra', 'MNQ MAR27', False)]"))
        self.check("remove", REMOVE)

    def test_wrong_contract(self):
        self.stub("check", CHECK.replace("MNQ MAR27", "MNQ JUN27"))
        self.check("remove", REMOVE)

    def test_vorb_enabled(self):
        self.stub("check", CHECK.replace("False", "True"))
        self.check("remove", REMOVE)

    def test_contradictory_inventory(self):
        self.stub("check", "DEMO inventory: []\n" + CHECK)
        self.check("remove", REMOVE)

    def test_missing_check_exit(self):
        self.stub("check", CHECK.replace("[exit 0]", ""))
        self.check("remove", REMOVE)

    def test_refuse_replacement(self):
        saved = self.check("off", OFF, True)
        self.assertEqual(saved, self.invoke("off", []))

    def test_partial_receipts_stop_before_dispatch(self):
        self.evidence.mkdir()
        path = self.evidence / f"{TAG}_off_after.txt"
        path.write_text("command exit 1\n")
        path.chmod(0o600)
        self.assertEqual(self.invoke("off", []), {"after": "command exit 1\n"})

    def test_monday_uses_same_directory_and_tag(self):
        self.check("off", OFF, True)
        receipts = self.invoke("remove", [call for step in REMOVE for call in ("guard", step)], True)
        self.assertTrue(all("test_row_off_" + step in receipts for step in ("state", "before", "after")))

    def test_unsafe_tags(self):
        for tag in (NAME, NUMBER, "../out", "x\ninvalid", ""):
            self.assertFalse(self.invoke("off", [], tag=tag))


if __name__ == "__main__":
    unittest.main()
