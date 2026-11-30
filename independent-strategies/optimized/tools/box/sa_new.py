"""Strategy Analyzer automation (pywinauto/UIA) for NinjaTrader 8.1. Imported by job scripts from C:\\ats."""
import time

from pywinauto.keyboard import send_keys

import ntui


def get_sa(pid=None):
    for w in ntui.nt_windows(pid):
        if w.window_text().startswith("Strategy Analyzer"):
            return w
    raise RuntimeError("Strategy Analyzer window not found")


_PANEL = {}   # window handle -> its Settings pane, reused while it is still that pane (finding it takes 0.5 s; 2026-11-29)


def settings_panel(sa):
    try:
        h = sa.handle
    except Exception:
        h = None
    c = _PANEL.get(h) if h else None
    if c is not None:
        try:
            if c.element_info.name == "Settings" and c.element_info.class_name == "ContentPane" and c.is_visible():
                return c
        except Exception:
            pass
        _PANEL.pop(h, None)
    for c in sa.descendants(control_type="Custom"):
        if c.element_info.name == "Settings" and c.element_info.class_name == "ContentPane":
            if h:
                _PANEL[h] = c
            return c
    return sa


def expand_settings(sa):
    """Open every collapsed category of the settings list (Group/Expander with automation id "root"). The editors of a
    collapsed category do not exist for UI Automation, so by_id() cannot find them and strategy_params() misses them.
    Seen 2026-11-29: "Historical fill processing", "Order handling" and "Order properties" were collapsed in the Analyzer
    that an install had reopened, and every run failed on the fill-resolution editor. Returns the names it opened."""
    panel = settings_panel(sa)
    opened = []
    try:
        from pywinauto.controls.uiawrapper import UIAWrapper
        from pywinauto.uia_defines import IUIA
        from pywinauto.uia_element_info import UIAElementInfo
        if not _UIA:
            _UIA.append(IUIA().iuia)
        arr = panel.element_info.element.FindAll(4, _UIA[0].CreatePropertyCondition(30011, "root"))
        elems = [UIAWrapper(UIAElementInfo(arr.GetElement(k))) for k in range(arr.Length)]
    except Exception:
        elems = panel.descendants(control_type="Group")
    for el in elems:
        i = el.element_info
        if i.class_name != "Expander" or (i.automation_id or "") != "root":
            continue
        try:
            if int(el.iface_expand_collapse.CurrentExpandCollapseState) != 0:
                continue
            el.iface_expand_collapse.Expand()
            opened.append(i.name or "")
        except Exception:
            continue
    if opened:
        time.sleep(0.8)
    return opened


def selector(sa):
    try:
        el = _native(sa.element_info.element, "NinjaScriptSelector", True)
        if el is not None:
            return el
    except Exception:
        pass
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
        if visible():
            return True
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


TRACE = []   # what select_strategy tried last time: (method, rectangle, strategy shown afterwards)
EXPANDED = []   # categories of the settings list that select_strategy found collapsed and opened last time


_FOLDER_OF = {}     # strategy name -> the menu folder it sits in (a class of a sub-namespace sits in a folder of that name)


def _uia():
    if not _UIA:
        from pywinauto.uia_defines import IUIA
        _UIA.append(IUIA().iuia)
    return _UIA[0]


def _wrap(e):
    from pywinauto.controls.uiawrapper import UIAWrapper
    from pywinauto.uia_element_info import UIAElementInfo
    return UIAWrapper(UIAElementInfo(e))


def _menu_item(root, name):
    """The MenuItem called `name` below `root` (native search, 0.2 s); None when there is none."""
    u = _uia()
    c = u.CreateAndCondition(u.CreatePropertyCondition(30003, 50011), u.CreatePropertyCondition(30005, name))   # MenuItem, Name
    e = root.element_info.element.FindFirst(4, c)
    return _wrap(e) if e else None


def _folders(top):
    """The folders among the first-level items of the strategy menu (items that can expand), by native search."""
    u = _uia()
    arr = top.element_info.element.FindAll(2, u.CreateAndCondition(u.CreatePropertyCondition(30003, 50011), u.CreatePropertyCondition(30028, True)))
    return [_wrap(arr.GetElement(k)) for k in range(arr.Length)]


