"""Synthetic masked receipts for the tests. All paths are under the caller's scratch directory."""
from datetime import datetime, timedelta
import hashlib
import json
import runpy
from types import SimpleNamespace

from kits import BASE, ORD, banner, evaluator, slots

# This module defines the ordinary kit's synthetic history builder. No controller or desktop code.
fx = SimpleNamespace(**runpy.run_path(str(ORD / "tests/fixture.py")))
ID = ("v43", fx.MVID)
SIGNAL = "FPL1_" + "c" * 32
RID = "b" * 32
DAY = fx.FIRST
STAMP = "2026-12-17 18:00:00.000 "
OK = "RESULT: RECONCILED\n"
CONFIG = dict(START_BALANCE="50565.08", MAX_MICROS="1", VERIFIED="1", DEBIT="0.45", COST="2")
CAL = {DAY: "16:00"}


def put(path, value):
    path.write_text(value if isinstance(value, str) else json.dumps(value), encoding="utf-8")


def setup_install(root, source, csv, identity=None, tag="1216"):
    identity = identity or ID
    build, mvid = identity
    sha = hashlib.sha256(source).hexdigest()
    dg = hashlib.sha256(csv).hexdigest()
    put(root / "target.env", f"BUILD={build}\nTAG={tag}\nNEW={sha}\nCHECK='FastEval50K {build}, module '\n")
    put(root / "pins.env", f"{build.upper()}={sha}\n")
    (root / f"FastEval50K_{build}_{tag}.cs").write_bytes(source)
    put(root / "05_mvid.txt", "dll module version id: 12345678-abcd-1234-1234-123456789013")
    put(root / "05_dll.txt", "d" * 64 + " 2026-12-16")
    put(root / "05_compile.txt", "compiled: Custom.dll rewritten after 12 s\n[exit 0]\n")
    put(root / "09_snapshot_check.txt", f"snapshot FastEval50K.cs {sha[:16]} | DLL dddddddddddddddd\nSNAPSHOT OK\n")
    put(root / "10_seed_attempt.txt", f"fasteval_eval_base_{tag}_2026{tag}1609")
    put(root / "10_loaded_mvid.txt", mvid)
    put(root / "10_seed_output_verified.txt", banner(*identity))
    for mode in ("base", "extreme"):
        p = "10_eval_" + mode
        put(root / (p + "_output_verified.txt"), banner(*identity))
        put(root / (p + "_meta.json"), dict(strategy_display="FastEval50K", run_id=f"fasteval_eval_{mode}_{tag}_2026{tag}1609"))
        put(root / (p + "_meta_check.txt"), f"PASS exactly one build line in the run's output: FastEval50K {build}, module "
            + mvid[:8] + ", Calculate=OnBarClose\nMETA: OK\n")
        put(root / (p + "_ntlog_count.txt"), "relevant error lines: 0\nlog acquired: True\n")
        put(root / f"10_compare_{mode}.txt", "new: 3853 rows (x) | reference: 3853 rows (y)\nheaders equal: True \n"
            "differing rows: 0, differing fields: 0\nsha256 new " + dg[:16] + " | ref 4171f99f261183e5 | identical bytes: True\nRESULT: IDENTICAL\n")
        (root / (p + ".csv")).write_bytes(csv)


def start(rid=RID, timestamp=STAMP, scheduled=False, identity=None):
    identity = identity or ID
    return [timestamp + s for s in
            (["Simulation drills enabled on DEMO at 18:30 Chicago, DrillOnly=True"] if scheduled else []) + [
                "session close enabled=True, seconds=30, tick=0.25, point value=2, fees per micro=unknown, first fill requires reconciliation",
                "trading hours ETH, cash sessions 120, ranges 125, MaxMicros 1, quantity Strategy, brackets PerEntryExecution",
                banner(*identity),
                f"startup DEMO MNQ 03-27, run={rid}, stateOk=True, orders and prices connected=True, flat=True, recovery required=False ",
                "live on MNQ 03-27, start 50565.08, yardstick 250.00, active contract True, mode evaluation, status trading",
                f"watchdog started, heartbeat C:\\x\\DEMO.txt.heartbeat, run={rid}"]]


def stop(rid, t, signal=""):
    return t + f"watchdog stopped, recovery required={bool(signal)} {signal}, stateOk=True, validated=True, run={rid}"


