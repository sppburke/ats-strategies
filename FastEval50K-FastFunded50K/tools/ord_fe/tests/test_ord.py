"""Offline end-to-end tests. Transport, systemd, time, mask and UI are replaced only in a disposable copy."""
import ast
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace
import sunday_fixture
from fixture import Fixture, ROOT, FIRST, START, MVID, NAME, datetime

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


class Ordinary(unittest.TestCase):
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
        # Use local synthetic install/calibration roots, keeping the real
        # adjacent offline recovery and startup parsers.
        bot = Path(__file__).resolve().parents[2]
        path = p / "sunday.py"
        path.write_text(path.read_text().replace('BOT / "impl_recrec"', repr(str(bot / "impl_recrec")))
                        .replace("BOT = Path(__file__).resolve().parents[1]", "BOT = Path(__file__).resolve().parent"))
        path = p / "startup_pin.py"
        path.write_text(path.read_text().replace('Path(__file__).resolve().parents[1] / "impl_readiness/checks"',
                                               repr(str(bot / "impl_readiness/checks")))
                        .replace("from kits import", "sys.path.insert(0, str(Path(__file__).parent))\nimport sunday\nfrom kits import"))
        for file in ("controller.py", "box.sh"):
            path = p / file
            text = path.read_text().replace("/mnt/data/orderflox-research/box/watch/findings", str(p/"find"))
            for orig, stub in [("box/guard.sh", "guard.sh"), ("playback/mask.py", "mask.py"), ("box/a7/job.sh", "job.sh")]:
                text = text.replace("/mnt/data/orderflox-research/"+orig, str(p/stub))
            text = text.replace("/usr/bin/systemctl", str(p/"systemctl"))
            text = text.replace("datetime.now(CT).replace(tzinfo=None)", 'datetime.fromisoformat((HERE / "time").read_text())')
            text = text.replace("$(date +%s)", '$(TZ=America/Chicago date -d "$(cat time)" +%s)')
            assert "/mnt/data/orderflox-research" not in text
            path.write_text(text)

    def call(self, *args, code=0):
        p = subprocess.run(args, cwd=self.root, env=dict(os.environ, HOME=str(self.root), TMPDIR=str(self.root),
                           PYTHONDONTWRITEBYTECODE="1"), capture_output=True, text=True, timeout=15)
        self.assertNotIn(NAME, p.stdout+p.stderr)
        self.assertEqual(p.returncode, code, (args, p.stdout, p.stderr))
        return p.stdout.strip()

    def begin(self, size="1", debit="0.45", week=WEEK, case="ok", rt="1"):
        self.f = Fixture(self.root, size, debit, rt=rt)
        self.addCleanup(self.f.conn.close)
        self.f.save(START, case)
        (self.root / "week").write_text(week)
        self.assertIn("disabled", self.call("bash", "row_setup.sh", "run", "50565.08", size, rt, debit, "2"))
        a,b = [json.loads(p.read_text()) for p in sorted(self.root.glob("fp_*.json"))]
        self.assertEqual(a,b)
        props = dict(a)
        for k, v in dict(DrillOnly=False, DrillAccount="", DrillTimes="", MaxMicros=size, VerifiedRoundTurn=rt,
                         CashOnlyEntryPerMicro=debit, CostPerMicro="2").items():
            self.assertEqual(props["PropertyGridEditor"+k], v)
        self.assertEqual(len(self.calls()), 2)
        if START == sunday_fixture.START:
            sunday_fixture.transition(self.r, self.f)
        self.call("bash", "schedule.sh", "run", "week")
        self.call("bash", "schedule.sh", "run", "week")
        service, = self.root.glob(".config/systemd/user/*.service")
        self.assertIn("ExecStart=/usr/bin/python3 -IB " + str(self.root), service.read_text())
        self.assertIn("ROW ON", self.call("bash", "enable_row.sh", "run", MVID))
        self.assertTrue((self.r / "pin.json").exists())

    def calls(self):
        return (self.root / "calls").read_text().splitlines()

    def poll(self):
        return self.call("/usr/bin/python3", "-IB", "controller.py", "poll", "run")

    def check(self, slot="midday", case="ok", reason=None, day=FIRST, at=None):
        at = at or {"night":"08:35", "morning":"08:31", "open":"11:20", "midday":"14:35"}[slot]
        self.f.save(day+"T"+at, case)
        n = len(self.calls())
        out = self.poll()
        f = self.r / (day+"_"+slot)
        summary = (f / "summary.txt").read_text().rstrip()
        file, = (self.root / "find").glob("*_"+day+"_"+slot)
        self.assertEqual(summary, file.read_text().strip())
        self.assertIn(summary, out.splitlines())
        self.assertEqual(len(self.calls()), n+1)
        self.assertEqual(self.calls()[-1], "demo_reconcile2.py")
        self.assertEqual(self.poll(), "")
        self.assertEqual(len(self.calls()), n+1)
        if reason:
            self.assertTrue(summary.startswith("ORD ATTENTION " + slot + ": "), summary)
            self.assertIn(reason, summary)
        else:
            self.assertEqual(summary, "ORD OK "+slot)
        for path in self.r.rglob("*"):
            if path.is_file():
                text = path.read_text()
                self.assertNotIn(NAME, text)
                self.assertNotIn("recovery marker installed", text)
        if (f / "evidence.json").exists():
            return json.loads((f / "evidence.json").read_text())

    def _with_start_edit(self, edit):
        save = Fixture.save
        def wrapped(f, when, case="ok"):
            if when == START and not getattr(f, "_edited", False):
                f._edited = True
                edit(f)
            return save(f, when, case)
        return patch.object(Fixture, "save", wrapped)

    def test_r155_second_build_line_at_start(self):
        # As R155 found in ord_ff: a second build line after a valid startup must not pin.
        with self._with_start_edit(lambda f: f.note(datetime.fromisoformat(START), f"FastEval50K v999, module {MVID}, Calculate=OnBarClose")):
            with self.assertRaises(AssertionError):
                self.begin()
        self.assertIn("build or preamble", json.loads((self.r / "evidence.json").read_text())["issues"])

    def test_r155_second_build_line_later(self):
        # ... nor pass a later observation.
        self.begin()
        self.f.note(datetime.fromisoformat(FIRST + "T08:00"), f"FastEval50K v999, module {MVID}, Calculate=OnBarClose")
        self.check("morning", reason="build or preamble")

    def test_r155_completed_preceding_run_build_line(self):
        # A completed preceding run's own build line (before its startup) is still accepted.
        def edit(f):
            i, = [i for i, line in enumerate(f.log) if " startup " in line and "run=" + "c" * 32 in line]
            f.log.insert(i, f.log[i][:24] + "FastEval50K v43, module 0a1b2c3d-0000-4000-8000-000000000043, Calculate=OnBarClose")
        with self._with_start_edit(edit):
            self.begin()
        self.check("morning")

    def test_full_day(self):
        self.begin()
        self.f.trade("night")
        self.check("morning")
        e = self.check("night")
        self.assertEqual(e["slots"]["night"], dict(micros=1, exits=1, pairs=1, entries=1))
        self.f.trade("open", short=True)
        self.check("open")
        self.f.trade("midday")
        e = self.check()
        self.assertTrue(e["reconciled"])
        self.assertEqual(e["dailyMicros"], 3)
        self.assertEqual(len(list((self.root / "find").glob("FINDING_*"))), 4)
        self.assertEqual(self.call("bash", "reconcile.sh", "ORD", "run", FIRST), "")

    def test_multi_short_split(self):
        self.begin("40")
        self.f.trade(multi=True, short=True)
        e = self.check()
        self.assertEqual(e["slots"]["midday"], dict(entries=1, micros=5, pairs=2, exits=2))
        self.assertTrue(e["reconciled"])

    def test_execution_fees(self):
        self.call("bash", "row_setup.sh", "run", "50565.08", "40", "1", "-1", "2", code=2)
        self.assertFalse(self.r.exists())
        self.begin("40")
        self.f.debit = "-1"  # The database and log agree on positive charges.
        self.f.trade(multi=True)
        self.check(reason="cash only fee difference")

    def test_flat_zero_signals(self):
        self.begin()
        self.assertEqual(self.check()["dailyMicros"], 0)

    def test_sunday_calendar(self):
        book = (ROOT / "RUNBOOK_ord_fe.md").read_text()
        week = book.split("```text\n", 1)[1].split("```", 1)[0]
        self.assertEqual(week, WEEK.split("\n", 1)[1] + "2026-12-25 closed\n")
        start, day = sunday_fixture.START, sunday_fixture.DAY
        with patch("fixture.START", start), patch("fixture.FIRST", day), patch.dict(globals(), START=start):
            self.begin(week=week, rt="1.88", debit="0.94")
        self.assertEqual(self.poll(), "")
        self.check("morning", day=day)
        self.assertEqual([p.name for p in self.r.glob("2026-*")], [day + "_morning"])

    def test_session_retry_instructions(self):
        book = (ROOT / "RUNBOOK_ord_fe.md").read_text()
        for expected in ("before any dispatch", "<tag>_r2", "ord_one_r2", "ord_multi_r2",
                         "never reuse or overwrite", "no blind retries"):
            self.assertIn(expected, book, expected)

    def test_monday_shutdown_before_drills(self):
        book = (ROOT / "RUNBOOK_ord_fe.md").read_text().split("## Monday 21 Dec shutdown")[1].split("## Change from 1 to 40")[0]
        steps = ["zero-trade day", "2026-12-21_midday/summary.txt", "ORD OK midday",
                 "reconciled=true", 'session_off_fe.sh" "$ONE" ord_one', "SESSION OFF OK: ord_one",
                 "ALL RUNS STOPPED", "stationary heartbeat", 'systemctl --user disable --now "$timer"',
                 'session_remove_fe.sh" "$ONE" ord_one', "ROW REMOVED OK: ord_one", "270", "history.before.json", "D1-0"]
        for step in steps:
            self.assertIn(step, book, step)
            book = book.split(step, 1)[1]

    def test_wednesday_shutdown(self):
        book = (ROOT / "RUNBOOK_ord_fe.md").read_text().split("## Wednesday 23 Dec")[1].split("## Box rules")[0]
        self.assertNotIn("session_remove_fe.sh", book)
        for step in ("14:35", "2026-12-23_midday/summary.txt", "ORD OK midday", "reconciled=true",
                     'session_off_fe.sh" "$MULTI" ord_multi', "ALL RUNS STOPPED", "SESSION OFF OK: ord_multi"):
            self.assertIn(step, book, step)
            book = book.split(step, 1)[1]

    def test_flat_step_receipts(self):
        book = (ROOT.parent / "rehearsal_fe/FLAT_fe_checklist.md").read_text()
        self.assertIn("install_fe/flat_env_1217.sh", book)
        source = (ROOT.parent / "install_fe/flat_env_1217.sh").read_text()
        helper = (source[source.index("_flat_state="):source.index("_flat_load()")] +
                  source[source.index("flat_receipt()"):source.index("flat_remove()")])
        helper += '\n_flat_state="$PWD/1217_flat.env"\n'
        # Run only the capture function with a synthetic masked producer.
        for step in ("a5_reconcile", "a6_manual_on", "a9_reconcile", "a10_release",
                     "a12b_reconcile", "a13_remove"):
            self.assertEqual(book.count("flat_receipt " + step + " "), 1)
            output = "Request creation completed at 2026-12-17T23:01:02.1234567Z UTC for DEMO.manual"
            if step == "a13_remove":
                output = "rows 271 -> 270\n[exit 0]"
            rc = 7 if step == "a9_reconcile" else 0
            script = helper + '\nH=$PWD; TAG=1217; BUILD=v44\nfake() { echo "$1"; return "$2"; }\n'
            self.call("bash", "-c", script + 'flat_receipt "$1" fake "$2" "$3"', "test", step, output, str(rc), code=rc)
            path, = self.root.glob("1217_" + step + "_??????.txt")
            self.assertEqual(path.read_text().splitlines(), [f"command exit {rc}", *output.splitlines()])
            self.assertEqual(path.stat().st_mode & 0o077, 0)

    def test_zero_trade_history_for_d1(self):
        self.begin()
        (self.r / "manual_ids.json").write_text("{}")
        self.check("morning")
        self.assertFalse(list(self.r.rglob("history.before.json")))
        self.check("night")
        self.check("open")
        self.assertTrue(self.check()["reconciled"])
        path = self.r / (FIRST + "_midday/history.before.json")
        self.assertTrue(path.is_file())
        self.assertEqual(path.stat().st_mode & 0o077, 0)
        h = json.loads(path.read_text())
        self.assertEqual((len(h["exec_terms"]), len(h["order_terms"]), h["manual_ids"]), (7, 13, {}))
        self.assertEqual(h["order_terms"]["747786120007"][-1], 26435.222222)
        self.assertEqual(h["order_terms"]["747786120089"][0], "")
        self.f.session(datetime.fromisoformat("2026-12-20T17:01"), "2026-12-21")
        self.check(day="2026-12-21", case="unstable", reason="database or account")
        self.assertEqual(len(list(self.r.rglob("history.before.json"))), 1)

    def test_ord_history_terms_and_independent_manual_ids(self):
        def prior_close(f):
            f.orders[-1][1] = f.fills[-1][7] = "Manual"
        with self._with_start_edit(prior_close):
            self.begin()
        manual = {"789103": "789103_1"}
        (self.r / "manual_ids.json").write_text(json.dumps(manual))
        self.f.trade()
        report = self.check()
        self.assertNotIn("789103", json.dumps(report))
        path = self.r / (FIRST + "_midday/history.before.json")
        self.assertTrue(path.is_file())
        rec = dict(line.split("=") for line in
                   (self.f.folder / "FastEval50K" / (NAME + ".txt")).read_text().splitlines())
        orders = {r[0]: r[1:12] + [round(float(r[12]), 6)] for r in self.f.orders}
        fills = {r[9]: r[:9] + r[10:] for r in self.f.fills}
        expected = {k: rec[k] for k in ("start", "floor", "confirmedProfit", "modelProfit", "dayPnl", "lastEod")}
        expected.update(cash=round(self.f.cash, 2), exec_ids=sorted(fills), order_ids=sorted(orders),
                        order_terms=orders, exec_terms=fills, manual_ids=manual)
        self.assertEqual(json.loads(path.read_text()), expected)
        self.assertIsInstance(json.loads(path.read_text())["exec_terms"]["789100_1"][4], float)

    def test_manual_map_must_match_reconciled_exit(self):
        self.begin()
        (self.r / "manual_ids.json").write_text('{"789103":"789100_1"}')
        self.check(reason="incomplete check")
        self.assertFalse(list(self.r.rglob("history.before.json")))

    def test_hold(self):
        self.begin()
        self.f.note(datetime.fromisoformat(FIRST+"T02:10"), "HOLD: synthetic (no new entries until restart)")
        self.f.note(datetime.fromisoformat(FIRST+"T02:11"), "additional safety fault: trade cash or cleanup unconfirmed for 60 seconds")
        e = self.check("night", reason="HOLD")
        self.assertEqual(e["faults"], 1)

    def test_notice_and_no_second_click(self):
        self.begin(case="notice")
        self.assertEqual(json.loads((self.r / "confirmation.json").read_text()), {"acknowledged":True})
        self.call("bash", "enable_row.sh", "run", MVID, code=2)
        self.assertEqual(self.calls().count("fp_3_enable.py"), 1)

    def test_log_prefix(self):
        self.begin()
        self.f.trade("night")
        self.check("morning")
        self.f.log[-1] = self.f.log[-1].replace("02:04:00", "02:04:01")
        self.check("night", reason="log history changed")

    def test_protective_reduction(self):
        self.begin("40")
        self.f.trade(multi=True)
        # The last pair originally protected three contracts. A real FPX filled three.
        for leg in self.f.orders[-3:-1]:
            oid, name, _, _, qty, _, _, oco, limit, stop, *_ = leg
            signal = self.f.orders[-6][1]
            leg[4] = 2
            self.f.log.insert(self.f.log.index(next(l for l in self.f.log if "entry return" in l)) + 1,
                FIRST + " 11:35:00.000 " +
                f"order {oid} {name} ({signal}) Sell Working qty {qty} filled 0 stop {stop} limit {limit} error NoError  OCO {oco} at {FIRST}T11:35:00")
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

    def test_connection(self):
        self.begin()
        self.f.note(datetime.fromisoformat(FIRST+"T03:02"), "connection update Status=Connecting, PriceStatus=Connecting, PreviousStatus=Connected, PreviousPriceStatus=Connected, live Status=Connected, live PriceStatus=Connected, deferred=True")
        self.check("night", reason="connection")

    def test_reconciliation(self):
        self.begin()
        self.f.trade()
        self.check(case="cash", reason="reconciliation difference")

    def test_idle_posting_restored(self):
        self.begin()
        t = datetime.fromisoformat(FIRST+"T08:00")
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
        i = next(i for i,l in enumerate(self.f.log) if "USD CashValue #3" in l)
        self.f.log.insert(i, FIRST + " 11:39:00.000 USD CashValue #2 50000 UTC 2026-12-18T17:39:00.0000000Z")
        self.check(reason="unexplained cash movement")

    def test_multiple_night_signals(self):
        self.begin()
        self.f.trade("night")
        self.f.trade("night", short=True, offset=60)
        self.assertEqual(self.check("night")["slots"]["night"]["entries"], 2)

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
        self.f.save(FIRST + "T08:39")
        n = len(self.calls())
        self.assertEqual(self.poll(), "ORD ATTENTION night: missed check")
        self.assertEqual(self.poll(), "")
        self.assertEqual(n, len(self.calls()))
        self.check("open")
        self.check()
        n = len(self.calls())
        for day in ("19","20","21"):
            self.f.save("2026-12-"+day+"T14:35")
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
        for args in [[], ["2","1",".45","2"], ["1","-1","-1","2"], ["1","1","2","2"], ["40","1","0.45","NaN"]]:
            self.call("bash","row_setup.sh","run","50565.08",*args,code=2)
        self.assertFalse((self.root / "calls").exists())

    def test_interrupt(self):
        self.begin()
        n = len(self.calls())
        (self.r / (FIRST + "_morning")).mkdir()
        self.f.save(FIRST+"T08:31")
        self.assertEqual(self.poll(), "ORD ATTENTION morning: interrupted check")
        self.assertEqual(self.poll(), "")
        self.assertEqual(n, len(self.calls()))

    def test_refuse_off(self):
        code = (ROOT/"fp_3_enable.py").read_text()
        tree = ast.parse(code)
        node, = [n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name == "switch"]
        self.assertLess(code.index("if not desired:", code.index("def switch(")), code.index("mouse.click("))
        self.assertNotIn("mouse.click(", (ROOT / "fp_3_inspect_on.py").read_text())
        ns = dict(Stop=RuntimeError, visible_windows=lambda *a: {}, blockers=lambda *a: [])
        exec(compile(ast.Module(body=[node], type_ignores=[]), "switch", "exec"), ns)
        cc = SimpleNamespace(process_id=lambda:1, handle=2, is_enabled=lambda:True)
        with patch.dict("sys.modules", {"pywinauto": SimpleNamespace(mouse=None)}):
            with self.assertRaisesRegex(RuntimeError, "no automated switch-off"):
                ns["switch"](None, None, None, False, None, cc, None, None, None)


