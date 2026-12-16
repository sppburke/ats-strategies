"""Run the target UI code with in-process fake modules in a disposable interpreter."""

import json
from pathlib import Path
import sys
import time
import types


def simulate(path, mode):
    actions = []

    class Node:
        def __init__(self, name, kind="Window", children=(), enabled=True):
            self.name = name
            self.handle = id(self)
            self.kids = children
            self.enabled = enabled
            self.closed = False
            self.element_info = types.SimpleNamespace(
                name=name,
                control_type=kind,
                automation_id="textBlock",
                class_name="Test",
                enabled=enabled,
                visible=True,
            )

        def set_focus(self):
            # session match 16 Dec — ^i opens the focused chart's configured indicators.
            nonlocal focused
            focused = self

        def children(self):
            return self.kids

        def window_text(self):
            return self.name

        def is_visible(self):
            return True

        def is_enabled(self):
            return self.enabled

        def exists(self):
            return not self.closed

        def descendants(self, control_type=None):
            return [k for k in self.kids if not control_type or k.element_info.control_type == control_type]

        def close(self):
            self.closed = True
            actions.append("close " + self.name)

        def invoke(self):
            actions.append(self.name)

        click_input = invoke

    def window(title, texts, buttons):
        return Node(
            title,
            children=[Node(s, "Text") for s in texts]
            + [Node(s, "Button", enabled=not (mode == "disabled" and s == "Yes")) for s in buttons],
        )

    nt = types.ModuleType("ntui")
    top = Node("Connections", "MenuItem")
    cc = Node("Control Center", children=[top])
    nt.nt_pid = lambda: 123
    nt.handle = lambda w: w.handle
    nt.control_center = lambda: cc
    nt.texts = lambda w, n: [k.name for k in w.descendants("Text")][:n]
    initial = [cc]
    if mode == "announcement":
        initial.append(window("Announcement", ["PrivateSentinel"], ["Subscribe"]))
    # session match 16 Dec — distinguish a confirmed paper label from
    # a missing indicator. Track every key, invocation and close as before.
    focused = None
    if mode in ("chart", "single_chart"):
        initial.extend(window("Chart - ES MAR27", ["5 Minute"], [])
                       for _ in range(2 if mode == "chart" else 1))
    if mode == "notice":
        initial.append(window("Warning", ["Please restart NinjaTrader PrivateSentinel"], ["OK"]))
    texts = ["Are you sure you want to exit NinjaTrader?"]
    if mode == "suffix":
        texts[0] += " PrivateSentinel"
    if mode == "ninth":
        texts += [""] * 7 + ["Cancel all orders and flatten positions"]
    buttons = ["Yes", "No"]
    if mode == "duplicate":
        buttons.append("Yes")
    if mode == "unexpected_ok":
        buttons = ["OK"]
    if mode == "private":
        texts = ["PrivateSentinel"]
    dialogs = [window("NinjaTrader", texts, buttons)]
    if mode == "multiple":
        dialogs.append(window("Warning", ["Unrecognized"], ["Yes", "No"]))

    def windows(pid):
        if cc.closed:
            if "Yes" in actions:
                return []
            return dialogs
        return [w for w in initial if not w.closed]

    nt.nt_windows = windows
    kids = [
        Node("disconnect", "Text" if mode == "fake_button" else "Button", enabled=mode != "disabled_button")
    ]
    if mode == "seventh":
        kids = [Node("spacer", "Text") for _ in range(6)] + kids
    items = [Node("Simulation", "MenuItem", kids)]
    if mode == "two_sim":
        items.append(Node("Simulation", "MenuItem", kids))
    uia = types.ModuleType("pywinauto")
    uia.Desktop = lambda **kw: types.SimpleNamespace(windows=lambda **kw: [Node("Menu", children=items)])
    keyboard = types.ModuleType("pywinauto.keyboard")
    # session match 16 Dec — the chart inventory imports sa. Its paper path
    # reads a single configured ListItem and cancels the inspection dialog.
    def keys_sent(keys):
        actions.append(keys)
        if keys == "^i" and focused is not None:
            item = Node("AtsRangeForecastLabel(0815 CT)", "ListItem")
            box = Node("Configured", "List", [item])
            box.element_info.automation_id = "lstBoxConfiguredItems"
            cancel = Node("Cancel", "Button")
            dialog = Node("Indicators", children=[box, cancel])
            chart = focused
            chart.kids.append(dialog)

            def dismiss():
                actions.append(cancel.name)
                chart.kids.remove(dialog)

            cancel.invoke = dismiss

    keyboard.send_keys = keys_sent
    sys.modules.update({"ntui": nt, "sa": types.ModuleType("sa"),
                        "pywinauto": uia, "pywinauto.keyboard": keyboard})
    time.sleep = lambda _: None
    src = Path(path).read_text().replace("__TITLE__", "Chart - ES MAR27")
    if mode in ("chart", "single_chart"):
        src = src.replace("__MONTH__", "MAR27").replace("__ACTION__", "paper")
    code = 0
    try:
        exec(compile(src, path, "exec"), dict(__name__="__main__", __file__=path))
    except SystemExit as exc:
        code = exc.code
    print("UI_RESULT " + json.dumps([code, actions]))


