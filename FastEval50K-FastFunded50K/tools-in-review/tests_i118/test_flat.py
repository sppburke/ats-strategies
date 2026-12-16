"""Execute all four checklist commands with real SE, audit extraction, cash and runs checks."""
from common import *
with tempfile.TemporaryDirectory(dir=ROOT/'.tmp') as w:
    tools=Path(w)/'tools'
    tools.mkdir()
    I=tools/'install_next'/EVENING
    staged(I)
    # Only read-only Python evaluators and the checklist are copied. No real transport exists.
    for name in ('state_eval.py','log_grammar.py','flat_cash.py','runs_check.py','events.py','demo_reconcile2.py',
                 'cal_click.py','cal_check.py','install_next/pins.py','fp_4_disable.py','guard_clear.sh','flat_job.sh'):
        shutil.copy(H/name,tools/name)
    shutil.copytree(H/'install_1216',tools/'install_1216')
    script=(H/'flat_steps.sh').read_text().replace('$(date +%F)',EVENING).replace('$(date +%H%M)','1701').replace('sleep 8','true').replace('sleep 10','true')
    script=re.sub(r'  boundary=.+','  boundary=$(cat "$I/$first.utc")',script)
    (tools/'disable_row.sh').write_text((H/'disable_row.sh').read_text().replace('$EPOCHSECONDS','$(cat "$CAL_EVIDENCE/clock")'))
    (tools/'flat_steps.sh').write_text(script)
    (I/'flat').rename(I/'mock_reference')
    t=D-4590
    first=session(s.pre(R1,build=BUILD))
    marked=first+[stamp(t)+' MANUAL ON UTC '+utc(t)+' C:\\x\\FastEval50K\\DEMO.manual, run='+R1+', HOLD, no authored orders until reconciliation and restart',
                  stamp(t)+' HOLD: manual recovery, all authored order actions disabled until restart (no new entries until restart)']
    marked[-2:]=marked[-2:][::-1]
    stop1=marked+s.stop(R1,'17:20:00')
    second=stop1+session(s.pre(R2,build=BUILD,ts='17:30:00'))
    stop2=second+s.stop(R2,'17:40:00')
    for n,txt in enumerate([sr(first,t-60,R1),sr(first,t-30,R1),sr(marked,t+20,R1,True,False,True),
                            sr(marked,t+40,R1,True,False,True),sr(stop1,t+480,R1,True,False,True,t+370),sr(second,D-3500,R2),sr(second,D-3300,R2),
                            sr(second,D-3280,R2),sr(stop2,D-2900,R2,frozen=D-3010)]):
        (I/str(n)).write_text(txt)
    (I/'A4.utc').write_text(utc(t-50))
    (I/'restart.utc').write_text(utc(D-3460))
    for file in ('row_setup','enable_row','reconcile'):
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
    script=(tools/'flat_job.sh').read_text()
    (tools/'flat_job.sh').write_text('''if [[ $1 == tabs_full ]]; then
''' +script+'''
exit
fi
case $1 in
  fp_3_inspect_off) echo 'INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off' ;;
  fp_5_remove_old_remove) echo 'RESULT: old DEMO FastEval50K row removed; rows 271 -> 270; every other row unchanged and off' ;;
  fp_5_remove_old_check) echo 'DEMO FastEval50K rows: 0 | rows 270'
    echo 'enabled accounts: []' ;;
  *) exit 9 ;;
esac
''')
    E=I/'flat_evidence'
    (I/'guard').write_text('exit 1\n')
    (I/'job').write_text(f'exec python3 "{ROOT}/tests_i118/flat_job.py" "$@"\n')
    (I/'mask').write_text('import sys; sys.stdout.write(sys.stdin.read())')
    os.environ.update(CAL_JOB=str(I/'job'),CAL_MASK=str(I/'mask'),CAL_GUARD=str(I/'guard'))
    for stage in ('setup','first','second','finish'):
        if stage in ('first','second'):
            (E/'clock').write_text(str(t+40 if stage=='first' else D-3280))
        if stage in ('second','finish'):
            (E/('R1.csv' if stage=='second' else 'R2.csv')).write_text(
                'DEMO,Simulation,0,BEGIN,2026-12-15T23:00:00Z,50565.08\nDEMO,Simulation,1,END,2026-12-15T23:45:00Z,50565.08\n')
        if stage=='second':
            original_calls=(I/'calls').read_text()
            ok7=(I/'7').read_text()
            ok6=(I/'6').read_text()
            for fault in ('session','cash','reuse','fault','run','build','module','audit','manual','late','db','guard'):
                (I/'index').write_text('5')
                (I/'guard').write_text('exit 7' if fault=='guard' else 'exit 1')
                change=ok7
                if fault=='fault':
                    change=sr(second+[stamp(D-3285)+' HOLD: unexpected exposure while idle (no new entries until restart)'],D-3280,R2,held=True)
                if fault=='run': change=change.replace(R2,R3)
                if fault=='build': change=change.replace('v37','v36')
                if fault=='module': change=change.replace(G,'b'*len(G))
                (I/'7').write_text(change)
                check=ok6
                if fault=='session': check=sr(second[:-3]+second[-2:],D-3300,R2)
                if fault=='cash': check=ok6.replace('session '+DAY+', confirmed cash 50565','session 2026-12-17, confirmed cash 51565')
                if fault=='reuse':
                    check=sr(second,D-3480,R2).replace(utc(D-3488),utc(D-3508)).replace(utc(D-3481),utc(D-3501))
                (I/'6').write_text(check)
                bad=subprocess.run(['bash',tools/'flat_steps.sh',stage,EVENING,BUILD],capture_output=True,text=True,
                                   env=dict(os.environ,FAULT=fault))
                assert bad.returncode and (E/'toggled').read_text()=='flat_a8\n', (fault,bad.stdout,bad.stderr)
                if fault in ('audit','manual','late','db'): assert (E/'flat_a12/disable.py').exists(),fault
                print('A12 denied',fault)
                for item in list(E.iterdir()):
                    if item.name.startswith(('second','restart','A11','flat_a12')) or 'flat_a12' in item.name:
                        item.rename(I/(fault+'_'+item.name))
            (I/'calls').write_text(original_calls)
            (I/'6').write_text(ok6)
            (I/'7').write_text(ok7)
            (I/'index').write_text('5')
            (I/'guard').write_text('exit 1')
        result=subprocess.run(['bash',tools/'flat_steps.sh',stage,EVENING,BUILD],capture_output=True,text=True)
        assert result.returncode==0 and 'PASS '+stage in result.stdout,(stage,result.stdout,result.stderr,
                [[l for l in p.read_text().splitlines() if l.startswith('FAIL')] for p in E.glob('*.se')])
        print('A checkpoint',stage,'PASS')
    assert (I/'flat').read_text()==f'{DAY} {R2} {utc(D-3301)} {pin(stop2)} {G} {BUILD}\n'
    calls=(I/'calls').read_text()
    assert calls.count(f'reconcile FLAT {DAY} - {R1} {pin(stop1)}')==2
    assert calls.count(f'reconcile FLAT {DAY} - {R2} {pin(stop2)}')==2
    print('A7, A10, A11 and A12 values propagated and A13 receipt verified')
    assert (E/'toggled').read_text()=='flat_a8\nflat_a12\n'
