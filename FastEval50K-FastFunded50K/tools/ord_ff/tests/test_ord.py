"""Offline end-to-end tests for FastFunded50K v6 ordinary DEMO kit.
Transport, systemd, time, mask and UI are replaced only in a disposable copy.
"""
import ast
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace
from fixture import (Fixture, ROOT, FIRST, START, MVID, NAME, OTHER_NAME, BASE_CASH,
                     BASE_EXEC, BASE_ORDERS, datetime, timedelta)

sys.path.append(str(ROOT.parent / "ord_fe/tests"))
import bracket_fixture

HERE = Path(__file__).resolve().parent
WEEK = """2026-12-18 16:00
2026-12-19 closed
2026-12-20 closed
2026-12-21 16:00
2026-12-22 16:00
2026-12-23 16:00
2026-12-24 12:15
"""


class OrdinaryFunded(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory(dir=HERE)
        self.addCleanup(td.cleanup)
        self.root = p = Path(td.name)
        self.r = p / "run"
        for src in ROOT.glob("*.*"):
            if src.suffix in (".py", ".sh"):
                shutil.copy(src, p)
        shutil.copy(HERE / "stub_box.py", p)
        shutil.copy(HERE / "notice.txt", p)
        (p / "week").write_text(WEEK)
        (p / "guard.sh").write_text('test "$(cat guard)" = block\n')
        (p / "guard").write_text("free")
        (p / "mask.py").write_text('import sys\nsys.stdout.write(sys.stdin.read())\n')
        (p / "job.sh").write_text('exec /usr/bin/python3 -B stub_box.py "$@"\n')
        (p / "systemctl").write_text('#!/bin/bash\necho "$@" >> units\n')
        (p / "systemctl").chmod(0o700)
        for file in ("controller.py", "box.sh"):
            path = p / file
            text = path.read_text().replace("/mnt/data/orderflox-research/box/watch/findings", str(p / "find"))
            for orig, stub in [("box/guard.sh", "guard.sh"), ("playback/mask.py", "mask.py"), ("box/a7/job.sh", "job.sh")]:
                text = text.replace("/mnt/data/orderflox-research/" + orig, str(p / stub))
            text = text.replace("/usr/bin/systemctl", str(p / "systemctl"))
            text = text.replace("datetime.now(CT).replace(tzinfo=None)", 'datetime.fromisoformat((HERE / "time").read_text())')
            assert "/mnt/data/orderflox-research" not in text
            path.write_text(text)

    def call(self, *args, code=0, forbid=(NAME, OTHER_NAME)):
        p = subprocess.run(args, cwd=self.root, env=dict(os.environ, HOME=str(self.root), TMPDIR=str(self.root),
                           ORD_FF_HISTORY=getattr(self,"history","dec15"), PYTHONDONTWRITEBYTECODE="1"), capture_output=True, text=True, timeout=20)
        # Failure reports must not echo the selector, inventory labels or captured output.
        for secret in forbid:
            self.assertFalse(secret in p.stdout + p.stderr, "unmasked test output")
        self.assertEqual(p.returncode, code, args[0])
        return p.stdout.strip()

    def begin(self, size="1", debit="0.45", week=WEEK, case="ok", account_arg="DEMO",
              account=NAME, extra_accounts=(), start_balance=BASE_CASH, fresh=False,
              opening_cash=None, opening_floor=None, strategies=None, emit_reminder=True, rt="1"):
        self.history = "other" if fresh else "dec15"
        self.f = Fixture(self.root, size, debit, account=account, extra_accounts=extra_accounts,
                         start_balance=start_balance, fresh=fresh, opening_cash=opening_cash,
                         opening_floor=opening_floor, strategies=strategies, emit_reminder=emit_reminder, rt=rt)
        self.addCleanup(self.f.conn.close)
        self.f.save(START, case)
        (self.root / "week").write_text(week)
        bal = f"{start_balance:.2f}" if start_balance != int(start_balance) else str(int(start_balance))
        self.assertIn("disabled", self.call("bash", "row_setup.sh", "run", account_arg, bal, size, rt, debit, "2"))
        a, b = [json.loads(p.read_text()) for p in sorted(self.root.glob("fp_*.json"))]
        self.assertEqual(a, b)
        props = dict(a)
        self.assertEqual(len(a), 44)
        self.assertNotIn("PropertyGridEditorFunded", props)
        self.assertNotIn("PropertyGridEditorFundedVersion", props)
        for k, v in dict(DrillOnly=False, DrillAccount="", DrillTimes="", DrillSide="0", ProfitTarget="3000",
                         MaxMicros=size, VerifiedRoundTurn=rt, CashOnlyEntryPerMicro=debit, CostPerMicro="2").items():
            self.assertEqual(props["PropertyGridEditor" + k], v)
        self.assertEqual(self.calls(), ["fp_3_inspect_on.py", "fp_1_configure_v18.py", "fp_2_press_ok_v18.py"])
        sched = self.call("bash", "schedule.sh", "run", "week")
        self.assertNotIn(" night ", sched)
        self.assertIn("ats-ord-ff-", sched)
        self.call("bash", "schedule.sh", "run", "week")
        service, = self.root.glob(".config/systemd/user/*.service")
        self.assertIn("ExecStart=/usr/bin/python3 -IB " + str(self.root), service.read_text())
        self.assertIn("ROW ON", self.call("bash", "enable_row.sh", "run", MVID))
        self.assertTrue((self.r / "pin.json").exists())
        self.assert_no_leaks()

    def assert_no_leaks(self):
        for path in list(self.r.rglob("*")) + list((self.root / ".config").rglob("*")):
            if path.is_file():
                text = path.read_text()
                self.assertNotIn(NAME, text)
                self.assertNotIn(OTHER_NAME, text)
                self.assertNotIn("recovery marker installed", text)
                self.assertNotIn("HOLD:", text)

    def calls(self):
        return (self.root / "calls").read_text().splitlines()

    def poll(self):
        return self.call("/usr/bin/python3", "-IB", "controller.py", "poll", "run")

    def check(self, slot="midday", case="ok", reason=None, day=FIRST, at=None):
        at = at or {"morning": "08:31", "open": "11:20", "midday": "14:35"}[slot]
        self.f.save(day + "T" + at, case)
        n = len(self.calls())
        out = self.poll()
        f = self.r / (day + "_" + slot)
        summary = (f / "summary.txt").read_text().rstrip()
        file, = (self.root / "find").glob("*_" + day + "_" + slot)
        self.assertEqual(summary, file.read_text().strip())
        self.assertIn(summary, out.splitlines())
        self.assertEqual(len(self.calls()), n + 1)
        self.assertEqual(self.calls()[-1], "demo_reconcile2.py")
        self.assertEqual(self.poll(), "")
        self.assertEqual(len(self.calls()), n + 1)
        if reason:
            self.assertTrue(summary.startswith("ORD ATTENTION " + slot + ": "), summary)
            self.assertIn(reason, summary)
        else:
            self.assertEqual(summary, "ORD OK " + slot)
        self.assert_no_leaks()
        if (f / "evidence.json").exists():
            return json.loads((f / "evidence.json").read_text())

    # ---- Base cases adapted to FastFunded50K v6 funded mode ----

    def test_full_day(self):
        self.begin()
        self.check("morning")
        # 08:35 would have been night in evaluation; in funded mode no check runs.
        n = len(self.calls())
        self.f.save(FIRST + "T08:35")
        self.assertEqual(self.poll(), "")
        self.assertEqual(len(self.calls()), n)
        self.f.trade("open", short=True)
        e = self.check("open")
        self.assertEqual(e["slots"]["open"], dict(micros=1, exits=1, pairs=1, entries=1))
        self.assertNotIn("night", e["slots"])
        self.f.trade("midday")
        e = self.check()
        self.assertTrue(e["reconciled"])
        self.assertEqual(e["dailyMicros"], 2)
        self.assertEqual(len(list((self.root / "find").glob("FINDING_*"))), 3)
        self.assertEqual(self.call("bash", "reconcile.sh", "ORD", "run", FIRST), "")

    def test_multi_short_split(self):
        self.begin("40")
        self.f.trade(multi=True, short=True)
        e = self.check()
        self.assertEqual(e["slots"]["midday"], dict(entries=1, micros=5, pairs=2, exits=2))
        self.assertTrue(e["reconciled"])

    def test_execution_fees(self):
        self.begin("40", "-1")
        self.f.trade(multi=True)
        self.check()

    def test_flat_zero_signals(self):
        self.begin()
        self.assertEqual(self.check()["dailyMicros"], 0)

    def test_hold(self):
        self.begin()
        self.f.note(datetime.fromisoformat(FIRST + "T09:10"), "HOLD: synthetic (no new entries until restart)")
        self.f.note(datetime.fromisoformat(FIRST + "T09:11"), "additional safety fault: trade cash or cleanup unconfirmed for 60 seconds")
        e = self.check("open", reason="HOLD")
        self.assertEqual(e["faults"], 1)

    def test_notice_and_no_second_click(self):
        self.begin(case="notice")
        self.assertEqual(json.loads((self.r / "confirmation.json").read_text()), {"acknowledged": True})
        self.call("bash", "enable_row.sh", "run", MVID, code=2)
        self.assertEqual(self.calls().count("fp_3_enable.py"), 1)

    def test_log_prefix(self):
        self.begin()
        self.f.trade("open")
        self.check("open")
        self.f.log[-1] = self.f.log[-1].replace("09:19:00", "09:19:01")
        self.check("midday", reason="log history changed")

    def test_protective_reduction(self):
        self.begin("40")
        self.f.trade(multi=True)
        for leg in self.f.orders[-3:-1]:
            oid, name, _, _, qty, _, _, oco, limit, stop, *_ = leg
            signal = self.f.orders[-6][1]
            leg[4] = 2
            self.f.log.insert(self.f.log.index(next(l for l in self.f.log if "entry return" in l)) + 1,
                FIRST + " 11:30:00.000 " +
                f"order {oid} {name} ({signal}) Sell Working qty {qty} filled 0 stop {stop} limit {limit} error NoError  OCO {oco} at {FIRST}T11:30:00")
        self.check()

    def test_unexplained_reduction(self):
        self.begin("40")
        self.f.trade(multi=True)
        self.f.orders[-3][4] = self.f.orders[-2][4] = 2
        self.check(reason="protective quantity")

    def test_fee_mismatch(self):
        self.begin("40")
        self.f.trade(multi=True)
        self.f.fills[-1][5] = .5
        self.check(reason="cash only fee difference")

    def test_week_gap(self):
        self.begin()
        (self.root / "week").write_text(WEEK.replace("2026-12-22 16:00\n", ""))
        self.call("bash", "schedule.sh", "run", "week", code=2)

    def prepare_c4_start(self):
        self.prepare_start()
        t = datetime.fromisoformat(START)
        self.f.note(t, "connection update Status=Connecting, PriceStatus=Connecting, PreviousStatus=Disconnected, PreviousPriceStatus=Disconnected, live Status=Connected, live PriceStatus=Connected, deferred=True")
        self.f.note(t, "connection update Status=Connected, PriceStatus=Connected, PreviousStatus=Connecting, PreviousPriceStatus=Connecting, live Status=Connected, live PriceStatus=Connected, deferred=False")
        self.f.note(t + timedelta(seconds=5), "connection confirmed, deferred update cleared")

    def test_c4_ordinary_start(self):
        self.prepare_c4_start()
        self.f.save(START)
        self.call("bash", "row_setup.sh", "run", "DEMO", f"{BASE_CASH:.2f}", "1", "1", "0.45", "2")
        self.call("bash", "schedule.sh", "run", "week")
        self.assertIn("ROW ON", self.call("bash", "enable_row.sh", "run", MVID))
        self.assertTrue((self.r / "pin.json").exists())
        self.assertEqual(self.check("morning")["connections"], 3)

    def test_v6_refuses_previous_build(self):
        self.prepare_c4_start()
        self.f.log = [row.replace("FastFunded50K v6,", "FastFunded50K v5,") for row in self.f.log]
        self.refused_start("build or preamble")

    def v6_stop(self, cash="", bracket="dec17", reason=None):
        self.begin(debit="0.94", rt="1.88")
        self.assertEqual([row[24:] for row in self.f.log if ", module " in row],
                         [f"FastFunded50K v6, module {MVID}, Calculate=OnBarClose"])
        self.f.burst("stop", cash)
        bracket_fixture.replay(self.f.log, bracket)
        evidence = self.check(reason=reason)
        self.assertEqual(evidence["reconciled"], reason is None)
        self.assertAlmostEqual(self.f.cash, 50542.70)
        self.assertEqual(self.f.pnl, -22.50)
        for token in (bracket_fixture.STOP_TEMP, bracket_fixture.TARGET_TEMP):
            self.assertNotIn(token, str(evidence))

    def test_v6_staggered_brackets_inclusive_fee_boundary(self):
        self.v6_stop("boundary")

    def test_v6_bracket_reversal_with_valid_bursts(self):
        self.v6_stop(bracket="late", reason="temporary bracket after final")

    def test_v6_late_fee_with_valid_brackets(self):
        self.v6_stop("late", reason="unexplained cash movement")

    def test_c4_unknown_build(self):
        self.prepare_c4_start()
        i, = [i for i, line in enumerate(self.f.log) if "FastFunded50K v6, module " in line]
        self.f.log[i] = self.f.log[i].replace("FastFunded50K v6,", "FastFunded50K v999,")
        self.refused_start("build or preamble")

    def test_r155_second_build_line_at_start(self):
        # R155: a second build line after a valid startup must not pin (an inherited gap).
        self.prepare_start()
        self.f.note(datetime.fromisoformat(START), f"FastFunded50K v999, module {MVID}, Calculate=OnBarClose")
        self.refused_start("build or preamble")

    def test_r155_second_build_line_later(self):
        # R155: nor pass a later observation.
        self.begin()
        self.f.note(datetime.fromisoformat(FIRST + "T08:00"), f"FastFunded50K v999, module {MVID}, Calculate=OnBarClose")
        self.check("morning", reason="build or preamble")

    def test_r155_completed_preceding_v4_run(self):
        # R155: a completed preceding v4 run (its build line before its own startup) is still accepted.
        self.prepare_start()
        i, = [i for i, line in enumerate(self.f.log) if " startup " in line and "run=" + "c" * 32 in line]
        self.f.log.insert(i, self.f.log[i][:24] + "FastFunded50K v4, module 0a1b2c3d-0000-4000-8000-000000000004, Calculate=OnBarClose")
        self.f.save(START)
        self.call("bash", "row_setup.sh", "run", "DEMO", f"{BASE_CASH:.2f}", "1", "1", "0.45", "2")
        self.call("bash", "schedule.sh", "run", "week")
        self.assertIn("ROW ON", self.call("bash", "enable_row.sh", "run", MVID))
        self.assertTrue((self.r / "pin.json").exists())
        self.check("morning")

    def test_connection(self):
        self.begin()
        self.f.note(datetime.fromisoformat(FIRST + "T09:02"), "connection update Status=Connecting, PriceStatus=Connecting, PreviousStatus=Connected, PreviousPriceStatus=Connected, live Status=Connected, live PriceStatus=Connected, deferred=True")
        self.check("open", reason="connection")

    def test_previous_connection_lost(self):
        self.begin()
        self.f.note(datetime.fromisoformat(FIRST + "T09:02"), "connection update Status=Connected, PriceStatus=Connected, PreviousStatus=ConnectionLost, PreviousPriceStatus=Connected, live Status=Connected, live PriceStatus=Connected, deferred=False")
        self.check("open", reason="connection")

    def test_reconciliation(self):
        self.begin()
        self.f.trade()
        self.check(case="cash", reason="reconciliation difference")

    def test_idle_posting_restored(self):
        self.begin()
        t = datetime.fromisoformat(FIRST + "T08:00")
        self.f.note(t, "USD CashValue #1 50000 UTC 2026-12-18T14:00:00.0000000Z")
        self.f.note(t, "USD CashValue #2 50574.08 UTC 2026-12-18T14:00:00.0000000Z")
        self.check("morning", reason="idle cash movement")

    def test_entry_reversal_inside_old_allowlist(self):
        self.begin()
        self.f.trade()
        logs = self.f.log
        i = next(j for j, l in enumerate(logs) if "USD CashValue #1 " in l)
        original = logs[i]
        logs[:] = [l.replace("CashValue #2 ", "CashValue #4 ").replace("execution sequence 1", "execution sequence 3")
                   .replace(" sequence 2, pre-trade", " sequence 4, pre-trade") for l in logs]
        logs[i+1:i+1] = [original.replace("#1 50573.63", "#2 50574.08"), original.replace("#1 ", "#3 ")]
        self.check(reason="unexplained cash movement")

    def test_trade_posting_restored(self):
        self.begin()
        self.f.trade()
        self.f.log = [l.replace("#2 ", "#3 ").replace("update 50577.08 sequence 2", "update 50577.08 sequence 3")
                      for l in self.f.log]
        i = next(i for i, l in enumerate(self.f.log) if "USD CashValue #3" in l)
        self.f.log.insert(i, FIRST + " 11:34:00.000 USD CashValue #2 50000 UTC 2026-12-18T17:34:00.0000000Z")
        self.check(reason="unexplained cash movement")

    def test_multiple_open_signals(self):
        self.begin()
        self.f.trade("open")
        self.f.trade("open", short=True, offset=30)
        self.check("open", reason="signal timing or reuse")

    def test_protection(self):
        self.begin()
        self.f.trade()
        self.f.orders[-2][7] = "111111_1"
        self.check(reason="missing or duplicate protection")

    def test_debit(self):
        self.begin()
        self.f.trade()
        self.f.log = [l.replace("50573.63", "50573.93") for l in self.f.log]
        self.check(reason="entry debit unverified")

    def test_timing_and_holidays(self):
        self.begin(week=WEEK.replace("2026-12-21 16:00", "2026-12-21 closed"))
        n = len(self.calls())
        self.f.save(FIRST + "T08:30")
        (self.root / "guard").write_text("block")
        self.assertEqual(self.poll(), "")
        self.assertEqual(n, len(self.calls()))
        (self.root / "guard").write_text("free")
        self.check("morning")
        self.f.save(FIRST + "T11:24")
        n = len(self.calls())
        self.assertEqual(self.poll(), "ORD ATTENTION open: missed check")
        self.assertEqual(self.poll(), "")
        self.assertEqual(n, len(self.calls()))
        self.check()
        n = len(self.calls())
        for day in ("19", "20", "21"):
            self.f.save("2026-12-" + day + "T14:35")
            self.assertEqual(self.poll(), "")
        self.assertEqual(len(self.calls()), n)

    def test_roll_and_early_close(self):
        self.begin(week=WEEK.replace("2026-12-21 16:00", "2026-12-21 12:15"))
        self.f.trade()
        self.check()
        day = "2026-12-21"
        self.f.session(datetime.fromisoformat("2026-12-20T17:01"), day)
        self.f.trade(early=True)
        self.assertEqual(self.check(day=day, at="12:19")["dailyMicros"], 1)

    def test_shortened_no_midday(self):
        self.begin(week=WEEK.replace("2026-12-18 16:00", "2026-12-18 11:55"))
        self.assertTrue(self.check("open")["reconciled"])
        self.f.save(FIRST + "T14:35")
        self.assertEqual(self.poll(), "")

    def test_bad_inputs(self):
        bad = [
            [],
            ["12345678", "50000", "1", "1", ".45", "2"],       # plain numeric account (C3)
            ["Sim101", "50000", "1", "1", ".45", "2"],         # non-DEMO account
            ["sha256:bad", "50000", "1", "1", ".45", "2"],     # malformed hash
            ["DEMO", "0", "1", "1", ".45", "2"],               # zero start balance (RFF1b 5.7)
            ["DEMO", "50565.08", "2", "1", ".45", "2"],        # invalid MaxMicros
            ["DEMO", "50565.08", "1", "-1", "-1", "2"],        # unknown round-turn fee
            ["DEMO", "50565.08", "1", "1", "2", "2"],          # debit > verified
            ["DEMO", "50565.08", "40", "1", "0.45", "NaN"],    # non-finite cost
        ]
        for args in bad:
            self.call("bash", "row_setup.sh", "run", *args, code=2)
        self.assertFalse((self.root / "calls").exists())

    def test_interrupt(self):
        self.begin()
        n = len(self.calls())
        (self.r / (FIRST + "_morning")).mkdir()
        self.f.save(FIRST + "T08:31")
        self.assertEqual(self.poll(), "ORD ATTENTION morning: interrupted check")
        self.assertEqual(self.poll(), "")
        self.assertEqual(n, len(self.calls()))

    def test_refuse_off(self):
        code = (ROOT / "fp_3_enable.py").read_text()
        tree = ast.parse(code)
        node, = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "switch"]
        self.assertLess(code.index("if not desired:", code.index("def switch(")), code.index("mouse.click("))
        self.assertNotIn("mouse.click(", (ROOT / "fp_3_inspect_on.py").read_text())
        ns = dict(Stop=RuntimeError, visible_windows=lambda *a: {}, blockers=lambda *a: [])
        exec(compile(ast.Module(body=[node], type_ignores=[]), "switch", "exec"), ns)
        cc = SimpleNamespace(process_id=lambda: 1, handle=2, is_enabled=lambda: True)
        with patch.dict("sys.modules", {"pywinauto": SimpleNamespace(mouse=None)}):
            with self.assertRaisesRegex(RuntimeError, "no automated switch-off"):
                ns["switch"](None, None, None, False, None, cc, None, None, None)

    # ---- Funded-specific tests ----

    def test_no_night_slot_entry(self):
        self.begin()
        self.f.trade("night")
        self.check("morning", reason="night slot entry")

    def test_funded_hold_texts(self):
        funded_holds = [
            "HOLD: funded startup requires reconciled balance, floor and daily history (no new entries until restart)",
            "HOLD: unexplained cash difference, reconcile account history (no new entries until restart)",
            "HOLD: drills require MaxMicros=1, DrillOnly=true, Funded=false and explicit DrillSide=1 or -1 (no new entries until restart)",
        ]
        for msg in funded_holds:
            with self.subTest(msg=msg):
                self.setUp()
                self.begin()
                self.f.note(datetime.fromisoformat(FIRST + "T09:10"), msg)
                e = self.check("open", reason="HOLD")
                self.assertEqual(e["holds"], 1)

    def test_wrong_funded_mode(self):
        self.begin()
        self.f.mode = "evaluation"
        self.check("morning", reason="funded mode or version")

    def test_wrong_funded_version(self):
        self.begin()
        self.f.funded_version = "10"
        self.check("morning", reason="funded mode or version")

    def test_wrong_live_on_mode(self):
        self.begin()
        self.f.log = [l.replace("mode funded 11", "mode funded 10") for l in self.f.log]
        self.check("morning", reason="live settings")

    def test_payout_reminder_no_deduction_across_rollover(self):
        # R145 6: FundedDayEnd is Analyzer-only. Reminder above buffer ($2,100) + reserve ($2,000) + min ($500) = $4,600
        # is informational only; live cash, confirmedProfit, modelProfit and floor must NOT deduct a simulated payout.
        self.begin(start_balance=50000.0, opening_cash=54700.0, opening_floor=100.0)
        e1 = self.check("morning")
        self.assertGreaterEqual(e1["payoutReminders"], 1)
        self.f.trade("open")
        e2 = self.check("midday")
        self.assertTrue(e2["reconciled"])
        self.assertGreaterEqual(e2["payoutReminders"], 2)
        # Roll over to Monday: still no simulated payout deduction, floor stays locked at 100.
        day = "2026-12-21"
        self.f.session(datetime.fromisoformat("2026-12-20T17:01"), day)
        e3 = self.check("midday", day=day)
        self.assertTrue(e3["reconciled"])
        self.assertGreaterEqual(e3["payoutReminders"], 3)

    def test_payout_unexplained_cash_deduction_hold(self):
        # R145 6: an actual payout deduction while running triggers unexplained-cash HOLD and ATTENTION.
        self.begin(start_balance=50000.0, opening_cash=54700.0, opening_floor=100.0)
        t = datetime.fromisoformat(FIRST + "T09:05")
        self.f.seq += 1
        self.f.note(t, f"USD CashValue #{self.f.seq} 54100.00 UTC 2026-12-18T15:05:00.0000000Z")
        self.f.note(t, "cash changed outside a trade, saved 54700.00, observed 54100.00")
        self.f.note(t + timedelta(seconds=61), "HOLD: unexplained cash difference, reconcile account history (no new entries until restart)")
        self.f.cash = 54100.0
        e = self.check("open", reason="HOLD")
        self.assertIn("unexplained cash difference", e["issues"])
        self.assertIn("idle cash movement", e["issues"])

    def test_payout_simulated_deduction_without_hold_rejected(self):
        # Even without a HOLD line, a simulated FundedDayEnd payout deduction at rollover must fail reconciliation.
        self.begin(start_balance=50000.0, opening_cash=54700.0, opening_floor=100.0)
        self.check("midday")
        day = "2026-12-21"
        self.f.cash -= 600.0   # rogue simulated $600 payout deduction
        self.f.session(datetime.fromisoformat("2026-12-20T17:01"), day)
        e = self.check("midday", day=day, reason="reconciliation difference")
        self.assertIn("session balances", e["issues"])

    def test_payout_reminder_mismatch(self):
        self.begin(start_balance=50000.0, opening_cash=54700.0, opening_floor=100.0)
        self.f.log = [l.replace("funded: 600.00 ", "funded: 500.00 ") for l in self.f.log]
        self.check("morning", reason="payout reminder mismatch")

    def test_funded_daily_cap_300(self):
        # Preset 11 fDayCap=300: second trade after dayPnl >= 300 must be rejected.
        self.begin("40")
        self.f.trade("open", qty_override=5, exit_pts=32.0)   # gross 320 - cost 10 = 310 >= 300
        self.f.trade("midday", qty_override=1)
        self.check("midday", reason="funded daily cap")

    def test_funded_two_level_sizing(self):
        # With 2000 room and a 60-tick stop, five below lock, six at lock.
        self.begin("40")
        self.f.trade("midday", qty_override=6, st=60, tg=120)
        self.check("midday", reason="funded sizing")
        # At lock, six micros is the expected submitted quantity.
        self.setUp()
        self.begin("40", start_balance=50000.0, opening_cash=52100.0, opening_floor=100.0)
        self.f.trade("midday", qty_override=6, st=60, tg=120, exit_pts=1.0)
        self.assertTrue(self.check("midday")["reconciled"])

    def test_funded_stuck_status(self):
        self.begin(start_balance=50000.0, opening_cash=50000.0, opening_floor=-2000.0)
        self.f.status = "STUCK"
        self.check("morning", reason="funded status stuck")

    def test_account_input_fresh_and_multi_demo_privacy(self):
        # With two DEMO accounts, only the pre-hashed selector is accepted.
        self.f = Fixture(self.root, "1", "0.45", account=NAME, extra_accounts=(OTHER_NAME,),
                         start_balance=50000.0, fresh=True)
        self.addCleanup(self.f.conn.close)
        self.f.save(START)
        self.call("bash", "row_setup.sh", "run_ambig", "DEMO", "50000", "1", "1", "0.45", "2", code=2)
        self.call("bash", "row_setup.sh", "raw", NAME, "50000","1","1","0.45","2",code=2)
        # A fresh account uses the "other" history classification.
        self.setUp()
        hashed = "sha256:" + hashlib.sha256(NAME.encode()).hexdigest()
        self.begin(account_arg=hashed, account=NAME, extra_accounts=(OTHER_NAME,),
                   start_balance=50000.0, fresh=True)
        self.f.trade("midday")
        self.assertTrue(self.check("midday")["reconciled"])

    def test_refuse_enabled_fasteval_or_fastfunded_same_account(self):
        # FastEval50K enabled on the SAME DEMO account -> row_setup.sh refuses at preflight before opening New Strategy.
        base_rows = [[NAME, "FastEval50K", "MNQ MAR27", True], [NAME, "VORB Open", "MNQ MAR27", False]]
        base_rows.extend([["Playback101", "LegacyStrat", "MNQ MAR27", False] for _ in range(269)])
        self.f = Fixture(self.root, "1", "0.45", strategies=base_rows)
        self.addCleanup(self.f.conn.close)
        self.f.save(START)
        self.call("bash", "row_setup.sh", "run", "DEMO", "50565.08", "1", "1", "0.45", "2", code=2)
        self.assertEqual(self.calls(), ["fp_3_inspect_on.py"])

        # Another FastFunded50K row already exists on the SAME DEMO account -> refused at preflight.
        self.setUp()
        dup_rows = [[NAME, "FastFunded50K", "MNQ MAR27", False]]
        dup_rows.extend([["Playback101", "LegacyStrat", "MNQ MAR27", False] for _ in range(269)])
        self.f = Fixture(self.root, "1", "0.45", strategies=dup_rows)
        self.addCleanup(self.f.conn.close)
        self.f.save(START)
        self.call("bash", "row_setup.sh", "run", "DEMO", "50565.08", "1", "1", "0.45", "2", code=2)
        self.assertEqual(self.calls(), ["fp_3_inspect_on.py"])

        # FastEval50K enabled AFTER row_setup and BEFORE enable_row on the SAME DEMO account -> enable_row refuses!
        self.setUp()
        dis_rows = [[NAME, "FastEval50K", "MNQ MAR27", False], [NAME, "VORB Open", "MNQ MAR27", False]]
        dis_rows.extend([["Playback101", "LegacyStrat", "MNQ MAR27", False] for _ in range(269)])
        self.f = Fixture(self.root, "1", "0.45", strategies=dis_rows)
        self.addCleanup(self.f.conn.close)
        self.f.save(START)
        self.call("bash", "row_setup.sh", "run", "DEMO", "50565.08", "1", "1", "0.45", "2")
        self.call("bash", "schedule.sh", "run", "week")
        # Turn FastEval50K ON on the same account before enable_row.sh
        rows = json.loads((self.root / "strategies.json").read_text())
        rows[1][3] = True
        (self.root / "strategies.json").write_text(json.dumps(rows))
        self.call("bash", "enable_row.sh", "run", MVID, code=2)
        self.assertFalse((self.r / "pin.json").exists())

        # FastEval50K enabled on a DIFFERENT DEMO account -> allowed on our chosen DEMO account!
        self.setUp()
        other_rows = [[OTHER_NAME, "FastEval50K", "MNQ MAR27", True], [OTHER_NAME, "VORB Open", "MNQ MAR27", False]]
        other_rows.extend([["Playback101", "LegacyStrat", "MNQ MAR27", False] for _ in range(269)])
        self.begin(account_arg="sha256:" + hashlib.sha256(NAME.encode()).hexdigest(),
                   account=NAME, extra_accounts=(OTHER_NAME,), start_balance=50000.0,
                   fresh=True, strategies=other_rows)
        self.f.trade("open")
        self.assertTrue(self.check("midday")["reconciled"])

    def test_r148_f2_f3_and_timeout_headers(self):
        # Verify # timeout=N on line 1 of every desktop job.
        for name in ("fp_1_configure_v18.py", "fp_2_press_ok_v18.py", "fp_3_enable.py",
                     "fp_3_inspect_on.py", "conf_ok.py", "demo_reconcile2.py"):
            self.assertRegex((ROOT / name).read_text().splitlines()[0], r"^# timeout=\d+$")
        # R148 F2: consistent duplicate execution callback accepted; unmatched FPX settlement rejected.
        self.begin()
        self.f.trade("open")
        exec_line = next(l for l in self.f.log if " execution " in l)
        i = self.f.log.index(exec_line)
        self.f.log.insert(i + 1, exec_line)
        self.check("open")
        # Unmatched FPX settlement rejected.
        self.setUp()
        self.begin()
        self.f.trade("open")
        i = next(i for i, l in enumerate(self.f.log) if " retired " in l)
        self.f.log.insert(i, FIRST + " 09:19:00.000 FPX9_rogue settled, terminal=1 executed=1")
        self.check("open", reason="exit outcome")

    def test_startup_rollover_prior_confirmed_close_and_multi_demo_notice(self):
        # Previously reconciled funded account rolling over from 2026-12-17 at FIRST startup logs prior confirmed close before first session.
        self.f = Fixture(self.root, "1", "0.45")
        self.addCleanup(self.f.conn.close)
        i = next(i for i, l in enumerate(self.f.log) if f" session {FIRST}," in l)
        self.f.log.insert(i, START.replace("T", " ") + f".000 prior confirmed close 2026-12-17 profit {self.f.cash - BASE_CASH:.2f}")
        self.f.save(START)
        self.call("bash", "row_setup.sh", "run", "DEMO", f"{BASE_CASH:.2f}", "1", "1", "0.45", "2")
        self.call("bash", "schedule.sh", "run", "week")
        self.assertIn("ROW ON", self.call("bash", "enable_row.sh", "run", MVID))
        self.check("morning")
        # Multi-DEMO notice.py: another DEMO account enabled on row 2 while row 1 turns ON with Order Confirmation.
        multi_notice = "\n".join([
            "Before switch | rows read 272 of 272 | DEMO rows observed [(1, False)] | enabled [(2, '<other account>')] | unreadable [] | scan complete",
            "Checking click point for one DEMO enable attempt",
            "Dispatched one DEMO enable click",
            "Switch could not be confirmed: new NinjaTrader window(s) left open: ['Order Confirmation']",
            "After switch | rows read 272 of 272 | DEMO rows observed [(1, True)] | enabled [(1, 'DEMO'), (2, '<other account>')] | unreadable [] | scan complete",
            "DEMO final observed state: True",
            "Rollback could not be confirmed: NinjaTrader dialog blocks the switch: ['Chart - ES MAR27', 'Order Confirmation']",
            "After rollback | rows read 272 of 272 | DEMO rows observed [(1, True)] | enabled [(1, 'DEMO'), (2, '<other account>')] | unreadable [] | scan complete",
            "DEMO after rollback: True",
            "STOP: enable validation failed; see the observed states above",
            "[exit 1]",
        ])
        nf = self.root / "multi_notice.txt"
        nf.write_text(multi_notice)
        self.call(sys.executable, "-IB", str(ROOT / "notice.py"), str(nf), code=0)
        # Reject if the other account changed or a second DEMO row turned on.
        bad = self.root / "bad_notice.txt"
        bad.write_text(multi_notice.replace("enabled [(1, 'DEMO'), (2, '<other account>')]", "enabled [(1, 'DEMO')]"))
        self.call(sys.executable, "-IB", str(ROOT / "notice.py"), str(bad), code=1)

    # ---- R151 regressions ----

    def prepare_start(self, **kwargs):
        self.f = Fixture(self.root, **kwargs)
        self.addCleanup(self.f.conn.close)

    def refused_start(self, reason=None, case="ok", selector="DEMO"):
        self.f.save(START, case)
        self.call("bash", "row_setup.sh", "run", selector, f"{self.f.start_balance:.2f}", "1", "1", "0.45", "2")
        self.call("bash", "schedule.sh", "run", "week")
        self.call("bash", "enable_row.sh", "run", MVID, code=2)
        self.assertFalse((self.r / "pin.json").exists())
        if reason:
            self.assertIn(reason, json.loads((self.r / "evidence.json").read_text())["issues"])
        self.assert_no_leaks()

    def test_r151_f1_private_inventory(self):
        labels = ("UNVERIFIED_STRATEGY", "UNVERIFIED_INSTRUMENT")
        self.prepare_start(strategies=[[NAME, *labels, False]])
        self.f.save(START)
        # Inspect the masked job output itself, before the controller discards it.
        job = self.root / "fp_3_inspect_on.py"
        job.write_text(job.read_text().replace("__ACCOUNT__", "DEMO").replace(
            "__INSPECT_MODE__", "PREFLIGHT").replace("__EXPECTED_ROWS__", "0"))
        out = self.call("bash", "box.sh", str(job), forbid=(NAME, OTHER_NAME, *labels))
        self.assertIn("STOP: inspection: unexpected other DEMO rows", out)

    def test_r151_f2_notice_identity(self):
        third = OTHER_NAME + "0"
        rows = [[OTHER_NAME, "FastEval50K", "MNQ MAR27", True], [third, "VORB Open", "MNQ MAR27", False]]
        selector = "sha256:" + hashlib.sha256(NAME.encode()).hexdigest()
        self.begin(case="notice_stable", account_arg=selector, extra_accounts=(OTHER_NAME, third), strategies=rows)
        self.assertIn("conf_ok.py", self.calls())
        for case in ("notice_after", "notice_final"):
            with self.subTest(case=case):
                self.setUp()
                self.prepare_start(extra_accounts=(OTHER_NAME, third), strategies=rows)
                self.refused_start(case=case, selector=selector)
                self.assertEqual(self.calls()[-1], "fp_3_enable.py")
                self.assertNotIn("conf_ok.py", self.calls())

    def test_r151_f3_history_required(self):
        self.prepare_start()
        self.f.save(START)
        self.history = "unknown"
        self.call("bash", "row_setup.sh", "run", "DEMO", str(BASE_CASH), "1", "1", "0.45", "2", code=2)
        self.assertFalse((self.root / "calls").exists())

    def test_r151_f3_missing_archive(self):
        self.prepare_start()
        self.f.fills = [x for x in self.f.fills if x[9] not in BASE_EXEC]
        self.f.orders = [o for o in self.f.orders if o[0] not in BASE_ORDERS]
        self.assertTrue(self.f.fills and self.f.orders)  # Later history survives in both views.
        self.refused_start("database or account difference")

    def test_r151_f4_signal_eligibility(self):
        for slot, close, trade, reason in (
            ("open", "16:00", dict(offset=-25), "signal timing or reuse"),
            ("open", "12:15", {}, "open settings"),
            ("midday", "16:00", dict(offset=5), "signal timing or reuse"),
            ("midday", "16:00", dict(short=True, st=80, tg=160), "midday settings"),
        ):
            with self.subTest(slot=slot, close=close, trade=trade):
                self.setUp()
                self.begin(week=WEEK.replace(FIRST + " 16:00", FIRST + " " + close))
                self.f.trade(slot, **trade)
                self.check(slot, reason=reason)

    def test_r151_f4_submitted_size(self):
        self.begin("40")
        # A five-micro order with one fill and a cancelled remainder is valid.
        self.f.trade("open", offset=2)
        entry = self.f.orders[-4]
        entry[4], entry[6] = 5, 1
        self.f.log = [l.replace("qty 1 stop", "qty 5 stop") if "submitting open" in l else l for l in self.f.log]
        self.assertEqual(self.check("open")["slots"]["open"]["micros"], 1)
        # The same one-micro fill on a one-micro submission is undersized.
        self.f.trade("midday")
        self.check(reason="funded sizing")

    def test_r151_f5_delayed_ids(self):
        self.begin()
        self.f.trade("open")
        entry, exit_order = self.f.orders[-4], self.f.orders[-1]
        for order, action, link in ((entry, "Buy", ""), (exit_order, "Sell", entry[1])):
            oid, name = order[:2]
            i = next(i for i, line in enumerate(self.f.log) if line.endswith(f"{name} {oid}") or
                     line.endswith(f"{name} returned order {oid}"))
            self.f.log[i] = self.f.log[i][:-len(oid)]
            stamp = self.f.log[i][:24]
            when = stamp[:19].replace(" ", "T")
            self.f.log.insert(i + 1, stamp + f"order {oid} {name} ({link}) {action} Filled qty 1 filled 1 "
                              f"stop 0 limit 0 error NoError  OCO  at {when}")
        self.check("open")
        # A later return without terminal evidence must still fail.
        self.f.trade()
        i = next(i for i, l in enumerate(self.f.log) if l.endswith(" " + self.f.orders[-4][0]))
        self.f.log[i] = self.f.log[i].rsplit(" ", 1)[0] + " "
        self.check(reason="entry return")

    def test_r151_f5_residual_order(self):
        self.begin("40")
        self.f.trade(multi=True)
        # Two already closed. An order for five that filled three and cancelled is too large.
        exit_order = self.f.orders[-1]
        exit_order[4], exit_order[6] = 5, 1
        self.check(reason="exit quantity")

    def test_r151_f5_signed_request(self):
        self.begin("40")
        self.f.trade(multi=True, short=True)
        self.f.log = [l.replace("qty 3 signed -3", "qty 3 signed 3") for l in self.f.log]
        self.check(reason="exit quantity")

    def test_r151_f5_realized_model(self):
        for field, wrong in ((FIRST, "2026-12-17"), ("2.00", "3.00")):
            with self.subTest(field=field):
                self.setUp()
                self.begin()
                self.f.trade()
                i = next(i for i, l in enumerate(self.f.log) if "realized model" in l)
                line = self.f.log[i]
                self.f.log[i] = line[:24] + line[24:].replace(field, wrong)
                self.check(reason="realized model")

    def test_r151_f6_rollover_close(self):
        for count in (0, 2):
            with self.subTest(count=count):
                self.setUp()
                self.begin()
                self.check()
                self.f.session(datetime.fromisoformat("2026-12-20T17:01"), "2026-12-21")
                i = next(i for i, l in enumerate(self.f.log) if "prior confirmed close" in l)
                self.f.log[i:i+1] = [self.f.log[i]] * count
                self.check("morning", day="2026-12-21", reason="rollover close mismatch")

    def test_r151_f6_startup_floor(self):
        self.prepare_start(start_balance=50000, opening_cash=52100, opening_floor=-2000)
        i = next(i for i, l in enumerate(self.f.log) if f" session {FIRST}," in l)
        self.f.log.insert(i, self.f.log[i][:24] + "prior confirmed close 2026-12-17 profit 2100.00")
        self.refused_start("rollover close mismatch")

    def test_r151_f6_reminder_boundary(self):
        self.prepare_start(start_balance=50000, opening_cash=54600, emit_reminder=False)
        self.refused_start("payout reminder mismatch")

    def test_r151_f6_entry_reconciliation(self):
        self.begin()
        self.f.trade()
        i = next(i for i, l in enumerate(self.f.log) if "recovery marker installed" in l)
        del self.f.log[i - 1]
        self.check(reason="missing entry reconciliation")


