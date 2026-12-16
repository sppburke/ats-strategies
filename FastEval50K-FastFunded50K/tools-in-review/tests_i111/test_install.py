"""Offline stage, build identity and Windows click guard checks. Never run an installer or job."""
from fixtures import *
import shutil, subprocess, sqlite3, time
sys.path.insert(0,str(H))
from cal_click import check_cal_click

with tempfile.TemporaryDirectory(dir=ROOT/".tmp") as d:
    dest=Path(d)
    base=dest/"tools"
    shutil.copytree(H,base,ignore=shutil.ignore_patterns("cal_evidence","20??-??-??","*.before_i111"))
    (dest/"v35").mkdir()
    shutil.copy(ROOT/"v35/FastEval50K.cs",dest/"v35")
    run=["bash",base/"install_next/stage.sh","2026-12-17","FastPass50K","FastEval50K"]
    def stage(cmd,success):
        p=subprocess.run(cmd,capture_output=True,text=True)
        assert (p.returncode==0)==success,p.stderr
    stage(run[:-1]+["Unknown"],False)
    stage(run,True)
    stage(run,False)
    I=base/"install_next/2026-12-17"
    assert not (I/"qualified").exists() and not (I/"10_loaded_mvid.txt").exists()
    assert (I/"FastEval50K.cs").read_bytes()==(ROOT/"v35/FastEval50K.cs").read_bytes()
    for f in I.glob("old_*.py"):
        txt=f.read_text()
        compile(txt,str(f),"exec")
        assert 'STRATEGY = "FastPass50K"' in txt
    ps=(I/"04_place.ps1").read_text()
    assert ps.index("::Move($old, $backup)")<ps.index("::Copy($src, $new, $false)")
    assert r"StrategyArchive\2026-12-17" in ps and "Remove-Item" not in ps and "Delete(" not in ps
    assert "FastPass50K" in (I/"old_read.ps1").read_text()
    assert "FastEval50K" in (base/"state_read.ps1").read_text()
    text=(I.parent/"install_next.sh").read_text()
    assert text.index("for a in remove check")<text.index("04_place.ps1")<text.index("ns_compile5")<text.index('run_queue $I/base')<text.index('run_queue $I/extreme')<text.index("12_empty.txt")<text.index('> "$I/qualified"')
    print("OK one-shot stage, hashes, old row jobs, separate paths, archive and installation order (static)")
    for role in ["base","extreme"]:
        qfile=I/(role+".json")
        q,=json.loads(qfile.read_text())
        assert q["run_id"]=="fasteval_eval_"+role+"_20261217" and q["strategy_display"]=="FastEval50K"
        assert q["params"]["TradeLogPath"].endswith("fp_eval_"+role+"_20261217.csv")
        sa={"FastEval50KPropertyGridEditorPDEX_"+k:v for k,v in q["params"].items()}
        sa.update(dict(BarsPeriodPropertyGridEditorPDEX_PDEX_MarketDataType="Last",StrategyAnalyzerTabPropertiesPropertyGridEditorBacktestType="Backtest",
            textBox=q["instrument"],NinjaScriptBasePropertyGridEditorPDEX_From=q["from"],NinjaScriptBasePropertyGridEditorPDEX_To=q["to"],
            BarsPeriodPropertyGridEditorPDEX_PDEX_Value=q["bar_value"],PART_editor=q["bar_type"],
            StrategyBasePropertyGridEditorPDEX_OrderFillResolution=q["fill_resolution"],StrategyBasePropertyGridEditorPDEX_TradingHoursInstance=q["trading_hours"],
            StrategyBasePropertyGridEditorPDEX_IsTickReplay=False,StrategyBasePropertyGridEditorPDEX_Slippage=q["base_settings"]["Slippage"],
            StrategyBasePropertyGridEditorPDEX_IsFillLimitOnTouch=q["base_settings"]["IsFillLimitOnTouch"]))
        meta={k+"_applied":q[k] for k in ("instrument","from","to","bar_type","bar_value","trading_hours","fill_resolution","base_settings","params")}
        meta.update(run_id=q["run_id"],started="2020-01-01 10:00:10",finished="2020-01-01 10:01:10",status="ok",param_class=["FastEval50K"],
                    tick_replay_applied=False,settings_actual=sa,output_lines=1,params_missing=[],param_mismatch={})
        (I/"meta").write_text(json.dumps(meta))
        label="FastEval50K v35, module "+G+", Calculate=OnBarClose\n"
        for msg in (label,label*2,label.replace("FastEval","FastPass"),label.replace("v35","v34"),label.replace(G,"unknown")):
            (I/"output").write_text(msg)
            p=subprocess.run([sys.executable,I.parent/"check_meta.py",I/"meta",qfile,"2020-01-01 10:00",I/"output","v35",G],capture_output=True,text=True)
            assert p.returncode==int(msg!=label) and "META:" in p.stdout,(p.stdout,p.stderr)
        print("OK",role,"queue, grid, output identity and four negative controls")

bo,bx=h.base_rows()
home=h.build_home(bo,bx,h.record(True),["x"])
old=os.environ["HOME"]
try:
    os.environ["HOME"]=home
    args=[h.ACC,True,time.time()+60,pin(["x"]).split(":")[1],sorted(r["OrderId"] for r in bo),sorted(r["ExecutionId"] for r in bx),False]
    check_cal_click(*args)
    def reject(*params):
        try: check_cal_click(*params)
        except RuntimeError: return
        raise AssertionError("unsafe switch allowed")
    for k,v in [(0,"Sim101"),(2,0),(3,"a"*64),(4,[]),(5,[]),(6,True)]:
        bad=args.copy()
        bad[k]=v
        reject(*bad)
    db=Path(home)/"Documents/NinjaTrader 8/db/NinjaTrader.sqlite"
    with sqlite3.connect(db) as conn:
        conn.execute("UPDATE Orders SET OrderState=5 WHERE Id=1")
    args[1]=False
    reject(*args)
    print("OK click guard with simulated NT database, expiry, digest, switch, foreign account and nonterminal order")
finally:
    os.environ["HOME"]=old
    shutil.rmtree(home)
