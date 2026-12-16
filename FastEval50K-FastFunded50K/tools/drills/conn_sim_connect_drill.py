# timeout=90
import sys, time
sys.path.insert(0, r"C:\ats")
import ntui
from pywinauto import Desktop
from pywinauto.keyboard import send_keys

def main():
    pid = ntui.nt_pid()
    cc = ntui.control_center()
    cc.set_focus()
    time.sleep(0.5)
    top, = [m for m in cc.descendants(control_type="MenuItem") if m.element_info.name == "Connections"]
    top.click_input()
    time.sleep(1.2)
    sim, = [m for w in Desktop(backend="uia").windows(process=pid)
            for m in w.descendants(control_type="MenuItem") if m.element_info.name == "Simulation"]
    buttons = [k for k in sim.children() if k.element_info.name == "disconnect"]
    if buttons:
        button, = buttons
        if button.element_info.control_type != "Button" or not button.is_visible() or not button.is_enabled():
            return 2
    if buttons:
        send_keys("{ESC}{ESC}")
        print("ACTION=already_connected")
    elif sim.is_visible() and sim.is_enabled():
        sim.click_input()
        time.sleep(6)
        print("ACTION=connect_clicked")
    else:
        return 2
    return 0

try:
    sys.exit(main())
except Exception:
    print("Simulation menu unresolved")
    sys.exit(2)
