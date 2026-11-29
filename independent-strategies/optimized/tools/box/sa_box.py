"""Strategy Analyzer automation (pywinauto/UIA) for NinjaTrader 8.1. Imported by job scripts from C:\\ats."""
import time

from pywinauto.keyboard import send_keys

import ntui


def get_sa(pid=None):
    for w in ntui.nt_windows(pid):
        if w.window_text().startswith("Strategy Analyzer"):
            return w
    raise RuntimeError("Strategy Analyzer window not found")


def settings_panel(sa):
    for c in sa.descendants(control_type="Custom"):
        if c.element_info.name == "Settings" and c.element_info.class_name == "ContentPane":
            return c
    return sa


def selector(sa):
    for c in sa.descendants():
        if c.element_info.automation_id == "NinjaScriptSelector":
            return c
    raise RuntimeError("strategy selector not found")


def current_strategy(sa):
    sel = selector(sa)
    items = sel.descendants(control_type="MenuItem")
    return items[0].element_info.name if items else None


def scroll_settings_top(sa):
    """Scroll the settings property grid to its very top (the strategy selector lives there)."""
    panel = settings_panel(sa)
    pr = panel.element_info.rectangle

    def visible():
        r = selector(sa).element_info.rectangle
        return r.top >= pr.top + 40 and r.bottom <= pr.bottom - 40

    def scrollbar():
        for sb in panel.descendants(control_type="ScrollBar"):
            if sb.element_info.automation_id == "PART_VerticalScrollBar":
                return sb
        return None

    for _ in range(40):
        sb = scrollbar()
        ups = [b for b in (sb.descendants(control_type="Button") if sb else [])
               if b.element_info.automation_id in ("PageUp", "LineUp")]
        if not ups:
            break
        try:
            ups[0].invoke()
        except Exception:
            ups[0].click_input()
        time.sleep(0.15)
    if visible():
        return True
    for el in panel.descendants(control_type="ComboBox"):
        if el.element_info.automation_id.endswith("BacktestType"):
            try:
                el.set_focus()
                time.sleep(0.5)
            except Exception:
                pass
            break
    return visible()


def select_strategy(sa, name, pid=None):
    if not scroll_settings_top(sa):
        raise RuntimeError("could not scroll the strategy selector into view")
    if current_strategy(sa) == name:
        return True
    sel = selector(sa)
    top = sel.descendants(control_type="MenuItem")[0]
    top.click_input()
    time.sleep(1.0)
    target = None
    for _ in range(3):
        for el in top.descendants(control_type="MenuItem"):
            if el.element_info.name == name:
                target = el
                break
        if target:
            break
        time.sleep(0.7)
    if target is None:
        # Strategies installed from a vendor archive sit in a folder submenu (e.g. "NinjaBotAI"); expand each first-level
        # folder in turn and look for the name inside it (added 2026-11-27).
        for f in top.children():
            try:
                st = f.iface_expand_collapse.CurrentExpandCollapseState
            except Exception:
                continue
            if st == 3:
                continue
            try:
                f.iface_expand_collapse.Expand()
            except Exception:
                continue
            time.sleep(0.8)
            for el in f.descendants(control_type="MenuItem"):
                if el.element_info.name == name:
                    target = el
                    break
            if target:
                break
            try:
                f.iface_expand_collapse.Collapse()
            except Exception:
                pass
    if target is None:
        send_keys("{ESC}")
        raise RuntimeError(f"strategy not in picker: {name}")
    try:
        target.iface_scroll_item.ScrollIntoView()
        time.sleep(0.4)
    except Exception:
        pass
    r = target.element_info.rectangle
    if r.top < 0 or r.bottom > 900 or r.width() <= 0:
        try:
            target.invoke()
        except Exception:
            target.select()
    else:
        target.click_input()
    time.sleep(2.0)
    got = current_strategy(sa)
    if got != name:
        raise RuntimeError(f"selected {got!r}, wanted {name!r}")
    return True


