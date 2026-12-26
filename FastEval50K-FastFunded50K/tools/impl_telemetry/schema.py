"""Wire validation, privacy boundary and offline adapters for telemetry.v1."""

from __future__ import annotations

import json
import math
import re
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

CT = ZoneInfo("America/Chicago")
MASK = "[redacted]"
MARKER = "TELEMETRY_V1 "
SCHEMA = "telemetry.v1"
SLOTS = ("VORB", "VBreak2", "Night", "Drill")
GENERIC_SLOT = re.compile(r"GEN_[1-9][0-9]*")
SIDES = ("LONG", "SHORT")
TRADING_MODES = ("broker_sim", "real_money")
EXITS = ("StopLoss", "ProfitTarget", "FPX", "NewsFlatten", "SessionClose")
REASONS = (
    "DailyTargetCap",
    "DailyEntryStop",
    "DailyCap",
    "DailyLossCap",
    "MaxEntriesPerSlot",
    "MaxMicrosCap",
    "AbandonBelowRoom",
    "NewsBlackout",
    "ShortenedSession",
    "ActiveContractFalse",
    "FloorCap",
    "DrillOnly",
    "NightDisabled",
    "HoldActive",
    "EntryCutoff",
    "Reserved",
    "Unreconciled",
    "ProfitTarget",
    "SizingUnavailable",
    "BarGap",
    "Other",
)
PRIORITY_CLASSES = ("Idle", "BelowNormal", "Normal", "AboveNormal", "High", "RealTime")
OPTIONAL_WIRE = {
    "session_start": {"alias"},
    "signal_blocked": {"barMinute"},
    "trade_complete": {
        "alias",
        "tradingMode",
        "expectedExitPrice",
        "exitSlipTicks",
        "actualFeeUSD",
        "netActualUSD",
        "driftUSD",
    },
    "session_eod": {"orWidthPts", "yardstick", "roomStart"},
}
# The key must be present. v47 and v8 write null when they could not observe the value.
NULLABLE_WIRE = {
    "signal_blocked": {"signalPrice", "yardstick", "intendedQty"},
    "trade_complete": {"signalPrice", "entrySlipTicks", "holdSeconds", "yardstick"},
}
KINDS = (
    "HOLD",
    "RECOVERY",
    "DISCONNECT",
    "RECONNECT",
    "WATCHDOG_STALE",
    "NEWS_FLATTEN",
    "MANUAL_SWITCH",
)
COMMON = "ts tradingDate bot build"
FIELDS = {
    "session_start": "alias yardstick roomStart activeContract",
    "signal_eval": "slot side signalPrice yardstick room dayPnl intendedQty cappedQty",
    "signal_blocked": "slot side reason signalPrice yardstick room dayPnl intendedQty cappedQty barMinute",
    "order_submit": "slot side entrySignal qtyRequested signalPrice",
    "fill_exec": "slot side entrySignal qtyFilled fillPrice actualFeeUSD",
    "trade_complete": (
        "alias slot side entrySignal qtyRequested qtyFilled fillCount entrySpanMs "
        "signalPrice avgEntryPrice entrySlipTicks exitReason expectedExitPrice "
        "avgExitPrice exitSlipTicks mfeTicks maeTicks grossUSD actualFeeUSD "
        "modeledFeeUSD netActualUSD netModeledUSD driftUSD holdSeconds yardstick "
        "roomBefore stopTicks targetTicks"
    ),
    "session_eod": (
        "yardstick orWidthPts roomStart roomEnd floorRel confirmedProfit modelProfit "
        "driftUSD dayPnl tradesCount blockedCount holdCount"
    ),
    "safety_event": "kind detail",
}
WIRE = {name: (COMMON + " " + fields).split() for name, fields in FIELDS.items()}
OPS_FIELDS = (
    "sshRttMs ntpOffsetMs ntPid ntSessionId ntCpuSec ntWorkingSetMB sshdStatus "
    "pendingReboot diskFreeGB connected openOrders openPositions watcherLatencyMs "
    "stale updateStatus status source memberIndex "
    "ntPriorityClass ntStartTimeUtc logicalProcessorCount maxMicros runSince"
).split()
LEGACY_FIELDS = (
    "kind activeContract contractMonth orHigh orLow orWidthPts yardstick cashExpectedUSD "
    "netModeledUSD driftUSD actualFeeUSD grossUSD netActualUSD dayPnl room "
    "confirmedProfit modelProfit"
).split()
LEDGER_FIELDS = ("phase evalCostUSD resetCostUSD vpsCostUSD payoutUSD status reference").split()
# What each timing line measures, by its name in the log. Every kind may leave some of its values out.
TIMINGS = {
    "entry_dispatch": {
        name: name + "Ms"
        for name in "barToSub watch recon total save brackets check enter barLag".split()
    },
    "exit_dispatch": {name: name + "Ms" for name in "barToExit prep exitCall barLag".split()},
    # v48 writes methods, which counts the successes, and ms. The other names wait for a later build.
    "startup_prep": {
        "attempted": "prepAttempted",
        "methods": "prepPrepared",
        "prepared": "prepPrepared",
        "failed": "prepFailed",
        "ms": "prepMs",
    },
}
TIMING_FIELDS = (
    "kind barToSubMs watchMs reconMs totalMs saveMs bracketsMs checkMs enterMs barToExitMs prepMs "
    "exitCallMs barLagMs prepAttempted prepPrepared prepFailed "
    "slot entrySignal submitToFillMs barCloseToFillMs clockOffsetMinMs clockOffsetMaxMs "
    "fillToStopMs exitToFillMs missingWorkingStops"
).split()
FILL_LATENCY_FIELDS = frozenset(
    "slot entrySignal submitToFillMs barCloseToFillMs clockOffsetMinMs clockOffsetMaxMs "
    "fillToStopMs exitToFillMs missingWorkingStops".split()
)
BANNER = re.compile(r"(Fast(?:Eval|Funded)50K(?:_MFFU)?) (v\d+), module ")
BROKER_ORDER_STATES = frozenset(
    ("Submitted", "Accepted", "Working", "PartFilled", "Filled", "CancelSubmitted", "Cancelled", "Rejected")
)
POST_CLOSE_CANCEL_STATES = frozenset(("CancelPending", "CancelSubmitted", "Cancelled"))
POST_CLOSE_WINDOW_100NS = 5 * 10_000_000
POST_CLOSE_SKEW_100NS = 2 * 10_000_000
MAX_CLOCK_OFFSET_BOUND_MS = 50.0
CLOCK_PRECISION_MS = 1.0
EXTRA = {
    "ops_health": OPS_FIELDS,
    "legacy_observation": LEGACY_FIELDS,
    "prop_ledger": LEDGER_FIELDS,
    "exec_timing": TIMING_FIELDS,
}
ENUM = {
    "slot": SLOTS,
    "side": SIDES,
    "tradingMode": TRADING_MODES,
    "exitReason": EXITS,
    "reason": REASONS,
    "kind": KINDS,
}
INTEGERS = set(
    "qtyRequested qtyFilled fillCount tradesCount blockedCount holdCount intendedQty cappedQty barMinute ntPid ntSessionId logicalProcessorCount maxMicros openOrders openPositions memberIndex prepAttempted prepPrepared prepFailed missingWorkingStops".split()
)
BOOLS = {"activeContract", "pendingReboot", "connected", "stale"}
# The strategies leave barLag out beyond these limits. It goes below zero when the clock runs behind.
BAR_LAG = (-2000, 120000)
NONNEGATIVE = (
    INTEGERS
    | {"fillToStopMs", "exitToFillMs"}
    | set(
        "entrySpanMs mfeTicks maeTicks holdSeconds stopTicks targetTicks orWidthPts sshRttMs ntCpuSec ntWorkingSetMB diskFreeGB watcherLatencyMs evalCostUSD resetCostUSD vpsCostUSD payoutUSD".split()
    )
    | (set(TIMING_FIELDS) - {"kind", "barLagMs"} - FILL_LATENCY_FIELDS)
)
TEXT = set(
    "ts tradingDate bot build alias firm tradingMode entrySignal detail slot side exitReason reason kind phase status reference sshdStatus updateStatus source contractMonth ntPriorityClass ntStartTimeUtc runSince".split()
)

