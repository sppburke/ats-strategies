"""Bundled on the desktop with log_grammar, slots and the approved account reader.
Keep raw state, event text and account/transaction identifiers inside this process.
"""
from collections import namedtuple
import hashlib
import json
import math
from datetime import timezone

EVIDENCE = dict(day=DAY, mode=MODE, slot=SETTINGS["slot"], issues=[], complete=False,
                running=False, paired=False, reconciled=False, payoutReminders=0)
PIN = SETTINGS["pin"]
BASE = float(SETTINGS["START_BALANCE"])
FEE = float(SETTINGS["VERIFIED"])
DEBIT = float(SETTINGS["DEBIT"])
COST = float(SETTINGS["COST"])
FIRST = SETTINGS["first"]
MAX = int(SETTINGS["MAX_MICROS"])
TOL = timedelta(seconds=2)
# FastFunded50K.cs:1752, 1861-1862, 2460, 2464 (preset 11 economic and status constants).
TRAILING = 2000.0
FLOOR_LOCK = 100.0
STUCK_ROOM = 400.0
FUNDED_MARGIN = 100.0
FUNDED_DAY_CAP = 300.0
RISK_BELOW = 0.075
RISK_LOCK = 0.10
PAYOUT_MIN = 500.0
PAYOUT_BASE = 4100.0   # Buffer (2100) + fReserve (2000)
FLAGS = dict(completed="True", held="False", manualHold="False", stateOk="True",
             validated="True", recoveryRequired="False")
SAMPLE = set(FLAGS) | {"run", "dispatchUtc", "lastCompletedAuditUtc"}
NUM = r"(-?(?:[0-9]+(?:\.[0-9]+)?)(?:[Ee][+-]?[0-9]+)?)"
MONEY = r"(-?[0-9]+\.[0-9]{2})"


def issue(code):
    if code not in EVIDENCE["issues"]:
        EVIDENCE["issues"].append(code)


def need(test, code):
    if not test:
        issue(code)
    return test


def same(x, y, eps=.005001):
    return math.isfinite(float(x)) and abs(float(x) - float(y)) <= eps


def amounts(observed, expected):
    return len(observed) == len(expected) and all(same(a, b) for a, b in zip(observed, expected))


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def utc_time(value):
    if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{7}Z", value):
        raise ValueError()
    return datetime.fromisoformat(value[:-2] + "+00:00")