for variant, expected in bracket_fixture.CASES.items():
    setattr(OrdinaryFunded, "test_bracket_" + variant, bracket_fixture.ordinary_case(variant, expected))


def submission_case(fpx, case, reason):
    def test(self):
        self.begin()
        self.f.trade("open")
        temp = "9f00e1d2c3b4a5968778695a4b3c2d1e"
        self.f.submission(temp, fpx, case)
        if case == "reuse":
            self.f.trade("midday")
            self.f.submission(temp)
        evidence = self.check("midday" if case == "reuse" else "open", reason=reason)
        self.assertNotIn(temp, json.dumps(evidence))
    return test


for fpx in (False, True):
    for case, reason in {
        "wrong_return": "return name missing or ambiguous",
        "valid": None, "no_evidence": None, "other_name": "temporary ID reused",
        "duplicate": "duplicate order return", "late": "temporary ID reused",
        "different": "inconsistent retained", "state": "temporary ID reused",
        "numeric": "exit return" if fpx else "entry return", "missing": "temporary ID missing later",
        "earlier": "conflicting or earlier", "ambiguous": "conflicting or earlier",
        "collision": "temporary ID conflicts with database", "reuse": "temporary ID reused",
    }.items():
        setattr(OrdinaryFunded, "test_submission_" + ("fpx_" if fpx else "entry_") + case, submission_case(fpx, case, reason))


