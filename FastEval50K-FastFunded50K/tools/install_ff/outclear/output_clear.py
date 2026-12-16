# timeout=90
# R107 2.1 / R109 2.1 (15 Dec): before each Analyzer attempt, clear the NinjaScript Output window's "Output 1" tab and verify it.
# Exactly one NinjaScript Output window and exactly one output editor (the one the runner copies: its first window, first editor);
# Output 1 selected; every copy is proven by a fresh sentinel that the copy must replace; the cleared text holds no line starting
# with PATTERN. Prints "OUTPUT CLEARED" only then. Box session only; account-neutral.
PATTERN = "FastFunded50K v"
FUNDED_PREFIX = ("FastEval50K:", "FastFunded50K:")
import re, sys, time, uuid
BAD_RE = re.compile(r"FAILED|Unbound funded FPX|Reused funded FPX|unconfirmed|Error on calling|callback exception|\b\w*Exception\b", re.I)
sys.path.insert(0, r"C:\ats")
import ntui
from pywinauto import clipboard
from pywinauto.keyboard import send_keys
import win32clipboard
def label(e): return e.element_info.name or ""
def put_sentinel():
    s = "SENTINEL-" + uuid.uuid4().hex
    win32clipboard.OpenClipboard()
    try:
        win32clipboard.EmptyClipboard(); win32clipboard.SetClipboardText(s, win32clipboard.CF_UNICODETEXT)
    finally:
        win32clipboard.CloseClipboard()
    if clipboard.GetData() != s: raise SystemExit("STOP: clipboard sentinel not set")
    return s
from pywinauto.uia_defines import IUIA
from pywinauto.uia_element_info import UIAElementInfo
def ui_state():   # R112 I1: every tab item's selection, the one editor's identity, and keyboard focus inside that editor
    # (15 Dec box: the window lists a second set of tab items; the real strip comes first; focus sits on the editor's inner view)
    tabs = [(label(t), bool(t.is_selected())) for t in o.descendants(control_type="TabItem")]
    es = [e for e in o.descendants(control_type="Edit") if e.element_info.automation_id == "syntaxEditor"]
    rid = tuple(es[0].element_info.runtime_id) if len(es) == 1 else None
    try: frid = tuple(UIAElementInfo(IUIA().iuia.GetFocusedElement()).runtime_id)
    except Exception: frid = None
    inside = len(es) == 1 and frid is not None and frid in {tuple(x.element_info.runtime_id) for x in [es[0]] + es[0].descendants()}
    return tabs, rid, inside, frid   # R113 I1: the focused element itself must stay the same through the copy
def copy_all(ed):
    s = put_sentinel()
    ed.click_input(); time.sleep(0.3)
    st0 = ui_state()
    if st0[0][:2] != [("Output 1", True), ("Output 2", False)] or st0[1] != RID or not st0[2]:
        raise SystemExit("STOP: Output 1 not the selected tab, the editor not the same, or the focus not in it before the copy")
    send_keys("^a"); send_keys("^c"); time.sleep(0.5)
    t = clipboard.GetData()
    if ui_state() != st0: raise SystemExit("STOP: selection, editor or focus changed during the copy")
    if t is None or t == s or "SENTINEL-" in t: raise SystemExit("STOP: the copy did not replace the clipboard (ambiguous capture)")
    return t
def stale(t): return sum(1 for l in t.splitlines() if l.strip().startswith(PATTERN) or l.strip().startswith(FUNDED_PREFIX) or BAD_RE.search(l))
pid = ntui.nt_pid()
ow = [w for w in ntui.nt_windows(pid) if w.window_text().startswith("NinjaScript Output")]
if len(ow) != 1 or not ow[0].is_visible(): print("STOP: %d NinjaScript Output windows (exactly one visible expected)" % len(ow)); sys.exit(1)
o = ow[0]; o.set_focus(); time.sleep(0.4)
print("window handle:", ntui.handle(o))
tab1 = [t for t in o.descendants(control_type="TabItem") if label(t) == "Output 1"]
if not tab1: print("STOP: no Output 1 tab"); sys.exit(1)
tab1[0].select(); time.sleep(0.5)
eds = [e for e in o.descendants(control_type="Edit") if e.element_info.automation_id == "syntaxEditor"]
if len(eds) != 1 or not eds[0].is_visible(): print("STOP: %d output editors (exactly one visible expected)" % len(eds)); sys.exit(1)
RID = tuple(eds[0].element_info.runtime_id)
sel = [t for t in o.descendants(control_type="TabItem") if t.is_selected()]
if not sel or label(sel[0]) != "Output 1": print("STOP: Output 1 is not the selected tab"); sys.exit(1)
before = copy_all(eds[0])
print("before clear: chars %d, %r lines %d" % (len(before), PATTERN, stale(before)))
eds[0].click_input(button="right"); time.sleep(0.8)
clear = []
for w in ntui.nt_windows(pid) + [o]:
    try: clear += [m for m in w.descendants(control_type="MenuItem") if label(m) == "Clear" and m.element_info.rectangle.width() > 0]
    except Exception: pass
seen, uniq = set(), []
for m in clear:
    r = m.element_info.rectangle; k = (r.left, r.top)
    if k not in seen: seen.add(k); uniq.append(m)
if len(uniq) != 1: send_keys("{ESC}"); print("STOP: %d visible Clear items" % len(uniq)); sys.exit(1)
uniq[0].click_input(); time.sleep(0.8)
after = copy_all(eds[0])
send_keys("{ESC}")
n = stale(after)
print("after clear: chars %d, %r lines %d, shorter than before: %s" % (len(after), PATTERN, n, len(after) < len(before) or len(before) <= 2))
if n != 0 or not (len(after) < len(before) or len(before) <= 2): print("STOP: Output 1 not verified clear"); sys.exit(1)
print("OUTPUT CLEARED at", time.strftime("%H:%M:%S"))
