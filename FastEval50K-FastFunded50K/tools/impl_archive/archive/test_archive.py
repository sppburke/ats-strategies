"""Offline integration tests. Only copies with local transports and a fake home run."""
import base64
import datetime as dt
import os
from pathlib import Path
import select
import shutil
import sqlite3
import subprocess
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
BOT = HERE.parents[1]
TAG = "v43_1216"
STEM = "DEMO" + "7654321"  # synthetic fixture only
RUN = "a" * 32
START = f"2026-12-16 17:00:00.000 watchdog started, heartbeat {STEM}.txt.heartbeat, run={RUN}\n"
STOP = f"2026-12-16 17:10:00.000 watchdog stopped, recovery required=False , stateOk=True, validated=True, run={RUN}\n"
NOW = int(dt.datetime(2026, 12, 17, 20, tzinfo=dt.timezone.utc).timestamp())
EXTRA_LOG = STEM + "0.log"  # covered by the same privacy assertions

# The UI adapter only. The job still reads the fake SQLite DB (mode=ro),
# scans the grid and makes its own decision. No UI library is loaded.
GRID = '''
class Grid:
    count = 2
    def __init__(self, cc): pass
    def move(self, pct): return pct
    def check(self, pos, count): pass
    def indices(self): return {0, 1}
    def cell(self, index, name): return STRATEGY
    def read(self, index):
        status = os.environ.get("ROW")
        if index == 1 and status == "other_account":
            return Row(index, "Other", "", "", True), None
        enabled = {"on": True, "unknown": None, "unrelated": True}.get(status, False)
        name = STRATEGY if index == 0 and status != "removed" else "Other"
        if status == "unrelated": name = "Other"
        return Row(index, ACCOUNT, name, "MNQ MAR27", enabled if index == 0 else False), None

def cell_text(cell): return cell
'''

JOB = r'''
set -eu
case "$1" in
  "$TMPDIR"/*/rows.py) kind=rows ;;
  "$HOME"/bot/install_fe/12_state_check.py) kind=post ;;
  *) exit 90 ;;
esac
echo "$kind" >> "$HOME/calls"
[[ $(head -1 "$1") == "# timeout=$2" ]] || exit 91
rc=0
if [[ $kind == post && -n ${INVENTORY:-} ]]; then
    echo "FastPass50K: $INVENTORY"
fi
python3 -B "$1" || rc=$?
if [[ $kind == post ]]; then
    case "$FAULT" in
        timeout) echo '[job.sh] still running' ;;
        exit) rc=1 ;;
        missing) exit 0 ;;
        pipeline) echo '[exit 0]'; exit 6 ;;
    esac
fi
echo "[exit $rc]"
'''

# One local PowerShell for the suite. Startup on Linux can block on drive
# discovery. Each request runs in its own script scope with a fake home.
HOST = r'''
# Simulate a Windows hidden file on Linux. Only -Force sees it.
function Get-ChildItem($LiteralPath, [switch]$Force) {
    Microsoft.PowerShell.Management\Get-ChildItem -LiteralPath $LiteralPath -Force:$Force |
        Where-Object { $Force -or $env:FAULT -ne 'hidden' -or $_.Name -ne $env:EXTRA_LOG }
}
[Console]::WriteLine('ready')
while ($null -ne ($dir = [Console]::ReadLine())) {
    $env:HOME = $dir
    $env:USERPROFILE = $dir
    $env:CLOCK = [Console]::ReadLine()
    $env:FAULT = [Console]::ReadLine()
    $env:LOCK = [Console]::ReadLine()
    $env:DOCS = if ($env:FAULT -eq 'redirected') { "$dir/redirected" } else { "$dir/Documents" }
    $global:LASTEXITCODE = 0
    try {
        & "$dir/payload.ps1" > "$dir/out" 2>&1
        [Console]::WriteLine([string]$LASTEXITCODE)
    } catch {
        [Console]::WriteLine('1')
    }
}
'''

