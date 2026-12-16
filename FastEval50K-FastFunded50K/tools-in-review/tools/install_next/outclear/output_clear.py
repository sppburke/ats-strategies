# timeout=90
# Standalone Session Agent job. Require native UIA text and an owned context menu.
import sys, time
sys.path.insert(0, r"C:\ats")
import ntui, win32gui

def need(ok):
    if not ok:
        raise RuntimeError("Output window, editor, dialog or popup changed")

def visible():
    return {ntui.handle(w): w for w in ntui.nt_windows(pid) if w.is_visible()}

def rid(w):
    return tuple(w.element_info.runtime_id)

def check(popup=None, selected=True, foreground=True):
    ws = visible()
    need(set(ws) == set(baseline) | ({popup} if popup else set()))
    need(all(rid(ws[k])==r for k,r in baseline.items()) and output.is_enabled())
    for k,w in ws.items():
        need(w.element_info.class_name != "#32770" and w.window_text() not in
             ("Warning","Error","Order Confirmation","NinjaTrader","Strategies","Rollover Notification"))
        if w.element_info.control_type == "Window":
            need(not w.iface_window.CurrentIsModal)
    actual, = [t for t in output.descendants(control_type="TabItem")
               if t.element_info.name=="Output 1" and t.is_visible()]
    need(rid(actual)==rid(tab) and (not selected or actual.is_selected()))
    if selected:
        ed, = [e for e in output.descendants(control_type="Edit") if e.element_info.automation_id=="syntaxEditor"]
        need(ed.is_visible() and ed.is_enabled() and rid(ed)==editor_id)
    if popup:
        w = ws[popup]
        need(win32gui.GetWindow(popup,4)==handle and w.element_info.control_type in ("Pane","Menu")
             and not w.window_text() and w.is_enabled())
    if foreground: need(win32gui.GetForegroundWindow()==handle)
    if popup:
        return w

def capture():
    check()
    text = editor.iface_text.DocumentRange.GetText(-1)
    check()
    need(isinstance(text,str) and text==editor.iface_text.DocumentRange.GetText(-1))
    check()
    return text

pid = ntui.nt_pid()
ws = visible()
output, = [w for w in ws.values() if w.window_text().startswith("NinjaScript Output")]
handle = ntui.handle(output)
baseline = {k:rid(w) for k,w in ws.items()}
tab, = [t for t in output.descendants(control_type="TabItem")
        if t.element_info.name=="Output 1" and t.is_visible()]
need(output.is_enabled() and not any(w.iface_window.CurrentIsModal for w in ws.values()
                                    if w.element_info.control_type=="Window"))
check(selected=False, foreground=False)
win32gui.SetForegroundWindow(handle)
check(selected=False)
if not tab.is_selected():
    tab.iface_selection_item.Select()
    time.sleep(.5)
editor, = [e for e in output.descendants(control_type="Edit") if e.element_info.automation_id=="syntaxEditor"]
editor_id = rid(editor)
print("window handle:",handle)
from comtypes.gen.UIAutomationClient import IUIAutomationElement3
before = capture()
print("before clear: chars", len(before))
origin = editor.element_info.element.QueryInterface(IUIAutomationElement3)
check()
origin.ShowContextMenu()
time.sleep(.8)
popup, = set(visible())-set(baseline)
def clear_item():
    w = check(popup)
    item, = [m for m in w.descendants(control_type="MenuItem")
             if m.element_info.name=="Clear" and m.is_visible() and m.is_enabled()]
    return item
popup_id = rid(check(popup))
item = clear_item()
invoke = item.iface_invoke
need(rid(item)==rid(clear_item()))
need(rid(check(popup))==popup_id)
invoke.Invoke()
time.sleep(.8)
after = capture()
print("after clear: chars", len(after))
need(not after.strip())
print("OUTPUT CLEARED at", time.strftime("%H:%M:%S"))
