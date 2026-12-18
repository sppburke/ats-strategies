"""Execute the checklist in a synthetic kit. No desktop script is copied or run."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import warnings

ROOT = Path(__file__).resolve().parents[2]
KIT = Path(sys.argv.pop(1)).resolve() if sys.argv[1:] else ROOT
sys.path.insert(0, str(ROOT / "impl_readiness/checks"))
import receipts
import samples

BOT = "/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot"
ENV = (KIT / "install_fe/flat_env_1217.sh").read_text()
BOOK = (KIT / "rehearsal_fe/FLAT_fe_checklist.md").read_text()
BLOCKS = re.findall(r"^```bash\n(.*?)^```$", BOOK, re.M | re.S)
STEPS = ("a4", "a7", "a8", "a11", "a12")
WRAPPED = ("a5_reconcile", "a6_manual_on", "a9_reconcile", "a10_release", "a12b_reconcile", "a13_remove")
ID = ("v44", samples.ID[1])
DAY = "2026-12-18"
R1, R2 = "1"*32, "2"*32
REQ = "2026-12-18T00:02:00.0123456Z"
AUD7, AUD11 = "2026-12-18T00:03:07.0000000Z", "2026-12-18T00:07:07.0000000Z"

# The transport stand-in validates argument boundaries, including the empty SINCE.
PS = r'''
set -eu
case ${1##*/} in
  state_read.ps1)
    [[ $# == 3 && $2 == 90 && $3 == "" ]]
    echo read >> calls
    cat "inputs/$(wc -l < calls).sr"
    exit "${READ_EXIT:-0}" ;;
  manual_on.ps1)
    [[ $# == 2 && $2 == 60 ]]
    echo request >> order
    cat inputs/req
    exit "${REQUEST_EXIT:-0}" ;;
  manual_release.ps1)
    [[ $# == 3 && $2 == 90 && $3 == "$(cat inputs/rel)" ]]
    echo release >> order
    cat inputs/release ;;
  *) exit 82 ;;
esac
'''

# Derive evaluator output from a synthetic SR. Save the actual argv for independent checks.
EVAL = r'''
import json, os, sys
from pathlib import Path
stage, name = sys.argv[1:3]
path = Path(name)
kv = dict(l.split("=", 1) for l in path.read_text().splitlines() if "=" in l and not l.startswith("log: "))
with open("args", "a") as f:
    print(json.dumps(sys.argv[1:]), file=f)
with open("order", "a") as f:
    print(path.name.split("_")[2], file=f)
if stage == "stopped":
    print("A10 release argument (log lines:digest):", kv["log.count"] + ":" + kv["log.sha256"])
else:
    print("accepted audit (the next stop's --min-audit):", kv["hb2.lastCompletedAuditUtc"])
rc = int(os.getenv("EVAL_EXIT", 0))
if rc:
    print("FAIL synthetic failure")
verdict = "STOPPED, RECOVERY UNRESOLVED (1)" if rc == 3 else ("FAIL (1)" if rc else "PASS")
if not os.getenv("NO_VERDICT"):
    print("VERDICT " + stage + ": " + verdict + " | run " + kv["hb2.run"])
sys.exit(rc)
'''


class Flat(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.h = self.root / "rehearsal_fe"
        self.i = self.root / "install_fe"
        c = self.root / "cal_fe"
        inputs = self.root / "inputs"
        for d in (self.i, self.h, c, inputs):
            d.mkdir()
        self.env = self.i / "flat_env_1217.sh"
        self.env.write_text(self.isolate(ENV))
        (self.i / "target.env").write_text("BUILD=v44\nTAG=1217\n")
        (self.i / "10_loaded_mvid.txt").write_text(ID[1] + "\n")
        with patch.object(samples, "ID", ID):
            samples.flat(inputs)
        for n, step in enumerate(STEPS, 1):
            next(inputs.glob(f"1216_sr_{step}_*")).rename(inputs / f"{n}.sr")
        self.rel = ":".join(re.search(r"^log\." + key + "=(.+)$", (inputs / "3.sr").read_text(), re.M)[1]
                            for key in ("count", "sha256"))
        (inputs / "rel").write_text(self.rel)
        (inputs / "req").write_text(f"Request creation completed at {REQ} UTC for DEMO.manual\n")
        next(inputs.glob("1216_a10_*")).rename(inputs / "release")
        (self.h / "fake-ps").write_text(PS)
        (self.h / "state_eval.py").write_text(EVAL)
        (c / "diag_conn.py").write_text('''import sys
from pathlib import Path
with open("order", "a") as f:
    print("diag", Path(sys.argv[1]).name.split("_")[2], file=f)
''')
        for name in ("row_setup", "enable_row", "disable_row", "reconcile"):
            (self.h / (name + ".sh")).write_text(
                f'echo "{name} $*" >> order\n' + {
                    "row_setup": "echo 'ROW READY (disabled): flat'",
                    "enable_row": 'echo "ROW ON: $1"',
                    "disable_row": 'echo "ROW OFF: $1"',
                    "reconcile": "cat inputs/1216_a5_reconcile_*",
                }[name] + "\n")
        (self.root / "fake-remove").write_text('''set -eu
[[ ${1##*/} == fp_5_remove_old_remove.py && $2 == 300 ]]
echo remove >> order
echo "target DEMO1234"
cat inputs/1216_a13_*
exit "${REMOVE_EXIT:-0}"
''')
        (self.root / "mask.py").write_text("import sys\nsys.stdout.write(sys.stdin.read())\n")

    def isolate(self, text):
        text = (text.replace(BOT, str(self.root))
                .replace("/mnt/data/orderflox-research/box/a7/job.sh", str(self.root / "fake-remove"))
                .replace("/mnt/data/orderflox-research/playback/mask.py", str(self.root / "mask.py"))
                .replace("box_ps.sh", "fake-ps"))
        self.assertNotIn("/mnt/data/orderflox-research", text)
        return text

    def shell(self, code, rc=0, source=True, **env):
        command = ('source ./install_fe/flat_env_1217.sh\n' if source else '') + self.isolate(code)
        p = subprocess.run(["bash", "--norc", "--noprofile", "-euo", "pipefail", "-c", command], cwd=self.root, text=True,
                           env=dict(PATH="/usr/bin:/bin", HOME=str(self.root), PYTHONDONTWRITEBYTECODE="1", **env),
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(p.returncode, rc, p.stdout)
        return p.stdout

    def test_checklist_bash_and_exact_commands(self):
        for code in (ENV, *BLOCKS):
            subprocess.run(["bash", "-n"], input=code, text=True, check=True)
        commands = " ".join("".join(BLOCKS).replace("\\\n", " ").split())
        for expected in (
            'bash "$H/row_setup.sh" flat 50565.08 - 1',
            'SR a4 && SE flat_start --mvid "$MVID" --build "$BUILD"',
            'SR a7 && SE handoff_ack --run "$R1" --request-utc "$REQ"',
            'SR a8 && SE stopped --run "$R1" --expect-recovery False --route r1 --min-audit "$AUD7"',
            'SR a11 && SE clean_restart --prev-run "$R1" --prev-route r1 --mvid "$MVID" --build "$BUILD"',
            'SR a12 && SE stopped --run "$R2" --expect-recovery False --route r2 --min-audit "$AUD11"',
        ):
            self.assertEqual(commands.count(expected), 1, expected)
        for step in WRAPPED:
            self.assertEqual(commands.count("flat_receipt " + step + " "), 1)

    def test_post_install_source(self):
        self.shell('''[[ $I == "$PWD/install_fe" && $H == "$PWD/rehearsal_fe" && $B == "$PWD" ]]
[[ $CH == "$PWD/cal_fe/tools" && $C == "$PWD/cal_fe" ]]
[[ $TAG == 1217 && $BUILD == v44 && $DAY == 2026-12-18 && $MVID == "$(cat "$I/10_loaded_mvid.txt")" ]]
for fn in SR SE flat_receipt flat_remove M LOGF; do declare -F "$fn"; done''')

    def test_reject_stale_tag_and_missing_seed(self):
        for tag, seed in [("1216", ID[1]), ("1217", "")]:
            (self.i / "target.env").write_text(f"BUILD=v44\nTAG={tag}\n")
            (self.i / "10_loaded_mvid.txt").write_text(seed)
            self.shell('if source ./install_fe/flat_env_1217.sh; then exit 99; fi', source=False)

    def dry_run(self, fresh_shells):
        self.assertTrue(BLOCKS)
        if fresh_shells:
            for n, block in enumerate(BLOCKS):
                self.shell(block, source=n > 0)
        else:
            self.shell("\n".join(BLOCKS), source=False)
        expected = ["row_setup flat 50565.08 - 1", "enable_row flat", "a4", "diag a4",
                    "reconcile FLAT " + DAY, "request", "a7", "disable_row flat_a8", "a8",
                    "reconcile FLAT " + DAY, "release", "enable_row flat_a11", "a11", "diag a11",
                    "disable_row flat_a12", "a12", "reconcile FLAT " + DAY, "remove"]
        self.assertTrue((self.root / "order").exists(), "no executable checklist steps")
        self.assertEqual((self.root / "order").read_text().splitlines(), expected)
        paths = []
        for name in [*("sr_" + step for step in STEPS), *WRAPPED]:
            path, = self.h.glob(f"1217_{name}_*.txt")
            self.assertRegex(path.name, rf"^1217_{name}_\d{{6}}\.txt$")
            self.assertEqual(path.stat().st_mode & 0o077, 0)
            if name in WRAPPED:
                self.assertTrue(path.read_text().startswith("command exit 0\n"))
                self.assertNotIn("DEMO1234", path.read_text())
            else:
                paths.append(str(path))
        actual = [json.loads(l) for l in (self.root / "args").read_text().splitlines()]
        self.assertEqual(actual, [
            ["flat_start", paths[0], "--day", DAY, "--mvid", ID[1], "--build", "v44"],
            ["handoff_ack", paths[1], "--day", DAY, "--run", R1, "--request-utc", REQ],
            ["stopped", paths[2], "--day", DAY, "--run", R1, "--expect-recovery", "False", "--route", "r1", "--min-audit", AUD7],
            ["clean_restart", paths[3], "--day", DAY, "--prev-run", R1, "--prev-route", "r1", "--mvid", ID[1], "--build", "v44"],
            ["stopped", paths[4], "--day", DAY, "--run", R2, "--expect-recovery", "False", "--route", "r2", "--min-audit", AUD11]])
        # The real readiness adapter reruns all five real evaluator stages.
        with warnings.catch_warnings():
            # The reference drill parser uses open(...).read() for each synthetic SR, and the real
            # rehearsal_fe/state_eval.py reads each SR with an unclosed open() (line 48). Production runs
            # (python3 -IB, no unittest) ignore ResourceWarning by default; I174's offline_stage rejects stderr.
            warnings.filterwarnings("ignore", category=ResourceWarning)
            self.assertEqual(receipts.rehearsal(self.h, "1217", ID), R2)
        return paths

    def test_checklist_to_readiness(self):
        self.dry_run(False)

    def test_checklist_with_real_offline_evaluators(self):
        for name in ("state_eval.py", "log_grammar.py"):
            shutil.copyfile(KIT / "rehearsal_fe" / name, self.h / name)
        (self.root / "cal_fe/tools").mkdir()
        for name in ("diag_conn.py", "tools/log_grammar.py"):
            shutil.copyfile(ROOT / "cal_fe" / name, self.root / "cal_fe" / name)
        out = self.shell("\n".join(BLOCKS), source=False)
        self.assertEqual(re.findall(r"^VERDICT (\w+): PASS \| run (\w+)$", out, re.M), [
            ("flat_start", R1), ("handoff_ack", R1), ("stopped", R1),
            ("clean_restart", R2), ("stopped", R2)])
        self.assertEqual(out.count("CONNECTING AT START: no"), 2)

    def test_new_shell_after_each_block(self):
        paths = self.dry_run(True)
        saved, = self.h.glob("*.env")
        self.assertEqual(saved.stat().st_mode & 0o077, 0)
        got = self.shell('printf "%s\\n" "$R1" "$R2" "$REQ" "$REL" "$AUD7" "$AUD11" "$A4_FILE" "$A11_FILE"')
        self.assertEqual(got.splitlines(), [R1, R2, REQ, self.rel, AUD7, AUD11, paths[0], paths[3]])

    def test_sr_file_and_no_duplicate_read(self):
        self.shell('SR a4 && [[ $SR_FILE == "$f" && -s $SR_FILE ]]')
        self.shell('if SR a4; then exit 99; fi')
        self.assertEqual((self.root / "calls").read_text().splitlines(), ["read"])

    def test_failed_sr_status_and_no_stale_path(self):
        self.shell('SR_FILE=old; SR a4 || { rc=$?; [[ -z ${SR_FILE:-} ]] || exit 99; exit "$rc"; }',
                   rc=17, READ_EXIT="17")
        self.assertTrue(list(self.h.glob("1217_sr_a4_*.txt")))

    def test_cannot_reuse_sr(self):
        self.shell('SR a4 && SE flat_start; if SE flat_start; then exit 99; fi')
        self.assertEqual(len((self.root / "args").read_text().splitlines()), 1)

    def test_saved_state_must_match_install(self):
        self.shell("SR a4 && SE flat_start")
        (self.i / "10_loaded_mvid.txt").write_text("aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee\n")
        self.shell(":", rc=2)

    def test_nonpassing_se_does_not_save_release(self):
        out = self.shell("SR a8 && SE stopped", rc=3, EVAL_EXIT="3")
        for text in ("A10 release argument", "FAIL synthetic", "STOPPED, RECOVERY UNRESOLVED"):
            self.assertIn(text, out)
        self.shell('[[ -z ${REL:-} ]]')

    def test_reject_missing_verdict(self):
        self.shell('SR a4 && SE flat_start', rc=2, NO_VERDICT="yes")

    def test_duplicate_request_time(self):
        f = self.root / "inputs/req"
        f.write_text(f.read_text()*2)
        self.shell('flat_receipt a6_manual_on bash "$H/box_ps.sh" "$H/manual_on.ps1" 60', rc=2)
        self.shell('[[ -z ${REQ:-} ]]')

    def test_failed_request_receipt_preserved(self):
        command = 'flat_receipt a6_manual_on bash "$H/box_ps.sh" "$H/manual_on.ps1" 60'
        self.shell(command, rc=19, REQUEST_EXIT="19")
        path, = self.h.glob("1217_a6_manual_on_*.txt")
        before = path.read_text()
        self.assertTrue(before.startswith("command exit 19\nRequest creation completed at " + REQ))
        self.shell('[[ -z ${REQ:-} ]]\n' + command, rc=2)
        self.assertEqual(path.read_text(), before)
        self.assertEqual((self.root / "order").read_text(), "request\n")

    def test_removal_pipeline_failure(self):
        self.shell("flat_receipt a13_remove flat_remove", rc=23, REMOVE_EXIT="23")
        path, = self.h.glob("1217_a13_remove_*.txt")
        self.assertTrue(path.read_text().startswith("command exit 23\n"))
        self.assertTrue(path.read_text().rstrip().endswith("[exit 0]"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
