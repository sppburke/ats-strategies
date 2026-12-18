"""Local controller for the two supervised FastEval50K DEMO row operations."""
from datetime import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
from uuid import uuid4
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cal_fe.cal_eval import parse_tf
from cal_fe.evidence import (Stop, require, read, field, INSPECTION, FAILURES, job, flat_view,
                             disabled, inspected, heartbeat, stopped, watch, normal,
                             accepted, affirmative)
from ord_fe.slots import after_guard

HERE = Path(__file__).resolve().parent
H = HERE.parent / "rehearsal_fe"
GUARD = "/mnt/data/orderflox-research/box/guard.sh"
JOB = "/mnt/data/orderflox-research/box/a7/job.sh"
MASK = "/mnt/data/orderflox-research/playback/mask.py"
CT = ZoneInfo("America/Chicago")
REPORT = HERE.parent.parents[1] / "2026-12-08-per-future/reports/R149_cal_evidence.md"
KILL_GRACE = 5
MASK_LIMIT = 30
SCAN_LIMIT = 650
MASK_BOUND = MASK_LIMIT + KILL_GRACE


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


def unique(pairs):
    data = dict(pairs)
    require(len(data) == len(pairs), "duplicate evidence key")
    return data


def load(path):
    return json.loads(read(path), object_pairs_hook=unique)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def account_history(masked):
    # Only parse a complete masked view. Never persist its diagnostics or account row.
    with tempfile.NamedTemporaryFile() as tmp:
        tmp.write(LABEL.sub(rb"\1", masked))
        tmp.flush()
        view, _ = parse_tf(tmp.name, strict=True)
    require(view and not view["nonterm"] and not view["pos"], "incomplete history")
    history = {"cash": view["cash"]}
    for key, fields in (
        ("orders", ("Instrument", "Action", "Type", "Quantity", "Limit", "Stop", "State",
                    "Filled", "Avg. price", "Name", "OCO", "Time")),
        ("execs", ("Instrument", "Action", "Quantity", "Price", "Time", "E/X", "Order ID", "Name", "Commission")),
    ):
        rows = history[key] = {}
        for row in view[key]:
            ident = row.get("ID", "")
            if key == "orders":
                require(re.fullmatch(r"[0-9]{6,}", ident), "invalid order ID")
            else:
                oid = row.get("Order ID", "")
                require(oid in history["orders"] and re.fullmatch(oid + r"_[0-9]+", ident), "invalid fill ID")
            require(ident not in rows, "duplicate transaction")
            rows[ident] = {k: row[k] for k in fields if k in row}
    return history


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
    def __init__(self, folder, mode, tag, expected):
        self.folder = Path(folder)
        require(self.folder.is_dir() and not self.folder.is_symlink(), "existing run directory required")
        self.tag = tag
        self.prefix = f"{tag}_{mode}"
        self.mode = mode
        self.history_path = self.folder / f"{self.prefix}_history.json"
        self.views = {}
        self.expected = expected
        if tag.startswith("cal_"):
            require(tag.startswith("cal_b6" if mode == "off" else "cal_m4"), "wrong calibration operation")
        require(self.expected and re.fullmatch("[0-9a-f]{32}", self.expected), "full expected run required")
        self.check_run()
        require(not any(self.folder.glob(self.prefix + "_*")), "existing receipts for this tag")

    def check_run(self):
        require(self.folder.is_dir() and not self.folder.is_symlink(), "invalid run directory")
        if self.tag.startswith("ord_"):
            require(re.fullmatch(r"ord_(?:one|multi)(?:_r[0-9]+)?", self.tag), "wrong ordinary operation")
            pin = load(self.folder / "pin.json")
            require(isinstance(pin, dict) and pin.get("run") == digest(self.expected), "ordinary pin mismatch")
            if self.tag.startswith("ord_one"):
                self.ordinary_day = "2026-12-22" if self.folder.name == "run_20261221_one" else "2026-12-21"
                require(pin["day"] == self.ordinary_day, "wrong ordinary date")
                if self.ordinary_day == "2026-12-22":
                    attempt = load(self.folder / "attempt.json")
                    transition = load(self.folder / "sunday.json")
                    require(transition["day"] == attempt["day"] == self.ordinary_day and
                            pin["attempt"] == digest(attempt) and attempt["transition"] == digest(transition),
                            "wrong Monday fallback")
            else:
                require(self.mode == "off", "multi switch-off only")
            return
        state = watch(self.folder)
        require(state["run"] == self.expected, "watch run mismatch")
        if self.tag.startswith("cal_"):
            normal(state)
            if self.mode == "remove":
                accepted(self.folder, state["run"])
                affirmative(REPORT)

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
            if step in ("state", "prestate"):  # Same PowerShell framing filter as box_ps.sh.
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
        require(lines and not any(s.lstrip().startswith(FAILURES) for s in lines),
                step + " incomplete or failed")
        if step in ("before", "after"):
            self.views[step] = account_history(mask.stdout)
        return lines

    def box(self, step, seconds, *command, reserve=0):
        self.check_run()
        self.run("guard_" + step, 10, "bash", GUARD, guard=True)
        clear_interval(max(seconds + KILL_GRACE + MASK_BOUND, reserve))
        self.check_run()
        if step in ("disable", "remove"):
            sample = "prestate" if step == "disable" else "state"
            heartbeat(self.receipt(sample), self.expected, frozen=step == "remove")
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
        job(lines)
        return lines

    def flat(self, step):
        lines = self.job(step, "tabs_full.py")
        flat_view(self.receipt(step), lines)
        view = self.views[step]
        comparison = dict(run=self.expected, views=self.views, matched=False)
        try:
            if self.tag.startswith("ord_one"):
                from session_off.history import compare_archive
                final = self.folder / (self.ordinary_day + "_midday")
                archive = load(final / "history.before.json")
                report = load(final / "evidence.json")
                require(read(final / "summary.txt") == "ORD OK midday\n" and report["reconciled"] is True
                        and report["archive"] == digest(archive)
                        and archive["manual_ids"] == load(self.folder / "manual_ids.json"),
                        "ORD archive not confirmed")
                compare_archive(view, archive)
                comparison["archive"] = report["archive"]
            previous = self.folder / f"{self.tag}_off_history.json"
            if self.mode == "remove" and previous.exists():
                off = load(previous)
                require(off["run"] == self.expected and off["matched"] is True
                        and off["views"]["after"] == view, "switch-off history mismatch")
            require(view == self.views["before"], "account history changed")
            comparison["matched"] = True
        finally:
            if step == "after" or self.mode == "remove" or not comparison["matched"]:
                with self.history_path.open("x") as out:
                    json.dump(comparison, out, sort_keys=True)
                    out.write("\n")

    def read_state(self, step):
        # One strict guard and one receipt writer. Request the full log with
        # empty SINCE, as in box_ps.sh, without its second permissive guard.
        source = (H / "state_read.ps1").read_bytes()
        require(source.count(b"__SINCE__") == 1, "unexpected state reader")
        with tempfile.TemporaryDirectory() as tmp:
            reader = Path(tmp) / f"state_read_{uuid4().hex}.ps1"
            reader.write_bytes(source.replace(b"__SINCE__", b""))
            self.box(step, 120, "env", "A7_TIMEOUT=90", "bash", Path(JOB).with_name("run.sh"), reader)
        state = self.receipt(step)
        heartbeat(state, self.expected, frozen=step == "state")
        return state

    def stopped(self):
        state = self.read_state("state")
        lines = self.run("runs", 30, sys.executable, "-IB", H / "runs_check.py", state)
        stopped(lines)

    def inspect(self):
        inspected(self.job("inspect", "fp_3_inspect_off.py", 570))

    def off(self):
        self.flat("before")
        # Both live samples must name the independently identified run.
        self.read_state("prestate")
        # Reserve the post-disable mask, guard (including its mask) and inspection
        # before committing to the pair. The inspection also gets a fresh guard.
        reserve = SCAN_LIMIT + KILL_GRACE + MASK_BOUND + 10 + KILL_GRACE + MASK_BOUND + 570 + 159
        lines = self.job("disable", "fp_4_disable.py", 570, reserve=reserve)
        disabled(lines)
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
    require(len(sys.argv) in (4, 5), "expected run directory, tag and full run ID")
    mode, folder, tag, *expected = sys.argv[1:]
    require(mode in ("off", "remove") and folder and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}", tag)
            and redact(tag.encode()) == tag.encode() and not tag.isdigit(), "invalid arguments")
    # Serialize both operations even if the caller uses different evidence folders.
    with open(__file__) as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if not expected:
            # B6, M4 and drill runbooks supply the independent full ID via their saved watch.
            require(re.fullmatch(r"(cal_b6|cal_m4|d1|d2)(?:_r[0-9]+)?", tag), "full expected run required")
            expected = [watch(Path(folder))["run"]]
        session = Session(folder, mode, tag, expected[0])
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
    except (OSError, ValueError, KeyError, TypeError, IndexError, OverflowError, subprocess.SubprocessError):
        print("STOP: busy, invalid evidence or local command failure")
        sys.exit(1)
