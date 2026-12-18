"""Disposable mixed-build evidence. No private files or deployed scripts are used."""
from contextlib import contextmanager
from datetime import datetime, timedelta
import hashlib
import shutil
from unittest.mock import patch

from kits import PINS, baseline, data, read, slots, state, sunday
from samples import ID, RID, SIGNAL, CONFIG, b8, fx, put, setup_install, snapshot, sr, start, stop
from cases import fixture, tabs
from drill_samples import CURRENT as NEW, account, drill_run, rows

OLD = "v44", ID[1]
R3 = "c" * 32
CSV = b"synthetic 3853 rows\n"
RECON = "new executions 0, new orders 0\nview: DEMO orders 12, executions 7, cash 50542.70\nchecks: 137, failed 0\nRESULT: RECONCILED\n[exit 0]\n"
ROLLED = dict(confirmedProfit="-22.380000000004657", modelProfit="-22.380000000004657", dayPnl=0, floor=-2000)
SESSION = ("session 2026-12-21, confirmed cash 50542.70, model -22.38, floor -2000.00, "
           "room 1977.62, daily 0.00, status trading")


def digest(source):
    return hashlib.sha256(source).hexdigest()


@contextmanager
def synthetic_install(root):
    """The drill gate and --install must read the same disposable Friday receipts."""
    with patch.object(baseline, "INSTALL", root / "current"), \
         patch.dict(PINS, v44=digest(b"old"), v45=digest(b"current")), \
         patch("receipts.CSV_HASH", digest(CSV)):
        yield


def calibration(root, f):
    f.orders, f.fills, f.cash = f.orders[:9], f.fills[:5], 50542.70
    for row in f.orders:
        row[-1] = round(row[-1], 6)
    t = datetime(2026, 12, 17, 18, 30)
    close = t + timedelta(seconds=13)
    f.order("789100", SIGNAL, 0, 1, 1, 1, t, avg=27465.25)
    f.order("789101", "Stop loss", 2, 4, 1, 1, close, "789100_1", stop=27455.25, avg=27455)
    f.order("789102", "Profit target", 2, 0, 1, 0, close, "789100_1", limit=27485.25)
    f.fill("789100", 1, 1, 27465.25, SIGNAL, 0, t, True)
    f.fill("789101", 1, 1, 27455, "Stop loss", 1, close, False)
    cal, flat = root / "cal", root / "old-flat"
    fixture(cal, f, r149=True)
    for file in list(cal.iterdir()):
        put(file, read(file).replace("v43", "v44").replace(RID, R3))
        if "log.sha256=" in read(file):
            kv, logs = state(file)
            put(file, read(file).replace(kv["log.sha256"], digest(("\n".join(logs)+"\n").encode())))
        if file.name.startswith("1216_"):
            file.rename(flat / file.name.replace("1216_", "1217_"))
    return state(cal / "morning_sr_184100_final.txt")


