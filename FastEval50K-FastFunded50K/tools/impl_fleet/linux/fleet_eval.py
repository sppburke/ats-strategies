#!/usr/bin/env python3
"""Private Fleet v2 configuration, evidence validation, risk accounting and polling."""

import asyncio
from collections import defaultdict
from contextlib import contextmanager
from copy import deepcopy
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import re
import signal
import stat
import subprocess
import sys
import tempfile
import time
from zoneinfo import ZoneInfo

CT = ZoneInfo("America/Chicago")
UTC = timezone.utc
SLOTS = {"morning": (8, 30), "open": (11, 15), "midday": (14, 30), "close": (15, 5)}
ALIAS = r"(lucid|boxcar|mffu|fundednext)_([ef])[1-9][0-9]?"
FEEDS = {
    "lucid": {"tradovate", "cqg"},
    "boxcar": {"rithmic"},
    "mffu": {"tradovate"},
    "fundednext": {"tradovate", "cqg"},
}
# Inactive builds have no alias.env. Pin them independently of the host's reply.
SOURCES = {
    "FastEval50K": ("v49", "19f303254050d648421d947725f1afb75aa24c0152e5c4f69fdf7fc02cd1e557"),
    "FastFunded50K": ("v10", "36717c41b2e26fbca647dfa76a8cf75c90bac2580b44ddfb85bfff57b56896a8"),
    "FastEval50K_MFFU": ("v3", "64aac0e38b115e1216d6d12c434cfcafecd69c13d01e20e425596183cd04ea38"),
    "FastFunded50K_MFFU": ("v3", "8df0641a48c8bf18d94925cc79533b122af7b2eef608119a9e40cc5302798a4b"),
}
HASH = r"[a-f0-9]{64}"
GUID = r"[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}"
WIRE_LIMIT = 256 * 1024
ISSUES = set(
    "HOLD RESERVATION WORKING EXPOSURE RECOVERY MANUAL CONNECTION CASH PENDING_CASH FEE GRAMMAR INCOMPLETE".split()
)
ENV_KEYS = """HOST_ID FIRM FEED BOT CONTRACT STAGE REVISION BINDING LIVE_SSH_HOST LIVE_SSH_USER
LIVE_SSH_PORT LIVE_SSH_KEY LIVE_KNOWN_HOSTS LIVE_SSH_TIMEOUT LIVE_EXPECTED_BUILD
LIVE_EXPECTED_START_BALANCE LIVE_EXPECTED_MAX_MICROS LIVE_EXPECTED_VERIFIED_FEE
LIVE_EXPECTED_COST_PER_MICRO LIVE_EXPECTED_ABANDON_ROOM CASH_ONLY_ENTRY_PER_MICRO
LIVE_EXPECTED_SOURCE_SHA256 LIVE_EXPECTED_DLL_SHA256 LIVE_EXPECTED_MVID DISK_MVID
LIVE_MAX_HB_AGE STAGE2_REOPEN_CT""".split()
COMMON = "protocol op host firm feed revision inventoryOk dllSha256 "
STATE = COMMON + (
    "alias binding profileSha256 bot build sourceSha256 loadedMvid contract processCount "
    "timezone tradeDate identityOk runTag heartbeat record settings since count prefixTag "
    "fullTag signedQty workingOrders pendingSides intervals issues measuredFeePerSideUSD"
)
FLAGS = "completed held manualHold stateOk validated recoveryRequired"
HISTORY = "tradeDate peakEodEquity previousProfit cycleNet bestDay"
CURSOR = "host alias binding bot profileSha256 count fullTag runTag auditUtc floor start history"


class Invalid(ValueError):
    pass


def need(value, reason="INCOMPLETE"):
    if not value:
        raise Invalid(reason)


def keys(obj, spec):
    need(type(obj) is dict and obj.keys() == set(spec.split()))


def unique(pairs):
    d = dict(pairs)
    need(len(d) == len(pairs))
    return d


def decode(data):
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique, parse_constant=lambda _: need(False))


def number(x):
    need(type(x) in (int, float) and math.isfinite(x) and abs(x) < 1e10)
    return x


def integer(x, lo=0, hi=99999999):
    need(type(x) is int and lo <= x <= hi)
    return x


def decimal(s):
    need(re.fullmatch(r"-?(?:0|[1-9][0-9]{0,7})(?:\.[0-9]{1,2})?", s))
    return Decimal(s)


def natural(s, lo=1, hi=99999999):
    need(re.fullmatch(r"[1-9][0-9]{0,7}", s))
    return integer(int(s), lo, hi)


def utc(s):
    need(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,7})?(?:Z|\+00:00)", s))
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def day(s):
    d = date.fromisoformat(s)
    need(d.isoformat() == s)
    return d


def trading_day(instant):
    return (instant.astimezone(CT) + timedelta(hours=7)).date()


