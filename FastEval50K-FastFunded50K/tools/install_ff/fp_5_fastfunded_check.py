# timeout=300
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

STRATEGY = "FastFunded50K"
CONTRACTS = {"MNQ 03-27", "MNQ MAR27"}
ENABLE = False
INSPECT_ONLY = False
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
            time.sleep(0.8)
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
    # 2026-12-14 FastFunded50K: the demo account also keeps the switched-off VORB Open row; pick the one FastFunded50K row.
    matches = [row for row in rows.values() if row.account == ACCOUNT and row.target]
    if error or any(row.account is None for row in rows.values()) or len(matches) != 1:
        raise Stop("a complete scan must identify exactly one DEMO row for FastFunded50K / MNQ 03-27")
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



# ---- Check for or remove the switched-off FastFunded50K row (DEMO, MNQ 03-27). ----
# MODE "DISCOVER": select only the target row, right-click its Strategy cell, list the context menu, close it with Escape.
# MODE "REMOVE":   the same, then invoke "Remove" once for that one selected row; a dialog is confirmed only if it speaks of removing.
# Before and after: complete scans. Removal is accepted only if the row count fell by exactly one, no DEMO FastFunded50K row remains,
# every other row is unchanged (account, DEMO strategy and contract, state), and nothing is enabled.
MODE = "CHECK"


def matches(snapshot):
    rows, _, _, error = snapshot
    if error or any(row.account is None for row in rows.values()):
        raise Stop("the scan is incomplete or an account is unreadable")
    return [row for row in rows.values() if row.account == ACCOUNT and row.target]


def signature(rows, skip=None):
    out = {}
    for row in rows:
        if skip is not None and row.index == skip:
            continue
        key = (account_label(row.account), row.strategy, row.contract, row.state)
        out[key] = out.get(key, 0) + 1
    return out


def row_parts(grid, index):
    cell = grid.cell(index, "strategy")
    item = cell.parent()
    if item is None or item.element_info.control_type != "DataItem":
        raise Stop("the target's row element is missing")
    try:
        cells = {child.iface_grid_item.CurrentRow for child in item.children()
                 if child.element_info.control_type != "CheckBox"}
    except Exception:
        cells = set()
    if cells and cells != {index}:
        raise Stop("the target's row element holds cells of another row")
    return cell, item


def selection_is_only(grid, item, index):
    sel = grid.grid.iface_selection.GetCurrentSelection()
    from pywinauto.controls.uiawrapper import UIAWrapper
    from pywinauto.uia_element_info import UIAElementInfo
    chosen = [UIAWrapper(UIAElementInfo(sel.GetElement(i))) for i in range(sel.Length)]
    if not chosen:
        return False
    for element in chosen:
        if element.element_info == item.element_info:
            continue
        try:
            if element.iface_grid_item.CurrentRow == index:
                continue
        except Exception:
            pass
        return False
    return True


def menu_items(windows):
    found = []
    for handle, window in windows.items():
        try:
            for item in window.descendants(control_type="MenuItem"):
                found.append(item)
        except Exception:
            continue
    return found


