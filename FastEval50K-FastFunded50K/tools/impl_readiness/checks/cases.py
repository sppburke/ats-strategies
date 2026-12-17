"""Synthetic CAL, disconnect and restart archives for test_review."""
from datetime import datetime
import json

from samples import DAY, ID, RID, SIGNAL, OK, flat, fx, put, snapshot, sr, start, stop


def tabs(path, snap):
    rows = dict(Accounts=[{"Connection":"Simulation"}], Positions=[], Orders=[], Executions=[])
    rows["Orders"] = [dict(ID=k, State="Filled" if v[5] == 2 else "Cancelled") for k,v in snap["order_terms"].items()]
    rows["Executions"] = [{"ID":k, "Name":v[7], "Order ID":v[8], "Quantity":str(v[3]), "Price":str(v[4]),
                           "Commission":f"\u0024{v[5]+v[6]:.2f}"} for k,v in snap["exec_terms"].items()]
    lines = []
    for name, values in rows.items():
        lines.append(f"{name}: grid rows {len(values)}, other accounts 0, DEMO rows {len(values)}")
        lines.extend("    " + repr(row) for row in values)
    lines.append(f"SUMMARY: DEMO orders {len(rows['Orders'])}, non-terminal 0 | DEMO positions 0 | DEMO executions {len(rows['Executions'])} | cash {snap['cash']:.2f}")
    put(path, "\n".join(lines + ["RESULT: COMPLETE", "", "[exit 0]", ""]))


def stage(path, name):
    put(path.with_name(path.name+"."+name+".txt"), f"VERDICT {name}: PASS | run {RID}\n")


def environment(root, kind, prev, tag, day):
    env = dict(EVENING=tag, DAY=day, MVID=ID[1], BUILD=ID[0], H="unused", PREV_RUN=prev, DRILL="18:30",
               WINDOW_OPEN="18:29:30", ENTRY_LATEST="18:33:00", EXIT_LATEST="18:45:00", START_BY="18:24:30",
               END_BY="19:00:00", PACE_UNTIL="18:27")
    if kind:
        env.update(DRILL_KIND=kind, DH="unused", PREV_ROUTE="ordinary", START_BALANCE="50565.08",
                   PRE_FLOOR=-1991, PRE_CONFIRMED_PROFIT=9, PRE_MODEL_PROFIT=9, PRE_DAY_PNL=0,
                   PRE_CASH=50574.08, BASE_EXEC=7, DRILL_SIDE=1, HOLD_MIN=10, VERIFIED_RT=1, CASH_ONLY=.45, COST="2.00",
                   FAULT_AFTER_SEC=90, CUT_DURATION_SEC=60, RESTART_DOWN_SEC=30, FAULT_MAX_SEC=180,
                   AUTO_HANDOFF_OPEN="yes")
    else:
        env.update(CH="unused", PREV_ROUTE="r2", START_CASH=50565.08, BASE_EXEC=5)
    put(root / ("drill.env" if kind else "cal.env"), "".join(f"{k}={v}\n" for k,v in env.items()))


