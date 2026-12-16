"""Replay original suites in a private tree, preserving all earlier inputs and reports."""
from pathlib import Path
import os,sys,shutil,subprocess,tempfile
root = Path(__file__).resolve().parents[1]
out = root/'tests_i120/results'
with tempfile.TemporaryDirectory(dir=root/'.tmp') as name:
    work = Path(name)
    for part in ('tools','tests_i118','tests_i116','tests_i111','tests_1216','harness','v37','v36'):
        shutil.copytree(root/part,work/part,ignore=shutil.ignore_patterns('cal_evidence','rc107_*','20??-??-??'))
    (work/'.tmp').mkdir()
    old=work/'tests_i118'
    env=dict(os.environ,TZ='America/Chicago',TMPDIR=str(work/'.tmp'),PYTHONDONTWRITEBYTECODE='1')
    for test in ('install','events','final','flat','replay'):
        program=old/('replay.py' if test=='replay' else 'test_'+test+'.py')
        result=subprocess.run([sys.executable,program],cwd=work,capture_output=True,text=True,env=env)
        log=(result.stdout+result.stderr).replace(str(work),'WORK')
        (out/(test+'.txt')).write_text(log)
        if test=='events':
            # The old bare FLAT snippet predates the A/scheduled distinction.
            assert result.returncode and 'missing stopped FLAT authority' in log,log
            print('I118 unbound stopped FLAT rejected. Replaying with the scheduled flag.')
            fixture=work/'tests_i116/test_events.py'
            before=fixture.read_text()
            assert before.count("replace('__MODE__','FLAT')")==1
            fixture.write_text(before.replace("replace('__MODE__','FLAT')",
                """replace('__MODE__','FLAT').replace('FLAT_PROOF = None','FLAT_PROOF = "scheduled"')"""))
            rerun=subprocess.run([sys.executable,program],cwd=work,capture_output=True,text=True,env=env)
            fixture.write_text(before)
            (out/'events_scheduled.txt').write_text((rerun.stdout+rerun.stderr).replace(str(work),'WORK'))
            assert rerun.returncode==0,rerun.stderr[-1300:]
            assert rerun.stdout==(root/'tests_i118/results/events.txt').read_text()
            print('scheduled events PASS',flush=True)
        elif test=='flat':
            # The unmodified I118 copy omits all new reader and evidence modules.
            assert result.returncode and 'flat_proof.py' in log,log
            print('I118 old flat harness stops at first read, updated fixture in test_flat.py')
        else:
            assert result.returncode==0,log[-1300:]
            print(test,'PASS',flush=True)
    for pattern in ('unchanged*','v35*','legacy*','adapted*'):
        for file in (old/'results').glob(pattern):
            shutil.copy(file,out)