def matrix(alias, firm, feed, bot, maximum):
    m = re.fullmatch(ALIAS, alias)
    need(m and m[1] == firm and feed in FEEDS[firm], "POLICY")
    expected = "FastEval50K" if m[2] == "e" else "FastFunded50K"
    need(bot == expected + ("_MFFU" if firm == "mffu" else ""), "POLICY")
    integer(maximum, 1, 30 if firm == "mffu" else 40)


def private(path, directory=False):
    info = path.lstat()
    need(
        (stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode) and info.st_nlink == 1)
        and info.st_uid == os.getuid()
        and stat.S_IMODE(info.st_mode) == (0o700 if directory else 0o600),
        "PERMISSIONS",
    )
    return path


def mkdir(path):
    path.mkdir(mode=0o700, exist_ok=True)
    return private(path, True)


def read(path):
    need(private(path).stat().st_size <= 1048576)
    return path.read_bytes()


def parse_env(path):
    pairs = []
    for line in read(path).decode().splitlines():
        if not line or line.startswith("#"):
            continue
        k, v = line.split("=", 1)
        need(k in ENV_KEYS and v.strip() == v and not re.search(r"[\x00-\x1f]", v))
        pairs.append((k, v))
    cfg = unique(pairs)
    need(cfg.keys() == set(ENV_KEYS))
    return cfg


def profile_hash(c):
    parts = [
        c["host"],
        c["firm"],
        c["feed"],
        c["revision"],
        c["contract"],
        c["alias"],
        c["binding"],
        c["bot"],
        c["stage"],
        50000,
        c["maxMicros"],
        int(Decimal(str(c["turn"])) * 100),
        int(Decimal(str(c["cash"])) * 100),
        200,
        c["abandon"],
        c["reopen"],
    ]
    return hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()


def validate_history(h, funded):
    keys(h, HISTORY)
    day(h["tradeDate"])
    need(number(h["peakEodEquity"]) >= max(50000, 50000 + number(h["previousProfit"])))
    if funded:
        need(number(h["bestDay"]) >= 0)
        number(h["cycleNet"])
    else:
        need(h["cycleNet"] is None and h["bestDay"] is None)


def config(alias, enrollment, e):
    keys(enrollment, "host binding history")
    need(e["HOST_ID"] == enrollment["host"] and re.fullmatch(r"[a-z][a-z0-9-]{0,31}", e["HOST_ID"]))
    need(e["BINDING"] == enrollment["binding"] and re.fullmatch(r"[a-f0-9]{32}", e["BINDING"]))
    maximum = natural(e["LIVE_EXPECTED_MAX_MICROS"])
    firm, feed, bot = e["FIRM"], e["FEED"], e["BOT"]
    matrix(alias, firm, feed, bot, maximum)
    need(re.fullmatch(r"MNQ (?:(?:03|06|09|12)-|MAR|JUN|SEP|DEC)[0-9]{2}", e["CONTRACT"]))
    need(e["LIVE_EXPECTED_START_BALANCE"] == "50000" and decimal(e["LIVE_EXPECTED_COST_PER_MICRO"]) == 2)
    build = e["LIVE_EXPECTED_BUILD"]
    need(build == SOURCES[bot][0])
    for k in ("LIVE_EXPECTED_SOURCE_SHA256", "LIVE_EXPECTED_DLL_SHA256"):
        need(re.fullmatch(HASH, e[k]))
    for k in ("LIVE_EXPECTED_MVID", "DISK_MVID"):
        need(re.fullmatch(GUID, e[k]))
    stage, reopen = e["STAGE"], e["STAGE2_REOPEN_CT"]
    need(stage in ("verified", "observe", "calibrate"))
    if stage == "calibrate":
        need(datetime.strptime(reopen, "%Y-%m-%dT%H:%M").isoformat(timespec="minutes") == reopen)
    else:
        need(not reopen)
    turn, cash = map(decimal, (e["LIVE_EXPECTED_VERIFIED_FEE"], e["CASH_ONLY_ENTRY_PER_MICRO"]))
    if turn == -1:
        need(stage != "verified" and maximum == 1 and cash == -1)
    else:
        need(stage == "verified" and 0 < turn <= Decimal("2.90"))
        need(cash == -1 or (0 <= cash <= turn and abs(2 * cash - turn) <= Decimal(".02")))
    need(
        e["LIVE_SSH_USER"] == "fleetwatch_ro"
        and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.-]{0,252}", e["LIVE_SSH_HOST"])
    )
    for key in ("LIVE_SSH_KEY", "LIVE_KNOWN_HOSTS"):
        need(re.fullmatch(r"/[a-zA-Z0-9_./+-]+", e[key]))
        private(Path(e[key]))
    ssh = (
        e["LIVE_SSH_HOST"],
        natural(e["LIVE_SSH_PORT"], 1, 65535),
        e["LIVE_SSH_KEY"],
        e["LIVE_KNOWN_HOSTS"],
        natural(e["LIVE_SSH_TIMEOUT"], 1, 30),
    )
    history = enrollment["history"]
    if history is not None:
        validate_history(history, bot.startswith("FastFunded"))
    c = dict(
        alias=alias,
        host=e["HOST_ID"],
        binding=e["BINDING"],
        firm=firm,
        feed=feed,
        bot=bot,
        contract=e["CONTRACT"],
        stage=stage,
        revision=natural(e["REVISION"]),
        build=build,
        sourceSha256=e["LIVE_EXPECTED_SOURCE_SHA256"],
        dllSha256=e["LIVE_EXPECTED_DLL_SHA256"],
        loadedMvid=e["LIVE_EXPECTED_MVID"],
        diskMvid=e["DISK_MVID"],
        maxMicros=maximum,
        turn=float(turn),
        cash=float(cash),
        abandon=natural(e["LIVE_EXPECTED_ABANDON_ROOM"], 60),
        reopen=reopen,
        age=natural(e["LIVE_MAX_HB_AGE"], 1, 30),
        ssh=ssh,
        history=history,
    )
    c["profileSha256"] = profile_hash(c)
    return c