def local_ticks(ticks):
    # Windows and NT are both configured for Central. Use the date's offset.
    stamp = datetime(1, 1, 1, tzinfo=timezone.utc) + timedelta(microseconds=int(ticks) // 10)
    return stamp.astimezone().replace(tzinfo=None)


def stamp(line):
    return datetime.strptime(line[:23], "%Y-%m-%d %H:%M:%S.%f")


def physical(raw):
    return re.split(r"\r\n|\r|\n", raw.decode("utf-8-sig").removesuffix("\n").removesuffix("\r"))


def fields(file, keys):
    lines = physical(file.read_bytes())
    values = dict(s.split("=") for s in lines)
    if set(values) != set(keys) or len(lines) != len(keys):
        raise ValueError()
    return values


def state_read():
    folder = DOCS / "FastFunded50K"
    names = [f.name for f in folder.iterdir() if f.is_file()]
    for ext in ("txt", "txt.heartbeat", "log", "manual.gate", "lock", "manual"):
        files = [n for n in names if re.fullmatch(re.escape(ACCOUNT) + r"\." + re.escape(ext), n, re.I)]
        need(files == ([] if ext == "manual" else [ACCOUNT + "." + ext]), "manual switch or state inventory")
    record = folder / (ACCOUNT + ".txt")
    heartbeat = folder / (ACCOUNT + ".txt.heartbeat")
    rec = fields(record, KEYS17)
    t1 = datetime.now(timezone.utc)
    h1 = fields(heartbeat, SAMPLE)
    time.sleep(7)
    h2 = fields(heartbeat, SAMPLE)
    t2 = datetime.now(timezone.utc)
    need(rec == fields(record, KEYS17), "record changed")
    raw = (folder / (ACCOUNT + ".log")).read_bytes()
    need(raw.endswith(b"\n"), "truncated log")
    logs = physical(raw)
    EVIDENCE.update(lines=len(logs), sampleTimes=[t1.isoformat(), t2.isoformat()], logDigest=digest(logs))
    previous = SETTINGS["previous"]
    if previous:
        need(digest(logs[:previous["lines"]]) == previous["logDigest"], "log history changed")
    return dict(record=rec, samples=((t1, h1), (t2, h2)), logs=logs)


def evaluate(state):
    rec = state["record"]
    # FastFunded50K.cs:4743-4746, 4806-4809, 7182-7183: funded mode and FundedVersion 11 are fixed.
    need(rec["mode"] == "funded" and rec["FundedVersion"] == "11", "funded mode or version")
    if rec["status"] in ("STUCK", "FAILED"):
        issue("funded status " + rec["status"].lower())
    required = dict(format="9", account=ACCOUNT, status="",
                    lastEod=DAY, confirmedDate=DAY, modelDate=DAY, dayPnlDate=DAY,
                    recoveryRequired="0", pendingDate="", pendingSignal="")
    need(all(rec[k] == v for k, v in required.items()) and same(rec["start"], BASE, 1e-6), "record or recovery")
    need(-TRAILING <= float(rec["floor"]) <= FLOOR_LOCK, "floor")
    (n1, h1), (n2, h2) = state["samples"]
    EVIDENCE["flags"] = [{k: h[k] == "True" if h[k] in ("True", "False") else None for k in FLAGS}
                         for h in (h1, h2)]
    elapsed = n1.astimezone().replace(tzinfo=None) - datetime.fromisoformat(SETTINGS["asked"])
    need(-TOL <= elapsed <= timedelta(seconds=300), "box clock or replay")
    rid = h1["run"]
    need(re.fullmatch(RUNID, rid) and rid == h2["run"] and (MODE == "START" or digest(rid) == PIN["run"]),
         "run changed")
    need((n2 - n1).total_seconds() >= 7 and trading_day(n2.astimezone().replace(tzinfo=None)) == DAY,
         "sample time")
    audits = []
    for acquired, h in state["samples"]:
        need(all(h[k] == v for k, v in FLAGS.items()), "heartbeat flags")
        dispatch, audit = (utc_time(h[k]) for k in ("dispatchUtc", "lastCompletedAuditUtc"))
        need(acquired - timedelta(seconds=60) <= dispatch <= audit <= acquired + TOL, "stale heartbeat")
        audits.append((dispatch, audit))
    need(audits[0][1] < audits[1][0], "heartbeat stalled")
    EVIDENCE["auditTimes"] = [a.isoformat() for _, a in audits]
    if SETTINGS["previous"]:
        need(audits[0][0] > datetime.fromisoformat(SETTINGS["previous"]["auditTimes"][-1]), "audit replay")

    # Match the raw account first. Apply the approved grammar only to the account-normalized copy.
    logs = []
    current = None
    starts = set()
    watch = False
    lo = 0
    for index, raw in enumerate(state["logs"]):
        line = raw.replace(ACCOUNT, "DEMO")
        logs.append(line)
        if malformed(line):
            issue("log grammar")
            continue
        su, ws, stop = g_su(line), g_ws(line), g_st(line)
        if su:
            key = su[2]
            need(current is None and key not in starts and raw[24:].startswith("startup " + ACCOUNT + " "),
                 "startup history")
            starts.add(key)
            current, watch = key, False
            if key == rid:
                start = index
        if ws:
            need(current == ws[1] and not watch and ACCOUNT + ".txt.heartbeat, run=" in raw, "watchdog history")
            watch = True
            if ws[1] == rid:
                watchdog = index
        if stop:
            need(current == stop[5] and current != rid and watch, "unexpected stop")
            current, watch, lo = None, False, index + 1
    if not need(current == rid and watch and rid in starts, "run absent or stopped"):
        return
    pre = [l[24:] for l in logs[lo:start]]
    segment = logs[start:]
    state["segment"] = segment
    EVIDENCE.update(holds=sum(low(l).startswith("hold:") for l in segment),
                    faults=sum(low(l).startswith("additionalsafetyfault:") for l in segment),
                    connections=sum(c_cn(l) for l in segment))
    need(not EVIDENCE["holds"], "HOLD")
    need(not EVIDENCE["faults"], "safety fault")
    need(not conn_problems(segment, scheduled=True), "connection")
    if SETTINGS["previous"]:
        need(not any(CC_RE.fullmatch(l)
                     for l in logs[SETTINGS["previous"]["lines"]:]),
             "connection")
    for line in logs[watchdog + 1:]:
        m = CU_RE.fullmatch(line)
        if m and "ConnectionLost" in m.group(3, 4):
            issue("connection")
    need(not any(c_mn(l) or c_dr(l) for l in logs[lo:]), "manual or drill")
    # FastFunded50K.cs StartLive prints the build line immediately before startup.
    need(len(pre) == 3 and pre[-1] == "FastFunded50K v6, module " + SETTINGS["mvid"] + ", Calculate=OnBarClose",
         "build or preamble")
    need(not any(l[24:].startswith("FastFunded50K v") for l in segment), "build or preamble")
    fee = re.fullmatch(r"session close enabled=True, seconds=30, tick=0\.25, point value=2, fees per micro=" + NUM, pre[0])
    need(fee and same(fee[1], FEE, 1e-9) and re.fullmatch(
        r"trading hours .+, cash sessions \d+, ranges \d+, MaxMicros " + str(MAX) +
        r", quantity Strategy, brackets PerEntryExecution", pre[1]), "settings")
    need(re.fullmatch(r"startup DEMO MNQ (?:03-27|MAR27), run=" + rid +
                      r", stateOk=True, orders and prices connected=True, flat=True, recovery required=False ", segment[0][24:]),
         "startup")
    # FastFunded50K.cs:4625-4627: funded live on line uses "mode funded 11".
    live = [l[24:] for l in segment if l[24:].startswith("live on ")]
    need(len(live) == 1 and re.fullmatch(
        r"live on MNQ (?:03-27|MAR27), start " + re.escape(f"{BASE:.2f}") +
        r", yardstick [0-9.]+, active contract True, mode funded 11, status trading",
        live[0]) and live[0] in [l[24:] for l in logs[start:watchdog]], "live settings")
    when = stamp(segment[0])
    need(when >= datetime.fromisoformat(SETTINGS["start"]) - TOL and trading_day(when) == FIRST and
         when <= stamp(logs[watchdog]) <= audits[0][0].astimezone().replace(tzinfo=None) + TOL, "startup time")
    need(all(stamp(l) <= n2.astimezone().replace(tzinfo=None) + TOL for l in segment), "log time")
    state["run"] = digest(rid)
    state["prefix"] = digest(logs[:watchdog + 1])
    if MODE != "START":
        need(state["prefix"] == PIN["prefix"], "log history")
    EVIDENCE["running"] = not EVIDENCE["issues"]

Fill = namedtuple("Fill", "ticks entry exit qty price commission fee name order id direction instrument")
Order = namedtuple("Order", "id name action type qty filled status oco limit stop ticks instrument average")
ACTIONS_CS = ["Buy", "BuyToCover", "Sell", "SellShort"]
SESSION = r"session (\d{4}-\d\d-\d\d), confirmed cash " + MONEY + ", model " + MONEY + ", floor " + MONEY + ", room " + MONEY + ", daily " + MONEY + ", status trading"
PRIOR_CLOSE = r"prior confirmed close (\d{4}-\d\d-\d\d) profit " + MONEY
FUNDED_REMINDER = r"funded: " + MONEY + r" above buffer and reserve, verify cycle profit >= 500 and best day <= 40% before payout"
SUBMIT = (r"submitting (night|open|midday) entry (" + SIGF + r") side (1|-1) qty (\d+) stop (\d+) target (\d+) ticks, CT deadline (\S+), cash " +
          MONEY + ", model " + MONEY + ", room " + MONEY)
EXEC = (r"execution (\d{6,}_\d+) order (\d{6,}) (.+) (Buy|Sell|SellShort|BuyToCover) qty (\d+) price " +
        NUM + r" signal (\S*) at (\S+) commission " + NUM)
APPLIED = r"applied (\S+) on (\S+), entry qty (\d+), closed (\d+), remaining (\d+)"
EXPECTED = (r"cash expected " + MONEY + " from " + MONEY + ", gross " + MONEY + ", modeled net " +
            MONEY + ", execution fees " + NUM + r", execution sequence (\d+)")
CONFIRMED = r"cash confirmed " + MONEY + ", real profit " + MONEY + ", model " + MONEY + ", sizing " + MONEY
CLOSE = (r"closed (long|short) (\d+) micros, " + NUM + " -> " + NUM + r" \((.+)\), model " +
         MONEY + ", daily " + MONEY + r" on (\S+)")
POSTING = r"USD CashValue #(\d+) " + NUM + r" UTC (\S+)"
OBSERVED = r"cash observed " + MONEY + ", update " + MONEY + r" sequence (\d+), pre-trade sequence (\d+)"


def parse(pattern, line):
    found = re.fullmatch(pattern, line[24:])
    if not found:
        raise ValueError()
    return found.groups()


def executions(lines, fills, orders, signal, day, qty):
    """Match every observation to a fill. Only identical duplicate callbacks may repeat."""
    by_id = {x.id: x for x in fills}
    by_order = {o.id: o for o in orders}
    seen, applied = {}, []
    closed = 0
    for line in lines:
        if line[24:].startswith("execution "):
            row = parse(EXEC, line)
            key, oid, name, action, q, price, link, when, fee = row
            x = by_id[key]
            o = by_order[oid]
            ct = datetime.fromisoformat(re.sub(r"(\.\d{6})\d*", r"\1", when).replace("Z", "+00:00"))
            if ct.tzinfo:
                ct = ct.astimezone().replace(tzinfo=None)
            need(x.order == oid and name == x.name and action == ACTIONS_CS[o.action] and
                 int(q) == x.qty and float(price) == x.price and link == ("" if x.entry else signal)
                 and abs(ct - local_ticks(x.ticks)) <= timedelta(seconds=1)
                 and same(fee, x.commission + x.fee, 1e-7) and seen.setdefault(key, row) == row,
                 "execution mismatch")
        elif line[24:].startswith("applied "):
            key, date_, q, total, left = parse(APPLIED, line)
            x = by_id[key]
            closed += x.qty
            need(x.exit and key in seen and key not in applied and day == date_ and
                 closed == int(total) <= int(q) <= qty and int(left) == int(q) - closed, "closing quantity")
            applied.append(key)
    need(set(seen) == set(by_id) and closed == qty, "execution coverage")
    return by_id[applied[-1]].name if applied else ""


def protection(entries, orders, exits, signal, side, st, tg, returned, initial):
    """PerEntryExecution. Do not net across OCO groups or infer protection from aggregate size."""
    action = 2 if side == 1 else 1
    used = set()
    reduced = 0
    for e in entries:
        pair = [o for o in orders if o.oco == e.id]
        need(len(pair) == 2 and {o.name for o in pair} == {"Stop loss", "Profit target"},
             "missing or duplicate protection")
        if pair:
            need(len({o.qty for o in pair}) == 1 and sum(o.filled > 0 for o in pair) <= 1,
                 "conflicting protective siblings")
            reduced += e.qty - pair[0].qty
        for o in pair:
            used.add(o.id)
            # FastFunded50K PairsAgree requires the original size and equal final quantities.
            need(o.action == action and 0 < o.qty <= e.qty and initial.get(o.id, o.qty) == e.qty and
                 o.ticks >= e.ticks - 20000000, "protective quantity")
            if o.name == "Stop loss":
                need(o.type == 4 and o.stop == e.price - side * st * .25 and not o.limit, "stop terms")
            else:
                need(o.type == 0 and o.limit == e.price + side * tg * .25 and not o.stop and
                     all(side * (x.price - o.limit) >= 0 for x in exits if x.order == o.id), "target terms")
            need(all(x.ticks >= e.ticks for x in exits if x.order == o.id), "exit before entry")
    fpx = [o for o in orders if o.name.startswith("FPX")]
    need(reduced <= sum(o.filled for o in fpx), "unexplained protective reduction")
    need(len(returned) == len(set(n for n, _ in returned)) and
         sorted(returned) == sorted((o.name, o.id) for o in fpx), "exit returns")
    for o in fpx:
        used.add(o.id)
        need(re.fullmatch(r"FPX[1-9]\d*_" + signal, o.name) and o.action == action and
             o.type == 1 and not o.oco and not o.limit and not o.stop and
             0 < o.qty <= sum(e.qty for e in entries), "exit terms")
    need(used == {o.id for o in orders}, "unpaired order")


ORDER_EVENT = (r"order (\S*) (.+?) \((\S*)\) (\w+) (\w+) qty (\d+) filled (\d+) stop " + NUM +
               " limit " + NUM + r" error NoError .* OCO (\S*) at (\S+)")


BRACKETS = ("Stop loss", "Profit target")
RETAINED = re.compile(r"retaining account evidence (.+?) (\S*) (\w+) filled (\d+)")
BRACKET_WAIT = re.compile(r"(?:waiting:|exit \([^()]+\) waiting for) unresolved account evidence "
                          r"(Stop loss|Profit target) (\S+) "
                          r"(\w+) filled (\d+), reconcile order identity and executions")
PROVIDER_STATES = ("Submitted", "Accepted", "Working")
BracketEvent = namedtuple("BracketEvent", "oid name link action status qty filled stop limit oco")
ORDER_RE = re.compile(ORDER_EVENT)
SUBMIT_RE = re.compile(SUBMIT)
EXEC_RE = re.compile(EXEC)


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
            if match[5] in TERMINAL:
                reserved.add(match[1])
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
            issue("temporary ID conflicts with database")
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
            # Submitted can follow the initial retained observation. Neither
            # a callback nor a waiting diagnostic can supply that observation.
            if (index < start or (index == start and state != "Initialized") or
                    state not in ("Initialized", "Submitted") or
                    (waiting and state not in retained_states)):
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


def submission_aliases(lines, od, ex, issue):
    """Keep return aliases independent of bracket evidence. Never translate executions or OCO."""
    returns = {}
    for i, line in enumerate(lines):
        m = re.fullmatch(r"(?:entry return (\S+)|(FPX\S+) returned order) (\S*)", line[24:])
        if m:
            returns.setdefault(m[1] or m[2], []).append((i, m[3]))

    aliases = {}
    db_ids = {str(o[0]) for o in od} | {str(v) for x in ex for v in x[8:10]}
    for name, outcomes in returns.items():
        if len(outcomes) != 1:
            issue("duplicate order return")
            continue
        start, temp = outcomes[0]
        # A different numeric ID is a mismatch, even if padded to 32 digits.
        if temp.isdigit() or not re.fullmatch(r"[0-9a-f]{32}", temp):
            continue
        matches = [o for o in od if o[1] == name]
        if len(matches) != 1:
            issue("return name missing or ambiguous")
            continue
        final = str(matches[0][0])
        if temp == final:
            continue
        if temp in db_ids:
            issue("temporary ID conflicts with database")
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
            event = re.fullmatch(ORDER_EVENT, text)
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
    inventory = {str(row[0]): (row[1], row[7]) for row in od if row[1] in BRACKETS}
    aliases.update(bracket_aliases(lines, issue, inventory, db_ids))
    return aliases


def order_events(lines, group, signal, aliases):
    initial = {}
    for line in lines:
        if not line[24:].startswith("order "):
            continue
        oid, name, link, action, status, qty, filled, stop, limit, oco, _ = parse(ORDER_EVENT, line)
        if name in BRACKETS:
            oid = aliases.get((name, oid), oid)
        # The first platform callback can precede assignment of the final ID or OCO.
        matches = [o for o in group if (not oid or o.id == oid) and o.name == name and
                   link == ("" if name == signal else signal) and action == ACTIONS_CS[o.action] and
                   (not oco or oco == o.oco) and float(stop) == (o.stop or 0) and float(limit) == (o.limit or 0)
                   and int(filled) <= o.filled and int(qty) >= o.qty]
        need(matches and status != "Rejected", "order callback mismatch")
        if len(matches) == 1:
            o = matches[0]
            if name in ("Stop loss", "Profit target"):
                need(int(qty) <= initial.setdefault(o.id, int(qty)), "protective increase")
            else:
                need(int(qty) == o.qty, "order quantity")
            if status in TERMINAL:
                need(DBSTATE[o.status] == status and o.filled == int(filled) and o.qty == int(qty), "terminal order")
    return initial


# The offline reviewer loads a fresh evaluator per run and calls check_trade
# one reservation at a time. Keep its previously resolved IDs private.
_review_return_ids = set()


# The log writes seven fractional digits. Keep the last 100 ns tick at the
# inclusive boundary in v45 TrackFeePath (5 ms from the first distinct debit).
Posting = namedtuple("Posting", "value ticks utc")
BURST_TICKS = 5 * 10000


def cash_event(line):
    seq, value, utc = parse(POSTING, line)
    when = utc_time(utc)
    elapsed = when - datetime.min.replace(tzinfo=timezone.utc)
    ticks = ((elapsed.days * 86400 + elapsed.seconds) * 1000000 + elapsed.microseconds) * 10 + int(utc[-2])
    return int(seq), Posting(float(value), ticks, when)


def posted(posts, n):
    # The historical offline readiness adapter supplies a numeric map.
    p = posts[n]
    return p.value if isinstance(p, Posting) else p


def cash_path(lines, fills, posts, pre, executed, seq, before, cash, qty):
    by_id = {x.id: x for x in fills}
    first_exit = min(x.ticks for x in fills if x.exit)
    entered = closed = 0
    seen = set()
    last = before
    starts = {}
    settled = False
    previous_tick = 0
    n = pre
    entry_cash = before - qty * DEBIT
    paid = before
    entry_debits = []
    dispatches = []
    fee_cash = before - qty * FEE

    def matches(a, b):
        return abs(round(a - b, 9)) <= .005

    if not 0 <= DEBIT <= FEE or FEE <= 0:
        return False
    for line_number, line in enumerate(lines):
        text = line[24:]
        if not closed and (text.startswith("cancellation requested for remaining ") or
                           re.fullmatch(r"FPX\S+ returned order \S*", text)):
            # Checking an exit can still lead to a veto. Only a completed
            # action needs the debit for the quantity filled at that point.
            dispatches.append(((stamp(line), line_number), entered))
            continue
        if text.startswith("execution "):
            key = parse(EXEC, line)[0]
            if key in seen:
                continue
            seen.add(key)
            x = by_id[key]
            if x.entry:
                if closed:
                    return False
                entered += x.qty
            else:
                if entered != qty or not matches(paid, entry_cash):
                    return False
                closed += x.qty
            continue
        if not text.startswith("USD CashValue"):
            continue
        i = int(parse(POSTING, line)[0])
        event = posts[i] if isinstance(posts[i], Posting) else cash_event(line)[1]
        if not pre < i <= seq:
            continue
        value, tick = event.value, event.ticks
        if (i != n + 1 or value != posted(posts, i) or tick < previous_tick or
                not math.isfinite(value) or value <= 0):
            return False
        n, previous_tick = i, tick
        if value == last:
            continue
        if settled:
            return False
        exiting = closed > 0
        if exiting:
            if tick < first_exit or (closed == qty) != (i > executed):
                return False
            rate, origin = FEE - DEBIT, paid
        else:
            if tick >= first_exit or i > executed:
                return False
            rate, origin = DEBIT, before
        # Require both the callback and the database execution by this tick.
        available = sum(by_id[k].qty for k in seen
                        if bool(by_id[k].exit) == exiting and by_id[k].ticks <= tick)
        if not available:
            return False
        if (exiting and available == qty and i > executed and matches(value, cash)
                and not matches(cash, fee_cash)):
            # Preserve a single combined exit settlement. Once exit components
            # appear, the entire exit fee must precede the gross posting.
            if exiting in starts:
                if not matches(last, fee_cash) or not matches(paid - last, qty * rate):
                    return False
            settled = True
        else:
            if (rate <= 0 or value >= last or
                    round(origin - value - available * rate, 9) > .005 or
                    tick - starts.setdefault(exiting, tick) > BURST_TICKS):
                return False
        if not exiting:
            paid = value
            # CashValue is queued. Compare its UTC occurrence to the local
            # millisecond action stamp, using log order for ties.
            entry_debits.append(((local_ticks(tick - tick % 10000), line_number), paid))
        last = value
    for action_time, filled_units in dispatches:
        prior = [amount for debit_time, amount in entry_debits if debit_time < action_time]
        if len(prior) > 1 and not matches(before - prior[-1], filled_units * DEBIT):
            return False
    return (n == seq and closed == qty and matches(last, cash) and
            (settled or (matches(last, fee_cash) and matches(paid - last, qty * (FEE - DEBIT)))))


def check_trade(lines, day, orders, fills, posts, cursor, before, model, daily, floor, used, aliases=None):
    if aliases is None:
        aliases = submission_aliases(lines, orders.values(), fills, issue)
        for _, temp in aliases:
            need(temp not in _review_return_ids, "temporary ID reused across reservations")
            _review_return_ids.add(temp)
    marker = parse(r"recovery marker installed for (\S+), entry cutoff CT (\S+)", lines[0])
    slot, signal, side, size, st, tg, deadline, cash0, model0, room = parse(SUBMIT, lines[1])
    if not need(slot in SLOTS, "night slot entry"):
        return before, model, daily, cursor
    side, size, st, tg = map(int, (side, size, st, tg))
    start, cutoff, flat = session(day, SETTINGS["calendar"][day])[slot]
    submitted = stamp(lines[1])
    by = min(stamp(lines[-1]), after_guard(flat + 5 * MINUTE)) + TOL
    midnight = datetime.fromisoformat(day)
    if slot == "open":
        need(SETTINGS["calendar"][day] > "15:00" and st <= 400, "open settings")
        bars = (b + lag for b in range(540, 630, 15) for lag in range(3))
    else:
        bars = range(690, 855, 30)
        sl, tp = (177, 457) if side == 1 else (390, 130)
        need(st <= sl and tg == min(2 * st, tp), "midday settings")
    bar = next((m for m in bars if -TOL <= submitted - (midnight + m * MINUTE) <= 2 * MINUTE), None)
    key = (day, slot, None if slot == "open" else bar)
    need(bar is not None and key not in used, "signal timing or reuse")
    used.add(key)
    need(marker == (signal, cutoff.isoformat()) and deadline == flat.isoformat() and
         start - TOL <= stamp(lines[0]) <= submitted < cutoff and
         submitted <= stamp(lines[-1]) and trading_day(submitted) == day, "slot timing")
    # FastFunded50K.cs:2460, 2472, 2479-2493: preset 11 daily cap, stop/target bounds, two-level risk sizing and $100 margin.
    need(daily < FUNDED_DAY_CAP, "funded daily cap")
    need(signal.startswith("FPL" if side == 1 else "FPS") and 1 <= size <= MAX and st >= 1 and 1 <= tg <= 2 * st,
         "entry settings")
    room_exp = min(model, before - BASE) - floor
    need(amounts([cash0, model0, room], [before, model, room_exp]), "submission balances")
    risk = RISK_LOCK if floor >= FLOOR_LOCK else RISK_BELOW
    def planned(r):
        return min(MAX, max(1, math.floor(risk * r / (st * .5))),
                   math.floor((r - FUNDED_MARGIN) / (st * .5 + COST)))
    need(planned(float(room) - .005001) <= size <= planned(float(room) + .005001), "funded sizing")
    need(lines[-1][24:] == "retired " + signal + ", flat and cleaned up, recovery marker cleared, status trading",
         "retirement")
    entry, = [o for o in orders.values() if o.name == signal]
    entries = [x for x in fills if x.order == entry.id]
    keys = {x.id for x in entries}
    others = [o for o in orders.values() if o.oco in keys or re.fullmatch(r"FPX\d+_" + signal, o.name)]
    group = [entry] + others
    ids = {o.id for o in group}
    relevant = [x for x in fills if x.order in ids]
    exits = [x for x in relevant if x.order != entry.id]
    qty = sum(x.qty for x in entries)
    need(entry.action == (0 if side == 1 else 3) and entry.type == 1 and not entry.oco and not entry.stop and
         not entry.limit and entry.qty == size and entry.filled == qty and sum(x.qty for x in exits) == qty,
         "entry or exit quantity")
    for o in group:
        xs = [x for x in relevant if x.order == o.id]
        need(o.filled == sum(x.qty for x in xs) and 0 <= o.filled <= o.qty and
             (o.status == 2 if o.qty == o.filled else o.status == 1) and
             (not xs or same(o.average, sum(x.qty * x.price for x in xs) / o.filled, 1e-6)) and
             submitted - TOL <= local_ticks(o.ticks) <= by, "order evidence")
        for x in xs:
            need(x.name == o.name and x.id.startswith(o.id + "_") and x.qty > 0 and x.price > 0 and
                 x.price * 4 == round(x.price * 4) and x.direction == (0 if o.action in (0, 1) else 1) and
                 (x.entry, x.exit) == ((1, 0) if o == entry else (0, 1)) and
                 submitted - TOL <= local_ticks(x.ticks) <= by and
                 (o != entry or local_ticks(x.ticks) < cutoff), "execution terms")
    for x in exits:
        need(sum(f.qty if f.entry else -f.qty for f in relevant if f.ticks <= x.ticks) >= 0, "exit before entry")
    for i, line in enumerate(lines):
        t = line[24:]
        if t == f"entry return {signal} " or re.fullmatch(r"FPX\d+_\S+ returned order ", t):
            name = signal if t.startswith("entry ") else t.split()[0]
            order, = [o for o in group if o.name == name]
            later = (parse(ORDER_EVENT, l) for l in lines[i+1:] if l[24:].startswith("order "))
            if any(ev[:2] == (order.id, name) and ev[4] in TERMINAL for ev in later):
                lines[i] += order.id
    texts = [l[24:] for l in lines]
    er = [re.fullmatch(r"entry return (\S+) (\S+)", t) for t in texts if t.startswith("entry return ")]
    need(len(er) == 1 and er[0] and er[0][1] == signal and
         aliases.get((signal, er[0][2]), er[0][2]) == entry.id, "entry return")
    returned = []
    attempts = {o.name: o for o in others if o.name.startswith("FPX")}
    requests, left = {}, qty
    for t in texts:
        if t.startswith("applied "):
            left = qty - int(re.fullmatch(APPLIED, t)[4])
        m = re.fullmatch(r"exit \(.+\) checking (FPX\S+) qty (\d+) signed (-?\d+)", t)
        if m:
            need(int(m[2]) == left and int(m[3]) == side * left, "exit quantity")
            requests[m[1]] = left
        if t.startswith("FPX"):
            name, _, result = t.partition(" ")
            o = attempts.get(name)
            if result.startswith("returned order "):
                need(o and requests.get(name) == o.qty, "exit quantity")
                rid = result.removeprefix("returned order ")
                final = aliases.get((name, rid), rid)
                need(o and re.fullmatch(r"\d+", final) and final == o.id, "exit return")
                returned.append((name, final))
            else:
                need(o and (result == f"settled, terminal={o.filled} executed={o.filled}" or
                            (o.status == 1 and result.startswith("refused, "))), "exit outcome")
        elif t.startswith("pending "):
            need(any(t == f"pending {x.id} awaiting entry executions" for x in exits), "pending exit")
        elif t.startswith("retaining account evidence "):
            name, oid, status, n = RETAINED.fullmatch(t).groups()
            oid = aliases.get((name, oid), oid)
            need(any(o.name == name and (not oid or oid == o.id) and int(n) <= o.filled and
                     (status not in TERMINAL or (DBSTATE[o.status] == status and int(n) == o.filled))
                     for o in group), "unpaired order")
    need(len(returned) <= 2, "exit attempts")
    initial = order_events(lines, group, signal, aliases)
    protection(entries, others, exits, signal, side, st, tg, returned, initial)
    last = executions(lines, relevant, group, signal, day, qty)
    fees = sum(x.commission + x.fee for x in relevant)
    if DEBIT >= 0:
        need(all(x.commission == x.fee == 0 for x in relevant), "cash only fee difference")
    else:
        need(same(fees, qty * FEE), "execution fee difference")
    paid = sum(x.qty * x.price for x in entries)
    received = sum(x.qty * x.price for x in exits)
    gross = (received - paid) * side * 2
    net = gross - qty * COST
    cash = before + gross - qty * FEE
    daily += net
    model += net
    need(cash - BASE > floor, "floor breached")
    expected, = [parse(EXPECTED, l) for l in lines if l[24:].startswith("cash expected ")]
    confirmed, = [parse(CONFIRMED, l) for l in lines if l[24:].startswith("cash confirmed ")]
    need(amounts(expected[:-1], [cash, before, gross, net, fees]) and
         amounts(confirmed, [cash, cash - BASE, model, min(cash - BASE, model)]), "booked cash difference")
    closed = [parse(CLOSE, l) for l in lines if l[24:].startswith("closed ")]
    realized = [parse(r"realized model (\S+) " + MONEY, l) for l in lines if l[24:].startswith("realized model ")]
    need(len(realized) == int(qty > 0) and (not qty or
         (realized[0][0] == day and same(realized[0][1], net))), "realized model")
    if qty:
        (direction, units, ep, xp, closer, balance, pnl, date_), = closed
        need(direction == ("long" if side == 1 else "short") and int(units) == qty and closer == last and
             same(ep, paid / qty, 1e-6) and same(xp, received / qty, 1e-6) and
             amounts([balance, pnl], [model, daily]) and date_ == day, "booked close difference")
        observed = [l for l in lines if l[24:].startswith("cash observed ")]
        cached, update, seq, pre = parse(OBSERVED, observed[-1])
        seq, pre = int(seq), int(pre)
        if not need(cursor <= pre <= int(expected[-1]) < seq <= len(posts), "cash sequence"):
            raise ValueError()
        need(amounts([cached, update, posted(posts, seq)], [cash] * 3), "cash posting")
        need(all(same(posted(posts, n), before) for n in range(cursor + 1, pre + 1)), "idle cash movement")
        if DEBIT >= 0:
            need(any(same(posted(posts, n), before - qty * DEBIT) for n in range(pre + 1, seq)) or DEBIT == 0,
                 "entry debit unverified")
            need(cash_path(lines, relevant, posts, pre, int(expected[-1]), seq, before, cash, qty),
                 "unexplained cash movement")
        else:
            debit = sum(x.commission + x.fee for x in entries)
            need(all(before - debit - .005001 <= posted(posts, n) <= before + .005001 or
                     cash - .005001 <= posted(posts, n) <= cash + fees + .005001 for n in range(pre + 1, seq + 1)),
                 "unexplained cash movement")
        if same(before, cash):
            need(any(not same(posted(posts, n), before) for n in range(pre + 1, seq)), "cash movement unverified")
        cursor = seq
    else:
        need(not closed and not others, "zero fill activity")
    for oid in ids:
        del orders[oid]
    if day == DAY:
        EVIDENCE["slots"][slot]["entries"] += int(qty > 0)
        EVIDENCE["slots"][slot]["micros"] += qty
        EVIDENCE["slots"][slot]["pairs"] += len(entries)
        EVIDENCE["slots"][slot]["exits"] += len(exits)
    return cash, model, daily, cursor


def ledger(state, ex, od, cash):
    rec, segment = state["record"], state["segment"]
    aliases = submission_aliases(segment, od, ex, issue)
    # Cover the whole open run at each check. Isolate earlier rows by the first trading date
    # and freeze that history on enable. Works for both fresh and previously reconciled DEMO accounts.
    prior_ex = [r for r in ex if trading_day(local_ticks(r[0])) < FIRST]
    prior_od = [r for r in od if trading_day(local_ticks(r[10])) < FIRST]
    prior = digest([prior_ex, prior_od])
    fills = [Fill(*r)._replace(order=str(r[8])) for r in ex if trading_day(local_ticks(r[0])) >= FIRST]
    orders = {str(r[0]): Order(*r)._replace(id=str(r[0])) for r in od if trading_day(local_ticks(r[10])) >= FIRST}
    need(all(x.instrument == BASE_INSTRUMENT and x.order in orders for x in fills)
         and all(o.instrument == BASE_INSTRUMENT for o in orders.values()), "contract or orphan fill")
    if MODE == "START":
        need(not orders and not fills, "opening inventory")
        floor = float(rec["floor"])
        opening = cash
        # FastFunded50K.cs:5431-5437 (RFF1b 5.7): a brand-new account starts at BASE with floor -2000.
        if not prior_ex and not prior_od:
            need(same(opening, BASE) and same(floor, -TRAILING), "funded first startup")
        # FastFunded50K.cs:5333-5335, 5352: BeginDay evaluates FAILED and STUCK (< 400 room) on first start too.
        need(opening - BASE > floor and opening - BASE - floor >= STUCK_ROOM, "funded room")
        EVIDENCE["pin"] = dict(day=FIRST, run=state["run"], prefix=state["prefix"], history=prior,
                               cash=opening, floor=floor)
    else:
        need(PIN["history"] == prior, "prior history changed")
        opening, floor = PIN["cash"], PIN["floor"]
    days = sorted(d for d, v in SETTINGS["calendar"].items() if FIRST <= d <= DAY and v != "closed")
    need(days and days[0] == FIRST and days[-1] == DAY, "calendar")
    posts = {}
    for line in segment:
        if line[24:].startswith("USD CashValue"):
            seq, event = cash_event(line)
            need(seq == len(posts) + 1 and math.isfinite(event.value) and
                 (not posts or event.ticks >= posts[len(posts)].ticks) and
                 event.utc <= state["samples"][1][0] + TOL and
                 local_ticks(event.ticks) <= stamp(line) + TOL, "cash event history")
            posts[seq] = event
    EVIDENCE["slots"] = {k: dict(entries=0, micros=0, pairs=0, exits=0) for k in SLOTS}
    seen_ids, repeats = set(), set()
    sessions = []
    active = []
    day = None
    cursor = 0
    balance = opening
    model, daily = opening - BASE, 0
    expect_reminder = None
    last_session_avail = None
    used, close_pending, last_session = set(), False, None
    for line in segment:
        text = line[24:]
        # FastFunded50K.cs:5460-5462: informational payout reminder follows session immediately; never deducts cash.
        if text.startswith("funded: "):
            m = re.fullmatch(FUNDED_REMINDER, text)
            need(not active and last_session_avail is not None and bool(m) and
                 same(m[1], last_session_avail) and last_session_avail >= PAYOUT_MIN - 0.005001,
                 "payout reminder mismatch")
            if m:
                EVIDENCE["payoutReminders"] += 1
            expect_reminder = None
            last_session_avail = None
            continue
        if expect_reminder is not None:
            issue("payout reminder mismatch")
            expect_reminder = None
        last_session_avail = None
        if text.startswith("cash changed outside a trade"):
            issue("unexplained cash difference")
        if text.startswith(("FAILED:", "STUCK:", "PASSED:", "REPLACE:")):
            issue("funded status stopped")
        if text.startswith("execution "):
            seen_ids.add(parse(EXEC, line)[0])
            if text in repeats:
                continue
            repeats.add(text)
        elif text.startswith("duplicate execution "):
            need(text.removeprefix("duplicate execution ") in seen_ids, "unpaired execution")
        elif text.startswith("order "):
            ev = parse(ORDER_EVENT, line)[:-1]
            if ev[0] and ev[4] in TERMINAL:
                if ev in repeats:
                    continue
                repeats.add(ev)
        if text.startswith("prior confirmed close"):
            need(not active and text.startswith("prior confirmed close "), "rollover close mismatch")
        if text.startswith("session "):
            last_session = stamp(line)
            need(not active, "reservation crosses session")
            day, *numbers = parse(SESSION, line)
            if sessions:
                need(close_pending == (day != sessions[-1]), "rollover close mismatch")
            close_pending = False
            if not sessions or day != sessions[-1]:
                if sessions:
                    # FastFunded50K.cs:5347: EOD trailing floor ratchet uses confirmedProfit; FundedDayEnd is Analyzer-only.
                    floor = max(floor, min(balance - BASE - TRAILING, FLOOR_LOCK))
                model, daily = balance - BASE, 0
                # FastFunded50K.cs:5333-5335, 5352: BeginDay checks FAILED and STUCK (< 400 room).
                need(balance - BASE > floor and balance - BASE - floor >= STUCK_ROOM, "funded room")
                sessions.append(day)
            room = min(model, balance - BASE) - floor
            need(trading_day(stamp(line)) == day and
                 amounts(numbers, [balance, model, floor, room, daily]), "session balances")
            avail = min(model, balance - BASE) - PAYOUT_BASE
            last_session_avail = avail
            if MODE == "START":
                avail = min(float(rec["confirmedProfit"]), float(rec["modelProfit"])) - PAYOUT_BASE
            expect_reminder = avail if avail >= PAYOUT_MIN + (0 if MODE == "START" else .005) else None
        if text.startswith("recovery marker"):
            need(not active and day is not None, "unpaired reservation")
            need(last_session is not None and -TOL <= stamp(line) - last_session <= 2 * MINUTE + TOL,
                 "missing entry reconciliation")
            last_session = None
            active = [line]
        elif active:
            active.append(line)
            if text.startswith("retired "):
                need(sum(l[24:].startswith("submitting ") for l in active) == 1, "duplicate submission")
                balance, model, daily, cursor = check_trade(active, day, orders, fills, posts, cursor,
                                                           balance, model, daily, floor, used, aliases)
                active = []
        elif text.startswith("prior confirmed close "):
            need(not close_pending, "rollover close mismatch")
            close_pending = True
            m = re.fullmatch(PRIOR_CLOSE, text)
            if not m:
                issue("rollover close mismatch")
            else:
                pday, pprof = m.groups()
                if not sessions:
                    need(pday < FIRST and same(pprof, opening - BASE) and
                         floor + .005001 >= min(float(pprof) - TRAILING, FLOOR_LOCK), "rollover close mismatch")
                else:
                    need(pday == sessions[-1] and same(pprof, balance - BASE), "rollover close mismatch")
        elif text.startswith(("submitting ", "entry return ", "execution ", "applied ", "retired ", "closed ",
                              "cash expected ", "cash confirmed ", "order ", "FPX", "pending ", "retaining account evidence ")):
            issue("orphan trade event")
    if expect_reminder is not None:
        issue("payout reminder mismatch")
    need(not close_pending, "rollover close mismatch")
    need(not active and not orders, "entry or order not closed")
    need(sessions == days, "session history")
    need(all(same(posted(posts, n), balance) for n in range(cursor + 1, len(posts) + 1)), "idle cash movement")
    need(amounts([cash, rec["confirmedProfit"], rec["modelProfit"], rec["dayPnl"], rec["floor"]],
                 [balance, balance - BASE, model, daily, floor]), "state cash difference")
    EVIDENCE["paired"] = not EVIDENCE["issues"]


def reconcile(state, ex, cash):
    """Independent daily arithmetic using signed database executions, no logged trade totals.
    Follows FastFunded50K.cs BeginDay (floor ratchet, STUCK/FAILED room) and R145 payout rules
    (FundedDayEnd is Analyzer-only; live mode never deducts simulated payouts).
    """
    rec = state["record"]
    proceeds = {}
    times_by_day = {}
    for row in ex:
        x = Fill(*row)
        t = local_ticks(x.ticks)
        day = trading_day(t)
        if day < FIRST:
            continue
        if day not in proceeds:
            proceeds[day] = [0, 0, 0, 0]
            times_by_day[day] = []
        p = proceeds[day]
        signed = (1 if x.direction == 0 else -1) * x.qty
        p[0] += signed
        p[1] -= signed * x.price * 2
        p[2] += x.qty * x.entry
        p[3] += x.commission + x.fee
        times_by_day[day].append(t)
    total = PIN["cash"]
    floor = PIN["floor"]
    days = [day for day, value in sorted(SETTINGS["calendar"].items()) if FIRST <= day <= DAY and value != "closed"]
    need(not set(proceeds).difference(days), "unexpected trading date")
    need(total - BASE > floor and total - BASE - floor >= STUCK_ROOM, "funded room")
    for day in days:
        if day > FIRST:
            floor = max(floor, min(total - BASE - TRAILING, FLOOR_LOCK))
            need(total - BASE > floor and total - BASE - floor >= STUCK_ROOM, "funded room")
        windows = session(day, SETTINGS["calendar"][day])
        earliest = min((s for s, _, _ in windows.values()), default=None)
        for t in times_by_day.get(day, ()):
            need(earliest is not None and t >= earliest - TOL, "night slot entry")
        signed, gross, units, reported = proceeds.get(day, (0, 0, 0, 0))
        need(signed == 0 and same(reported, 0 if DEBIT >= 0 else units * FEE), "daily quantity or fees")
        pnl = gross - COST * units
        model = total - BASE + pnl
        total += gross - units * FEE
        need(total - BASE > floor, "floor breached")
    need(amounts([cash, rec["confirmedProfit"], rec["modelProfit"], rec["dayPnl"], rec["floor"]],
                 [total, total - BASE, model, pnl, floor]), "reconciliation difference")
    EVIDENCE.update(dailyMicros=units, dailyExecutions=sum(trading_day(local_ticks(e[0])) == DAY for e in ex))
