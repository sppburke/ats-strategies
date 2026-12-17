"""Run with python3 -IB tests/offline.py python3 -B tests/suites.py. Only display suite totals."""
from pathlib import Path
import os
import re
import shutil
import subprocess
import sys
import tempfile
from offline import BOT, HERE

def tree(name):
    dst = work / name
    shutil.copytree(BOT / name, dst, ignore=shutil.ignore_patterns('__pycache__', '*.log', '12*.txt', '??_*.txt', '??_*.csv', '??_*.json', '??_*.ps1', '08_fwd', 'FastEval50K_*.cs', 'target.env', '*.before_*', '*.v1_*'))
    if (HERE / name).is_dir():
        shutil.copytree(HERE / name, dst, dirs_exist_ok=True)
    return dst

def run(label, *cmd, expect=None):
    p = subprocess.run(cmd, cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if p.returncode or (expect and expect not in p.stdout):
        print('FAIL', label, p.returncode, flush=True)
        for l in p.stdout.splitlines():
            if re.match(r'^(?:FAIL|ERROR|--- FAIL|Traceback|  File |AssertionError|\[FAIL\]|RuntimeError|PermissionError|FileNotFoundError|BAD )', l):
                print(re.sub(r'[^a-zA-Z0-9_ /.:-]', '', l.split(' (')[0].split(': ',1)[0])[:95])
        sys.exit(1)
    print('PASS', label, *re.findall(r'(?:Ran \d+ tests|TOTAL: \d+/\d+ passed|TOTAL pass=\d+ fail=0|(?:\w+ )?cases \d+, as intended \d+|ALL 8 TEST SUITES PASSED|A3 synthetic notices \d+|(?:stage|switch|i2\w*) \d+ of \d+)',p.stdout), flush=True)

def ordinary(name):
    root = tree(name)
    run(name, 'python3', '-B', root/'tests/test_ord.py', expect='\nOK')

def drill():
    root = tree('drills')
    tree('rehearsal_fe')
    run('drills', 'bash', root/'tests/run_all.sh', expect='ALL 8 TEST SUITES PASSED')

def eval_kit():
    root = work/'impl_toolsfe'
    for name in ('tests','src','approved'):
        shutil.copytree(BOT/'impl_toolsfe'/name,root/name)
    shutil.copy(BOT/'impl_toolsfe/offline_tests.py',root)
    for name in ('rehearsal_fe', 'install_fe'):
        shutil.copytree(tree(name),root/name)
    # The two old v39 fixture expectations that C4 reverses. Keep the data and all other verdicts.
    p = root/'tests/tests_1216/se_conn_run.py'
    s, n = re.subn(r'^(case\("B[35] .*the documented deferral and clearance".*), "FAIL"\)$',r'\1, "PASS")',p.read_text(),flags=re.M)
    assert n == 2
    p.write_text(s)
    return root

def approved():
    eval_kit()
    tree('cal_fe')
    for name in ('ord_fe','ord_ff'):
        root = tree(name)
        run(name + ' approved replay and calibration','bash',root/'tests/approved.sh',work,expect='e2e cases 5, as intended 5')

def install_fe():
    root = eval_kit()
    # Keep all original switch assertions. Replace only the parser for the old single-Copy PS template.
    p = root/'offline_tests.py'
    s = p.read_text()
    shutil.copy(HERE/'tests/placement.py', root)
    p.write_text(s[:s.index('def placement_mock(')] + 'from placement import place as placement_mock\n' + s[s.index('def switch('):])
    run('install_fe', 'python3', '-B', p, expect='switch 6 of 6')

def install_ff():
    root = work/'impl_toolsff'
    for name in ('src','approved','funded'):
        shutil.copytree(BOT/'impl_toolsff'/name,root/name)
    shutil.copy(BOT/'impl_toolsff/offline_tests.py', root)
    shutil.copytree(tree('install_ff'),root/'install_ff')
    # The first test requires an empty V3, as supplied in the original test kit.
    shutil.copy(BOT/'impl_toolsff/install_ff/pins_ff.env', root/'install_ff')
    run('install_ff', 'python3', '-B', root/'offline_tests.py', expect='TOTAL: 97/97 passed')
    for f in ('install_ff.sh.approved_r145','install_ff.sh.proposed','test_pred.sh'):
        shutil.copy(BOT/'review_ffpred'/f, work)
    run('approved predecessor tests','bash',work/'test_pred.sh',expect='fail=0')
    shutil.copy(HERE/'install_ff/install_ff.sh', work/'install_ff.sh.proposed')
    p = work/'test_pred.sh'
    p.write_text(p.read_text().replace('V43, V41 or V40','V44, V43, V41 or V40').replace(str(BOT/'install_fe/pins.env'), str(HERE/'install_fe/pins.env')))
    run('updated predecessor tests','bash',p,expect='fail=0')

if __name__ == '__main__':
    assert os.environ.get('TOOLS44_OFFLINE') == '1', 'Run through tests/offline.py'
    for name in sys.argv[1:] or ('ord_fe','ord_ff','drills','approved','install_fe','install_ff'):
        with tempfile.TemporaryDirectory() as td:
            work = Path(td)
            if name in ('ord_fe','ord_ff'): ordinary(name)
            elif name == 'drills': drill()
            elif name == 'approved': approved()
            elif name == 'install_fe': install_fe()
            elif name == 'install_ff': install_ff()
            else: raise ValueError(name)
