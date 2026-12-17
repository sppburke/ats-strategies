"""R153 2.1-2.2 adverse cases, kept as confirmation tests. Print only case totals.

Run with python3 -IB tests/offline.py python3 -B tests/r153_adverse.py
Every adverse case must pass the delivered tools (the R153 corrections removed again,
which shows the case reaches the defect) and must be refused by the corrected overlay.
"""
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
import connections as C   # synthetic builders only; its runner is under __main__

MSG = 'startup clearance after order activity or stop'
GRAMMARS = ('rehearsal_fe', 'cal_fe/tools', 'ord_fe', 'ord_ff')
FIX21A = ('        if not c_cn(l):\n'
          '            if not past_start and low(l).startswith((\n'
          '                    "recoverymarkerinstalledfor", "submitting",\n'
          '                    "entryreturn", "order", "execution", "watchdogstopped")):\n'
          '                past_start = True\n'
          '            continue\n')
FIX21B = '            if past_start: out.append("startup clearance after order activity or stop")\n'
FIX22 = ('    if SETTINGS["previous"]:\n'
         '        need(not any(CC_RE.fullmatch(l)\n'
         '                     for l in logs[SETTINGS["previous"]["lines"]:]),\n'
         '             "connection")\n')
cu, cl = C.ns['cu'], C.ns['cl']
update, clear, pair = C.update, C.clear, C.pair

def check(ok, label):
    global count
    if not ok:
        sys.exit('FAIL ' + label)
    count += 1

def delivered(dst):
    # The overlay as delivered to R153: the same tree without the three corrections.
    shutil.copytree(HERE, dst, ignore=shutil.ignore_patterns('tests', 'tmp*'))
    for part in GRAMMARS:
        f = dst/part/'log_grammar.py'
        t = f.read_text()
        assert t.count(FIX21A) == 1 and t.count(FIX21B) == 1, part
        f.write_text(t.replace(FIX21A, '        if not c_cn(l): continue\n').replace(FIX21B, ''))
    for part in ('ord_fe', 'ord_ff'):
        f = dst/part/'state_eval.py'
        t = f.read_text()
        assert t.count(FIX22) == 1, part
        f.write_text(t.replace(FIX22, ''))
    return dst

def grammar(root, fixed):
    activity = ['recovery marker installed for FPL1_' + 'a'*32 + ', entry cutoff CT 2026-12-16T15:30:00',
                'submitting drill entry FPL1_' + 'a'*32 + ' side 1 qty 1 stop 40 target 80 ticks',
                'entry returned order 1', 'order Working, filled 0', 'execution 1 at 25900.25',
                'watchdog stopped, recovery required=False , stateOk=True, validated=True, run=' + '3'*32]
    for part in GRAMMARS:
        fn = runpy.run_path(str(root/part/'log_grammar.py'))['conn_problems']
        for scheduled in (False, True):
            for a in activity:
                a = '2026-12-15 18:10:03.000 ' + a
                check(not fn(pair + [a], scheduled=scheduled), part + ' startup pair before activity')
                for rows in ([a] + pair, [update, a, clear]):
                    check((MSG in fn(rows, scheduled=scheduled)) == fixed, part + ' pair after activity')

