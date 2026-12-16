# timeout=240
# Close every Strategy Analyzer window (answering a close confirmation with Yes, a save prompt with No), open a fresh one
# from the Control Center, and list which of the wanted strategy names its strategy menu shows (nothing is run).
# 2026-12-14 FastFunded50K copy (only the one new class is required); from the 2026-12-09 copy for the per-future study's install (review R8); pf2: folders opened: also the 16 per-future classes (display name = class
# name); prints 'PF PICKER OK' only when all 16 are in the fresh Analyzer's strategy menu.
import sys
import time
sys.path.insert(0, r"C:\ats")
import ntui, sa as S
PF = ["FastFunded50K"]
WANT = ["VORB Open"]
def analyzer_windows(pid):
    return {w.handle: w for w in ntui.nt_windows(pid) if w.window_text().startswith("Strategy Analyzer")}


pid = ntui.nt_pid()
for w in analyzer_windows(pid).values():
    try:
        title = w.window_text()
        w.close()
        print("closed", title)
    except Exception as e:
        print("close failed:", e)
time.sleep(2)
for x in ntui.nt_windows(pid):
    try:
        bn = [b.element_info.name for b in x.descendants(control_type="Button")]
        tx = " ".join((t.element_info.name or "") for t in x.descendants(control_type="Text")).lower()
    except Exception:
        continue
    if "save" in tx and "No" in bn:
        [b for b in x.descendants(control_type="Button") if b.element_info.name == "No"][0].invoke(); print("save prompt: No")
    elif "Yes" in bn and "close" in tx:
        [b for b in x.descendants(control_type="Button") if b.element_info.name == "Yes"][0].invoke(); print("close prompt: Yes")
time.sleep(2)
remaining = list(analyzer_windows(pid).values())
print("analyzers left:", [w.window_text() for w in remaining])
if remaining:
    sys.exit("picker check failed: close every previous Analyzer before opening a new one")
before = {w.handle for w in ntui.nt_windows(pid)}
cc = ntui.control_center()
try:
    cc.restore()
except Exception:
    pass
cc.set_focus(); time.sleep(0.6)
ntui.click_menu_path(cc, ["New", "Strategy Analyzer"])
sa = None
for _ in range(120):   # 2026-12-07: the window took longer than 40 s to appear
    time.sleep(1)
    ws = analyzer_windows(pid)
    if len(ws) > 1:
        sys.exit("picker check failed: more than one Analyzer opened")
    for handle in ws.keys() - before:
        if handle:
            sa = ws[handle]
    if sa is not None:
        break
print("new analyzer:", sa.handle if sa is not None else None)
if sa is None:
    sys.exit(2)
try:
    sa.maximize()
except Exception:
    pass
time.sleep(4)
try:
    # 2026-12-09 16:0x fix: the first version read only the menu's first level, so every class inside a folder
    # (OrderFloxOptimized, PerFutureStudy, ...) showed MISSING (also on 2026-12-08). sa.list_strategies opens every
    # first-level folder and collects its items ("used by an install to confirm that new classes are listed").
    names, folders = S.list_strategies(sa)
    print("menu names:", len(names), "| folders opened:", folders)
    for n in WANT + PF:
        print(("FOUND   " if n in names else "MISSING ") + n)
    missing = [n for n in PF if n not in names]
    print("PF PICKER OK" if not missing else "PF PICKER MISSING %d" % len(missing))
    sys.exit(int(bool(missing)))
except Exception as e:
    print("picker check failed:", type(e).__name__, e)
    sys.exit(2)
