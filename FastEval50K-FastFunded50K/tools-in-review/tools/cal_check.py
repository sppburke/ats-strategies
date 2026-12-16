"""Local evidence predicates. Any unreadable, truncated or unrecognized input fails closed."""
from events import history, EVENTS, RECON
from cal_click import clearance,check_view,database_agrees
import ast
from functools import lru_cache
import json
import math
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path
from log_grammar import malformed, g_su, g_st, conn_problems, trading, c_dr

H = Path(__file__).resolve().parent
SIG = r"FPL\d+_[0-9a-f]{32}"
HOLD = "HOLD: commission unverified, reconcile calibration trade and cash manually (no new entries until restart)"


def require(ok, why):
    if not ok:
        raise ValueError(why)


def utc(s):
    require(re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,7})?Z',s),'complete UTC required')
    d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    require(d.utcoffset() == timedelta(0), "UTC required")
    return d.timestamp()


def snapshot(path):
    kv, logs = {}, []
    for l in Path(path).read_text().splitlines():
        if l.startswith("log: "):
            logs.append(l[5:])
        elif "=" in l:
            k,v = l.split("=",1)
            require(k not in kv, "duplicate state field")
            kv[k] = v
    require(logs and str(len(logs)) == kv["log.sent"] == kv["log.count"] and not kv["log.since"]
            and re.fullmatch("[0-9a-f]{64}", kv["log.sha256"]) and kv["log.terminated"] == "True"
            and not any(map(malformed,logs)), "incomplete log")
    r = kv["hb2.run"]
    require(re.fullmatch("[0-9a-f]{32}", r) and kv["hb1.run"] == r, "ambiguous current run")
    starts = [i for i,l in enumerate(logs) if g_su(l)]
    require(starts and g_su(logs[starts[-1]])[2] == r, "latest startup differs from heartbeat")
    for name,token in (('startup','startup '),('drill','Simulation drills enabled on '),('manualOn','MANUAL ON UTC ')):
        n = sum(l[24:].startswith(token) for l in logs)
        require(kv['id.'+name]==f'{n}/{n}', 'wrong account identity')
    return kv, logs, logs[starts[-1]:]



def record(kv, day, sig):
    want = dict(format='9', mode='evaluation', FundedVersion='10', start='50565.08', floor='-2000',
                confirmedProfit='0',modelProfit='0',dayPnl='0',lastEod=day,confirmedDate=day,
                modelDate=day,dayPnlDate=day,status='',recoveryRequired='0',pendingSignal='',pendingDate='')
    if sig!='-':
        want.update(status='RECOVERY', recoveryRequired='1', pendingDate=day,pendingSignal=sig)
    require({k[4:]:v for k,v in kv.items() if k.startswith('rec.')}==want
            and kv['records']==kv['recmeta.accountLines']=='1' and kv['recmeta.lines']=='17'
            and kv['recmeta.accountMatchesStem']=='True', 'record changed')
    for f in ('log','txt.heartbeat','lock','manual','manual.gate'):
        n = kv['files.'+f]
        require(n in (('0','1') if f.startswith('manual') else ('1',)) and kv['stem.'+f]==str(n=='1'), 'file identity')


def epoch(d):
    from datetime import timezone
    return d.replace(tzinfo=timezone(-timedelta(hours=6))).timestamp()


