"""Replay the path-only kits, then project their synthetic inputs onto the v35 evidence contract in memory."""
import builtins, contextlib, io, subprocess
from fixtures import *

out=ROOT/"tests_i111/results"
out.mkdir(exist_ok=True)
cases=ROOT/".tmp/se_cases"
cases.mkdir(parents=True,exist_ok=True)
os.environ["TMPDIR"]=str(ROOT/".tmp")
def run(label,path,*args):
    result=subprocess.run([sys.executable,path,*args],capture_output=True,text=True,check=True)
    (out/(label+".txt")).write_text(result.stdout)
    print(label,result.stdout.splitlines()[-1])
    return result.stdout

run("unchanged_rc",ROOT/"harness/rc107/harness.py")
assert "new: 6 of 6" in run("unchanged_t113",ROOT/"harness/rc107/t113.py")
run("unchanged_se",ROOT/"tests_1216/se_conn_run.py")
assert "31, as intended 31" in run("unchanged_runs",ROOT/"harness/se113/rc_test.py",cases,H/"runs_check.py")
kit=ROOT/"tests_1216/se_conn_run.py"
def renamed(path):
    text=Path(path).read_text().replace("FastPass50K","FastEval50K").replace("v29","v35")
    if Path(path).name == "gen.py":
        # The older trade() stub skips straight from submission to booking.
        idx=text.index('            "2026-12-15 18:34:00.000 cash expected')
        text=text[:idx]+'''            "2026-12-15 18:30:01.050 execution 747786120101_1 order 747786120101 %s Buy qty 1 price 25900.25 signal  at 2026-12-15T18:30:01.0000000 commission 0" % sig,
            "2026-12-15 18:34:00.000 execution 747786120107_1 order 747786120107 %s Sell qty 1 price 25920.25 signal %s at 2026-12-15T18:34:00.0000000 commission 0" % (closer,sig),
'''+text[idx:]
    return text
def open_fixture(path,*a,**kw):
    if Path(path).name in ("gen.py","new_cases.py"):
        return io.StringIO(renamed(path))
    return builtins.open(path,*a,**kw)
# The generator executes new_cases with its own globals.
driver=renamed(kit).replace('g = {"__name__"', 'g = {"open":open_fixture, "__name__"')
with (out/"v35_se.txt").open("w") as buf,contextlib.redirect_stdout(buf):
    exec(driver,{"__file__":str(kit),"open":open_fixture,"open_fixture":open_fixture})
assert "TOTAL cases 307, as intended 307" in (out/"v35_se.txt").read_text()
print("v35_se 307/307")
run("v35_runs",ROOT/"harness/se113/rc_test.py",cases,H/"runs_check.py")
# Keep each adverse mutation. Supply the missing stopped digest, deadline and FPX callbacks.
original=h.run_case
def migrated(name,mode,od,ex,rec,log,cash,want,**kwargs):
    if mode!="CAL":
        return original(name,mode,od,ex,rec,log,cash,want,**kwargs)
    lines=[l.replace("FastPass50K v30","FastEval50K v35") for l in log]
    timed=any(r["Name"].startswith("FPX1") for r in od)
    if timed:
        lines=[l.replace("18:40:00","18:40:01") if " submitting " not in l else l for l in lines]
        lines=[l.replace("18:40:01.20","18:40:01.70") for l in lines]
        od=[dict(r,Time=r["Time"]+10000000) if r["Time"]==h.ticks("2026-12-15 18:40:00.500") else r for r in od]
        ex=[dict(r,Time=r["Time"]+10000000) if r["Time"]==h.ticks("2026-12-15 18:40:00.500") else r for r in ex]
    idx=next((i+1 for i,l in enumerate(lines) if " Buy qty " in l),len(lines)-1)
    lines.insert(idx,"2026-12-15 18:30:01.055 drill deadline CT 2026-12-15T18:40:01")
    if timed:
        ref=calibration("fpx")[2]
        for token,at in [("exit wanted:",idx+1),("order 747786120110 FPX",idx+3),("settled, terminal=",idx+5)]:
            lines.insert(at,next(l for l in ref if token in l))
    def project(path,*a,**kw):
        if str(path)==h.SRC:
            return io.StringIO(Path(path).read_text().replace("__STOP_PIN__",pin(lines)))
        return builtins.open(path,*a,**kw)
    def rename(orders,executions):
        for o in orders:
            if o["ID"] not in h.C["BASE_ORDERS"]: o["Strategy"]="FastEval50K"
    h.open=project
    try:
        if "offsetting commissions" in name: want="NOT"  # B5 explicitly reverses this old assertion
        return original(name,mode,od,ex,rec,lines,cash,want,tab_override=rename,**kwargs)
    finally:
        del h.open
src=Path(h.__file__).read_text().split('if __name__ == "__main__":')[1]
with (out/"v35_rc.txt").open("w") as buf,contextlib.redirect_stdout(buf):
    exec("if True:"+src,dict(vars(h),run_case=migrated))
assert "cases 26, as intended 26" in (out/"v35_rc.txt").read_text()
print("v35_rc 26/26 (B5 changes the expected offsetting commission verdict)")
