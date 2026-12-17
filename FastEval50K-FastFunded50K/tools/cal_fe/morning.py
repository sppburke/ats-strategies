"""B7 evening checks and Friday's guarded fallback. No row or order actions."""
import ctypes
from datetime import datetime, timedelta
import fcntl
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from uuid import uuid4
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cal_fe.check_env import settings
from cal_fe.evidence import (Stop, require, read, field, PASS, FAILURES, INSPECTION, job,
                             flat_view, disabled, inspected, heartbeat, stopped, watch, normal, accepted, cal_detail)
from ord_fe.slots import after_guard
from session_off.session_fe import redact

CT = ZoneInfo("America/Chicago")
BOX = Path("/mnt/data/orderflox-research/box")
MASK = "/mnt/data/orderflox-research/playback/mask.py"
FIND = BOX / "watch/findings"
PYTHON = [sys.executable, "-IB"]
FAILED = "RESULT: OWNER DECIDES"


class Deferred(Exception):
    pass


def now():
    return datetime.now(CT)


def fallback(t, seconds=0):
    return (t.date().isoformat() == "2026-12-18"
            and t.replace(hour=8, minute=40, second=0, microsecond=0) <= t
            and t + timedelta(seconds=seconds) <= t.replace(hour=17, minute=50, second=0, microsecond=0))


def finding(kind, message):
    FIND.mkdir(parents=True, exist_ok=True)
    stamp = now()
    name = f"FINDING_calm_{stamp:%H%M%S}_{uuid4().hex}_{kind}"
    (FIND / name).write_text(f"{stamp:%F %T} CT calibration morning: {message}\n")


