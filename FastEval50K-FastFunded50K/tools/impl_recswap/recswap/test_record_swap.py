"""Offline only. Private copies, synthetic B7/B8, fake desktop, local PowerShell."""
import base64
import datetime as dt
from decimal import Decimal
import hashlib
import os
from pathlib import Path
import re
import select
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
BOT = HERE.parents[1]
sys.path.insert(0, str(BOT / "impl_recrec"))
import test_verify_record_recovery as fixtures

TAG = "cal_recovery_20261218"
STEM = "DEMO" + "76309152"
NOW = int(dt.datetime(2026, 12, 18, 22, 15, tzinfo=dt.timezone.utc).timestamp())
SUCCESS = """VERDICT PLAN: PASS
GRID CLEAR | ALL RUNS STOPPED | SWITCH ABSENT
ARCHIVE AND SWAP VERIFIED
VERDICT RECORD_RECOVERY: PASS
"""

# Only the grid adapter is fake. The read-only SQLite lookup, scan, row tests,
# enlargement, restoration and both reference digests are the generated job.
GRID = '''
class Grid:
    count = 270
    def __init__(self, cc): pass
    def move(self, percent): return percent
    def check(self, position, count): pass
    def indices(self): return set(range(269 if os.getenv("ROW") == "short" else 270))
    def cell(self, index, name):
        return STRATEGY if index == 1 and os.getenv("ROW") == "other" else "Playback strategy"
    def read(self, index):
        fault = os.getenv("ROW")
        if index == 0:
            name = STRATEGY if fault == "disabled" else "VORB Open"
            return Row(index, ACCOUNT, name, "MNQ MAR27", False), None
        state = {"on": True, "unknown": None}.get(fault, False)
        return Row(index, "Playback", "", "", state), None

def cell_text(cell): return cell
'''

JOB = r'''
set -eu
[[ $(head -1 "$1") == "# timeout=$2" && $2 == 300 ]] || exit 1
case $1 in
    "$HOME"/*/rows.py)
        echo rows >> "$HOME/calls"
        ! grep -Eq '^def (remove|audit|current|_run)\(' "$1" || exit 1
        rc=0
        python3 -B "$1" || rc=$?
        case $FAULT in
            grid_noise) echo "PRIVATE $STEM.txt";;
            grid_timeout) echo '[job.sh] still running';;
            grid_duplicate) echo '[exit 0]';;
            grid_noexit) exit 0;;
        esac
        echo
        echo "[exit $rc]";;
    "$HOME"/*/tabs_full.py)
        echo tabs >> "$HOME/calls"
        cat "$HOME/tabs"
        if [[ $FAULT == tabs_noise ]]; then echo 'PRIVATE'; fi;;
    *) exit 1;;
esac
'''

# Reuse one local pwsh for the suite. Each payload gets its own script scope.
HOST = r'''
$base = $env:HOME
function StubClock { [DateTimeOffset]::FromUnixTimeSeconds([long]$env:CLOCK) }
function AssertHeld($name){
    try{$probe=[IO.File]::Open($name,'Open','ReadWrite','None')}
    catch [IO.IOException]{return}
    $probe.Dispose()
    throw "missing lock"
}
[Console]::WriteLine("ready")
while(![IO.File]::Exists("$base/end")){
    if(![IO.File]::Exists("$base/request")){Start-Sleep -Milliseconds 10;continue}
    $dir,$env:CLOCK,$env:BUSY = [IO.File]::ReadAllLines("$base/request")
    [IO.File]::Delete("$base/request")
    $env:HOME=$env:USERPROFILE=$dir
    $env:DOCS="$dir/Documents"
    $global:LASTEXITCODE=0
    $busy=$null
    try{
        if($env:BUSY){$busy=[IO.File]::Open($env:BUSY,'Open','ReadWrite','None')}
        & "$dir/payload.ps1" > "$dir/out" 2>&1
        $rc=[string]$LASTEXITCODE
    }catch{$rc='1'}finally{if($busy){$busy.Dispose()}}
    [IO.File]::WriteAllText("$base/rc.tmp",$rc)
    [IO.File]::Move("$base/rc.tmp","$base/rc")
}
'''

