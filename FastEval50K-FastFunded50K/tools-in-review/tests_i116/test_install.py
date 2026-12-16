"""Both stage pins, independent identity, roles, seed, guard and notice checks. No real transports."""
from common import *
import ast
from types import SimpleNamespace as Obj
from cal_service import Worker,Service
import cal_service

def run(args,rc=0,env=None):
    res=subprocess.run(args,text=True,capture_output=True,env=env,timeout=10)
    assert (res.returncode==rc if rc is not None else res.returncode!=0),(args,res.returncode,res.stderr[-300:])
    return res.stdout

def reject(fn,*args):
    try:fn(*args)
    except (ValueError,KeyError,FileExistsError,FileNotFoundError):return
    raise AssertionError(fn.__name__)

with tempfile.TemporaryDirectory(dir=ROOT/'.tmp') as d:
    d=Path(d)
    tools=d/'tools'
    shutil.copytree(H,tools,ignore=shutil.ignore_patterns('*.before_*','20??-??-??','cal_evidence'))
    legacy=[l.replace('FastEval50K v37','FastPass50K v33') for l in PREV]
    old=d/'receipt'
    old.write_text(f'FastPass50K v33 {DAY} {R2} {A11} {pin(legacy)} {G}\n')
    for build,day in [('v36','2026-12-17'),('v37','2026-12-18')]:
        inst=tools/'install_next'
        (d/build).mkdir()
        shutil.copy(ROOT/build/'FastEval50K.cs',d/build)
        stage=['bash',inst/'stage.sh',day,build,old]
        run(stage[:-2]+['v35',old],None)
        run(stage[:-1]+['Unknown'],None)
        run(stage)
        run(stage,None)
        I=inst/day
        assert pins.digest(I/'FastEval50K.cs')==pins.BUILDS[build]
        assert not (I/'qualified').exists() and not (I/'10_loaded_mvid.txt').exists()
        run(['python3',inst/'pins.py','verify_stage',day,build,old])
        for action in ('remove','check'):
            src=(I/('old_'+action+'.py')).read_text()
            compile(src,action,'exec')
            assert 'STRATEGY = "FastPass50K"' in src
        assert 'FastPass50K' in (I/'old_read.ps1').read_text()
        assert 'FastEval50K' in (tools/'state_read.ps1').read_text()
        prev=d/'prev'
        prev.write_text(sr(legacy,D-2500,R2,frozen=D-3010))
        verify=['python3',I/'old_eval.py','stopped',prev,'--day',DAY,'--run',R2,'--route','r2','--expect-recovery','False',
                '--min-audit',A11,'--build','v33','--mvid',G]
        run(verify)
        for a,b in [(R2,R1),(G,G.replace('4e','5e')),('v33','v37'),(A11,'2026-12-15')]:
            run([b if k==a else k for k in verify],None)
        good=prev.read_text()
        prev.write_text(good.replace(pin(legacy).split(':')[1],'b'*64))
        reject(pins.bind,I,prev,build)
        prev.write_text(good)
        pins.bind(I,prev,build)
        ps=(I/'04_place.ps1').read_text()
        assert ps.index('::Open($locks')<ps.index('Digest $old')<ps.index('::Move($old, $backup)')<ps.index('::Copy($src, $new, $false)')
        assert 'StrategyArchive\\'+day in ps and not any(s in ps for s in ('Remove-Item','Delete('))
        assert pin(legacy).split(':')[1] in ps and '$placed = $true' in (I/'old_excluded.ps1').read_text()
        text=(inst/'install_next.sh').read_text()
        assert text.index('for a in remove check')<text.index('04_place.ps1')<text.index('ns_compile5')<text.index('run_queue base')<text.index('run_queue extreme')<text.index('12_empty.txt')<text.index('> "$I/qualified"')
        print('I1',build,'stage, receipt, wrong audit/run/hash/module/label, lock order and exclusion PASS')
        for role in ('base','extreme'):
            tag=day.replace('-','')
            suffix=tag+'160055001'
            qfile=I/(role+'-attempt.json')
            pins.attempt(I/(role+'.json'),qfile,role,tag,suffix)
            q,=json.loads(qfile.read_text())
            original=(ROOT/'tests_i111/test_install.py').read_text()
            # Retain the earlier grid/readback and four negative Output controls with staged role arguments.
            body=original[original.index('        sa={'):original.index('        print("OK",role')]
            import textwrap
            body=textwrap.dedent(body).replace('"FastEval50K v35, module "','"FastEval50K "+build+", module "')
            body=body.replace('label.replace("v35"','label.replace(build').replace('"v35",G]','build,G,role,tag,suffix]')
            exec(body)
            good=qfile.read_text()
            for bad in ([q,q],[],[dict(q,params=pins.template('base',tag)[0]['params'])],
                        [dict(q,params_required=[])],[dict(q,capture_output=False)],[dict(q,instrument='MNQ 03-27')]):
                qfile.write_text(json.dumps(bad))
                reject(pins.verify,qfile,role,tag,suffix)
                run(['python3',inst/'check_meta.py',I/'meta',qfile,'2020-01-01 10:00',I/'output',build,G,role,tag,suffix],None)
            qfile.write_text(good)
            reject(pins.attempt,I/(role+'.json'),qfile,role,tag,suffix)
        print('I2',build,'grid/labels and role substitution, multiple jobs, missing params, suffix and destination PASS')
    fake=d/'fake.csv'
    fake.write_text('price,qty\n1,1\n')
    run(['python3',H/'compare_full.py',fake,fake],1)
    installed=d/'install'/EVENING
    staged(installed)
    rid=pins.single(installed/'10_seed_attempt.txt')
    reject(pins.seed,installed,BUILD,rid)
    for f in ('10_seed_attempt.txt','10_loaded_mvid.txt','10_seed_output_verified.txt',rid+'/eval_output_verified.txt'):
        path=installed/f
        good=path.read_text()
        path.write_text(good.replace('4e30','4f30').replace('160101','160102'))
        reject(pins.seed,installed,BUILD)
        path.write_text(good)
    assert pins.seed(installed,BUILD)==G
    assert '|| stop "paper configuration backup"' in text and 'rm -f "${4%.csv}' not in text
    print('I2/I3 self-comparison, seed insertion, mutation, overwrite and checked paper backup PASS')
    # Every adverse guard result must prevent dispatch in a fully local wrapper copy.
    sentinel=d/'dispatched'
    maskpy=d/'mask.py'
    maskpy.write_text('import sys\nsys.stdout.write(sys.stdin.read())')
    for filename in ('job.sh','run.sh'):
        (d/filename).write_text(f'touch "{sentinel}"\nexit 1\n')
    temp=tools/'box_ps.sh'
    temp.write_text(temp.read_text().replace('T=$S/a7','T='+str(d)).replace('/mnt/data/orderflox-research/playback/mask.py',str(maskpy)))
    guard=d/'guard.sh'
    env=dict(os.environ,CAL_JOB=str(d/'job.sh'),CAL_GUARD=str(guard),CAL_MASK=str(maskpy),CAL_EVIDENCE=str(d),TMPDIR=str(d))
    for code in (None,0,2,127,124):
        if code is not None:guard.write_text(f'exit {code}\n')
        for cmd in (['box_ps.sh',tools/'state_read.ps1'],['row_setup.sh','flat','50565.08','-','1'],['enable_row.sh','flat'],
                    ['disable_row.sh','flat_a8'],['reconcile.sh','ACCOUNT','-']):
            run(['bash',tools/cmd[0],*cmd[1:]],7,env)
            assert not sentinel.exists()
    guard.write_text('sleep 10\n')
    run(['bash',temp,tools/'state_read.ps1'],7,env)
    assert not sentinel.exists()
    guard.write_text('exit 1\n')
    run(['bash',temp,tools/'state_read.ps1'],None,env)
    assert sentinel.exists()
    print('I4 five wrappers, missing guard, exit 0/2/127/124, actual timeout and dispatch only on 1 PASS')
    checker=(H/'enable_row.sh').read_text().split("<<'PY'")[1].split('\nPY\n')[0].split('\n',1)[1]
    check=d/'notice.py'
    check.write_text(checker)
    for p in (ROOT/'tests_1216/a3_cases').glob('*.txt'):
        run([sys.executable,check,p],None)
        run([sys.executable,ROOT/'tests_1216/a3_check_new.py',p],0 if p.name.startswith('p_') else None)
    lines=(ROOT/'tests_1216/a3_cases/p_doc.txt').read_text().splitlines()
    changed='\n'.join(l for l in lines if 'rollback' not in l.lower())
    x=d/'notice'
    for data in (changed,changed.replace('exit 1','exit 0'),changed.replace('Order Confirmation','Warning'),changed+'\nSTOP',changed.replace('True','False')):
        x.write_text(data)
        run([sys.executable,check,x],0 if data==changed else None)
    print('A3 all 19 original transcripts now rejected, updated success and four negatives PASS')
    for name in ('fp_1_configure_v18.py','fp_2_press_ok_v18.py'):
        text=(H/name).read_text()
        assert not any(k in text for k in ('send_keys','mouse.click','S.set_text','S.set_check','S.set_combo'))
        ns=dict(pid=8,time=time,EXPIRES=time.time()+10,GetForegroundWindow=lambda:7)
        funcs=[n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name in ('fresh','scope','scoped')]
        exec(compile(ast.Module(body=funcs,type_ignores=[]),name,'exec'),ns)
        form=Obj(handle=7,is_visible=lambda:True,is_enabled=lambda:True,window_text=lambda:'Strategies')
        other=Obj(handle=9,is_visible=lambda:True,element_info=Obj(class_name='X'),window_text=lambda:'Unknown',iface_window=Obj(CurrentIsModal=True))
        windows=[form]
        ns['ntui']=Obj(nt_windows=lambda p:windows)
        ns['scope'](form)
        for bad in ([form,other],[form,form],[]):
            windows=bad
            try:ns['scope'](form)
            except RuntimeError:pass
            else:raise AssertionError(name)
        windows=[form]
        ns['EXPIRES']=0
        try:ns['scope'](form)
        except RuntimeError:pass
        else:raise AssertionError(name)
    assert 'disabled.get_toggle_state() != 0' in text and 'EXPECTED_FORM' in text
    print('S8 modal, ambiguity, expiry and pre-save guards PASS')
    w=Worker.__new__(Worker)
    w.end=w.wall=1
    w.real=time.monotonic()+20
    w.proc=Obj(poll=lambda:0)
    w.label='ready'
    reject(w.ready,Obj(elapsed=1,now=0))
    reject(w.ready,Obj(elapsed=0,now=1))
    args=[DAY,'18:30','50565.08',R2,'r2',G,BUILD]
    (d/'clock').write_text(f'{D-940} 0')
    os.environ['CAL_MOCK_DIR']=str(d)
    service=Service(args)
    service.admission()
    assert 'owns the lock' in subprocess.run(['bash',H/'cal_supervisor.sh',*args],
        capture_output=True,text=True,timeout=5).stderr
    for name in ('flat','session','rehearsed','approved','qualified','target.env'):
        path=installed/name
        good=path.read_text()
        path.write_text(good+'WITHDRAWN\n')
        reject(service.admission)
        path.write_text(good)
    for val in ('2026-12-15','2026-12-14T23:32:00Z'):
        for name in ('flat','approved'):
            path=installed/name
            path.write_text(path.read_text().replace(A11,val))
        reject(service.admission)
        for name in ('flat','approved'):
            path=installed/name
            path.write_text(path.read_text().replace(val,A11))
    run(['bash',H/'cal_supervisor.sh','--dry-run',DAY,'18:31',*args[2:]],2,env)
    print('S5/S9 expired ready results and authorization, schedule, clock and audit negatives PASS')