def validate_sr(path, previous, expected, now, drill, day, recovery=False):
    kv,logs,seg = snapshot(path)
    require(kv['hb2.run']==expected and not any(map(g_st,seg)) and not any(map(c_dr,seg))
            and not conn_problems(seg,scheduled=True), 'run or connection fault')
    if previous!='-':
        old,before,_ = snapshot(previous)
        require(logs[:len(before)]==before and utc(kv['nowUtc2'])>utc(old['nowUtc2'])
                and utc(kv['hb2.lastCompletedAuditUtc'])>utc(old['hb2.lastCompletedAuditUtc']), 'stale or changed SR')
    require(-2<=now-utc(kv['nowUtc2'])<=20 and utc(kv['nowUtc2'])-utc(kv['nowUtc'])>=7
            and epoch(datetime.fromisoformat(seg[-1][:23]))<=now+2, 'SR clock disagreement')
    sig = kv['rec.pendingSignal'] or '-'
    require(sig=='-' or re.fullmatch(SIG,sig), 'invalid signal')
    record(kv,day,sig)
    ledger = history(seg,sig,day,manual=recovery)
    require(bool(ledger['mark'])==(sig!='-'), 'reservation/record disagreement')
    bodies = [l[24:] for l in seg]
    holds = [b for b in bodies if b.startswith(('HOLD','additional safety fault','MANUAL'))]
    if not recovery:
        require(kv['files.manual']=='0' and holds==([HOLD] if ledger['booking'] else []), 'unexpected HOLD')
    require(not any(b.startswith(('no entry:', 'drill skipped','signal skipped','entry skipped')) for b in bodies),
            'unexpected skipped entry')
    last = 0
    for n in ('1','2'):
        prefix = 'hb'+n+'.'
        h = {k[len(prefix):]:v for k,v in kv.items() if k.startswith(prefix)}
        observed = utc(kv['nowUtc'+('2' if n=='2' else '')])
        a,d = utc(h['lastCompletedAuditUtc']), utc(h['dispatchUtc'])
        require(observed-60<=d<=a<=observed+2 and last<d and
                all(h[k]=='True' for k in ('completed','stateOk','validated')) and
                all(h[k] in ('True','False') for k in ('manualHold','held','recoveryRequired')), 'bad heartbeat')
        require(set(h)=={'run','dispatchUtc','lastCompletedAuditUtc','completed','held','manualHold',
                         'stateOk','validated','recoveryRequired'}, 'unexpected heartbeat schema')
        if recovery:
            require(d>=ledger['ack'] and kv['files.manual']=='1' and h['manualHold']==h['held']=='True','lost handoff')
        last = a
        for key,event in [('recoveryRequired',ledger['mark']), ('held',ledger['booking'])]:
            if recovery and key=='held':
                continue
            # A sample straddling a transition cannot establish that it has settled.
            if event is None or a<event-.001:
                require(h[key]=='False', 'premature heartbeat flag')
            elif d>=event:
                require(h[key]=='True', 'missing heartbeat flag')
        if not recovery:
            require(h['manualHold']=='False', 'unexpected handoff')
    fills = ledger['fills']
    deadlines = {}
    if sig not in ledger['returned']:
        deadlines['actual-submission'] = drill+60
    if ledger['mark'] and not fills:
        deadlines['entry-fill'] = ledger['mark']+30
    if fills:
        fill = epoch(fills[0][4])
        require(ledger['deadline'] and sig in ledger['returned'] and sig in ledger['orders']
                and ledger['orders'][sig][1]=='Filled', 'missing entry evidence')
        if not ledger['covered']:
            deadlines['coverage'] = fill+15
        if ledger['covered'] and len(fills)==1:
            require(all(ledger['orders'][leg][1] in ('Accepted','Working') for leg in ('Stop loss','Profit target')),
                    'coverage invalidated')
        if len(fills)==1:
            deadlines['exit'] = fill+640
        else:
            require(ledger['booking'] and ledger['close'] and ledger['covered'] and ledger['zero']>fills[-1][-1],
                    'incomplete close history')
            history(seg,sig,day,final=True,manual=recovery)
            deadlines['booking-OFF'] = ledger['booking']+50
    if not recovery:
        require(not ledger['refused'] and not any(n.startswith('FPX2') or st=='Cancelled' and len(fills)<2
                for n,(_,st,_) in ledger['orders'].items()), 'refused or cancelled order')
        if ledger['request']:
            require('FPX1_'+sig in ledger['returned'], 'unverified timed submission')
        require(all(now<t for t in deadlines.values()), 'missed relative deadline')
    phase = ('idle' if sig=='-' else 'pending' if not fills else 'open' if len(fills)==1 else
             'done' if kv['hb1.held']=='True' and kv['hb2.held']=='True' else 'closing')
    return phase,sig,deadlines,ledger


def active(path,previous,expected,now,drill,day):
    phase,sig,limits,_ = validate_sr(path,previous,expected,float(now),float(drill),day)
    print(phase,sig,min(limits.values(),default=0))

@lru_cache(maxsize=1)
def base():
    # Read the frozen reconciliation constants without importing the Windows UI job.
    return {n.targets[0].id: ast.literal_eval(n.value) for n in ast.parse((H/"demo_reconcile2.py").read_text()).body
            if isinstance(n, ast.Assign) and isinstance(n.targets[0],ast.Name)
            and n.targets[0].id in ("BASE_ORDER_TERMS","BASE_EXEC_TERMS","BASE_ORDER_EXTRA","BASE_EXEC_EXTRA")}