def failure(case, reason):
    def test(self):
        self.begin()
        self.check(case=case, reason=reason)
    return test


for case, reason in {"stale": "stale heartbeat", "stalled": "heartbeat stalled", "run": "run changed",
                     "working": "working order", "position": "open position", "unstable": "database or account",
                     "incomplete": "account or database read", "bad_output": "incomplete check",
                     "timeout": "incomplete check"}.items():
    setattr(OrdinaryFunded, "test_" + case, failure(case, reason))


def component_case(route, variant, valid):
    def test(self):
        self.begin("40" if route in ("split", "partial") else "1", debit="0.94", rt="1.88")
        self.f.burst(route, variant)
        if route == "stop" and not variant:
            self.assertEqual([float(l.split()[5]) for l in self.f.log if " USD CashValue " in l],
                             [50564.73, 50564.54, 50564.53, 50564.14, 50563.79, 50563.60, 50563.59, 50563.20, 50542.70])
        report = self.check(reason=None if valid else "unexplained cash movement")
        self.assertEqual(report["reconciled"], valid)
        if valid:
            self.assertEqual(report["dailyMicros"], {"partial": 3, "split": 5}.get(route, 1))
    return test


for route in ("stop", "target", "timed", "slot_end", "split", "partial"):
    setattr(OrdinaryFunded, "test_components_" + route, component_case(route, "", True))
for variant in ("duplicate", "boundary", "interleaved", "late", "late_entry", "credit", "excess", "short", "restore", "offpath",
                "reversed", "before_fill", "after_exit", "early_entry", "early_exit", "before_partial"):
    setattr(OrdinaryFunded, "test_components_" + variant, component_case(
        "split" if variant in ("before_partial", "interleaved") else "stop", variant, variant in ("boundary", "duplicate", "interleaved")))


if __name__ == "__main__":
    unittest.main()