def check_retired(retired):
    need(type(retired) is dict, "ROSTER")
    for alias, binding in retired.items():
        m = re.fullmatch(ALIAS, alias)
        need(m and m[2] == "e" and re.fullmatch(r"[a-f0-9]{32}", binding), "ROSTER")
    need(len(set(retired.values())) == len(retired), "ROSTER")


def config_root():
    return Path(os.environ.get("FLEET_CONFIG_DIR", Path.home() / ".config/live_watch"))


def read_registry(root):
    private(root, True)
    registry = decode(read(root / "fleet.json"))
    revision = integer(registry.pop("revision", 1), 1)
    retired = registry.pop("retired", {})
    off_until = registry.pop("off_until", None)
    if off_until is not None:
        try:
            day(off_until)
        except (TypeError, ValueError) as exc:
            raise Invalid("ROSTER") from exc
    check_retired(retired)
    keys(registry, "schema accounts shortened")
    integer(registry["schema"], 2, 2)
    need(type(registry["shortened"]) is list)
    shortened = {day(s) for s in registry["shortened"]}
    return registry, shortened, revision, retired, off_until


def load_roster(root):
    registry, shortened, revision, retired, _ = read_registry(root)
    expected = registry["accounts"]
    need(type(expected) is dict and expected and all(re.fullmatch(ALIAS, a) for a in expected))
    folder = private(root / "fleet.d", True)
    need({p.name for p in folder.iterdir()} == {a + ".env" for a in expected}, "ROSTER")
    profiles, hosts, sources, endpoints, bindings = {}, {}, {}, {}, set()
    for alias, enrollment in expected.items():
        c = config(alias, enrollment, parse_env(folder / (alias + ".env")))
        need(c["binding"] not in bindings)
        bindings.add(c["binding"])
        host = c["host"]
        pins = tuple(
            c[k] for k in ("firm", "feed", "contract", "revision", "ssh", "dllSha256", "diskMvid", "loadedMvid")
        )
        need(hosts.setdefault(host, pins) == pins)
        need(endpoints.setdefault(c["ssh"][0].lower(), host) == host)
        source = (c["build"], c["sourceSha256"])
        need(sources.setdefault((host, c["bot"]), source) == source)
        profiles[alias] = c
    need(not (profiles.keys() & retired.keys() or bindings.intersection(retired.values())), "ROSTER")
    return profiles, shortened, revision, retired


def match(w, c, names):
    for k in names.split():
        need(type(w[k]) is type(c[k]) and w[k] == c[k], "IDENTITY")


def common(w, c, operation):
    need(w["protocol"] == "fleet.v2" and w["op"] == operation and w["inventoryOk"] is True)
    match(w, c, "host firm feed revision dllSha256")


def verify(w, group):
    keys(w, COMMON + "diskMvid roster sources")
    first = next(iter(group.values()))
    common(w, first, "verify")
    match(w, first, "diskMvid")
    need(type(w["roster"]) is list and type(w["sources"]) is list)
    seen, installed = set(), {}
    for row in w["roster"]:
        keys(row, "alias bot binding profileSha256")
        a = row["alias"]
        need(a in group and a not in seen)
        seen.add(a)
        match(row, group[a], "alias bot binding profileSha256")
    need(seen == group.keys(), "ROSTER")
    for row in w["sources"]:
        keys(row, "bot build sha256")
        bot = row["bot"]
        need(bot in SOURCES and bot not in installed, "BINARY")
        need(bot.endswith("_MFFU") == (first["firm"] == "mffu"), "BINARY")
        need(row["build"] == SOURCES[bot][0] and re.fullmatch(HASH, row["sha256"]), "BINARY")
        installed[bot] = row["build"], row["sha256"]
    for c in group.values():
        need(installed.get(c["bot"]) == (c["build"], c["sourceSha256"]), "BINARY")
    for bot in installed.keys() - {c["bot"] for c in group.values()}:
        need(installed[bot] == SOURCES[bot], "BINARY")