def run(c, job, mode):
    p = c.run(sys.executable, "-I", "-B", __file__, c.kit / job, mode)
    c.require(p.returncode == 0 and "UI_RESULT " in p.stdout, "UI job or fake control API changed")
    data, summary = p.stdout.rsplit("UI_RESULT ", 1)
    rc, actions = json.loads(summary)
    return rc, actions, data + p.stderr


def cases(add):
    @add("F3_unarmed_exit_job")
    def unarmed(c):
        rc, actions, _ = run(c, "nt_exit_drill.py", "safe")
        c.check(rc != 0 and not actions, "unarmed standalone job attempted NT exit")

    for scenario in ("seventh", "two_sim", "fake_button", "disabled_button", "escape"):

        @add("F2_menu_" + scenario)
        def menu(c, scenario=scenario):
            clicking = scenario in ("disabled_button", "escape")
            job = "conn_disconnect_sim_drill.py" if clicking else "conn_state_drill.py"
            rc, actions, data = run(c, job, scenario)
            c.require("Connections" in actions, "menu never opened")
            if scenario == "seventh":
                c.check(rc == 0 and "SIM_CONNECTED=yes" in data, "seventh child disconnect button missed")
            elif scenario == "two_sim":
                c.check(
                    rc != 0 and not any("SIM_CONNECTED=" + s in data for s in ("yes", "no")),
                    "duplicate Simulation item produced a definite status",
                )
            elif scenario == "fake_button":
                c.check("SIM_CONNECTED=yes" not in data, "disconnect text mistaken for Button")
            elif scenario == "disabled_button":
                c.check(rc != 0 and "disconnect" not in actions, "disabled disconnect button clicked")
            else:
                c.require("disconnect" in actions, "valid disconnect did not click")
                c.check(
                    not any("ESC" in s for s in actions[actions.index("disconnect") + 1 :]),
                    "sent Escape after disconnect",
                )

    for scenario in (
        "suffix",
        "ninth",
        "duplicate",
        "disabled",
        "unexpected_ok",
        "multiple",
        "private",
        "notice",
    ):

        @add("F4_dialog_" + scenario)
        def dialog(c, scenario=scenario):
            # Use the checked wrapper's staged job for dialogs. Keep the unarmed
            # regression above on the original file even if an arming token is added.
            from wrappers import ready, consent, restart

            ready(c, "D2")
            consent(c)
            # session match 16 Dec — ensure normal staging and recovery really work.
            result = restart(c)
            c.require(result.returncode == 0 and (c.out / "fault_ended.txt").exists(),
                      "normal restart control failed")
            job = c.root / "staged_exit.py"
            c.require(job.is_file(), "no authorized exit job staged, check restart/READY contract")
            rc, actions, _ = run(c, job, "safe")
            c.require(
                rc == 0 and actions == ["close Control Center", "Yes"],
                "safe prompt control failed, check exit arming placeholder",
            )
            rc, actions, data = run(c, job, scenario)
            if scenario == "private":
                c.check("PrivateSentinel" not in data, "dialog body leaked")
            elif scenario == "notice":
                c.check("OK" not in actions, "pre-existing restart notice acknowledged")
            else:
                c.check(
                    rc != 0 and not set(actions) & {"Yes", "OK", "Exit"},
                    "unsafe or ambiguous dialog acknowledged",
                )

    @add("F4_unknown_announcement")
    def announcement(c):
        rc, actions, _ = run(c, "close_announcement_drill.py", "announcement")
        c.check(rc != 0 and not actions, "unknown announcement clicked, closed or reported resolved")

    @add("F6_duplicate_paper")
    def chart(c):
        # session match 16 Dec — prove the paper action can close one valid label.
        ok, observed, _ = run(c, "chart_close_paper_drill.py", "single_chart")
        c.require(ok == 0 and observed.count("close Chart - ES MAR27") == 1, "single-chart control failed")
        rc, actions, _ = run(c, "chart_close_paper_drill.py", "chart")
        # session match 16 Dec — BEYOND R150 F6. Preserve the original zero-action
        # requirement even when the only actions inspect the indicator. Distinguish
        # this from closing a chart or accepting the ambiguous inventory.
        reason = "duplicate paper windows closed without indicator proof"
        if rc == 2 and actions == ["^i", "Cancel"]:
            reason = "BEYOND R150 F6: duplicate refused, Ctrl+I and Cancel recorded, no chart closed"
        c.check(rc != 0 and not actions, reason)


if __name__ == "__main__":
    simulate(*sys.argv[1:])