def tabs(path, signal, phase):
    lines = Path(path).read_text().splitlines()
    data = [json.loads(l[5:]) for l in lines if l.startswith("VIEW ")]
    require(len(data) == 1 and lines.count("RESULT: COMPLETE") == 1, "missing complete account view")
    v = data[0]
    a, = v["Accounts"]
    require((a["Display name"],a["Connection"],a[""]) == ("DEMO","Simulation","Connected"), "wrong account")
    num = lambda s: 0.0 if s in ("", "-") else float(str(s).replace("$","").replace(",",""))
    cash = num(a["Cash value"])
    require(math.isfinite(cash) and cash>0, "invalid cash")
    rows = v["Orders"]+v["Executions"]+v["Positions"]
    require(all(r["Account display name"] == "DEMO" and r["Instrument"] in ("MNQ MAR27","MNQ 03-27") for r in rows), "foreign activity")
    o = {r["ID"]:r for r in v["Orders"]}
    x = {r["ID"]:r for r in v["Executions"]}
    constants = base()
    bo,bx = constants["BASE_ORDER_TERMS"],constants["BASE_EXEC_TERMS"]
    require(len(o)==len(v["Orders"]) and len(x)==len(v["Executions"]) and bo.keys() <= o.keys() and bx.keys() <= x.keys(), "history changed")
    for key,(name,act,typ,q,f,st,oco,limit,stop) in bo.items():
        r = o[key]
        require((r["Name"],r["Action"],r["Type"],int(r["Quantity"]),int(r["Filled"]),r["State"],r["OCO"],num(r["Limit"]),num(r["Stop"])) ==
                (name,{0:"Buy",2:"Sell"}[act],{0:"Limit",1:"Market",4:"Stop Market"}[typ],q,f,{1:"Cancelled",2:"Filled"}[st],oco,limit,stop), "baseline order changed")
    for key,(entry,_,q,price,name,oid,side) in bx.items():
        r=x[key]
        require((r["Name"], r["Order ID"], r["Action"], int(r["Quantity"]),num(r["Price"]),num(r["Commission"])) ==
                (name,oid,"Buy" if entry else "Sell",q,price,0), "baseline execution changed")
    pos = [r for r in v["Positions"] if r["Quantity"] != "0"]
    new = [o[k] for k in o.keys()-bo.keys()]
    new_x = [x[k] for k in x.keys()-bx.keys()]
    names = {r["Name"]:r for r in new}
    require(len(names)==len(new) and all(r["Strategy"]=="FastEval50K" and int(r["Quantity"])==1 for r in new), "unidentified order")
    if not new:
        require(not new_x and not pos and cash == 50565.08, "unexplained exposure or cash")
        return "empty", cash, sorted(o), sorted(x)
    require(re.fullmatch(SIG, signal) and signal in names and phase != "idle", "order without matching reservation")
    require(names.keys() <= {signal,"Stop loss","Profit target","FPX1_"+signal} and
            all(r["Action"] == ("Buy" if k==signal else "Sell") and
                r["Type"] == {"Stop loss":"Stop Market","Profit target":"Limit"}.get(k,"Market")
                for k,r in names.items()), "unknown order or terms")
    for r in new_x:
        require(r["Order ID"] in o and r["Name"] in names and names[r["Name"]]["ID"] == r["Order ID"]
                and r["Action"] == o[r["Order ID"]]["Action"] and int(r["Quantity"])==1
                and r["E/X"] == ("Entry" if r["Name"] == signal else "Exit")
                and num(r["Price"]) == num(o[r["Order ID"]]["Avg. price"]) > 0, "unmatched execution")
    for r in new:
        if r["Type"] == "Market":
            require(not r["OCO"] and num(r["Limit"]) == num(r["Stop"]) == 0, "market terms changed")
        count = sum(e["Order ID"] == r["ID"] for e in new_x)
        require(count==int(r["Filled"]) and (r["State"]=="Filled") == (count==1), "order/execution conflict")
    if not new_x:
        require(not pos and len(new)==1 and new[0]["State"]=="Cancelled" and phase=="abort", "entry unresolved")
        return "cancelled", cash, sorted(o), sorted(x)
    buys = [r for r in new_x if r["Action"]=="Buy"]
    require(len(buys)==1 and len(new_x) in (1,2), "unexpected fills")
    entry = buys[0]
    price = num(entry["Price"])
    for leg in ("Stop loss","Profit target"):
        r = names.get(leg)
        require(r and r["OCO"]==entry["ID"] and
                (num(r["Stop"]),num(r["Limit"])) == ((price-10,0) if leg=="Stop loss" else (0,price+20)), "incomplete or incorrect bracket")
    if len(new_x)==1:
        require(len(pos)==1 and pos[0]["Side"]=="Long" and pos[0]["Quantity"]=="1" and len(new)==3 and
                all(names[k]["State"] in ("Working","Accepted") for k in ("Stop loss","Profit target")), "unprotected or disputed long")
        return "long", cash, sorted(o), sorted(x)
    require(not pos and all(r["State"] in ("Filled","Cancelled") for r in new) and
            (phase=="abort" or all(r["State"]=="Filled" for n,r in names.items() if n.startswith("FPX"))), "unsettled or refused close")
    return "flat", cash, sorted(o), sorted(x)


