# timeout=300
# Strategy Analyzer UI probe 2 (2026-11-28): switch "Backtest type" to Optimization, list every editor (id, type, class,
# value) and, for the combos that belong to the optimizer, their choices; also every label row of the settings panel.
# Leaves the analyzer in Optimization mode (the next probe continues from there).
import sys, time
sys.stdout.reconfigure(errors="backslashreplace")
sys.path.insert(0, r"C:\ats")
import ntui, sa as S
pid = ntui.nt_pid()
w = S.get_sa(pid)
bt = S.by_id(w, "StrategyAnalyzerTabPropertiesPropertyGridEditorBacktestType", exact=True)
bt.expand(); time.sleep(0.6)
print("backtest types:", [it.element_info.name or [x.element_info.name for x in it.descendants(control_type="Text")] for it in bt.descendants(control_type="ListItem")])
bt.collapse(); time.sleep(0.3)
print("set:", S.set_combo(bt, "Optimization"))
time.sleep(2.0)
w = S.get_sa(pid)
for aid, el in S.all_ids(w):
    if "licen" in aid.lower():
        continue
    try:
        v = S.get_value(el)
    except Exception as e:
        v = "<%s>" % type(e).__name__
    i = el.element_info
    print("ID", aid, "|", i.control_type, "|", i.class_name, "|", repr(v)[:90])
    if i.control_type == "ComboBox" and any(k in aid for k in ("Optimiz", "Fitness", "TabProperties")) and "BacktestType" not in aid:
        try:
            el.expand(); time.sleep(0.5)
            names = []
            for it in el.descendants(control_type="ListItem"):
                n = it.element_info.name or ""
                t = [x.element_info.name for x in it.descendants(control_type="Text") if x.element_info.name]
                names.append(t[0] if t else n)
            el.collapse(); time.sleep(0.3)
            print("   choices:", names)
        except Exception as e:
            print("   choices: <%s>" % e)
print("--- label rows")
for name, ed, lr in S.rows(w):
    i = ed.element_info
    print("ROW", repr(name)[:50], "|", i.control_type, i.class_name, i.automation_id)
