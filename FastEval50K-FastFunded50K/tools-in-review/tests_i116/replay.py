"""Retain historical inputs. Work in an isolated directory with a snapshot of the current tools."""
from common import *
out=ROOT/'tests_i116/results'
with tempfile.TemporaryDirectory(dir=ROOT/'.tmp') as d:
    work=Path(d)
    (work/'.tmp').mkdir()
    for folder in ('harness','tests_1216','tests_i111','tests_i116','tools'):
        shutil.copytree(ROOT/folder,work/folder,ignore=shutil.ignore_patterns('results','cal_evidence','20??-??-??','rc107_*'))
    def run(name,prog):
        result=subprocess.run([sys.executable,prog],capture_output=True,text=True,env=dict(os.environ,TMPDIR=str(work/'.tmp')))
        (out/(name+'.txt')).write_text(result.stdout+result.stderr)
        print(name,result.stdout.splitlines()[-1:] or result.stderr[-180:],flush=True)
        if result.returncode: raise RuntimeError(result.stderr[-550:])
    old=work/'tests_i111'
    replay=(old/'replay.py').read_text().replace('assert "cases 26, as intended 26"', 'assert "cases 26, as intended 23"')
    replay=replay.replace('print("v35_rc 26/26 (B5 changes the expected offsetting commission verdict)")',
                          'print("v35_rc 23/26, three incomplete histories rejected")')
    (old/'recheck.py').write_text(replay)
    run('replay',old/'recheck.py')
    for txt in (old/'results').glob('*.txt'):
        shutil.copy(txt,out)
    findings=(old/'test_findings.py').read_text()
    findings=findings.replace('from fixtures import *','from common import *\ncalibration = full\nL3=upgrade(L3)').replace('"v35"','BUILD')
    findings=findings.replace('stopped+["--route","emergency"]','stopped+["--route","emergency","--drill","18:30"]')
    # Exercise the corresponding unadapted inputs and retain every changed label.
    raw=(old/'test_findings.py').read_text()
    raw=raw.replace('assert p.returncode==want and "VERDICT" in p.stdout, (label,p.stdout,p.stderr)',
                    'if p.returncode!=want: print("CHANGE",label,want,p.returncode)')
    raw=raw.replace('assert got==expected and "POSTING UNVERIFIED" in text and reason in text,(label,got,text)',
                    'if got!=expected: print("CHANGE",label,expected,got)')
    raw=raw.replace('print("OK",label)','').replace('cases passed','cases replayed')
    (old/'unchanged_findings.py').write_text(raw)
    run('unchanged_findings',old/'unchanged_findings.py')
    (work/'tests_i116/adapted.py').write_text(findings)
    run('adapted_findings',work/'tests_i116/adapted.py')
