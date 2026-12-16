# v18 rehearsal copy (15 Dec 2026): MaxMicros 1, drill settings, explicit start balance; fill __START_BALANCE__, __DRILL_TIME__
# and __DRILL_SIDE__ first (empty DRILL_TIME for flat tests).
# timeout=180
# 2026-12-14: NinjaTrader runs with multi-provider mode off, so the local Sim101 does not exist in the platform; the simulated account
# of the "Simulation" connection (DEMO + digits) is used instead. Its exact name is read here and printed only as DEMO.
import os, re, sqlite3, sys
from pathlib import Path
def _demo():
    con = sqlite3.connect((Path(os.path.expanduser("~")) / "Documents" / "NinjaTrader 8" / "db" / "NinjaTrader.sqlite").resolve().as_uri() + "?mode=ro", uri=True, timeout=2)
    rows = [r for r in con.execute("SELECT Name, DisplayName FROM Accounts") if re.fullmatch(r"DEMO\d+", r[0] or "")]
    con.close()
    if len(rows) != 1 or rows[0][0] != rows[0][1]:
        sys.exit("STOP: exactly one demo account with an unchanged display name expected")
    return rows[0][0]
ACCOUNT = _demo()
class _Mask:
    def __init__(self, f): self._f = f
    def write(self, x): return self._f.write(x.replace(ACCOUNT, "DEMO") if isinstance(x, str) else x)
    def flush(self): return self._f.flush()
    def __getattr__(self, n): return getattr(self._f, n)
sys.stdout = _Mask(sys.stdout); sys.stderr = _Mask(sys.stderr)
# Save the verified New Strategy dialog as one disabled row. Standalone job.
import sys
import time

NAME = 'FastEval50K'
START_BALANCE = '__START_BALANCE__'   # the recorded final cash of the reconciled DEMO account (R93 5, R94 6)
DRILL_TIME = '__DRILL_TIME__'   # Chicago HH:mm of one primary-bar close, set before the run
DRILL_SIDE = '__DRILL_SIDE__'   # '1' long or '-1' short
CONFIG = [
    ('@instrument', 'MNQ 03-27'),
    ('@type', 'Minute'),
    ('BarsPeriodPropertyGridEditorPDEX_Value', '1'),
    ('BarsPeriodPropertyGridEditorPDEX_MarketDataType', 'Last'),
    ('StrategyBasePropertyGridEditorTradingHoursInstance', '<Use instrument settings>'),
    ('StrategyBasePropertyGridEditorIsStableSession', True),
    ('StrategyBasePropertyGridEditorRangeType', 'Days'),
    ('StrategyBasePropertyGridEditorDaysToLoad', '300'),
    ('StrategyBasePropertyGridEditorAccount', ACCOUNT),
    ('StrategyBasePropertyGridEditorStartBehavior', 'Wait until flat'),
    ('NinjaScriptBasePropertyGridEditorCalculate', 'On bar close'),
    ('NinjaScriptBasePropertyGridEditorMaximumBarsLookBack', 'TwoHundredFiftySix'),
    ('StrategyBasePropertyGridEditorBarsRequiredToTrade', '20'),
    ('StrategyBasePropertyGridEditorEntriesPerDirection', '1'),
    ('StrategyBasePropertyGridEditorEntryHandling', 'Unique entries'),
    ('StrategyBasePropertyGridEditorIsExitOnSessionCloseStrategy', True),
    ('StrategyBasePropertyGridEditorExitOnSessionCloseSeconds', '30'),
    ('StrategyBasePropertyGridEditorStopTargetHandling', 'Per entry execution'),
    ('PropertyGridEditorSlippage', '0'),
    ('StrategyBasePropertyGridEditorTimeInForce', 'GTC'),
    ('StrategyBasePropertyGridEditorSetOrderQuantity', 'Strategy'),
    ('PropertyGridEditorBacktestChain', False),
    ('PropertyGridEditorAccountStartBalance', START_BALANCE),
    ('PropertyGridEditorFloorOverride', '0'),
    ('PropertyGridEditorProfitTarget', '3000'),
    ('PropertyGridEditorTrailingDrawdown', '2000'),
    ('PropertyGridEditorFloorLock', '100'),
    ('PropertyGridEditorAbandonBelowRoom', '1000'),
    ('PropertyGridEditorDeadRoom', '60'),
    ('PropertyGridEditorNewAccountDelayMinutes', '30'),
    ('PropertyGridEditorMaxMicros', '1'),
    ('PropertyGridEditorCostPerMicro', '2'),
    ('PropertyGridEditorShareNight', '0.2'),
    ('PropertyGridEditorShareOpen', '0.3'),
    ('PropertyGridEditorShareMidday', '0.2'),
    # v11 rehearsal (R87 5, R86 7): one micro, drills only, fees unknown until the calibration trade. DRILL_TIME and DRILL_SIDE
    # are set at the top of this file before the run; DrillAccount is the exact DEMO name read from the database (never printed).
    ('PropertyGridEditorFunded', False),
    ('PropertyGridEditorFundedVersion', '10'),
    ('PropertyGridEditorDrillTimes', DRILL_TIME),
    ('PropertyGridEditorDrillSide', DRILL_SIDE),
    ('PropertyGridEditorDrillStopTicks', '40'),
    ('PropertyGridEditorDrillTargetTicks', '80'),
    ('PropertyGridEditorDrillHoldMinutes', '10'),
    ('PropertyGridEditorDrillAccount', ACCOUNT),
    ('PropertyGridEditorDrillOnly', True),
    ('PropertyGridEditorVerifiedRoundTurn', '-1'),
    ('PropertyGridEditorCashOnlyEntryPerMicro', '-1'),
]

