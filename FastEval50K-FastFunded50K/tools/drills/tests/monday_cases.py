"""Exercise the actual PRE, Monday admission, and locked HOLD gates using private local evidence."""
from datetime import datetime
from pathlib import Path
import contextlib
import io
import json
import os
import runpy
import subprocess
import sys
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
D = HERE.parent
sys.path.insert(0, str(D))
import baseline
sys.path.insert(0, str(HERE))
import dec17
try:
    import monday
except ModuleNotFoundError:
    monday = None  # The original kit has no receipt writer. Replay the same inputs at its public gates.

DATE = "2026-12-21"
DAY = "2026-12-22"
REQ = "2026-12-22T00:45:30Z"
ENV = dict(EVENING=DATE, DAY=DAY, DRILL_KIND="D2", PREV_ROUTE="post_drill", PREV_RUN="R3abc",
           BUILD="v45", MVID=dec17.MODULE, H="fixture", DH="fixture",
           DRILL="20:00", DRILL_SIDE="1", HOLD_MIN="10", START_BY="19:54:30", PACE_UNTIL="19:57",
           WINDOW_OPEN="19:59:30", ENTRY_LATEST="20:03:00", EXIT_LATEST="20:15:00", END_BY="20:30:00",
           AUTO_HANDOFF_OPEN="yes", CUT_DURATION_SEC="60", RESTART_DOWN_SEC="30",
           FAULT_AFTER_SEC="90", FAULT_MAX_SEC="600", PRE_FLOOR="-1874.50", START_BALANCE="50565.08",
           PRE_CASH="50690.58", PRE_MODEL_PROFIT="120", PRE_CONFIRMED_PROFIT="125.50", PRE_DAY_PNL="0",
           BASE_EXEC="5", VERIFIED_RT="1.88", CASH_ONLY="0.94", COST="2.00")


def write_env(root, **changes):
    (root/"drill.env").write_text("".join(f"{k}={v}\n" for k,v in dict(ENV, **changes).items()))


def dump(path, data):
    path.write_text(json.dumps(data))


def invoke(fn, *args):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            fn(*args)
    except (ValueError, KeyError, OSError, TypeError):
        return False
    return True


def first(root, snap):
    source = root/"pre.raw"
    source.write_text("BASELINE_JSON: "+json.dumps(snap)+"\n")
    return invoke(baseline.main, root, "first", [str(source)])


def boundary(td, pre, change):
    root = Path(td)
    write_env(root, DRILL_KIND="D1", PREV_ROUTE="ordinary")
    snap = dict(pre, lastEod=DATE)
    if change != "missing":
        dump(root/"history.before.json", snap)
    if change in ("cash", "start", "floor", "modelProfit", "confirmedProfit", "dayPnl"):
        snap[change] = float(snap[change]) + .01
    elif change == "lastEod":
        snap[change] = DAY
    elif change in ("order_ids", "exec_ids"):
        snap[change] = snap[change][:-1]
    elif change == "manual_ids":
        snap[change] = {"900001":"900001_1"}
    elif change == "equivalent":
        snap.update(start=50565.08, cash="50690.5800001", dayPnl=0)
    elif change in ("order_terms", "exec_terms"):
        snap[change] = {}
    result = first(root, snap)
    return result == (change=="equivalent") == (root/"pre_first.json").exists(), result



def retained(pre, d1=False):
    """Keep the 9/5 archive and actual R3. Append a distinct ordinary pair and optionally D1."""
    data = json.loads(json.dumps(pre))
    orders, fills = dec17.inventory()
    for batch in range(2+int(d1)):
        names = {}
        if batch:
            prefix = "80000" if batch==1 else "90000"
            names = {row[0]:prefix+str(i+1) for i,row in enumerate(orders)}
            names[orders[0][1]] = "FPL1_"+str(batch)*32
            names[orders[0][0]+"_1"] = prefix+"1_1"
            names[orders[1][0]+"_1"] = prefix+"2_1"
        shift = (0,3,4)[batch]*86400*10_000_000
        for row in orders:
            terms = [names.get(field,field) for field in row[1:]]
            terms[9] += shift
            data["order_terms"][names.get(row[0],row[0])] = terms
        for fill in fills:
            values = [names.get(value,value) for value in fill]
            values[0] += shift
            data["exec_terms"][values[9]] = values[:9]+values[10:]
    data.update(exec_ids=sorted(data["exec_terms"]),order_ids=sorted(data["order_terms"]))
    return data


