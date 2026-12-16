# timeout=1200
# DRILL COPY (drills/, 16 Dec 2026): rehearsal_fe/fp_1_configure_v18.py with # timeout on line 1 and optional hold/fee placeholders.
# Fill __START_BALANCE__, __DRILL_TIME__, __DRILL_SIDE__, __DRILL_HOLD__, __VERIFIED_RT__, __CASH_ONLY__ first.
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
# Configure one strategy in the New Strategy dialog ("Strategies" window), without pressing OK. Generated from
# newstrat_cfg_template.py: NAME and CONFIG are written in by the generator. Settings are applied in order, paging the
# property grid so each editor is realized first; then every property editor is read back and printed. FastEval50K has no license
# field; this copy (2026-12-14, from r63/fixed) never opens the license key file.
NAME = 'FastEval50K'
DESC = ""
START_BALANCE = '__START_BALANCE__'   # the recorded start= baseline of the reconciled DEMO format-9 record
DRILL_TIME = '__DRILL_TIME__'   # Chicago HH:mm of one primary-bar close, set before the run
DRILL_SIDE = '__DRILL_SIDE__'   # '1' long or '-1' short
DRILL_HOLD = '__DRILL_HOLD__'   # hold minutes (default '10')
VERIFIED_RT = '__VERIFIED_RT__' # verified round-turn USD fees or '-1'
CASH_ONLY = '__CASH_ONLY__'     # cash-only entry debit per micro or '-1'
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
    ('PropertyGridEditorDrillHoldMinutes', DRILL_HOLD),
    ('PropertyGridEditorDrillAccount', ACCOUNT),
    ('PropertyGridEditorDrillOnly', True),
    ('PropertyGridEditorVerifiedRoundTurn', VERIFIED_RT),
    ('PropertyGridEditorCashOnlyEntryPerMicro', CASH_ONLY),
]
import sys, time
sys.path.insert(0, r"C:\ats")
import ntui, sa as S
from pywinauto import Desktop
from pywinauto.keyboard import send_keys

# PBK 2026-12-05: the account list of the New Strategy dialog is virtualized (only about 40 items exist as list items), so an
# account further down is not found by sa.set_combo; fall back to keyboard text search on the focused combo and check the value.
_set_combo_orig = S.set_combo
def _set_combo(el, text):
    try:
        return _set_combo_orig(el, text)
    except RuntimeError as e:
        if "combo has no item" not in str(e):
            raise
    # scroll the open drop-down list page by page (UI Automation ScrollPattern) and look for the item each time
    el.expand(); time.sleep(0.6)
    sc = None
    for cand in [el] + list(el.descendants()):
        try:
            p = cand.iface_scroll
            if p.CurrentVerticallyScrollable:
                sc = p; break
        except Exception:
            pass
    if sc is None:
        try: el.collapse()
        except Exception: pass
        raise RuntimeError("no scrollable account list")
    for step in range(81):
        try: sc.SetScrollPercent(-1.0, min(100.0, step * 1.25))
        except Exception: pass
        time.sleep(0.2)
        for it in el.descendants(control_type="ListItem"):
            names = [it.element_info.name] + [x.element_info.name for x in it.descendants(control_type="Text")]
            if text in names:
                try: it.select()
                except Exception: it.click_input()
                time.sleep(0.5)
                try: el.collapse()
                except Exception: pass
                got = S.get_value(el)
                if got == text:
                    return got
                raise RuntimeError("item %r selected but the value reads %r" % (text, got))
    try: el.collapse()
    except Exception: pass
    raise RuntimeError("%r not found while scrolling the account list" % text)
S.set_combo = _set_combo
pid = ntui.nt_pid()
def dialog():
    for x in ntui.nt_windows(pid):
        if x.window_text() == "Strategies" and any(c.element_info.automation_id == "treeAvailableItems" for c in x.descendants(control_type="Tree")):
            return x
