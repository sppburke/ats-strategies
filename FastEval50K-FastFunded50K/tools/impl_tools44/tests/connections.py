"""Synthetic C4 history and caller regressions on both sets of tools. Print only case totals."""
from datetime import datetime
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
from unittest.mock import patch
from offline import BOT, HERE

def check(ok, label):
    global count
    if not ok:
        sys.exit('FAIL ' + label)
    count += 1

def fixture(file, end):
    ns = dict(__file__=str(file))
    exec(file.read_text().split(end, 1)[0], ns)
    return ns

# Reuse the supplied synthetic builders. No state reads or log files from a machine.
kit = BOT/'impl_toolsfe/tests'
src = kit/'tests_1216/se_conn_run.py'
ns = {}
exec('def cu(' + src.read_text().split('def cu(')[1].split('def hist(')[0], ns)
update = ns['cu']('18:10:01.000', 'Connecting', 'Connecting')
clear = ns['cl']('18:10:05.500')
pair = [update, clear]
bad = [[update], [clear], pair+[clear], pair*2, pair+[update],
       [update.replace('True', 'False'),clear],
       [update.replace('PriceStatus=Connecting', 'PriceStatus=Disconnected'),clear],
       [update.replace('PreviousStatus=Connected','PreviousStatus=bad'),clear],
       [update.replace('live Status=Connected','live Status=ConnectionLost'),clear],
       [update.replace('live PriceStatus=Connected','live PriceStatus=?'),clear],
       [update,clear+' '], [update,'2026-12-15 18:10:02.100 connec',clear]]
valid = [pair, [update]+pair]

def grammar():
    for part in ('rehearsal_fe','cal_fe/tools','ord_fe','ord_ff'):
        fn = runpy.run_path(str(root/part/'log_grammar.py'))['conn_problems']
        for scheduled in (False,True):
            for rows in valid:
                check(bool(fn(rows, scheduled=scheduled)) == (scheduled and old), part+' cleared')
            for rows in bad:
                check(fn(rows, scheduled=scheduled), part+' invalid')
            check(not fn([],scheduled=scheduled), part+' quiet')

def calibration():
    g = fixture(kit/'tests_harness/se113/gen.py', 'A.append(run(')
    pre, stop = g['pre'], g['stop']
    prior = g['L1'] + stop('r1','17:20:00') + pre('r2',ts='17:30:00') + stop('r2','17:40:00')
    start = prior + pre('r3',ts='18:10:00',drill='18:30')
    sample = work/'sample'
    def write(log, done=False):
        flags = ('True',str(done),'False','True','True',str(done))
        rec = g['rec']('RECOVERY','1',g['SIG'],g['DAY']) if done else g['rec']()
        data = g['hexify'](g['sample'](rec,*g['live']('r3',flags,flags),log))
        sample.write_text(data.replace('FastPass50K','FastEval50K').replace('v29','v44').replace('C:\\x\\','C:\\FastEval50K\\'))
    for done in (False,True):
        for rows in [[],pair,*bad]:
            write(start+rows+(g['trade']('r3') if done else []),done)
            stage = 'cal_done' if done else 'clean_restart'
            args = ['--day',g['DAY'],'--run','3'*32]
            if not done:
                args += ['--prev-run','2'*32,'--prev-route','r2','--drill','18:30','--mvid',g['G'],'--build','v44']
            for part in ('rehearsal_fe','cal_fe/tools'):
                p = subprocess.run([sys.executable,'-IB',root/part/'state_eval.py',stage,sample,*args], capture_output=True)
                check(p.returncode == int(rows in bad or (old and rows == pair)), part+' '+stage)
    def diag(code, prefix='33333333', verdict='yes'):
        p = subprocess.run([sys.executable,'-IB',root/'cal_fe/diag_conn.py',sample,prefix],capture_output=True,text=True)
        check(p.returncode == code and 'CONNECTING AT START: '+verdict in p.stdout
              and 'log: ' not in p.stdout and '18:10:01' not in p.stdout and '3'*32 not in p.stdout, 'P3 '+verdict)
    write(start)
    diag(0,verdict='no')
    write(start+pair)
    diag(3 if old else 0)
    diag(2,'99999999','unknown')
    sample.write_text(sample.read_text().replace('log.count=', 'log.count=9'))
    diag(2,verdict='unknown')
    for rows in bad:
        write(start+rows)
        if not old:
            diag(3,verdict='no' if rows==[clear] else 'yes')
    write(start+pair+['2026-12-15 18:10:06.000 HOLD: connection lost, orders Connecting, prices Connected'])
    diag(3)
    write(prior[:-1]+[update]+start[len(prior)-1:]+[clear])
    diag(3,'')
    sample.write_text(sample.read_text().replace('2'*32,'3'*8+'2'*24))
    diag(3)
    write(prior[:-1]+[update]+start[len(prior)-1:]+pair)
    diag(3,'')
    diag(3 if old else 0)