def guard(seconds, poll):
    try:
        p = subprocess.run(["bash", BOX / "guard.sh"], capture_output=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        raise Deferred("guard unavailable") from None
    if p.returncode != 1 or p.stdout or p.stderr:
        raise Deferred("guard blocked or not silent")
    start = now()
    if poll and not fallback(start, seconds):
        raise Deferred("insufficient Friday time")
    # Include the final partial minute, transport headroom and timeout kill grace.
    for minute in range((start.second + seconds) // 60 + 1):
        t = datetime.fromtimestamp(start.timestamp() + minute * 60, CT)
        if after_guard(t) != t:
            raise Deferred("outside clear interval")


def remote(path, poll, limit, *args, desktop=False, evidence=None):
    env = os.environ.copy()
    if evidence:
        env["CAL_EVIDENCE_DIR"] = str(evidence)
    reserve = limit + 10
    if desktop or evidence:
        reserve = max(reserve, (int(args[-1]) if desktop else 300) + 159)
    guard(reserve, poll)
    p = subprocess.run(["timeout", "-k", "5", str(limit), "bash", *args],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
    data = p.stdout
    if desktop:
        masked = subprocess.run([*PYTHON, MASK], input=data.replace(b"\r", b""),
                                capture_output=True, timeout=30)
        require(not masked.returncode and not masked.stderr, "mask failed")
        data = re.sub(rb"DEMO[0-9]+", b"DEMO", masked.stdout)
    path.write_bytes(data)
    return p.returncode


def lines(path):
    return [s for s in read(path).splitlines() if s.strip()]


def runs_check(h, path, save=None):
    p = subprocess.run([*PYTHON, h / "runs_check.py", path], capture_output=True, timeout=30)
    if save:
        save.write_bytes(p.stdout + p.stderr)
    require(not p.returncode and not p.stderr, "runs_check FAILED")
    # Apply the session's masking before comparing its receipt, including
    # all-numeric run prefixes. The full run has already matched both samples.
    result = redact(p.stdout).decode().splitlines()
    stopped(result)
    return result


def b6(folder, run, h):
    emergency = folder / "cal_b6_emergency.txt"
    if emergency.exists() and read(emergency) == f"B6 EMERGENCY RESOLVED: {run}\n":
        return "recorded emergency resolution"
    # Even a single guard file from a later attempt supersedes an older success.
    attempts = {}
    for path in folder.glob("cal_b6*_off_*.txt"):
        m = re.fullmatch(r"(cal_b6(?:_r([1-9][0-9]*))?)_off_.*\.txt", path.name)
        require(m and m[2] != "1", "invalid B6 tag")
        attempts[int(m[2] or 1)] = m[1]
    require(attempts, "no B6 receipts")
    tag = attempts[max(attempts)]

    def receipt(step):
        return folder / f"{tag}_off_{step}.txt"

    def output(step):
        data = read(receipt(step))
        require(data.startswith("command exit 0\n") and data.count("command exit ") == 1, "B6 command failed")
        body = [line for line in data.splitlines()[1:] if line.strip()]
        require(body and not any(s.lstrip().startswith(FAILURES) for s in body), "failed B6 step")
        return body

    require(read(receipt("result")) == f"command exit 0\nSESSION OFF OK: {tag}\n"
            and read(receipt("confirm")) == f"command exit 0\n{INSPECTION}\nROW OFF: {tag}\n",
            "B6 result not confirmed")
    for step in ("before", "prestate", "disable", "inspect", "state", "after"):
        require(read(receipt("guard_" + step)) == "command exit 1\n", "invalid B6 guard")
        data = output(step)
        if step in ("prestate", "state"):
            kv = heartbeat(receipt(step), run, frozen=step == "state")
            if step == "state":
                require(kv.get("log.since") == "", "incomplete B6 log")
                require(output("runs") == runs_check(h, receipt(step)), "B6 runs verdict mismatch")
        elif step in ("before", "after"):
            flat_view(receipt(step), data)
        else:
            job(data)
            (disabled if step == "disable" else inspected)(data)
    return "SESSION OFF OK: " + tag


def detail(attempt, short):
    name = field(lines(short), "evidence: ").removeprefix("evidence: ")
    full = Path(name)
    require(full.parent == attempt and re.fullmatch(r"(?:1217|1218)_reconcile_CAL_[0-9]{6}_[0-9]+\.txt", full.name)
            and list(attempt.glob("*_reconcile_CAL_*.txt")) == [full], "invalid CAL evidence path")
    data = lines(full)
    cal_detail(data)
    require(field(lines(short), "RESULT:") == "RESULT: RECONCILED"
            and all(s in data for s in lines(short) if not s.startswith("evidence: ")), "CAL receipt incomplete")
    return full


def checks(folder, attempt, env, state, poll):
    h, ch = Path(env["H"]), Path(env["CH"])
    run, day = state["run"], env["DAY"]
    hold = (state.get("hold") or {}).get("code", "-")
    end = (state.get("end") or "-").split(":")[0].replace(" ", "_")
    if poll:
        probe = attempt / "poll.txt"
        if remote(probe, poll, 120, h / "box_ps.sh", h / "state_read.ps1", "90", ""):
            raise Deferred("poll read failed")
        try:
            heartbeat(probe, run)
            runs_check(h, probe, attempt / "poll.runs_check.txt")
        except Stop:
            if now().hour in (12, 16) and now().minute < 10:
                finding("REMINDER", "stop not verified, report in the session and ask the owner with options")
            raise Deferred("stop not verified")

    stamp = now().strftime("%H%M%S")
    out = [f"calibration morning checks {now():%F %T} CT, run {run}, watch end: {end}, hold: {hold}"]
    ok = True
    try:
        normal(state)
    except Stop:
        ok = False

    inspection = attempt / f"morning_inspect_{stamp}.txt"
    try:
        require(not remote(inspection, poll, 650, BOX / "a7/job.sh", h / "fp_3_inspect_off.py", "570",
                           desktop=True), "inspection failed")
        job(lines(inspection))
        inspected(lines(inspection))
        out.append("row off: INSPECTION OK")
    except Stop:
        out.append("row inspection FAILED")
        ok = False

    final = attempt / f"morning_sr_{stamp}_final.txt"
    if remote(final, poll, 120, h / "box_ps.sh", h / "state_read.ps1", "90", ""):
        out.append("final state read FAILED")
        ok = False
    else:
        route = "emergency" if hold != "-" else "r3"
        p = subprocess.run([*PYTHON, ch / "state_eval.py", "stopped", final, "--day", day, "--run", run,
                            "--expect-recovery", str(bool(state.get("entry"))), "--route", route],
                           capture_output=True, timeout=120)
        verdict = Path(str(final) + ".stopped.txt")
        verdict.write_bytes(p.stdout + p.stderr)
        try:
            heartbeat(final, run)
            require(not p.returncode and not p.stderr and field(lines(verdict), "VERDICT ") ==
                    f"VERDICT stopped: PASS | run {run}", "stopped check failed")
            out.append(f"stopped: VERDICT stopped: PASS | run {run}")
        except Stop:
            ok = False
            out.append("stopped, recovery unresolved" if p.returncode == 3 else "stopped check FAILED")
        try:
            runs_check(h, final, Path(str(final) + ".runs_check.txt"))
            out.append("ALL RUNS STOPPED")
        except Stop:
            ok = False
            out.append("runs_check FAILED")
        if [s for s in lines(final) if s.startswith("files.manual=")] != ["files.manual=0"]:
            ok = False
            out.append("manual switch present or unknown")

    view = attempt / f"morning_tf_{stamp}.txt"
    try:
        require(not remote(view, poll, 330, BOX / "a7/job.sh", h / "tabs_full.py", "300", desktop=True),
                "account read failed")
        out.append("account: " + flat_view(view, lines(view)))
    except Stop:
        ok = False
        out.append("NOT FLAT or account view unresolved. Stop and ask the owner in the session with options.")

    if state.get("entry"):
        cash = state.get("entry_cash")
        short = attempt / f"morning_reconcile_{stamp}.txt"
        try:
            require(not remote(short, poll, 410, ch / "reconcile.sh", "CAL", day,
                               "-" if cash is None else f"{cash:.2f}", run, evidence=attempt),
                    "CAL failed")
            full = detail(attempt, short)
            out.append(f"CAL reconciliation: RECONCILED (evidence: {folder / full.name})")
        except Stop:
            out.append("CAL reconciliation FAILED or unresolved")
            ok = False
    else:
        out.append("no entry: no CAL reconciliation")
    try:
        out.append("B6: " + b6(folder, run, h))
    except (Stop, OSError, ValueError, subprocess.SubprocessError):
        out.append("B6 unresolved or evidence incomplete. Stop and follow Emergency.")
        ok = False
    (attempt / "morning_summary.txt").write_text("\n".join(out + [PASS if ok else FAILED]) + "\n")
    require(ok, "checks failed")
    accepted(attempt, run)


def publish(folder, attempt):
    # The consumers reject symlinks and glob the run root. Build a complete
    # sibling on the same filesystem, retaining the lock inode across exchange.
    for pattern in ("morning_sr_*_final.txt", "morning_tf_*.txt", "morning_reconcile_*.txt",
                    "*_reconcile_CAL_*.txt", "morning_summary.txt"):
        require(not any(folder.glob(pattern)), "conflicting published evidence")
    stage = Path(tempfile.mkdtemp(prefix=f".{folder.name}.b7-", dir=folder.parent))
    shutil.copytree(folder, stage, copy_function=os.link, symlinks=True, dirs_exist_ok=True,
                    ignore=lambda d, names: ["morning_failed"] if Path(d) == folder else [])
    for src in attempt.glob("*.txt"):
        if src.name.startswith("morning_") or "_reconcile_CAL_" in src.name:
            shutil.copy2(src, stage / src.name)
    (stage / "morning_done").touch(exist_ok=False)
    # Linux renameat2(RENAME_EXCHANGE). Never degrade to individual renames.
    # Retain the previous tree as a private snapshot, including every attempt.
    exchange = ctypes.CDLL(None, use_errno=True).renameat2
    if exchange(-100, os.fsencode(stage), -100, os.fsencode(folder), 2):
        raise OSError(ctypes.get_errno(), "atomic B7 publication failed")


def main():
    require(len(sys.argv) in (2, 3) and sys.argv[2:] in ([], ["poll"], [""]), "bad arguments")
    poll = sys.argv[2:] == ["poll"]
    if poll and not fallback(now()):
        return 2
    path = Path(sys.argv[1]).absolute()
    folder = path.parent
    require(path.name == "cal.env" and folder.is_dir() and not folder.is_symlink(), "bad run folder")
    with (folder / ".morning.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return 2
        if (folder / "morning_done").exists() or (poll and (folder / "morning_failed").exists()):
            return 2
        attempts = folder / "b7_attempts"
        attempts.mkdir(exist_ok=True)
        attempt = Path(tempfile.mkdtemp(prefix=now().strftime("%Y%m%d_%H%M%S_"), dir=attempts))
        try:
            env = settings(path)
            state = watch(folder)
            checks(folder, attempt, env, state, poll)
            require(state == watch(folder) and settings(path) == env, "watch evidence changed")
            publish(folder, attempt)
        except Deferred as exc:
            (attempt / "deferred.txt").write_text(str(exc) + "\n")
            return 2
        except Exception as exc:
            reason = str(exc) if isinstance(exc, Stop) else type(exc).__name__
            summary = attempt / "morning_summary.txt"
            if summary.exists() and read(summary).endswith(PASS + "\n"):
                summary.write_text(read(summary).removesuffix(PASS + "\n") +
                                   f"B7 publication failed ({reason})\n{FAILED}\n")
            elif not summary.exists():
                summary.write_text(f"B7 failed ({reason})\n{FAILED}\n")
            (folder / "morning_failed").write_text(f"{FAILED} ({reason}, attempt {attempt.name})\n")
            finding("FAILED", f"{FAILED} ({reason}, attempt {attempt.name}). B8 stopped.")
            return 1
        finding("MORNING", f"{PASS} (summary {folder / 'morning_summary.txt'})")
        return 0


if __name__ == "__main__":
    os.umask(0o077)
    try:
        sys.exit(main())
    except Exception as exc:
        finding("FAILED", f"B7 terminal failure ({type(exc).__name__}). Stop and report in session.")
        sys.exit(1)
