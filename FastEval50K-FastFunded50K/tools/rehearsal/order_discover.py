# timeout=240
# Read-only discovery (15 Dec 2026, before the owner-approved manual order test): the Orders, Positions, Executions and Accounts
# column headers; the Control Center's New menu; then the controls of the "Basic Entry" (or "Order Ticket") window opened from New
# and closed again through its own WindowPattern. Nothing that submits, cancels or closes an order is clicked.
import re, sys, time
sys.path.insert(0, r"C:\ats")
import ntui
from pywinauto.keyboard import send_keys
from pywinauto.controls.uiawrapper import UIAWrapper
from pywinauto.uia_element_info import UIAElementInfo
m = lambda t: re.sub(r"DEMO\d+", "DEMO", t or "")
w = lambda e: UIAWrapper(UIAElementInfo(e))
cc = ntui.control_center(); cc.set_focus(); time.sleep(0.4)
pid = ntui.nt_pid()

def columns(tabname):
    tab = [t for t in cc.descendants(control_type="TabItem") if (t.element_info.name or "").split(" (")[0].split(" -")[0] == tabname]
    if not tab:
        print(tabname, "tab not found"); return
    tab[0].select(); time.sleep(1.0)
    g = [g for g in cc.descendants(control_type="DataGrid") if g.is_visible()]
    if not g:
        print(tabname, "no grid"); return
    h = g[0].iface_table.GetCurrentColumnHeaders()
    print(tabname, "columns:", [m(w(h.GetElement(i)).element_info.name or "") for i in range(h.Length)], "| rows", g[0].iface_grid.CurrentRowCount, flush=True)

for t in ("Orders", "Positions", "Executions", "Accounts"):
    columns(t)

before = {ntui.handle(x) for x in ntui.nt_windows(pid)}
new = [x for x in cc.descendants(control_type="MenuItem") if (x.element_info.name or "") == "New"]
names = []
if new:
    try:
        new[0].iface_expand_collapse.Expand(); time.sleep(1.0)
        sub = new[0].descendants(control_type="MenuItem")
        if not sub:
            sub = [x for win in ntui.nt_windows(pid) if ntui.handle(win) not in before for x in win.descendants(control_type="MenuItem")]
        names = [m(x.element_info.name) for x in sub]
        print("New menu:", names[:45], flush=True)
    finally:
        send_keys("{ESC}"); time.sleep(0.4); send_keys("{ESC}"); time.sleep(0.4)
target = next((n for n in ("Basic Entry", "Order Ticket") if n in names), None)
print("entry window to inspect:", target, flush=True)
if target:
    before = {ntui.handle(x) for x in ntui.nt_windows(pid)}
    ntui.click_menu_path(cc, ["New", target])
    time.sleep(2.5)
    wins = [x for x in ntui.nt_windows(pid) if ntui.handle(x) not in before and x.is_visible()]
    print("new windows:", [m(x.window_text()) for x in wins], flush=True)
    for win in wins[:1]:
        try:
            seen = 0
            for d in win.descendants():
                ei = d.element_info
                ct = ei.control_type
                if ct in ("Edit", "ComboBox", "Button", "Text", "CheckBox", "RadioButton", "Spinner", "List", "ListItem", "Custom"):
                    nm = m(ei.name)[:40]
                    if ct == "Text" and not nm:
                        continue
                    val = ""
                    try:
                        if ct in ("Edit", "ComboBox"):
                            val = m(d.iface_value.CurrentValue)[:30]
                    except Exception:
                        pass
                    r = ei.rectangle
                    print("  %-12s name=%r aid=%r cls=%r val=%r enabled=%s at=(%d,%d,%dx%d)" % (ct, nm, (ei.automation_id or "")[:30], (ei.class_name or "")[:24], val, d.is_enabled(), r.left, r.top, r.width(), r.height()), flush=True)
                    seen += 1
                    if seen >= 120:
                        break
        finally:
            try:
                win.iface_window.Close()
                time.sleep(1.5)
            except Exception as exc:
                print("close via WindowPattern failed:", type(exc).__name__, flush=True)
    left = [m(x.window_text()) for x in ntui.nt_windows(pid) if ntui.handle(x) not in before and x.is_visible()]
    print("windows left open:", left, flush=True)
st = [t for t in cc.descendants(control_type="TabItem") if (t.element_info.name or "").startswith("Strategies")]
if st:
    st[0].select()
print("done")
