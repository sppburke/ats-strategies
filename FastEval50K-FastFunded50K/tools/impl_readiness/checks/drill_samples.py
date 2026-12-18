"""Synthetic private archives. No watchers, transports or installer entry points."""
from datetime import datetime, timedelta
import hashlib
import json
import runpy

from kits import ORD, baseline, data, drill, read
from samples import ID, RID, fx, ordinary_day, put, snapshot, sr, start, stop
import sunday

MONDAY = "2026-12-21"
CURRENT = "v45", "22222222-3333-4444-5555-666666666666"
INSPECTION = "INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off"
SWITCH = "manual switch present (release only after stopped reconciliation and format-9 update; RECOVERY.md 6)"


def account(f, at, opened=False, open_delta=39.45):
    f.save(at.isoformat())
    grids = json.loads(read(f.root / "view.json").replace(fx.NAME, "DEMO"))["rows"]
    if opened:
        for order in grids["Orders"][-2:]:
            order.update(State="Working", Filled="0", **{"Avg. price": "0"})
        grids["Executions"].pop()
        grids["Positions"].append(dict(Instrument=fx.PRODUCT, Side="Long", Quantity="1"))
        grids["Accounts"][0]["Cash value"] = f"${f.cash-open_delta:.2f}"
    cash = round(f.cash - open_delta, 2) if opened else f.cash
    view = dict(cash=cash)
    lines = []
    for key, values in grids.items():
        lines.append(f"{key}: grid rows {len(values)}, other accounts 0, DEMO rows {len(values)}")
        lines.extend("    " + repr(row) for row in values)
        if key in ("Orders", "Executions"):
            view["orders" if key == "Orders" else "execs"] = {
                r["ID"]: {k: v for k, v in r.items() if k not in ("ID", "Strategy", "Account display name")} for r in values}
    summary = (f"SUMMARY: DEMO orders {len(view['orders'])}, non-terminal {2*int(opened)} | "
               f"DEMO positions {int(opened)} | DEMO executions {len(view['execs'])} | cash {cash:.2f}")
    return view, "\n".join(lines + [summary, "RESULT: COMPLETE", "[exit 0]", ""])


def rows(root, tag, rid, view, stopped, off, remove, archive=None):
    for mode, when in (("off", off), ("remove", remove)):
        if tag == "ord_multi" and mode == "remove":
            continue
        original = read(stopped)
        if mode == "remove" and tag != "ord_one":
            original = read(root / "installed.state").replace("files.manual=1", "files.manual=0").replace(
                "stem.manual=True", "stem.manual=False")
        def save(step, body):
            put(root / f"{tag}_{mode}_{step}.txt", "command exit 0\n" + body)
        def sample(t):
            lines = original.splitlines()
            for i, line in enumerate(lines):
                if line.startswith("nowUtc="):
                    lines[i] = "nowUtc=" + fx.iso(t)
                if line.startswith("nowUtc2="):
                    lines[i] = "nowUtc2=" + fx.iso(t + timedelta(seconds=7))
            return "\n".join(lines) + "\n"
        hist = dict(run=rid, matched=True, views=dict(before=view))
        if archive:
            hist.update(archive=sunday.digest(archive))
        if mode == "off":
            hist["views"]["after"] = view
            save("prestate", sample(when - timedelta(seconds=15)))
            save("disable", "DEMO off\nDEMO final observed state: False\nenabled accounts: []\n[exit 0]\n")
            save("confirm", INSPECTION + f"\nROW OFF: {tag}\n")
            save("result", f"SESSION OFF OK: {tag}\n")
        else:
            save("remove", "other DEMO rows: [('VORB Open', 'MNQ MAR27', False)]\n"
                 "RESULT: old DEMO FastEval50K row removed; rows 271 -> 270; every other row unchanged and off\n[exit 0]\n")
            save("check", "DEMO FastEval50K rows: 0 | rows 270\nDEMO inventory: [(1, 'VORB Open', 'MNQ MAR27', False)]\n"
                 "enabled accounts: []\n[exit 0]\n")
        save("inspect", INSPECTION + "\n[exit 0]\n")
        save("state", sample(when))
        save("runs", f"run {rid[:8]}: stop verified\nALL RUNS STOPPED (1 runs)\n")
        put(root / f"{tag}_{mode}_history.json", hist)


