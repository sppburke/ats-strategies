"""Synthetic v35 receipts. Reuse the original database, tabs and state builders verbatim."""
from pathlib import Path
import hashlib, sys, os, json, tempfile, types, contextlib, io
from datetime import datetime, timedelta

ROOT = Path(__file__).resolve().parents[1]
H = ROOT/"tools"
sys.path.insert(0,str(ROOT/"harness/rc107"))
import harness as h
gen = ROOT/"harness/se113/gen.py"
s = types.ModuleType("synthetic")
s.__file__ = str(gen)
exec(gen.read_text().split("A = []")[0].replace("FastPass50K", "FastEval50K").replace("v29","v35"),s.__dict__)
R1,R2,R3 = "1"*32, "2"*32, h.RUN
SIG, DAY, G = h.SIG,h.DAY,s.G
D = int(datetime(2026,12,15,18,30).timestamp())
AUD = "2026-12-15T23:32:00Z"
L2 = s.pre(R1)+s.stop(R1,"17:20:00")+s.pre(R2,ts="17:30:00")+s.stop(R2,"17:40:00")
L3 = L2+s.pre(R3,drill="18:30",ts="18:10:00")

def stamp(t):
    return datetime.fromtimestamp(t).strftime("%Y-%m-%d %H:%M:%S.000")

def utc(t):
    return datetime.utcfromtimestamp(t).strftime("%Y-%m-%dT%H:%M:%S.0000000Z")

def pin(lines):
    raw = ("\n".join(lines)+"\n").encode()
    return f"{len(lines)}:{hashlib.sha256(raw).hexdigest()}"

def sample(logs,now,run=R3,manual=False,marked=False,held=False,frozen=None):
    flags = ("True",str(held),str(manual),"True","True",str(marked))
    hb = lambda t:s.hb(run,utc(t),utc(t),flags)
    rec = s.rec("RECOVERY","1",SIG,DAY) if marked else s.rec()
    return s.sample(rec,hb(frozen or now-8),hb(frozen or now-1),logs,utc(now-7),utc(now),int(manual)).replace("5e"*32,pin(logs).split(":")[1])

def account(od,ex,cash=50565.08,pos=False):
    bo,bx=h.base_rows()
    rows=[{"Quantity":"1","Side":"Long","Instrument":"MNQ MAR27","Account display name":h.ACC}] if pos else []
    view=h.view_from(bo+od,bx+ex,cash,rows)
    for o in view["Orders"]["rows"][len(bo):]:
        o["Strategy"]="FastEval50K"
        if pos and o["Action"]=="Sell": o.update(State="Working", Filled="0", **{"Avg. price":"0"})
    return {k:v["rows"] for k,v in view.items()}

def calibration(kind="target",retry=0):
    xt = ("18:40:%02d.500"%(1+retry)) if kind=="fpx" else "18:34:00.000"
    od,ex,xp,name = h.cal_rows(kind,exit_t="2026-12-15 "+xt)
    event=h.log_lines(name,xp,exit_hms=xt,xo=ex[-1]["OrderId"])
    logs=[l.replace("DEMO ",h.ACC+" ") for l in L3]+event[6:10]
    logs+=["2026-12-15 18:30:01.055 drill deadline CT 2026-12-15T18:40:01",
           "2026-12-15 18:30:02.100 stop coverage 1/1, targets 1, protected"]
    if kind=="fpx":
        logs+=["2026-12-15 18:40:01.000 exit wanted: scheduled CT deadline 2026-12-15T18:40:01"]
        def attempt(n,oid,ss,filled):
            t = "2026-12-15 18:40:%02d." % ss
            label=f"FPX{n}_"+SIG
            state="Filled" if filled else "Cancelled"
            logs.extend([t+"100 "+label+" returned order "+oid,
                         t+f"500 order {oid} {label} ({SIG}) Sell {state} qty 1 filled {filled} stop 0 limit 0 error NoError  OCO  at "+t.replace(" ","T")+"5000000"])
            if not filled: logs.append(t+"501 "+label+" refused, no retry for 30 seconds")
            logs.append(t+"610 "+label+f" settled, terminal={filled} executed={filled}")
        if retry:
            od.append(dict(od[-1],OrderId="747786120113",Time=h.ticks("2026-12-15 18:40:01.500"),OrderState=1,Filled=0,AvgFillPrice=0.0))
            od[-2]["Name"]=ex[-1]["Name"]="FPX2_"+SIG
            event=[l.replace("FPX1_", "FPX2_") for l in event]
            attempt(1,"747786120113",1,0)
        attempt(1+bool(retry),"747786120110",1+retry,1)
    logs+=event[10:]
    if kind=="fpx": logs=[l.replace(xt[:8]+".20",xt[:8]+".70") for l in logs]
    if kind=="fpx":
        # A synchronous execution observation precedes settlement.
        i=next(i for i,l in enumerate(logs) if " settled, terminal=1" in l)
        logs[i:i+2]=logs[i:i+2][::-1]
    return od,ex,logs

def evaluate(od,ex,logs,accepted=None,late=None,source=None):
    bo,bx=h.base_rows()
    home=h.build_home(bo+od,bx+ex,h.record(),logs)
    src=(source or (H/"demo_reconcile2.py").read_text()).replace("__MODE__","CAL").replace("__DAY__",DAY).replace("__RUN__",R3).replace("__STOP_PIN__",accepted or pin(logs))
    for m in ("ntui","win32gui","pywinauto","pywinauto.controls","pywinauto.controls.uiawrapper","pywinauto.uia_element_info"):
        sys.modules[m]=types.ModuleType(m)
    sys.modules["pywinauto.controls.uiawrapper"].UIAWrapper=object
    sys.modules["pywinauto.uia_element_info"].UIAElementInfo=object
    import shutil
    saved=os.environ.get("HOME")
    os.environ["HOME"]=home
    buf=io.StringIO()
    try:
        with contextlib.redirect_stdout(buf),contextlib.redirect_stderr(buf):
            ns={"__name__":"fixture"}
            exec(compile(src,"demo_reconcile2.py","exec"),ns)
            def view():
                view.calls+=1
                if late and view.calls==2:
                    with (ns["DOCS"]/"FastEval50K"/(h.ACC+".log")).open("a") as f: print(late,file=f)
                return {k:{"rows":v} for k,v in account(od,ex,round(50565.08+(ex[1]["Price"]-ex[0]["Price"])*2-1.88,2)).items()}
            view.calls=0
            ns["account_view"]=view
            ns["time"]=types.SimpleNamespace(sleep=lambda t:None)
            code=ns["run"]()
    finally:
        os.environ["HOME"]=saved
        shutil.rmtree(home)
    return code,buf.getvalue()
