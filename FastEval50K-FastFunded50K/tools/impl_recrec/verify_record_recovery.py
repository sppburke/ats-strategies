#!/usr/bin/env python3
"""Offline verification tool for FastEval50K post-calibration stopped record recovery (DEMO).

Read-only offline checks only: touches no machine, no network, no NinjaTrader files.
Never echoes unmasked DEMO<digits> identifiers or raw NinjaTrader log lines.

Subcommands:
  plan         Recompute and cross-check the exact 17-key replacement record from B7/B8 evidence,
               and preview Sunday's BeginDay rollover (e.g., 2026-12-18 -> 2026-12-21).
  verify       Verify a fresh masked state_read.ps1 output taken after replacement against the
               reconciled evidence (and optionally fresh tabs_full.py and fp_5_remove_old_check.py).
  verify-file  Verify a candidate format-9 replacement text file directly (for synthetic tests or
               offline syntax/value validation of a local file).

Exit codes:
  0  PASS (all checks passed)
  1  FAIL (one or more checks failed)
  2  USAGE / INPUT ERROR
"""

from __future__ import annotations

import argparse
import ast
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import re
import sys
from zoneinfo import ZoneInfo

CT_TZ = ZoneInfo("America/Chicago")
INSPECTION_OK_LINE = "INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off"

KEYS17 = (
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
)
KEYS16 = tuple(k for k in KEYS17 if k != "account")
FLAGS = ("completed", "held", "manualHold", "stateOk", "validated", "recoveryRequired")
HB_KEYS = ("dispatchUtc", "lastCompletedAuditUtc", "run") + FLAGS
BASE_CASH = Decimal("50565.08")
R3_SETTLED = Decimal("50542.70")
R3_COMPONENTS = tuple(map(Decimal, ("0.35", "0.19", "0.01", "0.39")))
BASE_FLOOR = Decimal("-2000")
BASE_INSTRUMENT = 699839150768377
BASE_EXEC = frozenset({
    "747786120007_1",
    "747786120007_2",
    "747786120007_3",
    "747786120048_1",
    "747786120048_2",
})
BASE_ORDERS = frozenset({
    "747786120007",
    "747786120030",
    "747786120033",
    "747786120036",
    "747786120039",
    "747786120042",
    "747786120045",
    "747786120048",
    "747786120089",
})
CAL_COST_PER_MICRO = Decimal("2")
MNQ_POINT_VALUE = Decimal("2")
TRAILING_DRAWDOWN = Decimal("2000")
FLOOR_LOCK = Decimal("100")
FIRM_PASS_PROFIT = Decimal("3000")
ABANDON_BELOW_ROOM = Decimal("1000")
DEAD_ROOM = Decimal("60")
TERMINAL = frozenset({"Cancelled", "Filled", "Rejected"})
CONTRACTS = frozenset({"MNQ MAR27", "MNQ 03-27"})

HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
RUNID_RE = re.compile(r"^[0-9a-f]{32}$")
SIG_CAL_RE = re.compile(r"^FPL\d+_[0-9a-f]{32}$")
SIG_ANY_RE = re.compile(r"^FP[LS]\d+_[0-9a-f]{32}$")
DAY_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
CS_NUM_RE = re.compile(r"^-?(?:\d+(?:\.\d+)?|\.\d+)(?:[Ee][+-]?\d+)?$")
CAL_RECON_NAME_RE = re.compile(r"^\d{4}_reconcile_CAL_\d{6}_\d+\.txt$")
DEMO_MASK_RE = re.compile(r"DEMO\d+")

TS = r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d{3} "
STOP_RE = re.compile(
    TS + r"watchdog stopped, recovery required=(True|False) ((?:FP[LS]\d+_[0-9a-f]{32})?), "
    r"stateOk=(True|False), validated=(True|False), run=([0-9a-f]{32})$"
)
SU_RE = re.compile(
    TS + r"startup DEMO MNQ (03-27|MAR27), run=([0-9a-f]{32}), stateOk=(True|False), "
    r"orders and prices connected=(True|False), flat=(True|False), "
    r"recovery required=(?:True (FP[LS]\d+_[0-9a-f]{32}) \d{4}-\d\d-\d\d|False (?:FP[LS]\d+_[0-9a-f]{32})?)$"
)
WS_RE = re.compile(TS + r"watchdog started, heartbeat (?=[^,\s])(?:(?!run=)[^,])+\.txt\.heartbeat, run=([0-9a-f]{32})$")
MN_RE = re.compile(
    TS + r"MANUAL (ON|OFF) UTC (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{7}Z) "
    r"(?=[^,\s])(?:(?!run=)[^,])+\.manual, run=([0-9a-f]{32}), HOLD, "
    r"no authored orders until reconciliation and restart$"
)
CLOSED_RE = re.compile(
    TS + r"closed long 1 micros, ([0-9.]+) -> ([0-9.]+) \((.+?)\), "
    r"model (-?[0-9.]+), daily (-?[0-9.]+) on (\d{4}-\d\d-\d\d)$"
)
CASH_EXP_RE = re.compile(
    TS + r"cash expected (\S+) from (-?[0-9.]+), gross (-?[0-9.]+), "
    r"modeled net (-?[0-9.]+), execution fees (\S+), execution sequence (\d+)$"
)
SUB_DRILL_RE = re.compile(
    TS + r"submitting drill entry (FPL\d+_[0-9a-f]{32}) side 1 qty 1 "
)
EXEC_LOG_RE = re.compile(
    TS + r"execution (\S+) order (\S+) (.+) (Buy|Sell|SellShort|BuyToCover) qty (\d+) "
    r"price (\S+) signal (\S*) at (\S+) commission (\S+)$"
)
CASH_EVENT_PREFIX_RE = re.compile(TS + r"USD CashValue\b")
CASH_EVENT_RE = re.compile(
    TS + r"USD CashValue #(\d+) (\S+) UTC (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,7})?Z)$"
)
B8_OK_RE = re.compile(
    r"^RESULT: FEE MODEL VERIFIED: VerifiedRoundTurn=(\S+) CashOnlyEntryPerMicro=(\S+) CostPerMicro=(\S+)$"
)
B8_BAD_RE = re.compile(r"^RESULT: NOT VERIFIED:")


def mask_text(text: str) -> str:
    return DEMO_MASK_RE.sub("DEMO", str(text))


def dec(value: object) -> Decimal | None:
    if value is None or isinstance(value, bool):
        return None
    s = str(value).strip().replace("$", "").replace(",", "")
    if not s:
        return None
    try:
        d = Decimal(s)
    except InvalidOperation:
        return None
    return d if d.is_finite() else None


def strict_state_dec(value: object) -> Decimal | None:
    """Parse a FastEval50K StateNumber: finite decimal, no leading '+', no whitespace, no '$'/','."""
    if not isinstance(value, str) or not CS_NUM_RE.fullmatch(value):
        return None
    try:
        d = Decimal(value)
    except InvalidOperation:
        return None
    return d if d.is_finite() else None


def fmt_dec(d: Decimal) -> str:
    """Format exact Decimal cleanly without trailing fractional zeros or '-0'."""
    if d == 0:
        return "0"
    s = format(d, "f")
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


def parse_utc(value: object) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        norm = re.sub(r"(\.\d{6})\d*", r"\1", value.replace("Z", "+00:00"))
        dt = datetime.fromisoformat(norm)
        if dt.tzinfo is None:
            return None
        return dt.astimezone(timezone.utc)
    except ValueError:
        return None


def parse_ct_log_ts(line: str) -> datetime | None:
    try:
        naive = datetime.strptime(line[:23], "%Y-%m-%d %H:%M:%S.%f")
    except ValueError:
        return None
    return naive.replace(tzinfo=CT_TZ).astimezone(timezone.utc)


def parse_tab_ct_to_utc(value: object) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        naive = datetime.strptime(value, "%m/%d/%Y %I:%M:%S %p")
    except ValueError:
        return None
    return naive.replace(tzinfo=CT_TZ).astimezone(timezone.utc)


def parse_iso_ct_or_utc(value: str) -> datetime | None:
    try:
        norm = re.sub(r"(\.\d{6})\d*", r"\1", value.replace("Z", "+00:00"))
        dt = datetime.fromisoformat(norm)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=CT_TZ)
    return dt.astimezone(timezone.utc)


def next_status(profit: Decimal, floor_rel: Decimal, new_day: bool) -> str:
    """Exact port of FastEval50K_v44.cs NextStatus(double profit, bool newDay) for Funded=false."""
    room = profit - floor_rel
    if profit >= FIRM_PASS_PROFIT - Decimal("0.000001"):
        return "PASSED"
    if profit <= floor_rel:
        return "FAILED"
    if not new_day:
        return ""
    if room < DEAD_ROOM:
        return "FAILED"
    if room < ABANDON_BELOW_ROOM:
        return "REPLACE"
    return ""


def begin_day_preview(
    confirmed_profit: Decimal,
    floor_rel: Decimal,
    last_eod: str,
    next_day: str,
) -> dict[str, str]:
    """Exact port of FastEval50K_v44.cs BeginDay(date, real) on rollover to next_day."""
    rolled_floor = max(floor_rel, min(confirmed_profit - TRAILING_DRAWDOWN, FLOOR_LOCK))
    rolled_room = confirmed_profit - rolled_floor
    rolled_status = next_status(confirmed_profit, rolled_floor, new_day=True)
    return {
        "from_day": last_eod,
        "to_day": next_day,
        "floor": fmt_dec(rolled_floor),
        "confirmedProfit": fmt_dec(confirmed_profit),
        "modelProfit": fmt_dec(confirmed_profit),
        "dayPnl": "0",
        "room": fmt_dec(rolled_room),
        "status": rolled_status,
        "liveStatus": "trading" if rolled_status == "" else rolled_status,
    }


def read_regular_text(path: Path) -> str:
    if not path.is_file() or path.is_symlink():
        raise ValueError(f"missing or non-regular file: {path.name}")
    return path.read_text(encoding="utf-8-sig")


