# timeout=240
"""Open a fresh, identified Analyzer and inspect only its FastEval menu."""
import sys
import time
sys.path.insert(0, r"C:\ats")
import ntui
import win32gui as gui


def need(ok):
    if not ok:
        raise RuntimeError('unverified Analyzer, menu or dialog state')


def rid(w):
    result = tuple(w.element_info.runtime_id)
    need(result and w.process_id()==pid)
    return result


def identity(w):
    return rid(w),w.window_text(),gui.GetWindow(w.handle,4)


def analyzer(w):
    need(w.window_text()=='Strategy Analyzer' and w.is_enabled() and w.is_visible()
         and w.element_info.control_type=='Window' and not w.iface_window.CurrentIsModal
         and gui.GetWindow(w.handle,4) in (0,cc.handle))
    marker, = [c for c in w.descendants() if c.element_info.automation_id==
               'StrategyAnalyzerTabPropertiesPropertyGridEditorBacktestType' and c.is_visible()]
    return rid(marker)


def census():
    windows = [w for w in ntui.nt_windows(pid) if w.is_visible()]
    ws = {w.handle:w for w in windows}
    need(len(windows)==len(ws) and cc.handle in ws and cc.is_enabled()
         and rid(ws[cc.handle])==rid(cc) and rid(ntui.control_center())==rid(cc))
    for w in windows:
        need(w.handle and w.process_id()==pid and w.element_info.class_name!='#32770'
             and w.window_text() not in ('Confirmation','Order Confirmation','Strategies',
                'Warning','Error','Information','NinjaTrader','Rollover Notification'))
        if w.element_info.control_type=='Window':
            need(not w.iface_window.CurrentIsModal)
        if w.window_text().startswith('Strategy Analyzer'):
            analyzer(w)
    return ws


def check(focus, popups=()):
    ws = census()
    need(set(ws)==set(base)|{w.handle for w in popups})
    need(all(identity(ws[h])==key for h,key in base.items()))
    for w in popups:
        actual = ws[w.handle]
        need(rid(actual)==rid(w) and actual.is_enabled() and not actual.window_text()
             and actual.element_info.control_type in ('Menu','Pane')
             and gui.GetWindow(w.handle,4)==focus.handle)
    if focus:
        need(focus.is_enabled() and gui.GetForegroundWindow()==focus.handle)
    return ws


def focus(w):
    check(None)
    gui.SetForegroundWindow(w.handle)
    time.sleep(.5)
    check(w)


def item(parent, name):
    command, = [m for m in parent.descendants(control_type='MenuItem')
                if m.element_info.name==name and m.is_visible() and m.is_enabled()]
    rid(command)
    return command


def expand(owner, lookup, parents=()):
    control = lookup()
    saved = rid(control)
    action = control.iface_expand_collapse.Expand
    need(saved==rid(lookup()))
    check(owner,parents)
    action()
    time.sleep(.8)
    ws = census()
    handle, = set(ws)-set(base)-{w.handle for w in parents}
    popup = ws[handle]
    check(owner,parents+(popup,))
    return popup


def picker():
    analyzer(sa)
    def labelled(c):
        if c.element_info.name=='Strategy':
            return True
        label = c.element_info.element.CurrentLabeledBy
        return bool(label and label.CurrentName=='Strategy')
    control, = [c for c in sa.descendants() if c.element_info.control_type in ('ComboBox','MenuItem')
                and c.is_visible() and c.is_enabled() and labelled(c)]
    return control


pid = ntui.nt_pid()
cc = ntui.control_center()
original = census()
base = {h:identity(w) for h,w in original.items()}
old = {h:analyzer(w) for h,w in original.items() if w.window_text()=='Strategy Analyzer'}
for h,marker in old.items():
    w = original[h]
    focus(w)
    close = w.iface_window.Close
    need(analyzer(w)==marker)
    check(w)
    close()
    time.sleep(2)
    del base[h]
    check(None)

focus(cc)
menu = expand(cc,lambda:item(cc,'New'))
cmd = item(menu,'Strategy Analyzer')
invoke = cmd.iface_invoke.Invoke
need(rid(cmd)==rid(item(menu,'Strategy Analyzer')))
check(cc,(menu,))
invoke()
for _ in range(120):
    time.sleep(1)
    ws = census()
    added = set(ws)-set(base)
    if not added:
        check(None)
        continue
    h, = added
    sa = ws[h]
    need(h!=menu.handle and all(identity(ws[k])==v for k,v in base.items()))
    analyzer(sa)
    base[h] = identity(sa)
    break
else:
    raise RuntimeError('no fresh Analyzer')

focus(sa)
first = expand(sa,picker)
second = expand(sa,lambda:item(first,'FastEval'),(first,))
item(second,'FastEval50K')
check(sa,(first,second))
# Collapse only the menus we opened. Never dismiss a new window.
for lookup,popups in ((lambda:item(first,'FastEval'),(first,second)),(picker,(first,))):
    collapse = lookup().iface_expand_collapse.Collapse
    check(sa,popups)
    collapse()
    time.sleep(.5)
    check(sa,popups[:-1])
print('FOUND   FastEval50K')
print('PF PICKER OK')
