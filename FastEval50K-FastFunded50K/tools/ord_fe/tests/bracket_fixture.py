"""Shared offline replay for the three kits. Only synthetic identifiers enter the fixtures."""
import ast
from datetime import datetime, timedelta
from pathlib import Path
import re

CAL = Path(__file__).resolve().parents[2] / "cal_fe/run_20261217"
STOP_TEMP, TARGET_TEMP = "b1" * 16, "c2" * 16
STOP, TARGET = "Stop loss", "Profit target"
CASES = {
    "dec17": None,
    "staggered": None,
    "early_terms": None,
    "split_oco": None,
    "split_no_oco": "ambiguous bracket",
    "early_stop": "bracket terms",
    "early_fill": "temporary bracket fill",
    "late_wait": "temporary bracket after final",
    "nonnumeric": "missing bracket provider",
    "return_reuse": "temporary bracket ID reused",
    "changed_stop": "bracket terms",
    "changed_limit": "bracket terms",
    "other_parent": "bracket parent",
    "action": "bracket action",
    "quantity": "bracket quantity",
    "oco": "bracket OCO",
    "filled": "temporary bracket fill",
    "state": "temporary bracket state",
    "reused": "temporary bracket ID reused",
    "two_temps": "competing temporary bracket",
    "ambiguous": "ambiguous bracket",
    "late": "temporary bracket after final",
    "missing": "missing bracket provider",
    "provider_fill": "bracket filled before switch",
    "numeric": "unpaired order",
    "collision": "temporary ID conflicts with database",
    "execution_collision": "temporary ID conflicts with database",
    "orphan_wait": "unpaired order",
}


def calibration_events():
    """Extract only event types, offsets, states and counts. Check both provider IDs against SQL."""
    receipt, = CAL.glob("1217_reconcile_CAL_201953_*.txt")
    orders = [ast.literal_eval(row.split(" | ")[0][9:]) for row in receipt.read_text().splitlines()
              if row.startswith("   order ")]
    entry, stop, target = orders
    assert stop[7] == target[7] == entry[0] + "_1"
    assert (float(stop[9]), float(target[8])) == (27455.25, 27485.25)
    providers = {STOP: stop[0], TARGET: target[0]}
    origin = datetime(2026, 12, 17, 18, 30)
    events = []
    for line in (CAL / "morning_sr_201827_final.txt").read_text().splitlines():
        if not line.startswith("log: 2026-12-17 18:30:"):
            continue
        offset = datetime.fromisoformat(line[5:28]) - origin
        msg = line[29:]
        callback = re.fullmatch(r"order (\d+) (Stop loss|Profit target) \((\S+)\) Sell (\w+) qty 1 filled (\d+) "
                                r"stop (\S+) limit (\S+) error NoError  OCO (\S+) at \S+", msg)
        retained = re.fullmatch(r"retaining account evidence (Stop loss|Profit target) (\S+) (\w+) filled (\d+)", msg)
        if callback:
            oid, name, parent, state, filled, sl, tp, oco = callback.groups()
            expected = stop if name == STOP else target
            assert oid == providers[name] and parent == entry[1] and oco == expected[7]
            assert (float(sl), float(tp)) == (float(expected[9]), float(expected[8]))
            kind = "order"
        elif retained:
            name, oid, state, filled = retained.groups()
            kind = "retained" if oid == providers[name] else "temporary"
            if kind == "temporary":
                assert re.fullmatch("[0-9a-f]{32}", oid) and not oid.isdigit()
        elif msg.startswith("waiting: unresolved account evidence Stop loss "):
            name, state, filled, kind = STOP, "Initialized", "0", "waiting"
        elif msg.startswith("waiting for sibling of Stop loss OCO "):
            name, state, filled, kind = STOP, "", "", "sibling"
        elif msg == "OCO cancellation reconciled":
            name, state, filled, kind = TARGET, "", "", "reconciled"
        else:
            continue
        events.append((offset, kind, name, state, filled))
    assert len(events) == 21
    return events


