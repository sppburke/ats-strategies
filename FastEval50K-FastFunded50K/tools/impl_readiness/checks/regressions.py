"""Run identical synthetic evidence against either implementation, never the deployed evidence."""
from contextlib import redirect_stderr, redirect_stdout
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
TARGET = Path(sys.argv[1]) if __name__ == "__main__" and len(sys.argv) == 2 else HERE.parent
sys.path.insert(0, str(TARGET / "checks"))
import review
import kits
from ordinary import ordinary, settings
from receipts import calibration
from recovery import recovery

# The same new fixture builders feed both implementations.
sys.path[:0] = [str(HERE), str(kits.BOT)]
from cal_fe.evidence import Stop
from cases import fixture
import dual_samples as dual
from drill_samples import CURRENT, MONDAY, archived_ordinary, drill_run
from samples import CONFIG, ID, RID, b8, fx, put


def alter(path, old, new):
    text = kits.read(path)
    assert old in text
    put(path, text.replace(old, new))


class Archives(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=HERE)
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.f = fx.Fixture(self.root)
        self.addCleanup(self.f.conn.close)
        self.ord, self.d1, self.d2 = [self.root / k for k in ("run_20261220_one", "run_D1_20261221", "run_D2_20261221")]
        self.ord.mkdir()

    def drill(self, route="open", kind="D1"):
        if kind == "D1":
            self.chain(route, None)
            return self.d1
        self.chain("flat", route)
        return self.d2

    def chain(self, first="open", second="open"):
        self.enterContext(dual.synthetic_install(self.root))
        argv, prior = dual.weekend(self.root, self.f, with_trade=False)
        self.args = review.arguments(argv)
        if first is not None:
            prior = drill_run(self.d1, self.f, "D1", first, monday_prior=prior)
        if second is not None:
            drill_run(self.d2, self.f, "D2", second, monday_prior=prior)

    def collect(self, *drills):
        self.args.drill = list(drills)
        return review.collect(self.args)