def archived_ordinary(root, f):
    """Standalone v44 startup and monitoring regressions, without Monday drills."""
    logs, _ = ordinary_day(root, f, slot=None)
    runpy.run_path(str(ORD / "tests/sunday_fixture.py"))["stage"](root, f)
    for path in list(root.glob("2026-12-18_*")):
        path.rename(root / path.name.replace(fx.FIRST, MONDAY))
    def move(text):
        return (text.replace("v43,", "v44,").replace(fx.FIRST, MONDAY)
                .replace("2026-12-17", "2026-12-20"))
    for path in [*root.glob("2026-12-21_*/*"), *(root / (n + ".json") for n in ("pin", "attempt", "calendar", "evidence"))]:
        put(path, move(read(path)))
    logs = list(map(move, logs))
    snap = dict(snapshot(f), lastEod=MONDAY)
    folder = root / "2026-12-21_midday"
    put(folder / "history.before.json", snap)
    put(folder / "evidence.json", dict(data(folder / "evidence.json"), archive=sunday.digest(snap)))
    put(root / "sunday.json", sunday.binding(root, data(root / "settings.json")))
    sr(root / "startup.state", logs[:-1], fx.RID, "2026-12-20T17:05:00",
       override=dict(floor=-1991, confirmedProfit=9, modelProfit=9))
    t = datetime.fromisoformat(MONDAY+"T15:00")
    sr(root / "stopped.state", logs, fx.RID, t.isoformat(), frozen=True)
    rows(root, "ord_one", fx.RID, account(f, t)[0], root / "stopped.state", t, t+timedelta(minutes=2), snap)
    return logs, snap


