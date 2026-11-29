# timeout=300
# Probe 5 (2026-11-28): the True/False/Optimize combos of switches in Optimize mode: state, items, ways to select.
import sys, time
sys.stdout.reconfigure(errors="backslashreplace")
sys.path.insert(0, r"C:\ats")
import ntui, sa as S, optrun
from pywinauto.keyboard import send_keys
pid = ntui.nt_pid()
w = S.get_sa(pid)
print("mode:", S.get_value(S.by_id(w, optrun.BT, exact=True)), "| strategy:", S.current_strategy(w))
nums, bools, others = optrun.editors(w)
print("numbers:", sorted(nums)); print("switches:", sorted(bools)); print("others:", sorted(others))
for k, el in bools.items():
    i = el.element_info
    r = i.rectangle
    print("SWITCH", repr(k), "|", i.control_type, i.class_name, "| rect", (r.left, r.top, r.right, r.bottom), "| visible", el.is_visible(), "| value", repr(S.get_value(el)))
k = sorted(bools)[0]
el = bools[k]
try:
    el.iface_scroll_item.ScrollIntoView(); time.sleep(0.4); print("scrolled into view")
except Exception as e:
    print("no ScrollIntoView:", type(e).__name__)
r = el.element_info.rectangle; print("rect now", (r.left, r.top, r.right, r.bottom))
try:
    el.set_focus()
except Exception as e:
    print("focus:", type(e).__name__)
el.expand(); time.sleep(1.0)
items = el.descendants(control_type="ListItem")
print("items after expand:", [[it.element_info.name] + [x.element_info.name for x in it.descendants(control_type="Text")] for it in items])
kids = [(c.element_info.control_type, c.element_info.class_name, c.element_info.name) for c in el.descendants()]
print("descendants:", kids[:20])
try:
    print("selection iface:", [s.element_info.name for s in el.iface_selection.GetCurrentSelection()] if hasattr(el, "iface_selection") else None)
except Exception as e:
    print("selection:", type(e).__name__, e)
# popup may be a separate top-level window
for x in ntui.nt_windows(pid):
    t = x.window_text()
    li = [c for c in x.descendants(control_type="ListItem")][:8]
    if li and not t.startswith("Strategy Analyzer"):
        print("popup window:", repr(t), [[c.element_info.name] + [y.element_info.name for y in c.descendants(control_type="Text")] for c in li])
try:
    el.collapse()
except Exception:
    pass
send_keys("{ESC}")
# enum editor
for aid, e2 in S.all_ids(w):
    if "BeTrail" in aid:
        i = e2.element_info
        print("ENUM id", aid, "|", i.control_type, i.class_name, "| value", repr(S.get_value(e2)), "| kids", [(c.element_info.control_type, c.element_info.class_name, c.element_info.automation_id) for c in e2.descendants()][:8])