def sr(path, logs, rid, when, frozen=False, manual=False, marker="", held=False,
       override=None, frozen_at=None, switch=None):
    t = datetime.fromisoformat(when)
    a, b = t, t if frozen else t + timedelta(seconds=7)
    day = slots.trading_day(t)
    record = dict(format="9", mode="evaluation", FundedVersion=10, start=50565.08, floor=-2000,
                  lastEod=day, confirmedProfit=0, confirmedDate=day, modelProfit=0, modelDate=day,
                  dayPnl=0, dayPnlDate=day, pendingSignal=marker, pendingDate=day if marker else "",
                  recoveryRequired=int(bool(marker)), status="RECOVERY" if marker else "")
    if override:
        record.update(override)
    if frozen_at:
        a = b = frozen_at
    kv = {"rec." + k: v for k, v in record.items()}
    kv.update({"nowUtc": fx.iso(t), "nowUtc2": fx.iso(t + timedelta(seconds=7)), "records": 1,
               "recmeta.accountLines": 1, "recmeta.accountMatchesStem": True, "recmeta.lines": 17,
               "log.sent": len(logs), "log.count": len(logs), "log.since": "", "log.terminated": True,
               "log.sha256": hashlib.sha256(("\n".join(logs) + "\n").encode()).hexdigest()})
    for n in ("log", "lock", "manual", "manual.gate", "txt.heartbeat"):
        kv["stem." + n] = n != "manual" or (manual if switch is None else switch)
        kv["files." + n] = int(kv["stem." + n])
    for k, prefix in (("startup", "startup "), ("drill", "Simulation drills "), ("manualOn", "MANUAL ON ")):
        count = sum(s[24:].startswith(prefix) for s in logs)
        kv["id." + k] = f"{count}/{count}"
    for n, at in enumerate((a, b), 1):
        hb = dict(dispatchUtc=fx.iso(at), lastCompletedAuditUtc=fx.iso(at), run=rid, completed=True,
                  stateOk=True, validated=True, manualHold=manual, held=held, recoveryRequired=bool(marker))
        kv.update({f"hb{n}.{k}": v for k, v in hb.items()})
    put(path, "".join(f"{k}={v}\n" for k, v in kv.items()) + "".join("log: " + s + "\n" for s in logs))


def flat(root):
    rid = "1" * 32
    logs = start(rid)
    def write(n, minute, **kw):
        sr(root / f"1216_sr_a{n}_181000.txt", logs, rid, f"2026-12-17T18:{minute}:00", **kw)
    write(4, "01")
    utc = "2026-12-18T00:02:00.0000000Z"
    put(root / "1216_a6_manual_on_180200.txt", "Request creation completed at " + utc + " UTC for switch")
    logs.extend(["2026-12-17 18:02:00.000 MANUAL ON UTC " + utc + " C:\\x\\DEMO.manual, run=" + rid +
                 ", HOLD, no authored orders until reconciliation and restart",
                 "2026-12-17 18:02:00.000 HOLD: manual recovery, all authored order actions disabled until restart (no new entries until restart)"])
    write(7, "03", manual=True, held=True)
    logs.append(stop(rid, "2026-12-17 18:04:00.000 "))
    write(8, "04", frozen=True, manual=True, held=True)
    put(root / "1216_a10_release_180500.txt", "removed: DEMO.manual while holding the instance lock | gate kept: True | lock kept: True")
    rid = "2" * 32
    logs.extend(start(rid, "2026-12-17 18:06:00.000 "))
    write(11, "07")
    logs.append(stop(rid, "2026-12-17 18:08:00.000 "))
    write(12, "08", frozen=True)
    for step in ("5", "9", "12b"):
        put(root / f"1216_a{step}_reconcile_181000.txt", "new executions 0, new orders 0\n" + OK)
    put(root / "1216_a13_remove_181100.txt", "RESULT: old DEMO FastEval50K row removed; rows 271 -> 270; every other row unchanged and off\n[exit 0]\n")
    return logs, rid


def snapshot(f):
    order_terms = {r[0]: r[1:] for r in f.orders}
    exec_terms = {r[9]: r[:9] + r[10:] for r in f.fills}
    return dict(cash=f.cash, start=50565.08, lastEod=DAY, confirmedProfit=9, modelProfit=9,
                floor=-1991, dayPnl=0, order_terms=order_terms, exec_terms=exec_terms,
                order_ids=sorted(order_terms), exec_ids=sorted(exec_terms), manual_ids={})


