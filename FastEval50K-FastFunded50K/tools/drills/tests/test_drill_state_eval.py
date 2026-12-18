#!/usr/bin/env python3
"""Offline tests for drill_state_eval.py: post-ordinary-session clean_restart, D1 (d1_check, handoff_ack --drill-fault d1,
stopped --route d1), D2 (d2_check graceful/abrupt/post-restart refusal/observation-only, stopped --route d2), and no-log-leak checks."""
import json
from pathlib import Path
import hashlib, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.dirname(HERE)
sys.path.insert(0,HERE)
import dec17
SE = os.path.join(D, "drill_state_eval.py")
MVID = "17a49aca-e19b-4095-94d2-3b0aecb0c445"
R_PREV = "1" * 32
R_CUR = "2" * 32
R_POST = "3" * 32
SIG = "FPL1_" + "a" * 32
DAY = "2026-12-19"


def make_sr(log_lines, *, run=R_CUR, rec_marked=False, manual_present=False, frozen=False,
            held="False", manual_hold="False", validated="True", rec_flag="False",
            start="50565.08", floor="-1874.5", conf="125.5", mod="120", dpnl="40",
            d1="2026-12-19T00:46:00.0000000Z", c1="2026-12-19T00:46:00.1000000Z"):
    if frozen and any("18:32:05.000 watchdog stopped" in l for l in log_lines) and d1.startswith("2026-12-19T00:46"):
        d1,c1="2026-12-19T00:32:04Z","2026-12-19T00:32:04.100Z"
    raw = ("\n".join(log_lines) + "\n").encode("utf-8")
    sha = hashlib.sha256(raw).hexdigest()
    su_n = sum(1 for l in log_lines if " startup DEMO " in l)
    dr_n = sum(1 for l in log_lines if " Simulation drills enabled on DEMO at " in l)
    mo_n = sum(1 for l in log_lines if "MANUAL ON UTC " in l)
    d2 = d1 if frozen else "2026-12-19T00:46:07.0000000Z"
    c2 = c1 if frozen else "2026-12-19T00:46:07.1000000Z"
    now1 = "2026-12-19T00:46:10.0000000Z"
    now2 = "2026-12-19T00:46:17.5000000Z"
    out = [
        "nowUtc=" + now1,
        "records=1",
        "files.txt.heartbeat=1", "files.log=1", "files.lock=1",
        "files.manual=%d" % int(manual_present), "files.manual.gate=1",
        "stem.txt.heartbeat=True", "stem.log=True", "stem.lock=True",
        "stem.manual=%s" % manual_present, "stem.manual.gate=True",
        "recmeta.lines=17", "recmeta.accountLines=1", "recmeta.accountMatchesStem=True",
        "rec.format=9", "rec.mode=evaluation", "rec.FundedVersion=10",
        "rec.start=" + start, "rec.floor=" + floor,
        "rec.status=" + ("RECOVERY" if rec_marked else ""),
        "rec.lastEod=" + DAY,
        "rec.confirmedProfit=" + conf, "rec.confirmedDate=" + DAY,
        "rec.modelProfit=" + mod, "rec.modelDate=" + DAY,
        "rec.dayPnl=" + dpnl, "rec.dayPnlDate=" + DAY,
        "rec.recoveryRequired=" + ("1" if rec_marked else "0"),
        "rec.pendingSignal=" + (SIG if rec_marked else ""),
        "rec.pendingDate=" + (DAY if rec_marked else ""),
        "hb1.dispatchUtc=" + d1, "hb1.lastCompletedAuditUtc=" + c1, "hb1.completed=True",
        "hb1.held=" + held, "hb1.run=" + run, "hb1.manualHold=" + manual_hold,
        "hb1.stateOk=True", "hb1.validated=" + validated, "hb1.recoveryRequired=" + rec_flag,
        "hb2.dispatchUtc=" + d2, "hb2.lastCompletedAuditUtc=" + c2, "hb2.completed=True",
        "hb2.held=" + held, "hb2.run=" + run, "hb2.manualHold=" + manual_hold,
        "hb2.stateOk=True", "hb2.validated=" + validated, "hb2.recoveryRequired=" + rec_flag,
        "nowUtc2=" + now2,
        "log.count=%d" % len(log_lines),
        "log.terminated=True",
        "log.sha256=" + sha,
        "id.startup=%d/%d" % (su_n, su_n),
        "id.drill=%d/%d" % (dr_n, dr_n),
        "id.manualOn=%d/%d" % (mo_n, mo_n),
        "log.since=",
        "log.sent=%d" % len(log_lines),
    ] + ["log: " + l for l in log_lines]
    return "\n".join(out) + "\n"


