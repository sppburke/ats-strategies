"""Validate the exact attempt bounds, pre-run file proof and runner timestamps."""
from datetime import datetime
from pathlib import Path
import json
import re
import sys
from pins import single, unique

path, begin, end, baseline, *metadata = sys.argv[1:]
proof = single(baseline)
if not re.fullmatch(r'baseline [1-9]\d*(?:\.[1-9]\d*)* [a-f0-9]{64}', proof):
    sys.exit('invalid log baseline')
if end == 'before':
    print(','.join(proof.split()[1:]))
    sys.exit(0)

def stamp(value):
    return datetime.strptime(value,'%Y-%m-%d %H:%M:%S')

ts = r'(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)'
header, *lines, result = Path(path).read_text(encoding='ascii').splitlines()
m = re.fullmatch(f'coverage {re.escape(begin)} {re.escape(end)} {ts} {ts} '+re.escape(proof[9:]),header)
if not (m and stamp(m[1]) < stamp(begin) < stamp(end) <= stamp(m[2]) and
        m[1][:10] == m[2][:10] and lines and result=='log acquired: True'):
    sys.exit('missing complete interval')
times = [stamp(re.fullmatch('window '+ts+r' [1-9]\d*',line)[1]) for line in lines]
if times != sorted(set(times)) or not (stamp(begin)<=times[0]<=times[-1]<stamp(end)):
    sys.exit('unverified window records')
if metadata:
    meta = json.loads(Path(metadata[0]).read_text(), object_pairs_hook=unique)
    a,b = stamp(meta['started']),stamp(meta['finished'])
    if not (stamp(begin)<=a<=b<stamp(end) and any(a<=t<=b for t in times)):
        sys.exit('uncovered or silent Analyzer run')
print('Verified log interval', begin, end)
