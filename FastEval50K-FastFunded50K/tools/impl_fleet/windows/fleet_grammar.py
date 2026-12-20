"""Fleet-local NT8 identity, record and connection grammar."""

import math
import unicodedata
from datetime import date
import re
from datetime import datetime

TS = r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d{3} "
RUNID = r"[0-9a-f]{32}"
SIGF = r"FP[LS]\d+_[0-9a-f]{32}"
CONTRACT = r"(?:(?:03|06|09|12)-[0-9]{2}|(?:MAR|JUN|SEP|DEC)[0-9]{2})"
PATH = r"(?=[^,\s])(?:(?!run=)[^,])+"

GR_SU = (
    TS
    + r"startup LIVE MNQ ("
    + CONTRACT
    + r"), run=("
    + RUNID
    + r"), stateOk=(True|False), orders and prices connected=(True|False), flat=(True|False), "
    + r"recovery required=(?:True ("
    + SIGF
    + r") \d{4}-\d\d-\d\d|False (?:"
    + SIGF
    + r")?)$"
)
GR_DR = TS + r"Simulation drills enabled on \S+ at \d\d:\d\d(?:,\d\d:\d\d)* Chicago, DrillOnly=(True|False)$"
GR_MN = (
    TS
    + r"MANUAL (ON|OFF) UTC (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{7}Z) "
    + PATH
    + r"\.manual, run=("
    + RUNID
    + r"), HOLD, no authored orders until reconciliation and restart$"
)
GR_WS = TS + r"watchdog started, heartbeat " + PATH + r"\.txt\.heartbeat, run=(" + RUNID + r")$"
STOP_RE = re.compile(
    TS
    + r"watchdog stopped, recovery required=(True|False) ((?:"
    + SIGF
    + r")?), stateOk=(True|False), validated=(True|False), run=("
    + RUNID
    + r")$"
)
BENIGN_STARTUP = TS + r"startup requires connected order and price services$"
EMB_TS = re.compile(r"\d{4}-\d\d-\d\d\s*\d\d:\d\d:\d\d\.\d{3}")


def body(line):
    return re.sub(r"\s+", "", re.sub(r"^\s*\d{4}-\d\d-\d\d\s*\d\d:\d\d:\d\d(?:\.\d+)?", "", line))


def low(line):
    return body(line).lower()


def cut(line, lead):
    b = low(line)
    return len(b) >= 1 and lead.lower().startswith(b)


def c_su(line):
    b = low(line)
    return (
        "startuplive" in b
        or "startupdemo" in b
        or "startupother_acct" in b
        or cut(line, "startupLIVEMNQ")
        or (b.startswith("startup") and not re.match(BENIGN_STARTUP, line))
    )


def c_dr(line):
    return "simulationdrills" in low(line) or cut(line, "Simulationdrillsenabledon")


def c_mn(line):
    b = low(line)
    return "manualon" in b or "manualoff" in b or cut(line, "MANUALONUTC") or cut(line, "MANUALOFFUTC")


def c_st(line):
    return "watchdogstop" in low(line) or cut(line, "watchdogstopped,recoveryrequired=")


def c_ws(line):
    return "watchdogstart" in low(line) or cut(line, "watchdogstarted,heartbeat")


def c_wd(line):
    return "watchdogst" in low(line) or cut(line, "watchdogst")


def g_su(line):
    return re.match(GR_SU, line)


def g_dr(line):
    return re.match(GR_DR, line)


def g_mn(line):
    return re.match(GR_MN, line)


def g_ws(line):
    return re.match(GR_WS, line)


def g_st(line):
    return STOP_RE.match(line)


def ts_ok(line):
    try:
        datetime.strptime(line[:23], "%Y-%m-%d %H:%M:%S.%f")
        return True
    except ValueError:
        return False


def line_ts(line):
    return datetime.strptime(line[:23], "%Y-%m-%d %H:%M:%S.%f")


def malformed(line):
    return bool(
        not re.match(TS + r"\S", line)
        or not ts_ok(line)
        or EMB_TS.search(line[24:])
        or (c_su(line) and not g_su(line))
        or (c_dr(line) and not g_dr(line))
        or (c_mn(line) and not g_mn(line))
        or (c_st(line) and not g_st(line))
        or (c_ws(line) and not g_ws(line))
        or (c_wd(line) and not (g_st(line) or g_ws(line)))
    )


EXPO_FLAT = TS + r"signed strategy 0, PositionAccount 0, account row 0, ledger 0, other exposure False: agree$"

