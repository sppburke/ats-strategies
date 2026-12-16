import os,sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'tools'),str(ROOT/'tests_i111')]
from fixtures import *
import re,shutil,subprocess,time
from install_next import pins
from cal_check import snapshot, history
BUILD='v37'
EVENING='2026-12-15'
TAG='20261215'
A11='2026-12-15T23:32:00.0000000Z'
def upgrade(lines):
    return [l.replace('v35',BUILD).replace('18:10:00.','18:13:30.') for l in lines]
PREV=upgrade(L2)
START=upgrade(L3)
def mask(s):
    return s.replace(h.ACC,'DEMO')
def full(kind='target',retry=0):
    od,ex,logs=calibration(kind,retry)
    logs=upgrade(logs)
    events=[]
    def order(t,o,state):
        label=o['Name']
        buy=label==SIG
        f=int(state=='Filled')
        at=t.replace(' ','T')+'0000'
        return (t+f" order {o['OrderId']} {label} ({'' if buy else SIG}) {'Buy' if buy else 'Sell'} {state} qty 1 filled {f} "
                f"stop {o['StopPrice']:.10g} limit {o['LimitPrice']:.10g} error NoError  OCO {o['Oco']} at "+at)
    events.append(order('2026-12-15 18:30:01.000',od[0],'Filled'))
    for o in od[1:3]:
        events.append(order('2026-12-15 18:30:01.100',o,'Working'))
    def signed(n):
        return f' signed strategy {n}, PositionAccount {n}, account row {n}, ledger {n}, other exposure False: agree'
    events.append('2026-12-15 18:30:01.200'+signed(1))
    closing=next(l for l in logs if ' Sell qty ' in l).split(' at ')[1].split()[0][:23].replace('T',' ')
    for o in od[1:3]:
        events.append(order(closing,o,'Filled' if o['Filled'] else 'Cancelled'))
    booked=next(l for l in logs if ' cash expected ' in l)
    events.append(booked[:23]+signed(0))
    logs=logs[:len(START)]+sorted(logs[len(START):]+events,key=lambda l:l[:23])
    return od,ex,logs

def sr(logs,now,run=R3,manual=False,marked=False,held=False,frozen=None):
    text=sample(logs,now,run,manual,marked,held,frozen)
    return text+'recordHash='+hashlib.sha256(h.record(not marked).encode()).hexdigest()+'\nheartbeatHash='+'c'*64+'\n'

def staged(d):
    d.mkdir(parents=True)
    (d/'target.env').write_text(pins.target(EVENING,BUILD))
    shutil.copy(ROOT/BUILD/'FastEval50K.cs',d)
    suffix=TAG+'160101123'
    rid='fasteval_eval_base_'+TAG+'_'+suffix
    a=d/rid
    a.mkdir()
    (d/'10_seed_attempt.txt').write_text(rid+'\n')
    (a/'eval_queue_attempt.json').write_text(json.dumps(pins.template('base',TAG,suffix)))
    (a/'eval_output_verified.txt').write_text(f'FastEval50K {BUILD}, module {G}, Calculate=OnBarClose\n')
    pins.seed(d,BUILD,rid)
    (d/'qualified').write_text(f'FastEval50K {BUILD} {G}\n')
    (d/'flat').write_text(f'{DAY} {R2} {A11} {pin(PREV)} {G} {BUILD}\n')
    (d/'session').write_text(f'OPEN {EVENING} {DAY} CME-US-INDEX-ETH 18:30 CST MNQ-03-27 ACTIVE EXCLUSIVE QUEUE-CLEAR\n')
    (d/'rehearsed').write_text(f'E2E-NO-DIALOG TIMING-PASS {BUILD} {G} {pins.BUILDS[BUILD]} 1000000 250000 38000 41000 280000\n')
    (d/'approved').write_text(f'CAL+TOOLS+SUPERVISOR+FLAT/{DAY}/18:30/50565.08/{R2}/r2/{G}/{BUILD} {A11} {pin(PREV)} {pins.BUILDS[BUILD]}\n')


def database(o,x,t):
    bo,bx=h.base_rows()
    keys='OrderId Name OrderAction OrderType Quantity Filled OrderState Oco LimitPrice StopPrice Instrument Time AvgFillPrice'.split()
    exe='ExecutionId IsEntry IsExit Quantity Price Name OrderId MarketPosition Instrument Time Commission Fee'.split()
    return 'DATABASE '+json.dumps([t,[[[r[k] for k in keys] for r in bo+o],[[r[k] for k in exe] for r in bx+x]]])
