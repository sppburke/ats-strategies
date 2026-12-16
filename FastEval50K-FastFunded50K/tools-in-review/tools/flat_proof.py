"""Bind the supervised A checkpoints and assemble their standalone Windows jobs."""
import json
import re
import sys
from pathlib import Path
from cal_check import snapshot, require, utc, record
from install_next.pins import single, digest, unique
from log_grammar import g_st

H = Path(__file__).resolve().parent
WINDOWS = (H/'flat_state.py').read_text(encoding='ascii')


def script(call):
    # All embedded arguments are numbers or validated hashes and fixed keys.
    body = WINDOWS+'\nimport sys\n'+call+'\n'
    compile(body,'flat Windows check','exec')
    return ("@'\n"+body+"'@ | python.exe -I - $d\n"
            "if ($LASTEXITCODE -ne 0) { throw 'flat evidence unavailable' }\n")


def write(path, data):
    with Path(path).open('x') as out:
        out.write(data)


def proof(path, stopped=False):
    k,logs,seg = snapshot(path)
    record(k,k['rec.lastEod'],'-')
    keys = {'dispatchUtc','lastCompletedAuditUtc','completed','held','run','manualHold','stateOk',
            'validated','recoveryRequired'}
    for prefix in ('hb1.','hb2.'):
        require({v[4:] for v in k if v.startswith(prefix)}==keys, 'unexpected heartbeat fields')
    def files(label):
        return json.loads(k['flat.'+label],object_pairs_hook=unique)
    first,last = files('before'),files('after')
    expected = {'txt','txt.heartbeat','log','lock'}
    if k['files.manual']=='1':
        require(k['files.manual.gate']=='1','manual request without gate')
        expected.add('manual')
    if k['files.manual.gate']=='1':
        expected.add('manual.gate')
    for sample in (first,last):
        require(sample.keys()==expected,'missing state file')
        for row in sample.values():
            require(len(row)==5 and all(type(v)==int for v in row[:4]) and row[1] and row[3]>=0 and
                    re.fullmatch('[a-f0-9]{64}',row[-1]),'invalid file identity')
    require(all(first[s]==last[s] for s in first if stopped or s!='txt.heartbeat')
            and last['txt'][-1]==k['recordHash'] and last['txt.heartbeat'][-1]==k['heartbeatHash']
            and last['log'][-1]==k['log.sha256'],'unstable or inconsistent state')
    require(bool(g_st(seg[-1]))==stopped,'wrong stop disposition')
    return last


def read_job(dest, previous='-'):
    base = (H/'state_read.ps1').read_text()
    prefix = None
    if previous!='-':
        k,_,seg = snapshot(previous)
        prefix = proof(previous,bool(g_st(seg[-1])))['log'][-2:]
    marker = '"nowUtc="'
    require(base.count(marker)==1,'unexpected SR template')
    before = script(f"flat_probe(sys.argv[1], 'before', {prefix!r})")
    after = script(f"flat_probe(sys.argv[1], 'after', {prefix!r})")
    write(dest,base.replace(marker,before+marker)+'\n'+after)


def request_job(dest):
    base = (H/'manual_on.ps1').read_text()
    marker = '    finally { $gate.Dispose() }'
    require(base.count(marker)==1,'unexpected gate template')
    # Capture the created switch and gate before giving up the exclusive gate.
    start, end = base.split(marker)
    start, close = start.rsplit('    }',1)
    capture = script("flat_probe(sys.argv[1], 'request')")
    write(dest,start+capture+'    }'+close+marker+end)


