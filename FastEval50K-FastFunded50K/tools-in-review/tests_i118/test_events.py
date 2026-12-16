"""Retain I116 mutations, add R132 cases with the complete stopped inventory and emitted messages."""
from common import *
import cal_check as check, ast
# Run the previous test logic with source-faithful fixtures and the new mandatory authority.
old=(ROOT/'tests_i116/test_events.py').read_text()
old=old.replace("bad,current,SIG,'abort',D+20)", "bad,current,SIG,'abort',D+20,check.authority(bad,'emergency',DAY,BUILD,G,R3,utc(D+19),utc(D+4)))")
old=old.replace("    check.prepare(*args)","""    auth=check.authority(args[3],'r3',DAY,BUILD,G,R3,utc(D+621))
    check.prepare(*args,auth)""")
old=old.replace("write('bad',sr(logs,D+622,marked=True,held=True)),view(final),SIG,'done',D+622)","write('bad',sr(logs,D+622,marked=True,held=True)),view(final),SIG,'done',D+622,auth)")
old=old.replace('        def click(data=ev',"""        ev=next(ast.literal_eval(n.value) for n in ast.parse(args[1].read_text()).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)=='EVIDENCE')
        (hb.parent/(h.ACC+'.lock')).touch()
        time.time=lambda:D+622
        def click(data=ev""")
old=old.replace("src=inspect.getsource(evaluate)", "src=source").replace("src=src.replace('round(50565.08+(ex[1][\"Price\"]-ex[0][\"Price\"])*2-1.88,2)','50565.08')","src=src.replace('cash if cash is not None else cash_value(ex)','50565.08')")

exec(compile(old,'i116 adapted','exec'))

od,ex,L=full('fpx')
def replace(lines,token,new):
    assert any(token in l for l in lines)
    return [l.replace(token,new) for l in lines]
def drop(lines,token):
    result=[l for l in lines if token not in l]
    assert len(result)<len(lines)
    return result
def move(lines,token,before):
    line,=[l for l in lines if token in l]
    lines=drop(lines,token)
    idx=next(i for i,l in enumerate(lines) if before in l)
    return lines[:idx]+[lines[idx][:23]+line[23:]]+lines[idx:]
def before_booking(text):
    j=next(i for i,l in enumerate(L) if ' cash expected ' in l)
    return L[:j]+[L[j][:23]+' '+text]+L[j:]
decision='exit (scheduled CT deadline 2026-12-15T18:40:01) '
applied=next(l for l in L if ' applied ' in l)
def verify_cases():
    o,x,bracket=full()
    for bad in [move(L,' HOLD: commission',' Sell qty '),
                L[:-1]+[L[-2][:23]+applied[23:]]+L[-1:],
                drop(L,' applied '),replace(L,'realized model '+DAY+' 5.00','realized model '+DAY+' 1.00'),
                replace(L,'execution sequence 0','execution sequence 999'),
                drop(L,'stop coverage'),drop(L,'signed strategy'),drop(L,'checking FPX'),
                replace(L,'checking FPX1','checking FPX2'),replace(L,'qty 1 signed 1','qty 2 signed 1'),
                replace(L,'deadline 2026-12-15T18:40:01) checking','deadline 2026-12-15T18:40:02) checking'),
                before_booking('waiting: account executions unresolved'),before_booking(decision+'waiting for FPX7_'+SIG),
                before_booking(decision+'submission uncertain, awaiting FPX1_'+SIG+' acknowledgement'),
                before_booking('additional safety fault: unexpected exposure after close'),
                before_booking('waiting for sibling of Stop loss OCO '+ex[0]['ExecutionId']),
                before_booking('pending '+ex[1]['ExecutionId']+' awaiting entry executions'),
                before_booking('HOLD: unexpected exposure during drill (no new entries until restart)')]:
        yield od,ex,bad
    for loss in ('Cancelled','CancelPending','CancelSubmitted'):
        bad=bracket.copy()
        i=next(i for i,l in enumerate(bad) if ' Stop loss ' in l and 'Cancelled' in l)
        bad.insert(i,bad[i].replace('18:34:00','18:33:55').replace('Cancelled',loss))
        yield o,x,bad