def prev_ordinary_lines():
    return [
        "2026-12-18 17:00:00.100 FastEval50K v43, module %s, Calculate=OnBarClose" % MVID,
        "2026-12-18 17:00:00.200 startup DEMO MNQ 03-27, run=%s, stateOk=True, orders and prices connected=True, flat=True, recovery required=False " % R_PREV,
        "2026-12-18 17:00:00.300 watchdog started, heartbeat C:\\Users\\x\\DEMO.txt.heartbeat, run=%s" % R_PREV,
        "2026-12-18 17:15:00.100 submitting ordinary entry FPL9_" + "b" * 32 + " side 1 qty 1",
        "2026-12-18 17:45:00.500 watchdog stopped, recovery required=False , stateOk=True, validated=True, run=%s" % R_PREV,
    ]


def preamble_lines(vrt="1.88"):
    fee = "unknown, first fill requires reconciliation" if vrt == "-1" else vrt
    return [
        "2026-12-18 18:10:00.100 Simulation drills enabled on DEMO at 18:30 Chicago, DrillOnly=True",
        "2026-12-18 18:10:00.200 session close enabled=True, seconds=30, tick=0.25, point value=2, fees per micro=" + fee,
        "2026-12-18 18:10:00.300 trading hours CME US Index Futures ETH / CME US Index Futures ETH, cash sessions 150, ranges 50, MaxMicros 1, quantity Strategy, brackets PerEntryExecution",
        "2026-12-18 18:10:00.400 FastEval50K v43, module %s, Calculate=OnBarClose" % MVID,
        "2026-12-18 18:10:00.500 startup DEMO MNQ 03-27, run=%s, stateOk=True, orders and prices connected=True, flat=True, recovery required=False " % R_CUR,
        "2026-12-18 18:10:00.600 live on MNQ 03-27, start 50565.08, yardstick 120.50, active contract True, mode evaluation, status trading",
        "2026-12-18 18:10:00.700 watchdog started, heartbeat C:\\Users\\x\\DEMO.txt.heartbeat, run=%s" % R_CUR,
    ]


def d1_body(extra=(), include_reconnect=True, include_fpx=False, include_manual=False, include_stop=False):
    ls = [
        "2026-12-18 18:30:00.100 recovery marker installed for %s, entry cutoff CT %sT15:30:00" % (SIG, DAY),
        "2026-12-18 18:30:00.200 submitting drill entry %s side 1 qty 1 stop 40 target 80 ticks, CT deadline 2026-12-18T18:40:00, live" % SIG,
        "2026-12-18 18:30:01.100 drill deadline CT 2026-12-18T18:40:01",
        "2026-12-18 18:32:00.100 HOLD: connection lost, orders Disconnected, prices Disconnected, reconcile orders, fills, positions and cash manually before restart (no new entries until restart)",
        "2026-12-18 18:32:00.105 connection update Status=Disconnected, PriceStatus=Disconnected, PreviousStatus=Connected, PreviousPriceStatus=Connected, live Status=Disconnected, live PriceStatus=Disconnected, deferred=False",
        "2026-12-18 18:32:16.100 additional safety fault: protection unverified for 15 seconds with open exposure, check closing orders and connection",
        "2026-12-18 18:33:05.100 connection update Status=Connected, PriceStatus=Connected, PreviousStatus=Disconnected, PreviousPriceStatus=Disconnected, live Status=Connected, live PriceStatus=Connected, deferred=False",
    ]
    if include_reconnect:
        ls.append("2026-12-18 18:33:08.100 reconnect 1, new order callback=False, position callback=False, changed cash=False, matching views=True, manual reconciliation required")
    ls.extend(["2026-12-18 18:40:02.000 exit wanted: scheduled CT deadline 2026-12-18T18:40:01",
               "2026-12-18 18:40:02.001 exit (scheduled CT deadline 2026-12-18T18:40:01) waiting for ownership or platform recovery"])
    if include_fpx:
        ls.append("2026-12-18 18:40:01.000 FPX1_%s returned order 999888" % SIG)
    if include_manual:
        ls.append("2026-12-18 18:45:30.000 additional safety fault: manual recovery, all authored order actions disabled until restart")
        ls.append("2026-12-18 18:45:30.005 MANUAL ON UTC 2026-12-19T00:45:30.0050000Z C:\\Users\\x\\DEMO.manual, run=%s, HOLD, no authored orders until reconciliation and restart" % R_CUR)
    ls.extend(extra)
    if include_stop:
        ls.append("2026-12-18 18:46:00.500 watchdog stopped, recovery required=True %s, stateOk=True, validated=True, run=%s" % (SIG, R_CUR))
    return ls