def replay(log, case):
    """Interleave the observed sequence with the fixture's ordinary cash and execution accounting."""
    first = next(row for row in log if row[24:].startswith("entry return "))
    signal, entry_id = first.split()[-2:]
    base = datetime.fromisoformat(first[:23])
    oco = entry_id + "_1"
    providers = {STOP: "789801", TARGET: "789802"}
    temps = {STOP: STOP_TEMP, TARGET: TARGET_TEMP}
    before_cash, before_exit, before_settlement, after_cash = [], [], [], []
    for offset, kind, name, state, filled in calibration_events():
        stamp = (base + offset).isoformat(" ", timespec="milliseconds") + " "
        oid = providers[name]
        if kind == "order":
            terms = "stop 27455.25 limit 0" if name == STOP else "stop 0 limit 27485.25"
            msg = (f"order {oid} {name} ({signal}) Sell {state} qty 1 filled {filled} {terms} "
                   f"error NoError  OCO {oco} at {(base+offset).isoformat()}0")
        elif kind == "waiting":
            msg = (f"waiting: unresolved account evidence {name} {temps[name]} {state} filled {filled}, "
                   "reconcile order identity and executions")
        elif kind == "sibling":
            msg = f"waiting for sibling of {name} OCO {oco}"
        elif kind == "reconciled":
            msg = "OCO cancellation reconciled"
        else:
            if kind == "temporary":
                oid = temps[name]
            msg = f"retaining account evidence {name} {oid} {state} filled {filled}"
        if offset <= timedelta(milliseconds=1284):
            before_cash.append(stamp + msg)
        elif offset < timedelta(milliseconds=14348):
            before_exit.append(stamp + msg)
        elif offset < timedelta(milliseconds=14390):
            before_settlement.append(stamp + msg)
        else:
            after_cash.append(stamp + msg)

    stop_note, target_note, wait, submitted = before_cash
    if case == "staggered":
        before_exit.insert(0, before_exit[0][:24] + target_note[24:].replace("Initialized", "Submitted"))
    elif case in ("early_terms", "early_stop", "early_fill"):
        early = submitted.replace("789801", STOP_TEMP).replace("OCO " + oco, "OCO ")
        if case == "early_stop":
            early = early.replace("27455.25", "27455.50")
        elif case == "early_fill":
            early = early.replace("filled 0", "filled 1")
        before_cash.insert(-1, early)
    elif case == "return_reuse":
        log.insert(log.index(first) + 1, first[:24] + f"entry return {signal} {STOP_TEMP}")
    elif case == "orphan_wait":
        before_cash[2] = wait.replace(STOP_TEMP, "ed"*16)
    elif case == "late_wait":
        before_exit.insert(0, before_exit[0][:24] + wait[24:])
    elif case == "nonnumeric":
        for rows in (before_cash, before_exit, before_settlement, after_cash):
            rows[:] = [row.replace("789802", "OTHER") for row in rows]
    elif case == "changed_stop":
        before_cash[-1] = submitted.replace("27455.25", "27455.50")
    elif case == "changed_limit":
        before_exit = [row.replace("27485.25", "27485.50") if "Sell Submitted" in row else row for row in before_exit]
    elif case == "other_parent":
        before_cash[-1] = submitted.replace(signal, "FPL9_" + "d"*32)
    elif case == "action":
        before_cash[-1] = submitted.replace("Sell", "BuyToCover")
    elif case == "quantity":
        before_cash[-1] = submitted.replace("qty 1", "qty 2")
    elif case == "oco":
        before_cash[-1] = submitted.replace(oco, entry_id + "_2")
    elif case == "filled":
        before_cash[0] = stop_note.replace("filled 0", "filled 1")
    elif case == "state":
        before_cash[0] = stop_note.replace("Initialized", "Working")
    elif case == "reused":
        before_cash[1] = target_note.replace(TARGET_TEMP, STOP_TEMP)
    elif case == "two_temps":
        before_cash.insert(1, stop_note.replace(STOP_TEMP, "ab"*16))
    elif case == "ambiguous":
        before_cash.append(submitted.replace("789801", "789899"))
    elif case == "late":
        before_exit.insert(0, before_exit[0][:24] + stop_note[24:])
    elif case == "missing":
        before_cash.pop()
        before_exit = [row for row in before_exit if STOP not in row]
    elif case == "provider_fill":
        before_cash[-1] = submitted.replace("filled 0", "filled 1")
    elif case == "numeric":
        before_cash = [row.replace(STOP_TEMP, "0"*26 + "789801") for row in before_cash]

    # Retain the original interleaving of the two posting bursts with callbacks.
    cursor = 0
    for prefix, rows in (("USD CashValue #1 ", before_cash), ("execution 789801_", before_exit),
                         ("USD CashValue #", before_settlement), ("cash observed ", after_cash)):
        pos = next(i for i in range(cursor, len(log)) if log[i][24:].startswith(prefix))
        log[pos:pos] = rows
        cursor = pos + len(rows) + 1
    # The ordinary fixtures timestamp the surrounding events to whole seconds.
    # Put them inside the corresponding millisecond gaps of the replay.
    for index in range(log.index(first) + 1, len(log)):
        line = log[index]
        if line in before_cash + before_exit + before_settlement + after_cash:
            continue
        millis = (1222 if index < log.index(before_cash[0]) else
                  1289 if index < log.index(before_exit[0]) else
                  14348 if index < log.index(before_settlement[0]) else
                  14390 if index < log.index(after_cash[0]) else 14393)
        log[index] = (base + timedelta(milliseconds=millis)).isoformat(" ", timespec="milliseconds") + line[23:]