_PRIVATE = re.compile(
    r"""(?ix)
    (?:[a-z]:[\\/]+users[\\/]+|/(?:home|users)/)[^\\/\s"']+(?:[ ][^\\/"'\r\n]+)? |
    (?:LTE\w+|LTTWB\w+|DEMO\d+|SIM\d+) |
    (?:\d{1,3}\.){3}\d{1,3} |
    (?<![\w:])(?:[0-9a-f]{1,4}:){7}[0-9a-f]{1,4} |
    (?<![\w:])(?:[0-9a-f]{1,4}:)*[0-9a-f]{0,4}::[0-9a-f:]* |
    [0-9a-f]{64,} | [0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12} |
    (?<![\w.+-])[\w.+-]+@[\w.-]+ | (?<![\w.-])[\w.-]+\\[\w.-]+ |
    (?:bearer\s+|(?:orderflox(?:[ _-]*(?:api|license))?(?:[ _-]*key)?|
    (?:api|license|private|access|secret)[ _-]*key|
    secret|authorization|pass(?:word|wd)|(?:auth[ _-]*)?token|credential|user(?:[ _-]*name)?|login|
    (?:account|acct)(?:[ _-]*(?:name|number|num|id))?|mvid|deploy(?:ment)?[ _-]*pin)
    ["']?\s*(?:[=:]\s*|\s+)["']?)(?:bearer\s+)?[^\s,;"']+
    """
)
_KEY = re.compile(
    r"(?i)account|username|^user$|login|password|passwd|secret|token|orderflox|credential|authorization|apikey|privatekey|licensekey|mvid|pin$|^ip(?:address)?$|hostname|userprofile"
)


# vps_log_pull.ps1 masks every form below at the source, so a match means the masking failed.
_UNMASKED = re.compile(
    r"""(?x)
    (?i:(?<![a-z0-9])(?:LT[a-z0-9]{6,}|LTE\w+|SIM\d+)|LTTWB[a-z0-9]+|DEMO\d+) | LT[A-Z0-9]{6,} |
    (?i:[a-z]:[\\/]|[\\/](?:users|home)[\\/]) | \\\\[^\\/:*?"<>|\r\n]+[\\/] |
    (?:\d{1,3}\.){3}\d{1,3} |
    (?i:(?<![\w:])(?:(?:[0-9a-f]{1,4}:){7}[0-9a-f]{1,4}|(?:[0-9a-f]{1,4}:)*[0-9a-f]{0,4}::)) |
    (?i:[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}|[0-9a-f]{64}) | [\w.+-]@[\w.-] |
    # Positions that always hold an identity, whatever format a firm uses for account names.
    (?m:^\S+\ \S+\ startup\ (?!LIVE\ MNQ\ ).+\ MNQ\ ) |
    Simulation\ drills\ enabled\ on\ (?!LIVE\ at\ ) | NT8_STATE\\(?!LIVE\b)
    """
)
_BINARY = re.compile(r"[^\t\r\n\x20-\x7e\xa0-\U0010ffff]")


def guard_log(raw: bytes) -> bytes:
    """Return a pulled log unchanged if it is whole, masked UTF-8 text. Errors never quote it."""
    text = raw.decode("utf-8")
    if not text.endswith("\n") or _BINARY.search(text):
        raise ValueError("incomplete or binary log")
    if _UNMASKED.search(text):
        raise ValueError("unmasked log")
    return raw


def sanitize_text(value: str) -> str:
    return _PRIVATE.sub(MASK, value)


def sanitize_obj(value):
    if isinstance(value, dict):
        return {
            sanitize_text(str(k)): MASK
            if _KEY.search(re.sub(r"[^a-zA-Z]", "", str(k)))
            else sanitize_obj(v)
            for k, v in value.items()
        }
    if isinstance(value, (list, tuple)):
        return [sanitize_obj(v) for v in value]
    return sanitize_text(value) if isinstance(value, str) else value


def label(value):
    """Only operator-assigned, public labels belong in indexed dimensions."""
    if value is None:
        return None
    if not isinstance(value, str) or not value.strip():
        raise ValueError("invalid label")
    clean = sanitize_text(value.strip())
    if MASK in clean:
        return MASK
    if not re.fullmatch(r"[A-Za-z0-9_.+ /:@-]{1,96}", clean):
        raise ValueError("invalid label")
    return clean


def number(value, key):
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or abs(value) > 1e15
    ):
        raise ValueError("invalid number")
    if key in NONNEGATIVE and value < 0:
        raise ValueError("negative measurement")
    if key == "barLagMs" and not BAR_LAG[0] <= value <= BAR_LAG[1]:
        raise ValueError("bar lag out of range")
    if key == "barMinute" and not 0 <= value <= 1440:
        raise ValueError("barMinute out of range")
    if key == "logicalProcessorCount" and value < 1:
        raise ValueError("logicalProcessorCount must be positive")
    if key in INTEGERS and not isinstance(value, int):
        raise ValueError("integer required")
    return value if key in INTEGERS else float(value) or 0.0


def iso_day(day):
    if not isinstance(day, str) or date.fromisoformat(day).isoformat() != day:
        raise ValueError("invalid trading date")
    return day


def timestamp(value, *, local=False):
    if not isinstance(value, str) or not re.fullmatch(
        r"\d{4}-\d\d-\d\d[T ]\d\d:\d\d:\d\d(?:\.\d{1,7})?(?:Z|[+-]\d\d:\d\d)?", value
    ):
        raise ValueError("invalid timestamp")
    dt = datetime.fromisoformat(value)
    if not dt.tzinfo:
        if not local:
            raise ValueError("offset required")
        dt = dt.replace(tzinfo=CT)
    # Preserve the seventh .NET fractional digit when normalizing to UTC.
    fraction = re.search(r"\.(\d{7})", value)
    return (
        dt.astimezone(timezone.utc).isoformat(timespec="microseconds")[:-6]
        + (fraction[1][-1] if fraction else "0")
        + "Z"
    )


def trading_day(ts):
    return datetime.fromisoformat(ts).astimezone(CT).date().isoformat()


_EPOCH_UTC = datetime(1970, 1, 1, tzinfo=timezone.utc)

PUBLIC_SAFETY_DETAILS = frozenset(
    {
        "On",
        "Off",
        "EvidenceContention",
        "CommissionUnverified",
        "ManualRecovery",
        "Connection",
        "Cash",
        "Execution",
        "Order",
        "SafetyFault",
        "AdditionalFault",
        "Latched",
        "ServiceDown",
        "ServiceRestored",
        "OwnershipLost",
        "NewsFlatten",
        "NewsWindow",
        "WatchdogStale",
    }
)


def parse_log_ts_100ns(value):
    """Parse an ISO log/execution timestamp into (Chicago datetime, exact integer 100-ns UTC ticks)."""
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    m = re.search(r"\.(\d+)(?=[+-]\d\d:\d\d|$)", text)
    frac7 = m[1].ljust(7, "0")[:7] if m else "0000000"
    extra_100ns = int(frac7[6])
    dt = datetime.fromisoformat(text)
    dt_ct = dt.replace(tzinfo=CT) if dt.tzinfo is None else dt.astimezone(CT)
    delta = dt_ct.astimezone(timezone.utc) - _EPOCH_UTC
    us = (delta.days * 86_400 + delta.seconds) * 1_000_000 + delta.microseconds
    return dt_ct, us * 10 + extra_100ns


def parse_log_ts(value):
    """Parse an ISO log/execution timestamp into Chicago time without reinterpreting offsets."""
    return parse_log_ts_100ns(value)[0]