for variant, expected in bracket_fixture.CASES.items():
    setattr(Ordinary, "test_bracket_" + variant, bracket_fixture.ordinary_case(variant, expected))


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
        setattr(Ordinary, "test_submission_" + ("fpx_" if fpx else "entry_") + case, submission_case(fpx, case, reason))


def failure(case, reason):
    def test(self):
        self.begin()
        self.check(case=case, reason=reason)
    return test


for case, reason in {"stale":"stale heartbeat", "stalled":"heartbeat stalled", "run":"run changed",
                     "working":"working order", "position":"open position", "unstable":"database or account",
                     "incomplete":"account or database read", "bad_output":"incomplete check",
                     "timeout":"incomplete check"}.items():
    setattr(Ordinary, "test_"+case, failure(case, reason))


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
    setattr(Ordinary, "test_components_" + route, component_case(route, "", True))
for variant in ("duplicate", "boundary", "interleaved", "late", "late_entry", "credit", "excess", "short", "restore", "offpath",
                "reversed", "before_fill", "after_exit", "early_entry", "early_exit", "before_partial"):
    setattr(Ordinary, "test_components_" + variant, component_case(
        "split" if variant in ("before_partial", "interleaved") else "stop", variant, variant in ("boundary", "duplicate", "interleaved")))


if __name__ == "__main__":
    unittest.main()
