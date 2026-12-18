"""Ordinary DEMO workflow. Only setup and enable can call the configuration jobs."""
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from slots import after_guard, due, MINUTE, trading_day
import sunday

FINDINGS = Path("/mnt/data/orderflox-research/box/watch/findings")
GUARD = "/mnt/data/orderflox-research/box/guard.sh"
CT = ZoneInfo("America/Chicago")
UNIT_DIR = Path.home() / ".config/systemd/user"
LATE = 3 * MINUTE
FEE_KEYS = ("START_BALANCE", "MAX_MICROS", "VERIFIED", "DEBIT", "COST")


def now():
    return datetime.now(CT).replace(tzinfo=None)


def require(test):
    if not test:
        raise ValueError("check failed")


def read(path):
    return json.loads(path.read_text(), object_pairs_hook=sunday.unique)


def write(path, data):
    text = data if isinstance(data, str) else json.dumps(data, sort_keys=True) + "\n"
    with tempfile.NamedTemporaryFile(dir=path.parent, mode="w", delete=False) as f:
        f.write(text)
    os.replace(f.name, path)


def fees(values):
    balance, size, verified, debit, cost = values
    require(size in ("1", "40") and Decimal(balance) == Decimal("50565.08"))
    for v in (balance, verified, debit, cost):
        require(re.fullmatch(r"(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)", v))
        require(math.isfinite(float(v)) and Decimal(str(float(v))) == Decimal(v))
    require(Decimal(verified) > 0 and Decimal(cost) >= 0 and 0 <= Decimal(debit) <= Decimal(verified))
    return dict(zip(FEE_KEYS, values))


def guard():
    result = subprocess.run(["/bin/bash", GUARD], capture_output=True, timeout=10)
    if result.returncode == 0:
        return True
    require(result.returncode == 1 and not result.stdout and not result.stderr)
    return False


def finish_by(when, slot):
    # Leave a minute for polling and three guards before night admission closes.
    if slot in ("morning", "night"):
        return when.replace(hour=8, minute=37 if slot == "morning" else 44)
    return when + LATE + timedelta(seconds=435)


# Capped desktop runtime plus 115 s outer transport per job. Preserve
# observations, full scans and the existing exact notice recognizer.
START_CAPS = {"fp_3_enable.py": 220, "conf_ok.py": 20, "fp_3_inspect_on.py": 100, "demo_reconcile2.py": 90}
CAPTURE = timedelta(seconds=180)
START_BUDGET = timedelta(seconds=sum(START_CAPS.values()) + 4 * (115 + 10) + 10) + CAPTURE