def d1_route(td, pre, defect):
    root = Path(td)/"run_D1_20261221"
    root.mkdir()
    snap = dict(retained(pre),lastEod=DATE)
    dump(root/"history.before.json",snap)
    env = dict(DRILL_KIND="D1", PREV_ROUTE="ordinary", PREV_RUN="c"*32, FAULT_MAX_SEC="180", DRILL="18:30",
               START_BY="18:24:30", PACE_UNTIL="18:27", WINDOW_OPEN="18:29:30", ENTRY_LATEST="18:33:00",
               EXIT_LATEST="18:45:00", END_BY="19:00:00", BASE_EXEC="9", PRE_MODEL_PROFIT="125.5")
    if defect=="ordinary drift":
        snap["order_terms"]["800002"][8] += .25
    if defect=="seed":
        (Path(td)/"install_fe/10_seed_output_verified.txt").write_text("stale\n")
    env.update({"module":dict(MVID="c"+dec17.MODULE[1:]),"build":dict(BUILD="v44"),
                "wrong date":dict(DAY=DATE),"count":dict(BASE_EXEC="7"),"route":dict(PREV_ROUTE="r2"),
                "fees":dict(CASH_ONLY="1.99"),"cost":dict(COST="2.01")}.get(defect,{}))
    write_env(root, **env)
    success = first(root, snap) and invoke(baseline.main,root,"validate",[])
    if success:
        config = baseline.load_env(root/"drill.env")
        success = invoke(baseline.main,root,"setup",[config[key] for key in baseline.ROW])
    if success:
        rolled = baseline.rolled(snap,DAY)
        (root/"pre.raw").write_text("BASELINE_JSON: "+json.dumps(rolled)+"\n")
        success = invoke(baseline.main,root,"second",[str(root/"pre.raw")])
    return success == (defect=="valid"), success

