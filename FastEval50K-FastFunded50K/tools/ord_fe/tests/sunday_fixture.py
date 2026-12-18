"""Preserved B7 rows and v1 swap plan for the one-micro synthetic history."""
import json

DAY = "2026-12-21"
START = "2026-12-20T17:38:00"


def stage(folder, fixture):
    run = "c" * 32
    fixture.log = [s.replace("v43,", "v44,") for s in fixture.log]
    plan = dict(schema="fasteval_record_recovery_plan_v1", day="2026-12-18", run=run,
                pending_signal="FPL1_" + run, pre_sr=dict(heartbeat=dict(run=run), log_count=5),
                arithmetic=dict(final_cash="50574.08", verified_rt="1", cash_only="0.45",
                                db_fees="0", b8_cost_per_micro="2", entry_price="25000", exit_price="25005"),
                inventory=dict(expected_orders=13, expected_execs=7, order_ids=sorted(r[0] for r in fixture.orders),
                               exec_ids=sorted(r[9] for r in fixture.fills)),
                replacement=dict(start="50565.08", confirmedProfit="9", floor="-2000", status="", lastEod="2026-12-18"),
                rollover_preview=dict(from_day="2026-12-18", to_day=DAY, floor="-1991", confirmedProfit="9",
                                      modelProfit="9", dayPnl="0", room="2000", status="", liveStatus="trading"))
    rows = ["new executions 2, new orders 4"]
    rows += [f"   exec {list(map(str,r[1:]))} | time {r[0]}" for r in fixture.fills[5:]]
    rows += [f"   order {list(map(str,r))}" for r in fixture.orders[9:]]
    rows += ["checks: 172, failed 0", "RESULT: RECONCILED", "[exit 0]"]
    for name, body in (("manual_ids.json", "{}"), ("expected_replacement.json", json.dumps(plan)),
                       ("cal_reconcile.txt", "\n".join(rows))):
        path = folder / name
        path.write_text(body + "\n")
        path.chmod(0o600)
    fixture.save(START)


# stage() above still produces the original v44 archive for readiness replay.
from datetime import datetime, timedelta
import hashlib
from pathlib import Path
import runpy
from types import SimpleNamespace

fx = SimpleNamespace(**runpy.run_path(str(Path(__file__).with_name("fixture.py"))))

CAL = "2026-12-18"
R1, R2, R3 = "1"*32, "2"*32, "c"*32
BANNER = f"FastEval50K v45, module {fx.MVID}, Calculate=OnBarClose"
OLD = BANNER.replace("v45", "v44").replace(fx.MVID, "b" + fx.MVID[1:])
RECORD = dict(format="9", mode="evaluation", FundedVersion="10", start="50565.08", floor="-2000",
              lastEod=DAY, modelDate=DAY, confirmedDate=DAY, dayPnlDate=DAY, status="", recoveryRequired="0",
              pendingDate="", pendingSignal="", confirmedProfit="-22.380000000004", modelProfit="-22.38", dayPnl="0")


def put(path, text):
    path.write_text(text if isinstance(text, str) else json.dumps(text))
    path.chmod(0o600)


def receipt(path, logs, rid, clock, rec=RECORD, manual=False, frozen=None):
    now = datetime.fromisoformat("2026-12-20T"+clock)
    ends = now + timedelta(seconds=7)
    kv = {"nowUtc": fx.iso(now), "nowUtc2": fx.iso(ends), "records": 1, "recmeta.accountLines": 1,
          "recmeta.lines": 17, "recmeta.accountMatchesStem": True, "log.count": len(logs), "log.sent": len(logs),
          "log.terminated": True, "log.since": "", "log.sha256": hashlib.sha256(("\r\n".join(logs)+"\r\n").encode()).hexdigest()}
    for ext in ("txt.heartbeat", "log", "manual.gate", "lock", "manual"):
        active = ext != "manual" or manual
        kv["files."+ext], kv["stem."+ext] = int(active), active
    for key, prefix in (("startup", "startup "), ("manualOn", "MANUAL ON "), ("drill", "Simulation drills ")):
        n = sum(l[24:].startswith(prefix) for l in logs)
        kv["id."+key] = f"{n}/{n}"
    kv.update({"rec."+k:v for k,v in rec.items()})
    for i,t in enumerate((now, ends), 1):
        stamp = frozen or fx.iso(t)
        hb = dict(dispatchUtc=stamp, lastCompletedAuditUtc=stamp, run=rid, completed="True", validated="True",
                  held=str(manual or rid == R3), manualHold=str(manual), stateOk="True", recoveryRequired=str(rid == R3))
        kv.update({f"hb{i}."+k:v for k,v in hb.items()})
    put(path, "".join(f"{k}={v}\n" for k,v in kv.items()) +
        "".join("log: "+l.replace(fx.NAME, "DEMO")+"\n" for l in logs))
    return kv, hb