def link(previous, current, kind):
    old,logs,_ = snapshot(previous)
    new,later,seg = snapshot(current)
    a = proof(previous,kind=='restart')
    b = proof(current,kind=='stop')
    require(later[:len(logs)]==logs and new['recordHash']==old['recordHash'] and
            utc(new['nowUtc'])>utc(old['nowUtc2']) and a['lock']==b['lock'] and
            a['log'][:2]==b['log'][:2], 'accepted history or inventory changed')
    if kind!='restart':
        require(old['hb2.run']==new['hb2.run'] and a['txt']==b['txt'], 'record or run replaced')
    if kind=='request':
        path = Path(current).parent/'A6.request'
        value, = [l.split('=',1)[1] for l in path.read_text().splitlines() if l.startswith('flat.request=')]
        request = json.loads(value,object_pairs_hook=unique)
        require('manual' not in a and request.keys()==b.keys() and
                all(b[s]==request[s] for s in ('manual','manual.gate','txt','lock')) and
                ('manual.gate' not in a or a['manual.gate']==b['manual.gate']), 'request replaced')
    elif kind=='restart':
        require(a['manual.gate']==b['manual.gate'] and 'manual' in a and 'manual' not in b and
                new['hb2.run']!=old['hb2.run'], 'release, restart or gate lost')
    else:
        require(kind in ('advance','stop') and a.keys()==b.keys() and
                all(a[s]==b[s] for s in a if s not in ('log','txt.heartbeat')), 'switch or gate changed')
    if kind=='stop':
        require('manual.gate' in b and later[:-1]==logs and g_st(seg[-1])[5]==new['hb2.run'],
                'expected only the matching final stop after authorized history')
        latest = Path(previous).parent
        dispatch, audit, heart = single(latest/'heartbeat').split()
        require(re.fullmatch('[a-f0-9]{64}',heart) and utc(dispatch)<=utc(audit) and
                audit==single(latest/'latest') and utc(audit)>=utc(old['hb2.lastCompletedAuditUtc'])
                and ((new['hb2.lastCompletedAuditUtc']==audit and new['hb2.dispatchUtc']==dispatch
                      and new['heartbeatHash']==heart) or
                     utc(new['hb2.dispatchUtc'])>utc(audit)), 'lost dispatch heartbeat')
    return b


def accepted(folder,label):
    d = Path(folder)
    active,tag,manual = {'A8':('A7','flat_a8',True),'A12':('A11','flat_a12',False)}[label]
    sr = d/(label+'.sr')
    k,_,_ = snapshot(sr)
    run = k['hb2.run']
    stop = k['log.count']+':'+k['log.sha256']
    se = sr.with_suffix('.se').read_text().splitlines()
    require(se[-1]=='VERDICT stopped: PASS | run '+run and
            ['A10 release argument (log lines:digest): '+stop]==[l for l in se if l.startswith('A10 release argument')],
            'unaccepted stopped state')
    source = d/tag/'sr'
    link(d/(active+'.sr'),source,'advance')
    files = link(source,sr,'stop')
    require(('manual' in files)==manual,'wrong switch disposition')
    # Keep the original local observations immutable across separate Bash checkpoints.
    originals = [sr, sr.with_suffix('.se'), source, source.parent/'heartbeat', source.parent/'latest',
                 d/(active+'.sr'),d/(active+'.se'),d/'off_mode']
    if manual:
        link(d/'A4.sr',d/'A5.sr','advance')
        link(d/'A5.sr',d/'A7.sr','request')
        originals.extend(d/name for name in ('A4.sr','A4.se','A5.sr','A5.se','A6.request'))
    else:
        load(d/'A8.json')
        link(d/'A8.sr',d/'restart.sr','restart')
        link(d/'restart.sr',d/'A11.sr','advance')
        originals.extend(d/name for name in ('A8.json','R1.csv','A10.release','restart.sr','restart.se'))
    return dict(run=run,day=k['rec.lastEod'],stop=stop,files=files,
                originals={str(f.relative_to(d)):digest(f) for f in originals})


def seal(folder,label):
    data = accepted(folder,label)
    write(Path(folder)/(label+'.json'),json.dumps(data,sort_keys=True)+'\n')


def load(path):
    p = Path(path)
    data = json.loads(single(p),object_pairs_hook=unique)
    require(data==accepted(p.parent,p.stem),'stopped evidence changed')
    return data


def release_job(dest,path):
    data = load(path)
    require(Path(path).stem=='A8','wrong release source')
    source = (H/'manual_release.ps1').read_text()
    marker = "    throw 'A8 binding required'"
    require(source.count(marker)==1,'missing release template')
    write(dest,source.replace(marker,script(
        (H/'flat_release.py').read_text(encoding='ascii')+'\nflat_release(sys.argv[1], '+repr(data['files'])+')')))


def bind_job(job,path,day,run,stop):
    data = load(path)
    require((data['day'],data['run'],data['stop'])==(day,run,stop),'wrong stopped FLAT evidence')
    p = Path(job)
    text = p.read_text()
    require(text.count('FLAT_PROOF = None')==1,'unexpected FLAT template')
    text = text.replace('FLAT_PROOF = None',WINDOWS+'\nFLAT_PROOF = '+repr(data))
    compile(text,str(p),'exec')
    p.write_text(text)


if __name__=='__main__':
    command,*args = sys.argv[1:]
    {'read':read_job,'request':request_job,'link':link,'seal':seal,
     'release':release_job,'bind':bind_job}[command](*args)
