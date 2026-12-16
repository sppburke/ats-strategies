import subprocess, tempfile, sys, os
from fixtures import *
count=0

def se(label, text, args, want):
    global count
    with tempfile.NamedTemporaryFile('w', dir=ROOT/'.tmp') as f:
        f.write(text)
        f.flush()
        cmd=[sys.executable,H/"state_eval.py",args[0],f.name,"--day",DAY]+args[1:]
        p=subprocess.run(cmd,capture_output=True,text=True)
        assert p.returncode==want and "VERDICT" in p.stdout, (label,p.stdout,p.stderr)
        count+=1
        print("OK",label)
before=D-100
args=["clean_restart","--prev-run",R2,"--drill","18:30","--mvid",G,"--build","v35"]
se("B1 missing prev-route",sample(L3,before),args,1)
args+=["--prev-route","r2"]
se("B1 scheduled",sample(L3,before),args,0)
ack=["handoff_ack","--run",R3,"--request-utc",utc(before-13)]
manual=[stamp(before-12)+" MANUAL ON UTC "+utc(before-12)+" C:\\x\\FastEval50K\\DEMO.manual, run="+R3+", HOLD, no authored orders until reconciliation and restart",
        stamp(before-12)+" HOLD: manual recovery, all authored order actions disabled until restart (no new entries until restart)"]
t=sample(L3+manual,before,manual=True,held=True)
se("B1 missing drill",t,ack,1)
se("B1 scheduled handoff",t,ack+["--drill","18:30"],0)
for label,extra in (("miss",[]),("abort",manual)):
    t=sample(L3+extra+s.stop(R3,"18:28:30"),D-60,manual=bool(extra),held=bool(extra),frozen=D-91)
    stopped=["stopped","--run",R3,"--expect-recovery","False"]
    se("B1 "+label+" missing route",t,stopped,1)
    se("B1 "+label+" emergency",t,stopped+["--route","emergency"],0)
for line in ["recovery marker installed for "+SIG+", entry cutoff CT 2026-12-16T15:30:00","order 123456", "Simulation drills enabled on DEMO at 18:30 Chicago, DrillOnly=True","execution 123456_1"]:
    se("B2 "+line.split()[0],sample(L3+[stamp(before-20)+" "+line],before),args,1)

def cal(label,case,expected=1,reason="",**kwargs):
    global count
    got,text=evaluate(*case,**kwargs)
    assert got==expected and "POSTING UNVERIFIED" in text and reason in text,(label,got,text)
    count+=1
    print("OK",label)

def edit(lines,a,b):
    assert any(a in l for l in lines), a
    lines[:]=[l.replace(a,b) for l in lines]

for kind in ("target","stop","fpx"):
    cal("ordinary "+kind,calibration(kind),0)
cal("B4 valid retry",calibration("fpx",31),0)
od,ex,L=calibration("fpx")
ex[0]["Time"]=od[0]["Time"]=h.ticks("2026-12-15 18:30:09.000")
ex[1]["Time"]=od[-1]["Time"]=h.ticks("2026-12-15 18:40:00.500")
edit(L,"18:30:01","18:30:09")
edit(L,"18:40:01","18:40:00")
edit(L,"deadline CT 2026-12-15T18:40:00","deadline CT 2026-12-15T18:40:09")
cal("B3 early FPX after delayed fill",(od,ex,L),reason="scheduled exit request")
for a,b in [("drill deadline CT","omitted"),("drill deadline CT 2026-12-15T18:40:01","drill deadline CT 2026-12-15T18:40:00"),("18:40:01.100 FPX","18:40:00.999 FPX"),("exit wanted: scheduled","exit wanted: unknown")]:
    od,ex,L=calibration("fpx")
    edit(L,a,b)
    cal("B3 "+b,(od,ex,L))
od,ex,L=calibration("fpx")
j=next(i for i,l in enumerate(L) if " execution " in l and " Sell qty " in l)
L[j]=stamp(D+600)+L[j][23:]
cal("B3 observed FPX execution before request",(od,ex,L),reason="FPX request before")
od,ex,L=calibration("fpx")
edit(L,"FPX1_","FPX7_")
od[-1]["Name"]=ex[-1]["Name"]="FPX7_"+SIG
cal("B4 FPX7",(od,ex,L))
od,ex,L=calibration("fpx")
od[-1]["OrderType"]=0
cal("B4 Limit",(od,ex,L),reason="FPX Sell 1 Market")
cal("B4 one second retry",calibration("fpx",1),reason="FPX2 after")
od,ex,L=calibration("fpx",31)
edit(L,"settled, terminal=0","settled, terminal=1")
cal("B4 false refusal",(od,ex,L))
for bad in ("FPX1_"+SIG+" submission  uncertain", "f p x 7 submission uncertain", "FPX2_"+SIG+" returned null, requires terminal acknowledgement and executions"):
    od,ex,L=calibration()
    L.insert(-1,stamp(D+500)+" "+bad)
    cal("B4 malformed or null",(od,ex,L),reason="strict FPX")
for a,b in [("signal "+SIG,"signal other"),("signal  at","signal "+SIG+" at"),("execution fees 0","execution fees 1")]:
    od,ex,L=calibration()
    edit(L,a,b)
    cal("B5 "+b,(od,ex,L))
od,ex,L=calibration()
j=next(i for i,l in enumerate(L) if " Sell qty " in l)
L.insert(j,L.pop(-2))
cal("B5 booking before observation",(od,ex,L),reason="cash and booked close")
od,ex,L=calibration()
ex[1]["Commission"]=1
cal("B5 unreported database commission",(od,ex,L),reason="every observation agrees")
ex[0]["Commission"]=-1
cal("B5 offsetting commissions",(od,ex,L))
od,ex,L=calibration()
fault=stamp(D+1300)+" additional safety fault: late"
cal("B6 missing pin",(od,ex,L),accepted="__STOP_PIN__")
cal("B6 changed pin",(od,ex,L),accepted=pin(L[:-1]))
cal("B6 appended fault",(od,ex,L+[fault]),accepted=pin(L))
cal("B6 repinned nonfinal stop",(od,ex,L+[fault]),reason="still final")
cal("B6 append in second view",(od,ex,L),late=fault,reason="unchanged through second")
for scenario in ("valid","wrong signal","early booking","missing observations"):
    logs=calibration()[2]
    logs=[l.replace(h.ACC,"DEMO") for l in logs]
    if scenario=="missing observations": logs=[l for l in logs if " execution " not in l or "execution fees" in l]
    if scenario=="wrong signal":
        edit(logs,"signal "+SIG,"signal other")
    if scenario=="early booking":
        j=next(i for i,l in enumerate(logs) if " Sell qty " in l)
        logs.insert(j,logs.pop(-2))
    se("B5 active "+scenario,sample(logs[:-1],D+300,marked=True,held=True),["cal_done","--run",R3],0 if scenario=="valid" else 1)
    stop_time=int(datetime.fromisoformat(logs[-1][:23]).timestamp())
    se("B5 stopped "+scenario,sample(logs,stop_time+15,marked=True,held=True,frozen=stop_time-1),
       ["stopped","--run",R3,"--route","r3","--expect-recovery","True"],0 if scenario=="valid" else 3)
print(count,"cases passed")