sys.path.insert(0, r"C:\ats")
import ntui
import sa as S
from pywinauto import Desktop, mouse
from pywinauto.controls.uiawrapper import UIAWrapper
from pywinauto.uia_element_info import UIAElementInfo
from win32gui import GetForegroundWindow


EXPIRES = 0
from win32gui import GetForegroundWindow


def fresh():
    if time.time() >= EXPIRES:
        raise RuntimeError("expired setup")


def scope(w):
    fresh()
    windows = [x for x in ntui.nt_windows(pid) if x.is_visible()]
    if (GetForegroundWindow() != w.handle or not w.is_enabled()
            or [x.handle for x in windows if x.window_text() == "Strategies"] != [w.handle]):
        raise RuntimeError("unexpected editor or foreground")
    for x in windows:
        if x.handle == w.handle:
            continue
        if (x.element_info.class_name == "#32770" or x.window_text() in
                ("Order Confirmation","Warning","Confirmation","Error","Information")
                or x.iface_window.CurrentIsModal):
            raise RuntimeError("unexpected modal")
    fresh()


def scoped(el):
    scope(w)
    parent = el
    for _ in range(32):
        if parent is None:
            break
        if parent.element_info == w.element_info:
            if not el.is_enabled():
                break
            fresh()
            return el
        parent = parent.parent()
    raise RuntimeError("unscoped editor")

EXPECTED_FORM = (0, 0)
class Stop(RuntimeError):
    pass


def one(items, message):
    if len(items) != 1:
        raise Stop(message)
    return next(iter(items))   # sets too (found on the machine, 2026-12-14)


def within(element, target):
    """The element under the click point is the target itself or sits inside it (a button's caption is reported instead of the button)."""
    for _ in range(4):
        if element is None:
            return False
        if element.element_info == target.element_info:
            return True
        element = element.parent()
    return False


def label(element):
    return element.element_info.name or ""


def automation_id(element):
    return element.element_info.automation_id or ""


def wrap(element):
    return UIAWrapper(UIAElementInfo(element))


def visible_windows(pid):
    return {ntui.handle(window): window for window in ntui.nt_windows(pid) if window.is_visible()}


def normal_id(value):
    return value.replace("PDEX_", "")

def same_value(got, wanted):
    if got is None:
        return False
    if isinstance(wanted, bool):
        return str(got).casefold() == str(wanted).casefold()
    from decimal import Decimal, InvalidOperation
    try:
        return Decimal(str(got).replace(",", "")) == Decimal(str(wanted))
    except InvalidOperation:
        pass
    clean = lambda v: "".join(c for c in str(v).casefold() if c.isalnum())
    aliases = {"immediatelysubmit": "immediatesubmit", "twohundredfiftysix": "256"}
    a, b = clean(got), clean(wanted)
    if ":\\" in str(wanted):
        return str(got).strip().casefold() == wanted.casefold()
    return aliases.get(a, a) == aliases.get(b, b)

