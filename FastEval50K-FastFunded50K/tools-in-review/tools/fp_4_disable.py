# timeout=570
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
# This file and 4_disable.py are standalone jobs. Keep their grid readers identical.
import sys
import time
from dataclasses import dataclass

STRATEGY = "FastEval50K"
CONTRACTS = {"MNQ 03-27", "MNQ MAR27"}
ENABLE = False
INSPECT_ONLY = False
EXPIRES = 0
FLAT_MODE = None
# The 13 December database census has 269 Playback rows, before adding DEMO.
EXPECTED_ROWS = 271

sys.path.insert(0, r"C:\ats")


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


def cell_text(cell):
    names = {label(child) for child in cell.descendants(control_type="Text") if label(child)}
    if not names and label(cell) not in {"", "DataGridCell", "Custom"}:
        names.add(label(cell))
    return one(names, "grid cell text missing or ambiguous")


def account_label(account):
    if account is None:
        return "<account unreadable>"
    return account if account == ACCOUNT or account.startswith("Playback") else "<other account>"


@dataclass
class Dispatch:
    attempted: bool = False


@dataclass(frozen=True)
class Row:
    index: int
    account: str | None
    strategy: str
    contract: str
    state: bool | None

    @property
    def target(self):
        return self.account == ACCOUNT and self.strategy == STRATEGY and self.contract in CONTRACTS


class Grid:
    def __init__(self, cc):
        from pywinauto.controls.uiawrapper import UIAWrapper
        from pywinauto.uia_element_info import UIAElementInfo

        self.tab = one([t for t in cc.descendants(control_type="TabItem")
                        if label(t) == "Strategies" or label(t).startswith("Strategies (")], "Strategies tab missing or ambiguous")
        if not self.tab.is_selected():
            if not cc.is_enabled():
                raise Stop("Control Center is blocked; cannot reselect the Strategies tab")
            self.tab.select()
            time.sleep(1)
        self.grid = one([g for g in cc.descendants(control_type="DataGrid") if g.is_visible()],
                        "Strategies grid missing or ambiguous")
        self.native = self.grid.iface_grid
        self.scroll = self.grid.iface_scroll
        headers = self.grid.iface_table.GetCurrentColumnHeaders()
        if headers.Length != self.native.CurrentColumnCount:
            raise Stop("Strategies header and column counts differ")
        self.headers = [UIAWrapper(UIAElementInfo(headers.GetElement(i))) for i in range(headers.Length)]
        names = ["".join(c for c in label(header).lower() if c.isalnum()) for header in self.headers]
        keys = {"account": {"accountname", "accountdisplayname"}, "strategy": {"strategy", "strategyname"},
                "contract": {"instrument"}, "state": {"enabled", "enable"}}
        self.columns = {
            key: one([i for i, name in enumerate(names) if name in choices],
                     "required Strategies column missing or ambiguous: " + key)
            for key, choices in keys.items()
        }

    @property
    def count(self):
        return self.native.CurrentRowCount

    @property
    def position(self):
        return self.scroll.CurrentVerticalScrollPercent if self.scroll.CurrentVerticallyScrollable else 0.0

    def move(self, percent):
        if self.scroll.CurrentVerticallyScrollable:
            self.scroll.SetScrollPercent(-1, percent)
            time.sleep(0.05)  # Retain overlap, exact row and scroll checks. Abort on a slow realization.
        if not self.tab.is_selected():
            raise Stop("Strategies tab changed during scroll")
        return self.position

    def indices(self):
        found = set()
        for item in self.grid.descendants(control_type="DataItem"):
            try:
                index = item.iface_grid_item.CurrentRow
            except Exception:
                candidates = set()
                for child in item.children():
                    try:
                        candidates.add(child.iface_grid_item.CurrentRow)
                    except Exception:
                        continue
                index = one(candidates, "realized Strategies row index missing or ambiguous")
            found.add(index)
        return found

    def cell(self, index, name):
        from pywinauto.controls.uiawrapper import UIAWrapper
        from pywinauto.uia_element_info import UIAElementInfo

        column = self.columns[name]
        cell = UIAWrapper(UIAElementInfo(self.native.GetItem(index, column)))
        item = cell.iface_grid_item
        if item.CurrentRow != index or item.CurrentColumn != column:
            raise Stop("Strategies cell coordinates changed")
        headers = cell.iface_table_item.GetCurrentColumnHeaderItems()
        if headers.Length != 1 or UIAElementInfo(headers.GetElement(0)) != self.headers[column].element_info:
            raise Stop("Strategies cell column changed")
        return cell

    def read(self, index):
        account = None
        strategy = contract = ""
        try:
            account = cell_text(self.cell(index, "account"))
            if account == ACCOUNT:
                strategy = cell_text(self.cell(index, "strategy"))
                contract = cell_text(self.cell(index, "contract")).upper()
        except Exception:
            pass  # Keep reading the Enabled cell so this row's state can still be reported.
        if account == ACCOUNT and (not (strategy or "").strip() or not (contract or "").strip()):
            account = None   # R112 I4: a DEMO row without a readable strategy and contract counts as an unreadable account
        box = None
        state = None
        try:
            cell = self.cell(index, "state")
            boxes = [cell] if cell.element_info.control_type == "CheckBox" else cell.descendants(control_type="CheckBox")
            box = one(boxes, "Enabled checkbox missing or ambiguous")
            state = {0: False, 1: True}.get(box.get_toggle_state())
        except Exception:
            pass
        return Row(index, account, strategy, contract, state), box

    def check(self, position, count):
        if not self.tab.is_selected() or self.position != position or self.count != count:
            raise Stop("Strategies tab, position or row count changed during read")


