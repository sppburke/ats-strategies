"""Standalone A-only file observations. Also embedded in the Windows jobs."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import time


def flat_need(ok, reason):
    if not ok:
        raise ValueError(reason)


def flat_files(directory, account, prefix=None):
    """Read one exact inventory. Never open an instance lock for data access."""
    flat_need(re.fullmatch(r'DEMO[0-9]+', account), 'invalid account')
    def check(path, directory=False):
        s = path.lstat()
        flat_need(not getattr(s,'st_file_attributes',0) & 1024 and
                  (stat.S_ISDIR(s.st_mode) if directory else stat.S_ISREG(s.st_mode)), 'redirected state')
        return s
    check(directory, True)
    def names():
        return {p.name for p in directory.iterdir() if p.name.lower().startswith('demo')}
    found = names()
    required = {'log','txt','txt.heartbeat','lock'}
    suffixes = {n[len(account)+1:] for n in found}
    flat_need(found=={account+'.'+s for s in suffixes} and required<=suffixes<=required|{'manual','manual.gate'}
              and ('manual' not in suffixes or 'manual.gate' in suffixes), 'unexpected DEMO inventory')
    def metadata(path):
        s = check(path)
        dev, ino = s.st_dev, s.st_ino
        if os.name=='nt':
            # A zero-access metadata handle works even with the strategy's FileShare.None lock.
            import win32file
            handle = win32file.CreateFile(str(path),0,7,None,3,0,None)
            try:
                info = win32file.GetFileInformationByHandle(handle)
                dev, ino = info[4], (info[8]<<32) | info[9]
                flat_need(info[7]==1, 'linked state')
            finally:
                handle.Close()
        flat_need(ino and s.st_size>=0, 'file identity unavailable')
        return [dev,ino,s.st_mtime_ns,s.st_size]
    result = {}
    for suffix in sorted(suffixes):
        path = directory/(account+'.'+suffix)
        info = metadata(path)
        if suffix in ('manual','manual.gate','lock'):
            flat_need(info[-1]==0, 'nonempty switch, gate or lock')
            raw = b''
        else:
            raw = path.read_bytes()
        flat_need(info==metadata(path) and len(raw)==info[-1], 'file changed during read')
        if suffix=='txt':
            owners = [l for l in raw.decode('utf-8-sig').splitlines() if l.startswith('account=')]
            flat_need(owners==['account='+account], 'record and file owner differ')
        if suffix=='log' and prefix is not None:
            length, digest = prefix
            flat_need(len(raw)>=length and hashlib.sha256(raw[:length]).hexdigest()==digest,
                      'accepted raw history changed')
        result[suffix] = info+[hashlib.sha256(raw).hexdigest()]
    flat_need(found==names(), 'file set changed during read')
    return result


def flat_root(directory):
    root = Path(directory)
    record, = [p for p in root.iterdir() if re.fullmatch(r'DEMO[0-9]+\.txt',p.name)]
    return root,record.stem


def flat_probe(directory, label, prefix=None):
    files = flat_files(*flat_root(directory),prefix)
    print('flat.'+label+'='+json.dumps(files,sort_keys=True,separators=(',',':')))
