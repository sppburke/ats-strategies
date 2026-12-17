"""Offline only. Run the real launcher in a private replica with local transports."""
import base64
import datetime as dt
import difflib
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
BOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import check

TIME = "2026-12-17T12:00:00"
EPOCH = int(dt.datetime.fromisoformat(TIME).replace(tzinfo=ZoneInfo("America/Chicago")).timestamp())
HOST = r"""
$ErrorActionPreference='Stop'
$clock=[DateTimeOffset]::FromUnixTimeSeconds([long]$env:EPOCH)
$fixtureVersion=@{PSVersion=[version]'5.1.26100';PSEdition='Desktop'}
function Get-Process($name){
 if($name -cne 'NinjaTrader'){throw}
 if($env:FAULT -ne 'nt'){123}
}
$global:LASTEXITCODE=0
& $args[0]
exit $LASTEXITCODE
"""
GUARD = r"""
echo check >> "$HOME/guards"
case "$FAULT" in
 busy) exit 0;;
 error) exit 2;;
 newline) echo; exit 1;;
 diagnostic) echo 'PRIVATE DEMO98765432' >&2; exit 1;;
 guard_next) [[ $(wc -l < "$HOME/guards") == 3 ]] && exit 0;;
 guard_cleanup) [[ -s "$HOME/calls" ]] && exit 0;;
esac
exit 1
"""
MASK = """
import os, sys
if os.environ['FAULT'] == 'mask': sys.exit(3)
sys.stdout.write(sys.stdin.read().replace('PRIVATE','MASKED'))
"""
CASES = ("setup", "normal", "wrong-hash", "held-lock", "manual", "cleanup")
SUCCESS = "\n".join(["PS51 PASS guard", "PS51 PASS preflight"] +
                    ["PS51 PASS "+k+"-"+c for k in ("swap", "install") for c in CASES] +
                    ["PS51 ALL PASS", ""])