def delta_ms_100ns(later_ticks, earlier_ticks):
    """Exact millisecond difference from integer 100-nanosecond ticks."""
    return (later_ticks - earlier_ticks) / 10_000.0


def session_day(ts):
    """Trading session date for an instant. Each futures session starts at 17:00 CT the evening before."""
    dt = parse_log_ts(ts) if isinstance(ts, str) else ts.astimezone(CT)
    day = (dt + timedelta(hours=7)).date()
    return (day + timedelta(days=max(0, 7 - day.weekday()) if day.weekday() > 4 else 0)).isoformat()


def compute_clock_bounds(lowers, uppers):
    """Conservative interval for delta = local_clock - broker_clock with 1 ms local-log precision widening.

    Returns (adj_lo, adj_hi, bound_ms) where bound_ms = max(|adj_lo|, |adj_hi|) at full float precision,
    or (raw_lo, raw_hi, None) on causal contradiction, or (None, None, None) when evidence is missing.
    """
    clean_lo = [float(v) for v in lowers if v is not None and math.isfinite(float(v))]
    clean_hi = [float(v) for v in uppers if v is not None and math.isfinite(float(v))]
    if not clean_lo or not clean_hi:
        return None, None, None
    raw_lo, raw_hi = max(clean_lo), min(clean_hi)
    if raw_lo > raw_hi + CLOCK_PRECISION_MS:
        return raw_lo, raw_hi, None
    adj_lo = raw_lo - CLOCK_PRECISION_MS
    adj_hi = raw_hi + CLOCK_PRECISION_MS
    if adj_lo > adj_hi:
        return adj_lo, adj_hi, None
    return adj_lo, adj_hi, max(abs(adj_lo), abs(adj_hi))


