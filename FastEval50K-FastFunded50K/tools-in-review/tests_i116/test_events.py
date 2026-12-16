from common import *
import cal_check as check
import cal_click
from flat_cash import check as check_cash
import sqlite3,copy
def rejects(fn,*args):
    try: fn(*args)
    except (ValueError,KeyError,IndexError,TypeError): return
    raise AssertionError(fn.__name__+' accepted bad evidence')
count=0
for kind in ('target','stop','fpx'):
    od,ex,L=full(kind)
    assert evaluate(od,ex,L)[0]==0
    for term,new in [('stop 25890.25','stop 25890.5'),('limit 25920.25','limit 25920'),('OCO 747786120101_1','OCO wrong'),
                     ('('+SIG+') Sell','() Buy'),('Buy Filled','Buy Working'),('18:30:01.055 drill','18:30:00.055 drill'),
                     ('747786120104 Stop','747786120114 Stop'),('747786120101 '+SIG+' ()','747786120101 '+SIG+' (wrong)'),
                     ('() Buy Filled qty 1','() Buy Filled qty 2'),('signed strategy 0','signed strategy 1')]:
        bad=L.copy()
        i=next(i for i,l in enumerate(bad) if term in l)
        bad[i]=bad[i].replace(term,new)
        assert evaluate(od,ex,bad)[0]!=0,(kind,term)
        count+=1
    for b in ('FP','F P','fpx','pending 747786120110_1 awaiting entry executions','entry return','queued execution 123_1','submission uncertain'):
        assert evaluate(od,ex,L[:-1]+[stamp(D+900)+' '+b]+L[-1:])[0]!=0,b
        count+=1