def validate_cursor(prev, c):
    keys(prev, CURSOR + (" revision" if "revision" in prev else ""))
    match(prev, c, "host alias binding bot")
    # A host roster edit can advance the revision of continuing aliases. Prove
    # the old hash with that revision alone changed, keeping all cursor checks.
    old_revision = integer(prev.get("revision", 1), 1, c["revision"])
    if old_revision < c["revision"] and prev["profileSha256"] != c["profileSha256"]:
        need(prev["profileSha256"] == profile_hash(dict(c, revision=old_revision)), "IDENTITY")
    else:
        match(prev, c, "profileSha256")
    integer(prev["count"], 1)
    need(number(prev["start"]) == 50000 and -2000 <= number(prev["floor"]) <= 100)
    need(all(re.fullmatch(HASH, prev[k]) for k in ("fullTag", "runTag")))
    utc(prev["auditUtc"])
    validate_history(prev["history"], c["bot"].startswith("FastFunded"))


def validate_state(w, c, slot, now, prev=None):
    keys(w, STATE)
    common(w, c, "state")
    match(w, c, "alias bot binding profileSha256 build sourceSha256 loadedMvid contract")
    need(w["identityOk"] is True and w["timezone"] in ("America/Chicago", "Central Standard Time"))
    integer(w["processCount"], 1, 1)
    settings = w["settings"]
    keys(settings, "maxMicros verifiedRoundTurn")
    matrix(w["alias"], w["firm"], w["feed"], w["bot"], settings["maxMicros"])
    need(settings["maxMicros"] == c["maxMicros"] and number(settings["verifiedRoundTurn"]) == c["turn"])
    need(type(w["issues"]) is list and set(w["issues"]) <= ISSUES)
    d = day(w["tradeDate"])
    need(d == trading_day(now) and d.weekday() < 5, "DATE")
    rec = w["record"]
    keys(rec, "start floor confirmedProfit modelProfit dayPnl status")
    for key in rec.keys() - {"status"}:
        number(rec[key])
    need(rec["status"] in ("", "FAILED", "STUCK", "PASSED", "RECOVERY", "REPLACE"))
    need(rec["start"] == 50000 and -2000 <= rec["floor"] <= 100)
    for k in ("runTag", "prefixTag", "fullTag"):
        need(re.fullmatch(HASH, w[k]))
    integer(w["since"])
    integer(w["count"], 1)
    need(w["count"] >= w["since"], "TRUNCATED")
    if prev is not None:
        validate_cursor(prev, c)
        need(w["runTag"] == prev["runTag"], "RESTART")
        need(w["since"] == prev["count"] and w["prefixTag"] == prev["fullTag"], "PREFIX")
        need(rec["floor"] >= prev["floor"], "FLOOR")
    else:
        need(w["since"] == 0, "OFFSET")
    need((w["count"] == w["since"]) == (w["prefixTag"] == w["fullTag"]), "PREFIX")
    need(type(w["heartbeat"]) is list and len(w["heartbeat"]) == 2)
    previous = utc(prev["auditUtc"]) if prev else None
    samples = []
    faults = set(w["issues"])
    for sample in w["heartbeat"]:
        keys(sample, "sampleUtc dispatchUtc auditUtc " + FLAGS)
        for k in FLAGS.split():
            need(type(sample[k]) is bool)
        need(sample["completed"] and sample["stateOk"] and sample["validated"], "HEARTBEAT")
        if sample["held"] or sample["manualHold"] or sample["recoveryRequired"]:
            faults.add("HOLD")
        stamp, dispatch, audit = (utc(sample[k]) for k in ("sampleUtc", "dispatchUtc", "auditUtc"))
        need(
            stamp - timedelta(seconds=c["age"]) <= dispatch <= audit <= stamp + timedelta(seconds=2)
            and -2 <= (now - stamp).total_seconds() <= c["age"],
            "STALE",
        )
        need(previous is None or dispatch > previous, "REPLAY")
        previous = audit
        samples.append(stamp)
    need(7 <= (samples[1] - samples[0]).total_seconds() <= 30, "SAMPLE")
    need(now - audit <= timedelta(seconds=c["age"]), "STALE")
    need(trading_day(audit) == d, "DATE")
    if slot in SLOTS:
        boundary = datetime(d.year, d.month, d.day, *SLOTS[slot], tzinfo=CT)
        need(boundary < audit and boundary < now, "SLOT")
    if c["stage"] == "calibrate":
        reopen = datetime.fromisoformat(c["reopen"]).replace(tzinfo=CT)
        need(audit > reopen and trading_day(reopen) == d, "REOPEN")
    maximum = c["maxMicros"]
    integer(w["signedQty"], -maximum, maximum)
    integer(w["workingOrders"])
    need(type(w["pendingSides"]) is list and all(integer(s, -1, 1) for s in w["pendingSides"]))
    need(type(w["intervals"]) is list)
    end = None
    for item in w["intervals"]:
        keys(item, "fromUtc toUtc qty")
        start, stop = utc(item["fromUtc"]), utc(item["toUtc"])
        need(
            (end is None or end <= start)
            and start < stop <= samples[-1]
            and integer(item["qty"], -maximum, maximum)
        )
        end = stop
    if w["signedQty"]:
        need(end == samples[-1] and w["intervals"][-1]["qty"] == w["signedQty"])
    measured = w["measuredFeePerSideUSD"]
    if measured is not None:
        need(0 < number(measured) <= 1.45, "FEE")
        if c["turn"] > 0:
            need(measured == c["turn"] / 2, "FEE")
    elif w["intervals"]:
        faults.add("FEE")
    if w["signedQty"] or w["pendingSides"] or w["workingOrders"]:
        faults.add("EXPOSURE")
    if rec["status"]:
        faults.add("STATUS")
    if c["stage"] != "verified":
        faults.add("UNQUALIFIED")
    if c["stage"] == "observe" and w["intervals"]:
        faults.add("EXPOSURE")
    return faults


