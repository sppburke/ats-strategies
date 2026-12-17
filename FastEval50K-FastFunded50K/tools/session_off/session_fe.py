"""Local controller for the two supervised FastEval50K DEMO row operations."""
from datetime import datetime, timedelta
import fcntl
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
from uuid import uuid4
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from cal_fe.cal_eval import FLAGS, parse_sr, parse_tf, utc
from ord_fe.slots import after_guard

H = HERE.parent / "rehearsal_fe"
GUARD = "/mnt/data/orderflox-research/box/guard.sh"
JOB = "/mnt/data/orderflox-research/box/a7/job.sh"
MASK = "/mnt/data/orderflox-research/playback/mask.py"
CT = ZoneInfo("America/Chicago")
INSPECTION = "INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off"
KILL_GRACE = 5
MASK_LIMIT = 30
SCAN_LIMIT = 650
MASK_BOUND = MASK_LIMIT + KILL_GRACE


class Stop(Exception):
    """Only fixed messages and local step labels may reach the terminal."""


def require(condition, reason):
    if not condition:
        raise Stop(reason)


def field(lines, prefix):
    matches = [line for line in lines if line.lstrip().startswith(prefix)]
    require(len(matches) == 1, "missing or ambiguous " + prefix.rstrip(": "))
    return matches[0]


# Keep decimals (including fractional seconds), ISO dates/times and hex IDs.
# A trailing period in a diagnostic does not make a number a decimal.
LABEL = re.compile(rb"(DEMO|Playback|Sim)[0-9]+", re.I)
NUMBER = re.compile(
    rb"\b[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\b"
    rb"|(?:run=|log\.sha256=|FP[LS][0-9]+_)(?:[0-9a-f]{32}|[0-9a-f]{64})\b"
    rb"|(?<![a-z0-9])(?<![0-9]\.)([0-9]{5,})(?![a-z0-9]|\.[0-9])", re.I)


def redact(data):
    data = LABEL.sub(rb"\1", data)
    return NUMBER.sub(lambda m: b"[redacted]" if m[1] else m[0], data)


