"""Local inputs for the first ordinary session after the Dec 18 calibration."""
import ast
from datetime import datetime, timedelta
from pathlib import Path
import sys
from zoneinfo import ZoneInfo
from decimal import Decimal
import hashlib
import json
import re

DAY = "2026-12-21"
CAL = "2026-12-18"
FALLBACK = "2026-12-22"
MONDAY_FOLDER = "run_20261221_one"


def require(ok):
    if not ok:
        raise ValueError("invalid Sunday evidence")


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs))
    return result


def private(path):
    require(path.is_file() and not path.is_symlink() and not path.stat().st_mode & 0o077)
    return path.read_text()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def manual_ids(path, *, strict=False):
    require(path.is_file() and not path.is_symlink())
    manual = json.loads(private(path) if strict else path.read_text(), object_pairs_hook=unique)
    require(isinstance(manual, dict))
    for oid, eid in manual.items():
        require(re.fullmatch(r"[0-9]{6,}", oid) and re.fullmatch(oid + r"_[0-9]+", eid))
    return manual


def calibration(lines, inv):
    # CAL prints str() of each SQL column, moving execution Time to a suffix.
    # Hash those same values at START. Preserve ticks, fees and unrounded averages.
    fills, orders = [], []
    for line in lines:
        if line.startswith("   exec "):
            body, sep, ticks = line[8:].partition(" | time ")
            row = ast.literal_eval(body)
            require(sep and ticks.isdigit() and isinstance(row, list) and len(row) == 11)
            fills.append([ticks, *row])
        elif line.startswith("   order "):
            row = ast.literal_eval(line[9:])
            require(isinstance(row, list) and len(row) == 13)
            orders.append(row)
    require(lines[-1] == "[exit 0]" and [s for s in lines if s.startswith("RESULT:")] == ["RESULT: RECONCILED"])
    require(len(fills) == 2 and len(orders) == inv["expected_orders"] - 9)
    require(all(r[9] in inv["exec_ids"] and Decimal(r[5]) == Decimal(r[6]) == 0 for r in fills)
            and all(r[0] in inv["order_ids"] for r in orders))
    return digest([sorted(fills), sorted(orders)])


def binding(folder, cfg):
    plan = json.loads(private(folder / "expected_replacement.json"), object_pairs_hook=unique)
    require(plan["schema"] == "fasteval_record_recovery_plan_v1" and plan["day"] == CAL
            and re.fullmatch("[0-9a-f]{32}", plan["run"]) and plan["pre_sr"]["heartbeat"]["run"] == plan["run"])
    inv, a = plan["inventory"], plan["arithmetic"]
    require(inv["expected_orders"] in (12, 13) and inv["expected_execs"] == 7)
    for kind in ("order", "exec"):
        ids = inv[kind + "_ids"]
        require(ids == sorted(set(ids)) and len(ids) == inv["expected_" + kind + "s"])
    for key, setting in (("verified_rt", "VERIFIED"), ("cash_only", "DEBIT"), ("b8_cost_per_micro", "COST")):
        require(Decimal(a[key]) == Decimal(cfg[setting]))
    require(Decimal(a["db_fees"]) == 0 and Decimal(cfg["COST"]) == 2)
    rec, preview = plan["replacement"], plan["rollover_preview"]
    profit = Decimal(rec["confirmedProfit"])
    floor = max(Decimal("-2000"), min(profit - 2000, Decimal("100")))
    require(rec["status"] == preview["status"] == "" and preview["liveStatus"] == "trading"
            and rec["lastEod"] == preview["from_day"] == CAL and preview["to_day"] == DAY
            and Decimal(rec["start"]) == Decimal(cfg["START_BALANCE"])
            and Decimal(rec["floor"]) == -2000 and Decimal(a["final_cash"]) == Decimal(rec["start"]) + profit
            and Decimal(preview["confirmedProfit"]) == Decimal(preview["modelProfit"]) == profit
            and Decimal(preview["floor"]) == floor and Decimal(preview["room"]) == profit - floor
            and Decimal(preview["dayPnl"]) == 0)
    terms = calibration(private(folder / "cal_reconcile.txt").splitlines(), inv)
    return dict(plan=digest(plan), predecessor=plan["run"], signal=plan["pending_signal"],
                lines=plan["pre_sr"]["log_count"], inventory=digest(inv), terms=terms,
                cash=a["final_cash"], preview=preview,
                manual=digest(manual_ids(folder / "manual_ids.json", strict=True)))

