"""Ordinary funded DEMO workflow. Only setup and enable can call the configuration jobs."""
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

FINDINGS = Path("/mnt/data/orderflox-research/box/watch/findings")
GUARD = "/mnt/data/orderflox-research/box/guard.sh"
CT = ZoneInfo("America/Chicago")
UNIT_DIR = Path.home() / ".config/systemd/user"
LATE = 3 * MINUTE
FEE_KEYS = ("ACCOUNT", "START_BALANCE", "MAX_MICROS", "VERIFIED", "DEBIT", "COST")


def now():
    return datetime.now(CT).replace(tzinfo=None)


def require(test):
    if not test:
        raise ValueError("check failed")


def read(path):
    return json.loads(path.read_text())


def write(path, data):
    text = data if isinstance(data, str) else json.dumps(data, sort_keys=True) + "\n"
    with tempfile.NamedTemporaryFile(dir=path.parent, mode="w", delete=False) as f:
        f.write(text)
    os.replace(f.name, path)


def account_spec(value):
    require(value == "DEMO" or re.fullmatch(r"sha256:[0-9a-f]{64}", value))
    return value


def fees(values):
    account, balance, size, verified, debit, cost = values
    spec = account_spec(account)
    require(size in ("1", "40"))
    for v in (balance, verified, debit, cost):
        require(re.fullmatch(r"(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)", v) or (v == debit == "-1"))
        require(math.isfinite(float(v)) and Decimal(str(float(v))) == Decimal(v))
    require(Decimal(balance) > 0 and Decimal(verified) >= 0 and Decimal(cost) >= 0)
    require(debit == "-1" or 0 <= Decimal(debit) <= Decimal(verified) and Decimal(verified) > 0)
    return dict(zip(FEE_KEYS, (spec, balance, size, verified, debit, cost)))


def guard():
    rc = subprocess.run(["/bin/bash", GUARD], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                        timeout=10).returncode
    require(rc in (0, 1))
    return rc == 0