def ordinary(part):
    # Exercise the bundled evaluator inside the approved stub desktop at START and the next check.
    dst = work/part
    shutil.copytree(BOT/part,dst)
    if not old:
        shutil.copytree(HERE/part,dst,dirs_exist_ok=True)
    sys.path.insert(0,str(dst/'tests'))
    sys.modules.pop('fixture',None)
    g = runpy.run_path(str(dst/'tests/test_ord.py'))
    sys.path.pop(0)
    cls = g.get('Ordinary') or g['OrdinaryFunded']
    cases = [('v43',pair,'connection' if old else ''),('v43',[update],'connection')]
    if part == 'ord_fe':
        cases += [('v44',[],'build or preamble' if old else ''),('v44',pair,'connection' if old else ''),
                  ('v45',[],'build or preamble')]
    for build, rows, issue in cases:
        def inject(*args,**kwargs):
            f = g['Fixture'](*args,**kwargs)
            f.log = [l.replace('FastEval50K v43,','FastEval50K '+build+',') for l in f.log]
            f.log += [g['START'].replace('T',' ')[:17]+l[17:] for l in rows]
            return f
        test = cls()
        test.setUp()
        try:
            with patch.dict(cls.begin.__globals__, Fixture=inject):
                if issue:
                    with test.assertRaises(AssertionError):
                        test.begin()
                    check(issue in json.loads((test.r/'evidence.json').read_text())['issues'], part+' refusal')
                else:
                    test.begin()
                    check(test.check()['running'],part+' startup and next check')
        finally:
            test.doCleanups()

def drill():
    folder = work/'drills'
    shutil.copytree(BOT/'drills',folder)
    if not old:
        shutil.copytree(HERE/'drills',folder,dirs_exist_ok=True)
    shutil.copytree(root/'rehearsal_fe',work/'rehearsal_fe',ignore=shutil.ignore_patterns('*.txt'))
    d = fixture(folder/'tests/test_drill_state_eval.py','good = 0')
    convert = lambda rows: [l.replace('2026-12-15','2026-12-18') for l in rows]
    start = d['prev_ordinary_lines']()+[l.replace('v43','v44') for l in d['preamble_lines']()]
    obs = runpy.run_path(str(folder/'observations.py'))['observations']
    when = lambda t: datetime.fromisoformat('2026-12-18T'+t)
    def observe(lines):
        return obs(lines,when('18:30:01'),when('18:32:00'),when('18:33:06'),when('18:46:00'))
    for rows in [[],*valid,*bad]:
        ok = not rows or (rows in valid and not old)
        logs = start+convert(rows)
        result = d['call_se'](d['make_sr'](logs),'clean_restart','--prev-run',d['R_PREV'],'--prev-route','ordinary',
                              '--drill','18:30','--mvid',d['MVID'],'--build','v44')
        check(result[0]==int(not ok),'scheduled drill')
        check(d['d1change'](lambda body: convert(rows)+body)==int(not ok),'D1 audit')
        check(observe(logs[len(d["prev_ordinary_lines"]()):]+d['d1_body']())==ok,'standalone D1 '+str([[],*valid,*bad].index(rows)))
    body = d['d1_body']()
    for lines in (convert(pair)+[l for l in body if 'Status=Disconnected, PriceStatus=Disconnected' not in l],
                  body[:1]+convert(pair)+body[1:], body+convert(pair)):
        check(not observe(lines) and d['d1change'](lambda _: lines)!=0, 'D1 false loss or late pair')
    c = runpy.run_path(str(folder/'tests/test_drill_eval.py'))['Case']('v44')
    path = Path(c.env)
    env = path.read_text()
    (path.parent/'pre_first.json').write_text(json.dumps(dict(exec_ids=list(range(7)),lastEod=d['DAY'],
        cash=50690.58,start=50565.08,floor=-1874.5,modelProfit=120,confirmedProfit=125.5,dayPnl=40)))
    for version in ('v43','v44','v45'):
        path.write_text(env.replace('BUILD=v43','BUILD='+version))
        p = subprocess.run([sys.executable,'-IB',folder/'baseline.py',path.parent,'validate'],capture_output=True)
        check(p.returncode==int(version=='v45' or (old and version=='v44')), 'drill build '+version)

if __name__ == '__main__':
    assert os.environ.get('TOOLS44_OFFLINE') == '1', 'Run through tests/offline.py'
    for root in (BOT,HERE):
        old = root == BOT
        for fn in (grammar,calibration,drill,'ord_fe','ord_ff'):
            count = 0
            with tempfile.TemporaryDirectory() as td:
                work = Path(td)
                if isinstance(fn,str):
                    ordinary(fn)
                else:
                    fn()
            print('PASS', 'approved' if old else 'updated', getattr(fn,'__name__',fn), count, flush=True)
