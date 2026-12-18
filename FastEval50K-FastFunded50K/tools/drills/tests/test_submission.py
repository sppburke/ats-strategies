"""Offline v44 CAL run, including frozen history, both account reads and the arithmetic gate."""
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta
from io import StringIO
import os
from pathlib import Path
import runpy
import sqlite3
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / "drill_reconcile.py"
ACCOUNT = "DEMO123456"
DAY = "2026-12-18"
RUN = "d" * 32
SIG = "FPL1_1111aaaa2222bbbb3333cccc4444dddd"
FPX = "FPX1_" + SIG
ENTRY, EXIT = "700000000100", "700000000103"
TEMP, TEMP_X = "9f00e1d2c3b4a5968778695a4b3c2d1e", "ab34" * 8


def trade_log(entry=ENTRY, exit_id=EXIT):
    return [
        f"2026-12-17 18:25:00.000 Simulation drills enabled on {ACCOUNT} at 18:30 Chicago, DrillOnly=True",
        f"2026-12-17 18:25:00.100 startup {ACCOUNT} MNQ MAR27, run={RUN}, stateOk=True",
        f"2026-12-17 18:30:01.000 recovery marker installed for {SIG}, entry cutoff CT {DAY}T15:30:00",
        f"2026-12-17 18:30:01.010 submitting drill entry {SIG} side 1 qty 1 stop 40 target 80 ticks, CT deadline 2026-12-17T18:40:01, cash 50565.08, model 0.00, room 2000.00",
        *submission(SIG, entry, ENTRY, "30", "Buy", ""),
        f"2026-12-17 18:30:01.150 execution {ENTRY}_1 order {ENTRY} {SIG} Buy qty 1 price 21000 signal  at 2026-12-17T18:30:01.1500000 commission 0",
        *submission(FPX, exit_id, EXIT, "40", "Sell", SIG),
        f"2026-12-17 18:40:01.150 execution {EXIT}_1 order {EXIT} {FPX} Sell qty 1 price 21005 signal {SIG} at 2026-12-17T18:40:01.1500000 commission 0",
        "2026-12-17 18:40:01.160 cash expected NaN from 50565.08, gross 10.00, modeled net 8.00, execution fees 0, execution sequence 2",
        "2026-12-17 18:40:01.170 HOLD: commission unverified, reconcile calibration trade and cash manually (no new entries until restart)",
        f"2026-12-17 18:40:01.180 closed long 1 micros, 21000 -> 21005 ({FPX}), model 8.00, daily 8.00 on {DAY}",
        f"2026-12-17 18:42:00.000 watchdog stopped, recovery required=True {SIG}, stateOk=True, validated=True, run={RUN}",
    ]


def submission(name, rid, final, minute, action, link):
    start = "2026-12-17 18:" + minute + ":01."
    prefix = name + " returned order" if link else "entry return " + name
    yield start + f"017 {prefix} {rid}"
    if rid != final:
        yield start + f"020 retaining account evidence {name} {rid} Initialized filled 0"
    for ms, state in (("120", "Submitted"), ("121", "Accepted"), ("140", "Filled")):
        yield (start + ms + f" order {final} {name} ({link}) {action} {state} qty 1 filled {int(state == 'Filled')} "
               f"stop 0 limit 0 error NoError  OCO  at 2026-12-17T18:{minute}:01.{ms}0000")


