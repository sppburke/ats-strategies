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
from collections import namedtuple
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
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
CHECK_MODES = VALID_SLOTS + ("evidence",)
STAGE2_REOPEN_CT = datetime(2026, 12, 22, 17)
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
COMMISSION_HOLD = ("HOLD: commission unverified, reconcile calibration trade and cash manually "
                   "(no new entries until restart)")
SLOT_BOUNDARY = {"morning": (8, 30), "night": (8, 30), "open": (11, 15),
                 "midday": (14, 30), "close": (15, 35)}
TERMINAL_ORDER_STATES = {"Cancelled", "Filled", "Rejected"}
TRADE_EVENTS = ("submitting ", "entry return ", "execution ", "applied ", "retired ", "closed ",
                "cash expected ", "cash observed ", "cash confirmed ", "order ", "FPX", "pending ",
                "retaining account evidence ", "cancellation requested for remaining ")
Order = namedtuple("Order", "oid name link action status qty filled stop limit oco")
Fill = namedtuple("Fill", "eid oid name action link qty price fee time")
TRAILING = 2000.0
FLOOR_LOCK = 100.0
FIRM_PASS_PROFIT = 3000.0
DEAD_ROOM = 60.0
ABANDON_BELOW_ROOM = 1000.0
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
APPLIED_RE = re.compile(r"applied (\S+) on (\S+), entry qty (\d+), closed (\d+), remaining (\d+)")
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
UNVERIFIED_RE = re.compile(EXPECTED_RE.pattern.replace(MONEY, "(NaN)", 1))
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
        "slot boundary",
        "orphan trade event",
        "order evidence",
        "unpaired order",
        "temporary ID conflicts with terminal order",
        "temporary ID conflicts with execution",
        "temporary bracket ID reused",
        "temporary bracket fill",
        "temporary bracket state",
        "competing temporary bracket IDs",
        "temporary bracket after final",
        "ambiguous bracket provider",
        "missing bracket provider",
        "bracket filled before switch",
        "bracket provider state",
        "bracket parent",
        "bracket action",
        "bracket quantity",
        "bracket terms",
        "bracket OCO",
        "duplicate order return",
        "missing or ambiguous terminal order",
        "ambiguous temporary order IDs",
        "temporary ID reused or inconsistent evidence",
        "execution before temporary return",
        "inconsistent retained order ID",
        "malformed order callback",
        "final order ID used for another name",
        "conflicting or earlier final order ID",
        "temporary ID missing later final order",
        "entry return mismatch",
        "FPX return mismatch",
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
        "cash fill ambiguity",
        "cash posting order",
        "cash outside fill window",
        "cash component credit or repeat",
        "cash settlement mismatch",
        "cash burst split",
        "cash burst incomplete or duplicated",
        "cash burst fee mismatch",
        "incomplete entry debit at dispatch",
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


BRACKETS = ("Stop loss", "Profit target")
RETAINED = re.compile(r"retaining account evidence (.+?) (\S*) (\w+) filled (\d+)")
BRACKET_WAIT = re.compile(r"(?:waiting:|exit \([^()]+\) waiting for) unresolved account evidence "
                          r"(Stop loss|Profit target) (\S+) "
                          r"(\w+) filled (\d+), reconcile order identity and executions")
PROVIDER_STATES = ("Submitted", "Accepted", "Working")
BracketEvent = Order


def bracket_aliases(lines, issue, inventory, reserved):
    """Prove each switch within one submission, checking ID ownership across the run."""
    notes = {}
    observations = {}
    execution_ids = set()
    callbacks = {}
    executions = {}
    submissions = {}
    first_seen = {}
    filled_early = set()
    incompatible = set()
    scope = None
    for pos, line in enumerate(lines):
        text = line[24:]
        if text.startswith(("retired ", "recovery marker")):
            scope = None
        submit = SUBMIT_RE.fullmatch(text)
        if submit:
            scope = pos
            submissions[scope] = submit
        note = RETAINED.fullmatch(text)
        wait = BRACKET_WAIT.fullmatch(text)
        evidence = note or wait
        if evidence and evidence[1] in BRACKETS:
            first_seen.setdefault(evidence[2], pos)
            if evidence[2] not in callbacks.get((scope, evidence[1]), {}):
                if int(evidence[4]):
                    filled_early.add(evidence[2])
                if evidence[3] not in PROVIDER_STATES:
                    incompatible.add(evidence[2])
            # A waiting diagnostic can only echo an already retained temporary leg.
            if not evidence[2].isdigit() and re.fullmatch(r"[0-9a-f]{32}", evidence[2]):
                if note:
                    notes.setdefault(note[2], (scope, note[1], pos))
                elif evidence[2] not in notes:
                    issue("unpaired order")
        match = ORDER_RE.fullmatch(text)
        event = None
        if match:
            first_seen.setdefault(match[1], pos)
            if match[2] in BRACKETS and match[1]:
                event = BracketEvent(match[1], match[2], match[3], match[4], match[5], int(match[6]),
                                     int(match[7]), float(match[8]), float(match[9]), match.groups()[-2])
                callbacks.setdefault((scope, event.name), {}).setdefault(event.oid, event)
            if match[5] in TERMINAL_ORDER_STATES:
                reserved.add(match[1])
                if event:
                    inventory[event.oid] = (event.name, event.oco)
        execution = EXEC_RE.fullmatch(text)
        if execution:
            first_seen.setdefault(execution[2], pos)
            execution_ids.update(execution.group(1, 2))
            if execution[3] in BRACKETS and execution[2] not in callbacks.get((scope, execution[3]), {}):
                filled_early.add(execution[2])
            if scope is not None and execution[3] == submissions[scope][2] and not execution[7]:
                executions.setdefault(scope, {})[execution[1]] = (int(execution[5]), float(execution[6]))
        # Include references outside the reservation and outside order callbacks.
        for token in re.findall(r"\b[0-9a-f]{32}\b", text):
            observations.setdefault(token, []).append((scope, pos, note, wait, event))

    aliases = {}
    for temp, (owner, name, start) in notes.items():
        if temp in reserved:
            issue("temporary ID conflicts with terminal order")
            continue
        if temp in execution_ids:
            issue("temporary ID conflicts with execution")
            continue
        if owner is None:
            issue("unpaired order")
            continue
        early = []
        retained_states = set()
        mentions = observations[temp]
        for trade, index, retained, waiting, callback in mentions:
            if trade != owner:
                issue("temporary bracket ID reused")
                break
            if callback and (callback.oid, callback.name) == (temp, name):
                state, filled = callback.status, callback.filled
                early.append(callback)
            elif retained and retained.group(1, 2) == (name, temp):
                state, filled = retained.group(3, 4)
                retained_states.add(state)
            elif waiting and index > start and waiting.group(1, 2) == (name, temp):
                state, filled = waiting.group(3, 4)
            else:
                issue("temporary bracket ID reused")
                break
            if int(filled):
                issue("temporary bracket fill")
                break
            if (index < start or (index == start and state != "Initialized")
                    or state not in ("Initialized", "Submitted")
                    or (waiting and state not in retained_states)):
                issue("temporary bracket state")
                break
        else:
            final = bracket_provider(name, submissions[owner], executions.get(owner, {}),
                                     callbacks.get((owner, name), {}), inventory, early,
                                     first_seen, mentions[0][1], issue)
            if not final:
                continue
            if first_seen[final] <= mentions[-1][1]:
                issue("temporary bracket after final")
            elif final in filled_early:
                issue("bracket filled before switch")
            elif final in incompatible:
                issue("bracket provider state")
            elif final in aliases.values():
                issue("competing temporary bracket IDs")
            else:
                aliases[name, temp] = final
    return aliases


