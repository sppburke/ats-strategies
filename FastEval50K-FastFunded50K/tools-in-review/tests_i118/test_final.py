"""Crash ordering, the guard result code and independent rehearsal admission without any real worker."""
from common import *
from cal_service import Service
from lab_rehearsal import Lab

args=[DAY,'18:30','50565.08',R2,'r2',G,BUILD]
def denies(fn,*args):
    try: fn(*args)
    except ValueError: return
    raise AssertionError(fn)
def offline(d):
    os.environ['CAL_MOCK_DIR']=str(d)
    (d/'clock').write_text(f'{D-1000} 0')
    (d/'findings').mkdir(exist_ok=True)
    obj=Service(args)
    obj.start=lambda *a: (_ for _ in ()).throw(AssertionError('unexpected worker'))
    obj.tick=lambda: None
    return obj
for mode in ('during','pending','before'):
    with tempfile.TemporaryDirectory(dir=ROOT/'.tmp') as folder:
        d=Path(folder)
        s=offline(d)
        s.armed=True
        s.save()
        def record(): return json.loads(s.journal.read_text())
        deliver=s.deliver
        def interrupt():
            journal=record()
            assert journal['complete']=='verified result' and not journal['unresolved']
            assert journal['final']['content']==next(d.glob('*END*.pending')).read_text()
            s.intervention()
            return deliver()
        if mode=='during':
            s.deliver=interrupt
            assert s.finish(0,'verified result')==0 and s.interrupted
        if mode=='pending':
            s.deliver=lambda:False
            assert s.finish(0,'verified result')==4
            pending=record()['final']
            s.lock.close()
            s=offline(d)
            assert s.run()==0 and pending['content']==(s.findings/pending['name']).read_text()
        if mode=='before':
            s.intervention()
            denies(s.finish,0,'verified result')
            assert record()['unresolved'] and 'UNRESOLVED' in record()['pending'] and not list(s.findings.glob('*END*'))
            assert s.finish(3,'service-interrupted')==3 and record()['final']['code']==3
        else:
            assert not s.journal.exists() and len(list(d.glob('20*/closed.json')))==1
        notice,=s.findings.glob('*END*')
        assert ('verified result' in notice.read_text())==(mode!='before')
        s.lock.close()
print('F11 interruption before commit, during END, pending delivery and restart PASS')

with tempfile.TemporaryDirectory(dir=ROOT/'.tmp') as folder:
    d=Path(folder)
    s=offline(d)
    s.stage='B4-B5'
    s.reader=types.SimpleNamespace(ready=lambda _:True,proc=types.SimpleNamespace(returncode=7))
    denies(s.monitor)
    assert s.disputed and not s.reader
    print('F10 completed watch status 7 immediately disputed PASS')
    staged(s.install)
    s.admission()
    for name in ('approved','rehearsed'):
        p=s.install/name
        original=p.read_text()
        p.write_text(original.replace(revision(),'a'*64))
        denies(s.admission)
        if name=='rehearsed':
            for val,over in [('1000000','1890001'),('250000','540001'),('38000','45001'),('41000','54001'),('280000','378001')]:
                p.write_text(original.replace(' '+val+' ',' '+over+' '))
                denies(s.admission)
        p.write_text(original)
    s.mock=False
    denies(s.admission)
    trial=Lab.__new__(Lab)
    trial.__dict__.update(s.__dict__)
    denies(trial.production_paths)
    for p in (s.job,s.guard,s.mask,s.box): p.write_text('fixture '+p.name)
    header='bracket '+'a'*32+' '+'b'*64
    (s.install/'trial').write_text(header+'\n')
    line='ISOLATED-DEMO-ONLY '+header+' '+'/'.join(args)+' '+A11+' '+pin(PREV)+' '+pins.BUILDS[BUILD]+' '+revision()+' '+' '.join(pins.digest(p) for p in (s.job,s.guard,s.mask,s.box))
    (s.install/'lab-authorized').write_text(line+'\n')
    def check(): return trial.approve(A11,pin(PREV),revision())
    denies(check)
    for name in ('approved','rehearsed'): (s.install/name).rename(d/name)
    assert check()==line
    denies(trial.approve,A11,pin(PREV),'e'*64)
    s.box.write_text('changed')
    denies(check)
    (s.install/'trial').write_text('other '+header.split(' ',1)[1]+'\n')
    denies(check)
    s.lock.close()
print('F12 production revision and all five margin limits, isolation, first-trial binding and changed transport PASS')
