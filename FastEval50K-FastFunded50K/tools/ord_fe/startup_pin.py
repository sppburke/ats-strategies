"""Offline only. Return the full startup ID to the supervising shell."""
from datetime import datetime, timedelta
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "impl_readiness/checks"))
from kits import banner, data, grammar, need, segment, slots, state, sunday


def startup_id(root, mvid):
    kv, logs = state(root / "startup.state")
    rid = kv["hb2.run"]
    pin = data(root / "pin.json")
    attempt = data(root / "attempt.json")
    cfg = data(root / "settings.json")
    report = data(root / "evidence.json")
    need(attempt["mvid"] == mvid and attempt["config"] == cfg and pin["day"] == attempt["day"])
    need(pin == report["pin"] and sunday.digest(rid) == pin["run"])
    day = pin["day"]
    calendar = data(root / "calendar.json")
    need(day == min(d for d in calendar if calendar[d] != "closed"))
    # Archived v44 reviews include already stopped drill predecessors. They
    # cannot authorize a current start or return a current CLI handoff.
    if "install" not in attempt:
        legacy = banner("v44", mvid)
        _, rows = segment(logs, rid, legacy, False)
        need(slots.trading_day(datetime.fromisoformat(rows[0][:23])) == day)
        if day > sunday.CAL:
            need(__name__ != "__main__" and day == sunday.DAY)
            stopped_kv, stopped = state(root / "stopped.state")
            need(stopped_kv["hb2.run"] == rid and stopped[:len(logs)] == logs)
            segment(stopped, rid, legacy, True)
        return rid

    identity = sunday.installed()
    need(attempt["install"] == identity and identity["mvid"] == mvid and cfg == data(root / "disabled.json"))
    need(pin["attempt"] == sunday.digest(attempt))
    need(pin["evidence"] == sunday.digest({k:v for k,v in report.items() if k != "pin"}))
    signal = sunday.first_signal(root, day, identity)
    start = datetime.fromisoformat(attempt["start"])
    need(signal.isoformat() == attempt["signal"] and
         signal - timedelta(minutes=29 if day == sunday.DAY else 57) <= start < signal - timedelta(minutes=19))
    need((report["day"], report["mode"], report["slot"]) == (day, "START", "start")
         and all(report[k] is True for k in ("complete", "running", "paired"))
         and report["issues"] == [] and not any(report[k] for k in ("working", "positions", "differences", "holds", "faults")))
    need(0 < report["lines"] <= len(logs) and
         sunday.digest(logs[:report["lines"]]) == report["maskedLogDigest"] == pin["startup"])
    pre, rows = segment(logs, rid, identity["banner"], False)
    watchdog = next(i for i, l in enumerate(logs) if grammar.g_ws(l) and grammar.g_ws(l)[1] == rid)
    need(watchdog < report["lines"] and sunday.digest(logs[:watchdog+1]) == pin["prefix"])
    need(len(pre) == 3 and not grammar.conn_problems(rows, scheduled=True) and
         not any(grammar.trading(l) or grammar.g_dr(l) or grammar.g_mn(l) or
                 grammar.low(l).startswith(("hold:", "additionalsafetyfault:", "usdcashvalue", "cashchanged"))
                 for l in rows))
    t1, t2 = map(sunday.local, (kv["nowUtc"], kv["nowUtc2"]))
    need(start - timedelta(seconds=2) <= datetime.fromisoformat(rows[0][:23]) <= t1
         and t1 + timedelta(seconds=7) <= t2 < signal)
    need(datetime.fromisoformat(report["sampleTimes"][-1]).astimezone(sunday.CT).replace(tzinfo=None) <= t1)
    for n, t in enumerate((t1, t2), 1):
        hb = {k[4:]: v for k, v in kv.items() if k.startswith(f"hb{n}.")}
        need(hb["completed"] == hb["validated"] == hb["stateOk"] == "True" and
             hb["held"] == hb["manualHold"] == hb["recoveryRequired"] == "False")
        sent, audit = sunday.local(hb["dispatchUtc"]), sunday.local(hb["lastCompletedAuditUtc"])
        need(t - timedelta(seconds=60) <= sent <= audit <= t + timedelta(seconds=2))
    need(sunday.local(kv["hb1.lastCompletedAuditUtc"]) < sunday.local(kv["hb2.dispatchUtc"]))
    need(kv["files.manual"] == "0" and kv["stem.manual"] == "False")
    if cfg["MAX_MICROS"] == "1":
        need(calendar[day] == "16:00")
        swap = sunday.reviewed(root, cfg, identity)
        need(swap["day"] == day and swap == data(root / "sunday.json") and sunday.digest(swap) == attempt["transition"])
        need(sunday.digest(logs[:swap["stopped"]]) == swap["prefix"] and
             logs[swap["stopped"]:] == pre + rows and pin["cash"] == float(swap["cash"])
             and pin["floor"] == float(swap["preview"]["floor"]))
        sunday.rolled({k[4:]: v for k, v in kv.items() if k.startswith("rec.")}, day)
    return rid


if __name__ == "__main__":
    try:
        print(startup_id(Path(sys.argv[1]), sys.argv[2]))
    except Exception:
        sys.exit("STOP. Saved startup, loaded module or ordinary pin mismatch.")