def job(folder, filename, source, admission=None, finish=None, signal=None):
    # Also refuse to start when the full bounded wait would overlap a future guard.
    timeout = int(re.fullmatch(r"# timeout=(\d+)", source.splitlines()[0])[1])
    require(not guard())
    start = now()
    args = []
    if signal:
        timeout = min(timeout, START_CAPS[filename])
        source = f"# timeout={timeout}\n" + source.split("\n", 1)[1]
        finish = signal - CAPTURE
        if filename == "fp_3_enable.py":
            admission = signal - timedelta(minutes=19)
            require(start >= signal - timedelta(minutes=57) and start + START_BUDGET < signal)
    if admission:
        require(start < admission)
        args = [str(int(admission.replace(tzinfo=CT).timestamp()))]
        # Bound the desktop header, launcher wait and outer controller together.
        timeout = min(timeout, int((finish - start).total_seconds()) - 115)
        require(timeout > 0)
        source = f"# timeout={timeout}\n" + source.split("\n", 1)[1]
    for minute in range((start.second + timeout + 159) // 60 + 1):
        at = start + minute * MINUTE
        require(at == after_guard(at))
    compile(source, filename, "exec")
    with tempfile.TemporaryDirectory(dir=folder) as scratch:
        path = Path(scratch) / filename
        path.write_text(source)
        dispatch = now()
        require(not admission or dispatch < admission)
        require(not signal or dispatch + timedelta(seconds=timeout + 115) < finish)
        p = subprocess.run(["/bin/bash", str(HERE / "box.sh"), str(path), *args], stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, timeout=timeout + 115, text=True)
    require(not finish or now() < finish)
    lines = [s.rstrip() for s in p.stdout.splitlines() if s.strip()]
    require(p.returncode == 0 and lines and not any(s.startswith("[job.sh] still running") for s in lines))
    return lines


def clean(lines):
    require(lines[-1] == "[exit 0]" and not any(s.startswith("STOP") for s in lines))
    require(sum(s.startswith("[exit ") for s in lines) == 1)


def setup(folder, *values):
    if len(values) == 5 and re.fullmatch(r"-1(?:\.0+)?", values[3]):
        print("STOP. Execution-reported charges are unsupported. Require the verified cash-only entry debit.")
        sys.exit(2)
    config = fees(values)
    folder.mkdir(mode=0o700)
    write(folder / "settings.json", config)
    for file, wanted in [
        ("fp_1_configure_v18.py", ["missing: []", "mismatched: []"]),
        ("fp_2_press_ok_v18.py", ["Saved: top row DEMO / FastEval50K / MNQ 03-27, disabled | total grid rows 271"])
    ]:
        src = (HERE / file).read_text()
        for key, value in config.items():
            token = "__" + key + "__"
            require(src.count(token) == 1)
            src = src.replace(token, value)
        lines = job(folder, file, src)
        clean(lines)
        require(all(lines.count(s) == 1 for s in wanted))
        write(folder / (file + ".ok"), "\n".join(wanted) + "\n")
    write(folder / "disabled.json", config)
    print("ROW READY (disabled) DEMO")


def confirm_enable(folder, signal=None):
    file = "fp_3_enable.py"
    lines = job(folder, file, (HERE / file).read_text(), signal=signal)
    notice = lines[-1] != "[exit 0]"
    if notice:
        # The R138 recognizer is exact. Its input is temporary even on an unrecognized outcome.
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            f = Path(tmp) / "masked"
            f.write_text("\n".join(lines))
            subprocess.run([sys.executable, "-IB", str(HERE / "notice.py"), str(f)], check=True, timeout=10,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        clean(lines)
        require("enabled accounts: ['DEMO']" in lines and "DEMO final observed state: True" in lines)
    write(folder / "switch.json", {"notice": notice, "on": True})
    file = "conf_ok.py"
    lines = job(folder, file, (HERE / file).read_text().replace("__EXPECT_NOTICE__", str(notice)), signal=signal)
    clean(lines)
    require(lines[:-1] == (["windows 1", "acknowledged; still open: False"] if notice else ["windows 0"]))
    write(folder / "confirmation.json", {"acknowledged": notice})
    file = "fp_3_inspect_on.py"
    lines = job(folder, file, (HERE / file).read_text(), signal=signal)
    clean(lines)
    require("INSPECTION OK: 271 rows, FastEval50K row 1 on, every other row off" in lines)
    write(folder / "inspection.ok", "DEMO row on, 270 others disabled\n")


def render(settings):
    parts = ["log_grammar.py", "slots.py", "state_eval.py"]
    body = "\n".join((HERE / part).read_text() for part in parts)
    return (HERE / "demo_reconcile2.py").read_text().replace("# __EVALUATOR__", body).replace(
        "__SETTINGS__", repr(settings))


def save_history(out, history, manual, report):
    # Manual closing IDs come only from the owner's independent settlement evidence.
    for name, count in (("order", "orders"), ("exec", "executions")):
        ids = history[name + "_ids"]
        require(ids == sorted(history[name + "_terms"]) and len(ids) == report[count] > 0)
    for oid, eid in manual.items():
        fill = history["exec_terms"][eid]
        require(oid in history["order_terms"] and fill[8] == oid and fill[1:3] == [0, 1])
    history["manual_ids"] = manual
    path = out / "history.before.json"
    write(path, history)
    require(read(path) == history)
    report["archive"] = sunday.digest(history)


def sunday_run(folder, cfg, first):
    if folder.name in ("run_20261220_one", sunday.MONDAY_FOLDER):
        require(cfg["MAX_MICROS"] == "1" and first > sunday.CAL)
    if first <= sunday.CAL:
        return False
    if cfg["MAX_MICROS"] == "40":
        require(first >= "2026-12-23")
        return False
    require(first == (sunday.FALLBACK if folder.name == sunday.MONDAY_FOLDER else sunday.DAY))
    return True


def approved(folder, cfg):
    binding = sunday.reviewed(folder, cfg, sunday.installed())
    require(binding == read(folder / "sunday.json"))
    return binding


def observe(folder, out, day, slot, mode, calendar, when=None):
    cfg = read(folder / "settings.json")
    require(cfg == fees([cfg[k] for k in FEE_KEYS]) == read(folder / "disabled.json"))
    pin = {} if mode == "START" else read(folder / "pin.json")
    request = read(folder / "attempt.json")
    require(request["config"] == cfg and (mode == "START" or pin["run"] and pin["day"] == request["day"]))
    previous = {}
    if mode != "START":
        last = read(folder / "evidence.json")
        for d, s, _, _ in due(calendar):
            if (d, s) == (day, slot):
                break
            earlier = folder / (d + "_" + s)
            summary = earlier / "summary.txt"
            if summary.exists() and summary.read_text() == f"ORD OK {s}\n":
                last = read(earlier / "evidence.json")
        previous = {key: last[key] for key in ("lines", "logDigest", "auditTimes")}
    manual_file = folder / "manual_ids.json"
    bound = sunday_run(folder, cfg, request["day"])
    mandatory = bound and mode == "ORD" and day == request["day"]
    if mandatory:
        manual = sunday.manual_ids(manual_file, strict=True)
        bound_history = read(folder / "sunday.json")
        require(sunday.digest(bound_history) == request["transition"] and
                sunday.digest(manual) == bound_history["manual"])
    admission = when + LATE if when else None
    settings = dict(cfg, day=day, slot=slot, mode=mode, calendar=calendar, pin=pin, previous=previous, asked=now().isoformat(),
                    archive=mandatory or mode == "ORD" and manual_file.exists(),
                    admission=admission.isoformat() if admission else None,
                    mvid=request["mvid"], start=request["start"], first=request["day"])
    signal = None
    if request["day"] > sunday.CAL:
        require(pin.get("attempt", "") == sunday.digest(request) or mode == "START")
        if mode == "START":
            require(request["install"] == sunday.installed())
            signal = sunday.first_signal(folder, request["day"], request["install"])
            require(signal.isoformat() == request["signal"])
            settings["attempt"] = sunday.digest(request)
            settings["signal"] = signal.isoformat()
    if bound and mode == "START":
        settings["swap"] = approved(folder, cfg)
        require(request["transition"] == sunday.digest(settings["swap"]))
    lines = job(out, "demo_reconcile2.py", render(settings), admission, finish_by(when, slot) if when else None, signal)
    require(len(lines) == 2 and lines[0].startswith("EVIDENCE ") and lines[-1] in ("[exit 0]", "[exit 1]"))
    report = json.loads(lines[0][9:])
    history = report.pop("history", None)
    require(report["mode"] == mode and report["day"] == day and report["slot"] == slot)
    require(isinstance(report["issues"], list) and all(re.fullmatch("[A-Za-z ]{1,60}", s) for s in report["issues"]))
    if report["issues"]:
        write(out / "evidence.json", report)
        return ", ".join(report["issues"])
    clean(lines)
    require(report["complete"] and report["running"] and report["paired"] and not report["differences"])
    require(not report["working"] and not report["positions"])
    require(mode != "ORD" or report["reconciled"])
    if settings["archive"]:
        current = sunday.manual_ids(manual_file, strict=mandatory)
        require(not mandatory or current == manual)
        save_history(out, history, current, report)
    if signal:
        report["pin"]["evidence"] = sunday.digest({k:v for k,v in report.items() if k != "pin"})
    write(out / "evidence.json", report)
    if mode == "START":
        require(not signal or (now() + CAPTURE < signal and report["pin"]["attempt"] == settings["attempt"]))
        write(folder / "pin.json", report["pin"])
    return ""


def enable(folder, mvid):
    require(re.fullmatch(r"[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}", mvid))
    cfg = read(folder / "settings.json")
    require(cfg == fees([cfg[k] for k in FEE_KEYS]) == read(folder / "disabled.json"))
    calendar = read(folder / "calendar.json")
    stamp = now()
    day = trading_day(stamp)
    require(day == min(d for d, close in calendar.items() if close != "closed"))
    signal = None
    attempt = dict(day=day, mvid=mvid, config=cfg)
    if day > sunday.CAL:
        identity = sunday.installed()
        require(identity["mvid"] == mvid)
        signal = sunday.first_signal(folder, day, identity)
        attempt.update(install=identity, signal=signal.isoformat())
    if sunday_run(folder, cfg, day):
        binding = approved(folder, cfg)
        require(calendar[day] == "16:00" and binding["day"] == day and binding["install"] == identity
                and datetime.fromisoformat(binding["ready"]) <= stamp)
        attempt["transition"] = sunday.digest(binding)
    require(not any((folder / name).exists() or (folder / name).is_symlink()
                    for name in ("attempt.json", "pin.json", "switch.json")) and not guard())
    stamp = now()
    require(day == trading_day(stamp) and stamp < min(t for d, _, t, _ in due(calendar) if d == day))
    if signal:
        earliest = signal - timedelta(minutes=29 if day == sunday.DAY else 57)
        require(earliest <= stamp < signal - timedelta(minutes=19) and stamp + START_BUDGET < signal)
    write(folder / "attempt.json", dict(attempt, start=stamp.isoformat()))
    confirm_enable(folder, signal)
    reason = observe(folder, folder, day, "start", "START", calendar)
    require(not reason)
    print("ROW ON DEMO, running state verified")


def week(path):
    entries = [line.split() for line in Path(path).read_text().splitlines() if line.strip()]
    require(len(entries) == 7)
    days = {}
    for day, value in entries:
        dt = datetime.strptime(day, "%Y-%m-%d")
        require(dt.date().isoformat() == day)
        if days:
            require(dt == prev + timedelta(days=1))
        if value != "closed":
            end = datetime.strptime(value, "%H:%M")
            require(end.strftime("%H:%M") == value and "08:00" <= value <= "16:00" and dt.weekday() < 5)
        days[day] = value
        prev = dt
    return days


def unit_name(folder):
    return "ats-ord-" + hashlib.sha256(str(folder).encode()).hexdigest()[:12]


def schedule(folder, path):
    require((folder / "disabled.json").is_file())
    require(re.fullmatch(r"[/a-zA-Z0-9_.-]+", str(folder)) and re.fullmatch(r"[/a-zA-Z0-9_.-]+", str(HERE)))
    file = folder / "calendar.json"
    calendar = read(file) if file.exists() else {}
    added = week(path)
    for day, value in added.items():
        require(day not in calendar or calendar[day] == value)
    if calendar and not added.keys() <= calendar.keys():
        require(min(added) == (datetime.fromisoformat(max(calendar)) + timedelta(days=1)).date().isoformat())
    calendar.update(added)
    cfg = read(folder / "disabled.json")
    first = min(d for d, close in calendar.items() if close != "closed")
    require(cfg == read(folder / "settings.json") == fees([cfg[k] for k in FEE_KEYS]))
    if first > sunday.CAL:
        identity = sunday.installed()
        sunday.first_signal(folder, first, identity)
    if sunday_run(folder, cfg, first):
        require(calendar[first] == "16:00")
        if (folder / "sunday.json").exists():
            approved(folder, cfg)
        else:
            binding = sunday.reviewed(folder, cfg, identity)
            require(datetime.fromisoformat(binding["ready"]) <= now() <
                    sunday.first_signal(folder, first, identity) - 19 * MINUTE)
            write(folder / "sunday.json", binding)
    name = unit_name(folder)
    service = f"""[Unit]
Description=FastEval50K DEMO read-only ordinary checks
[Service]
Type=oneshot
UMask=0077
TimeoutStartSec=15min
ExecStart=/usr/bin/python3 -IB {HERE}/controller.py poll {folder}
"""
    timer = """[Unit]
Description=Poll local FastEval50K ordinary calendar
[Timer]
OnCalendar=*-*-* *:*:00 America/Chicago
AccuracySec=1s
Persistent=true
[Install]
WantedBy=timers.target
"""
    UNIT_DIR.mkdir(parents=True, exist_ok=True)
    for suffix, contents in ((".service", service), (".timer", timer)):
        target = UNIT_DIR / (name + suffix)
        if target.exists():
            require(target.read_text() == contents)
        else:
            write(target, contents)
    write(file, calendar)
    for args in (["daemon-reload"], ["enable", "--now", name + ".timer"], ["is-active", "--quiet", name + ".timer"]):
        subprocess.run(["/usr/bin/systemctl", "--user", *args], check=True, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, timeout=30)
    print(name + ".timer active")
    for day, slot, when, mode in due(calendar):
        print(day, when.strftime("%H:%M"), "CT", slot, mode)


def publish(folder, out, day, slot, reason):
    summary = out / "summary.txt"
    # A partial claim may have a summary without a completed publication.
    # Do not revive a stale OK after an interruption or an archive failure.
    if not summary.exists() or reason and summary.read_text() == f"ORD OK {slot}\n":
        line = f"ORD ATTENTION {slot}: {reason}" if reason else f"ORD OK {slot}"
        write(summary, line + "\n")
    if not (out / "sent").exists():
        FINDINGS.mkdir(parents=True, exist_ok=True)
        line = summary.read_text()
        write(FINDINGS / f"FINDING_{unit_name(folder)}_{day}_{slot}", line)
        write(out / "sent", now().isoformat() + "\n")
        print(line, end="")


def poll(folder, only_day=None):
    calendar = read(folder / "calendar.json")
    for day, slot, when, mode in due(calendar):
        if only_day and (day != only_day or mode != "ORD"):
            continue
        stamp = now()
        if stamp < when:
            continue
        out = folder / (day + "_" + slot)
        if (out / "sent").exists():
            continue
        if out.exists():
            publish(folder, out, day, slot, "interrupted check")
            continue
        # No box access on a missed check. Defer a blocked start to the first free minute.
        reason = ""
        if stamp >= when + LATE:
            reason = "missed check"
        elif not (folder / "pin.json").exists():
            reason = "running state unverified"
        else:
            try:
                if after_guard(stamp) != stamp or guard():
                    continue
                stamp = now()
                if not when <= stamp < when + LATE:
                    reason = "missed check"
            except Exception:
                reason = "guard unavailable"
        out.mkdir()
        write(out / "due.json", dict(day=day, slot=slot, due=when.isoformat(), observed=stamp.isoformat(), mode=mode))
        if not reason:
            try:
                reason = observe(folder, out, day, slot, mode, calendar, when)
                if now() >= finish_by(when, slot):
                    reason = "completion deadline"
            except Exception:
                reason = "incomplete check"
        publish(folder, out, day, slot, reason)


def main(action, directory, *args):
    os.umask(0o077)
    folder = Path(directory).resolve()
    if action == "setup":
        setup(folder, *args)
        return
    with (folder / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        {"enable": enable, "schedule": schedule, "poll": poll, "reconcile": poll}[action](folder, *args)


if __name__ == "__main__":
    try:
        main(*sys.argv[1:])
    except Exception:
        print("STOP. Check arguments, evidence and timer status. After any switch attempt assume the row may be on.")
        sys.exit(2)