# Match box_ps.sh's literal substitution and both masks. These two pipes
# go only to HOST above. No box credentials or production transports.
BOX = r'''
set -euo pipefail
case "$1" in
    "$HOME"/bot/rehearsal_fe/state_read.ps1)
        echo read >> "$HOME/calls"
        [[ -z $3 && $2 == 90 ]] || exit 92
        edit=${STATE_EDIT:-}
        export CLOCK=$READ_TIME ;;
    "$HOME"/bot/impl_archive/archive/archive_state_fe.ps1)
        [[ $2 == 60 ]] || exit 93
        export CLOCK=$MOVE_TIME
        if [[ $3 == CHECK ]]; then
            echo check >> "$HOME/checks"
            edit=${CHECK_EDIT:-}
            if [[ $FAULT == held ]]; then export FAULT=; fi
        else
            echo move >> "$HOME/calls"
            edit=${MOVE_EDIT:-}
            if [[ $FAULT == proof ]]; then set -- "$1" "$2" ""; fi
            if [[ $FAULT == changed ]]; then echo change >> "$LOG"; fi
            if [[ $FAULT == late_link ]]; then ln "$LOG" "$HOME/alias"; fi
        fi ;;
    *) exit 94 ;;
esac
sed "s/__SINCE__/$3/" "$1" > "$HOME/payload.ps1"
printf '%s\n' "$HOME" "$CLOCK" "$FAULT" "$LOCK" >&"$PS_IN"
read -r -t 20 rc <&"$PS_OUT"
tr -d '\r' < "$HOME/out" | python3 -I "$HOME/tools/playback/mask.py" | sed -E 's/DEMO[0-9]+/DEMO/g' | sed "$edit"
if [[ $2 == 60 && $3 != CHECK && $FAULT == noisy ]]; then echo 'PRIVATE.txt'; fi
exit "$rc"
'''