with tempfile.TemporaryDirectory(dir=ROOT/'.tmp') as folder:
    d=Path(folder)
    for j,(o,x,bad) in enumerate(verify_cases()):
        now=D+(622 if o==od else 260)
        assert evaluate(o,x,bad)[0]!=0,j
        data=write('sr',sr(bad[:-1],now,marked=True,held=True))
        active_result=subprocess.run([sys.executable,H/'state_eval.py','cal_done',data,'--run',R3,'--day',DAY,'--mvid',G,'--build',BUILD],capture_output=True)
        assert active_result.returncode==1,j
        rejects(check.validate_sr,data,'-',R3,now,D,DAY)
        receipt=check.authority(data,'r3',DAY,BUILD,G,R3,utc(now-1))
        account_file=write('view',database(o,x,now)+'\nVIEW '+json.dumps(account(o,x,cash_value(x)))+'\nRESULT: COMPLETE\n')
        rejects(check.prepare,'disable',d/'denied',now+10,data,account_file,SIG,'done',now,receipt)
    print('F1/F3/F4/F5',j+1,'rejected through SR, cal_done, preparation and stopped CAL')
    # Marked recovery first acknowledges a manual HOLD while still long.
    o,x,trade=full()
    j=next(i for i,l in enumerate(trade) if '18:34:00' in l)
    req=D+45
    ack=[stamp(req)+' HOLD: manual recovery, all authored order actions disabled until restart (no new entries until restart)',
         stamp(req)+' MANUAL ON UTC '+utc(req)+' C:\\x\\FastEval50K\\'+h.ACC+'.manual, run='+R3+', HOLD, no authored orders until reconciliation and restart']
    held=trade[:j]+ack
    open_sr=write('open',sr(held,D+60,R3,True,True,True))
    assert check.validate_sr(open_sr,'-',R3,D+60,D,DAY,True)[0]=='open'
    done=held+[l.replace('HOLD: commission','additional safety fault: commission').replace(
        ' manually (no new entries until restart)',' manually') for l in trade[j:-1]]
    now=D+260
    good=write('good',sr(done,now,R3,True,True,True))
    assert check.validate_sr(good,open_sr,R3,now,D,DAY,True)[0]=='done'
    view=write('view',database(o,x,now)+'\nVIEW '+json.dumps(account(o,x,cash_value(x)))+'\nRESULT: COMPLETE\n')
    auth=check.authority(good,'emergency',DAY,BUILD,G,R3,utc(now-1),utc(req-1))
    check.prepare('disable',d/'manual.py',now+15,good,view,SIG,'abort',now,auth)
    for extra in [[stamp(now-2)+' additional safety fault: unexpected exposure after close'],
                  [stamp(now-2)+ack[-1][23:].replace('MANUAL ON','MANUAL OFF'),stamp(now-2)+ack[-1][23:]],
                  [stamp(now-2)+ack[-1][23:].replace(R3,R1)]]:
        p=write('bad',sr(done+extra,now,R3,True,True,True))
        rejects(check.validate_sr,p,open_sr,R3,now,D,DAY,True)
        rejects(check.prepare,'disable',d/'blocked',now+15,p,view,SIG,'abort',now,check.authority(p,'emergency',DAY,BUILD,G,R3,utc(now-1),utc(req-1)))
    # Shift entry to D+59 and keep deadline, OCO, fills and cash in agreement.
    shifted=[l.replace('18:30:02','18:31:00').replace('18:30:01','18:30:59').replace('18:30:00','18:30:58').replace(
            '18:40:00','18:40:58').replace('18:40:01','18:40:59').replace('18:30:45','18:31:45').replace(
            '00:30:45','00:31:45') for l in done]
    so,sx=copy.deepcopy(o),copy.deepcopy(x)
    for r in (so[0],sx[0]): r['Time']+=58*10**7
    delayed=write('delayed',sr(shifted,now,R3,True,True,True))
    check.validate_sr(delayed,'-',R3,now,D,DAY,True)
    dv=write('delayed_view',database(so,sx,now)+'\nVIEW '+json.dumps(account(so,sx,cash_value(sx)))+'\nRESULT: COMPLETE\n')
    dauth=check.authority(delayed,'emergency',DAY,BUILD,G,R3,utc(now-1),utc(D+104))
    check.prepare('disable',d/'late_control',now+15,delayed,dv,SIG,'abort',now,dauth)
    shifted.append(stamp(now-2)+' additional safety fault: unexpected exposure after close')
    delayed=write('delayed',sr(shifted,now,R3,True,True,True))
    rejects(check.prepare,'disable',d/'late_denied',now+15,delayed,dv,SIG,'abort',now,
            check.authority(delayed,'emergency',DAY,BUILD,G,R3,utc(now-1),utc(D+104)))
    print('F1 late D+59 marked control allowed, subsequent ownership fault vetoed')
    print('Marked manual HOLD through target settlement, late ownership fault, OFF/ON and foreign transition PASS')
    for mutation in [lambda f:(f/(h.ACC+'.txt')).write_bytes(b'bad'),lambda f:(f/(h.ACC+'.txt.heartbeat')).write_bytes(b'bad'),
                     lambda f:(f/'DEMO999.txt').touch(),lambda f:(f/(h.ACC+'.manual')).touch()]:
        assert evaluate(od,ex,L,mutation=mutation)[0]!=0
    assert evaluate(od,ex,L,cash=49000)[0]!=0
    conflicting=L[:-1]+[stamp(D+630)+' USD CashValue #1 50571 UTC '+utc(D+630)]+L[-1:]
    assert evaluate(od,ex,conflicting)[0]!=0
    good_wait=before_booking('waiting: account executions unresolved')
    i=next(i for i,l in enumerate(good_wait) if 'waiting: ' in l)
    good_wait.insert(i+1,good_wait[i][:23]+' closing updates reconciled')
    assert evaluate(od,ex,good_wait)[0]==0
    print('F6 stopped bytes, inventory, cash and logged cash disputes rejected. Resolved transient accepted.')
    post=L[:-2]+[L[-2][:23]+' cash observed 50570.20, update 0.00 sequence 0, pre-trade sequence 0']+L[-2:]
    assert evaluate(od,ex,post)[0]==0
    assert evaluate(od,ex,replace(post,'observed 50570.20','observed 49000.00'))[0]!=0
    assert evaluate(od,ex,before_booking('retaining account evidence Stop loss 747786120104 Working filled 0'))[0]!=0
    i=next(i for i,l in enumerate(L) if ' Sell qty ' in l)
    note=L[i][:23]
    settled=L[:i]+[note+' waiting: Profit target reported 0 executed 0 awaiting settlement',
                    note+' '+decision+'waiting for FPX1_'+SIG]+L[i:]
    j=next(i for i,l in enumerate(settled) if ' cash expected ' in l)
    settled.insert(j,settled[j][:23]+' closing updates reconciled')
    assert evaluate(od,ex,settled)[0]==0
    print('F4 real exit wait, reconciled closing transition and cash snapshot PASS')
    # Exact R132 emergency reproduction including accepted active handoff.
    req=D-185
    ack=[stamp(req)+' HOLD: manual recovery, all authored order actions disabled until restart (no new entries until restart)',
         stamp(req)+' MANUAL ON UTC '+utc(req)+' C:\\x\\FastEval50K\\DEMO.manual, run='+R3+', HOLD, no authored orders until reconciliation and restart']
    common=['--run',R3,'--day',DAY,'--mvid',G,'--build',BUILD,'--drill','18:30']
    def se(kind,raw,*args):
        r=subprocess.run([sys.executable,H/'state_eval.py',kind,write('exact',raw),*common,*args],text=True,capture_output=True)
        assert 'VERDICT' in r.stdout,r.stderr
        return r.returncode
    lines=START+ack
    active=sr(lines,D-154,R3,True,False,True)
    assert se('handoff_ack',active,'--request-utc',utc(req-1))==0
    def emergency(frozen,*extra):
        stop=stamp(D-90)+f' watchdog stopped, recovery required=False , stateOk=True, validated=True, run={R3}'
        return se('stopped',sr(lines+list(extra)+[stop],D-70,R3,True,False,True,frozen),
                  '--route','emergency','--prev-run',R2,'--min-audit',utc(D-155),'--expect-recovery','False')
    assert emergency(D-91)==0
    assert emergency(D-900)!=0 and emergency(D-156)!=0
    assert emergency(D-91,ack[-1].replace('MANUAL ON','MANUAL OFF'),ack[-1])!=0
    assert emergency(D-91,stamp(D-130)+' additional safety fault: unexpected exposure while idle')!=0
    print('F2 18:13:30 startup, 18:26:55 ack, 18:28:30 stop, frozen 18:15 or pre-active audit, extra switches and fault rejected')
    # The terminal strategy and UI are unchanged. Only the intermediate database changes.
    from cal_service import Service
    service=Service.__new__(Service)
    service.now=now=D+622
    service.aborting=service.disputed=False
    service.views={}
    service.terminal=service.database_time=None
    service.entry_cash='50564.14'
    service.log=lambda *_: None
    service.latest=check.validate_sr(write('clean',sr(L[:-1],now,marked=True,held=True)),'-',R3,now,D,DAY)
    def supply(db,t):
        f=write('v',database(db,ex,t)+'\nVIEW '+json.dumps(account(od,ex,cash_value(ex)))+'\nRESULT: COMPLETE\n')
        service.desktop=lambda *_: ('',f)
    supply(od,now-3)
    assert service.view_read()=='flat'
    supply(od+[dict(od[1],OrderId='877799988',OrderState='Working',Filled=0)],now-2)
    rejects(service.view_read)
    supply(od,now-1)
    assert service.view_read()=='flat' and service.disputed
    service.state=dict(disable=False,queue=None)
    service.tick=lambda:None
    service.file=lambda name:d/name
    rejects(service.switch,False,now+8)
    print('F3 extra intermediate nonterminal database order with identical terminal UI permanently vetoes OFF')
    # C dispatch, with matching SHA, root, flags and accepted run in BOTH controls and faults.
    # Also mutate only the raw log after the last qualified SR.
    def exercise_job(path,orders,executions,logs,account_state,marked,now):
        book=path.read_text()
        bo,bx=h.base_rows()
        home=h.build_home(bo+orders,bx+executions,h.record(not marked),logs)
        saved=os.environ['HOME']
        os.environ['HOME']=home
        old_time=time.time
        try:
            time.time=lambda:now
            state=Path(home)/'Documents/NinjaTrader 8/FastEval50K'
            for suffix in ('.manual','.lock'): (state/(h.ACC+suffix)).touch()
            ns={'__name__':'offline'}
            exec(compile(book,str(path),'exec'),ns)
            e=ns['EVIDENCE']
            (state/(h.ACC+'.txt.heartbeat')).write_text('\n'.join(k+'='+v for k,v in e['flags'].items()))
            current=json.loads(mask(json.dumps(account_state)))
            def fence(data):
                ns['check_cal_click'](h.ACC,False,ns['EXPIRES'],data,current)
            fence(e)
            raw=state/(h.ACC+'.log')
            start=raw.read_bytes()
            last=next(l for l in logs if ' MANUAL ON ' in l)
            bad=stamp(now-1)+' additional safety fault: unexpected exposure '+('after close' if marked else 'while idle')
            for extra in ([bad],[stamp(now-1)+last[23:].replace('MANUAL ON','MANUAL OFF'),stamp(now-1)+last[23:]]):
                raw.write_bytes(start+('\n'.join(extra)+'\n').encode())
                rejects(fence,e)
                disputed=copy.deepcopy(e)
                disputed['auth']['logs'].extend(map(mask,extra))
                disputed['seg'].extend(map(mask,extra))
                disputed['auth']['digest']=disputed['digest']=hashlib.sha256(raw.read_bytes()).hexdigest()
                rejects(fence,disputed)
        finally:
            os.environ['HOME']=saved
            time.time=old_time
            shutil.rmtree(home)
    o,x,_=full()
    exercise_job(d/'manual.py',o,x,done,account(o,x,cash_value(x)),True,D+260)
    # A complete scheduled preamble, acknowledged in the absence of an entry.
    now=D-154
    active_file=write('ack',active)
    auth=check.authority(active_file,'emergency',DAY,BUILD,G,R3,utc(now-1),utc(req-1))
    idle_view=write('empty',database([],[],now)+'\nVIEW '+json.dumps(account([],[]))+'\nRESULT: COMPLETE\n')
    check.prepare('disable',d/'unmarked.py',now+15,active_file,idle_view,'-','abort',now,auth)
    exercise_job(d/'unmarked.py',[],[],lines,account([],[]),False,now)
    print('F1/F2 generated marked and unmarked C jobs accept controls, reject late or re-digested fault and switch sequences')
    # B3 uses the same session and post-FLAT evidence even on the scheduled run.
    def b3(log,t,prior=None,first=None):
        args=['--prev-run',R2,'--prev-route','r2','--day',DAY,'--drill','18:30','--build',BUILD,'--mvid',G]
        if prior: args+=['--run',R3,'--min-audit',utc(prior),'--after-utc',utc(first)]
        r=subprocess.run([sys.executable,H/'state_eval.py','clean_restart',write('scheduled',sr(log,t)),*args],
                         capture_output=True,text=True)
        assert 'VERDICT clean_restart' in r.stdout,r.stderr
        return r.returncode
    assert b3(START,D-800)==b3(START,D-770,D-801,D-790)==0
    assert b3(START,D-800,D-801,D-790)==1
    j=next(i for i in range(len(PREV),len(START)) if ' session '+DAY in START[i])
    assert b3(START[:j]+START[j+1:],D-800)==1
    for key in (DAY,'50565.08','model 0.00','floor -2000.00','room 2000.00','daily 0.00','status trading'):
        bad=START.copy()
        bad[j]=bad[j].replace(key,'wrong')
        assert b3(bad,D-800)==1
    print('F7 B3 clean controls, session omission, all seven session fields and post-FLAT audit reuse PASS')