def hedge(states, expected, uncertain=False):
    """Sweep half-open intervals across all MNQ expiries, including positions now flat."""
    if any(s["firm"] not in FEEDS for s in states.values()):
        return "POLICY", 0, 0
    if set(states) != set(expected):
        return "UNKNOWN", 0, 0
    events = []
    for alias, s in states.items():
        for i in s["intervals"]:
            events.append((utc(i["fromUtc"]), 1, alias, i["qty"]))
            events.append((utc(i["toUtc"]), 0, alias, i["qty"]))
    long = short = peak_long = peak_short = 0
    overlap = False
    for _, opening, _, qty in sorted(events):
        delta = abs(qty) * (1 if opening else -1)
        if qty > 0:
            long += delta
            peak_long = max(long, peak_long)
        else:
            short += delta
            peak_short = max(short, peak_short)
        overlap |= bool(long and short)
    sides = {a: [s["signedQty"], *s["pendingSides"]] for a, s in states.items()}
    opposite = any(x * y < 0 for a in sides for b in sides if a != b for x in sides[a] for y in sides[b])
    if overlap:
        verdict = "POSSIBLE_HEDGE" if uncertain else "HEDGE"
    elif opposite:
        verdict = "POSSIBLE_HEDGE"
    elif uncertain:
        verdict = "UNKNOWN"
    else:
        verdict = "CLEAR"
    return verdict, peak_long, peak_short


def payout(firm, profit, cycle_net, best):
    ratio = 0 if firm == "mffu" else 40
    buffer = 2100
    reserve = 1500 if firm == "mffu" else 2000
    available = max(0, profit - buffer - reserve)
    consistent = cycle_net > 0 and (ratio == 0 or Decimal(str(best)) * 100 <= Decimal(str(cycle_net)) * ratio)
    return dict(
        consistencyPercent=ratio,
        cycleNet=cycle_net,
        bestDay=best,
        consistent=consistent,
        buffer=buffer,
        aboveBuffer=max(0, profit - buffer),
        aboveReserve=available,
        review=consistent and cycle_net >= 500 and available >= 500,
    )


def _missed_closes(stored, current, shortened, intervals):
    missed, excluded = 0, set()
    cursor = stored
    while cursor < current:
        if cursor.weekday() < 5 and cursor not in shortened:
            missed += 1
        else:
            excluded.add(cursor)
        cursor += timedelta(days=1)
    if excluded:
        for item in intervals:
            start, stop = utc(item["fromUtc"]), utc(item["toUtc"])
            first = trading_day(start)
            last = trading_day(max(start, stop - timedelta(microseconds=1)))
            if any(first <= d <= last for d in excluded):
                return None
    return missed


def risk(c, w, history, close, shortened, allow_rollover=False):
    rec = w["record"]
    profit, model, floor = rec["confirmedProfit"], rec["modelProfit"], rec["floor"]
    row = dict(
        floorUSD=rec["start"] + floor,
        cashRoom=profit - floor,
        sizingRoom=min(profit, model) - floor,
        confirmedProfit=profit,
        dayPnl=rec["dayPnl"],
        drawdown=None,
        payout=None,
    )
    problems = set()
    if min(row["cashRoom"], row["sizingRoom"]) <= 0:
        problems.add("BREACH")
    if not history:
        problems.add("HISTORY")
        return row, None, problems
    h = history.copy()
    rolled = False
    stored, current = day(h["tradeDate"]), day(w["tradeDate"])
    if stored != current:
        if not allow_rollover or c["bot"].startswith("FastFunded") or stored > current:
            problems.add("HISTORY")
            return row, None, problems
        missed = _missed_closes(stored, current, shortened, w["intervals"])
        if missed is None or missed > 1:
            problems.add("HISTORY")
            return row, None, problems
        rolled = True
        prev_profit = round(model - rec["dayPnl"], 8)
        peak = max(h["peakEodEquity"], rec["start"] + prev_profit)
        h.update(tradeDate=w["tradeDate"], previousProfit=prev_profit, peakEodEquity=peak)
        row["rolledCloses"] = missed
    equity = rec["start"] + profit
    peak = h["peakEodEquity"]
    if floor + 0.005 < min(100, peak - rec["start"] - 2000):
        problems.add("FLOOR")
    row["drawdown"] = max(0, peak - equity)
    if c["bot"].startswith("FastFunded"):
        net = round(profit - h["previousProfit"], 8)
        h["cycleNet"] = round(h["cycleNet"] + net, 8)
        h["bestDay"] = max(h["bestDay"], net)
        row["payout"] = payout(c["firm"], profit, h["cycleNet"], h["bestDay"])
    if close:
        tomorrow = current + timedelta(days=1)
        while tomorrow.weekday() >= 5 or tomorrow in shortened:
            tomorrow += timedelta(days=1)
        h.update(tradeDate=tomorrow.isoformat(), previousProfit=profit, peakEodEquity=max(peak, equity))
    return row, h if (close or rolled) else history, problems


