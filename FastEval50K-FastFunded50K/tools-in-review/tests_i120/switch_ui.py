"""Exercise the emitted _run, switch, both account samples and the actual Toggle call."""
from common import *
from contextlib import contextmanager,redirect_stdout


def exercise(ns,tag,fault,trace,change,path):
    nt,gui,py=(sys.modules[k] for k in ('ntui','win32gui','pywinauto'))
    original=path('log').read_bytes()
    mtime=path('log').stat().st_mtime_ns
    def run(inject=None,mutation='late',expected=True):
        events=[]
        invoked=[]
        locked=False
        changed=False
        def provider(name,value=None):
            nonlocal changed
            if not invoked:
                events.append(name)
                if len(events)==inject:
                    changed=True
                    if mutation not in ('position','expiry'):
                        change(mutation)
            return value
        class Interface:
            @property
            def Toggle(self):
                return provider('resolve.Toggle',self.invoke)
            def invoke(self):
                assert locked and not invoked
                invoked.append(True)
                trace('toggle '+tag)
                if fault=='uncertain': raise RuntimeError('uncertain return')
        class Box:
            element_info=object()
            @property
            def iface_toggle(self):
                return provider('iface_toggle',Interface())
            def is_enabled(self):return provider('checkbox.enabled',True)
            def rectangle(self):
                return provider('rectangle',Obj(left=1,top=2,right=21,bottom=22,width=lambda:20,height=lambda:20))
            def get_toggle_state(self):return provider('state',int(not invoked))
        box=Box()
        cc=Obj(handle=7,is_enabled=lambda:provider('center.enabled',True),process_id=lambda:10,set_focus=lambda:None)
        nt.nt_windows=lambda p:provider('windows',[])
        nt.control_center=lambda:cc
        gui.GetForegroundWindow=lambda:provider('foreground',7)
        py.Desktop=lambda **kw:Obj(from_point=lambda *a:provider('point',box))
        @contextmanager
        def guard(acct,run,candidate,expires):
            nonlocal locked
            assert acct==h.ACC and run==ns['EVIDENCE']['run'] and candidate is box and expires==ns['EXPIRES']
            provider('enter')
            locked=True
            try: yield fault!='denied'
            finally: locked=False
        if fault!='missing': nt.flat_off_interlock=guard
        if fault=='commit':
            original_check=ns['check_cal_click']
            def arrival(*args):
                result=original_check(*args)
                if locked: change('late')
                return result
            ns['check_cal_click']=arrival
        def row():
            return ns['Row'](0,h.ACC,'FastEval50K','MNQ MAR27',not invoked)
        grid=Obj(tab=Obj(is_selected=lambda:provider('tab',True)),
                 move=lambda p:provider('move',0),indices=lambda:[0],read=lambda i:provider('row',(row(),box)),
                 check=lambda *a:provider('grid.check'))
        def audit(*a):
            provider('audit')
            return grid,({0:row(),1:ns['Row'](1,h.ACC,'VORB Open','MNQ MAR27',False)},{},271,None)
        ns['audit']=audit
        def view():
            provider('account')
            return {k:{'rows':v} for k,v in account([],[],pos=changed and mutation=='position').items()}
        ns['account_view']=view
        clock=time.time
        time.time=lambda:ns['EXPIRES'] if changed and mutation=='expiry' else clock()
        try:
            ns['_run']()
        except Exception:
            if expected: raise
        else:
            assert expected,(fault,events,mutation,inject)
        finally:
            time.time=clock
        assert bool(invoked)==(expected and ns['FLAT_MODE']=='interlocked' or fault=='uncertain'),(fault,events,mutation)
        return events

    if not fault:
        actual=ns["switch"]
        def observed(*a):
            try: return actual(*a)
            except Exception:
                import traceback
                traceback.print_exc()
                raise
        ns["switch"]=observed
    if fault=='providers':
        # Record the entire path up to the last provider, without mutating the desktop.
        with redirect_stdout(io.StringIO()):
            calls=run(1,'expiry',False)
            # Last account call is the final provider before the independent SQLite and file checks.
            for i in range(1,80):
                calls=run(i,'late',False)
                assert len(calls)>=i
                path('log').write_bytes(original)
                os.utime(path('log'),ns=(mtime,mtime))
                if calls[i-1]=='account' and calls[:i].count('account')==2: break
            assert 'resolve.Toggle' in calls[:i] and 'foreground' in calls[:i]
            for j in range(1,i+1):
                run(j,'position',False)
                run(j,'expiry',False)
        trace('provider vetoes '+str(i*3)+' '+str(calls[:i]))
        raise RuntimeError('all injected changes vetoed')
    if fault.startswith('final-'):
        run(35,fault[6:],False)
        raise RuntimeError('final state rejected')
    run()
