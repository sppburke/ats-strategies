"""Offline Windows transport. Exercise the generated fence against a synthetic SQLite account."""
from common import *
root = Path(os.environ['CAL_MOCK_DIR'])
case = root.name
kind,path = sys.argv[1:3]
name = Path(path).name
def now():
    return int(float((root/'clock').read_text().split()[0]))
def flag(f):
    return (root/f).exists()
def mark(f):
    (root/f).write_text(str(now()))
def value(f):
    return int((root/f).read_text())
def record(msg):
    with (root/'operations').open('a') as f:
        print(now(),msg,file=f)
def until(t):
    while now()<t and not flag('attempt') and not flag('off'):
        time.sleep(.01)
od,ex,log=full('fpx' if case in ('timed','refused') else 'target')
tail=log[len(START):-1]
on=flag('enable')
done=D+(602 if case=='timed' else 241)
def state(t):
    if not on or case=='stale':
        return PREV,R2,False,False
    lines=[l.replace('18:13:30.',stamp(value('enable'))[11:20]).replace('DEMO ',h.ACC+' ') if i>=len(PREV) else l for i,l in enumerate(START)]
    if case in ('fault','switch','regress','b3','kill_recovery','exit3','manual_fail','existing','delivery','stale_ack','recovery_hang','term_c'):
        lines=[l.replace('yardstick 540.10','yardstick 0.00') if i>=len(PREV) else l for i,l in enumerate(lines)]
    if case=='connection':
        lines += [stamp(D-970)+' connection update Status=Connecting, PriceStatus=Connecting, PreviousStatus=Connected, PreviousPriceStatus=Connected, live Status=Connected, live PriceStatus=Connected, deferred=False',
                  stamp(D-970)+' HOLD: order or price connection unavailable (no new entries until restart)']
    trade=t>=D+(47 if case=='unverified' else 4) and flag('watch') and case!='miss'
    closed=trade and case in ('lost','latefault','record','clean','timed','queued_off','inspect_fail') and t>done
    if trade:
        events=[l for l in tail if l[11:19]<'18:31:00']
        if case in ('reserved','unverified'):
            events=events[:1 if case=='reserved' else 2]
            if case=='unverified':
                events=[stamp(D+45)+l[23:].replace('18:40:00','18:40:45') for l in events]
        elif case=='bracket':
            events=[l for l in events if 'Profit target' not in l and 'stop coverage' not in l]
        elif case=='conflict':
            events=[l for l in events if any(k in l for k in ('recovery marker','submitting','entry return',' Buy Filled','signed strategy 1'))]
        elif case=='refused' and t>D+602:
            events+=[stamp(D+601)+' exit wanted: scheduled CT deadline 2026-12-15T18:40:01',
                     stamp(D+602)+' FPX1_'+SIG+' refused, no retry for 30 seconds']
        elif closed:
            events=tail.copy()
            if case=='lost':
                j=next(i for i,l in enumerate(events) if ' Stop loss ' in l and 'Cancelled' in l)
                events[j]=events[j].replace('18:34:00','18:33:55')
            if case=='latefault':
                events.append(stamp(D+241)+' additional safety fault: unexpected exposure after close')
        lines+=events
    if flag('manual'):
        req=value('manual')-(1 if case=='stale_ack' else 0)
        lines += [stamp(req)+' MANUAL ON UTC '+utc(req)+' C:\\x\\FastEval50K\\DEMO.manual, run='+R3+', HOLD, no authored orders until reconciliation and restart',
                  stamp(req)+' HOLD: manual recovery, all authored order actions disabled until restart (no new entries until restart)']
        lines[-2:]=lines[-2:][::-1]
        if flag('recovery_view') and case=='fault':
            lines.append(stamp(req+1)+' additional safety fault: unexpected exposure while idle')
        if flag('recovery_view') and case=='switch':
            lines.extend([lines[-1].replace('MANUAL ON','MANUAL OFF'),lines[-1]])
    if flag('off'):
        lines+=[stamp(value('off'))+f" watchdog stopped, recovery required={trade} {SIG if trade else ''}, stateOk=True, validated=True, run={R3}"]
    return lines,R3,trade,closed