def aggregate(rows, count):
    totals = {
        k: sum(row[k] for row in rows.values()) for k in ("confirmedProfit", "dayPnl", "cashRoom", "sizingRoom")
    }
    totals["drawdown"] = (
        sum(r["drawdown"] for r in rows.values())
        if len(rows) == count and all(r["drawdown"] is not None for r in rows.values())
        else None
    )
    totals["minimumSizingAlias"] = min(rows, key=lambda a: rows[a]["sizingRoom"], default=None)
    totals["minimumSizingRoom"] = min((r["sizingRoom"] for r in rows.values()), default=None)
    totals["breached"] = sorted(a for a, r in rows.items() if min(r["cashRoom"], r["sizingRoom"]) <= 0)
    return totals


def atomic(path, obj):
    private(path.parent, True)
    if path.exists() or path.is_symlink():
        private(path)
    fd, tmp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as out:
            json.dump(obj, out, separators=(",", ":"), allow_nan=False, sort_keys=True)
            out.flush()
            os.fsync(out.fileno())
        os.replace(tmp, path)
        parent = os.open(path.parent, os.O_DIRECTORY)
        try:
            os.fsync(parent)
        finally:
            os.close(parent)
    finally:
        Path(tmp).unlink(missing_ok=True)


def state_root():
    return Path(os.environ.get("FLEET_STATE_DIR", Path.home() / ".local/state/live_watch_fleet"))


@contextmanager
def pulse_state(today):
    # First enrollment requires an empty Fleet state directory.
    fleet = state_root()
    root = Path(os.environ.get("FLEET_PULSE_STATE_DIR", fleet.with_name(f"{fleet.name}_pulse")))
    need(not root.resolve().is_relative_to(fleet.resolve()), "PERMISSIONS")
    root.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    lock = mkdir(root) / "pulse.lock"
    with os.fdopen(os.open(lock, os.O_CREAT | os.O_WRONLY | os.O_NOFOLLOW, 0o600), "wb") as handle:
        private(lock)
        fcntl.flock(handle, fcntl.LOCK_EX)
        path = root / "pulse.json"
        try:
            saved = decode(read(path))
        except (FileNotFoundError, json.JSONDecodeError, UnicodeDecodeError):
            saved = None
        if isinstance(saved, dict) and saved.get("date") == today:
            state = deepcopy(saved)
            state.setdefault("aliases", {})
            state.setdefault("morning_alerted", False)
        else:
            state = dict(date=today, morning_alerted=False, aliases={})
        yield state
        if state != saved:
            atomic(path, state)


def record_morning(ok):
    now = datetime.now(UTC)
    with pulse_state(now.astimezone(CT).date().isoformat()) as state:
        if not ok and state.get("morning_status") == "OK":
            state["morning_alerted"] = False
        state.update(morning_status="OK" if ok else "ATTENTION", recorded_utc=now.isoformat())


def state_path(root, c):
    folder = root
    for k in ("host", "alias", "binding"):
        folder = mkdir(folder / c[k])
    return folder / "state.json"


def prior_states(root, profiles, revision=1, retired=None):
    index = root / "enrollments.json"
    existing = index.exists() or index.is_symlink()
    old_revision, archived = 1, {}
    if existing:
        saved = decode(read(index))
        need(type(saved) is dict, "CACHE")
        # Original schema-2 indices were plain alias -> cursor maps.
        if "accounts" in saved:
            keys(saved, "revision retired accounts")
            old_revision = integer(saved["revision"], 1)
            archived, saved = saved["retired"], saved["accounts"]
            check_retired(archived)
            need(type(saved) is dict, "CACHE")
    else:
        need(not list(root.iterdir()), "CACHE")
        saved = {}
    need(revision >= old_revision, "ROSTER")
    retired = retired or {}
    for a in saved.keys() - profiles.keys():
        prev = saved.pop(a)
        m = re.fullmatch(ALIAS, a)
        need(m and m[2] == "e" and prev["alias"] == a and a not in archived, "ROSTER")
        need(revision > old_revision or retired.get(a) == prev["binding"], "ROSTER")
        need(
            re.fullmatch(r"[a-z][a-z0-9-]{0,31}", prev["host"])
            and re.fullmatch(r"[a-f0-9]{32}", prev["binding"]),
            "CACHE",
        )
        need(decode(read(state_path(root, prev))) == prev, "CACHE")
        archived[a] = prev["binding"]
    check_retired(archived)
    need(retired.items() <= archived.items(), "ROSTER")
    need(not (profiles.keys() & archived.keys()), "ROSTER")
    need(not set(archived.values()).intersection(c["binding"] for c in profiles.values()), "ROSTER")
    for a, c in profiles.items():
        if a in saved:
            validate_cursor(saved[a], c)
            need(decode(read(state_path(root, c))) == saved[a], "CACHE")
        else:
            need(not state_path(root, c).exists(), "CACHE")
    if not existing:
        atomic(index, {})
    return saved, archived