def strict_json(raw):
    def unique(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError("duplicate JSON keys")
        return result

    def reject(_):
        raise ValueError("non-finite number")

    return json.loads(raw, object_pairs_hook=unique, parse_constant=reject)


def validate(event, *, legacy=False):
    """Project only known fields. Never retain a raw log message or snapshot."""
    kind = event["event"]
    fields = WIRE.get(kind) or EXTRA[kind]
    if legacy and kind == "trade_complete":
        fields = fields + ["cashExpectedUSD"]
    if kind == "trade_complete" and "tradingMode" in event and event.get("tradingMode") is not None:
        fields = fields + ["tradingMode"]
    clean = {
        "schema": SCHEMA,
        "event": kind,
        "ts": timestamp(event["ts"]),
        "tradingDate": iso_day(event["tradingDate"]),
    }
    for key in ("firm", "alias", "bot", "build"):
        clean[key] = label(event.get(key))
    optional = OPTIONAL_WIRE.get(kind, set())
    nullable = set() if legacy else NULLABLE_WIRE.get(kind, set())
    if kind in WIRE and not legacy:
        if not event.get("bot") or not event.get("build") or any(
            key not in event for key in fields if key not in optional
        ):
            raise ValueError("missing wire fields")
    for key in fields:
        val = event.get(key)
        if kind == "trade_complete" and key == "actualFeeUSD" and val == -1 and not isinstance(val, bool):
            # Stage 2 unverified calibration trades emit -1 for unknown fee; store as unknown (NULL).
            val = None
        if val is None:
            if key in nullable:
                # Keep the key, because store.insert validates the projection again.
                clean[key] = None
            elif kind in WIRE and not legacy and key not in optional:
                raise ValueError("null wire field")
            continue
        if key in clean:
            continue
        if key in ENUM and kind in WIRE and val not in ENUM[key] and not (
            key == "slot" and isinstance(val, str) and GENERIC_SLOT.fullmatch(val)
        ):
            raise ValueError("unknown enumeration")
        if key in BOOLS:
            if not isinstance(val, bool):
                raise ValueError("expected boolean")
        elif key == "ntPriorityClass":
            if val not in PRIORITY_CLASSES:
                raise ValueError("invalid ntPriorityClass")
        elif key == "ntStartTimeUtc":
            val = timestamp(val)
        elif key == "runSince":
            val = timestamp(val, local=True)
        elif key == "detail":
            if not isinstance(val, str):
                raise ValueError("invalid detail")
            val = sanitize_text(val)[:512]
        elif key in TEXT:
            val = label(val)
        else:
            val = number(val, key)
        clean[key] = val
    if kind == "trade_complete" and not legacy:
        if (
            not 0 < clean["qtyFilled"] <= clean["qtyRequested"]
            or not 0 < clean["fillCount"] <= clean["qtyFilled"]
        ):
            raise ValueError("inconsistent fills")
    if kind == "exec_timing":
        measured = clean.keys() & set(TIMING_FIELDS) - {"kind"}
        if clean.get("kind") == "fill_latency":
            if (
                not measured
                or not measured <= FILL_LATENCY_FIELDS
                or clean.get("slot") not in SLOTS and not GENERIC_SLOT.fullmatch(clean.get("slot") or "")
                or ("submitToFillMs" not in clean and "barCloseToFillMs" not in clean)
            ):
                raise ValueError("inconsistent timing")
        elif not measured or not measured <= set(TIMINGS.get(clean.get("kind"), {}).values()):
            raise ValueError("inconsistent timing")
    if legacy:
        clean["legacy"] = True
    return sanitize_obj(clean)


def parse_wire(line, context):
    data = strict_json(line.split(MARKER, 1)[1])
    if not isinstance(data, dict) or data.get("schema", SCHEMA) != SCHEMA:
        raise ValueError("invalid envelope")
    if "v" in data and (isinstance(data["v"], bool) or data["v"] != 1):
        raise ValueError("unsupported telemetry version")
    name = data.get("event", data.get("type", data.get("eventType")))
    if name not in WIRE:
        raise ValueError("missing wire fields")
    optional = OPTIONAL_WIRE.get(name, set())
    if data.get("tradingMode") is not None and data["tradingMode"] not in TRADING_MODES:
        raise ValueError("invalid tradingMode")
    if context.get("tradingMode") is not None:
        for key in ("tradingMode", "firm", "alias", "bot", "build"):
            if data.get(key) is not None and context.get(key) is not None and data[key] != context[key]:
                raise ValueError("conflicting source identity")
    merged = {
        **data,
        "firm": context.get("firm"),
        "alias": data.get("alias", context.get("alias")),
        # A wire claim alone cannot establish the execution venue.
        "tradingMode": context.get("tradingMode"),
        "event": name,
    }
    if any(key not in merged for key in WIRE[name] if key not in optional):
        raise ValueError("missing wire fields")
    if any(data[key] != name for key in ("type", "eventType") if key in data):
        raise ValueError("unsupported event")
    # Source metadata supplies the firm and the alias on events without one.
    return validate(merged)


_DATE = re.compile(
    r"(?<!\d)(\d{4}[-/]\d\d[-/]\d\d|\d{1,2}/\d{1,2}/\d{4}|\d{8})[ T_\]]+\[?(\d\d?:\d\d:\d\d(?:[.,]\d{1,7})?(?:Z|[+-]\d\d:\d\d)?)"
)
_NUM = r"\(?[+-]?\$?[+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?\)?"
_METRICS = {
    "qtyFilled": "qtyFilled|filledQty|qty|quantity|contracts|size",
    "qtyRequested": "qtyRequested|requestedQty",
    "fillCount": "fillCount|fills",
    "entrySpanMs": "entrySpanMs|spanMs",
    "entrySlipTicks": "entrySlipTicks|entrySlip",
    "exitSlipTicks": "exitSlipTicks|exitSlip",
    "avgEntryPrice": "avgEntryPrice|avgEntry",
    "avgExitPrice": "avgExitPrice|avgExit",
    "signalPrice": "signalPrice|signalPx",
    "mfeTicks": "mfeTicks|mfe",
    "maeTicks": "maeTicks|mae",
    "holdSeconds": "holdSeconds|holdSec",
    "stopTicks": "stopTicks",
    "targetTicks": "targetTicks",
    "roomBefore": "roomBefore|room",
    "yardstick": "yardstick|ys",
    "orWidthPts": "orWidthPts|orWidth|rangeWidth|rangePts|widthPts|width",
    "orHigh": "orHigh|orH|high|hi",
    "orLow": "orLow|orL|low|lo",
    "grossUSD": "grossUSD|grossPnl|grossPL|gross",
    "dayPnl": "dayPnl|dailyPnl",
    "actualFeeUSD": "actualFeeUSD|actualFees?|fees?USD|exec(?:ution)?Fees?|fees?|comm(?:issions?)?",
    "modeledFeeUSD": "modeledFeeUSD|model(?:ed)?Fees?",
    "netActualUSD": "netActualUSD|actualNet|netActual|tradePnl|tradePL|realizedPnl|p&?l|pnl|net",
    "netModeledUSD": "netModeledUSD|modeledNet|netModeled|modelNet|netModel|modelledNet|modeled|model",
    "cashExpectedUSD": "cashExpectedUSD|cashExpectedNet|expectedCashNet|cashExpected|expectedCash|cashNet|expectedNet",
    "driftUSD": "driftUSD|drift|delta",
    "confirmedProfit": r"confirmedProfit|real[ _-]?profit",
    "modelProfit": "modelProfit",
    "floorRel": "floorRel",
    "roomStart": "roomStart",
    "roomEnd": "roomEnd",
    "tradesCount": "tradesCount|trades",
    "blockedCount": "blockedCount|blocked",
    "holdCount": "holdCount|holds",
    "intendedQty": "intendedQty",
    "cappedQty": "cappedQty",
}
_PAIR = re.compile(
    r"(?i)(?<![A-Za-z0-9])(?:"
    + "|".join(f"(?P<{field}>{options})" for field, options in _METRICS.items())
    + r")\s*(?:[=:]\s*|\s+)(?P<amount>"
    + _NUM
    + ")"
)


def legacy_timestamp(line, day=None):
    found = _DATE.search(line)
    if found:
        stamp, clock = found.groups()
        if re.match(r"\d{1,2}/", stamp):
            stamp = datetime.strptime(stamp, "%m/%d/%Y").date().isoformat()
        else:
            stamp = date.fromisoformat(stamp.replace("/", "-")).isoformat()
    elif day and (match := re.search(r"\b(\d\d?:\d\d:\d\d(?:\.\d{1,7})?)", line)):
        stamp, clock = day, match[1]
    else:
        raise ValueError("legacy timestamp required")
    return timestamp(
        stamp + "T" + clock.replace(",", ".").rjust(len(clock) + (clock[1] == ":"), "0"), local=True
    )


def stamp(line):
    """The date and time a line carries, as written there, or None."""
    found = _DATE.search(line)
    return found and found[0]


# Each normal start and entry names the recovery record. Only required=True needs attention.
_ROUTINE_RECOVERY = re.compile(r"\bRECOVERY (?:REQUIRED=FALSE|MARKER INSTALLED)\b.*")
# The strategy clears the marker once its account record holds the trade. That proves the settlement and
# is no alert, so drift_audit.py reads it from the log. The status after it only repeats an older HOLD.
_SETTLED = re.compile(r"\bRECOVERY MARKER CLEARED, STATUS\b.*")
# A line that starts with HOLD is a HOLD, whatever its reason mentions.
_HOLD = re.compile(
    r":\d\d(?:[.,]\d+)?(?:Z|[+-]\d\d:\d\d)?\]?\s+HOLD\b(?![ _-](?:CLEARED|RELEASED|OFF|END)\b)"
)
# The bare word means that recovery is still needed. Every other form states its outcome.
_RECOVERY = re.compile(
    r"\bHOLD[ _-](?:CLEARED|RELEASED|OFF|END)\b|\bRECOVER(?:ED|Y(?: MARKER CLEARED)?)\b|\bRESUMED?\b"
)
MARKER_CLEARED = "RECOVERY MARKER CLEARED"


def recovered(row):
    """Whether a safety row confirms a recovery. The wire reports one only while it is still needed."""
    return row["kind"] == "RECOVERY" and bool(row["legacy"]) and row["detail"] != "RECOVERY"


def _pick(line, items):
    return next((s for s in items if re.search(r"(?i)(?<![a-z])" + s + "(?![a-z])", line)), None)


def _parse_num_token(raw_value):
    val = float(raw_value.strip("()").replace("$", "").replace(",", ""))
    return -abs(val) if raw_value.startswith("(") else val


def parse_legacy(raw, context):
    line = sanitize_text(raw)
    # SPD-079: Parse strategy "cash confirmed <balance>, real profit <R>, model <M>[, sizing <S>]" explicitly,
    # discarding the raw account balance and refusing truncated confirmations.
    if not _HOLD.search(line.upper()) and re.search(r"(?i)\bcash\s+confirmed\b", line):
        conf_match = re.search(
            r"(?i)\bcash\s+confirmed\s+[+-]?\d+(?:\.\d+)?\s*,\s*real\s+profit\s+(?P<real>[+-]?\d+\.\d+)"
            r"\s*,\s*model\s+(?P<model>[+-]?\d+\.\d+)(?:\s*,\s*sizing\s+[+-]?\d+\.\d+|\s*$)",
            line,
        )
        if not conf_match:
            return None
        ts = legacy_timestamp(line, context.get("tradingDate"))
        day = context.get("tradingDate") or trading_day(ts)
        fields = {"confirmedProfit": _parse_num_token(conf_match["real"])}
        if conf_match["model"] is not None:
            fields["modelProfit"] = _parse_num_token(conf_match["model"])
        return validate(
            {
                **context,
                **fields,
                "event": "legacy_observation",
                "ts": ts,
                "tradingDate": day,
                "kind": "CASH",
                "detail": "CASH",
            },
            legacy=True,
        )

    # R171 B2: Explicitly parse strategy's "cash expected <abs> from <pre>, gross <g>, modeled net <m>, execution fees <f>"
    # so cashExpectedUSD stores the NET expected trade cash delta (abs - pre), NOT the ~$50,000 absolute balance!
    cash_exp_match = re.search(
        r"(?i)\bcash\s+expected\s+(NaN|[+-]?\d+(?:\.\d+)?)\s+from\s+([+-]?\d+(?:\.\d+)?)"
        r",\s*gross\s+([+-]?\d+(?:\.\d+)?),\s*modeled\s+net\s+([+-]?\d+(?:\.\d+)?)"
        r"(?:,\s*execution\s+fees\s+(NaN|[+-]?\d+(?:\.\d+)?))?",
        line,
    )
    if cash_exp_match:
        ts = legacy_timestamp(line, context.get("tradingDate"))
        day = context.get("tradingDate") or trading_day(ts)
        exp_s, pre_s, gross_s, mod_s, fee_s = cash_exp_match.groups()
        fields = {
            "grossUSD": float(gross_s),
            "netModeledUSD": float(mod_s),
        }
        if exp_s.lower() != "nan":
            net_exp = round(float(exp_s) - float(pre_s), 6)
            fields["cashExpectedUSD"] = net_exp
            fields["driftUSD"] = round(net_exp - float(mod_s), 6)
        if fee_s and fee_s.lower() != "nan" and float(fee_s) > 0:
            fields["actualFeeUSD"] = float(fee_s)
        return validate(
            {
                **context,
                **fields,
                "event": "legacy_observation",
                "ts": ts,
                "tradingDate": day,
                "kind": "CASH",
                "detail": "CASH",
            },
            legacy=True,
        )

    # R171 B1: Strategy's plain-text "closed long/short N micros, ... model <cum>, daily <day> on <date>"
    # logs CUMULATIVE model balance (xi), NOT a standalone per-trade completion. Keep it as a
    # legacy_observation so structured TELEMETRY_V1 trade_complete rows are never double-counted!
    closed_summary_match = re.search(
        r"(?i)\bclosed\s+(long|short)\s+\d+\s+micros\b.*?\bmodel\s+([+-]?\d+(?:\.\d+)?),\s*daily\s+([+-]?\d+(?:\.\d+)?)(?:\s+on\s+(\d{4}-\d\d-\d\d))?",
        line,
    )
    if closed_summary_match:
        ts = legacy_timestamp(line, context.get("tradingDate"))
        _, mod_cum_s, day_pnl_s, explicit_day = closed_summary_match.groups()
        day = explicit_day or context.get("tradingDate") or trading_day(ts)
        return validate(
            {
                **context,
                "event": "legacy_observation",
                "ts": ts,
                "tradingDate": day,
                "kind": "CLOSED_SUMMARY",
                "detail": "CLOSED_SUMMARY",
                "modelProfit": float(mod_cum_s),
                "dayPnl": float(day_pnl_s),
            },
            legacy=True,
        )

    # "realized model <date> <amount>" is one trade's modeled net. Without this branch the generic
    # pair pattern reads the year of the date as the amount.
    realized_match = re.search(
        r"(?i)\brealized\s+model\s+(\d{4}-\d\d-\d\d)\s+([+-]?\d+(?:\.\d+)?)(?!\S)", line
    )
    if realized_match:
        return validate(
            {
                **context,
                "event": "legacy_observation",
                "ts": legacy_timestamp(line, context.get("tradingDate")),
                "tradingDate": iso_day(realized_match[1]),
                "kind": "REALIZED_MODEL",
                "detail": "REALIZED_MODEL",
                "netModeledUSD": float(realized_match[2]),
            },
            legacy=True,
        )

    # Fold common multiword field spellings, preserving value signs and separators.
    line = re.sub(
        r"(?i)\b(cash|expected|model(?:ed)?|net|actual|exec(?:ution)?|or|day)[ _-]+(?=expected|cash|net|model|actual|pnl|fees?|width|high|low)",
        r"\1",
        line,
    )
    line = re.sub(r"(?i)\btrade[ _-]+pnl", "tradePnl", line)
    line = re.sub(r"(?i)\bcashExpected[ _-]+net", "cashExpectedNet", line)
    line = re.sub(r"(?i)\b(stop|profit)[ _-]+(loss|target)\b", r"\1\2", line)
    upper = line.upper()
    alert = _SETTLED.sub("", _ROUTINE_RECOVERY.sub("", upper))
    fields = {}
    for match in _PAIR.finditer(line):
        name = next(key for key in _METRICS if match[key])
        raw_value = match["amount"]
        v = float(raw_value.strip("()").replace("$", "").replace(",", ""))
        if raw_value.startswith("("):
            v = -abs(v)
        fields[name] = int(v) if name in INTEGERS and v.is_integer() else v
    if "roomBefore" in fields:
        fields["room"] = fields["roomBefore"]
    slot, side = _pick(line, SLOTS), _pick(line, SIDES)
    event = "legacy_observation"
    kind = detail = None
    if _HOLD.search(upper):
        event, kind = "safety_event", "HOLD"
    elif re.search(r"\b(?:EOD|SESSION[_ ]?END|SESSION[_ ]?EOD)\b", upper) and fields:
        event = "session_eod"
    elif re.search(r"\b(?:BLOCK(?:ED)?|SIGNAL[_ ]?BLOCKED|SKIP(?:PED)?|CAPPED)\b", upper):
        event = "signal_blocked"
        reason = _pick(line, REASONS)
        if not reason:
            reason = (
                "DailyTargetCap"
                if "FDAYCAP" in upper
                else "MaxMicrosCap"
                if "MAXMICROS" in upper
                else "Other"
            )
        fields["reason"] = reason
    elif re.search(
        r"\b(?:TRADE(?:[_ ]?(?:COMPLETE[D]?|CLOSE[D]?|DONE|PNL|PL|EXIT|RESULT))?|EXIT(?:ED)?|CLOSED|ROUNDTRIP)\b",
        upper,
    ) and any(k in fields for k in ("grossUSD", "netActualUSD", "netModeledUSD", "cashExpectedUSD")):
        event = "trade_complete"
        fields["exitReason"] = _pick(line, EXITS)
        for key in ("entrySignal", "signal"):
            if match := re.search(r"(?i)\b" + key + r"[=:]([\w.-]+)", line):
                fields["entrySignal"] = match[1]
                break
    elif "WATCHDOG" in upper and "HOLD" not in upper:
        kind = _pick(line, ("WATCHDOG_STALE",)) or (
            "WATCHDOG_STALE"
            if "STALE" in upper
            else "WATCHDOG_STOP"
            if "STOP" in upper
            else "WATCHDOG_START"
            if "START" in upper
            else "WATCHDOG"
        )
        if kind == "WATCHDOG_STALE":
            event = "safety_event"
    elif match := re.search(
        r"(?i)\bactive[ _-]?contract(?:ok)?\s*[=: ]+\s*(true|false|yes|no|1|0)", line
    ):
        kind = "ACTIVE_CONTRACT"
        fields["activeContract"] = match[1].lower() in ("true", "yes", "1")
    elif match := re.search(
        r"(?i)\bactive[ _-]?contract\s*[=: ]+\s*[a-z]{1,6}\s+(0[1-9]|1[012])-(\d\d)\b", line
    ):
        kind = "ACTIVE_CONTRACT"
        fields["contractMonth"] = f"{match[1]}-{match[2]}"
    elif "HOLD:" not in alert and (match := _RECOVERY.search(alert)):
        event, kind, detail = "safety_event", "RECOVERY", match[0]
    elif match := re.search(
        r"(?<![A-Z])(?:HOLD|DISCONNECT(?:ED)?|RECONNECT(?:ED)?|NEWS[ _]FLATTEN|MANUAL[ _]SWITCH)(?![A-Z])",
        alert,
    ):
        event, kind = "safety_event", match[0].replace(" ", "_").removesuffix("ED")
    elif "CASH" in upper and "netActualUSD" in fields:
        kind = "CASH"
    elif "cashExpectedUSD" in fields or "netModeledUSD" in fields or "confirmedProfit" in fields:
        kind = "CASH"
    elif "actualFeeUSD" in fields:
        kind = "EXEC_FEE"
    elif any(k in fields for k in ("orHigh", "orLow", "orWidthPts", "yardstick")):
        kind = "RANGE"
    else:
        return None
    ts = legacy_timestamp(line, context.get("tradingDate"))
    explicit = re.search(
        r"(?i)\b(?:tradingDate|tradeDate|tradingDay|td)[:= ]+(\d{4}-?\d\d-?\d\d)", line
    )
    day = (
        date.fromisoformat(explicit[1]).isoformat()
        if explicit
        else context.get("tradingDate") or trading_day(ts)
    )
    if "orHigh" in fields and "orLow" in fields:
        fields.setdefault("orWidthPts", fields["orHigh"] - fields["orLow"])
    return validate(
        {
            **context,
            **fields,
            "event": event,
            "ts": ts,
            "tradingDate": day,
            "slot": slot,
            "side": side,
            "kind": kind,
            "detail": detail or kind,
        },
        legacy=True,
    )


# v48, v9 and MFFU v2 time each entry, each scheduled exit and the compilation at startup.
_TIMING = re.compile(
    r"\b(?:(?P<call>dispatch|exit) timing ms\b"
    r"|(?:(?P<bot>Fast(?:Eval|Funded)50K(?:_MFFU)?) )?live path prepared\b[,:]?)(?P<values>.*)"
)


def parse_timing(line, context):
    """The milliseconds in one timing line, or None for any other line."""
    match = _TIMING.search(line)
    if not match:
        return None
    kind = {"dispatch": "entry_dispatch", "exit": "exit_dispatch"}.get(match["call"], "startup_prep")
    # Entry and exit values always have a decimal, so one cut short by an unfinished line is refused.
    amount = r"-?\d+\.\d+" if match["call"] else r"\d+"
    found = {}
    for part in match["values"].replace(",", " ").split():
        pair = re.fullmatch(rf"([A-Za-z]\w*)=({amount})", part)
        if not pair or pair[1] in found:
            raise ValueError("invalid timing")
        found[pair[1]] = float(pair[2]) if match["call"] else int(pair[2])
    ts = legacy_timestamp(line, context.get("tradingDate"))
    return validate(
        {
            **context,
            **{TIMINGS[kind][name]: value for name, value in found.items() if name in TIMINGS[kind]},
            "event": "exec_timing",
            "ts": ts,
            "tradingDate": context.get("tradingDate") or session_day(ts),
            "bot": context.get("bot") or match["bot"],
            "kind": kind,
        }
    )


def parse_line(line, context, *, timing_build=None):
    if "TELEMETRY_V1" in line:
        if MARKER not in line:
            raise ValueError("invalid wire prefix")
        return parse_wire(line, context)
    timing_ctx = (
        {**context, "build": timing_build}
        if timing_build is not None and not context.get("build")
        else context
    )
    return parse_timing(line, timing_ctx) or parse_legacy(line, context)


PLAIN_LINE = _PLAIN_LINE = re.compile(r"(\d{4}-\d\d-\d\d) (\d\d:\d\d:\d\d\.\d{1,7}) (.*)")
PLAIN_SUBMIT = _PLAIN_SUBMIT = re.compile(
    r"submitting (night|open|midday|drill) entry (\S+) side (-?1) qty (\d+) "
)
PLAIN_FILL = _PLAIN_FILL = re.compile(
    r"execution (\S+) order (\S+) (.+?) (?:BuyToCover|SellShort|Buy|Sell) qty (\d+) price (-?\d+(?:\.\d+)?|NaN)"
    r" signal (\S*) +at (\S+) commission "
)
PLAIN_ORDER = _PLAIN_ORDER = re.compile(
    r"order (\S+) (.+?) \((\S*)\) (?:BuyToCover|SellShort|Buy|Sell) (\S+) .*\bat (\S+)$"
)
PLAIN_EXIT_SCHED = _PLAIN_EXIT_SCHED = re.compile(r"exit \(scheduled .*?\) qty \d+ for (\S+)")
PLAIN_CLOSED = _PLAIN_CLOSED = re.compile(r"closed (?:long|short) \d+ micros, .* on (\d{4}-\d\d-\d\d)$")
_PLAIN_OCO = re.compile(r"\bOCO (\S+)")
_PLAIN_DEADLINE = re.compile(r"\bCT deadline (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)\b")
_PLAIN_CHECK = re.compile(r"(?:exit \((.+?)\) )?checking (FPX\d+_(\S+)) qty \d+ signed\b")
_PLAIN_FPX = re.compile(r"FPX\d+_(\S+)")
_PLAIN_SLOTS = {"night": "Night", "open": "VORB", "midday": "VBreak2", "drill": "Drill"}
_SLOT_DEADLINES = {"VORB": "11:15:00", "VBreak2": "14:30:00"}


def record_order_clock_evidence(raw, oid, oname, osig, ostate, at, seen_ticks):
    """Record causal clock-offset bounds and return the broker timestamp when available."""
    if oname != raw["signal"] and osig != raw["signal"]:
        return
    if raw.get("day") is not None:
        closed_ticks = raw.get("closed_ticks")
        if (
            ostate not in POST_CLOSE_CANCEL_STATES
            or closed_ticks is None
            or not (0 <= seen_ticks - closed_ticks < POST_CLOSE_WINDOW_100NS)
        ):
            return
    if ostate == "Initialized":
        raw["order_init"].setdefault(oid, seen_ticks)
    elif ostate == "CancelPending":
        raw["order_cancel_req"].setdefault(oid, seen_ticks)
    elif ostate in BROKER_ORDER_STATES:
        _, b_ticks = parse_log_ts_100ns(at)
        raw["uppers"].append(delta_ms_100ns(seen_ticks, b_ticks))
        if oid in raw["order_init"]:
            raw["lowers"].append(delta_ms_100ns(raw["order_init"][oid], b_ticks))
        if oname == raw["signal"]:
            raw["lowers"].append(delta_ms_100ns(raw["submitted_ticks"], b_ticks))
            if ostate in ("PartFilled", "Filled") and raw["first_entry_fill_seen"] is None:
                raw["first_entry_fill_seen"] = seen_ticks
        elif ostate in ("CancelSubmitted", "Cancelled") and oid in raw["order_cancel_req"]:
            raw["lowers"].append(delta_ms_100ns(raw["order_cancel_req"][oid], b_ticks))
        elif oname in ("Stop loss", "Profit target") and raw["first_entry_fill_seen"] is not None:
            raw["lowers"].append(delta_ms_100ns(raw["first_entry_fill_seen"], b_ticks))
        elif raw["exit_sched_seen"] is not None:
            raw["lowers"].append(delta_ms_100ns(raw["exit_sched_seen"], b_ticks))
        return b_ticks


def record_fill_clock_evidence(raw, name, at, seen_ticks):
    """Record causal clock-offset inequalities from one execution fill and return (dt_ct, ticks_100ns)."""
    b_dt, b_ticks = parse_log_ts_100ns(at)
    if raw.get("day") is None:
        raw["uppers"].append(delta_ms_100ns(seen_ticks, b_ticks))
        if name == raw["signal"]:
            if raw["first_entry_fill_seen"] is None or seen_ticks < raw["first_entry_fill_seen"]:
                raw["first_entry_fill_seen"] = seen_ticks
            raw["lowers"].append(delta_ms_100ns(raw["submitted_ticks"], b_ticks))
        elif raw["exit_sched_seen"] is not None and name not in ("Stop loss", "Profit target"):
            raw["lowers"].append(delta_ms_100ns(raw["exit_sched_seen"], b_ticks))
    return b_dt, b_ticks


def _exit_intent(raw, text, seen_ticks):
    if "withheld" in text:
        # A retry can reuse the withheld FPX name, but must pass its own check.
        raw["sched_fpx_names"].discard(raw["checking"])
        raw["legacy_exit"] = False
    elif text.startswith("exit wanted: "):
        reason = text.removeprefix("exit wanted: ")
        timed = reason == "end of the slot" or (
            reason.startswith("scheduled ")
            and _PLAIN_DEADLINE.fullmatch(reason.removeprefix("scheduled "))
        )
        raw["timed_reason"] = reason if timed else None
        if not timed:
            raw["sched_fpx_names"].clear()
        raw["legacy_exit"] = False
        raw["checking"] = None
    elif m := _PLAIN_CHECK.match(text):
        reason, name, signal = m.groups()
        raw["legacy_exit"] = False
        raw["checking"] = name
        if signal != raw["signal"] or not raw["timed_reason"] or reason not in (None, raw["timed_reason"]):
            raw["sched_fpx_names"].discard(name)
            return
        raw["sched_fpx_names"].add(name)
        if deadline := _PLAIN_DEADLINE.search(raw["timed_reason"]):
            raw["deadline"] = deadline[1]
    elif m := _PLAIN_EXIT_SCHED.match(text):
        if m[1] == raw["signal"]:
            raw["exit_sched_seen"] = seen_ticks
            raw["legacy_exit"] = True
            if deadline := _PLAIN_DEADLINE.search(text):
                raw["deadline"] = deadline[1]
    elif text.startswith("exit (") and ") qty " in text:
        raw["legacy_exit"] = False


def _fill_measurements(raw, event):
    entries, stops = raw["entry_execs"], raw["stop_working"]
    if raw["saw_order_line"] and entries:
        if entries.keys() <= stops.keys():
            delays = [delta_ms_100ns(stops[eid], ticks) for eid, ticks in entries.items()]
            if min(delays) >= 0:
                event["fillToStopMs"] = round(max(delays), 3)
        elif len(stops) < len(entries):
            event["missingWorkingStops"] = len(entries) - len(stops)
        # Enough stops with opaque OCOs prove neither a delay nor a missing stop.
    if raw["slot"] == "Drill" or not raw["sched_exit_fill_ticks"]:
        return
    deadline = raw["deadline"]
    if not deadline and raw["slot"] in _SLOT_DEADLINES:
        deadline = raw["day"] + "T" + _SLOT_DEADLINES[raw["slot"]]
    if deadline:
        try:
            _, sched_ticks = parse_log_ts_100ns(deadline)
        except (ValueError, OverflowError):
            return
        delay = delta_ms_100ns(max(raw["sched_exit_fill_ticks"]), sched_ticks)
        if delay >= 0:
            event["exitToFillMs"] = round(delay, 3)


def extract_fill_latencies(lines, *, context=None, read_ticks=None, pending=None, is_archive=False):
    """Extract durable fill_latency exec_timing events from plain strategy log lines (non-circular owner)."""
    ctx = dict(context or {})
    bot = ctx.get("bot")
    build = ctx.get("build")
    raw = None
    out = []

    def is_eligible(rec):
        if not (rec and rec["entries"] and rec["exits"] and rec["day"]):
            return False
        held = sum(q for _, _, _, q in rec["entries"])
        return bool(held and held == sum(q for _, _, q in rec["exits"]))

    def finish():
        nonlocal raw
        try:
            if is_eligible(raw):
                first_ticks, first_raw, first_dt, _ = min(raw["entries"], key=lambda item: item[0])
                sub_ms = round(delta_ms_100ns(first_ticks, raw["submitted_ticks"]))
                adj_lo, adj_hi, _ = compute_clock_bounds(raw["lowers"], raw["uppers"])
                ev = {
                    **ctx,
                    "event": "exec_timing",
                    "kind": "fill_latency",
                    "ts": timestamp(first_raw, local=True),
                    "tradingDate": ctx.get("tradingDate") or raw["day"],
                    "bot": ctx.get("bot") or raw["bot"],
                    "build": ctx.get("build") or raw["build"],
                    "slot": raw["slot"],
                    "entrySignal": raw["signal"].split("_")[0],
                    "submitToFillMs": float(sub_ms),
                }
                if adj_lo is not None and adj_hi is not None:
                    ev["clockOffsetMinMs"] = float(adj_lo)
                    ev["clockOffsetMaxMs"] = float(adj_hi)
                _fill_measurements(raw, ev)
                out.append(validate(ev))
        except (ValueError, TypeError, KeyError):
            pass
        raw = None

    for line in lines:
        head = _PLAIN_LINE.match(line.rstrip("\r\n"))
        if not head:
            continue
        try:
            seen_dt, seen_ticks = parse_log_ts_100ns(f"{head[1]}T{head[2]}")
        except ValueError:
            continue
        if (
            raw is not None
            and raw["closed_ticks"] is not None
            and seen_ticks - raw["closed_ticks"] >= POST_CLOSE_WINDOW_100NS
        ):
            finish()
        text = head[3]
        if text.startswith("session close enabled="):
            finish()
            if not ctx.get("build"):
                build = None
        elif m := BANNER.match(text):
            bot, build = m.groups()
        elif m := _PLAIN_SUBMIT.match(text):
            finish()
            deadline = _PLAIN_DEADLINE.search(text)
            raw = {
                "slot": _PLAIN_SLOTS[m[1]],
                "signal": m[2],
                "submitted": seen_dt,
                "submitted_ticks": seen_ticks,
                "bot": bot,
                "build": build,
                "entries": [],
                "exits": [],
                "entry_execs": {},
                "stop_working": {},
                "saw_order_line": False,
                "deadline": deadline[1] if deadline else None,
                "timed_reason": None,
                "checking": None,
                "legacy_exit": False,
                "sched_fpx_names": set(),
                "sched_exit_fill_ticks": [],
                "ids": set(),
                "day": None,
                "closed_ticks": None,
                "uppers": [],
                "lowers": [],
                "order_init": {},
                "order_cancel_req": {},
                "first_entry_fill_seen": None,
                "exit_sched_seen": None,
            }
        elif raw is None:
            continue
        elif raw["day"] is None and text.startswith(("exit ", "checking ")):
            _exit_intent(raw, text, seen_ticks)
        elif m := _PLAIN_ORDER.match(text):
            oid, oname, osig, ostate, at = m.groups()
            if raw["signal"] not in (oname, osig):
                continue
            raw["saw_order_line"] = True
            try:
                b_ticks = record_order_clock_evidence(raw, oid, oname, osig, ostate, at, seen_ticks)
            except (ValueError, TypeError):
                continue
            if (
                raw["day"] is None
                and oname == "Stop loss"
                and ostate == "Working"
                and (oco := _PLAIN_OCO.search(text))
            ):
                raw["stop_working"].setdefault(oco[1], b_ticks)
        elif m := _PLAIN_FILL.match(text):
            execution, oid, name, qty, _, signal, at = m.groups()
            if execution in raw["ids"] or raw["signal"] not in (name, signal):
                continue
            try:
                b_dt, b_ticks = record_fill_clock_evidence(raw, name, at, seen_ticks)
            except (ValueError, TypeError):
                continue
            raw["ids"].add(execution)
            if name == raw["signal"]:
                raw["entries"].append((b_ticks, at, b_dt, int(qty)))
                raw["entry_execs"][execution] = b_ticks
            else:
                raw["exits"].append((b_ticks, b_dt, int(qty)))
                if raw["legacy_exit"] and (fpx := _PLAIN_FPX.fullmatch(name)) and fpx[1] == raw["signal"]:
                    # Legacy dispatches name the signal only. Bind the first matching FPX.
                    raw["sched_fpx_names"].add(name)
                    raw["legacy_exit"] = False
                if name in raw["sched_fpx_names"]:
                    raw["sched_exit_fill_ticks"].append(b_ticks)
        elif m := _PLAIN_CLOSED.match(text):
            raw["day"] = m[1]
            raw["closed_ticks"] = seen_ticks
    if (
        is_eligible(raw)
        and raw["closed_ticks"] is not None
        and not is_archive
        and read_ticks is not None
        and -POST_CLOSE_SKEW_100NS <= (read_ticks - raw["closed_ticks"]) < POST_CLOSE_WINDOW_100NS
    ):
        if pending is not None:
            pending.append(raw["signal"])
    else:
        if is_archive and raw and raw["closed_ticks"] is not None:
            # The archive's mtime cannot establish that the cancel window elapsed.
            raw["lowers"] = []
            raw["uppers"] = []
        finish()
    return out


def _flat(obj):
    return {re.sub("[^a-z0-9]", "", k.lower()): v for k, v in obj.items()}


def _get(obj, *names):
    return next((obj[n.lower()] for n in names if obj.get(n.lower()) is not None), None)


def _status(value):
    if isinstance(value, bool):
        return "OK" if value else "FAIL"
    if not isinstance(value, str):
        return None
    status = value.strip().upper().replace(" ", "_")
    if status in {
        "OK",
        "FAIL",
        "FAILED",
        "PASS",
        "WARN",
        "WARNING",
        "ERROR",
        "STALE",
        "RUNNING",
        "STOPPED",
        "HEALTHY",
        "UNHEALTHY",
        "PENDING",
        "DISABLED",
        "UNKNOWN",
        "DEGRADED",
        "CRITICAL",
        "GREEN",
        "RED",
        "YELLOW",
        "CLEAR",
        "UP_TO_DATE",
        "REBOOT_REQUIRED",
        "MISSING",
        "DISCONNECTED",
        "CONNECTED",
    }:
        return status
    return "UNKNOWN"


def snapshots(data, source, context, fallback):
    """Extract per-account checks when available, otherwise one aggregate snapshot."""
    if isinstance(data, list):
        for item in data:
            yield from snapshots(item, source, context, fallback)
        return
    if not isinstance(data, dict):
        raise ValueError("snapshot object required")
    root = _flat(data)
    # SPD-046: For Fleet summary.json with explicit validated evidence.<alias> objects, join each
    # validated evidence alias with its matching accounts entry so firm/alias/bot/build/maxMicros/runSince persist.
    if source == "fleet" and isinstance(data.get("evidence"), dict):
        evidence_map = data["evidence"]
        accounts_map = data.get("accounts") if isinstance(data.get("accounts"), dict) else {}
        fleet_rows = []
        for ev_key, ev_obj in evidence_map.items():
            if not isinstance(ev_obj, dict):
                continue
            ev_alias = ev_obj.get("alias")
            if not isinstance(ev_alias, str) or not ev_alias.strip():
                continue
            try:
                clean_alias = label(ev_alias)
            except ValueError:
                continue
            if clean_alias in (None, MASK) or clean_alias != ev_key:
                continue
            merged = {}
            acct_row = accounts_map.get(ev_key)
            if isinstance(acct_row, dict):
                merged.update(acct_row)
            merged.update(
                {
                    "alias": clean_alias,
                    "firm": ev_obj.get("firm"),
                    "bot": ev_obj.get("bot"),
                    "build": ev_obj.get("build"),
                    "tradeDate": ev_obj.get("tradeDate"),
                }
            )
            issues = set(ev_obj.get("issues") or ()) if isinstance(ev_obj.get("issues"), list) else set()
            fleet_untrusted = (
                ev_obj.get("identityOk") is False
                or bool(issues & {"RESTART", "TRUNCATED", "PREFIX", "OFFSET", "REPLAY", "HEARTBEAT", "STALE"})
            )
            run_since_raw = None
            if isinstance(ev_obj.get("runSince"), str) and ev_obj["runSince"].strip():
                run_since_raw = ev_obj["runSince"].strip()
            elif isinstance(ev_obj.get("since"), str) and ev_obj["since"].strip():
                run_since_raw = ev_obj["since"].strip()
            elif not fleet_untrusted:
                hb_stamps = []
                if isinstance(ev_obj.get("heartbeat"), list):
                    for hb in ev_obj["heartbeat"]:
                        if isinstance(hb, dict):
                            for hk in ("dispatchUtc", "sampleUtc", "auditUtc"):
                                hv = hb.get(hk)
                                if isinstance(hv, str) and hv.strip():
                                    try:
                                        hb_stamps.append((parse_log_ts_100ns(hv)[1], hv.strip()))
                                    except ValueError:
                                        pass
                if hb_stamps:
                    run_since_raw = min(hb_stamps, key=lambda item: item[0])[1]
                elif isinstance(root.get("checkedUtc"), str) and root["checkedUtc"].strip():
                    run_since_raw = root["checkedUtc"].strip()
            if run_since_raw is not None:
                merged["runSince"] = run_since_raw
            settings_obj = ev_obj.get("settings")
            if not fleet_untrusted and isinstance(settings_obj, dict) and settings_obj.get("maxMicros") is not None:
                merged["maxMicros"] = settings_obj["maxMicros"]
            fleet_rows.append(merged)
        # B2: Real fleet_eval.py omits failed/restarted aliases from evidence and records them under problems[alias].
        problems_map = data.get("problems") if isinstance(data.get("problems"), dict) else {}
        seen_aliases = {r.get("alias") for r in fleet_rows if r.get("alias")}
        untrusted_problems = {"RESTART", "TRUNCATED", "PREFIX", "OFFSET", "REPLAY", "HEARTBEAT", "STALE"}
        for p_key, p_vals in problems_map.items():
            if not isinstance(p_vals, list) or not (set(p_vals) & untrusted_problems):
                continue
            try:
                clean_p = label(p_key)
            except ValueError:
                continue
            if clean_p in (None, MASK) or clean_p != p_key or clean_p in seen_aliases:
                continue
            fleet_rows.append({"alias": clean_p, "status": "FAIL"})
        if fleet_rows:
            rows = fleet_rows
        else:
            rows = None
    else:
        rows = None
    if rows is None:
        rows = _get(
            root, "accounts", "results", "bots", "targets", "members", "summaries", "accountResults"
        )
    checks = root.get("checks")
    if (
        rows is None
        and isinstance(checks, list)
        and any(
            isinstance(check, dict) and _get(_flat(check), "alias", "accountAlias", "bot")
            for check in checks
        )
    ):
        rows = checks
    if isinstance(rows, dict):
        # Dictionary keys can be private identifiers. Only explicit public labels cross the boundary.
        rows = [item for item in rows.values() if isinstance(item, dict)]
    if not isinstance(rows, list) or not rows:
        rows = [{}]
    for index, item in enumerate(rows):
        if not isinstance(item, dict):
            raise ValueError("invalid check")
        row = _flat(item)
        values = {}
        for group in (root, row):
            values.update(group)
            for key in (
                "summary",
                "health",
                "metrics",
                "watcher",
                "ops",
                "checks",
                "state",
                "nt",
                "probe",
                "connection",
                "snapshot",
            ):
                if isinstance(group.get(key), dict):
                    values.update(_flat(group[key]))
        stamps = (
            "ts",
            "timestamp",
            "checkedUtc",
            "checkedAtUtc",
            "generatedUtc",
            "generatedAtUtc",
            "timestampUtc",
            "asOfUtc",
            "createdUtc",
            "finishedUtc",
            "utc",
            "capturedUtc",
            "checkUtc",
            "generatedAt",
            "checkedAt",
            "observedUtc",
            "tsUtc",
            "asOf",
            "startedUtc",
            "runUtc",
            "timeUtc",
        )
        raw_ts = _get(row, *stamps) or _get(values, *stamps)
        ts = timestamp(raw_ts or fallback)
        event = {
            "event": "ops_health",
            "source": source,
            "ts": ts,
            "tradingDate": _get(values, "tradingDate", "tradeDate") or trading_day(ts),
            **{key: context.get(key) or _get(values, key) for key in ("firm", "alias", "bot", "build")},
        }
        event["alias"] = event["alias"] or _get(values, "accountAlias", "targetAlias")
        if len(rows) > 1 and label(event["alias"]) in (None, MASK):
            event["memberIndex"] = index
        aliases = {
            "watcherLatencyMs": (
                "latencyMs",
                "durationMs",
                "elapsedMs",
                "pollMs",
                "checkMs",
                "watchLatencyMs",
            ),
            "stale": ("isStale", "watcherStale", "watchdogStale", "stalePoll"),
            "connected": ("isConnected", "ntConnected"),
            "openOrders": ("openOrderCount", "ordersOpen"),
            "openPositions": ("openPositionCount", "positionsOpen"),
            "updateStatus": ("windowsUpdateStatus", "wuauservStatus"),
            "status": ("overall", "verdict", "result", "ok", "healthy", "overallStatus", "severity"),
        }
        for key in OPS_FIELDS:
            if key in ("source", "memberIndex"):
                continue
            value = _get(row, key, *aliases.get(key, ()))
            if value is None:
                value = _get(values, key, *aliases.get(key, ()))
            if value is None:
                continue
            if key in ("sshdStatus", "updateStatus", "status"):
                value = _status(value)
            elif key in ("openOrders", "openPositions") and isinstance(value, list):
                value = len(value)
            elif key in BOOLS and isinstance(value, str):
                value = {"true": True, "false": False, "connected": True, "disconnected": False}.get(
                    value.lower()
                )
            if value is not None:
                event[key] = value
        if "watcherLatencyMs" not in event:
            seconds = _get(values, "durationSec", "elapsedSec", "elapsedSeconds", "durationSeconds")
            if seconds is not None:
                event["watcherLatencyMs"] = number(seconds, "watcherLatencyMs") * 1000
        if event.get("status") == "DISCONNECTED":
            event.setdefault("connected", False)
        if event.get("status") == "STALE":
            event["stale"] = True
        if not any(k in event for k in OPS_FIELDS if k != "source"):
            raise ValueError("no recognized measurements")
        yield validate(event)
