"""Offline v44 staging, replacement and funded predecessor checks with real prior source bytes."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from offline import BOT, HERE
from placement import sha

reviews = {40:37, 41:38, 43:40, 44:41}
builds = {v:(BOT/f'impl_v{v}/FastEval50K.cs').read_bytes() for v in (40,41,43)}
builds[44] = b'// synthetic candidate for offline tests only\n'
fp = (BOT/'impl_toolsfe/src/FastPass50K_v33.cs').read_bytes()
new = hashlib.sha256(builds[44]).hexdigest()
pins = (BOT/'install_fe/pins.env').read_text()
assert (HERE/'install_fe/pins.env').read_text() == pins+'V44=\n'
for v in (43,41,40):
    assert f'V{v}='+hashlib.sha256(builds[v]).hexdigest()+'\n' in pins
for tool in ('install_fe','install_ff'):
    path = f'{tool}/{tool}.sh'
    a,b = [(p/path).read_text() for p in (BOT,HERE)]
    start,end = ('if step 4 ','if step 5 ') if tool=='install_fe' else ('fe_pins=', '[[ "${NEW:-}"')
    assert a.split(start)[0]==b.split(start)[0] and a.split(end)[1]==b.split(end)[1]

def check(ok, label):
    global count
    if not ok:
        raise SystemExit('FAIL '+label)
    count += 1

def invoke(shell,*args,**env):
    return subprocess.run(['bash',shell,*args], cwd=work, capture_output=True, text=True,
                          env=dict(os.environ,HOME=str(work),ANYTIME='1',V44=new,**env))

def local(file):
    body = (root/file).read_text().replace(str(BOT),str(work))
    body = body.replace('/mnt/data/orderflox-research/box/guard.sh',str(work/'guard'))
    body = re.sub(r'^S=/tmp/.*$', 'T='+str(work), body, flags=re.M)
    return body.replace('python3 -I $PB/mask.py','cat')

def stage(v, fault=None):
    (work/'src').mkdir()
    dest = work/'src/FastEval50K.cs'
    dest.write_bytes(b'previous')
    rev = work/f'review_live{reviews[v]}/FastEval50K_v{v}.cs'
    impl = work/f'impl_v{v}/FastEval50K.cs'
    rev.parent.mkdir()
    impl.parent.mkdir()
    rev.write_bytes(builds[v] if v==44 else (BOT/rev.relative_to(work)).read_bytes())
    impl.write_bytes(builds[v])
    if fault in ('review','impl'):
        (rev if fault=='review' else impl).write_bytes(b'wrong')
    if fault=='backup':
        tag = subprocess.check_output(['date','+%m%d'],text=True).strip()
        (inst/f'FastEval50K_v{v}_{tag}.cs').write_bytes(b'wrong')
    pin = dict(empty='',short=new[:-1],uppercase=new.upper()).get(fault,new)
    (inst/'pins.env').write_text(pins+('' if fault=='missing' else 'V44='+pin+'\n'))
    for script in ('stage_fe.sh','install_fe.sh'):
        (inst/script).write_text(local('install_fe/'+script))
    p = invoke(inst/'stage_fe.sh',f'v{v}')
    target = inst/'target.env'
    if fault or (old and v==44):
        check(p.returncode==2 and dest.read_bytes()==b'previous' and not target.exists(),f'stage v{v} {fault}')
    else:
        check(p.returncode==0 and 'DONE' in p.stdout and dest.read_bytes()==builds[v]
              and 'NEW='+sha(dest) in target.read_text() and f"CHECK='FastEval50K v{v}, module '" in target.read_text()
              and f'BUILD=v{v}\n' in target.read_text() and next(inst.glob(f'FastEval50K_v{v}_*.cs')).read_bytes()==builds[v],
              f'stage v{v}')

def place(version, fault=None, target=44):
    (work/'src').mkdir()
    src = work/'src/FastEval50K.cs'
    src.write_bytes(builds[target])
    (inst/'target.env').write_text(f"BUILD=v{target}\nTAG=1217\nNEW={sha(src)}\nCHECK='FastEval50K v{target}, module '\n")
    (work/'put.sh').write_text('cp "$1" "$HOME/upload"\n' if fault!='upload' else 'echo damaged > "$HOME/upload"\n')
    (work/'run.sh').write_text(f'python3 -IB "{HERE}/tests/placement.py" "$1"\n')
    (inst/'install_fe.sh').write_text(local('install_fe/install_fe.sh').split('if step 5 ')[0])
    fe, legacy = work/'FastEval50K.cs',work/'FastPass50K.cs'
    legacy.write_bytes(b'altered' if fault=='legacy' else fp)
    before = sha(legacy)
    initial = builds.get(version,b'unknown')
    if version:
        fe.write_bytes(initial)
    allowed = pins+'V44='+hashlib.sha256(b'unknown').hexdigest()+'\n'
    if fault=='missing': allowed = 'V44='+new+'\n'
    if fault=='invalid': allowed = pins.replace('V41=','V41=X')
    if fault=='guard': (work/'guard').write_text('exit 0\n')
    (inst/'pins.env').write_text(allowed)
    def step():
        return invoke(inst/'install_fe.sh','4',V43=hashlib.sha256(initial).hexdigest(),BAD_RC='1' if fault=='transport' else '')
    p = step()
    record = inst/'04_fe_replaced_sha256.txt'
    upgrade = version in (43,41,40) and version < target and not old
    success = not fault and (upgrade or version in (None,target))
    assert sha(legacy)==before
    assert p.returncode==(0 if success else 9)
    if fault=='guard': assert not (work/'upload').exists()
    if success:
        assert (inst/'04_old_sha256.txt').read_text()==before+'\n'
    if upgrade and fault in (None,'transport'):
        assert record.read_text()==hashlib.sha256(initial).hexdigest()+'\n'
        if success:
            kept = fe.stat().st_mtime_ns
            assert step().returncode==0 and fe.stat().st_mtime_ns==kept and len(record.read_text().splitlines())==1
    else:
        assert not record.exists()
    check(fe.read_bytes()==(builds[target] if success or (upgrade and fault=='transport') else initial),
          f'placement {version} {fault}')

def funded(content, want):
    (inst/'pins.env').write_text(content)
    script = local('install_ff/install_ff.sh')
    # Stop directly after the real predecessor gate, before any staging or desktop work.
    block = script[script.index('[ -r "$B/install_fe/pins.env"'):script.index('[[ "${NEW:-}"')]
    (work/'pred').write_text('set -u\nB=$PWD\nstop(){ exit 9; }\n'+block+'echo "$FE_ALLOW"\n')
    p = invoke('pred')
    if want is None:
        check(p.returncode==9,'funded refusal')
    else:
        check(p.returncode==0 and p.stdout.strip()==', '.join("'"+hashlib.sha256(builds[v]).hexdigest()+"'" for v in want),
              'funded predecessor list')

def funded_place():
    # Use the supplied funded placement emulator, with only V44 in the Eval pin file.
    script = (BOT/'impl_toolsff/offline_tests.py').read_text()
    (work/'ps.py').write_text(script.split('ps_eval = r"""',1)[1].split('"""',1)[0])
    (inst/'pins.env').write_text('V44='+new+'\n')
    (work/'src').mkdir()
    src = work/'src/FastFunded50K.cs'
    src.write_bytes(b'// offline funded fixture')
    (work/'FastEval50K.cs').write_bytes(builds[44])
    (work/'FastPass50K.cs').write_bytes(fp)
    ff = work/'install_ff'
    ff.mkdir()
    (ff/'target.env').write_text(f"BUILD=v4\nTAG=1217\nNEW={sha(src)}\nCHECK='FastFunded50K v4, module '\n")
    (work/'put.sh').write_text('cp "$1" "$HOME/${2##*/}"\n')
    (work/'run.sh').write_text('python3 -IB "$HOME/ps.py" "$1" "$HOME" "$HOME"\n')
    (ff/'install_ff.sh').write_text(local('install_ff/install_ff.sh').split('if step 5 ')[0])
    p = invoke(ff/'install_ff.sh','4')
    assert sha(work/'FastEval50K.cs')==new and (work/'FastPass50K.cs').read_bytes()==fp
    if old:
        check(p.returncode==9 and not (work/'FastFunded50K.cs').exists(),'old funded refusal')
    else:
        check(p.returncode==0 and sha(work/'FastFunded50K.cs')==sha(src)
              and (ff/'04_fe_sha256.txt').read_text()==new+'\n','funded v44 step 4')

def cases():
    for v in reviews:
        for fault in (None,'review','impl','backup'):
            yield stage,(v,fault)
    for fault in ('empty','missing','short','uppercase'):
        yield stage,(44,fault)
    for version in (None,44,43,41,40,39):
        yield place,(version,)
    for fault in ('missing','legacy','upload','transport','guard'):
        yield place,(43,fault)
    yield place,(43,None,41)
    yield place,(40,None,43)
    if not old:
        yield place,(43,'invalid')
    prior = [43,41,40]
    yield funded,(pins,prior)
    yield funded,(pins+'V44=\n',prior)
    yield funded,(pins+'V44='+new+'\n',prior if old else [44]+prior)
    yield funded,('V44='+new+'\n',None if old else [44])
    for pin in (new[:-1],new.upper(),'invalid',"'"+new+"\nextra'"):
        yield funded,(pins+'V44='+pin+'\n',prior if old else None)
    yield funded_place,()

if __name__ == '__main__':
    assert os.environ.get('TOOLS44_OFFLINE') == '1', 'Run through tests/offline.py'
    for root in (BOT,HERE):
        old = root == BOT
        count = 0
        for fn,args in cases():
            with tempfile.TemporaryDirectory() as tmp:
                work = Path(tmp)
                inst = work/'install_fe'
                inst.mkdir()
                (work/'guard').write_text('exit 1\n')
                fn(*args)
        print('PASS','approved' if old else 'updated','installer cases',count)