async def ssh(c, request, deadline):
    host, port, key, known, limit = c["ssh"]
    args = [
        os.environ.get("FLEET_SSH_BIN", "/usr/bin/ssh"),
        "-F",
        "/dev/null",
        "-n",
        "-T",
        "-o",
        "BatchMode=yes",
        "-o",
        "StrictHostKeyChecking=yes",
        "-o",
        "UserKnownHostsFile=" + known,
        "-o",
        "GlobalKnownHostsFile=/dev/null",
        "-o",
        "IdentitiesOnly=yes",
        "-o",
        "PasswordAuthentication=no",
        "-o",
        "KbdInteractiveAuthentication=no",
        "-o",
        "ForwardAgent=no",
        "-o",
        "ForwardX11=no",
        "-o",
        "ClearAllForwardings=yes",
        "-o",
        "RequestTTY=no",
        "-o",
        "ConnectTimeout=" + str(limit),
        "-o",
        "ServerAliveInterval=15",
        "-o",
        "ServerAliveCountMax=2",
        "-i",
        key,
        "-p",
        str(port),
        "--",
        "fleetwatch_ro@" + host,
        request,
    ]
    timeout = min(limit, deadline - time.monotonic())
    need(timeout > 0, "TIMEOUT")
    proc = None
    try:
        async with asyncio.timeout(timeout):
            proc = await asyncio.create_subprocess_exec(
                *args,
                stdout=asyncio.subprocess.PIPE,
                stdin=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL,
                start_new_session=True,
            )
            data = bytearray()
            while buf := await proc.stdout.read(16384):
                data.extend(buf)
                need(len(data) <= WIRE_LIMIT, "WIRE")
            rc = await proc.wait()
            if rc == 1 and request.startswith("state ") and not data:
                raise Invalid("REMOTE_STATE")
            if rc == 1 and request == "verify" and not data:
                raise Invalid("VERIFY")
            need(rc == 0, "SSH")
            try:
                return decode(data)
            except (UnicodeDecodeError, json.JSONDecodeError, Invalid):
                raise Invalid("WIRE")
    finally:
        if proc is not None and proc.returncode is None:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            # Drain any remaining bounded pipe buffer before awaiting termination.
            await proc.stdout.read()
            await proc.wait()


def reason(error, default):
    if isinstance(error, Invalid):
        return str(error)
    return "TIMEOUT" if isinstance(error, TimeoutError) else default


async def poll(profiles, previous, slot, selected, deadline):
    states, failures = {}, defaultdict(set)
    groups = defaultdict(dict)
    for a, c in profiles.items():
        groups[c["host"]][a] = c

    async def host(group):
        if selected and selected not in group:
            return
        limit = asyncio.Semaphore(2)
        try:
            wire = await ssh(next(iter(group.values())), "verify", deadline)
            verify(wire, group)
        except Exception as exc:
            for a in group:
                failures[a].add(reason(exc, "VERIFY"))
            return

        async def fetch(a, c):
            async with limit:
                try:
                    prior = previous.get(a)
                    offset = prior["count"] if prior else 0
                    w = await ssh(c, f"state {a} {offset}", deadline)
                    faults = validate_state(w, c, slot, datetime.now(UTC), prior)
                    states[a] = w
                    failures[a].update(faults)
                except Exception as exc:
                    failures[a].add(reason(exc, "STATE"))

        await asyncio.gather(*(fetch(a, c) for a, c in group.items() if not selected or a == selected))

    await asyncio.gather(*(host(group) for group in groups.values()))
    return states, failures


def _next_weekday(d):
    nxt = d + timedelta(days=1)
    while nxt.weekday() >= 5:
        nxt += timedelta(days=1)
    return nxt