def swap(root, f, kv, logs):
    folder, current = root / "swap", root / "current"
    hb = {k[4:]: v for k, v in kv.items() if k.startswith("hb2.")}
    marked = {k[4:]: v for k, v in kv.items() if k.startswith("rec.")}
    clean = dict(marked, confirmedProfit="-22.38", modelProfit="-22.5", dayPnl="-22.5",
                 status="", recoveryRequired="0", pendingSignal="", pendingDate="")
    plan = dict(schema="fasteval_record_recovery_plan_v1", day=sunday.CAL, run=R3, pending_signal=SIGNAL,
                pre_sr=dict(heartbeat=hb, log_count=len(logs), log_sha256=kv["log.sha256"], manual_present=False,
                            hb_dispatch_utc=hb["dispatchUtc"], hb_audit_utc=hb["lastCompletedAuditUtc"],
                            nowUtc=kv["nowUtc"], nowUtc2=kv["nowUtc2"]),
                inventory=dict(expected_orders=12, expected_execs=7, order_ids=sorted(x[0] for x in f.orders),
                               exec_ids=sorted(x[9] for x in f.fills)),
                arithmetic=dict(start_cash="50565.08", entry_price="27465.25", exit_price="27455", gross="-20.5",
                                db_fees="0", final_cash="50542.7", charges="1.88", cal_cost_per_micro="2",
                                verified_rt="1.88", cash_only="0.94", b8_cost_per_micro="2"),
                replacement=clean, rollover_preview=dict(from_day=sunday.CAL, to_day=sunday.DAY, floor="-2000",
                    confirmedProfit="-22.38", modelProfit="-22.38", dayPnl="0", room="1977.62",
                    status="", liveStatus="trading"))
    put(folder / "expected_replacement.json", plan)
    put(current / "12_state_check.txt", "DEMO files now: 5\n[exit 0]\n")
    put(current / "12_account_check.txt", RECON)
    for path, when, rec in ((current / "12_retained_sr.txt", "16:30", marked),
                            (folder / "pre_sr.txt", "17:15", marked), (folder / "post_sr.txt", "17:20", clean)):
        sr(path, logs, R3, "2026-12-18T"+when, marker=SIGNAL, held=True, override=rec,
           frozen_at=datetime(2026,12,17,18,41))
    for stage, letter in (("pre", "a"), ("post", "b")):
        path = folder / (stage + "_sr.txt")
        put(path, "record.sha256=" + letter.upper()*64 + "\n" + read(path))
        tabs(folder / (stage + "_tf.txt"), snapshot(f))
    put(folder / "post_rows.txt", "DEMO FastEval50K rows: 0 | rows 270\n"
        "DEMO inventory: [(1, 'VORB Open', 'MNQ MAR27', False)]\nenabled accounts: []\n" +
        "a"*64 + "\n" + "b"*64 + "\n[exit 0]\n")
    shutil.copyfile(folder / "post_rows.txt", folder / "m4_rows.txt")


def flats(folder, history):
    logs = list(history)
    def at(minute):
        return datetime(2026, 12, 20, 17, minute)
    def stamp(minute):
        return str(at(minute)) + ".000 "
    def save(stage, minute, **kw):
        sr(folder / f"1218_sr_a{stage}_170000.txt", logs, rid, at(minute).isoformat(), override=ROLLED, **kw)
    def begin(minute):
        pre = start(rid, stamp(minute), identity=NEW)
        pre.insert(4, stamp(minute) + SESSION)
        logs.extend(pre)
    rid = "3"*32
    begin(3)
    save(4, 4)
    request = fx.iso(at(5))
    put(folder / "1218_a6_manual_on_170500.txt", f"command exit 0\nRequest creation completed at {request} UTC for switch")
    logs.extend([stamp(5) + "MANUAL ON UTC " + request + " C:\\x\\DEMO.manual, run=" + rid +
                 ", HOLD, no authored orders until reconciliation and restart",
                 stamp(5) + "HOLD: manual recovery, all authored order actions disabled until restart (no new entries until restart)"])
    save(7, 6, held=True, manual=True)
    logs.append(stop(rid, stamp(8)))
    save(8, 8, frozen=True, held=True, manual=True)
    put(folder / "1218_a10_release_171100.txt", "command exit 0\nremoved: DEMO.manual while holding the instance lock | "
        f"heartbeat still since {fx.iso(at(8))} | gate kept: True | lock kept: True\n")
    rid = "4"*32
    begin(14)
    save(11, 15)
    logs.append(stop(rid, stamp(18)))
    save(12, 18, frozen=True)
    for step in ("5", "9", "12b"):
        raw = f"1220_reconcile_RECOVERED_FLAT_172000_{len(step)}{ord(step[-1])}.txt"
        put(folder / raw, RECON)
        put(folder / f"1218_a{step}_reconcile_172000.txt", "command exit 0\nnew executions 0, new orders 0\n"
            "checks: 137, failed 0\nRESULT: RECONCILED\nevidence: /elsewhere/" + raw + "\n")
    put(folder / "1218_a13_remove_172100.txt",
        "RESULT: old DEMO FastEval50K row removed; rows 271 -> 270; every other row unchanged and off\n[exit 0]\n")
    return logs


