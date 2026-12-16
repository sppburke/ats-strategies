"""One foreground scheduler. Desktop, state reads, guard and HOLD never share a worker."""
import argparse
import fcntl
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from cal_check import (H, base, check_view, epoch, g_st, g_su, prepare, require, snapshot,
                       tabs, utc, validate_sr, view_data, authority, timed_database, database_agrees)
from install_next.pins import AUDIT, BUILDS, GUID, PIN, digest, seed, single, target

CT = ZoneInfo('America/Chicago')
BOX = Path('/mnt/data/orderflox-research/box')
JOB = Path('/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/a7/job.sh')
MASK = BOX.parent/'playback/mask.py'
PLAN = """DEMO {day} {build} installation {evening} Chicago CST. PLAN ONLY
17:40 guard, approval + rehearsal + session, runs_check, state_eval.py stopped r2 and reconcile.sh FLAT
B1 consume receipt, arm, row_setup.sh cal 50565.08 18:30 1 and inspect disabled + tabs_full.py
18:15 exclusive B2 fp_3_enable.py and fp_3_inspect_on.py confirmed
18:25 exclusive B3 clean_restart --prev-route r2 --drill 18:30 and FLAT
18:28 recovery warning, 18:29:55 pre-drill fence
18:30 B4 continuous SR and account. Actual submission before 18:31, fill before reservation+30,
coverage before fill+15, effective exit fill+600, close before fill+640.
18:43 B5 cal_done, terminal account. 18:45 OFF inspected or booking+50, whichever comes first.
18:52 B6 stopped --route r3 and pinned CAL. POSTING UNVERIFIED.
Armed abort starts box_ps.sh manual_on.ps1 first, SR, handoff_ack --drill 18:30 [--marked].
Proven flat only, OFF, inspection, stopped --route emergency, pinned CAL or FLAT.
18:54 recovery dispatch expiry. 18:55 cutoff, bounded HOLD delivery and owner FINDING."""
PIPE = r'''
set -uo pipefail
(
  if [[ $1 == guarded ]]; then
    . "$CAL_HOME/guard_clear.sh" || exit 7
    guard_clear
  fi
  shift
  exec "$@"
) 2>&1 | tr -d '\r' | python3 -I "$CAL_MASK" | sed -E 's/DEMO[0-9]+/DEMO/g'
'''


