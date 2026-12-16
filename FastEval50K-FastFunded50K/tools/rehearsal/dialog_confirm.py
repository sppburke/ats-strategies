# timeout=120
# Operator step after pos_close.py ended "CONFIRMATION PENDING" (R104/R105 7.10), only after the printed dialog has been read and
# judged to be the Close confirmation for MNQ 03-27 on this account. Presses BUTTON (Yes or OK) once in the dialog bound by
# EXPECT_HANDLE and EXPECT_OWNER, titled exactly EXPECT_TITLE, whose texts joined with " | " equal EXPECT_TEXT with the account in
# place of each "DEMO" (compared raw; only printed output is masked), while the other visible NinjaTrader windows are exactly
# EXPECT_OTHERS (no competing dialog). All values are copied from the pos_close output. Anything else: nothing is pressed.
# After the press the dialog must disappear and no new window may appear. Then, before anything else: tabs_full.py and pos_close DRYRUN.
EXPECT_TITLE = "__EXPECT_TITLE__"
EXPECT_TEXT = "__EXPECT_TEXT__"
BUTTON = "__BUTTON__"
EXPECT_HANDLE = "__EXPECT_HANDLE__"
EXPECT_OWNER = "__EXPECT_OWNER__"
EXPECT_OTHERS = "__EXPECT_OTHERS__"   # comma-separated handles, as printed after "other visible windows:"
import os, re, sqlite3, sys, time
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
    def write(self, x): return self._f.write(re.sub(r"DEMO\d+", "DEMO", x.replace(ACCOUNT, "DEMO")) if isinstance(x, str) else x)
    def flush(self): return self._f.flush()
    def __getattr__(self, n): return getattr(self._f, n)
sys.stdout = _Mask(sys.stdout); sys.stderr = _Mask(sys.stderr)
sys.path.insert(0, r"C:\ats")
import ntui, win32gui
def label(e): return e.element_info.name or ""
INSTR = re.compile(r"\b([A-Z0-9]{1,5}) (\d\d-\d\d|[A-Z]{3}\d\d)\b")
def run():
    if "__" in EXPECT_TITLE + EXPECT_TEXT + BUTTON + EXPECT_HANDLE + EXPECT_OWNER + EXPECT_OTHERS:
        print("RESULT: NOT CONFIRMED (placeholders not filled)"); return 2
    if BUTTON not in ("Yes", "OK"): print("RESULT: NOT CONFIRMED (only an affirmative Yes or OK is pressed here)"); return 2
    try:
        want_h = int(EXPECT_HANDLE); want_owner = int(EXPECT_OWNER); want_others = {int(x) for x in EXPECT_OTHERS.split(",") if x.strip()}
    except ValueError: print("RESULT: NOT CONFIRMED (handles are not numbers)"); return 2
    # R105 7.10: the raw account identity, never the masked one
    want_raw = re.sub(r"\bDEMO\b", ACCOUNT, EXPECT_TEXT)
    # the expected text itself: MNQ 03-27 only, no instruction beyond one position
    instr = {" ".join(m) for m in INSTR.findall(want_raw)}
    if not instr or not instr <= {"MNQ 03-27", "MNQ MAR27"}: print("RESULT: NOT CONFIRMED (instruments in the expected text: %r)" % sorted(instr)); return 2
    if re.search(r"(?i)\b(all|reverse|everything|accounts)\b", want_raw): print("RESULT: NOT CONFIRMED (the expected text names more than one position)"); return 2
    pid = ntui.nt_pid()
    vis = [w for w in ntui.nt_windows(pid) if w.is_visible()]
    titled = [w for w in vis if w.window_text() == EXPECT_TITLE]
    if len(titled) != 1 or ntui.handle(titled[0]) != want_h: print("RESULT: NOT CONFIRMED (%d windows titled %r; bound handle %s)" % (len(titled), EXPECT_TITLE, want_h)); return 1
    w = titled[0]
    if win32gui.GetWindow(want_h, 4) != want_owner: print("RESULT: NOT CONFIRMED (the dialog's owner changed)"); return 1   # 4 = GW_OWNER
    others = {ntui.handle(x) for x in vis if ntui.handle(x) != want_h}
    if others != want_others: print("RESULT: NOT CONFIRMED (other windows differ: %d new, %d gone)" % (len(others - want_others), len(want_others - others))); return 1
    raw = " | ".join(label(t) for t in w.descendants(control_type="Text") if label(t))
    if raw != want_raw: print("RESULT: NOT CONFIRMED (text differs): %r" % raw); return 1
    btns = [b for b in w.descendants(control_type="Button") if label(b) == BUTTON]
    if len(btns) != 1: print("RESULT: NOT CONFIRMED (%d buttons named %r)" % (len(btns), BUTTON)); return 1
    btns[0].iface_invoke.Invoke()
    print("pressed %r once at %s" % (BUTTON, time.strftime("%H:%M:%S")), flush=True)
    gone = False
    for _ in range(12):
        time.sleep(0.5)
        if not win32gui.IsWindow(want_h) or not win32gui.IsWindowVisible(want_h): gone = True; break
    vis2 = [x for x in ntui.nt_windows(pid) if x.is_visible()]
    new = [x.window_text() for x in vis2 if ntui.handle(x) not in want_others and ntui.handle(x) != want_h]
    print("dialog gone: %s | new windows after the press: %r" % (gone, new))
    if not gone or new:
        print("RESULT: UNRESOLVED (pressed once; nothing more; reconcile while stopped before anything else)"); return 1
    print("RESULT: CONFIRMED (one press; now tabs_full.py and pos_close DRYRUN before anything else)")
    return 0
if __name__ == "__main__":
    try: sys.exit(run())
    except Exception as exc: print("RESULT: NOT CONFIRMED", type(exc).__name__, str(exc)[:200]); sys.exit(2)