def clear_interval(seconds):
    start = datetime.now(CT)
    # Check every touched CT minute, including the final partial minute.
    for minute in range((start.second + seconds) // 60 + 1):
        at = datetime.fromtimestamp(start.timestamp() + 60 * minute, CT)
        require(after_guard(at) == at and not (at.date().isoformat() == "2026-12-14"
                and (at.hour, at.minute) <= (6, 40)), "guard window overlaps step")


def private_launcher():
    # The installed wrapper suppresses the pipeline status. Adapt only our
    # private copy, retaining cleanup and refusing a changed transport layout.
    source = Path(JOB).read_text()
    pipeline = r'A7_TIMEOUT=$((wait + 60)) "$S/a7/run.sh" "$S/a7/.wait_${name}.ps1" 2>&1 | grep -v "CLIXML\|<Objs"'
    move = 'Move-Item -Force '
    require("set -euo pipefail\n" in source and source.count(pipeline + " || true\n") == 1
            and source.count(move) == 1, "unexpected job wrapper")
    # If both the transport and grep failed, report the transport status.
    failure = ' || { status=("${PIPESTATUS[@]}"); rc=$((status[0] ? status[0] : status[1])); }\n'
    source = source.replace(pipeline + " || true\n", "rc=0\n" + pipeline + failure)
    # Use put.sh and run.sh alongside JOB, independent of the old scratch
    # directory. Keep the wait script with the private job until cleanup.
    source, count = re.subn(r"(?m)^S=.*$", lambda m: "S=" + shlex.quote(str(Path(JOB).parent.parent)), source)
    require(count == 1, "unexpected job directory")
    source = source.replace('"$S/a7/.wait_${name}.ps1"', '"$1.wait.ps1"')
    # Never consume a pre-existing result, even if a name collision occurs.
    check = (r'if ((Test-Path "C:\\ats\\outbox\\${name}.done") -or '
             r'(Test-Path "C:\\ats\\outbox\\${name}.log")) { exit 4 }')
    return source.replace(move, check + "\n" + move) + '\nexit "$rc"\n'


class Session:
    def __init__(self, folder, mode, tag):
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)
        self.tag = tag
        self.prefix = f"{tag}_{mode}"
        require(not any(self.folder.glob(self.prefix + "_*.txt")), "existing receipts for this tag")

    def receipt(self, step):
        return self.folder / f"{self.prefix}_{step}.txt"

    def run(self, step, seconds, *command, guard=False):
        # Reserve before dispatch. Never replace a receipt, even after a STOP.
        with self.receipt(step).open("xb") as out:
            proc = subprocess.run(["timeout", "-k", str(KILL_GRACE), str(seconds), *command],
                                  stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT)
            out.write(f"command exit {proc.returncode}\n".encode())
            raw = proc.stdout.replace(b"\r", b"")
            if step == "state":  # Same PowerShell framing filter as box_ps.sh.
                raw = b"\n".join(s for s in raw.split(b"\n") if b"<Objs" not in s and not s.startswith(b"#< CLIXML"))
            mask = subprocess.run(["timeout", "-k", str(KILL_GRACE), str(MASK_LIMIT), sys.executable, "-IB", MASK],
                                  input=raw, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE)
            if mask.returncode or mask.stderr:
                out.write(f"mask failed (exit {mask.returncode}), output withheld\n".encode())
                raise Stop(step + " masking failed")
            data = redact(mask.stdout) if proc.stdout else b""
            out.write(data)

        if guard:
            require(proc.returncode != 0, "guard window")
            require(proc.returncode == 1 and not proc.stdout, "guard check failed")
            return
        lines = [s for s in data.decode().split("\n") if s.strip()]
        require(proc.returncode == 0, step + " command failed")
        failures = ("STOP:", "[job.sh] still running", "NOT VERIFIED:", "Traceback ")
        require(lines and not any(s.lstrip().startswith(failures) for s in lines),
                step + " incomplete or failed")
        return lines

    def box(self, step, seconds, *command, reserve=0):
        self.run("guard_" + step, 10, "bash", GUARD, guard=True)
        clear_interval(max(seconds + KILL_GRACE + MASK_BOUND, reserve))
        return self.run(step, seconds, *command)

    def job(self, step, name, seconds=300, reserve=0):
        source = (H / name).read_bytes()
        require(source.partition(b"\n")[0] == f"# timeout={seconds}".encode(), step + " job header")
        with tempfile.TemporaryDirectory() as tmp:
            # job.sh incorporates only the basename in the remote job name.
            script = Path(tmp) / f"{Path(name).stem}_{uuid4().hex}.py"
            script.write_bytes(source)
            launcher = Path(tmp) / "job.sh"
            launcher.write_text(private_launcher())
            # Include transport headroom as in ord_fe/controller.py.
            lines = self.box(step, SCAN_LIMIT if seconds == 570 else 330,
                             "bash", launcher, script, str(seconds), reserve=max(seconds + 159, reserve))
        require(lines[-1] == "[exit 0]" and sum(s.count("[exit ") for s in lines) == 1,
                step + " job not confirmed")
        return lines

    def flat(self, step):
        lines = self.job(step, "tabs_full.py")
        require(field(lines, "RESULT:") == "RESULT: COMPLETE", step + " account view unresolved")
        field(lines, "SUMMARY:")
        view, _ = parse_tf(self.receipt(step), strict=True)
        require(view and not view["nonterm"] and not view["pos"]
                and not any(s.lstrip().startswith(("POSITION:", "NON-TERMINAL:")) for s in lines),
                step + " position, working order or uncertain account view")

    def stopped(self):
        # One strict guard and one receipt writer. Request the full log with
        # empty SINCE, as in box_ps.sh, without its second permissive guard.
        source = (H / "state_read.ps1").read_bytes()
        require(source.count(b"__SINCE__") == 1, "unexpected state reader")
        with tempfile.TemporaryDirectory() as tmp:
            reader = Path(tmp) / f"state_read_{uuid4().hex}.ps1"
            reader.write_bytes(source.replace(b"__SINCE__", b""))
            lines = self.box("state", 120, "env", "A7_TIMEOUT=90", "bash", Path(JOB).with_name("run.sh"), reader)
        state = self.receipt("state")
        kv, _ = parse_sr(state)
        keys = [s.partition("=")[0] for s in lines if s.startswith(("hb1.", "hb2.", "nowUtc", "log."))]
        require(kv and len(keys) == len(set(keys)), "incomplete or ambiguous state read")
        first, second = utc(kv["nowUtc"]), utc(kv["nowUtc2"])
        require(second - first >= timedelta(seconds=7), "invalid box times")
        require(all(kv["hb1." + k] == kv["hb2." + k] for k in ("run", "dispatchUtc", "lastCompletedAuditUtc") + FLAGS),
                "heartbeat still changing")
        dispatch, audit = utc(kv["hb1.dispatchUtc"]), utc(kv["hb1.lastCompletedAuditUtc"])
        require(max(dispatch, audit) <= first + timedelta(seconds=2)
                and (kv["hb1.completed"] != "True" or dispatch <= audit), "invalid frozen heartbeat")
        lines = self.run("runs", 30, sys.executable, "-IB", H / "runs_check.py", state)
        verdict = field(lines, "ALL RUNS")
        require(lines[-1] == verdict and re.fullmatch(r"ALL RUNS STOPPED(?: \([1-9]\d* runs\))?", verdict),
                "runs not confirmed stopped")

    def inspect(self):
        lines = self.job("inspect", "fp_3_inspect_off.py", 570)
        require(field(lines, "INSPECTION OK") == INSPECTION, "disabled row not confirmed")

    def off(self):
        self.flat("before")
        # Reserve the post-disable mask, guard (including its mask) and inspection
        # before committing to the pair. The inspection also gets a fresh guard.
        reserve = SCAN_LIMIT + KILL_GRACE + MASK_BOUND + 10 + KILL_GRACE + MASK_BOUND + 570 + 159
        lines = self.job("disable", "fp_4_disable.py", 570, reserve=reserve)
        require(sum(line in ("DEMO off", "DEMO already off") for line in lines) == 1
                and field(lines, "DEMO final observed state:") == "DEMO final observed state: False"
                and field(lines, "enabled accounts:") == "enabled accounts: []", "disable not confirmed")
        self.inspect()
        lines = self.run("confirm", 10, "bash", HERE / "confirm_off.sh", self.tag,
                         self.receipt("disable"), self.receipt("inspect"))
        require(lines == [INSPECTION, "ROW OFF: " + self.tag], "disable not confirmed")
        self.stopped()
        self.flat("after")
        with self.receipt("result").open("x") as out:
            out.write(f"command exit 0\nSESSION OFF OK: {self.tag}\n")

    def remove(self):
        self.inspect()
        self.stopped()
        self.flat("before")
        lines = self.job("remove", "fp_5_remove_old_remove.py")
        require(field(lines, "other DEMO rows:") == "other DEMO rows: [('VORB Open', 'MNQ MAR27', False)]"
                and field(lines, "RESULT:") == "RESULT: old DEMO FastEval50K row removed; "
                "rows 271 -> 270; every other row unchanged and off", "removal not confirmed")
        lines = self.job("check", "fp_5_remove_old_check.py")
        inventory = re.fullmatch(r"DEMO inventory: \[\(([1-9]\d*), 'VORB Open', 'MNQ MAR27', False\)\]",
                                 field(lines, "DEMO inventory:"))
        require(inventory and int(inventory[1]) <= 270
                and field(lines, "DEMO FastEval50K rows:") == "DEMO FastEval50K rows: 0 | rows 270"
                and field(lines, "enabled accounts:") == "enabled accounts: []",
                "unexpected rows after removal")


def main():
    os.umask(0o077)
    require(len(sys.argv) == 4, "expected evidence directory and tag")
    mode, folder, tag = sys.argv[1:]
    require(mode in ("off", "remove") and folder and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}", tag)
            and redact(tag.encode()) == tag.encode() and not tag.isdigit(), "invalid arguments")
    # Serialize both operations even if the caller uses different evidence folders.
    with open(__file__) as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        session = Session(folder, mode, tag)
        if mode == "off":
            session.off()
            print("SESSION OFF OK: " + tag)
        else:
            session.remove()
            print("ROW REMOVED OK: " + tag)


if __name__ == "__main__":
    try:
        main()
    except Stop as exc:
        print("STOP: " + str(exc))
        sys.exit(1)
    except (OSError, ValueError, subprocess.SubprocessError):
        print("STOP: busy, invalid evidence or local command failure")
        sys.exit(1)