class Regression(Archives):
    def test_r1_acknowledgment_race_preserves_recovery(self):
        self.drill("early")
        result = self.collect(self.d1)
        self.assertEqual((result["D1"], result["HAND"]), (review.OK, review.NO))

    def test_r1_equal_authorization_time(self):
        self.assertFalse(recovery(self.drill("equal"), CURRENT)[-1])

    def test_r1_no_independent_intact_view(self):
        self.assertFalse(recovery(self.drill("first_closed", "D2"), CURRENT)[-1])

    def test_r1_post_claims_intact_after_database_exit(self):
        root = self.drill("equal")
        for path in (root / "bracket").glob("*_1.*"):
            path.rename(path.with_name(path.name.replace("_1.", "_2.")))
        for ext in ("txt", "verdict"):
            put(root / f"bracket/state_1.{ext}", kits.read(root / f"bracket/state_2.{ext}"))
        put(root / "bracket/view_1.txt", kits.read(root / "tf_183150_456.txt"))
        with self.assertRaises(ValueError):
            recovery(root, CURRENT)

    def test_r2_d2_cannot_be_first(self):
        self.chain(None, "flat")
        result = self.collect(self.d2)
        self.assertEqual((result["O"], result["D2"]), (review.OK, review.BAD))

    def test_r2_extra_decision_without_request(self):
        self.chain("flat")
        put(self.d2 / "owner_extra_hold.decision.txt", "2026-12-16 Pre-authorize one more\n")
        self.assertEqual(self.collect(self.d1, self.d2)["D2"], review.BAD)

    def test_r2_reject_changed_pre_roll_floor(self):
        self.chain()
        path = self.d2 / "pre_first.json"
        put(path, dict(kits.data(path), floor=-2001))
        # The first PRE and the settings agree with one another but disagree with D1.
        for name in ("pre_baseline.json", "history.before.json"):
            put(self.d2 / name, kits.data(path))
        alter(self.d2 / "drill.env", "PRE_FLOOR=-2000", "PRE_FLOOR=-2001")
        self.assertEqual(self.collect(self.d1, self.d2)["D2"], review.BAD)

    def test_r2_defer_d2_veto(self):
        self.chain()
        put(self.d1 / "bracket/defer_d2", "DEFER D2\n")
        result = self.collect(self.d2, self.d1)
        self.assertEqual((result["D1"],result["D2"]), (review.OK,review.BAD))

    def test_r2_late_completion(self):
        self.chain()
        for path in (self.d1 / "d1_complete.json", self.d2 / "d2_start.json"):
            alter(path, "19:05:00", "19:15:00")
        alter(self.d2 / "d2_start.json", "19:08:00", "19:15:01")
        self.assertEqual(self.collect(self.d1,self.d2)["D2"], review.BAD)

    def test_r2_no_restore_after_abort(self):
        root = self.drill()
        put(root / "charts.failed", "")
        with self.assertRaises(ValueError):
            recovery(root, CURRENT)

    def test_r2_unmatched_calibration(self):
        self.chain()
        alter(kits.only(self.args.cal, "*_reconcile_CAL_*.txt"), "checks: 172", "checks: 174")
        result = self.collect(self.d2, self.d1)
        self.assertEqual((result["I"], result["F"]), (review.OK, review.OK))
        for key in ("C", "O", "G3"):
            self.assertEqual(result[key], review.BAD)

    def test_r2_changed_daily_balance_before_rollover(self):
        self.chain()
        for name in ("history.before.json", "pre_first.json"):
            path = self.d1 / name
            put(path, dict(kits.data(path), dayPnl=1))
        result = self.collect(self.d1, self.d2)
        for key in ("O", "D1", "D2", "HAND", "G3"):
            self.assertEqual(result[key], review.BAD)

    def test_r2_unvalidated_predecessor(self):
        logs, snap = archived_ordinary(self.ord, self.f)
        old = logs[4]
        logs[4] = old.replace("validated=True", "validated=False")
        self.assertNotEqual(logs[4], old)
        alter(self.ord / "startup.state", old, logs[4])
        with self.assertRaises(ValueError):
            ordinary(self.ord, MONDAY, dual.OLD, logs, snap)

    def test_r2_p3_diagnostic_adverse(self):
        logs, snap = archived_ordinary(self.ord, self.f)
        # P3 also searches for adverse service text outside a primary HOLD.
        extra = "2026-12-20 17:04:01.000 audit: order or price connection unavailable"
        logs.insert(-1, extra)
        path = self.ord / "startup.state"
        for key in ("log.sent", "log.count"):
            alter(path, key+"=12", key+"=13")
        put(path, kits.read(path)+"log: "+extra+"\n")
        with self.assertRaises(ValueError):
            ordinary(self.ord, MONDAY, dual.OLD, logs, snap)

    def test_r3_positive_reported_rt(self):
        cfg = dict(CONFIG, VERIFIED="0", DEBIT="-1")
        for name in ("settings", "disabled"):
            put(self.ord / (name+".json"), cfg)
        with self.assertRaises(ValueError):
            settings(self.ord)

    def test_r3_zero_calibration_rt(self):
        self.f.cash += 1
        prev = fixture(self.root, self.f)
        path = self.root / "state.json"
        put(path, dict(kits.data(path),entry_cash=50565.08,cash_series=[["18:40:00", self.f.cash]]))
        with self.assertRaises(ValueError):
            calibration(self.root, self.root, ID, prev)

    def test_r3_internal_ordinary_cost(self):
        prior = archived_ordinary(self.ord, self.f)
        cfg = dict(CONFIG, COST="1.99")
        for name in ("settings", "disabled"):
            put(self.ord / (name+".json"), cfg)
        path = self.ord / "attempt.json"
        put(path, dict(kits.data(path), config=cfg))
        with self.assertRaises(ValueError):
            ordinary(self.ord, MONDAY, dual.OLD, *prior)

    def test_r3_signed_cost(self):
        self.chain()
        b8(self.root, "1.88", "0.94", cost="1.99")
        result = self.collect(self.d1, self.d2)
        for key in ("O", "B4", "D1", "D2", "HAND", "G3"):
            self.assertEqual(result[key], review.BAD)

    def test_r3_signed_rt_without_ordinary(self):
        self.drill("flat")
        self.assertEqual(self.collect(self.d1)["D1"], review.OK)
        # With no ordinary run, the fee check must still compare B8 with D1.
        isolated = review.arguments(["--drill", str(self.d1), "--b8", str(self.args.b8)])
        self.assertEqual(review.collect(isolated)["B4"], review.MAN)
        b8(self.root, rt="1.89", debit="0.94")
        result = review.collect(isolated)
        self.assertEqual((result["D1"], result["B4"]), (review.BAD, review.BAD))

    def test_r3_no_signed_b8(self):
        self.drill("flat")
        self.args.b8 = None
        result = self.collect(self.d1)
        self.assertEqual((result["D1"], result["B4"]), (review.BAD, review.BAD))

    def test_r3_ambiguous_b8(self):
        self.drill("flat")
        put(self.args.b8, "RESULT: NOT VERIFIED: incomplete\n"+kits.read(self.args.b8))
        self.assertEqual(self.collect(self.d1)["B4"], review.BAD)

    def test_r4_cal_wrong_current_end(self):
        prev = fixture(self.root, self.f)
        path = self.root / "state.json"
        put(path,dict(kits.data(path), end="NORMAL: VERDICT cal_done: PASS | run " + "e"*32))
        with self.assertRaises(Stop):
            calibration(self.root, self.root, ID, prev)

    def test_r4_exit_zero(self):
        out = io.StringIO()
        with patch("review.collect",return_value=review.verdicts(set(review.ITEMS),set())), redirect_stdout(out):
            self.assertEqual(review.main([]), 0)
        self.assertIn("EXIT 0 REQUIRES MANUAL REVIEW  NO AUTHORIZATION", out.getvalue().splitlines()[-1])

    def test_documents_session_and_receipts(self):
        for name in ("READINESS.md", "RUN.md"):
            text = kits.read(TARGET / name)
            self.assertIn("verified session-off inspection", text)
            self.assertIn("session completes the drills", text)
        checklist = kits.read(TARGET / "READINESS.md")
        for receipt in ("startup.state", "BRACKET CLOSED", "hold.request", "handoff_ack",
                        "owner_extra_hold.decision.txt", "record_install/", "release.private",
                        "charts.restored", "d1_complete.json", "d2_start.json", "19:15"):
            self.assertIn(receipt, checklist)