def ordinary_day(root, f, slot="midday", multi=False, extra=False):
    api = evaluator(CONFIG, DAY, CAL)
    cfg = dict(CONFIG, MAX_MICROS=f.size, DEBIT=f.debit)
    pin = dict(day=DAY, run=api.digest(fx.RID), prefix="a"*64, history="b"*64, floor=f.floor, cash=f.cash)
    for name, v in (("calendar", CAL), ("pin", pin), ("disabled", cfg), ("settings", cfg),
                    ("attempt", dict(config=cfg, mvid=fx.MVID, day=DAY, start=fx.START))):
        put(root / (name + ".json"), v)
    counts = {s: dict(entries=0, micros=0, pairs=0, exits=0) for s in slots.SLOTS}
    def write(folder, key, mode, when):
        stamps = [(when + timedelta(seconds=j)).isoformat() + "-06:00" for j in (0, 7)]
        ev = dict(day=DAY, mode=mode, slot=key, flags=[dict(completed=True, held=False, manualHold=False,
                  stateOk=True, validated=True, recoveryRequired=False)] * 2, sampleTimes=stamps, auditTimes=stamps,
                  positions=0, working=0, holds=0, faults=0, complete=True, running=True, paired=True, issues=[],
                  slots=counts, comparisons=100, differences=0, lines=len(f.log), logDigest=api.digest(f.log),
                  orders=len(f.orders), executions=len(f.fills), pin=pin, reconciled=mode=="ORD",
                  dailyMicros=sum(s["micros"] for s in counts.values()), dailyExecutions=len(f.fills)-7)
        put(folder / "evidence.json", ev)
    write(root, "start", "START", datetime.fromisoformat(fx.START))
    sr(root / "startup.state", [s.replace(fx.NAME, "DEMO") for s in f.log], fx.RID, fx.START)
    for day, key, t, mode in slots.due(CAL):
        folder = root / (day + "_" + key)
        folder.mkdir()
        put(folder / "due.json", dict(day=day, mode=mode, slot=key, due=t.isoformat(), observed=t.isoformat()))
        put(folder / "summary.txt", f"ORD OK {key}\n")
        put(folder / "sent", (t + timedelta(seconds=30)).isoformat() + "\n")
        if key == slot:
            f.trade(slot, multi=multi)
            counts[key] = dict(entries=1, micros=5 if multi else 1, pairs=2 if multi else 1, exits=2 if multi else 1)
            if extra:
                enhance(f, multi)
        write(folder, key, mode, t)
    logs = [s.replace(fx.NAME, "DEMO") for s in f.log] + [stop(fx.RID, "2026-12-18 15:00:00.000 ")]
    return logs, snapshot(f)


def enhance(f, multi):
    # Add working callbacks and the decision preceding the managed return.
    idx = next(i for i, s in enumerate(f.log) if "submitting midday" in s)
    sig = f.log[idx][24:].split()[3]
    i = next(i for i, s in enumerate(f.log) if "USD CashValue" in s)
    for oid, name, _, _, q, _, _, oco, limit, loss, *_ in f.orders[14:-1]:
        f.log.insert(i, f.log[i][:24] + f"order {oid} {name} ({sig}) Sell Working qty {q} filled 0 stop {loss} limit {limit} error NoError  OCO {oco} at 2026-12-18T11:35:00")
    i = next(i for i, s in enumerate(f.log) if " returned order " in s)
    reason = "scheduled CT deadline 2026-12-18T14:30:00"
    qty = 3 if multi else 1
    ts = "2026-12-18 14:30:00.000 "
    f.log[i:] = [ts + "exit wanted: " + reason, ts + f"exit ({reason}) checking FPX1_{sig} qty {qty} signed {qty}"] + [
        ts + s[24:].replace("T11:39:00", "T14:30:00") for s in f.log[i:]]
    f.orders[-1][10] = f.fills[-1][0] = fx.ticks(datetime.fromisoformat(DAY + "T14:30:00"))
    if multi:
        f.log[idx] = f.log[idx].replace("qty 5", "qty 6")
        f.orders[13][4], f.orders[13][6] = 6, 1
        f.log.insert(idx+2, f.log[idx][:24] + "cancellation requested for remaining " + sig)


def b8(root, rt="1", debit="0.45", cost="2.00"):
    path = root / "R149_cal_evidence.md"
    put(path, f"RESULT: FEE MODEL VERIFIED: VerifiedRoundTurn={rt} CashOnlyEntryPerMicro={debit} CostPerMicro={cost}\n")
    return path