def check(root, profiles, shortened, slot, selected, deadline, revision=1, retired=None):
    if selected:
        need(selected in profiles, "ROSTER")
        states, failures = asyncio.run(poll(profiles, {}, slot, selected, deadline))
        need(selected in states, "EVIDENCE")
        w = states[selected]
        return not failures[selected], json.dumps(w, separators=(",", ":"), allow_nan=False)

    root.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    mkdir(root)
    previous, archived = prior_states(root, profiles, revision, retired)
    states, failures = asyncio.run(poll(profiles, previous, slot, None, deadline))
    decision_utc = datetime.now(UTC)
    # Earlier waves may have expired while other hosts or aliases were still polling.
    for a, w in list(states.items()):
        if decision_utc - utc(w["heartbeat"][1]["auditUtc"]) > timedelta(seconds=profiles[a]["age"]):
            failures[a].add("STALE")
        if failures[a] & {"STALE", "PENDING_CASH"}:
            del states[a]
    report, updated, notices = {}, previous.copy(), defaultdict(list)
    today = trading_day(decision_utc)
    next_session = _next_weekday(today)
    reminder = slot == "morning" and next_session in shortened
    incomplete = any(failures[a] - {"RESERVATION", "EXPOSURE", "WORKING"} for a in profiles)
    verdict, peak_long, peak_short = hedge(states, profiles, incomplete)
    if today in shortened:
        for a in profiles:
            if a not in states and failures[a] == {"REMOTE_STATE"}:
                notices[a].append("PLANNED_OFF_UNVERIFIED")
    for a, w in states.items():
        c = profiles[a]
        history = previous.get(a, c)["history"]
        row, next_history, problems = risk(
            c, w, history, slot == "close", shortened, allow_rollover=(a in previous)
        )
        failures[a].update(problems)
        if today in shortened:
            failures[a].add("SHORTENED")
        report[a] = row
        if not failures[a]:
            cursor = {
                k: w[k] for k in "host alias binding bot revision profileSha256 count fullTag runTag".split()
            }
            cursor.update(
                auditUtc=w["heartbeat"][-1]["auditUtc"],
                history=next_history,
                start=w["record"]["start"],
                floor=w["record"]["floor"],
            )
            validate_cursor(cursor, c)
            updated[a] = cursor
            if "rolledCloses" in row:
                notices[a].append(f"ROLLED({row['rolledCloses']})")
    problems = {a: sorted(f) for a, f in failures.items() if f}
    notices = {a: sorted(n) for a, n in notices.items() if n}
    ok = not problems and verdict == "CLEAR"
    summary = dict(
        slot=slot,
        checkedUtc=decision_utc.isoformat(),
        accounts=report,
        problems=problems,
        notices=notices,
        hedge=verdict,
        healthy=ok,
        coverage=len(states),
        expected=len(profiles),
        peakLong=peak_long,
        peakShort=peak_short,
        grossLong=sum(max(0, s["signedQty"]) for s in states.values()),
        grossShort=sum(max(0, -s["signedQty"]) for s in states.values()),
        totals=aggregate(report, len(profiles)),
        reminder=reminder,
        evidence=states,
    )
    folder = mkdir(mkdir(root / "checks") / decision_utc.strftime("%Y%m%dT%H%M%S%fZ"))
    atomic(folder / "summary.json", summary)
    for a, cursor in updated.items():
        if cursor != previous.get(a):
            atomic(state_path(root, profiles[a]), cursor)
    index = dict(revision=revision, retired=archived, accounts=updated) if revision > 1 or archived else updated
    atomic(root / "enrollments.json", index)
    message = f"FLEET {'OK' if ok else 'ATTENTION'} {slot} {len(states)}/{len(profiles)} {verdict}"
    for a in sorted(problems):
        message += " " + a + "=" + ",".join(problems[a])
    for a in sorted(notices):
        message += " " + a + ":" + ",".join(notices[a])
    if reminder:
        if next_session == today + timedelta(days=1):
            message += " SHORTENED_TOMORROW OWNER_SHUTDOWN_BEFORE_REOPEN"
        else:
            message += f" SHORTENED_NEXT_SESSION({next_session.isoformat()}) OWNER_SHUTDOWN_BEFORE_REOPEN"
    return ok, message


def main(args):
    os.umask(0o077)
    selected = args[1] if len(args) == 2 and args[0] == "evidence" else None
    if not (len(args) == 1 and args[0] in SLOTS or selected and re.fullmatch(ALIAS, selected)):
        return 2
    slot = args[0]
    root = config_root()
    deadline = time.monotonic() + (30 if selected else 180)
    lock = None
    try:
        lock = os.open(root, os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return 75
        return run_locked(root, slot, selected, deadline)
    except Exception as exc:
        print(f"FLEET ATTENTION {slot} " + reason(exc, "INCOMPLETE"))
        return 1
    finally:
        if lock is not None:
            os.close(lock)


def run_locked(root, slot, selected, deadline):
    try:
        profiles, shortened, revision, retired = load_roster(root)
        ok, message = check(
            state_root(), profiles, shortened, slot, selected, deadline - (0 if selected else 5), revision, retired
        )
    except Exception as exc:
        ok = False
        message = f"FLEET ATTENTION {slot} " + reason(exc, "INCOMPLETE")
    if slot == "morning":
        record_morning(ok)
    if not selected and os.environ.get("FLEET_WAKE_BIN"):
        try:
            subprocess.run(
                [os.environ["FLEET_WAKE_BIN"], message],
                check=True,
                timeout=min(5.0, max(0.1, deadline - time.monotonic())),
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except Exception:
            ok = False
            message = message.replace("FLEET OK", "FLEET ATTENTION") + " WAKE_FAILED"
    print(message)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