def matches(key, got, wanted):
    if key == "@instrument":
        return clean_instrument(got) == clean_instrument(wanted)
    if key == "StrategyBasePropertyGridEditorAccount":
        return got == wanted
    if key in ("PropertyGridEditorDrillTimes", "PropertyGridEditorDrillAccount"):
        return str(got) == str(wanted)   # R101 9.4: exact text (the generic comparison drops punctuation)
    return same_value(got, wanted)


def clean_instrument(value):
    value = " ".join(str(value).upper().split())
    return "MNQ 03-27" if value in {"MNQ MAR27", "MNQ 03-27"} else value


def verify_dialog(w, tree):
    selected = [item for item in tree.descendants(control_type="TreeItem")
                if any(label(child) == NAME for child in item.children())
                and item.iface_selection_item.CurrentIsSelected]
    one(selected, "FastEval50K selection could not be verified")
    edge = one([t for t in w.descendants(control_type="Text") if label(t) == "Properties"],
               "Properties pane missing or ambiguous").rectangle().left

    def editors(kind, aid):
        return [e for e in w.descendants(control_type=kind)
                if automation_id(e) == aid and e.rectangle().left > edge]

    def page(direction):
        bars = [e for e in editors("ScrollBar", "PART_VerticalScrollBar") if e.rectangle().height() > 50]
        if not bars:
            return False
        buttons = [b for b in bars[0].descendants(control_type="Button")
                   if automation_id(b) == direction and b.rectangle().height() > 0 and b.is_enabled()]
        if not buttons:
            return False
        # Same page buttons as the configuration job. Never use them outside this dialog.
        if GetForegroundWindow() != w.handle:
            raise Stop("New Strategy dialog lost foreground")
        scope(w)
        buttons[0].iface_invoke.Invoke()
        time.sleep(0.35)
        return True

    for _ in range(40):
        if not page("PageUp"):
            break
    instrument = one(editors("Edit", "textBox"), "instrument editor missing or ambiguous")
    interval_editors = editors("ComboBox", "PART_editor")
    if not interval_editors:
        raise Stop("bar-type editor missing")
    values = {"@instrument": clean_instrument(S.get_value(instrument)), "@type": S.get_value(interval_editors[0])}
    settings = {key: wanted for key, wanted in CONFIG if not key.startswith("@")}
    for _ in range(40):
        for element in w.descendants():
            aid = normal_id(automation_id(element))
            if "PropertyGridEditor" not in aid or element.rectangle().left <= edge or element.rectangle().height() <= 0:
                continue
            for key in settings.keys() - values.keys():
                if aid.endswith(normal_id(key)):
                    values[key] = S.get_value(element)
        if settings.keys() <= values.keys() or not page("PageDown"):
            break
    bad = [key for key, wanted in CONFIG if not matches(key, values.get(key), wanted)]
    if bad:
        raise Stop("visible pre-save settings missing or different: " + ", ".join(bad))


