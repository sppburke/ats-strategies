#!/usr/bin/env bash
# Sole entry point. Keep even malformed transport/checker responses off the terminal.
set +x
set -uo pipefail
umask 077
if [[ $# != 1 || $1 != cal_recovery_20261218 ]]; then
    echo 'STOP: tag'
    exit 2
fi
# Keep exact bytes, exit status and stderr separate. No proof or evidence in shell source.
exec python3 -IB - "$0" "$1" 2>/dev/null <<'PY'
import ast
import base64
import datetime as dt
from decimal import Decimal
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from zoneinfo import ZoneInfo

here = Path(sys.argv[1]).resolve().parent
tag = sys.argv[2]
bot = here.parents[1]
home = bot / "rehearsal_fe"
cal = bot / "cal_fe"
run = cal / "run_20261217"
report = bot.parents[1] / "2026-12-08-per-future/reports/R149_cal_evidence.md"
checker = bot / "impl_recrec/verify_record_recovery.py"
tools = Path("/mnt/data/orderflox-research")
mover = here / "record_swap_fe.ps1"
python = [sys.executable, "-IB"]
day = "2026-12-18"
next_day = "2026-12-21"
digest = r"[0-9a-f]{64}"
number = r"-?[0-9]{1,4}(?:\.[0-9]{1,2})?"
keys = ("format account mode FundedVersion start floor status lastEod confirmedProfit "
        "confirmedDate modelProfit modelDate dayPnl dayPnlDate recoveryRequired pendingSignal pendingDate").split()
hb_keys = "dispatchUtc lastCompletedAuditUtc completed held run manualHold stateOk validated recoveryRequired".split()
INSPECT_OK = "INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off"
stage = "setup"

class Stop(Exception):
    """Only fixed labels or an exact allowlisted box response may reach stdout."""

def require(ok):
    if not ok:
        raise ValueError

def invoke(args, *, data=None, code=0):
    result = subprocess.run(args, input=data, capture_output=True)
    require(result.returncode == code and not result.stderr)
    return result.stdout

def guard(seconds):
    try:
        check_window(seconds)
    except Exception:
        raise Stop("guard") from None

def check_window(seconds):
    result = subprocess.run(["bash", tools / "box/guard.sh"], capture_output=True, timeout=10)
    require(result.returncode == 1 and not result.stdout and not result.stderr)
    ct = ZoneInfo("America/Chicago")
    start = dt.datetime.now(ct)
    for minute in range((start.second + seconds) // 60 + 1):
        t = dt.datetime.fromtimestamp(start.timestamp() + minute * 60, ct)
        m = 100 * t.hour + t.minute
        if (t.weekday() < 5 and (625 <= m <= 645 or 725 <= m <= 745 or 810 <= m <= 830)
                or t.weekday() == 5 and 955 <= m <= 1020 or str(t.date()) == "2026-12-14" and m <= 640):
            raise Stop("guard")

def box(script, proof, seconds=60, reserve=0):
    require(re.fullmatch(r"[a-zA-Z0-9:_.-]*", proof))
    src = script.read_bytes().decode("ascii")
    require(src.count("__SINCE__") == 1 and "\r" not in src)
    payload = src.replace("__SINCE__", proof)
    require(len(base64.b64encode(payload.encode("utf-16le"))) < 8100)
    guard(max(reserve, seconds + 36))
    result = subprocess.run(["timeout", "-k", "5", str(seconds + 30), "bash",
                             home / "box_ps.sh", script, str(seconds), proof], capture_output=True)
    if result.returncode and not result.stderr and script == mover:
        failure = re.fullmatch(rb"STOP: (proof|paths|guard|inventory|lock|changed|replacement|archive|write|replace)\n",
                               result.stdout)
        if failure:
            raise Stop(failure[1].decode())
    require(not result.stderr and result.returncode == 0)
    return result.stdout.decode()

def job(script):
    require(script.read_bytes().split(b"\n", 1)[0] == b"# timeout=300")
    guard(400)
    raw = invoke(["timeout", "-k", "5", "390", "bash", tools / "box/a7/job.sh", script, "300"])
    masked = invoke(python + [tools / "playback/mask.py"], data=re.sub(rb"\r+\n", b"\n", raw))
    text = re.sub(r"DEMO[0-9]+", "DEMO", masked.decode())
    require(text.endswith("[exit 0]\n") and text.count("[exit ") == 1 and "[job.sh]" not in text
            and "\r" not in text and "\x00" not in text)
    return text

# Only the read-only prefix of the reviewed job. Inspect the Strategy cell even
# on every disabled non-DEMO row. Hash with the DB identity only on the box.
GRID = r'''
import contextlib, hashlib, io, ntui, win32gui

class RecoveryGrid(Grid):
    def read(self, index):
        row, box = super().read(index)
        name = row.strategy or cell_text(self.cell(index, "strategy"))
        if (row.state is not False or not (row.account or "").strip() or not name.strip()
                or STRATEGY.casefold() in name.casefold()):
            raise Stop("row")
        return row, box

cc = ntui.control_center()
h = cc.handle
old = win32gui.GetWindowRect(h)
try:
    win32gui.MoveWindow(h, 0, 0, 1900, 950, True)
    time.sleep(1.5)
    cc.set_focus()
    with contextlib.redirect_stdout(io.StringIO()):
        rows, _, count, error = scan(RecoveryGrid(cc), seconds=240)
finally:
    win32gui.MoveWindow(h, old[0], old[1], old[2] - old[0], old[3] - old[1], True)
mine = [r for r in rows.values() if r.account == ACCOUNT]
if (error or count != 270 or set(rows) != set(range(count)) or len(mine) != 1
        or (mine[0].strategy, mine[0].contract) != ("VORB Open", "MNQ MAR27")):
    sys.exit("STOP: grid")
print("DEMO FastEval50K rows: 0 | rows 270")
print("DEMO inventory:", [(mine[0].index + 1, "VORB Open", "MNQ MAR27", False)])
print("enabled accounts: []")
for template in templates:
    print(hashlib.sha256(template.replace("@", ACCOUNT).encode("utf-8")).hexdigest())
'''

def rows(script, receipt):
    text = job(script)
    match = re.fullmatch(r"DEMO FastEval50K rows: 0 \| rows 270\n"
                         r"DEMO inventory: \[\(([1-9][0-9]{0,2}), 'VORB Open', 'MNQ MAR27', False\)\]\n"
                         r"enabled accounts: \[\]\n([a-f0-9]{64})\n([a-f0-9]{64})\n\n?\[exit 0\]\n", text)
    require(match and int(match[1]) <= 270 and match[2] != match[3])
    receipt.write_text(text)
    return match[2], match[3]

def make_jobs(tmp, marked, clean):
    grid = tmp / "rows.py"
    prefix, sep, _ = (home / "fp_5_remove_old_check.py").read_text().partition("\ndef audit(")
    require(sep and "def scan(" in prefix and "mode=ro" in prefix)
    templates = ["".join(f"{k}={record[k] if k != 'account' else '@'}\n" for k in keys)
                 for record in (marked, clean)]
    grid.write_text(prefix + "\ntemplates = " + repr(templates) + "\n" + GRID)

    # Bind rec.* and SHA-256 to one read. Specialize to full logs only to fit
    # the transport limit. Reject a changed reader instead of silently falling back.
    reader = tmp / "state_read.ps1"
    src = (home / reader.name).read_text()
    old = "$rl = [IO.File]::ReadAllLines($recs[0].FullName)"
    full = next(line for line in src.splitlines() if line.strip().startswith("if ($since)"))
    require(src.count(old) == src.count(full) == 1 and full.endswith("else { $sel = $lines }"))
    src = src.replace(full, "$sel=$lines").replace(old, r'''$v=[IO.File]::ReadAllBytes($recs[0].FullName)
"record.sha256="+(Get-FileHash -InputStream ([IO.MemoryStream]::new($v))).Hash
$rl=[Text.Encoding]::UTF8.GetString($v).TrimEnd("`n").Split("`n")''')
    reader.write_text("\n".join(line.strip() for line in src.splitlines()) + "\n")
    return grid, reader

def verdict(lines, name):
    require(len(lines) >= 2 and lines[-1] == f"VERDICT {name}: PASS"
            and all(re.fullmatch(r"PASS [^\r\n]+", line) for line in lines[:-1]))

def load_cal_eval():
    spec = importlib.util.spec_from_file_location("cal_eval", cal / "cal_eval.py")
    require(spec and spec.loader)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def regular_text(path):
    require(not path.is_symlink() and path.is_file())
    return path.read_bytes().decode("utf-8")

def check_emergency_b6():
    emerg = run / "cal_b6_emergency.txt"
    if emerg.is_symlink() or emerg.exists() or list(run.glob("cal_b6*emergency*")):
        raise Stop("separate reconciliation")
    ms = run / "morning_summary.txt"
    if not ms.is_symlink() and ms.is_file():
        for line in ms.read_text().splitlines():
            if line.startswith("B6: ") and "emergency" in line.lower():
                raise Stop("separate reconciliation")

def check_session_state(path, run_id, cal_eval):
    data = regular_text(path)
    require(data.startswith("command exit 0\n"))
    lines = data.splitlines()
    require([s for s in lines if s.startswith("hb2.run=")] == ["hb2.run=" + run_id])
    kv, err = cal_eval.parse_sr(path)
    keys_seen = [s.partition("=")[0] for s in lines if s.startswith(("hb1.", "hb2.", "nowUtc", "log."))]
    require(kv and not err and len(keys_seen) == len(set(keys_seen)))
    first, second = cal_eval.utc(kv["nowUtc"]), cal_eval.utc(kv["nowUtc2"])
    require(first and second and (second - first).total_seconds() >= 7)
    require(all(kv["hb1." + k] == kv["hb2." + k] for k in ("run", "dispatchUtc", "lastCompletedAuditUtc") + cal_eval.FLAGS)
            and kv["hb2.run"] == run_id)

def check_session_flat(path, cal_eval):
    data = regular_text(path)
    require(data.startswith("command exit 0\n") and data.rstrip("\n").endswith("\n[exit 0]")
            and data.count("[exit ") == 1)
    view, err = cal_eval.parse_tf(path, strict=True)
    require(view and not err and not view["pos"] and not view["nonterm"])

def verify_b6(run_id, summary, cal_eval):
    attempts = {}
    allowed_steps = {"guard_before", "before", "guard_disable", "disable", "guard_inspect", "inspect",
                     "confirm", "guard_state", "state", "runs", "guard_after", "after", "result"}
    seen_steps = {}
    for path in sorted(run.glob("cal_b6*_off_*")):
        require(not path.is_symlink() and path.is_file())
        match = re.fullmatch(r"(cal_b6(?:_r([1-9][0-9]*))?)_off_(.+)\.txt", path.name)
        require(match and match[2] != "1")
        num = int(match[2] or 1)
        attempts[num] = match[1]
        seen_steps.setdefault(num, set()).add(match[3])
    require(attempts)
    latest = max(attempts)
    b6_tag = attempts[latest]
    require(seen_steps[latest] <= allowed_steps)
    require(regular_text(run / f"{b6_tag}_off_result.txt") == f"command exit 0\nSESSION OFF OK: {b6_tag}\n")
    require(regular_text(run / f"{b6_tag}_off_confirm.txt") == f"command exit 0\n{INSPECT_OK}\nROW OFF: {b6_tag}\n")
    require(re.fullmatch(r"command exit 0\n(?:.*\n)*ALL RUNS STOPPED(?: \([1-9]\d* runs\))?\n",
                         regular_text(run / f"{b6_tag}_off_runs.txt")))
    bad_prefix = ("STOP:", "[job.sh] still running", "NOT VERIFIED:", "Traceback ")
    for step in ("before", "disable", "inspect", "state", "after"):
        require(regular_text(run / f"{b6_tag}_off_guard_{step}.txt") == "command exit 1\n")
        step_path = run / f"{b6_tag}_off_{step}.txt"
        if step == "state":
            check_session_state(step_path, run_id, cal_eval)
        elif step in ("before", "after"):
            check_session_flat(step_path, cal_eval)
        else:
            data = regular_text(step_path)
            lines = [s for s in data.splitlines() if s.strip()]
            require(data.startswith("command exit 0\n") and data.rstrip("\n").endswith("\n[exit 0]")
                    and data.count("[exit ") == 1
                    and not any(l.lstrip().startswith(bad_prefix) for l in lines))
            if step == "disable":
                require(sum(1 for l in lines if l in ("DEMO off", "DEMO already off")) == 1
                        and "DEMO final observed state: False" in lines and "enabled accounts: []" in lines)
            else:
                require(INSPECT_OK in lines)
    require([l for l in summary if l.startswith("B6: ")] == [f"B6: SESSION OFF OK: {b6_tag}"])

def verify_m4(run_id, cal_eval):
    attempts = {}
    allowed_steps = {"guard_inspect", "inspect", "guard_state", "state", "runs",
                     "guard_before", "before", "guard_remove", "remove", "guard_check", "check", "result"}
    seen_steps = {}
    for path in sorted(run.glob("cal_m4*_remove_*")):
        require(not path.is_symlink() and path.is_file())
        match = re.fullmatch(r"(cal_m4(?:_r([1-9][0-9]*))?)_remove_(.+)\.txt", path.name)
        require(match and match[2] != "1")
        num = int(match[2] or 1)
        attempts[num] = match[1]
        seen_steps.setdefault(num, set()).add(match[3])
    require(attempts)
    latest = max(attempts)
    m4_tag = attempts[latest]
    require(seen_steps[latest] <= allowed_steps)
    for step in ("inspect", "state", "before", "remove", "check"):
        require(regular_text(run / f"{m4_tag}_remove_guard_{step}.txt") == "command exit 1\n")
    check_session_state(run / f"{m4_tag}_remove_state.txt", run_id, cal_eval)
    require(re.fullmatch(r"command exit 0\n(?:.*\n)*ALL RUNS STOPPED(?: \([1-9]\d* runs\))?\n",
                         regular_text(run / f"{m4_tag}_remove_runs.txt")))
    check_session_flat(run / f"{m4_tag}_remove_before.txt", cal_eval)
    bad_prefix = ("STOP:", "[job.sh] still running", "NOT VERIFIED:", "Traceback ")
    inspect_data = regular_text(run / f"{m4_tag}_remove_inspect.txt")
    inspect_lines = [s for s in inspect_data.splitlines() if s.strip()]
    require(inspect_data.startswith("command exit 0\n") and inspect_data.rstrip("\n").endswith("\n[exit 0]")
            and inspect_data.count("[exit ") == 1 and INSPECT_OK in inspect_lines
            and not any(l.lstrip().startswith(bad_prefix) for l in inspect_lines))
    rem_data = regular_text(run / f"{m4_tag}_remove_remove.txt")
    rem_lines = [s for s in rem_data.splitlines() if s.strip()]
    require(rem_data.startswith("command exit 0\n") and rem_data.rstrip("\n").endswith("\n[exit 0]")
            and rem_data.count("[exit ") == 1
            and not any(l.lstrip().startswith(bad_prefix) for l in rem_lines)
            and "other DEMO rows: [('VORB Open', 'MNQ MAR27', False)]" in rem_lines
            and "RESULT: old DEMO FastEval50K row removed; rows 271 -> 270; every other row unchanged and off" in rem_lines)
    chk_data = regular_text(run / f"{m4_tag}_remove_check.txt")
    chk_lines = [s for s in chk_data.splitlines() if s.strip()]
    inv_matches = [m for l in chk_lines if (m := re.fullmatch(r"DEMO inventory: \[\(([1-9]\d*), 'VORB Open', 'MNQ MAR27', False\)\]", l))]
    require(chk_data.startswith("command exit 0\n") and chk_data.rstrip("\n").endswith("\n[exit 0]")
            and chk_data.count("[exit ") == 1
            and not any(l.lstrip().startswith(bad_prefix) for l in chk_lines)
            and "DEMO FastEval50K rows: 0 | rows 270" in chk_lines
            and "enabled accounts: []" in chk_lines
            and len(inv_matches) == 1 and int(inv_matches[0][1]) <= 270)
    res_path = run / f"{m4_tag}_remove_result.txt"
    if res_path.is_symlink() or res_path.exists():
        require(regular_text(res_path) == f"command exit 0\nROW REMOVED OK: {m4_tag}\n")

def plan(path, cal_eval):
    check_emergency_b6()
    b8 = report.read_text().rstrip().splitlines()
    require(b8 and [line for line in b8 if line.startswith(("RESULT: FEE MODEL VERIFIED:", "RESULT: NOT VERIFIED:"))] == [b8[-1]]
            and b8[-1].startswith("RESULT: FEE MODEL VERIFIED: "))
    output = invoke(python + [checker, "plan", "--cal-run", run, "--b8-report", report,
                              "--next-day", next_day, "--out-json", path]).decode().splitlines()
    verdict(output[:-20], "PLAN")
    data = json.loads(path.read_text())
    clean = data["replacement"]
    preview = data["rollover_preview"]
    require(data["schema"] == "fasteval_record_recovery_plan_v1" and data["day"] == day
            and re.fullmatch("[0-9a-f]{32}", data["run"])
            and re.fullmatch("FPL[0-9]+_[0-9a-f]{32}", data["pending_signal"])
            and preview["status"] == "" and preview["liveStatus"] == "trading")
    summary = regular_text(run / "morning_summary.txt").splitlines()
    require("stopped: VERDICT stopped: PASS | run " + data["run"] in summary
            and [x for x in summary if x.startswith("RESULT:")] == ["RESULT: ALL CHECKS PASSED"])
    verify_b6(data["run"], summary, cal_eval)
    verify_m4(data["run"], cal_eval)
    c, m = clean["confirmedProfit"], clean["modelProfit"]
    require(re.fullmatch(number, c) and re.fullmatch(number, m))
    require(clean == dict(format="9", mode="evaluation", FundedVersion="10", start="50565.08",
                          floor="-2000", status="", lastEod=day, confirmedProfit=c, confirmedDate=day,
                          modelProfit=m, modelDate=day, dayPnl=m, dayPnlDate=day, recoveryRequired="0",
                          pendingSignal="", pendingDate=""))
    require(output[-20:] == ["EXPECTED_REPLACEMENT (preserve real account= locally on a7-max):",
            *(f"  {k}={clean.get(k, '<LOCAL_UNMASKED_DEMO_ACCOUNT>')}" for k in keys),
            f"NEXT_SESSION_PREVIEW ({day} -> {next_day}): " +
            " ".join(f"{k}={preview[k]}" for k in ("floor", "confirmedProfit", "modelProfit", "dayPnl", "room"))
            + " status=trading", f"WROTE_PLAN: {path}"])
    marked = dict(clean, status="RECOVERY", confirmedProfit="0", modelProfit="0", dayPnl="0",
                  recoveryRequired="1", pendingSignal=data["pending_signal"], pendingDate=day)
    return data, marked, clean

def stopped(path, logs, data, post):
    # Match the entire run report to stop lines, including the run count.
    report = invoke(python + [home / "runs_check.py", path]).decode().splitlines()
    expected = []
    for line in logs:
        match = re.fullmatch(r"log: \S+ (\d\d:\d\d:\d\d\.\d{3}) watchdog stopped, recovery required=(True|False) "
                             r"\S*, stateOk=(True|False), validated=(True|False), run=([a-f0-9]{32})", line)
        if match:
            expected.append(f"run {match[5][:8]}: stop {match[1]} (recovery required={match[2]}, "
                            f"stateOk={match[3]}, validated={match[4]})")
    require(expected and report == expected + [f"ALL RUNS STOPPED ({len(expected)} runs)"])

    # Procedure 7.4. R3's verifier deliberately expects the pre-trade marker.
    lines = invoke(python + [cal / "tools/state_eval.py", "stopped", path, "--day", day, "--run", data["run"],
                   "--expect-recovery", "True", "--route", "r3"], code=3 if post else 0).decode().splitlines()
    pre = data["pre_sr"]
    require(lines[0] == f"A10 release argument (log lines:digest): {pre['log_count']}:{pre['log_sha256']}")
    failures = []
    if post:
        failures.append("FAIL record holds the same marked signal for " + day + "  -> ('', '0', '', '')")
        for k in ("confirmedProfit", "modelProfit", "dayPnl"):
            if data["replacement"][k] != "0":
                failures.append(f"FAIL pre-trade {k} unchanged (0)  -> " + data["replacement"][k])
    result = f"STOPPED, RECOVERY UNRESOLVED ({len(failures)})" if post else "PASS"
    require(len(lines) > 2 and lines[-1] == f"VERDICT stopped: {result} | run {data['run']}"
            and [x for x in lines[1:-1] if not x.startswith("PASS ")] == failures)

def stamp(value):
    require(re.fullmatch(r"[0-9]{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{7}Z", value))
    return dt.datetime.fromisoformat(value[:-1] + "+00:00")

def state(reader, path, data, record, wanted, after, post=False):
    global stage
    stage = "paths"
    require(box(mover, "CHECK", reserve=230) == "PATHS OK\n")
    stage = "state"
    raw = box(reader, "", 90)
    require(raw.endswith("\n") and not re.search(r"DEMO[0-9]|[\r\x00]", raw))
    lines = raw[:-1].split("\n")
    pre = data["pre_sr"]
    suffixes = ["txt.heartbeat", "log", "lock", "manual", "manual.gate"]
    header = ["records=1", *(f"files.{k}={int(k != 'manual')}" for k in suffixes),
              *(f"stem.{k}={k != 'manual'}" for k in suffixes)]
    record_hash = lines[1 + len(header)].removeprefix("record.sha256=").lower()
    require(re.fullmatch(digest, record_hash) and record_hash == wanted)
    header += ["record.sha256=" + record_hash.upper(), "recmeta.lines=17", "recmeta.accountLines=1",
               *("recmeta.accountMatchesStem=True" if k == "account" else f"rec.{k}={record[k]}" for k in keys)]
    hb = [f"{key}={pre['heartbeat'][key]}" for key in hb_keys]
    header.extend(f"hb{n}.{line}" for n in (1, 2) for line in hb)
    require(lines[1:1+len(header)] == header)
    begin = stamp(lines[0].split("=", 1)[1])
    end_line = lines[1 + len(header)]
    end = stamp(end_line.split("=", 1)[1])
    require(lines[0].startswith("nowUtc=") and end_line.startswith("nowUtc2=")
            and begin > after and 7 <= (end-begin).total_seconds() <= 120)
    tail = lines[2+len(header):]
    count = pre["log_count"]
    require(tail[:3] == [f"log.count={count}", "log.terminated=True", "log.sha256=" + pre["log_sha256"]]
            and re.fullmatch(digest, pre["log_sha256"])
            and all(re.fullmatch(r"id\." + k + r"=([0-9]+)/\1", v)
                    for k, v in zip(("startup", "drill", "manualOn"), tail[3:6]))
            and tail[6:8] == ["log.since=", f"log.sent={count}"] and len(tail) == 8 + count
            and all(line.startswith("log: ") for line in tail[8:]))
    path.write_text(raw)
    stage = "shutdown"
    stopped(path, tail[8:], data, post)
    stage = "history"
    b7, = run.glob("morning_sr_*_final.txt")
    require(tail[8:] == [x for x in b7.read_text().splitlines() if x.startswith("log: ")])
    hb_hash = hashlib.sha256(("\n".join(hb) + "\n").encode()).hexdigest()
    return end, record_hash, hb_hash

def account(tmp, receipt, data, cal_eval):
    cash = data["arithmetic"]["final_cash"]
    inv = data["inventory"]
    text = job(home / "tabs_full.py")
    lines = iter(x for x in text.split("\n") if x)
    for name in ("Orders", "Positions", "Executions", "Accounts"):
        header = re.fullmatch(name + r": grid rows (\d+), other accounts (\d+), DEMO rows (\d+)", next(lines))
        require(header and int(header[1]) == int(header[2]) + int(header[3]))
        if name == "Accounts":
            require(header[3] == "1")
        for _ in range(int(header[3])):
            row = next(lines)
            require(re.fullmatch(r"    \{.*\}", row))
            if name == "Positions":
                values = ast.literal_eval(row.strip())
                require(isinstance(values, dict) and values.get("Quantity") == "0"
                        and values.get("Side", "") in ("", "-", "Flat"))
            elif name == "Accounts":
                values = ast.literal_eval(row.strip())
                require(values["Display name"] == "DEMO" and values["Connection"] == "Simulation"
                        and re.fullmatch(r"\$-?[0-9,]+\.[0-9]{2}", values["Cash value"])
                        and Decimal(values["Cash value"][1:].replace(",", "")) == Decimal(cash))
    summary_line = next(lines)
    sm = re.fullmatch(
        r"SUMMARY: DEMO orders (\d+), non-terminal (\d+) \| DEMO positions (\d+) \| "
        r"DEMO executions (\d+) \| cash (-?\d+\.\d\d)",
        summary_line,
    )
    require(sm and Decimal(sm[5]) == Decimal(cash) and list(lines) == ["RESULT: COMPLETE", "[exit 0]"])
    probe = tmp / "tf_probe.txt"
    probe.write_text(text)
    view, err = cal_eval.parse_tf(probe, strict=True)
    require(view and not err and not view["pos"] and not view["nonterm"])
    order_ids = [o.get("ID", "") for o in view["orders"]]
    exec_ids = [x.get("ID", "") for x in view["execs"]]
    require(all(order_ids) and len(set(order_ids)) == len(order_ids) == inv["expected_orders"]
            and sorted(order_ids) == inv["order_ids"])
    require(all(exec_ids) and len(set(exec_ids)) == len(exec_ids) == inv["expected_execs"]
            and sorted(exec_ids) == inv["exec_ids"])
    receipt.write_text(text)

def main(tmp):
    global stage
    for file in (mover, checker, home / "box_ps.sh", home / "runs_check.py", home / "log_grammar.py",
                 cal / "cal_eval.py", cal / "tools/state_eval.py", cal / "tools/log_grammar.py",
                 tools / "box/guard.sh", tools / "box/a7/job.sh", tools / "playback/mask.py", home / "tabs_full.py"):
        require(file.is_file() and file.stat().st_size)
    cal_eval = load_cal_eval()
    guard(400)
    receipts = Path(tempfile.mkdtemp(prefix="receipt-", dir=here))
    expected = receipts / "expected_replacement.json"
    stage = "plan"
    data, marked, clean = plan(expected, cal_eval)
    grid, reader = make_jobs(tmp, marked, clean)
    print("VERDICT PLAN: PASS", flush=True)
    stage = "grid"
    old, new = rows(grid, receipts / "m4_rows.txt")
    stage = "account view"
    account(tmp, receipts / "pre_tf.txt", data, cal_eval)
    pre = data["pre_sr"]
    end, current, hb = state(reader, receipts / "pre_sr.txt", data, marked, old, stamp(pre["nowUtc2"]))
    print("GRID CLEAR | ALL RUNS STOPPED | SWITCH ABSENT", flush=True)
    stage = "swap unconfirmed"
    proof = ":".join([tag, str(int(end.timestamp())), current, new, pre["log_sha256"], hb,
                      clean["confirmedProfit"], clean["modelProfit"]])
    # Reserve the whole post-check sequence before dispatching the only write.
    require(box(mover, proof, reserve=1150) == "SWAP OK\n")
    print("ARCHIVE AND SWAP VERIFIED", flush=True)
    post = receipts / "post_sr.txt"
    state(reader, post, data, clean, new, end, post=True)
    stage = "account view"
    tf = receipts / "post_tf.txt"
    account(tmp, tf, data, cal_eval)
    stage = "grid"
    final_rows = receipts / "post_rows.txt"
    require(rows(grid, final_rows) == (old, new))
    stage = "verification"
    require(json.loads(expected.read_text()) == data)
    output = invoke(python + [checker, "verify", "--expected", expected, "--post-sr", post,
                              "--post-tf", tf, "--post-rows", final_rows])
    verdict(output.decode().splitlines(), "RECORD_RECOVERY")

try:
    with tempfile.TemporaryDirectory(dir=here) as tmp:
        main(Path(tmp))
except Stop as exc:
    print("STOP:", exc)
    sys.exit(7 if str(exc) == "guard" else 9)
except (Exception, KeyboardInterrupt):
    print("STOP:", stage)
    sys.exit(9)
print("VERDICT RECORD_RECOVERY: PASS")
PY
