"""Local, private files for PRE, stopped POST and installed-record verification."""
import hashlib, json, math, re, sys
from pathlib import Path
from datetime import datetime, date, timedelta
sys.path.insert(0,str(Path(__file__).parent))
from evidence import fault_times
from drill_eval import load_env, settings, at

def require(value):
    if not value: raise ValueError("inconsistent evidence")

MONEY = ("cash", "start", "floor", "confirmedProfit", "modelProfit", "dayPnl")
ROW = ("START_BALANCE", "DRILL", "DRILL_SIDE", "HOLD_MIN", "VERIFIED_RT", "CASH_ONLY")
INSTALL = Path(__file__).resolve().parents[1] / "install_fe"
GUID = r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}"

def approved_v45(env):
    """Bind the Friday reviewed source and the first Analyzer's loaded module."""
    def receipt(filename):
        path = INSTALL/filename
        require(path.is_file() and not path.is_symlink())
        return path.read_text().splitlines()

    def fields(filename):
        pairs = [line.split("=", 1) for line in receipt(filename)
                 if line and not line.startswith("#")]
        values = dict(pairs)
        require(len(values) == len(pairs))
        return values

    require(env["BUILD"] == "v45" and re.fullmatch(GUID, env["MVID"]))
    target = fields("target.env")
    pin = fields("pins.env")["V45"]
    source = INSTALL/"FastEval50K_v45_1218.cs"
    require(re.fullmatch("[0-9a-f]{64}", pin) and target["NEW"] == pin
            and target["BUILD"] == "v45" and target["TAG"] == "1218"
            and target["CHECK"] == "'FastEval50K v45, module '"
            and source.is_file() and not source.is_symlink() and hashlib.sha256(source.read_bytes()).hexdigest() == pin)
    banner = f"FastEval50K v45, module {env['MVID']}, Calculate=OnBarClose"
    seed, = receipt("10_seed_attempt.txt")
    require(receipt("10_loaded_mvid.txt") == [env["MVID"]]
            and re.fullmatch(r"fasteval_eval_base_1218_20261218\d+", seed))
    for attempt in ("seed", "eval_base", "eval_extreme"):
        require(receipt("10_"+attempt+"_output_verified.txt") == [banner])
    return banner

def validate_identity(env):
    require(re.fullmatch(GUID, env["MVID"]))
    if env["EVENING"] == "2026-12-21":
        require(env["DAY"] == "2026-12-22" and env["PREV_ROUTE"] ==
                {"D1":"ordinary", "D2":"post_drill"}[env["DRILL_KIND"]])
        approved_v45(env)
    else:
        require(env["BUILD"] in ("v43","v44"))

def same_snapshot(actual, expected):
    # Only monetary representation may change across the record writer.
    for key in MONEY:
        require(abs(float(actual[key])-float(expected[key])) < 1e-6)
    require({k:v for k,v in actual.items() if k not in MONEY} ==
            {k:v for k,v in expected.items() if k not in MONEY})

def predecessor(root, env, snap):
    arch = history(root)
    if env["EVENING"] == "2026-12-21":
        if env["DRILL_KIND"] == "D2":
            require(snap["lastEod"] == env["DAY"])
            same_snapshot(arch, read(root.parent/"run_D1_20261221"/"history.json"))
        else:
            require(env["PREV_ROUTE"] == "ordinary" and snap["lastEod"] == env["EVENING"])
    elif not arch and len(snap["exec_ids"]) == 5 and len(snap["order_ids"]) == 9:
        return
    for key in ("lastEod", "exec_ids", "order_ids", "exec_terms", "order_terms", "manual_ids"):
        require(key in arch)
    same_snapshot(snap, arch)

def rolled(s, day):
    before = date.fromisoformat(s["lastEod"])
    today = date.fromisoformat(day)
    require(before <= today)
    new = dict(s)
    if before < today:
        confirmed = round(float(s["cash"])-float(s["start"]),2)
        new.update(floor=max(float(s["floor"]),min(float(s["confirmedProfit"])-2000.,100.)),
                   confirmedProfit=confirmed,modelProfit=confirmed,dayPnl=0.,lastEod=day)
    return new

def save(path, data):
    with path.open("x") as f:
        json.dump(data,f,sort_keys=True)
    path.chmod(0o400)

def read(p):
    return json.loads(p.read_text())

def history(root):
    p=root/"history.before.json"
    return read(p) if p.exists() else {}

def handoff(root):
    p=root/"handoff.json"
    if not p.exists(): return {}
    h=read(p)
    st=read(root/"state.json")
    require(h["run"]==st["run"] and h["exclusive"] is True and h["verified"] is True and h["route"] in ("owner","emergency"))
    dt=datetime.fromisoformat(h["authorized_ct"])
    require(dt.date().isoformat()==st["evening"] and dt>=datetime.fromisoformat(st["down"]))
    return h

