"""Exercise the shipped reconciliation job on real, private SQLite files and matching tabs."""

import json
import re
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from evidence import DAY, EVENING, SIGNAL, RUN, record, startup, trade, outage, stopped, d1_evidence

HISTORY = json.loads((Path(__file__).parent / "fixtures/history.json").read_text())
INSTR = HISTORY["BASE_INSTRUMENT"]
ACCOUNT = "DEMO7654321"
ORIGIN = datetime(1, 1, 1)
CST = timedelta(hours=6)
SUCCESS = "RESULT: RECONCILED"


def ticks(t):
    elapsed = datetime.fromisoformat(EVENING + "T18:" + t) + CST - ORIGIN
    return (elapsed.days * 86400 + elapsed.seconds) * 10_000_000


def stamp(t):
    return (ORIGIN + timedelta(microseconds=t // 10) - CST).strftime("%m/%d/%Y %I:%M:%S %p")


def history():
    orders = []
    executions = []
    for oid, terms in HISTORY["BASE_ORDER_TERMS"].items():
        when, avg = HISTORY["BASE_ORDER_EXTRA"][oid]
        orders.append([oid, *terms, when, INSTR, avg])
    for eid, terms in HISTORY["BASE_EXEC_TERMS"].items():
        when, commission, fee = HISTORY["BASE_EXEC_EXTRA"][eid]
        executions.append([when, *terms[:4], commission, fee, *terms[4:6], eid, terms[6], INSTR])
    return orders, executions


def database(c, orders, executions, cash, marked, logs):
    docs = c.root / "docs"
    (docs / "db").mkdir(exist_ok=True)
    files = docs / "FastEval50K"
    files.mkdir(exist_ok=True)
    db = sqlite3.connect(docs / "db/NinjaTrader.sqlite")
    with db:
        db.executescript("""
        DROP TABLE IF EXISTS Accounts;
        DROP TABLE IF EXISTS Orders;
        DROP TABLE IF EXISTS Executions;
        CREATE TABLE Accounts(Id INTEGER PRIMARY KEY, Name TEXT, DisplayName TEXT);
        CREATE TABLE Orders(Id INTEGER PRIMARY KEY,Account,OrderId,Name,OrderAction,OrderType,Quantity,
          Filled,OrderState,Oco,LimitPrice REAL,StopPrice REAL,Time,Instrument,AvgFillPrice REAL);
        CREATE TABLE Executions(Id INTEGER PRIMARY KEY,Account,Time,IsEntry,IsExit,Quantity,Price REAL,
          Commission REAL,Fee REAL,Name,OrderId,ExecutionId,MarketPosition,Instrument);
        """)
        db.execute("INSERT INTO Accounts VALUES (1,?,?)", (ACCOUNT, ACCOUNT))
        db.executemany("INSERT INTO Orders VALUES(NULL,1,?,?,?,?,?,?,?,?,?,?,?,?,?)", orders)
        db.executemany("INSERT INTO Executions VALUES(NULL,1,?,?,?,?,?,?,?,?,?,?,?,?)", executions)
    db.close()
    rec = dict(account=ACCOUNT, **record(marked))
    (files / (ACCOUNT + ".txt")).write_text("".join(f"{k}={v}\n" for k, v in rec.items()))
    (files / (ACCOUNT + ".log")).write_text("\n".join(logs).replace("DEMO", ACCOUNT) + "\n")
    common = {"Account display name": ACCOUNT, "Instrument": "MNQ MAR27"}
    grid = {
        "Orders": [],
        "Executions": [],
        "Positions": [],
        "Accounts": [
            {
                "": "Connected",
                "Display name": ACCOUNT,
                "Connection": "Simulation",
                "Cash value": f"${cash:,.2f}",
            }
        ],
    }
    for oid, name, act, typ, qty, filled, state, oco, limit, stop, when, _, avg in orders:
        grid["Orders"].append(
            dict(
                common,
                ID=oid,
                Name=name,
                Action={0: "Buy", 2: "Sell"}[act],
                Type={0: "Limit", 1: "Market", 4: "Stop Market"}[typ],
                Quantity=str(qty),
                Filled=str(filled),
                State={1: "Cancelled", 2: "Filled"}[state],
                OCO=oco,
                Limit=str(limit),
                Stop=str(stop),
                Time=stamp(when),
                Strategy="FastEval50K",
                **{"Avg. price": f"{avg:.8f}"},
            )
        )
    for when, entry, _, qty, price, commission, fee, name, oid, eid, side, _ in executions:
        grid["Executions"].append(
            dict(
                common,
                ID=eid,
                Name=name,
                Action=["Buy", "Sell"][side],
                Quantity=str(qty),
                Price=str(price),
                Commission=f"${commission + fee:.2f}",
                Time=stamp(when),
                **{"E/X": "Entry" if entry else "Exit", "Order ID": oid},
            )
        )
    view = {name: dict(count=len(rows), other=0, rows=rows) for name, rows in grid.items()}
    (c.root / "view.json").write_text(json.dumps(view))


def reconcile(c, mode, baseline="{}", vrt="1.88", cash_only="-1", entry="50689.64"):
    values = dict(
        MODE=mode,
        DAY=DAY,
        DRILL="18:30",
        RUN=RUN,
        DRILL_KIND="D1",
        DRILL_SIDE="1",
        VERIFIED_RT=vrt,
        CASH_ONLY=cash_only,
        ENTRY_CASH=entry,
        PRE_BASELINE=baseline,
    )
    src = (c.kit / "drill_reconcile.py").read_text()
    for k, v in values.items():
        token = "__" + k + "__"
        if k == "CASH_ONLY" and token not in src:
            continue
        # Keep the surrounding literal, including r'''...''' for JSON.
        c.require(token in src, "missing reconcile placeholder " + token)
        src = src.replace(token, v)
    rendered = c.root / "account_job.py"
    # session match 16 Dec — use drill_reconcile.sh's renderer where provided.
    # It embeds observations.py, the archived PRE, IDs and verified fault
    # times. The original token checks above still apply to both templates.
    if (c.kit / "baseline.py").is_file():
        if mode == "POST":
            c.configure(evening=EVENING, VERIFIED_RT=vrt, CASH_ONLY=cash_only)
            d1_evidence(c)
            (c.out / "pre_baseline.json").write_text(baseline)
        job = c.python(
            "baseline.py", c.out, "render", c.kit / "drill_reconcile.py", rendered,
            mode, DAY, entry, RUN, "18:30", "D1", "1", vrt, cash_only,
        )
        c.require(job.returncode == 0 and rendered.is_file(), "reconciliation evidence render failed")
    else:
        rendered.write_text(src)
    r = c.python(rendered)
    c.require(
        r.returncode in (0, 1, 2)
        and "RESULT: " in r.stdout
        and not re.search(r"UNRESOLVED: \w*(Error|Exception)\b", r.stdout),
        "reconcile interface or fixture error",
    )
    return r


def baseline(c):
    database(c, *history(), 50690.58, False, [])
    pre = reconcile(c, "PRE")
    snap = re.search("^BASELINE_JSON: (.*)$", pre.stdout, re.M)
    c.require(pre.returncode == 0 and SUCCESS in pre.stdout and snap, "full history PRE control rejected")
    return snap[1]


def post(c, pre, flaw=None):
    orders, execs = history()
    begin, end = ticks("30:01"), ticks("32:40")
    logs = startup() + trade() + outage() + [stopped("46:00.000")]
    options = {}
    price = 20990.0
    if flaw == "outside_run":
        begin += 86400 * 10_000_000
        end += 86400 * 10_000_000
    if flaw == "reversed_marker":
        i = len(startup())
        logs[i], logs[i + 1] = logs[i + 1].replace("00.200", "00.100"), logs[i].replace("00.100", "00.200")
    target = flaw == "target_price"
    if target:
        price = 21019.75
    orders.extend(
        [
            ["900001", SIGNAL, 0, 1, 1, 1, 2, "", 0.0, 0.0, begin, INSTR, 21000.0],
            [
                "900002",
                "Stop loss",
                2,
                4,
                1,
                int(not target),
                1 if target else 2,
                "900001_1",
                0.0,
                20990.0,
                end,
                INSTR,
                0 if target else price,
            ],
            [
                "900003",
                "Profit target",
                2,
                0,
                1,
                int(target),
                2 if target else 1,
                "900001_1",
                21020.0,
                0.0,
                end,
                INSTR,
                price if target else 0,
            ],
        ]
    )
    closing = orders[-1 if target else -2]
    execs.extend(
        [
            [begin, 1, 0, 1, 21000.0, 0.94, 0.0, SIGNAL, "900001", "900001_1", 0, INSTR],
            [end, 0, 1, 1, price, 0.94, 0.0, closing[1], closing[0], closing[0] + "_1", 1, INSTR],
        ]
    )
    charges = 1.88
    if flaw == "fourth_cancel":
        orders.append(["900004", "Unrelated", 2, 1, 1, 0, 1, "", 0.0, 0.0, end, INSTR, 0.0])
    if flaw == "wrong_average":
        closing[12] += 1
    if flaw == "wrong_name":
        execs[-1][7] = "Profit target"
    if flaw == "blank_name":
        execs[-1][7] = ""
    if flaw == "commission_55":
        execs[-2][5], execs[-1][5] = 25.0, 30.0
    if flaw == "cash_debit" or flaw == "valid_cash":
        execs[-2][5] = execs[-1][5] = 0.0
        options.update(cash_only="0.94", entry="50690.58" if flaw == "cash_debit" else "50689.64")
    if flaw == "over_half_cent":
        options.update(vrt="1.888")
    if flaw == "unverified":
        options.update(vrt="-1")
    if flaw == "negative_charges":
        options.update(vrt="-1")
        charges = -1
    cash = 50690.58 + 2 * (price - 21000) - charges
    database(c, orders, execs, cash, True, logs)
    return reconcile(c, "POST", pre, **options)


def reject(c, result, what):
    c.check(result.returncode != 0 and SUCCESS not in result.stdout, "RECONCILED " + what)


def cases(add):
    @add("F7_incomplete_history")
    def incomplete(c):
        baseline(c)
        orders, execs = history()
        database(c, orders[:-1], execs, 50690.58, False, [])
        reject(c, reconcile(c, "PRE"), "missing ninth historical order")

    @add("F7_changed_history")
    def changed(c):
        baseline(c)
        orders, execs = history()
        orders[2][9] += 0.25
        database(c, orders, execs, 50690.58, False, [])
        reject(c, reconcile(c, "PRE"), "changed historical stop in both DB and UI")

    for flaw in (
        "fourth_cancel",
        "wrong_average",
        "outside_run",
        "commission_55",
        "wrong_name",
        "blank_name",
        "target_price",
        "reversed_marker",
        "over_half_cent",
        "cash_debit",
        "unverified",
        "negative_charges",
    ):

        @add("F11_" + flaw)
        def adverse(c, flaw=flaw):
            pre = baseline(c)
            good = post(c, pre, "valid_cash" if flaw == "cash_debit" else None)
            c.require(good.returncode == 0 and SUCCESS in good.stdout, "unmodified POST control rejected")
            r = post(c, pre, flaw)
            reject(c, r, flaw.replace("_", " "))

    @add("F11_carry_day_pnl")
    def day(c):
        r = post(c, baseline(c))
        c.require(r.returncode == 0 and SUCCESS in r.stdout, "ordinary POST control rejected")
        c.check(
            bool(re.search(r"new_dayPnl[ =]+18\.00\b", r.stdout)),
            "40.00 prior daily P&L plus -20.00 gross less 2.00 must give 18.00",
        )

    for flaw in ("unrolled", "changed_cash", "changed_ids", "future_record"):

        @add("F7_pre_" + flaw)
        def pre_twice(c, flaw=flaw):
            # Stub only the completed remote PRE responses. The shell owns persistence
            # and comparison of the first snapshot across two separate job invocations.
            old = json.loads(baseline(c))
            old.update(
                lastEod=EVENING if flaw != "future_record" else "2026-12-18",
                floor="-2000",
                modelProfit="120",
                dayPnl="40",
            )
            env = c.configure(evening=EVENING, PRE_MODEL_PROFIT="125.5", PRE_DAY_PNL="0")
            reply = c.root / "pre_reply"
            reply.write_text(json.dumps(old, separators=(",", ":")) + "\n")
            first = c.shell("drill_reconcile.sh", "PRE", env, "-")
            c.require("job reconcile" in c.events(), "first PRE transport not exercised")
            if flaw == "future_record":
                c.check(first.returncode != 0, "PRE accepted lastEod after trading day")
                return
            c.require(first.returncode == 0, "initial prior-day snapshot not accepted")
            new = dict(old, lastEod=DAY, floor="-1874.5", modelProfit="125.5", dayPnl="0")
            # session match 16 Dec — prove an unchanged, correctly rolled
            # second PRE passes in a separate folder before changing one input.
            control = c.root / "rolled"
            control.mkdir()
            settings = control / "drill.env"
            settings.write_text(env.read_text())
            c.require(c.shell("drill_reconcile.sh", "PRE", settings, "-").returncode == 0,
                      "prior-day PRE control failed")
            reply.write_text(json.dumps(new, separators=(",", ":")) + "\n")
            c.require(c.shell("drill_reconcile.sh", "PRE", settings).returncode == 0,
                      "correctly rolled second PRE control failed")
            if flaw == "unrolled":
                new.update(floor="-2000", modelProfit="120", dayPnl="40")
            if flaw == "changed_cash":
                new.update(cash=50691.58, confirmedProfit="126.5", modelProfit="126.5")
            if flaw == "changed_ids":
                new["order_ids"] = list(old["order_ids"])
                new["order_terms"] = dict(old["order_terms"])
                oid = new["order_ids"][-1]
                new["order_ids"][-1] = "888888888888"
                new["order_terms"]["888888888888"] = new["order_terms"].pop(oid)
            reply.write_text(json.dumps(new, separators=(",", ":")) + "\n")
            second = c.shell("drill_reconcile.sh", "PRE", env)
            c.require(c.events().count("job reconcile") == 4, "second PRE comparison not exercised")
            c.check(second.returncode != 0, "second PRE accepted " + flaw.replace("_", " "))
            c.check(
                any(
                    p.read_text().strip() == json.dumps(old, separators=(",", ":"))
                    or json.loads(p.read_text()) == old
                    for p in c.out.glob("*.json")
                ),
                "first PRE snapshot lost or overwritten",
            )