def fixture(root, f, kind=None):
    if kind:
        tag, day, prefix = "2026-12-20", "2026-12-21", "post"
        logs, prev = [s.replace(fx.NAME,"DEMO") for s in f.log], fx.RID
        logs.append(stop(prev, "2026-12-18 15:00:00.000 "))
        sr(root / "prior.state", logs, prev, "2026-12-18T15:00:00", frozen=True)
        a = snapshot(f)
        put(root / "pre_first.json", a)
        put(root / "history.before.json", a)
        put(root / "pre_baseline.json", dict(a, lastEod=day))
    else:
        tag, day, prefix = "2026-12-17", DAY, "morning"
        logs, prev = flat(root)
    environment(root, kind, prev, tag, day)
    logs.extend(start(RID, tag+" 18:10:00.000 ", True))
    def save(name, t, **kw):
        path = root / name
        sr(path, logs, RID, tag+"T18:"+t, **kw)
        return path
    stage(save("sr_181100_123.txt", "11:00"), "clean_restart")
    sig = "FPL1_"+"e"*32 if kind else SIGNAL
    def message(t, s):
        logs.append(tag+" 18:"+t+".000 "+s)
    message("30:00", f"recovery marker installed for {sig}, entry cutoff CT {tag}T18:33:00")
    message("30:00", f"submitting drill entry {sig} side 1 qty 1 stop 40 target 80 ticks, CT deadline {tag}T18:40:00")
    st = dict(run=RID, start_ok=True, recon_ok=True, baseline_ok=True, flat_done=True, enable="ok", hold=None)
    if not kind:
        end = "NORMAL"
        message("39:58", "cash expected NaN from 50565.08, gross 10.00, modeled net 8.00, execution fees 0, execution sequence 1")
        message("39:59", "HOLD: commission unverified, reconcile calibration trade and cash manually (no new entries until restart)")
        message("40:00", f"closed long 1 micros, 25000 -> 25005 (FPX1_{sig}), model 8.00, daily 8.00 on {DAY}")
        stage(save("sr_184010.txt", "40:10", marker=sig, held=True), "cal_done")
        logs.append(stop(RID, tag+" 18:41:00.000 ", sig))
        final = save("morning_sr_184100_final.txt", "41:00", frozen=True, marker=sig, held=True)
        st.update(entry_cash=50564.63, cash_series=[["18:30:10",50564.63],["18:40:00",f.cash]])
        full = "new executions 2, new orders 4\n"
        for name,x in zip(("entry", "exit"), f.fills[-2:]):
            st[name] = dict(id=x[9], order_id=x[8], name=x[7], price=str(x[4]))
            full += "   exec "+repr([str(v) for v in x[1:]])+" | time "+str(x[0])+"\n"
        filename = "1218_reconcile_CAL_090000_123.txt"
        put(root / filename, full + OK + "[exit 0]\n")
        put(root / "morning_reconcile_090000.txt", OK + "evidence: /elsewhere/" + filename+"\n")
        summary = "calibration morning checks"
        action = "CAL reconciliation: RECONCILED (evidence: archived)"
    else:
        end = "D1_FLAT" if kind == "D1" else "D2_FLAT_BRACKET"
        message("30:00", "drill deadline CT "+tag+"T18:40:00")
        st.update(kind=kind, evening=tag, entry=dict(id="910000_1", order_id="910000", name=sig, price="25000"),
                  exit=dict(id="910002_1", order_id="910002", time="12/20/2026 06:32:30 PM"),
                  legs=dict(stop="910001", target="910002"), entry_cash=50573.63,
                  check_ok=True, shutdown_verified=True, fault_valid=True, qualified_outcome=kind,
                  fault_started="18:32:00", fault_ended="18:33:10", down=tag+"T18:32:03",
                  outage_pair=[tag+"T18:32:10", tag+"T18:32:17"])
        leg = dict(Instrument="MNQ MAR27", Quantity="1", Action="Sell", OCO="910000_1", State="Working", Filled="0")
        stop_order = dict(leg, ID="910001", Name="Stop loss", Type="Stop Market", Stop="24990", Limit="0")
        target = dict(leg, ID="910002", Name="Profit target", Type="Limit", Stop="0", Limit="25020")
        position = dict(Instrument="MNQ MAR27", Quantity="1", Side="Long")
        execution = {"ID":"910000_1", "Order ID":"910000", "Name":sig, "Quantity":"1", "Price":"25000", "E/X":"Entry"}
        put(root / "tf_183150_456.txt",
            f"Orders: grid rows 2, other accounts 0, DEMO rows 2\n    {stop_order!r}\n    {target!r}\n"
            f"Positions: grid rows 1, other accounts 0, DEMO rows 1\n    {position!r}\n"
            f"Executions: grid rows 1, other accounts 0, DEMO rows 1\n    {execution!r}\nAccounts: grid rows 1, other accounts 0, DEMO rows 1\n"
            "    {'Connection': 'Simulation'}\nSUMMARY: DEMO orders 2, non-terminal 2 | DEMO positions 1 | DEMO executions 1 | cash 50573.63\n"
            "RESULT: COMPLETE\n[exit 0]\n")
        for filename, t, name in [
            ("fault_started", "32:00", "disconnect" if kind=="D1" else "nt_exit"),
            ("fault_ended", "33:10", "reconnect" if kind=="D1" else "nt_restarted"),
            (("cut_start" if kind=="D1" else "d2_nt_exited"), "32:03", "disconnected" if kind=="D1" else "zero"),
            (("cut_verified" if kind=="D1" else "d2_stopped"), "33:04" if kind=="D1" else "32:30", "duration" if kind=="D1" else "stopped")]:
            put(root / (filename+".txt"), f"utc={day}T00:{t}Z\nkind={kind}_{name}\nrun={RID}\nevening={tag}\n")
        if kind == "D1":
            def update(t, status, prior):
                message(t, f"connection update Status={status}, PriceStatus={status}, PreviousStatus={prior}, PreviousPriceStatus={prior}, live Status={status}, live PriceStatus={status}, deferred=False")
            update("32:01","Disconnected","Connected")
            message("32:02","HOLD: connection lost, orders Disconnected, prices Disconnected, reconcile orders, fills, positions and cash manually before restart (no new entries until restart)")
            save("sr_183210_456.txt","32:10", marker=sig, held=True)
            message("32:17","additional safety fault: protection unverified for 15 seconds with open exposure, check closing orders and connection")
            update("33:05","Connected","Disconnected")
            message("33:06","reconnect 1, new order callback=False, position callback=False, changed cash=True, matching executions 1, replay completion unverified, manual reconciliation required")
            put(root / "cut_end.txt", f"utc={day}T00:33:09Z\nkind=D1_connected\nrun={RID}\nevening={tag}\n")
            stage(save("sr_183320_123.txt","33:20",marker=sig,held=True),"d1_check")
            logs.append(stop(RID,tag+" 18:35:00.000 ",sig))
            final = save("post_sr_183500_456_final.txt","35:00",marker=sig,held=True,frozen=True)
        else:
            logs.append(stop(RID,tag+" 18:32:02.000 ",sig))
            save("sr_d2_down_456.txt","32:02",marker=sig,frozen=True)
            stage(save("sr_183320_123.txt","32:02",marker=sig,frozen=True),"d2_check")
            final = save("post_sr_183500_456_final.txt","32:02",marker=sig,frozen=True)
            put(root / "d2_stopped.check",f"VERDICT stopped: PASS | run {RID}\n")
            put(root / "owner_restart_consent.ok",f"consented_ct={tag} 17:50:00\n")
            put(root / "d2_row.txt","INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off")
            put(root / "d2_dll_before.sha256","d"*64)
            for path, at in (("d2_state_before_exit.txt","16:00:00"), ("recover_state_after.txt","18:33:03")):
                put(root / path, f"ninjatrader_running=1\nrunner_running=0\nrunner_stop_flag=True\nninjatrader_started_ct={tag} {at}\ndll_sha256="+"d"*64)
        entry, exit_ = [datetime.fromisoformat(tag+"T18:"+t) for t in ("30:00","32:30")]
        f.order("910000",sig,0,1,1,1,entry,avg=25000)
        f.order("910001","Stop loss",2,4,1,0,exit_,"910000_1",stop=24990)
        f.order("910002","Profit target",2,0,1,1,exit_,"910000_1",limit=25020,avg=25020)
        f.fill("910000",1,1,25000,sig,0,entry,True)
        f.fill("910002",1,1,25020,"Profit target",1,exit_,False)
        f.cash = 50613.08
        hist = dict(snapshot(f),lastEod=day,confirmedProfit=48,modelProfit=47,dayPnl=38)
        rec = dict(format="9",mode="evaluation",FundedVersion="10",start=50565.08,floor=-1991,
                   confirmedProfit=48,modelProfit=47,dayPnl=38,lastEod=day,confirmedDate=day,modelDate=day,
                   dayPnlDate=day,status="",recoveryRequired="0",pendingSignal="",pendingDate="")
        put(root / "history.json",hist)
        put(root / "replacement.json",rec)
        put(root / "installed.state","records=1\nrecmeta.lines=17\nrecmeta.accountLines=1\nrecmeta.accountMatchesStem=True\n"+
            "".join(f"rec.{k}={v}\n" for k,v in rec.items()))
        put(root / "reconcile_POST.ABC123","fee_check_ok=True\nREPLACEMENT_JSON: "+json.dumps(rec)+"\nHISTORY_JSON: "+json.dumps(hist)+"\n"+OK+"[exit 0]\n")
        put(root / "post_reconcile_183600.txt",OK)
        summary, action = f"drill post checks ({kind})", "POST reconciliation: RECONCILED"
    stage(final, "stopped")
    st["end"] = end+": ok"
    put(root / "state.json",st)
    put(root / (prefix+"_summary.txt"), f"{summary} CT, run {RID}, watch end: {end}, hold: -\nrow off: INSPECTION OK\nALL RUNS STOPPED\n{action}\nRESULT: ALL CHECKS PASSED\n")
    tabs(root / (prefix+"_tf_123.txt"),snapshot(f))
    return prev
