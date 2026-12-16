# timeout=120
# Read-only discovery for the failure drills (15 Dec 2026): the Orders tab's column headers and the names in the Control
# Center's Connections menu. Clicks nothing that acts: the menu is expanded, read and closed with Escape; the Strategies tab is
# selected again at the end.
import re, sys, time
sys.path.insert(0, r"C:\ats")
import ntui
from pywinauto.controls.uiawrapper import UIAWrapper
from pywinauto.uia_element_info import UIAElementInfo
from pywinauto.keyboard import send_keys
m = lambda t: re.sub(r"DEMO\d+", "DEMO", t or "")
w = lambda e: UIAWrapper(UIAElementInfo(e))
cc = ntui.control_center(); cc.set_focus(); time.sleep(0.4)
tab = [t for t in cc.descendants(control_type="TabItem") if (t.element_info.name or "").split(" (")[0].split(" -")[0] == "Orders"]
if tab:
    tab[0].select(); time.sleep(1.2)
    g = [g for g in cc.descendants(control_type="DataGrid") if g.is_visible()]
    if g:
        h = g[0].iface_table.GetCurrentColumnHeaders()
        print("Orders columns:", [m(w(h.GetElement(i)).element_info.name or "") for i in range(h.Length)])
        print("Orders rows:", g[0].iface_grid.CurrentRowCount)
    else: print("Orders: no grid")
else: print("Orders tab not found")
items = [x for x in cc.descendants(control_type="MenuItem") if (x.element_info.name or "") in ("Connections", "Connection")]
print("menu items named Connections:", len(items), "| top menu items:", [m(x.element_info.name) for x in cc.descendants(control_type="MenuItem")][:12])
if items:
    try:
        items[0].iface_expand_collapse.Expand(); time.sleep(1.0)
        sub = [m(x.element_info.name) for x in items[0].descendants(control_type="MenuItem")]
        if not sub:
            pid = ntui.nt_pid(); sub = [m(x.element_info.name) for win in ntui.nt_windows(pid) for x in win.descendants(control_type="MenuItem")][:30]
        print("Connections menu:", sub)
    finally:
        send_keys("{ESC}"); time.sleep(0.3); send_keys("{ESC}"); time.sleep(0.3)
st = [t for t in cc.descendants(control_type="TabItem") if (t.element_info.name or "").startswith("Strategies")]
if st: st[0].select()
print("done")