class Archive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        stub = Path(temp.name) / "host.ps1"
        stub.write_text(HOST)
        pwsh = shutil.which("pwsh") or str(Path.home() / ".local/pwsh/pwsh")
        dotnet = os.getenv("DOTNET_ROOT", str(Path.home() / ".dotnet-sdk"))
        env = dict(PATH=dotnet + os.pathsep + os.environ["PATH"], HOME=temp.name, TMPDIR=temp.name,
                   DOTNET_ROOT=dotnet, DOTNET_CLI_TELEMETRY_OPTOUT="1", EXTRA_LOG=EXTRA_LOG,
                   POWERSHELL_TELEMETRY_OPTOUT="1", POWERSHELL_UPDATECHECK="Off")
        ps = subprocess.Popen([pwsh, "-NoLogo", "-NonInteractive", "-NoProfile", "-File", stub],
                              cwd=temp.name, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        cls.addClassCleanup(ps.stdout.close)
        cls.addClassCleanup(ps.wait, timeout=15)
        cls.addClassCleanup(ps.stdin.close)
        if not select.select([ps.stdout], [], [], 180)[0] or ps.stdout.readline().strip() != b"ready":
            raise RuntimeError("offline PowerShell stub did not start")
        cls.pipes = ps.stdin.fileno(), ps.stdout.fileno()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = root = Path(tmp.name)
        self.bot = bot = root / "bot"
        self.arc = arc = bot / "impl_archive/archive"
        h = bot / "rehearsal_fe"
        self.nt = nt = root / "Documents/NinjaTrader 8"
        self.src = nt / "FastEval50K"
        self.dest = nt / "FastEval50K_archive" / TAG
        self.log = self.src / (STEM + ".log")
        tools = root / "tools"
        for folder in [arc, h, bot / "install_fe", tools / "box/a7", tools / "playback",
                       self.src, nt / "db", nt / "FastPass50K", root / "tmp"]:
            folder.mkdir(parents=True)
        with sqlite3.connect(nt / "db/NinjaTrader.sqlite") as db:
            db.execute("CREATE TABLE Accounts(Name, DisplayName)")
            db.execute("INSERT INTO Accounts VALUES (?,?)", (STEM, STEM))
        db.close()
        (nt / "FastPass50K" / (STEM + ".PRIVATE")).write_text("other")
        for suffix in (".txt", ".lock", ".manual", ".manual.gate", ".txt.heartbeat"):
            (self.src / (STEM + suffix)).write_text("run=" + RUN + "\n")
        self.log.write_text(START + STOP)
        (self.src / "DEMO.PRIVATE").touch()
        (self.src / "demo.manual").touch()
        (self.src / "Other").mkdir()
        (self.src / "Other" / (STEM + ".lock")).touch()
        (self.src / "prefixDEMO.txt").touch()
        (self.src / "DEMOx.txt").touch()
        self.before = self.snapshot()

        self.launch = arc / "archive_state_fe.sh"
        wrapper = (HERE / self.launch.name).read_text()
        wrapper = wrapper.replace("/mnt/data/orderflox-research", '"$HOME/tools"')
        wrapper = wrapper.replace("dt.datetime.now(ct)", 'dt.datetime.fromisoformat(__import__("os").environ["GUARD_CT"]).replace(tzinfo=ct)')
        self.assertNotIn("/mnt/data/", wrapper)
        self.launch.write_text(wrapper)
        for name in ["runs_check.py", "log_grammar.py", "fp_5_remove_old_check.py", "state_read.ps1",
                     "install_fe/12_state_check.py"]:
            rel = name if "/" in name else "rehearsal_fe/" + name
            shutil.copyfile(BOT / rel, bot / rel)
        reader = h / "fp_5_remove_old_check.py"
        code = reader.read_text()
        reader.write_text(code[:code.index("class Grid:")] + GRID + code[code.index("def scan("):])
        (root / "ntui.py").write_text("class _CC:\n    handle = 7\n    def set_focus(self): pass\n"
                                      "def control_center(): return _CC()\n")
        (root / "win32gui.py").write_text(
            "import os\n"
            "def GetWindowRect(h): return (10, 20, 810, 620)\n"
            "def MoveWindow(h, x, y, w, hh, repaint):\n"
            "    open(os.path.join(os.environ['HOME'], 'window'), 'a').write('%d %d %d %d %d\\n' % (h, x, y, w, hh))\n")
        (tools / "box/a7/job.sh").write_text(JOB)
        (tools / "box/guard.sh").write_text('''
echo guard >> "$HOME/guards"
if [[ $(wc -l < "$HOME/guards") == "$WHEN" ]]; then exit "$GUARD"; fi
exit 1
''')
        (tools / "playback/mask.py").write_text('''
import os, sys
if os.environ["FAULT"] == "mask": sys.exit(1)
for line in sys.stdin: print(line.replace("PRIVATE", "masked"), end="")
''')
        (h / "box_ps.sh").write_text(BOX)
        for source, dest in [(h / "state_read.ps1", h), (HERE / "archive_state_fe.ps1", arc)]:
            ps = source.read_text()
            docs = "[Environment]::GetFolderPath('MyDocuments')"
            self.assertIn(docs, ps)
            ps = ps.replace(docs, '$env:DOCS').replace("Start-Sleep -Seconds 7", "")
            clock = "([DateTimeOffset]::FromUnixTimeSeconds([long]$env:CLOCK))"
            ps = ps.replace("[DateTime]::UtcNow", clock + ".UtcDateTime").replace("[DateTimeOffset]::UtcNow", clock)
            if dest == arc:
                ps = """if($env:FAULT -eq 'held'){
 $busy=[IO.File]::Open($env:LOCK,'Open','ReadWrite','None')
}
""" + ps
            (dest / source.name).write_text(ps)

    def snapshot(self):
        return {p.relative_to(self.nt): p.read_bytes() for p in self.nt.rglob("*") if p.is_file()}

    def invoke(self, tag=TAG, **changes):
        env = dict(PATH=os.environ["PATH"], HOME=str(self.root),
                   PS_IN=str(self.pipes[0]), PS_OUT=str(self.pipes[1]),
                   TMPDIR=str(self.root / "tmp"), PYTHONPATH=str(self.root),
                   GUARD_CT="2026-12-17T14:00:00",
                   GUARD="1", WHEN="1", MOVE_TIME=str(NOW), READ_TIME=str(NOW),
                   LOG=str(self.log), LOCK=str(self.src / (STEM + ".lock")), FAULT="")
        env.update(changes)
        res = subprocess.run(["bash", self.launch, tag], cwd=self.root, env=env, pass_fds=self.pipes, timeout=50,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        self.assertFalse(any(s in res.stdout for s in ("7654321", "PRIVATE", "masked", "watchdog", RUN, "FastPass50K:")))
        self.output = res.stdout
        self.rc = res.returncode
        calls = self.root / "calls"
        self.calls = calls.read_text().splitlines() if calls.exists() else []
        if "move" in self.calls:
            raw = (self.root / "out").read_text()
            self.assertFalse(any(s in raw for s in (STEM, "7654321", "PRIVATE", "DEMO.", "demo.manual")))

    def refused(self, **kwargs):
        self.invoke(**kwargs)
        self.assertNotEqual(self.rc, 0)
        self.assertRegex(self.output, r"^STOP: [^\n]+\n$")
        self.assertNotIn("post", self.calls)
        self.assertFalse(self.dest.exists())
        self.assertTrue(self.before == self.snapshot())

    def test_window_enlarged_and_restored(self):
        # Found live 16 Dec: the grid check must enlarge the Control Center as the reader's run() does.
        self.invoke()
        self.assertEqual(self.rc, 0, self.output)
        self.assertEqual((self.root / "window").read_text().splitlines(), ["7 0 0 1900 950", "7 10 20 800 600"])

    def test_window_restored_on_refusal(self):
        self.refused(ROW="on")
        self.assertEqual((self.root / "window").read_text().splitlines(), ["7 0 0 1900 950", "7 10 20 800 600"])

    def test_move(self):
        self.invoke()
        self.assertEqual(self.rc, 0, self.output)
        self.assertEqual(self.calls, ["rows", "read", "move", "post"])
        self.assertEqual(self.output, ".txt 1\n.log 1\n.lock 1\n.manual 2\n.gate 1\n.heartbeat 1\n"
                         f"ARCHIVED 8 files to FastEval50K_archive\\{TAG}\nDEMO files now: 0\n")
        expected = {}
        for path, data in self.before.items():
            if path.parent == Path("FastEval50K") and path.name.startswith((STEM + ".", "DEMO.", "demo.")):
                path = self.dest.relative_to(self.nt) / path.name
            expected[path] = data
        self.assertTrue(expected == self.snapshot())

    def test_held_lock(self):
        self.refused(FAULT="held")
        self.assertEqual(self.output, "STOP: lock\n")

    def test_second_lock_held(self):
        extra = self.src / "DEMO.lock"
        extra.touch()
        self.before = self.snapshot()
        self.refused(FAULT="held", LOCK=str(extra))
        self.assertEqual(self.output, "STOP: lock\n")

    def test_enabled_or_unknown(self):
        for status in ("on", "other_account", "unknown"):
            with self.subTest(status=status):
                self.refused(ROW=status)
                self.assertNotIn("read", self.calls)

    def test_unrelated_strategy(self):
        self.invoke(ROW="unrelated")
        self.assertEqual(self.rc, 0)

    def test_existing_tag(self):
        self.dest.mkdir(parents=True)
        (self.dest / "unchanged").touch()
        self.before = self.snapshot()
        self.invoke(ROW="removed")
        self.assertNotEqual(self.rc, 0)
        self.assertEqual(self.output, "STOP: destination exists\n")
        self.assertTrue(self.snapshot() == self.before)

    def test_unstopped(self):
        self.log.write_text(START)
        self.before = self.snapshot()
        self.refused()
        self.assertEqual(self.calls, ["rows", "read"])
        self.assertEqual(self.output, "STOP: runs not verified stopped\n")

    def test_guard(self):
        self.refused(GUARD="0")
        self.assertEqual(self.calls, [])
        self.assertEqual(self.rc, 7)

    def test_guard_error(self):
        self.refused(GUARD="2")
        self.assertEqual(self.calls, [])

    def test_guard_rechecked(self):
        self.refused(GUARD="0", WHEN="3")
        self.assertEqual(self.calls, ["rows", "read"])

    def test_guard_lookahead(self):
        self.refused(GUARD_CT="2026-12-17T06:24:59")
        self.assertEqual(self.calls, [])

    def test_box_guard(self):
        for day, hour, minute in [(17, 6, 25), (17, 7, 45), (17, 8, 10), (19, 10, 20)]:
            with self.subTest(day=day, hour=hour, minute=minute):
                time = str(int(dt.datetime(2026, 12, day, hour+6, minute, tzinfo=dt.timezone.utc).timestamp()))
                self.refused(READ_TIME=time, MOVE_TIME=time)
                self.assertEqual(self.output, "STOP: guard or stale read\n")

    def test_missing_proof(self):
        self.refused(FAULT="proof")
        self.assertEqual(self.output, "STOP: proof\n")

    def test_stale_read(self):
        self.refused(READ_TIME=str(NOW - 121))
        self.assertEqual(self.output, "STOP: guard or stale read\n")

    def test_log_changed(self):
        self.invoke(FAULT="changed")
        self.assertNotEqual(self.rc, 0)
        self.assertEqual(self.output, "STOP: log\n")
        self.assertFalse(self.dest.exists())

    def extra_log(self, name, **kwargs):
        (self.src / name).write_text(START.replace(RUN, "b" * 32))
        self.before = self.snapshot()
        self.refused(**kwargs)

    def test_extra_numbered_log(self):
        self.extra_log(EXTRA_LOG)

    def test_extra_unnumbered_log(self):
        self.extra_log("DEMO.log")

    def test_extra_hidden_log(self):
        self.extra_log(EXTRA_LOG, FAULT="hidden")

    def before_read(self, **kwargs):
        self.before = self.snapshot()
        self.refused(**kwargs)
        self.assertEqual(self.calls, ["rows"])
        self.assertTrue((self.root / "checks").is_file())

    def test_redirected_documents(self):
        # Leave step 12's DB in place but move the source to the shell folder.
        self.nt = self.root / "redirected/NinjaTrader 8"
        self.nt.mkdir(parents=True)
        self.src = self.src.rename(self.nt / "FastEval50K")
        self.dest = self.nt / "FastEval50K_archive" / TAG
        self.before_read(FAULT="redirected")

    def test_linked_documents(self):
        docs = self.nt.parent
        target = docs.rename(self.root / "target")
        docs.symlink_to(target, target_is_directory=True)
        self.before_read()

    def test_hard_link_before_read(self):
        os.link(self.log, self.root / "alias")
        self.before_read()

    def test_symlink_before_read(self):
        target = self.log.rename(self.root / "target")
        self.log.symlink_to(target)
        self.before_read()

    def test_hard_link_after_read(self):
        self.refused(FAULT="late_link")
        self.assertEqual(self.calls, ["rows", "read", "move"])

    def test_noisy_precheck(self):
        self.before_read(CHECK_EDIT="$a PRIVATE")

    def test_trailing_state_stop(self):
        self.refused(STATE_EDIT="$a STOP: PRIVATE")

    def test_unexpected_state_field(self):
        self.refused(STATE_EDIT="1a unknown=PRIVATE")

    def test_duplicate_log_count(self):
        self.refused(STATE_EDIT="/^log[.]count=/a log.count=0")

    def test_duplicate_heartbeat_run(self):
        self.refused(STATE_EDIT="/^hb2[.]run=/a hb2.run=" + "b" * 32)

    def test_conflicting_heartbeat_samples(self):
        self.refused(STATE_EDIT="/^hb1[.]run=/s/" + RUN + "/" + "b" * 32 + "/")

    def test_missing_since(self):
        self.refused(STATE_EDIT="/^log[.]since=/d")

    def test_duplicate_since(self):
        self.refused(STATE_EDIT="/^log[.]since=/p")

    def run_report_fault(self, edit):
        # Filter the private checker's output, preserving its exit status.
        code = self.launch.read_text()
        call = 'python3 -IB "$H/runs_check.py" /dev/stdin 2>&1'
        self.assertIn(call, code)
        self.launch.write_text(code.replace(call, call + " | sed '" + edit + "'"))
        self.refused()

    def test_wrong_run_total(self):
        self.run_report_fault("s/(1 runs)/(2 runs)/")

    def test_missing_run_report(self):
        self.run_report_fault("/^run /d")

    def test_invalid_run_report(self):
        self.run_report_fault("s/^run .*/STOP: PRIVATE/")

    def test_bad_tags(self):
        for tag in ("../x", "CON", "", TAG + "/x", STEM, "v1_1234'"):
            self.refused(tag=tag)
            self.assertEqual(self.calls, [])

    def test_matching_directory(self):
        (self.src / "DEMO.dir").mkdir()
        self.refused()
        self.assertEqual(self.output, "STOP: ambiguous state\n")

    def test_redirected_archive(self):
        self.dest.parent.symlink_to(self.nt / "FastPass50K", target_is_directory=True)
        self.refused()
        self.assertEqual(self.output, "STOP: paths\n")

    def test_mask_error(self):
        self.refused(FAULT="mask")
        self.assertEqual(self.calls, ["rows"])

    def test_unexpected_output(self):
        self.invoke(FAULT="noisy")
        self.assertNotEqual(self.rc, 0)
        self.assertTrue(self.output.startswith("STOP:"))

    def bad_inventory(self, line):
        self.invoke(INVENTORY=line)
        self.assertNotEqual(self.rc, 0)
        self.assertEqual(self.output, "STOP: files moved but step 12 did not confirm zero\n")
        self.assertTrue(self.dest.exists())

    def test_inventory_prefix_only(self):
        self.bad_inventory("STOP: PRIVATE")

    def test_inventory_wrong_name(self):
        self.bad_inventory("PRIVATE.log 3 bytes")

    def test_inventory_bad_size(self):
        self.bad_inventory("DEMO.log unknown bytes")

    def test_inventory_trailing_text(self):
        self.bad_inventory("DEMO.txt.heartbeat 3 bytes PRIVATE")

    def bad_counts(self, edit):
        self.invoke(MOVE_EDIT=edit)
        self.assertNotEqual(self.rc, 0)
        self.assertEqual(self.output, "STOP: archive response unconfirmed, inspect both folders\n")
        self.assertNotIn("post", self.calls)
        self.assertTrue(self.dest.exists())

    def test_no_counts(self):
        self.bad_counts("/^[.]/d; s/ARCHIVED 8/ARCHIVED 1/")

    def test_missing_txt_count(self):
        self.bad_counts("/^[.]txt /d")

    def test_missing_log_count(self):
        self.bad_counts("/^[.]log /d")

    def test_missing_lock_count(self):
        self.bad_counts("/^[.]lock /d")

    def test_repeated_count(self):
        self.bad_counts("/^[.]gate /p")

    def test_unordered_counts(self):
        self.bad_counts("s/^[.]gate /.swap /; s/^[.]heartbeat /.gate /; s/^[.]swap /.heartbeat /")

    def test_excess_subtotal(self):
        self.bad_counts("s/ARCHIVED 8/ARCHIVED 6/")

    def test_step12_evidence(self):
        for fault in ("timeout", "missing", "pipeline", "exit"):
            with self.subTest(fault=fault):
                self.invoke(FAULT=fault, ROW="removed")
                self.assertNotEqual(self.rc, 0)
                self.assertEqual(self.output, "STOP: files moved but step 12 did not confirm zero\n")
                self.assertTrue(self.dest.exists())
                for file in self.dest.iterdir():
                    file.rename(self.src / file.name)
                self.dest.rmdir()

    def test_size_with_longest_proof(self):
        ps = (HERE / "archive_state_fe.ps1").read_text()
        self.assertEqual(ps.count("__SINCE__"), 1)
        proof = "v123456_1216:OFF:STOPPED:1234567890:" + "a" * 64
        self.assertLess(len(base64.b64encode(ps.replace("__SINCE__", proof).encode("utf-16-le"))), 8100)


if __name__ == "__main__":
    unittest.main()