def manual(root):
    ids=history(root).get("manual_ids",{})
    h=handoff(root)
    if "order_id" in h:
        require(h["order_id"] not in ids)
        ids[h["order_id"]]=h["execution_id"]
    return validate_manual_ids(ids)

def validate_manual_ids(ids):
    for oid,eid in ids.items():
        require(re.fullmatch(r"\d{6,}",oid) and re.fullmatch(oid+r"_\d+",eid))
    return ids

def render(root, src, dest, mode, day, ec, run, drill, kind, side, vrt, co):
    text=src.read_text()
    ev={}
    if mode=="POST":
        st=read(root/"state.json")
        env=load_env(root/"drill.env")
        require(st["run"]==run and st["kind"]==kind and st["evening"]==env["EVENING"])
        begin,down,end=fault_times(root,env,st)
        ev=dict(begin=begin.isoformat(),down=down.isoformat(),end=end.isoformat(),legs=st["legs"],
                entry=st["entry"]["id"],handoff=handoff(root),latest=env["ENTRY_LATEST"],
                cash_series=st["cash_series"],entry_seen=st["entry"]["seen"],exit_seen=st.get("exit_seen"))
    if mode=="TABS":
        text=text.replace('MANUAL_IDS = {}','MANUAL_IDS = '+repr(manual(root)))
    else:
        vals=dict(MODE=mode,DAY=day,ENTRY_CASH=ec,RUN=run,DRILL=drill,DRILL_KIND=kind,DRILL_SIDE=side,VERIFIED_RT=vrt,CASH_ONLY=co)
        for k,v in vals.items():
            token=f'{k} = "__{k}__"'
            require(token in text)
            text=text.replace(token,k+' = '+repr(v),1)
        pre=(root/"pre_baseline.json").read_text() if mode=="POST" else "{}"
        text=text.replace("PRE_BASELINE = r'''__PRE_BASELINE__'''","PRE_BASELINE = "+repr(pre))
        text=text.replace('EVIDENCE = {}','EVIDENCE = '+repr(ev))
        text=text.replace('MANUAL_IDS = {}','MANUAL_IDS = '+repr(manual(root)))
        text=text.replace('# INCLUDE OBSERVATIONS',(src.parent/"observations.py").read_text())
    dest.write_text(text)

def validate_fees(env):
    vrt,co=float(env["VERIFIED_RT"]),float(env["CASH_ONLY"])
    require(math.isfinite(vrt) and vrt>0 and (co==-1 or 0<=co<=vrt))
    # Both row readbacks and POST use a fixed CostPerMicro of 2.00.
    require(re.fullmatch(r"2(?:\.0+)?",env["COST"]))

def validate(env,s):
    validate_identity(env)
    require(env["AUTO_HANDOFF_OPEN"] in ("yes","no"))
    require(env["PREV_ROUTE"] in ("ordinary","post_drill","r1","r2"))
    for k in ("HOLD_MIN","BASE_EXEC","CUT_DURATION_SEC","FAULT_AFTER_SEC","FAULT_MAX_SEC","RESTART_DOWN_SEC"):
        require(re.fullmatch(r"0|[1-9]\d{0,3}",env[k]))
    require(int(env["HOLD_MIN"])>0 and int(env["BASE_EXEC"])==len(s["exec_ids"]))
    wait=int(env["CUT_DURATION_SEC" if env["DRILL_KIND"]=="D1" else "RESTART_DOWN_SEC"])
    require(int(env["CUT_DURATION_SEC"])>0 and wait<int(env["FAULT_MAX_SEC"])
            and int(env["FAULT_AFTER_SEC"])<60*int(env["HOLD_MIN"]))
    expected=rolled(s,env["DAY"])
    for k,f in (("PRE_CASH","cash"),("START_BALANCE","start"),("PRE_FLOOR","floor"),("PRE_MODEL_PROFIT","modelProfit"),
                ("PRE_CONFIRMED_PROFIT","confirmedProfit"),("PRE_DAY_PNL","dayPnl")):
        require(math.isfinite(float(env[k])) and abs(float(env[k])-float(expected[f]))<1e-6)
    validate_fees(env)
    require(all(re.fullmatch(r"\d\d:\d\d:\d\d",env[k]) for k in ("START_BY","WINDOW_OPEN","ENTRY_LATEST","EXIT_LATEST","END_BY")))
    require(re.fullmatch(r"\d\d:\d\d",env["DRILL"]) and re.fullmatch(r"\d\d:\d\d",env["PACE_UNTIL"]))
    times=[at(env,env[k]) for k in ("START_BY","PACE_UNTIL","WINDOW_OPEN","DRILL","ENTRY_LATEST","EXIT_LATEST","END_BY")]
    require(all(a<b for a,b in zip(times,times[1:])) and times[4]+timedelta(minutes=int(env["HOLD_MIN"]))<=times[5])

