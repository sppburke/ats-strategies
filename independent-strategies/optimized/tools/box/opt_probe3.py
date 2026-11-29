# timeout=600
# Strategy Analyzer optimizer probe 3 (2026-11-28): in Optimize mode, read each parameter editor's text, set a small grid
# on two parameters, choose the AtsOptLog fitness, run, and report the run time and the log file's size and line count.
import os, shutil, sys, time
sys.stdout.reconfigure(errors="backslashreplace")
sys.path.insert(0, r"C:\ats")
import ntui, sa as S
from pywinauto.keyboard import send_keys
pid = ntui.nt_pid()
w = S.get_sa(pid)
bt = S.by_id(w, "StrategyAnalyzerTabPropertiesPropertyGridEditorBacktestType", exact=True)
print("mode:", S.get_value(bt))
def param_boxes():
    out = {}
    for aid, el in S.all_ids(w):
        if aid.startswith("ParameterPropertyGridEditorSRWD_"):
            prop = aid[len("ParameterPropertyGridEditorSRWD_"):].split("_", 1)[0]
            eds = [e for e in el.descendants(control_type="Edit")]
            out[prop] = (el, eds)
    return out
pb = param_boxes()
for prop, (el, eds) in pb.items():
    vals = []
    for e in eds:
        try: vals.append((e.element_info.automation_id, e.iface_value.CurrentValue))
        except Exception as ex: vals.append((e.element_info.automation_id, "<%s>" % type(ex).__name__))
    kids = [(c.element_info.control_type, c.element_info.class_name, c.element_info.automation_id, (c.element_info.name or "")[:30]) for c in el.descendants()]
    print("PARAM", prop, vals, "| children:", kids[:8])
def set_range(prop, text):
    el, eds = param_boxes()[prop]
    e = eds[0]
    try:
        e.set_focus(); time.sleep(0.15); e.iface_value.SetValue(text)
    except Exception as ex:
        print("  SetValue failed (%s); typing" % type(ex).__name__)
        e.click_input(); send_keys("^a"); send_keys(text, pause=0.01)
    time.sleep(0.15); send_keys("{TAB}"); time.sleep(0.4)
    el, eds = param_boxes()[prop]
    return eds[0].iface_value.CurrentValue
print("StopLossTicks ->", set_range("StopLossTicks", "20;60;20"))
print("TargetFactor ->", set_range("TargetFactor", "0.5;1;0.5"))
print("MaxLossDollars ->", set_range("MaxLossDollars", "100000;100000;1"))
fit = S.by_id(w, "StrategyBasePropertyGridEditorPDEX_OptimizationFitness")
print("fitness:", S.set_combo(fit, "AtsOptLog"))
print("optimizer:", S.get_value(S.by_id(w, "StrategyBasePropertyGridEditorPDEX_Optimizer")))
cur = r"C:\ats\opt\current"
shutil.rmtree(cur, ignore_errors=True); os.makedirs(cur)
shutil.rmtree(r"C:\ats\trades\current", ignore_errors=True)
t, hidden = S.run(w, timeout=500)
print("run seconds: %.1f hidden=%s" % (t, hidden))
time.sleep(1.5)
f = os.path.join(cur, "iterations.csv")
if os.path.exists(f):
    lines = open(f, encoding="utf-8", errors="replace").read().splitlines()
    print("iterations.csv:", os.path.getsize(f), "bytes,", len(lines), "lines")
    for ln in lines[:6]:
        p = ln.split("|")
        print("  ", p[0], "|", p[1], "|", p[2], "|", p[3][:160], "|", p[4], "|", p[5][:60], "|", p[7][:120])
else:
    print("no iterations.csv; errors:", open(r"C:\ats\opt\errors.txt").read()[-600:] if os.path.exists(r"C:\ats\opt\errors.txt") else "none")