def account_now():
    if flag('closed'):
        return od,ex,account(od,ex,50570.20 if case=='timed' else 50603.20)
    if flag('open') and case not in ('reserved','unverified'):
        if case=='conflict':
            orders=[dict(od[0],Filled=0,OrderState=1,AvgFillPrice=0)]
            return orders,[],account(orders,[])
        active=[od[0]]+[dict(r,OrderState='Working',Filled=0,AvgFillPrice=0,Time=h.ticks('2026-12-15 18:30:01.100')) for r in od[1:3]]
        h.STATE['Working']='Working'
        return active,ex[:1],account(active,ex[:1],50564.14,True)
    return [],[],account([],[])

if kind=='ps':
    record(name)
    if name=='manual_on.ps1':
        mark('attempt')
        if case=='manual_fail':
            sys.exit(1)
        if case=='existing' or flag('manual'):
            print('manual already exists')
            sys.exit(1)
        mark('manual')
        if case=='delivery':
            (root/'findings').rename(root/'unavailable')
        req=utc(value('manual'))
        print('Request started UTC '+req)
        print('Request creation completed at '+req+' UTC for C:\\x\\FastEval50K\\'+h.ACC+'.manual')
        sys.exit()
    if name.endswith('exclusive.ps1'):
        assert pin(PREV).split(':')[1] in Path(path).read_text()
        print('EXCLUSIVE LOCK unchanged R2')
        sys.exit()
    assert name=='state_read.ps1'
    if case=='watch_guard' and flag('watch') and now()>D-900 and not flag('attempt'):
        mark('guard_fault')
        sys.exit(7)
    if on and not flag('manual') and (case=='sr_fail' or (case=='watch_sr' and flag('watch') and now()>D-900)):
        time.sleep(.06)
        sys.exit(75)
    if on and not flag("attempt"): until(value("enable")+10)
    if on and flag('watch') and not flag('attempt') and not flag('off'):
        until(now()+7)
    elif flag('manual') or flag('off'):
        t=time.monotonic()
        while now()<max([value(f)+10 for f in ('manual','off') if flag(f)]) and time.monotonic()-t<1:
            time.sleep(.01)
    t=now()
    lines,run,trade,closed=state(t)
    if closed: mark('closed')
    elif trade: mark('open')
    frozen=D-3010 if run==R2 else value('off')-1 if flag('off') else None
    if case=='regress' and flag('off'):
        frozen=value('enable')+1
    if run==R2 and flag('manual'):
        text=sr(lines,t,run=R2,frozen=frozen).replace('files.manual=0','files.manual=1').replace('stem.manual=False','stem.manual=True')
    else:
        text=sr(lines,t,run,flag('manual'),trade,closed or flag('manual') or case=='connection' and on,frozen)
    if trade and not flag('manual') and not flag('off'):
        if t-8<D+(45 if case=='unverified' else 1):
            text=text.replace('hb1.recoveryRequired=True','hb1.recoveryRequired=False')
        if closed and t-8<done:
            text=text.replace('hb1.held=True','hb1.held=False')
    if flag('off') and case=='exit3':
        text=text.replace('rec.floor=-2000','rec.floor=-2001')
    if flag('off'):
        (root/'rawlog').write_text('\n'.join(lines)+'\n')
    if case=='expired_sr' and flag('watch') and not flag('manual'):
        mark('expire')
        time.sleep(.1)
    print(text,end='')
    sys.exit()

assert kind=='job'
record(name)
if name=='fp_1_configure_v18.py':
    assert 'send_keys' not in Path(path).read_text() and "DRILL_TIME = '18:30'" in Path(path).read_text()
    if case=='setup_hang':
        mark('hung')
        while not flag('attempt'): time.sleep(.02)
    print('missing: []\nmismatched: []\nCONFIGURED FORM 88 123')
elif name=='fp_2_press_ok_v18.py':
    assert 'EXPECTED_FORM = (88, 123)' in Path(path).read_text()
    print('Saved: top row DEMO / FastEval50K / MNQ 03-27, disabled | total grid rows 271')
elif name.startswith('fp_3_inspect_'):
    want=name.split('_')[-1][:-3]
    if want=='off' and flag('off') and case=='inspect_fail':
        print('[job.sh] still running')
        sys.exit()
    assert (want=='on')==(on and not flag('off'))
    print('INSPECTION OK: 271 rows, FastEval50K row 1 '+want+', every other row off')
