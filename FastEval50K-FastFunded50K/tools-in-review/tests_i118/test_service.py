from common import *
import signal,concurrent.futures
args=['bash',H/'cal_supervisor.sh',DAY,'18:30','50565.08',R2,'r2',G,BUILD]
cases=dict(db=3,lost=3,latefault=3,fault=3,switch=3,regress=3,record=3,watch_guard=3,unapproved=2,clean=0,timed=0,hang=3,hang_b3=3,manual_fail=3,existing=3,sr_fail=3,b3=1,connection=3,
           reserved=3,bracket=3,refused=3,ui_fail=3,guard=3,miss=1,exit3=3,watch_sr=3,last=3,back=3,stall=3,
           expired=3,expired_sr=3,kill=3,term=3,stale=3,stale_ack=3,conflict=3,unverified=3,queued_off=3,inspect_fail=3,
           setup_hang=3,recovery_hang=3,term_c=3,delivery=4,nostart=3,changed=3,kill_between=3,kill_recovery=3)
def test(case):
    parent=Path(tempfile.mkdtemp(dir=ROOT/'.tmp'))
    root=parent/case
    root.mkdir()
    for name,kind in [('box_ps','ps'),('job','job')]:
        (root/(name+'.sh')).write_text(f'exec python3 "{ROOT}/tests_i118/machine.py" {kind} "$@"\n')
    (root/'guard.sh').write_text('[[ $(basename "$CAL_MOCK_DIR") == guard && -f $CAL_MOCK_DIR/enable ]] && exit 0\nexit 1\n')
    (root/'mask.py').write_text('import sys\nsys.stdout.write(sys.stdin.read())\n')
    (root/'findings').mkdir()
    install=root/'install'/EVENING
    staged(install)
    if case=='unapproved':
        with (install/'approved').open('a') as f: print('WITHDRAWN',file=f)
    def clock(now,elapsed):
        (root/'tmp').write_text(f'{now} {elapsed}\n')
        (root/'tmp').replace(root/'clock')
    start=D-1050
    now=start
    mono=0
    clock(now,mono)
    env=dict(os.environ,CAL_MOCK_DIR=str(root),TMPDIR=str(parent),TZ='America/Chicago',PYTHONDONTWRITEBYTECODE='1')
    def launch():
        return subprocess.Popen(args,env=env,stdout=subprocess.DEVNULL,stderr=(root/'stderr').open('ab'))
    p=launch()
    changed=False
    stop=time.monotonic()+240
    while p.poll() is None:
        if time.monotonic()>stop:
            p.kill()
            raise AssertionError(str(root)+' stuck')
        time.sleep(.085 if now<D-910 or (root/'attempt').exists() or (root/'closed').exists() else .05)
        now+=1
        mono+=1
        if case=='stall' and changed and not (root/'attempt').exists():
            now-=1
        if case in ('kill_between','kill_recovery') and not changed and (root/'obligation.json').exists():
            journal=json.loads((root/'obligation.json').read_text())
            if ((case=='kill_between' and journal['run'] and not journal['queue']) or
                    (case=='kill_recovery' and journal.get('protective') and (root/'manual').exists())):
                changed=True
                p.kill()
                assert p.wait()==-signal.SIGKILL
                p=launch()
        if not changed and any((root/f).exists() for f in ('hung','disturb','expire','c_wait')):
            changed=True
            if case=='kill':
                p.kill()
                assert p.wait()==-signal.SIGKILL and (root/'obligation.json').exists()
                p=launch()
            if case in ('term','term_c'):
                p.terminate()
            if case=='back': now-=100
            if case=='stall': now-=1
            if case=='last': now=D+1501
            if case in ('hang','hang_b3','setup_hang','expired','expired_sr','queued_off'):
                now={'hang':D-900,'hang_b3':D-300,'setup_hang':D-900,'expired':now+56,
                     'expired_sr':now+24,'queued_off':now+16}[case]
                mono=now-start
        if case=='changed' and (root/'obligation.json').exists() and not changed:
            (install/'approved').write_text('withdrawn\n')
            changed=True
        clock(now,mono)
    actions=''.join(f.read_text() for f in sorted(root.glob('20*/actions.log')))
    ops=(root/'operations').read_text() if (root/'operations').exists() else ''
    details=(case,p.returncode,str(root),actions[-1600:],(root/'stderr').read_text()[-500:])
    assert p.returncode==cases[case] and not (root/'stderr').read_text(),details
    assert not any(x in actions+ops for x in ('dialog_confirm','pos_close','manual_release','order_cancel','conf_ok.py'))
    assert sum(n.endswith('_disable.py') for n in ops.splitlines())<=1,details
    assert bool((root/'obligation.json').exists())==(p.returncode in (3,4)),details
    if case not in ('unapproved','clean','timed','guard'):
        assert 'manual_on.ps1' in ops and '_ABORT_' in actions,details
    if case=='unapproved': assert not ops,details
    if case in ('clean','timed'):
        assert 'CAL RECONCILED' in actions and '50564.14' in actions and 'ROW OFF confirmed' in actions and 'manual_on' not in ops,details
    if case in ('b3','miss','exit3'):
        assert (root/'off').exists() and '--route emergency' in actions and '--drill 18:30' in actions,details
    if case=='exit3': assert 'reconcile_ACCOUNT' in actions,details
    if case=='unverified': assert 'actual-submission-deadline' in actions,details
    if case=='expired_sr': assert 'watch-SR-timeout' in actions,details
    if case=='last': assert 'last-deadline' in actions and 'manual_on rc=0' in actions,details
    if case in ('stall','back'): assert 'clock-disagreement' in actions,details
    if case=='watch_sr': assert 'SR-unavailable-30s' in actions,details
    if case in ('hang','hang_b3','setup_hang'):
        req=int(next(l.split()[0] for l in ops.splitlines() if 'manual_on' in l))
        assert D-(300 if case=='hang_b3' else 900)<=req<D-(300 if case=='hang_b3' else 900)+9,details
    if case in ('reserved','bracket','refused','conflict','unverified'):
        assert '--marked' in actions,details
    if case.startswith('kill'):
        assert 'recovery only' in actions and ops.count('_enable.py')==1,details
    if case=='delivery':
        assert list(root.glob('*.pending')),details
        (root/'unavailable').rename(root/'findings')
        retry=launch()
        assert retry.wait(timeout=8)==3 and not list(root.glob('*.pending')),details
    if case in ('recovery_hang','term_c'):
        assert 'c_wait' in [p.name for p in root.iterdir()],details
        if case=='recovery_hang': assert ops.split('tabs_full.py')[-1].count('state_read.ps1')>=2,details
    if case=='nostart': assert 'exclusive-lock' in actions and 'UNRESOLVED' in actions,details
    if p.returncode in (3,4):
        assert 'verified emergency shutdown' not in actions and 'UNRESOLVED' in actions,details
        if case not in ('exit3','inspect_fail','record','regress'):
            assert not (root/'off').exists(),details
    if case in ('regress','record'): assert (root/'off').exists(),details
    if case in ('fault','switch'): assert (root/'recovery_view').exists() and 'Interim HOLD' in actions,details
    if case=='record': assert (root/'record_fault').exists(),details
    if case=='watch_guard': assert 'watch-SR-failed-7' in actions,details
    if case=='db': assert (root/'db_fault').exists() and 'database inventory changed' in actions,details
    if case=='lost': assert 'protection gap' in actions,details
    if case=='latefault': assert 'safety fault' in actions,details
    for f in root.glob('20*/*'):
        if f.is_file(): assert h.ACC not in f.read_text(),f
    verdict=next((l.split('_ABORT_')[-1][:100] for l in actions.splitlines() if '_ABORT_' in l),'')
    print(case,'exit',p.returncode,'OFF',bool((root/'off').exists()),verdict,flush=True)
    shutil.rmtree(parent)
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futures=[pool.submit(test,c) for c in sys.argv[1:] or cases]
        for f in concurrent.futures.as_completed(futures):
            if f.exception(): print(f.exception(),flush=True)
    for f in futures: f.result()
