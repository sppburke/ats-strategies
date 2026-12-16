"""Run the emitted A scripts with simulated state acquisition and UIA providers."""
from common import *
import ctypes
kind,name,*args=sys.argv[1:]
job=Path(name)
d=Path(os.environ['MOCK'])
root=Path.home()/'Documents/NinjaTrader 8/FastEval50K'
assert root.is_relative_to(d) and job.resolve().is_relative_to(d)
def path(key):
    return root/(h.ACC+'.'+key)
def trace(line):
    with (d/'trace').open('a') as out: print(line,file=out)
fault=os.environ.get('FAULT','')
time.sleep=lambda n:None


def change(what):
    if what.startswith('replace-'):
        f=path(what[8:])
        old=f.stat()
        tmp=root/'replacement'
        tmp.write_bytes(f.read_bytes())
        os.utime(tmp,ns=(old.st_atime_ns,old.st_mtime_ns))
        tmp.replace(f)
    elif what=='gate': path('manual.gate').rename(d/'missing')
    elif what=='switch':
        if path('manual').exists(): path('manual').rename(d/'missing')
        else: path('manual').touch()
    elif what=='extra': path('wrong.txt').touch()
    elif what=='both':
        path('manual').touch()
        path('txt.heartbeat').write_bytes(b'bad')
    elif what=='db':
        with sqlite3.connect(root.parent/'db/NinjaTrader.sqlite') as db:
            db.execute('update Orders set OrderState=5 where Id=1')
    elif what=='late':
        with path('log').open('a') as out:
            print(stamp(D-3278)+' HOLD: unexpected exposure while idle (no new entries until restart)',file=out)
    else: path(what).write_bytes(b'bad')


def ps():
    text=job.read_text()
    payloads=re.findall(r"@'\n(.*?)\n'@ \| python.exe -I - \$d",text,re.S)
    def embedded(code):
        sys.argv=['-',str(root)]
        exec(compile(code,str(job),'exec'),{})
    if 'flat_release(sys.argv' in text:
        assert text.index('::Open($locks')<text.index('flat_release(sys.argv')<text.index('$owner.Dispose')
        class Handle:
            def __init__(self,file,mode,*args):
                self.file=Path(file)
                if mode==0x10000: assert self.file==path('manual')
            def Close(self): pass
            def __int__(self): return 17
        def dispose(handle,*args):
            assert handle==17
            trace('release')
            path('manual').unlink()
            return True
        sys.modules['win32file']=Obj(CreateFile=Handle)
        ctypes.WinDLL=lambda *a,**kw:Obj(SetFileInformationByHandle=dispose)
        if fault.startswith('release-'):
            time.sleep=lambda n:change(fault[8:])
        embedded(payloads[0])
    elif 'Request started UTC' in text:
        assert text.index('::CreateNew')<text.index('flat_probe(sys.argv')<text.index('$gate.Dispose()')
        path('manual.gate').touch()
        path('manual').touch(exist_ok=False)
        embedded(payloads[0])
        print('Request started UTC',utc(T-1))
        print('Request creation completed at',utc(T),'UTC for DEMO.manual')
    elif 'nowUtc2=' in text:
        index=d/'index'
        n=int(index.read_text())
        index.write_text(str(n+1))
        logs,t=states(os.environ['BUILD'])[n]
        run=R1 if n<=4 else R2
        manual=2<=n<=4
        frozen={4:T+370,8:D-3010}.get(n)
        if n==8 and fault=='stop-tie': frozen=D-3281
        if n==6:
            if fault=='session': logs=logs[:-3]+logs[-2:]
            if fault=='cash': logs=logs[:-3]+[logs[-3].replace('50565','51565')]+logs[-2:]
        if n==7:
            if fault=='fault': logs=logs+[stamp(t-5)+' HOLD: unexpected exposure while idle (no new entries until restart)']
            if fault=='run': run=R3
            if fault=='build': logs=[l.replace('v39','v38') for l in logs]
            if fault=='module': logs=[l.replace(G,'b'*len(G)) for l in logs]
        if n==8 and fault in ('stop-session','stop-cash'):
            logs=logs[:-4]+([] if fault=='stop-session' else [logs[-4].replace('50565','51565')])+logs[-3:]
        raw=('\n'.join(logs)+'\n').encode()
        if path('log').read_bytes()!=raw: path('log').write_bytes(raw)
        if not path('lock').exists(): path('lock').touch()
        val=sr(logs,t,run,manual,False,manual,frozen)
        if fault=='reuse' and n==6:
            val=val.replace(utc(t-8),utc(D-3508)).replace(utc(t-1),utc(D-3501))
        fields=[l[4:] for l in val.splitlines() if l.startswith('hb2.')]
        heart=('\n'.join(fields)+'\n').encode()
        if n==8 and fault=='stop-tie': heart=heart.replace(b'\n',b'\r\n')
        path('txt.heartbeat').write_bytes(heart)
        if n>=2:
            val=val.replace('files.manual.gate=0','files.manual.gate=1').replace('stem.manual.gate=False','stem.manual.gate=True')
        if n==2 and fault=='no-gate':
            val=val.replace('files.manual.gate=1','files.manual.gate=0').replace('stem.manual.gate=True','stem.manual.gate=False')
        if n==2 and fault=='request-replaced': change('replace-manual.gate')
        if n==8 and fault=='stop-gate': change('replace-manual.gate')
        if n==8 and fault=='stop-record': change('replace-txt')
        if n==5 and fault=='restart-gate': change('replace-manual.gate')
        if n==3 and fault=='prepare-gate': change('gate')
        embedded(payloads[0])
        print(val.replace(hashlib.sha256(HEART).hexdigest(),hashlib.sha256(heart).hexdigest()),end='')
        embedded(payloads[1])
    elif '$placed = $true' in text: print('old authority excluded')
    elif 'DEMO files now: 0' in text: print('DEMO files now: 0')
    else: raise AssertionError('unknown mock PS')