def calibration(root, fixed):
    g = C.fixture(C.kit/'tests_harness/se113/gen.py', 'A.append(run(')
    pre, stop = g['pre'], g['stop']
    prior = g['L1'] + stop('r1', '17:20:00') + pre('r2', ts='17:30:00') + stop('r2', '17:40:00')
    start = prior + pre('r3', ts='18:10:00', drill='18:30')
    trade = g['trade']('r3')
    late = [cu('18:35:00.000', 'Connecting', 'Connecting'), cl('18:35:04.500')]
    sample = work/'sample'
    def write(log, done):
        flags = ('True', str(done), 'False', 'True', 'True', str(done))
        rec = g['rec']('RECOVERY', '1', g['SIG'], g['DAY']) if done else g['rec']()
        data = g['hexify'](g['sample'](rec, *g['live']('r3', flags, flags), log))
        sample.write_text(data.replace('FastPass50K', 'FastEval50K').replace('v29', 'v44').replace('C:\\x\\', 'C:\\FastEval50K\\'))
    def b5(log):
        write(log, True)
        return [subprocess.run([sys.executable, '-IB', root/part/'state_eval.py', 'cal_done', sample,
                                '--day', g['DAY'], '--run', '3'*32], capture_output=True).returncode
                for part in ('rehearsal_fe', 'cal_fe/tools')]
    def diag(log, done):
        write(log, done)
        return subprocess.run([sys.executable, '-IB', root/'cal_fe/diag_conn.py', sample, '33333333'],
                              capture_output=True, text=True).returncode
    check(b5(start + pair + trade) == [0, 0], 'B5 startup pair before reservation')
    check(b5(start + trade + late) == ([1, 1] if fixed else [0, 0]), 'B5 pair after submission')
    check(b5(start + [update] + trade + late[1:]) == ([1, 1] if fixed else [0, 0]), 'B5 deferral spanning submission')
    for done in (False, True):
        check(diag(start + pair + trade, done) == 0, 'diagnostic startup pair')
        check(diag(start + trade + late, done) == (3 if fixed else 0), 'diagnostic late pair')

def drill(root, fixed):
    folder = work/'drills'
    shutil.copytree(BOT/'drills', folder)
    shutil.copytree(root/'drills', folder, dirs_exist_ok=True)
    shutil.copytree(root/'rehearsal_fe', work/'rehearsal_fe', ignore=shutil.ignore_patterns('*.txt'))
    d = C.fixture(folder/'tests/test_drill_state_eval.py', 'good = 0')
    to18 = lambda rows: [l.replace('2026-12-15', '2026-12-18') for l in rows]
    base = d['prev_ordinary_lines']() + [l.replace('v43', 'v44') for l in d['preamble_lines']()]
    body = d['d2_body']()   # marker, submission, then the graceful stop at 18:32:05
    late = to18([cu('18:31:00.000', 'Connecting', 'Connecting'), cl('18:31:04.500')])
    def d2(lines):
        sr = d['make_sr'](lines, rec_marked=True, frozen=True, held='False', rec_flag='True')
        return d['call_se'](sr, 'd2_check', '--run', d['R_CUR'])[0]
    check(d2(base + body) == 0, 'D2 control')
    check(d2(base + to18(pair) + body) == 0, 'D2 startup pair before the marker')
    check(d2(base + body[:2] + late + body[2:]) == (3 if fixed else 0), 'D2 pair after submission')
    check(d2(base + late[:1] + body[:2] + late[1:] + body[2:]) == (3 if fixed else 0), 'D2 deferral spanning submission')

def ordinary(root, part, fixed):
    dst = work/part
    shutil.copytree(BOT/part, dst)
    shutil.copytree(root/part, dst, dirs_exist_ok=True)
    sys.path.insert(0, str(dst/'tests'))
    sys.modules.pop('fixture', None)
    g = runpy.run_path(str(dst/'tests/test_ord.py'))
    sys.path.pop(0)
    cls = g.get('Ordinary') or g['OrdinaryFunded']
    day = g['FIRST']
    for rows, issue in (([], None), (pair, 'connection' if fixed else None)):
        test = cls()
        test.setUp()
        try:
            test.begin()
            # A complete deferred pair after the successful START observation, in an idle session.
            test.f.log += [day + ' 08:00:' + l[17:] for l in rows]
            test.check('morning', reason=issue)
            check(True, part + ' late pair after START')
        finally:
            test.doCleanups()

if __name__ == '__main__':
    assert os.environ.get('TOOLS44_OFFLINE') == '1', 'Run through tests/offline.py'
    with tempfile.TemporaryDirectory() as td:
        old = delivered(Path(td)/'delivered')
        for root, fixed in ((old, False), (HERE, True)):
            for fn in (grammar, calibration, drill, 'ord_fe', 'ord_ff'):
                count = 0
                with tempfile.TemporaryDirectory() as wd:
                    work = Path(wd)
                    if isinstance(fn, str):
                        ordinary(root, fn, fixed)
                    else:
                        fn(root, fixed)
                print('PASS', 'corrected' if fixed else 'delivered', getattr(fn, '__name__', fn), count, flush=True)