def job(folder, filename, source):
    # Also refuse to start when the full bounded wait would overlap a future guard.
    timeout = int(re.fullmatch(r"# timeout=(\d+)", source.splitlines()[0])[1])
    start = now()
    for minute in range((timeout + 159) // 60 + 1):
        at = start + minute * MINUTE
        require(at == after_guard(at))
    require(not guard())
    compile(source, filename, "exec")
    with tempfile.TemporaryDirectory(dir=folder) as scratch:
        path = Path(scratch) / filename
        path.write_text(source)
        p = subprocess.run(["/bin/bash", str(HERE / "box.sh"), str(path)], stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, timeout=timeout + 115, text=True)
    lines = [s.rstrip() for s in p.stdout.splitlines() if s.strip()]
    require(p.returncode == 0 and lines and not any(s.startswith("[job.sh] still running") for s in lines))
    return lines


def clean(lines):
    require(lines[-1] == "[exit 0]" and not any(s.startswith("STOP") for s in lines))
    require(sum(s.startswith("[exit ") for s in lines) == 1)


def substitute(source, replacements):
    for key, value in replacements.items():
        token = "__" + key + "__"
        require(source.count(token) == 1)
        source = source.replace(token, value)
    return source


def setup(folder, *values):
    config = fees(values)
    history = os.environ.get("ORD_FF_HISTORY")
    require(history in ("dec15", "other"))
    folder.mkdir(mode=0o700)
    # Refuse to start if another FastEval50K/FastFunded50K (or any) row is enabled on the selected DEMO account.
    pre_src = substitute((HERE / "fp_3_inspect_on.py").read_text(), {
        "ACCOUNT": config["ACCOUNT"], "INSPECT_MODE": "PREFLIGHT", "EXPECTED_ROWS": "0",
    })
    pre_lines = job(folder, "fp_3_inspect_on.py", pre_src)
    clean(pre_lines)
    matches = [re.fullmatch(r"PREFLIGHT OK: (\d+) rows, no FastFunded50K row on DEMO, no enabled row on DEMO", s)
               for s in pre_lines]
    matches = [m for m in matches if m]
    require(len(matches) == 1)
    rows_before = int(matches[0][1])
    expected_rows = str(rows_before + 1)
    write(folder / "preflight.json", {"rowsBefore": rows_before, "expectedRows": rows_before + 1,
                                      "dec15": history == "dec15"})
    write(folder / "settings.json", config)
    for file, extra, wanted in [
        ("fp_1_configure_v18.py", {}, ["missing: []", "mismatched: []"]),
        ("fp_2_press_ok_v18.py", {"EXPECTED_ROWS": expected_rows},
         [f"Saved: top row DEMO / FastFunded50K / MNQ 03-27, disabled | total grid rows {expected_rows}"]),
    ]:
        src = substitute((HERE / file).read_text(), dict(config, **extra))
        lines = job(folder, file, src)
        clean(lines)
        require(all(lines.count(s) == 1 for s in wanted))
        write(folder / (file + ".ok"), "\n".join(wanted) + "\n")
    write(folder / "disabled.json", config)
    print("ROW READY (disabled) DEMO")


def confirm_enable(folder):
    cfg = read(folder / "settings.json")
    expected_rows = str(read(folder / "preflight.json")["expectedRows"])
    file = "fp_3_enable.py"
    src = substitute((HERE / file).read_text(), {"ACCOUNT": cfg["ACCOUNT"], "EXPECTED_ROWS": expected_rows})
    lines = job(folder, file, src)
    notice = lines[-1] != "[exit 0]"
    if notice:
        # The R138 recognizer is exact. Its input is temporary even on an unrecognized outcome.
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            f = Path(tmp) / "masked"
            f.write_text("\n".join(lines))
            subprocess.run([sys.executable, "-IB", str(HERE / "notice.py"), str(f)], check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        clean(lines)
        require("enabled accounts: ['DEMO']" in lines and "DEMO final observed state: True" in lines)
    write(folder / "switch.json", {"notice": notice, "on": True})
    file = "conf_ok.py"
    lines = job(folder, file, (HERE / file).read_text().replace("__EXPECT_NOTICE__", str(notice)))
    clean(lines)
    require(lines[:-1] == (["windows 1", "acknowledged; still open: False"] if notice else ["windows 0"]))
    write(folder / "confirmation.json", {"acknowledged": notice})
    file = "fp_3_inspect_on.py"
    src = substitute((HERE / file).read_text(), {
        "ACCOUNT": cfg["ACCOUNT"], "INSPECT_MODE": "ON", "EXPECTED_ROWS": expected_rows,
    })
    lines = job(folder, file, src)
    clean(lines)
    require(f"INSPECTION OK: {expected_rows} rows, FastFunded50K row 1 on, every other DEMO row off" in lines)
    write(folder / "inspection.ok", f"DEMO row on, {int(expected_rows) - 1} others checked\n")


def render(settings):
    parts = ["log_grammar.py", "slots.py", "state_eval.py"]
    body = "\n".join((HERE / part).read_text() for part in parts)
    return (HERE / "demo_reconcile2.py").read_text().replace("# __EVALUATOR__", body).replace(
        "__SETTINGS__", repr(settings))


def observe(folder, out, day, slot, mode, calendar):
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
    settings = dict(cfg, day=day, slot=slot, mode=mode, calendar=calendar, pin=pin, previous=previous, asked=now().isoformat(),
                    mvid=request["mvid"], start=request["start"], first=request["day"])
    settings["dec15"] = read(folder / "preflight.json")["dec15"]
    lines = job(out, "demo_reconcile2.py", render(settings))
    require(len(lines) == 2 and lines[0].startswith("EVIDENCE ") and lines[-1] in ("[exit 0]", "[exit 1]"))
    report = json.loads(lines[0][9:])
    require(report["mode"] == mode and report["day"] == day and report["slot"] == slot)
    require(isinstance(report["issues"], list) and all(re.fullmatch("[A-Za-z ]{1,60}", s) for s in report["issues"]))
    write(out / "evidence.json", report)
    if report["issues"]:
        return ", ".join(report["issues"])
    clean(lines)
    require(report["complete"] and report["running"] and report["paired"] and not report["differences"])
    require(not report["working"] and not report["positions"])
    require(mode != "ORD" or report["reconciled"])
    if mode == "START":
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
    require(stamp < min(t for d, _, t, _ in due(calendar) if d == day))
    require(not (folder / "attempt.json").exists() and not guard())
    write(folder / "attempt.json", dict(day=day, start=stamp.isoformat(), mvid=mvid, config=cfg))
    confirm_enable(folder)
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
    return "ats-ord-ff-" + hashlib.sha256(str(folder).encode()).hexdigest()[:12]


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
    name = unit_name(folder)
    service = f"""[Unit]
Description=FastFunded50K DEMO read-only ordinary checks
[Service]
Type=oneshot
UMask=0077
TimeoutStartSec=15min
ExecStart=/usr/bin/python3 -IB {HERE}/controller.py poll {folder}
"""
    timer = """[Unit]
Description=Poll local FastFunded50K ordinary calendar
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
    if not summary.exists():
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
            except Exception:
                reason = "guard unavailable"
        out.mkdir()
        write(out / "due.json", dict(day=day, slot=slot, due=when.isoformat(), observed=stamp.isoformat(), mode=mode))
        if not reason:
            try:
                reason = observe(folder, out, day, slot, mode, calendar)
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