def d2_body(graceful_stop=True, post_lines=()):
    ls = [
        "2026-12-18 18:30:00.100 recovery marker installed for %s, entry cutoff CT %sT15:30:00" % (SIG, DAY),
        "2026-12-18 18:30:00.200 submitting drill entry %s side 1 qty 1 stop 40 target 80 ticks, CT deadline 2026-12-18T18:40:00, live" % SIG,
    ]
    if graceful_stop:
        ls.append("2026-12-18 18:32:05.000 watchdog stopped, recovery required=True %s, stateOk=True, validated=True, run=%s" % (SIG, R_CUR))
    ls.extend(post_lines)
    return ls


BASE_ARGS = ["--day", DAY, "--start", "50565.08", "--floor", "-1874.5", "--confirmed-profit", "125.5",
             "--model-profit", "120", "--day-pnl", "40", "--verified-rt", "1.88", "--drill-side", "1"]


def call_se(sr_text, stage, *extra, row=True, change=False, watch=None, day=DAY):
    with tempfile.TemporaryDirectory() as td:
        d=Path(td)
        p=d/"sample"
        p.write_text(sr_text)
        (d/"drill.env").write_text("EVENING=2026-12-18\nDRILL_KIND=D1\nCUT_DURATION_SEC=60\nFAULT_MAX_SEC=180\n")
        (d/"state.json").write_text(json.dumps(dict(run=R_CUR,entry=dict(time="12/18/2026 06:30:01 PM",name=SIG),
          outage_pair=["2026-12-18T18:32:11","2026-12-18T18:32:18"])))
        if watch:
            (d/"state.json").write_text(json.dumps(watch))
            with (d/"drill.env").open("a") as f:
                f.write("CASH_ONLY=0.94\nVERIFIED_RT=1.88\nPRE_CASH=50565.08\n")
        for file,k,t in (("fault_started","disconnect","32:00"),("cut_start","disconnected","32:02"),
                         ("cut_verified","duration","33:02"),("fault_ended","reconnect","33:06")):
            (d/(file+".txt")).write_text(f"utc=2026-12-19T00:{t}Z\nkind=D1_{k}\nrun={R_CUR}\nevening=2026-12-18\n")
        (d/"sr_d2_down_0.txt").write_text(sr_text.replace("00:46:10.","00:32:12.").replace("00:46:17.","00:32:19.").replace("rec.floor=-1874.5","rec.floor=-999" if change else "rec.floor=-1874.5"))
        if row: (d/"d2_row.txt").write_text("INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off\n[exit 0]\n")
        args=["--evidence",td] if "--evidence" in Path(SE).read_text() else []
        r=subprocess.run([sys.executable,"-IB",SE,stage,str(p)]+["--day",day]+BASE_ARGS[2:]+list(extra)+args,capture_output=True,text=True)
        return r.returncode,r.stdout+r.stderr

cases = []


def add(name, fn): cases.append((name, fn))


add("clean_restart after ordinary DEMO session (non-zero profit + verified fees)", lambda: (
    call_se(make_sr(prev_ordinary_lines() + preamble_lines()), "clean_restart",
            "--prev-run", R_PREV, "--prev-route", "ordinary", "--drill", "18:30", "--mvid", MVID, "--build", "v43")
)[0] == 0)

add("clean_restart after post_drill stopped run", lambda: (
    call_se(make_sr(
        prev_ordinary_lines()[:-1] + [
            "2026-12-18 17:45:00.500 watchdog stopped, recovery required=True %s, stateOk=True, validated=True, run=%s" % (SIG, R_PREV)
        ] + preamble_lines()),
        "clean_restart", "--prev-run", R_PREV, "--prev-route", "post_drill", "--drill", "18:30", "--mvid", MVID, "--build", "v43")
)[0] == 0)

