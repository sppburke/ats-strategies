"""VPS-local replay. Private input on stdin, one explicitly projected JSON object on stdout."""

from collections import Counter, namedtuple
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import hmac
from itertools import groupby, pairwise
import json
import math
from pathlib import Path
import re
import sys
from types import SimpleNamespace
from zoneinfo import ZoneInfo

# Isolated (-I) Python does not add the script directory.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fleet_grammar import (
    EXPO_FLAT,
    SIGF,
    FLAGS,
    NUMERIC,
    RUNID,
    c_dr,
    c_mn,
    conn_problems,
    g_st,
    g_su,
    g_ws,
    line_ts,
    low,
    matrix,
    parse_record,
    require,
    identify,
    stem,
    fields,
    contract_id,
)

CT = ZoneInfo("America/Chicago")
COMMISSION_HOLD = (
    "HOLD: commission unverified, reconcile calibration trade and cash manually (no new entries until restart)"
)
TERMINAL_ORDER_STATES = {"Cancelled", "Filled", "Rejected"}
TRADE_EVENTS = (
    "submitting ",
    "entry return ",
    "execution ",
    "applied ",
    "retired ",
    "closed ",
    "cash expected ",
    "cash observed ",
    "cash confirmed ",
    "order ",
    "FPX",
    "pending ",
    "retaining account evidence ",
    "cancellation requested for remaining ",
)
# The normal ledger also permits trade-related diagnostics. While waiting for
# initial cash, accept only startup, idle and reconciliation messages.
CASH_STARTUP_EVENTS = (
    "startup LIVE ",
    "signed strategy ",
    "waiting for account cash",
    "live on ",
    "watchdog started, ",
    "connection ",
    "USD CashValue ",
    "prior confirmed close ",
    "session ",
    "signal skipped, ",
    "entry skipped: ",
    "entry skipped, MFFU ",
    "entry skipped, remaining MFFU ",
    "no entry: CT ",
)
# Auxiliary messages emitted via Note, Change and the worker queues.
# The ledger below applies the full event grammar to all accounting claims.
MESSAGES = TRADE_EVENTS + CASH_STARTUP_EVENTS + (
    "duplicate execution ",
    "recovery marker ",
    "HOLD: ",
    "additional safety fault: ",
    "funded: ",
    "MFFU: ",
    "MFFU Tier-1 news: ",
    "Check exposure and working orders immediately. Latest safety/news deadline CT ",
    "account obstacle: ",
    "realized model ",
    "stop coverage ",
    "waiting: ",
    "waiting for sibling of ",
    "OCO cancellation reconciled",
    "closing updates reconciled",
    "exit (",
    "exit wanted: ",
    "zero-net round trip, ",
    "MANUAL ",
    "partial close lot allocation unresolved, ",
    "cash changed outside a trade",
    "PASSED:",
    "FAILED:",
    "REPLACE:",
    "STUCK:",
)
Order = namedtuple("Order", "oid name link action status qty filled stop limit oco")
Fill = namedtuple("Fill", "eid oid name action link qty price fee time")
TRAILING = 2000.0
FLOOR_LOCK = 100.0
FIRM_PASS_PROFIT = 3000.0
DEAD_ROOM = 60.0
STUCK_ROOM = 400.0
FUNDED_DAY_CAP = 300.0
PAYOUT_MIN = 500.0
PAYOUT_BASE = 4100.0
CASH_WAIT = timedelta(seconds=60)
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
    r"cash confirmed " + MONEY + r", real profit " + MONEY + r", model " + MONEY + r", sizing " + MONEY + r"$"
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


BRACKETS = ("Stop loss", "Profit target")
RETAINED = re.compile(r"retaining account evidence (.+?) (\S*) (\w+) filled (\d+)")
BRACKET_WAIT = re.compile(
    r"(?:waiting:|exit \([^()]+\) waiting for) unresolved account evidence "
    r"(Stop loss|Profit target) (\S+) "
    r"(\w+) filled (\d+), reconcile order identity and executions"
)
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
                event = BracketEvent(
                    match[1],
                    match[2],
                    match[3],
                    match[4],
                    match[5],
                    int(match[6]),
                    int(match[7]),
                    float(match[8]),
                    float(match[9]),
                    match.groups()[-2],
                )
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
    grouped = {}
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
            if (
                index < start
                or (index == start and state != "Initialized")
                or state not in ("Initialized", "Submitted")
                or (waiting and state not in retained_states)
            ):
                issue("temporary bracket state")
                break
        else:
            grouped.setdefault((owner, name), []).append((temp, start, mentions[0][1], mentions[-1][1], early))

    for (owner, name), items in grouped.items():
        submit = submissions[owner]
        lots = executions.get(owner, {})
        cbs = callbacks.get((owner, name), {})
        early_items = [item for item in items if item[4]]
        bare_items = [item for item in items if not item[4]]

        # Pass 1: resolve temporary IDs carrying early callbacks individually using distinguishing terms.
        for temp, _start, first_mention, last_mention, early in early_items:
            final = bracket_provider(
                name, submit, lots, cbs, inventory, early, first_seen, first_mention, issue
            )
            if not final:
                continue
            if first_seen[final] <= last_mention:
                issue("temporary bracket after final")
            elif final in filled_early:
                issue("bracket filled before switch")
            elif final in incompatible:
                issue("bracket provider state")
            elif final in aliases.values():
                issue("competing temporary bracket IDs")
            else:
                aliases[name, temp] = final

        # Pass 2: resolve bare temporary IDs (no early callbacks) by exact cardinality, full validation, and sorted order.
        if not bare_items:
            continue
        assigned = set(aliases.values())
        all_candidates = _bracket_candidates(name, lots, cbs, inventory)
        if len(bare_items) == 1:
            temp, _start, first_mention, last_mention, _ = bare_items[0]
            all_later = {oid for oid in all_candidates if first_seen.get(oid, first_mention + 1) > first_mention}
            unmatched_later = all_later - assigned
            if all_candidates and not all_later:
                issue("temporary bracket after final")
            elif not unmatched_later and all_later:
                issue("competing temporary bracket IDs")
            elif len(unmatched_later) > 1:
                issue("ambiguous bracket provider")
            elif not unmatched_later:
                issue("missing bracket provider")
            else:
                (final,) = unmatched_later
                if _validate_bracket_provider(
                    final, name, submit, lots, cbs, inventory, [], first_seen, last_mention,
                    filled_early, incompatible, assigned, issue,
                ):
                    aliases[name, temp] = final
            continue

        min_start = min(item[2] for item in bare_items)
        all_later = {oid for oid in all_candidates if first_seen.get(oid, min_start + 1) > min_start}
        unmatched_later = all_later - assigned
        if len(unmatched_later) < len(bare_items) and len(all_later) >= len(bare_items):
            issue("competing temporary bracket IDs")
            continue
        if not unmatched_later:
            issue("temporary bracket after final" if all_candidates else "missing bracket provider")
            continue
        if len(unmatched_later) > len(bare_items):
            issue("ambiguous bracket provider")
            continue
        if len(unmatched_later) < len(bare_items):
            issue("missing bracket provider")
            continue

        sorted_finals = sorted(unmatched_later, key=lambda oid: (first_seen.get(oid, -1), oid))
        group_valid = True
        for final in sorted_finals:
            if not _validate_bracket_provider(
                final, name, submit, lots, cbs, inventory, [], first_seen, None,
                filled_early, incompatible, assigned, issue,
            ):
                group_valid = False
                break
        if not group_valid:
            continue
        sorted_bare = sorted(bare_items, key=lambda item: (item[3], item[1], item[0]))
        if any(first_seen[final] <= item[3] for item, final in zip(sorted_bare, sorted_finals)):
            issue("temporary bracket after final")
            continue
        for item, final in zip(sorted_bare, sorted_finals):
            aliases[name, item[0]] = final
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
    terms = (
        (price - direction * int(stop_ticks) * 0.25, 0)
        if event.name == "Stop loss"
        else (0, price + direction * int(target_ticks) * 0.25)
    )
    if (event.stop, event.limit) != terms:
        return "bracket terms"