def extract(path,tag):
    line,=[l[len(tag):] for l in path.read_text().splitlines() if l.startswith(tag)]
    return json.loads(line)

def verify_record(root,path):
    expected=read(root/"replacement.json")
    fields=[l.split("=",1) for l in path.read_text().splitlines() if l.startswith(("rec.","recmeta.","records="))]
    d=dict(fields)
    require(len(fields)==len(d) and d["records"]=="1" and d["recmeta.lines"]=="17" and d["recmeta.accountLines"]=="1" and d["recmeta.accountMatchesStem"]=="True")
    actual={k[4:]:v for k,v in fields if k.startswith("rec.")}
    require(len(expected)==16 and actual.keys()==expected.keys())
    for k,v in expected.items():
        require(float(actual[k])==float(v) if k in ("start","floor","confirmedProfit","modelProfit","dayPnl") else actual[k]==v)

def gate(root):
    st=read(root/"state.json")
    cfg=settings(root/"drill.env")
    if cfg["EVENING"] == "2026-12-21":
        validate_identity(cfg)
    kind=cfg["DRILL_KIND"]
    require(st["kind"]==kind and st["evening"]==cfg["EVENING"] and st["entry"]["id"] and st["legs"]
            and st["fault_valid"] and st["qualified_outcome"]==kind and st["check_ok"]
            and not (root/"unresolved").exists() and not (root/"emergency").exists())
    begin,down,end=fault_times(root,cfg,st)
    require(begin.time().isoformat()==st["fault_started"] and end.time().isoformat()==st["fault_ended"])
    if kind=="D2": require(st["shutdown_verified"])
    if st.get("exit"): require(datetime.strptime(st["exit"]["time"],"%m/%d/%Y %I:%M:%S %p")>=down)
    h=st.get("hold")
    authority=handoff(root)
    require(authority.get("route")!="emergency")
    outcome=st["end"].split(":")[0]
    if "OPEN" in outcome:
        # A protected wait never authorizes an additional closing order.
        require(authority and authority["route"] == "owner" and
                not {"order_id","execution_id"}.intersection(authority) and
                datetime.fromisoformat(authority["authorized_ct"])>=end)
        if cfg["AUTO_HANDOFF_OPEN"]=="yes":
            require(h and h["code"]==kind+"_OPEN_HANDOFF" and h["state"]=="completed" and
                    ((kind=="D1" and st["ack"] is True and outcome=="D1_OPEN_HELD")
                     or (kind=="D2" and outcome=="D2_OPEN_PROTECTED")))
        else:
            require(cfg["AUTO_HANDOFF_OPEN"]=="no" and not h and
                    outcome==("D1_OPEN_UNHELD" if kind=="D1" else "D2_OPEN_PROTECTED"))
    else: require(not h and st.get("exit") and outcome==("D1_FLAT" if kind=="D1" else "D2_FLAT_BRACKET"))
    return st

def main(root,op,args):
    if op=="render":
        return render(root,Path(args[0]),Path(args[1]),*args[2:])
    if op=="verify": return verify_record(root,Path(args[0]))
    if op=="post":
        for name,tag in (("replacement","REPLACEMENT_JSON: "),("history","HISTORY_JSON: ")):
            data=extract(Path(args[0]),tag)
            file=root/(name+".json")
            if file.exists(): require(read(file)==data)
            else: save(file,data)
        return
    if op=="gate": return gate(root)
    first=root/"pre_first.json"
    env=load_env(root/"drill.env")
    if op in ("first", "second") and env["EVENING"] == "2026-12-21":
        validate_identity(env)
    if env["DRILL_KIND"]=="D2":
        prior=root.parent/("run_D1_"+env["EVENING"].replace("-",""))
        require(not (prior/"bracket"/"defer_d2").exists())
        if env["EVENING"] == "2026-12-21":
            from monday import admission
            admission(root, env)
    if op=="validate" or (op=="setup" and env["EVENING"] == "2026-12-21"):
        initial=read(first)
        if env["EVENING"] == "2026-12-21":
            predecessor(root,env,initial)
        validate(env,initial)
        if op=="validate": return
    if op=="setup":
        validate_fees(env)
        return require(args==[env[k] for k in ROW])
    snap=extract(Path(args[0]),"BASELINE_JSON: ")
    if op=="first":
        predecessor(root,env,snap)
        expected=rolled(snap,env["DAY"])
        save(first,snap)
        print("Startup baseline",*(f"{k}={expected[k]}" for k in ("cash","start","floor","confirmedProfit","modelProfit","dayPnl")), "executions="+str(len(snap["exec_ids"])))
    else:
        expected=rolled(read(first),env["DAY"])
        same_snapshot(snap,expected)
        save(root/"pre_baseline.json",snap)

if __name__=="__main__":
    try: main(Path(sys.argv[1]),sys.argv[2],sys.argv[3:])
    except Exception: sys.exit("Evidence missing or inconsistent")