CS = r"(Disconnected|Disconnecting|ConnectionLost|Connected|Connecting)"
CU_RE = re.compile(
    TS
    + r"connection update Status="
    + CS
    + r", PriceStatus="
    + CS
    + r", PreviousStatus="
    + CS
    + r", PreviousPriceStatus="
    + CS
    + r", live Status=(Disconnected|Disconnecting|ConnectionLost|Connected|Connecting|\?), "
    + r"live PriceStatus=(Disconnected|Disconnecting|ConnectionLost|Connected|Connecting|\?), "
    + r"deferred=(True|False)$"
)
CC_RE = re.compile(TS + r"connection confirmed, deferred update cleared$")


def c_cn(line):
    return low(line).startswith("connection") or cut(line, "connection")


def conn_problems(
    lines,
    watchdog_ts=None,
    startup_window_sec=60,
    prev_lines_count=0,
    base_offset=0,
):
    """Validate connection history for a live run segment.

    Permits only fully Connected updates and, during initial startup (before order/trade
    activity, rollover, or prior checks, and within startup_window_sec of watchdog start),
    one or more deferred Connecting/Connecting reports while both live services read Connected,
    followed by one 'connection confirmed, deferred update cleared' clearance.
    Any later Connecting/Connecting pair or adverse connection report is refused.
    """
    out = []
    open_ = False
    cleared = False
    past_start = False
    watchdog_started = False
    sessions_seen = 0

    for idx, line in enumerate(lines):
        abs_idx = base_offset + idx
        b = low(line)
        if "connectionlost,orders" in b or "orderorpriceconnectionunavailable" in b:
            out.append("connection loss logged")
        if not c_cn(line):
            if g_ws(line):
                watchdog_started = True
            # BeginDay may close the prior date at startup, before session one.
            if b.startswith("priorconfirmedclose") and (sessions_seen or watchdog_started):
                past_start = True
            if line[24:].startswith("session "):
                sessions_seen += 1
                if sessions_seen >= 2:
                    past_start = True
            if not past_start and b.startswith(
                (
                    "recoverymarkerinstalledfor",
                    "submitting",
                    "entryreturn",
                    "order",
                    "execution",
                    "watchdogstopped",
                )
            ):
                past_start = True
            continue

        m = CU_RE.match(line)
        c = CC_RE.match(line)
        ts = line_ts(line) if ts_ok(line) else None

        if m:
            st, pst, pv, ppv, lst, lpst, d = m.groups()
            if (lst, lpst) != ("Connected", "Connected"):
                out.append("live service not Connected")
            elif watchdog_started and "ConnectionLost" in (pv, ppv):
                out.append("ConnectionLost after watchdog start")
            elif d == "True":
                if (st, pst) != ("Connecting", "Connecting"):
                    out.append("non-Connecting deferral")
                elif cleared:
                    out.append("renewed deferral after clearance")
                elif past_start:
                    out.append("deferred update after startup")
                elif prev_lines_count > 0 and abs_idx >= prev_lines_count:
                    out.append("deferred update after prior check")
                elif (
                    watchdog_ts is not None
                    and ts is not None
                    and (ts - watchdog_ts).total_seconds() > startup_window_sec
                ):
                    out.append("deferred update past startup window")
                else:
                    open_ = True
            elif (st, pst) != ("Connected", "Connected"):
                out.append("adverse connection report")
        elif c:
            if past_start:
                out.append("startup clearance after activity")
            if prev_lines_count > 0 and abs_idx >= prev_lines_count:
                out.append("startup clearance after prior check")
            if (
                watchdog_ts is not None
                and ts is not None
                and (ts - watchdog_ts).total_seconds() > startup_window_sec
            ):
                out.append("startup clearance past startup window")
            if not open_:
                out.append("clearance without deferral")
            open_ = False
            cleared = True
        else:
            out.append("malformed connection line")

    if open_:
        out.append("deferred update not cleared")
    return out


BOTS = {
    "FastEval50K": "FastEval",
    "FastFunded50K": "FastFunded",
    "FastEval50K_MFFU": "FastEvalMffu",
    "FastFunded50K_MFFU": "FastFundedMffu",
}
FEEDS = {
    "lucid": {"tradovate", "cqg"},
    "boxcar": {"rithmic"},
    "mffu": {"tradovate"},
    "fundednext": {"tradovate", "cqg"},
}
RECORD = (
    "format account mode FundedVersion start floor status lastEod confirmedProfit "
    "confirmedDate modelProfit modelDate dayPnl dayPnlDate recoveryRequired "
    "pendingSignal pendingDate"
).split()
NUMERIC = "start floor confirmedProfit modelProfit dayPnl".split()
FLAGS = "completed held manualHold stateOk validated recoveryRequired".split()