BOX = r'''
set -euo pipefail
cd "$HOME"
busy=
edit=
clock=$NOW
case "$1" in
 */record_swap_fe.ps1)
    [[ $2 == 60 ]] || exit 90
    if [[ $3 == CHECK ]]; then
        kind=check
        edit=${CHECK_EDIT:-}
        clock=${CHECK_TIME:-$NOW}
    else
        kind=swap
        clock=${WRITE_TIME:-$((NOW+10))}
        proof=$3
        case $FAULT in
            bad_old|bad_new|bad_tag|bad_value)
                IFS=: read -r tag ts old new lg hb c m <<< "$proof"
                zero=$(printf '%064d' 0)
                case $FAULT in
                    bad_old) old=$zero;;
                    bad_new) new=$zero;;
                    bad_tag) tag=other;;
                    bad_value) m=17;;
                esac
                set -- "$1" "$2" "$tag:$ts:$old:$new:$lg:$hb:$c:$m";;
            no_proof) set -- "$1" "$2" "";;
            lock|manual.gate) busy="$SRC/$STEM.$FAULT";;
            record) echo change >> "$SRC/$STEM.txt";;
            log) echo change >> "$SRC/$STEM.log";;
            hb) echo change >> "$SRC/$STEM.txt.heartbeat";;
            manual) touch "$SRC/$STEM.manual";;
            late_link) ln "$SRC/$STEM.txt" "$HOME/alias";;
            second) touch "$SRC/${STEM}2.log";;
        esac
    fi;;
 */state_read.ps1)
    [[ -z $3 && $2 == 90 ]] || exit 91
    kind=read
    edit=${STATE_EDIT:-}
    if grep -qx swap calls; then
        clock=$((NOW+20))
        edit=${POST_EDIT:-}
    fi;;
 *) exit 92;;
esac
echo "$kind" >> calls
sed "s/__SINCE__/$3/" "$1" > payload.ps1
if [[ $kind == swap ]]; then
    case "$FAULT" in
        copy) sed -i '/::Copy(/a [IO.File]::AppendAllText($y,"bad")' payload.ps1;;
        readback) sed -i '/::Replace(/a [IO.File]::AppendAllText($r,"bad")' payload.ps1;;
        temp) sed -i '/Flush(/a [IO.File]::AppendAllText($q,"bad")' payload.ps1;;
        both) sed -i '/::Copy(\|::Replace(/a AssertHeld "$x.lock";AssertHeld "$x.manual.gate"' payload.ps1;;
    esac
fi
printf '%s\n' "$HOME" "$clock" "$busy" > "$BASE/request.tmp"
mv "$BASE/request.tmp" "$BASE/request"
while [[ ! -f "$BASE/rc" ]]; do sleep 0.01; done
rc=$(cat "$BASE/rc")
mv "$BASE/rc" "$HOME/rc"
if [[ $kind != read ]]; then cat out >> raw; fi
tr -d '\r' < out | python3 -IB "$HOME/tools/playback/mask.py" | sed -E 's/DEMO[0-9]+/DEMO/g' | sed "$edit"
if [[ $kind == swap && $FAULT == noisy ]]; then echo "STOP: PRIVATE $STEM.txt"; fi
exit "$rc"
'''


