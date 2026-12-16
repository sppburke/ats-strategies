#!/usr/bin/env python3
"""Offline stub tests for nt_exit_drill.py (dialog allowlist, forbidden-term refusal, DEMO masking, full main() with stubbed ntui)."""
import io, os, sys, types
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.dirname(HERE)
sys.path.insert(0, D)
import nt_exit_drill as mod

ok_count = 0
total = 0


def run_test(name, fn):
    global ok_count, total
    total += 1
    try:
        fn()
        print("ok  ", name)
        ok_count += 1
    except Exception as e:
        print("FAIL", name)


def t_allow_default_workspace():
    act, det = mod.classify_dialog(
        "Warning",
        ["", "Any changes made to a default workspace(s) will be lost. Would you like to continue without saving?"],
        ["Yes", "No", "Close"],
    )
    assert (act, det) == ("press", "Yes"), (act, det)


def t_allow_plain_exit():
    act, det = mod.classify_dialog("NinjaTrader", ["Are you sure you want to exit NinjaTrader?"], ["Yes", "No"])
    assert (act, det) == ("press", "Yes"), (act, det)


def t_refuse_active_strategies():
    act, det = mod.classify_dialog(
        "Warning",
        ["You have active strategies running. Are you sure you want to exit NinjaTrader?"],
        ["Yes", "No"],
    )
    assert act == "refuse", (act, det)


def t_refuse_cancel_orders():
    act, det = mod.classify_dialog(
        "Warning",
        ["Cancel all working orders on DEMO12345 before exiting?"],
        ["Yes", "No"],
    )
    assert act == "refuse", (act, det)


def t_refuse_close_position():
    act, det = mod.classify_dialog(
        "Warning",
        ["Close position MNQ 03-27 before exiting?"],
        ["Yes", "No"],
    )
    assert act == "refuse", (act, det)


def t_refuse_combined_forbidden_and_safe():
    act, det = mod.classify_dialog(
        "Warning",
        ["Any changes made to a default workspace(s) will be lost. Would you like to continue without saving? Also cancel orders?"],
        ["Yes", "No"],
    )
    assert act == "refuse", (act, det)


def t_refuse_unknown_dialog():
    act, det = mod.classify_dialog("Confirm", ["Something completely unexpected happened."], ["Yes", "No"])
    assert act == "refuse", (act, det)


def t_refuse_missing_yes_button():
    act, det = mod.classify_dialog("NinjaTrader", ["Are you sure you want to exit NinjaTrader?"], ["Cancel"])
    assert act == "refuse", (act, det)


def t_mask_demo():
    assert mod.mask("Account DEMO123456 open") == "Account DEMO open"


class _ElInfo:
    def __init__(self, name): self.name = name


class _El:
    def __init__(self, name, clicked=None):
        self.element_info = _ElInfo(name)
        self._clicked = clicked
    def is_enabled(self): return True
    def invoke(self):
        if self._clicked is not None:
            self._clicked.append(self.element_info.name)


class _Win:
    def __init__(self, h, title, texts, buttons, clicked):
        self._h = h; self._t = title; self._texts = texts; self._btns = buttons; self._clicked = clicked
        self.closed = False
    def window_text(self): return self._t
    def set_focus(self): pass
    def close(self): self.closed = True
    def descendants(self, control_type=None):
        if control_type == "Text": return [_El(x) for x in self._texts]
        if control_type == "Button": return [_El(x, self._clicked) for x in self._btns]
        return []


def _run_main_with_dialog(title, texts, buttons):
    clicked = []
    cc = _Win(1, "Control Center", [], [], clicked)
    dlg = _Win(2, title, texts, buttons, clicked)
    calls = {"n": 0}
    stub = types.ModuleType("ntui")
    stub.nt_pid = lambda: 999
    stub.control_center = lambda: cc
    stub.handle = lambda w: w._h
    def nt_windows(pid):
        calls["n"] += 1
        if calls["n"] <= 2:
            return [cc]
        if calls["n"] == 3:
            return [cc, dlg]
        return []
    stub.nt_windows = nt_windows
    orig_sleep = mod.time.sleep
    orig_ntui = sys.modules.get("ntui")
    mod.time.sleep = lambda s: None
    sys.modules["ntui"] = stub
    buf = io.StringIO()
    try:
        with redirect_stdout(buf):
            mod.ARMED = "workspace-preserved"
            rc = mod.main()
    finally:
        mod.time.sleep = orig_sleep
        if orig_ntui is None: sys.modules.pop("ntui", None)
        else: sys.modules["ntui"] = orig_ntui
    return rc, clicked, buf.getvalue()


def t_main_safe_dialog_presses_yes():
    rc, clicked, out = _run_main_with_dialog(
        "Warning",
        ["Any changes made to a default workspace(s) will be lost. Would you like to continue without saving?"],
        ["Yes", "No"],
    )
    assert rc == 0 and clicked == ["Yes"] and "pressed Yes" in out, (rc, clicked, out)


def t_main_forbidden_dialog_refuses_and_masks():
    rc, clicked, out = _run_main_with_dialog(
        "Warning",
        ["Active strategy on DEMO998877 has open position. Cancel orders?"],
        ["Yes", "No"],
    )
    assert rc == 4 and clicked == [] and "REFUSED DIALOG:" in out and "DEMO998877" not in out and "DEMO" not in out, (rc, clicked, out)


def reject(texts, buttons=("Yes","No")):
    rc, clicked, out = _run_main_with_dialog("NinjaTrader", texts, buttons)
    assert rc==4 and not clicked and "private" not in out

def unarmed():
    mod.ARMED="__CONSENTED_RESTART__"
    assert mod.main()==3

safe=mod.SAFE_EXIT_TEXTS[1]
for nm, fn in [
    ("unarmed standalone refuses",unarmed),
    ("safe exit plus unknown suffix",lambda:reject([safe+" private"])),
    ("dangerous ninth text",lambda:reject([safe]+[""]*7+["private cancel orders"])),
    ("duplicate affirmative",lambda:reject([safe],["Yes","Yes","No"])),
    ("unexpected OK",lambda:reject([safe],["OK","No"])) ,
    ("allow default workspace warning", t_allow_default_workspace),
    ("allow plain exit confirmation", t_allow_plain_exit),
    ("refuse active strategies dialog", t_refuse_active_strategies),
    ("refuse cancel orders dialog", t_refuse_cancel_orders),
    ("refuse close position dialog", t_refuse_close_position),
    ("refuse combined safe+forbidden text", t_refuse_combined_forbidden_and_safe),
    ("refuse unknown dialog", t_refuse_unknown_dialog),
    ("refuse safe text missing Yes/OK/Exit", t_refuse_missing_yes_button),
    ("mask DEMO digits", t_mask_demo),
    ("main() presses Yes on default workspace warning", t_main_safe_dialog_presses_yes),
    ("main() refuses forbidden dialog without clicking and masks DEMO", t_main_forbidden_dialog_refuses_and_masks),
]:
    run_test(nm, fn)

print(f"nt_exit_drill cases {total}, as intended {ok_count}")
sys.exit(0 if ok_count == total else 1)
