"""Fake desktop only. Executes the real account lookup, real Strategies grid inspection/enable
exclusivity logic, real read-only SQLite queries, and real account view/evaluator against temp files.
"""
import datetime as dt
import json
import os
from pathlib import Path
import runpy
import sys
import time
from types import SimpleNamespace as NS

root = Path(__file__).resolve().parent
task = Path(sys.argv[1])
assert task.read_text().splitlines()[0] == "# timeout=" + sys.argv[2]
with (root / "calls").open("a") as stream:
    print(task.name, file=stream)
kind = (root / "case").read_text()
os.environ.update(HOME=str(root), TZ="America/Chicago")
time.tzset()


def make_strategies_ui(strat_path):
    headers = ["Account display name", "Strategy", "Instrument", "Enabled"]

    class Elem:
        def __init__(self, name="", control_type="Text", row=None, col=None, strat_row=None, parent=None):
            self.element_info = NS(name=name, control_type=control_type)
            self._row, self._col, self._strat_row, self._parent = row, col, strat_row, parent
            self.iface_grid_item = NS(CurrentRow=row, CurrentColumn=col)
            self.iface_table_item = NS(GetCurrentColumnHeaderItems=lambda: NS(Length=1, GetElement=lambda i: hdr_elems[col].element_info))

        def descendants(self, control_type=None):
            if self._col == 3 and control_type == "CheckBox":
                return [self]
            return []

        def children(self):
            return []

        def parent(self):
            return self._parent

        def is_enabled(self):
            return True

        def get_toggle_state(self):
            return 1 if strat_rows[self._row][3] else 0

        def rectangle(self):
            return NS(left=10, top=10, right=30, bottom=30, width=lambda: 20, height=lambda: 20)

    hdr_elems = [Elem(h) for h in headers]
    strat_rows = json.loads(strat_path.read_text())

    class StratGrid:
        def __init__(self):
            self.CurrentColumnCount = len(headers)
            self.iface_scroll = NS(CurrentVerticallyScrollable=False, CurrentVerticalScrollPercent=0.0)
            self.iface_table = NS(GetCurrentColumnHeaders=lambda: NS(Length=len(headers), GetElement=lambda i: hdr_elems[i]))
            self.iface_grid = self

        @property
        def CurrentRowCount(self):
            return len(strat_rows)

        def is_visible(self):
            return True

        def descendants(self, control_type=None):
            if control_type == "DataItem":
                return [Elem(row=i, control_type="DataItem") for i in range(len(strat_rows))]
            return []

        def GetItem(self, i, j):
            val = strat_rows[i][j]
            if j == 3:
                return Elem(control_type="CheckBox", row=i, col=j, strat_row=strat_rows[i])
            return Elem(name=str(val), control_type="Text", row=i, col=j, strat_row=strat_rows[i])

    tab = NS(element_info=NS(name="Strategies"), is_selected=lambda: True, select=lambda: None)
    grid = StratGrid()

    class StratCenter:
        handle = 1

        def process_id(self):
            return 42

        def set_focus(self):
            pass

        def is_enabled(self):
            return True

        def descendants(self, control_type=None):
            if control_type == "TabItem":
                return [tab]
            if control_type == "DataGrid":
                return [grid]
            return []

    def click(coords=None):
        strat_rows[0][3] = not strat_rows[0][3]
        strat_path.write_text(json.dumps(strat_rows))

    # Exercise the real notice path. The first window check follows the click,
    # the second blocks the rollback before its final grid inspection.
    checks = iter(("notice_after", "notice_final"))
    def windows(pid):
        if task.name != "fp_3_enable.py" or not kind.startswith("notice_") or not strat_rows[0][3]:
            return []
        if next(checks, None) == kind:
            strat_rows[1][0] = strat_rows[2][0]
            strat_path.write_text(json.dumps(strat_rows))
        return [NS(handle=2, is_visible=lambda: True, window_text=lambda: "Order Confirmation")]

    desktop = NS(from_point=lambda x, y: grid.GetItem(0, 3))
    return StratCenter, desktop, click, windows


def run_demo_header(raw):
    ns = {}
    exec(raw[:raw.index("class _Mask:")], ns)
    return ns["ACCOUNT"]


if task.name.startswith("fp_1") or task.name.startswith("fp_2"):
    raw = task.read_text()
    try:
        acct = run_demo_header(raw)
    except SystemExit as exc:
        print(exc)
        print("[exit 1]")
        sys.exit()
    config = {"ACCOUNT": "DEMO"}
    exec(raw[raw.index("NAME ="):raw.index("\n]", raw.index("CONFIG =")) + 2], config)
    (root / (task.name + ".json")).write_text(json.dumps(config["CONFIG"]))
    if task.name.startswith("fp_1"):
        print("missing: []\nmismatched: []")
    else:
        strat_path = root / "strategies.json"
        strat_rows = json.loads(strat_path.read_text())
        strat_rows.insert(0, [acct, config["NAME"], "MNQ 03-27", False])
        strat_path.write_text(json.dumps(strat_rows))
        expected = config["EXPECTED_ROWS"]
        assert len(strat_rows) == expected
        print(f"Saved: top row DEMO / {config['NAME']} / MNQ 03-27, disabled | total grid rows {expected}")
