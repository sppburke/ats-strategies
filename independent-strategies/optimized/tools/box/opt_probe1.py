# timeout=240
# Strategy Analyzer UI probe for the optimizer mode (2026-11-28): lists every settings editor (automation id, control type,
# class, value) in the current mode, then looks for the "Backtest type" selector and lists its choices. Changes nothing.
import sys, time
sys.stdout.reconfigure(errors="backslashreplace")
sys.path.insert(0, r"C:\ats")
import ntui, sa as S
pid = ntui.nt_pid()
w = S.get_sa(pid)
print("window:", w.window_text())
print("strategy:", S.current_strategy(w))
for aid, el in S.all_ids(w):
    if "licen" in aid.lower():
        continue
    try:
        v = S.get_value(el)
    except Exception as e:
        v = "<%s>" % type(e).__name__
    i = el.element_info
    print("ID", aid, "|", i.control_type, "|", i.class_name, "|", repr(v)[:80])
# anything that mentions the backtest type, optimizer or fitness anywhere in the window
for el in w.descendants():
    i = el.element_info
    n = (i.name or "")
    a = (i.automation_id or "")
    if any(k in (n + " " + a).lower() for k in ("backtest", "optimiz", "walk", "fitness", "generation", "keep best")):
        print("HIT", i.control_type, "|", i.class_name, "|", a, "|", n[:80])
