#!/usr/bin/env python3
"""Local read-only evaluator for FastEval50K and FastFunded50K live VPS checks.

Reads LIVE-masked output of live_state_read.ps1 from stdin, evaluates running state,
heartbeats, log grammar, connection history, exposure/working orders, record/model
consistency, evaluation/funded status, and shortened-session reminders.

Prints ONLY safe static summary lines (never raw log lines, account names, or numbers):
  LIVE OK <bot> <slot>
  LIVE ATTENTION <bot> <slot>: <reasons>
On morning checks the day before a date listed in shortened.txt, adds:
  LIVE REMINDER: <date> shortened, switch the row off before 17:00 CT
"""
import argparse
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys
import tempfile
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from log_grammar import (
    CC_RE,
    CU_RE,
    EXPO_FLAT,
    RUNID,
    SIGF,
    c_cn,
    c_dr,
    c_mn,
    c_st,
    c_wd,
    c_ws,
    conn_problems,
    g_st,
    g_su,
    g_ws,
    line_ts,
    low,
    malformed,
)

CT = ZoneInfo("America/Chicago")
VALID_BOTS = ("FastEval50K", "FastFunded50K")
VALID_SLOTS = ("morning", "night", "open", "midday", "close")
KEYS17 = [
    "format",
    "account",
    "mode",
    "FundedVersion",
    "start",
    "floor",
    "status",
    "lastEod",
    "confirmedProfit",
    "confirmedDate",
    "modelProfit",
    "modelDate",
    "dayPnl",
    "dayPnlDate",
    "recoveryRequired",
    "pendingSignal",
    "pendingDate",
]
HB_FLAGS = ("completed", "held", "manualHold", "stateOk", "validated", "recoveryRequired")
HB_ALL = set(HB_FLAGS) | {"run", "dispatchUtc", "lastCompletedAuditUtc"}
TERMINAL_ORDER_STATES = {"Cancelled", "Filled", "Rejected"}
TRAILING = 2000.0
FLOOR_LOCK = 100.0
FIRM_PASS_PROFIT = 3000.0
STUCK_ROOM = 400.0
FUNDED_DAY_CAP = 300.0
PAYOUT_MIN = 500.0
PAYOUT_BASE = 4100.0
TOL = timedelta(seconds=2)

NUM = r"(-?(?:[0-9]+(?:\.[0-9]+)?)(?:[Ee][+-]?[0-9]+)?)"
MONEY = r"(-?[0-9]+\.[0-9]{2})"
GUID_RE = r"[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}"
SHA256_RE = r"[0-9a-f]{64}"

SESSION_RE = re.compile(
    r"session (\d{4}-\d\d-\d\d), confirmed cash "
    + MONEY
    + r", model "
    + MONEY
    + r", floor "
    + MONEY
    + r", room "
    + MONEY
    + r", daily "
    + MONEY
    + r", status (trading|PASSED|FAILED|REPLACE|STUCK)$"
)
PRIOR_CLOSE_RE = re.compile(r"prior confirmed close (\d{4}-\d\d-\d\d) profit " + MONEY + r"$")
FUNDED_REMINDER_RE = re.compile(
    r"funded: "
    + MONEY
    + r" above buffer and reserve, verify cycle profit >= 500 and best day <= 40% before payout$"
)
SUBMIT_RE = re.compile(
    r"submitting (night|open|midday) entry ("
    + SIGF
    + r") side (1|-1) qty (\d+) stop (\d+) target (\d+) ticks, CT deadline (\S+), cash "
    + MONEY
    + r", model "
    + MONEY
    + r", room "
    + MONEY
    + r"$"
)
MARKER_RE = re.compile(r"recovery marker installed for (" + SIGF + r"), entry cutoff CT (\S+)$")
RETIRED_RE = re.compile(
    r"retired ("
    + SIGF
    + r"), flat and cleaned up, recovery marker cleared, status (trading|PASSED|FAILED|REPLACE|STUCK)$"
)
EXEC_RE = re.compile(
    r"execution (\S+) order (\S+) (.+) (Buy|Sell|SellShort|BuyToCover) qty (\d+) price "
    + NUM
    + r" signal (\S*) at (\S+) commission "
    + NUM
    + r"$"
)
ORDER_RE = re.compile(
    r"order (\S*) (.+?) \((\S*)\) (\w+) (\w+) qty (\d+) filled (\d+) stop "
    + NUM
    + r" limit "
    + NUM
    + r" error (\S+) .* OCO (\S*) at (\S+)$"
)
EXPECTED_RE = re.compile(
    r"cash expected "
    + MONEY
    + r" from "
    + MONEY
    + r", gross "
    + MONEY
    + r", modeled net "
    + MONEY
    + r", execution fees "
    + NUM
    + r", execution sequence (\d+)$"
)
CONFIRMED_RE = re.compile(
    r"cash confirmed "
    + MONEY
    + r", real profit "
    + MONEY
    + r", model "
    + MONEY
    + r", sizing "
    + MONEY
    + r"$"
)
CLOSE_RE = re.compile(
    r"closed (long|short) (\d+) micros, "
    + NUM
    + r" -> "
    + NUM
    + r" \((.+)\), model "
    + MONEY
    + r", daily "
    + MONEY
    + r" on (\d{4}-\d\d-\d\d)$"
)
POSTING_RE = re.compile(r"USD CashValue #(\d+) " + NUM + r" UTC (\S+)$")
OBSERVED_RE = re.compile(
    r"cash observed " + MONEY + r", update " + MONEY + r" sequence (\d+), pre-trade sequence (\d+)$"
)
EXPO_RE = re.compile(
    r"signed strategy (-?\d+), PositionAccount (-?\d+), account row (-?\d+), ledger (-?\d+), other exposure (True|False): (agree|discrepancy)$"
)

