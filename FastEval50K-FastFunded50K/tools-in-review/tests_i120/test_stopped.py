"""R134 stopped mutations with new, self-consistent digests and no raw-prefix shortcut."""
from common import *

with machine() as (d,tools,env):
    for build in ('v38','v39'):
        for route,run,i,now,frozen,lower in (
                ('r1',R1,4,T+480,T+370,T+39),('r2',R2,8,D-2900,D-3010,D-3281)):
            lines=states(build)[i][0]
            j=max(k for k,line in enumerate(lines) if ' session ' in line)
            for fault in ('','gate','session','cash'):
                log=lines.copy()
                if fault=='session': log.pop(j)
                if fault=='cash': log[j]=log[j].replace('50565.08','51565.08')
                raw=sr(log,now,run,route=='r1',False,route=='r1',frozen)
                if fault!='gate':
                    raw=raw.replace('files.manual.gate=0','files.manual.gate=1').replace('stem.manual.gate=False','stem.manual.gate=True')
                p=d/'stopped'
                p.write_text(raw)
                r=subprocess.run([sys.executable,tools/'state_eval.py','stopped',p,'--route',route,
                    '--expect-recovery','False','--min-audit',utc(lower),'--build',build,'--mvid',G,
                    '--day',DAY,'--run',run],env=env,text=True,capture_output=True)
                assert r.returncode==int(bool(fault)) and 'VERDICT stopped:' in r.stdout,(fault,r.stdout[-950:],r.stderr)
                print(build,route,fault or 'control',r.stdout.splitlines()[-1])
            r=subprocess.run(['bash',tools/'reconcile.sh','FLAT',DAY,'-',run,pin(lines)],env=env)
            assert r.returncode==9 and not (d/'trace').exists()
            print(build,route,'unbound stopped FLAT refused before dispatch')
