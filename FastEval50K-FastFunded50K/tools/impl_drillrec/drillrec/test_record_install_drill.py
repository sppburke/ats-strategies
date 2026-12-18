"""Offline only. Each run gets a private bot tree, synthetic profile and fake clock."""
import base64
import datetime as dt
from decimal import Decimal
import hashlib
import json
import os
from pathlib import Path
import re
import select
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HERE = Path(__file__).resolve().parent
BOT = HERE.parents[1]
sys.path.insert(0, str(BOT/"drills/tests"))
import dec17
STEM = "DEMO76309152"
RUN = "a123b456" + "d"*24
SIG = "FPL1_" + "b"*32
EVENING, DAY = "2026-12-21", "2026-12-22"
MVID = dec17.MODULE
NOW = int(dt.datetime(2026, 12, 22, 2, 50, tzinfo=dt.timezone.utc).timestamp())
GUARDED = int(dt.datetime(2026, 12, 22, 12, 25, tzinfo=dt.timezone.utc).timestamp())
SUCCESS = "DRILL INSTALL VERIFIED\n"
KEYS = ("format account mode FundedVersion start floor status lastEod confirmedProfit "
        "confirmedDate modelProfit modelDate dayPnl dayPnlDate recoveryRequired pendingSignal pendingDate").split()

# A single local pwsh, one script scope per request. The only mocked APIs are
# Documents, clock/sleep and the NinjaTrader process. Real sharing, file I/O,
# digest, path checks and File.Replace on the test filesystem.
HOST = r'''
function Get-Process($name){
 if($name -ne 'NinjaTrader'){throw}
 if($env:FAULT -ne 'nt'){123}
 if($env:FAULT -eq 'two_nt'){456}
}
function AssertHeld{
 foreach($i in 'lock','manual.gate'){
  try{$probe=[IO.File]::Open("$x.$i",'Open','ReadWrite','None')}
  catch [IO.IOException]{continue}
  $probe.Dispose()
  throw "missing lock"
 }
 [IO.File]::AppendAllText("$dir/held","both`n")
}
$base=$env:HOME
[Console]::WriteLine("ready")
while(![IO.File]::Exists("$base/end")){
 if(![IO.File]::Exists("$base/request")){Start-Sleep -Milliseconds 4;continue}
 $dir,$time,$env:FAULT,$busy=[IO.File]::ReadAllLines("$base/request")
 [IO.File]::Delete("$base/request")
 $env:USERPROFILE=$dir
 $env:DOCS="$dir/Documents"
 if($env:FAULT -eq 'redirect'){$env:DOCS="$dir/Other"}
 $clock=[DateTimeOffset]::FromUnixTimeSeconds([long]$time)
 $global:LASTEXITCODE=0
 $lock=$null
 try{
  if($busy){$lock=[IO.File]::Open($busy,'Open','ReadWrite','None')}
  $result=& "$dir/payload.ps1" 2>&1
  $rc=[string]$LASTEXITCODE
  $text=($result -join "`n")+"`n"
 }catch{$rc='1';$text='ERROR'}
 finally{if($lock){$lock.Dispose()}}
 if($text.StartsWith("nowUtc=")){$text=$text -creplace 'DEMO[0-9]+','DEMO'}
 [IO.File]::WriteAllText("$dir/output",$text)
 [IO.File]::WriteAllText("$dir/code.tmp",$rc)
 [IO.File]::Move("$dir/code.tmp","$dir/code")
}
'''

def execute(folder, payload, epoch, fault="", busy=""):
    folder = Path(folder)
    base = folder.parent
    payload = (payload.replace("[Environment]::GetFolderPath('MyDocuments')", "$env:DOCS")
               .replace("[DateTimeOffset]::UtcNow", "$clock")
               .replace("[DateTime]::UtcNow", "$clock.UtcDateTime")
               .replace("[datetime]::UtcNow", "$clock.UtcDateTime")
               .replace("Start-Sleep -Seconds 7", "$clock=$clock.AddSeconds(7)"))
    (folder / "payload.ps1").write_text(payload)
    (base / "request.tmp").write_text(f"{folder}\n{epoch}\n{fault}\n{busy}\n")
    (base / "request.tmp").rename(base / "request")
    code = folder / "code"
    deadline = time.monotonic() + 15
    while not code.exists():
        if time.monotonic() > deadline:
            raise TimeoutError
        time.sleep(.005)
    rc = int(code.read_text())
    code.unlink()
    return rc, (folder / "output").read_text()

def size(source):
    return len(base64.b64encode(source.encode("utf-16le")))