def split_replay(log, case):
    """Two same-price, same-size fills. The second stop's provider callback arrives first."""
    idx = next(i for i, row in enumerate(log) if row[24:].startswith("USD CashValue #1 "))
    stamp = log[idx-1][:24]
    signal = next(row.split()[-2] for row in log if row[24:].startswith("entry return "))
    early, providers, terminal = [], [], []
    for lot, token in ((1, STOP_TEMP), (2, TARGET_TEMP)):
        group = "789800_" + str(lot)
        tail = f" error NoError  OCO {group} at {stamp[:19].replace(' ', 'T')}"
        sl = f"Stop loss ({signal}) Sell Submitted qty 2 filled 0 stop 27450.25 limit 0" + tail
        tp = f"Profit target ({signal}) Sell Cancelled qty 2 filled 0 stop 0 limit 27495.25" + tail
        early.append(stamp + f"retaining account evidence Stop loss {token} Initialized filled 0")
        early.append(stamp + f"order {token} " + (sl if case == "split_oco" else sl.replace(group, "")))
        provider = stamp + f"order {789799 + 2*lot} " + sl
        providers.insert(0, provider)
        terminal.extend([provider.replace("Submitted", "Cancelled"), stamp + f"order {789800 + 2*lot} " + tp])
    log[idx:idx] = early + providers + terminal


def ordinary_case(case, reason):
    def test(self):
        if case.startswith("split_"):
            self.begin("40", debit="0.94", rt="1.88")
            self.f.burst("split", "equal_lots")
            split_replay(self.f.log, case)
        else:
            self.begin(debit="0.94", rt="1.88")
            self.f.burst("stop")
            replay(self.f.log, case)
        if case == "collision":
            self.f.db_collision = STOP_TEMP
        if case == "execution_collision":
            self.f.execution_collision = STOP_TEMP
        evidence = self.check(reason=reason)
        self.assertEqual(evidence["reconciled"], reason is None)
        for token in (STOP_TEMP, TARGET_TEMP):
            self.assertNotIn(token, str(evidence))
    return test
