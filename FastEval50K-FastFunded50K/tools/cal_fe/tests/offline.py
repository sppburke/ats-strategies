"""Private mirrors for the old and new kits. No production launcher or agent is executed."""
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "session_off/tests"))
import test_session as sample
from test_calibration import SUMMARY, VERIFIED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
KIT = Path(os.environ.get("THU_KIT", ROOT)).resolve()
BOT = "/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot"
STUDY = "/mnt/data/ats-strategies-backtests/2026-12-08-per-future"
TOOLS = "/mnt/data/orderflox-research"
RUN = sample.RUN
END = f"NORMAL: VERDICT cal_done: PASS | run {RUN}"
SAVED = dict(run=RUN, entry={"id": "e1"}, hold=None, entry_cash=50564.14, end=END)
STATE = sample.STATE.replace(sample.NAME, "DEMO") + "files.manual=0\n"
VIEW = sample.VIEW
DETAIL = "1217_reconcile_CAL_190000_45.txt"
FLAT = "1217_reconcile_FLAT_181000_45.txt"
DATABASE = """new executions 2, new orders 3
   exec ['entry'] | time 1
   exec ['exit'] | time 2
   order ['entry']
   order ['stop']
   order ['target']
checks: 3, failed 0
RESULT: RECONCILED
[exit 0]
"""
B0 = (HERE.parent / "RUNBOOK_cal_fe.md").read_text().split("\nEVENING=", 1)[1].split("\n```")[0]
B0 = ("EVENING=" + B0 + "\n").replace("<FULL_A11_RUN_ID>", "b"*32).replace(
    "<LOADED_ANALYZER_MVID>", "12345678-1234-1234-1234-123456789abc")


