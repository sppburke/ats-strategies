"""Fake desktop, real generated job from disable_row.sh, synthetic filesystem and SQLite."""
from common import *
import ast
root=Path(os.environ['CAL_EVIDENCE'])
job=Path(sys.argv[1])
tag=job.parent.name
t=int((root/'clock').read_text())
if job.name=='tabs_full.py':
    print(database([],[],t-8))
    print('VIEW '+json.dumps(account([],[])))
    print('RESULT: COMPLETE')
elif job.name=='fp_3_inspect_off.py':
    assert (root/'toggled').exists()
    print('INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off')
else:
    assert job.name=='disable.py'
    source=job.read_text()
    data=next(ast.literal_eval(n.value) for n in ast.parse(source).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)=='EVIDENCE')
    logs=data['auth']['logs']
    home=h.build_home(*h.base_rows(),h.record(True),logs)
    os.environ['HOME']=home
    try:
        for mod in ('ntui','win32gui','pywinauto','pywinauto.controls','pywinauto.controls.uiawrapper','pywinauto.uia_element_info'):
            sys.modules[mod]=types.ModuleType(mod)
        sys.modules['pywinauto.controls.uiawrapper'].UIAWrapper=object
        sys.modules['pywinauto.uia_element_info'].UIAElementInfo=object
        state=Path(home)/'Documents/NinjaTrader 8/FastEval50K'
        (state/(h.ACC+'.lock')).touch()
        if data['manual']: (state/(h.ACC+'.manual')).touch()
        hb=dict(data['flags'])
        fault=os.environ.get('FAULT','')
        if tag=='flat_a12':
            if fault=='audit':
                hb.update(dispatchUtc=utc(t-12),lastCompletedAuditUtc=utc(t-12))
            if fault=='late':
                with (state/(h.ACC+'.log')).open('a') as f:
                    print(stamp(t)+' HOLD: unexpected exposure while idle (no new entries until restart)',file=f)
            if fault=='manual': (state/(h.ACC+'.manual')).touch()
            if fault=='db':
                import sqlite3
                with sqlite3.connect(state.parent/'db/NinjaTrader.sqlite') as con:
                    con.execute('UPDATE Orders SET OrderState=5 WHERE Id=1')
        (state/(h.ACC+'.txt.heartbeat')).write_text('\n'.join(k+'='+v for k,v in hb.items()))
        time.time=lambda:t
        ns={'__name__':'offline'}
        exec(compile(source,str(job),'exec'),ns)
        ns['check_cal_click'](h.ACC,False,ns['EXPIRES'],ns['EVIDENCE'],json.loads(mask(json.dumps(account([],[])))))
        with (root/'toggled').open('a') as f: print(tag,file=f)
        print('enabled accounts: []')
    finally:
        shutil.rmtree(home)
print('[exit 0]')
