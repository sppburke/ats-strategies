"""Realistic session, execution and settlement evidence layered on the old synthetic kit."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
exec((ROOT/'tests_i116/common.py').read_text())
import inspect
from cal_service import revision

def session(lines):
    out=[]
    for line in lines:
        if ' live on MNQ ' in line:
            out.append(line[:20]+'350 session '+DAY+', confirmed cash 50565.08, model 0.00, floor -2000.00, room 2000.00, daily 0.00, status trading')
        out.append(line)
    return out

old_full=full
def faithful(kind='target',retry=0):
    od,ex,lines=old_full(kind,retry)
    out=[]
    for line in session(lines):
        if ' returned order ' in line:
            name=line.split()[2]
            out.append(line[:20]+'050 exit (scheduled CT deadline 2026-12-15T18:40:01) checking '+name+' qty 1 signed 1')
        if ' Sell qty ' in line:
            out.extend([line,line[:23]+f' applied {ex[1]["ExecutionId"]} on {DAY}, entry qty 1, closed 1, remaining 0'])
        elif ' cash expected ' in line:
            out.append(line.replace('execution sequence 2','execution sequence 0'))
        elif ' signed strategy 0,' in line:
            out.insert(-1,line)
        else:
            out.append(line)
    if kind=='fpx':
        out.insert(-1,out[-2][:23]+' exit (scheduled CT deadline 2026-12-15T18:40:01) awaiting flat account, closing orders and executions')
    return od,ex,out
# The old full() uses len(START) to split the preamble.
old_full=types.FunctionType(old_full.__code__,dict(globals()),argdefs=old_full.__defaults__)
PREV=session(PREV)
START=session(START)
full=faithful
HEART=b'heartbeat'
original_sr=sr
def sr(*args,**kwargs):
    return original_sr(*args,**kwargs).replace('c'*64,hashlib.sha256(HEART).hexdigest())
old_staged=staged
def staged(d):
    old_staged(d)
    for name in ('rehearsed','approved'):
        p=d/name
        p.write_text(p.read_text().strip()+' '+revision()+'\n')

def bound_job(home,ns,od,ex,logs,cash):
    root=Path(home)/'Documents/NinjaTrader 8/FastEval50K'
    (root/(h.ACC+'.lock')).touch()
    (root/(h.ACC+'.txt.heartbeat')).write_bytes(HEART)
    if not ns['STOPPED']:
        ns['ENTRY_CASH']='50564.14'
        ns['STOPPED']=dict(view=json.loads(mask(json.dumps(account(od,ex,cash)))),entry='50564.14',
            record=hashlib.sha256(h.record().encode()).hexdigest(),heart=hashlib.sha256(HEART).hexdigest(),
            manual=False,gate=False,run=R3,stop=pin(logs))
    if ns['STOPPED']['manual']: (root/(h.ACC+'.manual')).touch()
    if ns['STOPPED']['gate']: (root/(h.ACC+'.manual.gate')).touch()

def cash_value(ex):
    return round(50565.08+(ex[1]['Price']-ex[0]['Price'])*2-1.88,2)

source=inspect.getsource(evaluate).replace('source=None):','source=None,mutation=None,cash=None):')
source=source.replace('            def view():','''            if ns['MODE']=='CAL':
                bound_job(home,ns,od,ex,logs,cash_value(ex))
            def view():''').replace('                view.calls+=1','''                view.calls+=1
                if mutation and view.calls==2: mutation(ns["DOCS"]/"FastEval50K")''')
source=source.replace('round(50565.08+(ex[1]["Price"]-ex[0]["Price"])*2-1.88,2)','cash if cash is not None else cash_value(ex)')
exec(compile(source,'fixture','exec'))
