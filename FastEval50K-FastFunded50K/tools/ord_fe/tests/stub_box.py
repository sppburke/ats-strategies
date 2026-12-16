"""Fake desktop only. The generated observation job still reads real temp files,
executes the read-only SQLite queries, and scans every cell through the approved view.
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
if task.name.startswith("fp_1") or task.name.startswith("fp_2"):
    raw = task.read_text()
    config = {"ACCOUNT": "DEMO"}
    exec(raw[raw.index("START_BALANCE ="):raw.index("\n]", raw.index("CONFIG =")) + 2], config)
    (root / (task.name + ".json")).write_text(json.dumps(config["CONFIG"]))
    if task.name.startswith("fp_1"):
        print("missing: []\nmismatched: []")
    else:
        print("Saved: top row DEMO / FastEval50K / MNQ 03-27, disabled | total grid rows 271")
elif task.name == "fp_3_enable.py":
    if kind == "notice":
        print((root / "notice.txt").read_text())
        sys.exit()
    print("DEMO final observed state: True")
    print("enabled accounts:", ["DEMO" + "9"*8])
elif task.name == "conf_ok.py":
    if kind == "notice":
        assert "len(d) == 1 and True" in task.read_text()
        print("windows 1\nacknowledged; still open: False")
    else:
        assert "len(d) == 1 and False" in task.read_text()
        print("windows 0")
elif task.name == "fp_3_inspect_on.py":
    print("INSPECTION OK: 271 rows, FastEval50K row 1 on, every other row off")
elif task.name == "demo_reconcile2.py":
    if kind == "timeout":
        print("[job.sh] still running")
        sys.exit()
    if kind == "bad_output":
        print("private unexpected text")
        print("[exit 0]")
        sys.exit()
    os.environ.update(HOME=str(root), TZ="America/Chicago")
    time.tzset()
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
            hb = next(root.glob("Documents/*/FastEval50K/*.heartbeat"))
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
        "pywinauto.uia_element_info": NS(UIAElementInfo=lambda x: x)
    })
    try:
        runpy.run_path(str(task), run_name="__main__")
    except SystemExit as exc:
        print("[exit %d]" % exc.code)
        sys.exit()
    raise RuntimeError()
else:
    raise RuntimeError()
print("[exit 0]")