# binding() above remains usable by the historical v44 readiness reader.
# Current dispatch must additionally pass reviewed(), including the full
# stopped chain and the independently installed Analyzer identity.
GUID = r"[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}"
BOT = Path(__file__).resolve().parents[1]
INSTALL = BOT / "install_fe"
ARCHIVE = BOT / "cal_fe/run_20261217"
OPEN = datetime(2026, 12, 20, 17)
CT = ZoneInfo("America/Chicago")
HOURS = "CME US Index Futures ETH / CME US Index Futures ETH"


def single(values):
    value, = values
    return value


def installed():
    def read(name):
        path = INSTALL / name
        require(path.is_file() and not path.is_symlink())
        return path.read_text().strip()

    def fields(name):
        return unique([line.split("=", 1) for line in read(name).splitlines()
                       if line and not line.startswith("#")])

    target = fields("target.env")
    pin = fields("pins.env")["V45"]
    require(re.fullmatch("[0-9a-f]{64}", pin) and target["NEW"] == pin and
            target["BUILD"] == "v45" and target["TAG"] == "1218" and
            target["CHECK"] == "'FastEval50K v45, module '")
    source = INSTALL / "FastEval50K_v45_1218.cs"
    require(not source.is_symlink() and hashlib.sha256(source.read_bytes()).hexdigest() == pin)
    code = source.read_text(encoding="utf-8-sig")
    require("AddDataSeries(BarsPeriodType.Minute, 59);" in code and
            "FeeBurstMilliseconds = 5;" in code and "Calculate = Calculate.OnBarClose;" in code)
    mvid = read("10_loaded_mvid.txt")
    seed = read("10_seed_attempt.txt")
    require(re.fullmatch(GUID, mvid) and re.fullmatch(r"fasteval_eval_base_1218_20261218\d+", seed))
    banner = f"FastEval50K v45, module {mvid}, Calculate=OnBarClose"
    for name in ("seed", "eval_base", "eval_extreme"):
        require(read("10_" + name + "_output_verified.txt") == banner)
    return dict(build="v45", tag="1218", sha256=pin, seed=seed, mvid=mvid, banner=banner)


