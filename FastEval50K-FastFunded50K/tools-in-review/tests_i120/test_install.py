"""Run the changed sections of the actual installer and the real row setup wrapper."""
from common import *
import textwrap
installer=(H/'install_next/install_next.sh').read_text()
base='''set -uCo pipefail
T=$MOCK H=$MOCK/tools D=$H/install_next S=$MOCK U=$MOCK I=$1 CHECK=test
M() { cat; }
say() { echo "$*"; }
stop() { echo "STOP $*"; exit 9; }
. "$H/guard_clear.sh"
'''+installer[installer.index('job_ok()'):installer.index('. "$H/guard_clear.sh"')]


def run(cmd,good=True,**options):
    r=subprocess.run(cmd,text=True,capture_output=True,env=dict(env,**options),timeout=35)
    assert (r.returncode==0)==good,(cmd,r.stdout[-1500:],r.stderr[-700:])
    return r


with machine() as (d,tools,env):
    step=d/'picker'
    section=installer[installer.index('  guard_clear\n  timeout 400 bash $T/job.sh $H/sa_reopen'):installer.index('\nfi\n\nrun_queue()')]
    step.write_text(base+section)
    for analyzer in (True,False):
        for fault in (['','existing','modal','foreign','duplicate','foreground','stale','ambiguous','uncertain']+
                        (['wrong-role','wrong-owner','wrong-title','disabled','after-close','picker-owner']
                         if analyzer else ['grid','editor-owner'])):
            i=d/(str(analyzer)+fault)
            i.mkdir()
            trace=d/'trace'
            trace.write_text('')
            cmd=['bash',step,i] if analyzer else ['bash',tools/'row_setup.sh','flat','50565.08','-','1']
            run(cmd,not fault,FAULT=fault,CAL_EVIDENCE=str(i))
            actions=trace.read_text()
            assert actions.count('invoke ')==int(fault in ('','uncertain','editor-owner','picker-owner')),(fault,actions)
            assert 'close 18' not in actions
            if fault in ('existing','wrong-role','wrong-owner','wrong-title','disabled'):
                assert not actions,(fault,actions)
            print('Analyzer' if analyzer else 'New Strategy',fault or 'control','PASS')

with machine() as (d,tools,env):
    test=d/'compile.sh'
    test.write_text(base+installer[installer.index('if step 5 '):installer.index('if step 7 ')].replace('timeout 60 tail -f /dev/null','true'))
    (d/'job.sh').write_text("printf 'compiled: Custom.dll rewritten\\n[exit 0]\\n'\n")
    (d/'run.sh').write_text("""case $1 in *05_strings.ps1) echo 'new text: True';; *dll.ps1) cat "$MOCK/dll";; *) exit 9;; esac""")
    (tools/'box_ps.sh').write_text("echo 'dll module version id: "+G+"'")
    paper=d/'expected_dll_sha256.txt'
    x='a'*64
    y='B'*64
    for j,capture in enumerate([x+'  dll\n',x+'  dll\n'+y+'  dll\n',x+' '+y+'\n',x+'\n'+x+'\n',
                                x+'  dll\ntext\nmore '+y+'\n',x+'\nCLIXML '+y+'\n','',x+'0\n']):
        i=d/str(j)
        i.mkdir()
        paper.write_text('prior\n')
        (d/'dll').write_text(capture)
        run(['bash',test,i],j==0)
        assert paper.read_text()==(x+'\n' if not j else 'prior\n')
    print('steps 5 and 6 conflicting, same-line, repeated, buried, missing and malformed identities refused before paper change')


# The real queue path, including the embedded log reader and metadata, with synthetic downloads.
def mock_runner():
    (d/'put.sh').write_text('cat "$1" > "$MOCK/queue"\n')
    (d/'job.sh').write_text('''case "$1" in
    *output_clear.py) echo 'window handle: 7'; echo 'OUTPUT CLEARED';;
    *start_runner.py) echo 'runner started, pid 345';;
    *output_read.py) echo 'window handle: 7'
        echo "chars 200, 'FastEval50K v' lines 1"
        echo "LINE FastEval50K ${OTHER:-$BUILD}, module '''+G+''', Calculate=OnBarClose"
        echo 'OUTPUT READ';;
    *) exit 9;;
    esac
    echo '[exit 0]'
''')
    (d/'run.sh').write_text('''case $1 in
        *status_runner.ps1) echo 'PROGRESS done=1 of 1';;
        *stop_runner.ps1) echo 'alive after wait: 0';;
        *) exec python3 "'''+str(HERE/'log_mock.py')+'''" "$1";;
    esac''')
    (d/'get.sh').write_text(f'exec python3 "{HERE}/download.py" "$2"')
    # The installed v3 archive is absent. Only its transport result is a fixture.
    (tools/'compare_full.py').write_text('print("RESULT: IDENTICAL")')
    text=installer[installer.index('run_queue()'):installer.index('if step 10 ')]
    (d/'test').write_text(base+'''
tag=20261215
F=$MOCK
verify_compile() { true; }
date() {
 case "$*" in
    *"2 minutes ago"*) echo '2026-12-15 16:00';;
    *"2 seconds ago"*) echo '2026-12-15 16:01:00';;
    *"3 seconds"*) echo '2026-12-15 16:02:30';;
    *"%Y%m%d%H%M%S%N"*) echo '20261215160101123';;
    *) command date "$@";;
 esac
}
'''+text+'\nrun_queue base\nrun_queue extreme\n')


for build in ('v38','v39'):
    assert build not in pins.BUILDS
    for fault in (['','wrong-output','silent','stale'] if build=='v38' else
                  ['','wrong-output','silent','stale','no-end','no-start','out-of-run','truncated',
                   'rotation','error','boundary','extra','reversed','badmeta']):
        with machine() as (d,tools,env):
            inst=tools/'install_next'
            src=ROOT/build/'FastEval50K.cs'
            review=(ROOT/'reviews'/('R133_code_review_v38.md' if build=='v38' else 'R135_code_review_v39.md')).read_text()
            assert pins.digest(src)==pins.INSTALL_BUILDS[build] and pins.digest(src) in review
            shutil.copytree(src.parent,d/build)
            receipt=d/'old'
            receipt.write_text(f'FastPass50K v33 {DAY} {R2} {A11} {pin(PREV)} {G}\n')
            stage=['bash',inst/'stage.sh',EVENING,build,receipt]
            if not fault:
                (d/build/src.name).write_text('unreviewed source')
                run(stage,False)
                shutil.copy(src,d/build)
            run(stage)
            I=inst/EVENING
            assert pins.digest(I/src.name)==pins.INSTALL_BUILDS[build]
            run(stage,False)
            run(['python3',inst/'pins.py','verify_stage',EVENING,'v37',receipt],False)
            mock_runner()
            result=run(['bash',d/'test',I],not fault,FAULT=fault,BUILD=build,OTHER='v37' if fault=='wrong-output' else '')
            if fault:
                assert ('log' in result.stdout or 'uncovered' in result.stdout or 'cannot establish' in result.stdout),result.stdout
                assert not (I/'10_loaded_mvid.txt').exists()
            else:
                assert result.stdout.count('RESULT: IDENTICAL')==2
                assert pins.seed(I,build)==G
                (I/'target.env').write_text(pins.target(EVENING,'v37'))
                run(['python3',inst/'pins.py','seed',I,build],False)
            print(build,'fresh stage and run_queue',fault or 'both roles and module','PASS',flush=True)