def bracket_mismatch(event, submit, group, lots):
    """The parent submission and its individual execution fix the original terms."""
    signal, side, stop_ticks, target_ticks = submit.group(2, 3, 5, 6)
    direction = int(side)
    if event.link != signal:
        return "bracket parent"
    if event.action != ("Sell" if direction == 1 else "BuyToCover"):
        return "bracket action"
    if group not in lots or (event.oco and event.oco != group):
        return "bracket OCO"
    units, price = lots[group]
    if event.qty != units:
        return "bracket quantity"
    terms = ((price - direction * int(stop_ticks) * .25, 0) if event.name == "Stop loss" else
             (0, price + direction * int(target_ticks) * .25))
    if (event.stop, event.limit) != terms:
        return "bracket terms"


def bracket_provider(name, submit, lots, callbacks, inventory, early, first_seen, start, issue):
    """A bare retained note carries no terms. Never assign it by callback order."""
    # Include even an extra callback absent from inventory or a leg missing its callback.
    candidates = {oid for oid in callbacks if re.fullmatch(r"[0-9]+", oid)}
    candidates.update(oid for oid, (label, group) in inventory.items() if label == name and group in lots)
    later = {oid for oid in candidates if first_seen.get(oid, start + 1) > start}
    if candidates and not later:
        issue("temporary bracket after final")
        return
    if early and len(later) > 1:
        # Only callbacks carrying this temporary ID supply distinguishing terms.
        later = {oid for oid in later if oid not in inventory or all(
            not bracket_mismatch(ev, submit, inventory[oid][1], lots) for ev in early)}
    if len(later) > 1:
        issue("ambiguous bracket provider")
        return
    if not later:
        issue("missing bracket provider")
        return
    final, = later
    if (not re.fullmatch(r"[0-9]{1,31}", final) or final not in callbacks or
            final not in inventory or inventory[final][0] != name):
        issue("missing bracket provider")
        return
    first = callbacks[final]
    if first.filled or first.status in ("Filled", "PartFilled", "Cancelled", "Rejected"):
        issue("bracket filled before switch")
        return
    if first.status not in PROVIDER_STATES:
        issue("bracket provider state")
        return
    if not first.oco or first.oco != inventory[final][1]:
        issue("bracket OCO")
        return
    for observation in early + [first]:
        problem = bracket_mismatch(observation, submit, inventory[final][1], lots)
        if problem:
            issue(problem)
            return
    return final


def submission_aliases(lines, issue):
    """Keep return aliases independent of bracket evidence. Never translate executions or OCO."""
    returns = {}
    for i, line in enumerate(lines):
        m = re.fullmatch(r"(?:entry return (\S+)|(FPX\S+) returned order) (\S*)", line[24:])
        if m:
            returns.setdefault(m[1] or m[2], []).append((i, m[3]))
        elif re.match(r"FPX\S+ returned null\b", line[24:]):
            # A null outcome cannot accompany a second return for this attempt.
            returns.setdefault(line[24:].split()[0], []).append((i, ""))

    aliases = {}
    # Live has terminal callbacks instead of database rows.
    finals = {}
    for line in lines:
        event = ORDER_RE.fullmatch(line[24:])
        if event and event[1] and event[5] in TERMINAL_ORDER_STATES:
            finals.setdefault(event[2], set()).add(event[1])
    for name, outcomes in returns.items():
        if len(outcomes) != 1:
            issue("duplicate order return")
            continue
        start, temp = outcomes[0]
        # A different numeric ID is a mismatch, even if padded to 32 digits.
        if temp.isdigit() or not re.fullmatch(r"[0-9a-f]{32}", temp):
            continue
        matches = finals.get(name, set())
        if len(matches) != 1:
            issue("missing or ambiguous terminal order")
            continue
        final, = matches
        if temp == final:
            continue
        if re.fullmatch(r"[0-9a-f]{32}", final) and not final.isdigit():
            issue("ambiguous temporary order IDs")
            continue

        # Check the whole run, including earlier reservations and repeated callbacks.
        retained = f"retaining account evidence {name} {temp} Initialized filled 0"
        token = re.compile(r"\b" + temp + r"\b")
        observed = seen_final = False
        for i, line in enumerate(lines):
            text = line[24:]
            if i != start and token.search(text):
                if not (start < i and not seen_final and text == retained):
                    issue("temporary ID reused or inconsistent evidence")
                    break
            if text.startswith("execution ") and " order " + final + " " in text:
                if i <= start:
                    issue("execution before temporary return")
                    break
                seen_final = True
            if text.startswith("retaining account evidence " + name + " "):
                if text != retained and not (seen_final and re.fullmatch(
                        r"retaining account evidence " + re.escape(name + " " + final) + r" \w+ filled \d+", text)):
                    issue("inconsistent retained order ID")
                    break
            if not text.startswith("order "):
                continue
            event = ORDER_RE.fullmatch(text)
            if not event:
                issue("malformed order callback")
                break
            oid, label = event[1], event[2]
            if oid == final and label != name:
                issue("final order ID used for another name")
                break
            if label != name or not oid:
                continue
            if oid != final or i <= start:
                issue("conflicting or earlier final order ID")
                break
            observed = seen_final = True
        else:
            if observed:
                aliases[name, temp] = final
            else:
                issue("temporary ID missing later final order")
    aliases.update(bracket_aliases(lines, issue, {}, set()))
    return aliases


