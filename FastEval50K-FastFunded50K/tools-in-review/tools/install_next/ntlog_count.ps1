# Counts and hashes only. Same local clock and daily log set on both sides of one runner attempt.
$ErrorActionPreference = 'Stop'
$dir = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'NinjaTrader 8\log'
@'
import datetime as dt
import hashlib, re, stat, sys, time
from pathlib import Path

def need(condition):
    if not condition:
        raise ValueError('unverified daily log coverage')

def read():
    def daily():
        name = 'log.'+start[:10].replace('-','')
        return sorted(p for p in folder.iterdir() if p.name.lower().startswith(name) and p.name.lower().endswith('.txt'))
    files = daily()
    need(files)
    data = []
    for file in files:
        s = file.stat()
        need(s.st_ino and stat.S_ISREG(s.st_mode) and not file.is_symlink())
        raw = file.read_bytes()
        after = file.stat()
        need(after.st_ino==s.st_ino and s.st_size==len(raw)==after.st_size and
             s.st_mtime_ns==after.st_mtime_ns and raw.endswith(b'\n'))
        data.append((file.name, s.st_ino, raw))
    need(files==daily())
    return data

def prefix(data, lengths):
    need(len(data) == len(lengths))
    digest = hashlib.sha256()
    for (name, identity, raw), n in zip(data, lengths):
        need(0 < n <= len(raw))
        digest.update(repr((name,identity,n)).encode())
        digest.update(raw[:n])
    return digest.hexdigest()

folder = Path(sys.argv[1])
start, end, *pins = sys.argv[2].split(',')
fmt = '%Y-%m-%d %H:%M:%S'
parse = lambda t: dt.datetime.strptime(t,fmt)
need(parse(start).date() == dt.date.today())
if end == 'before':
    data = read()
    lengths = [len(b) for _,_,b in data]
    print('baseline', '.'.join(map(str,lengths)), prefix(data,lengths))
else:
    sizes, accepted = pins
    lengths = list(map(int,sizes.split('.')))
    need(start < end and parse(end).date()==parse(start).date())
    deadline = time.monotonic()+25
    while True:
        data = read()
        need(prefix(data,lengths)==accepted)
        covered = []
        for (_,_,raw), offset in zip(data,lengths):
            # No splicing endpoints across files or accepting pre-existing future entries.
            previous = ''
            first = last = ''
            window = []
            for initial, block in ((True,raw[:offset]),(False,raw[offset:])):
                for line in block.decode('utf-8-sig').splitlines():
                    if not line:
                        continue
                    m = re.match(r'^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d):(\d{3})\|(\d)\|\d+\|',line)
                    need(m)
                    stamp, ms, level = m.groups()
                    need(previous <= stamp+ms and parse(stamp).date()==parse(start).date()
                         and parse(stamp)<=dt.datetime.now()+dt.timedelta(seconds=2))
                    previous = stamp+ms
                    if stamp >= start:
                        need('fasteval50k' not in line.lower() or
                             (level in ('1','2') and not re.search('rror|xception',line,re.I)))
                    if initial and stamp < start:
                        first = stamp
                    if stamp >= end:
                        last = stamp
                    if not initial and start <= stamp < end:
                        window.append(stamp)
                if initial:
                    need(not last)
            if first and last and window:
                covered.append((first,last,window))
        if covered:
            need(len(covered)==1)
            first,last,window = covered[0]
            need(data==read())
            print('coverage',start,end,first,last,sizes,accepted)
            for stamp in sorted(set(window)):
                print('window',stamp,window.count(stamp))
            print('log acquired: True')
            break
        need(time.monotonic()<deadline)
        time.sleep(1)
'@ | python.exe -I - $dir '__SINCE__'
if ($LASTEXITCODE -ne 0) { throw 'daily log proof failed' }
