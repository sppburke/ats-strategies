"""Synthetic CAL, disconnect and restart archives for test_review."""

from samples import DAY, ID, RID, SIGNAL, OK, flat, fx, put, snapshot, sr, start, stop


def tabs(path, snap):
    rows = dict(Accounts=[{"Connection":"Simulation", "Display name":"DEMO", "Cash value":f"${snap['cash']:.2f}"}], Positions=[], Orders=[], Executions=[])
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


def environment(root, prev, tag, day):
    env = dict(EVENING=tag, DAY=day, MVID=ID[1], BUILD=ID[0], H="unused", PREV_RUN=prev, DRILL="18:30",
               WINDOW_OPEN="18:29:30", ENTRY_LATEST="18:33:00", EXIT_LATEST="18:45:00", START_BY="18:24:30",
               END_BY="19:00:00", PACE_UNTIL="18:27")
    env.update(CH="unused", PREV_ROUTE="r2", START_CASH=50565.08, BASE_EXEC=5)
    put(root / "cal.env", "".join(f"{k}={v}\n" for k,v in env.items()))


def fixture(root, f, kind=None):
    if kind:
        from drill_samples import drill_run
        return drill_run(root, f, kind)
    tag, day = "2026-12-17", DAY
    logs, prev = flat(root)
    environment(root, prev, tag, day)
    logs.extend(start(RID, tag+" 18:10:00.000 ", True))
    def save(name, t, **kw):
        path = root / name
        sr(path, logs, RID, tag+"T18:"+t, **kw)
        return path
    stage(save("sr_181100_123.txt", "11:00"), "clean_restart")
    sig = SIGNAL
    def message(t, s):
        logs.append(tag+" 18:"+t+".000 "+s)
    message("30:00", f"recovery marker installed for {sig}, entry cutoff CT {tag}T18:33:00")
    message("30:00", f"submitting drill entry {sig} side 1 qty 1 stop 40 target 80 ticks, CT deadline {tag}T18:40:00")
    st = dict(run=RID, start_ok=True, recon_ok=True, baseline_ok=True, flat_done=True, enable="ok", hold=None)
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
    full += "".join("   order " + repr(list(map(str, row))) + "\n" for row in f.orders[-4:])
    put(root / filename, full + "checks: 172, failed 0\n" + OK + "[exit 0]\n")
    put(root / "morning_reconcile_184100.txt", OK + "evidence: /elsewhere/" + filename + "\n")
    stage(final, "stopped")
    st["end"] = "NORMAL: VERDICT cal_done: PASS | run " + RID
    put(root / "state.json", st)
    tabs(root / "morning_tf_184100.txt", snapshot(f))
    account = next(x for x in (root / "morning_tf_184100.txt").read_text().splitlines() if x.startswith("SUMMARY:"))
    put(root / "morning_summary.txt",
        f"calibration morning checks {tag} 18:41:00 CT, run {RID}, watch end: NORMAL, hold: -\n"
        f"row off: INSPECTION OK\nstopped: VERDICT stopped: PASS | run {RID}\nALL RUNS STOPPED\naccount: {account}\n"
        f"CAL reconciliation: RECONCILED (evidence: /elsewhere/{filename})\nB6: SESSION OFF OK: cal_b6\nRESULT: ALL CHECKS PASSED\n")
    put(root / "morning_done", "")
    return prev