ALLOWED_REASONS = frozenset(
    {
        "ssh failed",
        "state read refused",
        "ambiguous or forbidden stem",
        "state dir missing",
        "invalid state payload",
        "NinjaTrader not running",
        "multiple NinjaTrader processes",
        "clock skew",
        "invalid timezone",
        "invalid slot for funded",
        "shortened calendar invalid",
        "shortened day active",
        "manual switch present",
        "state inventory",
        "record changed",
        "record inconsistent",
        "model inconsistent",
        "evaluation or funded mode mismatch",
        "hash mismatch",
        "build or settings mismatch",
        "run absent or stopped",
        "run changed",
        "identity mismatch",
        "heartbeat missing",
        "stale heartbeat",
        "heartbeat stalled",
        "heartbeat flags",
        "audit replay",
        "sample interval",
        "HOLD",
        "manual HOLD",
        "safety fault",
        "FPX exhausted",
        "manual or drill",
        "connection problem",
        "status PASSED",
        "status FAILED",
        "status REPLACE",
        "status STUCK",
        "unexpected status",
        "open position",
        "working order",
        "open reservation",
        "recovery required",
        "order rejected",
        "night slot entry",
        "log missing",
        "log truncated",
        "log output capped",
        "log grammar",
        "log history changed",
        "unexplained cash change",
        "payout reminder mismatch",
        "funded daily cap",
        "floor breached",
        "funded room",
    }
)


def atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=path.parent)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def parse_utc(value: str):
    if not value:
        return None
    m = re.fullmatch(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.(\d+))?(Z|[+-]\d\d:\d\d)", value)
    if not m:
        return None
    base, frac, tz = m.groups()
    frac6 = ((frac or "") + "000000")[:6]
    tz_norm = "+00:00" if tz == "Z" else tz
    try:
        return datetime.fromisoformat(f"{base}.{frac6}{tz_norm}").astimezone(timezone.utc)
    except ValueError:
        return None


def parse_strict_hb_utc(value: str):
    if not value or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{7}Z", value):
        return None
    try:
        return datetime.fromisoformat(value[:-2] + "+00:00")
    except ValueError:
        return None


def trading_day_ct(ct_naive: datetime) -> str:
    return (ct_naive + timedelta(minutes=420)).date().isoformat()


def finite_float(value):
    try:
        x = float(value)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def same(x, y, eps=0.005001) -> bool:
    fx, fy = finite_float(x), finite_float(y)
    return fx is not None and fy is not None and abs(fx - fy) <= eps


def load_shortened_dates(path: Path):
    if not path.is_file():
        return None
    dates = set()
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if not re.fullmatch(r"\d{4}-\d\d-\d\d", line):
            return None
        try:
            parsed = date.fromisoformat(line)
        except ValueError:
            return None
        if parsed.isoformat() != line:
            return None
        dates.add(line)
    return dates


def parse_stream(raw_text: str):
    kv = {}
    dup = []
    logs = []
    refused = False
    for raw_line in raw_text.splitlines():
        line = raw_line.rstrip("\r\n")
        if not line:
            continue
        if line.startswith("REFUSED:"):
            refused = True
            continue
        if line.startswith("log: "):
            logs.append(line[5:])
            continue
        if "=" in line and not line.startswith(" "):
            k, v = line.split("=", 1)
            if k in kv:
                dup.append(k)
            kv[k] = v
        else:
            dup.append("__malformed_kv__")
    return kv, dup, logs, refused


def parse_frac(val):
    if not val:
        return None
    m = re.fullmatch(r"(\d+)/(\d+)", val)
    if not m:
        return None
    return int(m.group(1)), int(m.group(2))