def drill_run(root, f, kind, route="flat", *, monday_prior=None):
    d1 = kind == "D1"
    monday = monday_prior is not None
    tag = MONDAY if monday else "2026-12-20"
    day = "2026-12-22" if monday else MONDAY
    build, mvid = CURRENT if monday else ID
    rt, debit = (1.88, .94) if build == "v45" else (1, .45)
    rid, sig = (RID, "FPL1_"+"e"*32) if d1 else ("d"*32, "FPL1_"+"f"*32)
    origin = datetime.fromisoformat(tag + ("T20:00" if monday and not d1 else "T18:30"))
    def t(offset):
        return origin + timedelta(seconds=offset)
    def ct(offset):
        return t(offset).strftime("%T")
    def utc(offset):
        return fx.iso(t(offset)).split(".")[0]+"Z"
    def name(prefix, offset):
        return f"{prefix}_{t(offset):%H%M%S}_456.txt"
    if monday:
        # Preserve the archived v44 prefix and both v45 flat runs exactly.
        history, snap = monday_prior
        logs = list(history)
    else:
        logs = [s.replace(fx.NAME, "DEMO") for s in f.log]
        logs.append(stop(fx.RID, "2026-12-18 15:00:00.000 "))
        snap = snapshot(f)
    prev = logs[-1].split("run=")[-1]
    sr(root / "prior.state", logs, prev, t(-1800).isoformat(), frozen=True)
    pre = baseline.rolled(snap, day)
    for file, value in (("history.before", snap), ("pre_first", snap), ("pre_baseline", pre)):
        put(root / (file + ".json"), value)
    env = dict(EVENING=tag, DAY=day, DRILL_KIND=kind, MVID=mvid, BUILD=build, H="unused", DH="unused",
               PREV_RUN=prev, PREV_ROUTE="post_drill" if monday and not d1 else "ordinary",
               DRILL=ct(0)[:5], WINDOW_OPEN=ct(-30), ENTRY_LATEST=ct(180), EXIT_LATEST=ct(900),
               START_BY=ct(-330), END_BY=ct(1800), PACE_UNTIL=ct(-180)[:5], START_BALANCE="50565.08",
               PRE_FLOOR=pre["floor"], PRE_CONFIRMED_PROFIT=pre["confirmedProfit"], PRE_MODEL_PROFIT=pre["modelProfit"],
               PRE_DAY_PNL=pre["dayPnl"], PRE_CASH=pre["cash"], BASE_EXEC=len(pre["exec_ids"]),
               DRILL_SIDE=1, HOLD_MIN=10, VERIFIED_RT=rt, CASH_ONLY=debit, COST="2.00",
               FAULT_AFTER_SEC=90, CUT_DURATION_SEC=60, RESTART_DOWN_SEC=30, FAULT_MAX_SEC=180 if d1 else 600,
               AUTO_HANDOFF_OPEN="yes")
    put(root / "drill.env", "".join(f"{key}={setting}\n" for key, setting in env.items()))
    put(root / "workspace_saved.ok", f"preserved_ct={tag}\n")
    put(root / "owner_recovery.ok", f"supervised_ct={tag}\n")
    logs.extend(line.replace("18:30 Chicago", env["DRILL"]+" Chicago")
                for line in start(rid, f"{t(-1200)}.000 ", True, (build, mvid)))
    def stage(path, label):
        put(path, f"VERDICT {label}: PASS | run {rid}\n")
    def save(offset, label=None, *, filename=None, **kwargs):
        path = root / (filename or name("sr", offset))
        sr(path, logs, rid, t(offset).isoformat(), **kwargs)
        if label:
            stage(path.with_name(path.name+"."+label+".txt"), label)
        return path
    def message(offset, body):
        logs.append(f"{t(offset)}.000 " + body)
    save(-1140, "clean_restart")
    message(0, f"recovery marker installed for {sig}, entry cutoff CT {t(180).isoformat()}")
    message(0, f"submitting drill entry {sig} side 1 qty 1 stop 40 target 80 ticks, CT deadline {t(600).isoformat()}")
    message(0, "drill deadline CT "+t(600).isoformat())
    for marker_name, marker_time, action in [
        ("fault_started", 120, "disconnect" if d1 else "nt_exit"),
        ("fault_ended", 190, "reconnect" if d1 else "nt_restarted"),
        ("cut_start" if d1 else "d2_nt_exited", 123, "disconnected" if d1 else "zero"),
        ("cut_verified" if d1 else "d2_stopped", 184 if d1 else 150, "duration" if d1 else "stopped")]:
        put(root / (marker_name+".txt"), f"utc={utc(marker_time)}\nkind={kind}_{action}\nrun={rid}\nevening={tag}\n")
    opened = route != "flat"
    check = 902 if opened and d1 else 200
    authorized = check + 50
    close = 150 if not opened else authorized + {"open": 45, "early": -23, "equal": 0, "first_closed": 3}[route]
    order, loss, target = [str((910000 if d1 else 920000)+i) for i in range(3)]
    eid, xid = order+"_1", target+"_1"
    f.order(order,sig,0,1,1,1,t(0),avg=25000)
    f.order(loss,"Stop loss",2,4,1,0,t(close),eid,stop=24990)
    f.order(target,"Profit target",2,0,1,1,t(close),eid,limit=25020,avg=25020)
    f.fill(order,1,1,25000,sig,0,t(0),True)
    f.fill(target,1,1,25020,"Profit target",1,t(close),False)
    f.cash = round(f.cash+40-rt, 2)
    hist = dict(snapshot(f), lastEod=day, floor=pre["floor"], confirmedProfit=round(f.cash-50565.08, 2),
                modelProfit=round(pre["modelProfit"]+38, 2), dayPnl=round(pre["dayPnl"]+38, 2))
    view, flat = account(f, t(close))
    _, intact = account(f, t(110), opened=True, open_delta=40-rt+debit)
    put(root / name("tf", 110), intact)
    put(root / name("tf", check+10), intact if opened else flat)
    end = (("D1_OPEN_HELD" if d1 else "D2_OPEN_PROTECTED") if opened
           else ("D1_FLAT" if d1 else "D2_FLAT_BRACKET"))
    check_label = kind.lower()+"_check"
    verdict = f"VERDICT {check_label}: PASS | run {rid}"
    entry = dict(id=eid, order_id=order, name=sig, price="25000", time=fx.tab(fx.ticks(t(0))),
                 order_time=fx.tab(fx.ticks(t(0))), commission="$0.00", action="Buy", seen=ct(10))
    st = dict(run=rid, kind=kind, evening=tag, start_ok=True, recon_ok=True, baseline_ok=True,
              flat_done=not opened, enable="ok", hold=None, ack=False, entry=entry, phase="POST_FAULT",
              exit=None if opened else dict(id=xid, order_id=target, name="Profit target", time=fx.tab(fx.ticks(t(close)))),
              legs=dict(stop=loss,target=target), leg_actions=dict(stop="Sell", target="Sell"),
              check_ok=True, check_rc=0, check_verdict=verdict, post_tf_ok=True, post_open_protected=opened,
              base_order_ids=pre["order_ids"], base_exec_ids=pre["exec_ids"], entry_cash=round(pre["cash"]-debit,2),
              shutdown_verified=not d1, fault_valid=True, qualified_outcome=kind,
              check_at=ct(check+8), tf_started=ct(check+10),
              fault_started=ct(120), fault_ended=ct(190), down=t(123).isoformat(),
              outage_pair=[t(130).isoformat(), t(137).isoformat()])
    old = {k:pre[k] for k in ("floor","confirmedProfit","modelProfit","dayPnl")}
    if d1:
        def update(offset, status, previous):
            message(offset, f"connection update Status={status}, PriceStatus={status}, PreviousStatus={previous}, "
                    f"PreviousPriceStatus={previous}, live Status={status}, live PriceStatus={status}, deferred=False")
        update(121, "Disconnected", "Connected")
        message(122,"HOLD: connection lost, orders Disconnected, prices Disconnected, reconcile orders, fills, positions and cash manually before restart (no new entries until restart)")
        save(130, marker=sig, held=True, override=old)
        message(137,"additional safety fault: protection unverified for 15 seconds with open exposure, check closing orders and connection")
        update(185, "Connected", "Disconnected")
        message(186,"reconnect 1, new order callback=False, position callback=False, changed cash=True, matching executions 1, replay completion unverified, manual reconciliation required")
        put(root / "cut_end.txt", f"utc={utc(189)}\nkind=D1_connected\nrun={rid}\nevening={tag}\n")
        if opened:
            reason = "scheduled CT deadline "+t(600).isoformat()
            message(600, "exit wanted: "+reason)
            message(600, "exit ("+reason+") waiting for ownership or platform recovery")
        save(check, check_label, marker=sig, held=True, override=old)
    else:
        logs.append(stop(rid, f"{t(122)}.000 ", sig))
        for sample_time, sample_file, stage_name in [(125,"sr_d2_down_456.txt",None), (check,None,check_label)]:
            save(sample_time, stage_name, filename=sample_file, marker=sig, frozen_at=t(122), override=old)
        stage(root / "d2_stopped.check", "stopped")
        put(root / "d2_probe_1.txt", f"now_ct={t(123)}\nninjatrader_running=0\n")
        put(root / "owner_restart_consent.ok", f"consented_ct={t(-3000)}\n")
        put(root / "d2_row.txt", INSPECTION+"\n[exit 0]\n")
        put(root / "d2_dll_before.sha256","d"*64)
        for process_file, at in (("d2_state_before_exit.txt",t(-3600)), ("recover_state_after.txt",t(183))):
            put(root / process_file, f"ninjatrader_running=1\nrunner_running=0\nrunner_stop_flag=True\nninjatrader_started_ct={at}\ndll_sha256="+"d"*64)
    code = "-"
    text = verdict
    wait = dict(held=d1, manual=opened and d1, switch=opened, marker=sig, override=old)
    if opened:
        req, code = utc(check+20), kind+"_OPEN_HANDOFF"
        put(root / "hold.request", req+"\n")
        put(root / name("hold", check+20), f"Request creation completed at {fx.iso(t(check+21))} UTC for C:\\x\\DEMO.manual\n")
        st.update(hold=dict(code=code,state="completed",request_utc=req,asked=ct(check+19)), ack=d1)
        if d1:
            message(check+22, f"MANUAL ON UTC {fx.iso(t(check+22))} C:\\x\\DEMO.manual, run={rid}, HOLD, no authored orders until reconciliation and restart")
            save(check+30, "handoff_ack", **wait)
            text = "acknowledged; session watches read-only for bracket exit and verifies flatness and no working orders before switch-off"
        else:
            text = "manual switch installed (instance stopped), 1 micro open with intact bracket; session verifies exclusive control and watches read-only for bracket exit"
        if route == "early":
            st.update(bracket_closed=True, post_open_protected=False, exit_seen=ct(check+29))
        put(root / "handoff.json", dict(run=rid,exclusive=True,verified=True,route="owner",authorized_ct=t(authorized).isoformat()))
        directory = root / "bracket"
        directory.mkdir()
        for sample, tf in enumerate(([intact] if route == "open" else []) + [flat], 1):
            save(authorized+10+(sample-1)*40, filename=f"bracket/state_{sample}.txt", frozen_at=None if d1 else t(122), **wait)
            stage(directory / f"state_{sample}.verdict", "handoff_ack" if d1 else "stopped")
            put(directory / f"view_{sample}.txt", tf)
    st["end"] = end+": "+text
    put(root / "state.json", st)
    put(root / "watch.log", (ct(check+40)+" END "+st["end"]+"\n")*2)
    frozen = t(check+150 if d1 else 122)
    if d1:
        logs.append(stop(rid, f"{frozen}.000 ", sig))
    final = save(check+200, "stopped", filename=name("post_sr", check+200).replace(".txt","_final.txt"), frozen_at=frozen, **wait)
    post = drill.parse_sr(final)[0]
    rec = dict(format="9", mode="evaluation", FundedVersion="10", start=50565.08, floor=pre["floor"],
               lastEod=day, confirmedDate=day, modelDate=day, dayPnlDate=day,
               status="", recoveryRequired="0", pendingSignal="", pendingDate="",
               **{k:hist[k] for k in ("confirmedProfit","modelProfit","dayPnl")})
    put(root / "history.json", hist)
    put(root / "replacement.json", rec)
    math = (f"drill arithmetic: kind {kind} | pre_cash {pre['cash']:.2f} | gross 40.00 | final_cash {f.cash:.2f} | charges {rt:.2f}"
            + "".join(f" | new_{field} {hist[field]:.2f}" for field in ("confirmedProfit","modelProfit","dayPnl")))
    put(root / "reconcile_POST.ABC123", f"{math}\nfee_check_ok=True\nREPLACEMENT_JSON: {json.dumps(rec)}\n"
        + f"HISTORY_JSON: {json.dumps(hist)}\nRESULT: RECONCILED\n[exit 0]\n")
    put(root / name("post_reconcile",check+250), math+"\nRESULT: RECONCILED\n")
    put(root / name("post_inspect",check+185), INSPECTION+"\n[exit 0]\n")
    put(root / name("post_tf",check+220), flat)
    put(root / "post_done","")
    put(root / "post_summary.txt", "\n".join([
        f"drill post checks ({kind}) {t(check+280)} CT, run {rid}, watch end: {end}, hold: {code}",
        "row off: INSPECTION OK", "stopped check passed", "ALL RUNS STOPPED", *([SWITCH] if opened else []),
        "account: "+flat.splitlines()[-3], "POST reconciliation: RECONCILED", math,
        "A10 release argument (log lines:digest): "+post["log.count"]+":"+post["log.sha256"],
        "RESULT: ALL CHECKS PASSED", ""]))
    installed = save(check+360, filename="installed.state", frozen_at=frozen, **dict(wait, override=rec))
    folder = root / "record_install"
    folder.mkdir()
    hb = "".join(flag+"="+post["hb2."+flag]+"\n" for flag in
                 "dispatchUtc lastCompletedAuditUtc completed held run manualHold stateOk validated recoveryRequired".split())
    put(folder / "before.txt", f"run={rid}\npendingSignal={sig}\nnowUtc2={utc(check+310)[:-1]}+00:00\n"
        + f"log.sha256={post['log.sha256']}\nheartbeat.sha256={hashlib.sha256(hb.encode()).hexdigest()}\n"
        + "marked.sha256="+"a"*64+"\nreplacement.sha256="+"b"*64+"\n")
    put(folder / "readback.state", "record.sha256="+"B"*64+"\n" +
        "".join(item+"\n" for item in read(installed).splitlines() if item.startswith(("rec.","recmeta.","records=")))
        + "nowUtc2="+fx.iso(t(check+340))+"\n")
    put(folder / "result.txt", "DRILL INSTALL VERIFIED\n")
    if opened:
        put(root / "release.private", "removed: DEMO.manual while holding the instance lock | heartbeat still since "
            + fx.iso(frozen)+" | gate kept: True | lock kept: True\n")
    rows(root, kind.lower(), rid, view, final, t(check+165), t(check+415))
    put(root / "timers.before", "ats-fwd-example.timer\n")
    put(root / "charts.restored", "CHARTS RESTORED OK\n")
    put(root / "inventory_status.txt","INVENTORY paper=1 ES=1 NQ=1\n[exit 0]\n")
    put(root / "paper_labels_before.sha256", "a"*64+"\n")
    for phase in ("before","after"):
        put(root / f"charts_{phase}.txt", f"ninjatrader_running=1\nninjatrader_started_ct={t(183)}\nlabels_sha256="+"a"*64+"\n")
    put(root / "hb_after.txt", "".join(f"FWD2 {r} instrument={r} MAR27 last_bar_ct={t(check+600).isoformat()} "
        f"bar_age_s=12 session_day={day} coverage=ok prior_cash=25\n" for r in ("ES","NQ")))
    if monday and d1:
        put(root / "d1_complete.json", dict(run=rid,evening=tag,end=end,request=req if opened else None,
            recovered_ct=ct(190),verdicts={f"D1-{i}":"PASS" for i in range(11)},completed_ct=tag+"T19:05:00"))
    if monday and not d1:
        put(root / "d2_start.json", dict(evening=tag,predecessor=prev,completed_ct=tag+"T19:05:00",started_ct=tag+"T19:08:00"))
        first = root.parent / "run_D1_20261221"
        if (first / "hold.request").exists():
            put(root / "owner_extra_hold.decision.txt","2026-12-16 Pre-authorize one more\n")
            put(root / "owner_extra_hold.ok",f"authorize_extra_hold=D2 {tag} "+read(first / "hold.request"))
    return logs, hist