def rows(sa):
    """Property grid rows of the settings panel: list of (label, editor, label_rect).
    A row's editor is the right-hand control on the same line as the label."""
    panel = settings_panel(sa)
    labels, editors = [], []
    for el in panel.descendants():
        i = el.element_info
        r = i.rectangle
        if r.width() <= 0 or r.height() <= 0:
            continue
        if i.control_type == "Text" and i.name and r.left < r.right:
            labels.append((i.name, el, r))
        elif i.control_type in ("Edit", "ComboBox", "CheckBox", "Custom") and i.class_name in (
                "TextBox", "ComboBox", "CheckBox", "XamMaskedEditor", "InstrumentSelector", "NinjaScriptSelector",
                "XamNumericEditor", "XamComboEditor", "SpinButton", "NumericTextBox", "IntegerUpDown", "DoubleUpDown"):
            editors.append((el, r))
    out = []
    for name, lab, lr in labels:
        cy = (lr.top + lr.bottom) / 2
        best = None
        for ed, er in editors:
            if er.left <= lr.right + 5:
                continue
            if er.top - 3 <= cy <= er.bottom + 3:
                if best is None or er.width() * er.height() < best[1].width() * best[1].height():
                    best = (ed, er)
        if best:
            out.append((name, best[0], lr))
    return out


def editor(sa, label):
    for name, ed, lr in rows(sa):
        if name == label:
            return ed
    raise RuntimeError(f"no row labelled {label!r}")


def type_into(ed, text, enter=False):
    ed.click_input()
    time.sleep(0.2)
    send_keys("^a")
    send_keys(text.replace("{", "{{}").replace("}", "{}}").replace("+", "{+}").replace("^", "{^}").replace("%", "{%}").replace("#", "{#}").replace(" ", "{SPACE}"), pause=0.01)
    time.sleep(0.2)
    send_keys("{ENTER}" if enter else "{TAB}")
    time.sleep(0.4)


def value_of(ed):
    i = ed.element_info
    try:
        if i.class_name == "CheckBox":
            return ed.get_toggle_state()
    except Exception:
        pass
    try:
        v = ed.iface_value.CurrentValue
        if v:
            return v
    except Exception:
        pass
    try:
        t = [x.element_info.name for x in ed.descendants(control_type="Text") if x.element_info.name]
        if t:
            return " ".join(t)
    except Exception:
        pass
    return i.name


def dump_rows(sa):
    for name, ed, lr in rows(sa):
        print(f"  {name[:34]:34} [{ed.element_info.class_name}] = {str(value_of(ed))[:60]!r}")


def summary(sa):
    """Read the Summary grid: {metric: (all, long, short)}."""
    cells = {}
    for el in sa.descendants(control_type="Custom"):
        aid = el.element_info.automation_id or ""
        if aid.startswith("RecordRow") and "_" in aid:
            row, col = aid[len("RecordRow"):].split("_", 1)
            cells.setdefault(int(row), {})[col] = el.element_info.name
    out = {}
    for r in sorted(cells):
        c = cells[r]
        if "Performance" in c:
            out[c["Performance"]] = (c.get("All trades"), c.get("Long trades"), c.get("Short trades"))
    return out


def run_button(sa):
    for b in sa.descendants(control_type="Button"):
        if b.element_info.automation_id == "Run":
            return b
    raise RuntimeError("Run button not found")


def run_visible(sa):
    try:
        b = run_button(sa)
        return b.element_info.rectangle.width() > 0 and b.is_visible()
    except Exception:
        return False


def wait_idle(sa, timeout=3600, poll=0.5):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if run_visible(sa):
            return True
        time.sleep(poll)
    return False


def run(sa, timeout=3600, poll=0.5):
    """Click Run and wait until the Run button (hidden while a backtest runs) is visible again."""
    if not wait_idle(sa, 600):
        raise RuntimeError("analyzer still busy before run")
    btn = run_button(sa)
    t0 = time.time()
    btn.click_input()
    hidden = False
    while time.time() - t0 < 8:
        if not run_visible(sa):
            hidden = True
            break
        time.sleep(0.1)
    while time.time() - t0 < timeout:
        if run_visible(sa):
            return time.time() - t0, hidden
        time.sleep(poll)
    # abort the runaway backtest so the next run can start
    for b in sa.descendants(control_type="Button"):
        if b.element_info.automation_id == "btnCancel" or (b.element_info.name or "") == "Abort":
            try:
                b.invoke()
            except Exception:
                try:
                    b.click_input()
                except Exception:
                    pass
    wait_idle(sa, 300)
    raise RuntimeError(f"backtest timed out after {timeout} s (aborted)")


# ---- settings by automation id (the ids end in the NinjaScript property name) ----

def by_id(sa, suffix, exact=False):
    panel = settings_panel(sa)
    for el in panel.descendants():
        aid = el.element_info.automation_id or ""
        if (aid == suffix) if exact else aid.endswith(suffix):
            return el
    raise RuntimeError(f"no editor with id ending {suffix!r}")