def evaluate(args, raw_text: str):
    issues = []

    def add(code: str) -> None:
        if code not in ALLOWED_REASONS:
            raise RuntimeError("disallowed issue code")
        if code not in issues:
            issues.append(code)

    def need(cond: bool, code: str) -> bool:
        if not cond:
            add(code)
        return bool(cond)

    if args.now_utc:
        local_now_utc = parse_utc(args.now_utc)
        if local_now_utc is None:
            raise ValueError("invalid --now-utc")
    else:
        local_now_utc = datetime.now(timezone.utc)
    local_now_ct = local_now_utc.astimezone(CT).replace(tzinfo=None)
    local_trading_day = trading_day_ct(local_now_ct)

    # Shortened calendar check and morning reminder
    shortened_path = Path(args.shortened_file) if args.shortened_file else (HERE / "shortened.txt")
    shortened_dates = load_shortened_dates(shortened_path)
    reminder = ""
    if shortened_dates is None:
        add("shortened calendar invalid")
    else:
        if args.slot == "morning":
            tomorrow = (local_now_ct.date() + timedelta(days=1)).isoformat()
            if tomorrow in shortened_dates:
                reminder = f"LIVE REMINDER: {tomorrow} shortened, switch the row off before 17:00 CT"
        if local_trading_day in shortened_dates:
            add("shortened day active")

    if args.bot == "FastFunded50K" and args.slot == "night":
        add("invalid slot for funded")

    evidence = {
        "bot": args.bot,
        "slot": args.slot,
        "checkUtc": local_now_utc.isoformat(),
        "tradingDay": local_trading_day,
        "sshRc": args.ssh_rc,
        "issues": issues,
        "reminder": reminder,
        "ntRunning": None,
        "hbAgeSeconds": [],
        "flags": [],
        "counts": {
            "logLines": 0,
            "holds": 0,
            "faults": 0,
            "connections": 0,
            "trades": 0,
            "payoutReminders": 0,
            "workingOrders": 0,
            "netSignedQty": 0,
        },
        "hashes": {},
        "status": None,
        "recordConsistent": False,
        "modelConsistent": False,
    }

    kv, dup, received_logs, refused = parse_stream(raw_text)

    # Check transport / VPS refusal errors first
    err = kv.get("error", "")
    if refused or args.ssh_rc == 126:
        add("state read refused")
    elif err in ("forbidden_stem", "forbidden_account", "ambiguous_stems", "no_live_stem"):
        add("ambiguous or forbidden stem")
    elif err == "state_dir_missing":
        add("state dir missing")
    elif err:
        add("state read refused")
    elif args.ssh_rc != 0:
        add("ssh failed")

    if issues and (args.ssh_rc != 0 or refused or err):
        evidence["verdict"] = "ATTENTION"
        return evidence, None

    # Basic protocol and payload sanity
    if not need(
        kv.get("protocol") == "live_state_read.v1"
        and kv.get("bot") == args.bot
        and not dup,
        "invalid state payload",
    ):
        evidence["verdict"] = "ATTENTION"
        return evidence, None

    # NinjaTrader process check
    nt_running = kv.get("nt.running") == "True"
    nt_procs = kv.get("nt.processCount", "")
    evidence["ntRunning"] = nt_running
    need(nt_running, "NinjaTrader not running")
    if nt_running:
        need(nt_procs == "1", "multiple NinjaTrader processes")

    # Clock & timezone checks
    tz_id = kv.get("clock.tzId", "")
    need(tz_id in ("Central Standard Time", "America/Chicago"), "invalid timezone")
    now1 = parse_utc(kv.get("nowUtc", ""))
    now2 = parse_utc(kv.get("nowUtc2", ""))
    need(now1 is not None and now2 is not None, "clock skew")
    if now1 is not None and now2 is not None:
        need((now2 - now1).total_seconds() >= 7.0 and (now2 - now1).total_seconds() <= 120.0, "sample interval")
        need(abs((now1 - local_now_utc).total_seconds()) <= 60.0, "clock skew")
        vps_day = trading_day_ct(now2.astimezone(CT).replace(tzinfo=None))
    else:
        vps_day = local_trading_day

    # Hashes
    for hkey in ("rec.sha256", "log.sha256", "log.all_lines_sha256"):
        hval = kv.get(hkey, "")
        if re.fullmatch(SHA256_RE, hval):
            evidence["hashes"][hkey] = hval
    for hkey in ("source.sha256", "dll.sha256"):
        hval = kv.get(hkey, "")
        if hval:
            evidence["hashes"][hkey] = hval

    if args.expected_source_sha256:
        need(kv.get("source.sha256", "").lower() == args.expected_source_sha256.lower(), "hash mismatch")
    if args.expected_dll_sha256:
        need(kv.get("dll.sha256", "").lower() == args.expected_dll_sha256.lower(), "hash mismatch")

    # State inventory
    need(kv.get("stems.count") == "1" and kv.get("records") == "1", "ambiguous or forbidden stem")
    for ext in ("txt", "txt.heartbeat", "log", "lock"):
        need(kv.get("files." + ext) == "1" and kv.get("stem." + ext) == "True", "state inventory")
    need(kv.get("files.manual") == "0" and kv.get("stem.manual") == "False", "manual switch present")
    gate_ok = (kv.get("files.manual.gate") == "1" and kv.get("stem.manual.gate") == "True") or (
        kv.get("files.manual.gate") == "0" and kv.get("stem.manual.gate") == "False"
    )
    need(
        gate_ok
        and kv.get("files.v8") == "0"
        and kv.get("files.tmp") == "0"
        and kv.get("files.other") == "0",
        "state inventory",
    )
    need(kv.get("rec.changed") == "False", "record changed")

    # Box-side raw identity
    need(
        kv.get("recmeta.accountLines") == "1"
        and kv.get("recmeta.accountMatchesStem") == "True"
        and kv.get("recmeta.lines") == "17"
        and kv.get("recmeta.badLines") == "0",
        "identity mismatch",
    )
    for idk in ("id.startup", "id.watchdog", "id.manual"):
        fr = parse_frac(kv.get(idk))
        need(fr is not None and fr[0] == fr[1], "identity mismatch")
        if idk == "id.manual" and fr is not None:
            need(fr[1] == 0, "manual or drill")
    need(kv.get("id.drill") == "0", "manual or drill")

    # Load previous private run state if --run-dir provided
    prev_state = None
    prev_logs = []
    if args.run_dir:
        run_dir = Path(args.run_dir)
        state_file = run_dir / "state.json"
        masked_log_file = run_dir / "masked_log.txt"
        if state_file.is_file():
            try:
                prev_state = json.loads(state_file.read_text(encoding="utf-8"))
                if masked_log_file.is_file():
                    raw_prev = masked_log_file.read_text(encoding="utf-8")
                    prev_logs = raw_prev.splitlines() if raw_prev else []
            except Exception:
                add("log history changed")
                prev_state = None

    # Record checks
    rec = {k[4:]: v for k, v in kv.items() if k.startswith("rec.") and k not in ("rec.sha256", "rec.changed")}
    rec_keys_ok = sorted(rec.keys()) == sorted(KEYS17)
    need(rec_keys_ok, "record inconsistent")
    rec_status = rec.get("status", "")
    evidence["status"] = rec_status if rec_status else "trading"

    start_val = finite_float(rec.get("start"))
    floor_val = finite_float(rec.get("floor"))
    conf_profit = finite_float(rec.get("confirmedProfit"))
    model_profit = finite_float(rec.get("modelProfit"))
    day_pnl = finite_float(rec.get("dayPnl"))

    if rec_keys_ok:
        need(rec.get("format") == "9" and rec.get("account") == "LIVE", "record inconsistent")
        if args.bot == "FastEval50K":
            need(rec.get("mode") == "evaluation" and rec.get("FundedVersion") == "10", "evaluation or funded mode mismatch")
            valid_statuses = ("", "PASSED", "FAILED", "REPLACE", "RECOVERY")
            terminal_statuses = ("PASSED", "FAILED", "REPLACE")
        else:
            need(rec.get("mode") == "funded" and rec.get("FundedVersion") == "11", "evaluation or funded mode mismatch")
            valid_statuses = ("", "FAILED", "STUCK", "RECOVERY")
            terminal_statuses = ("FAILED", "STUCK")

        need(
            start_val is not None
            and start_val > 0
            and floor_val is not None
            and conf_profit is not None
            and model_profit is not None
            and day_pnl is not None,
            "record inconsistent",
        )
        if args.expected_start_balance is not None and start_val is not None:
            need(same(start_val, args.expected_start_balance), "record inconsistent")
        if floor_val is not None:
            need(-TRAILING - 1e-6 <= floor_val <= FLOOR_LOCK + 1e-6, "record inconsistent")

        # Dates check
        for dk in ("lastEod", "confirmedDate", "modelDate", "dayPnlDate"):
            need(rec.get(dk) == vps_day, "record inconsistent")

        # Recovery / pending fields
        if (
            rec.get("recoveryRequired") != "0"
            or rec.get("pendingSignal") != ""
            or rec.get("pendingDate") != ""
            or rec_status == "RECOVERY"
        ):
            add("recovery required")

        # Terminal status check ("no terminal status unless expected")
        if rec_status not in valid_statuses:
            add("unexpected status")
        elif rec_status in terminal_statuses:
            if args.expected_status != rec_status:
                add(f"status {rec_status}")
        elif args.expected_status and rec_status != args.expected_status:
            add("unexpected status")

    # Heartbeat checks
    hb_missing = kv.get("hb1.missing") == "True" or kv.get("hb2.missing") == "True"
    need(not hb_missing, "heartbeat missing")
    rid = ""
    audits = []
    if not hb_missing:
        h1 = {k: kv.get("hb1." + k) for k in HB_ALL}
        h2 = {k: kv.get("hb2." + k) for k in HB_ALL}
        hb_complete = all(v not in (None, "") for v in list(h1.values()) + list(h2.values()))
        need(hb_complete, "heartbeat missing")
        if hb_complete:
            evidence["flags"] = [
                {k: (h[k] == "True" if h[k] in ("True", "False") else None) for k in HB_FLAGS}
                for h in (h1, h2)
            ]
            rid = h1["run"]
            need(bool(re.fullmatch(RUNID, rid)) and rid == h2["run"], "run changed")
            if prev_state and prev_state.get("run_sha256"):
                need(sha256_text(rid) == prev_state["run_sha256"], "run changed")

            for idx, (sample_utc, h) in enumerate(((now1, h1), (now2, h2)), 1):
                d_dt = parse_strict_hb_utc(h["dispatchUtc"])
                c_dt = parse_strict_hb_utc(h["lastCompletedAuditUtc"])
                if sample_utc is None or d_dt is None or c_dt is None:
                    add("stale heartbeat")
                else:
                    age = (sample_utc - c_dt).total_seconds()
                    evidence["hbAgeSeconds"].append(round(age, 2))
                    need(
                        sample_utc - timedelta(seconds=args.max_hb_age) <= d_dt <= c_dt <= sample_utc + TOL,
                        "stale heartbeat",
                    )
                    audits.append((d_dt, c_dt))

                # Flag checks
                need(h["completed"] == "True" and h["stateOk"] == "True" and h["validated"] == "True", "heartbeat flags")
                if h["manualHold"] == "True":
                    add("manual HOLD")
                if h["held"] == "True" and not args.expected_hold:
                    add("HOLD")
                if h["recoveryRequired"] == "True":
                    add("recovery required")

            if len(audits) == 2:
                need(audits[0][1] < audits[1][0], "heartbeat stalled")
                if prev_state and prev_state.get("last_audit_utc"):
                    prev_audit = parse_utc(prev_state["last_audit_utc"])
                    if prev_audit is not None:
                        need(audits[0][0] > prev_audit, "audit replay")

    # Reconstruct full masked log (verifying append-only prefix hash on incremental reads)
    log_missing = kv.get("log.missing") == "True"
    need(not log_missing, "log missing")
    full_logs = []
    prev_lines_count = 0
    if not log_missing:
        need(kv.get("log.terminated") == "True", "log truncated")
        need(kv.get("log.since_beyond_eof") == "False", "log history changed")
        need(kv.get("log.outputCapped") == "False", "log output capped")
        sent_str = kv.get("log.sent", "")
        count_str = kv.get("log.count", "")
        since_str = kv.get("log.since", "0")
        if not (sent_str.isdigit() and count_str.isdigit() and since_str.isdigit()):
            add("invalid state payload")
        else:
            sent_n = int(sent_str)
            total_n = int(count_str)
            since_n = int(since_str)
            need(sent_n == len(received_logs), "log truncated")
            if since_n == 0:
                full_logs = list(received_logs)
                need(len(full_logs) == total_n, "log truncated")
                if prev_state and prev_state.get("log_lines", 0) > 0:
                    prev_lines_count = int(prev_state["log_lines"])
            else:
                if prev_state and len(prev_logs) == since_n == int(prev_state.get("log_lines", -1)):
                    need(
                        kv.get("log.prefix_sha256") == prev_state.get("log_all_lines_sha256"),
                        "log history changed",
                    )
                    full_logs = prev_logs + received_logs
                    prev_lines_count = since_n
                    need(len(full_logs) == total_n, "log history changed")
                else:
                    add("log history changed")
                    full_logs = list(received_logs)

    evidence["counts"]["logLines"] = len(full_logs)

    # Full log grammar and run interval analysis
    start_idx = None
    watchdog_idx = None
    lo = 0
    current = None
    watch = False
    starts = set()

    for idx, line in enumerate(full_logs):
        if malformed(line):
            add("log grammar")
            continue
        su = g_su(line)
        ws = g_ws(line)
        st = g_st(line)
        if su:
            key = su.group(2)
            need(current is None and key not in starts, "log grammar")
            starts.add(key)
            current = key
            watch = False
            if key == rid:
                start_idx = idx
        elif ws:
            need(current == ws.group(1) and not watch, "log grammar")
            watch = True
            if ws.group(1) == rid:
                watchdog_idx = idx
        elif st:
            need(current == st.group(5) and current != rid and watch, "run absent or stopped")
            current = None
            watch = False
            lo = idx + 1

    if not need(
        bool(rid)
        and current == rid
        and watch
        and rid in starts
        and start_idx is not None
        and watchdog_idx is not None
        and start_idx < watchdog_idx,
        "run absent or stopped",
    ):
        evidence["verdict"] = "ATTENTION"
        return evidence, None

    pre = [l[24:] for l in full_logs[lo:start_idx]]
    segment = full_logs[start_idx:]

    # Build line, settings lines, startup line, live on line
    build_pat = (
        r"^"
        + re.escape(args.bot)
        + r" (v\d+), module ("
        + GUID_RE
        + r"), Calculate=OnBarClose$"
    )
    build_m = re.fullmatch(build_pat, pre[-1]) if pre else None
    need(len(pre) >= 3 and build_m is not None, "build or settings mismatch")
    if build_m:
        if args.expected_build:
            need(build_m.group(1) == args.expected_build, "build or settings mismatch")
        if args.expected_mvid:
            need(build_m.group(2).lower() == args.expected_mvid.lower(), "build or settings mismatch")

    s1_lines = [p for p in pre if p.startswith("session close enabled=")]
    s2_lines = [p for p in pre if p.startswith("trading hours ")]
    verified_fee = None
    need(len(s1_lines) == 1 and len(s2_lines) == 1, "build or settings mismatch")
    if len(s1_lines) == 1:
        m_s1 = re.fullmatch(
            r"session close enabled=True, seconds=(\d+), tick=0\.25, point value=2, fees per micro=(.+)",
            s1_lines[0],
        )
        need(m_s1 is not None and 1 <= int(m_s1.group(1)) <= 59, "build or settings mismatch")
        if m_s1:
            fee_str = m_s1.group(2)
            if fee_str != "unknown, first fill requires reconciliation":
                verified_fee = finite_float(fee_str)
                need(verified_fee is not None and verified_fee >= 0, "build or settings mismatch")
                if args.expected_verified_fee is not None:
                    need(same(verified_fee, args.expected_verified_fee, 1e-9), "build or settings mismatch")
            elif args.expected_verified_fee is not None and args.expected_verified_fee >= 0:
                add("build or settings mismatch")
    if len(s2_lines) == 1:
        m_s2 = re.fullmatch(
            r"trading hours .+US Index Futures ETH.+, cash sessions (\d+), ranges (\d+), MaxMicros (\d+), quantity Strategy, brackets PerEntryExecution",
            s2_lines[0],
        )
        need(
            m_s2 is not None and int(m_s2.group(1)) >= 120 and int(m_s2.group(2)) >= 10,
            "build or settings mismatch",
        )
        if m_s2 and args.expected_max_micros is not None:
            need(int(m_s2.group(3)) == args.expected_max_micros, "build or settings mismatch")
    need(
        not any(p.startswith("warning: ") for p in pre),
        "build or settings mismatch",
    )

    # Startup and live-on checks
    need(
        re.fullmatch(
            r"startup LIVE MNQ (?:\d\d-\d\d|(?:MAR|JUN|SEP|DEC)\d\d), run="
            + re.escape(rid)
            + r", stateOk=True, orders and prices connected=True, flat=True, recovery required=False ",
            segment[0][24:],
        )
        is not None,
        "build or settings mismatch",
    )

    live_lines = [l[24:] for l in full_logs[start_idx:watchdog_idx] if l[24:].startswith("live on ")]
    expected_mode_text = "evaluation" if args.bot == "FastEval50K" else "funded 11"
    live_m = (
        re.fullmatch(
            r"live on MNQ (?:\d\d-\d\d|(?:MAR|JUN|SEP|DEC)\d\d), start "
            + MONEY
            + r", yardstick ([0-9.]+), active contract True, mode "
            + re.escape(expected_mode_text)
            + r", status (trading|PASSED|FAILED|REPLACE|STUCK)",
            live_lines[0],
        )
        if len(live_lines) == 1
        else None
    )
    need(
        live_m is not None
        and finite_float(live_m.group(2)) is not None
        and float(live_m.group(2)) > 0
        and (start_val is None or same(live_m.group(1), start_val)),
        "build or settings mismatch",
    )

    # Chronology
    su_ts = line_ts(full_logs[start_idx])
    wd_ts = line_ts(full_logs[watchdog_idx])
    if audits:
        audit1_ct = audits[0][0].astimezone(CT).replace(tzinfo=None)
        need(su_ts <= wd_ts <= audit1_ct + TOL, "clock skew")
    if now2 is not None:
        now2_ct = now2.astimezone(CT).replace(tzinfo=None)
        need(all(line_ts(l) <= now2_ct + TOL for l in segment), "clock skew")

    # HOLDs, safety faults, manual/drill, FPX exhausted, connection problems
    hold_lines = [l[24:] for l in segment if low(l).startswith("hold:")]
    fault_lines = [l[24:] for l in segment if low(l).startswith("additionalsafetyfault:")]
    evidence["counts"]["holds"] = len(hold_lines)
    evidence["counts"]["faults"] = len(fault_lines)
    evidence["counts"]["connections"] = sum(1 for l in segment if c_cn(l))

    if args.expected_hold:
        if len(hold_lines) == 1 and args.expected_hold.lower() in hold_lines[0].lower():
            pass
        elif hold_lines:
            add("HOLD")
    else:
        need(not hold_lines, "HOLD")

    need(not fault_lines, "safety fault")
    need(not any(c_mn(l) or c_dr(l) for l in full_logs[lo:]), "manual or drill")
    need(not any("fpx exhausted" in l[24:].lower() for l in segment), "FPX exhausted")

    cprobs = conn_problems(
        segment,
        watchdog_ts=wd_ts,
        startup_window_sec=60,
        prev_lines_count=prev_lines_count,
        base_offset=start_idx,
    )
    need(not cprobs, "connection problem")

    # Ledger, exposure, working orders, cash/model consistency across the current run
    cost_per_micro = args.expected_cost_per_micro
    posts = {}
    for line in segment:
        txt = line[24:]
        if txt.startswith("USD CashValue "):
            m = POSTING_RE.fullmatch(txt)
            if not m:
                add("unexplained cash change")
            else:
                seq_i = int(m.group(1))
                val_f = finite_float(m.group(2))
                utc_dt = parse_utc(m.group(3))
                need(
                    seq_i == len(posts) + 1
                    and val_f is not None
                    and utc_dt is not None
                    and (now2 is None or utc_dt <= now2 + TOL),
                    "unexplained cash change",
                )
                if val_f is not None:
                    posts[seq_i] = val_f

    # Track order states, executions, exposure, reservations, and accounting
    order_states = {}  # key -> latest state
    blank_oid_keys = {}  # (name, link, action) -> key
    seen_execs = {}  # eid -> (signed_qty, qty, price, fee, is_entry)
    net_signed_qty = 0
    latest_exposure = None
    open_obstacle_pos = False
    open_obstacle_ord = False

    sessions = []
    cur_day = None
    balance = None
    model = None
    floor = None
    daily = 0.0
    cursor = 0
    active_trade = None  # dict when between recovery marker and retired
    close_pending = False
    expect_reminder = None
    last_session_avail = None
    trades_count = 0

    for line in segment:
        txt = line[24:]

        if txt.startswith("funded: "):
            m = FUNDED_REMINDER_RE.fullmatch(txt)
            need(
                args.bot == "FastFunded50K"
                and active_trade is None
                and last_session_avail is not None
                and m is not None
                and same(m.group(1), last_session_avail)
                and last_session_avail >= PAYOUT_MIN - 0.005001,
                "payout reminder mismatch",
            )
            if m:
                evidence["counts"]["payoutReminders"] += 1
            expect_reminder = None
            last_session_avail = None
            continue

        if expect_reminder is not None:
            add("payout reminder mismatch")
            expect_reminder = None
        last_session_avail = None

        if txt.startswith("cash changed outside a trade"):
            add("unexplained cash change")

        if txt.startswith(("PASSED:", "FAILED:", "REPLACE:", "STUCK:")):
            st_tok = txt.split(":", 1)[0]
            if args.expected_status != st_tok:
                add(f"status {st_tok}")

        if txt.startswith("signed strategy "):
            latest_exposure = line
            if not re.fullmatch(EXPO_FLAT, line) and active_trade is None:
                add("open position")
            if re.fullmatch(EXPO_FLAT, line):
                open_obstacle_pos = False

        if txt.startswith("account obstacle: position "):
            open_obstacle_pos = True
        elif txt.startswith("account obstacle: unresolved order "):
            open_obstacle_ord = True

        if txt.startswith("order "):
            m = ORDER_RE.fullmatch(txt)
            if not m:
                add("log grammar")
            else:
                oid, oname, olink, oact, ostate, _oqty, _ofill, _ostop, _olim, oerr, _oco, _ots = m.groups()
                if ostate == "Rejected" or oerr != "NoError":
                    add("order rejected")
                sig_key = (oname, olink, oact)
                if oid:
                    if sig_key in blank_oid_keys and blank_oid_keys[sig_key] in order_states:
                        del order_states[blank_oid_keys.pop(sig_key)]
                    order_states[("id", oid)] = ostate
                else:
                    bk = ("blank", oname, olink, oact)
                    blank_oid_keys[sig_key] = bk
                    order_states[bk] = ostate

        if txt.startswith("execution "):
            m = EXEC_RE.fullmatch(txt)
            if not m:
                add("log grammar")
            else:
                eid, _oid, ename, eact, eqty_s, eprice_s, esig, _ets, efee_s = m.groups()
                eqty = int(eqty_s)
                eprice = finite_float(eprice_s)
                efee = finite_float(efee_s)
                if eprice is None or efee is None or eqty <= 0:
                    add("record inconsistent")
                elif eid not in seen_execs:
                    sgn = eqty if eact in ("Buy", "BuyToCover") else -eqty
                    net_signed_qty += sgn
                    is_entry = esig == ""
                    seen_execs[eid] = (sgn, eqty, eprice, efee, is_entry, ename)
                    if active_trade is not None:
                        active_trade["execs"].append((eid, sgn, eqty, eprice, efee, is_entry))
                else:
                    prev_e = seen_execs[eid]
                    sgn = eqty if eact in ("Buy", "BuyToCover") else -eqty
                    need(
                        prev_e[0] == sgn
                        and prev_e[1] == eqty
                        and same(prev_e[2], eprice, 1e-7)
                        and same(prev_e[3], efee, 1e-7),
                        "record inconsistent",
                    )

        if txt.startswith("prior confirmed close"):
            m = PRIOR_CLOSE_RE.fullmatch(txt)
            if not m or active_trade is not None or close_pending:
                add("record inconsistent")
            else:
                close_pending = True
                pday, pprof = m.groups()
                if sessions and balance is not None and start_val is not None:
                    need(pday == sessions[-1] and same(pprof, balance - start_val), "record inconsistent")

        elif txt.startswith("session "):
            m = SESSION_RE.fullmatch(txt)
            if not m or active_trade is not None:
                add("record inconsistent")
                continue
            sday, scash_s, smod_s, sfl_s, srm_s, sdp_s, sstat = m.groups()
            scash = float(scash_s)
            smod = float(smod_s)
            sfl = float(sfl_s)
            srm = float(srm_s)
            sdp = float(sdp_s)
            need(trading_day_ct(line_ts(line)) == sday, "record inconsistent")
            if start_val is not None:
                need(same(srm, min(smod, scash - start_val) - sfl), "model inconsistent")
            if not sessions:
                balance = scash
                model = smod
                floor = sfl
                daily = sdp
                cur_day = sday
                sessions.append(sday)
                close_pending = False
            elif sday != sessions[-1]:
                need(close_pending, "record inconsistent")
                close_pending = False
                if start_val is not None and balance is not None and floor is not None:
                    floor = max(floor, min(balance - start_val - TRAILING, FLOOR_LOCK))
                    model = balance - start_val
                    daily = 0.0
                    need(
                        same(scash, balance)
                        and same(smod, model)
                        and same(sfl, floor)
                        and same(sdp, daily),
                        "model inconsistent",
                    )
                cur_day = sday
                sessions.append(sday)
            else:
                need(not close_pending, "record inconsistent")
                if balance is not None and model is not None and floor is not None:
                    need(
                        same(scash, balance)
                        and same(smod, model)
                        and same(sfl, floor)
                        and same(sdp, daily),
                        "model inconsistent",
                    )
            if sstat != "trading" and args.expected_status != sstat:
                add(f"status {sstat}")
            if args.bot == "FastFunded50K" and start_val is not None and balance is not None and model is not None:
                avail = min(model, balance - start_val) - PAYOUT_BASE
                last_session_avail = avail
                if sstat == "trading" and avail >= PAYOUT_MIN + 0.005:
                    expect_reminder = avail

        elif txt.startswith("recovery marker installed for "):
            m = MARKER_RE.fullmatch(txt)
            if not m or active_trade is not None or cur_day is None:
                add("open reservation")
            else:
                active_trade = {
                    "signal": m.group(1),
                    "slot": None,
                    "side": None,
                    "qty_req": None,
                    "execs": [],
                    "expected": None,
                    "confirmed": None,
                    "closed": None,
                    "observed": None,
                }

        elif active_trade is not None:
            if txt.startswith("submitting "):
                m = SUBMIT_RE.fullmatch(txt)
                if not m:
                    add("log grammar")
                else:
                    tslot, tsig, tside, tsize, _tst, _ttg, _tdl, tc0, tm0, tr0 = m.groups()
                    need(tsig == active_trade["signal"], "open reservation")
                    if args.bot == "FastFunded50K":
                        need(tslot != "night", "night slot entry")
                        need(daily < FUNDED_DAY_CAP, "funded daily cap")
                    active_trade["slot"] = tslot
                    active_trade["side"] = int(tside)
                    active_trade["qty_req"] = int(tsize)
                    if balance is not None and model is not None and floor is not None and start_val is not None:
                        need(
                            same(tc0, balance)
                            and same(tm0, model)
                            and same(tr0, min(model, balance - start_val) - floor),
                            "model inconsistent",
                        )
            elif txt.startswith("cash expected "):
                m = EXPECTED_RE.fullmatch(txt)
                if m:
                    active_trade["expected"] = m.groups()
                else:
                    add("model inconsistent")
            elif txt.startswith("cash confirmed "):
                m = CONFIRMED_RE.fullmatch(txt)
                if m:
                    active_trade["confirmed"] = m.groups()
                else:
                    add("model inconsistent")
            elif txt.startswith("closed "):
                m = CLOSE_RE.fullmatch(txt)
                if m:
                    active_trade["closed"] = m.groups()
                else:
                    add("model inconsistent")
            elif txt.startswith("cash observed "):
                m = OBSERVED_RE.fullmatch(txt)
                if m:
                    active_trade["observed"] = m.groups()
                else:
                    add("model inconsistent")
            elif txt.startswith("retired "):
                m = RETIRED_RE.fullmatch(txt)
                if not m or m.group(1) != active_trade["signal"]:
                    add("open reservation")
                else:
                    rstat = m.group(2)
                    if rstat != "trading" and args.expected_status != rstat:
                        add(f"status {rstat}")
                    # Validate trade arithmetic against running balance/model/daily
                    tr = active_trade
                    ent = [e for e in tr["execs"] if e[5]]
                    ext = [e for e in tr["execs"] if not e[5]]
                    eq = sum(e[2] for e in ent)
                    xq = sum(e[2] for e in ext)
                    need(eq == xq, "open position")
                    if tr["side"] is not None and balance is not None and model is not None and start_val is not None:
                        side = tr["side"]
                        paid = sum(e[2] * e[3] for e in ent)
                        recv = sum(e[2] * e[3] for e in ext)
                        gross = (recv - paid) * side * 2.0
                        modeled_net = gross - eq * cost_per_micro
                        rep_fees = sum(e[4] for e in tr["execs"])
                        new_model = model + modeled_net
                        new_daily = daily + modeled_net
                        if tr["expected"] is not None:
                            ecash, efrom, egross, emnet, efees, eseq = tr["expected"]
                            need(
                                same(efrom, balance)
                                and same(egross, gross)
                                and same(emnet, modeled_net)
                                and same(efees, rep_fees, 1e-6),
                                "model inconsistent",
                            )
                            if verified_fee is not None:
                                need(same(ecash, balance + gross - eq * verified_fee), "record inconsistent")
                            exp_cash_val = float(ecash)
                        else:
                            add("model inconsistent")
                            exp_cash_val = balance + gross - (eq * verified_fee if verified_fee is not None else rep_fees)

                        if tr["confirmed"] is not None:
                            ccash, crp, cmod, csz = tr["confirmed"]
                            need(
                                same(ccash, exp_cash_val)
                                and same(crp, exp_cash_val - start_val)
                                and same(cmod, new_model)
                                and same(csz, min(exp_cash_val - start_val, new_model)),
                                "model inconsistent",
                            )
                            balance = float(ccash)
                        else:
                            add("model inconsistent")
                            balance = exp_cash_val

                        if eq > 0:
                            if tr["closed"] is not None:
                                cdir, cunits, cep, cxp, _ccloser, cmod2, cdaypnl, cdate = tr["closed"]
                                need(
                                    cdir == ("long" if side == 1 else "short")
                                    and int(cunits) == eq
                                    and same(cep, paid / eq, 1e-6)
                                    and same(cxp, recv / eq, 1e-6)
                                    and same(cmod2, new_model)
                                    and same(cdaypnl, new_daily)
                                    and cdate == cur_day,
                                    "model inconsistent",
                                )
                            else:
                                add("model inconsistent")
                            if tr["observed"] is not None:
                                ocached, oupd, oseq_s, opre_s = tr["observed"]
                                oseq, opre = int(oseq_s), int(opre_s)
                                need(
                                    same(ocached, balance)
                                    and same(oupd, balance)
                                    and cursor <= opre < oseq,
                                    "record inconsistent",
                                )
                                if posts:
                                    need(oseq in posts and same(posts[oseq], balance), "record inconsistent")
                                cursor = oseq
                        model = new_model
                        daily = new_daily
                        trades_count += 1
                    open_obstacle_pos = False
                    open_obstacle_ord = False
                    active_trade = None

    if expect_reminder is not None:
        add("payout reminder mismatch")
    need(not close_pending, "record inconsistent")

    # Post-slot / flat / working-order checks
    working_orders = [k for k, st in order_states.items() if st not in TERMINAL_ORDER_STATES]
    evidence["counts"]["trades"] = trades_count
    evidence["counts"]["workingOrders"] = len(working_orders)
    evidence["counts"]["netSignedQty"] = net_signed_qty

    if active_trade is not None:
        add("open reservation")
    if working_orders or open_obstacle_ord:
        add("working order")
    if net_signed_qty != 0 or open_obstacle_pos:
        add("open position")
    if latest_exposure is not None and not re.fullmatch(EXPO_FLAT, latest_exposure):
        add("open position")

    # Final reconciliation of running ledger vs durable format-9 record
    record_ok = False
    model_ok = False
    if (
        sessions
        and cur_day == vps_day
        and balance is not None
        and model is not None
        and floor is not None
        and start_val is not None
        and conf_profit is not None
        and model_profit is not None
        and day_pnl is not None
        and floor_val is not None
    ):
        record_ok = same(conf_profit, balance - start_val) and same(floor_val, floor)
        model_ok = same(model_profit, model) and same(day_pnl, daily)
        need(record_ok, "record inconsistent")
        need(model_ok, "model inconsistent")
        if posts:
            need(
                all(same(posts[n], balance) for n in range(cursor + 1, len(posts) + 1)),
                "unexplained cash change",
            )
        if rec_status == "":
            need(conf_profit > floor_val, "floor breached")
            if args.bot == "FastEval50K":
                need(conf_profit < FIRM_PASS_PROFIT + 0.005, "record inconsistent")
            else:
                need(conf_profit - floor_val >= STUCK_ROOM - 0.005, "funded room")
    else:
        add("record inconsistent")

    if prev_state:
        if prev_state.get("start_balance") is not None and start_val is not None:
            need(same(start_val, prev_state["start_balance"]), "record inconsistent")
        if prev_state.get("last_floor") is not None and floor_val is not None:
            need(floor_val >= float(prev_state["last_floor"]) - 1e-6, "record inconsistent")

    evidence["recordConsistent"] = record_ok and "record inconsistent" not in issues
    evidence["modelConsistent"] = model_ok and "model inconsistent" not in issues
    evidence["verdict"] = "OK" if not issues else "ATTENTION"

    next_state = None
    if not issues:
        next_state = {
            "bot": args.bot,
            "run_sha256": sha256_text(rid),
            "start_balance": start_val,
            "last_floor": floor_val,
            "last_audit_utc": audits[-1][1].isoformat() if audits else "",
            "log_lines": len(full_logs),
            "log_all_lines_sha256": kv.get("log.all_lines_sha256", ""),
            "updated_utc": local_now_utc.isoformat(),
            "full_logs": full_logs,
        }
    return evidence, next_state


