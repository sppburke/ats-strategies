"""Replay all old inputs against current tools in disposable copies. Save verdicts, including differences."""
from common import *
out=ROOT/'tests_i118/results'
with tempfile.TemporaryDirectory(dir=ROOT/'.tmp') as tmp:
    work=Path(tmp)
    (work/'.tmp').mkdir()
    for folder in ('harness','tests_1216','tests_i111','tests_i116','tools'):
        shutil.copytree(ROOT/folder,work/folder,ignore=shutil.ignore_patterns('results','cal_evidence','20??-??-??','rc107_*'))
    old=work/'tests_i111'
    def run(prog,name):
        r=subprocess.run([sys.executable,prog],text=True,capture_output=True,env=dict(os.environ,TMPDIR=str(work/'.tmp')))
        (out/(name+'.txt')).write_text(r.stdout+r.stderr)
        assert r.returncode==0,r.stderr[-800:]
        print(name,r.stdout.splitlines()[-1:])
    path=old/'replay.py'
    path.write_text('\n'.join(line for line in path.read_text().splitlines() if not line.startswith(('assert "TOTAL','assert "cases','print("v35_'))))
    run(path,'legacy')
    for f in (old/'results').glob('*.txt'):
        shutil.copy(f,out)
    for label in ('unchanged','adapted'):
        raw=(old/'test_findings.py').read_text()
        if label=='adapted':
            raw=raw.replace('from fixtures import *','from common import *\ncalibration = full\nL3=upgrade(L3)').replace('"v35"','BUILD')
            raw=raw.replace('stopped+["--route","emergency"]','stopped+["--route","emergency","--drill","18:30"]')
        raw=raw.replace('assert p.returncode==want and "VERDICT" in p.stdout, (label,p.stdout,p.stderr)',
                        'if p.returncode!=want: print("CHANGE",label,want,p.returncode)')
        raw=raw.replace('assert got==expected and "POSTING UNVERIFIED" in text and reason in text,(label,got,text)',
                        'if got!=expected: print("CHANGE",label,expected,got)')
        raw=raw.replace('print("OK",label)','').replace('cases passed','cases replayed')
        path=(old if label=='unchanged' else work/'tests_i116')/'again.py'
        path.write_text(raw)
        run(path,label+'_findings')
    for name in ('unchanged_se','v35_se','unchanged_rc','v35_rc','unchanged_t113','unchanged_runs','v35_runs','unchanged_findings','adapted_findings'):
        p=out/(name+'.txt')
        print(name,p.read_text().splitlines()[-1])
        prev=(ROOT/'tests_i116/results'/p.name).read_text().splitlines()
        for l in p.read_text().splitlines():
            if l.startswith(('BAD','CHANGE')) and l.split('got ')[0] not in [a.split('got ')[0] for a in prev if a.startswith(('BAD','CHANGE'))]:
                print('new difference',l[:125])
