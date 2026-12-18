"""Local evidence binding for drill controllers, state evaluator and post checks."""
import json, re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from observations import sampled_cash

def stamp(folder, filename, kind, run, evening):
    lines = (Path(folder) / filename).read_text().splitlines()
    fields = dict(x.split("=", 1) for x in lines)
    if (len(lines) != 4 or fields.get("run") != run or fields.get("kind") != kind
            or fields.get("evening") != evening or not re.fullmatch(r"[\d-]{10}T[\d:]{8}(?:\.\d{6})?Z", fields.get("utc", ""))):
        raise ValueError("marker mismatch")
    t = datetime.fromisoformat(fields["utc"][:-1]) - timedelta(hours=6)
    if t.date().isoformat() != evening:
        raise ValueError("marker date")
    return t

def fault_times(folder, env, st):
    d1 = env["DRILL_KIND"] == "D1"
    def read(file, kind):
        return stamp(folder, file+".txt", kind, st["run"], env["EVENING"])
    begin = read("fault_started", "D1_disconnect" if d1 else "D2_nt_exit")
    end = read("fault_ended", "D1_reconnect" if d1 else "D2_nt_restarted")
    down = read("cut_start", "D1_disconnected") if d1 else read("d2_nt_exited", "D2_zero")
    checked = read("cut_verified", "D1_duration") if d1 else read("d2_stopped", "D2_stopped")
    wait = (checked-down if d1 else end-checked).total_seconds()
    if (not begin <= down <= checked <= end or (end-begin).total_seconds() >= int(env["FAULT_MAX_SEC"])
            or wait < int(env["CUT_DURATION_SEC" if d1 else "RESTART_DOWN_SEC"])
            or (Path(folder)/"fault_failed.txt").exists()):
        raise ValueError("fault duration")
    if d1:
        a,b = map(datetime.fromisoformat, st["outage_pair"])
        if not down <= a < b <= checked:
            raise ValueError("outage heartbeat")
    return begin, down, end

def entry_cash_ready(st, env):
    debit = float(env["CASH_ONLY"])
    if debit == -1:
        return True
    series = st.get("cash_series")
    return bool(series and not st.get("cash_invalid") and st["entry_cash"] is not None and
                sampled_cash(series, env["EVENING"], float(env["PRE_CASH"]), debit, float(env["VERIFIED_RT"]),
                             None, st["entry"]["seen"], None) and
                all(abs(float(env["PRE_CASH"]) - cash - debit) <= .005
                    for cash in (st["entry_cash"], series[-1][1])))

def can_inject(st, env, now):
    return (st["phase"] == "IN_TRADE" and st["fault_ready"]
            and entry_cash_ready(st, env)
            and st["entry"] and st["legs"]["stop"] and st["legs"]["target"] and not st["exit"] and not st["hold"] and not st["end"]
            and not st["fault_started"] and st["kind"] == env["DRILL_KIND"] and st["evening"] == env["EVENING"]
            and now < datetime.fromisoformat(st["deadline"])
            and all(0 <= (now-datetime.fromisoformat(st[k])).total_seconds() <= 60 for k in ("health_at","qualified_at")))

def healthy(sr, st, env, outage=False):
    def ct(key):
        return datetime.fromisoformat(sr[key].replace("Z","+00:00")).astimezone(timezone.utc).replace(tzinfo=None)-timedelta(hours=6)
    try:
        if (sr["records"]!="1" or sr["recmeta.lines"]!="17" or sr["recmeta.accountLines"]!="1"
            or sr["recmeta.accountMatchesStem"]!="True" or sr["rec.format"]!="9" or sr["files.manual"]!="0"
            or sr["rec.status"] != "RECOVERY" or sr["rec.recoveryRequired"] != "1"
            or sr["rec.pendingDate"] != env["DAY"] or sr["rec.pendingSignal"] != st["entry"]["name"]):
            return False
        prev = None
        for i in ("1","2"):
            h = "hb"+i+"."
            t = ct("nowUtc" if i=="1" else "nowUtc2")
            d, c = ct(h+"dispatchUtc"), ct(h+"lastCompletedAuditUtc")
            expected = dict(run=st["run"],completed="True",held=str(outage),manualHold="False",
                            stateOk="True",validated="True",recoveryRequired="True")
            if (any(sr[h+k]!=v for k,v in expected.items()) or not t-timedelta(seconds=60)<=d<=c<=t+timedelta(seconds=2)
                or prev and prev >= d):
                return False
            prev = c
        return (ct("nowUtc2")-ct("nowUtc")).total_seconds() >= 7
    except (ValueError, KeyError, TypeError):
        return False
