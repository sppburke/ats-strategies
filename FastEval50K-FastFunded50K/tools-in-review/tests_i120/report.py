"""Summarize verdict deltas versus the archived review and index each modified original."""
from pathlib import Path
from hashlib import sha256
from difflib import SequenceMatcher
import re
from collections import Counter

root=Path(__file__).resolve().parents[1]
new=root/'tests_i120/results'
old=root/'tests_i118/results'
changes=[]
def report(name,reader):
    def read(d):
        return reader((d/(name+'.txt')).read_text().splitlines())
    before,after=read(old),read(new)
    rows=[]
    for k in sorted(set(before)|set(after)):
        a=before.get(k)
        b=after.get(k)
        want,prev=a or (b[0],b[0])
        now=b[1] if b else want
        if prev!=now: rows.append(f'  {prev} -> {now}  {k}')
    changes.append(f'{name} ({len(rows)} changed from I118)')
    changes.extend(rows)
    print(name,len(rows),Counter(s.split('  ')[1] for s in rows))
def mismatches(lines):
    return {m[1]:(m[2],m[3]) for l in lines if (m:=re.match(r'BAD\s+(.+?)\s+want (\S+)\s+got (\S+)',l))}
for name in ('unchanged_se','v35_se','unchanged_rc','v35_rc','unchanged_t113','unchanged_runs','v35_runs'):
    report(name,mismatches)
for name in ('unchanged_findings','adapted_findings'):
    report(name,lambda ls:{m[1]:(m[2],m[3]) for l in ls if (m:=re.match(r'CHANGE (.*) (\d+) (\d+)$',l))})
def service(lines):
    rows={m[1]:('new','exit '+m[2]+' OFF '+m[3]) for line in lines if (m:=re.match(r'(\w+) exit (\d) OFF (True|False)',line))}
    assert len(rows)==len(lines) and len(rows)==47
    return rows
report('service',service)
(new/'verdict_changes.txt').write_text('\n'.join(changes)+'\n')
def digest(p): return sha256(p.read_bytes()).hexdigest()
entries=[]
paths=list(root.glob('*.before_i120'))+list((root/'tools').rglob('*.before_i120'))
for backup in sorted(paths):
    p=backup.with_suffix('')
    a,b=[f.read_bytes().splitlines(keepends=True) for f in (backup,p)]
    ranges=[]
    for typ,i,j,k,l in SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if typ=='equal': continue
        ranges.append(f'{k+1}-{l}' if l>k else f'deleted after {k}')
    assert ranges, p
    entries.append(f'{p.relative_to(root)}\n  before_i120 {digest(backup)}\n  current     {digest(p)}\n  current lines '+', '.join(ranges))
print(len(entries),'backups')

for file in sorted((root/'tools').glob('flat_*.py'))+[root/'tools/install_next/coverage.py']:
    if file.name=='flat_cash.py': continue
    entries.append(f"{file.relative_to(root)}\n  new         {digest(file)}\n  current lines 1-{len(file.read_text().splitlines())}")
(new/'file_index.txt').write_text('\n'.join(entries)+'\n')