class RecordSwap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory(dir=HERE)
        cls.addClassCleanup(temp.cleanup)
        cls.base = Path(temp.name)
        stub = cls.base / "host.ps1"
        stub.write_text(HOST)
        dotnet = os.getenv("DOTNET_ROOT", str(Path.home() / ".dotnet-sdk"))
        env = dict(PATH=dotnet + os.pathsep + os.environ["PATH"], HOME=temp.name, TMPDIR=temp.name,
                   DOTNET_ROOT=dotnet, DOTNET_CLI_TELEMETRY_OPTOUT="1",
                   POWERSHELL_TELEMETRY_OPTOUT="1", POWERSHELL_UPDATECHECK="Off")
        ps = subprocess.Popen([Path.home() / ".local/pwsh/pwsh", "-NoLogo", "-NonInteractive",
                               "-NoProfile", "-File", stub], cwd=temp.name, env=env,
                              stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        cls.addClassCleanup(ps.stdout.close)
        cls.addClassCleanup(ps.wait, timeout=15)
        cls.addClassCleanup((cls.base / "end").touch)
        if not select.select([ps.stdout], [], [], 150)[0] or ps.stdout.readline().strip() != b"ready":
            raise RuntimeError("offline PowerShell stub did not start")

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=self.base)
        self.addCleanup(tmp.cleanup)
        self.root = root = Path(tmp.name)
        self.bot = bot = root / "project/bot"
        self.swap = swap = bot / "impl_recswap/recswap"
        self.h = h = bot / "rehearsal_fe"
        self.nt = nt = root / "Documents/NinjaTrader 8"
        self.src = nt / "FastEval50K"
        self.record = self.src / (STEM + ".txt")
        self.dest = nt / "FastEval50K_archive" / TAG
        self.backup = self.dest / (STEM + ".txt.marked")
        self.b8 = root / "2026-12-08-per-future/reports/R149_cal_evidence.md"
        tools = root / "tools"
        for folder in [swap, h, bot / "impl_recrec", bot / "cal_fe/tools", self.b8.parent, tools / "box/a7",
                       tools / "playback", self.src, nt / "db", root / "tmp"]:
            folder.mkdir(parents=True)
        with sqlite3.connect(nt / "db/NinjaTrader.sqlite") as db:
            db.execute("CREATE TABLE Accounts(Name, DisplayName)")
            db.execute("INSERT INTO Accounts VALUES (?,?)", (STEM, STEM))
        db.close()
        for name in ("runs_check.py", "log_grammar.py", "fp_5_remove_old_check.py", "state_read.ps1"):
            shutil.copyfile(BOT / "rehearsal_fe" / name, h / name)
        for name in ("impl_recrec/verify_record_recovery.py", "cal_fe/tools/state_eval.py", "cal_fe/tools/log_grammar.py"):
            shutil.copyfile(BOT / name, bot / name)
        self.checker = bot / "impl_recrec/verify_record_recovery.py"
        self.launch = swap / "record_swap_fe.sh"
        wrapper = (HERE / self.launch.name).read_text().replace("/mnt/data/orderflox-research", str(tools))
        wrapper = wrapper.replace("dt.datetime.now(ct)",
                                  'dt.datetime.fromisoformat(__import__("os").environ["GUARD_CT"]).replace(tzinfo=ct)')
        self.assertNotIn('Path("/mnt/data/orderflox-research")', wrapper)
        (h / "box_ps.sh").write_text(BOX)
        (h / "tabs_full.py").write_text("# timeout=300\nraise RuntimeError\n")
        reader = h / "fp_5_remove_old_check.py"
        src = reader.read_text()
        reader.write_text(src[:src.index("class Grid:")] + GRID + src[src.index("def scan("):])
        # Replace the delay in the generated job, preserving the window calls.
        self.launch.write_text(wrapper.replace("time.sleep(1.5)", "time.sleep(0)"))
        (root / "ntui.py").write_text("class CC:\n    handle=7\n    def set_focus(self): pass\n"
                                      "def control_center(): return CC()\n")
        (root / "win32gui.py").write_text("""
import os
def GetWindowRect(h): return (10,20,810,620)
def MoveWindow(h,x,y,w,hh,repaint):
    with open(os.path.join(os.environ["HOME"],"window"),"a") as f:
        print(h,x,y,w,hh,file=f)
""")
        (tools / "box/a7/job.sh").write_text(JOB)
        (tools / "box/guard.sh").write_text("""
echo guard >> "$HOME/guards"
if [[ $(wc -l < "$HOME/guards") == "$WHEN" ]]; then
    if [[ $FAULT == guard_noise ]]; then echo "PRIVATE"; fi
    exit "$GUARD"
fi
exit 1
""")
        (tools / "playback/mask.py").write_text("""
import os,sys
if os.environ['FAULT'] == 'mask': sys.exit(1)
for line in sys.stdin: print(line.replace("PRIVATE","masked"),end="")
""")
        self.mover = swap / "record_swap_fe.ps1"
        for source, dest in ((h / "state_read.ps1", h / "state_read.ps1"), (HERE / self.mover.name, self.mover)):
            ps = source.read_text().replace("[Environment]::GetFolderPath('MyDocuments')", "$env:DOCS")
            clock = "(StubClock)"
            ps = ps.replace("[DateTimeOffset]::UtcNow", clock).replace("[datetime]::UtcNow", clock + ".UtcDateTime")
            ps = ps.replace("[DateTime]::UtcNow", clock + ".UtcDateTime")
            ps = ps.replace("Start-Sleep -Seconds 7", "$env:CLOCK=7+[long]$env:CLOCK")
            dest.write_text(ps)
        if self._testMethodName == "test_loss_execution_fees":
            self.case(p_out=Decimal("26490"), closer="Stop loss", cash_only_debit=Decimal("-1"),
                      include_overnight_timeout_fault=True)
        else:
            self.case()

    def case(self, **kwargs):
        case = fixtures.build_synthetic_case(self.bot / "cal_fe", **kwargs)
        self.run_dir = case["cal_run"]
        self.b8.write_text(case["b8"].read_text())
        (self.root / "tabs").write_bytes(case["post_tf"].read_bytes())
        # Give the mock log real, synthetic on-box identities and its own digest.
        b7 = case["pre_sr"]
        masked = b7.read_text().replace(r"C:\Users\test\Documents\NinjaTrader 8\FastEval50K\DEMO.manual",
                                        str(self.src / "DEMO.manual"))
        logs = "".join(line[5:] + "\n" for line in masked.splitlines() if line.startswith("log: "))
        log = logs.replace("DEMO", STEM).encode()
        b7.write_text(re.sub("log.sha256=[a-f0-9]{64}", "log.sha256=" + hashlib.sha256(log).hexdigest(), masked))
        (self.src / (STEM + ".log")).write_bytes(log)
        (self.src / (STEM + ".txt.heartbeat")).write_text("".join(
            line[4:] + "\n" for line in masked.splitlines() if line.startswith("hb2.")))
        for kind in ("lock", "manual.gate"):
            (self.src / (STEM + "." + kind)).write_text("preserve")
        self.original = "".join(
            line[4:] + "\n" if line.startswith("rec.") else f"account={STEM}\n"
            for line in masked.splitlines() if line.startswith(("rec.", "recmeta.accountMatchesStem="))).encode()
        self.record.write_bytes(self.original)
        self.clean = case["cand_file"].read_bytes().replace(b"DEMO99999999", STEM.encode())

    def snapshot(self, root):
        return {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}

    def invoke(self, tag=TAG, **updates):
        for name in ("guards", "calls", "raw"):
            (self.root / name).write_text("")
        env = dict(PATH=os.environ["PATH"], HOME=str(self.root), BASE=str(self.base), TMPDIR=str(self.root / "tmp"),
                   PYTHONPATH=str(self.root), SRC=str(self.src), STEM=STEM, GUARD_CT="2026-12-18T16:15:00",
                   GUARD="1", WHEN="1", NOW=str(NOW), FAULT="")
        env.update(updates)
        before = self.snapshot(self.run_dir)
        result = subprocess.run(["bash", self.launch, tag], env=env, cwd=self.root, timeout=35,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        self.assertTrue(before == self.snapshot(self.run_dir))
        self.rc, self.output = result.returncode, result.stdout
        calls = self.root / "calls"
        self.calls = calls.read_text().splitlines() if calls.exists() else []
        raw = self.root / "raw"
        private = (STEM, STEM[4:], "PRIVATE", "masked", fixtures.RUN3, fixtures.SIG, "watchdog", ".txt", "heartbeat",
                   "NinjaTrader", ".lock", "manual.gate", "DEMO", str(self.root))
        self.assertFalse(any(x in self.output for x in private))
        if raw.exists():
            self.assertFalse(any(x in raw.read_text() for x in private))
        for receipt in self.swap.glob("receipt-*/*"):   # R157 note 3: receipts stay private too
            self.assertFalse(any(x in receipt.read_text(errors="replace") for x in (STEM, STEM[4:], "PRIVATE")), receipt.name)

    def refused(self, reason, **updates):
        before = self.snapshot(self.nt)
        self.invoke(**updates)
        self.assertNotEqual(self.rc, 0)
        self.assertEqual(self.output.splitlines()[-1], "STOP: " + reason)
        self.assertTrue(before == self.snapshot(self.nt))
        self.assertNotIn("tabs", self.calls)

    def test_normal(self):
        before = self.snapshot(self.nt)
        self.invoke(FAULT="both")
        self.assertEqual(self.rc, 0, self.output)
        self.assertEqual(self.output, SUCCESS)
        self.assertEqual(self.calls, ["rows", "check", "read", "swap", "check", "read", "tabs", "rows"])
        self.assertEqual((self.root / "window").read_text().splitlines(),
                         ["7 0 0 1900 950", "7 10 20 800 600"] * 2)
        before[self.backup.relative_to(self.nt)] = self.original
        before[self.record.relative_to(self.nt)] = self.clean
        self.assertTrue(before == self.snapshot(self.nt))
        self.assertEqual(self.clean.count(b"\n"), 17)
        self.assertTrue(self.clean.endswith(b"pendingDate=\n"))
        self.assertNotIn(b"\r", self.clean)
        self.assertFalse(self.clean.startswith(b"\xef\xbb\xbf"))

    def test_loss_execution_fees(self):
        self.invoke()
        self.assertEqual(self.output, SUCCESS)
        self.assertTrue(self.record.read_bytes() == self.clean)
        self.assertIn(b"confirmedProfit=-21.88\n", self.clean)
        self.assertIn(b"modelProfit=-22\n", self.clean)

    def test_wrong_current_sha(self):
        self.refused("changed", FAULT="bad_old")
        self.assertFalse(self.dest.exists())

    def test_wrong_replacement_sha(self):
        self.refused("replacement", FAULT="bad_new")
        self.assertFalse(self.dest.exists())

    def test_changed_replacement_value(self):
        self.refused("replacement", FAULT="bad_value")
        self.assertFalse(self.dest.exists())

    def test_invalid_proof(self):
        self.refused("proof", FAULT="no_proof")

    def test_tag_inside_proof(self):
        self.refused("proof", FAULT="bad_tag")

    def test_unsafe_or_wrong_tag(self):
        for tag in ("", "../x", TAG + "x", TAG + "'", "DEMO" + "1"):
            self.refused("tag", tag=tag)
            self.assertEqual(self.calls, [])

    def test_archive_collision(self):
        self.dest.mkdir(parents=True)
        self.refused("archive")
        self.assertEqual(list(self.dest.iterdir()), [])

    def test_existing_backup(self):
        self.dest.mkdir(parents=True)
        self.backup.write_text("keep")
        self.refused("archive")

    def test_existing_archive_parent(self):
        self.dest.parent.mkdir()
        (self.dest.parent / "earlier").mkdir()
        self.invoke()
        self.assertEqual(self.output, SUCCESS)
        self.assertTrue((self.dest.parent / "earlier").is_dir())

    def test_held_lock(self):
        self.refused("lock", FAULT="lock")

    def test_held_gate(self):
        self.refused("lock", FAULT="manual.gate")

    def test_manual_before_read(self):
        (self.src / (STEM + ".manual")).touch()
        self.refused("inventory")
        self.assertEqual(self.calls, ["rows", "check"])

    def test_second_stem(self):
        (self.src / (STEM + "0.log")).touch()
        self.refused("inventory")
        self.assertNotIn("read", self.calls)

    def test_missing_gate(self):
        (self.src / (STEM + ".manual.gate")).rename(self.root / "gate")
        self.refused("inventory")

    def test_symlink(self):
        other = self.record.rename(self.root / "private")
        self.record.symlink_to(other)
        self.refused("inventory")
        self.assertNotIn("read", self.calls)

    def test_hard_link(self):
        os.link(self.record, self.root / "alias")
        self.refused("inventory")

    def test_redirected_documents(self):
        docs = self.nt.parent
        target = docs.rename(self.root / "docs")
        docs.symlink_to(target, target_is_directory=True)
        self.refused("paths")
        self.assertNotIn("read", self.calls)

    def test_linked_archive(self):
        self.dest.parent.symlink_to(self.root / "tmp", target_is_directory=True)
        self.refused("paths")
        self.assertFalse(self.dest.exists())

    def late_change(self, fault, reason):
        self.invoke(FAULT=fault)
        self.assertNotEqual(self.rc, 0)
        self.assertTrue(self.output.endswith("STOP: " + reason + "\n"), self.output)
        self.assertEqual(self.calls, ["rows", "check", "read", "swap"])
        self.assertFalse(self.dest.exists())
        if fault != "record":
            self.assertTrue(self.record.read_bytes() == self.original)

    def test_late_record_edit(self):
        self.late_change("record", "changed")

    def test_late_heartbeat_edit(self):
        self.late_change("hb", "changed")

    def test_late_log_edit(self):
        self.late_change("log", "changed")

    def test_late_hard_link(self):
        self.late_change("late_link", "inventory")

    def test_late_manual(self):
        self.late_change("manual", "inventory")

    def test_late_second_stem(self):
        self.late_change("second", "inventory")

    def test_local_guard(self):
        for status in ("0", "2", "127"):
            self.refused("guard", GUARD=status)
            self.assertEqual(self.rc, 7)
            self.assertEqual(self.calls, [])
        self.refused("guard", FAULT="guard_noise")

    def test_guard_lookahead(self):
        for time in ("2026-12-18T06:24:59", "2026-12-18T07:19:00", "2026-12-19T09:50:00"):
            self.refused("guard", GUARD_CT=time)
            self.assertEqual(self.calls, [])

    def test_guard_rechecked(self):
        self.refused("guard", WHEN="5", GUARD="0")
        self.assertEqual(self.calls, ["rows", "check", "read"])

    def test_guard_reserves_post_checks(self):
        self.refused("guard", GUARD_CT="2026-12-18T06:09:00")
        self.assertEqual(self.calls, ["rows", "check", "read"])

    def test_box_guard_endpoints(self):
        for day, hour, minute in ((14, 5, 45), (18, 6, 25), (18, 7, 45), (18, 8, 10), (19, 10, 20)):
            value = dt.datetime(2026, 12, day, hour+6, minute, tzinfo=dt.timezone.utc)
            self.refused("guard", CHECK_TIME=str(int(value.timestamp())))
            self.assertNotIn("read", self.calls)

    def test_box_guard_at_commit(self):
        start = dt.datetime(2026, 12, 18, 12, 24, 55, tzinfo=dt.timezone.utc)
        self.refused("guard", NOW=str(int(start.timestamp())))
        self.assertEqual(self.calls[-1], "swap")

    def test_box_guard_at_commit_point(self):
        # R157 1: the guard window opens between the archive copy and the replace (Sat 19 Dec 10:00 CT).
        window = int(dt.datetime(2026, 12, 19, 16, 0, tzinfo=dt.timezone.utc).timestamp())
        text = self.mover.read_text()
        anchor = "if((Sha $q)-ne $j -or (Sha $r)-ne $o){throw}"
        self.assertEqual(text.count(anchor), 1)
        self.mover.write_text(text.replace(anchor, anchor + ";$env:CLOCK=" + str(window)))
        self.invoke()
        self.assertEqual(self.rc, 7, self.output)
        self.assertEqual(self.output.splitlines()[-1], "STOP: guard")
        self.assertEqual(self.calls[-1], "swap")
        self.assertTrue(self.record.read_bytes() == self.original)
        self.assertTrue(self.backup.read_bytes() == self.original)
        self.assertEqual(len([p for p in self.src.iterdir() if p.is_file()]), 5)

    def test_b8_report_quotes_other_results(self):
        # R157 2: evidence lines quoted in the B8 report body are not verdicts.
        text = self.b8.read_text()
        self.b8.write_text("```\nRESULT: ALL CHECKS PASSED\nRESULT: RECONCILED\nRESULT: COMPLETE\n```\n" + text)
        self.invoke()
        self.assertEqual(self.rc, 0, self.output)
        self.assertEqual(self.output, SUCCESS)

    def test_stale_proof(self):
        self.refused("guard", WRITE_TIME=str(NOW+128))

    def test_future_proof(self):
        self.refused("guard", WRITE_TIME=str(NOW+6))

    def test_row_present(self):
        self.refused("grid", ROW="disabled")
        self.assertEqual(self.calls, ["rows"])
        self.assertEqual((self.root / "window").read_text().splitlines(),
                         ["7 0 0 1900 950", "7 10 20 800 600"])

    def test_grid_fail_closed(self):
        for row in ("other", "on", "unknown", "short"):
            self.refused("grid", ROW=row)
            self.assertNotIn("read", self.calls)

    def test_grid_transport_privacy(self):
        for fault in ("grid_noise", "grid_timeout", "grid_duplicate", "grid_noexit", "mask"):
            self.refused("grid", FAULT=fault)
            self.assertNotIn("read", self.calls)

    def test_runs_not_stopped(self):
        self.refused("shutdown", STATE_EDIT="$s/watchdog stopped/other/")
        self.assertNotIn("swap", self.calls)

    def test_run_report_extra_output(self):
        with (self.h / "runs_check.py").open("a") as f:
            f.write('\nprint("PRIVATE")\n')
        self.refused("shutdown")

    def test_manual_reported(self):
        self.refused("state", STATE_EDIT="s/^files.manual=0/files.manual=1/")

    def test_pre_read_must_be_fresh(self):
        self.refused("state", NOW=str(NOW-86400))

    def test_ambiguous_state(self):
        for edit in ("1a PRIVATE", "$a STOP: PRIVATE", "/^log[.]sha256=/p", "/^log[.]since=/d",
                     "/^record[.]sha256=/d", "/^hb2[.]run=/s/3/4/"):
            self.refused("state", STATE_EDIT=edit)
            self.assertNotIn("swap", self.calls)

    def test_current_record_does_not_match_b7(self):
        self.record.write_bytes(self.original.replace(b"RECOVERY", b""))
        self.refused("state")
        self.assertNotIn("swap", self.calls)

    def test_log_changed_since_b7(self):
        log = self.src / (STEM + ".log")
        log.write_bytes(log.read_bytes().replace(b"18:15", b"18:16").replace(b"00.100", b"00.101"))
        self.refused("state")

    def test_noisy_path_check(self):
        self.refused("paths", CHECK_EDIT="$a PRIVATE")
        self.assertNotIn("read", self.calls)

    def test_b7_failed(self):
        (self.run_dir / "morning_summary.txt").write_text("RESULT: OWNER DECIDES\n")
        self.refused("plan")
        self.assertEqual(self.calls, [])

    def test_b8_failed(self):
        self.b8.write_text("RESULT: NOT VERIFIED: PRIVATE\n")
        self.refused("plan")
        self.assertEqual(self.calls, [])

    def test_plan_output_invalid(self):
        self.checker.write_text("print('VERDICT PLAN: PASS')\nprint('PRIVATE')\n")
        self.refused("plan")
        self.assertEqual(self.calls, [])

    def test_archive_hash_failure(self):
        self.invoke(FAULT="copy")
        self.assertTrue(self.output.endswith("STOP: archive\n"), self.output)
        self.assertTrue(self.record.read_bytes() == self.original)
        self.assertTrue(self.backup.read_bytes() == self.original + b"bad")

    def test_temp_hash_failure(self):
        self.invoke(FAULT="temp")
        self.assertTrue(self.output.endswith("STOP: write\n"), self.output)
        self.assertTrue(self.record.read_bytes() == self.original)
        self.assertTrue(self.backup.read_bytes() == self.original)
        self.assertEqual(len(list(self.src.iterdir())), 5)

    def test_readback_hash_failure(self):
        self.invoke(FAULT="readback")
        self.assertTrue(self.output.endswith("STOP: replace\n"), self.output)
        self.assertTrue(self.backup.read_bytes() == self.original)
        self.assertTrue(self.record.read_bytes() == self.clean + b"bad")

    def post_stop(self, reason, **kwargs):
        self.invoke(**kwargs)
        self.assertNotEqual(self.rc, 0)
        self.assertTrue(self.output.endswith("STOP: " + reason + "\n"), self.output)
        self.assertNotIn("VERDICT RECORD_RECOVERY: PASS", self.output)
        self.assertTrue(self.record.read_bytes() == self.clean and self.backup.read_bytes() == self.original)
        self.assertEqual(self.calls.count("swap"), 1)

    def test_unknown_swap_result_privacy(self):
        self.post_stop("swap unconfirmed", FAULT="noisy")

    def test_post_read_failure(self):
        self.post_stop("state", POST_EDIT="/^rec.status=/s/$/RECOVERY/")

    def test_post_history_failure(self):
        tf = self.root / "tabs"
        tf.write_text(tf.read_text().replace("790001_1", "890001_1"))
        self.post_stop("verification")

    def test_account_cash_mismatch(self):
        tf = self.root / "tabs"
        tf.write_text(tf.read_text().replace("$50,603.20", "$50,600.00"))
        self.post_stop("account view")

    def test_post_job_noise(self):
        self.post_stop("account view", FAULT="tabs_noise")

    def test_noisy_verify(self):
        with self.checker.open("r") as f:
            src = f.read()
        self.checker.write_text(src.replace('print(chk.render("RECORD_RECOVERY"))',
                                            'print(chk.render("RECORD_RECOVERY")); print("PRIVATE")'))
        self.post_stop("verification")

    def test_transport_size(self):
        proof = ":".join([TAG, str(NOW)] + ["f"*64]*4 + ["-9999.99"]*2)
        code = (HERE / self.mover.name).read_text()
        self.assertEqual(code.count("__SINCE__"), 1)
        size = len(base64.b64encode(code.replace("__SINCE__", proof).encode("utf-16le")))
        self.assertLess(size, 8100)
        # Measure the actual generated reader before test-only clock/path edits.
        wrapper = (HERE / "record_swap_fe.sh").read_text()
        builder = wrapper[wrapper.index("def make_jobs("):wrapper.index("def verdict(")]
        namespace = dict(home=BOT / "rehearsal_fe", require=self.assertTrue, keys=[], GRID="")
        exec(builder, namespace)
        _, reader = namespace["make_jobs"](self.root / "tmp", {}, {})
        text = reader.read_text().replace("__SINCE__", "")
        read_size = len(base64.b64encode(text.encode("utf-16le")))
        self.assertLess(read_size, 8100)
        print(f"Transport base64 characters (UTF-16LE)  swap max {size}, state read {read_size}")

if __name__ == "__main__":
    unittest.main()