def open_menu(grid, snapshot, row, cc, ntui, desktop, foreground):
    from pywinauto import mouse

    pid = cc.process_id()
    baseline = visible_windows(ntui, pid)
    existing = blockers(baseline, cc.handle)
    if existing or not cc.is_enabled():
        raise Stop("NinjaTrader dialog open before the menu: " + repr(existing))
    fresh, _ = current(grid, snapshot, row)
    if fresh.state is not False:
        raise Stop("the target row is not switched off; nothing done")
    cell, item = row_parts(grid, row.index)
    item.iface_selection_item.Select()
    time.sleep(0.8)
    if not selection_is_only(grid, item, row.index):
        raise Stop("the selection is not exactly the target row; nothing done")
    fresh, _ = current(grid, snapshot, row)
    if fresh.state is not False:
        raise Stop("the target row changed while selecting; nothing done")
    rect = cell.rectangle()
    point = (rect.left + min(30, max(4, rect.width() // 3)), (rect.top + rect.bottom) // 2)
    if (rect.width() <= 8 or rect.height() <= 3 or not within(desktop.from_point(*point), cell)
            or foreground() != cc.handle or not cc.is_enabled() or not grid.tab.is_selected()):
        raise Stop("the right-click point is not on the target's Strategy cell")
    mouse.right_click(coords=point)
    deadline = time.monotonic() + 8
    while time.monotonic() < deadline:
        time.sleep(0.5)
        new = {h: w for h, w in visible_windows(ntui, pid).items() if h not in baseline}
        items = menu_items(new)
        if items:
            return baseline, new, items, item
    raise Stop("no context menu appeared")


def close_menu(ntui, cc, baseline):
    from pywinauto.keyboard import send_keys
    send_keys("{ESC}")
    time.sleep(0.8)
    left = [w.window_text() or "<untitled>" for h, w in visible_windows(ntui, cc.process_id()).items() if h not in baseline]
    if left:
        send_keys("{ESC}")
        time.sleep(0.8)
        left = [w.window_text() or "<untitled>" for h, w in visible_windows(ntui, cc.process_id()).items() if h not in baseline]
    return left


def remove(grid, snapshot, row, cc, ntui, desktop, foreground):
    baseline, new, items, item = open_menu(grid, snapshot, row, cc, ntui, desktop, foreground)
    names = [(label(i), i.is_enabled()) for i in items]
    print("context menu:", names, flush=True)
    if MODE != "REMOVE":
        left = close_menu(ntui, cc, baseline)
        print("menu closed with Escape; windows left:", left, flush=True)
        return "discovered"
    chosen = [i for i in items if label(i) == "Remove" and i.is_enabled()]
    if len(chosen) != 1:
        close_menu(ntui, cc, baseline)
        raise Stop("exactly one enabled 'Remove' item expected; menu closed, nothing removed")
    if not selection_is_only(grid, item, row.index):
        close_menu(ntui, cc, baseline)
        raise Stop("the selection changed while the menu was open; nothing removed")
    try:
        chosen[0].iface_invoke.Invoke()
        how = "invoke"
    except Exception:
        chosen[0].click_input()
        how = "click"
    print("Remove dispatched once via", how, flush=True)
    time.sleep(2.0)
    from pywinauto.keyboard import send_keys
    for _ in range(3):
        dialogs = {h: w for h, w in visible_windows(ntui, cc.process_id()).items() if h not in baseline}
        dialogs = {h: w for h, w in dialogs.items() if not menu_items({h: w})}
        if not dialogs:
            break
        for h, w in dialogs.items():
            words = [t for t in ntui.texts(w, 12) if t and "licen" not in t.lower()]
            print("dialog:", repr(w.window_text()), words[:6], flush=True)
            yes = [b for b in w.descendants(control_type="Button") if label(b) in ("Yes", "OK")]
            if any("remov" in t.lower() for t in words + [w.window_text() or ""]) and yes:
                yes[0].click_input()
                print("dialog confirmed with", label(yes[0]), flush=True)
            else:
                send_keys("{ESC}")
                raise Stop("unexpected dialog after Remove; closed with Escape")
        time.sleep(1.5)
    return "removed"


def _run():
    import ntui
    from pywinauto import Desktop
    from win32gui import GetForegroundWindow

    if MODE not in ("DISCOVER", "REMOVE", "CHECK"):
        raise Stop("MODE must be DISCOVER, REMOVE or CHECK")
    cc = ntui.control_center()
    cc.set_focus()
    grid, before = audit(cc, "Before " + MODE.lower())
    found = matches(before)
    if MODE == "CHECK":
        # Read-only (install step 1 after the 15 Dec 09:04 removal): no row enabled, no DEMO FastFunded50K row at all.
        enabled = sorted((r.index + 1, account_label(r.account)) for r in before[0].values() if r.state is not False)
        print("DEMO FastFunded50K rows:", len(found), "| rows", before[2], flush=True)
        inv = sorted((r.index + 1, r.strategy, r.contract, r.state) for r in before[0].values() if r.account == ACCOUNT)
        print("DEMO inventory:", inv, flush=True)
        inv_key = sorted((x[1], x[2], x[3]) for x in inv)
        if inv_key not in (
            [("VORB Open", "MNQ MAR27", False)],
            [("FastEval50K", "MNQ 03-27", False), ("VORB Open", "MNQ MAR27", False)],
            [("FastEval50K", "MNQ MAR27", False), ("VORB Open", "MNQ MAR27", False)],
        ):   # R112 I4 + ff rule b: VORB off, with at most one disabled FastEval50K row
            raise Stop("the DEMO rows are not the expected VORB Open / MNQ MAR27 row (off) with at most one disabled FastEval50K row")
        if enabled or found:
            raise Stop("a row is enabled or unreadable, or a DEMO FastFunded50K row exists: " + repr(enabled) + " / " + str(len(found)))
        print("enabled accounts: []", flush=True)
        return
    if len(found) != 1:
        raise Stop("exactly one DEMO FastFunded50K / MNQ 03-27 row expected, found %d" % len(found))
    row = found[0]
    inv = sorted((r.strategy, r.contract, r.state) for r in before[0].values() if r.account == ACCOUNT and r.index != row.index)
    print("other DEMO rows:", inv, flush=True)
    if inv != [("VORB Open", "MNQ MAR27", False)]:   # R112 I4
        raise Stop("the other DEMO rows are not exactly the expected VORB Open / MNQ MAR27 row (off)")
    if row.state is not False or any(r.state is not False for r in before[0].values()):
        raise Stop("every row must be switched off (the target included); nothing done")
    print("target: DEMO / FastFunded50K /", row.contract, "| row", row.index + 1, "| state", row.state, flush=True)
    desktop = Desktop(backend="uia")
    outcome = remove(grid, before, row, cc, ntui, desktop, GetForegroundWindow)
    grid, after = audit(cc, "After " + MODE.lower())
    left = matches(after)
    if MODE == "DISCOVER":
        if after[2] != before[2] or signature(after[0].values()) != signature(before[0].values()):
            raise Stop("the grid changed during discovery")
        print("RESULT: discovery only, grid unchanged (%d rows)" % after[2], flush=True)
        return
    ok = (outcome == "removed" and after[2] == before[2] - 1 and not left
          and signature(after[0].values()) == signature(before[0].values(), skip=row.index)
          and all(r.state is False for r in after[0].values()))
    if not ok:
        raise Stop("removal not confirmed: rows %s -> %s, DEMO FastFunded50K rows left %d" % (before[2], after[2], len(left)))
    print("RESULT: old DEMO FastFunded50K row removed; rows %d -> %d; every other row unchanged and off" % (before[2], after[2]),
          flush=True)


def run():
    # As fp_4_disable.py: enlarge the Control Center for the scan, restore its size afterwards.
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
        message = str(exc) if isinstance(exc, Stop) else type(exc).__name__ + ": " + str(exc)[:160]
        sys.exit("STOP: " + message)