def verify_grid(cc):
    tab = one([t for t in cc.descendants(control_type="TabItem")
               if label(t) == "Strategies" or label(t).startswith("Strategies (")],
              "Strategies tab missing or ambiguous after save")
    if not tab.is_selected():
        tab.select()
        time.sleep(1)
    grid = one([g for g in cc.descendants(control_type="DataGrid") if g.is_visible()],
               "Strategies grid missing or ambiguous after save")
    scroll = grid.iface_scroll
    if scroll.CurrentVerticallyScrollable:
        scroll.SetScrollPercent(-1, 0)
        time.sleep(0.8)
        if scroll.CurrentVerticalScrollPercent != 0:
            raise Stop("Strategies grid did not scroll to the top")
    native = grid.iface_grid
    if native.CurrentRowCount != 271:
        raise Stop(f"expected 271 rows after save; grid reports {native.CurrentRowCount}")
    headers = grid.iface_table.GetCurrentColumnHeaders()
    if headers.Length != native.CurrentColumnCount:
        raise Stop("Strategies header and column counts differ")
    names = ["".join(c for c in label(wrap(headers.GetElement(i))).lower() if c.isalnum())
             for i in range(headers.Length)]

    def first_cell(choices):
        col = one([i for i, name in enumerate(names) if name in choices], "missing or ambiguous column: " + str(choices))
        cell = wrap(native.GetItem(0, col))
        if cell.iface_grid_item.CurrentRow != 0 or cell.iface_grid_item.CurrentColumn != col:
            raise Stop("top row cell coordinates changed")
        return cell

    def text_at(choices):
        cell = first_cell(choices)
        names = {label(t) for t in cell.descendants(control_type="Text") if label(t)}
        return one(names or {label(cell)}, "ambiguous text in top row")

    account = text_at({"accountname", "accountdisplayname"})
    strategy = text_at({"strategy", "strategyname"})
    instrument = clean_instrument(text_at({"instrument"}))
    cell = first_cell({"enabled", "enable"})
    boxes = [cell] if cell.element_info.control_type == "CheckBox" else cell.descendants(control_type="CheckBox")
    state = one(boxes, "Enabled checkbox missing or ambiguous in new top row").get_toggle_state()
    if (account, strategy, instrument, state) != (ACCOUNT, NAME, "MNQ 03-27", 0):
        raise Stop("top row is not confirmed as disabled DEMO / FastEval50K / MNQ 03-27")
    if not tab.is_selected() or (scroll.CurrentVerticallyScrollable and scroll.CurrentVerticalScrollPercent != 0):
        raise Stop("Strategies view changed during save read-back")
    print("Saved: top row DEMO / FastEval50K / MNQ 03-27, disabled | total grid rows 271", flush=True)


def run():
    global w, pid
    fresh()
    cc = ntui.control_center()
    pid = cc.process_id()
    before = visible_windows(pid)
    dialogs = [(w, tree) for w in before.values() if w.window_text() == "Strategies"
               for tree in w.descendants(control_type="Tree") if automation_id(tree) == "treeAvailableItems"]
    w, tree = one(dialogs, "New Strategy dialog missing or ambiguous")
    dialog_handle = w.handle
    if (pid, w.handle) != EXPECTED_FORM:
        raise Stop("different configuration form")
    scope(w)
    verify_dialog(w, tree)
    disabled = one([e for e in w.descendants(control_type="CheckBox")
                    if normal_id(automation_id(e)).endswith(("PropertyGridEditorIsEnabled","PropertyGridEditorEnabled"))
                    or label(e).strip().lower() == "enabled"], "Enabled checkbox not uniquely verified")
    if disabled.get_toggle_state() != 0:
        raise Stop("new row must be disabled")
    ok = one([button for button in w.descendants(control_type="Button") if automation_id(button) == "btnOk"],
             "New Strategy OK missing or ambiguous")
    rect = ok.rectangle()
    point = ((rect.left + rect.right) // 2, (rect.top + rect.bottom) // 2)
    if (rect.width() <= 3 or rect.height() <= 3 or not ok.is_enabled()
            or not within(Desktop(backend="uia").from_point(*point), ok)
            or GetForegroundWindow() != dialog_handle):
        raise Stop("New Strategy OK is unavailable at the click point")
    print("Clicking New Strategy OK once", flush=True)
    try:
        scoped(ok)
        if disabled.get_toggle_state() != 0:
            raise Stop("enabled state changed")
        scoped(ok).iface_invoke.Invoke()
    except Exception as exc:
        raise Stop("uncertain save, no further action") from exc

    deadline = time.monotonic() + 30
    last_read = "New Strategy dialog still visible"
    while time.monotonic() < deadline:
        now = visible_windows(pid)
        new = sorted({window.window_text() or "<untitled>" for handle, window in now.items() if handle not in before})
        if new:
            raise Stop(f"new NinjaTrader window(s) left open after OK: {new!r}; save unconfirmed")
        if dialog_handle not in now:
            try:
                verify_grid(cc)
                return
            except Exception as exc:
                last_read = str(exc) if isinstance(exc, Stop) else type(exc).__name__
        time.sleep(0.7)
    raise Stop("save unconfirmed after OK. Last read: " + last_read)


if __name__ == "__main__":
    try:
        run()
    except Exception as exc:
        message = str(exc) if isinstance(exc, Stop) else type(exc).__name__
        sys.exit("STOP: " + message)