def format_output(bot: str, slot: str, issues, reminder: str):
    if not issues:
        status_line = f"LIVE OK {bot} {slot}"
    else:
        safe_reasons = [r for r in issues if r in ALLOWED_REASONS]
        if not safe_reasons:
            safe_reasons = ["invalid state payload"]
        status_line = f"LIVE ATTENTION {bot} {slot}: " + ", ".join(safe_reasons)

    # Final defense-in-depth grammar check before printing anything
    if not re.fullmatch(
        r"LIVE (?:OK|ATTENTION) (?:FastEval50K|FastFunded50K) (?:morning|night|open|midday|close)(?:: [A-Za-z0-9 ,/_-]+)?",
        status_line,
    ):
        status_line = f"LIVE ATTENTION {bot} {slot}: invalid state payload"

    if reminder:
        if not re.fullmatch(
            r"LIVE REMINDER: \d{4}-\d\d-\d\d shortened, switch the row off before 17:00 CT",
            reminder,
        ):
            reminder = ""
    return status_line, reminder


def main(argv=None) -> int:
    os.umask(0o077)
    ap = argparse.ArgumentParser(description="Evaluate masked live VPS state read.")
    ap.add_argument("--bot", required=True, choices=VALID_BOTS)
    ap.add_argument("--slot", required=True, choices=VALID_SLOTS)
    ap.add_argument("--run-dir", default="")
    ap.add_argument("--evidence-dir", default="")
    ap.add_argument("--shortened-file", default="")
    ap.add_argument("--ssh-rc", type=int, default=0)
    ap.add_argument("--now-utc", default="")
    ap.add_argument("--max-hb-age", type=float, default=30.0)
    ap.add_argument("--expected-start-balance", type=float, default=None)
    ap.add_argument("--expected-verified-fee", type=float, default=None)
    ap.add_argument("--expected-cost-per-micro", type=float, default=2.0)
    ap.add_argument("--expected-max-micros", type=int, default=None)
    ap.add_argument("--expected-build", default="")
    ap.add_argument("--expected-mvid", default="")
    ap.add_argument("--expected-source-sha256", default="")
    ap.add_argument("--expected-dll-sha256", default="")
    ap.add_argument("--expected-status", default="")
    ap.add_argument("--expected-hold", default="")
    args = ap.parse_args(argv)

    raw_text = sys.stdin.read()
    evidence, next_state = evaluate(args, raw_text)
    status_line, reminder = format_output(args.bot, args.slot, evidence["issues"], evidence["reminder"])

    if args.evidence_dir:
        ev_dir = Path(args.evidence_dir)
        ev_dir.mkdir(parents=True, exist_ok=True)
        os.chmod(ev_dir, 0o700)
        atomic_write(ev_dir / "evidence.json", json.dumps(evidence, indent=2, sort_keys=True) + "\n")
        summary_text = status_line + ("\n" + reminder if reminder else "") + "\n"
        atomic_write(ev_dir / "summary.txt", summary_text)

    if args.run_dir and next_state is not None:
        run_dir = Path(args.run_dir)
        run_dir.mkdir(parents=True, exist_ok=True)
        os.chmod(run_dir, 0o700)
        full_logs = next_state.pop("full_logs")
        atomic_write(run_dir / "masked_log.txt", "\n".join(full_logs) + ("\n" if full_logs else ""))
        atomic_write(run_dir / "state.json", json.dumps(next_state, indent=2, sort_keys=True) + "\n")

    print(status_line)
    if reminder:
        print(reminder)
    return 0 if evidence["verdict"] == "OK" else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception:
        b = "FastEval50K"
        s = "morning"
        for i, tok in enumerate(sys.argv[1:-1], 1):
            if tok == "--bot" and sys.argv[i + 1] in VALID_BOTS:
                b = sys.argv[i + 1]
            elif tok == "--slot" and sys.argv[i + 1] in VALID_SLOTS:
                s = sys.argv[i + 1]
        print(f"LIVE ATTENTION {b} {s}: invalid state payload")
        sys.exit(2)