def reconcile_orders(tr, need):
    """Use terminal callbacks in this reservation in place of the ordinary evaluator's DB rows."""
    signal = tr["signal"]
    entry_action, exit_action = ("Buy", "Sell") if tr["side"] == 1 else ("SellShort", "BuyToCover")
    orders = {}
    last_event = {}
    blank = []
    for index, o in enumerate(tr["orders"]):
        if not o.oid:
            blank.append((index, o))
            continue
        prev = orders.get(o.oid)
        if prev:
            need(prev.status not in TERMINAL_ORDER_STATES and compatible_order(prev, o), "order evidence")
        orders[o.oid] = o
        last_event[o.oid] = index

    unresolved = sum(o.status not in TERMINAL_ORDER_STATES for o in orders.values())
    for index, event in blank:
        # Never collapse two same-named protective legs. An initially absent ID
        # or OCO is usable only when exactly one identified order fits all terms.
        matches = [o for o in orders.values() if compatible_order(event, o)]
        if (len(matches) != 1 or event.status in TERMINAL_ORDER_STATES
                or last_event[matches[0].oid] <= index):
            unresolved += 1
            need(False, "order evidence")

    for label, retained_id, state, count in tr["retained"]:
        need(any(o.name == label and (not retained_id or o.oid == retained_id) and count <= o.filled
                 and (state not in TERMINAL_ORDER_STATES or (state == o.status and count == o.filled))
                 for o in orders.values()), "unpaired order")

    entries = [o for o in orders.values() if o.name == signal]
    need(len(entries) == 1, "order evidence")
    if len(entries) == 1:
        entry = entries[0]
        need(entry.qty == tr["qty_req"] and not entry.oco, "order evidence")
        need(len(tr["returns"]) == 1, "entry return mismatch")
        for index, returned in tr["returns"]:
            need(returned == entry.oid or (not returned and last_event[entry.oid] >= index), "entry return mismatch")

    for name, returned in tr["exit_returns"]:
        matches = [o for o in orders.values() if o.name == name]
        need(len(matches) == 1 and matches[0].oid == returned, "FPX return mismatch")

    fills = tr["execs"]
    entry_fills = {x.eid: x for x in fills if not x.link}
    for x in fills:
        o = orders.get(x.oid)
        need(o and (o.name, o.action, o.link) == (x.name, x.action, x.link), "order evidence")
        if x.link:
            need(sum(-f.qty if f.link else f.qty for f in fills if f.time <= x.time) >= 0,
                 "record inconsistent")
    for o in orders.values():
        filled = sum(x.qty for x in fills if x.oid == o.oid)
        need(o.filled == filled and 0 <= filled <= o.qty and
             o.status == ("Filled" if filled == o.qty else "Cancelled"), "order evidence")
        if o.name == signal:
            need(not o.link and o.action == entry_action, "order evidence")
        else:
            need(o.link == signal and o.action == exit_action, "order evidence")
            if o.name in ("Stop loss", "Profit target"):
                need(o.oco in entry_fills and o.qty <= entry_fills[o.oco].qty, "order evidence")
            else:
                need(not o.oco and re.fullmatch(r"FPX[1-9]\d*_" + signal, o.name), "order evidence")
    for eid in entry_fills:
        pair = [o for o in orders.values() if o.oco == eid]
        need(len(pair) == 2 and {o.name for o in pair} == {"Stop loss", "Profit target"}
             and sum(o.filled > 0 for o in pair) <= 1, "order evidence")
    return unresolved


def close_agrees(trade, quantity, paid, received, closing_model, closing_daily, day):
    if not trade["closed"] or not trade["applied"] or quantity <= 0:
        return False
    direction, units, entry, exit_price, closer, total, day_total, date_text = trade["closed"]
    return (direction == ("long" if trade["side"] == 1 else "short")
            and closer == next(reversed(trade["applied"].values())).name
            and int(units) == quantity
            and same(entry, paid / quantity, 1e-6)
            and same(exit_price, received / quantity, 1e-6)
            and same(total, closing_model) and same(day_total, closing_daily) and date_text == day)


def compatible_order(old, new):
    protective = old.name in ("Stop loss", "Profit target")
    return ((old.name, old.link, old.action, old.stop, old.limit) ==
            (new.name, new.link, new.action, new.stop, new.limit)
            and (not old.oco or old.oco == new.oco) and old.filled <= new.filled
            and (old.qty >= new.qty if protective else old.qty == new.qty))


# Keep all seven digits of the NT timestamps for v45's inclusive 5 ms window.
CashEvent = namedtuple("CashEvent", "amount ticks row")
Dispatch = namedtuple("Dispatch", "kind ticks row filled")
BURST_TICKS = 50_000
FILL_WINDOW_TICKS = 20_000_000  # 2 seconds from the fill, independently of burst width


def cash_ticks(instant, stamp):
    fraction = re.search(r"\.(\d+)", stamp)
    digits = fraction[1] if fraction else ""
    if instant is None or len(digits) > 7:
        return None
    if instant.tzinfo is None:
        instant = instant.replace(tzinfo=CT)
    delta = instant.astimezone(timezone.utc) - datetime(1970, 1, 1, tzinfo=timezone.utc)
    return (delta.days * 86400 + delta.seconds) * 10_000_000 + int(digits.ljust(7, "0"))


def log_ticks(line):
    return cash_ticks(line_ts(line), line[:23])


def posting_amount(raw):
    """Only CashValue uses round-trip doubles. Recognize an adjacent double
    to a whole cent in shortest or 17-digit round-trip form, never a cent band.
    """
    amount = Decimal(raw)
    if amount.as_tuple().exponent >= -2 or not -3 <= amount.adjusted() <= 12:
        return amount
    cents = amount.quantize(Decimal(".01"))
    base = float(cents)
    candidate = float(amount)
    if (candidate in (math.nextafter(base, -math.inf), math.nextafter(base, math.inf))
            and amount in (Decimal(str(candidate)), Decimal(format(candidate, ".17g")),
                           Decimal.from_float(candidate))):
        return cents
    return amount


def record_dispatch(trade, kind, stamp, row):
    if not any(execution.link for execution in trade["execs"]):
        filled_units = sum(entry.qty for entry in trade["execs"])
        trade["dispatches"].append(Dispatch(kind, log_ticks(stamp), row, filled_units))


