#!/usr/bin/env bash
# Deliberate stopped installation only. Never source run data or forward diagnostics.
set +x
set -uo pipefail
umask 077
if [[ $# != 1 || -z $1 ]]; then echo 'STOP: folder'; exit 2; fi
exec python3 -IB - "$0" "$1" 2>/dev/null <<'PY'
import base64
import datetime as dt
from decimal import Decimal as D
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile

here = Path(sys.argv[1]).resolve().parent
bot = here.parents[1]
drills, home = bot / "drills", bot / "rehearsal_fe"
sys.path.insert(0, str(drills))
from baseline import approved_v45
writer = here / "record_install_drill.ps1"
transport = drills / "box_ps.sh"
root = Path(os.path.abspath(sys.argv[2]))
python = [sys.executable, "-IB"]
keys = ("format account mode FundedVersion start floor status lastEod confirmedProfit "
        "confirmedDate modelProfit modelDate dayPnl dayPnlDate recoveryRequired pendingSignal pendingDate").split()
profits = ("confirmedProfit", "modelProfit", "dayPnl")
hbkeys = "dispatchUtc lastCompletedAuditUtc completed held run manualHold stateOk validated recoveryRequired".split()
outcomes = {"D1_FLAT": False, "D2_FLAT_BRACKET": False, "D1_OPEN_HELD": True,
            "D1_OPEN_HANDOFF": True, "D1_OPEN_UNHELD": True, "D2_OPEN_PROTECTED": True}
digest = r"[a-f0-9]{64}"
stage = "folder"
inputs = {}
groups = {}
locks = []
absent = {"emergency", "unresolved", "fault_failed.txt", "installed.state", "release.private"}

class Stop(Exception):
    pass

def require(test):
    if not test:
        raise ValueError

def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result)
        result[key] = value
    return result

def decode(text):
    def invalid(value):
        raise ValueError
    return json.loads(text, object_pairs_hook=unique, parse_float=D, parse_constant=invalid)

def regular(path):
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1)
    return path

def read(name):
    path = regular(root / name)
    raw = path.read_bytes()
    require(inputs.setdefault(name, raw) == raw and b"\0" not in raw and b"\r" not in raw)
    return raw.decode()

def lines(name):
    text = read(name)
    require(text.endswith("\n"))
    return text[:-1].split("\n")

def one(pattern):
    name, = root.glob(pattern)
    require(groups.setdefault(pattern, name.name) == name.name)
    return name.name

def unchanged():
    require(root.resolve(strict=True) == root == Path(sys.argv[2]).resolve(strict=True))
    for name in absent:
        require(not os.path.lexists(root / name))
    for pattern in groups:
        one(pattern)
    for name in inputs:
        read(name)

def invoke(script, *args):
    result = subprocess.run(python + [script, *args], capture_output=True, timeout=90)
    require(not result.stderr and result.returncode == 0)
    return result.stdout.decode()

def guard(seconds):
    # Use the drill transport's byte-exact guard and CT projection, also before
    # starting a sequence. box_ps rechecks immediately before its own dispatch.
    try:
        result = subprocess.run(["bash", "-c", '. "$1" || exit 78; guard_clear "$2"',
                                 "guard", drills / "transport.sh", str(seconds)],
                                capture_output=True, timeout=12)
        require(result.returncode == 0 and not result.stdout and not result.stderr)
    except Exception:
        raise Stop("guard") from None

def size(src, arg):
    require(src.isascii() and "\r" not in src and src.count("__SINCE__") == 1
            and re.fullmatch(r"[0-9:T.Z+-]*[a-f0-9]*", arg))
    require(len(base64.b64encode(src.replace("__SINCE__", arg).encode("utf-16le"))) < 8100)

def box(path, arg="", cap=60, reserve=0):
    size(path.read_bytes().decode(), arg)
    guard(max(reserve, cap + 36))
    p = subprocess.run(["timeout", "-k", "5", str(cap+30), "bash", transport, path, str(cap), arg],
                       capture_output=True)
    if p.returncode and not p.stderr:
        if p.returncode == 7 and not p.stdout:
            raise Stop("guard")
        refusal = re.fullmatch(rb"STOP: (proof|guard|nt|paths|inventory|lock|changed|replacement|archive|write|replace)\n",
                               p.stdout)
        if refusal:
            raise Stop(refusal[1].decode())
    require(p.returncode == 0 and not p.stderr)
    return p.stdout.decode()

