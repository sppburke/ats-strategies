"""Independent source, regression, seed and predecessor pins. All paths are local."""
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
INSTALL_BUILDS = {
    'v36': '110833028e287c9e2014dc1a245f3905d1dc1848cefa6f79a277b2068656d2ef',
    'v37': '6f4700027bd0ca797aa4bd30de9cff7b52f13207210076855251670202249949',
    'v38': '550efd26a21d1160f7a15fa1a5748a07a33e3fdc1a25bf3746422d356be9feaf',
    'v39': '15042cc43a987cd21ec6e36ccbac3093909fc71d230c31165cafa7440b9e164a',
}
# Keep the B and lab admission set unchanged. New pins are for installation only.
BUILDS = {k: INSTALL_BUILDS[k] for k in ('v36', 'v37')}
QUEUES = {
    'base': '9517d59a2ea8a03529f4f13b5fbd4431f11ee526ac780e58c31f7b111d6c9d13',
    'extreme': '70c62d93189dacaadef1a7642a8ce6f1b890af7327dbd03f19e20f911b48e1dd',
}
GUID = r'[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}'
PIN = r'[1-9][0-9]*:[a-f0-9]{64}'
AUDIT = r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,7})?Z'


def need(test, msg):
    if not test:
        raise ValueError(msg)


def single(path):
    b = Path(path).read_bytes()
    need(re.fullmatch(rb'[ -~]+\n', b), 'one complete ASCII receipt required')
    return b[:-1].decode()


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, data):
    with Path(path).open('x') as f:
        f.write(data)


def template(role, tag, suffix=''):
    dt.datetime.strptime(tag, '%Y%m%d')
    p = HERE.parent/'install_1216'/('queue_fastpass_eval_'+role+'_1216.json')
    need(digest(p) == QUEUES[role], 'reviewed queue changed')
    job, = json.loads(p.read_text().replace('_1216', '_'+tag))
    if suffix:
        need(re.fullmatch('[0-9]{17}', suffix) and suffix.startswith(tag), 'bad attempt suffix')
        dt.datetime.strptime(suffix, '%Y%m%d%H%M%S%f')
        job['run_id'] += '_'+suffix
        job['params']['TradeLogPath'] = job['params']['TradeLogPath'][:-4]+'_'+suffix+'.csv'
        job['capture_output'] = True
    return [job]


def unique(pairs):
    need(len(dict(pairs)) == len(pairs), 'duplicate field')
    return dict(pairs)


def verify(path, role, tag, suffix=''):
    expected = template(role, tag, suffix)
    q = json.loads(Path(path).read_text(), object_pairs_hook=unique)
    need(json.dumps(q, sort_keys=True) == json.dumps(expected, sort_keys=True), 'queue differs from reviewed role')
    return q[0]


def attempt(src, dst, role, tag, suffix):
    verify(src, role, tag)
    write(dst, json.dumps(template(role, tag, suffix), indent=1))
    verify(dst, role, tag, suffix)


def seed(folder, build, first=None):
    d = Path(folder)
    need(build in INSTALL_BUILDS and (d/'target.env').read_bytes()==target(d.name,build).encode()
         and digest(d/'FastEval50K.cs')==INSTALL_BUILDS[build], 'changed stage selection')
    tag = d.name.replace('-', '')
    rid = single(d/'10_seed_attempt.txt')
    need(re.fullmatch('fasteval_eval_base_'+tag+r'_\d{17}', rid), 'wrong first baseline')
    a = d/rid
    verify(a/'eval_queue_attempt.json', 'base', tag, rid[-17:])
    line = single(a/'eval_output_verified.txt')
    m = re.fullmatch('FastEval50K '+build+', module ('+GUID+'), Calculate=OnBarClose', line)
    need(m and build in INSTALL_BUILDS, 'wrong first Output')
    output = d/'10_seed_output_verified.txt'
    loaded = d/'10_loaded_mvid.txt'
    if first is not None:
        need(first == rid, 'not the pinned attempt')
        write(output, line+'\n')
        write(loaded, m[1]+'\n')
    need(single(output) == line and single(loaded) == m[1], 'loaded seed provenance lost')
    return m[1]


def predecessor(path):
    cls, build, day, run, audit, pin, module = single(path).split(' ')
    need((cls, build) == ('FastPass50K','v33') and re.fullmatch('[0-9a-f]{32}', run)
         and re.fullmatch(AUDIT, audit) and re.fullmatch(PIN, pin) and re.fullmatch(GUID, module),
         'invalid independent v33 receipt')
    dt.date.fromisoformat(day)
    dt.datetime.fromisoformat(audit.replace('Z','+00:00'))
    return day, run, audit, pin, module


def target(day, build):
    return f"EVENING={day}\nOLD_NAME=FastPass50K\nNAME=FastEval50K\nBUILD={build}\nNEW={INSTALL_BUILDS[build]}\nCHECK='FastEval50K {build}, module '\n"


def stage(day, build, receipt):
    dt.date.fromisoformat(day)
    predecessor(receipt)
    need(build in INSTALL_BUILDS,'unreviewed build')
    src = HERE.parents[1]/build/'FastEval50K.cs'
    reviewed = src.read_bytes()
    need(hashlib.sha256(reviewed).hexdigest() == INSTALL_BUILDS[build], 'source differs from review')
    d = HERE/day
    d.mkdir(mode=0o700)
    with (d/src.name).open('xb') as file:
        file.write(reviewed)
    write(d/'predecessor', single(receipt)+'\n')
    write(d/'target.env', target(day,build))
    for role in QUEUES:
        write(d/(role+'.json'), json.dumps(template(role,day.replace('-',''))))


def verify_stage(day, build, receipt):
    d = HERE/day
    need((d/'target.env').read_bytes() == target(day,build).encode() and digest(d/'FastEval50K.cs') == INSTALL_BUILDS[build]
         and single(d/'predecessor') == single(receipt), 'staging pin changed')
    for role in QUEUES:
        verify(d/(role+'.json'), role, day.replace('-',''))
    print(*predecessor(receipt))


def bind(folder, sr, build):
    d = Path(folder)
    _, _, _, pin, _ = predecessor(d/'predecessor')
    text = Path(sr).read_text().splitlines()
    def field(k):
        v, = [l[len(k)+1:] for l in text if l.startswith(k+'=')]
        return v
    need(field('log.count')+':'+field('log.sha256') == pin, 'unaccepted predecessor log')
    script = (HERE/'place.ps1').read_text()
    for key, val in [('DATE',d.name), ('HASH',INSTALL_BUILDS[build]), ('LOG',pin.split(':')[1]),
                     ('RECORD',field('recordHash')), ('HEART',field('heartbeatHash'))]:
        need(key == 'DATE' or re.fullmatch('[a-f0-9]{64}', val), 'missing digest')
        script = script.replace('@'+key+'@',val)
    write(d/'04_place.ps1', script)
    write(d/'old_excluded.ps1',script.replace('$placed = $false','$placed = $true'))


if __name__ == '__main__':
    cmd, *args = sys.argv[1:]
    if cmd == 'seed':
        print(seed(*args))
    else:
        {'stage':stage,'verify_stage':verify_stage,'attempt':attempt,'verify':verify,'bind':bind}[cmd](*args)