def ordinary_run(root, f, history, later=False, *, with_trade=True):
    folder = root / ("multi" if later else "one")
    day = "2026-12-23" if later else sunday.DAY
    rid = "9"*32 if later else fx.RID
    size = "40" if later else "1"
    origin = datetime.fromisoformat("2026-12-22T17:02" if later else "2026-12-20T17:40")
    cfg = dict(CONFIG, DEBIT="0.94", VERIFIED="1.88", MAX_MICROS=size)
    if not later:
        for source, target in ((root / "swap/expected_replacement.json", "expected_replacement.json"),
                               (next((root / "cal").glob("*_reconcile_CAL_*.txt")), "cal_reconcile.txt")):
            shutil.copyfile(source, folder / target)
            (folder / target).chmod(0o600)
    put(folder / "manual_ids.json", {})
    (folder / "manual_ids.json").chmod(0o600)
    if not later:
        put(folder / "sunday.json", sunday.binding(folder, cfg))
    f.log, f.floor, f.seq, f.debit = list(history), -2000, 0, "0.94"
    head = start(rid, str(origin) + ".000 ", identity=NEW)
    head[0] = head[0].split("fees per micro=")[0] + "fees per micro=1.88"
    head[1] = head[1].replace("MaxMicros 1", "MaxMicros "+size)
    f.log.extend(head[:4])
    f.session(origin, day)
    f.log.extend(head[4:])
    pin = dict(day=day, run=sunday.digest(rid), history="b"*64, prefix="a"*64, cash=f.cash, floor=f.floor)
    calendar = {day:"16:00"}
    for stem, payload in (("settings", cfg), ("disabled", cfg), ("pin", pin), ("calendar", calendar),
                          ("attempt", dict(day=day, mvid=NEW[1], config=cfg, start=origin.isoformat()))):
        put(folder / (stem+".json"), payload)
    counts = {period: dict(entries=0, micros=0, pairs=0, exits=0) for period in slots.SLOTS}
    before = len(f.fills)
    def write(destination, key, phase, observed):
        times = [(observed+timedelta(seconds=x)).isoformat()+"-06:00" for x in (0, 7)]
        put(destination / "evidence.json", dict(day=day, mode=phase, slot=key, flags=[dict(completed=True, held=False, manualHold=False,
            stateOk=True, validated=True, recoveryRequired=False)]*2, sampleTimes=times, auditTimes=times, positions=0,
            working=0, holds=0, faults=0, complete=True, running=True, paired=True, issues=[], slots=counts,
            comparisons=100, differences=0, lines=len(f.log), logDigest=sunday.digest(f.log), orders=len(f.orders),
            executions=len(f.fills), pin=pin, reconciled=phase=="ORD", dailyMicros=sum(c["micros"] for c in counts.values()),
            dailyExecutions=len(f.fills)-before))
    write(folder, "start", "START", origin)
    sr(folder / "startup.state", f.log, rid, origin.isoformat(),
       override=dict(floor=f.floor, modelProfit=f.model, confirmedProfit=f.model))
    for _, slot, t, mode in slots.due(calendar):
        path = folder / (day+"_"+slot)
        path.mkdir()
        put(path / "due.json", dict(day=day, slot=slot, mode=mode, due=t.isoformat(), observed=t.isoformat()))
        put(path / "summary.txt", "ORD OK "+slot+"\n")
        put(path / "sent", (t + timedelta(seconds=30)).isoformat())
        if slot == "midday" and with_trade:
            counts[slot] = dict(entries=1, micros=5 if later else 1, pairs=2 if later else 1, exits=2 if later else 1)
            trade(f, later)
        write(path, slot, mode, t)
    snap = dict(snapshot(f), lastEod=day, confirmedProfit=round(f.cash-50565.08,2),
                modelProfit=round(f.model,2), dayPnl=f.pnl, floor=f.floor)
    put(path / "history.before.json", snap)
    put(path / "evidence.json", dict(data(path / "evidence.json"), archive=sunday.digest(snap)))
    f.log.append(stop(rid, day + " 15:00:00.000 "))
    when = datetime.fromisoformat(day+"T15:00")
    sr(folder / "stopped.state", f.log, rid, when.isoformat(), frozen=True,
       override={k:snap[k] for k in ("confirmedProfit","modelProfit","dayPnl","floor")})
    rows(folder, "ord_multi" if later else "ord_one", rid, account(f, when)[0], folder / "stopped.state",
         when, when+timedelta(minutes=2), None if later else snap)
    if later:
        masked = folder / "ord_multi_off_state.txt"
        put(masked, read(masked).replace("order 79", "order [redacted]"))
        sr(folder / "stopped.state", f.log, rid, (when+timedelta(minutes=1)).isoformat(), frozen_at=when,
           override={k:snap[k] for k in ("confirmedProfit","modelProfit","dayPnl","floor")})
    return f.log, snap