def stamp(value):
    require(re.fullmatch(r"[0-9]{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{7}Z", value))
    return dt.datetime.fromisoformat(value[:-1] + "+00:00")

def config():
    global stage
    require(root.parent == drills and root.resolve(strict=True) == root and root.is_dir())
    stage = "setup"
    for name in (".post.lock", ".watch.lock"):
        fd = regular(root / name).open("rb")
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        locks.append(fd)
    require(not os.path.lexists(root / "record_install"))
    unchanged()
    stage = "run"
    env = unique(line.split("=", 1) for line in lines("drill.env") if line and not line.startswith("#"))
    kind, evening = env["DRILL_KIND"], env["EVENING"]
    date = dt.date.fromisoformat(evening)
    require(str(date) == evening and env["DAY"] == str(date + dt.timedelta(days=1))
            and kind in ("D1", "D2") and root.name == f"run_{kind}_{date:%Y%m%d}"
            and env["DH"] == str(drills) and env["H"] == str(home) and env["BUILD"] == "v45"
            and env["PREV_ROUTE"] == ("ordinary" if kind == "D1" else "post_drill")
            and env["DRILL_SIDE"] in ("1", "-1") and re.fullmatch("[0-9]{2}:[0-9]{2}", env["DRILL"]))
    approved_v45(env)
    state = decode(read("state.json"))
    run = state["run"]
    end = state["end"].partition(":")[0]
    manual = outcomes[end]
    require(end.startswith(kind + "_") and re.fullmatch("[0-9a-f]{32}", run)
            and re.fullmatch("[0-9a-f]{32}", env["PREV_RUN"])
            and re.fullmatch(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", env["MVID"])
            and run != env["PREV_RUN"] and state.get("run_seen") in (None, run)
            and state["phase"] == "POST_FAULT" and state["post_tf_ok"] is True
            and state["check_ok"] is True and state["fault_valid"] is True)
    signal = state["entry"]["name"]
    prefix = "FPL" if env["DRILL_SIDE"] == "1" else "FPS"
    require(re.fullmatch(prefix + "[0-9]{1,10}_[0-9a-f]{32}", signal))
    stage = "route"
    for name in ("fault_started", "fault_ended", *(("cut_start", "cut_verified") if kind == "D1"
                                                  else ("d2_nt_exited", "d2_stopped"))):
        read(name + ".txt")
    if manual:
        decode(read("handoff.json"))
        request, = lines("hold.request")
        require(re.fullmatch(r"[0-9]{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", request)
                and (not state["hold"] or state["hold"]["request_utc"] == request)
                and not state.get("exit") and (state["post_open_protected"] or state.get("bracket_closed")))
    else:
        absent.update(("handoff.json", "hold.request"))
        unchanged()
    require(invoke(drills / "baseline.py", root, "gate") == "")
    return env, state, end, manual

def number(value):
    require(type(value) in (D, int, str)
            and re.fullmatch(r"-?[0-9]{1,9}(?:\.[0-9]{1,17})?(?:[eE][+-]?[0-9]{1,3})?", str(value)))
    d = D(value)
    require(abs(d) < 10**9)
    return d

def amount(value):
    d = number(value)
    s = format(d, ".2f")
    require(re.fullmatch(r"-?[0-9]{1,8}\.\d\d", s) and D(s) == d)
    return s

def settlement(env, state, marked):
    # Reconcile the two POST objects with the retained job, the actual entry,
    # the original bracket and the arithmetic. POST stores the three results
    # as JSON numbers and the untouched fields as strings.
    job = lines(one("reconcile_POST.*"))
    arithmetic, fee, repl, hist, verdict, final = job
    require((fee, verdict, final) == ("fee_check_ok=True", "RESULT: RECONCILED", "[exit 0]"))
    objects = []
    for name, text in (("replacement", repl), ("history", hist)):
        obj = decode(read(name + ".json"))
        tag = name.upper() + "_JSON: "
        require(text.startswith(tag) and decode(text[len(tag):]) == obj)
        objects.append(obj)
    clean, history = objects
    pre = decode(read("pre_baseline.json"))
    for k, var in zip(("start", "floor", *profits, "cash"),
                      ("START_BALANCE", "PRE_FLOOR", "PRE_CONFIRMED_PROFIT", "PRE_MODEL_PROFIT", "PRE_DAY_PNL", "PRE_CASH")):
        require(abs(number(pre[k]) - number(env[var])) <= D("0.000001"))
        if k != "cash":
            require(abs(number(pre[k]) - number(marked[k])) <= D("0.000001"))
    require(pre["lastEod"] == history["lastEod"] == env["DAY"]
            and history["manual_ids"] == pre["manual_ids"]
            and int(env["BASE_EXEC"]) == len(pre["exec_ids"]))
    for key in ("order", "exec"):
        ids, terms = key + "_ids", key + "_terms"
        require(state["base_" + ids] == pre[ids] == sorted(pre[terms])
                and history[ids] == sorted(history[terms])
                and all(history[terms][k] == v for k, v in pre[terms].items()))
    orders, fills = history["order_terms"], history["exec_terms"]
    entry, legs = state["entry"], state["legs"]
    oid, eid, signal = entry["order_id"], entry["id"], entry["name"]
    require(set(orders) - set(pre["order_ids"]) == {oid, legs["stop"], legs["target"]}
            and len({oid, legs["stop"], legs["target"]}) == 3)
    new = set(fills) - set(pre["exec_ids"])
    require(eid in new)
    xid, = new - {eid}
    e, x = fills[eid], fills[xid]
    side = int(env["DRILL_SIDE"])
    require(e[7:9] == [signal, oid] and orders[oid][0] == signal and e[0] < x[0]
            and e[1:4] == [1, 0, 1] and x[1:4] == [0, 1, 1] and e[9] == (1-side)//2
            and x[9] == 1-e[9] and x[8] in (legs["stop"], legs["target"]) and orders[x[8]][0] == x[7])
    for leg, label in (("stop", "Stop loss"), ("target", "Profit target")):
        order = orders[legs[leg]]
        require(order[0] == label and order[6] == eid and
                order[3:6] == ([1, 1, 2] if x[8] == legs[leg] else [1, 0, 1]))
    if state.get("exit"):
        require([state["exit"][k] for k in ("id", "name", "order_id")] == [xid, x[7], x[8]])
    start, floor = number(marked["start"]), number(marked["floor"])
    cash, before = number(history["cash"]), number(pre["cash"])
    gross = (number(x[4]) - number(e[4])) * side * 2
    charges = before + gross - cash
    co, rt = number(env["CASH_ONLY"]), number(env["VERIFIED_RT"])
    fees = [number(v) for fill in (e, x) for v in fill[5:7]]
    require(min(fees) >= 0 and rt > 0 and abs(charges - rt) <= D(".005") and number(env["COST"]) == 2)
    if co == -1:
        require(abs(sum(fees) - rt) <= D(".005"))
    else:
        require(0 <= co <= rt and not sum(fees) and abs(before-number(state["entry_cash"])-co) <= D(".005"))
    values = [cash-start, *(number(pre[k]) + gross - 2 for k in profits[1:])]
    status = "PASSED" if values[0] >= 3000 else "FAILED" if values[0] <= floor else ""
    expected = dict(marked, status=status, recoveryRequired="0", pendingDate="", pendingSignal="")
    for key, value in zip(profits, values):
        require(type(clean[key]) in (D, int) and abs(number(clean[key])-value) <= D("0.000001"))
        expected[key] = clean[key]
    require(expected == clean and all(history[k] == clean[k] for k in ("start", "floor", *profits)))
    result = {k: amount(v) if k in profits else v for k, v in clean.items()}
    fields = ["pre_cash", "gross", "final_cash", "charges", *("new_" + k for k in profits)]
    nums = [before, gross, cash, charges, *(result[k] for k in profits)]
    require(arithmetic == " | ".join(["drill arithmetic: kind " + env["DRILL_KIND"],
                                      *(f"{k} {amount(v)}" for k, v in zip(fields, nums))]))
    account = (f"SUMMARY: DEMO orders {len(orders)}, non-terminal 0 | DEMO positions 0 | "
               f"DEMO executions {len(fills)} | cash {amount(cash)}")
    return result, arithmetic, account

def stopped(env, state, manual):
    name = one("post_sr_*_final.txt")
    sr = lines(name)
    fields = unique(x.split("=", 1) for x in sr if not x.startswith("log: "))
    run, day, kind = state["run"], env["DAY"], env["DRILL_KIND"]
    marked = {k[4:]:v for k,v in fields.items() if k.startswith("rec.")}
    require(set(marked) == set(keys)-{"account"} and marked["pendingSignal"] == state["entry"]["name"]
            and fields["files.manual"] == str(int(manual)) and fields["stem.manual"] == str(manual)
            and fields["files.manual.gate"] == "1" and fields["stem.manual.gate"] == "True")
    report = invoke(drills / "drill_state_eval.py", "stopped", root / name, "--day", day, "--run", run,
                    "--evidence", root, "--expect-recovery", "True", "--route", kind.lower(),
                    "--start", env["START_BALANCE"], "--floor", env["PRE_FLOOR"],
                    "--confirmed-profit", env["PRE_CONFIRMED_PROFIT"], "--model-profit", env["PRE_MODEL_PROFIT"],
                    "--day-pnl", env["PRE_DAY_PNL"], "--verified-rt", env["VERIFIED_RT"],
                    "--drill-side", env["DRILL_SIDE"])
    verdict = f"VERDICT stopped: PASS | run {run}"
    require(report == read(name + ".stopped.txt") and report.endswith(verdict + "\n")
            and all(s.startswith("PASS ") for s in report.splitlines()[:-1]))
    check = invoke(home / "runs_check.py", root / name).splitlines()
    require(len(check) >= 2 and check[-1] == f"ALL RUNS STOPPED ({len(check)-1} runs)"
            and check[-2].startswith(f"run {run[:8]}: stop "))
    # Bind schedule and loaded module to this run's preamble, including D2
    # where .manual is installed AFTER the final watchdog line.
    logs = [x[5:] for x in sr if x.startswith("log: ")]
    idx, = [i for i,x in enumerate(logs) if " startup DEMO " in x and f", run={run}," in x]
    prior = [i for i,x in enumerate(logs[:idx]) if " watchdog stopped," in x]
    require(prior and logs[prior[-1]].endswith(", run=" + env["PREV_RUN"]))
    segment = logs[prior[-1]+1:idx]
    banner = f"FastEval50K v45, module {env['MVID']}, Calculate=OnBarClose"
    require(logs[idx][:10] == env["EVENING"] and segment[-1][24:] == banner
            and [x[24:] for x in logs[prior[-1]+1:] if x[24:].startswith("FastEval50K ")] == [banner]
            and [x[24:] for x in segment if " Simulation drills enabled " in x] ==
            [f"Simulation drills enabled on DEMO at {env['DRILL']} Chicago, DrillOnly=True"])
    submitted, = [x for x in logs[idx:] if " submitting drill entry " in x]
    require(submitted.startswith(env["EVENING"] + " ") and
            submitted[24:].startswith(f"submitting drill entry {marked['pendingSignal']} side "
                                      f"{env['DRILL_SIDE']} qty 1 stop 40 target 80 ticks, "))
    require(sum(" MANUAL ON UTC " in x for x in logs[idx:]) == int(manual and kind == "D1"))
    hb = "".join(k + "=" + fields["hb2."+k] + "\n" for k in hbkeys)
    require(fields["hb2.run"] == run and re.fullmatch(digest, fields["log.sha256"]))
    return sr, fields, marked, hashlib.sha256(hb.encode()).hexdigest()

def post(env, state, end, manual, fields, arithmetic, account):
    kind, run = env["DRILL_KIND"], state["run"]
    require(read("post_done") == "")
    tag = one("*_off_result.txt").removesuffix("_off_result.txt")
    require(re.fullmatch(kind.lower() + r"(?:_r[23])?", tag) and
            lines(tag + "_off_result.txt") == ["command exit 0", "SESSION OFF OK: " + tag])
    inspection = "INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off"
    require(lines(one("post_inspect_*.txt")) == [inspection, "[exit 0]"])
    require(lines(one("post_tf_*.txt"))[-3:] == [account, "RESULT: COMPLETE", "[exit 0]"])
    summary = lines("post_summary.txt")
    hold = (state.get("hold") or {}).get("code", "-")
    require(re.fullmatch(r"drill post checks \(" + kind + r"\) [0-9-]{10} [0-9:]{8} CT, run " + run
                         + ", watch end: " + end + ", hold: " + hold, summary[0]))
    release = fields["log.count"] + ":" + fields["log.sha256"]
    switch = ["manual switch present (release only after stopped reconciliation and format-9 update; RECOVERY.md 6)"]
    require(summary[1:] == ["row off: INSPECTION OK", "stopped check passed", "ALL RUNS STOPPED",
            *(switch if manual else []), "account: " + account, "POST reconciliation: RECONCILED",
            arithmetic, "A10 release argument (log lines:digest): " + release, "RESULT: ALL CHECKS PASSED"])

def scripts(tmp, marked, clean):
    # Use the writer's guard, inventory, exclusive opens and finally block for
    # the read-only plan too. Only these whitelisted literals enter PowerShell.
    src = writer.read_bytes().decode("ascii")
    longest = "2:1:2000-12-31:9999999999:2:" + "-99999999.99:"*3 + "f"*256
    size(src, longest)
    def template(record):
        require(all(re.fullmatch("[A-Za-z0-9_.+-]*", v) for v in record.values()))
        return "".join(f"{k}={record.get(k, '$s')}\n" for k in keys)
    plan = tmp / "plan.ps1"
    start = src.index("function G{")
    finish = src.index("$e='changed'")
    check = (src[:src.index("$p=")] + "$w='__SINCE__'\n$ts=[DateTimeOffset]::UtcNow.ToUnixTimeSeconds()\n"
             + src[start:finish] + '''$e='changed'
function HashText($text){
 $bytes=[Text.Encoding]::UTF8.GetBytes($text)
 (Get-FileHash -InputStream ([IO.MemoryStream]::new($bytes))).Hash
}
''' + '$old=HashText "' + template(marked) + '"\n$new=HashText "' + template(clean) + '"\n'
             + 'if((Hx $r)-ne $old){throw}\n"${old}:$new"\n'
             + src[src.index('}catch{"STOP:'):])
    require("::Replace" not in check and "::Copy" not in check)
    size(check, "1")
    plan.write_text(check)
    # Reviewed full reader, specialized as in recswap. Hash exactly the
    # snapshot parsed by the reader. No truncated/SINCE log is accepted.
    reader = tmp / "state_read.ps1"
    src = (home / reader.name).read_bytes().decode("ascii")
    old = "$rl = [IO.File]::ReadAllLines($recs[0].FullName)"
    full, = [line for line in src.splitlines() if line.strip().startswith("if ($since)")]
    require(src.count(old) == 1 and full.endswith("else { $sel = $lines }"))
    src = src.replace(full, "$sel=$lines").replace(old, r'''$v=[IO.File]::ReadAllBytes($recs[0].FullName)
"record.sha256="+(Get-FileHash -InputStream ([IO.MemoryStream]::new($v))).Hash
$rl=[Text.Encoding]::UTF8.GetString($v).TrimEnd("`n").Split("`n")''')
    src = "\n".join(line.strip() for line in src.splitlines()) + "\n"
    size(src, "")
    reader.write_text(src)
    return plan, reader

def fresh(reader, sr, record, expected_hash, after):
    raw = box(reader, cap=90)
    require(raw.endswith("\n") and not re.search(r"DEMO[0-9]|[\r\x00]", raw, re.I))
    got = raw[:-1].split("\n")
    fields = unique(line.split("=", 1) for line in got if not line.startswith("log: "))
    begin, end = stamp(fields["nowUtc"]), stamp(fields["nowUtc2"])
    require(after < begin and 7 <= (end - begin).total_seconds() <= 120
            and fields["record.sha256"] == expected_hash.upper())
    # Compare the entire masked stream, including frozen heartbeat, identity
    # counts and every log line, against the independently re-evaluated POST.
    expected = []
    for line in sr:
        key = line.partition("=")[0]
        if key.startswith("rec."):
            line = key + "=" + record[key[4:]]
        elif key in ("nowUtc", "nowUtc2"):
            line = key + "=" + fields[key]
        elif key == "recmeta.lines":
            expected.append("record.sha256=" + expected_hash.upper())
        expected.append(line)
    require(got == expected)
    keep = {"nowUtc2", "record.sha256", "records", "recmeta.lines", "recmeta.accountLines",
            "recmeta.accountMatchesStem", *("rec."+k for k in record)}
    retained = [line for line in got if line.partition("=")[0] in keep]
    return end, fields["record.sha256"].lower(), "\n".join(retained) + "\n"

def save(path, text):
    with path.open("x") as file:
        file.write(text)
        file.flush()
        os.fsync(file.fileno())

def main(tmp):
    global stage
    env, state, end, manual = config()
    stage = "stopped"
    sr, fields, marked, hb = stopped(env, state, manual)
    stage = "settlement"
    clean, arithmetic, account = settlement(env, state, marked)
    stage = "post"
    post(env, state, end, manual, fields, arithmetic, account)
    stage = "setup"
    plan, reader = scripts(tmp, marked, clean)
    unchanged()
    stage = "plan"
    flag = str(int(manual))
    result = box(plan, flag, reserve=600)
    require(re.fullmatch("[A-F0-9]{64}:[A-F0-9]{64}\n", result))
    old, new = result[:-1].lower().split(":")
    require(old != new)
    stage = "state"
    before, current, _ = fresh(reader, sr, marked, old, stamp(fields["nowUtc2"]))
    run, log = state["run"], fields["log.sha256"]
    # The drill transport permits only one hex suffix. Four fixed-width
    # digests follow the bounded numeric prefix, without separators. The
    # writer gets run8 from the checked heartbeat on the box.
    proof = ":".join([env["DRILL_KIND"][1], flag, env["EVENING"], str(int(before.timestamp())),
                      str(("", "PASSED", "FAILED").index(clean["status"])), *(clean[k] for k in profits),
                      current + new + log + hb])
    stage = "evidence"
    unchanged()
    approved_v45(env)
    receipts = root / "record_install"
    receipts.mkdir()
    save(receipts / "before.txt", f"run={run}\npendingSignal={marked['pendingSignal']}\n"
         f"nowUtc2={before.isoformat()}\nlog.sha256={log}\nheartbeat.sha256={hb}\n"
         f"marked.sha256={current}\nreplacement.sha256={new}\n")
    stage = "install unconfirmed"
    require(box(writer, proof, reserve=350) == "INSTALL OK\n")
    stage = "readback"
    _, _, readback = fresh(reader, sr, clean, new, before)
    # Save only verified fields. No raw transport output, names from logs,
    # UI details or malformed diagnostics are persisted, even on errors.
    path = receipts / "readback.state"
    save(path, readback)
    stage = "verify"
    unchanged()
    require(invoke(drills / "baseline.py", root, "verify", path) == "")
    save(receipts / "result.txt", "DRILL INSTALL VERIFIED\n")

try:
    with tempfile.TemporaryDirectory(dir=here) as tmp:
        main(Path(tmp))
except Stop as exc:
    print("STOP:", exc)
    sys.exit(7 if str(exc) == "guard" else 9)
except (Exception, KeyboardInterrupt):
    print("STOP:", stage)
    sys.exit(9)
print("DRILL INSTALL VERIFIED")
PY
