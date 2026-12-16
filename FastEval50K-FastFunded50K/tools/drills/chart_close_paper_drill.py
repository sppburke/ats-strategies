# timeout=120
"""Inventory by default. Recheck identity on the actual window before closing."""
import sys, time
sys.path.insert(0, r"C:\ats")
import ntui, sa as S
from pywinauto.keyboard import send_keys

TITLE = "__TITLE__"
MONTH = "__MONTH__"
ACTION = "__ACTION__"

def indicators(w):
    return [c for c in w.descendants(control_type="Window") if (c.window_text() or "").startswith("Indicators")]

def verify(w, root):
    if indicators(w):
        raise ValueError()
    w.set_focus()
    time.sleep(.8)
    send_keys("^i")
    time.sleep(3)
    ind, = indicators(w)
    try:
        box, = [b for b in ind.descendants(control_type="List") if b.element_info.automation_id == "lstBoxConfiguredItems"]
        li, = box.descendants(control_type="ListItem")
        labels = [x.element_info.name for x in li.descendants(control_type="Text") if x.element_info.name]
        name = labels[0] if labels else li.element_info.name
        if root == "paper":
            return name == "AtsRangeForecastLabel(0815 CT)"
        li.select()
        time.sleep(1.2)
        def read(field):
            el, = [x for x in ind.descendants() if (x.element_info.automation_id or "").endswith(
                ("PropertyGridEditor"+field, "PropertyGridEditorPDEX_"+field))]
            return S.get_value(el)
        return name.startswith("AtsOwnResultCapture") and read("CaptureRoot") == root and read("TestCaptures") is False
    finally:
        cancel, = [b for b in ind.descendants(control_type="Button")
                   if b.element_info.automation_id == "btnCancel" or b.element_info.name == "Cancel"]
        cancel.invoke()
        time.sleep(1)
        if indicators(w):
            raise ValueError()

def inventory(pid):
    expected = {(TITLE, "5 Minute"): "paper", **{("Chart - "+r+" "+MONTH, "1 Minute"): r for r in ("ES", "NQ")}}
    cands = []
    for w in ntui.nt_windows(pid):
        title = w.window_text() or ""
        if not title.startswith(("Chart - ES ", "Chart - NQ ")):
            continue
        interval, = [x.element_info.name for x in w.descendants(control_type="Text")
                     if x.element_info.automation_id == "textBlock" and (x.element_info.name or "").endswith(" Minute")]
        if ACTION == "paper_status" and interval != "5 Minute":
            continue
        cands.append((expected[title, interval], w))
    keys = [k for k, _ in cands]
    if len(keys) != len(set(keys)):
        raise ValueError()   # 16 Dec: duplicate charts are refused before any UI action (R150 F6: refuse multiple candidates)
    found = {}
    for key, w in cands:
        if not verify(w, key):
            raise ValueError()
        found[key] = w
    return found

def main():
    pid = ntui.nt_pid()
    found = inventory(pid)
    if ACTION not in ("inventory", "paper_status"):
        if ACTION not in ("paper", "ES", "NQ") or ACTION not in found:
            return 2
        w = found[ACTION]
        if not verify(w, ACTION):
            return 2
        w.close()
        time.sleep(3)
        found = inventory(pid)
        if ACTION in found:
            return 2
    print("INVENTORY paper=%d ES=%d NQ=%d" % tuple(int(k in found) for k in ("paper","ES","NQ")))
    return 0

try:
    sys.exit(main())
except Exception:
    print("chart identity unresolved")
    sys.exit(2)
