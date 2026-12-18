"""R3 -> A1 -> swap -> two recovered starts. No desktop or transport code runs."""
from contextlib import redirect_stdout, redirect_stderr
from hashlib import sha256
from io import StringIO
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import sqlite3
import sys
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "install_fe/tests"), str(ROOT / "impl_recrec"), str(Path(__file__).parent)]
import verify_record_recovery as checker
from weekend import MVID, Mirror, put
from test_submission import ACCOUNT, populate

# Private masked evidence, never copied into a kit. Session change 17 Dec: the fix workspace's private/ folder when present,
# otherwise the deployed (or suite-copy) kit folders: cal_fe/run_20261217 and the dated rehearsal_fe receipts; read-only here.
_WS = ROOT.parent / "private"
if (_WS / "run_20261217").is_dir():
    PRIVATE_RUN, PRIVATE_HISTORY = _WS / "run_20261217", _WS / "rehearsal_fe_1217"
else:
    PRIVATE_RUN, PRIVATE_HISTORY = ROOT / "cal_fe/run_20261217", ROOT / "rehearsal_fe"
HAVE_PRIVATE = PRIVATE_RUN.is_dir() and any(PRIVATE_HISTORY.glob("1217_sr_a4_*.txt"))
OLD, DAY = "2026-12-18", "2026-12-21"
R1, R2 = "1"*32, "2"*32
P = "2026-12-20 17:03:21.790 prior confirmed close 2026-12-18 profit -22.38"
BAL = str(50542.70 - 50565.08)
BIND = "1218_recovery_v1.json"


def digest(raw):
    return sha256(raw).hexdigest()


def logbytes(lines):
    return ("\r\n".join(lines).replace("DEMO", ACCOUNT)+"\r\n").encode()


def record(rec):
    return "".join(k + "=" + (ACCOUNT if k == "account" else rec[k]) + "\n" for k in checker.KEYS17)


def edit_record(text, rec):
    return re.sub(r"(?m)^rec\.([A-Za-z0-9]+)=.*$", lambda m: f"rec.{m[1]}={rec[m[1]]}", text)