def timed_database(path, now, previous=None):
    lines = Path(path).read_text().splitlines()
    (observed,rows), = [json.loads(l[9:]) for l in lines if l.startswith('DATABASE ')]
    require(-2<=now-observed<=60 and (previous is None or observed>previous),'stale account database')
    return observed,rows


def view_data(path):
    lines = Path(path).read_text().splitlines()
    v, = [json.loads(l[5:]) for l in lines if l.startswith('VIEW ')]
    require(lines.count('RESULT: COMPLETE')==1,'incomplete view')
    return v


def advance(first, second):
    old,logs,_ = snapshot(first)
    new,later,_ = snapshot(second)
    require(old['hb2.run']==new['hb2.run'] and later[:len(logs)]==logs
            and new['recordHash']==old['recordHash']
            and utc(new['hb1.dispatchUtc'])>utc(old['hb2.lastCompletedAuditUtc'])
            and utc(new['nowUtc'])>utc(old['nowUtc2']), 'lost accepted state or audits')


def authority(path,route,day,build,module,run,audit,request='-'):
    kv,logs,seg = snapshot(path)
    require(kv['hb2.run']==run and kv['hb2.lastCompletedAuditUtc']==audit and
            kv['rec.lastEod']==day and re.fullmatch(r'v[0-9]+',build) and
            re.fullmatch(r'[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}',module), 'unaccepted checkpoint')
    return dict(route=route, day=day, build=build, module=module, run=run, audit=audit,
                request=request, record=kv['recordHash'], digest=kv['log.sha256'], logs=logs)


def flat_off(out,now,tag,day,build,module,run,audit,sha,request):
    from install_next.pins import digest,seed,single
    d = Path(out)
    label,route = {'flat_a8':('A7','r1'),'flat_a12':('A11','r2')}[tag]
    accepted = d.parent/(label+'.sr')
    i = d.parent.parent
    require(digest(accepted)==sha and seed(i,build)==module and
            single(i/'qualified')==f'FastEval50K {build} {module}', 'unbound installation or accepted SR')
    verdict = accepted.with_suffix('.se').read_text().splitlines()
    stage = 'handoff_ack' if route=='r1' else 'clean_restart'
    require(verdict[-1]==f'VERDICT {stage}: PASS | run {run}' and
            [l.split(': ')[-1] for l in verdict if l.startswith('accepted audit ')]==[audit],
            'no accepted flat qualification')
    auth = authority(accepted,route,day,build,module,run,audit,request)
    from flat_proof import link
    advance(accepted,d/'sr')
    auth['files'] = link(accepted,d/'sr','advance')
    auth['mode'] = single(d.parent/'off_mode')
    require(auth['mode'] in ('owner','interlocked'), 'no supervised OFF mode')
    prepare('disable',d/'disable.py',float(now)+50,d/'sr',d/'view','-','idle',now,auth)


