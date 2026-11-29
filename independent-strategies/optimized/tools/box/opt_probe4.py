# timeout=1500
# Strategy Analyzer optimizer probe 4 (2026-11-28): throughput on the long history and how to tell when an optimization
# has finished. OpenImpulse, NQ 12-26, 5-minute, 01/02/2019-11/25/2026, 5 stops x 4 target factors = 20 iterations.
# Every 2 s: state of the Run button (visible, enabled), other buttons, progress bars, log lines.
import os, shutil, sys, time
sys.stdout.reconfigure(errors="backslashreplace")
sys.path.insert(0, r"C:\ats")
import ntui, sa as S
from pywinauto.keyboard import send_keys
pid = ntui.nt_pid()
w = S.get_sa(pid)
bt = S.by_id(w, "StrategyAnalyzerTabPropertiesPropertyGridEditorBacktestType", exact=True)
if S.get_value(bt) != "Optimize":
    print("set mode:", S.set_combo(bt, "Optimize")); time.sleep(1.5); w = S.get_sa(pid)
def box(prop):
    for aid, el in S.all_ids(w):
        if aid.startswith("ParameterPropertyGridEditorSRWD_" + prop + "_"):
            return el.descendants(control_type="Edit")[0]
    raise RuntimeError("no editor for " + prop)
def set_range(prop, text):
    e = box(prop); e.set_focus(); time.sleep(0.1); e.iface_value.SetValue(text); time.sleep(0.1); send_keys("{TAB}"); time.sleep(0.3)
    return box(prop).iface_value.CurrentValue
print("instrument:", S.set_instrument(w, "NQ 12-26"))
el = S.by_id(w, "NinjaScriptBasePropertyGridEditorPDEX_From"); print("from:", S.set_date(el, "01/02/2019"))
el = S.by_id(w, "NinjaScriptBasePropertyGridEditorPDEX_To"); print("to:", S.set_date(el, "11/25/2026"))
print("StopLossTicks ->", set_range("StopLossTicks", "100;300;50"))
print("TargetFactor ->", set_range("TargetFactor", "0.25;1;0.25"))
print("MaxLossDollars ->", set_range("MaxLossDollars", "1000000;1000000;1"))
print("fitness:", S.set_combo(S.by_id(w, "StrategyBasePropertyGridEditorPDEX_OptimizationFitness"), "AtsOptLog"))
cur = r"C:\ats\opt\current"; f = os.path.join(cur, "iterations.csv")
shutil.rmtree(cur, ignore_errors=True); os.makedirs(cur)
shutil.rmtree(r"C:\ats\trades\current", ignore_errors=True)
def lines():
    try:
        with open(f, "rb") as fh: return fh.read().count(b"\n")
    except Exception: return 0
def state():
    out = []
    try:
        b = S.run_button(w); out.append("run vis=%s en=%s" % (b.is_visible(), b.is_enabled()))
    except Exception as e: out.append("run <%s>" % type(e).__name__)
    return " ".join(out)
def extras():
    out = []
    for b in w.descendants(control_type="Button"):
        i = b.element_info
        if i.automation_id in ("Run", "btnCancel") or (i.name or "") in ("Abort", "Cancel", "Run"):
            try: out.append((i.automation_id, i.name, b.is_visible(), b.is_enabled()))
            except Exception: out.append((i.automation_id, i.name, "?"))
    for p in w.descendants(control_type="ProgressBar"):
        try: out.append(("progress", p.element_info.automation_id, p.iface_range_value.CurrentValue, p.is_visible()))
        except Exception as e: out.append(("progress", p.element_info.automation_id, "<%s>" % type(e).__name__))
    return out
print("before:", state(), extras())
btn = S.run_button(w); t0 = time.time(); btn.click_input()
last = -1; quiet = 0; n = 0
while time.time() - t0 < 1300:
    time.sleep(2.0)
    n = lines(); st = state()
    print("%6.1f s lines=%d %s" % (time.time() - t0, n, st), extras() if int(time.time() - t0) % 20 < 2 else "", flush=True)
    quiet = quiet + 2 if n == last else 0
    last = n
    if n >= 20 and quiet >= 12:
        break
print("done: %.1f s, %d lines, %d bytes" % (time.time() - t0, n, os.path.getsize(f) if os.path.exists(f) else 0))
print("after:", state(), extras())
rows = [ln.split("|") for ln in open(f, encoding="utf-8", errors="replace").read().splitlines()]
for p in rows[:3]:
    print("  ", p[1], p[2], "| summary", p[4], "| days", p[7].count(";"), "| first", p[7][:60])
import collections
c = collections.Counter(p[3] for p in rows); print("distinct settings:", len(c), "max repeats:", max(c.values()))