def _bracket_candidates(name, lots, callbacks, inventory):
    """Include even an extra callback absent from inventory or a leg missing its callback."""
    candidates = {oid for oid in callbacks if re.fullmatch(r"[0-9]+", oid)}
    candidates.update(oid for oid, (label, group) in inventory.items() if label == name and group in lots)
    return candidates


def _validate_bracket_provider(
    final, name, submit, lots, callbacks, inventory, early, first_seen, last_mention,
    filled_early, incompatible, assigned, issue,
):
    """Validate one final broker provider order against all ownership, state, OCO, and term invariants."""
    if (
        not re.fullmatch(r"[0-9]{1,31}", final)
        or final not in callbacks
        or final not in inventory
        or inventory[final][0] != name
    ):
        issue("missing bracket provider")
        return False
    first = callbacks[final]
    if first.filled or first.status in ("Filled", "PartFilled", "Cancelled", "Rejected"):
        issue("bracket filled before switch")
        return False
    if first.status not in PROVIDER_STATES:
        issue("bracket provider state")
        return False
    if not first.oco or first.oco != inventory[final][1]:
        issue("bracket OCO")
        return False
    for observation in early + [first]:
        problem = bracket_mismatch(observation, submit, inventory[final][1], lots)
        if problem:
            issue(problem)
            return False
    if last_mention is not None and first_seen[final] <= last_mention:
        issue("temporary bracket after final")
        return False
    if final in filled_early:
        issue("bracket filled before switch")
        return False
    if final in incompatible:
        issue("bracket provider state")
        return False
    if assigned is not None and final in assigned:
        issue("competing temporary bracket IDs")
        return False
    return True


def bracket_provider(name, submit, lots, callbacks, inventory, early, first_seen, start, issue):
    """A bare retained note carries no terms. Never assign it by callback order."""
    candidates = _bracket_candidates(name, lots, callbacks, inventory)
    later = {oid for oid in candidates if first_seen.get(oid, start + 1) > start}
    if candidates and not later:
        issue("temporary bracket after final")
        return
    if early and len(later) > 1:
        # Only callbacks carrying this temporary ID supply distinguishing terms.
        later = {
            oid
            for oid in later
            if oid not in inventory
            or all(not bracket_mismatch(ev, submit, inventory[oid][1], lots) for ev in early)
        }
    if len(later) > 1:
        issue("ambiguous bracket provider")
        return
    if not later:
        issue("missing bracket provider")
        return
    (final,) = later
    if not _validate_bracket_provider(
        final, name, submit, lots, callbacks, inventory, early, first_seen, None, (), (), None, issue
    ):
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
        (final,) = matches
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
                if text != retained and not (
                    seen_final
                    and re.fullmatch(
                        r"retaining account evidence " + re.escape(name + " " + final) + r" \w+ filled \d+", text
                    )
                ):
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
        if len(matches) != 1 or event.status in TERMINAL_ORDER_STATES or last_event[matches[0].oid] <= index:
            unresolved += 1
            need(False, "order evidence")

    for label, retained_id, state, count in tr["retained"]:
        need(
            any(
                o.name == label
                and (not retained_id or o.oid == retained_id)
                and count <= o.filled
                and (state not in TERMINAL_ORDER_STATES or (state == o.status and count == o.filled))
                for o in orders.values()
            ),
            "unpaired order",
        )

    entries = [o for o in orders.values() if o.name == signal]
    need(len(entries) == 1, "order evidence")
    if len(entries) == 1:
        entry = entries[0]
        need(entry.qty == tr["qty_req"] and not entry.oco, "order evidence")
        need(len(tr["returns"]) == 1, "entry return mismatch")
        for index, returned in tr["returns"]:
            need(
                returned == entry.oid or (not returned and last_event[entry.oid] >= index), "entry return mismatch"
            )

    for name, returned in tr["exit_returns"]:
        matches = [o for o in orders.values() if o.name == name]
        need(len(matches) == 1 and matches[0].oid == returned, "FPX return mismatch")

    fills = tr["execs"]
    entry_fills = {x.eid: x for x in fills if not x.link}
    for x in fills:
        o = orders.get(x.oid)
        need(o and (o.name, o.action, o.link) == (x.name, x.action, x.link), "order evidence")
        if x.link:
            need(sum(-f.qty if f.link else f.qty for f in fills if f.time <= x.time) >= 0, "record inconsistent")
    for o in orders.values():
        filled = sum(x.qty for x in fills if x.oid == o.oid)
        need(
            o.filled == filled
            and 0 <= filled <= o.qty
            and o.status == ("Filled" if filled == o.qty else "Cancelled"),
            "order evidence",
        )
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
        need(
            len(pair) == 2
            and {o.name for o in pair} == {"Stop loss", "Profit target"}
            and sum(o.filled > 0 for o in pair) <= 1,
            "order evidence",
        )
    return unresolved


def close_agrees(trade, quantity, paid, received, closing_model, closing_daily, day):
    if not trade["closed"] or not trade["applied"] or quantity <= 0:
        return False
    direction, units, entry, exit_price, closer, total, day_total, date_text = trade["closed"]
    return (
        direction == ("long" if trade["side"] == 1 else "short")
        and closer == next(reversed(trade["applied"].values())).name
        and int(units) == quantity
        and same(entry, paid / quantity, 1e-6)
        and same(exit_price, received / quantity, 1e-6)
        and same(total, closing_model)
        and same(day_total, closing_daily)
        and date_text == day
    )


def compatible_order(old, new):
    protective = old.name in ("Stop loss", "Profit target")
    return (
        (old.name, old.link, old.action, old.stop, old.limit)
        == (new.name, new.link, new.action, new.stop, new.limit)
        and (not old.oco or old.oco == new.oco)
        and old.filled <= new.filled
        and (old.qty >= new.qty if protective else old.qty == new.qty)
    )