def scan(grid, seconds=95):
    """Collect actual native row indices once across the overlapping realized pages."""
    deadline = time.monotonic() + seconds
    rows, pages, sightings = {}, {}, {}
    count = None
    error = None
    try:
        count = grid.count
        if count < 1:
            raise Stop("Strategies grid is empty")
        for percent in range(0, 101, 5):
            if time.monotonic() >= deadline:
                raise Stop("Strategies scan timed out")
            position = grid.move(percent)
            if percent == 0 and position != 0:
                raise Stop("Strategies grid did not scroll to 0%")
            indices = grid.indices()
            if not indices or min(indices) < 0 or max(indices) >= count:
                raise Stop("Strategies page indices unavailable")
            unseen = indices.difference(rows)
            overlap = indices.intersection(rows)
            if rows and unseen:
                if not overlap:
                    raise Stop("Strategies pages stopped overlapping")
                for index in {min(overlap), max(overlap)}:
                    shared, _ = grid.read(index)
                    if shared.state is True:
                        sightings[index] = shared
                    if shared != rows[index]:
                        raise Stop("a row changed between overlapping Strategies pages")
            new = {}
            for index in sorted(unseen):
                if time.monotonic() >= deadline:
                    raise Stop("Strategies scan timed out")
                row, _ = grid.read(index)
                new[index] = row
                if row.state is True:
                    sightings[index] = row
            grid.check(position, count)
            rows.update(new)
            pages.update({index: percent for index in new})
            if len(rows) == count:
                break
        if len(rows) != count:
            raise Stop("Strategies scan missed native rows")
    except Exception as exc:
        error = str(exc) if isinstance(exc, Stop) else type(exc).__name__
        pending = [(i + 1, account_label(row.account)) for i, row in sightings.items() if row != rows.get(i)]
        if pending:
            print("Enabled sightings from incomplete Strategies page:", sorted(pending), flush=True)
    return rows, pages, count, error


def audit(cc, name, seconds=95):
    try:
        grid = Grid(cc)
        snapshot = scan(grid, seconds)
    except Exception as exc:
        error = str(exc) if isinstance(exc, Stop) else type(exc).__name__
        grid, snapshot = None, ({}, {}, None, error)
    report(name, snapshot)
    return grid, snapshot


def report(name, snapshot):
    rows, _, count, error = snapshot
    sim = [(r.index + 1, r.state) for r in rows.values() if r.account == ACCOUNT]
    enabled = [(r.index + 1, account_label(r.account)) for r in rows.values() if r.state is True]
    unknown = [(r.index + 1, account_label(r.account)) for r in rows.values() if r.state is None]
    print(name, "| rows read", len(rows), "of", count, "| DEMO rows observed", sorted(sim), "| enabled", sorted(enabled),
          "| unreadable", sorted(unknown), "| scan", error or "complete", flush=True)


def target(snapshot):
    rows, _, _, error = snapshot
    # 2026-12-14 FastEval50K: the demo account also keeps the switched-off VORB Open row; pick the one FastEval50K row.
    matches = [row for row in rows.values() if row.account == ACCOUNT and row.target]
    if error or any(row.account is None for row in rows.values()) or len(matches) != 1:
        raise Stop("a complete scan must identify exactly one DEMO row for FastEval50K / MNQ 03-27")
    return matches[0]


def current(grid, snapshot, row):
    _, pages, count, _ = snapshot
    position = grid.move(0 if row.index == 0 else pages[row.index])
    if (row.index == 0 and position != 0) or row.index not in grid.indices():
        raise Stop("target is no longer realized at its recorded grid location")
    fresh, box = grid.read(row.index)
    grid.check(position, count)
    if not fresh.target:
        raise Stop("DEMO row identity changed")
    return fresh, box