add("d1_check PASS with connection-loss HOLD, 15s fault, reconnect audit, zero FPX", lambda: (
    call_se(make_sr(prev_ordinary_lines() + preamble_lines() + d1_body(),
                    rec_marked=True, held="True", rec_flag="True"),
            "d1_check", "--run", R_CUR)
)[0] == 0)

add("d1_check FAIL when FPX submitted after connection loss", lambda: (
    call_se(make_sr(prev_ordinary_lines() + preamble_lines() + d1_body(include_fpx=True),
                    rec_marked=True, held="True", rec_flag="True"),
            "d1_check", "--run", R_CUR)
)[0] == 1)

add("d1_check FAIL when unexpected safety fault present (and no raw log leak)", lambda: (
    (lambda rc, out: rc == 1 and "SECRET_FAULT_BODY_ZZZ" not in out)(*call_se(
        make_sr(prev_ordinary_lines() + preamble_lines() + d1_body(extra=["2026-12-18 18:34:00.000 additional safety fault: SECRET_FAULT_BODY_ZZZ"]),
                rec_marked=True, held="True", rec_flag="True"),
        "d1_check", "--run", R_CUR))
))

add("d1_check FAIL when reconnect audit missing", lambda: (
    call_se(make_sr(prev_ordinary_lines() + preamble_lines() + d1_body(include_reconnect=False),
                    rec_marked=True, held="True", rec_flag="True"),
            "d1_check", "--run", R_CUR)
)[0] == 1)

add("handoff_ack --marked --drill-fault d1 PASS", lambda: (
    call_se(make_sr(prev_ordinary_lines() + preamble_lines() + d1_body(include_manual=True),
                    rec_marked=True, manual_present=True, held="True", manual_hold="True", rec_flag="True"),
            "handoff_ack", "--run", R_CUR, "--request-utc", "2026-12-19T00:45:29Z", "--marked", "--drill-fault", "d1")
)[0] == 0)

add("stopped --route d1 PASS withholds A10 release argument", lambda: (
    (lambda rc, out: rc == 0 and "A10 release argument (log lines:digest):" not in out)(*call_se(
        make_sr(prev_ordinary_lines() + preamble_lines() + d1_body(include_manual=True, include_stop=True),
                rec_marked=True, manual_present=True, frozen=True, held="True", manual_hold="True", rec_flag="True"),
        "stopped", "--run", R_CUR, "--expect-recovery", "True", "--route", "d1"))
))

add("d2_check PASS on graceful NT exit with frozen heartbeat and preserved marker", lambda: (
    call_se(make_sr(prev_ordinary_lines() + preamble_lines() + d2_body(graceful_stop=True),
                    rec_marked=True, frozen=True, held="False", rec_flag="True"),
            "d2_check", "--run", R_CUR)
)[0] == 0)

add("d2_check returns exit 3 (UNRESOLVED) on abrupt NT exit without watchdog stopped", lambda: (
    call_se(make_sr(prev_ordinary_lines() + preamble_lines() + d2_body(graceful_stop=False),
                    rec_marked=True, frozen=True, held="False", rec_flag="True"),
            "d2_check", "--run", R_CUR)
)[0] == 3)

add("d2_check unresolved with post-restart refusal run (no manual switch, no watchdog started)", lambda: (
    call_se(make_sr(prev_ordinary_lines() + preamble_lines() + d2_body(graceful_stop=True, post_lines=[
        "2026-12-18 18:35:00.100 startup DEMO MNQ 03-27, run=%s, stateOk=True, orders and prices connected=True, flat=False, recovery required=True %s %s" % (R_POST, SIG, DAY),
        "2026-12-18 18:35:00.105 HOLD: previous trade requires reconciliation: %s (no new entries until restart)" % SIG,
        "2026-12-18 18:35:00.110 additional safety fault: existing account exposure or unresolved order, nothing cancelled or closed",
    ]), rec_marked=True, frozen=True, held="False", rec_flag="True"),
            "d2_check", "--run", R_CUR)
)[0] != 0)