def require(condition):
    if not condition:
        raise ValueError("INCOMPLETE")


def contract_id(name):
    require(re.fullmatch("MNQ " + CONTRACT, name))
    suffix = name[4:]
    month = {"MAR": "03", "JUN": "06", "SEP": "09", "DEC": "12"}
    return month.get(suffix[:3], suffix[:2]) + "-" + suffix[-2:]


def matrix(alias, firm, feed, bot, maximum):
    m = re.fullmatch(r"(lucid|boxcar|mffu|fundednext)_([ef])[1-9][0-9]?", alias)
    require(m and firm == m[1] and feed in FEEDS[firm])
    expected = "FastEval50K" if m[2] == "e" else "FastFunded50K"
    require(bot == expected + ("_MFFU" if firm == "mffu" else ""))
    require(type(maximum) is int and 1 <= maximum <= (30 if firm == "mffu" else 40))


def stem(account):
    # A supplementary code point occupies two non-letter UTF-16 code units.
    require(account.strip() == account and account and not re.search(r"[=\x00-\x1f]", account))
    require(not re.match(r"(?i:demo|sim)|\d+\Z", account))
    return "".join(
        "__" if ord(c) > 65535 else c if unicodedata.category(c) in {"Lu", "Ll", "Lt", "Lm", "Lo", "Nd"} else "_"
        for c in account
    )


def fields(text, keys):
    require(text.endswith("\n"))
    result = {}
    for row in text.splitlines():
        k, v = row.split("=")
        require(k in keys and k not in result)
        result[k] = v
    require(result.keys() == set(keys))
    return result


def parse_record(text, bot, account):
    r = fields(text, RECORD)
    require(bot in BOTS and r["format"] == "9" and r["account"] == account)
    funded = bot.startswith("FastFunded")
    expected_version = ("21" if bot == "FastFunded50K_MFFU" else "11") if funded else "10"
    require((r["mode"], r["FundedVersion"]) == (("funded" if funded else "evaluation"), expected_version))
    for k in NUMERIC:
        require(re.fullmatch(r"-?[0-9]+(?:\.[0-9]+)?(?:[Ee][+-]?[0-9]+)?", r[k]))
        r[k] = float(r[k])
        require(math.isfinite(r[k]))
    require(r["start"] == 50000 and -2000 <= r["floor"] <= 100 and r["confirmedProfit"] > -r["start"])
    d = date.fromisoformat(r["lastEod"]).isoformat()
    require(all(r[k] == d for k in ("lastEod", "confirmedDate", "modelDate", "dayPnlDate")))
    if r["recoveryRequired"] == "1":
        require(r["status"] == "RECOVERY" and r["pendingDate"] == d and re.fullmatch(SIGF, r["pendingSignal"]))
    else:
        require(r["recoveryRequired"] == "0" and not r["pendingSignal"] and not r["pendingDate"])
        require(r["status"] in (("", "FAILED", "STUCK") if funded else ("", "FAILED", "PASSED", "REPLACE")))
    return r


def identify(lines, account, base, contract):
    """Check raw strings before substituting the internal startup token, even before since."""
    result = []
    current = None
    enrolled = contract_id(contract)
    expiry = None
    for line in lines:
        message = line[24:]
        if message.startswith("startup ") and not re.fullmatch(BENIGN_STARTUP, line):
            prefix = "startup " + account + " MNQ "
            require(message.startswith(prefix))
            line = line[:24] + "startup LIVE MNQ " + message[len(prefix) :]
            match = g_su(line)
            require(match and current is None)
            expiry = contract_id("MNQ " + match[1])
            current = match[2]
        else:
            require(not g_su(line))
        require(not malformed(line) and not c_dr(line))
        if g_ws(line):
            require(message == f"watchdog started, heartbeat {base}.txt.heartbeat, run={current}")
        if g_mn(line):
            require(
                current
                and message.endswith(
                    f" {base}.manual, run={current}, HOLD, no authored orders until reconciliation and restart"
                )
            )
        if stop := g_st(line):
            require(current == stop[5])
            if expiry != enrolled:
                # A retained run on a previous quarter must have stopped cleanly.
                require((expiry[-2:], expiry[:2]) < (enrolled[-2:], enrolled[:2]))
                require(stop.groups()[:4] == ("False", "", "True", "True"))
            current = None
        result.append(line)
    require(expiry == enrolled)
    return result