def only_glob(folder: Path, pattern: str) -> Path:
    matches = sorted(p for p in folder.glob(pattern) if p.is_file() and not p.is_symlink())
    if len(matches) != 1:
        raise ValueError(f"expected 1 file matching {pattern} in {folder.name}, found {len(matches)}")
    return matches[0]


def load_env(path: Path) -> dict[str, str]:
    env: dict[str, str] = {}
    for raw in read_regular_text(path).splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        k, sep, v = line.partition("=")
        if not sep:
            raise ValueError(f"malformed env line in {path.name}")
        k = k.strip()
        if k in env:
            raise ValueError(f"duplicate env key {k} in {path.name}")
        env[k] = v.strip().strip("'\"")
    return env


def parse_sr(path: Path) -> dict:
    """Parse state_read.ps1 output strictly without exposing raw logs on error."""
    raw = read_regular_text(path)
    kv: dict[str, str] = {}
    dup: list[str] = []
    logs: list[str] = []
    recbad = 0
    for line in raw.splitlines():
        if line.startswith("log: "):
            logs.append(line[5:])
            continue
        if line.startswith("rec.") and line.count("=") != 1:
            recbad += 1
            continue
        if "=" in line and not line.startswith(" "):
            k, v = line.split("=", 1)
            if k in kv:
                dup.append(k)
            kv[k] = v
    rec = {k[4:]: v for k, v in kv.items() if k.startswith("rec.")}
    h1 = {k: kv.get("hb1." + k) for k in HB_KEYS}
    h2 = {k: kv.get("hb2." + k) for k in HB_KEYS}
    return {
        "kv": kv,
        "dup": dup,
        "recbad": recbad,
        "rec": rec,
        "h1": h1,
        "h2": h2,
        "logs": logs,
    }


def check_all_runs_stopped(logs: list[str], hb_run: str | None) -> tuple[bool, list[str], int]:
    """Verify run pairing across the entire log (matching rehearsal_fe/runs_check.py)."""
    bad: list[str] = []
    events: list[tuple[int, str, str]] = []
    for i, line in enumerate(logs):
        if not re.match(TS + r"\S", line):
            bad.append(f"line {i + 1} missing timestamp")
            continue
        m = SU_RE.match(line)
        if m:
            events.append((i, "startup", m.group(2)))
            continue
        m = WS_RE.match(line)
        if m:
            events.append((i, "watchdog_start", m.group(1)))
            continue
        m = STOP_RE.match(line)
        if m:
            events.append((i, "stop", m.group(5)))
            continue
        m = MN_RE.match(line)
        if m:
            events.append((i, "manual", m.group(3)))
            continue
    open_run: str | None = None
    runs: list[str] = []
    stopped: set[str] = set()
    for _, kind, rid in events:
        if rid not in runs and kind != "stop":
            runs.append(rid)
        if kind == "manual":
            if open_run != rid:
                bad.append("manual line outside matching open run")
        elif kind == "stop":
            if open_run != rid:
                bad.append("stop line without matching open run")
            elif rid in stopped:
                bad.append("run stopped twice")
            else:
                stopped.add(rid)
            open_run = None
        else:
            if open_run is not None and open_run != rid:
                bad.append("prior run missing stop before next run")
            if rid in stopped:
                bad.append("run restarted after stop")
            open_run = rid
    if open_run is not None:
        bad.append("unclosed run at end of log")
    if not runs:
        bad.append("no runs identified in log")
    if runs and hb_run and hb_run != runs[-1]:
        bad.append("heartbeat run differs from last log run")
    return (not bad), bad, len(runs)


def parse_tf(path: Path) -> tuple[dict | None, str]:
    """Parse masked tabs_full.py output strictly (matching cal_eval.parse_tf(strict=True))."""
    try:
        text = read_regular_text(path)
    except Exception as exc:
        return None, str(exc)
    lines = text.splitlines()
    nonempty = [l for l in lines if l.strip()]
    if not nonempty or nonempty[-1] != "[exit 0]" or text.count("[exit ") != 1:
        return None, "tabs_full did not end with a single [exit 0]"
    if any(l.startswith("[job.sh] still running") for l in lines):
        return None, "tabs_full timed out"
    if sum(1 for l in lines if l == "RESULT: COMPLETE") != 1:
        return None, "missing single RESULT: COMPLETE"
    tabs: dict[str, dict] = {}
    cur: str | None = None
    for l in lines:
        m = re.match(r"^(Orders|Positions|Executions|Accounts): grid rows (\d+), other accounts (\d+), DEMO rows (\d+)$", l)
        if m:
            if m.group(1) in tabs or int(m.group(2)) != int(m.group(3)) + int(m.group(4)):
                return None, "duplicate tab or inconsistent grid count"
            cur = m.group(1)
            tabs[cur] = {"declared": int(m.group(4)), "rows": []}
            continue
        if l.startswith("    {") and cur:
            try:
                row = ast.literal_eval(l.strip())
            except Exception:
                return None, f"unparsable {cur} row"
            if not isinstance(row, dict) or not row or not all(isinstance(v, str) for v in row.values()):
                return None, f"invalid {cur} row"
            tabs[cur]["rows"].append(row)
            continue
        if l.lstrip().startswith(("Orders:", "Positions:", "Executions:", "Accounts:", "{")):
            return None, "malformed tab or unexpected row"
        if l.startswith("SUMMARY:"):
            cur = None
    for name in ("Orders", "Positions", "Executions", "Accounts"):
        if name not in tabs or len(tabs[name]["rows"]) != tabs[name]["declared"]:
            return None, f"tab {name} incomplete"
    sm = [l for l in lines if l.startswith("SUMMARY: ")]
    m = (
        re.match(
            r"^SUMMARY: DEMO orders (\d+), non-terminal (\d+) \| DEMO positions (\d+) \| "
            r"DEMO executions (\d+) \| cash (-?\d+\.\d\d)$",
            sm[0],
        )
        if len(sm) == 1
        else None
    )
    if not m:
        return None, "missing or malformed SUMMARY line"
    orders = tabs["Orders"]["rows"]
    execs = tabs["Executions"]["rows"]
    nonterm = [o for o in orders if o.get("State") not in TERMINAL]
    pos = [p for p in tabs["Positions"]["rows"] if p.get("Quantity") != "0"]
    if (int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4))) != (
        len(orders),
        len(nonterm),
        len(pos),
        len(execs),
    ):
        return None, "SUMMARY counts disagree with rows"
    accounts = tabs["Accounts"]["rows"]
    if (
        len(accounts) != 1
        or accounts[0].get("Display name") != "DEMO"
        or accounts[0].get("Connection") != "Simulation"
        or str(accounts[0].get("Cash value")).replace(",", "") != "$" + m.group(5)
    ):
        return None, "Simulation account or cash disagrees with SUMMARY"
    cash = dec(m.group(5))
    if cash is None:
        return None, "invalid cash in SUMMARY"
    return {
        "orders": orders,
        "nonterm": nonterm,
        "pos": pos,
        "execs": execs,
        "cash": cash,
    }, ""