def dispatch_agrees(actions, debits, initial, pinned_rate):
    # The queued cash log can be flushed after dispatch. At the same local
    # millisecond only log order distinguishes a posting from the action.
    for action in actions:
        prior = [debit.amount for debit in debits
                 if (debit.ticks // 10_000, debit.row) < (action.ticks // 10_000, action.row)]
        if len(prior) < 2:
            continue
        if pinned_rate is None:
            # Legacy two-burst reads can still prove ordering. Never use the
            # banner to price a partial debit. Require the entire entry burst.
            if not action.filled or len(prior) != len(debits):
                return False
        elif abs(initial - prior[-1] - pinned_rate * action.filled / 2) > Decimal(".005"):
            return False
    return True


def cash_components(reservation, events, first_seq, last_seq, opening, pnl, rate, end_row, pinned_rate=None):
    """One fill per side. Only verified split entries can settle with one net exit."""
    fills = reservation["execs"]
    if (len(fills) != 2 or fills[0].link or fills[1].link != reservation["signal"]
            or fills[0].qty != fills[1].qty or fills[0].qty <= 0 or any(f.fee != 0 for f in fills)
            or (rate is None and fills[0].qty != 1)):
        return None, "cash fill ambiguity"
    (entry_row, entry_tick), (exit_row, exit_tick) = reservation["fill_points"]
    boundary = int(reservation["expected"][-1])
    if (entry_tick is None or exit_tick is None or entry_tick >= exit_tick
            or not 0 <= first_seq < boundary < last_seq <= len(events)):
        return None, "cash fill ambiguity"

    initial = prior = Decimal(str(opening))
    gross_amount = Decimal(str(pnl))
    previous_tick = 0
    bursts = [[], []]
    entry_debits = []
    combined_exit = rate is not None and last_seq == boundary + 1
    starts = [None, None]
    for number in range(first_seq + 1, last_seq + 1):
        event = events.get(number)
        if event is None or event.ticks is None or event.ticks < previous_tick:
            return None, "cash posting order"
        exiting = number > boundary
        fill_tick = exit_tick if exiting else entry_tick
        if not ((exit_row < event.row < end_row if exiting else entry_row < event.row < exit_row)
                and (exiting or event.ticks < exit_tick)
                and fill_tick <= event.ticks <= fill_tick + FILL_WINDOW_TICKS):
            return None, "cash outside fill window"
        previous_tick = event.ticks
        movement = event.amount - prior
        prior = event.amount
        if combined_exit and number == last_seq:
            if pinned_rate != rate or rate <= 0:
                return None, "build or settings mismatch"
            full_fee = pinned_rate * fills[0].qty
            if event.row >= reservation["observed_row"] or prior != initial + gross_amount - full_fee:
                return None, "cash settlement mismatch"
            break
        if number == last_seq and gross_amount:
            if movement != gross_amount:
                return None, "cash settlement mismatch"
            break
        if movement >= 0 or prior <= 0:
            return None, "cash component credit or repeat"
        if starts[exiting] is None:
            starts[exiting] = event.ticks
        if event.ticks - starts[exiting] > BURST_TICKS:
            return None, "cash burst split"
        bursts[exiting].append(-movement)
        if not exiting:
            entry_debits.append(event)

    # Without a pin, totals alone cannot distinguish two truncated prefixes.
    # Require the evidenced four-component shape on both sides, never its amounts.
    entry_parts, exit_parts = bursts
    if rate is None:
        if len(entry_parts) != 4 or entry_parts != exit_parts:
            return None, "cash burst incomplete or duplicated"
    elif len(entry_parts) < 2 or (not combined_exit and len(entry_parts) != len(exit_parts)):
        return None, "cash burst incomplete or duplicated"
    per_side = sum(entry_parts)
    if ((not combined_exit and per_side != sum(exit_parts)) or
            (rate is not None and 2 * per_side != rate * fills[0].qty)):
        return None, "cash burst fee mismatch"
    # Check dispatch only against a reconciled entry. Preserve the primary
    # burst diagnostic if the full posting history itself was inconsistent.
    if rate is not None and not dispatch_agrees(reservation["dispatches"], entry_debits, initial, pinned_rate):
        return None, "incomplete entry debit at dispatch"
    return per_side, None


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

    raw_abandon = getattr(args, "expected_abandon_room", None)
    if raw_abandon is not None:
        if not (isinstance(raw_abandon, (int, float)) and math.isfinite(raw_abandon) and raw_abandon >= DEAD_ROOM):
            add("build or settings mismatch")
            abandon_room = ABANDON_BELOW_ROOM
        else:
            abandon_room = float(raw_abandon)
    else:
        abandon_room = 300.0 if args.expected_build == "v46" else ABANDON_BELOW_ROOM

    stage2_reopen = STAGE2_REOPEN_CT
    stage2_custom = False
    stage2_valid = True
    raw_reopen = getattr(args, "stage2_reopen_ct", None)
    if raw_reopen is not None and raw_reopen != "":
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2})?", str(raw_reopen)):
            add("build or settings mismatch")
            stage2_valid = False
        else:
            try:
                stage2_reopen = datetime.fromisoformat(str(raw_reopen))
                stage2_custom = True
            except ValueError:
                add("build or settings mismatch")
                stage2_valid = False
    elif raw_reopen == "" and getattr(args, "_stage2_reopen_explicit", False):
        add("build or settings mismatch")
        stage2_valid = False

    def check_status(profit, floor, status, new_day=False):
        # NextStatus checks the pass and floor thresholds at every confirmation.
        # Low room matters only when BeginDay makes its decision.
        room = profit - floor
        if args.bot == "FastEval50K" and profit >= FIRM_PASS_PROFIT - 1e-6:
            need(status == "PASSED", "record inconsistent")
        elif profit <= floor:
            need(status == "FAILED", "floor breached")
        elif new_day and args.bot == "FastFunded50K" and room < STUCK_ROOM:
            need(status == "STUCK", "funded room")
        elif new_day and args.bot == "FastEval50K" and room < DEAD_ROOM:
            need(status == "FAILED", "record inconsistent")
        elif new_day and args.bot == "FastEval50K" and room < abandon_room:
            need(status == "REPLACE", "record inconsistent")
        elif status == "PASSED" or (new_day and status in ("STUCK", "FAILED", "REPLACE")):
            add("record inconsistent")

    if args.now_utc:
        local_now_utc = parse_utc(args.now_utc)
        if local_now_utc is None:
            raise ValueError("invalid --now-utc")
    else:
        local_now_utc = datetime.now(timezone.utc)
    local_now_ct = local_now_utc.astimezone(CT).replace(tzinfo=None)
    local_trading_day = trading_day_ct(local_now_ct)
    on_demand = args.slot == "evidence"
    if on_demand:
        if args.expected_build == "v46" and not stage2_custom:
            add("build or settings mismatch")
        elif stage2_valid:
            if stage2_custom:
                need(local_now_ct > stage2_reopen and trading_day_ct(local_now_ct) == trading_day_ct(stage2_reopen),
                     "slot boundary")
            else:
                need(local_now_ct.date() == stage2_reopen.date() and local_now_ct > stage2_reopen,
                     "slot boundary")
        need(args.bot == "FastEval50K" and args.expected_build in ("v45", "v46")
             and args.expected_max_micros == 1 and args.expected_verified_fee == -1
             and args.expected_start_balance is not None and args.expected_cost_per_micro == 2
             and args.expected_source_sha256 and args.expected_dll_sha256 and args.expected_mvid
             and not args.expected_status and not args.expected_hold, "build or settings mismatch")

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
    need(kv.get("id.drill") == "0", "manual or drill")

    # Load previous private run state if --run-dir provided
    prev_state = None
    prev_logs = []
    if args.run_dir and not on_demand:
        run_dir = Path(args.run_dir)
        state_file = run_dir / "state.json"
        masked_log_file = run_dir / "masked_log.txt"
        if any(p.exists() or p.is_symlink() for p in (state_file, masked_log_file)):
            try:
                if not all(p.is_file() and not p.is_symlink() for p in (state_file, masked_log_file)):
                    raise ValueError()
                prev_state = json.loads(state_file.read_text(encoding="utf-8"))
                raw_prev = masked_log_file.read_bytes()
                prev_logs = raw_prev.decode("utf-8").splitlines()
                if not (prev_state["bot"] == args.bot and len(prev_logs) == prev_state["log_lines"] > 0
                        and hashlib.sha256(raw_prev).hexdigest() == prev_state["masked_log_sha256"]
                        and re.fullmatch(SHA256_RE, prev_state["log_all_lines_sha256"])
                        and re.fullmatch(SHA256_RE, prev_state["run_sha256"])
                        and parse_utc(prev_state["last_audit_utc"])):
                    raise ValueError()
            except (OSError, ValueError, KeyError, TypeError):
                add("log history changed")
                evidence["verdict"] = "ATTENTION"
                return evidence, None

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
    held_samples = []
    if not hb_missing:
        for prefix in ("hb1.", "hb2."):
            keys = {k[len(prefix):] for k in kv if k.startswith(prefix)}
            need(keys - {"sha256", "ageSeconds"} == HB_ALL, "heartbeat flags")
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
                need(all(h[k] in ("True", "False") for k in HB_FLAGS), "heartbeat flags")
                held_samples.append(h["held"])
                need(h["completed"] == "True" and h["stateOk"] == "True" and h["validated"] == "True", "heartbeat flags")
                if h["manualHold"] == "True":
                    add("manual HOLD")
                if h["recoveryRequired"] == "True":
                    add("recovery required")

            if len(audits) == 2:
                need(audits[0][1] < audits[1][0], "heartbeat stalled")
                # Require a fresh post-boundary audit of this trading date. The
                # Sunday night timer watches startup at the preceding 17:00 reopen.
                day = datetime.fromisoformat(vps_day)
                if on_demand:
                    boundary = stage2_reopen
                    need(vps_day == trading_day_ct(boundary), "slot boundary")
                else:
                    hour, minute = SLOT_BOUNDARY[args.slot]
                    boundary = day.replace(hour=hour, minute=minute)
                    if (args.slot == "night" and args.bot == "FastEval50K"
                            and local_now_ct.weekday() == 6 and local_now_ct.hour >= 17):
                        boundary = day - timedelta(hours=7)
                audit_ct = audits[-1][1].astimezone(CT).replace(tzinfo=None)
                need(day.weekday() < 5 and boundary < audit_ct and trading_day_ct(audit_ct) == vps_day,
                     "slot boundary")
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
        need(bool(re.fullmatch(SHA256_RE, kv.get("log.all_lines_sha256", ""))), "log history changed")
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
                if prev_state:
                    # No raw prefix digest at offset zero. Only an unchanged
                    # whole log can prove continuity with an existing pin.
                    need(full_logs == prev_logs and
                         kv.get("log.all_lines_sha256") == prev_state["log_all_lines_sha256"],
                         "log history changed")
                    prev_lines_count = len(prev_logs)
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
    manual_count = sum(c_mn(l) for l in full_logs)
    need(parse_frac(kv.get("id.manual")) == (manual_count, manual_count), "identity mismatch")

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
    need(len(pre) == 3 and pre[0].startswith("session close enabled=")
         and pre[1].startswith("trading hours ") and build_m is not None, "build or settings mismatch")
    if build_m:
        if args.expected_build:
            need(build_m.group(1) == args.expected_build, "build or settings mismatch")
        if args.expected_mvid:
            need(build_m.group(2).lower() == args.expected_mvid.lower(), "build or settings mismatch")
    # R155 (ordinary kits, 16 Dec): a second build line during the current run means another instance.
    need(not any(l[24:].startswith(args.bot + " v") for l in segment), "build or settings mismatch")

    s1_lines = [p for p in pre if p.startswith("session close enabled=")]
    s2_lines = [p for p in pre if p.startswith("trading hours ")]
    verified_fee = None
    unknown_fee = False
    component_rate = None
    pinned_turn = (Decimal(str(args.expected_verified_fee))
                   if args.expected_verified_fee is not None else None)
    need(len(s1_lines) == 1 and len(s2_lines) == 1, "build or settings mismatch")
    if len(s1_lines) == 1:
        m_s1 = re.fullmatch(
            r"session close enabled=True, seconds=(\d+), tick=0\.25, point value=2, fees per micro=(.+)",
            s1_lines[0],
        )
        need(m_s1 is not None and m_s1.group(1) == "30", "build or settings mismatch")
        if m_s1:
            fee_str = m_s1.group(2)
            unknown_fee = fee_str == "unknown, first fill requires reconciliation"
            if not unknown_fee:
                verified_fee = finite_float(fee_str)
                if verified_fee is not None:
                    component_rate = Decimal(fee_str)
                need(verified_fee is not None and verified_fee >= 0, "build or settings mismatch")
                if args.expected_verified_fee is not None:
                    need(same(verified_fee, args.expected_verified_fee, 1e-9), "build or settings mismatch")
            elif args.expected_verified_fee is not None and args.expected_verified_fee >= 0:
                add("build or settings mismatch")
    max_micros = 0
    if len(s2_lines) == 1:
        m_s2 = re.fullmatch(
            r"trading hours .+US Index Futures ETH.+, cash sessions (\d+), ranges (\d+), MaxMicros (\d+), quantity Strategy, brackets PerEntryExecution",
            s2_lines[0],
        )
        need(
            m_s2 is not None and int(m_s2.group(1)) >= 120 and int(m_s2.group(2)) >= 10,
            "build or settings mismatch",
        )
        if m_s2:
            max_micros = int(m_s2.group(3))
            need(max_micros > 0, "build or settings mismatch")
            if args.expected_max_micros is not None:
                need(max_micros == args.expected_max_micros, "build or settings mismatch")
    need(
        not any(p.startswith("warning: ") for p in pre),
        "build or settings mismatch",
    )

    # Startup and live-on checks
    contract = re.escape(g_su(segment[0]).group(1))
    need(
        re.fullmatch(
            r"startup LIVE MNQ " + contract + r", run="
            + re.escape(rid)
            + r", stateOk=True, orders and prices connected=True, flat=True, recovery required=False ",
            segment[0][24:],
        )
        is not None,
        "build or settings mismatch",
    )

    live_lines = [l[24:] for l in segment if l[24:].startswith("live on ")]
    startup_lines = [l[24:] for l in full_logs[start_idx:watchdog_idx]]
    startup_sessions = [SESSION_RE.fullmatch(l) for l in startup_lines if l.startswith("session ")]
    expected_mode_text = "evaluation" if args.bot == "FastEval50K" else "funded 11"
    live_m = (
        re.fullmatch(
            r"live on MNQ " + contract + r", start "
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
        and live_lines[0] in startup_lines
        and len(startup_sessions) == 1 and startup_sessions[0] is not None
        and live_m.group(3) == startup_sessions[0].group(7)
        and live_m.group(3) in ("trading", args.expected_status)
        and finite_float(live_m.group(2)) is not None
        and float(live_m.group(2)) > 0
        and (start_val is None or same(live_m.group(1), start_val)),
        "build or settings mismatch",
    )

    # Chronology
    su_ts = line_ts(full_logs[start_idx])
    wd_ts = line_ts(full_logs[watchdog_idx])
    if on_demand:
        need(su_ts >= stage2_reopen, "slot boundary")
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

    if args.expected_hold and not unknown_fee:
        need(args.expected_hold == "commission unverified" and hold_lines == [COMMISSION_HOLD]
             and held_samples == ["True", "True"], "HOLD")
    else:
        need(not hold_lines and "True" not in held_samples, "HOLD")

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
    cash_events = {}
    last_cash_tick = None
    for cash_row, line in enumerate(segment):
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
                posting_tick = cash_ticks(utc_dt, m[3])
                need(posting_tick is not None and (last_cash_tick is None or posting_tick >= last_cash_tick),
                     "cash posting order")
                last_cash_tick = posting_tick
                if val_f is not None:
                    posts[seq_i] = val_f
                    cash_events[seq_i] = CashEvent(posting_amount(m[2]), posting_tick, cash_row)

    # Track order states, executions, exposure, reservations, and accounting
    aliases = submission_aliases(segment, add)
    working_orders = 0
    seen_terminal = set()
    seen_execs = {}
    used_orders = set()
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
    close_pending = None
    expect_reminder = None
    last_session_avail = None
    trades_count = 0
    reservation_count = 0
    submission_count = 0
    measured_fee = None
    component_seen = False
    previous_trade_tick = None
    tolerance_ticks = int(TOL.total_seconds() * 10_000_000)

    for ledger_row, line in enumerate(segment):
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

        if low(line).startswith("signedstrategy"):
            latest_exposure = line
            if not re.fullmatch(EXPO_FLAT, line) and active_trade is None:
                add("open position")
            if re.fullmatch(EXPO_FLAT, line):
                open_obstacle_pos = False

        if txt.startswith("account obstacle: position "):
            open_obstacle_pos = True
        elif txt.startswith("account obstacle: unresolved order "):
            open_obstacle_ord = True

        # Like the ordinary ledger, allow only exact execution repeats and
        # identical identified terminal callbacks outside the reservation.
        if txt.startswith("duplicate execution "):
            need(txt.removeprefix("duplicate execution ") in seen_execs, "orphan trade event")
            continue
        if txt.startswith("order "):
            m = ORDER_RE.fullmatch(txt)
            if not m:
                add("log grammar")
                continue
            oid, name, link, action, status, qty, filled, stop, limit, error, oco, _ = m.groups()
            if status == "Rejected" or error != "NoError":
                add("order rejected")
            if name in BRACKETS:
                oid = aliases.get((name, oid), oid)
            event = Order(oid, name, link, action, status, int(qty), int(filled), float(stop), float(limit), oco)
            if oid and status in TERMINAL_ORDER_STATES:
                if event in seen_terminal:
                    continue
                seen_terminal.add(event)
            need(0 <= event.filled <= event.qty and event.qty > 0 and oid not in used_orders, "order evidence")
            if active_trade is not None:
                active_trade["orders"].append(event)

        if txt.startswith("execution "):
            m = EXEC_RE.fullmatch(txt)
            if not m:
                add("log grammar")
                continue
            eid, oid, name, action, qty, price, link, when, fee = m.groups()
            if eid in seen_execs:
                need(seen_execs[eid] == txt, "record inconsistent")
                continue
            seen_execs[eid] = txt
            dt = datetime.fromisoformat(when.replace("Z", "+00:00"))
            if dt.tzinfo:
                dt = dt.astimezone(CT).replace(tzinfo=None)
            fill = Fill(eid, oid, name, action, link, int(qty), float(price), float(fee), dt)
            need(fill.qty > 0 and math.isfinite(fill.price) and fill.price > 0
                 and math.isfinite(fill.fee) and fill.fee >= 0, "record inconsistent")
            net_signed_qty += fill.qty if action in ("Buy", "BuyToCover") else -fill.qty
            if active_trade is not None:
                need(active_trade["expected"] is None, "record inconsistent")
                active_trade["execs"].append(fill)
                execution_tick = cash_ticks(dt, when)
                submitted_tick = active_trade["submitted_tick"]
                callback_tick = log_ticks(line)
                need(submitted_tick is not None and submitted_tick <= callback_tick
                     and execution_tick is not None
                     and submitted_tick - tolerance_ticks <= execution_tick <= callback_tick + tolerance_ticks
                     and (previous_trade_tick is None or execution_tick > previous_trade_tick),
                     "cash outside fill window")
                active_trade["fill_points"].append((ledger_row, execution_tick))

        if txt.startswith(TRADE_EVENTS):
            if active_trade is None:
                add("orphan trade event")
                continue
            if not txt.startswith("submitting "):
                need(active_trade["side"] is not None, "open reservation")

        if txt.startswith("prior confirmed close"):
            m = PRIOR_CLOSE_RE.fullmatch(txt)
            if not m or active_trade is not None or close_pending:
                add("record inconsistent")
            else:
                close_pending = m.groups()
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
                new_day = bool(close_pending) or (not sessions and args.bot == "FastFunded50K")
                check_status(scash - start_val, sfl, sstat, new_day)
                if close_pending:
                    pday, pprof = close_pending
                    need(pday < sday and same(pprof, scash - start_val)
                         and sfl + .005001 >= min(float(pprof) - TRAILING, FLOOR_LOCK),
                         "record inconsistent")
            if not sessions:
                balance = scash
                model = smod
                floor = sfl
                daily = sdp
                cur_day = sday
                sessions.append(sday)
                close_pending = None
            elif sday != sessions[-1]:
                need(close_pending, "record inconsistent")
                close_pending = None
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

        elif txt.startswith("recovery marker"):
            reservation_count += 1
            m = MARKER_RE.fullmatch(txt)
            if not m or active_trade is not None or cur_day is None:
                add("open reservation")
            else:
                active_trade = {
                    "signal": m.group(1),
                    "marker_tick": log_ticks(line),
                    "submitted_tick": None,
                    "slot": None,
                    "side": None,
                    "qty_req": None,
                    "orders": [],
                    "retained": [],
                    "returns": [],
                    "exit_returns": [],
                    "dispatches": [],
                    "execs": [],
                    "fill_points": [],
                    "applied": {},
                    "expected": None,
                    "confirmed": None,
                    "closed": None,
                    "observed": None,
                }

        elif active_trade is not None:
            if txt.startswith("submitting "):
                submission_count += 1
                m = SUBMIT_RE.fullmatch(txt)
                if not m:
                    add("log grammar")
                else:
                    tslot, tsig, tside, tsize, _tst, _ttg, _tdl, tc0, tm0, tr0 = m.groups()
                    need(active_trade["side"] is None and tsig == active_trade["signal"], "open reservation")
                    need(1 <= int(tsize) <= max_micros and tsig.startswith("FPL" if tside == "1" else "FPS"),
                         "record inconsistent")
                    if args.bot == "FastFunded50K":
                        need(tslot != "night", "night slot entry")
                        need(daily < FUNDED_DAY_CAP, "funded daily cap")
                    active_trade["submitted_tick"] = log_ticks(line)
                    need(active_trade["submitted_tick"] >= active_trade["marker_tick"], "cash outside fill window")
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
            elif txt.startswith("retaining account evidence "):
                retained_match = RETAINED.fullmatch(txt)
                if need(retained_match, "unpaired order") and retained_match[1] in BRACKETS:
                    leg_name, leg_id, leg_state, leg_filled = retained_match.groups()
                    active_trade["retained"].append(
                        (leg_name, aliases.get((leg_name, leg_id), leg_id), leg_state, int(leg_filled)))
            elif txt.startswith("entry return "):
                prefix = "entry return " + active_trade["signal"] + " "
                need(txt.startswith(prefix), "entry return mismatch")
                # Session fix 17 Dec: not "rid" (the run ID of this function, saved as run_sha256).
                return_id = txt.removeprefix(prefix)
                final = aliases.get((active_trade["signal"], return_id), return_id)
                active_trade["returns"].append((len(active_trade["orders"]), final))
            elif re.match(r"FPX\S* returned order", txt):
                m = re.fullmatch(r"(FPX[1-9]\d*_" + active_trade["signal"] + r") returned order (\S+)", txt)
                if need(m, "FPX return mismatch"):
                    active_trade["exit_returns"].append((m[1], aliases.get((m[1], m[2]), m[2])))
                    record_dispatch(active_trade, "FPX", line, ledger_row)
            elif txt.startswith("cancellation requested for remaining "):
                if need(txt == "cancellation requested for remaining " + active_trade["signal"], "order evidence"):
                    record_dispatch(active_trade, "cancel", line, ledger_row)
            elif txt.startswith("applied "):
                m = APPLIED_RE.fullmatch(txt)
                applied = active_trade["applied"]
                exits = {x.eid: x for x in active_trade["execs"] if x.link}
                if not m or m[1] not in exits or m[1] in applied or active_trade["expected"]:
                    add("record inconsistent")
                else:
                    key, day, qty, total, left = m.groups()
                    applied[key] = exits[key]
                    closed = sum(x.qty for x in applied.values())
                    need(day == cur_day and closed == int(total) <= int(qty) <= (active_trade["qty_req"] or 0)
                         and int(left) == int(qty) - closed, "record inconsistent")
            elif txt.startswith("cash expected "):
                # An unverified first trade stays marked. NaN is evidence only,
                # never an expected balance for a confirmed or retired trade.
                m = EXPECTED_RE.fullmatch(txt)
                if unknown_fee and txt.startswith("cash expected NaN from "):
                    m = UNVERIFIED_RE.fullmatch(txt)
                if m and active_trade["expected"] is None:
                    active_trade["expected"] = m.groups()
                else:
                    add("model inconsistent")
            elif txt.startswith("cash confirmed "):
                need(not (unknown_fee and active_trade["execs"]), "record inconsistent")
                m = CONFIRMED_RE.fullmatch(txt)
                if m and active_trade["expected"] and active_trade["confirmed"] is None:
                    active_trade["confirmed"] = m.groups()
                else:
                    add("model inconsistent")
            elif txt.startswith("closed "):
                m = CLOSE_RE.fullmatch(txt)
                if (m and active_trade["expected"] and active_trade["closed"] is None
                        and not active_trade["confirmed"]):
                    active_trade["closed"] = m.groups()
                else:
                    add("model inconsistent")
            elif txt.startswith("cash observed "):
                m = OBSERVED_RE.fullmatch(txt)
                if m and active_trade["expected"] and not active_trade["confirmed"]:
                    active_trade["observed"] = m.groups()
                    active_trade["observed_row"] = ledger_row
                else:
                    add("model inconsistent")
            elif txt.startswith("retired "):
                need(not (unknown_fee and active_trade["execs"]), "record inconsistent")
                m = RETIRED_RE.fullmatch(txt)
                if not m or m.group(1) != active_trade["signal"]:
                    add("open reservation")
                else:
                    rstat = m.group(2)
                    if rstat != "trading" and args.expected_status != rstat:
                        add(f"status {rstat}")
                    # Validate trade arithmetic against running balance/model/daily
                    tr = active_trade
                    working_orders += reconcile_orders(tr, need)
                    used_orders.update(o.oid for o in tr["orders"] if o.oid)
                    ent = [e for e in tr["execs"] if not e.link]
                    ext = [e for e in tr["execs"] if e.link]
                    eq = sum(e.qty for e in ent)
                    xq = sum(e.qty for e in ext)
                    need(eq == xq, "open position")
                    need(set(tr["applied"]) == {e.eid for e in ext}, "record inconsistent")
                    need(eq <= (tr["qty_req"] or 0), "order evidence")
                    need(eq or not tr["closed"], "model inconsistent")
                    if tr["side"] is not None and balance is not None and model is not None and start_val is not None:
                        side = tr["side"]
                        before = balance
                        paid = sum(e.qty * e.price for e in ent)
                        recv = sum(e.qty * e.price for e in ext)
                        gross = (recv - paid) * side * 2.0
                        modeled_net = gross - eq * cost_per_micro
                        rep_fees = sum(e.fee for e in tr["execs"])
                        component_route = (eq > 0 and rep_fees == 0
                                           and (unknown_fee or (verified_fee is not None and verified_fee > 0)))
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
                                if not component_route:
                                    need(same(rep_fees, eq * verified_fee), "record inconsistent")
                            elif eq and not component_route:
                                add("record inconsistent")
                            if component_route:
                                need(Decimal(efees) == 0 and ecash != "NaN", "record inconsistent")
                                if component_rate is not None and pinned_turn is not None:
                                    need(component_rate == pinned_turn, "build or settings mismatch")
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

                        check_status(balance - start_val, floor, rstat)
                        if eq > 0:
                            need(close_agrees(tr, eq, paid, recv, new_model, new_daily, cur_day),
                                 "model inconsistent")
                            if tr["observed"] and tr["expected"]:
                                ocached, oupd, oseq_s, opre_s = tr["observed"]
                                oseq, opre = int(oseq_s), int(opre_s)
                                if need(cursor <= opre <= int(eseq) < oseq <= len(posts), "record inconsistent"):
                                    need(same(ocached, balance) and same(oupd, balance)
                                         and same(posts.get(oseq), balance), "record inconsistent")
                                    need(all(same(posts.get(n), before) for n in range(cursor + 1, opre + 1)),
                                         "unexplained cash change")
                                    if component_route:
                                        component_seen = True
                                        need(all(n in cash_events and cash_events[n].amount == Decimal(str(before))
                                                 for n in range(cursor + 1, opre + 1)),
                                             "unexplained cash change")
                                        side_total, cash_problem = cash_components(
                                            tr, cash_events, opre, oseq, before, gross, component_rate, ledger_row,
                                            pinned_turn)
                                        if cash_problem:
                                            add(cash_problem)
                                            add("unexplained cash change")
                                        else:
                                            final_amount = Decimal(str(before)) + Decimal(str(gross)) - 2 * side_total
                                            need(all(Decimal(amount) == final_amount
                                                     for amount in (ecash, str(balance), ocached, oupd)),
                                                 "record inconsistent")
                                    else:
                                        # CashPathAgrees: a later correction cannot erase an unexplained debit.
                                        debit = sum(e.fee for e in ent)
                                        path = [posts.get(n, math.nan) for n in range(opre + 1, oseq + 1)]
                                        need(all(before - debit - .005001 <= val <= before + .005001 or
                                                 balance - .005001 <= val <= balance + rep_fees + .005001
                                                 for val in path), "unexplained cash change")
                                        if same(before, balance):
                                            need(any(not same(val, before) for val in path[:-1]), "unexplained cash change")
                                    cursor = oseq
                            else:
                                add("record inconsistent")
                        model = new_model
                        daily = new_daily
                        trades_count += 1
                        # The next reservation cannot borrow this fill or settlement interval,
                        # even when the two-second submission tolerances overlap.
                        interval_ticks = [tick for _, tick in tr["fill_points"] if tick is not None]
                        if cursor in cash_events and cash_events[cursor].ticks is not None:
                            interval_ticks.append(cash_events[cursor].ticks)
                        if interval_ticks:
                            previous_trade_tick = max(interval_ticks)
                    open_obstacle_pos = False
                    open_obstacle_ord = False
                    active_trade = None

    if expect_reminder is not None:
        add("payout reminder mismatch")
    need(not close_pending, "record inconsistent")

    # Post-slot / flat / working-order checks
    if active_trade is not None:
        working_orders += reconcile_orders(active_trade, need)
        # In Stage 2 v45 can neither confirm nor retire a fill. Raise these alerts
        # even if the record, heartbeats or cash evidence needed for pricing are missing.
        pending_expected = active_trade["expected"]
        pending_fills = active_trade["execs"]
        if unknown_fee and pending_fills:
            add("HOLD")
            add("recovery required")
        if (unknown_fee and pending_expected and pending_expected[0] == "NaN"
                and balance is not None and model is not None and active_trade["side"] and max_micros == 1
                and not active_trade["confirmed"]):
            # A reservation error already raised during replay is distinct from
            # the expected open reservation reported below.
            recovery_matches = (
                reservation_count == submission_count == 1 and trades_count == 0
                and "open reservation" not in issues
                and rec_status == "RECOVERY" and rec.get("recoveryRequired") == "1"
                and rec.get("pendingSignal") == active_trade["signal"] and rec.get("pendingDate") == cur_day
                and held_samples == ["True", "True"]
                and all(kv.get(key) == "True" for key in ("hb1.recoveryRequired", "hb2.recoveryRequired"))
                and hold_lines == [COMMISSION_HOLD] and not fault_lines)
            pending_paid = sum(f.price * f.qty for f in pending_fills if not f.link)
            pending_recv = sum(f.price * f.qty for f in pending_fills if f.link)
            pending_gross = active_trade["side"] * 2 * (pending_recv - pending_paid)
            pending_net = pending_gross - cost_per_micro
            _, original, logged_gross, logged_net, logged_fees, boundary_seq = pending_expected
            pending_fees = sum(commission_fill.fee for commission_fill in pending_fills)
            fees_agree = (Decimal(logged_fees) == 0 if pending_fees == 0
                          else finite_float(logged_fees) == pending_fees)
            need(same(original, balance) and same(logged_gross, pending_gross)
                 and same(logged_net, pending_net) and fees_agree
                 and set(active_trade["applied"]) == {f.eid for f in pending_fills if f.link}
                 and close_agrees(active_trade, 1, pending_paid, pending_recv,
                                  model + pending_net, daily + pending_net, cur_day), "model inconsistent")
            if need(active_trade["observed"], "record inconsistent"):
                cached_pending, update_pending, observed_seq, pre_seq = active_trade["observed"]
                pending_pre = int(pre_seq)
                pending_end = int(observed_seq)
                settlement = cash_events.get(pending_end)
                if need(cursor <= pending_pre < int(boundary_seq) < pending_end == len(posts)
                        and settlement is not None and settlement.row < active_trade["observed_row"]
                        and pending_fills
                        and all(n in cash_events and cash_events[n].amount == Decimal(str(balance))
                                and cash_events[n].row < active_trade["fill_points"][0][0]
                                for n in range(cursor + 1, pending_pre + 1)),
                        "unexplained cash change"):
                    need(Decimal(cached_pending) == Decimal(update_pending) == settlement.amount,
                         "unexplained cash change")
                    pending_total, pending_problem = cash_components(
                        active_trade, cash_events, pending_pre, pending_end, balance, pending_gross,
                        None, active_trade["observed_row"])
                    if pending_problem:
                        add(pending_problem)
                        add("unexplained cash change")
                    else:
                        if recovery_matches:
                            measured_fee = pending_total
                        cursor = pending_end
    evidence["counts"]["trades"] = trades_count
    evidence["counts"]["workingOrders"] = working_orders
    evidence["counts"]["netSignedQty"] = net_signed_qty

    if active_trade is not None:
        add("open reservation")
    if working_orders or open_obstacle_ord:
        add("working order")
    if net_signed_qty != 0 or open_obstacle_pos:
        add("open position")
    if latest_exposure is None or not re.fullmatch(EXPO_FLAT, latest_exposure):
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
            idle_range = range(cursor + 1, len(posts) + 1)
            if component_seen or not seen_execs:
                need(all(n in cash_events and cash_events[n].amount == Decimal(str(balance)) for n in idle_range),
                     "unexplained cash change")
            else:
                need(all(same(posts.get(n), balance) for n in idle_range), "unexplained cash change")
        check_status(conf_profit, floor_val, rec_status)
    else:
        add("record inconsistent")

    if prev_state:
        if prev_state.get("start_balance") is not None and start_val is not None:
            need(same(start_val, prev_state["start_balance"]), "record inconsistent")
        if prev_state.get("last_floor") is not None and floor_val is not None:
            need(floor_val >= float(prev_state["last_floor"]) - 1e-6, "record inconsistent")

    # The measurement belongs only to private evidence. Never certify an
    # inconsistent identity, ledger, cash path or history as a fee sample.
    if measured_fee is not None and set(issues) == {"HOLD", "recovery required", "open reservation"}:
        evidence["measuredFeePerSideUSD"] = str(measured_fee)
    evidence["recordConsistent"] = record_ok and "record inconsistent" not in issues
    evidence["modelConsistent"] = model_ok and "model inconsistent" not in issues
    evidence["verdict"] = "OK" if not issues else "ATTENTION"

    next_state = None
    if not issues and not on_demand:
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
        r"LIVE (?:OK|ATTENTION) (?:FastEval50K|FastFunded50K) (?:morning|night|open|midday|close|evidence)(?:: [A-Za-z0-9 ,/_-]+)?",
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
    ap.add_argument("--slot", required=True, choices=CHECK_MODES)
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
    ap.add_argument("--expected-abandon-room", type=float, default=None)
    ap.add_argument("--stage2-reopen-ct", default=None)
    args = ap.parse_args(argv)
    args._stage2_reopen_explicit = args.stage2_reopen_ct is not None

    raw_text = sys.stdin.read()
    evidence, next_state = evaluate(args, raw_text)
    status_line, reminder = format_output(args.bot, args.slot, evidence["issues"], evidence["reminder"])

    try:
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
            cache_text = "\n".join(full_logs) + "\n"
            next_state["masked_log_sha256"] = sha256_text(cache_text)
            atomic_write(run_dir / "masked_log.txt", cache_text)
            atomic_write(run_dir / "state.json", json.dumps(next_state, indent=2, sort_keys=True) + "\n")
    except OSError:
        status_line = f"LIVE ATTENTION {args.bot} {args.slot}: evidence unavailable"
        evidence["verdict"] = "ATTENTION"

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
            elif tok == "--slot" and sys.argv[i + 1] in CHECK_MODES:
                s = sys.argv[i + 1]
        print(f"LIVE ATTENTION {b} {s}: invalid state payload")
        sys.exit(2)
