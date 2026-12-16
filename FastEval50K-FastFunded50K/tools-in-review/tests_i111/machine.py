"""Fake transports. Use only synthetic records, log, UI and database."""
import time
from fixtures import *

root=Path(os.environ["CAL_MOCK_DIR"])
case=root.name
now=int((root/"clock").read_text())
def advance(t):
    global now
    now=t
    p=root/("clock."+str(os.getpid()))
    p.write_text(str(t)+"\n")
    p.replace(root/"clock")
def has(name): return (root/name).is_file()
def setflag(name): (root/name).write_text(str(now))
def when(name): return int((root/name).read_text())
def record(line):
    with (root/"operations").open("a") as f: print(now,line,file=f)

kind,path=sys.argv[1:3]
name=Path(path).name
od,ex,L=calibration("fpx" if case=="timed" else "target")
finish_at=D+(602 if case=="timed" else 242)
tail=L[len(L3):-1]
on=has("enable")
manual=has("manual")
off=has("off")
if kind=="ps":
    if name=="manual_on.ps1":
        record(name)
        setflag("attempt")
        if case=="manual_fail":
            print("failed")
            sys.exit(1)
        setflag("manual")
        if case=="existing":
            print("a .manual switch already exists: leave it in place and verify the current run")
            sys.exit(1)
        print("Request creation completed at "+utc(now)+" UTC for C:\\x\\FastEval50K\\"+h.ACC+".manual")
        sys.exit()
    assert name=="state_read.ps1"
    if has("hung") and manual:
        advance(D+1500)
        sys.exit(1)
    if on and case=="sr_fail" and not manual:
        record("SR-failed")
        sys.exit(1)
    if not on:
        print(sample(L2,now,run=R2,frozen=D-3010),end="")
        sys.exit()
    if has("watch") and not manual and not off:
        time.sleep(.025)
        if case=="watch_sr":
            advance(now+10)
            sys.exit(1)
        if case=="last":
            advance(D+1501)
            sys.exit(1)
        advance(min(now+19,D+60) if case=="miss" and now<D+60 else now+19)
    elif manual or has("attempt"):
        if case in ("reserved","bracket","refused") and has("aborts"):
            advance(D+1500)
        else:
            setflag("aborts")
            advance(now+12)
    logs=[l.replace("DEMO ",h.ACC+" ") for l in L3]
    if case in ("b3","existing","manual_fail","exit3"):
        logs=[l.replace("yardstick 540.10", "yardstick 0.00") if "18:10:" in l else l for l in logs]
    if case=="connection":
        logs+=[stamp(D-1199)+" connection update Status=Connecting, PriceStatus=Connecting, PreviousStatus=Connected, PreviousPriceStatus=Connected, live Status=Connected, live PriceStatus=Connected, deferred=False",
               stamp(D-1199)+" HOLD: order or price connection unavailable (no new entries until restart)"]
    trade = now>D+3 and has("watch") and case!="miss"
    closed=trade and case in ("clean","timed") and now>=finish_at
    if trade:
        logs+=tail[:1 if case=="reserved" else 4 if case=="bracket" else 6] if not closed else tail
        if case=="refused" and now>=D+602:
            logs += [stamp(D+601)+" exit wanted: scheduled CT deadline 2026-12-15T18:40:01",
                     stamp(D+602)+" FPX1_"+SIG+" refused, no retry for 30 seconds"]
    if manual:
        req=when("manual")
        logs += [stamp(req)+" MANUAL ON UTC "+utc(req)+" C:\\x\\FastEval50K\\DEMO.manual, run="+R3+", HOLD, no authored orders until reconciliation and restart",
                 stamp(req)+" HOLD: manual recovery, all authored order actions disabled until restart (no new entries until restart)"]
    if off:
        advance(max(now,when("off")+10))
        logs += [stamp(when("off"))+f" watchdog stopped, recovery required={trade} {SIG if trade else ''}, stateOk=True, validated=True, run={R3}"]
    txt=sample(logs,now,manual=manual,held=closed or manual or case=="connection",marked=trade,frozen=when("off")-1 if off else None)
    if off and case=="exit3": txt=txt.replace("rec.floor=-2000","rec.floor=-2001")
    record("state "+("stopped" if off else "active"))
    if closed and off:
        (root/"rawlog").write_text("\n".join(logs)+"\n")
    print(txt,end="")
    sys.exit()

assert kind=="job"
record(name)
if name=="fp_1_configure_v18.py":
    assert "DRILL_TIME = '18:30'" in Path(path).read_text()
    print("missing: []\nmismatched: []")
elif name=="fp_2_press_ok_v18.py":
    print("Saved: top row DEMO / FastEval50K / MNQ 03-27, disabled | total grid rows 271")
elif name.endswith("_enable.py"):
    assert "check_cal_click(ACCOUNT" in Path(path).read_text() and "Rollback DEMO" not in Path(path).read_text()
    setflag("enable")
    if case=="guard": advance(now+6)
    if case=="hang":
        setflag("hung")
        while not has("manual"): time.sleep(.02)
    if case=="ui_fail":
        print("Order Confirmation left open\n[exit 1]")
        sys.exit()
    print("enabled accounts: ['DEMO']")
elif name.endswith("_disable.py"):
    assert "check_cal_click(ACCOUNT" in Path(path).read_text()
    assert case not in ("reserved","bracket","refused")
    setflag("off")
    print("enabled accounts: []")
elif name.startswith("fp_3_inspect_"):
    target=name.split("_")[-1][:-3]
    assert (target=="on") == (on and not off)
    print("INSPECTION OK: 271 rows, FastEval50K row 1 "+target+", every other row off")
elif name=="tabs_full.py":
    if on and has("watch") and now>D+3 and case!="miss" and case!="reserved":
        if now>=finish_at and case in ("clean","timed"):
            v=account(od,ex,50570.20 if case=='timed' else 50603.20)
        else:
            v=account(od[:2 if case=="bracket" else 3],ex[:1],50564.14,True)
    else: v=account([],[])
    print("VIEW "+json.dumps(v))
    print("RESULT: COMPLETE")
else:
    src=Path(path).read_text()
    if 'MODE = "ACCOUNT"' in src:
        print("RESULT: RECONCILED")
    elif 'MODE = "FLAT"' in src:
        if on and not off:
            if case=="hang_b3":
                setflag("hung")
                while not has("manual"): time.sleep(.02)
            setflag("watch")
            advance(D-535)
        print("RESULT: RECONCILED")
    else:
        assert 'MODE = "CAL"' in src and off
        c,results=evaluate(od,ex,(root/"rawlog").read_text().splitlines(),source=src)
        print(results)
        assert c==0,results
print("[exit 0]")
