"""Synthetic, structurally complete funded DEMO history for FastFunded50K v6 offline tests."""
from datetime import datetime, timedelta
import json
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
terms = (ROOT / "demo_reconcile2.py").read_text()
exec(terms[terms.index("BASE_INSTRUMENT"):terms.index("KEYS17")])
NAME = "DEMO" + "9" * 8
OTHER_NAME = "DEMO" + "8" * 8
RID = "a" * 32
MVID = "12345678-abcd-1234-1234-123456789012"
FIRST = "2026-12-18"
START = "2026-12-17T17:04:00"
BASE_CASH = 50565.08
OPEN = 50574.08
PRODUCT = "MNQ MAR27"
ACTION = ("Buy", "Buy to cover", "Sell", "Sell short")
CS = ("Buy", "BuyToCover", "Sell", "SellShort")
KIND = ("Limit", "Market", "MIT", "Stop Limit", "Stop Market")


def ticks(t):
    d = t + timedelta(hours=6) - datetime.min
    return ((d.days * 86400 + d.seconds) * 1000000 + d.microseconds) * 10


def tab(t):
    return (datetime.min + timedelta(microseconds=t // 10, hours=-6)).strftime("%m/%d/%Y %I:%M:%S %p")


def iso(t):
    return (t + timedelta(hours=6)).strftime("%Y-%m-%dT%H:%M:%S.0000000Z")


class Fixture:
    def __init__(self, root, size="1", debit="0.45", account=NAME, extra_accounts=(),
                 start_balance=BASE_CASH, fresh=False, opening_cash=None, opening_floor=None,
                 strategies=None, emit_reminder=True, rt="1"):
        self.root = root
        self.size, self.debit = size, debit
        self.account = account
        self.start_balance = float(start_balance)
        self.mode = "funded"
        self.funded_version = "11"
        self.status = ""
        self.emit_reminder = emit_reminder
        self.day = FIRST
        self.orders, self.fills, self.log, self.seq = [], [], [], 0
        self.folder = root / "Documents/NinjaTrader 8"
        (self.folder / "db").mkdir(parents=True)
        (self.folder / "FastFunded50K").mkdir()
        self.conn = sqlite3.connect(self.folder / "db/NinjaTrader.sqlite")
        self.conn.executescript("""
        CREATE TABLE Accounts (Id, Name, DisplayName);
        CREATE TABLE Orders (Id INTEGER PRIMARY KEY, Account, OrderId, Name, OrderAction, OrderType, Quantity, Filled, OrderState, Oco, LimitPrice, StopPrice, Time, Instrument, AvgFillPrice);
        CREATE TABLE Executions (Id INTEGER PRIMARY KEY, Account, Time, IsEntry, IsExit, Quantity, Price, Commission, Fee, Name, OrderId, ExecutionId, MarketPosition, Instrument);
        """)
        self.conn.execute("INSERT INTO Accounts VALUES(7, ?, ?)", (account, account))
        for idx, other in enumerate(extra_accounts, 8):
            self.conn.execute("INSERT INTO Accounts VALUES(?, ?, ?)", (idx, other, other))
        if not fresh:
            for key, fields in BASE_ORDER_TERMS.items():
                time, avg = BASE_ORDER_EXTRA[key]
                self.orders.append([key, *fields, time, BASE_INSTRUMENT, avg])
            for key, (entry, exit_, qty, price, name, oid, side) in BASE_EXEC_TERMS.items():
                t, fee, com = BASE_EXEC_EXTRA[key]
                self.fills.append([t, entry, exit_, qty, price, com, fee, name, oid, key, side, BASE_INSTRUMENT])
            old, t = "c" * 32, datetime.fromisoformat("2026-12-16T18:30")
            prior = "FPL1_" + old
            self.order("789100", prior, 0, 1, 1, 1, t, avg=25000)
            self.order("789101", "Stop loss", 2, 4, 1, 0, t, "789100_1", stop=24990)
            self.order("789102", "Profit target", 2, 0, 1, 0, t, "789100_1", limit=25020)
            self.order("789103", "FPX1_" + prior, 2, 1, 1, 1, t, avg=25005)
            self.fill("789100", 1, 1, 25000, prior, 0, t, True)
            self.fill("789103", 1, 1, 25005, "FPX1_" + prior, 1, t, False)
            self.note(t, f"startup {account} MNQ 03-27, run={old}, stateOk=True, orders and prices connected=True, flat=True, recovery required=False ")
            self.note(t, f"watchdog started, heartbeat C:\\x\\{account}.txt.heartbeat, run={old}")
            self.note(t, "HOLD: commission unverified, reconcile calibration trade and cash manually (no new entries until restart)")
            self.note(t, "additional safety fault: trade cash or cleanup unconfirmed for 60 seconds")
            self.note(t, f"watchdog stopped, recovery required=True {prior}, stateOk=True, validated=True, run={old}")
        t = datetime.fromisoformat(START)
        self.note(t, f"session close enabled=True, seconds=30, tick=0.25, point value=2, fees per micro={rt}")
        self.note(t, f"trading hours CME US Index Futures ETH / CME US Index Futures ETH, cash sessions 120, ranges 125, MaxMicros {size}, quantity Strategy, brackets PerEntryExecution")
        self.note(t, f"FastFunded50K v6, module {MVID}, Calculate=OnBarClose")
        self.note(t, f"startup {account} MNQ 03-27, run={RID}, stateOk=True, orders and prices connected=True, flat=True, recovery required=False ")
        self.cash = self.start_balance if opening_cash is None and fresh else (OPEN if opening_cash is None else float(opening_cash))
        if rt == "1.88":
            self.cash = BASE_CASH
        if opening_floor is None:
            self.floor = -2000.0 if fresh else max(-2000.0, min(self.cash - self.start_balance - 2000.0, 100.0))
        else:
            self.floor = float(opening_floor)
        self.day = None
        self.session(t, FIRST)
        self.note(t, f"live on MNQ 03-27, start {self.start_balance:.2f}, yardstick 75.00, active contract True, mode funded 11, status trading")
        self.note(t, f"watchdog started, heartbeat C:\\x\\{account}.txt.heartbeat, run={RID}")
        if strategies is None:
            rows = [] if fresh else [[account, "VORB Open", "MNQ MAR27", False]]
            rows.extend([["Playback101", "LegacyStrat", "MNQ MAR27", False] for _ in range(269)])
        else:
            rows = [list(r) for r in strategies]
        self.root.joinpath("strategies.json").write_text(json.dumps(rows))

    def _maybe_reminder(self, t):
        avail = min(self.model, self.cash - self.start_balance) - 4100.0
        if self.emit_reminder and avail >= 500.0:
            self.note(t, f"funded: {avail:.2f} above buffer and reserve, verify cycle profit >= 500 and best day <= 40% before payout")

    def session(self, t, day):
        if self.day is not None and day != self.day:
            self.note(t, f"prior confirmed close {self.day} profit {self.cash - self.start_balance:.2f}")
            self.floor = max(self.floor, min(self.cash - self.start_balance - 2000.0, 100.0))
        self.day, self.pnl, self.model = day, 0.0, self.cash - self.start_balance
        self.note(t, f"session {day}, confirmed cash {self.cash:.2f}, model {self.model:.2f}, floor {self.floor:.2f}, room {self.model - self.floor:.2f}, daily 0.00, status trading")
        self._maybe_reminder(t)

    def note(self, t, msg):
        self.log.append(t.strftime("%Y-%m-%d %H:%M:%S.000 ") + msg)

    def order(self, oid, name, action, type_, qty, filled, t, oco="", limit=0, stop=0, avg=0):
        self.orders.append([oid, name, action, type_, qty, filled, 2 if qty == filled else 1, oco, limit, stop, ticks(t), BASE_INSTRUMENT, avg])

    def fill(self, oid, idx, qty, price, name, side, t, entry, fee=0):
        self.fills.append([ticks(t), int(entry), int(not entry), qty, price, fee, 0, name, oid, f"{oid}_{idx}", side, BASE_INSTRUMENT])

    def trade(self, slot="midday", multi=False, early=False, short=False, offset=0, qty_override=None, st=60, tg=120, exit_pts=2.0):
        hm, cutoff, flat = {"night": ("02:00", "08:00", "08:30"), "open": ("09:15", "10:30", "11:15"),
                            "midday": ("11:30", "11:45" if early else "14:15", "12:14" if early else "14:30")}[slot]
        t = datetime.fromisoformat(self.day + "T" + hm) + timedelta(minutes=offset)
        end = t + timedelta(minutes=4)
        side = -1 if short else 1
        if qty_override is not None:
            qty = qty_override
            lots = [(qty, 25000.0)]
        else:
            qty = 5 if multi else 1
            lots = [(2, 25000.0), (3, 25000.25)] if multi else [(1, 25000.0)]
        n = len(self.fills) + 1
        oid = str(790000 + 10 * n)
        signal = ("FPS" if short else "FPL") + str(n) + "_" + f"{n:032x}"
        ea, xa = (3, 1) if short else (0, 2)
        ep = sum(q * p for q, p in lots) / qty
        fee = .5 if self.debit == "-1" else 0
        # R148 F1: FastFunded50K reconciles before an eligible entry and writes a same-day session record (plus reminder if >= 4600).
        room_now = min(self.model, self.cash - self.start_balance) - self.floor
        self.note(t, f"session {self.day}, confirmed cash {self.cash:.2f}, model {self.model:.2f}, floor {self.floor:.2f}, room {room_now:.2f}, daily {self.pnl:.2f}, status trading")
        self._maybe_reminder(t)
        self.note(t, f"recovery marker installed for {signal}, entry cutoff CT {self.day}T{cutoff}:00")
        self.note(t, f"submitting {slot} entry {signal} side {side} qty {qty} stop {st} target {tg} ticks, CT deadline {self.day}T{flat}:00, cash {self.cash:.2f}, model {self.model:.2f}, room {room_now:.2f}")
        self.order(oid, signal, ea, 1, qty, qty, t, avg=ep)
        self.note(t, f"entry return {signal} {oid}")
        for i, (q, p) in enumerate(lots, 1):
            self.fill(oid, i, q, p, signal, int(short), t, True, fee * q)
            self.note(t, f"execution {oid}_{i} order {oid} {signal} {CS[ea]} qty {q} price {p} signal  at {t.isoformat()} commission {fee * q}")
            self.order(str(int(oid) + i * 2 - 1), "Stop loss", xa, 4, q, 0, end, f"{oid}_{i}", stop=p - side * st * 0.25)
            target = p + side * tg * 0.25
            hit = q if multi and qty_override is None and i == 1 else 0
            self.order(str(int(oid) + i * 2), "Profit target", xa, 0, q, hit, end, f"{oid}_{i}", limit=target, avg=target if hit else 0)
        before = self.seq
        self.seq += 1
        debit = fee or float(self.debit)
        self.note(t, f"USD CashValue #{self.seq} {self.cash - qty * debit:.2f} UTC {iso(t)}")
        value = closed = 0
        for i, (q, p) in enumerate(lots, 1):
            if multi and qty_override is None and i == 1:
                exitname, xo, xp = "Profit target", str(int(oid) + 2), p + side * tg * 0.25
            else:
                exitname, xo, xp = "FPX1_" + signal, str(int(oid) + 6), p + side * exit_pts
                self.order(xo, exitname, xa, 1, q, q, end, avg=xp)
                self.note(end, f"exit (end of the slot) checking {exitname} qty {q} signed {side*q}")
                self.note(end, f"{exitname} returned order {xo}")
            self.fill(xo, 1, q, xp, exitname, int(not short), end, False, fee * q)
            self.note(end, f"execution {xo}_1 order {xo} {exitname} {CS[xa]} qty {q} price {xp} signal {signal} at {end.isoformat()} commission {fee * q}")
            closed += q
            value += q * xp
            self.note(end, f"applied {xo}_1 on {self.day}, entry qty {qty}, closed {closed}, remaining {qty - closed}")
        gross = side * (value - ep * qty) * 2
        net = gross - 2 * qty
        self.pnl += net
        self.model += net
        self.note(end, f"cash expected {self.cash + gross - qty:.2f} from {self.cash:.2f}, gross {gross:.2f}, modeled net {net:.2f}, execution fees {qty * fee * 2}, execution sequence {self.seq}")
        self.note(end, f"realized model {self.day} {net:.2f}")
        self.cash += gross - qty
        self.note(end, f"closed {'short' if short else 'long'} {qty} micros, {ep} -> {value / qty} ({exitname}), model {self.model:.2f}, daily {self.pnl:.2f} on {self.day}")
        self.seq += 1
        self.note(end, f"USD CashValue #{self.seq} {self.cash:.2f} UTC {iso(end)}")
        self.note(end, f"cash observed {self.cash:.2f}, update {self.cash:.2f} sequence {self.seq}, pre-trade sequence {before}")
        self.note(end, f"cash confirmed {self.cash:.2f}, real profit {self.cash - self.start_balance:.2f}, model {self.model:.2f}, sizing {min(self.model, self.cash - self.start_balance):.2f}")
        self.note(end, f"retired {signal}, flat and cleaned up, recovery marker cleared, status trading")

    def burst(self, route, variant=""):
        """R149 amounts and 100 ns precision on an ordinary midday reservation."""
        multi = route in ("split", "partial")
        lots = [2, 3] if route == "split" else [3 if multi else 1]
        if variant == "equal_lots":
            lots = [2, 2]
        qty = sum(lots)
        t = datetime.fromisoformat(self.day + "T11:30:00")
        end = datetime.fromisoformat(self.day + "T14:30:00") if route == "timed" else t + timedelta(seconds=13)
        entry_price = 27465.25
        st = 40 if route == "stop" else 60
        limit = entry_price + st*.5
        exit_price = {"stop": 27455, "target": limit}.get(route, entry_price + 2)
        gross = qty * 2 * (exit_price - entry_price)
        size = 5 if multi else 1
        oid, sig = "789800", "FPL1_" + "f"*32
        self.session(t, self.day)
        self.note(t, f"recovery marker installed for {sig}, entry cutoff CT {self.day}T14:15:00")
        self.note(t, f"submitting midday entry {sig} side 1 qty {size} stop {st} target {2*st} ticks, CT deadline {self.day}T14:30:00, cash {self.cash:.2f}, model {self.model:.2f}, room {self.model-self.floor:.2f}")
        self.order(oid, sig, 0, 1, size, qty, t, avg=entry_price)
        self.note(t, f"entry return {sig} {oid}")
        for i, q in enumerate(lots, 1):
            entry_at = t + timedelta(milliseconds=236)
            self.fill(oid, i, q, entry_price, sig, 0, entry_at, True)
            self.note(t, f"execution {oid}_{i} order {oid} {sig} Buy qty {q} price {entry_price} signal  at {entry_at.isoformat()} commission 0")
            stop, target = route == "stop", route == "target"
            self.order(str(789800+i*2-1), "Stop loss", 2, 4, q, q if stop else 0, end,
                       f"{oid}_{i}", stop=entry_price-st*.25, avg=exit_price if stop else 0)
            self.order(str(789800+i*2), "Profit target", 2, 0, q, q if target else 0, end,
                       f"{oid}_{i}", limit=limit, avg=exit_price if target else 0)
        if size != qty:
            self.note(t, "cancellation requested for remaining " + sig)

        def post(at, amount, fraction):
            self.seq += 1
            self.note(at, f"USD CashValue #{self.seq} {amount:.2f} UTC {iso(at)[:-8]}{fraction:07d}Z")

        def components(at, origin, fraction, side):
            values = [origin - qty*d for d in (.35, .54, .55, .94)]
            offsets = [0]*4
            if side == "exit":
                if variant == "excess":
                    values[-1] -= .01
                if variant == "short":
                    values[-1] += .01
                if variant == "credit":
                    values[1] = values[0]+.01
                if variant == "restore":
                    values[1] = origin
                if variant == "offpath":
                    values[1] = self.cash
                if variant == "early_exit":
                    at -= timedelta(seconds=2)
                if variant in ("boundary", "late"):
                    offsets = [0, 20000, 40000, 50000 + int(variant == "late")]
                if variant == "reversed":
                    offsets[1] = 1
            elif variant == "early_entry":
                at -= timedelta(seconds=2)
            elif variant == "late_entry":
                offsets[-1] = 50001
            for i, value in enumerate(values):
                post(at, value, fraction+offsets[i])
                if variant == "duplicate":
                    post(at, value, fraction+offsets[i])

        components(t + timedelta(seconds=1), self.cash, 2364576, "entry")
        executed = self.seq
        closer, xo = {"stop": ("Stop loss", "789801"), "target": ("Profit target", "789802")}.get(
            route, ("FPX1_"+sig, "789806"))
        if closer.startswith("FPX"):
            why = "scheduled CT deadline "+self.day+"T14:30:00" if route == "timed" else "end of the slot"
            self.note(end, "exit wanted: "+why)
            self.note(end, f"exit ({why}) checking {closer} qty {qty} signed {qty}")
            self.order(xo, closer, 2, 1, qty, qty, end, avg=exit_price)
            self.note(end, f"{closer} returned order {xo}")
        closed = 0
        for i, q in enumerate(lots, 1):
            exit_at = end + timedelta(milliseconds=385)
            self.fill(xo, i, q, exit_price, closer, 1, exit_at, False)
            self.note(end, f"execution {xo}_{i} order {xo} {closer} Sell qty {q} price {exit_price} signal {sig} at {exit_at.isoformat()} commission 0")
            closed += q
            self.note(end, f"applied {xo}_{i} on {self.day}, entry qty {qty}, closed {closed}, remaining {qty-closed}")
        self.pnl = gross - 2*qty
        self.model += self.pnl
        prior = self.cash
        self.cash = prior + gross - qty*1.88
        self.note(end, f"cash expected {self.cash:.2f} from {prior:.2f}, gross {gross:.2f}, modeled net {self.pnl:.2f}, execution fees 0, execution sequence {executed}")
        self.note(end, f"realized model {self.day} {self.pnl:.2f}")
        self.note(end, f"closed long {qty} micros, {entry_price} -> {exit_price} ({closer}), model {self.model:.2f}, daily {self.pnl:.2f} on {self.day}")
        at = end + timedelta(seconds=1)
        components(at, prior - qty*.94, 3717329, "exit")
        post(at, self.cash, 3862444)
        self.note(at, f"cash observed {self.cash:.2f}, update {self.cash:.2f} sequence {self.seq}, pre-trade sequence 0")
        self.note(at, f"cash confirmed {self.cash:.2f}, real profit {self.cash-BASE_CASH:.2f}, model {self.model:.2f}, sizing {self.model:.2f}")
        self.note(at, f"retired {sig}, flat and cleaned up, recovery marker cleared, status trading")
        if variant == "interleaved":
            # Only the first two contracts are filled for component one.
            # The second callback precedes the remaining three components.
            k = next(j for j,l in enumerate(self.log) if "USD CashValue #1 " in l)
            self.log[k-1], self.log[k] = self.log[k], self.log[k-1]
        if variant in ("before_fill", "before_partial"):
            j = next(j for j,l in enumerate(self.log) if "execution 789800_" in l)
            k = next(j for j,l in enumerate(self.log) if "USD CashValue #1 " in l)
            pos = j + int(variant == "before_partial")
            self.log[pos:k+4] = self.log[k:k+4] + self.log[pos:k]
        if variant == "after_exit":
            k = next(j for j,l in enumerate(self.log) if "USD CashValue #1 " in l)
            j = next(j for j,l in enumerate(self.log) if "cash expected" in l)
            self.log[k:j] = self.log[k+4:j] + self.log[k:k+4]

    def submission(self, temp, fpx=False, case="valid"):
        """Replay a v44 return for the last single-lot trade. Keep DB and execution IDs final."""
        order = self.orders[-1 if fpx else -4]
        oid, name, action = order[:3]
        link = self.orders[-4][1] if fpx else ""
        prefix = f"{name} returned order " if fpx else f"entry return {name} "
        i = next(i for i, line in enumerate(self.log) if line[24:] == prefix + oid)
        stamp = self.log[i][:24]
        when = stamp[:19].replace(" ", "T")
        ret = stamp + prefix + temp
        retained = stamp + f"retaining account evidence {name} {temp} Initialized filled 0"
        events = [stamp + f"order {oid} {name} ({link}) {CS[action]} {state} qty 1 filled 0 "
                  f"stop 0 limit 0 error NoError  OCO  at {when}.0000000" for state in ("Submitted", "Accepted")]
        rows = [ret, retained, *events]
        if case == "no_evidence":
            rows.remove(retained)
        elif case == "wrong_return":
            wrong = "FPX2_" + link if fpx else "FPL9_" + "c"*32
            rows[0] = ret.replace(name, wrong)
        elif case == "other_name":
            rows[1] = retained.replace(name, "Other")
        elif case == "duplicate":
            rows.insert(0, ret)
        elif case == "late":
            rows.append(retained)
        elif case == "state":
            rows[1] = retained.replace("Initialized", "Submitted")
        elif case == "different":
            rows[1] = retained.replace(temp, "c"*32)
        elif case == "numeric":
            rows = [stamp + prefix + "799999", *events]
        elif case == "missing":
            rows = [ret, retained]
        elif case == "earlier":
            rows.insert(0, events[0])
        elif case == "ambiguous":
            rows[-1] = events[-1].replace(oid, "799999")
        elif case == "collision":
            self.db_collision = temp
        self.log[i:i+1] = rows

    def save(self, when, case="ok"):
        def put(ext, text):
            (self.folder / "FastFunded50K" / (self.account + "." + ext)).write_text(text)

        def heartbeat(t, run):
            return (f"dispatchUtc={iso(t)}\nlastCompletedAuditUtc={iso(t)}\ncompleted=True\nheld=False\nrun={run}\n"
                    "manualHold=False\nstateOk=True\nvalidated=True\nrecoveryRequired=False\n")

        t = datetime.fromisoformat(when)
        self.root.joinpath("case").write_text(case)
        self.root.joinpath("time").write_text(when)
        put("manual.gate", "")
        put("lock", "")
        put("log", "\r\n".join(self.log) + "\r\n")
        put("txt", f"""format=9
account={self.account}
mode={self.mode}
FundedVersion={self.funded_version}
start={self.start_balance}
floor={self.floor}
status={self.status}
lastEod={self.day}
confirmedProfit={self.cash - self.start_balance}
confirmedDate={self.day}
modelProfit={self.model}
modelDate={self.day}
dayPnl={self.pnl}
dayPnlDate={self.day}
recoveryRequired=0
pendingSignal=
pendingDate=
""")
        if case == "stale":
            t -= timedelta(minutes=5)
        put("txt.heartbeat", heartbeat(t, RID))
        second = heartbeat(t + timedelta(seconds=0 if case == "stalled" else 7), "b" * 32 if case == "run" else RID)
        self.root.joinpath("second").write_text(second)
        self.conn.execute("DELETE FROM Orders")
        self.conn.execute("DELETE FROM Executions")
        self.conn.executemany("INSERT INTO Orders VALUES(NULL,7,?,?,?,?,?,?,?,?,?,?,?,?,?)", self.orders)
        self.conn.executemany("INSERT INTO Executions VALUES(NULL,7,?,?,?,?,?,?,?,?,?,?,?,?)", self.fills)
        if getattr(self, "db_collision", None):
            # Keep the tab parseable so the ledger also sees the conflicting DB ID.
            self.conn.execute("UPDATE Orders SET OrderId=? WHERE OrderId=?", (self.db_collision, self.orders[-3][0]))
        if getattr(self, "execution_collision", None):
            self.conn.execute("UPDATE Executions SET ExecutionId=? WHERE ExecutionId=?",
                              (self.execution_collision, self.fills[-1][9]))
        self.conn.commit()
        a = "Account display name"
        rows = {"Orders": [], "Executions": [], "Positions": [], "Accounts": [
            {"": "Connected", "Display name": self.account, "Connection": "Simulation",
             "Cash value": f"\u0024{self.cash + (1 if case == 'cash' else 0):,.2f}"}]}
        pos = {a: self.account, "Instrument": PRODUCT, "Quantity": "1", "Side": "Long"}
        if case == "position":
            rows["Positions"].append(pos)
        for key, name, act, typ, q, f, status, oco, limit, stop, time, _, avg in self.orders:
            rows["Orders"].append({a: self.account, "ID": key, "Name": name, "Instrument": PRODUCT, "Action": ACTION[act],
               "Type": KIND[typ], "Quantity": str(q), "Filled": str(f), "State": "Filled" if status == 2 else "Cancelled",
               "OCO": oco, "Limit": str(limit), "Stop": str(stop), "Time": tab(time), "Avg. price": str(avg), "Strategy": "FastFunded50K"})
        if case == "working" and len(rows["Orders"]) > 2:
            rows["Orders"][2]["State"] = "Working"
        elif case == "working":
            rows["Orders"].append({a: self.account, "ID": "799999", "Name": "FPL9_working", "Instrument": PRODUCT, "Action": "Buy",
               "Type": "Market", "Quantity": "1", "Filled": "0", "State": "Working", "OCO": "", "Limit": "0", "Stop": "0",
               "Time": tab(ticks(t)), "Avg. price": "0", "Strategy": "FastFunded50K"})
        for time, entry, _, q, price, com, fee, name, oid, key, side, _ in self.fills:
            rows["Executions"].append({a: self.account, "ID": key, "Order ID": oid, "Name": name, "Instrument": PRODUCT,
                "Action": "Sell" if side else "Buy", "Quantity": str(q), "Price": str(price), "Time": tab(time),
                "Commission": f"\u0024{com + fee:.2f}", "E/X": "Entry" if entry else "Exit"})
        cols = {
            "Orders": [a, "ID", "Name", "Instrument", "Action", "Type", "Quantity", "Filled", "State",
                       "OCO", "Limit", "Stop", "Time", "Avg. price", "Strategy"],
            "Executions": [a, "ID", "Order ID", "Name", "Instrument", "Action", "Quantity", "Price",
                           "Time", "Commission", "E/X"],
            "Positions": [a, "Instrument", "Quantity", "Side"],
            "Accounts": ["", "Display name", "Connection", "Cash value"],
        }
        if case == "incomplete":
            cols["Orders"].remove("ID")
        self.root.joinpath("view.json").write_text(json.dumps(dict(rows=rows, cols=cols)))