def transition(root, f):
    directory = root / "transition"
    directory.mkdir()
    install, archive = f.root/"install_fe", f.root/"cal_fe/run_20261217"
    install.mkdir()
    archive.mkdir(parents=True)
    source = "Calculate = Calculate.OnBarClose; AddDataSeries(BarsPeriodType.Minute, 59); FeeBurstMilliseconds = 5;"
    sha = hashlib.sha256(source.encode()).hexdigest()
    put(install/"FastEval50K_v45_1218.cs", source)
    put(install/"target.env", f"NEW={sha}\nBUILD=v45\nTAG=1218\nCHECK='FastEval50K v45, module '\n")
    put(install/"pins.env", "V45="+sha)
    put(install/"10_loaded_mvid.txt", fx.MVID)
    put(install/"10_seed_attempt.txt", "fasteval_eval_base_1218_202612181610")
    for name in ("seed", "eval_base", "eval_extreme"):
        put(install/("10_"+name+"_output_verified.txt"), BANNER)
    put(root/"first_signal.txt", fx.MVID+"\nCME US Index Futures ETH / CME US Index Futures ETH\n2026-12-20T17:59:00\n")
    put(root/"manual_ids.json", "{}")
    f.orders, f.fills = f.orders[:9], f.fills[:5]
    t = datetime.fromisoformat("2026-12-17T18:30")
    signal = "FPL1_"+R3
    f.order("789100", signal, 0, 1, 1, 1, t, avg=27465.25)
    f.order("789101", "Stop loss", 2, 4, 1, 1, t, "789100_1", stop=27455.25, avg=27455)
    f.order("789102", "Profit target", 2, 0, 1, 0, t, "789100_1", limit=27485.25)
    f.fill("789100", 1, 1, 27465.25, signal, 0, t, True)
    f.fill("789101", 1, 1, 27455, "Stop loss", 1, t, False)
    detail = ["new executions 2, new orders 3"]
    detail += [f"   exec {list(map(str,r[1:]))} | time {r[0]}" for r in f.fills[5:]]
    detail += [f"   order {list(map(str,r))}" for r in f.orders[9:]]
    detail += ["checks: 206, failed 0", "RESULT: RECONCILED", "[exit 0]"]
    for path in (root/"cal_reconcile.txt", archive/"1217_reconcile_CAL_201953.txt"):
        put(path, "\n".join(detail)+"\n")
    f.cash, f.floor, f.log = 50542.70, -2000, []

    def start(at, rid, banner, day, rollover=False):
        f.note(at, "session close enabled=True, seconds=30, tick=0.25, point value=2, fees per micro=" +
               ("1.88" if rid == fx.RID else "unknown, first fill requires reconciliation"))
        f.note(at, "trading hours CME US Index Futures ETH / CME US Index Futures ETH, cash sessions 120, ranges 214, MaxMicros 1, quantity Strategy, brackets PerEntryExecution")
        f.note(at, banner)
        f.note(at, f"startup {fx.NAME} MNQ MAR27, run={rid}, stateOk=True, orders and prices connected=True, flat=True, recovery required=False ")
        if rollover:
            f.note(at, "prior confirmed close 2026-12-18 profit -22.38")
        f.session(at, day)
        f.note(at, "live on MNQ MAR27, start 50565.08, yardstick 555.63, active contract True, mode evaluation, status trading")
        f.note(at, f"watchdog started, heartbeat C:\\x\\{fx.NAME}.txt.heartbeat, run={rid}")

    def stop(at, rid):
        flag = "True "+signal if rid == R3 else "False "
        f.note(at, f"watchdog stopped, recovery required={flag}, stateOk=True, validated=True, run={rid}")

    for rid in ("d"*32, "e"*32, R3):
        start(t, rid, OLD, CAL)
        stop(t, rid)
    replacement = dict(RECORD, confirmedProfit="-22.38", modelProfit="-22.50", dayPnl="-22.50",
                       confirmedDate=CAL, dayPnlDate=CAL, modelDate=CAL, lastEod=CAL)
    frozen = fx.iso(t)
    receipt(archive/"morning_sr_201827_final.txt", f.log, R3, "15:30", dict(replacement, pendingSignal=signal), frozen=frozen)
    kv, hb = receipt(directory/"sunday_sr.txt", f.log, R3, "15:35", replacement, frozen=frozen)
    put(root/"expected_replacement.json", dict(schema="fasteval_record_recovery_plan_v1", day=CAL, run=R3,
        pending_signal=signal, pre_sr=dict(heartbeat=hb, log_count=len(f.log), log_sha256=kv["log.sha256"],
            nowUtc2="2026-12-18T02:20:00.0000000Z", hb_dispatch_utc=frozen, hb_audit_utc=frozen),
        arithmetic=dict(final_cash="50542.70", verified_rt="1.88", cash_only="0.94", db_fees="0", b8_cost_per_micro="2"),
        inventory=dict(expected_orders=12, expected_execs=7, order_ids=sorted(r[0] for r in f.orders),
                       exec_ids=sorted(r[9] for r in f.fills)), replacement=replacement,
        rollover_preview=dict(from_day=CAL, to_day=DAY, floor="-2000", confirmedProfit="-22.38",
                              modelProfit="-22.38", dayPnl="0", room="1977.62", status="", liveStatus="trading")))
    props = dict(DrillOnly=True, DrillTimes="", MaxMicros="1", AccountStartBalance="50565.08",
                 VerifiedRoundTurn="-1", CashOnlyEntryPerMicro="-1", Funded=False)
    put(directory/"1218_flat_configure.txt", f"readback: {props}\nmissing: []\nmismatched: []\n[exit 0]")
    put(directory/"1218_flat_press_ok.txt", "Saved: top row DEMO / FastEval50K / MNQ 03-27, disabled | total grid rows 271\n[exit 0]")

    def at(hm):
        return datetime.fromisoformat("2026-12-20T"+hm)

    start(at("17:03"), R1, BANNER, DAY, True)
    receipt(directory/"1218_sr_a4_170400.txt", f.log, R1, "17:04")
    f.note(at("17:06"), "HOLD: manual recovery, all authored order actions disabled until restart (no new entries until restart)")
    f.note(at("17:06"), f"MANUAL ON UTC {fx.iso(at('17:06'))} C:\\x\\{fx.NAME}.manual, run={R1}, HOLD, no authored orders until reconciliation and restart")
    put(directory/"1218_a6_manual_on_170550.txt", "command exit 0\nRequest creation completed at "+fx.iso(at("17:05:50"))+" UTC for DEMO.manual")
    receipt(directory/"1218_sr_a7_170610.txt", f.log, R1, "17:06:10", manual=True)
    stop(at("17:08"), R1)
    frozen = fx.iso(at("17:07:58"))
    receipt(directory/"1218_sr_a8_170900.txt", f.log, R1, "17:09", manual=True, frozen=frozen)
    put(directory/"1218_a10_release_171000.txt", "command exit 0\nremoved: DEMO.manual while holding the instance lock | heartbeat still since "+frozen+" | gate kept: True | lock kept: True")
    start(at("17:13"), R2, BANNER, DAY)
    receipt(directory/"1218_sr_a11_171400.txt", f.log, R2, "17:14")
    stop(at("17:16"), R2)
    frozen = fx.iso(at("17:15:59"))
    receipt(directory/"1218_sr_a12_171800.txt", f.log, R2, "17:18", frozen=frozen)
    receipt(directory/"post_sr.txt", f.log, R2, "17:25", frozen=frozen)
    for step in ("5", "9", "12b"):
        put(directory/f"1218_a{step}_reconcile_170000.txt", "command exit 0\nnew executions 0, new orders 0\nchecks: 145, failed 0\nRESULT: RECONCILED")
    put(directory/"1218_a13_remove_172000.txt", "command exit 0\nRESULT: old DEMO FastEval50K row removed; rows 271 -> 270; every other row unchanged and off\n[exit 0]")
    start(at("17:38"), fx.RID, BANNER, DAY)
    f.save(START)
    tabs = ""
    for name,rows in json.loads((f.root/"view.json").read_text())["rows"].items():
        tabs += f"{name}: grid rows {len(rows)}, other accounts 0, DEMO rows {len(rows)}\n"
        tabs += "".join("    "+str(r).replace(fx.NAME,"DEMO")+"\n" for r in rows)
    for step in ("sunday", "post"):
        put(directory/(step+"_tf.txt"), tabs+"SUMMARY: DEMO orders 12, non-terminal 0 | DEMO positions 0 | DEMO executions 7 | cash 50542.70\nRESULT: COMPLETE\n[exit 0]\n")
        put(directory/(step+"_rows.txt"), "Before check | rows read 270 of 270 | DEMO rows observed [(1, False)] | enabled [] | unreadable [] | scan complete\nDEMO FastEval50K rows: 0 | rows 270\nDEMO inventory: [(1, 'VORB Open', 'MNQ MAR27', False)]\nenabled accounts: []\n[exit 0]\n")
    put(archive/"morning_tf_201827.txt", (directory/"sunday_tf.txt").read_text())