add("d2_check unresolved with post-restart observation-only run (.manual present, validated=False)", lambda: (
    call_se(make_sr(prev_ordinary_lines() + preamble_lines() + d2_body(graceful_stop=True, post_lines=[
        "2026-12-18 18:35:00.100 startup DEMO MNQ 03-27, run=%s, stateOk=True, orders and prices connected=True, flat=False, recovery required=True %s %s" % (R_POST, SIG, DAY),
        "2026-12-18 18:35:00.105 HOLD: previous trade requires reconciliation: %s (no new entries until restart)" % SIG,
        "2026-12-18 18:35:00.110 MANUAL ON UTC 2026-12-19T00:35:00.1100000Z C:\\Users\\x\\DEMO.manual, run=%s, HOLD, no authored orders until reconciliation and restart" % R_POST,
        "2026-12-18 18:35:00.115 manual startup, observing only, no prior orders adopted",
        "2026-12-18 18:35:00.120 watchdog started, heartbeat C:\\Users\\x\\DEMO.txt.heartbeat, run=%s" % R_POST,
    ]), run=R_POST, rec_marked=True, manual_present=True, frozen=False, held="True", manual_hold="True", validated="False", rec_flag="True"),
            "d2_check", "--run", R_CUR)
)[0] != 0)

add("stopped --route d2 PASS", lambda: (
    call_se(make_sr(prev_ordinary_lines() + preamble_lines() + d2_body(graceful_stop=True),
                    rec_marked=True, frozen=True, held="False", rec_flag="True",
                    d1="2026-12-19T00:32:04.0000000Z", c1="2026-12-19T00:32:04.1000000Z"),
            "stopped", "--run", R_CUR, "--expect-recovery", "True", "--route", "d2")
)[0] == 0)

def d1change(edit):
    return call_se(make_sr(prev_ordinary_lines()+preamble_lines()+edit(d1_body()),rec_marked=True,held="True",rec_flag="True"),"d1_check","--run",R_CUR)[0]
def d2change(extra=(),**kw):
    return make_sr(prev_ordinary_lines()+preamble_lines()+d2_body()[:-1]+list(extra)+d2_body()[-1:],rec_marked=True,frozen=True,rec_flag="True",**kw)
def d2bad(text,**kw): return call_se(text,"d2_check","--run",R_CUR,**kw)[0]!=0
add("D1 second disconnect invalidates reconnect",lambda:d1change(lambda x:x+[x[4].replace("18:32","18:44")])!=0)
add("D1 missing protection and deadline",lambda:d1change(lambda x:[v for v in x if "protection unverified" not in v and " exit " not in v])!=0)
add("D1 missing deadline only",lambda:d1change(lambda x:[v for v in x if " exit " not in v])!=0)
add("D1 malformed diagnostic",lambda:d1change(lambda x:[v.replace("new order callback","unknown") for v in x])!=0)
add("D1 timer first, price only, second generation",lambda:d1change(lambda x:[v.replace("connection lost, orders Disconnected, prices Disconnected","order or price connection unavailable").replace("Status=Disconnected, PriceStatus","Status=Connected, PriceStatus").replace("reconnect 1,","reconnect 2,") for v in x])==0)
add("D1 cancellation",lambda:d1change(lambda x:x+["2026-12-18 18:43:00.000 cancellation requested for remaining "+SIG])!=0)
add("D1 null FPX",lambda:d1change(lambda x:x+["2026-12-18 18:43:00.000 FPX1_"+SIG+" returned null"])!=0)
add("D1 uncertain FPX",lambda:d1change(lambda x:x+["2026-12-18 18:43:00.000 FPX1_"+SIG+" submission uncertain"])!=0)
add("D1 premature protection fault",lambda:d1change(lambda x:[l.replace("18:32:16.100","18:32:14.980") for l in x])!=0)
add("D1 booking without required cash fault",lambda:d1change(lambda x:x+["2026-12-18 18:43:00.000 cash expected 50668.70"])!=0)
add("D1 cash fault without booking",lambda:d1change(lambda x:x+["2026-12-18 18:43:00.000 additional safety fault: trade cash or cleanup unconfirmed for 60 seconds"])!=0)
add("D2 frozen after shutdown",lambda:d2bad(d2change(d1="2026-12-19T00:33:00Z",c1="2026-12-19T00:33:01Z")))
add("D2 unexpected HOLD and invalid validation",lambda:d2bad(d2change(["2026-12-18 18:31:00.000 HOLD: unexpected"],validated="False",held="True")))
add("D2 disabled row missing",lambda:d2bad(d2change(),row=False))
add("D2 offline record differs",lambda:d2bad(d2change(),change=True))