def dispatch(path, cap, arg):
    # No production transport is copied or invoked. Emulate the drill argument
    # filter, substitution and cap, then fault-inject in the local copy only.
    folder = Path(os.environ["HOME"])
    active = folder / "Documents/NinjaTrader 8/FastEval50K"
    fault = os.environ.get("FAULT", "")
    calls = folder / "calls"
    prior = calls.read_text() if calls.exists() else ""
    kind = {"record_install_drill.ps1": "write", "plan.ps1": "plan",
            "state_read.ps1": "after" if "write" in prior else "before"}[Path(path).name]
    assert re.fullmatch(r"[0-9:T.Z+-]*[a-f0-9]*", arg)
    assert cap == ("90" if kind in ("before", "after") else "60")
    payload = Path(path).read_text().replace("__SINCE__", arg)
    assert size(payload) < 8100
    with calls.open("a") as f:
        f.write(f"{kind} {size(payload)}\n")
    epoch = NOW + {"plan":0, "before":1, "write":10, "after":15}[kind]
    busy = ""
    if kind == "plan" and fault == "box_start":
        epoch = GUARDED
    if kind == "write":
        if fault in ("lock", "manual.gate"):
            busy = active / f"{STEM}.{fault}"
        elif fault in ("manual", "second"):
            (active / (STEM + (".manual" if fault == "manual" else "9.log"))).touch()
        elif fault == "hard":
            (folder / "linked").hardlink_to(active / f"{STEM}.txt")
        elif fault == "link":
            (active / f"{STEM}.lock").unlink()
            (active / f"{STEM}.lock").symlink_to(folder / "calls")
        elif fault in ("txt", "txt.heartbeat", "log"):
            with (active / f"{STEM}.{fault}").open("a") as f:
                f.write("changed\n")
        elif fault in ("old_hash", "new_hash", "log_hash", "hb_hash"):
            offset = 64*("old_hash", "new_hash", "log_hash", "hb_hash").index(fault)
            start, tail = arg.rsplit(":", 1)
            bad = start + ":" + tail[:offset] + "0"*64 + tail[offset+64:]
            payload = payload.replace(arg, bad)
        elif fault == "proof":
            payload = payload.replace(arg, arg[:-1])
        elif fault == "stale":
            epoch += 121
        elif fault == "future":
            epoch -= 8
        elif fault == "commit":
            # Advance the guard clock to the first blocked minute only at
            # the last G, keeping proof age valid so no other veto can fire.
            assert payload.count("\nG\n$e='replace'") == 1
            payload = payload.replace("\nG\n$e='replace'", "\n$clock=[DateTimeOffset]::FromUnixTimeSeconds("
                                      + str(GUARDED) + ")\n$ts=$clock.ToUnixTimeSeconds()\nG\n$e='replace'")
        elif fault in ("copy", "readback", "temp"):
            line, target = {"copy": ("[IO.File]::Copy($r,$y)", "$y"),
                            "readback": ("[IO.File]::Replace($q,$r,[NullString]::Value)", "$r"),
                            "temp": ("$e='replacement'", "$q")}[fault]
            payload = payload.replace(line, line+'\n[IO.File]::AppendAllText('+target+',"bad")')
        elif fault == "both":
            for line in ("\nV\n$t=", "\n[IO.File]::Copy", "\n[IO.File]::Replace", "\n'INSTALL OK'"):
                assert line in payload
                payload = payload.replace(line, "\nAssertHeld" + line)
        elif fault == "late_log":
            payload = payload.replace("\nV\nG\n", '\n[IO.File]::AppendAllText("$x.log","bad")\nV\nG\n')
        elif fault == "late_stem":
            payload = payload.replace("\nI 6\n", '\n[IO.File]::Move("$x.manual","$d/DEMO88.manual")\nI 6\n')
    if kind == "before" and fault == "tamper":
        with next(folder.glob("bot/drills/run_*/state.json")).open("a") as f:
            f.write(" ")
    rc, text = execute(folder, payload, epoch, fault, busy)
    if kind in ("plan", "write"):
        with (folder / "raw").open("a") as f:
            f.write(text)
    if kind == "before" and fault == "fake_hash":
        text = re.sub("record.sha256=.*", "record.sha256="+"A"*64, text)
    if kind == "before" and fault == "fake_log":
        text = text.replace("reconnect 1", "reconnect 2")
    if fault == "noise_"+kind:
        text += "PRIVATE " + STEM + ".txt\n"
    if fault == "stderr_"+kind:
        print("PRIVATE "+STEM, file=sys.stderr)
    sys.stdout.write(text)
    return rc

def dump(file, data):
    file.write_text(json.dumps(data, sort_keys=True))

def encode(record):
    return "".join(f"{k}={record[k]}\n" for k in KEYS).encode()

def sha(data):
    return hashlib.sha256(data).hexdigest()

def fixture_logs(kind, manual, active, signal):
    # Real log grammar and fault traces from the existing offline drill suite.
    sample = (BOT / "drills/tests/test_drill_state_eval.py").read_text()
    start, end = sample.index("def prev_ordinary_lines"), sample.index("BASE_ARGS =")
    ns = dict(R_CUR=RUN, R_PREV="1"*32, SIG=signal, MVID=MVID, DAY=DAY)
    exec(sample[start:end], ns)
    body = ns["d1_body"](include_stop=True, include_manual=manual) if kind == "D1" else ns["d2_body"]()
    current = ns["preamble_lines"]() + body
    if kind == "D2":
        current = [s.replace("18:10:", "19:50:").replace("18:30", "20:00").replace("18:32:", "20:02:")
                   .replace("18:40:", "20:10:") for s in current]
    prior = ns["prev_ordinary_lines"]()
    if kind == "D2":
        d1 = ns["preamble_lines"]()+ns["d1_body"](include_stop=True)
        prior = [s.replace("1"*32, "3"*32) for s in prior]
        prior.extend(s.replace(RUN, "1"*32).replace(signal, "FPL1_"+"e"*32) for s in d1)
    rows = prior + current
    raw = "\r\n".join(rows) + "\r\n"
    return (raw.replace("2026-12-18", EVENING).replace("2026-12-19", DAY).replace(" v43,", " v45,")
            .replace("DEMO", STEM).replace("C:\\Users\\x\\", str(active)+"/").encode())

