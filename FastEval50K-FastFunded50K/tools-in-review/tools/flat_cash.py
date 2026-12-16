"""Cross-check the complete independent Simulation cash-event export against both SR boundaries."""
from datetime import datetime, timezone
from pathlib import Path
import csv
import hashlib
import re
import sys
from cal_check import snapshot, utc, epoch, g_st


def check(path, sr, run):
    raw = Path(path).read_bytes()
    rows = list(csv.reader(raw.decode('ascii').splitlines()))
    k,_,seg = snapshot(sr)
    if not (k['hb2.run']==run and g_st(seg[-1]) and len(rows)>=2 and raw.endswith(b'\n')):
        raise ValueError('missing run boundaries')
    times = []
    for i,(account,connection,seq,kind,when,cash) in enumerate(rows):
        expected = 'BEGIN' if i==0 else 'END' if i==len(rows)-1 else 'USD-CashValue'
        if ((account,connection,seq,kind,cash)!=('DEMO','Simulation',str(i),expected,'50565.08') or
                not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,7})?Z',when)):
            raise ValueError('cash dispute, sequence gap or wrong feed')
        times.append(utc(when))
    if (times!=sorted(times) or times[0]>epoch(datetime.fromisoformat(seg[0][:23]))
            or times[-1]<epoch(datetime.fromisoformat(seg[-1][:23])) or times[-1]>datetime.now(timezone.utc).timestamp()+2):
        raise ValueError('incomplete cash window')
    print('Independent cash stable',run,'events',len(rows)-2,'sha256',hashlib.sha256(raw).hexdigest())


if __name__=='__main__':
    check(*sys.argv[1:])
