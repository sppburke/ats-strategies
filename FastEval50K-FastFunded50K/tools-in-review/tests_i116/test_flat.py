"""Execute all four checklist commands with real SE, audit extraction, cash and runs checks."""
from common import *
with tempfile.TemporaryDirectory(dir=ROOT/'.tmp') as w:
    tools=Path(w)/'tools'
    tools.mkdir()
    I=tools/'install_next'/EVENING
    staged(I)
    # Only read-only Python evaluators and the checklist are copied. No real transport exists.
    for name in ('state_eval.py','log_grammar.py','flat_cash.py','runs_check.py','events.py','demo_reconcile2.py',
                 'cal_click.py','cal_check.py','install_next/pins.py'):
        shutil.copy(H/name,tools/name)
    shutil.copytree(H/'install_1216',tools/'install_1216')
    script=(H/'flat_steps.sh').read_text().replace('$(date +%F)',EVENING).replace('$(date +%H%M)','1701').replace('sleep 8','true')
    (tools/'flat_steps.sh').write_text(script)
    (I/'flat').rename(I/'mock_reference')
    t=D-4590
    first=s.pre(R1,build=BUILD)
    marked=first+[stamp(t)+' MANUAL ON UTC '+utc(t)+' C:\\x\\FastEval50K\\DEMO.manual, run='+R1+', HOLD, no authored orders until reconciliation and restart',
                  stamp(t)+' HOLD: manual recovery, all authored order actions disabled until restart (no new entries until restart)']
    stop1=marked+s.stop(R1,'17:20:00')
    second=stop1+s.pre(R2,build=BUILD,ts='17:30:00')
    stop2=second+s.stop(R2,'17:40:00')
    for n,txt in enumerate([sr(first,t-60,R1),sr(first,t-30,R1),sr(marked,t+20,R1,True,False,True),
                            sr(stop1,t+480,R1,True,False,True,t+370),sr(second,D-3500,R2),sr(second,D-3300,R2),
                            sr(stop2,D-2900,R2,frozen=D-3010)]):
        (I/str(n)).write_text(txt)
    for file in ('row_setup','disable_row','enable_row','reconcile'):
        (tools/(file+'.sh')).write_text('echo "'+file+' $*" >> "$INSTALL_DIR/calls"\n')
    (tools/'box_ps.sh').write_text('''set -eu
cd "$INSTALL_DIR"
case ${1##*/} in
  state_read.ps1)
    count=$(cat index)
    cat "$count"
    echo "$((count+1))" > index ;;
  manual_on.ps1)
    echo 'Request started UTC '''+utc(t-1)+''''
    echo 'Request creation completed at '''+utc(t)+''' UTC for DEMO.manual' ;;
  manual_release.ps1)
    [[ $3 == "'''+pin(stop1)+'''" ]]
    echo 'removed: DEMO.manual while holding the instance lock' ;;
  *) exit 9 ;;
esac
''')
    (I/'index').write_text('0')
    (tools/'flat_job.sh').write_text('''case $1 in
  fp_3_inspect_off) echo 'INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off' ;;
  fp_5_remove_old_remove) echo 'RESULT: old DEMO FastEval50K row removed; rows 271 -> 270; every other row unchanged and off' ;;
  fp_5_remove_old_check) echo 'DEMO FastEval50K rows: 0 | rows 270'
    echo 'enabled accounts: []' ;;
  *) exit 9 ;;
esac
''')
    E=I/'flat_evidence'
    for stage in ('setup','first','second','finish'):
        if stage in ('second','finish'):
            (E/('R1.csv' if stage=='second' else 'R2.csv')).write_text(
                'DEMO,Simulation,0,BEGIN,2026-12-15T23:00:00Z,50565.08\nDEMO,Simulation,1,END,2026-12-15T23:45:00Z,50565.08\n')
        result=subprocess.run(['bash',tools/'flat_steps.sh',stage,EVENING,BUILD],capture_output=True,text=True)
        assert result.returncode==0 and 'PASS '+stage in result.stdout,(stage,result.stdout,result.stderr,
                [[l for l in p.read_text().splitlines() if l.startswith('FAIL')] for p in E.glob('*.se')])
        print('A checkpoint',stage,'PASS')
    assert (I/'flat').read_text()==f'{DAY} {R2} {utc(D-3301)} {pin(stop2)} {G} {BUILD}\n'
    calls=(I/'calls').read_text()
    assert calls.count(f'reconcile FLAT {DAY} - {R1} {pin(stop1)}')==2
    assert calls.count(f'reconcile FLAT {DAY} - {R2} {pin(stop2)}')==2
    print('A7, A10, A11 and A12 values propagated and A13 receipt verified')