def _open_and_find(sa, name):
    """Open the strategy menu and return the item called `name` (None when it is not listed). Classes of a sub-namespace sit in a folder
    submenu of that name (the optimized copies and the replicas do): the folder a class was found in is remembered, so later
    selections open that folder first. A class switch took 10-20 s walking 500 items; 2026-11-29."""
    sel = selector(sa)
    top = sel.descendants(control_type="MenuItem")[0]
    top.click_input()
    time.sleep(0.9)
    target = None
    try:
        target = _menu_item(top, name)
    except Exception:
        target = None
    if target is None:
        try:
            folders = _folders(top)
        except Exception:
            folders = []
        known = _FOLDER_OF.get(name)
        folders.sort(key=lambda f: 0 if f.element_info.name == known else 1)
        for f in folders:
            try:
                f.iface_expand_collapse.Expand()
            except Exception:
                continue
            for _ in range(8):
                time.sleep(0.15)
                try:
                    target = _menu_item(f, name)
                except Exception:
                    target = None
                if target is not None:
                    break
            if target is not None:
                _FOLDER_OF[name] = f.element_info.name
                break
            try:
                f.iface_expand_collapse.Collapse()
            except Exception:
                pass
    if target is None:
        # the earlier, slow way (a walk through every item and every folder)
        for _ in range(2):
            for el in top.descendants(control_type="MenuItem"):
                if el.element_info.name == name:
                    target = el
                    break
            if target:
                break
            time.sleep(0.7)
        if target is None:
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
    return target


def list_strategies(sa):
    """Names in the strategy menu: its first-level items and the items of every first-level folder. Nothing is chosen;
    the menu is closed again. (Used by an install to confirm that new classes are listed without clicking through them.)"""
    if not scroll_settings_top(sa):
        raise RuntimeError("could not scroll the strategy selector into view")
    sel = selector(sa)
    top = sel.descendants(control_type="MenuItem")[0]
    top.click_input()
    time.sleep(1.2)
    names = set()
    for _ in range(3):
        names |= {el.element_info.name for el in top.descendants(control_type="MenuItem") if el.element_info.name}
        if len(names) > 1:
            break
        time.sleep(0.7)
    folders = 0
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
        names |= {el.element_info.name for el in f.descendants(control_type="MenuItem") if el.element_info.name}
        folders += 1
        try:
            f.iface_expand_collapse.Collapse()
        except Exception:
            pass
        time.sleep(0.2)
    send_keys("{ESC}")
    time.sleep(0.6)
    return names, folders


def select_strategy(sa, name, pid=None):
    """Choose `name` in the strategy menu and confirm that the Analyzer shows it. A click that lands beside the item
    leaves the previous strategy selected, so up to four ways of choosing it are tried in turn (the usual one first):
    the click / off-screen invoke, UI Automation Invoke, SelectionItem.Select, keyboard focus + Enter (2026-11-28)."""
    del TRACE[:]
    # the usual case in a queue: the class is already selected. Reading the selector needs no scrolling (its rows exist
    # whatever the scroll position); scrolling to the top took 6-8 s of every run (2026-11-29).
    try:
        if current_strategy(sa) == name:
            EXPANDED[:] = expand_settings(sa)
            return True
    except Exception:
        pass
    if not scroll_settings_top(sa):
        raise RuntimeError("could not scroll the strategy selector into view")
    if current_strategy(sa) == name:
        EXPANDED[:] = expand_settings(sa)
        return True
    got = None
    for method in ("auto", "invoke", "select", "keys"):
        target = _open_and_find(sa, name)
        if target is None:
            # the menu may have been left open by a failed attempt, so that the click above closed it: once more
            send_keys("{ESC}")
            time.sleep(0.6)
            target = _open_and_find(sa, name)
        if target is None:
            send_keys("{ESC}")
            raise RuntimeError(f"strategy not in picker: {name}")
        try:
            target.iface_scroll_item.ScrollIntoView()
            time.sleep(0.4)
        except Exception:
            pass
        r = target.element_info.rectangle
        how = method
        try:
            if method == "auto":
                if r.top < 0 or r.bottom > 900 or r.width() <= 0:
                    how = "auto:invoke"
                    try:
                        target.invoke()
                    except Exception:
                        target.select()
                else:
                    how = "auto:click"
                    target.click_input()
            elif method == "invoke":
                target.invoke()
            elif method == "select":
                target.select()
            else:
                target.set_focus()
                time.sleep(0.3)
                send_keys("{ENTER}")
        except Exception as e:
            how += " raised " + repr(e)[:80]
        t0 = time.time()
        while time.time() - t0 < 3.0:               # until the Analyzer shows it (it took 2 s fixed before)
            time.sleep(0.3)
            got = current_strategy(sa)
            if got == name:
                break
        time.sleep(0.8)                              # the settings of the new class are built
        TRACE.append((how, (r.left, r.top, r.right, r.bottom), got))
        if got == name:
            EXPANDED[:] = expand_settings(sa)
            return True
        send_keys("{ESC}")
        time.sleep(0.6)
    raise RuntimeError(f"selected {got!r}, wanted {name!r} after {[x[0] for x in TRACE]}")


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