def prepare(action, dest, expires, sr, view, signal, phase, now, auth=None):
    kv,logs,seg = snapshot(sr)
    on = action=='enable'
    day = kv['rec.lastEod']
    now = float(now)
    require(action in ('enable','disable') and -2<=now-utc(kv['nowUtc2'])<=25 and float(expires)>now, 'stale evidence')
    record(kv,day,signal)
    status,*_ = tabs(view,signal,phase)
    manual = kv['files.manual']=='1'
    pre = logs[:len(logs)-len(seg)]
    start = max((i+1 for i,l in enumerate(pre) if g_st(l)),default=0)
    if phase=='idle':
        require(not any(map(c_dr,pre[start:]+seg)), 'scheduled row on flat route')
    if on:
        require(status=='empty' and not manual and g_st(seg[-1]), 'unsafe enable')
    else:
        require(not any(map(g_st,seg)) and status in ('empty','flat','cancelled'), 'unsafe switch')
        if status=='empty':
            require(not any(map(trading,seg)), 'unresolved reservation')
        if phase=='abort' or manual:
            require(manual and all(kv[h+'.manualHold']==kv[h+'.held']=='True' for h in ('hb1','hb2')),
                    'no acknowledged authority')
        elif phase=='done':
            require(status=='flat' and HOLD in [l[24:] for l in seg], 'no completed trade')
        else:
            require(phase=='idle' and status=='empty', 'flat route only')
        require(auth and auth['route'] in {'idle':('r1','r2'),'done':('r3',),'abort':('emergency',)}[phase],
                'no accepted route authority')
        require(logs==auth['logs'] and kv['recordHash']==auth['record'] and kv['log.sha256']==auth['digest']
                and not conn_problems(seg,scheduled=phase!='idle'), 'accepted evidence changed')
        if phase=='idle':
            require(not any(map(trading,seg)), 'activity on flat route')
    v = view_data(view)
    constants = base()
    evidence = dict(seg=seg, auth=auth, view=v, samples=[
                    (kv['nowUtc'+suffix],{k[4:]:v for k,v in kv.items() if k.startswith('hb'+n+'.')})
                    for n,suffix in [('1',''),('2','2')]], base=constants, day=day, sig=signal, earliest=now-2, manual=manual,
                    digest=kv['log.sha256'],record=kv['recordHash'],run=kv['hb2.run'],gate=kv['files.manual.gate']=='1',
                    flags={k[4:]:v for k,v in kv.items() if k.startswith('hb2.')})
    observed,rows = timed_database(view,now)
    ledger = clearance(evidence,v,rows,on)
    limit = min(float(expires),utc(kv['nowUtc2'])+55)
    if ledger['booking']:
        limit = min(limit,ledger['booking']+50)
    text = (H/('fp_3_enable.py' if on else 'fp_4_disable.py')).read_text()
    reader = RECON[RECON.index('import ntui, win32gui'):RECON.index('# ---- end of the hardened view')]
    bundle = reader+'\n'+EVENTS+'\n'+(H/'cal_click.py').read_text()+'\n'
    require(text.count('    # SWITCH_FENCE')==1 and text.count('    grid, before = audit')==1
            and text.count('EXPIRES = 0')==1, 'switch template mismatch')
    text = text.replace('EXPIRES = 0','EXPIRES = '+repr(limit))
    flat = not on and phase=='idle'
    if flat:
        bundle += (H/'flat_state.py').read_text()+'\n'
        require(text.count('FLAT_MODE = None')==1,'missing flat switch template')
        text = text.replace('FLAT_MODE = None','FLAT_MODE = '+repr(auth['mode']))
    text = text.replace('def switch(',bundle+'\nEVIDENCE = '+repr(evidence)+'\n\ndef switch(')
    text = text.replace('    grid, before = audit','''    global CURRENT
    demand(EVIDENCE['earliest']<=time.time()<EXPIRES, 'expired job')
    CURRENT = fresh_account(ACCOUNT)
    grid, before = audit''')
    if not flat:
        text = text.replace('    # SWITCH_FENCE','    check_cal_click(ACCOUNT, desired, EXPIRES, EVIDENCE, CURRENT)')
    compile(text,str(dest),'exec')
    with Path(dest).open('x') as f:
        f.write(text)


if __name__ == "__main__":
    cmd,*args = sys.argv[1:]
    if cmd=="advance":
        advance(*args)
    elif cmd=="flat_off":
        flat_off(*args)
    elif cmd=="active":
        active(*args)
    elif cmd=="tabs":
        kind,cash,*_ = tabs(*args)
        print(kind,"%.2f"%cash)
    elif cmd=="prepare":
        prepare(*args)
    elif cmd=="identity":
        kv,logs,seg = snapshot(*args)
        marked = kv["rec.recoveryRequired"]=="1" or any(" recovery marker installed for " in l for l in seg)
        sig = kv["rec.pendingSignal"]
        print(kv["hb2.run"],marked,sig if re.fullmatch(SIG,sig) else "-",kv["files.manual"])
    else:
        raise SystemExit(2)
