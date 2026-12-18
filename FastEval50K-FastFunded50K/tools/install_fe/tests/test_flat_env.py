"""Replay both checklists and installer steps locally. No desktop jobs are run."""
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import sqlite3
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


sys.path.insert(0, str(Path(__file__).resolve().parent))
from weekend import ATTEMPT, BANNER, MVID, PIN, Mirror, put

FORWARD = ("08_fwd/close.txt", "08_fwd/dismiss1.txt", "08_fwd/dismiss2.txt", "08_fwd/mode.txt", "08_fwd/up.txt")
JOBS = ("outclear/output_clear.py", "outclear/output_read.py")


class Upgrade(Mirror):
    kit = KIT

    def test_freeze_complete_and_once(self):
        self.stage(ok=False)
        self.assertEqual((self.b / "src/FastEval50K.cs").read_bytes(), b"old")
        original = {p.relative_to(self.i): p.read_bytes() for p in self.i.rglob("*")
                    if p.is_file() and p.relative_to(self.i).parts[0][:2].isdigit() and p.suffix != ".py"}
        helpers = {job: (self.i / job).read_bytes() for job in JOBS}
        self.ready()
        self.ident("freeze", ok=False)
        hashes = (self.arc / "SHA256SUMS").read_text().splitlines()
        for name, data in original.items():
            self.assertEqual((self.arc / name).read_bytes(), data)
            self.assertIn(f"{sha256(data).hexdigest()}  {name}", hashes)
            self.assertFalse((self.i / name).exists())
        self.assertFalse((self.i / "08_fwd").exists())
        self.assertFalse((self.arc / "outclear").exists())
        for path, code in helpers.items():
            self.assertEqual((self.i / path).read_bytes(), code)
        self.assertFalse(any(node.stat().st_mode & 0o222 for node in [self.arc, *self.arc.rglob("*")]))
        self.assertIn("BUILD=v44", (self.arc / "target.env").read_text())
        self.assertNotIn("V45=", (self.arc / "pins.env").read_text())
        self.call("bash", "-c", 'cd install_fe/archive_v44_20261217 && sha256sum -c --status SHA256SUMS')
        self.assertIn("v45 1218 " + PIN, self.ident("target"))
        self.assertEqual((self.i / "flat_env_1217.sh").read_text(), ENV)
        self.call("bash", "-c", "source install_fe/flat_env_1217.sh", ok=False)

    def test_incomplete_or_changed_thursday(self):
        for name in ("10_eval_extreme.csv", "10_eval_base.csv", "05_compile.txt", "10_eval_extreme_meta.json",
                     "10_seed_attempt.txt", "12_state_check.txt", "install_run_160022.log", *FORWARD, *JOBS):
            p = self.i / name
            original = p.read_bytes()
            p.unlink()
            self.ident("freeze", ok=False)
            put(p, original + b"x")
            self.ident("freeze", ok=False)
            put(p, original)
            self.assertFalse(self.arc.exists())
        self.assertTrue((self.i / "10_loaded_mvid.txt").is_file())

    def test_recursive_freeze_and_stale_step_eight(self):
        extra = "08_fwd/retry/detail/close.txt"
        put(self.i / extra, b"second close")
        self.ident("freeze")
        self.assertEqual((self.arc / extra).read_bytes(), b"second close")
        self.assertFalse((self.i / "08_fwd").exists())
        self.call("bash", "-c", "cd install_fe/archive_v44_20261217 && sha256sum -c --status SHA256SUMS")
        self.stage()
        put(self.i / extra, b"stale")
        self.stage(ok=False)
        (self.i / extra).unlink()
        self.stage(ok=False)  # an interrupted retirement left empty directories

    def test_forward_links_and_archive_changes(self):
        receipt = self.i / FORWARD[0]
        saved = self.b / "saved"
        receipt.rename(saved)
        receipt.symlink_to(saved)
        self.ident("freeze", ok=False)
        receipt.unlink()
        saved.rename(receipt)
        receipt.parent.rename(saved)
        receipt.parent.symlink_to(saved)
        self.ident("freeze", ok=False)
        receipt.parent.unlink()
        saved.rename(receipt.parent)
        self.assertFalse(self.arc.exists())
        self.ident("freeze")
        archived = self.arc / FORWARD[0]
        archived.parent.chmod(0o700)
        self.stage(ok=False)
        archived.parent.chmod(0o500)
        archived.chmod(0o600)
        self.stage(ok=False)
        prior = sha256(archived.read_bytes()).hexdigest()
        put(archived, b"changed")
        archived.chmod(0o400)
        self.stage(ok=False)
        # Even a self-consistent replacement manifest cannot override Thursday's pins.
        sums = self.arc / "SHA256SUMS"
        sums.chmod(0o600)
        put(sums, sums.read_text().replace(prior, sha256(b"changed").hexdigest()))
        sums.chmod(0o400)
        self.call("bash", "-c", "cd install_fe/archive_v44_20261217 && sha256sum -c --status SHA256SUMS")
        self.stage(ok=False)

    def test_active_output_jobs_required(self):
        self.ident("freeze")
        for name in JOBS:
            helper = self.i / name
            original = helper.read_bytes()
            helper.unlink()
            self.stage(ok=False)
            put(helper, original + b"# different")
            self.stage(ok=False)
            put(helper, original)
        self.stage()
        (self.i / JOBS[1]).unlink()
        self.ident("target", ok=False)

    def test_v45_receipts_cannot_replace_thursday(self):
        self.retained()
        installed, tag = receipts.installed(self.arc)
        self.assertEqual((installed[0], tag), ("v44", "1217"))
        self.assertNotEqual(installed[1], MVID)
        banner = self.arc / "10_eval_base_output_verified.txt"
        banner.chmod(0o600)
        shutil.copyfile(self.i / banner.name, banner)
        banner.chmod(0o400)
        with self.assertRaises(ValueError):
            receipts.installed(self.arc)
        self.ident("target", ok=False)

    def test_standalone_step_twelve_contract(self):
        docs = self.b / "Documents/NinjaTrader 8"
        (docs / "db").mkdir(parents=True)
        db = sqlite3.connect(docs / "db/NinjaTrader.sqlite")
        self.addCleanup(db.close)
        db.execute("CREATE TABLE Accounts(Name, DisplayName)")
        db.execute("INSERT INTO Accounts VALUES('DEMO1234','DEMO1234')")
        db.commit()
        put(docs / "FastPass50K/DEMO1234.log", "abc")
        put(docs / "FastPass50K/DEMOx.log", "other")
        fresh = (sys.executable, "-IB", self.i / "12_state_check.py")
        expected = "FastPass50K: DEMO.log 3 bytes\nDEMO files now: "
        self.assertEqual(self.call(*fresh), expected + "0\n")
        folder = docs / "FastEval50K"
        for unrelated in ("DEMOx.txt", "prefixDEMO.txt"):
            put(folder / unrelated, "other")
        self.assertEqual(self.call(*fresh), expected + "0\n")
        for stem in ("DEMO", "demo", "DEMO1234", "DEMO9999"):
            state = folder / (stem + ".manual")
            state.touch()
            self.assertEqual(self.call(*fresh, ok=False), expected + "1\n")
            state.unlink()

    def test_stale_receipts_and_archive(self):
        self.ident("freeze")
        for name in ("10_loaded_mvid.txt", "10_seed_output_verified.txt", "10_seed_attempt.txt",
                     "10_eval_base_meta.json", "12_state_check.txt", "install_run_160022.log"):
            shutil.copyfile(self.arc / name, self.i / name)
            self.stage(ok=False)
            (self.i / name).unlink()
        p = self.arc / "10_loaded_mvid.txt"
        p.chmod(0o600)
        put(p, MVID+"\n")
        p.chmod(0o400)
        self.stage(ok=False)

    def test_synthetic_pin_equality_date_and_preflight(self):
        self.ident("freeze")
        for data in (self.pins.replace(PIN, ""), self.pins.replace(PIN, "x"*64), self.pins.split("V45=")[0],
                     self.pins.replace("V44=", "V44=x"), self.pins.replace("V44=", "V44=\n#"),
                     self.pins + "V45="+PIN+"\n"):
            put(self.pin, data)
            self.stage(ok=False, V45=PIN)
        put(self.pin, self.pins)
        for f in ("review_v45/FastEval50K_v45.cs", "impl_v45/FastEval50K.cs"):
            p = self.b / f
            data = p.read_bytes()
            put(p, "other")
            self.stage(ok=False)
            put(p, data)
        self.stage(ok=False, CLOCK="2026-12-20 16:05")
        self.assertIn("PREFLIGHT v45 1218 OK", self.stage())
        self.call("bash", self.i / "install_fe.sh", "1", ANYTIME="1", ok=False)
        p = self.i / "target.env"
        orig = p.read_text()
        for old, new in ((PIN, "a"*64), ("1218", "1217"), ("v45", "v44"), ("module ", "module")):
            put(p, orig.replace(old, new))
            self.ident("target", ok=False)

    def test_monday_and_break(self):
        self.ident("freeze")
        self.assertIn("PREFLIGHT v45 1221 OK", self.stage(CLOCK="2026-12-21 14:35"))
        for date, result in (("18 16:00", True), ("18 16:29", True), ("18 16:30", False),
                             ("18 16:50", False), ("19 16:01", False), ("21 16:00", True)):
            self.call("bash", "-c", ". install_fe/break_fe.sh && within_break 1200",
                      CLOCK="2026-12-"+date, ok=result)

    def test_predecessor_and_retry(self):
        self.ready()
        allowed = set(re.findall("[a-f0-9]{64}", self.ident("allow")))
        pins = dict(s.split("=") for s in self.pins.splitlines())
        self.assertEqual(allowed, {pins[k] for k in ("V44", "V43", "V41", "V40")})
        script = (self.i / "install_fe.sh").read_text()
        # Emit the actual PowerShell with no transport. Exercise its two comparisons.
        fragment = script[script.index("  cat > $I/04_place.ps1"):script.index("\nPS\n")+4]
        self.call("bash", "-uc", "I=install_fe; TAG=1218; NEW="+PIN+"; V33=x V32=y V31=z; "
                  "FE_ALLOW=$(python3 -IB install_fe/identity.py allow); "+fragment)
        ps = (self.i / "04_place.ps1").read_text()
        self.assertIn("if ($current -ne '"+PIN+"')", ps)
        self.assertIn("if ($current -notin @("+self.ident("allow").strip()+")) { throw", ps)
        self.assertIn("unknown installed FastPass50K.cs", ps)
        self.assertNotIn("0"*64, allowed)
        self.assertNotIn(PIN, allowed)
        for ver in ("44", "43", "41", "40"):
            tag = "1217"
            name = "FastEval50K_v"+ver+"_"+tag+".cs"
            # Test a historical target using synthetic tagged bytes and isolated pins.
            new = sha256(ver.encode()).hexdigest()
            put(self.i/name, ver)
            put(self.pin, self.pins.replace(pins["V"+ver], new))
            put(self.i/"target.env", f"NEW={new}\nCHECK='FastEval50K v{ver}, module '\nBUILD=v{ver}\nTAG={tag}\n")
            older = self.ident("allow")
            self.assertEqual(set(re.findall("[a-f0-9]{64}", older)), {v for k,v in pins.items() if k < "V"+ver})

    def test_interruption_never_reseeds(self):
        self.ready()
        self.ident("pin", ATTEMPT)
        self.ident("target", ok=False)
        self.ident("pin", ATTEMPT+"2", ok=False)
        self.stage(ok=False)
        self.assertFalse((self.i / "10_loaded_mvid.txt").exists())

    def test_successful_seed_cannot_change(self):
        self.ready()
        self.seed()
        self.ident("target")
        self.ident("pin", ATTEMPT, ok=False)
        self.ident("seal", ok=False)
        for name in ("10_loaded_mvid.txt", "10_seed_attempt.txt", "10_seed_output_verified.txt"):
            p = self.i / name
            data = p.read_bytes()
            p.unlink()
            self.ident("target", ok=False)
            shutil.copyfile(self.arc/name, p)
            self.ident("target", ok=False)
            put(p, data)
        self.ident("target")

    def test_stale_v44_seed_never_accepted(self):
        self.ready()
        self.ident("pin", ATTEMPT)
        for n in ("10_loaded_mvid.txt", "10_seed_output_verified.txt", "10_seed_attempt.txt"):
            shutil.copyfile(self.arc/n, self.i/n)
        self.ident("seal", ok=False)
        self.ident("target", ok=False)


    def analyzer_mirror(self):
        self.ready()
        # Resume at the real step 10 after a synthetic successful step 9.
        self.generated_receipts()
        for p in self.i.glob("10_*"):
            p.unlink()
        put(self.i/"v45.progress",PIN+"-1218-retained 9\n")
        job = self.i / "install_fe.sh"
        put(job,job.read_text().replace("bash "+str(self.b/"unavailable")+"\n","bash guard\n"))
        put(self.b/"guard","exit 1\n")
        put(self.b/"install_1216/ntlog_count.ps1","template")
        put(self.h/"reconcile.sh",'''[[ $* == 'RETAINED_ACCOUNT 2026-12-18' ]] || exit 9
echo account >> events
echo "profile: RETAINED_ACCOUNT 2026-12-18"
echo "new executions 0, new orders 0"
echo "view: DEMO orders 12, executions 7, cash 50542.70"
echo "RESULT: RECONCILED"
''')
        put(self.h/"recovery.py",'print("sealed")\n')
        put(self.h/"box_ps.sh","cat install_fe/archive_v44_20261217/10_eval_base_ntlog_count.txt\n")
        t=self.b/"unavailable/a7"
        put(t.parent/"mask.py","import sys\nsys.stdout.write(sys.stdin.read())\n")
        put(t/"job.sh",r'''case ${1##*/} in
 output_clear.py|output_read.py)
   [[ $1 == "$PWD/install_fe/outclear/${1##*/}" && -s $1 ]] || exit 9
   echo "${1##*/}" >> output_jobs ;;
esac
case ${1##*/} in
 open_output.py) echo "output windows: [open]" ;;
 output_clear.py) echo "window handle: 1"; echo "OUTPUT CLEARED" ;;
 output_read.py)
   echo "window handle: 1"; echo "chars 83, 'FastEval50K v' lines 1"
   echo "LINE $BANNER"; echo "OUTPUT READ" ;;
 start_runner.py) echo runner >> events; echo "runner started, pid 1" ;;
 *) grep -qx sealed "$1" || exit 9; echo state >> events; echo 'DEMO files now: 5'; echo "RETAINED R3 VERIFIED" ;;
esac
echo "[exit 0]"
''')
        put(t/"put.sh",'cp "$1" current\n')
        put(t/"get.sh",r'''case "$1" in
 *.csv) cp install_fe/archive_v44_20261217/10_eval_base.csv "$2" ;;
 */meta.json) python3 -c 'import json
q=json.load(open("current"))[0]
q.update(status="ok")
print(json.dumps(q))' > "$2" ;;
 *) echo "$BANNER" > "$2" ;;
esac
''')
        put(t/"run.sh",'echo "PROGRESS done=1 of 1"; echo "alive after wait: 0"\n')
        put(self.i/"check_meta.py",'''import sys
print("PASS exactly one build line in the run's output: FastEval50K v45, module "+sys.argv[6][:8]+", Calculate=OnBarClose")
print("META: OK")
''')
        put(self.b/"compare_full.py",'''from hashlib import sha256
import sys
print("sha256 new "+sha256(open(sys.argv[1],"rb").read()).hexdigest()[:16])
print("RESULT: IDENTICAL")
''')
        self.env["BANNER"]=BANNER.strip()
        return ("bash",job,"--retained-calibration","10")

    def test_actual_analyzer_and_post_install(self):
        cmd=self.analyzer_mirror()
        output=self.call(*cmd)
        self.assertEqual(output.count("loaded module id seeded"),1)
        self.assertIn("INSTALL 1218 DONE",output)
        self.assertEqual((self.b/"events").read_text().splitlines(),["account","state","runner","runner","account","state"])
        self.assertEqual((self.b/"output_jobs").read_text().splitlines(), ["output_clear.py", "output_read.py"] * 2)
        self.assertEqual(self.ident("seed").strip(),MVID)
        self.call(*cmd,ok=False)

    def test_analyzer_wrong_banner_interrupted_and_retry(self):
        cmd=self.analyzer_mirror()
        self.call(*cmd,BANNER=BANNER.strip().replace("v45","v44"),ok=False)
        attempt=(self.i/"10_seed_attempt.txt").read_bytes()
        self.assertFalse((self.i/"10_loaded_mvid.txt").exists())
        self.call(*cmd,ok=False)
        self.assertEqual((self.i/"10_seed_attempt.txt").read_bytes(),attempt)
        self.assertEqual((self.b/"events").read_text().count("runner"),1)

    def test_launch_once_and_late_refusal(self):
        put(self.b/"bin/sleep","#!/bin/bash\nexit 0\n")
        (self.b/"bin/sleep").chmod(0o700)
        put(self.i/"install_fe.sh",'echo "$*" >> dispatch; echo "installer"\n')
        cmd=("bash",self.i/"launch_fe.sh","--retained-calibration")
        self.call(*cmd)
        log=self.i/"install_run_20261218_160515.log"
        self.assertEqual(log.read_text(),"installer\n")
        self.call(*cmd,ok=False)
        self.call(*cmd,CLOCK="2026-12-18 16:49:59",ok=False)
        self.assertEqual((self.b/"dispatch").read_text(),"--retained-calibration\n")


if __name__ == "__main__":
    unittest.main(verbosity=2)