def fixture(td, pre, rec, held):
    d1 = Path(td)/"run_D1_20261221"
    d2 = Path(td)/"run_D2_20261221"
    d1.mkdir()
    d2.mkdir()
    write_env(d1, DRILL_KIND="D1", PREV_ROUTE="ordinary", FAULT_MAX_SEC="180")
    write_env(d2, BASE_EXEC="11")
    hist = dict(retained(pre,True), lastEod=DAY)
    rec = {k:(DAY if k.endswith("Date") and v or k=="lastEod" else v) for k,v in rec.items() if k!="account"}
    dump(d1/"replacement.json", rec)
    dump(d1/"history.json", hist)
    dump(d2/"history.before.json", hist)
    dump(d2/"pre_first.json", hist)
    (d1/"reconcile_POST.fixture").write_text("REPLACEMENT_JSON: "+json.dumps(rec)+"\nHISTORY_JSON: "+json.dumps(hist)+
                                            "\nfee_check_ok=True\nRESULT: RECONCILED\n[exit 0]\n")
    (d1/"installed.state").write_text("hb1.run=R3abc\nhb2.run=R3abc\nrecords=1\nrecmeta.lines=17\nrecmeta.accountLines=1\nrecmeta.accountMatchesStem=True\n"+
                                      "".join(f"rec.{k}={v}\n" for k,v in rec.items()))
    end = "D1_OPEN_HELD" if held else "D1_FLAT"
    hold = dict(code="D1_OPEN_HANDOFF",state="completed",request_utc=REQ) if held else None
    st = dict(kind="D1",evening=DATE,run="R3abc",end=end+": verified",hold=hold,ack=held,
              entry=dict(id="900001_1"),legs=dict(stop="900002",target="900003"),fault_valid=True,
              start_ok=True,recon_ok=True,baseline_ok=True,post_tf_ok=True,check_ok=True,qualified_outcome="D1",fault_started="18:32:00",fault_ended="18:33:10",
              outage_pair=[DATE+"T18:32:10",DATE+"T18:32:17"],down=DATE+"T18:32:03",
              exit=None if held else dict(time="12/21/2026 06:35:00 PM"))
    dump(d1/"state.json",st)
    for f,k,t in (("fault_started","disconnect","32:00"),("cut_start","disconnected","32:03"),
                  ("cut_verified","duration","33:04"),("fault_ended","reconnect","33:10")):
        (d1/(f+".txt")).write_text(f"utc={DAY}T00:{t}Z\nkind=D1_{k}\nrun=R3abc\nevening={DATE}\n")
    if held:
        (d1/"hold.request").write_text(REQ+"\n")
        dump(d1/"handoff.json",dict(run="R3abc",route="owner",exclusive=True,verified=True,authorized_ct=DATE+"T18:46:00"))
        (d1/"release.private").write_text("removed: DEMO.manual while holding the instance lock | heartbeat still since 2026-12-21T19:00:00 | gate kept: True | lock kept: True\n")
    (d1/"d1_off_result.txt").write_text("command exit 0\nSESSION OFF OK: d1\n")
    (d1/"d1_remove_check.txt").write_text("command exit 0\nDEMO FastEval50K rows: 0 | rows 270\nenabled accounts: []\n[exit 0]\n")
    (d1/"charts.restored").write_text("CHARTS RESTORED OK\n")
    (d1/"post_summary.txt").write_text(f"drill post checks (D1) {DATE} 19:01:00 CT, run R3abc, watch end: {end}, hold: "+
        ("D1_OPEN_HANDOFF" if held else "-")+"\nPOST reconciliation: RECONCILED\nRESULT: ALL CHECKS PASSED\n")
    verdicts = [f"D1-{i}=PASS" for i in range(11)]
    if monday:
        with patch.object(monday, "now_ct", return_value=datetime.fromisoformat(DATE+"T19:13:00")):
            monday.complete(d1,verdicts)
        with patch.object(monday, "now_ct", return_value=datetime.fromisoformat(DATE+"T19:14:59")):
            monday.admission(d2,start=True)
        for path in (d1/"d1_complete.json", d2/"d2_start.json"):
            path.chmod(0o600)
    else:
        dump(d1/"d1_complete.json",dict(verdicts=dict(v.split("=") for v in verdicts),completed_ct=DATE+"T19:13:00"))
        dump(d2/"d2_start.json",dict(started_ct=DATE+"T19:14:59"))
    return d1,d2,hist