def populate(con, g, stop):
    instr = g["BASE_INSTRUMENT"]
    orders = [(oid, *terms, g["BASE_ORDER_EXTRA"][oid][0], instr, g["BASE_ORDER_EXTRA"][oid][1])
              for oid, terms in g["BASE_ORDER_TERMS"].items()]
    fills = [(g["BASE_EXEC_EXTRA"][eid][0], *e[:4], 0., 0., *e[4:6], eid, e[6], instr)
             for eid, e in g["BASE_EXEC_TERMS"].items()]
    t = (datetime(2026, 12, 18, 0, 30, 1) - datetime.min) // timedelta(seconds=1) * 10_000_000
    end = t + 600 * 10_000_000
    orders.extend([
        (ENTRY, SIG, 0, 1, 1, 1, 2, "", 0, 0, t, instr, 21000),
        (stop, "Stop loss", 2, 4, 1, 0, 1, ENTRY + "_1", 0, 20990, end, instr, 0),
        ("700000000102", "Profit target", 2, 0, 1, 0, 1, ENTRY + "_1", 21020, 0, end, instr, 0),
        (EXIT, FPX, 2, 1, 1, 1, 2, "", 0, 0, end, instr, 21005),
    ])
    fills.extend([(t, 1, 0, 1, 21000, 0, 0, SIG, ENTRY, ENTRY + "_1", 0, instr),
                  (end, 0, 1, 1, 21005, 0, 0, FPX, EXIT, EXIT + "_1", 1, instr)])
    con.execute("CREATE TABLE Orders(Id INTEGER PRIMARY KEY, Account, OrderId, Name, OrderAction, OrderType, Quantity, Filled, OrderState, Oco, LimitPrice, StopPrice, Time, Instrument, AvgFillPrice)")
    con.execute("CREATE TABLE Executions(Id INTEGER PRIMARY KEY, Account, Time, IsEntry, IsExit, Quantity, Price, Commission, Fee, Name, OrderId, ExecutionId, MarketPosition, Instrument)")
    con.executemany("INSERT INTO Orders VALUES(NULL,1,?,?,?,?,?,?,?,?,?,?,?,?,?)", orders)
    con.executemany("INSERT INTO Executions VALUES(NULL,1,?,?,?,?,?,?,?,?,?,?,?,?)", fills)

    def tab_time(ticks):
        return (datetime.min + timedelta(microseconds=ticks // 10, hours=-6)).strftime("%m/%d/%Y %I:%M:%S %p")

    return {
        "Positions": {"rows": []}, "Accounts": {"rows": [{"Cash value": "50574.08"}]},
        "Orders": {"rows": [
            {"ID": o[0], "Name": o[1], "Action": g["DBACTION"][o[2]], "Type": g["DBTYPE"][o[3]],
             "Quantity": o[4], "Filled": o[5], "State": g["DBSTATE"][o[6]], "OCO": o[7],
             "Limit": o[8], "Stop": o[9], "Time": tab_time(o[10]), "Instrument": "MNQ MAR27", "Avg. price": o[12]}
            for o in orders]},
        "Executions": {"rows": [
            {"ID": x[9], "Order ID": x[8], "Name": x[7], "Action": "Buy" if x[1] else "Sell",
             "E/X": "Entry" if x[1] else "Exit", "Price": x[4], "Quantity": x[3], "Commission": 0,
             "Time": tab_time(x[0]), "Instrument": "MNQ MAR27"} for x in fills]},
    }


class SubmissionReturns(unittest.TestCase):
    def check(self, lines, reason=None, stop="700000000101"):
        td = self.enterContext(tempfile.TemporaryDirectory())
        docs = Path(td) / "Documents/NinjaTrader 8"
        folder = docs / "FastEval50K"
        folder.mkdir(parents=True)
        (docs / "db").mkdir()
        con = sqlite3.connect(docs / "db/NinjaTrader.sqlite")
        self.addCleanup(con.close)
        con.execute("CREATE TABLE Accounts(Id, Name, DisplayName)")
        con.execute("INSERT INTO Accounts VALUES(1,?,?)", (ACCOUNT, ACCOUNT))
        con.commit()
        modules = {"ntui": SimpleNamespace(), "win32gui": SimpleNamespace(),
                   "pywinauto.controls.uiawrapper": SimpleNamespace(UIAWrapper=object),
                   "pywinauto.uia_element_info": SimpleNamespace(UIAElementInfo=object)}
        out = self.enterContext(redirect_stdout(StringIO()))
        self.enterContext(redirect_stderr(out))
        with patch.dict(os.environ, HOME=td, DRILL_TEST_DOCS=str(docs)), patch.dict(sys.modules, modules), \
                patch.object(sys, "path", sys.path[:]):
            staged = Path(td)/SOURCE.name
            staged.write_text(SOURCE.read_text().replace("# INCLUDE OBSERVATIONS", (SOURCE.parent/"observations.py").read_text()))
            g = runpy.run_path(str(staged))["run"].__globals__
        view = populate(con, g, stop)
        con.commit()
        g.update(MODE="CAL", DAY=DAY, DRILL="18:30", ENTRY_CASH="50564.58", RUN=RUN,
                 account_view=lambda: view, time=SimpleNamespace(sleep=lambda seconds: None))
        fields = ("9", ACCOUNT, "evaluation", "10", "50565.08", "-2000", "RECOVERY", DAY,
                  "0", DAY, "0", DAY, "0", DAY, "1", SIG, DAY)
        (folder / (ACCOUNT + ".txt")).write_text("".join(f"{k}={v}\n" for k, v in zip(g["KEYS17"], fields)))
        (folder / (ACCOUNT + ".log")).write_text("\n".join(lines) + "\n")
        rc = g["run"]()
        report = out.getvalue()
        self.assertNotIn(ACCOUNT, report)
        self.assertEqual(rc, int(reason is not None), report)
        if reason:
            self.assertIn("FAIL " + reason, report)
            self.assertIn("calibration arithmetic withheld", report)
            self.assertNotIn("calibration arithmetic: gross", report)
        else:
            self.assertIn("calibration arithmetic: gross 10.00", report)
            self.assertIn("RESULT: RECONCILED", report)

    def test_existing_numeric(self):
        self.check(trade_log())

    def test_database_collision(self):
        self.check(trade_log(TEMP), "temporary ID conflicts with database", stop=TEMP)

    def test_both_without_retention(self):
        self.check([l for l in trade_log(TEMP, TEMP_X) if "retaining" not in l])

    def test_reused_across_returns(self):
        self.check(trade_log(TEMP, TEMP), "temporary ID reused")


def make_case(fpx, case, reason):
    def test(self):
        name, temp, final = (FPX, TEMP_X, EXIT) if fpx else (SIG, TEMP, ENTRY)
        lines = trade_log(ENTRY, temp) if fpx else trade_log(temp)
        i = next(i for i, l in enumerate(lines) if l.endswith(" " + temp))
        if case == "duplicate":
            lines.insert(i, lines[i])
        elif case == "retained_twice":
            lines.insert(i+1, lines[i+1])
        elif case == "wrong_return":
            wrong = "FPX2_" + SIG if fpx else "FPL9_" + "c"*32
            lines[i] = lines[i].replace(name, wrong)
        elif case == "other_name":
            lines[i+1] = lines[i+1].replace(name, "Other")
        elif case == "late":
            lines.insert(i+3, lines[i+1])
        elif case == "state":
            lines[i+1] = lines[i+1].replace("Initialized", "Accepted")
        elif case == "different":
            lines[i+1] = lines[i+1].replace(temp, "e"*32)
        elif case == "missing":
            del lines[i+2:i+5]
        elif case == "earlier":
            lines.insert(i, lines[i+2])
        elif case == "ambiguous":
            lines[i+3] = lines[i+3].replace(final, "700000000199")
        elif case in ("numeric", "uppercase"):
            lines[i] = lines[i].replace(temp, "700000000199" if case == "numeric" else temp.upper())
            del lines[i+1]
        self.check(lines, reason)
    return test


for fpx in (False, True):
    for case, reason in {
        "wrong_return": "return name missing or ambiguous",
        "temporary": None, "duplicate": "duplicate order return", "other_name": "temporary ID reused",
        "retained_twice": "temporary ID reused",
        "late": "temporary ID reused", "state": "temporary ID reused", "different": "inconsistent retained",
        "missing": "temporary ID missing later", "earlier": "conflicting or earlier", "ambiguous": "conflicting or earlier",
        "numeric": "FPX orders =" if fpx else "one entry return", "uppercase": "FPX orders =" if fpx else "one entry return",
    }.items():
        setattr(SubmissionReturns, "test_" + ("fpx_" if fpx else "entry_") + case, make_case(fpx, case, reason))


if __name__ == "__main__":
    unittest.main()