elif task.name in ("fp_3_inspect_on.py", "fp_3_enable.py"):
    if task.name == "fp_3_enable.py" and kind == "notice":
        raw = task.read_text()
        try:
            acct = run_demo_header(raw)
        except SystemExit as exc:
            print(exc)
            print("[exit 1]")
            sys.exit()
        strat_path = root / "strategies.json"
        strat_rows = json.loads(strat_path.read_text())
        strat_rows[0][3] = True
        strat_path.write_text(json.dumps(strat_rows))
        print((root / "notice.txt").read_text())
        sys.exit()
    StratCenter, desktop, click, windows = make_strategies_ui(root / "strategies.json")
    time.sleep = lambda s: None
    sys.modules.update({
        "ntui": NS(control_center=StratCenter, nt_windows=windows, handle=lambda w: w.handle),
        "win32gui": NS(GetWindowRect=lambda h: (0, 0, 500, 700), MoveWindow=lambda *a: None, GetForegroundWindow=lambda: 1),
        "pywinauto": NS(Desktop=lambda backend=None: desktop, mouse=NS(click=click)),
        "pywinauto.controls.uiawrapper": NS(UIAWrapper=lambda x: x),
        "pywinauto.uia_element_info": NS(UIAElementInfo=lambda x: x),
    })
    try:
        runpy.run_path(str(task), run_name="__main__")
    except SystemExit as exc:
        if exc.code not in (None, 0):
            if isinstance(exc.code, str):
                print(exc.code)
            print("[exit 1]")
            sys.exit()
elif task.name == "conf_ok.py":
    if kind.startswith("notice"):
        assert "len(d) == 1 and True" in task.read_text()
        print("windows 1\nacknowledged; still open: False")
    else:
        assert "len(d) == 1 and False" in task.read_text()
        print("windows 0")
elif task.name == "demo_reconcile2.py":
    if kind == "timeout":
        print("[job.sh] still running")
        sys.exit()
    if kind == "bad_output":
        print("private unexpected text")
        print("[exit 0]")
        sys.exit()
    view = json.loads((root / "view.json").read_text())
    cols = view["cols"]
    rows = view["rows"]
    base = dt.datetime
    local = base.fromisoformat((root / "time").read_text())
    utc = local.astimezone(dt.timezone.utc)
    elapsed = 0

    def sleep(seconds):
        global elapsed
        elapsed += seconds
        if seconds == 7:
            hb = next(root.glob("Documents/*/FastFunded50K/*.heartbeat"))
            hb.write_bytes((root / "second").read_bytes())
        if seconds == 15 and kind == "unstable":
            rows["Accounts"][0]["Cash value"] = "$50,001.00"

    class Clock(base):
        @classmethod
        def now(cls, tz=None):
            return (utc if tz else local) + dt.timedelta(seconds=elapsed)

    dt.datetime = Clock
    time.sleep = sleep

    def cell(s):
        return NS(element_info=NS(name=s), descendants=lambda **kwargs: [])

    class Grid:
        def __init__(self, name):
            self.headers = cols[name]
            self.rows = rows[name]
            self.CurrentColumnCount = self.Length = len(self.headers)
            self.CurrentRowCount = len(self.rows)
            self.iface_scroll = NS(CurrentVerticallyScrollable=False)
            self.iface_table = self.iface_grid = self

        def GetItem(self, i, j):
            return cell(self.rows[i][self.headers[j]])

        def GetElement(self, i):
            return cell(self.headers[i])

        def GetCurrentColumnHeaders(self):
            return self

        def is_visible(self):
            return True

    class Center:
        handle = 1

        def set_focus(self):
            pass

        def descendants(self, control_type):
            if control_type == "DataGrid":
                return [Grid(self.name)]
            tabs = []
            for name in list(rows) + ["Strategies"]:
                tab = cell(name)
                tab.select = lambda name=name: setattr(self, "name", name)
                tabs.append(tab)
            return tabs

    sys.modules.update({
        "ntui": NS(control_center=Center),
        "win32gui": NS(GetWindowRect=lambda h: (0, 0, 500, 700), MoveWindow=lambda *a: None),
        "pywinauto.controls.uiawrapper": NS(UIAWrapper=lambda x: x),
        "pywinauto.uia_element_info": NS(UIAElementInfo=lambda x: x),
    })
    try:
        runpy.run_path(str(task), run_name="__main__")
    except SystemExit as exc:
        if isinstance(exc.code, str):
            print(exc.code)
            print("[exit 1]")
        else:
            print("[exit %d]" % (exc.code or 0))
        sys.exit()
    raise RuntimeError()
else:
    raise RuntimeError()
print("[exit 0]")