def run(sa, timeout=3600, poll=0.5, started=None):
    """Click Run and wait until the Run button (hidden while a backtest runs) is visible again. `started`: says that the run has
    left a trace (its trade export), for runs shorter than the polling step (they waited the full 8 s until 2026-11-30)."""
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
        if started is not None and started():
            time.sleep(0.6)                          # the export is being written; the button may still hide for a moment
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

_UIA = []


def _native(root, suffix, exact):
    """First element below `root` whose automation id equals (exact) or ends with `suffix`, by UI Automation's own search
    (0.1-0.2 s; walking every element in Python took 0.6-1.1 s a lookup; 2026-11-29). None when there is none."""
    from pywinauto.controls.uiawrapper import UIAWrapper
    from pywinauto.uia_defines import IUIA
    from pywinauto.uia_element_info import UIAElementInfo
    if not _UIA:
        _UIA.append(IUIA().iuia)
    u = _UIA[0]
    if exact:
        e = root.FindFirst(4, u.CreatePropertyCondition(30011, suffix))      # 4: descendants; 30011: AutomationId
        return UIAWrapper(UIAElementInfo(e)) if e else None
    arr = root.FindAll(4, u.CreatePropertyConditionEx(30011, suffix, 2))     # 2: match a substring
    for k in range(arr.Length):
        e = arr.GetElement(k)
        if (e.CurrentAutomationId or "").endswith(suffix):
            return UIAWrapper(UIAElementInfo(e))
    return None


def by_id(sa, suffix, exact=False):
    for attempt in (0, 1):
        panel = settings_panel(sa)
        try:
            el = _native(panel.element_info.element, suffix, exact)
            if el is not None:
                return el
        except Exception:
            for el in panel.descendants():          # the slow way, when the native search is refused
                aid = el.element_info.automation_id or ""
                if (aid == suffix) if exact else aid.endswith(suffix):
                    return el
        if attempt or not expand_settings(sa):   # not there: a collapsed category hides its editors (2026-11-29)
            break
    raise RuntimeError(f"no editor with id ending {suffix!r}")


def all_ids(sa):
    """(automation id, element) of every editor of the settings list, in order. Native search first (2026-11-29)."""
    panel = settings_panel(sa)
    try:
        from pywinauto.controls.uiawrapper import UIAWrapper
        from pywinauto.uia_defines import IUIA
        from pywinauto.uia_element_info import UIAElementInfo
        if not _UIA:
            _UIA.append(IUIA().iuia)
        u = _UIA[0]
        c = u.CreateOrCondition(u.CreatePropertyConditionEx(30011, "PropertyGridEditor", 2),
                                u.CreateOrCondition(u.CreatePropertyCondition(30011, "PART_editor"), u.CreatePropertyCondition(30011, "textBox")))
        arr = panel.element_info.element.FindAll(4, c)
        out = []
        for k in range(arr.Length):
            e = arr.GetElement(k)
            aid = e.CurrentAutomationId or ""
            if "PropertyGridEditor" in aid or aid in ("PART_editor", "textBox"):
                out.append((aid, UIAWrapper(UIAElementInfo(e))))
        if out:
            return out
    except Exception:
        pass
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
    prev = get_value(box)
    box.set_focus()
    time.sleep(0.2)
    box.click_input()
    send_keys("^a")
    send_keys(symbol.replace(" ", "{SPACE}").replace("#", "{#}"), pause=0.03)
    time.sleep(0.5)
    send_keys("{ENTER}")
    t0 = time.time()                        # until the box shows another symbol (it took 1.5 s fixed before 2026-11-29)
    while time.time() - t0 < 4.0:
        time.sleep(0.3)
        try:
            if get_value(by_id(sa, "textBox", exact=True)) != prev:
                break
        except Exception:
            continue
    time.sleep(0.8)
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