class Offline(unittest.TestCase):
    def setUp(self):
        run = tempfile.TemporaryDirectory(dir=HERE)
        self.addCleanup(run.cleanup)
        base = self.base = Path(run.name)
        self.bot = base/"bot"
        self.kit = self.bot/"impl_ps51check/ps51check"
        self.kit.mkdir(parents=True)
        for src in [HERE/"run_ps51check.sh", *HERE.glob("*.ps1")]:
            shutil.copyfile(src, self.kit/src.name)
        tools = base/"tools"
        (tools/"box/a7").mkdir(parents=True)
        (tools/"playback").mkdir()
        (tools/"box/guard.sh").write_text(GUARD)
        (tools/"box/a7/run.sh").write_text("exit 99\n")  # preflight file only
        (tools/"playback/mask.py").write_text(MASK)
        (base/"audit").mkdir()
        (base/"canary").mkdir()
        (base/"canary/keep").write_bytes(b"untouched")
        (base/"host.ps1").write_text(HOST)
        shutil.copyfile(HERE/"stub_transport.py", base/"stub.py")
        # No real dispatch file is copied or reachable. Override local paths
        # and clocks in this private launcher only, with no runtime test switch.
        program = (HERE/"check.py").read_text()
        for old, new in [
                (f'TOOLS = Path("{check.TOOLS}")', f'TOOLS = Path("{tools}")'),
                (f'SCRATCH = Path("{check.SCRATCH}")', 'SCRATCH = TOOLS / "box/a7"'),
                ('dt.datetime.now(ZoneInfo("America/Chicago"))',
                 'dt.datetime.fromisoformat(os.environ["CT"]).replace(tzinfo=ZoneInfo("America/Chicago"))'),
                ('str(int(time.time()))', 'os.environ["EPOCH"]')]:
            self.assertEqual(program.count(old), 1)
            program = program.replace(old, new)
        program = program.replace("box_ps.sh", "stub.sh")
        self.assertNotIn("/mnt/data/orderflox-research", program)
        self.assertNotIn("box_ps.sh", program)
        (self.kit/"check.py").write_text(program)
        for kind, (source, transport, _) in check.SOURCES.items():
            target = self.bot / source.relative_to(BOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            stub = self.bot / transport.relative_to(BOT).with_name("stub.sh")
            stub.parent.mkdir()
            stub.write_text('exec python3 -IB "$HOME/stub.py" '+kind+' "$@"\n')
        dotnet = Path.home()/".dotnet-sdk"
        self.env = dict(PATH=f"{dotnet}:{os.environ['PATH']}", HOME=str(base), TMPDIR=str(base),
                        DOTNET_ROOT=str(dotnet), DOTNET_CLI_HOME=str(base), EPOCH=str(EPOCH),
                        PWSH=str(Path.home()/".local/pwsh/pwsh"), DOTNET_CLI_TELEMETRY_OPTOUT="1",
                        POWERSHELL_TELEMETRY_OPTOUT="1", POWERSHELL_UPDATECHECK="Off")

    def invoke(self, fault="", ct=TIME, **extra):
        p = subprocess.run(["bash", self.kit/"run_ps51check.sh"], capture_output=True, text=True,
                           env=dict(self.env, FAULT=fault, CT=ct, **extra), cwd=self.base, timeout=150)
        self.assertEqual(p.stderr, "")
        self.assertEqual((self.base/"canary/keep").read_bytes(), b"untouched")
        self.assertFalse((self.base/"Documents").exists())
        self.assertNotRegex(p.stdout, r"PRIVATE|MASKED|DEMO|Documents|[a-f0-9]{32}")
        self.output = p.stdout
        self.calls = [json.loads(s) for s in (self.base/"calls").read_text().splitlines()] if (self.base/"calls").exists() else []
        self.pending = list(self.kit.glob("pending-*"))
        self.dirs = list((self.base/"ats/tmp/ps51check").glob("*"))
        if fault or ct != TIME or extra:
            self.assertEqual(p.returncode, 1, self.output)
            self.assertTrue(self.output.endswith("PS51 NOT PASSED\n"))
            self.assertIn("PS51 FAIL ", self.output)
        else:
            if p.returncode:
                for path in sorted((self.base/"audit").glob("*.out")):
                    print(path.name, path.read_text()[:500])
            self.assertEqual(p.returncode, 0, self.output)
            self.assertEqual(self.output, SUCCESS)

    def test_both_writers_and_diff(self):
        self.invoke()
        self.assertFalse(self.dirs or self.pending)
        self.assertEqual(len(self.calls), 26)
        self.assertEqual(len(set(c[1] for c in self.calls)), 2)
        self.assertEqual(len((self.base/"guards").read_text().splitlines()), 27)
        print("\nOffline host", subprocess.check_output(
            [self.env["PWSH"], "-NoLogo", "-NoProfile", "-NonInteractive", "-Command",
             "$PSVersionTable.PSVersion.ToString()"], env=self.env, text=True).strip())
        print(self.output, end="")
        marked = "7f79ac664f71c982929a7b82c71242feba987bfc288a7339a8a4e85e187503fa"
        new = dict(swap="09561edb735179c7be9bcba27c379211a46ffcca5bb0b159ed6bf3dd4e7fd85b",
                   install="89a1003deb86f520bae99f5a1fbf4ab0fd2ecf5158243e96a0ec8a009f2039b5")
        self.assertEqual(len(check.OLD.splitlines()), 17)
        self.assertEqual(hashlib.sha256(check.OLD).hexdigest(), marked)
        for kind, (source, _, _) in check.SOURCES.items():
            orig = source.read_bytes()
            calls = [c for c in self.calls if "-"+kind+"-" in c[0]]
            self.assertEqual(len(set(c[1] for c in calls)), 1)
            print(kind, "UTF-16LE base64 lengths", " ".join(f"{s.split('-')[2]}={n}" for s, _, n, _ in calls))
            self.assertTrue(all(0 < c[2] < 8100 for c in calls))
            writers = [c for c in calls if c[0].endswith("writer")]
            self.assertEqual(len(writers), 4)
            proof = writers[0][3]
            self.assertIn(marked, proof)
            self.assertIn(new[kind], proof)
            self.assertEqual([c[3] for c in writers], [proof, proof.replace(marked, "0"*64), proof, proof])
            verifies = [(self.base/"audit"/(s+".out")).read_text() for s, _, _, _ in calls if s.endswith("verify")]
            self.assertEqual(verifies, ["0\nVERIFIED "+h.upper()+"\n" for h in [new[kind], marked, marked, marked]])
            print(kind, "new record SHA-256 verified", new[kind])
            for index, (stem, uid, _, arg) in enumerate(writers):
                audit = self.base/"audit"
                wire = (audit/(stem+".wire")).read_bytes()
                local = (audit/(stem+".ps1")).read_bytes()
                receipt = (audit/(stem+".out")).read_text()
                self.assertEqual(receipt, [f"0\n{kind.upper()} OK\n", "1\nSTOP: changed\n",
                                           "1\nSTOP: lock\n", "1\nSTOP: inventory\n"][index])
                # Undo only the input expressions and the transport's proof.
                # Byte equality includes every LF, quote and guard branch.
                root = ("'C:\\ats\\tmp\\ps51check\\"+uid+"'").encode()
                expr = b"[Environment]::GetFolderPath('MyDocuments')"
                restored = wire.replace(root, b"$env:USERPROFILE").replace(br'"$u\Documents"', expr)
                self.assertEqual(restored.replace(arg.encode(), b"__SINCE__"), orig)
                restored = local.replace(b"$env:SYNTHETIC", b"$env:USERPROFILE").replace(b"$env:DOCS", expr)
                restored = restored.replace(b"$clock.UtcDateTime", b"[datetime]::UtcNow").replace(
                    b"$clock", b"[DateTimeOffset]::UtcNow")
                self.assertEqual(restored.replace(arg.encode(), b"__SINCE__"), orig)
                self.assertEqual(wire.count(root), 1)
                self.assertEqual(wire.count(br'"$u\Documents"'), 1)
                if index == 0:
                    print(source.name, "SHA-256", hashlib.sha256(orig).hexdigest())
                    for body, label in ((wire, "windows"), (local, "offline")):
                        shown = body.replace(arg.encode(), b"__SINCE__").replace(uid.encode(), b"<uuid>")
                        print("".join(difflib.unified_diff(orig.decode().splitlines(True), shown.decode().splitlines(True),
                                                          source.name, label, n=1)), end="")

    def test_guard_requires_empty_streams_and_status_one(self):
        for fault in ("busy", "error", "newline", "diagnostic"):
            self.invoke(fault)
            self.assertIn("PS51 FAIL guard: guard not clear", self.output)
            self.assertFalse(self.calls)

    def test_guard_reserves_all_calls_and_inclusive_minutes(self):
        for t in ("2026-12-17T05:40:00", "2026-12-17T06:45:59", "2026-12-17T07:25:00",
                  "2026-12-17T07:46:00", "2026-12-17T08:30:59", "2026-12-19T09:10:00",
                  "2026-12-19T10:20:59", "2026-12-14T00:01:00"):
            self.invoke(ct=t)
            self.assertIn("PS51 FAIL guard: guard overlap", self.output)
            self.assertFalse(self.calls)

    def test_recheck_before_writer(self):
        self.invoke("guard_next")
        self.assertEqual([c[0] for c in self.calls], ["00-swap-setup", "01-swap-cleanup"])
        self.assertFalse(self.pending)

    def test_cleanup_cannot_override_guard(self):
        self.invoke("guard_cleanup")
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(len(self.pending), 1)
        self.assertIn("PS51 FAIL swap-cleanup: guard not clear", self.output)

    def test_changed_source_never_dispatched(self):
        path = self.bot/"impl_drillrec/drillrec/record_install_drill.ps1"
        path.write_bytes(path.read_bytes()+b"\n")
        self.invoke("changed")
        self.assertFalse(self.calls)
        self.assertIn("payload changed", self.output)

    def test_cap_and_argument_filter(self):
        check.check_size("swap", "s"*3035+"\n", "")
        self.assertEqual(len(base64.b64encode(("s"*3036+"\n").encode("utf-16le"))), 8100)
        with self.assertRaises(check.Failure):
            check.check_size("swap", "s"*3036+"\n", "")
        for kind, arg in (("swap","a/b"), ("install","ABC"), ("install","a:2")):
            with self.assertRaises(check.Failure):
                check.check_size(kind, "__SINCE__\n", arg)

    def test_transport_overrides_disabled(self):
        self.invoke(DRILL_TEST_CT=TIME)
        self.assertFalse(self.calls)

    def test_reject_actual_linux_version(self):
        self.invoke("version")
        self.assertIn("requires Windows PowerShell 5.1", self.output)
        self.assertFalse(self.dirs)

    def test_marker_prevents_unowned_cleanup(self):
        self.invoke("owner")
        self.assertIn("PS51 FAIL swap-cleanup", self.output)
        self.assertEqual(len(self.pending), 1)
        self.assertEqual((self.dirs[0]/"owner").read_text(), "different")

    def test_cleanup_rejects_directory_link(self):
        self.invoke("link")
        self.assertIn("PS51 FAIL swap-cleanup", self.output)
        self.assertTrue((self.dirs[0]/"unexpected").is_symlink())
        self.assertEqual(len(self.pending), 1)

    def test_interrupt_waits_for_inflight_transport(self):
        class Interrupted:
            attempts = 0
            def communicate(self):
                self.attempts += 1
                if self.attempts == 1:
                    raise KeyboardInterrupt
                return b"", b""
        proc = Interrupted()
        with self.assertRaisesRegex(check.Failure, "interrupted"):
            check.response(proc, "SEEDED")
        self.assertEqual(proc.attempts, 2)

    def test_lost_cleanup_is_not_a_pass(self):
        self.invoke("lost_cleanup")
        self.assertEqual(len(self.pending), 1)
        self.assertFalse(self.dirs)
        self.assertIn("PS51 FAIL swap-cleanup", self.output)

    def test_errors_and_cleanup(self):
        for fault, case in [("mask","setup"), ("noise","normal"), ("stderr","normal"),
                            ("archive","normal"), ("corrupt","normal"),
                            ("false_exit","wrong-hash"), ("changed_sidecar","wrong-hash")]:
            with self.subTest(fault=fault):
                self.invoke(fault)
                self.assertIn("PS51 FAIL swap-"+case, self.output)
                self.assertTrue(self.calls[-1][0].endswith("-cleanup"))
                if fault == "corrupt":
                    self.assertIn("record hash mismatch", self.output)
                self.assertFalse(self.dirs)
                if fault != "mask":
                    self.assertFalse(self.pending)
                    self.assertIn("PS51 PASS swap-cleanup", self.output)
                for pending in self.pending:
                    pending.unlink()


if __name__ == "__main__":
    unittest.main(verbosity=2)
