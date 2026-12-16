"""Complete, guarded Bash checkpoints with real generated jobs and local UI/transport mocks."""
from common import *
import concurrent.futures


def case(build,fault=''):
    with machine() as (d,tools,env):
        env.update(BUILD=build,FLAT_OFF_MODE='owner' if fault=='owner' else 'interlocked',FAULT='')
        def run(args,good=True):
            r=subprocess.run(['bash',*args],env=env,capture_output=True,text=True,timeout=45)
            if bool(r.returncode)==good:
                print('unexpected result',build,fault,r.stdout[-1100:],r.stderr[-500:])
                for log in list(d.rglob('*.txt'))+list(d.rglob('*.se')):
                    out=log.read_text()
                    if 'Traceback' in out or 'FAIL ' in out:
                        print(log.name,out[:1700])
                raise AssertionError((build,fault,args[1:]))
            return r.stdout
        inst=tools/'install_next'
        shutil.copytree(ROOT/build,d/build)
        receipt=d/'old'
        receipt.write_text(f'FastPass50K v33 {DAY} {R2} {A11} {pin(PREV)} {G}\n')
        run([inst/'stage.sh',EVENING,build,receipt])
        I=inst/EVENING
        old=d/'prev.sr'
        old.write_text(sr(PREV,D-2500,R2,frozen=D-3010))
        pins.bind(I,old,build)
        suffix=TAG+'160101123'
        rid='fasteval_eval_base_'+TAG+'_'+suffix
        a=I/rid
        a.mkdir()
        (I/'10_seed_attempt.txt').write_text(rid+'\n')
        pins.attempt(I/'base.json',a/'eval_queue_attempt.json','base',TAG,suffix)
        (a/'eval_output_verified.txt').write_text(f'FastEval50K {build}, module {G}, Calculate=OnBarClose\n')
        pins.seed(I,build,rid)
        (I/'qualified').write_text(f'FastEval50K {build} {G}\n')
        E=I/'flat_evidence'
        env.update(CAL_EVIDENCE=str(E),INSTALL_DIR=str(I))
        script=tools/'flat_steps.sh'
        text=script.read_text().replace('$(date +%F)',EVENING).replace('$(date +%H%M)','1701').replace('sleep 8','true').replace('sleep 10','true')
        text=re.sub(r'  boundary=.+','  boundary=$(cat "$I/$first.utc")',text)
        script.write_text(text)
        disable=tools/'disable_row.sh'
        disable.write_text(disable.read_text().replace('$EPOCHSECONDS','$(cat "$MOCK/clock")')
            .replace(' - EPOCHSECONDS',' - $(cat "$MOCK/clock")').replace('(( EPOCHSECONDS <','(( $(cat "$MOCK/clock") <')
            .replace('< /dev/tty','<<< OFF'))
        (I/'A4.utc').write_text(utc(T-50))
        (I/'restart.utc').write_text(utc(D-3460))
        (d/'index').write_text('0')
        (d/'trace').touch()
        raw=states(build)
        for phase in ('setup','first','second','finish'):
            if phase in ('first','second'):
                (d/'clock').write_text(str(T+40 if phase=='first' else D-3280))
            if phase in ('second','finish'):
                (E/('R1.csv' if phase=='second' else 'R2.csv')).write_text(
                    'DEMO,Simulation,0,BEGIN,2026-12-15T23:00:00Z,50565.08\nDEMO,Simulation,1,END,2026-12-15T23:45:00Z,50565.08\n')
            fail_at=('first' if fault in ('no-gate','request-replaced','prepare-gate','first-providers','first-missing') else
                     'finish' if fault.startswith(('read','after-','receipt')) else 'second')
            bad=bool(fault and fault!='owner' and phase==fail_at)
            if bad:
                env['FAULT']=fault
                if fault=='guard':(d/'guard').write_text('exit 7')
                if fault=='receipt':
                    p=E/'A11.se'
                    p.write_text(p.read_text().replace(utc(D-3301),utc(D-3302)))
                if fault=='receipt-old':
                    p=E/'A6.request'
                    p.write_text(p.read_text()+'\n')
            output=run([script,phase,EVENING,build],not bad)
            ops=(d/'trace').read_text()
            if bad:
                assert not (I/'flat').exists() and not (E/(phase+'.ok')).exists()
                expected=0 if phase=='first' else 2 if phase=='finish' or fault.startswith('stop-') or fault=='uncertain' else 1
                assert ops.count('toggle ')==expected,(fault,ops,output[-200:])
                if fault.startswith('release-'):
                    assert 'release' not in ops and ops.count('enable')==1
                if fault in ('audit','manual','late','db','providers','missing','denied','uncertain','commit') or fault.startswith('final-'):
                    assert 'switch flat_a12' in ops,(fault,ops)
                if fault.endswith('providers'):assert 'provider vetoes' in ops,ops
                if fault.startswith('read'):assert ops.count('stopped FLAT')==3,ops
                print(build,fault,'veto',next((l for l in ops.splitlines() if l.startswith('provider vetoes')),''),flush=True)
                return
            assert 'PASS '+phase in output,(phase,output)
        assert ops.count('toggle ')==(0 if fault=='owner' else 2) and ops.count('release')==1 and ops.count('stopped FLAT')==5,ops
        assert (I/'flat').read_text()==f'{DAY} {R2} {utc(D-3301)} {pin(raw[-1][0])} {G} {build}\n'
        print(build,env['FLAT_OFF_MODE'],'all four checkpoints, actual UIA calls, A10 and A13 receipt PASS',flush=True)


if __name__=='__main__':
    faults=('owner first-providers first-missing session cash reuse fault run build module audit manual late db guard no-gate request-replaced prepare-gate '
            'providers denied missing uncertain commit final-db final-replace-manual.gate final-txt final-txt.heartbeat final-extra '
            'stop-session stop-cash stop-record stop-gate stop-tie restart-gate release-txt release-txt.heartbeat release-replace-manual '
            'release-replace-manual.gate release-log release-extra read1-txt read2-both read2-switch read2-txt.heartbeat '
            'read2-replace-manual.gate read2-extra read2-log read2-txt receipt receipt-old after-remove').split()
    jobs=[('v39',f) for f in sys.argv[1:]] if sys.argv[1:] else [(b,'') for b in ('v37','v38','v39')]+[('v39',f) for f in faults]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for f in [pool.submit(case,*j) for j in jobs]:f.result()