def write(path, text, executable=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    if executable:
        path.chmod(0o700)


def change(path, old, new):
    text = path.read_text()
    if old not in text:
        raise ValueError(f"fixture missing {old}")
    path.write_text(text.replace(old, new))


def b6(r, tag="cal_b6"):
    runs = subprocess.check_output([sys.executable, "-IB", r.parents[1] / "rehearsal_fe/runs_check.py",
                                    r.parents[1].parent / "state"], text=True)
    for name, data in dict(before=VIEW, prestate=STATE, disable=sample.DISABLE, inspect=sample.INSPECT,
                           state=STATE, after=VIEW, runs=runs, result=f"SESSION OFF OK: {tag}\n",
                           confirm=sample.INSPECTION + f"\nROW OFF: {tag}\n").items():
        write(r / f"{tag}_off_{name}.txt", "command exit 0\n" + data)
        if name not in ("runs", "result", "confirm"):
            write(r / f"{tag}_off_guard_{name}.txt", "command exit 1\n")


class Local(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.d = d = Path(temp.name)
        self.b = b = d / "bot"
        self.c = c = b / "cal_fe"
        self.h = h = b / "rehearsal_fe"
        self.w = w = d / "study"
        self.r = r = c / "run_20261217"
        self.find = d / "box/watch/findings"
        self.find.mkdir(parents=True)
        self.pack = b / "review_calev"
        self.env = r / "cal.env"
        self.clock = d / "clock"
        self.clock.write_text("2026-12-18T12:00:00")
        self.guard = d / "box/guard.sh"
        self.calls = d / "calls"
        self.calls.touch()
        self.view = d / "view"
        write(self.view, VIEW)
        self.state = d / "state"
        write(self.state, STATE)
        write(self.env, B0.replace(BOT, str(b)))
        write(r / "state.json", json.dumps(SAVED))
        for source in (KIT / "cal_fe", KIT / "session_off"):
            for src in source.iterdir():
                if src.suffix not in (".sh", ".py"):
                    continue
                code = src.read_text().replace(BOT, str(b)).replace(STUDY, str(w))
                if src.name == "session_fe.py":
                    code = code.replace(TOOLS + "/box/a7/job.sh", str(d / "private/a7/job.sh"))
                code = code.replace(TOOLS, str(d))
                code = re.sub(r"(?m)^S=/tmp/.*$", f"T={d}/box/a7; H={h}", code)
                code = code.replace("return datetime.now(CT)",
                                    f'return datetime.fromisoformat(Path("{self.clock}").read_text()).replace(tzinfo=CT)')
                self.assertNotIn("/mnt/data/", code)
                self.assertNotIn("/tmp/claude-", code)
                write(b / source.name / src.name, code)
        write(b / "ord_fe/slots.py", sample.SLOTS.read_text())
        for name in ("runs_check.py", "log_grammar.py"):
            write(h / name, (sample.REFERENCE / name).read_text())
        write(c / "tools/state_eval.py", (HERE / "stub_state_eval.py").read_text())
        write(d / "playback/mask.py", "import sys\nsys.stdout.buffer.write(sys.stdin.buffer.read())\n")
        write(self.guard, 'echo guard >> calls\nexit 1\n')
        write(h / "box_ps.sh", 'echo state >> calls\ncat state\n')
        write(d / "box/a7/job.sh", '''case "${1##*/}" in
  fp_3_inspect_off.py) echo inspect >> calls; cat inspect ;;
  tabs_full.py) echo view >> calls; cat view ;;
  *) echo "${1##*/}" >> calls; cat "${1##*/}.out" ;;
esac
''')
        write(d / "inspect", sample.INSPECT)
        write(c / "tools/reconcile.sh", f'''echo reconcile >> calls
[[ $1 == CAL && $2 == 2026-12-18 && $4 == {RUN} ]] || exit 1
file="$CAL_EVIDENCE_DIR/{DETAIL}"
cat database > "$file"
echo "RESULT: RECONCILED"
echo "evidence: $file"
''')
        write(d / "database", DATABASE)
        b6(r)
        self.variables = dict(os.environ, TMPDIR=str(d), PATH=str(d / "bin") + ":/usr/bin:/bin",
                              CAL_TEST_FIND=str(self.find), TZ="America/Chicago")

    def invoke(self, script, *args, timeout=6):
        return subprocess.run(["bash", self.c / script, *args], cwd=self.d, capture_output=True,
                              text=True, timeout=timeout, env=self.variables)

    def morning(self, *args):
        return self.invoke("cal_morning.sh", self.env, *args)

    def attempts(self):
        return sorted((self.r / "b7_attempts").glob("*"))

    def evidence(self, name):
        return self.r / f"cal_b6_off_{name}.txt"

    def assert_pass(self, p):
        self.assertEqual(p.returncode, 0, p.stderr + p.stdout)
        self.assertTrue((self.r / "morning_done").exists())
        self.assertEqual((self.r / "morning_summary.txt").read_text().splitlines()[-1], "RESULT: ALL CHECKS PASSED")

    def assert_fail(self, p):
        self.assertEqual(p.returncode, 1, p.stderr + p.stdout)
        self.assertFalse((self.r / "morning_summary.txt").exists())
        self.assertTrue((self.r / "morning_failed").exists())
        self.assertTrue(list(self.find.glob("FINDING_calm_*_FAILED")))
        self.assertEqual((self.attempts()[-1] / "morning_summary.txt").read_text().splitlines()[-1],
                         "RESULT: OWNER DECIDES")

    def enable_setup(self):
        d = self.d
        self.set_clock("18:06:00")
        write(d / "bin/date", '''#!/bin/bash
if [[ $1 == -d ]]; then exec /usr/bin/date "$@"; fi
exec /usr/bin/date -d "$(cat clock)" "$@"
''', True)
        for name in ("conf_ok.py", "fp_3_inspect_on.py"):
            write(self.h / name, (sample.REFERENCE / name).read_text())
        # Only a local copy of the wrapper, with synthetic put and run.
        source = re.sub(r"(?m)^S=/tmp/.*$", "S=" + str(d / "private"), sample.WRAPPER.read_text())
        self.assertNotIn("/mnt/data/", source)
        self.assertNotIn("/tmp/claude-", source)
        write(d / "private/a7/job.sh", source)
        write(d / "private/a7/put.sh", '#!/bin/bash\necho "${1##*/}" > current\ncp "$1" "${1##*/}.sent"\n', True)
        write(d / "private/a7/run.sh", '''#!/bin/bash
step=$(cat current)
echo "$step" >> calls
if [[ -f "$step.clock" ]]; then cat "$step.clock" > clock; fi
cat "$step.out"
if [[ -f transport ]]; then exit 255; fi
''', True)
        for name, stem in (("fp_3_enable_cal.py", "enable"), ("conf_ok.py", "conf_ok"),
                           ("fp_3_inspect_on.py", "inspect_on")):
            write(d / (name + ".out"), (sample.REFERENCE / ("1216_flat_" + stem + ".txt")).read_text())

    def set_clock(self, hhmmss):
        self.clock.write_text("2026-12-17T" + hhmmss)

    def chain_setup(self):
        b, r, w = self.b, self.r, self.w
        self.draft = w / "prompts/R149_cal_evidence.md"
        write(self.draft, "DRAFT for R149\nremove heading\nFastEval50K v43 on 16 Dec 2026, nine historical orders\n"
                          "Read FastEval50K_v43.cs. RESULT: FEE MODEL VERIFIED: ...\n")
        for name in ("R139_calfe", "R132_fasteval_tools43", "R134_fasteval_tools44"):
            write(w / ("reports/" + name + ".md"), "synthetic reference\n")
        self.report = w / "reports/R149_cal_evidence.md"
        self.runner = w / "lib/agent_run_one_bw.sh"
        write(self.runner, f'echo "$@" >> ../calls\nprintf "{VERIFIED}" > "$3"\n')
        write(w / "lib/agent_run_one.sh", "echo old-runner >> ../calls\nexit 0\n")
        write(b / "install_fe/target.env", "BUILD=v43\n")
        for v in ("v43", "v44"):
            write(b / f"impl_{v}/FastEval50K.cs", v)
            write(b / f"impl_{v}/CHANGES.md", v)
            write(b / f"impl_{v}/RECOVERY.md", "reference")
        self.pin = b / "install_fe/pins.env"
        write(self.pin, "V44=" + sha256(b"v44").hexdigest() + "\n")
        write(b / "install_1215/12_reconcile.txt", "8 orders\n")
        for step in ("configure", "press_ok", "enable", "conf_ok", "inspect_on"):
            write(self.h / f"1217_cal_{step}.txt", (sample.REFERENCE / f"1216_flat_{step}.txt").read_text())
        self.end = self.find / "handled/FINDING_cal_184102_END"
        write(self.end, f"2026-12-17 18:41:02 CT calibration watch: {END}\n")
        write(self.find / "FINDING_cal_184101_END", self.end.read_text().replace(RUN, "d"*32))
        write(r / "watch.log", f"18:41:02 END {END}\n")
        write(r / "enable.ok", "")
        write(r / "morning_done", "")
        write(r / "morning_summary.txt", SUMMARY)
        write(r / "morning_sr_190000_final.txt", STATE)
        write(r / "morning_sr_190000_final.txt.stopped.txt", f"VERDICT stopped: PASS | run {RUN}\n")
        write(r / "morning_inspect_190000.txt", sample.INSPECT)
        write(r / "morning_tf_190000.txt", VIEW)
        write(r / "sr_184057.txt", STATE)
        write(r / "tf_184040.txt", VIEW)
        for name, short in ((DETAIL, "morning_reconcile_190000.txt"), (FLAT, "recon_flat_181000.txt")):
            write(r / name, DATABASE if name == DETAIL else "RESULT: RECONCILED\n[exit 0]\n")
            write(r / short, "RESULT: RECONCILED\nevidence: /run/" + name + "\n")
        write(self.d / "bin/sleep", "#!/bin/bash\nexit 0\n", True)
