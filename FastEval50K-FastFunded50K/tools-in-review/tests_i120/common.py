"""Only synthetic Simulation state and transports, in a private tree."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
exec((ROOT/'tests_i118/common.py').read_text())
from types import SimpleNamespace as Obj
import contextlib,sqlite3,io
HERE=ROOT/'tests_i120'
T=D-4590


def states(build):
    first=session(s.pre(R1,build=build))
    marked=first+[stamp(T)+' HOLD: manual recovery, all authored order actions disabled until restart (no new entries until restart)',
                  stamp(T)+' MANUAL ON UTC '+utc(T)+r' C:\x\FastEval50K\DEMO.manual, run='+R1+', HOLD, no authored orders until reconciliation and restart']
    stop1=marked+s.stop(R1,'17:20:00')
    second=stop1+session(s.pre(R2,build=build,ts='17:30:00'))
    stop2=second+s.stop(R2,'17:40:00')
    return [(first,T-60),(first,T-30),(marked,T+20),(marked,T+40),(stop1,T+480),
            (second,D-3500),(second,D-3300),(second,D-3280),(stop2,D-2900)]


@contextlib.contextmanager
def machine():
    with tempfile.TemporaryDirectory(dir=ROOT/'.tmp') as td:
        d=Path(td)
        home=Path(h.build_home(*h.base_rows(),h.record(True),[]))
        shutil.move(home,d/'home')
        tools=d/'tools'
        shutil.copytree(H,tools,ignore=shutil.ignore_patterns('*.before*','cal_evidence','20??-??-??'))
        (d/'mask.py').write_text('import sys\nsys.stdout.write(sys.stdin.read())\n')
        (d/'guard').write_text('exit 1')
        for tool,kind in [('run','ps'),('job','job')]:
            (d/(tool+'.sh')).write_text(f'exec python3 "{HERE}/machine.py" {kind} "$@"\n')
        box=tools/'box_ps.sh'
        box.write_text(box.read_text().replace('T=$S/a7','T='+td).replace('/mnt/data/orderflox-research/playback/mask.py',td+'/mask.py'))
        env=dict(os.environ,TZ='America/Chicago',TMPDIR=td,HOME=td+'/home',CAL_GUARD=td+'/guard',
                 CAL_JOB=td+'/job.sh',CAL_MASK=td+'/mask.py',CAL_EVIDENCE=td,MOCK=td,PYTHONDONTWRITEBYTECODE='1')
        yield d,tools,env