def execute():
    modules={k:types.ModuleType(k) for k in ('ntui','win32gui','pywinauto','pywinauto.controls',
              'pywinauto.controls.uiawrapper','pywinauto.uia_element_info','sa','comtypes','comtypes.gen',
              'comtypes.gen.UIAutomationClient')}
    sys.modules.update(modules)
    modules['pywinauto.controls.uiawrapper'].UIAWrapper=object
    modules['pywinauto.uia_element_info'].UIAElementInfo=object
    modules['comtypes.gen.UIAutomationClient'].IUIAutomationElement3=object
    ns={'__name__':'offline'}
    exec(compile(job.read_text(),str(job),'exec'),ns)
    return ns


def switch():
    ns=execute()
    ev=ns['EVIDENCE']
    tag=job.parent.name
    applies=tag=='flat_a12'
    t=int((d/'clock').read_text())
    time.time=lambda:t
    selected=fault if applies else fault.removeprefix('first-') if fault.startswith('first-') else ''
    trace('switch '+tag)
    if selected in ('db','late'): change(selected)
    if selected=='manual': change('switch')
    if selected=='audit':
        f=path('txt.heartbeat')
        f.write_text(f.read_text().replace(utc(t-1),utc(t-12)))
    from switch_ui import exercise
    exercise(ns,tag,selected,trace,change,path)


def reconcile():
    ns=execute()
    n=0
    proof=ns['FLAT_PROOF']
    def view():
        nonlocal n
        n+=1
        if proof and fault.startswith('read'+str(n)+'-'):
            change(fault.split('-',1)[1])
        return {k:{'rows':v} for k,v in account([],[]).items()}
    ns['account_view']=view
    code=ns['run']()
    if proof:
        assert n==2
        trace('stopped FLAT '+proof['run'])
    if code: sys.exit(code)


def desktop():
    key=job.name
    if key=='tabs_full.py':
        ns=execute()
        time.time=lambda:int((d/'clock').read_text())-8
        ns['account_view']=lambda:{k:dict(count=len(v),other=0,rows=v) for k,v in account([],[]).items()}
        ns['run']()
    elif key=='disable.py': switch()
    elif key=='sa_reopen_fastpass.py' or key=='fp_1_configure_v18.py':
        from install_ui import exercise
        exercise(job,fault,trace)
    elif key=='fp_2_press_ok_v18.py':
        assert 'EXPECTED_FORM = (10, 90)' in job.read_text()
        print('Saved: top row DEMO / FastEval50K / MNQ 03-27, disabled | total grid rows 271')
    elif key.endswith('_enable.py'):
        assert 'EXPIRES = 0' not in job.read_text()
        trace('enable')
        print("enabled accounts: ['DEMO']")
    elif key=='conf_ok.py': print('windows 0')
    elif key=='fp_3_inspect_on.py': print('INSPECTION OK')
    elif key=='fp_3_inspect_off.py': print('INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off')
    elif key=='fp_5_remove_old_remove.py':
        if fault=='after-remove': change('replace-manual.gate')
        print('RESULT: old DEMO FastEval50K row removed; rows 271 -> 270; every other row unchanged and off')
    elif key=='fp_5_remove_old_check.py':
        print('DEMO FastEval50K rows: 0 | rows 270')
        print('enabled accounts: []')
    elif 'MODE = "' in job.read_text(): reconcile()
    else: raise AssertionError(key)
    print('[exit 0]')


if kind=='ps': ps()
else: desktop()