def _read_exact_regular(path: Path) -> str | None:
    if path.is_symlink() or not path.is_file():
        return None
    try:
        return path.read_bytes().decode("utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def session_attempt(folder: Path, stage: str) -> str:
    """Even a guard or history alone supersedes a previous attempt."""
    if stage == "B6":
        mode, steps = "off", ("before", "prestate", "disable", "inspect", "state", "after")
    else:
        mode, steps = "remove", ("inspect", "state", "before", "remove", "check")
    allowed = {"history.json", "runs.txt", "result.txt"}
    if stage == "B6":
        allowed.add("confirm.txt")
    for step in steps:
        allowed.update((step + ".txt", "guard_" + step + ".txt"))
    prefix = "cal_" + stage.lower()
    attempts = {}
    for path in folder.glob(prefix + "*"):
        m = re.fullmatch(rf"({prefix}(?:_r([1-9][0-9]*))?)_{mode}_(.+)", path.name)
        if not m or m[2] == "1" or m[3] not in allowed or path.is_symlink() or not path.is_file():
            raise ValueError(f"unexpected {stage} receipt name or type")
        attempts[int(m[2] or 1)] = m[1]
    if not attempts:
        raise ValueError(f"missing {stage} receipts")
    return attempts[max(attempts)]


def unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate JSON field")
    return result


def account_history(tf: dict) -> dict:
    """Rebuild session_fe.account_history from the independently reconciled B7 tabs."""
    history = {"cash": tf["cash"]}
    for key, fields in (
        ("orders", ("Instrument", "Action", "Type", "Quantity", "Limit", "Stop", "State",
                    "Filled", "Avg. price", "Name", "OCO", "Time")),
        ("execs", ("Instrument", "Action", "Quantity", "Price", "Time", "E/X", "Order ID", "Name", "Commission")),
    ):
        rows = history[key] = {}
        for row in tf[key]:
            ident = row.get("ID", "")
            oid = row.get("Order ID", "")
            valid = (re.fullmatch(r"[0-9]{6,}", ident) if key == "orders" else
                     oid in history["orders"] and re.fullmatch(oid + r"_[0-9]+", ident))
            if not valid or ident in rows or not all(k in row for k in fields):
                raise ValueError("invalid B7 account history")
            rows[ident] = {k: row[k] for k in fields}
    return history


# Same additional number masking as session_off/session_fe.py, after DEMO masking.
SESSION_NUMBER = re.compile(
    r"\b[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\b"
    r"|(?:run=|log\.sha256=|FP[LS][0-9]+_)(?:[0-9a-f]{32}|[0-9a-f]{64})\b"
    r"|(?<![a-z0-9])(?<![0-9]\.)([0-9]{5,})(?![a-z0-9]|\.[0-9])", re.I)


def session_mask(text: str) -> str:
    return SESSION_NUMBER.sub(lambda m: "[redacted]" if m[1] else m[0], text)


def session_state(path: Path, b7: dict, *, live: bool = False) -> tuple[datetime, datetime]:
    """B6 live read is the marked log through the line immediately before shutdown."""
    raw = _read_exact_regular(path)
    if not raw or not raw.startswith("command exit 0\n"):
        raise ValueError(f"missing or failed {path.name}")
    sr = parse_sr(path)
    kv = sr["kv"]
    first, second = parse_utc(kv.get("nowUtc")), parse_utc(kv.get("nowUtc2"))
    logs = b7["logs"][:-1] if live else b7["logs"]
    expected = dict(b7["kv"], nowUtc=kv.get("nowUtc"), nowUtc2=kv.get("nowUtc2"))
    if (sr["dup"] or sr["recbad"] or kv.keys() != expected.keys()
            or len(raw.splitlines()) != 1 + len(kv) + len(logs)
            or not first or not second or second - first < timedelta(seconds=7)
            or sr["logs"] != [session_mask(line) for line in logs]):
        raise ValueError(f"incomplete or mismatched {path.name}")
    if live:
        expected["log.count"] = expected["log.sent"] = str(len(logs))
        expected["log.sha256"] = kv.get("log.sha256", "")
        if not HEX64_RE.fullmatch(expected["log.sha256"]) or expected["log.sha256"] == b7["kv"]["log.sha256"]:
            raise ValueError("invalid B6 prestate log")
        previous = None
        for n, now in enumerate((first, second), 1):
            dispatch, audit = (f"hb{n}." + k for k in ("dispatchUtc", "lastCompletedAuditUtc"))
            d, a = parse_utc(kv.get(dispatch)), parse_utc(kv.get(audit))
            if (not d or not a or not now - timedelta(seconds=60) <= d <= a <= now + timedelta(seconds=2)
                    or (previous and d <= previous)):
                raise ValueError("invalid B6 prestate heartbeat")
            expected[dispatch], expected[audit] = kv[dispatch], kv[audit]
            previous = a
    if kv != expected:
        raise ValueError(f"run or state mismatch in {path.name}")
    return first, second


def session_receipts(folder: Path, run_id: str, tf: dict, b7: dict) -> tuple[str, str, bool]:
    """Join both latest attempts to B7. Never downgrade R3 to legacy text-only evidence."""
    b6, m4 = session_attempt(folder, "B6"), session_attempt(folder, "M4")
    current = (tf["cash"] == R3_SETTLED or any(folder.glob("cal_*_history.json"))
               or any(folder.glob("cal_b6*_prestate.txt")))
    if not current:
        return b6, m4, False
    history = account_history(tf)
    masked = "command exit 0\n" + session_mask(read_regular_text(only_glob(folder, "morning_tf_*.txt")))
    for prefix, views in ((b6 + "_off", ("before", "after")), (m4 + "_remove", ("before",))):
        raw = _read_exact_regular(folder / f"{prefix}_history.json")
        try:
            doc = json.loads(raw or "", object_pairs_hook=unique_object, parse_float=Decimal)
        except ValueError:
            raise ValueError(f"missing or invalid {prefix} history JSON") from None
        if not isinstance(doc, dict) or doc.get("run") != run_id or doc.get("matched") is not True:
            raise ValueError(f"{prefix} history wrong run or unmatched")
        if doc != dict(run=run_id, matched=True, views={name: history for name in views}):
            raise ValueError(f"{prefix} history disagrees with B7")
        for name in views:
            if _read_exact_regular(folder / f"{prefix}_{name}.txt") != masked:
                raise ValueError(f"{prefix} {name} view disagrees with B7")
    if _read_exact_regular(folder / f"{b6}_off_guard_prestate.txt") != "command exit 1\n":
        raise ValueError("missing or invalid B6 prestate guard")
    for name in ("inspect", "state", "before", "remove", "check"):
        if _read_exact_regular(folder / f"{m4}_remove_guard_{name}.txt") != "command exit 1\n":
            raise ValueError(f"missing or invalid M4 {name} guard")
        if not _read_exact_regular(folder / f"{m4}_remove_{name}.txt"):
            raise ValueError(f"missing M4 {name} receipt")
    result = folder / f"{m4}_remove_result.txt"
    if result.exists() and _read_exact_regular(result) != f"command exit 0\nROW REMOVED OK: {m4}\n":
        raise ValueError("invalid M4 result")
    start, end = session_state(folder / f"{b6}_off_prestate.txt", b7, live=True)
    off, frozen = session_state(folder / f"{b6}_off_state.txt", b7)
    remove, _ = session_state(folder / f"{m4}_remove_state.txt", b7)
    last_live, stop = (parse_ct_log_ts(s) for s in b7["logs"][-2:])
    times = [last_live, start, end, stop, off, frozen,
             parse_utc(b7["kv"].get("nowUtc")), parse_utc(b7["kv"].get("nowUtc2")), remove]
    if None in times or any(a >= b for a, b in zip(times, times[1:])):
        raise ValueError("B6 prestate, shutdown, B7 and M4 out of order")
    return b6, m4, True


def verify_normal_b6(cal_run: Path, run_id: str, summary_lines: list[str]) -> tuple[bool, bool, str]:
    """Validate normal B6 receipts and detect emergency B6 resolution.

    Returns (is_emergency, ok, detail).
    """
    emerg_files = list(cal_run.glob("cal_b6*emergency*"))
    emerg_path = cal_run / "cal_b6_emergency.txt"
    b6_sum = [l for l in summary_lines if l.startswith("B6: ")]
    if (
        emerg_files
        or emerg_path.is_symlink()
        or emerg_path.exists()
        or any("emergency" in l.lower() for l in b6_sum)
    ):
        return True, False, "emergency B6 resolution requires separate stopped reconciliation"

    try:
        tag = session_attempt(cal_run, "B6")
    except ValueError as exc:
        return False, False, str(exc)

    def need_file(step: str) -> str | None:
        return _read_exact_regular(cal_run / f"{tag}_off_{step}.txt")

    if need_file("result") != f"command exit 0\nSESSION OFF OK: {tag}\n":
        return False, False, f"{tag}_off_result.txt missing or does not confirm SESSION OFF OK: {tag}"
    if need_file("confirm") != f"command exit 0\n{INSPECTION_OK_LINE}\nROW OFF: {tag}\n":
        return False, False, f"{tag}_off_confirm.txt missing or invalid"
    runs_txt = need_file("runs")
    if not runs_txt or not re.fullmatch(r"command exit 0\n(?:.*\n)*ALL RUNS STOPPED(?: \([1-9]\d* runs\))?\n", runs_txt):
        return False, False, f"{tag}_off_runs.txt missing or does not confirm ALL RUNS STOPPED"

    for step in ("before", "disable", "inspect", "state", "after"):
        if need_file("guard_" + step) != "command exit 1\n":
            return False, False, f"{tag}_off_guard_{step}.txt missing or not silent exit 1"
        data = need_file(step)
        if not data or not data.startswith("command exit 0\n"):
            return False, False, f"{tag}_off_{step}.txt missing or non-zero command exit"
        lines = [s for s in data.splitlines() if s.strip()]
        if step == "state":
            if [s for s in lines if s.startswith("hb2.run=")] != ["hb2.run=" + run_id]:
                return False, False, f"{tag}_off_state.txt hb2.run does not match {run_id[:8]}"
            sr = parse_sr(cal_run / f"{tag}_off_state.txt")
            t1, t2 = parse_utc(sr["kv"].get("nowUtc")), parse_utc(sr["kv"].get("nowUtc2"))
            if (
                sr["dup"]
                or t1 is None
                or t2 is None
                or (t2 - t1).total_seconds() < 7
                or any(sr["h1"].get(k) in (None, "") for k in HB_KEYS)
                or sr["h1"] != sr["h2"]
                or sr["h2"].get("run") != run_id
            ):
                return False, False, f"{tag}_off_state.txt incomplete or non-frozen heartbeat"
        else:
            if not data.rstrip("\n").endswith("\n[exit 0]") or data.count("[exit ") != 1:
                return False, False, f"{tag}_off_{step}.txt missing single final [exit 0]"
            if step in ("before", "after"):
                tf, err = parse_tf(cal_run / f"{tag}_off_{step}.txt")
                if tf is None or tf["pos"] or tf["nonterm"]:
                    return False, False, f"{tag}_off_{step}.txt not flat or invalid: {err}"
            elif step == "disable":
                if (
                    sum(1 for l in lines if l in ("DEMO off", "DEMO already off")) != 1
                    or "DEMO final observed state: False" not in lines
                    or "enabled accounts: []" not in lines
                ):
                    return False, False, f"{tag}_off_disable.txt missing confirmed off lines"
            elif step == "inspect":
                if INSPECTION_OK_LINE not in lines:
                    return False, False, f"{tag}_off_inspect.txt missing exact INSPECTION OK line"

    if b6_sum != [f"B6: SESSION OFF OK: {tag}"]:
        return False, False, f"morning_summary.txt B6 line does not match {tag}: {b6_sum}"
    return False, True, tag


def parse_cal_reconcile(path: Path) -> dict:
    """Parse full masked demo_reconcile2.py CAL output."""
    lines = read_regular_text(path).splitlines()
    nonempty = [l for l in lines if l.strip()]
    exec_rows: list[tuple[list[str], str]] = []
    order_rows: list[list[str]] = []
    rec_map: dict[str, str] = {}
    arith: dict[str, str] = {}
    view_counts: tuple[int, int, Decimal] | None = None
    checks_line: tuple[int, int] | None = None
    new_counts: tuple[int, int] | None = None
    for l in lines:
        m = re.match(r"^new executions (\d+), new orders (\d+)$", l)
        if m:
            new_counts = (int(m.group(1)), int(m.group(2)))
        elif l.startswith("   exec "):
            body, sep, tail = l[len("   exec "):].partition(" | time ")
            if sep:
                exec_rows.append((ast.literal_eval(body), tail.strip()))
        elif l.startswith("   order "):
            order_rows.append(ast.literal_eval(l[len("   order "):]))
        elif l.startswith("record: "):
            for part in l[len("record: "):].split(" | "):
                k, sep, v = part.partition("=")
                if sep:
                    rec_map[k] = v
        elif l.startswith("calibration arithmetic: "):
            m = re.fullmatch(
                r"calibration arithmetic: gross (-?\d+\.\d\d) \| every execution commission and fee component zero: (True|False) \| "
                r"final cash (-?\d+\.\d\d) \| charges = 50565\.08 \+ gross - cash = (-?\d+\.\d\d)",
                l,
            )
            if m:
                arith = {
                    "gross": m.group(1),
                    "comps_zero": m.group(2),
                    "final_cash": m.group(3),
                    "charges": m.group(4),
                }
        elif l.startswith("view: "):
            m = re.fullmatch(r"view: DEMO orders (\d+), executions (\d+), cash (-?\d+\.\d\d)", l)
            if m:
                c = dec(m.group(3))
                if c is not None:
                    view_counts = (int(m.group(1)), int(m.group(2)), c)
        elif l.startswith("checks: "):
            m = re.fullmatch(r"checks: (\d+), failed (\d+)", l)
            if m:
                checks_line = (int(m.group(1)), int(m.group(2)))
    return {
        "lines": lines,
        "exit0": bool(nonempty and nonempty[-1] == "[exit 0]"),
        "timed_out": any(l.startswith("[job.sh] still running") for l in lines),
        "reconciled": [l for l in lines if l.startswith("RESULT:")] == ["RESULT: RECONCILED"],
        "fail_lines": [l for l in lines if l.startswith("FAIL ")],
        "new_counts": new_counts,
        "exec_rows": exec_rows,
        "order_rows": order_rows,
        "rec_map": rec_map,
        "arith": arith,
        "view_counts": view_counts,
        "checks_line": checks_line,
    }


def parse_b8_report(path: Path) -> tuple[Decimal | None, Decimal | None, Decimal | None, str]:
    lines = [l.strip() for l in read_regular_text(path).splitlines() if l.strip()]
    ok_matches = [m for l in lines for m in [B8_OK_RE.match(l)] if m]
    bad_matches = [l for l in lines if B8_BAD_RE.match(l)]
    if bad_matches or len(ok_matches) != 1:
        return None, None, None, f"expected single FEE MODEL VERIFIED verdict (ok={len(ok_matches)}, bad={len(bad_matches)})"
    m = ok_matches[0]
    rt, co, cost = dec(m.group(1)), dec(m.group(2)), dec(m.group(3))
    if None in (rt, co, cost):
        return None, None, None, "non-numeric B8 fee values"
    return rt, co, cost, ""


class CheckLog:
    def __init__(self) -> None:
        self.items: list[tuple[bool, str, str]] = []

    def ok(self, name: str, cond: bool, detail: object = "") -> bool:
        self.items.append((bool(cond), name, "" if cond else mask_text(str(detail))[:180]))
        return bool(cond)

    @property
    def passed(self) -> bool:
        return all(g for g, _, _ in self.items)

    def render(self, label: str) -> str:
        out = []
        for good, name, detail in self.items:
            out.append(("PASS " if good else "FAIL ") + name + ("" if good or not detail else "  -> " + detail))
        failed = sum(1 for g, _, _ in self.items if not g)
        verdict = "PASS" if failed == 0 else f"FAIL ({failed} of {len(self.items)} checks failed)"
        out.append(f"VERDICT {label}: {verdict}")
        return "\n".join(out)


def check_r3_cash(chk: CheckLog, seg: list[str], events: list, valid: bool,
                  recon: dict, tabs: dict, st: dict, entry: list, exit_: list,
                  rt: Decimal, debit: Decimal, gross: Decimal, settled: Decimal) -> None:
    """R149: one micro, two cash-only fee bursts, then the stop-loss gross posting."""
    lines = [s for s in seg if "CashValue" in s]
    if not chk.ok("R3 exactly nine ordered USD CashValue events",
                  valid and len(lines) == len(events) == 9):
        return
    values = [v for _, v, _ in events]
    expected = []
    balance = BASE_CASH
    for fee in R3_COMPONENTS * 2:
        balance -= fee
        expected.append(balance)
    chk.ok("R3 ordered entry fee components and B8 debit",
           values[:4] == expected[:4] and BASE_CASH - values[3] == debit)
    chk.ok("R3 ordered exit fee components and B8 remainder",
           values[4:8] == expected[4:] and values[3] - values[7] == rt - debit)
    chk.ok("R3 gross posting and final settlement",
           values[8] - values[7] == gross == Decimal("-20.50") and values[8] == settled == R3_SETTLED)

    # Bind each callback (including its local log position) to its DB fill,
    # exchange time, order, signal, tab row and watch observation. No tab-time fallback.
    callbacks = [s for s in seg if re.match(TS + r"execution\b", s)]
    submissions = [s for s in seg if SUB_DRILL_RE.match(s)]
    chk.ok("R3 submission starts at the original account cash",
           len(submissions) == 1 and SUB_DRILL_RE.match(submissions[0])[1] == entry[6]
           and " cash 50565.08, " in submissions[0] and callbacks and seg.index(submissions[0]) < seg.index(callbacks[0]))
    stream = [s for s in seg if s in callbacks or "CashValue" in s]
    if not chk.ok("R3 fee bursts follow their respective execution callbacks",
                  len(callbacks) == 2 and stream == [callbacks[0], *lines[:4], callbacks[1], *lines[4:]]):
        return
    fills = []
    ticks = {row[8]: value for row, value in recon["exec_rows"]}
    for line, row, side, action, signal in (
        (callbacks[0], entry, "entry", "Buy", ""),
        (callbacks[1], exit_, "exit", "Sell", entry[6]),
    ):
        m = EXEC_LOG_RE.fullmatch(line)
        fill = parse_iso_ct_or_utc(m[8]) if m else None
        tab = tabs.get(row[8], {})
        watch = st.get(side) or {}
        if not chk.ok(f"R3 {side} fill matches CAL, tabs and watch with zero reported charges",
                      m and fill and re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}0000", m[8])
                      and str((fill - datetime.min.replace(tzinfo=timezone.utc)) // timedelta(microseconds=1) * 10)
                      == ticks[row[8]]
                      and (m[1], m[2], m[3], m[4], m[5], m[7]) == (row[8], row[7], row[6], action, "1", signal)
                      and strict_state_dec(m[6]) == dec(row[3])
                      and (tab.get("Action"), tab.get("Quantity"), tab.get("Name"), tab.get("E/X"))
                      == (action, "1", row[6], side.title())
                      and parse_tab_ct_to_utc(tab.get("Time")) == parse_tab_ct_to_utc(watch.get("time"))
                      == fill.replace(microsecond=0)
                      and strict_state_dec(m[9]) == dec(row[4]) == dec(row[5]) == dec(tab.get("Commission"))
                      == dec(watch.get("commission")) == 0 and recon["arith"].get("comps_zero") == "True"):
            return
        fills.append(fill)
    chk.ok("R3 reviewed one-micro stop loss",
           exit_[6] == "Stop loss" and dec(entry[3]) == Decimal("27465.25") and dec(exit_[3]) == Decimal("27455"))

    # Each burst has one shared UTC stamp (including the seventh fractional
    # digit). R149's observed fill-to-post lags, to the millisecond, are
    # 1000 ms, 986 ms and 1001 ms. CT prefixes are later callback log times.
    times = [t for _, _, t in events]
    logged = [parse_ct_log_ts(s) for s in stream]
    ms = timedelta(milliseconds=1)
    chk.ok("R3 burst timing and gross posting chronology",
           len({s.split()[-1] for s in lines[:4]}) == len({s.split()[-1] for s in lines[4:8]}) == 1
           and (times[0] - fills[0]) // ms == 1000 and times[3] < fills[1]
           and (times[4] - fills[1]) // ms == 986 and (times[8] - fills[1]) // ms == 1001
           and timedelta(0) < times[8] - times[7] <= 15 * ms
           and None not in logged and logged == sorted(logged)
           and fills[0] <= logged[0] <= times[0] and logged[4] < fills[1] <= logged[5] <= times[4]
           and all(t <= log <= t + 55 * ms for t, log in zip(times, logged[1:5] + logged[6:])))


def compute_plan(
    cal_run: Path,
    cal_reconcile: Path | None,
    cal_evidence_dir: Path | None,
    b8_report: Path | None,
    verified_rt_arg: str | None,
    cash_only_arg: str | None,
    cost_arg: str | None,
    next_day: str,
) -> tuple[CheckLog, dict | None]:
    chk = CheckLog()
    env = load_env(cal_run / "cal.env")
    st = json.loads(read_regular_text(cal_run / "state.json"), object_pairs_hook=unique_object)
    day = env.get("DAY", "")
    run_id = st.get("run") or ""
    chk.ok("cal.env has valid DAY, START_CASH=50565.08, BASE_EXEC=5, DRILL=18:30",
           bool(DAY_RE.fullmatch(day)) and dec(env.get("START_CASH")) == BASE_CASH
           and env.get("BASE_EXEC") == "5" and env.get("DRILL") == "18:30",
           (day, env.get("START_CASH"), env.get("BASE_EXEC"), env.get("DRILL")))
    chk.ok("next-day is a valid YYYY-MM-DD strictly after DAY",
           bool(DAY_RE.fullmatch(next_day)) and next_day > day, (day, next_day))
    chk.ok("state.json has valid calibration run id and normal watch completion",
           bool(RUNID_RE.fullmatch(run_id)) and st.get("enable") == "ok" and st.get("hold") is None
           and isinstance(st.get("end"), str) and st["end"].startswith("NORMAL:")
           and all(st.get(k) is True for k in ("start_ok", "baseline_ok", "recon_ok", "flat_done")),
           (run_id[:8], st.get("enable"), st.get("hold"), st.get("end")))

    summary_lines = read_regular_text(cal_run / "morning_summary.txt").splitlines()
    nonempty_sum = [l for l in summary_lines if l.strip()]
    chk.ok("morning_summary.txt ends RESULT: ALL CHECKS PASSED",
           bool(nonempty_sum and nonempty_sum[-1] == "RESULT: ALL CHECKS PASSED"),
           nonempty_sum[-1] if nonempty_sum else "empty")
    chk.ok("morning_summary.txt confirms run, NORMAL end, row off, ALL RUNS STOPPED, flat account, CAL RECONCILED",
           bool(nonempty_sum)
           and f"run {run_id}, watch end: NORMAL, hold: -" in nonempty_sum[0]
           and "row off: INSPECTION OK" in nonempty_sum
           and "ALL RUNS STOPPED" in nonempty_sum
           and any(l.startswith("account: SUMMARY: ") and "non-terminal 0 | DEMO positions 0 |" in l for l in nonempty_sum)
           and any(l.startswith("CAL reconciliation: RECONCILED") for l in nonempty_sum))
    b6_emerg, b6_ok, b6_detail = verify_normal_b6(cal_run, run_id, nonempty_sum)
    chk.ok("no emergency B6 resolution (normal swap excludes emergency B6 -> separate reconciliation)",
           not b6_emerg, b6_detail)
    chk.ok("normal matching B6 evidence (cal_b6*_off_result.txt SESSION OFF OK and matching receipts)",
           b6_ok, b6_detail)

    pre_sr_path = only_glob(cal_run, "morning_sr_*_final.txt")
    pre_sr = parse_sr(pre_sr_path)
    kv, rec, h1, h2, logs = pre_sr["kv"], pre_sr["rec"], pre_sr["h1"], pre_sr["h2"], pre_sr["logs"]
    chk.ok("pre-recovery state read has no duplicate or malformed record keys",
           not pre_sr["dup"] and pre_sr["recbad"] == 0, (pre_sr["dup"], pre_sr["recbad"]))
    chk.ok("pre-recovery file inventory has single record/heartbeat/log/lock/gate on same stem",
           kv.get("records") == "1"
           and all(kv.get("files." + n) == "1" and kv.get("stem." + n) == "True"
                   for n in ("txt.heartbeat", "log", "lock", "manual.gate")))
    chk.ok("pre-recovery manual switch absent (normal B7 PASS path)",
           kv.get("files.manual") == "0" and kv.get("stem.manual") == "False",
           (kv.get("files.manual"), kv.get("stem.manual")))
    chk.ok("pre-recovery record has 17 lines and account matches stem",
           kv.get("recmeta.lines") == "17" and kv.get("recmeta.accountLines") == "1"
           and kv.get("recmeta.accountMatchesStem") == "True" and set(rec) == set(KEYS16))
    sig = rec.get("pendingSignal", "")
    chk.ok("pre-recovery record carries calibration RECOVERY marker and pre-trade zeros",
           rec.get("format") == "9" and rec.get("mode") == "evaluation" and rec.get("FundedVersion") == "10"
           and rec.get("start") == "50565.08" and rec.get("floor") == "-2000"
           and rec.get("status") == "RECOVERY" and rec.get("recoveryRequired") == "1"
           and bool(SIG_CAL_RE.fullmatch(sig)) and rec.get("pendingDate") == day
           and all(rec.get(k) == day for k in ("lastEod", "confirmedDate", "modelDate", "dayPnlDate"))
           and all(rec.get(k) == "0" for k in ("confirmedProfit", "modelProfit", "dayPnl")),
           (rec.get("status"), rec.get("recoveryRequired"), rec.get("pendingDate"), rec.get("confirmedProfit")))

    now1, now2 = parse_utc(kv.get("nowUtc")), parse_utc(kv.get("nowUtc2"))
    chk.ok("pre-recovery box timestamps valid and >= 7s apart",
           now1 is not None and now2 is not None and (now2 - now1).total_seconds() >= 7)
    chk.ok("pre-recovery heartbeat complete, frozen, and matches calibration run",
           all(h1.get(k) not in (None, "") for k in HB_KEYS) and h1 == h2
           and h2.get("run") == run_id and h2.get("completed") == "True"
           and h2.get("stateOk") == "True" and h2.get("validated") == "True"
           and h2.get("recoveryRequired") == "True")
    chk.ok("pre-recovery log complete, terminated, valid sha256",
           kv.get("log.since") == "" and kv.get("log.terminated") == "True"
           and (kv.get("log.count") or "").isdigit() and kv.get("log.count") == kv.get("log.sent")
           and int(kv["log.count"]) == len(logs)
           and bool(HEX64_RE.fullmatch(kv.get("log.sha256") or "")))
    for kind, pred in (
        ("startup", lambda l: bool(re.match(r"\S+ \S+ startup (\S+) ", l))),
        ("drill", lambda l: bool(re.match(r"\S+ \S+ Simulation drills enabled on ", l))),
        ("manualOn", lambda l: bool(re.search(r"MANUAL ON UTC \S+ ", l))),
    ):
        n = sum(1 for l in logs if pred(l))
        chk.ok(f"pre-recovery raw identity id.{kind} == {n}/{n}", kv.get("id." + kind) == f"{n}/{n}", kv.get("id." + kind))
    runs_ok, runs_bad, _ = check_all_runs_stopped(logs, h2.get("run"))
    chk.ok("pre-recovery log shows ALL RUNS STOPPED", runs_ok, runs_bad[:2])
    last_stop = STOP_RE.match(logs[-1]) if logs else None
    chk.ok("pre-recovery log ends with calibration run marked watchdog stopped line",
           last_stop is not None and last_stop.groups() == ("True", sig, "True", "True", run_id))

    # Extract calibration run segment for booked close and cash expected cross-checks.
    su_idx = [i for i, l in enumerate(logs) if SU_RE.match(l) and SU_RE.match(l).group(2) == run_id]
    seg = logs[su_idx[0]:] if len(su_idx) == 1 else []
    closed_matches = [m for l in seg for m in [CLOSED_RE.match(l)] if m]
    cash_exp_matches = [m for l in seg for m in [CASH_EXP_RE.match(l)] if m]
    chk.ok("calibration log segment has one booked close and one cash expected NaN line",
           len(su_idx) == 1 and len(closed_matches) == 1 and len(cash_exp_matches) == 1
           and closed_matches[0].group(6) == day and cash_exp_matches[0].group(1) == "NaN"
           and dec(cash_exp_matches[0].group(2)) == BASE_CASH,
           (len(su_idx), len(closed_matches), len(cash_exp_matches)))

    # Parse morning_tf
    tf_path = only_glob(cal_run, "morning_tf_*.txt")
    tf, tf_err = parse_tf(tf_path)
    chk.ok("morning_tf complete, flat, 0 working orders, 7 executions, 12-13 orders",
           tf is not None and not tf["nonterm"] and not tf["pos"]
           and len(tf["execs"]) == 7 and len(tf["orders"]) in (12, 13),
           tf_err or (tf and (len(tf["nonterm"]), len(tf["pos"]), len(tf["execs"]), len(tf["orders"]))))
    if tf is not None and not b6_emerg:
        try:
            session_receipts(cal_run, run_id, tf, pre_sr)
        except ValueError as exc:
            chk.ok("latest session receipts agree with B7", False, exc)
        else:
            chk.ok("latest session receipts agree with B7", True)

    # Resolve CAL reconcile full evidence safely (never follow arbitrary paths).
    mrecon_path = only_glob(cal_run, "morning_reconcile_*.txt")
    mrecon_lines = read_regular_text(mrecon_path).splitlines()
    ev_lines = [l for l in mrecon_lines if l.startswith("evidence: ")]
    if cal_reconcile is None:
        if len(ev_lines) != 1:
            raise ValueError("morning_reconcile_*.txt does not name exactly one evidence file; pass --cal-reconcile")
        ref_name = Path(ev_lines[0][len("evidence: "):].strip()).name
        if not CAL_RECON_NAME_RE.fullmatch(ref_name):
            raise ValueError(f"unexpected CAL reconcile evidence basename: {ref_name}")
        search_dir = cal_evidence_dir if cal_evidence_dir is not None else cal_run
        cal_reconcile = search_dir / ref_name
    recon = parse_cal_reconcile(cal_reconcile)
    chk.ok("CAL reconciliation receipt passed (RECONCILED, 0 failed, [exit 0])",
           recon["exit0"] and not recon["timed_out"] and recon["reconciled"] and not recon["fail_lines"]
           and recon["checks_line"] is not None and recon["checks_line"][0] > 0 and recon["checks_line"][1] == 0)
    chk.ok("morning_reconcile summary lines are present in full CAL receipt",
           all(l in recon["lines"] for l in mrecon_lines if l.strip() and not l.startswith("evidence: ")))
    chk.ok("CAL reconciliation has 2 new executions and 3 or 4 new orders",
           recon["new_counts"] in ((2, 3), (2, 4))
           and len(recon["exec_rows"]) == 2 and len(recon["order_rows"]) in (3, 4)
           and recon["view_counts"] is not None
           and recon["view_counts"][1] == 7 and recon["view_counts"][0] == 9 + len(recon["order_rows"]))
    chk.ok("CAL reconciliation record snapshot matches pre-recovery morning_sr record",
           recon["rec_map"] == rec)

    # Reconstruct exact Decimal arithmetic from DB executions and settled cash.
    if len(recon["exec_rows"]) != 2 or tf is None or recon["view_counts"] is None:
        return chk, None
    entry_row = None
    exit_row = None
    for row, _ticks in recon["exec_rows"]:
        if len(row) != 11:
            continue
        if (row[0], row[1]) == ("1", "0"):
            entry_row = row
        elif (row[0], row[1]) == ("0", "1"):
            exit_row = row
    chk.ok("new DB executions are exactly 1 entry (Buy 1) and 1 exit (Sell 1) on MNQ 03-27",
           entry_row is not None and exit_row is not None
           and entry_row[2] == "1" and exit_row[2] == "1"
           and entry_row[9] == "0" and exit_row[9] == "1"
           and entry_row[10] == str(BASE_INSTRUMENT) and exit_row[10] == str(BASE_INSTRUMENT)
           and entry_row[6] == sig)
    if entry_row is None or exit_row is None:
        return chk, None

    p_in = dec(entry_row[3])
    p_out = dec(exit_row[3])
    e_com, e_fee = dec(entry_row[4]), dec(entry_row[5])
    x_com, x_fee = dec(exit_row[4]), dec(exit_row[5])
    fees_ok = (
        p_in is not None and p_out is not None and p_in > 0 and p_out > 0
        and (p_in * 4) == (p_in * 4).to_integral_value()
        and (p_out * 4) == (p_out * 4).to_integral_value()
        and None not in (e_com, e_fee, x_com, x_fee)
        and e_com >= 0 and e_fee >= 0 and x_com >= 0 and x_fee >= 0
    )
    chk.ok("entry and exit prices positive on 0.25 MNQ tick grid, commissions/fees non-negative", fees_ok)
    if not fees_ok or p_in is None or p_out is None or e_com is None or e_fee is None or x_com is None or x_fee is None:
        return chk, None
    fees_entry = e_com + e_fee
    fees_exit = x_com + x_fee

    db_fees = fees_entry + fees_exit
    gross = (p_out - p_in) * MNQ_POINT_VALUE
    final_cash = recon["view_counts"][2]
    charges = BASE_CASH + gross - final_cash

    chk.ok("final cash agrees across CAL view, CAL arithmetic, and morning_tf",
           final_cash == tf["cash"]
           and bool(recon["arith"])
           and dec(recon["arith"]["final_cash"]) == final_cash
           and dec(recon["arith"]["gross"]) == gross
           and dec(recon["arith"]["charges"]) == charges,
           (str(final_cash), str(tf["cash"]), recon["arith"]))

    # Verify morning_tf contains baseline + both new executions with matching terms.
    tf_exec_by_id = {x.get("ID"): x for x in tf["execs"]}
    tf_order_ids = {o.get("ID") for o in tf["orders"]}
    chk.ok("morning_tf retains all 5 baseline executions and 9 baseline orders plus the 2 new executions",
           BASE_EXEC <= set(tf_exec_by_id) and BASE_ORDERS <= tf_order_ids
           and entry_row[8] in tf_exec_by_id and exit_row[8] in tf_exec_by_id
           and dec(tf_exec_by_id[entry_row[8]].get("Price")) == p_in
           and dec(tf_exec_by_id[exit_row[8]].get("Price")) == p_out
           and dec(tf_exec_by_id[entry_row[8]].get("Commission")) == fees_entry
           and dec(tf_exec_by_id[exit_row[8]].get("Commission")) == fees_exit
           and tf_exec_by_id[entry_row[8]].get("Order ID") == entry_row[7]
           and tf_exec_by_id[exit_row[8]].get("Order ID") == exit_row[7]
           and tf_exec_by_id[entry_row[8]].get("Instrument") in CONTRACTS
           and tf_exec_by_id[exit_row[8]].get("Instrument") in CONTRACTS)

    # Cross-check state.json entry/exit and cash_series
    st_entry = st.get("entry") or {}
    st_exit = st.get("exit") or {}
    chk.ok("state.json entry/exit match DB execution IDs, order IDs, names, and prices",
           st_entry.get("id") == entry_row[8] and st_entry.get("order_id") == entry_row[7]
           and st_entry.get("name") == entry_row[6] and dec(st_entry.get("price")) == p_in
           and st_exit.get("id") == exit_row[8] and st_exit.get("order_id") == exit_row[7]
           and st_exit.get("name") == exit_row[6] and dec(st_exit.get("price")) == p_out)

    # Cross-check strategy's own booked close & cash expected lines in calibration log.
    cal_model = gross - CAL_COST_PER_MICRO
    if len(closed_matches) == 1 and len(cash_exp_matches) == 1:
        cm = closed_matches[0]
        xm = cash_exp_matches[0]
        chk.ok("calibration log booked close & cash expected match DB gross and CostPerMicro=2",
               dec(cm.group(1)) == p_in and dec(cm.group(2)) == p_out
               and cm.group(3) == exit_row[6]
               and dec(cm.group(4)) == cal_model and dec(cm.group(5)) == cal_model
               and dec(xm.group(3)) == gross and dec(xm.group(4)) == cal_model
               and dec(xm.group(5)) == db_fees,
               (cm.groups()[:5], xm.groups()[2:5], str(gross), str(cal_model)))

    # B8 fee model verification
    b8_rt: Decimal | None = None
    b8_co: Decimal | None = None
    b8_cost: Decimal | None = None
    if b8_report is not None:
        r_rt, r_co, r_cost, b8_err = parse_b8_report(b8_report)
        chk.ok("B8 evidence report has single affirmative FEE MODEL VERIFIED verdict", not b8_err, b8_err)
        b8_rt, b8_co, b8_cost = r_rt, r_co, r_cost
    if verified_rt_arg is not None or cash_only_arg is not None or cost_arg is not None:
        a_rt, a_co, a_cost = dec(verified_rt_arg), dec(cash_only_arg), dec(cost_arg)
        chk.ok("CLI B8 fee flags are valid finite numbers", None not in (a_rt, a_co, a_cost))
        if b8_report is not None and None not in (b8_rt, b8_co, b8_cost):
            chk.ok("CLI B8 fee flags agree with B8 report verdict", (a_rt, a_co, a_cost) == (b8_rt, b8_co, b8_cost))
        else:
            b8_rt, b8_co, b8_cost = a_rt, a_co, a_cost
    chk.ok("B8 fee model supplied (via --b8-report or --verified-rt/--cash-only/--cost)",
           None not in (b8_rt, b8_co, b8_cost))
    if None not in (b8_rt, b8_co, b8_cost):
        assert b8_rt is not None and b8_co is not None and b8_cost is not None
        chk.ok("B8 VerifiedRoundTurn matches actual settled charges (50565.08 + gross - final_cash)",
               b8_rt > 0 and charges >= 0 and charges == b8_rt,
               (str(b8_rt), str(charges)))
        # Parse any strategy timestamped USD CashValue events in the calibration run log.
        cash_event_lines = [l for l in seg if CASH_EVENT_PREFIX_RE.match(l)]
        cash_events: list[tuple[int, Decimal, datetime]] = []
        cash_events_valid = True
        for line in cash_event_lines:
            cm = CASH_EVENT_RE.match(line)
            if not cm:
                cash_events_valid = False
                continue
            seq_no = int(cm.group(1))
            val = strict_state_dec(cm.group(2))
            ev_utc = parse_utc(cm.group(3))
            if seq_no < 1 or val is None or val <= 0 or ev_utc is None:
                cash_events_valid = False
                continue
            cash_events.append((seq_no, val, ev_utc))
        if cash_events:
            seqs = [s for s, _, _ in cash_events]
            ev_times = [t for _, _, t in cash_events]
            if seqs != list(range(1, len(cash_events) + 1)):
                cash_events_valid = False
            if any(ev_times[i] > ev_times[i + 1] for i in range(len(ev_times) - 1)):
                cash_events_valid = False

        # Sampled account observations never inherit the raw component balances.
        allowed_cash = {BASE_CASH, final_cash}
        if b8_co != Decimal("-1"):
            allowed_cash.add(BASE_CASH - b8_co)
        elif fees_entry > 0:
            allowed_cash.add(BASE_CASH - fees_entry)

        if final_cash == R3_SETTLED or gross == Decimal("-20.50"):
            check_r3_cash(chk, seg, cash_events, cash_events_valid, recon, tf_exec_by_id, st,
                          entry_row, exit_row, b8_rt, b8_co, gross, final_cash)
        elif cash_event_lines:
            chk.ok("strategy USD CashValue events in calibration log are well-formed and explained",
                   cash_events_valid and all(v in allowed_cash for _, v, _ in cash_events),
                   f"valid={cash_events_valid}, values={[str(v) for _, v, _ in cash_events[:6]]}")

        if b8_co == Decimal("-1"):
            chk.ok("execution-reported mode: DB commissions+fees equal VerifiedRoundTurn",
                   db_fees == b8_rt, (str(db_fees), str(b8_rt)))
        else:
            entry_cash_val = dec(st.get("entry_cash"))
            chk.ok("cash-only mode: 0 <= CashOnlyEntryPerMicro <= VerifiedRoundTurn and DB fees == 0",
                   Decimal("0") <= b8_co <= b8_rt and db_fees == Decimal("0"),
                   (str(b8_co), str(b8_rt), str(db_fees)))
            obs_entry_ok = False
            if entry_cash_val is not None:
                obs_debit = BASE_CASH - entry_cash_val
                obs_entry_ok = obs_debit == b8_co
                chk.ok("cash-only mode: observed B4 entry debit matches CashOnlyEntryPerMicro",
                       obs_entry_ok, (str(obs_debit), str(b8_co)))

            # Determine entry/exit UTC bounds from log execution lines or morning_tf tab times.
            exec_times_utc: dict[str, datetime] = {}
            for line in seg:
                em = EXEC_LOG_RE.match(line)
                if em:
                    et = parse_iso_ct_or_utc(em.group(8))
                    if et is not None and em.group(1) not in exec_times_utc:
                        exec_times_utc[em.group(1)] = et
            sub_matches = [parse_ct_log_ts(l) for l in seg if (sm := SUB_DRILL_RE.match(l)) and sm.group(1) == sig]
            sub_utc = sub_matches[0] if len(sub_matches) == 1 and sub_matches[0] is not None else None
            entry_exec_utc = exec_times_utc.get(entry_row[8])
            exit_exec_utc = exec_times_utc.get(exit_row[8])
            entry_tab_utc = parse_tab_ct_to_utc(tf_exec_by_id[entry_row[8]].get("Time"))
            exit_tab_utc = parse_tab_ct_to_utc(tf_exec_by_id[exit_row[8]].get("Time"))
            if entry_exec_utc is not None and exit_exec_utc is not None:
                entry_lo, exit_lo, exit_hi = entry_exec_utc, exit_exec_utc, exit_exec_utc
            elif entry_tab_utc is not None and exit_tab_utc is not None:
                entry_lo, exit_lo, exit_hi = entry_tab_utc, exit_tab_utc, exit_tab_utc + timedelta(seconds=1)
            else:
                entry_lo = exit_lo = exit_hi = None

            expected_entry_cash = BASE_CASH - b8_co
            events_entry_ok = False
            events_chrono_ok = True
            if cash_events and cash_events_valid and entry_lo is not None and exit_lo is not None and exit_hi is not None:
                start_lo = min(entry_lo, sub_utc) if sub_utc is not None else (entry_lo - timedelta(seconds=1))
                post_exit_final_seqs = [
                    seq_no for seq_no, val, ev_utc in cash_events
                    if val == final_cash and ev_utc >= exit_lo - timedelta(seconds=2)
                ]
                first_final_seq = post_exit_final_seqs[0] if post_exit_final_seqs else None
                if first_final_seq is not None and any(
                    val != final_cash for seq_no, val, _ in cash_events if seq_no > first_final_seq
                ):
                    events_chrono_ok = False
                if b8_co == Decimal("0"):
                    matching_entry_events = [
                        (seq_no, val, ev_utc) for seq_no, val, ev_utc in cash_events
                        if val == expected_entry_cash and entry_lo <= ev_utc < exit_lo
                        and (first_final_seq is None or seq_no < first_final_seq)
                    ]
                elif expected_entry_cash == final_cash:
                    matching_entry_events = [
                        (seq_no, val, ev_utc) for seq_no, val, ev_utc in cash_events
                        if val == expected_entry_cash and start_lo <= ev_utc < exit_lo
                    ]
                else:
                    matching_entry_events = [
                        (seq_no, val, ev_utc) for seq_no, val, ev_utc in cash_events
                        if val == expected_entry_cash and start_lo <= ev_utc and (
                            (ev_utc < exit_lo and (first_final_seq is None or seq_no < first_final_seq))
                            or (ev_utc <= exit_hi + timedelta(seconds=2) and first_final_seq is not None and seq_no < first_final_seq)
                        )
                    ]
                events_entry_ok = events_chrono_ok and bool(matching_entry_events)

            if cash_events:
                chk.ok("strategy USD CashValue events have valid post-exit settlement chronology",
                       events_chrono_ok, [(s, str(v)) for s, v, _ in cash_events[:6]])

            established = (obs_entry_ok or events_entry_ok) and (not cash_event_lines or (cash_events_valid and events_chrono_ok))
            if not established:
                if entry_cash_val is None and not cash_event_lines:
                    est_reason = "missing entry_cash and no strategy USD CashValue events in calibration log to establish entry debit"
                elif entry_cash_val is None:
                    est_reason = f"missing entry_cash and strategy USD CashValue events do not establish CashOnlyEntryPerMicro={b8_co}"
                else:
                    est_reason = f"observed entry_cash debit ({BASE_CASH - entry_cash_val}) disagrees with CashOnlyEntryPerMicro={b8_co}"
            else:
                est_reason = ""
            chk.ok("cash-only mode: entry debit established by observed entry_cash or strategy timestamped cash events",
                   established, est_reason)

        series = st.get("cash_series") or []
        chk.ok("state.json cash_series contains only explained balances",
               all(dec(v) in allowed_cash for _, v in series))
        chk.ok("B8 CostPerMicro is non-negative and matches calibration/drill fixed 2.00",
               b8_cost == CAL_COST_PER_MICRO, str(b8_cost))

    # Build exact 16 non-account replacement record fields.
    confirmed_profit = final_cash - BASE_CASH
    model_profit = cal_model
    day_pnl = cal_model
    status = next_status(confirmed_profit, BASE_FLOOR, new_day=False)
    chk.ok("replacement record status is trading (empty string)", status == "", status)
    rollover = begin_day_preview(confirmed_profit, BASE_FLOOR, day, next_day)
    chk.ok(f"next-session BeginDay rollover ({next_day}) status remains trading",
           rollover["status"] == "", rollover["status"])

    expected_rec = {
        "format": "9",
        "mode": "evaluation",
        "FundedVersion": "10",
        "start": "50565.08",
        "floor": "-2000",
        "status": status,
        "lastEod": day,
        "confirmedProfit": fmt_dec(confirmed_profit),
        "confirmedDate": day,
        "modelProfit": fmt_dec(model_profit),
        "modelDate": day,
        "dayPnl": fmt_dec(day_pnl),
        "dayPnlDate": day,
        "recoveryRequired": "0",
        "pendingSignal": "",
        "pendingDate": "",
    }
    plan = {
        "schema": "fasteval_record_recovery_plan_v1",
        "day": day,
        "run": run_id,
        "pending_signal": sig,
        "pre_sr": {
            "nowUtc": kv.get("nowUtc"),
            "nowUtc2": kv.get("nowUtc2"),
            "log_count": int(kv["log.count"]) if (kv.get("log.count") or "").isdigit() else -1,
            "log_sha256": kv.get("log.sha256"),
            "hb_dispatch_utc": h2.get("dispatchUtc"),
            "hb_audit_utc": h2.get("lastCompletedAuditUtc"),
            "heartbeat": dict(h2),
            "manual_present": kv.get("files.manual") == "1",
        },
        "arithmetic": {
            "start_cash": fmt_dec(BASE_CASH),
            "entry_price": fmt_dec(p_in),
            "exit_price": fmt_dec(p_out),
            "gross": fmt_dec(gross),
            "db_fees": fmt_dec(db_fees),
            "final_cash": fmt_dec(final_cash),
            "charges": fmt_dec(charges),
            "cal_cost_per_micro": fmt_dec(CAL_COST_PER_MICRO),
            "verified_rt": fmt_dec(b8_rt) if b8_rt is not None else "",
            "cash_only": fmt_dec(b8_co) if b8_co is not None else "",
            "b8_cost_per_micro": fmt_dec(b8_cost) if b8_cost is not None else "",
        },
        "inventory": {
            "expected_orders": len(tf["orders"]),
            "expected_execs": len(tf["execs"]),
            "order_ids": sorted(o.get("ID", "") for o in tf["orders"]),
            "exec_ids": sorted(x.get("ID", "") for x in tf["execs"]),
        },
        "replacement": expected_rec,
        "rollover_preview": rollover,
    }
    return chk, plan


def verify_post_sr(
    plan: dict,
    post_sr_path: Path,
    allow_manual_present: bool,
    post_tf_path: Path | None,
    post_rows_path: Path | None,
) -> CheckLog:
    chk = CheckLog()
    sr = parse_sr(post_sr_path)
    kv, rec, h1, h2, logs = sr["kv"], sr["rec"], sr["h1"], sr["h2"], sr["logs"]
    pre = plan["pre_sr"]
    expected = plan["replacement"]
    run_id = plan["run"]
    sig = plan["pending_signal"]

    # 1. Freshness & timing
    now1, now2 = parse_utc(kv.get("nowUtc")), parse_utc(kv.get("nowUtc2"))
    pre_now2 = parse_utc(pre.get("nowUtc2"))
    chk.ok("post-recovery box times valid and >= 7s apart",
           now1 is not None and now2 is not None and (now2 - now1).total_seconds() >= 7)
    chk.ok("post-recovery state read is strictly newer than pre-recovery B7 state read",
           now1 is not None and pre_now2 is not None and now1 > pre_now2)

    # 2. File inventory & preserved gate/lock/log/heartbeat
    chk.ok("no duplicate keys and no malformed record lines",
           not sr["dup"] and sr["recbad"] == 0, (sr["dup"], sr["recbad"]))
    chk.ok("exact single DEMO record, heartbeat, log, lock and manual.gate on same stem",
           kv.get("records") == "1"
           and all(kv.get("files." + n) == "1" and kv.get("stem." + n) == "True"
                   for n in ("txt.heartbeat", "log", "lock", "manual.gate")),
           {n: (kv.get("files." + n), kv.get("stem." + n)) for n in ("txt.heartbeat", "log", "lock", "manual.gate")})
    if allow_manual_present:
        chk.ok("manual switch still present (intermediate check before section 6 release)",
               kv.get("files.manual") == "1" and kv.get("stem.manual") == "True",
               (kv.get("files.manual"), kv.get("stem.manual")))
    else:
        chk.ok("manual switch absent (files.manual=0, stem.manual=False)",
               kv.get("files.manual") == "0" and kv.get("stem.manual") == "False",
               (kv.get("files.manual"), kv.get("stem.manual")))

    # 3. Record structure & exact 17-key LoadState contract
    chk.ok("record has 17 lines, 1 account line matching stem, exact 16 non-account keys",
           kv.get("recmeta.lines") == "17" and kv.get("recmeta.accountLines") == "1"
           and kv.get("recmeta.accountMatchesStem") == "True"
           and set(rec) == set(KEYS16),
           (kv.get("recmeta.lines"), kv.get("recmeta.accountLines"), kv.get("recmeta.accountMatchesStem"), sorted(rec)))

    for k in ("format", "mode", "FundedVersion", "start", "floor", "status",
              "lastEod", "confirmedDate", "modelDate", "dayPnlDate",
              "recoveryRequired", "pendingSignal", "pendingDate"):
        chk.ok(f"record {k}={expected[k]!r}", rec.get(k) == expected[k], rec.get(k))

    for k in ("confirmedProfit", "modelProfit", "dayPnl"):
        actual_d = strict_state_dec(rec.get(k))
        exp_d = dec(expected[k])
        chk.ok(f"record {k} valid C# StateNumber and exact match ({expected[k]})",
               actual_d is not None and exp_d is not None and actual_d == exp_d,
               rec.get(k))

    # Cross-check start + confirmedProfit == settled final cash
    start_d = strict_state_dec(rec.get("start"))
    conf_d = strict_state_dec(rec.get("confirmedProfit"))
    final_cash_d = dec(plan["arithmetic"]["final_cash"])
    chk.ok("record start + confirmedProfit equals reconciled final cash",
           None not in (start_d, conf_d, final_cash_d) and (start_d + conf_d) == final_cash_d,
           (rec.get("start"), rec.get("confirmedProfit"), plan["arithmetic"]["final_cash"]))

    # 4. Log & heartbeat immutability (proves stopped, no stray start, prior history preserved)
    chk.ok("full log read complete, terminated, and byte-identical to pre-recovery B7 log",
           kv.get("log.since") == "" and kv.get("log.terminated") == "True"
           and (kv.get("log.count") or "").isdigit() and kv.get("log.count") == kv.get("log.sent")
           and int(kv["log.count"]) == len(logs) == pre["log_count"]
           and kv.get("log.sha256") == pre["log_sha256"],
           (kv.get("log.count"), pre["log_count"], (kv.get("log.sha256") or "")[:12], (pre["log_sha256"] or "")[:12]))

    for kind, pred in (
        ("startup", lambda l: bool(re.match(r"\S+ \S+ startup (\S+) ", l))),
        ("drill", lambda l: bool(re.match(r"\S+ \S+ Simulation drills enabled on ", l))),
        ("manualOn", lambda l: bool(re.search(r"MANUAL ON UTC \S+ ", l))),
    ):
        n = sum(1 for l in logs if pred(l))
        chk.ok(f"raw box identity id.{kind} == {n}/{n}", kv.get("id." + kind) == f"{n}/{n}", kv.get("id." + kind))

    runs_ok, runs_bad, _ = check_all_runs_stopped(logs, h2.get("run"))
    chk.ok("ALL RUNS STOPPED across full log", runs_ok, runs_bad[:2])
    last_stop = STOP_RE.match(logs[-1]) if logs else None
    chk.ok("last log line remains calibration run's stopped line",
           last_stop is not None and last_stop.groups() == ("True", sig, "True", "True", run_id))

    pre_hb = pre.get("heartbeat")
    chk.ok("heartbeat remains frozen and unchanged from pre-recovery B7 stopped sample",
           all(h1.get(k) not in (None, "") for k in HB_KEYS) and h1 == h2
           and h2.get("run") == run_id
           and h2.get("dispatchUtc") == pre["hb_dispatch_utc"]
           and h2.get("lastCompletedAuditUtc") == pre["hb_audit_utc"]
           and (pre_hb is None or h2 == pre_hb)
           and h2.get("completed") == "True" and h2.get("stateOk") == "True" and h2.get("validated") == "True")

    # 5. Optional fresh tabs_full.py check
    if post_tf_path is not None:
        tf, err = parse_tf(post_tf_path)
        inv = plan["inventory"]
        chk.ok("fresh post-recovery tabs_full complete, flat, 0 working orders, unchanged history & cash",
               tf is not None and not tf["nonterm"] and not tf["pos"]
               and len(tf["orders"]) == inv["expected_orders"]
               and len(tf["execs"]) == inv["expected_execs"]
               and sorted(o.get("ID", "") for o in tf["orders"]) == inv["order_ids"]
               and sorted(x.get("ID", "") for x in tf["execs"]) == inv["exec_ids"]
               and tf["cash"] == final_cash_d,
               err or (tf and (len(tf["nonterm"]), len(tf["pos"]), len(tf["orders"]), len(tf["execs"]), str(tf["cash"]))))

    # 6. Optional M4 / pre-setup row absence check (fp_5_remove_old_check.py)
    if post_rows_path is not None:
        rlines = read_regular_text(post_rows_path).splitlines()
        nonempty_r = [l for l in rlines if l.strip()]
        inv_ok = any(
            re.fullmatch(r"DEMO inventory: \[\(\d+, 'VORB Open', 'MNQ MAR27', False\)\]", l)
            for l in nonempty_r
        )
        chk.ok("row check confirms 270 rows, 0 FastEval50K rows, enabled accounts [], only disabled VORB Open, [exit 0]",
               bool(nonempty_r) and nonempty_r[-1] == "[exit 0]"
               and not any(l.startswith("[job.sh] still running") for l in nonempty_r)
               and "DEMO FastEval50K rows: 0 | rows 270" in nonempty_r
               and "enabled accounts: []" in nonempty_r
               and inv_ok)

    return chk


def verify_candidate_file(plan: dict, record_path: Path) -> CheckLog:
    """Validate a raw local 17-line format-9 replacement file against FastEval50K LoadState() and plan."""
    chk = CheckLog()
    expected = plan["replacement"]
    raw = record_path.read_bytes()
    chk.ok("file has no UTF-8 BOM and ends with LF",
           not raw.startswith(b"\xef\xbb\xbf") and raw.endswith(b"\n"))
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        chk.ok("file is valid UTF-8", False, "invalid UTF-8")
        return chk
    chk.ok("file is valid UTF-8", True)
    lines = re.split(r"\r\n|\r|\n", text)
    if lines and lines[-1] == "":
        lines = lines[:-1]
    chk.ok("file has exactly 17 physical lines with one '=' each and no duplicate keys",
           len(lines) == 17 and all(l.count("=") == 1 and l.index("=") > 0 for l in lines))
    pairs = [l.split("=", 1) for l in lines if l.count("=") == 1]
    keys = [k for k, _ in pairs]
    chk.ok("file keys match canonical 17-key FastEval50K order", tuple(keys) == KEYS17, keys)
    rec = dict(pairs)
    acct = rec.get("account", "")
    safe_stem = "".join(ch if ch.isalnum() else "_" for ch in acct)
    chk.ok("account field is non-blank, non-numeric, and matches filename stem",
           bool(acct) and not acct.isdigit() and record_path.stem == safe_stem
           and not any(c in acct for c in "=\r\n"))
    for k in KEYS16:
        if k in ("confirmedProfit", "modelProfit", "dayPnl"):
            ad, ed = strict_state_dec(rec.get(k)), dec(expected[k])
            chk.ok(f"field {k} valid C# StateNumber and exact match ({expected[k]})",
                   ad is not None and ed is not None and ad == ed, rec.get(k))
        else:
            chk.ok(f"field {k}={expected[k]!r}", rec.get(k) == expected[k], rec.get(k))
    return chk


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Offline FastEval50K post-calibration record recovery verifier.")
    sub = p.add_subparsers(dest="cmd", required=True)

    def add_cal_args(sp: argparse.ArgumentParser) -> None:
        sp.add_argument("--cal-run", type=Path, help="Calibration run folder (B7 output, e.g. bot/cal_fe/run_20261217)")
        sp.add_argument("--cal-reconcile", type=Path, help="Full CAL reconciliation receipt (optional if resolvable from morning_reconcile_*.txt)")
        sp.add_argument("--cal-evidence-dir", type=Path, help="Directory holding the CAL receipt named by morning_reconcile_*.txt (default: --cal-run)")
        sp.add_argument("--b8-report", type=Path, help="B8 evidence review report containing RESULT: FEE MODEL VERIFIED: ...")
        sp.add_argument("--verified-rt", help="B8 VerifiedRoundTurn (if --b8-report omitted, or to cross-check)")
        sp.add_argument("--cash-only", help="B8 CashOnlyEntryPerMicro (-1 if execution-reported)")
        sp.add_argument("--cost", help="B8 CostPerMicro (normally 2)")
        sp.add_argument("--next-day", default="2026-12-21", help="Next trading date for BeginDay rollover preview (default: 2026-12-21)")

    p_plan = sub.add_parser("plan", help="Compute and cross-check replacement record from B7/B8 evidence.")
    add_cal_args(p_plan)
    p_plan.add_argument("--out-json", type=Path, help="Write masked expected_replacement.json (only if all checks pass)")

    p_ver = sub.add_parser("verify", help="Verify fresh post-recovery masked state_read.ps1 output.")
    add_cal_args(p_ver)
    p_ver.add_argument("--expected", type=Path, help="Path to expected_replacement.json from 'plan'")
    p_ver.add_argument("--post-sr", type=Path, required=True, help="Fresh masked state_read.ps1 output taken after replacement")
    p_ver.add_argument("--post-tf", type=Path, help="Optional fresh masked tabs_full.py output taken after replacement")
    p_ver.add_argument("--post-rows", type=Path, help="Optional masked fp_5_remove_old_check.py output (M4 / pre-setup)")
    p_ver.add_argument("--allow-manual-present", action="store_true", help="Intermediate emergency check before section 6 switch release")

    p_file = sub.add_parser("verify-file", help="Verify a local 17-line replacement .txt file offline.")
    p_file.add_argument("--expected", type=Path, required=True, help="Path to expected_replacement.json from 'plan'")
    p_file.add_argument("--record-file", type=Path, required=True, help="Path to candidate <stem>.txt file")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.cmd == "plan":
            if args.cal_run is None:
                print("ERROR: --cal-run is required", file=sys.stderr)
                return 2
            chk, plan = compute_plan(
                args.cal_run,
                args.cal_reconcile,
                args.cal_evidence_dir,
                args.b8_report,
                args.verified_rt,
                args.cash_only,
                args.cost,
                args.next_day,
            )
            print(chk.render("PLAN"))
            if chk.passed and plan is not None:
                print("EXPECTED_REPLACEMENT (preserve real account= locally on a7-max):")
                for k in KEYS17:
                    val = "<LOCAL_UNMASKED_DEMO_ACCOUNT>" if k == "account" else plan["replacement"][k]
                    print(f"  {k}={val}")
                rp = plan["rollover_preview"]
                print(
                    f"NEXT_SESSION_PREVIEW ({rp['from_day']} -> {rp['to_day']}): "
                    f"floor={rp['floor']} confirmedProfit={rp['confirmedProfit']} "
                    f"modelProfit={rp['modelProfit']} dayPnl={rp['dayPnl']} "
                    f"room={rp['room']} status={rp['liveStatus']}"
                )
                if args.out_json is not None:
                    args.out_json.write_text(json.dumps(plan, indent=2, sort_keys=True) + "\n", encoding="utf-8")
                    print(f"WROTE_PLAN: {mask_text(str(args.out_json))}")
            return 0 if chk.passed else 1

        if args.cmd == "verify":
            if args.expected is not None:
                plan = json.loads(read_regular_text(args.expected), object_pairs_hook=unique_object)
            elif args.cal_run is not None:
                pchk, plan = compute_plan(
                    args.cal_run,
                    args.cal_reconcile,
                    args.cal_evidence_dir,
                    args.b8_report,
                    args.verified_rt,
                    args.cash_only,
                    args.cost,
                    args.next_day,
                )
                if not pchk.passed or plan is None:
                    print(pchk.render("PLAN"))
                    return 1
            else:
                print("ERROR: supply either --expected or --cal-run", file=sys.stderr)
                return 2
            chk = verify_post_sr(plan, args.post_sr, args.allow_manual_present, args.post_tf, args.post_rows)
            print(chk.render("RECORD_RECOVERY"))
            return 0 if chk.passed else 1

        if args.cmd == "verify-file":
            plan = json.loads(read_regular_text(args.expected), object_pairs_hook=unique_object)
            chk = verify_candidate_file(plan, args.record_file)
            print(chk.render("RECORD_FILE"))
            return 0 if chk.passed else 1
    except Exception as exc:
        print("ERROR: " + mask_text(str(exc)), file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    sys.exit(main())