def monday_start(kind, defect):
    historical, _, _ = dec17.accepted()
    previous = [row.replace("2026-12-18","2026-12-20") for row in prev_ordinary_lines()]
    current = preamble_lines()
    route, schedule, predecessor = "ordinary", "18:30", R_PREV
    if kind == "D2":
        previous += [row.replace(R_CUR, R_POST) for row in preamble_lines()+d1_body(include_stop=True)]
        route, schedule, predecessor = "post_drill", "20:00", R_POST
        current = [row.replace("18:10:", "19:50:").replace("18:30","20:00") for row in current]
    if defect == "wrong predecessor":
        predecessor = "4"*32
    elif defect == "wrong prior mode":
        if kind == "D1":
            previous.insert(0, preamble_lines()[0].replace("2026-12-18","2026-12-20"))
        else:
            previous = [row for row in previous if "Simulation drills enabled " not in row]
    elif defect == "duplicate":
        current.insert(3, current[3])
    elif defect == "wrong module":
        current[3] = current[3].replace(MVID,"f"+MVID[1:])
    elif defect == "stale module":
        previous = [row.replace(MVID,"f"+MVID[1:]) for row in previous]
    elif defect == "late banner":
        current.append(current[3])
    build = "v44" if defect=="old build" else "v45"
    rows = [row.replace("v43",build).replace(MVID,dec17.MODULE).replace("2026-12-18","2026-12-21")
            for row in previous+current]
    text = make_sr(historical+rows, mod="121" if defect=="wrong record" else "120")
    text = text.replace("2026-12-19T00:46", "2026-12-22T02:46").replace("=2026-12-19\n","=2026-12-22\n")
    rc, _ = call_se(text,"clean_restart","--prev-run",predecessor,"--prev-route",route,"--drill",schedule,
                    "--mvid",dec17.MODULE,"--build",build,day="2026-12-22")
    return (rc==0) == (defect=="valid")


def measured_state(change):
    orders, fills = dec17.inventory()
    rows = d1_body()+dec17.evidence_lines(change)+dec17.shifted_events()
    if change == "raw drift":
        rows = [row.replace("50563.59","50563.60") if " CashValue #7 " in row else row for row in rows]
    rows = [row.replace(fills[0][7],SIG) for row in sorted(rows,key=lambda item:item[:23])]
    series = [["18:30:02",50564.14],["18:31:20",50564.14],["18:33:10",50542.70]]
    if change=="sample drift":
        series.insert(1,["18:30:40",50564.01])
    st = dict(run=R_CUR,entry=dict(time="12/18/2026 06:30:00 PM",name=SIG,id=fills[0][9],
                                     price=fills[0][4],order_id=orders[0][0],seen=series[0][0]),
              exit=dict(time="12/18/2026 06:32:40 PM",id=fills[1][9],price=fills[1][4]),exit_seen=series[-1][0],
              outage_pair=["2026-12-18T18:32:11","2026-12-18T18:32:18"],fault_started="18:32:00",
              legs=dict(stop=orders[1][0],target=orders[2][0]),leg_actions=dict(stop="Sell",target="Sell"),
              base_order_ids=[],base_exec_ids=[],cash_series=series)
    text = make_sr(prev_ordinary_lines()+preamble_lines()+rows, rec_marked=True,held="True",rec_flag="True")
    rc, _ = call_se(text,"d1_check","--run",R_CUR,watch=st)
    return (rc == 0) == (change=="accepted")


for drill_kind in ("D1","D2"):
    for variant in ("valid","wrong predecessor","wrong prior mode","duplicate","wrong record","wrong module","old build","stale module","late banner"):
        add("Monday v45 "+drill_kind+" "+variant, lambda k=drill_kind,v=variant:monday_start(k,v))
for variant in ("accepted","raw drift","sample drift","reused","parent","ambiguous","missing target","orphan","backdated"):
    add("D1 measured events "+variant,lambda v=variant:measured_state(v))

good = 0
for name, fn in cases:
    if fn():
        print("ok  ", name); good += 1
    else:
        print("FAIL", name)
print(f"drill_state_eval cases {len(cases)}, as intended {good}")
sys.exit(0 if good == len(cases) else 1)