def check_monday(td, pre, rec, change, extra):
    d1,d2,hist = fixture(td,pre,rec,extra)
    def alter(path, **values):
        dump(path,dict(baseline.read(path),**values))
    if change == "late completion":
        alter(d1/"d1_complete.json",completed_ct=DATE+"T19:15:01")
    elif change == "incomplete verdicts":
        data = baseline.read(d1/"d1_complete.json")
        del data["verdicts"]["D1-9"]
        dump(d1/"d1_complete.json",data)
    elif change in ("late start","cutoff","before settlement","wrong evening"):
        stamp = {"late start":DATE+"T19:15:01","cutoff":DATE+"T19:15:00","before settlement":DATE+"T19:12:00",
                 "wrong evening":"2026-12-20T19:14:00"}[change]
        alter(d2/"d2_start.json",started_ct=stamp)
    elif change == "defer":
        (d1/"bracket").mkdir()
        (d1/"bracket/defer_d2").touch()
    elif change == "wrong predecessor":
        write_env(d2,PREV_RUN="other",BASE_EXEC="11")
    elif change == "old build":
        write_env(d2,BUILD="v44",BASE_EXEC="11")
    elif change == "module":
        write_env(d2,MVID="f"+dec17.MODULE[1:],BASE_EXEC="11")
    elif change == "D1 module":
        write_env(d1,DRILL_KIND="D1",PREV_ROUTE="ordinary",MVID="f"+dec17.MODULE[1:])
    elif change == "no start":
        (d2/"d2_start.json").unlink()
    elif change == "restore failure":
        (d1/"charts.failed").touch()
    elif change == "installed drift":
        state = d1/"installed.state"
        state.write_text(state.read_text().replace("rec.modelProfit=120","rec.modelProfit=121"))
    elif change == "copied drift":
        hist["floor"] = -1900.
        dump(d2/"history.before.json",hist)
    elif change == "installed run":
        state = d1/"installed.state"
        state.write_text(state.read_text().replace("hb1.run=R3abc","hb1.run=unrelated"))
    elif change == "PRE drift":
        hist["dayPnl"] = 8.
    elif "." in change:
        (d1/change).unlink()
    clock = patch.object(monday, "now_ct", return_value=datetime.fromisoformat(DATE+"T20:00:00")) if monday else contextlib.nullcontext()
    with clock:
        if extra:
            # Rename only the two input paths in a disposable copy of the real checker.
            env = dict(os.environ,DRILL_TEST_MODE="offline",TD=td,D=str(D))
            subprocess.run(["bash",HERE/"stub_hold_path.sh"],env=env,check=True)
            check = runpy.run_path(str(Path(td)/"hold-kit/hold_request.py"))["check"]
            (d2/"allowance.fixture").write_text(f"authorize_extra_hold=D2 {DATE} {REQ}\n")
            decision = d2/"decision.fixture"
            if change != "missing decision":
                decision.write_text("2026-12-16 Pre-authorize one more\n" + ("\n" if change=="wrong decision" else ""))
            if change == "decision symlink":
                decision.rename(d2/"other")
                decision.symlink_to("other")
            ok = invoke(check,d2,"D2",DATE,"2026-12-22T02:05:00Z")
            if ok:
                assert not invoke(check,d2,"D2",DATE,"2026-12-22T02:05:01Z")
            return ok == (change=="valid") == (d2/"hold.request").exists(), ok
        if change in ("PRE drift","copied drift","valid PRE"):
            (d2/"pre_first.json").unlink()
            ok = first(d2,hist)
        else:
            ok = invoke(baseline.main,d2,"validate",[])
        return ok == (change in ("valid","valid PRE")), ok


def run(register, pre, rec):
    def test(label, fn):
        def isolated(folder):
            install = Path(folder)/"install_fe"
            dec17.install(install)
            with patch.object(baseline, "INSTALL", install, create=True):
                return fn(folder)
        register(label, isolated)

    for change in ("valid","ordinary drift","build","module","seed","route","wrong date","count","fees","cost"):
        test("Monday v45 D1 PRE with retained ordinary history "+change,lambda td:d1_route(td,pre,change))
    for change in ("cash","start","floor","confirmedProfit","modelProfit","dayPnl","lastEod","order_ids","exec_ids",
                   "order_terms","exec_terms","manual_ids","missing","equivalent"):
        test("before rolling "+change, lambda td:boundary(td,pre,change))
    for change in ("valid","valid PRE","old build","module","D1 module","d1_complete.json","late completion","incomplete verdicts","no start",
                   "late start","cutoff","before settlement","wrong evening","wrong predecessor","defer","charts.restored",
                   "installed drift","installed run","restore failure","copied drift","PRE drift"):
        test("D2 admission "+change,lambda td:check_monday(td,pre,rec,change,False))
    for change in ("valid","D1 module","late start","missing decision","wrong decision","decision symlink","release.private","post_summary.txt",
                   "d1_complete.json","installed.state","d1_remove_check.txt","charts.restored","reconcile_POST.fixture"):
        test("extra HOLD "+change, lambda td:check_monday(td,pre,rec,change,True))
