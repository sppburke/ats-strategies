"""A single switch predicate shared by local preparation and the standalone Windows job."""
import re
from datetime import datetime, timedelta
if 'history' not in globals():  # Windows jobs bundle the pure checker before this block.
    from events import history


def demand(test, why):
    if not test:
        raise ValueError(why)


def number(v):
    return 0 if v in ('', '-') else float(str(v).replace('$','').replace(',',''))


def order_terms(r):
    return (r['Name'], {'Buy':0,'Sell':2}[r['Action']], {'Market':1,'Limit':0,'Stop Market':4}[r['Type']],
            int(r['Quantity']), int(r['Filled']), {'Cancelled':1,'Filled':2,'Working':'Working','Accepted':'Accepted'}[r['State']],
            r['OCO'], number(r['Limit']), number(r['Stop']))


def execution_terms(r):
    return (int(r['E/X']=='Entry'),int(r['E/X']=='Exit'),int(r['Quantity']),number(r['Price']),
            r['Name'],r['Order ID'],{'Buy':0,'Sell':1}[r['Action']])


def check_view(v, ledger, base, *, terminal):
    """Require complete agreement on active and historical orders, including child identities."""
    bo,bx = base['BASE_ORDER_TERMS'],base['BASE_EXEC_TERMS']
    a, = v['Accounts']
    demand((a['Display name'],a['Connection'],a[''])==('DEMO','Simulation','Connected'), 'wrong account')
    cash = number(a['Cash value'])
    for r in v['Positions']+v['Orders']+v['Executions']:
        demand(r['Instrument'] in ('MNQ 03-27','MNQ MAR27') and r['Account display name']=='DEMO', 'foreign exposure')
    for r in v['Positions']:
        demand((r['Quantity']=='0' and r['Side'] in ('','-','Flat')) or (r['Quantity'],r['Side'])==('1','Long'), 'position conflict')
    pos = sum(int(r['Quantity']) for r in v['Positions'])
    orders = {r['ID']:r for r in v['Orders']}
    fills = {r['ID']:r for r in v['Executions']}
    demand(len(orders)==len(v['Orders']) and len(fills)==len(v['Executions']), 'duplicate identities')
    demand(all(order_terms(orders[k])==terms for k,terms in bo.items()) and
           all(execution_terms(fills[k])==terms and number(fills[k]['Commission'])==0 for k,terms in bx.items()), 'baseline activity changed')
    for k,(t,avg) in base['BASE_ORDER_EXTRA'].items():
        when = datetime(1,1,1)+timedelta(microseconds=t//10,hours=-6)
        demand(abs(number(orders[k]['Avg. price'])-avg)<1e-6 and
               datetime.strptime(orders[k]['Time'],'%m/%d/%Y %I:%M:%S %p')==when.replace(microsecond=0),
               'historical order average or time changed')
    for k,(t,_,_) in base['BASE_EXEC_EXTRA'].items():
        when = datetime(1,1,1)+timedelta(microseconds=t//10,hours=-6)
        demand(datetime.strptime(fills[k]['Time'],'%m/%d/%Y %I:%M:%S %p')==when.replace(microsecond=0),
               'historical execution time changed')
    od, ex = ledger['orders'], ledger['fills']
    demand(set(orders)-bo.keys()=={o[0][0] for o in od.values()} and len(orders)==len(bo)+len(od)
           and set(fills)-bx.keys()=={e[0] for e in ex} and len(fills)==len(bx)+len(ex), 'strategy / account IDs differ')
    demand(pos==len(ex)%2 and (not terminal or pos==0), 'outstanding position')
    if not ex:
        demand(cash==50565.08, 'idle balance changed')
    elif pos:
        demand(50565.08-1.885<=cash<=50565.085 and (not ledger['cash'] or cash in ledger['cash']), 'entry cash dispute')
    else:
        demand(-.005<=50565.08+2*(ex[1][3]-ex[0][3])-cash<=1.885 and
               (not ledger['finals'] or cash in ledger['finals']), 'closing cash dispute')
    for name,((oid,side,stop,limit,oco),state,at) in od.items():
        r = orders[oid]
        typ = {'Stop loss':'Stop Market','Profit target':'Limit'}.get(name,'Market')
        expected = [(p,t) for eid,key,n,p,t,fee,i in ex if key==oid]
        demand((r['Name'],r['Strategy'],r['Action'],r['Type'],int(r['Quantity']),int(r['Filled']),r['OCO'],
                number(r['Stop']),number(r['Limit']),r['State'],number(r['Avg. price'])) ==
               (name,'FastEval50K',side,typ,1,len(expected),oco,stop,limit,state,expected[0][0] if expected else 0),
               'account order contradiction')
        if terminal:
            demand(state in ('Cancelled','Filled'), 'nonterminal order')
    for eid,oid,name,price,at,fee,i in ex:
        r = fills[eid]
        demand(execution_terms(r)==(int(i==ex[0][6]),int(i!=ex[0][6]),1,price,name,oid,int(i!=ex[0][6]))
               and abs(number(r['Commission'])-fee)<.005 and oid in orders and orders[oid]['State']=='Filled'
               and datetime.strptime(r['Time'],'%m/%d/%Y %I:%M:%S %p')==at.replace(microsecond=0), 'execution contradiction')
    return cash


def clearance(evidence, v, rows, enable):
    seg, sig = evidence['seg'], evidence['sig']
    base, day = evidence['base'], evidence['day']
    demand(v==evidence['view'], 'account changed at dispatch')
    ledger = history(seg,sig,day,final=True,manual=evidence['manual'])
    if not enable:
        auth = evidence['auth']
        route = auth['route']
        handoff = route in ('r1','emergency')
        demand(route in ('r1','r2','r3','emergency') and handoff==evidence['manual']
               and (route not in ('r1','r2') or sig=='-') and (route!='r3' or ledger['booking']),
               'wrong shutdown route')
        demand((auth['day'],auth['run'],auth['digest'],auth['record'])==
               (day,evidence['run'],evidence['digest'],evidence['record']), 'changed accepted identity')
        if route in ('r1','r2'):
            demand(evidence['gate'] and auth['files'].keys()==
                   {'log','lock','txt','txt.heartbeat','manual.gate'}|({'manual'} if handoff else set()),
                   'missing persistent request gate or changed switch')
        logs = auth['logs']
        pre = logs[:-len(seg)]
        pre = pre[max((i+1 for i,l in enumerate(pre) if l[24:].startswith('watchdog stopped,')),default=0):]
        label = "FastEval50K "+auth['build']+", module "+auth['module']+", Calculate=OnBarClose"
        demand(logs[-len(seg):]==seg and pre and pre[-1][24:]==label and
               [l[24:] for l in pre if 'module ' in l]==[label] and
               [l[24:] for l in pre if 'Simulation drills' in l]==
               ([] if route in ('r1','r2') else ['Simulation drills enabled on DEMO at 18:30 Chicago, DrillOnly=True'])
               and not any(re.search(r'HOLD|safety fault|MANUAL',l) for l in pre)
               and ', run='+auth['run']+', stateOk=True, orders and prices connected=True, flat=True, recovery required=False ' in seg[0],
               'run, schedule or build changed')
        def seconds(value):
            demand(re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,7})?Z',value), 'incomplete audit')
            return datetime.fromisoformat(value.replace('Z','+00:00')).timestamp()
        expected = dict(run=auth['run'],stateOk='True',validated='True',completed='True',
                        recoveryRequired=str(sig!='-'),manualHold=str(handoff),held=str(handoff or bool(ledger['booking'])))
        last = 0
        demand(len(evidence['samples'])==2 and
               seconds(evidence['samples'][1][0])-seconds(evidence['samples'][0][0])>=7,
               'missing independent heartbeat samples')
        for observed,hb in evidence['samples']:
            dispatch,audit = seconds(hb['dispatchUtc']),seconds(hb['lastCompletedAuditUtc'])
            demand({k:v for k,v in hb.items() if k not in ('dispatchUtc','lastCompletedAuditUtc')}==expected
                   and seconds(observed)-60<=dispatch<=audit<=seconds(observed)+2 and last<dispatch
                   and dispatch>=max(ledger['session'],ledger['ack'] or 0,ledger['booking'] or 0),
                   'incomplete, stale or regressed audit')
            last = audit
        demand(last>=seconds(auth['audit']) and
               (not handoff or seconds(auth['request'])<=ledger['ack']), 'lost audit or handoff authority')
    if sig=='-':
        demand(not any(ledger[k] for k in ('mark','sub','returned','orders','fills','request','booking','signed')), 'unexpected activity')
    else:
        demand(not enable and ledger['mark'] and not ledger['refused'] and 'FPX2_'+sig not in ledger['orders'], 'unresolved strategy')
        if ledger['fills']:
            demand(ledger['zero']>ledger['fills'][-1][-1] and ledger['covered'], 'no signed flat after exit or missing coverage')
    check_view(v,ledger,base,terminal=True)
    database_agrees(evidence,v,ledger,rows)
    return ledger


def fresh_account(account):
    import json
    # The hardened reader scans every material column twice and restores the Strategies tab.
    view = account_view()
    data = {k:[{c:r[c] for c in MATERIAL[k]} for r in view[k]['rows']] for k in MATERIAL}
    return json.loads(json.dumps(data).replace(account,'DEMO'))


def inventory(root,account):
    import sqlite3
    con = sqlite3.connect((root/'db'/'NinjaTrader.sqlite').resolve().as_uri()+'?mode=ro',uri=True,timeout=1)
    try:
        con.execute('BEGIN')
        a, = [r for r in con.execute('SELECT Id,Name,DisplayName FROM Accounts') if re.fullmatch(r'DEMO\d+',r[1] or '')]
        demand(a[1:]==(account,account), 'wrong database account')
        od = con.execute('SELECT OrderId,Name,OrderAction,OrderType,Quantity,Filled,OrderState,Oco,LimitPrice,StopPrice,Instrument,Time,AvgFillPrice FROM Orders WHERE Account=?',(a[0],)).fetchall()
        ex = con.execute('SELECT ExecutionId,IsEntry,IsExit,Quantity,Price,Name,OrderId,MarketPosition,Instrument,Time,Commission,Fee FROM Executions WHERE Account=?',(a[0],)).fetchall()
    finally:
        con.close()
    return od,ex


def database_agrees(evidence,current,ledger,rows):
    od,ex = rows
    key = lambda k: {r['ID']:r for r in current[k]}
    o,x = key('Orders'),key('Executions')
    demand(sorted(str(r[0]) for r in od)==sorted(o) and sorted(str(r[0]) for r in ex)==sorted(x), 'database inventory changed')
    def at(ticks,row):
        ct = datetime(1,1,1)+timedelta(microseconds=ticks//10,hours=-6)
        demand(datetime.strptime(row['Time'],'%m/%d/%Y %I:%M:%S %p')==ct.replace(microsecond=0), 'different times')
        return ct
    for k,name,act,typ,q,f,st,oco,limit,stop,inst,t,avg in od:
        r = o[str(k)]
        demand(order_terms(r)==(name or '',act,typ,q,f,st,oco or '',limit,stop) and
               inst==699839150768377 and abs(number(r['Avg. price'])-avg)<1e-6 and
               sum(e[3] for e in ex if str(e[6])==str(k))==f, 'database order conflict')
        when = at(t,r)
        if str(k) in evidence['base']['BASE_ORDER_EXTRA']:
            bt,ba = evidence['base']['BASE_ORDER_EXTRA'][str(k)]
            demand(bt==t and abs(ba-avg)<1e-6, 'historical order changed')
        else:
            demand(abs(when-ledger['orders'][name][2])<=timedelta(milliseconds=1), 'terminal time changed')
    for k,entry,exit_,q,p,name,oid,side,inst,t,fee,extra in ex:
        r = x[str(k)]
        demand(execution_terms(r)==(entry,exit_,q,p,name or '',str(oid),side) and inst==699839150768377
               and extra==0 and abs(number(r['Commission'])-fee)<.005, 'database execution conflict')
        when = at(t,r)
        if str(k) in evidence['base']['BASE_EXEC_EXTRA']:
            demand((t,fee,extra)==evidence['base']['BASE_EXEC_EXTRA'][str(k)], 'historical execution changed')
        else:
            obs, = [e for e in ledger['fills'] if e[0]==str(k)]
            demand(abs(when-obs[4])<=timedelta(milliseconds=1) and fee==obs[5], 'execution time or commission changed')
    demand(sum(e[3] if e[7]==0 else -e[3] for e in ex)==len(ledger['fills'])%2, 'database exposure disagreement')


def check_cal_click(account, enable, expires, evidence, current):
    import hashlib
    import time
    from pathlib import Path

    demand(re.fullmatch(r'DEMO\d+',account) and evidence['earliest']<=time.time()<expires, 'expired dispatch')
    root = Path.home()/'Documents'/'NinjaTrader 8'
    state = root/'FastEval50K'
    path = state/(account+'.log')
    raw = path.read_bytes()
    demand(hashlib.sha256(raw).hexdigest()==evidence['digest'], 'changed log')
    logs = raw.decode('utf-8-sig').replace(account,'DEMO').splitlines()
    if not enable:
        demand(logs==evidence['auth']['logs'], 'full log identity changed')
    demand(logs[-len(evidence['seg']):]==evidence['seg'], 'log disagrees with accepted state')
    clearance(evidence,current,inventory(root,account),enable)
    hb = (state/(account+'.txt.heartbeat')).read_text(encoding='utf-8-sig').splitlines()
    demand([l for l in hb if l.startswith('run=')]==['run='+evidence['run']], 'run changed')
    for k in ('held','manualHold','completed','stateOk','validated','recoveryRequired'):
        demand([l for l in hb if l.startswith(k+'=')]==[k+'='+evidence['flags'][k]], 'heartbeat changed')
    if not enable:
        wanted = {account+s for s in ('.log','.txt','.lock','.txt.heartbeat')}
        if evidence['manual']: wanted.add(account+'.manual')
        if evidence['gate']: wanted.add(account+'.manual.gate')
        demand({p.name for p in state.iterdir() if p.name.lower().startswith('demo')}==wanted
               and all((state/name).is_file() for name in wanted), 'changed state inventory')
        parsed = dict(line.split('=',1) for line in hb)
        flags = evidence['flags']
        demand(len(parsed)==len(hb) and set(parsed)==set(flags), 'heartbeat inventory changed')
        def read_utc(value):
            demand(re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,7})?Z',value), 'bad audit UTC')
            return datetime.fromisoformat(value.replace('Z','+00:00')).timestamp()
        d,a = read_utc(parsed['dispatchUtc']),read_utc(parsed['lastCompletedAuditUtc'])
        prior = read_utc(flags['lastCompletedAuditUtc'])
        demand(time.time()-60<=d<=a<=time.time()+2 and (parsed==flags or d>prior), 'dispatch audit regressed')
        demand((state/(account+'.txt.heartbeat')).read_text(encoding='utf-8-sig').splitlines()==hb,
               'heartbeat changed during dispatch')
        if evidence['auth']['route'] in ('r1','r2'):
            files = flat_files(state,account)
            accepted = evidence['auth']['files']
            demand(files.keys()==accepted.keys() and
                   all(files[k]==accepted[k] for k in files if k!='txt.heartbeat'), 'flat authority changed')
            heart = files['txt.heartbeat']
            demand((parsed!=flags or heart==accepted['txt.heartbeat']) and
                   hashlib.sha256((state/(account+'.txt.heartbeat')).read_bytes()).hexdigest()==heart[-1] and
                   (state/(account+'.txt.heartbeat')).read_text(encoding='utf-8-sig').splitlines()==hb,
                   'unbound dispatch heartbeat')
            receipt = (parsed['dispatchUtc'],parsed['lastCompletedAuditUtc'],heart[-1])
        else:
            print("OFF audit "+parsed['lastCompletedAuditUtc'],flush=True)
    demand(hashlib.sha256((state/(account+'.txt')).read_bytes()).hexdigest()==evidence['record']
           and (state/(account+'.manual')).exists()==evidence['manual'] and (not enable or not evidence['manual'])
           and path.read_bytes()==raw and evidence['earliest']<=time.time()<expires, 'state changed before toggle')
    if not enable and evidence['auth']['route'] in ('r1','r2'):
        return receipt