# Preserve all seven timestamp digits for inclusive 5 ms and 2 s limits.
CashEvent = namedtuple("CashEvent", "amount ticks row")
Dispatch = namedtuple("Dispatch", "kind ticks row filled")
BURST_TICKS = 50_000
FILL_WINDOW_TICKS = 20_000_000  # 2 seconds from the fill, independently of burst width
SplitFill = namedtuple("SplitFill", "tick price qty row")
SPLIT_SEARCH = 50_000  # pairings tried for one split trade. Running out proves nothing.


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
    if candidate in (math.nextafter(base, -math.inf), math.nextafter(base, math.inf)) and amount in (
        Decimal(str(candidate)),
        Decimal(format(candidate, ".17g")),
        Decimal.from_float(candidate),
    ):
        return cents
    return amount


def record_dispatch(trade, kind, stamp, row):
    if not any(execution.link for execution in trade["execs"]):
        filled_units = sum(entry.qty for entry in trade["execs"])
        trade["dispatches"].append(Dispatch(kind, log_ticks(stamp), row, filled_units))


def dispatch_agrees(actions, debits, initial, entry_rate):
    # The queued cash log can be flushed after dispatch. At the same local
    # millisecond only log order distinguishes a posting from the action.
    for action in actions:
        prior = [
            debit.amount
            for debit in debits
            if (debit.ticks // 10_000, debit.row) < (action.ticks // 10_000, action.row)
        ]
        if len(prior) < 2:
            continue
        if abs(initial - prior[-1] - entry_rate * action.filled) > Decimal(".005"):
            return False
    return True


def cash_components(
    reservation,
    events,
    first_seq,
    last_seq,
    opening,
    pnl,
    end_row,
    *,
    turn=None,
    cash=None,
    allow_burst=True,
):
    """Return half the measured total fee for one complete fill per side, or for a proven split trade."""
    fills = reservation["execs"]
    # Calibration and execution commissions still require one fill per side.
    if len(fills) > 2 and turn is not None and cash >= 0:
        return split_components(
            reservation, events, first_seq, last_seq, opening, pnl, end_row, turn, cash, allow_burst
        )
    if (
        len(fills) != 2
        or fills[0].link
        or fills[1].link != reservation["signal"]
        or fills[0].qty != fills[1].qty
        or fills[0].qty <= 0
        or (turn is None and fills[0].qty != 1)
    ):
        return None, "cash fill ambiguity"
    qty = fills[0].qty
    # Only calibration may infer the route. Verified fills must use the enrolled one.
    execution = cash == -1 if turn is not None else any(f.fee for f in fills)
    if execution:
        side = turn * qty / 2 if turn is not None else Decimal(str(fills[0].fee))
        if not 0 < side <= Decimal("1.45") * qty or any(Decimal(str(f.fee)) != side for f in fills):
            return None, "fee profile"
    elif any(f.fee for f in fills):
        return None, "fee profile"
    (entry_row, entry_tick), (exit_row, exit_tick) = reservation["fill_points"]
    boundary = int(reservation["expected"][-1])
    # With execution commissions both sides are priced independently even
    # when the only cash event is a net settlement after the closing fill.
    if execution and first_seq == boundary and last_seq == boundary + 1:
        event = events.get(last_seq)
        net = Decimal(str(pnl)) - 2 * side
        if (
            entry_tick is None
            or exit_tick is None
            or entry_tick >= exit_tick
            or not event
            or event.ticks is None
            or not exit_tick <= event.ticks <= exit_tick + FILL_WINDOW_TICKS
            or not exit_row < event.row < reservation["observed_row"] <= end_row
            or not net
            or abs(event.amount - Decimal(str(opening)) - net) > Decimal(".005")
        ):
            return None, "cash settlement mismatch"
        return side, None
    if (
        entry_tick is None
        or exit_tick is None
        or entry_tick >= exit_tick
        or not 0 <= first_seq < boundary < last_seq <= len(events)
    ):
        return None, "cash fill ambiguity"

    initial = prior = Decimal(str(opening))
    gross_amount = Decimal(str(pnl))
    previous_tick = 0
    bursts = [[], []]
    entry_debits = []
    combined_exit = boundary == first_seq + 1 and last_seq == boundary + 1
    starts = [None, None]
    for number in range(first_seq + 1, last_seq + 1):
        event = events.get(number)
        if event is None or event.ticks is None or event.ticks < previous_tick:
            return None, "cash posting order"
        exiting = number > boundary
        fill_tick = exit_tick if exiting else entry_tick
        if event.row >= reservation["observed_row"] or not (
            (exit_row < event.row < end_row if exiting else entry_row < event.row < exit_row)
            and (exiting or event.ticks < exit_tick)
            and fill_tick <= event.ticks <= fill_tick + FILL_WINDOW_TICKS
        ):
            return None, "cash outside fill window"
        previous_tick = event.ticks
        movement = event.amount - prior
        prior = event.amount
        if combined_exit and number == last_seq:
            exit_fee = gross_amount - movement
            if not movement or exit_fee <= 0:
                return None, "cash settlement mismatch"
            bursts[1].append(exit_fee)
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

    entry_parts, exit_parts = bursts
    if len(entry_parts) != 1 and not (allow_burst and len(entry_parts) == 4):
        return None, "cash burst incomplete or duplicated"
    if len(entry_parts) != len(exit_parts) or (len(entry_parts) == 4 and entry_parts != exit_parts):
        return None, "cash burst incomplete or duplicated"
    entry, exit_fee = sum(entry_parts), sum(exit_parts)
    if execution:
        if entry != side or exit_fee != side:
            return None, "cash burst fee mismatch"
    elif turn is None:
        if entry != exit_fee or entry > Decimal("1.45"):
            return None, "cash burst fee mismatch"
    elif entry != cash * qty or entry + exit_fee != turn * qty:
        return None, "cash burst fee mismatch"
    if turn is not None and not dispatch_agrees(reservation["dispatches"], entry_debits, initial, entry / qty):
        return None, "incomplete entry debit at dispatch"
    return (entry + exit_fee) / 2, None


def split_components(reservation, events, first_seq, last_seq, opening, pnl, end_row, turn, cash, allow_burst):
    """Explain every cash event of a cash-only trade that filled in parts.

    Each fill posts its own fee, as one debit or four matching components, and every entry fee precedes the
    first exit. After its own fee, a closing fill posts the exact gross of its micros, one entry price per
    event. Micros closed at their entry price post nothing. Each event, fee and micro is used exactly once,
    within two seconds of its own fill.
    """
    fills = reservation["execs"]
    parts = [
        SplitFill(tick, Decimal(str(fill.price)), fill.qty, row)
        for fill, (row, tick) in zip(fills, reservation["fill_points"], strict=True)
    ]
    count = sum(not fill.link for fill in fills)
    entries, exits = parts[:count], parts[count:]
    quantity = sum(part.qty for part in entries)
    boundary = int(reservation["expected"][-1])
    if (
        not entries
        or any(fill.link for fill in fills[:count])
        or any(fill.link != reservation["signal"] for fill in fills[count:])
        or any(part.tick is None or part.qty <= 0 for part in parts)
        or any(later.tick < part.tick for part, later in pairwise(parts))
        or quantity != sum(part.qty for part in exits)
        or not 0 <= first_seq < boundary < last_seq <= len(events)
    ):
        return None, "cash fill ambiguity"
    if any(fill.fee for fill in fills):
        return None, "fee profile"

    # Sequence order is authoritative. Two events that share a time stay two events.
    trail = []
    start = balance = Decimal(str(opening))
    clock = 0
    for number in range(first_seq + 1, last_seq + 1):
        event = events.get(number)
        if event is None or event.ticks is None or event.ticks < clock:
            return None, "cash posting order"
        if event.amount == balance:
            return None, "cash component credit or repeat"
        # Cash for one fill can reach the log while the strategy still handles the fill before it, ahead of
        # its own execution line. The first line of each side and the provider times fix the order instead.
        # Anything logged before the last execution must be in the sequence recorded with that execution.
        if not entries[0].row < event.row < min(reservation["observed_row"], end_row) or (
            event.row < exits[-1].row and number > boundary
        ):
            return None, "cash outside fill window"
        trail.append(CashEvent(event.amount - balance, event.ticks, event.row))
        balance, clock = event.amount, event.ticks
    side = 1 if fills[0].action == "Buy" else -1
    gross = 2 * side * (sum(x.qty * x.price for x in exits) - sum(e.qty * e.price for e in entries))
    if gross != Decimal(str(pnl)) or balance != start + gross - turn * quantity:
        return None, "cash settlement mismatch"

    # Every fee of a trade has the same shape. Components keep one amount per micro on both sides.
    shapes = [((cash,), (turn - cash,))]
    first = [-debit.amount for debit in trail[:4]]
    if allow_burst and len(first) == 4 and min(first) > 0:
        units = tuple(cash * amount / sum(first) for amount in first)
        shapes.append((units, units))
    for entry_units, exit_units in shapes:
        size = len(entry_units)
        debits, closes = trail[: size * count], trail[size * count :]
        owed = list(entries)
        for at in range(0, len(debits), size):
            # Fills of one size differ only in time, so the oldest that fits always goes first.
            part = next((part for part in owed if fee_posted(debits[at : at + size], part, entry_units)), None)
            if part is None:
                break
            owed.remove(part)
        if (
            owed
            or not closes
            or debits[-1].ticks >= exits[0].tick
            or not debits[-1].row < exits[0].row < closes[0].row
        ):
            continue
        # The strategy sends neither an exit nor a cancellation before the whole entry debit has posted.
        for action in reservation["dispatches"]:
            paid = -sum(
                debit.amount
                for debit in debits
                if (debit.ticks // 10_000, debit.row) < (action.ticks // 10_000, action.row)
            )
            if paid != cash * action.filled:
                return None, "incomplete entry debit at dispatch"
        if closes_explained(closes, entries, exits, side, exit_units):
            return turn * quantity / 2, None
    return None, "cash split unexplained"


def fee_posted(debits, part, units):
    """The whole fee of one fill, as one debit or one burst of components."""
    return (
        len(debits) == len(units)
        and all(debit.amount == -unit * part.qty for debit, unit in zip(debits, units))
        and part.tick <= debits[0].ticks
        and debits[-1].ticks <= min(part.tick + FILL_WINDOW_TICKS, debits[0].ticks + BURST_TICKS)
    )


def closes_explained(closes, entries, exits, side, units):
    """Search for one complete use of the closing events, fees and micros."""
    held = Counter()
    for part in entries:
        held[part.price] += part.qty
    # A state is the next event, the closing fills with their open micros and whether each fee has posted,
    # and the open micros at each entry price. Without rows, interchangeable fills are equal.
    fills = tuple(sorted((part._replace(row=0), False) for part in exits))
    stack = [(0, fills, tuple(held.items()))]
    seen = set()
    tries = SPLIT_SEARCH
    while stack and tries > 0:
        state = stack.pop()
        if state in seen:
            continue
        seen.add(state)
        at, fills, held = state
        if at == len(closes):
            silent = Counter()
            for part, _ in fills:
                silent[part.price] += part.qty
            if all(paid for _, paid in fills) and silent == Counter(dict(held)):
                return True
            continue
        event = closes[at]
        for i, (part, paid) in enumerate(fills):
            if i and fills[i] == fills[i - 1]:
                continue
            tries -= len(held)
            others = fills[:i] + fills[i + 1 :]
            if not paid:
                if fee_posted(closes[at : at + len(units)], part, units):
                    stack.append((at + len(units), tuple(sorted(others + ((part, True),))), held))
                continue
            if event.ticks > part.tick + FILL_WINDOW_TICKS:
                continue
            for j, (basis, micros) in enumerate(held):
                gain = 2 * side * (part.price - basis)
                if not gain:
                    continue
                lot, odd = divmod(event.amount, gain)
                if not odd and 1 <= lot <= min(part.qty, micros):
                    # Used up fills and prices leave the state.
                    rest, left = part.qty - int(lot), micros - int(lot)
                    open_fills = others + (((part._replace(qty=rest), True),) if rest else ())
                    open_micros = held[:j] + (((basis, left),) if left else ()) + held[j + 1 :]
                    stack.append((at + 1, tuple(sorted(open_fills)), open_micros))
    return False


def check_heartbeat(samples):
    rows, audits, runs = [], [], set()
    require(len(samples) == 2)
    for item in samples:
        h = fields(item["text"], FLAGS + ["run", "dispatchUtc", "lastCompletedAuditUtc"])
        runs.add(h["run"])
        require(re.fullmatch(RUNID, h["run"]) and all(h[k] in ("True", "False") for k in FLAGS))
        row = {k: h[k] == "True" for k in FLAGS}
        require(row["completed"] and row["stateOk"] and row["validated"])
        row.update(sampleUtc=item["sampleUtc"], dispatchUtc=h["dispatchUtc"], auditUtc=h["lastCompletedAuditUtc"])
        sample, dispatch, audit = (parse_strict_hb_utc(row[k]) for k in ("sampleUtc", "dispatchUtc", "auditUtc"))
        require(sample - timedelta(seconds=30) <= dispatch <= audit <= sample + TOL)
        audits.append((dispatch, audit))
        rows.append(row)
    require(len(runs) == 1 and audits[0][1] < audits[1][0])
    require(7 <= (sample - parse_utc(rows[0]["sampleUtc"])).total_seconds() <= 30)
    return rows, audits, runs.pop(), sample


def intervals_from_fills(points, end):
    """Net fills that share a time into one exposure step. Only here: the ledger has already checked
    every execution on its own and in order.
    """
    intervals = []
    start = last = None
    qty = 0

    def close(instant):
        intervals.append(dict(fromUtc=start.isoformat(), toUtc=instant.isoformat(), qty=qty))

    for instant, fills in groupby(points, key=lambda point: point[0]):
        require(not qty or instant > last)
        last = instant
        change = sum(delta for _, delta in fills)
        if change:
            if qty:
                close(instant)
            start = instant
            qty += change
    if qty:
        # Exposure that starts at the sample itself has no duration yet.
        require(end >= last)
        if end > start:
            close(end)
    return intervals


def replay(data):
    """Validate identity locally. Only typed fields and fixed issues enter the projection."""
    a, p = data["account"], data["profile"]
    alias, bot = data["alias"], a["bot"]
    matrix(alias, data["firm"], data["feed"], bot, p["maxMicros"])
    require(stem(a["account"]) == a["stem"])
    require(re.fullmatch(r"[a-z][a-z0-9-]{0,31}", data["host"]))
    require(re.fullmatch(r"[0-9a-f]{32}", a["binding"]))
    require(type(data["revision"]) is int and data["revision"] > 0)
    require(all(re.fullmatch(SHA256_RE, data[k]) for k in ("sourceSha256", "profileSha256", "dllSha256", "key")))
    require(re.fullmatch(GUID_RE, data["loadedMvid"]) and re.fullmatch(r"v[1-9][0-9]*", data["build"]))
    require(
        data["timezone"] in ("Central Standard Time", "America/Chicago")
        and type(data["processCount"]) is int
        and data["processCount"] == 1
    )
    require(type(data["manual"]) is bool and type(p["abandonRoom"]) is int and p["abandonRoom"] >= 60)
    require(data["base"].replace("/", chr(92)).endswith(chr(92) + bot + chr(92) + a["stem"]))
    contract_id(data["contract"])
    calibration = a["stage"] == "calibrate"
    require(a["stage"] in ("verified", "calibrate", "observe"))
    turn = p["verifiedRoundTurn"]
    cash = p["cashOnlyEntryPerMicro"]
    require(type(turn) in (int, float) and type(cash) in (int, float))
    pinned_turn, pinned_cash = Decimal(str(turn)), Decimal(str(cash))
    if turn == -1:
        require(a["stage"] != "verified" and cash == -1 and p["maxMicros"] == 1)
    else:
        require(a["stage"] == "verified" and 0 < pinned_turn <= Decimal("2.90"))
        require(
            cash == -1
            or (0 <= pinned_cash <= pinned_turn and abs(2 * pinned_cash - pinned_turn) <= Decimal(".02"))
        )
    args = SimpleNamespace(
        bot=bot,
        expected_build=data["build"],
        expected_mvid=data["loadedMvid"],
        expected_status="",
        expected_cost_per_micro=2,
    )
    abandon_room = p["abandonRoom"]
    rec = parse_record(data["record"], bot, a["account"])
    start_val, floor_val, conf_profit, model_profit, day_pnl = (rec[k] for k in NUMERIC)
    rec_status = rec["status"]
    hbs, audits, rid, now2 = check_heartbeat(data["samples"])
    vps_day = trading_day_ct(now2.astimezone(CT))
    require(rec["lastEod"] == vps_day)
    held_samples = [str(h["held"]) for h in hbs]
    raw = data["log"]
    require(raw.endswith("\n") and not re.search(r"\r(?!\n)|[\x00-\x08\x0b\x0c\x0e-\x1f\x85\u2028\u2029]", raw))
    lines = raw.splitlines(keepends=True)
    prev_lines_count = data["since"]
    require(type(prev_lines_count) is int and 0 <= prev_lines_count <= len(lines) <= 99999999)
    full_logs = identify(raw.splitlines(), a["account"], data["base"], data["contract"])
    issues = set()
    points = []

    def add(code):
        issues.add(code)

    def need(cond, code):
        if not cond:
            add(code)
        return bool(cond)

    if rec_status or any(h["recoveryRequired"] for h in hbs):
        add("recovery required" if rec_status == "RECOVERY" else "unexpected status")
    if any(h["manualHold"] for h in hbs) or data["manual"]:
        add("manual or drill")

    def check_status(profit, floor, status, new_day=False):
        # NextStatus checks the pass and floor thresholds at every confirmation.
        # Low room matters only when BeginDay makes its decision.
        room = profit - floor
        if bot.startswith("FastEval") and profit >= FIRM_PASS_PROFIT - 1e-6:
            need(status == "PASSED", "record inconsistent")
        elif profit <= floor:
            need(status == "FAILED", "floor breached")
        elif new_day and bot.startswith("FastFunded") and room < STUCK_ROOM:
            need(status == "STUCK", "funded room")
        elif new_day and bot.startswith("FastEval") and room < DEAD_ROOM:
            need(status == "FAILED", "record inconsistent")
        elif new_day and bot.startswith("FastEval") and room < abandon_room:
            need(status == "REPLACE", "record inconsistent")
        elif status == "PASSED" or (new_day and status in ("STUCK", "FAILED", "REPLACE")):
            add("record inconsistent")

    # Full log grammar and run interval analysis
    start_idx = None
    watchdog_idx = None
    lo = 0
    current = None
    watch = False
    starts = set()

    for idx, line in enumerate(full_logs):
        if idx and line_ts(line) < line_ts(full_logs[idx - 1]) - TOL:
            add("execution chronology")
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
        raise ValueError("INCOMPLETE")

    pre = [line[24:] for line in full_logs[lo:start_idx]]
    segment = full_logs[start_idx:]

    # Build line, settings lines, startup line, live on line
    build_pat = r"^" + re.escape(args.bot) + r" (v\d+), module (" + GUID_RE + r"), Calculate=OnBarClose$"
    if bot == "FastFunded50K_MFFU":
        build_m = re.fullmatch(build_pat, pre[2]) if len(pre) == 4 else None
        news_m = (
            re.fullmatch(
                r"MFFU Tier-1 news: (\d+) distinct CT releases, pad (\d+) minutes, valid through (\d{4}-\d\d-\d\d)",
                pre[3],
            )
            if len(pre) == 4
            else None
        )
        news_ok = False
        if news_m is not None:
            try:
                news_ok = (
                    int(news_m.group(1)) >= 12
                    and 3 <= int(news_m.group(2)) <= 30
                    and datetime.strptime(news_m[3], "%Y-%m-%d").date().isoformat() >= vps_day
                )
            except ValueError:
                news_ok = False
        need(
            len(pre) == 4
            and pre[0].startswith("session close enabled=")
            and pre[1].startswith("trading hours ")
            and build_m is not None
            and news_ok,
            "build or settings mismatch",
        )
    else:
        build_m = re.fullmatch(build_pat, pre[-1]) if pre else None
        need(
            len(pre) == 3
            and pre[0].startswith("session close enabled=")
            and pre[1].startswith("trading hours ")
            and build_m is not None,
            "build or settings mismatch",
        )
    if build_m:
        if args.expected_build:
            need(build_m.group(1) == args.expected_build, "build or settings mismatch")
        if args.expected_mvid:
            need(build_m.group(2).lower() == args.expected_mvid.lower(), "build or settings mismatch")
    # A second build banner during the active run means another instance.
    need(not any(line[24:].startswith(args.bot + " v") for line in segment), "build or settings mismatch")

    s1_lines = [p for p in pre if p.startswith("session close enabled=")]
    s2_lines = [p for p in pre if p.startswith("trading hours ")]
    verified_fee = None
    unknown_fee = False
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
                need(verified_fee is not None and Decimal(fee_str) == pinned_turn, "build or settings mismatch")
    max_micros = 0
    if len(s2_lines) == 1:
        settings = ""
        if bot == "FastEval50K_MFFU":
            settings = rf", EvalRiskFrac {NUM}, DailyTargetCap {NUM}, DailyEntryStop {NUM}, MaxEntriesPerSlot ([0-9]+)"
        m_s2 = re.fullmatch(
            r"trading hours [^,]+US Index Futures ETH[^,]*"
            + settings
            + r", cash sessions (\d+), ranges (\d+), MaxMicros (\d+), quantity Strategy, brackets PerEntryExecution",
            s2_lines[0],
        )
        if need(m_s2 is not None, "build or settings mismatch"):
            sessions_count, ranges, max_micros = map(int, m_s2.groups()[-3:])
            need(sessions_count >= 120 and ranges >= 10, "build or settings mismatch")
            if settings:
                risk, cap, stop = map(Decimal, m_s2.groups()[:3])
                need(
                    0 < risk <= 1 and 150 <= cap <= 890 and 0 <= stop <= cap and int(m_s2[4]) >= 1,
                    "build or settings mismatch",
                )
    need(
        not any(p.startswith("warning: ") for p in pre),
        "build or settings mismatch",
    )

    require(build_m and build_m[1] == args.expected_build and build_m[2] == args.expected_mvid)
    require(max_micros == p["maxMicros"] and (unknown_fee if turn == -1 else verified_fee == turn))

    # Startup and live-on checks
    contract = re.escape(g_su(segment[0]).group(1))
    need(
        re.fullmatch(
            r"startup LIVE MNQ "
            + contract
            + r", run="
            + re.escape(rid)
            + r", stateOk=True, orders and prices connected=True, flat=True, recovery required=False ",
            segment[0][24:],
        )
        is not None,
        "build or settings mismatch",
    )

    live_lines = [line[24:] for line in segment if line[24:].startswith("live on ")]
    startup_lines = [line[24:] for line in full_logs[start_idx:watchdog_idx]]
    startup_sessions = [SESSION_RE.fullmatch(line) for line in startup_lines if line.startswith("session ")]
    expected_mode_text = (
        "evaluation"
        if bot.startswith("FastEval")
        else ("funded 21" if bot == "FastFunded50K_MFFU" else "funded 11")
    )
    live_m = (
        re.fullmatch(
            r"live on MNQ "
            + contract
            + r", start "
            + MONEY
            + r", yardstick ([0-9.]+), active contract True, mode "
            + re.escape(expected_mode_text)
            + r", status (trading|PASSED|FAILED|REPLACE|STUCK|waiting for (?:confirmed )?cash)",
            live_lines[0],
        )
        if len(live_lines) == 1
        else None
    )
    delayed_cash = live_m is not None and live_m[3] in ("waiting for cash", "waiting for confirmed cash")
    need(
        live_m is not None
        and live_lines[0] in startup_lines
        and (
            (delayed_cash and not startup_sessions)
            or (
                len(startup_sessions) == 1
                and startup_sessions[0] is not None
                and live_m[3] == startup_sessions[0][7] == "trading"
            )
        )
        and finite_float(live_m.group(2)) is not None
        and float(live_m.group(2)) > 0
        and (start_val is None or same(live_m.group(1), start_val)),
        "build or settings mismatch",
    )

    # Chronology
    su_ts = line_ts(full_logs[start_idx])
    wd_ts = line_ts(full_logs[watchdog_idx])
    if calibration:
        reopen = datetime.fromisoformat(p["stage2ReopenCT"])
        need(su_ts >= reopen and trading_day_ct(reopen) == vps_day, "slot boundary")
    if audits:
        audit1_ct = audits[0][0].astimezone(CT).replace(tzinfo=None)
        need(su_ts <= wd_ts <= audit1_ct + TOL, "clock skew")
    if now2 is not None:
        now2_ct = now2.astimezone(CT).replace(tzinfo=None)
        need(all(line_ts(line) <= now2_ct + TOL for line in segment), "clock skew")

    # An old run with fills today is outside this run's reconstructed ledger.
    # Never infer flat coverage through that gap.
    if any(
        line[24:].startswith("execution ") and trading_day_ct(line_ts(line)) == vps_day for line in full_logs[:lo]
    ):
        add("execution chronology")

    # HOLDs, safety faults, manual/drill, FPX exhausted, connection problems
    hold_lines = [line[24:] for line in segment if low(line).startswith("hold:")]
    fault_lines = [line[24:] for line in segment if low(line).startswith("additionalsafetyfault:")]
    need(not hold_lines and "True" not in held_samples, "HOLD")
    need(not fault_lines, "safety fault")
    need(not any(c_mn(line) or c_dr(line) for line in full_logs[lo:]), "manual or drill")
    need(not any("fpx exhausted" in line[24:].lower() for line in segment), "FPX exhausted")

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
                need(
                    posting_tick is not None and (last_cash_tick is None or posting_tick >= last_cash_tick),
                    "cash posting order",
                )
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
    agreements_needed = 0
    open_obstacle_pos = False
    open_obstacle_ord = False

    sessions = []
    cash_deadline = None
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
    last_execution_tick = None
    tolerance_ticks = int(TOL.total_seconds() * 10_000_000)

    for ledger_row, line in enumerate(segment):
        txt = line[24:]

        if not txt.startswith(MESSAGES):
            add("unrecognized log event")
        if delayed_cash and not sessions:
            need(txt.startswith(CASH_STARTUP_EVENTS), "unexpected activity before reconciliation")
            if txt.startswith("waiting for account cash"):
                need(txt == "waiting for account cash" and cash_deadline is None, "log grammar")
                cash_deadline = min(line_ts(line), wd_ts) + CASH_WAIT
        if txt.startswith("funded: ") or txt.startswith("MFFU: "):
            if bot == "FastFunded50K_MFFU":
                m = re.fullmatch(
                    r"MFFU: "
                    + MONEY
                    + r" above buffer and reserve, verify \$500 minimum and \$500 fresh net profit since any previous payout",
                    txt,
                )
            else:
                m = FUNDED_REMINDER_RE.fullmatch(txt)
            need(
                bot.startswith("FastFunded")
                and active_trade is None
                and last_session_avail is not None
                and m is not None
                and same(m.group(1), last_session_avail)
                and last_session_avail >= PAYOUT_MIN - 0.005001,
                "payout reminder mismatch",
            )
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
            exposure = EXPO_RE.fullmatch(txt)
            if not exposure or exposure[5] != "False" or any(
                int(exposure[i]) != net_signed_qty for i in (1, 3, 4)
            ):
                add("exposure mismatch")
            else:
                position = int(exposure[2])
                if exposure[6] == "agree" and position == net_signed_qty:
                    agreements_needed = max(0, agreements_needed - 1)
                elif (
                    active_trade is not None
                    and exposure[6] == "discrepancy"
                    and position * net_signed_qty >= 0
                    and abs(position) < abs(net_signed_qty)
                ):
                    # Only PositionAccount lagged. Require fresh agreement within this trade.
                    agreements_needed = 2
                else:
                    add("exposure mismatch")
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
            oid, name, link, action, status, qty, filled, stop, limit, error, oco, timestamp = m.groups()
            try:
                datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
            except ValueError:
                add("log grammar")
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
            instant = dt.replace(tzinfo=CT).astimezone(timezone.utc)
            require(instant.astimezone(CT).replace(tzinfo=None) == dt)
            execution_tick = cash_ticks(dt, when)
            need(
                execution_tick is not None
                and (last_execution_tick is None or execution_tick >= last_execution_tick),
                "execution chronology",
            )
            last_execution_tick = execution_tick
            delta = int(qty) if action in ("Buy", "BuyToCover") else -int(qty)
            points.append((instant, delta))
            fill = Fill(eid, oid, name, action, link, int(qty), float(price), float(fee), dt)
            need(
                fill.qty > 0
                and math.isfinite(fill.price)
                and fill.price > 0
                and math.isfinite(fill.fee)
                and fill.fee >= 0,
                "record inconsistent",
            )
            # Equal times are netted later. That must never hide an exit ahead of its entry, an exit larger
            # than the open position or a reversal.
            held = net_signed_qty + delta
            need(
                net_signed_qty * held >= 0 and (abs(held) > abs(net_signed_qty)) == (not link),
                "exposure mismatch",
            )
            net_signed_qty = held
            if active_trade is not None:
                need(active_trade["expected"] is None, "record inconsistent")
                active_trade["execs"].append(fill)
                submitted_tick = active_trade["submitted_tick"]
                callback_tick = log_ticks(line)
                need(
                    submitted_tick is not None
                    and submitted_tick <= callback_tick
                    and execution_tick is not None
                    and submitted_tick - tolerance_ticks <= execution_tick <= callback_tick + tolerance_ticks
                    and (previous_trade_tick is None or execution_tick > previous_trade_tick),
                    "cash outside fill window",
                )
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
                new_day = bool(close_pending) or (not sessions and bot.startswith("FastFunded"))
                check_status(scash - start_val, sfl, sstat, new_day)
                if close_pending:
                    pday, pprof = close_pending
                    need(
                        pday < sday
                        and same(pprof, scash - start_val)
                        and sfl + 0.005001 >= min(float(pprof) - TRAILING, FLOOR_LOCK),
                        "record inconsistent",
                    )
            if not sessions:
                if delayed_cash:
                    need(
                        cash_deadline is not None
                        and wd_ts <= line_ts(line) < cash_deadline
                        and sstat == "trading",
                        "record inconsistent",
                    )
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
                        same(scash, balance) and same(smod, model) and same(sfl, floor) and same(sdp, daily),
                        "model inconsistent",
                    )
                cur_day = sday
                sessions.append(sday)
            else:
                need(not close_pending, "record inconsistent")
                if balance is not None and model is not None and floor is not None:
                    need(
                        same(scash, balance) and same(smod, model) and same(sfl, floor) and same(sdp, daily),
                        "model inconsistent",
                    )
            if sstat != "trading" and args.expected_status != sstat:
                add(f"status {sstat}")
            if (
                bot.startswith("FastFunded")
                and start_val is not None
                and balance is not None
                and model is not None
            ):
                payout_base = 3600.0 if bot == "FastFunded50K_MFFU" else PAYOUT_BASE
                avail = min(model, balance - start_val) - payout_base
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
                    need(
                        1 <= int(tsize) <= max_micros and tsig.startswith("FPL" if tside == "1" else "FPS"),
                        "record inconsistent",
                    )
                    need(tslot != "night", "night slot entry")
                    if bot == "FastFunded50K":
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
                        (leg_name, aliases.get((leg_name, leg_id), leg_id), leg_state, int(leg_filled))
                    )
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
                    need(
                        day == cur_day
                        and closed == int(total) <= int(qty) <= (active_trade["qty_req"] or 0)
                        and int(left) == int(qty) - closed,
                        "record inconsistent",
                    )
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
                if (
                    m
                    and active_trade["expected"]
                    and active_trade["closed"] is None
                    and not active_trade["confirmed"]
                ):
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
                need(agreements_needed == 0, "exposure mismatch")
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
                    if (
                        tr["side"] is not None
                        and balance is not None
                        and model is not None
                        and start_val is not None
                    ):
                        side = tr["side"]
                        before = balance
                        paid = sum(e.qty * e.price for e in ent)
                        recv = sum(e.qty * e.price for e in ext)
                        gross = (recv - paid) * side * 2.0
                        modeled_net = gross - eq * cost_per_micro
                        rep_fees = sum(e.fee for e in tr["execs"])
                        component_route = cash >= 0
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
                            exp_cash_val = float(ecash)
                        else:
                            add("model inconsistent")
                            exp_cash_val = (
                                balance + gross - (eq * verified_fee if verified_fee is not None else rep_fees)
                            )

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
                            need(
                                close_agrees(tr, eq, paid, recv, new_model, new_daily, cur_day),
                                "model inconsistent",
                            )
                            if tr["observed"] and tr["expected"]:
                                ocached, oupd, oseq_s, opre_s = tr["observed"]
                                oseq, opre = int(oseq_s), int(opre_s)
                                if need(cursor <= opre <= int(eseq) < oseq <= len(posts), "record inconsistent"):
                                    need(
                                        same(ocached, balance)
                                        and same(oupd, balance)
                                        and same(posts.get(oseq), balance),
                                        "record inconsistent",
                                    )
                                    need(
                                        all(same(posts.get(n), before) for n in range(cursor + 1, opre + 1)),
                                        "unexplained cash change",
                                    )
                                    component_seen = True
                                    need(
                                        all(
                                            n in cash_events and cash_events[n].amount == Decimal(str(before))
                                            for n in range(cursor + 1, opre + 1)
                                        ),
                                        "unexplained cash change",
                                    )
                                    side_total, cash_problem = cash_components(
                                        tr,
                                        cash_events,
                                        opre,
                                        oseq,
                                        before,
                                        gross,
                                        ledger_row,
                                        turn=pinned_turn,
                                        cash=pinned_cash,
                                        allow_burst=data["feed"] != "rithmic",
                                    )
                                    if cash_problem:
                                        add(cash_problem)
                                        add("unexplained cash change")
                                    else:
                                        final_amount = Decimal(str(before)) + Decimal(str(gross)) - 2 * side_total
                                        need(
                                            all(
                                                abs(Decimal(amount) - final_amount) <= Decimal(".005")
                                                for amount in (ecash, str(balance), ocached, oupd)
                                            ),
                                            "record inconsistent",
                                        )
                                        measured_fee = side_total / eq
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
        # An unverified calibration fill cannot be confirmed or retired. Raise these alerts
        # even if the record, heartbeats or cash evidence needed for pricing are missing.
        pending_expected = active_trade["expected"]
        pending_fills = active_trade["execs"]
        if unknown_fee and pending_fills:
            add("HOLD")
            add("recovery required")
        if (
            unknown_fee
            and pending_expected
            and pending_expected[0] == "NaN"
            and balance is not None
            and model is not None
            and active_trade["side"]
            and max_micros == 1
            and not active_trade["confirmed"]
        ):
            # A reservation error already raised during replay is distinct from
            # the expected open reservation reported below.
            recovery_matches = (
                reservation_count == submission_count == 1
                and trades_count == 0
                and "open reservation" not in issues
                and rec_status == "RECOVERY"
                and rec.get("recoveryRequired") == "1"
                and rec.get("pendingSignal") == active_trade["signal"]
                and rec.get("pendingDate") == cur_day
                and held_samples == ["True", "True"]
                and all(h["recoveryRequired"] for h in hbs)
                and hold_lines == [COMMISSION_HOLD]
                and not fault_lines
            )
            pending_paid = sum(f.price * f.qty for f in pending_fills if not f.link)
            pending_recv = sum(f.price * f.qty for f in pending_fills if f.link)
            pending_gross = active_trade["side"] * 2 * (pending_recv - pending_paid)
            pending_net = pending_gross - cost_per_micro
            _, original, logged_gross, logged_net, logged_fees, boundary_seq = pending_expected
            pending_fees = sum(commission_fill.fee for commission_fill in pending_fills)
            fees_agree = (
                Decimal(logged_fees) == 0 if pending_fees == 0 else finite_float(logged_fees) == pending_fees
            )
            need(
                same(original, balance)
                and same(logged_gross, pending_gross)
                and same(logged_net, pending_net)
                and fees_agree
                and set(active_trade["applied"]) == {f.eid for f in pending_fills if f.link}
                and close_agrees(
                    active_trade, 1, pending_paid, pending_recv, model + pending_net, daily + pending_net, cur_day
                ),
                "model inconsistent",
            )
            if need(active_trade["observed"], "record inconsistent"):
                cached_pending, update_pending, observed_seq, pre_seq = active_trade["observed"]
                pending_pre = int(pre_seq)
                pending_end = int(observed_seq)
                settlement = cash_events.get(pending_end)
                if need(
                    cursor <= pending_pre <= int(boundary_seq) < pending_end == len(posts)
                    and settlement is not None
                    and settlement.row < active_trade["observed_row"]
                    and pending_fills
                    and all(
                        n in cash_events
                        and cash_events[n].amount == Decimal(str(balance))
                        and cash_events[n].row < active_trade["fill_points"][0][0]
                        for n in range(cursor + 1, pending_pre + 1)
                    ),
                    "unexplained cash change",
                ):
                    need(
                        Decimal(cached_pending) == Decimal(update_pending) == settlement.amount,
                        "unexplained cash change",
                    )
                    pending_total, pending_problem = cash_components(
                        active_trade,
                        cash_events,
                        pending_pre,
                        pending_end,
                        balance,
                        pending_gross,
                        active_trade["observed_row"],
                        allow_burst=data["feed"] != "rithmic",
                    )
                    if pending_problem:
                        add(pending_problem)
                        add("unexplained cash change")
                    else:
                        if calibration and recovery_matches:
                            measured_fee = pending_total
                        cursor = pending_end
    if active_trade is not None:
        add("open reservation")
    if working_orders or open_obstacle_ord:
        add("working order")
    if net_signed_qty != 0 or open_obstacle_pos:
        add("open position")
    if latest_exposure is None or not re.fullmatch(EXPO_FLAT, latest_exposure):
        add("open position")
    need(agreements_needed == 0, "exposure mismatch")

    # Final reconciliation of running ledger vs durable format-9 record
    if delayed_cash and not sessions:
        add("pending initial cash")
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
                need(
                    all(n in cash_events and cash_events[n].amount == Decimal(str(balance)) for n in idle_range),
                    "unexplained cash change",
                )
            else:
                need(all(same(posts.get(n), balance) for n in idle_range), "unexplained cash change")
        check_status(conf_profit, floor_val, rec_status)
    elif not sessions and cash_deadline is not None and now2_ct < cash_deadline:
        # A flat startup may still be waiting for the first cash update. No trade can
        # use the saved balance as a substitute for a reconciled session.
        need(all(same(value, start_val + conf_profit) for value in posts.values()), "unexplained cash change")
        check_status(conf_profit, floor_val, rec_status)
    else:
        add("record inconsistent")

    # No log-derived string, including an error message, is returned.
    codes = {
        "HOLD": "HOLD",
        "open reservation": "RESERVATION",
        "working order": "WORKING",
        "open position": "EXPOSURE",
        "recovery required": "RECOVERY",
        "manual or drill": "MANUAL",
        "connection problem": "CONNECTION",
        "unexplained cash change": "CASH",
        "pending initial cash": "PENDING_CASH",
        "fee profile": "FEE",
        "log grammar": "GRAMMAR",
    }
    safe_issues = sorted({codes.get(issue, "INCOMPLETE") for issue in issues})
    if issues and not (calibration and issues == {"HOLD", "recovery required", "open reservation"}):
        measured_fee = None
    pending = []
    if active_trade and active_trade["side"]:
        entries = [o for o in active_trade["orders"] if o.name == active_trade["signal"]]
        if not entries or entries[-1].status not in TERMINAL_ORDER_STATES:
            pending = [active_trade["side"]]
    key = bytes.fromhex(data["key"])

    def tag(kind, text):
        domain = f"fleet.v2\0{a['binding']}\0{kind}\0"
        return hmac.digest(key, (domain + text).encode("utf-8"), "sha256").hex()

    return dict(
        protocol="fleet.v2",
        op="state",
        alias=alias,
        binding=a["binding"],
        bot=bot,
        host=data["host"],
        firm=data["firm"],
        feed=data["feed"],
        revision=data["revision"],
        profileSha256=data["profileSha256"],
        sourceSha256=data["sourceSha256"],
        dllSha256=data["dllSha256"],
        build=build_m[1],
        loadedMvid=build_m[2],
        contract=data["contract"],
        processCount=1,
        timezone=data["timezone"],
        tradeDate=vps_day,
        identityOk=True,
        inventoryOk=True,
        runTag=tag("run", rid),
        heartbeat=hbs,
        record={k: rec[k] for k in NUMERIC + ["status"]},
        settings=dict(maxMicros=max_micros, verifiedRoundTurn=turn),
        since=prev_lines_count,
        count=len(lines),
        prefixTag=tag("log", "".join(lines[:prev_lines_count])),
        fullTag=tag("log", raw),
        signedQty=net_signed_qty,
        workingOrders=working_orders,
        pendingSides=pending,
        intervals=intervals_from_fills(points, now2),
        issues=safe_issues,
        measuredFeePerSideUSD=float(measured_fee) if measured_fee is not None else None,
    )


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs))
    return obj


if __name__ == "__main__":
    try:
        request = json.loads(sys.stdin.buffer.read(), object_pairs_hook=unique)
        output = json.dumps(replay(request), separators=(",", ":"), allow_nan=False)
        require(len(output) + 2 <= 256 * 1024)
        print(output)
    except Exception:
        print("INCOMPLETE")
        sys.exit(1)