def mutation(scope, pattern, old=None, new=None):
    def test(self):
        if scope == "ordinary":
            args = archived_ordinary(self.ord, self.f)
            folder = self.ord
        elif scope == "chain":
            self.chain()
            folder = self.root
        else:
            folder = self.drill(kind=scope)
        path = kits.only(folder, pattern)
        if old is None:
            path.unlink()
        else:
            alter(path, old, new)
        if scope == "chain":
            self.assertEqual(self.collect(self.d2, self.d1)["D2"], review.BAD)
        else:
            with self.assertRaises((ValueError, OSError, KeyError, Stop)):
                if scope == "ordinary":
                    ordinary(folder, MONDAY, dual.OLD, *args)
                else:
                    recovery(folder, CURRENT)
    return test


# Each independent mutation has its own test and before/after result.
for label, spec in {
    "r2_missing_startup": ("ordinary", "startup.state"),
    "r2_startup_prefix_collision": ("ordinary", "startup.state", fx.RID, fx.RID[:-1]+"b"),
    "r2_unknown_p3": ("ordinary", "startup.state", "log.sent=12", "log.sent=11"),
    "r2_changed_sunday_plan": ("ordinary", "expected_replacement.json", '"b8_cost_per_micro": "2"', '"b8_cost_per_micro": "3"'),
    "r2_off_history_run": ("ordinary", "ord_one_off_history.json", fx.RID, "f"*32),
    "r2_changed_remove_history": ("ordinary", "ord_one_remove_history.json", "26435.25", "26435.50"),
    "r2_archive_missing": ("ordinary", "*midday/history.before.json"),
    "r2_ack_absent": ("D1", "sr_*.handoff_ack.txt"),
    "r2_ack_different_run": ("D1", "sr_*.handoff_ack.txt", RID, RID[:-1]+"a"),
    "r2_reservation": ("D1", "hold.request"),
    "r2_dispatch_failed": ("D2", "hold_*.txt", "completed", "failed"),
    "r2_authority_too_early": ("D1", "handoff.json", "18:45:52", "18:45:30"),
    "r2_stopped_control": ("D2", "bracket/state_1.verdict", "PASS", "FAIL"),
    "r2_missing_view": ("D1", "bracket/view_1.txt"),
    "r2_open_last_view": ("D2", "bracket/view_2.txt"),
    "r2_bracket_altered_leg": ("D1", "bracket/view_1.txt", "910001", "910003"),
    "r2_wrong_closing_execution": ("D1", "bracket/view_2.txt", "910002_1", "910002_5"),
    "r2_missing_release": ("D1", "release.private"),
    "r2_release_unlocked": ("D2", "release.private", "lock kept: True", "lock kept: False"),
    "r2_off_verdict": ("D2", "d2_off_result.txt", "OK: d2", "OK: d1"),
    "r2_remove_inventory": ("D1", "d1_remove_check.txt", "rows 270", "rows 271"),
    "r2_missing_restore": ("D1", "charts.restored"),
    "r2_d2_restarted_process": ("D2", "charts_after.txt", "20:03:03", "20:03:04"),
    "r2_remove_switch_still_present": ("D1", "d1_remove_state.txt", "files.manual=0", "files.manual=1"),
    "r2_missing_zero_probe": ("D2", "d2_probe_1.txt"),
    "r2_missing_hold_approval": ("chain", "run_D2*/owner_extra_hold.ok"),
    "r2_timer_receipt": ("D2", "timers.before"),
    "r2_install_result": ("D1", "record_install/result.txt", "VERIFIED", "UNCONFIRMED"),
    "r2_missing_preinstall": ("D2", "record_install/before.txt"),
    "r2_readback_digest": ("D1", "record_install/readback.state", "B"*64, "C"*64),
    "r2_install_run": ("D1", "record_install/before.txt", RID, "f"*32),
    "r2_install_log": ("D1", "record_install/before.txt", "log.sha256=", "wrong.sha256="),
    "r2_stale_installed_state": ("D1", "installed.state", RID, "f"*32),
    "r2_d1_completion": ("chain", "run_D1*/d1_complete.json"),
    "r2_d1_verdict": ("chain", "run_D1*/d1_complete.json", "PASS", "FAIL"),
    "r2_deferred": ("chain", "run_D2*/d2_start.json"),
    "r2_late_start": ("chain", "run_D2*/d2_start.json", "19:08:00", "19:15:00"),
    "r2_d2_start_binding": ("chain", "run_D2*/d2_start.json", RID, "e"*32),
    "r2_extra_decision": ("chain", "run_D2*/owner_extra_hold.decision.txt"),
    "r2_extra_hold_request": ("chain", "run_D2*/owner_extra_hold.ok", "Z", ".000Z"),
    "r4_missing_sent": ("ordinary", "*morning/sent"),
    "r4_late_morning": ("ordinary", "*morning/sent", "08:31:30", "08:37:00"),
    "r4_stale_slot": ("ordinary", "*night/evidence.json", "08:35:", "08:34:"),
    "r4_stale_watch_end": ("D1", "watch.log", "D1_OPEN_HELD", "D1_OPEN_HANDOFF"),
    "r4_failed_verdict": ("D1", "state.json", "d1_check: PASS", "d1_check: FAIL"),
    "r4_stale_check": ("D1", "state.json", "18:45:10", "18:41:10"),
    "r4_missing_paired_view": ("D2", "tf_200330_*.txt"),
    "r4_wrong_paired_view": ("D1", "tf_184512_*.txt", "910001", "910003"),
    "r4_no_post_done": ("D2", "post_done"),
    "r4_conflicting_post_run": ("D1", "post_summary.txt", "CT, run ", "CT, run "+"f"*32+", prior run "),
    "r4_extra_fee_verdict": ("D1", "reconcile_POST.*", "fee_check_ok=True", "fee_check_ok=False\nfee_check_ok=True"),
    "r4_conflicting_exit": ("D2", "reconcile_POST.*", "[exit 0]", "[exit 9]\n[exit 0]"),
    "r4_stale_a10": ("D1", "post_summary.txt", "digest): ", "digest): 77"),
}.items():
    setattr(Regression, "test_"+label, mutation(*spec))