w = dialog()
if w is None:
    cc = ntui.control_center(); cc.set_focus(); time.sleep(0.5)
    tabs = [t for t in cc.descendants(control_type="TabItem") if (t.element_info.name or "").startswith("Strategies")]
    tabs[0].select(); time.sleep(1.0)
    g = [g for g in cc.descendants(control_type="DataGrid") if g.is_visible()][0]
    r = g.rectangle(); g.click_input(button="right", coords=(min(200, r.width() // 2), min(120, r.height() - 10))); time.sleep(1.0)
    it = [m for x in Desktop(backend="uia").windows(process=pid) for m in x.descendants(control_type="MenuItem") if (m.element_info.name or "").startswith("New Strategy")]
    it[0].click_input()
    for _ in range(20):
        time.sleep(1); w = dialog()
        if w: break
w.set_focus(); time.sleep(0.4)
sb = [c for c in w.descendants(control_type="Edit") if c.element_info.automation_id == "tbSearch"][0]
sb.click_input(); send_keys("^a"); send_keys(NAME); time.sleep(1.5)
tree = [c for c in w.descendants(control_type="Tree") if c.element_info.automation_id == "treeAvailableItems"][0]
items = [i for i in tree.descendants(control_type="TreeItem") if any((t.element_info.name or "") == NAME for t in i.children())]
if not items:
    for folder in tree.children(control_type="TreeItem"):
        try:
            folder.iface_expand_collapse.Expand()
        except Exception:
            continue
    time.sleep(1)
    items = [i for i in tree.descendants(control_type="TreeItem")
             if any((t.element_info.name or "") == NAME for t in i.children())]
if len(items) != 1:
    raise RuntimeError(f"Expected one installed strategy {NAME!r}, found {len(items)}")
items[0].iface_scroll_item.ScrollIntoView(); time.sleep(0.4); items[0].iface_selection_item.Select(); time.sleep(2.0)
desc = [t.element_info.name for t in w.descendants(control_type="Text") if t.element_info.name and t.element_info.name.startswith(DESC)]
desc = [x.element_info.name for x in w.descendants(control_type="Text") if x.element_info.name and len(x.element_info.name) > 25 and x.rectangle().left > 700 and ord(x.element_info.name[0]) < 0xE000]
print("description:", [d[:90] for d in desc][:2])
px = [t for t in w.descendants(control_type="Text") if (t.element_info.name or "") == "Properties"][0].rectangle().left
def bar():
    b = [s for s in w.descendants(control_type="ScrollBar") if s.element_info.automation_id == "PART_VerticalScrollBar" and s.rectangle().left > px and s.rectangle().height() > 50]
    return b[0] if b else None
def page(direction):
    b = bar()
    if not b: return False
    btn = [x for x in b.descendants(control_type="Button") if x.element_info.automation_id == direction]
    if not btn or btn[0].rectangle().height() <= 0: return False
    btn[0].click_input(); time.sleep(0.35); return True
def top():
    for _ in range(40):
        if not page("PageUp"): break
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


def find(suffix):
    for el in w.descendants():
        a = el.element_info.automation_id or ""
        if normal_id(a).endswith(normal_id(suffix)) and el.rectangle().left > px and el.rectangle().height() > 0:
            return el
    return None
def part_editors():
    return [c for c in w.descendants(control_type="ComboBox") if (c.element_info.automation_id or "") == "PART_editor" and c.rectangle().left > px]
def apply(key, val):
    if key == "@instrument":
        box = [c for c in w.descendants(control_type="Edit") if c.element_info.automation_id == "textBox" and c.rectangle().left > px]
        if not box: return None
        box[0].set_focus(); box[0].click_input(); send_keys("^a"); send_keys(val.replace(" ", "{SPACE}"), pause=0.03); time.sleep(0.8); send_keys("{ENTER}"); time.sleep(1.5)
        return S.get_value([c for c in w.descendants(control_type="Edit") if c.element_info.automation_id == "textBox" and c.rectangle().left > px][0])
    if key == "@type":
        pe = part_editors()
        return S.set_combo(pe[0], val) if pe else None
    if key == "@voltype":
        pe = part_editors()
        return S.set_combo(pe[1], val) if len(pe) > 1 else None
    el = find(key)
    if el is None: return None
    cls = el.element_info.class_name
    if cls == "CheckBox": return S.set_check(el, bool(val))
    current = S.get_value(el)
    if matches(key, current, val):
        return current
    if el.element_info.control_type == "ComboBox":
        labels = {"TwoHundredFiftySix": "256", "OnBarClose": "On bar close", "UniqueEntries": "Unique entries", "ByStrategyPosition": "By strategy position",
                  "AllEntries": "All entries", "PerEntryExecution": "Per entry execution",
                  "StopCancelClose": "Stop cancel close", "Gtc": "GTC"}
        try:
            return S.set_combo(el, str(val))
        except RuntimeError:
            if val not in labels:
                raise
            return S.set_combo(el, labels[val])
    return S.set_text(el, val)
done = {}
for key, val in CONFIG:
    res = apply(key, val) if not key.startswith("@") else None
    if res is None:
        top()
    for _ in range(30):
        if res is not None:
            break
        res = apply(key, val)
        if res is not None: break
        if not page("PageDown"): break
    done[key] = res
    print(f"  set {key[-40:]:<40} -> {res!r}")
# read back every property editor on every page (the license field only as <set>/<empty>)
top(); back = {}
for _ in range(40):
    for el in w.descendants():
        a = el.element_info.automation_id or ""
        if "PropertyGridEditor" not in a or el.rectangle().left <= px or el.rectangle().height() <= 0 or a in back: continue
        if "licen" in a.lower():
            back[a] = "<set>" if S.get_value(el) else "<empty>"; continue
        try: back[a] = S.get_value(el)
        except Exception as e: back[a] = "<unread: %s>" % type(e).__name__
    if not page("PageDown"): break
top()
inst = [c for c in w.descendants(control_type="Edit") if c.element_info.automation_id == "textBox" and c.rectangle().left > px]
print("instrument:", S.get_value(inst[0]) if inst else None)
print("readback:", {k.split("PropertyGridEditor", 1)[1]: v for k, v in sorted(back.items())})
def clean_instrument(value):
    value = " ".join(str(value).upper().split())
    return "MNQ 03-27" if value in {"MNQ MAR27", "MNQ 03-27"} else value

missing = []
mismatched = []
for key, wanted in CONFIG:
    if key == "@instrument":
        got = S.get_value(inst[0]) if inst else None
        # The picker can display a month abbreviation for the same expiry.
        if clean_instrument(got) != clean_instrument(wanted):
            mismatched.append((key, wanted, got))
        continue
    if key == "@type":
        editors = part_editors()
        got = S.get_value(editors[0]) if editors else None
    else:
        candidates = [val for aid, val in back.items() if normal_id(aid).endswith(normal_id(key))]
        got = candidates[0] if len(candidates) == 1 else None
    if got is None:
        missing.append(key)
    elif not matches(key, got, wanted):
        mismatched.append((key, wanted, got))
print("missing:", missing)
print("mismatched:", mismatched)
if missing or mismatched:
    sys.exit(2)