class Installer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = tempfile.TemporaryDirectory(dir=HERE)
        path = Path(cls.base.name)
        (path/"host.ps1").write_text(HOST)
        env = dict(os.environ, HOME=str(path), POWERSHELL_TELEMETRY_OPTOUT="1",
                   POWERSHELL_UPDATECHECK="Off", DOTNET_CLI_TELEMETRY_OPTOUT="1")
        cls.host = subprocess.Popen(["pwsh", "-NoLogo", "-NoProfile", "-NonInteractive", "-File", path/"host.ps1"],
                                    env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        assert select.select([cls.host.stdout], [], [], 15)[0] and cls.host.stdout.readline() == b"ready\n"

    @classmethod
    def tearDownClass(cls):
        (Path(cls.base.name)/"end").touch()
        out, err = cls.host.communicate(timeout=15)
        cls.base.cleanup()
        assert not out and not err and cls.host.returncode == 0

    def fixture(self, kind="D1", manual=False, *, outcome=None, terminal="", reported=False, short=False):
        self.tmp = tempfile.TemporaryDirectory(dir=self.base.name)
        self.addCleanup(self.tmp.cleanup)
        self.folder = f = Path(self.tmp.name)
        self.drills = d = f/"bot/drills"
        self.home = h = f/"bot/rehearsal_fe"
        self.tools = t = f/"bot/impl_drillrec/drillrec"
        self.run_dir = root = d/"run_{}_20261221".format(kind)
        self.active = active = f/"Documents/NinjaTrader 8/FastEval50K"
        self.archive = active.parent/"FastEval50K_archive"/f"drill_{kind}_{EVENING}_{RUN[:8]}"
        self.saved = self.archive/(STEM+".txt.marked")
        self.record = active/(STEM+".txt")
        self.receipts = root/"record_install"
        for path in (root, h, t, active):
            path.mkdir(parents=True)
        self.install = f/"bot/install_fe"
        dec17.install(self.install)
        for name in ("baseline.py", "drill_state_eval.py", "drill_eval.py", "evidence.py", "observations.py", "transport.sh"):
            shutil.copyfile(BOT/"drills"/name, d/name)
        for name in ("runs_check.py", "log_grammar.py", "state_read.ps1"):
            shutil.copyfile(BOT/"rehearsal_fe"/name, h/name)
        shutil.copyfile(HERE/"record_install_drill.ps1", t/"record_install_drill.ps1")
        self.command = t/"record_install_drill.sh"
        self.command.write_text((HERE/self.command.name).read_text().replace('"box_ps.sh"', '"offline.sh"'))
        (d/"offline.sh").write_text('exec python3 -IB "$STUB" dispatch "$@"\n')
        self.guard = f/"silent"
        self.guard.write_text("exit 1\n")
        self.env = dict(os.environ, HOME=str(f), STUB=str(Path(__file__).resolve()),
                        DRILL_TEST_T=str(f), DRILL_TEST_GUARD=str(self.guard),
                        DRILL_TEST_MASK=str(self.guard), DRILL_TEST_CT="2026-12-21T19:00:00")
        for name in (".post.lock", ".watch.lock", "post_done"):
            (root/name).touch()
        d1 = kind == "D1"
        signal = SIG.replace("FPL", "FPS") if short else SIG
        end = outcome or (("D1_OPEN_HELD" if d1 else "D2_OPEN_PROTECTED") if manual
                          else ("D1_FLAT" if d1 else "D2_FLAT_BRACKET"))
        hand = manual and end != "D1_OPEN_UNHELD"
        request = DAY + ("T00:45:29Z" if d1 else "T02:05:00Z")
        hold = dict(code=kind+"_OPEN_HANDOFF", state="completed", request_utc=request) if hand else None
        hr, minute, utc = ("18", "32", "00") if d1 else ("20", "02", "02")
        start = Decimal("50565.08")
        floor = Decimal("-1874.5")
        conf = Decimal({"PASSED":"2990", "FAILED":"-1860"}.get(terminal, "125.5"))
        model, daily = Decimal("120"), Decimal("40" if not d1 else "0")
        before = start+conf
        debit = Decimal("0.94")
        gross = Decimal("40" if terminal=="PASSED" or not d1 else "-20")
        cash = before+gross-debit*2
        self.cfg = dict(DRILL_KIND=kind, EVENING=EVENING, DAY=DAY, BUILD="v45", MVID=MVID,
                        PREV_ROUTE="ordinary" if d1 else "post_drill",
                        H=str(h), DH=str(d), PREV_RUN="1"*32, START_BALANCE=start, PRE_CASH=before,
                        PRE_FLOOR=floor, PRE_MODEL_PROFIT=model, PRE_CONFIRMED_PROFIT=conf, PRE_DAY_PNL=daily,
                        DRILL="18:30" if d1 else "20:00", DRILL_SIDE="-1" if short else "1",
                        COST="2.00", VERIFIED_RT="1.88", CASH_ONLY="-1" if reported else "0.94", BASE_EXEC="1",
                        AUTO_HANDOFF_OPEN="yes" if hand or not manual else "no",
                        CUT_DURATION_SEC=60, RESTART_DOWN_SEC=30, FAULT_MAX_SEC=180 if d1 else 600)
        (root/"drill.env").write_text("".join(f"{k}={v}\n" for k,v in self.cfg.items()))
        for name, subkind, stamp in (
                ("fault_started", "disconnect" if d1 else "nt_exit", minute+":00"),
                ("cut_start" if d1 else "d2_nt_exited", "disconnected" if d1 else "zero", minute+":06"),
                ("cut_verified" if d1 else "d2_stopped", "duration" if d1 else "stopped", "33:06" if d1 else "02:30"),
                ("fault_ended", "reconnect" if d1 else "nt_restarted", "33:06" if d1 else "03:10")):
            (root/(name+".txt")).write_text(f"utc={DAY}T{utc}:{stamp}Z\nkind={kind}_{subkind}\nrun={RUN}\nevening={EVENING}\n")
        eid = "900001_1"
        legs = dict(stop="900002", target="900003")
        won = "stop" if gross < 0 else "target"
        closer = legs[won]
        xid = closer+"_1"
        label = "Stop loss" if won == "stop" else "Profit target"
        self.state = dict(kind=kind, evening=EVENING, run=RUN, run_seen=RUN, end=end+": observed", hold=hold,
                          phase="POST_FAULT", fault_valid=True, check_ok=True, post_tf_ok=True,
                          post_open_protected=manual, qualified_outcome=kind, ack=d1 and hand, shutdown_verified=not d1,
                          fault_started=hr+":"+minute+":00", fault_ended="18:33:06" if d1 else "20:03:10",
                          down=EVENING+"T"+hr+":"+minute+":06",
                          outage_pair=[EVENING+"T18:32:11", EVENING+"T18:32:18"],
                          entry=dict(id=eid, order_id="900001", name=signal,
                                     time="12/21/2026 "+("06:30:01 PM" if d1 else "08:00:01 PM")),
                          exit=None if manual else dict(id=xid, order_id=closer, name=label,
                                                       time="12/21/2026 "+("06:39:00 PM" if d1 else "08:04:00 PM")),
                          entry_cash=None if reported else float(before-debit), legs=legs,
                          base_order_ids=["800001"], base_exec_ids=["800001_1"])
        dump(root/"state.json", self.state)
        if manual:
            (root/"hold.request").write_text(request+"\n")
            dump(root/"handoff.json", dict(run=RUN, route="owner", verified=True, exclusive=True,
                 authorized_ct=EVENING+("T18:45:45" if d1 else "T20:05:30")))
            (active/(STEM+".manual")).touch()
        self.marked = dict(format="9", account=STEM, mode="evaluation", FundedVersion="10", start=str(start),
                           floor=str(floor), status="RECOVERY", lastEod=DAY, confirmedProfit=str(conf), confirmedDate=DAY,
                           modelProfit=str(model), modelDate=DAY, dayPnl=str(daily), dayPnlDate=DAY,
                           recoveryRequired="1", pendingSignal=signal, pendingDate=DAY)
        self.old = encode(self.marked)
        self.record.write_bytes(self.old)
        for suffix in (".lock", ".manual.gate"):
            (active/(STEM+suffix)).touch()
        logs = fixture_logs(kind, manual, active, signal)
        if short:
            logs = logs.replace(b" side 1 ", b" side -1 ")
        (active/(STEM+".log")).write_bytes(logs)
        utc_hb = DAY+("T00:46:00" if d1 else "T02:02:04")
        hb = (f"dispatchUtc={utc_hb}.0000000Z\nlastCompletedAuditUtc={utc_hb}.1000000Z\n"
              f"completed=True\nheld={d1}\nrun={RUN}\nmanualHold={d1 and manual}\n"
              "stateOk=True\nvalidated=True\nrecoveryRequired=True\n")
        (active/(STEM+".txt.heartbeat")).write_text(hb)
        self.initial = {p.name:p.read_bytes() for p in active.iterdir()}
        self.final_sr = root/"post_sr_001_final.txt"
        self.read_sr(self.final_sr, NOW-40)
        self.check_stopped()
        pre = {k:self.marked[k] for k in ("start","floor","confirmedProfit","modelProfit","dayPnl","lastEod")}
        pre.update(cash=float(before), exec_ids=["800001_1"], order_ids=["800001"],
                   exec_terms={"800001_1":[1,1,0,1,20100,0,0,"prior","800001",0,20]},
                   order_terms={"800001":["prior",0,1,1,1,2,"",0,0,1,20,20100]}, manual_ids={})
        dump(root/"pre_baseline.json", pre)
        self.clean = dict(self.marked, status=terminal, recoveryRequired="0", pendingSignal="", pendingDate="",
                          confirmedProfit=float(cash-start), modelProfit=float(model+gross-2), dayPnl=float(daily+gross-2))
        del self.clean["account"]
        self.new = encode({**{k:f"{v:.2f}" if isinstance(v,float) else v for k,v in self.clean.items()}, "account":STEM})
        charge = .94 if reported else 0
        exprice = 20000+float(gross)/2*(-1 if short else 1)
        fills = {**pre["exec_terms"], eid:[10,1,0,1,20000,charge,0,signal,"900001",int(short),20],
                 xid:[11,0,1,1,exprice,charge,0,label,closer,int(not short),20]}
        orders = {**pre["order_terms"], "900001":[signal,3 if short else 0,1,1,1,2,"",0,0,10,20,20000]}
        for leg, name, typ, limit, stop in (("stop","Stop loss",4,0,20010 if short else 19990),
                                            ("target","Profit target",0,19980 if short else 20020,0)):
            orders[legs[leg]] = [name,1 if short else 2,typ,1,int(leg==won),2 if leg==won else 1,eid,
                                 limit,stop,11,20,exprice if leg==won else 0]
        self.history = dict(pre, cash=float(cash), exec_ids=sorted(fills), order_ids=sorted(orders),
                            exec_terms=fills, order_terms=orders, **{k:self.clean[k] for k in ("confirmedProfit","modelProfit","dayPnl")})
        dump(root/"replacement.json", self.clean)
        dump(root/"history.json", self.history)
        arith = (f"drill arithmetic: kind {kind} | pre_cash {before:.2f} | gross {gross:.2f} | final_cash {cash:.2f}"
                 f" | charges 1.88 | new_confirmedProfit {cash-start:.2f} | new_modelProfit {model+gross-2:.2f}"
                 f" | new_dayPnl {daily+gross-2:.2f}")
        self.job = root/"reconcile_POST.XXXXXX"
        self.job.write_text(f"{arith}\nfee_check_ok=True\nREPLACEMENT_JSON: {json.dumps(self.clean)}\n"
                            f"HISTORY_JSON: {json.dumps(self.history)}\nRESULT: RECONCILED\n[exit 0]\n")
        tag = kind.lower()
        (root/f"{tag}_off_result.txt").write_text(f"command exit 0\nSESSION OFF OK: {tag}\n")
        (root/"post_inspect_001.txt").write_text("INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off\n[exit 0]\n")
        account = f"SUMMARY: DEMO orders 4, non-terminal 0 | DEMO positions 0 | DEMO executions 3 | cash {cash:.2f}"
        (root/"post_tf_001.txt").write_text(account+"\nRESULT: COMPLETE\n[exit 0]\n")
        self.summary = root/"post_summary.txt"
        self.summary.write_text("\n".join([
            f"drill post checks ({kind}) {EVENING} 20:49:40 CT, run {RUN}, watch end: {end}, hold: {hold['code'] if hold else '-'}",
            "row off: INSPECTION OK", "stopped check passed", "ALL RUNS STOPPED",
            *(["manual switch present (release only after stopped reconciliation and format-9 update; RECOVERY.md 6)"] if manual else []),
            "account: " + account, "POST reconciliation: RECONCILED", arith,
            f"A10 release argument (log lines:digest): {len(logs.splitlines())}:{sha(logs)}", "RESULT: ALL CHECKS PASSED", ""]))

    def read_sr(self, path, epoch):
        source = (self.home/"state_read.ps1").read_text().replace("__SINCE__", "")
        rc, text = execute(self.folder, source, epoch)
        self.assertEqual(rc, 0)
        self.privacy(text.replace(str(self.active), "profile"))
        path.write_text(text)

    def check_stopped(self):
        c = self.cfg
        p = subprocess.run([sys.executable, "-IB", self.drills/"drill_state_eval.py", "stopped",
                            self.final_sr, "--day", DAY, "--run", RUN, "--evidence", self.run_dir,
                            "--expect-recovery", "True", "--route", c["DRILL_KIND"].lower(),
                            "--start", str(c["START_BALANCE"]), "--floor", str(c["PRE_FLOOR"]),
                            "--confirmed-profit",str(c["PRE_CONFIRMED_PROFIT"]), "--model-profit",str(c["PRE_MODEL_PROFIT"]),
                            "--day-pnl",str(c["PRE_DAY_PNL"]), "--verified-rt",c["VERIFIED_RT"], "--drill-side",c["DRILL_SIDE"]],
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, [line for line in p.stdout.splitlines() if line.startswith("FAIL")])
        self.assertFalse(p.stderr)
        Path(str(self.final_sr)+".stopped.txt").write_text(p.stdout)

    def privacy(self, value):
        for token in (STEM, STEM[4:], "PRIVATE", self.folder.name):
            self.assertFalse(token in value, "private output")

    def invoke(self, expected=SUCCESS, fault="", *, args=None):
        args = args if args is not None else [self.run_dir]
        result = subprocess.run(["bash", self.command, *args], env=dict(self.env, FAULT=fault),
                                capture_output=True, text=True, timeout=30)
        self.privacy(result.stdout + result.stderr)
        self.assertFalse(result.stderr)
        if (self.folder/"raw").exists():
            raw = (self.folder/"raw").read_text()
            self.privacy(raw)
            for line in raw.splitlines():
                self.assertTrue(re.fullmatch(r"[A-F0-9]{64}:[A-F0-9]{64}|INSTALL OK|STOP: [a-z]+", line),
                                "unexpected PowerShell output")
        if self.receipts.is_dir():
            self.assertEqual(self.receipts.stat().st_mode & 0o777, 0o700)
            for path in self.receipts.iterdir():
                self.privacy(path.name + path.read_text())
                self.assertFalse(re.search(r"DEMO|\.txt|PRIVATE|log: |[/\\]", path.read_text()))
                self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        if expected == SUCCESS:
            self.assertEqual(result.stdout, SUCCESS)
            self.assertEqual(result.returncode, 0)
        else:
            self.assertEqual(result.stdout, "STOP: "+expected+"\n")
            self.assertEqual(result.returncode, 7 if expected=="guard" else (2 if len(args) != 1 else 9))
        self.assertFalse(list(self.active.glob("*.tmp")))

    def success(self, fault=""):
        self.invoke(fault=fault)
        self.assertEqual(self.record.read_bytes(), self.new)
        self.assertEqual(self.saved.read_bytes(), self.old)
        self.assertEqual({p.name:p.read_bytes() for p in self.active.iterdir()}, {**self.initial,self.record.name:self.new})
        self.assertEqual([p.name for p in self.archive.iterdir()], [self.saved.name])
        self.assertEqual((self.receipts/"result.txt").read_text(), SUCCESS)
        self.assertIn("marked.sha256="+sha(self.old), (self.receipts/"before.txt").read_text())
        self.assertIn("record.sha256="+sha(self.new).upper(), (self.receipts/"readback.state").read_text())
        self.assertEqual([line.split()[0] for line in (self.folder/"calls").read_text().splitlines()],
                         ["plan", "before", "write", "after"])
        # Run the existing next steps with the real unmodified state reader
        # under the local host and the original verify command.
        file = self.run_dir/"installed.state"
        self.assertFalse(file.exists())
        self.read_sr(file, NOW+30)
        p = subprocess.run([sys.executable, "-IB", self.drills/"baseline.py", self.run_dir, "verify", file],
                           capture_output=True)
        self.assertEqual((p.returncode, p.stdout, p.stderr), (0, b"", b""))

    def test_d1_flat_both_locks(self):
        self.fixture()
        self.success("both")
        self.assertEqual((self.folder/"held").read_text(), "both\n"*4)

    def test_d2_flat(self):
        self.fixture("D2")
        self.success()

    def test_friday_identity(self):
        self.fixture()
        for filename in ("10_seed_output_verified.txt", "10_eval_base_output_verified.txt",
                         "10_eval_extreme_output_verified.txt", "10_loaded_mvid.txt", "pins.env",
                         "target.env", "10_seed_attempt.txt", "FastEval50K_v45_1218.cs"):
            with self.subTest(filename=filename):
                path = self.install/filename
                original = path.read_bytes()
                path.write_bytes(original + b"changed\n")
                self.invoke("run")
                path.write_bytes(original)
        self.assertFalse((self.folder/"calls").exists())

    def test_d2_build_module_predecessor(self):
        self.fixture("D2")
        path = self.run_dir/"drill.env"
        original = path.read_text()
        for old, new, reason in (("v45","v44","run"), (MVID, "f"+MVID[1:],"run"),
                                 ("1"*32, "3"*32, "stopped"), ("post_drill","ordinary","run")):
            path.write_text(original.replace(old,new))
            self.invoke(reason)
        self.assertFalse((self.folder/"calls").exists())

    def test_only_current_banner(self):
        self.fixture()
        saved = self.final_sr.read_text()
        banner = [s for s in saved.splitlines(True) if "FastEval50K v45," in s][-1]
        prior, _, rest = saved.rpartition(banner)
        for substitute in ("", banner+banner, banner.replace("v45","v44"), banner.replace(MVID,"f"+MVID[1:])):
            self.final_sr.write_text(prior + substitute + rest)
            self.invoke("stopped")
        self.assertFalse((self.folder/"calls").exists())

    def test_d1_protected(self):
        self.fixture(manual=True)
        self.success()

    def test_d2_protected(self):
        self.fixture("D2", manual=True)
        self.success()

    def test_post_through_installed_state(self):
        # Exercise the actual POST summary and artifact writers. In this copy
        # only, every transport function is replaced by a local fixture read.
        self.fixture("D2", manual=True)
        root = self.run_dir
        self.final_sr.rename(self.folder/"sr")
        Path(str(self.final_sr)+".stopped.txt").unlink()
        (root/"post_inspect_001.txt").rename(self.folder/"inspection")
        (root/"post_tf_001.txt").rename(self.folder/"tabs")
        for file in ("replacement.json","history.json","post_summary.txt","post_done"):
            (root/file).unlink()
        (self.drills/"fixture.sh").write_text('''
guard_clear() { return 0; }
job_run() { cat "$HOME/inspection"; }
job_ok() { grep -qxF '[exit 0]' "$1"; }
tabs() { cat "$HOME/tabs"; }
''')
        source = (BOT/"drills/drill_post.sh").read_text()
        source = source.replace('"$D/transport.sh"', '"$D/fixture.sh"').replace(
            'bash "$D/box_ps.sh" "$H/state_read.ps1" 90 ""', 'cat "$HOME/sr"')
        self.assertNotIn('box_ps.sh',source)
        (self.drills/"local_post.sh").write_text(source.replace("python3 -I ", "python3 -IB "))
        (self.drills/"drill_reconcile.sh").write_text('''
set -eu
dir="$(dirname "$2")"
python3 -IB "$(dirname "$0")/baseline.py" "$dir" post "$dir/reconcile_POST.XXXXXX"
grep -E '^(drill arithmetic:|RESULT:)' "$dir/reconcile_POST.XXXXXX"
''')
        result = subprocess.run(["bash",self.drills/"local_post.sh",root/"drill.env"],
                                env=dict(self.env,DRILL_TEST_FIND=str(self.folder/"find")),capture_output=True)
        self.assertEqual((result.returncode,result.stdout,result.stderr),(0,b"",b""))
        self.success()

    def test_d1_independent_handoff(self):
        self.fixture(manual=True, outcome="D1_OPEN_UNHELD")
        self.success()

    def test_d1_handoff_end(self):
        # Since I173 D1_OPEN_HANDOFF is a HOLD code only (drills/QUESTIONS_drills.md Q7); the drills gate refuses it as END.
        self.fixture(manual=True, outcome="D1_OPEN_HANDOFF")
        self.invoke("route")
        self.assertFalse((self.folder/"calls").exists())
        self.assertFalse(self.archive.exists())
        self.assertEqual(self.record.read_bytes(), self.old)

    def test_d1_terminal_failed(self):
        self.fixture(terminal="FAILED")
        self.success()

    def test_d2_terminal_passed_reported_fees_short(self):
        self.fixture("D2", terminal="PASSED", reported=True, short=True)
        self.success()

    def test_early_guard(self):
        self.fixture()
        self.guard.write_text("exit 0\n")
        self.invoke("guard")
        self.assertFalse((self.folder/"calls").exists())

    def test_non_silent_guard(self):
        self.fixture()
        for data in ("echo", "echo PRIVATE >&2", "exit 2"):
            self.guard.write_text(data+"\nexit 1\n")
            self.invoke("guard")
            self.assertFalse((self.folder/"calls").exists())

    def test_lookahead(self):
        self.fixture()
        for clock in ("2026-12-21T06:22:00", "2026-12-19T09:54:59", "2026-12-22T08:01:00"):
            self.env["DRILL_TEST_CT"] = clock
            self.invoke("guard")
            self.assertFalse((self.folder/"calls").exists())

    def test_redispatch_guard(self):
        self.fixture()
        self.guard.write_text('if grep -qs before "$HOME/calls"; then exit 0; fi\nexit 1\n')
        self.invoke("guard")
        self.assertNotIn("write", (self.folder/"calls").read_text())
        self.assertEqual(self.record.read_bytes(), self.old)

    def test_commit_guard(self):
        self.fixture()
        self.invoke("guard", "commit")
        self.assertEqual(self.saved.read_bytes(), self.old)
        self.assertEqual({p.name:p.read_bytes() for p in self.active.iterdir()}, self.initial)
        self.assertEqual((self.folder/"raw").read_text().splitlines()[-1], "STOP: guard")

    def test_existing_empty_archive(self):
        self.fixture()
        self.archive.mkdir(parents=True)
        self.invoke("archive")
        self.assertFalse(list(self.archive.iterdir()))
        self.assertEqual(self.record.read_bytes(), self.old)

    def test_existing_marked_archive(self):
        self.fixture()
        self.archive.mkdir(parents=True)
        self.saved.write_bytes(b"preserve")
        self.invoke("archive")
        self.assertEqual(self.saved.read_bytes(), b"preserve")
        self.assertEqual(self.record.read_bytes(), self.old)

    def test_archive_root_link(self):
        self.fixture()
        self.archive.parent.symlink_to(self.folder, target_is_directory=True)
        self.invoke("archive")
        self.assertFalse(self.archive.exists())
        self.assertEqual(self.record.read_bytes(), self.old)

    def test_documents_link(self):
        self.fixture()
        real = self.folder/"Real"
        docs = self.folder/"Documents"
        docs.rename(real)
        docs.symlink_to(real, target_is_directory=True)
        self.invoke("paths")
        self.assertEqual(self.record.read_bytes(), self.old)

    def test_protected_no_switch(self):
        self.fixture("D2", manual=True)
        (self.active/(STEM+".manual")).unlink()
        self.invoke("inventory")
        self.assertFalse(self.archive.exists())

    def test_flat_preexisting_switch(self):
        self.fixture()
        switch = self.active/(STEM+".manual")
        switch.touch()
        self.invoke("inventory")
        self.assertTrue(switch.exists())
        self.assertFalse(self.archive.exists())

    def test_held_gate_missing(self):
        self.fixture()
        (self.active/(STEM+".manual.gate")).unlink()
        self.invoke("lock")
        self.assertFalse((self.active/(STEM+".manual.gate")).exists())

    def test_unchanged_shape_second_stem(self):
        self.fixture()
        (self.active/(STEM+".log")).rename(self.active/"DEMO88.log")
        self.invoke("inventory")
        self.assertFalse(self.archive.exists())

    def test_independent_wrong_marker(self):
        self.fixture()
        self.record.write_bytes(self.old.replace(SIG.encode(), SIG.replace("b","c").encode()))
        self.invoke("changed")
        self.assertFalse(self.archive.exists())

    def test_revoked_handoff(self):
        self.fixture(manual=True)
        p = self.run_dir/"handoff.json"
        dump(p, dict(json.loads(p.read_text()), verified=False))
        self.invoke("route")
        self.assertFalse((self.folder/"calls").exists())

    def test_emergency(self):
        self.fixture()
        (self.run_dir/"emergency").touch()
        self.invoke("setup")
        self.assertFalse((self.folder/"calls").exists())

    def test_altered_post(self):
        self.fixture()
        for old, new in (("ALL CHECKS PASSED", "FAIL"), (RUN, RUN[:-1]+"1"),
                         ("log lines:digest): ", "log lines:digest): 9"), ("watch end: D1_FLAT", "watch end: D1_OPEN_HELD")):
            original = self.summary.read_text()
            self.summary.write_text(original.replace(old, new))
            self.invoke("post")
            self.summary.write_text(original)
        self.assertFalse((self.folder/"calls").exists())

    def test_conflicting_reconciliation(self):
        self.fixture()
        original = self.job.read_text()
        for old,new in (("fee_check_ok=True","fee_check_ok=False"), ("[exit 0]", "[exit 1]"),
                        ("REPLACEMENT_JSON: {", 'REPLACEMENT_JSON: {"status":"FAILED",'),
                        ("RESULT: RECONCILED","RESULT: UNRESOLVED\nRESULT: RECONCILED")):
            self.job.write_text(original.replace(old,new))
            self.invoke("settlement")
        self.assertFalse((self.folder/"calls").exists())

    def test_edited_replacement(self):
        self.fixture()
        for update in (dict(modelProfit=123),dict(account=STEM),dict(status="FAILED"),dict(floor="-2000")):
            dump(self.run_dir/"replacement.json", dict(self.clean, **update))
            self.invoke("settlement")
        self.assertFalse((self.folder/"calls").exists())

    def test_edited_history_and_replacement_and_job(self):
        self.fixture()
        for name in ("replacement.json","history.json","reconcile_POST.XXXXXX"):
            file = self.run_dir/name
            file.write_text(file.read_text().replace('"dayPnl": -22.0','"dayPnl": 99.0'))
        self.invoke("settlement")
        self.assertFalse((self.folder/"calls").exists())

    def test_wrong_entry(self):
        self.fixture("D2")
        self.state["entry"]["name"] = SIG.replace("b","c")
        dump(self.run_dir/"state.json",self.state)
        self.invoke("stopped")
        self.assertFalse((self.folder/"calls").exists())

    def test_bad_evidence_link(self):
        self.fixture()
        p = self.run_dir/"history.json"
        p.rename(self.folder/"alias")
        p.symlink_to(self.folder/"alias")
        self.invoke("settlement")
        self.assertFalse((self.folder/"calls").exists())

    def test_bad_argument(self):
        self.fixture()
        self.invoke("folder", args=[])
        self.invoke("folder", args=[STEM+".txt"])
        self.invoke("folder", args=[self.run_dir, STEM])
        self.assertFalse((self.folder/"calls").exists())

    def test_copy_verification(self):
        self.fixture()
        self.invoke("archive","copy")
        self.assertEqual(self.record.read_bytes(), self.old)
        self.assertEqual(self.saved.read_bytes(), self.old+b"bad")

    def test_log_changes_at_commit(self):
        self.fixture()
        self.invoke("archive","late_log")
        self.assertEqual(self.saved.read_bytes(), self.old)
        self.assertEqual(self.record.read_bytes(), self.old)

    def test_switch_stem_changes_at_commit(self):
        self.fixture(manual=True)
        self.invoke("archive", "late_stem")
        self.assertEqual(self.saved.read_bytes(), self.old)
        self.assertTrue((self.active/"DEMO88.manual").exists())
        self.assertEqual(self.record.read_bytes(), self.old)

    def test_readback_verification(self):
        self.fixture()
        self.invoke("replace", "readback")
        self.assertEqual(self.record.read_bytes(), self.new+b"bad")
        self.assertEqual(self.saved.read_bytes(), self.old)
        self.assertFalse((self.receipts/"result.txt").exists())

    def test_no_retry_on_ambiguous_write(self):
        self.fixture()
        self.invoke("install unconfirmed", "noise_write")
        self.assertEqual(self.record.read_bytes(),self.new)
        self.invoke("setup")
        self.assertEqual((self.folder/"calls").read_text().count("write"),1)

    def test_transport_maxima(self):
        # Evaluate wrapper render functions alone. Independently check the
        # actual drill filter and both encoders on the complete longest inputs.
        self.fixture()
        source = self.command.read_text().split("<<'PY'\n",1)[1].split("\ntry:\n    with tempfile.TemporaryDirectory",1)[0]
        previous = sys.argv
        ns = {}
        try:
            sys.argv = ["-", str(self.command), str(self.run_dir)]
            exec(source, ns)
        finally:
            sys.argv = previous
        marked = dict(self.marked)
        del marked["account"]
        extreme = "-999999999.99999999999999999E-999"
        for key in ("start", "floor", "confirmedProfit", "modelProfit", "dayPnl"):
            marked[key] = extreme
        marked["pendingSignal"] = "FPS"+"1"*10+"_"+"f"*32
        clean = dict(marked, status="PASSED", pendingDate="", pendingSignal="", recoveryRequired="0",
                     confirmedProfit="-99999999.99", modelProfit="-99999999.99", dayPnl="-99999999.99")
        plan, reader = ns["scripts"](self.folder, marked, clean)
        arg = "2:1:2099-12-31:9999999999:2:"+"-99999999.99:"*3+"f"*256
        condition, = [s for s in (BOT/"drills/box_ps.sh").read_text().splitlines() if "$since" in s and "=~" in s]
        self.assertEqual(condition, '[[ "$since" =~ ^[0-9:T.Z+-]*[a-f0-9]*$ ]] || exit 2')
        for file, proof in ((ns["writer"],arg),(plan,"1"),(reader,"")):
            payload = file.read_text().replace("__SINCE__",proof)
            self.assertTrue(payload.isascii())
            self.assertTrue(re.fullmatch("[0-9:T.Z+-]*[a-f0-9]*", proof))
            self.assertLess(size(payload), 8100)
            raw = subprocess.check_output(["iconv","-f","UTF-8","-t","UTF-16LE"],input=payload.encode())
            self.assertEqual(len(base64.b64encode(raw)),size(payload))
            print(file.stem, "worst-case base64 chars", size(payload))

def refusal(fault, expected):
    def check(self):
        self.fixture()
        self.invoke(expected, fault)
        if fault in ("noise_after", "stderr_write"):
            self.assertEqual(self.saved.read_bytes(), self.old)
            self.assertEqual(self.record.read_bytes(), self.new)
            self.assertFalse((self.receipts/"result.txt").exists())
        else:
            self.assertFalse(self.archive.exists())
            self.assertEqual(self.record.read_bytes(), self.old + (b"changed\n" if fault == "txt" else b""))
    return check

for label, faults in {
        "guard": ("box_start", "stale", "future"),
        "nt": ("nt", "two_nt"),
        "lock": ("lock", "manual.gate"),
        "inventory": ("manual", "second", "link", "hard"),
        "paths": ("redirect",),
        "changed": ("old_hash", "log_hash", "hb_hash", "txt", "log", "txt.heartbeat"),
        "replacement": ("new_hash", "temp"),
        "proof": ("proof",),
        "evidence": ("tamper",),
        "plan": ("noise_plan",),
        "state": ("noise_before", "fake_hash", "fake_log", "stderr_before"),
        "install unconfirmed": ("stderr_write",),
        "readback": ("noise_after",),
}.items():
    for fault in faults:
        setattr(Installer, "test_refuse_" + fault.replace(".", "_"), refusal(fault,label))

if __name__ == "__main__":
    if sys.argv[1:2] == ["dispatch"]:
        sys.exit(dispatch(*sys.argv[2:]))
    unittest.main(verbosity=2)
