# timeout=60
import sys, time
sys.path.insert(0, r"C:\ats")
import ntui

def main():
    pid = ntui.nt_pid()
    def announcements():
        return [w for w in ntui.nt_windows(pid) if w.window_text() == "Announcement"]
    for w in announcements():
        known = [b for b in w.descendants(control_type="Button")
                 if b.element_info.name in ("Close", "OK", "Dismiss", "No Thanks", "Got it")]
        if len(known) == 1 and known[0].is_enabled() and known[0].is_visible():
            known[0].invoke()
            time.sleep(1)
    left = len(announcements())
    print("announcement remaining:", left)
    return 2 if left else 0

try:
    sys.exit(main())
except Exception:
    print("announcement unresolved")
    sys.exit(2)