def visible_windows(ntui, pid):
    return {ntui.handle(w): w for w in ntui.nt_windows(pid) if w.is_visible()}


def blockers(windows, control_center_handle):
    titles = {"Strategies", "New Strategy", "Edit Strategy", "Order Confirmation", "Playback",
              "Warning", "Error", "NinjaTrader", "Rollover", "Rollover Notification"}
    found = []
    for handle, window in windows.items():
        if handle == control_center_handle:
            continue
        try:
            modal = window.iface_window.CurrentIsModal
        except Exception:
            modal = False
        title = window.window_text()
        if modal or title in titles or window.element_info.class_name == "#32770":
            found.append(title or "<untitled>")
    return sorted(found)


def switch(grid, snapshot, row, desired, dispatch, cc, ntui, desktop, foreground):
    # Only invoke this exact checkbox by UI Automation.

    pid = cc.process_id()
    baseline = visible_windows(ntui, pid)
    existing = blockers(baseline, cc.handle)
    if existing or not cc.is_enabled():
        raise Stop("NinjaTrader dialog blocks the switch: " + repr(existing))
    fresh, box = current(grid, snapshot, row)
    if fresh.state is desired:
        if desired:
            raise Stop("DEMO was enabled after the preflight scan; no click made")
        raise Stop("unexpected OFF before dispatch")
    if fresh.state is None or foreground() != cc.handle or not box.is_enabled():
        raise Stop("target state or foreground is unavailable before click")
    print("Checking click point for one DEMO", "enable" if desired else "disable", "attempt", flush=True)
    rect = box.rectangle()
    point = ((rect.left + rect.right) // 2, (rect.top + rect.bottom) // 2)
    if (rect.width() <= 3 or rect.height() <= 3 or not within(desktop.from_point(*point), box)
            or box.get_toggle_state() != int(fresh.state) or foreground() != cc.handle
            or not cc.is_enabled() or not grid.tab.is_selected()):
        raise Stop("target hit test or pre-click state changed")
    if FLAT_MODE is not None:
        # Resolve both COM lookups before the last account sample. No bare automated OFF.
        from contextlib import nullcontext
        if desired or FLAT_MODE not in ('owner','interlocked'):
            raise Stop("wrong flat dispatch")
        prior = check_cal_click(ACCOUNT, False, EXPIRES, EVIDENCE, CURRENT)
        invoke = box.iface_toggle.Toggle
        guard = (ntui.flat_off_interlock(ACCOUNT,EVIDENCE['run'],box,EXPIRES)
                 if FLAT_MODE=='interlocked' else nullcontext())
    # SWITCH_FENCE
    if (foreground() != cc.handle or not cc.is_enabled() or not grid.tab.is_selected()
            or not within(desktop.from_point(*point), box) or box.get_toggle_state() != int(fresh.state)
            or blockers(visible_windows(ntui, pid), cc.handle) or time.time() >= EXPIRES):
        raise Stop("stale or unsafe switch")
    if FLAT_MODE is not None:
        # An interlock must serialize the final account/state read and UIA invocation
        # with platform exposure and fault publication. A file gate alone cannot do this.
        with guard as engaged:
            if FLAT_MODE=='interlocked' and engaged is not True:
                raise Stop("no platform exclusion")
            latest, target_box = current(grid, snapshot, row)
            if (latest != fresh or target_box.element_info != box.element_info or
                    not box.is_enabled() or not cc.is_enabled() or not grid.tab.is_selected() or
                    foreground()!=cc.handle or not within(desktop.from_point(*point),box) or
                    box.get_toggle_state()!=1 or blockers(visible_windows(ntui,pid),cc.handle)):
                raise Stop("changed desktop or account")
            # Read the complete account after the final Strategies scan and COM lookups.
            view = fresh_account(ACCOUNT)
            if view != CURRENT:
                raise Stop("account changed since preflight")
            receipt = check_cal_click(ACCOUNT, False, EXPIRES, EVIDENCE, view)
            if receipt != prior:
                # Only an advancing completed audit can supersede the first Windows sample.
                if datetime.fromisoformat(receipt[0].replace('Z','+00:00')) <= datetime.fromisoformat(
                        prior[1].replace('Z','+00:00')):
                    raise Stop("Windows heartbeat regression")
            if FLAT_MODE=='interlocked':
                # No UI provider or output operation between this commit check and Toggle.
                raw = (Path.home()/'Documents'/'NinjaTrader 8'/'FastEval50K'/(ACCOUNT+'.log')).read_bytes()
                if hashlib.sha256(raw).hexdigest()!=EVIDENCE['digest'] or not EVIDENCE['earliest']<=time.time()<EXPIRES:
                    raise Stop("changed final authority")
                dispatch.attempted = True
                invoke()
        print("OFF heartbeat",*receipt,flush=True)
        print("OFF audit",receipt[1],flush=True)
        if FLAT_MODE=='owner':
            print("OWNER inspection required before",EXPIRES,flush=True)
            return "owner preflight only"
        print("Dispatched one DEMO disable click",flush=True)
    else:
        dispatch.attempted = True
        try:
            box.iface_toggle.Toggle()
        except Exception as exc:
            print("DEMO click returned", type(exc).__name__, "| it may have landed", flush=True)
        else:
            print("Dispatched one DEMO", "enable" if desired else "disable", "click", flush=True)

    deadline = time.monotonic() + (120 if desired else 25)
    consecutive = 0
    while time.monotonic() < deadline:
        windows = visible_windows(ntui, pid)
        dialogs = sorted({window.window_text() or "<untitled>" for handle, window in windows.items()
                          if handle not in baseline})
        if dialogs:
            raise Stop("new NinjaTrader window(s) left open: " + repr(dialogs))
        try:
            observed, _ = current(grid, snapshot, row)
            consecutive = consecutive + 1 if observed.state is desired and foreground() == cc.handle else 0
        except Exception:
            consecutive = 0
        if consecutive == 2:
            return "on" if desired else "off"
        time.sleep(1)
    raise Stop("DEMO did not settle to the requested state in time")


def _run():
    import ntui
    from pywinauto import Desktop
    from win32gui import GetForegroundWindow

    cc = ntui.control_center()
    cc.set_focus()
    grid, before = audit(cc, "Grid inspection" if INSPECT_ONLY else "Before switch")
    row = target(before)
    if INSPECT_ONLY:
        print("DEMO / FastEval50K / MNQ 03-27 | row", row.index + 1, "| state", row.state, flush=True)
        if any(r.state is None for r in before[0].values()):
            raise Stop("at least one checkbox was unreadable")
        return
    desktop = Desktop(backend="uia")
    if (before[2] != EXPECTED_ROWS or row.index != 0
            or any(other.state is not False for other in before[0].values() if other.index != row.index)
            or [(other.strategy,other.contract) for other in before[0].values()
                if other.account == ACCOUNT and other.index != row.index] != [("VORB Open","MNQ MAR27")]):
        raise Stop("unexpected pre-switch inventory")
    if ENABLE:
        original = before[0].values()
        if (before[2] != EXPECTED_ROWS or row.index != 0 or any(r.state is not False for r in original)
                or any(r.account != ACCOUNT and not r.account.startswith("Playback") for r in original)):
            raise Stop("enable needs all 270 rows accounted for, newest DEMO first, and every row off")
    problem = None
    dispatch = Dispatch()
    try:
        print("DEMO", switch(grid, before, row, ENABLE, dispatch, cc, ntui, desktop, GetForegroundWindow), flush=True)
    except Exception as exc:
        problem = str(exc) if isinstance(exc, Stop) else type(exc).__name__
        print("Switch could not be confirmed:", problem, flush=True)

    if FLAT_MODE=='owner' and not problem:
        return
    grid, after = audit(cc, "After switch")
    rows = after[0]
    try:
        observed = target(after)
        print("DEMO final observed state:", observed.state, flush=True)
    except Stop as exc:
        raise Stop("final DEMO state unconfirmed: " + str(exc)) from None

    other_rows_clear = all(r.state is False for r in rows.values() if r.index != observed.index)   # R102 7.7: the other DEMO row (VORB) too
    if ENABLE:
        valid = after[2] == EXPECTED_ROWS and observed.index == 0 and observed.state is True and other_rows_clear
        if problem or not valid:
            raise Stop("enable validation failed; see the observed states above")
        print("enabled accounts:", [ACCOUNT], flush=True)
    else:
        if problem or observed.state is not False:
            raise Stop("DEMO disable was not confirmed by both the switch and the final grid read")
        if not other_rows_clear:
            raise Stop("DEMO is off; another row is enabled or unreadable")
        print("enabled accounts:", [], flush=True)


def run():
    # The Control Center shows only about three rows at its usual size; the scan needs overlapping pages. Enlarge it meanwhile.
    import ntui
    import win32gui
    h = ntui.control_center().handle
    old = win32gui.GetWindowRect(h)
    win32gui.MoveWindow(h, 0, 0, 1900, 950, True)
    time.sleep(1.5)
    try:
        _run()
    finally:
        win32gui.MoveWindow(h, old[0], old[1], old[2] - old[0], old[3] - old[1], True)


if __name__ == "__main__":
    try:
        run()
    except Exception as exc:
        message = str(exc) if isinstance(exc, Stop) else type(exc).__name__
        sys.exit("STOP: " + message)