def trade(f, multi):
    n, opening = len(f.log), f.cash
    f.trade(multi=multi)
    qty = 5 if multi else 1
    old = f"{f.cash:.2f}"
    f.cash = round(f.cash - .88*qty, 2)
    changed = []
    for line in f.log[n:]:
        if "USD CashValue" in line:
            offset = 0 if "#1 " in line else 4
            for i, debit in enumerate((.35, .54, .55, .94), 1):
                value = opening - qty * (debit + (.94 if offset else 0))
                changed.append(line[:24] + f"USD CashValue #{i+offset} {value:.2f} UTC " + line.split(" UTC ")[1])
            if offset:
                changed.append(line.replace("#2 ", "#9 ").replace(old, f"{f.cash:.2f}"))
        else:
            changed.append(line.replace(old, f"{f.cash:.2f}").replace("execution sequence 1","execution sequence 4")
                           .replace(" sequence 2,", " sequence 9,").replace(f"real profit {float(old)-50565.08:.2f}",
                                                                         f"real profit {f.cash-50565.08:.2f}"))
    f.log[n:] = changed


def weekend(root, f, *, with_trade):
    for name in ("old", "old-flat", "cal", "swap", "current", "flat", "one", "multi", "run_D1_20261221", "run_D2_20261221"):
        (root / name).mkdir()
    setup_install(root / "old", b"old", CSV, OLD, "1217")
    setup_install(root / "current", b"current", CSV, NEW, "1218")
    kv, logs = calibration(root, f)
    swap(root, f, kv, logs)
    prior = ordinary_run(root, f, flats(root / "flat", logs), with_trade=with_trade)
    args = ["--install", str(root / "current"), "--flat", str(root / "flat"), "--cal", str(root / "cal"),
            "--cal-install", str(root / "old"), "--cal-flat", str(root / "old-flat"), "--swap", str(root / "swap"),
            "--b8", str(b8(root,"1.88","0.94")), "--ordinary", str(root / "one"), sunday.DAY]
    return args, prior


def mixed(root, f, later=False):
    args, prior = weekend(root, f, with_trade=True)
    post = drill_run(root / "run_D1_20261221", f, "D1", "open", monday_prior=prior)
    final, _ = drill_run(root / "run_D2_20261221", f, "D2", "open", monday_prior=post)
    args += ["--drill", str(root / "run_D1_20261221"), "--drill", str(root / "run_D2_20261221")]
    if later:
        ordinary_run(root, f, final, later=True)
        args += ["--ordinary", str(root / "multi"), "2026-12-23"]
    return args