class Controls(Archives):
    def test_combined_zero_trade_day(self):
        self.chain()
        result = self.collect(self.d2, self.d1)
        self.assertEqual([k for k, v in result.items() if v == review.BAD], [])
        for key in ("C", "F", "O", "D1", "D2", "HAND", "G3"):
            self.assertEqual(result[key], review.OK)
        self.assertEqual(result["ONE"], review.NO)
        self.assertEqual(result["B4"], review.MAN)

    def test_wrong_post_run(self):
        root = self.drill()
        alter(root / "post_summary.txt", "run "+RID, "run "+RID+"a")
        with self.assertRaises(ValueError):
            recovery(root, CURRENT)

    def test_monday(self):
        self.chain()
        self.assertEqual(kits.baseline.INSTALL, self.args.install)
        self.assertNotEqual(CURRENT[1], dual.OLD[1])
        for folder in (self.d1, self.d2):
            env = kits.drill.load_env(folder / "drill.env")
            self.assertEqual((env["BUILD"], env["MVID"]), CURRENT)
            self.assertEqual(kits.baseline.approved_v45(env), kits.banner(*CURRENT))
        result = self.collect(self.d2, self.d1)
        for key in ("O", "D1", "D2", "HAND"):
            self.assertEqual(result[key], review.OK)

    def test_d2_only_handoff(self):
        self.chain("flat", "open")
        result = self.collect(self.d1, self.d2)
        self.assertEqual((result["D1"], result["D2"], result["HAND"]), (review.OK, review.OK, review.OK))


def suite():
    tests = unittest.defaultTestLoader.loadTestsFromTestCase(Regression)
    tests.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(Controls))
    return tests


if __name__ == "__main__":
    suite_result = unittest.TestResult()
    with redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
        suite().run(suite_result)
    for status, issues in (("ERROR", suite_result.errors), ("FAIL", suite_result.failures)):
        for failed_case, details in issues:
            print(status, failed_case._testMethodName)
    print("regressions and controls", suite_result.testsRun, "failures", len(suite_result.failures), "errors", len(suite_result.errors))
    sys.exit(0 if suite_result.wasSuccessful() else 1)