od,ex,L=full('fpx')
i=next(i for i,l in enumerate(L) if ' settled,' in l)
bad=L.copy()
bad[i]=stamp(D+500)+bad[i][23:]
assert evaluate(od,ex,bad)[0]!=0
obs=next(l for l in L if ' order 747786120110 FPX' in l and ' Sell Filled ' in l)
bad=L[:i+1]+[obs.replace('.500 order','.620 order').replace('Filled qty 1 filled 1','Working qty 1 filled 0')]+L[i+1:]
assert evaluate(od,ex,bad)[0]!=0
j=next(i for i,l in enumerate(L) if ' returned order ' in l)
sync=L.copy()
sync.insert(i-1,sync.pop(j).replace('01.100','01.605'))
assert evaluate(od,ex,sync)[0]==0
print('R129 B3-B5',count,'callback, truncation and timestamp negatives, settlement and regression vetoes, synchronous return PASS')
with tempfile.TemporaryDirectory(dir=ROOT/'.tmp') as directory:
    d=Path(directory)
    def write(file,text):
        p=d/file
        p.write_text(mask(text))
        return p
    def invalid(text,now):
        rejects(check.validate_sr,write('bad',text),'-',R3,now,D,DAY)
    idle=sr(START,D-100)
    check.validate_sr(write('idle',idle),'-',R3,D-100,D,DAY)
    for a,b in [('rec.format=9','rec.format=8'),('rec.status=','rec.status=RECOVERY'),('rec.FundedVersion=10','rec.FundedVersion=2'),
                ('hb1.recoveryRequired=False','hb1.recoveryRequired=True'),('hb2.completed=True','hb2.completed=False')]:
        invalid(idle.replace(a,b),D-100)
    invalid(sr(START+[stamp(D-150)+' USD CashValue #1 51000 UTC '+utc(D-150)],D-100),D-100)
    opened=[l for l in L if l[:19]<'2026-12-15 18:31:00']
    def active(lines,t,held=False):
        return check.validate_sr(write('active',sr(lines,t,marked=True,held=held)),'-',R3,t,D,DAY)
    phase,sig,limits,ledger=active(opened,D+20)
    assert phase=='open' and limits['exit']==D+641
    for o in ('signed strategy 0, PositionAccount 0, account row 0, ledger 0, other exposure False: agree',
              next(l[24:] for l in opened if ' Stop loss ' in l).replace('Working','Cancelled').replace('25890.25','25880.25')):
        rejects(active,opened+[stamp(D+12)+' '+o],D+20)
    rejects(active,[l.replace('18:30:02.100 stop coverage','18:30:16.001 stop coverage') for l in L[:-1]],D+610,True)
    early=next(l for l in opened if ' Stop loss ' in l).replace('18:30:01.100','18:30:00.500').replace('Working','Accepted')
    premature=sorted(opened+[early],key=lambda l:l[:23])
    rejects(active,premature,D+20)
    rejects(active,[l for l in opened if ' Profit target ' not in l],D+20)
    rejects(active,opened[:len(START)]+[stamp(D+50)+opened[len(START)][23:]],D+61)
    # A late reservation has its own fill timer, independent of D+60.
    late=START+[stamp(D+45)+opened[len(START)][23:]]
    assert active(late,D+55)[2]=={'entry-fill':D+75,'actual-submission':D+60}
    rejects(active,[l.replace('18:40:01.600 execution','18:40:42.600 execution') for l in L[:-1]],D+643,True)
    v=account(od[:3],ex[:1],50564.14,True)
    v=json.loads(mask(json.dumps(v)))
    check.check_view(v,ledger,check.base(),terminal=False)
    v['Orders'][-1]['ID']='999999'
    rejects(lambda:check.check_view(v,ledger,check.base(),terminal=False))
    print('S3/S4 heartbeat, record, cash, identity, coverage, submission and skipped-phase negatives PASS')
    def view(data):
        return write('view',database(od,ex,D+622)+'\nVIEW '+json.dumps(data)+'\nRESULT: COMPLETE\n')
    cancelled=account([dict(od[0],OrderState=1,Filled=0,AvgFillPrice=0)],[])
    conflict=[l for l in opened if 'execution ' not in l and ' Stop loss ' not in l and ' Profit target ' not in l and 'drill deadline' not in l and 'coverage' not in l]
    bad=write('conflict',sr(conflict,D+20,manual=True,marked=True,held=True))
    od0=[dict(od[0],OrderState=1,Filled=0,AvgFillPrice=0)]
    current=write('conflict_view',database(od0,[],D+20)+'\nVIEW '+json.dumps(cancelled)+'\nRESULT: COMPLETE\n')
    try:
        check.prepare('disable',d/'blocked',D+40,bad,current,SIG,'abort',D+20)
    except ValueError as exc:
        assert 'signed exposure contradiction' in str(exc),exc
    else:
        raise AssertionError('conflicting signed and terminal evidence passed')
    assert not (d/'blocked').exists()
    clean=sr(L[:-1],D+622,marked=True,held=True)
    final=account(od,ex,50570.20)
    args=('disable',d/'disable.py',D+640,write('clean',clean),view(final),SIG,'done',D+622)
    check.prepare(*args)
    for fragment in ('entry return ','returned order ','signed strategy 0',' Sell Cancelled'):
        logs=[l for l in L[:-1] if fragment not in l]
        rejects(check.prepare,'disable',d/'blocked',D+640,write('bad',sr(logs,D+622,marked=True,held=True)),view(final),SIG,'done',D+622)
    bo,bx=h.base_rows()
    home=h.build_home(bo+od,bx+ex,h.record(),L[:-1])
    saved=os.environ['HOME']
    os.environ['HOME']=home
    try:
        root=Path(home)/'Documents/NinjaTrader 8'
        hb=root/'FastEval50K'/(h.ACC+'.txt.heartbeat')
        k,_,seg=snapshot(args[3])
        flags={key[4:]:val for key,val in k.items() if key.startswith('hb2.')}
        hb.write_text('\n'.join(key+'='+val for key,val in flags.items()))
        v=json.loads(mask(json.dumps(final)))
        ev=dict(earliest=0,view=v,base=check.base(),day=DAY,seg=seg,sig=SIG,record=k['recordHash'],flags=flags,run=R3,digest=k['log.sha256'],manual=False)
        def click(data=ev,expiry=None): cal_click.check_cal_click(h.ACC,False,expiry or time.time()+1,data,v)
        click()
        rejects(cal_click.check_cal_click,'Sim101',False,time.time()+1,ev,v)
        for tab in ('Orders','Executions'):
            bad=copy.deepcopy(v)
            bad[tab]=[]
            rejects(cal_click.check_cal_click,h.ACC,False,time.time()+1,dict(ev,view=bad),bad)
        # Exercise the unmodified standalone module and bundled job. Stub only the UI calls.
        for script in (H/'tabs_full.py',args[1]):
            ns={'__name__':'offline'}
            buf=io.StringIO()
            with contextlib.redirect_stdout(buf),contextlib.redirect_stderr(buf):
                exec(compile(script.read_text(),str(script),'exec'),ns)
                ns['account_view']=lambda:{k:{'rows':rows,'other':0,'count':len(rows)} for k,rows in final.items()}
                if 'EVIDENCE' in ns:
                    actual=ns['fresh_account'](h.ACC)
                    assert actual=={k:[{c:r[c] for c in ns['MATERIAL'][k]} for r in v[k]] for k in v}
                    ns['check_cal_click'](h.ACC,False,time.time()+1,ev,v)
                else:
                    ns['run']()
                    assert 'DATABASE ' in buf.getvalue() and 'RESULT: COMPLETE' in buf.getvalue()
        rejects(click,ev,1)
        rejects(click,dict(ev,digest='a'*64))
        rejects(click,dict(ev,manual=True))
        rejects(click,dict(ev,seg=conflict))
        with sqlite3.connect(root/'db/NinjaTrader.sqlite') as db:
            for stmt in ("UPDATE Orders SET OrderState=5 WHERE Id=1","UPDATE Orders SET StopPrice=10 WHERE OrderId='747786120104'",
                         "UPDATE Orders SET Oco='wrong' WHERE OrderId='747786120107'","UPDATE Executions SET Commission=2 WHERE Id=6",
                         "UPDATE Orders SET Filled=0, OrderState=1 WHERE OrderId='747786120101'","DELETE FROM Executions WHERE Id=7"):
                db.execute('SAVEPOINT test')
                db.execute(stmt)
                db.execute('RELEASE test')
                rejects(click)
                if 'OrderState=5' in stmt: db.execute('UPDATE Orders SET OrderState=2 WHERE Id=1')
                elif 'StopPrice' in stmt: db.execute("UPDATE Orders SET StopPrice=25890.25 WHERE OrderId='747786120104'")
                elif 'Oco' in stmt: db.execute("UPDATE Orders SET Oco='747786120101_1' WHERE OrderId='747786120107'")
                elif 'Commission' in stmt: db.execute('UPDATE Executions SET Commission=0 WHERE Id=6')
                elif 'Filled' in stmt: db.execute("UPDATE Orders SET Filled=1,OrderState=2 WHERE OrderId='747786120101'")
                db.commit()
    finally:
        os.environ['HOME']=saved
        shutil.rmtree(home)
    print('S1 shared dispatch and real synthetic SQLite vetoes PASS')
    p=write('flat',sr(PREV,D-100,run=R2,frozen=D-3010))
    # Independent export bracketed around the stopped run.
    export='DEMO,Simulation,0,BEGIN,2026-12-15T23:00:00Z,50565.08\nDEMO,Simulation,1,USD-CashValue,2026-12-15T23:35:00Z,50565.08\nDEMO,Simulation,2,END,2026-12-15T23:41:00Z,50565.08\n'
    check_cash(write('cash',export),p,R2)
    for bad in (export.replace('35:00Z,50565','35:00Z,50600'),export.replace(',1,',',2,'),export.replace('23:41','23:38')):
        rejects(check_cash,write('cash',bad),p,R2)
    print('Flat transient independent cash changes and gaps rejected')

# Run actual two-observation FLAT on the same simulated NT filesystem as CAL.
import inspect
src=inspect.getsource(evaluate).replace('def evaluate(', 'def evaluate_flat(').replace('h.record()','h.record(True)')
src=src.replace('round(50565.08+(ex[1]["Price"]-ex[0]["Price"])*2-1.88,2)','50565.08')
exec(src)
flat_source=(H/'demo_reconcile2.py').read_text().replace('__MODE__','FLAT').replace('__RUN__',R2)
assert evaluate_flat([],[],PREV,source=flat_source)[0]==0
assert evaluate_flat([],[],PREV,source=flat_source,late=stamp(D)+' late event')[0]!=0
assert evaluate_flat([],[],PREV,source=flat_source,accepted=pin(START))[0]!=0
print('S2 pinned FLAT stable pass, changed log and stale stop rejected')