class Sunday(Mirror):
    def setUp(self):
        if not HAVE_PRIVATE:
            self.skipTest("private 17 Dec evidence not available on this machine")
        super().setUp()
        self.retained()
        for name in ("impl_recrec/verify_record_recovery.py", "cal_fe/diag_conn.py", "cal_fe/tools/log_grammar.py",
                     "rehearsal_fe/recovery.py", "rehearsal_fe/state_eval.py", "rehearsal_fe/sunday_flat.py",
                     "rehearsal_fe/demo_reconcile2.py", "rehearsal_fe/log_grammar.py", "rehearsal_fe/runs_check.py"):
            src = ROOT if name.startswith("impl_") else self.kit
            put(self.b / name, (src / name).read_bytes())
        self.r = self.b / "cal_fe/run_20261217"
        self.swap = self.b / "impl_recswap/recswap/receipt-synthetic"
        self.swap.mkdir(parents=True)
        self.env.update(CLOCK="2026-12-20 17:30:00", SWAP=str(self.swap))
        self.make_reference()
        self.make_swap()
        self.make_sunday()

    def make_reference(self):
        # Re-key the three post-baseline orders, signal, run IDs and paths everywhere.
        src = PRIVATE_RUN
        sr, = src.glob("morning_sr_*_final.txt")
        tf, = src.glob("morning_tf_*.txt")
        db, = src.glob("1217_reconcile_CAL_*.txt")
        orders = checker.parse_cal_reconcile(db)["order_rows"]
        replacements = {row[0]: str(880000000000+i) for i,row in enumerate(orders)}
        for i, identifier in enumerate(sorted(set(re.findall(r"(?<![a-f0-9])[a-f0-9]{32}(?![a-f0-9])", sr.read_text())))):
            replacements[identifier] = f"{i+100:032x}"
        def synthetic(sample):
            for old, new in replacements.items():
                sample = sample.replace(old, new)
            return re.sub(r"C:\\Users\\[^\\]+", lambda _: r"C:\Sim", sample)
        module = self.h / "recovery.py"
        code = module.read_text()
        for p in (sr,tf,db):
            text = synthetic(p.read_text())
            if p == sr:
                self.prefix = [s[5:] for s in text.splitlines() if s.startswith("log: ")]
                self.hash = digest(logbytes(self.prefix))
                text = re.sub(r"log.sha256=\w+", "log.sha256="+self.hash, text)
            code = code.replace(digest(p.read_bytes()), digest(text.encode()))
            put(self.r / p.name, text)
        put(module, code)
        self.sr, self.tf, self.db = [self.r / p.name for p in (sr,tf,db)]
        self.old = checker.parse_sr(self.sr)
        self.marked = self.old["rec"]
        self.hb = "".join(f"{k[4:]}={v}\n" for k,v in self.old["kv"].items() if k.startswith("hb2."))

    def make_swap(self):
        clean = dict(self.marked, confirmedProfit="-22.38", modelProfit="-22.5", dayPnl="-22.5", status="",
                     recoveryRequired="0", pendingDate="", pendingSignal="")
        self.rolled = dict(clean, confirmedProfit=BAL, modelProfit=BAL, dayPnl="0",
                           lastEod=DAY, confirmedDate=DAY, modelDate=DAY, dayPnlDate=DAY)
        before, after = [digest(record(r).encode()) for r in (self.marked,clean)]
        grid = ("DEMO FastEval50K rows: 0 | rows 270\nDEMO inventory: [(1, 'VORB Open', 'MNQ MAR27', False)]\n"
                f"enabled accounts: []\n{before}\n{after}\n\n[exit 0]\n")
        for phase, row, rec, minute, sha in (("pre","m4",self.marked,"15",before),("post","post",clean,"17",after)):
            val = edit_record(self.sr.read_text(),rec).replace("recmeta.lines=", "record.sha256="+sha.upper()+"\nrecmeta.lines=")
            for k, sec in (("nowUtc","01"), ("nowUtc2","09")):
                val = re.sub(r"(?m)^"+k+r"=.*$", f"{k}=2026-12-18T23:{minute}:{sec}.1234567Z", val)
            put(self.swap / (phase+"_sr.txt"), val)
            put(self.swap / (phase+"_tf.txt"), self.tf.read_bytes())
            put(self.swap / (row+"_rows.txt"), grid)
        kv, hb = self.old["kv"], self.old["h2"]
        view, _ = checker.parse_tf(self.tf)
        self.plan = dict(schema="fasteval_record_recovery_plan_v1", day=OLD, run=hb["run"],
            pending_signal=self.marked["pendingSignal"], replacement=clean,
            pre_sr=dict(nowUtc=kv["nowUtc"], nowUtc2=kv["nowUtc2"], log_count=len(self.prefix), log_sha256=self.hash,
                        hb_dispatch_utc=hb["dispatchUtc"], hb_audit_utc=hb["lastCompletedAuditUtc"],
                        heartbeat=hb, manual_present=False),
            arithmetic=dict(start_cash="50565.08", entry_price="27465.25", exit_price="27455", gross="-20.5",
                db_fees="0", final_cash="50542.7", charges="1.88", cal_cost_per_micro="2", verified_rt="1.88",
                cash_only="0.94", b8_cost_per_micro="2"),
            inventory=dict(expected_orders=12, expected_execs=7, order_ids=sorted(o["ID"] for o in view["orders"]),
                           exec_ids=sorted(e["ID"] for e in view["execs"])),
            rollover_preview=dict(from_day=OLD, to_day=DAY, floor="-2000", confirmedProfit="-22.38",
                modelProfit="-22.38", dayPnl="0", room="1977.62", status="", liveStatus="trading"))
        put(self.swap / "expected_replacement.json", json.dumps(self.plan,sort_keys=True,indent=2)+"\n")

    def make_sunday(self):
        history = PRIVATE_HISTORY
        rids = [checker.parse_sr(next(history.glob(f"1217_sr_{step}_*.txt")))["h2"]["run"] for step in ("a4","a11")]
        self.states = {}
        for n,step in enumerate(("a4","a7","a8","a11","a12"),1):
            f, = history.glob(f"1217_sr_{step}_*.txt")
            text = edit_record(f.read_text(), self.rolled)
            for old, new in zip(rids,(R1,R2)):
                text = text.replace(old,new)
            text = re.sub(r"C:\\Users\\[^\\]+",lambda _: r"C:\Sim",text)
            text = re.sub(r"FastEval50K v44, module [a-f0-9-]+", "FastEval50K v45, module "+MVID,text)
            text = text.replace("2026-12-17","2026-12-20").replace(OLD,DAY)
            text = text.replace("cash 50565.08, model 0.00", "cash 50542.70, model -22.38").replace("room 2000.00","room 1977.62")
            text = text.replace("files.manual.gate=0","files.manual.gate=1").replace("stem.manual.gate=False","stem.manual.gate=True")
            header, body = text.split("log: ",1)
            logs = [s.removeprefix("log: ") for s in body.splitlines()]
            logs.insert(4,P)
            logs = self.prefix + logs
            header += f"log.r3sha256={self.hash}\ninventory={6 if step in ('a7','a8') else 5}\n"
            overrides = {"log.count":len(logs),"log.sent":len(logs),"log.sha256":digest(logbytes(logs)),"id.drill":"1/1"}
            for k, term in (("startup","startup "),("manualOn","MANUAL ON ")):
                count = sum(l[24:].startswith(term) for l in logs)
                overrides["id."+k] = f"{count}/{count}"
            for k,v in overrides.items():
                header = re.sub(r"(?m)^"+re.escape(k)+"=.*$",f"{k}={v}",header)
            path = self.b / f"{n}.sr"
            put(path,header+"".join("log: "+l+"\n" for l in logs))
            self.states[step] = path
        self.a8 = checker.parse_sr(self.states["a8"])["kv"]
        self.rel = self.a8["log.count"]+":"+self.a8["log.sha256"]

    def recovery(self, *args, **opts):
        return self.call(sys.executable, "-IB", self.h/"recovery.py", *args, **opts)

    def bind(self, **opts):
        return self.recovery("bind", self.swap, **opts)

    def test_accepted_b7_seals_and_reader_limit(self):
        # Only verify the digests of the read-only originals here.
        code = (self.kit / "rehearsal_fe/recovery.py").read_text()
        for f in (self.sr,self.db,self.tf):
            original = PRIVATE_RUN / f.name
            self.assertIn(digest(original.read_bytes()),code)
        ps = (self.kit / "rehearsal_fe/state_read_1220.ps1").read_text()
        self.assertLess(4*((len(ps.encode("utf-16le"))+2)//3),8100)
        self.assertIn(f"1..{len(self.prefix)} | ForEach-Object", ps)

    def test_swap_evidence_required(self):
        self.assertEqual(self.bind().strip(), MVID)
        for p in (*self.swap.iterdir(), self.sr, self.tf, self.db, self.i/"10_loaded_mvid.txt", self.i/"12_state_check.txt",
                  self.i/"00_account_check.txt", self.i/"08_fwd/close.txt", self.i/"v45_complete.sha256"):
            original = p.read_bytes()
            p.unlink()
            self.bind(ok=False)
            put(p,original)
        forward = self.i / "08_fwd/up.txt"
        content = forward.read_bytes()
        put(forward, content + b"changed")
        self.bind(ok=False)
        put(forward, content)
        self.bind()
        for name in ("10_eval_extreme_meta.json", "05_strings.ps1", "09_snapshot_check.txt", "10_eval_base_output_verified.txt"):
            p = self.i / name
            original = p.read_bytes()
            put(p, (self.arc / name).read_bytes())
            self.bind(ok=False)
            put(p,original)
        for path, old, new in (("expected_replacement.json", "-22.38", "-22.37"), ("post_sr.txt", "rec.modelProfit=-22.5", "rec.modelProfit=0"),
                               ("post_tf.txt", "27465.25","27465.75"),("pre_sr.txt","stateOk=True","stateOk=False"),
                               ("post_rows.txt","rows 270","rows 271")):
            (self.h/BIND).unlink()
            p=self.swap/path
            text=p.read_text()
            self.assertIn(old,text)
            put(p,text.replace(old,new))
            self.bind(ok=False)
            put(p,text)
            self.bind()

    def setup_db(self):
        docs = self.b / "Documents/NinjaTrader 8"
        (docs/"db").mkdir(parents=True)
        (docs/"FastPass50K").mkdir()
        con = sqlite3.connect(docs/"db/NinjaTrader.sqlite")
        self.addCleanup(con.close)
        con.execute("CREATE TABLE Accounts(Id, Name, DisplayName)")
        con.execute("INSERT INTO Accounts VALUES(1,?,?)",(ACCOUNT,ACCOUNT))
        con.commit()
        self.folder=docs/"FastEval50K"
        self.folder.mkdir()
        return con

    def test_retained_reader_inventory(self):
        self.setup_db()
        reader = self.b / "reader.py"
        put(reader,self.recovery("reader"))
        fresh = self.i / "12_state_check.py"
        def check(script=reader, ok=False):
            with patch.dict(os.environ, HOME=str(self.b)), patch("time.sleep"), redirect_stdout(StringIO()), redirect_stderr(StringIO()):
                if ok:
                    runpy.run_path(str(script))
                else:
                    with self.assertRaises(SystemExit):
                        runpy.run_path(str(script))
        check(fresh,True)
        check()
        files = {"txt":record(self.marked).encode(),"txt.heartbeat":self.hb.encode(),
                 "log":logbytes(self.prefix),"lock":b"","manual.gate":b""}
        for ext, value in files.items():
            put(self.folder/(ACCOUNT+"."+ext),value)
        check(ok=True)
        check(fresh)
        for ext, original in files.items():
            path=self.folder/(ACCOUNT+"."+ext)
            path.unlink()
            check()
            put(path,original)
            if original:
                put(path,original.replace(b"RECOVERY",b"RECOVERX") if ext=="txt" else original+b"\n")
                check()
                put(path,original)
        for name in ("DEMO009.txt", "DEMOx.txt", ACCOUNT+".manual", ACCOUNT+".txt.tmp", "extra"):
            path=self.folder/name
            put(path,b"")
            check()
            path.unlink()

    def test_retained_and_recovered_database(self):
        self.bind()
        con=self.setup_db()
        modules = {"ntui":SimpleNamespace(),"win32gui":SimpleNamespace(),
                   "pywinauto.controls.uiawrapper":SimpleNamespace(UIAWrapper=object),
                   "pywinauto.uia_element_info":SimpleNamespace(UIAElementInfo=object)}
        def job(profile):
            f=self.b/"rendered.py"
            put(f,self.recovery("render",profile,DAY if profile=="RECOVERED_FLAT" else OLD))
            with patch.dict(os.environ,HOME=str(self.b)), patch.dict(sys.modules,modules), patch.object(sys,"path",sys.path[:]), \
                    redirect_stdout(StringIO()), redirect_stderr(StringIO()):
                return runpy.run_path(str(f))["run"].__globals__
        g=job("RETAINED_ACCOUNT")
        populate(con,g,"700000000101")
        con.execute("DELETE FROM Orders WHERE Id>9")
        con.execute("DELETE FROM Executions WHERE Id>5")
        for o in g["R3"]["orders"]:
            row=[o[0],o[1],*map(int,o[2:7]),o[7],float(o[8]),float(o[9]),int(o[10]),int(o[11]),float(o[12])]
            con.execute("INSERT INTO Orders VALUES(NULL,1,?,?,?,?,?,?,?,?,?,?,?,?,?)",row)
        for x in g["R3"]["executions"]:
            row=[*map(int,x[:4]),*map(float,x[4:7]),*x[7:10],int(x[10]),int(x[11])]
            con.execute("INSERT INTO Executions VALUES(NULL,1,?,?,?,?,?,?,?,?,?,?,?,?)",row)
        con.commit()
        snapshot=sqlite3.connect(":memory:")
        self.addCleanup(snapshot.close)
        con.backup(snapshot)
        tf,_=checker.parse_tf(self.tf)
        view={"Positions":{"rows":[]},"Accounts":{"rows":[{"Cash value":"$50,542.70"}]},
              "Orders":{"rows":tf["orders"]},"Executions":{"rows":tf["execs"]}}
        def check(rendered,balances,ok):
            put(self.folder/(ACCOUNT+".txt"),record(balances))
            rendered["account_view"]=lambda:view
            with redirect_stdout(StringIO()) as out:
                rc=rendered["run"]()
            self.assertEqual(rc==0,ok,out.getvalue()[-300:])
            if ok: self.assertIn("new executions 0, new orders 0",out.getvalue())
        for mode, rec in (("RETAINED_ACCOUNT",self.marked), ("SWAPPED_FLAT",self.plan["replacement"]), ("RECOVERED_FLAT",self.rolled)):
            g=job(mode)
            check(g,rec,True)
            for key, value in (("modelProfit","NaN"),("confirmedProfit","-22.3801"),("floor","-1999"),("pendingSignal","x"),
                               ("dayPnlDate","2026-12-19"),("dayPnl","1e999")):
                check(g,dict(rec,**{key:value}),False)
            with patch.dict(view["Accounts"]["rows"][0],{"Cash value":"$50,542.71"}):
                check(g,rec,False)
            with patch.dict(view["Positions"],rows=[{"Quantity":"1"}]):
                check(g,rec,False)
            with patch.dict(view["Orders"]["rows"][0],State="Working"):
                check(g,rec,False)
            for sql in ("UPDATE Orders SET OrderId='12345678' WHERE Id=10","UPDATE Orders SET StopPrice=1 WHERE Id=11",
                        "UPDATE Executions SET Price=27455.25 WHERE Id=7","UPDATE Executions SET Fee=0.01 WHERE Id=6",
                        "UPDATE Executions SET Quantity=2 WHERE Id=1","UPDATE Orders SET Time=Time+10000000 WHERE Id=2",
                        "INSERT INTO Orders SELECT 99,Account,'77777777',Name,OrderAction,OrderType,Quantity,Filled,OrderState,Oco,LimitPrice,StopPrice,Time,Instrument,AvgFillPrice FROM Orders WHERE Id=12"):

                con.execute(sql)
                con.commit()
                check(g,rec,False)
                # Restore the independent snapshot.
                snapshot.backup(con)
        g.update(MODE="ACCOUNT")
        check(g,self.rolled,False)

    def evaluate(self, step, ok=True, args=None):
        def audit(n):
            return checker.parse_sr(self.states[n])["h2"]["lastCompletedAuditUtc"]
        opts = dict(a4=["recovered_start","--build","v45","--mvid",MVID],
                    a7=["handoff_ack","--run",R1,"--request-utc","2026-12-20T23:05:38.7445379Z"],
                    a8=["stopped","--run",R1,"--expect-recovery","False","--route","r1","--min-audit",audit("a7")],
                    a11=["clean_restart","--prev-route","r1","--prev-run",R1,"--mvid",MVID,"--build","v45"],
                    a12=["stopped","--run",R2,"--expect-recovery","False","--route","r2","--min-audit",audit("a11")])
        stage,*params = args or opts[step]
        return self.call(sys.executable,"-IB",self.h/"state_eval.py",stage,self.states[step],
                         "--recovery","--day",DAY,*params,ok=ok)

    def test_recovered_prefix_dates_profit_and_runs(self):
        self.bind()
        for step, path in self.states.items():
            self.evaluate(step)
            original = path.read_text()
            for old,new in (("rec.modelProfit="+BAL,"rec.modelProfit=-22.50"), ("rec.dayPnl=0","rec.dayPnl=NaN"),
                            ("rec.confirmedProfit="+BAL,"rec.confirmedProfit=-22.380001"), ("rec.start=50565.08","rec.start=50542.70"),
                            ("rec.lastEod="+DAY,"rec.lastEod="+OLD),("rec.confirmedDate="+DAY,"rec.confirmedDate="+OLD),
                            ("rec.modelDate="+DAY,"rec.modelDate="+OLD),("rec.dayPnlDate="+DAY,"rec.dayPnlDate="+OLD),
                            ("rec.floor=-2000","rec.floor=-1999"),("log.r3sha256="+self.hash,"log.r3sha256="+"f"*64),
                            ("session close enabled=True","session close enabled=False"), (MVID,"aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"),
                            ("v45, module","v44, module"),(P,P.replace("-22.38","-22.50"))):
                with self.subTest(step=step, field=old[:18]):
                    self.assertIn(old,original)
                    put(path,original.replace(old,new,1))
                    self.evaluate(step,False)
            put(path,original)
        for step in ("a4","a11"):
            path=self.states[step]
            orig=path.read_text()
            logs=checker.parse_sr(path)["logs"]
            start=next(l for l in logs if "startup DEMO" in l and R1 in l)
            for mutate in ("extra","stop","prefix","order","rollover","no-roll","banner","handoff"):
                if step=="a4" and mutate=="handoff": continue
                changed=logs[:]
                if mutate=="extra":
                    changed.insert(98,start.replace(R1,"3"*32))
                if mutate=="stop":
                    changed.remove([stop for stop in logs if "watchdog stopped" in stop][-1])
                if mutate=="prefix": changed[1]=changed[1].replace("120","121")
                if mutate=="order": changed.insert(-1,"2026-12-20 17:03:25.000 order 999999 Submitted")
                if mutate=="rollover": changed.append(P)
                if mutate=="no-roll": changed.remove(P)
                if mutate=="banner": changed.append(next(l for l in logs if "v45, module" in l))
                if mutate=="handoff": changed.remove(next(l for l in logs[98:] if "MANUAL ON" in l))
                header=orig.split("log: ",1)[0]
                for k,v in (("log.count",len(changed)),("log.sent",len(changed)),("log.sha256",digest(logbytes(changed)))):
                    header=re.sub(r"(?m)^"+k+r"=.*$",f"{k}={v}",header)
                for field,word in (("startup","startup DEMO"),("manualOn","MANUAL ON")):
                    n=sum(word in l for l in changed)
                    header=re.sub(r"(?m)^id\."+field+"=.*$",f"id.{field}={n}/{n}",header)
                put(path,header+"".join("log: "+l+"\n" for l in changed))
                self.evaluate(step,False)
            put(path,orig)
        self.evaluate("a4",False,["clean_restart","--prev-run",self.plan["run"],"--prev-route","r1","--build","v45","--mvid",MVID])
        self.evaluate("a11",False,["clean_restart","--prev-run",self.plan["run"],"--prev-route","r1","--build","v45","--mvid",MVID])

    def test_abort_never_credits_r3_or_unfinished_run(self):
        self.bind()
        post=(self.swap/"post_sr.txt").read_text().replace("2026-12-18T23:17","2026-12-20T23:17")
        path=self.b/"abort"
        post=f"inventory=5\nlog.r3sha256={self.hash}\n"+post
        put(path,post)
        self.call(sys.executable,"-IB",self.h/"sunday_flat.py","no-start",path)
        for text in (post.replace("hb1.held=True","hb1.held=False"),post.replace("rec.status=","rec.status=RECOVERY"),
                     post.replace("rec.modelProfit=-22.5","rec.modelProfit=-22.38"),self.states["a4"].read_text()):
            put(path,text)
            self.call(sys.executable,"-IB",self.h/"sunday_flat.py","no-start",path,ok=False)
        args=["stopped","--route","emergency","--expect-recovery","False","--run",R1]
        self.evaluate("a4",False,args)
        self.evaluate("a8",True,args)
        self.evaluate("a12",True,[*args[:-1],R2])
        # A failed first startup can shut down before the dated save.
        path = self.states["a8"]
        unrolled = edit_record(path.read_text(), self.plan["replacement"])
        lines = [s for s in unrolled.splitlines() if s != "log: "+P and "session 2026-12-21," not in s]
        n = sum(line.startswith("log: ") for line in lines)
        val = re.sub(r"(?m)^(log.count|log.sent)=.*$",lambda m:m[1]+"="+str(n),"\n".join(lines)+"\n")
        put(path,val)
        self.evaluate("a8",True,args)
        self.evaluate("a8",False)
        put(path,val.replace("rec.dayPnl=-22.5","rec.dayPnl=0"))
        self.evaluate("a8",False,args)
        put(self.states["a8"],post)
        self.evaluate("a8",False,[*args[:-1],self.plan["run"]])

    def test_complete_checklist_across_shells(self):
        history=PRIVATE_HISTORY
        book=(self.kit/"rehearsal_fe/FLAT_fe_checklist_1220.md").read_text()
        blocks=re.findall(r"^```bash\n(.*?)^```$",book,re.S|re.M)
        self.assertEqual(len(blocks),19)
        source=self.i/"flat_env_1220.sh"
        original=source.read_text()
        put(source,original.replace("/mnt/data/orderflox-research/box/a7/job.sh",str(self.b/"remove"))
            .replace("/mnt/data/orderflox-research/playback/mask.py",str(self.b/"mask.py")))
        put(self.b/"mask.py","import sys\nsys.stdout.write(sys.stdin.read())\n")
        put(self.b/"remove","cat removed\n")
        put(self.b/"removed",next(history.glob("1217_a13_*")).read_text().split("\n",1)[1])
        put(self.b/"rel",self.rel)
        put(self.h/"box_ps.sh",r'''set -eu
case ${1##*/} in
state_read_1220.ps1)
    [[ $# == 3 && $2 == 90 && $3 == "" ]]
    echo read >> reads
    cat "$(wc -l < reads).sr" ;;
manual_on.ps1)
    echo 'Request creation completed at 2026-12-20T23:05:38.7445379Z UTC for DEMO.manual' ;;
manual_release.ps1)
    [[ $# == 3 && $2 == 90 && "$3" == "$(cat rel)" ]]
    echo release >> releases
    echo 'removed: DEMO.manual while holding the instance lock | heartbeat still since 2026-12-20T23:07:27.2134852Z | gate kept: True | lock kept: True' ;;
*) exit 99 ;;
esac
''')
        for name,files,end in (("row_setup","configure press_ok","ROW READY (disabled)"),
                               ("enable_row","enable conf_ok inspect_on","ROW ON"),
                               ("disable_row","disable inspect_off","ROW OFF")):
            for suffix in files.split():
                stem = "1217_flat_" + ("a8_" if name == "disable_row" else "")
                # Keep the deployed UI grammar, redacting the unused account tab dump.
                raw = (history / (stem+suffix+".txt")).read_text()
                if suffix == "conf_ok":
                    raw = raw.split("Orders rows",1)[0]+"\n[exit 0]\n"
                put(self.b/suffix,raw)
            put(self.h/(name+".sh"),'set -eu\nfor f in '+files+'; do cp "$f" "rehearsal_fe/1220_${1}_$f.txt"; done\necho "'+end+': $1"\n')
        wrapper=(self.kit/"rehearsal_fe/reconcile.sh").read_text()
        wrapper=re.sub(r"(?m)^S=/tmp/.*$", f"T={self.b}; H={self.h}",wrapper)
        wrapper=wrapper.replace("/mnt/data/orderflox-research/box/guard.sh",str(self.b/"guard")).replace(
            "/mnt/data/orderflox-research/playback/mask.py",str(self.b/"mask.py"))
        self.assertNotIn("/mnt/data/",wrapper)
        put(self.h/"reconcile.sh",wrapper)
        put(self.b/"guard","exit 1\n")
        put(self.b/"job.sh",'''grep -q "MODE = 'RECOVERED_FLAT'" "$1" || exit 9
echo 'profile: RECOVERED_FLAT 2026-12-21'
echo 'new executions 0, new orders 0'
echo 'record: lastEod=2026-12-21'
echo 'view: DEMO orders 12, executions 7, cash 50542.70'
echo 'checks: 180, failed 0'
echo 'RESULT: RECONCILED'
echo '[exit 0]'
''')
        def shell(code,**opts):
            return self.call("bash","--norc","--noprofile","-euo","pipefail","-c",code,**opts)
        init=blocks[0].replace("/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot",str(self.b))
        shell(init)
        source="source install_fe/flat_env_1220.sh\n"
        shell(source+blocks[1],CLOCK="2026-12-20 16:59",ok=False)
        shell(source+blocks[11],ok=False)
        for block in blocks[1:]:
            shell(source+block)
            if "a6_manual_on" in block:
                saved = self.h / "1218_flat.env"
                original = saved.read_text()
                put(saved,original.replace("23:05:38","23:01:38"))
                shell(source+blocks[7],ok=False)
                put(saved,original)
            if "a10_release" in block:
                shell(source+block,ok=False)
                release,=self.h.glob("1218_a10_release_*")
                copy=release.with_name("1218_a10_release_180000.txt")
                put(copy,release.read_bytes())
                shell(source+blocks[12],ok=False)
                copy.unlink()
        self.assertEqual((self.b/"releases").read_text(),"release\n")
        manifest=json.loads((self.h/"1218_flat_1220.json").read_text())
        self.assertEqual(manifest["runs"],dict(a4=R1,a11=R2))
        self.assertEqual(manifest["steps"][-1],"a13_remove")
        self.assertEqual(len([k for k in manifest["sha256"] if k.startswith("1220_reconcile_")]),3)
        for k,v in manifest["sha256"].items():
            self.assertEqual(digest((self.h/k).read_bytes()),v)