def local(value):
    require(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{7}Z", value))
    return datetime.fromisoformat(value[:-2] + "+00:00").astimezone(CT).replace(tzinfo=None)


def rolled(rec, day=DAY):
    fields = dict(format="9", mode="evaluation", FundedVersion="10", status="", recoveryRequired="0",
                  pendingDate="", pendingSignal="", lastEod=day, modelDate=day, confirmedDate=day, dayPnlDate=day)
    amounts = dict(start="50565.08", floor="-2000", confirmedProfit="-22.38", modelProfit="-22.38", dayPnl="0")
    require(set(rec) == fields.keys() | amounts.keys() and all(rec[k] == v for k, v in fields.items()))
    for k, value in amounts.items():
        tol = Decimal("1e-9") if k in ("modelProfit", "confirmedProfit") else 0
        require(Decimal(rec[k]).is_finite() and abs(Decimal(rec[k]) - Decimal(value)) <= tol)


def sample(sr, manual, stopped):
    import log_grammar as g
    kv, logs, a, b = (sr[k] for k in ("kv", "logs", "h1", "h2"))
    rolled(sr["rec"])
    require(not sr["dup"] and not sr["recbad"] and kv["records"] == kv["recmeta.accountLines"] == "1"
            and kv["recmeta.accountMatchesStem"] == "True" and kv["recmeta.lines"] == "17")
    for ext in ("log", "txt.heartbeat", "lock", "manual.gate", "manual"):
        present = manual or ext != "manual"
        require(kv["files." + ext] == str(int(present)) and kv["stem." + ext] == str(present))
    require(kv["log.count"] == kv["log.sent"] == str(len(logs)) and not kv["log.since"]
            and kv["log.terminated"] == "True" and re.fullmatch("[0-9a-f]{64}", kv["log.sha256"])
            and not any(g.malformed(l) for l in logs))
    for key, match in (("startup", g.g_su), ("drill", g.g_dr), ("manualOn", g.g_mn)):
        count = sum(bool(match(l)) for l in logs)
        require(kv["id." + key] == f"{count}/{count}")
    t1, t2 = local(kv["nowUtc"]), local(kv["nowUtc2"])
    require(t2 - t1 >= timedelta(seconds=7) and re.fullmatch(g.RUNID, a["run"]) and a["run"] == b["run"])
    for hb, t in ((a, t1), (b, t2)):
        require(hb["completed"] == hb["validated"] == hb["stateOk"] == "True"
                and hb["held"] == hb["manualHold"] == str(manual) and hb["recoveryRequired"] == "False")
        sent, audit = local(hb["dispatchUtc"]), local(hb["lastCompletedAuditUtc"])
        require(OPEN <= sent <= audit <= t + timedelta(seconds=2))
        require(stopped or t - sent <= timedelta(seconds=60))
    require(a == b if stopped else local(a["lastCompletedAuditUtc"]) < local(b["dispatchUtc"]))
    return t1, t2


def flat_run(lines, rid, banner, first):
    import log_grammar as g
    texts = [l[24:] for l in lines]
    require(texts[0] == "session close enabled=True, seconds=30, tick=0.25, point value=2, fees per micro=unknown, first fill requires reconciliation")
    require(re.fullmatch("trading hours " + HOURS + r", cash sessions \d+, ranges \d+, MaxMicros 1, quantity Strategy, brackets PerEntryExecution", texts[1]))
    require(texts[2] == banner and sum(t.startswith("FastEval50K v") for t in texts) == 1)
    require([l for l in lines if g.g_su(l)] == [lines[3]] and
            g.g_su(lines[3]).groups()[1:5] == (rid, "True", "True", "True") and texts[3].endswith("recovery required=False "))
    require([g.g_ws(l)[1] for l in lines if g.g_ws(l)] == [rid] and
            [l for l in lines if g.g_st(l)] == [lines[-1]] and
            g.g_st(lines[-1]).groups() == ("False", "", "True", "True", rid))
    prior = "prior confirmed close 2026-12-18 profit -22.38"
    session = "session 2026-12-21, confirmed cash 50542.70, model -22.38, floor -2000.00, room 1977.62, daily 0.00, status trading"
    require([t for t in texts if t.startswith("prior confirmed close")] == ([prior] if first else []))
    require([t for t in texts if t.startswith("session 20")] == [session])
    live = single(t for t in texts if t.startswith("live on "))
    require(re.fullmatch(r"live on MNQ (?:MAR27|03-27), start 50565\.08, yardstick [0-9.]+, active contract True, mode evaluation, status trading", live))
    require((texts.index(prior) if first else 3) < texts.index(session) < texts.index(live)
            < next(i for i, l in enumerate(lines) if g.g_ws(l)))
    require(not g.conn_problems(lines) and not any(g.trading(l) or g.g_dr(l) for l in lines))
    hold = "HOLD: manual recovery, all authored order actions disabled until restart (no new entries until restart)"
    require([t for t in texts if t.startswith("HOLD:")] == ([hold] if first else []))
    require([(g.g_mn(l)[1], g.g_mn(l)[3]) for l in lines if g.g_mn(l)] == ([("ON", rid)] if first else []))
    for l in lines[4:-1]:
        # Empty schedule. No activity or correction can hide behind a clean stop.
        require(g.g_ws(l) or g.g_mn(l) or g.c_cn(l) or re.fullmatch(g.EXPO_FLAT, l)
                or l[24:] in (prior, session, live, hold))


def reviewed(folder, cfg, identity):
    import log_grammar as g
    sys.path.insert(0, str(BOT / "impl_recrec"))
    try:
        import verify_record_recovery as recovery
    finally:
        sys.path.pop(0)
    fallback = folder.name == MONDAY_FOLDER
    if fallback:
        prior = folder.with_name("run_20261220_one")
        require(not any((prior / name).exists() for name in ("attempt.json", "pin.json", "switch.json")))
    bound = binding(folder, cfg)
    plan = json.loads(private(folder / "expected_replacement.json"), object_pairs_hook=unique)
    rec = plan["replacement"]
    require(bound["plan"] == digest(plan) and cfg["MAX_MICROS"] == "1"
            and Decimal(cfg["VERIFIED"]) == Decimal("1.88") and Decimal(cfg["DEBIT"]) == Decimal(".94")
            and Decimal(bound["cash"]) == Decimal("50542.70") and plan["inventory"]["expected_orders"] == 12
            and Decimal(rec["modelProfit"]) == Decimal(rec["dayPnl"]) == Decimal("-22.50")
            and bound["manual"] == digest({}))
    rolled(dict(rec, lastEod=DAY, modelDate=DAY, confirmedDate=DAY, dayPnlDate=DAY,
                dayPnl="0", modelProfit=rec["confirmedProfit"]))
    require(all(rec[k] == CAL for k in ("confirmedDate", "modelDate", "dayPnlDate")))
    root = folder / "transition"
    require(root.is_dir() and not root.is_symlink())
    receipts = {}

    def evidence(name):
        path = root / name
        receipts[name] = digest(private(path))
        return path

    def receipt(pattern):
        path = evidence(single(root.glob("1218_" + pattern + ".txt")).name)
        lines = [l for l in path.read_text().splitlines() if l]
        require(not any(l.startswith(("STOP", "FAIL", "[job.sh] still running")) for l in lines))
        return lines

    pre = evidence("sunday_sr.txt")
    tabs = evidence("sunday_tf.txt")
    require(recovery.verify_post_sr(plan, pre, False, tabs, evidence("sunday_rows.txt")).passed)
    old = recovery.parse_sr(pre)
    archive = recovery.parse_sr(single(ARCHIVE.glob("morning_sr_*_final.txt")))
    require(archive["logs"] == old["logs"] and archive["kv"]["log.sha256"] == plan["pre_sr"]["log_sha256"]
            and archive["h2"] == old["h2"] and archive["rec"]["pendingSignal"] == bound["signal"]
            and single(ARCHIVE.glob("*_reconcile_CAL_*.txt")).read_text() == private(folder / "cal_reconcile.txt"))
    logs = old["logs"]
    banners = [l[24:] for l in logs if l[24:].startswith("FastEval50K v")]
    require(len(banners) == 3 and len(set(banners)) == 1 and re.fullmatch(
        "FastEval50K v44, module " + GUID + ", Calculate=OnBarClose", banners[0]) and identity["mvid"] not in banners[0])
    require(sum(bool(g.g_su(l)) for l in logs) == 3 and old["kv"]["id.startup"] == "3/3")
    require(OPEN - timedelta(minutes=90) <= local(old["kv"]["nowUtc"]) < local(old["kv"]["nowUtc2"]) < OPEN)

    setup = receipt("flat_configure")
    props = ast.literal_eval(single(l[10:] for l in setup if l.startswith("readback: ")))
    require(setup[-3:] == ["missing: []", "mismatched: []", "[exit 0]"] and
            all(props[k] == v for k, v in dict(DrillOnly=True, DrillTimes="", MaxMicros="1", Funded=False,
                VerifiedRoundTurn="-1", CashOnlyEntryPerMicro="-1", AccountStartBalance="50565.08").items()))
    require(receipt("flat_press_ok")[-2:] == ["Saved: top row DEMO / FastEval50K / MNQ 03-27, disabled | total grid rows 271", "[exit 0]"])
    last_time = OPEN
    runs = []
    for n in (4, 7, 8, 11, 12, 13):
        path = evidence("post_sr.txt" if n == 13 else single(root.glob(f"1218_sr_a{n}_*.txt")).name)
        sr = recovery.parse_sr(path)
        start, end = sample(sr, n in (7, 8), n in (8, 12, 13))
        require(last_time <= start and end < OPEN + timedelta(minutes=59 if fallback else 40))
        last_time = end
        current = sr["logs"]
        require(current[:len(logs)] == logs)
        rid = sr["h2"]["run"]
        if n in (4, 11):
            runs.append(rid)
            lo = len(logs)
            require(not g.conn_problems(current[lo:]) and
                    any(g.g_ws(l) and g.g_ws(l)[1] == rid for l in current[lo:])
                    and not any(g.g_st(l) or g.g_mn(l) or g.low(l).startswith("hold:") for l in current[lo:]))
        require(rid == runs[-1])
        if n == 7:
            manual = single(g.g_mn(l) for l in current[lo:] if g.g_mn(l))
            request = receipt("a6_manual_on_*")
            require(request[0] == "command exit 0" and len(request) == 2 and request[1].endswith("DEMO.manual"))
            at = re.fullmatch(r"Request creation completed at (\S+) UTC for .+", request[1])[1]
            require(local(at) <= local(manual[2]) <= local(sr["h2"]["lastCompletedAuditUtc"]))
        if n in (8, 12):
            require(local(sr["h2"]["lastCompletedAuditUtc"]) >= audit)
            flat_run(current[lo:], rid, identity["banner"], n == 8)
            require(all(OPEN <= datetime.fromisoformat(l[:23]) <= start for l in current[lo:]))
        if n == 8:
            release = receipt("a10_release_*")
            require(len(release) == 2 and release[0] == "command exit 0")
            # A10 prints the file write time, not the embedded audit time.
            written = re.fullmatch(r"removed: DEMO\.manual while holding the instance lock \| heartbeat still since "
                                   r"(\S+) \| gate kept: True \| lock kept: True", release[1])
            require(written and abs(local(written[1]) - local(sr["h2"]["lastCompletedAuditUtc"])) <= timedelta(seconds=2))
            split = len(current)
        if n == 12:
            frozen = sr
        if n == 13:
            require(current == logs and sr["h2"] == frozen["h2"] and sr["rec"] == frozen["rec"]
                    and sr["kv"]["log.sha256"] == frozen["kv"]["log.sha256"])
        audit = local(sr["h2"]["lastCompletedAuditUtc"])
        logs = current
    require(len(set(runs)) == 2 and sum(bool(g.g_su(l)) for l in logs) == 5 and
            recovery.check_all_runs_stopped(logs, rid) == (True, [], 5))
    for step in ("5", "9", "12b"):
        lines = receipt("a" + step + "_reconcile_*")
        require(lines[:2] == ["command exit 0", "new executions 0, new orders 0"] and
                re.fullmatch(r"checks: [1-9]\d*, failed 0", lines[2]) and
                [l for l in lines if l.startswith("RESULT:")] == ["RESULT: RECONCILED"])
    remove = receipt("a13_remove_*")
    require(remove[0] == "command exit 0" and remove[-2:] == [
        "RESULT: old DEMO FastEval50K row removed; rows 271 -> 270; every other row unchanged and off", "[exit 0]"])
    before, _ = recovery.parse_tf(tabs)
    # Compare material terms to the independent B7 account read as well
    # as to the two fresh reads. Grid ordering and strategy labels can vary.
    b7, _ = recovery.parse_tf(single(ARCHIVE.glob("morning_tf_*.txt")))
    require(b7 and b7["cash"] == before["cash"] and not b7["pos"] and not b7["nonterm"])

    def terms(view, key):
        return sorted([{k:v for k,v in row.items() if k not in ("Strategy", "Account display name")}
                       for row in view[key]], key=lambda r: r["ID"])

    for stage in (("post", "monday") if fallback else ("post",)):
        if stage == "monday":
            fresh = recovery.parse_sr(evidence("monday_sr.txt"))
            start, end = sample(fresh, False, True)
            require(datetime(2026, 12, 21, 15) <= start and end < OPEN + timedelta(days=1))
            require(fresh["logs"] == logs and fresh["rec"] == sr["rec"] and fresh["h2"] == sr["h2"]
                    and fresh["kv"]["log.sha256"] == sr["kv"]["log.sha256"])
        rows = [l for l in evidence(stage + "_rows.txt").read_text().splitlines() if l]
        scan = re.fullmatch(r"Before check \| rows read 270 of 270 \| DEMO rows observed \[\((\d+), False\)\] "
                            r"\| enabled \[\] \| unreadable \[\] \| scan complete", rows[0])
        require(scan and rows[1:] == ["DEMO FastEval50K rows: 0 | rows 270",
                f"DEMO inventory: [({scan[1]}, 'VORB Open', 'MNQ MAR27', False)]", "enabled accounts: []", "[exit 0]"])
        after, _ = recovery.parse_tf(evidence(stage + "_tf.txt"))
        require(after and after["cash"] == before["cash"] and not after["pos"] and not after["nonterm"])
        for key in ("orders", "execs"):
            require(terms(after, key) == terms(before, key) == terms(b7, key))
    bound.update(day=FALLBACK if fallback else DAY, install=identity, r1=runs[0], r2=runs[1], split=split, stopped=len(logs),
                 r3hash=plan["pre_sr"]["log_sha256"], stoppedHash=sr["kv"]["log.sha256"],
                 prefix=digest(logs), ready=end.isoformat(), receipts=digest(receipts))
    return bound


def first_signal(folder, day, identity):
    # The installed 59-minute series is session-aligned. A human must
    # independently check the actual template and bar close before dispatch.
    when = datetime.fromisoformat(day) - timedelta(hours=7) + timedelta(minutes=59)
    require(private(folder / "first_signal.txt").splitlines() ==
            [identity["mvid"], HOURS, when.isoformat()])
    return when


if __name__ == "__main__":
    # Private, offline check of the evidence packet before creating a row.
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    try:
        folder = Path(sys.argv[1])
        cfg = dict(MAX_MICROS="1", START_BALANCE="50565.08", VERIFIED="1.88", DEBIT=".94", COST="2")
        identity = installed()
        result = reviewed(folder, cfg, identity)
        first_signal(folder, result["day"], identity)
        print("POST FLAT VERIFIED", digest(result))
    except Exception:
        sys.exit("STOP. Incomplete or inconsistent v45 transition.")