elif name=='tabs_full.py':
    if case=='nostart' and not on:
        print('RESULT: INCOMPLETE\n[exit 0]')
        sys.exit()
    if flag('manual') and case in ('recovery_hang','term_c'):
        mark('c_wait')
        time.sleep(7)
    # Stable positive control. Capture the view after the matching state worker
    # has published its synthetic transition, avoiding a split read in the mock.
    if flag('open') or flag('closed'):
        wanted='SR done ' if flag('closed') else 'SR open '
        until_real=time.monotonic()+.25
        while time.monotonic()<until_real:
            if any(wanted in f.read_text() for f in root.glob('20*/actions.log')): break
            time.sleep(.01)
    od0,ex0,v=account_now()
    if flag('manual') and case in ('switch','fault'):
        mark('recovery_view')
        time.sleep(.35)
    if case=='db' and flag('open') and not flag('db_fault'):
        mark('db_fault')
        od0=od0+[dict(od[1],OrderId='877799988',OrderState='Working',Filled=0)]
    print(database(od0,ex0,now()))
    print('VIEW '+json.dumps(v))
    print('RESULT: COMPLETE')
elif name.endswith(('_enable.py','_disable.py')):
    src=Path(path).read_text()
    enable=name.endswith('_enable.py')
    assert 'check_cal_click(ACCOUNT' in src and 'Rollback DEMO' not in src
    if case=='hang' or (case=='queued_off' and not enable):
        mark('hung')
        while not flag('attempt'): time.sleep(.01)
        sys.exit(1)
    # Execute actual bundled dispatch predicate without UI libraries or arbitrary Windows I/O.
    import ast
    tree=ast.parse(src)
    keep=[node for node in tree.body if (isinstance(node,ast.FunctionDef) and node.name in
          ('history','check_cal_click','inventory','database_agrees','clearance','check_view','order_terms','execution_terms','demand','number'))
          or (isinstance(node,ast.Assign) and getattr(node.targets[0],'id',None) in ('EVIDENCE','EXPIRES'))]
    ns=dict(re=re,datetime=datetime,timedelta=timedelta)
    exec(compile(ast.Module(body=keep,type_ignores=[]),name,'exec'),ns)
    evidence=ns['EVIDENCE']
    data,run,trade,closed=state(now())
    trades,fills,v=account_now()
    bo,bx=h.base_rows()
    home=h.build_home(bo+trades,bx+fills,h.record(not trade),data)
    try:
        os.environ['HOME']=home
        folder=Path(home)/'Documents/NinjaTrader 8/FastEval50K'
        (folder/(h.ACC+'.lock')).touch()
        (folder/(h.ACC+'.txt.heartbeat')).write_text('\n'.join(k+'='+v for k,v in evidence['flags'].items()))
        if flag('manual'): (folder/(h.ACC+'.manual')).touch()
        time.time=lambda: now()
        ns['check_cal_click'](h.ACC,enable,ns['EXPIRES'],evidence,json.loads(mask(json.dumps(v))))
    finally:
        shutil.rmtree(home)
    mark('enable' if enable else 'off')
    if case in ('back','stall','last','expired','kill','guard','term') and enable:
        mark('disturb')
        time.sleep(.15)
    if case=='ui_fail':
        print('Order Confirmation left open\n[exit 1]')
        sys.exit()
    print("enabled accounts: ['DEMO']" if enable else 'enabled accounts: []')
else:
    src=Path(path).read_text()
    if 'MODE = "CAL"' in src:
        assert flag('off')
        def mutate(files):
            mark('record_fault')
            (files/(h.ACC+'.txt')).write_bytes(b'bad')
        code,result=evaluate(od,ex,(root/'rawlog').read_text().splitlines(),source=src,mutation=mutate if case=='record' else None)
        print(result)
        assert code==0
    elif 'MODE = "FLAT"' in src:
        if on and not flag('off'):
            if case=='hang_b3':
                mark('hung')
                while not flag('attempt'): time.sleep(.01)
            mark('watch')
        elif flag('off') or flag('manual'):
            assert 'STOP_PIN = ""' not in src
        print('RESULT: RECONCILED')
    else:
        assert 'MODE = "ACCOUNT"' in src
        print('RESULT: RECONCILED')
print('[exit 0]')
