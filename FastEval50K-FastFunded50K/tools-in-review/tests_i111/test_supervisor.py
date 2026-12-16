from fixtures import *
import subprocess, shutil
args=["bash",H/"cal_supervisor.sh",DAY,"18:30","50565.08",R2,"r2",G,"v35"]
def test(case):
    folder=Path(tempfile.mkdtemp(dir=ROOT/".tmp"))
    root=folder/case
    root.mkdir()
    for name,kind in (("job","job"),("box_ps","ps")):
        (root/(name+".sh")).write_text(f'exec python3 "{ROOT}/tests_i111/machine.py" {kind} "$@"\n')
    (root/"mask.py").write_text("import sys\nsys.stdout.write(sys.stdin.read())\n")
    (root/"guard.sh").write_text('[[ $(basename "$CAL_MOCK_DIR") == guard && -e $CAL_MOCK_DIR/enable ]] && exit 0\nexit 1\n')
    (root/"tick.sh").write_text(f'''cd "$CAL_MOCK_DIR"
sleep .025
if [[ -f hung && ! -f manual ]]; then
  if [[ $(basename "$PWD") == hang_b3 ]]; then echo {D-300} > new; else echo {D-900} > new; fi
  mv new clock
fi
''')
    (root/"clock").write_text(str(D-925)+"\n")
    (root/"install").mkdir()
    (root/"findings").mkdir()
    (root/"install/qualified").write_text("FastEval50K v35 "+G+"\n")
    (root/"install/10_loaded_mvid.txt").write_text(G+"\n")
    (root/"install/approved").write_text(f"CAL+TOOLS+SUPERVISOR+FLAT/{DAY}/18:30/50565.08/{R2}/r2/{G}/v35 {AUD}\n")
    if case=="unapproved": (root/"install/approved").write_text("flats only\n")
    env=dict(os.environ,CAL_MOCK_DIR=str(root))
    result=subprocess.run(args,env=env,capture_output=True,text=True,timeout=90)
    e=next(root.glob(DAY+"_*"))
    actions=(e/"actions.log").read_text()
    ops=(root/"operations").read_text() if (root/"operations").exists() else ""
    findings=[p.name for p in (root/"findings").iterdir()]
    print(case,"exit",result.returncode,flush=True)
    assert not result.stderr, result.stderr
    assert any("_END_" in n for n in findings)
    assert not any(x in actions+ops for x in ("dialog_confirm","pos_close","manual_release","order_cancel","conf_ok.py"))
    assert not any(h.ACC in p.read_text() for p in e.iterdir() if p.is_file())
    if case=="unapproved":
        assert result.returncode==2 and not ops and "No enable issued" in actions
    elif case in ("clean","timed"):
        assert result.returncode==0 and "CAL RECONCILED" in actions and "ROW OFF confirmed" in actions,actions[-1200:]
        assert "manual_on" not in actions
        assert "50564.14" in actions
    else:
        assert result.returncode in (1,3) and "manual_on.ps1" in ops and any("_ABORT_" in n for n in findings)
        if case.startswith("hang"):
            assert f"{D-(300 if case=='hang_b3' else 900)} manual_on.ps1" in ops
        if case in ("bracket","refused","reserved"):
            assert not (root/"off").exists() and any("_RESIDUAL_" in n for n in findings) and "--marked" in actions
        if case in ("b3","connection","existing","manual_fail","ui_fail","exit3","miss"):
            assert (root/"off").exists() and "--route emergency" in actions and "--drill 18:30" in actions,actions[-1200:]
        if case=="b3": assert result.returncode==1 and "Interim HOLD acknowledged" in actions
        if case=="connection": assert "SE-clean_restart" in actions
        if case=="exit3": assert result.returncode==3 and "reconcile_ACCOUNT" in actions
        if case=="watch_sr": assert "SR-unavailable-30s" in actions and f"{D-505} manual_on.ps1" in ops
        if case=="last": assert result.returncode==3 and "last-deadline" in actions
        if case=="guard": assert result.returncode==3 and "guard-blocked" in actions
        if case=="miss": assert f"{D+60} manual_on.ps1" in ops
    print(" ",[l[:23]+" "+l.split(" ",4)[-1] for l in actions.splitlines() if "ABORT_" in l or "END_" in l][-2:],flush=True)
    shutil.rmtree(folder)
if __name__=="__main__":
    for name in sys.argv[1:] or ("unapproved","clean","timed","hang","hang_b3","manual_fail","existing","sr_fail","b3","connection","reserved","bracket","refused","ui_fail","guard","miss","exit3","watch_sr","last"):
        test(name)