def durable(path, data, replace=False):
    """Publish complete records with file and directory durability."""
    fd, temp = tempfile.mkstemp(dir=path.parent)
    with os.fdopen(fd,'w') as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    if replace:
        os.replace(temp,path)
    else:
        os.link(temp,path)
        os.unlink(temp)
    fd = os.open(path.parent,os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def revision():
    import hashlib
    files = """cal_supervisor.sh lab_rehearsal.py cal_service.py cal_check.py cal_click.py events.py state_eval.py
               log_grammar.py runs_check.py guard_clear.sh box_ps.sh row_setup.sh reconcile.sh
               demo_reconcile2.py tabs_full.py fp_1_configure_v18.py fp_2_press_ok_v18.py
               fp_3_inspect_off.py fp_3_inspect_on.py fp_3_enable.py fp_4_disable.py
               state_read.ps1 manual_on.ps1 no_start.ps1 install_next/pins.py""".split()
    return hashlib.sha256(''.join(f'{name} {digest(H/name)}\n' for name in files).encode()).hexdigest()


def pin(k):
    return k['log.count']+':'+k['log.sha256']


def exact(text, line):
    require(text.splitlines().count(line)==1, 'missing or ambiguous evidence')


class Worker:
    def __init__(self, service, label, budget, command, guarded=True):
        self.label = label
        self.end = service.elapsed+budget
        self.wall = service.now+budget
        self.real = time.monotonic()+budget
        self.file = service.file(label)
        service.log('START '+self.file.name+' budget='+str(budget)+' '+' '.join(map(str,command)))
        with self.file.open('xb') as out:
            self.proc = subprocess.Popen(
                ['timeout','-k','1',str(budget),'bash','-c',PIPE,'pipeline',
                 'guarded' if guarded else 'local',*command], start_new_session=True,
                stdin=subprocess.DEVNULL, stdout=out,stderr=subprocess.DEVNULL,env=service.env)

    def expired(self,s):
        return s.now>=self.wall or s.elapsed>=self.end or time.monotonic()>=self.real

    def ready(self,s):
        require(not self.expired(s), self.label+'-timeout')
        return self.proc.poll() is not None

    def collect(self,s):
        require(self.ready(s), 'unfinished worker')
        code = self.proc.returncode
        s.log('END '+self.file.name+' rc='+str(code))
        require(code==0,self.label+'-failed-'+str(code))
        return self.file.read_text()

    def stop(self):
        if self.proc.poll() is None:
            try:
                os.killpg(self.proc.pid,signal.SIGKILL)
            except ProcessLookupError:
                pass
            self.proc.wait(timeout=2)


class Service:
    def __init__(self,args):
        self.args = args
        self.day,self.drill,self.cash,self.prev,self.route,self.module,self.build = args
        d = date.fromisoformat(self.day)
        evening = d-timedelta(days=1)
        self.evening = str(evening)
        self.D = datetime.combine(evening,datetime.strptime('18:30','%H:%M').time(),CT).timestamp()
        self.last = self.D+1500
        self.mock = 'CAL_MOCK_DIR' in os.environ
        if self.mock:
            self.root = Path(os.environ['CAL_MOCK_DIR']).resolve(strict=True)
            require(H.parent in self.root.parents,'bad mock directory')
            self.job,self.guard,self.mask,self.box,self.findings,self.install = (
                self.root/n for n in ('job.sh','guard.sh','mask.py','box_ps.sh','findings','install'))
            self.install /= self.evening
        else:
            self.production_paths()
        self.root.mkdir(exist_ok=True,mode=0o700)
        self.lock = (self.root/'supervisor.lock').open('a')
        fcntl.flock(self.lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        self.journal = self.root/'obligation.json'
        self.out = Path(tempfile.mkdtemp(prefix=self.day+'_',dir=self.root))
        self.env = dict(os.environ,CAL_HOME=str(H),CAL_JOB=str(self.job),CAL_GUARD=str(self.guard),
                        CAL_MASK=str(self.mask),CAL_EVIDENCE=str(self.out),TMPDIR=str(self.out))
        self.seq = 0
        self.running = []
        self.disputed = self.draining = False
        self.stage = 'B1'
        self.state = dict(args=args,stage=self.stage,queue=None,enable=False,disable=False,run=None)
        self.armed = self.interrupted = self.aborting = self.watch = self.alarm = self.ack = False
        self.reader = self.guard_worker = self.sr = self.latest = self.before = self.view = None
        self.next_guard = self.last_good = 0
        self.limits = {}
        self.views = {}
        self.entry_cash = self.request = '-'
        self.database_time = self.active_audit = self.terminal = self.stopped = None
        self.boundary = self.D-900
        self.clock()
        self.origin = self.now-self.elapsed
        self.anchor = self.now-time.monotonic()
        for sig in (signal.SIGINT,signal.SIGTERM,signal.SIGHUP):
            signal.signal(sig,self.intervention)
        print('Evidence',self.out,flush=True)

    def production_paths(self):
        self.root = H/'cal_evidence'
        self.job,self.guard,self.mask,self.box = JOB,BOX/'guard.sh',MASK,H/'box_ps.sh'
        self.findings = BOX/'watch/findings'
        self.install = H/'install_next'/self.evening

    def intervention(self,*_):
        self.interrupted = True

    def clock(self):
        if self.mock:
            self.now,self.elapsed = map(float,(self.root/'clock').read_text().split())
        else:
            self.now,self.elapsed = time.time(),time.monotonic()

    def pause(self):
        time.sleep(.01 if self.mock else .1)

    def file(self,label):
        self.seq += 1
        return self.out/f'{self.now:.6f}_{self.seq}_{label}'

    def log(self,msg):
        with (self.out/'actions.log').open('a') as f:
            print(datetime.fromtimestamp(self.now,CT).isoformat(),msg,file=f)

    def save(self,**change):
        self.state.update(change,stage=self.stage)
        durable(self.journal,json.dumps(self.state)+'\n',replace=True)

    def finding(self,kind,msg):
        self.seq += 1
        name = f'FINDING_cal_{self.out.name}_{kind}_{self.seq}'
        content = f'FastEval50K simulated DEMO {self.day} {kind}\n{msg}\nEvidence {self.out}\n'
        durable(self.out/name,content)
        self.log(name+' '+msg)
        durable(self.root/(name+'.pending'),content)
        return self.deliver()

    def deliver(self):
        for item in self.root.glob('FINDING_*.pending'):
            dest = self.findings/item.stem
            try:
                if not dest.exists():
                    durable(dest,item.read_text())
                if dest.read_bytes()!=item.read_bytes():
                    return False
                item.rename(item.with_suffix('.delivered'))
            except OSError:
                self.log('FINDING delivery pending '+item.name)
                return False
        return True

    def start(self,*args):
        w = Worker(self,*args)
        self.running = [item for item in self.running if item.proc.poll() is None]
        self.running.append(w)
        return w

    def tick(self):
        self.clock()
        require(self.now<self.last,'last-deadline')
        require(self.now<self.boundary and self.origin+self.elapsed<self.boundary
                and self.anchor+time.monotonic()<self.boundary,self.stage+'-deadline')
        require(abs(self.now-self.origin-self.elapsed)<2,'clock-disagreement')
        require(not self.interrupted,'service-interrupted')
        require(self.findings.is_dir() and os.access(self.findings,os.W_OK),'findings unavailable')
        if self.aborting and self.now>=self.D-120 and not self.alarm and not self.ack:
            self.alarm = True
            require(self.finding('WARNING','No verified HOLD or OFF. Owner recovery may be required.'),'finding failed')
        try:
            if self.guard_worker and self.guard_worker.ready(self):
                self.guard_worker.collect(self)
                self.guard_worker = None
        except Exception:
            self.disputed = True
            raise
        if not self.guard_worker and self.elapsed>=self.next_guard:
            self.guard_worker = self.start('guard',5,['true'])
            self.next_guard = self.elapsed+5
        if self.watch:
            if self.reader:
                require(not self.reader.expired(self),'watch-SR-timeout')
            require(self.elapsed-self.last_good<30,'SR-unavailable-30s')
            if not self.aborting:
                for name,end in self.limits.items():
                    require(max(self.now,self.origin+self.elapsed)<end,name+'-deadline')
            try:
                self.monitor()
            except Exception:
                self.disputed = True
                raise

    def wait(self,w):
        while True:
            self.tick()
            if w.ready(self):
                return w.collect(self)
            self.pause()

    def command(self,label,budget,cmd,guarded=False):
        self.tick()
        w = self.start(label,budget,cmd,guarded)
        return self.wait(w),w.file

    def desktop(self,label,budget,cmd,job=True):
        require(not self.state['queue'],'uncertain queued job')
        self.tick()
        if self.armed:
            self.save(queue=label)
        if job:
            cmd = ['bash',self.job,cmd,str(budget)]
        result,path = self.command(label,budget,cmd,True)
        if job:
            require(result.strip().splitlines()[-1:] == ['[exit 0]'] and
                    not re.search(r'^(STOP|\[job.sh\] still running|\[exit [^0])',result,re.M),label+'-uncertain')
        if self.armed:
            self.save(queue=None)
        return result,path

    def inspect(self,state):
        result,_ = self.desktop('inspect_'+state,10 if state=='off' and self.state['enable'] else 90,
                                H/f'fp_3_inspect_{state}.py')
        exact(result,f'INSPECTION OK: 271 rows, FastEval50K row 1 {state}, every other row off')
        self.log('ROW '+state.upper()+' confirmed')

    def se(self,kind,path,*args):
        result,_ = self.command('SE-'+kind,6,['python3',H/'state_eval.py',kind,path,'--day',self.day,*args])
        run = snapshot(path)[0]['hb2.run']
        exact(result,f'VERDICT {kind}: PASS | run {run}')
        return result

    def reconcile(self,mode,run='',stop=''):
        result,_ = self.desktop('reconcile_'+mode,315,['bash',H/'reconcile.sh',mode,self.day if mode!='ACCOUNT' else '-',
                                 self.entry_cash if mode=='CAL' else '-',run,stop,self.drill,*([self.stopped] if mode=='CAL' else [])],False)
        exact(result,'RESULT: RECONCILED')
        require('FAIL' not in result and (mode!='CAL' or result.count('POSTING UNVERIFIED')==1),'reconciliation failed')

    def read(self):
        _,path = self.command('SR',23,['bash',self.box,H/'state_read.ps1','20',''],True)
        if self.state['enable'] and not self.state['run'] and self.before:
            # Retain the first new startup even when the heartbeat still names R2.
            logs = [l[5:] for l in path.read_text().splitlines() if l.startswith('log: ')]
            starts = [m[2] for l in logs[len(self.prefix):] if (m:=g_su(l))]
            if starts:
                self.save(run=starts[0],first=str(path))
                self.accepted = logs
                require(len(starts)==1 and starts[0]!=self.prev,'ambiguous successor')
        k,logs,seg = snapshot(path)
        require(-2<=self.now-utc(k['nowUtc2'])<=10,'box clock disagreement')
        return path

    def monitor(self):
        if self.reader and self.reader.ready(self):
            w,self.reader = self.reader,None
            if w.proc.returncode:
                if w.proc.returncode!=75 or w.file.stat().st_size or self.aborting or self.stage!='B4-B5':
                    self.disputed = True
                    raise ValueError('watch-SR-failed-'+str(w.proc.returncode))
                self.log('SR transport unavailable, preserve outage timer')
            else:
                w.collect(self)
                path = w.file
                k,logs,seg = snapshot(path)
                require(k['hb2.run']==self.state['run'] and logs[:len(self.prefix)]==self.prefix,'changed run or log')
                if g_st(seg[-1]):
                    require(self.state['disable'] and logs[:len(self.accepted)]==self.accepted,'unexpected shutdown')
                    self.accepted = logs
                    self.log('stop observed while inspecting OFF')
                else:
                    self.latest = validate_sr(path,str(self.sr),self.state['run'],self.now,self.D,self.day,self.aborting)
                    self.remember_audit(k)
                    self.sr = path
                    self.accepted = logs
                    phase,sig,self.limits,ledger = self.latest
                    self.log(f'SR {phase} {self.limits}')
                    if not self.aborting and self.stage=='B3':
                        require(phase=='idle','premature activity')
                    self.last_good = self.elapsed
        if self.reader is None and not self.draining:
            self.reader = self.start('watch-SR',23,['bash',self.box,H/'state_read.ps1','20',''])

    def remember_audit(self,k):
        audit = k['hb2.lastCompletedAuditUtc']
        require(not self.active_audit or utc(audit)>utc(self.active_audit), 'active audit regressed')
        self.active_audit = audit

    def view_read(self,limit=12):
        try:
            return self.checked_view(limit)
        except Exception:
            self.disputed = True
            raise

    def checked_view(self,limit):
        _,path = self.desktop('tabs',limit,H/'tabs_full.py')
        phase,sig,_,ledger = self.latest or ('idle','-',{},None)
        status,cash,*_ = tabs(path,sig,'abort' if self.aborting else phase)
        v = view_data(path)
        constants = base()
        observed,rows = timed_database(path,self.now,self.database_time)
        if not ledger:
            ledger = dict(orders={},fills=[])
        check_view(v,ledger,constants,terminal=False)
        database_agrees(dict(base=constants),v,ledger,rows)
        self.database_time = observed
        if status=='flat':
            require(self.terminal in (None,v),'terminal account changed')
            self.terminal = v
        if ledger['fills']:
            require(self.entry_cash=='-' or not ledger.get('cash') or float(self.entry_cash) in ledger['cash'],
                    'prior debit contradicts cash log')
        for kind in ('Orders','Executions'):
            rows = {r['ID']:r for r in v[kind]}
            for key,old in self.views.get(kind,{}).items():
                new = rows[key]
                changing = ('Time','State','Filled','Avg. price') if kind=='Orders' and old['State'] not in ('Filled','Cancelled') else ()
                require(all(new[k]==value for k,value in old.items() if k not in changing),'changed account history')
            self.views[kind] = rows
        if status=='long':
            require(self.entry_cash in ('-',f'{cash:.2f}'),'changed entry debit')
            self.entry_cash = f'{cash:.2f}'
        self.log(f'DEMO view {status} {cash:.2f}')
        self.view = path
        return status

    def admission(self):
        d = date.fromisoformat(self.day)
        require(self.mock or self.build not in ('v36','v37','v38'), 'no calibration approval for supplied builds')
        require(d.weekday()<5 and date(2026,12,15)<=d<=date(2027,3,12)
                and datetime.fromtimestamp(self.D,CT).utcoffset()==timedelta(hours=-6),'unreviewed contract/session')
        i = self.install
        require((i/'target.env').read_text()==target(self.evening,self.build) and
                digest(i/'FastEval50K.cs')==BUILDS[self.build] and seed(i,self.build)==self.module
                and single(i/'qualified')==f'FastEval50K {self.build} {self.module}','installation provenance')
        flat = single(i/'flat')
        day,prev,audit,stop,module,build = flat.split(' ')
        require((day,prev,module,build)==(self.day,self.prev,self.module,self.build) and
                re.fullmatch(AUDIT,audit) and re.fullmatch(PIN,stop) and self.D-5400<=utc(audit)<=self.now,
                'inadequate A11 or A12')
        require(single(i/'session')==f'OPEN {self.evening} {day} CME-US-INDEX-ETH 18:30 CST MNQ-03-27 ACTIVE EXCLUSIVE QUEUE-CLEAR',
                'session or inventory not attested')
        self.audit,self.stop = audit,stop
        return self.approve(audit,stop,revision())

    def approve(self,audit,stop,rev):
        i,build,module = self.install,self.build,self.module
        rehearsal = single(i/'rehearsed').split(' ')
        require(rehearsal[:5]==['E2E-NO-DIALOG','TIMING-PASS',build,module,BUILDS[build]]
                and len(rehearsal)==11 and rehearsal[-1]==rev and all(re.fullmatch(r'[1-9][0-9]*',s) for s in rehearsal[5:10])
                and all(int(ms)<=cap for ms,cap in zip(rehearsal[5:10],(1890000,540000,45000,54000,378000))),
                'no qualifying unattended timing rehearsal')
        receipt = 'CAL+TOOLS+SUPERVISOR+FLAT/'+'/'.join(self.args)+' '+audit+' '+stop+' '+BUILDS[build]+' '+rev
        require(single(i/'approved')==receipt,'no exact approval')
        return receipt

    def predecessor(self):
        path = self.read()
        k,logs,_ = snapshot(path)
        require(pin(k)==self.stop and k['hb2.run']==self.prev,'unaccepted predecessor')
        self.command('runs_check',6,['python3',H/'runs_check.py',path])
        self.se('stopped',path,'--run',self.prev,'--expect-recovery','False','--route','r2',
                '--min-audit',self.audit,'--mvid',self.module,'--build',self.build)
        if self.before:
            for key in ('recordHash','heartbeatHash','log.sha256'):
                require(k[key]==self.before[key],'predecessor changed')
        self.before,self.prefix,self.sr = k,logs,path

    def capture(self,path):
        k,logs,seg = snapshot(path)
        run = k['hb2.run']
        extra = logs[len(self.prefix):]
        require(logs[:len(self.prefix)]==self.prefix and sum(bool(g_su(l)) for l in extra)==1
                and run!=self.prev and self.state['run'] in (None,run),
                'no distinct post-enable startup')
        require(self.state['enable_at']-2<=epoch(datetime.fromisoformat(seg[0][:23]))<=self.now+2,
                'startup outside enable interval')
        require(self.state['run']==run,'missing startup proof')
        require(logs[:len(self.accepted)]==self.accepted,'accepted history changed')
        self.accepted = logs
        self.sr = path
        return k

    def switch(self,on,limit):
        phase,sig,_,ledger = self.latest or ('idle','-',{},None)
        action = 'enable' if on else 'disable'
        require(not self.state[action] and not self.state['queue'],'unresolved earlier switch')
        self.tick()
        budget = 55 if on else 15
        while True:
            path = self.file(action+'.py')
            auth = None
            if not on:
                require(not self.disputed and self.active_audit and self.latest,'authority disputed')
                phase,sig,_,ledger = self.latest
                auth = authority(self.sr,'emergency' if self.aborting else 'r3',self.day,self.build,self.module,
                                 self.state['run'],self.active_audit,self.request)
                require(auth['logs']==self.accepted and (not ledger['fills'] or self.terminal==view_data(self.view)),
                        'changed accepted history')
            prepare(action,path,min(limit,self.now+budget),self.sr,self.view,sig,'abort' if self.aborting else phase,self.now,auth)
            self.tick()
            if on:
                require(self.admission()==self.authorization,'approval changed')
                break
            require(not self.disputed and auth['logs']==self.accepted,'evidence changed during preparation')
            if auth['audit']==self.active_audit:
                break
            self.log('New valid audit before enqueue, regenerate unsubmitted job')
        self.save(**{action:True,action+'_at':self.now},audit=self.active_audit,request=self.request,queue=action)
        result = self.wait(self.start(action,budget,['bash',self.job,path,str(budget)]))
        require(result.strip().splitlines()[-1:]==['[exit 0]'] and
                not re.search(r'^(STOP|\[job.sh\] still running|\[exit [^0])',result,re.M),action+'-uncertain')
        self.save(queue=None)
        exact(result,"enabled accounts: ['DEMO']" if on else 'enabled accounts: []')
        if not on:
            audit, = re.findall(r'^OFF audit (\S+)$',result,re.M)
            require(utc(audit)>=utc(auth['audit']), 'unaccepted Windows audit')
            self.dispatch_audit = audit
        self.inspect('on' if on else 'off')

    def settled(self,route):
        # Account for the last in-flight monitoring worker, including a guard
        # failure, before accepting a later stationary read.
        self.draining = True
        while self.reader:
            self.tick()
            self.pause()
        self.watch = False
        def at(value):
            return (utc(value),value.split('.')[1][:-1].ljust(7,'0') if '.' in value else '0000000')
        self.active_audit = max(self.active_audit,self.dispatch_audit,key=at)
        self.save(audit=self.active_audit)
        path = self.read()
        k,logs,seg = snapshot(path)
        require(self.state['run'] and k['hb2.run']==self.state['run']!=self.prev and
                logs[:len(self.accepted)]==self.accepted,'not the accepted R3 shutdown')
        self.command('runs_check',6,['python3',H/'runs_check.py',path])
        marked = k['rec.recoveryRequired']=='1'
        try:
            verdict = self.se('stopped',path,'--run',self.state['run'],'--expect-recovery',str(marked),
                              '--route',route,'--min-audit',self.active_audit,'--prev-run',self.prev,'--drill',self.drill,'--mvid',self.module,'--build',self.build)
        except ValueError:
            if self.aborting:
                self.reconcile('ACCOUNT')
            raise
        exact(verdict,'A10 release argument (log lines:digest): '+pin(k))
        if marked:
            require(self.terminal and self.entry_cash!='-' and k['recordHash']==snapshot(self.sr)[0]['recordHash'],
                    'missing or changed B5 evidence')
            self.stopped = self.file('stopped.json')
            durable(self.stopped,json.dumps(dict(view=self.terminal,entry=self.entry_cash,
                record=k['recordHash'],heart=k['heartbeatHash'],manual=k['files.manual']=='1',
                gate=k['files.manual.gate']=='1',run=k['hb2.run'],stop=pin(k)))+'\n')
            require(self.latest and self.latest[3]['booking'] and epoch(datetime.fromisoformat(seg[-1][:23])) <
                    self.latest[3]['booking']+60,'shutdown past cash deadline')
        self.reconcile('CAL' if marked else 'FLAT',self.state['run'],pin(k))
        self.tick()

    def normal(self):
        require(self.D-3000<=self.now<self.boundary,'outside admission window')
        require(self.findings.is_dir() and os.access(self.findings,os.W_OK) and self.deliver(),'findings unavailable')
        require(all(p.is_file() and p.stat().st_size for p in (self.job,self.guard,self.box,self.mask)),'missing transport')
        receipt = self.admission()
        self.predecessor()
        self.reconcile('FLAT',self.prev,self.stop)
        self.predecessor()
        require(receipt==self.admission(),'authorization changed')
        self.tick()
        # Arm before even a potentially ambiguous form save. Both writes precede dispatch.
        self.armed = True
        self.save(authorization=receipt,predecessor=str(self.sr))
        durable(self.root/('spent_'+self.day),receipt+'\n')
        self.authorization = receipt
        self.env['CAL_SETUP_EXPIRES'] = str(int(min(self.now+1190,self.boundary)))
        result,_ = self.desktop('setup',1200,['bash',H/'row_setup.sh','cal',self.cash,self.drill,'1'],False)
        exact(result,'ROW READY (disabled): cal')
        self.inspect('off')
        require(self.view_read(50)=='empty','account not idle')
        self.predecessor()
        self.stage = 'B2'
        self.switch(True,self.boundary)
        self.stage,self.boundary = 'B3',self.D-300
        self.capture(self.read())
        self.remember_audit(snapshot(self.sr)[0])
        self.se('clean_restart',self.sr,'--prev-run',self.prev,'--prev-route',self.route,
                '--drill',self.drill,'--mvid',self.module,'--build',self.build)
        require(any(' trading hours CME US Index Futures ETH / CME US Index Futures ETH,' in l
                    for l in self.accepted[len(self.prefix):]),'unapproved live session template')
        self.watch,self.last_good = True,self.elapsed
        self.reconcile('FLAT')
        prior = self.active_audit
        boundary = self.now+2
        while utc(snapshot(self.sr)[0]['hb1.dispatchUtc'])<=boundary:
            self.tick()
            self.pause()
        post = self.sr
        self.se('clean_restart',post,'--prev-run',self.prev,'--prev-route',self.route,
                '--drill',self.drill,'--mvid',self.module,'--build',self.build,'--run',self.state['run'],
                '--after-utc',datetime.fromtimestamp(boundary,ZoneInfo('UTC')).strftime('%Y-%m-%dT%H:%M:%S.%fZ'),
                '--min-audit',prior)
        self.stage,self.boundary = 'B4-B5',self.D+780
        self.log('B3 PASS')
        next_view = self.elapsed
        while True:
            self.tick()
            if self.latest and self.latest[0]=='done':
                self.se('cal_done',self.sr,'--run',self.state['run'],'--mvid',self.module,'--build',self.build)
                require(self.view_read()=='flat','no fresh terminal view')
                break
            # Drain the last idle account read before the exclusive submission boundary.
            if self.elapsed>=next_view and not ('actual-submission' in self.limits and self.now>=self.D+47):
                self.view_read()
                next_view = self.elapsed+3
            self.pause()
        self.tick()
        self.stage,self.boundary = 'B6-OFF',min(self.D+900,self.limits['booking-OFF'])
        self.switch(False,self.boundary)
        self.stage,self.boundary = 'B6',self.D+1320
        self.settled('r3')
        return 'ROW OFF, verified R3 stop, CAL RECONCILED. POSTING UNVERIFIED. Owner review required.'

    def protective(self,reason):
        # The protective attempt has its own bounded completion window, even at the route cutoff.
        self.clock()
        self.aborting = True
        self.boundary = self.last
        requested = self.now
        hold = self.start('manual_on',23,['bash',self.box,H/'manual_on.ps1','20'])
        self.log('HOLD requested for '+reason+' pre-request SR '+str(self.sr))
        delivered = self.finding('ABORT',self.stage+' '+reason+'. HOLD requested, unverified. Preserve protection and switch.')
        self.save(protective=str(hold.file),pre_request=str(self.sr),reason=reason)
        while True:
            self.clock()
            if self.guard_worker:
                try:
                    if self.guard_worker.ready(self):
                        self.guard_worker.collect(self)
                        self.guard_worker = None
                except Exception:
                    self.disputed = True
            if hold.ready(self):
                result = hold.collect(self)
                break
            self.pause()
        began, = re.findall(r'^Request started UTC (\S+)$',result,re.M)
        end, = re.findall(r'^Request creation completed at (\S+) UTC for .+DEMO\.manual$',result,re.M)
        require(re.fullmatch(AUDIT,began) and re.fullmatch(AUDIT,end) and requested-2<=utc(began)<=utc(end)<=self.now+2,
                'failed or pre-existing switch, no current request proof')
        require(delivered and not self.interrupted,'intervention or finding failure')
        return began

    def no_start(self,path):
        # Never infer no-start from a predecessor heartbeat after a dispatched enable.
        require(not self.state['enable'] and not self.state['queue'] and self.before,'no queue disposition')
        self.inspect('off')
        k,logs,_ = snapshot(path)
        require(logs==self.prefix and k['files.manual']=='1' and k['hb2.run']==self.prev,'no-start evidence changed')
        script = (H/'no_start.ps1').read_text()
        for key,name in [('recordHash','RECORD'),('heartbeatHash','HEART'),('log.sha256','LOG')]:
            require(k[key]==self.before[key] and re.fullmatch('[a-f0-9]{64}',k[key]),'no-start hash changed')
            script = script.replace('@'+name+'@',k[key])
        proof = self.file('exclusive.ps1')
        proof.write_text(script)
        result,_ = self.command('exclusive-lock',33,['bash',self.box,proof,'30'],True)
        exact(result,'EXCLUSIVE LOCK unchanged R2')
        self.reconcile('FLAT',self.prev,self.stop)
        self.tick()
        return 'No enable dispatched. Queue complete, OFF, unchanged R2 under exclusive lock, stopped FLAT. Retain switch.'

    def recover(self,reason,restart=False):
        self.watch = False
        try:
            req = self.protective(reason)
        except Exception:
            # Read-only status cannot turn prior authority into acknowledgment of this attempt.
            if not self.interrupted and self.now<self.last and self.aborting:
                try:
                    current = snapshot(self.read())[0]
                    self.log('No creation proof. Existing switch='+current['files.manual']+
                             ' current manualHold='+current['hb2.manualHold'])
                except Exception:
                    self.log('No independent status after request failure')
            raise
        if self.reader:
            # Do not discard a concurrent observation on entry to recovery.
            # A switch transition during this read still needs a fresh handoff pair.
            w,self.reader = self.reader,None
            self.wait(w)
            observed,logs,_ = snapshot(w.file)
            require(observed['hb2.run']==self.state['run'] and logs[:len(self.accepted)]==self.accepted,
                    'changed evidence at handoff')
            self.remember_audit(observed)
            self.accepted = logs
        self.tick()
        path = self.read()
        require(not restart and not self.interrupted,'interrupted attempt, owner must verify queue')
        certain = (not self.state['queue'] and 'timeout' not in reason and 'transport' not in reason
                   and 'clock-disagreement' not in reason and not reason.startswith(('SR-failed','SR-unavailable','guard-')))
        if not self.state['enable']:
            require(certain and reason != 'no exact approval','uncertain setup')
            return self.no_start(path)
        if self.state['disable']:
            require(certain,'unknown OFF queue disposition')
            self.inspect('off')
            raise ValueError('previous OFF or settlement uncertain, no repeat')
        if self.sr:
            k,_,before = snapshot(self.sr)
            require(k['files.manual']=='0' and not any(' MANUAL ON UTC ' in l for l in snapshot(self.sr)[2]),
                    'prior switch cannot be credited')
        k = self.capture(path)
        run = self.state['run']
        # Both fresh samples must cover this particular transition.
        if k['hb1.manualHold']!='True':
            self.remember_audit(k)
            path = self.read()
            k = self.capture(path)
        self.se('handoff_ack',path,'--run',run,'--request-utc',req,'--drill',self.drill,
                '--mvid',self.module,'--build',self.build,*(['--marked'] if k['rec.recoveryRequired']=='1' else []))
        require(certain and not self.disputed,'uncertain earlier operation or evidence dispute')
        self.request = req
        self.remember_audit(k)
        self.ack = True
        self.log('Interim HOLD acknowledged')
        self.latest = validate_sr(path,'-',run,self.now,self.D,self.day,True)
        self.watch,self.last_good = True,self.elapsed
        self.inspect('on')
        reported = False
        while True:
            self.tick()
            status = self.view_read(45)
            if status in ('empty','cancelled','flat'):
                break
            if not reported:
                require(self.finding('RESIDUAL','Exposure remains. Preserve protection. No OFF until proven flat. Owner review.'),'finding failed')
                reported = True
            until = self.elapsed+3
            while self.elapsed<until:
                self.tick()
                self.pause()
        expires = self.last-60
        if self.now<self.D:
            expires = min(expires,self.D-5)
        if self.latest[3]['booking']:
            expires = min(expires,self.latest[3]['booking']+50)
        self.stage,self.boundary = 'C-OFF',expires
        self.switch(False,expires)
        self.stage,self.boundary = 'C-stop',self.last
        self.settled('emergency')
        return 'ABORT. ROW OFF, own verified emergency shutdown and pinned stopped reconciliation. Owner review.'

    def finish(self,code,msg):
        if code==3:
            self.save(unresolved=True)
            self.finding('RESIDUAL',msg+' Owner manual recovery required. Verify queue, exposure, protection, OFF, shutdown and stopped account. No automated Close.')
            msg = 'UNRESOLVED. Preserve evidence and switch. '+msg
        if self.armed and code in (0,1):
            self.save(unresolved=True,pending='UNRESOLVED. Final checks incomplete. Owner verification required.')
            self.next_guard = float('inf')
            while self.guard_worker:
                self.tick()
                self.pause()
            self.tick()
            require(self.state['queue'] is None,'unfinished job before completion')
        if not self.armed:
            return code if self.finding('END',msg) else 4
        # The disposition and its outbox entry share one atomic commit. A restart
        # after that commit can only relay the recorded result.
        name = f'FINDING_cal_{self.out.name}_END_{self.seq+1}'
        content = f'FastEval50K simulated DEMO {self.day} END\n{msg}\nEvidence {self.out}\n'
        if code in (0,1):
            self.tick()
            require(not self.interrupted and not self.disputed and self.state['queue'] is None,
                    'intervention before completion')
        decision = dict(code=code,name=name,content=content,folder=str(self.out))
        committed = dict(self.state,final=decision,stage=self.stage,unresolved=code==3)
        committed.pop('pending',None)
        if code in (0,1):
            committed['complete'] = msg
        durable(self.journal,json.dumps(committed)+'\n',replace=True)
        self.state = committed
        return self.relay_final()

    def relay_final(self):
        decision = self.state['final']
        name = decision['name']
        folder = Path(decision['folder'])
        try:
            require(folder.parent==self.root and name.startswith('FINDING_cal_'+folder.name+'_END_')
                    and Path(name).name==name, 'invalid final journal')
            for path in (folder/name,self.root/(name+'.pending')):
                if not path.exists():
                    durable(path,decision['content'])
                require(path.read_text()==decision['content'],'changed final notification')
            self.log(name+' '+decision['content'].splitlines()[1])
            for _ in range(4):
                if self.deliver():
                    if decision['code'] in (0,1):
                        self.journal.rename(folder/'closed.json')
                        for d in (folder,self.root):
                            fd = os.open(d,os.O_DIRECTORY)
                            try: os.fsync(fd)
                            finally: os.close(fd)
                    return decision['code']
                self.pause()
        except (OSError,ValueError,IndexError):
            pass
        return 4

    def run(self):
        restart = self.journal.exists()
        try:
            if restart:
                self.armed = True
                self.stage = 'restart'
                try:
                    self.state = json.loads(self.journal.read_text())
                except (ValueError,OSError):
                    self.state['prior'] = 'unreadable'
                if 'final' in self.state:
                    return self.relay_final()
                raise ValueError('unfinished obligation, recovery only')
            require(not (self.root/('spent_'+self.day)).exists(),'authorization already spent')
            result = self.normal()
            return self.finish(0,result)
        except Exception as failure:
            if self.armed and self.journal.exists():
                try:
                    saved = json.loads(self.journal.read_text())
                    if 'final' in saved:
                        self.state = saved
                        return self.relay_final()
                except (OSError,ValueError):
                    pass
            reason = str(failure) if isinstance(failure,ValueError) else type(failure).__name__
            reason = re.sub(r'DEMO\d+','DEMO',reason)[:160]
            if not self.armed:
                self.finding('ABORT','Readiness failed. No enable issued. '+reason)
                return self.finish(2,'Preflight stopped before setup.')
            try:
                result = self.recover(reason,restart)
                return self.finish(1,result)
            except Exception as exc:
                why = str(exc) if isinstance(exc,ValueError) else type(exc).__name__
                return self.finish(3,re.sub(r'DEMO\d+','DEMO',why)[:160])
        finally:
            for worker in self.running:
                worker.stop()


def main(service_type=Service):
    parser = argparse.ArgumentParser()
    parser.add_argument('--dry-run',action='store_true')
    parser.add_argument('params',nargs=7,metavar='DAY/18:30/50565.08/R2/r2/MVID/BUILD')
    options = parser.parse_args()
    day,drill,cash,prev,route,module,build = options.params
    if not (re.fullmatch(r'\d{4}-\d\d-\d\d',day) and drill=='18:30' and cash=='50565.08' and
            re.fullmatch('[0-9a-f]{32}',prev) and route=='r2' and re.fullmatch(GUID,module) and build in BUILDS):
        parser.error('unreviewed parameters')
    if options.dry_run:
        print(PLAN.format(day=day,build=build,evening=date.fromisoformat(day)-timedelta(days=1)))
        return 0
    try:
        service = service_type(options.params)
    except BlockingIOError:
        print('Another supervisor owns the lock. No action taken.',file=sys.stderr)
        return 2
    except Exception as exc:
        print('Service unavailable. Check outstanding obligations.',type(exc).__name__,file=sys.stderr)
        return 4
    try:
        return service.run()
    except Exception as exc:
        # Exit 1 is reserved for verified dispositions. Keep the journal on any local failure.
        print('UNRESOLVED. Inspect journal and notification spool.',type(exc).__name__,file=sys.stderr)
        return 4


if __name__=='__main__':
    sys.exit(main())