def all_ids(sa):
    panel = settings_panel(sa)
    out = []
    for el in panel.descendants():
        aid = el.element_info.automation_id or ""
        if "PropertyGridEditor" in aid or aid in ("PART_editor", "textBox"):
            out.append((aid, el))
    return out


def get_value(el):
    i = el.element_info
    if i.class_name == "CheckBox":
        try:
            return bool(el.get_toggle_state())
        except Exception:
            return None
    if i.control_type == "ComboBox":
        try:
            return el.selected_text()
        except Exception:
            pass
        try:
            t = [x.element_info.name for x in el.descendants(control_type="Text") if x.element_info.name]
            return t[0] if t else ""
        except Exception:
            return ""
    try:
        return el.iface_value.CurrentValue
    except Exception:
        return i.name


def set_text(el, value):
    value = str(value)
    try:
        el.set_focus()
    except Exception:
        pass
    time.sleep(0.15)
    try:
        el.iface_value.SetValue(value)
    except Exception:
        el.click_input()
        send_keys("^a")
        send_keys(value.replace(" ", "{SPACE}"), pause=0.01)
    time.sleep(0.15)
    send_keys("{TAB}")
    time.sleep(0.3)
    return get_value(el)


def set_check(el, on):
    try:
        el.set_focus()
    except Exception:
        pass
    cur = bool(el.get_toggle_state())
    if cur != bool(on):
        el.toggle()
        time.sleep(0.3)
    return bool(el.get_toggle_state())


def set_combo(el, text):
    try:
        el.set_focus()
    except Exception:
        pass
    if get_value(el) == text:
        return text
    el.expand()
    time.sleep(0.6)
    items = el.descendants(control_type="ListItem")
    hit = None
    for it in items:
        names = [it.element_info.name] + [x.element_info.name for x in it.descendants(control_type="Text")]
        if text in names:
            hit = it
            break
    if hit is None:
        names = [[it.element_info.name] + [x.element_info.name for x in it.descendants(control_type="Text")] for it in items]
        el.collapse()
        raise RuntimeError(f"combo has no item {text!r}: {names[:40]}")
    try:
        hit.select()
    except Exception:
        hit.click_input()
    time.sleep(0.4)
    try:
        el.collapse()
    except Exception:
        pass
    time.sleep(0.3)
    return get_value(el)


def set_date(el, mmddyyyy):
    try:
        el.set_focus()
    except Exception:
        pass
    time.sleep(0.15)
    try:
        el.iface_value.SetValue(mmddyyyy)
    except Exception:
        el.click_input()
        send_keys("{HOME}")
        send_keys(mmddyyyy.replace("/", ""), pause=0.02)
    time.sleep(0.2)
    send_keys("{TAB}")
    time.sleep(0.3)
    return get_value(el)


def set_instrument(sa, symbol):
    box = by_id(sa, "textBox", exact=True)
    box.set_focus()
    time.sleep(0.2)
    box.click_input()
    send_keys("^a")
    send_keys(symbol.replace(" ", "{SPACE}").replace("#", "{#}"), pause=0.03)
    time.sleep(0.8)
    send_keys("{ENTER}")
    time.sleep(1.5)
    return get_value(by_id(sa, "textBox", exact=True))


def set_instrument_list(sa, list_name):
    """Select a whole instrument list (basket test) through the instrument selector's dropdown."""
    isel = [c for c in settings_panel(sa).descendants() if c.element_info.automation_id == "InstrumentSelector"][0]
    isel.set_focus()
    time.sleep(0.4)
    mi = [m for m in isel.descendants(control_type="MenuItem") if m.element_info.automation_id == "instruments"][0]
    r = mi.element_info.rectangle
    mi.click_input(coords=(r.width() - 8, r.height() // 2))
    time.sleep(1.2)
    lst = [i for i in mi.descendants(control_type="MenuItem") if i.element_info.name == list_name]
    if not lst:
        send_keys("{ESC}")
        raise RuntimeError(f"instrument list {list_name!r} not found")
    lst[0].click_input()
    time.sleep(1.0)
    sel_all = [i for i in lst[0].descendants(control_type="MenuItem") if i.element_info.name == "Select All"]
    if not sel_all:
        send_keys("{ESC}")
        raise RuntimeError("Select All not found")
    sel_all[0].click_input()
    time.sleep(1.5)
    return get_value(by_id(sa, "textBox", exact=True))
