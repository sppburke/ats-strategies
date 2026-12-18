"""Synthetic only. Run with python3 -IB checks/test_review.py from impl_readiness."""
from contextlib import redirect_stdout, redirect_stderr
import hashlib
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import review
import kits
import dual_samples as dual
from cases import fixture
from ordinary import ordinary
from receipts import calibration, installed, rehearsal
from recovery import before, recovery
from samples import CONFIG, DAY, ID, RID, STAMP, b8, flat, fx, ordinary_day, put, setup_install, sr, start, stop


class Review(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory(dir=HERE)
        self.addCleanup(td.cleanup)
        self.root = Path(td.name)

    def db(self, *args):
        f = fx.Fixture(self.root, *args)
        self.addCleanup(f.conn.close)
        return f

    def run_kit(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            rc = review.main(argv)
        self.assertFalse(err.getvalue())
        lines = out.getvalue().splitlines()
        self.assertEqual(len(lines), len(review.ITEMS) + 1)
        self.assertTrue(lines[-1].startswith("SUMMARY  ") and lines[-1].endswith("NO AUTHORIZATION"))
        result = {}
        for key, line in zip(review.ITEMS, lines):
            self.assertTrue(line in {key+"  "+v for v in (review.OK, review.BAD, review.NO, review.MAN)})
            result[key] = line.split("  ")[1]
        return rc, result

    def test_absent_does_not_claim_any_automatic_exercise(self):
        rc, result = self.run_kit([])
        self.assertEqual(rc, 1)
        for k in review.ITEMS:
            self.assertEqual(result[k], review.MAN if k in review.HUMAN else review.NO)
        self.assertEqual(len(result), len(review.ITEMS))

    def test_manual_and_automated_states_never_authorize(self):
        auto = set(review.ITEMS) - review.HUMAN
        for k in auto:
            self.assertEqual(review.verdicts({k}, set())[k], review.OK)
            self.assertEqual(review.verdicts(set(), set())[k], review.NO)
            self.assertEqual(review.verdicts({k}, {k})[k], review.BAD)
        self.assertTrue(all(review.verdicts(set(review.ITEMS),set())[item] == review.MAN for item in review.HUMAN))

    def test_readiness_table_matches_output(self):
        text = kits.read(HERE.parent / "READINESS.md")
        for k in review.ITEMS:
            self.assertEqual(text.count("| " + k + " |"), 1)

    def test_bad_cli_private_paths_or_evaluator_output_do_not_escape(self):
        secret = "DEMO77777777\nforeign-name"
        for args in (["--unrecognized",secret],["--cal",secret],["--ordinary",secret,DAY]):
            self.assertEqual(self.run_kit(args)[0], 2)
        def fail(*unused):
            print(secret)
            print(STAMP + secret, file=sys.stderr)
            raise SystemExit(secret)
        with patch("receipts.installed", fail):
            self.assertEqual(self.run_kit(["--install",secret])[1]["I"], review.BAD)

    def test_receipts_and_mixed_install(self):
        source, csv = b"synthetic", b"synthetic,csv\n"
        setup_install(self.root, source, csv)
        with patch.dict(kits.PINS, v43=hashlib.sha256(source).hexdigest()), \
             patch("receipts.CSV_HASH", hashlib.sha256(csv).hexdigest()):
            self.assertEqual(installed(self.root), (ID, "1216"))
            put(self.root / "10_eval_extreme_output_verified.txt", kits.banner("v44", ID[1]))
            self.assertEqual(self.run_kit(["--install",str(self.root)])[1]["I"], review.BAD)

    def test_flat_rehearsal_and_missing_clearance(self):
        _, last = flat(self.root)
        self.assertTrue(rehearsal(self.root, "1216", ID) == last)
        put(self.root / "1216_a10_release_180500.txt","unverified")
        with self.assertRaises(ValueError):
            rehearsal(self.root, "1216", ID)

    def test_calibration_stopped_and_unexplained_commission(self):
        prev = fixture(self.root, self.db())
        rt, debit = calibration(self.root, self.root, ID, prev)
        self.assertEqual((rt, debit), (1, kits.number(".45")))
        raw = kits.only(self.root, "*_reconcile_CAL_*.txt")
        put(raw, kits.read(raw).replace("'25000', '0',", "'25000', '99',"))
        with self.assertRaises(ValueError):
            calibration(self.root, self.root, ID, prev)

    def test_calibration_detail_in_run_only(self):
        prev = fixture(self.root, self.db())
        other = self.root / "flat"
        other.mkdir()
        raw = kits.only(self.root, "*_reconcile_CAL_*.txt")
        put(other / raw.name, "RESULT: UNRESOLVED\n")
        self.assertEqual(calibration(self.root, other, ID, prev), (1, kits.number(".45")))
        raw.replace(other / raw.name)
        with self.assertRaises(ValueError):
            calibration(self.root, other, ID, prev)

    def test_review_requires_one_loaded_v44_identity(self):
        opts = review.arguments(["--install", "i", "--flat", "f", "--cal", "c",
                                 "--cal-install", "i2", "--cal-flat", "f2", "--b8", str(b8(self.root, debit="-1"))])
        current = ("v44", ID[1])
        def collect(first, second):
            with patch("receipts.installed", side_effect=[(first, "1217"), (second, "1217")]), \
                 patch("receipts.rehearsal", return_value=RID), patch("receipts.calibration", return_value=(1, -1)):
                return review.collect(opts)
        self.assertEqual(collect(current, current)["C"], review.OK)
        self.assertEqual(collect(current, ("v44", ID[1][:-1] + "3"))["C"], review.BAD)
        self.assertEqual(collect(ID, ID)["I"], review.BAD)

    def test_startup_state_full_run_pin(self):
        book = kits.read(kits.ORD / "RUNBOOK_ord_fe.md")
        self.assertIn('90 "" > "$ONE/startup.state"', book)
        # 16 Dec (I172): the inline check moved to ord_fe/startup_pin.py; the runbook calls it with the folder and the MVID.
        self.assertIn('startup_pin.py" "$ONE" "$MVID"', book)
        logs = [s.replace("v43", "v44") for s in start()]
        path = self.root / "startup.state"
        sr(path, logs, RID, "2026-12-17T18:00:00")
        put(self.root / "settings.json", CONFIG)
        put(self.root / "calendar.json", {DAY: "16:00"})
        api = kits.evaluator(CONFIG, DAY, {DAY: "16:00"})
        def verify(rid):
            pin = dict(day=DAY, run=api.digest(rid))
            put(self.root / "pin.json", pin)
            put(self.root / "attempt.json", dict(mvid=ID[1], config=CONFIG, day=DAY))
            put(self.root / "evidence.json", dict(pin=pin))
            return subprocess.run([sys.executable, "-IB", str(kits.ORD / "startup_pin.py"), str(self.root), ID[1]],
                                  capture_output=True, text=True)
        ok = verify(RID)
        self.assertEqual((ok.returncode, ok.stdout.strip()), (0, RID))
        self.assertNotEqual(verify(RID[:-1] + "c").returncode, 0)
        put(path, kits.read(path).replace("log.sent=6", "log.sent=5"))
        self.assertNotEqual(verify(RID).returncode, 0)

    def test_cal_hold_never_becomes_normal(self):
        prev = fixture(self.root, self.db())
        file = self.root / "state.json"
        put(file, dict(kits.data(file), hold={"code":"NO_STOP"}))
        with self.assertRaises(ValueError):
            calibration(self.root, self.root, ID, prev)

    def test_r155_second_at_start(self):
        rows = start() + [STAMP + kits.banner("v44", ID[1])]
        with self.assertRaises(ValueError):
            kits.segment(rows, RID, kits.banner(*ID), False)

    def test_r155_later_even_if_summary_ok(self):
        logs, snap = ordinary_day(self.root, self.db())
        logs.insert(-1, STAMP + "FastEval50K v999, module unknown")
        with self.assertRaises(ValueError):
            ordinary(self.root, DAY, ID, logs, snap)

    def test_r155_closed_predecessor_is_separate(self):
        old = "f" * 32
        logs = start(old) + [stop(old, STAMP)] + start()
        self.assertTrue(kits.segment(logs, RID, kits.banner(*ID), False))

    def test_c4_scoped_pair(self):
        rows = start()[3:]
        pair = STAMP + ("connection update Status=Connecting, PriceStatus=Connecting, PreviousStatus=Disconnected, "
                        "PreviousPriceStatus=Disconnected, live Status=Connected, live PriceStatus=Connected, deferred=True")
        cleared = STAMP + "connection confirmed, deferred update cleared"
        self.assertFalse(kits.startup(rows, "v43", True))
        self.assertTrue(kits.startup(rows+[pair,cleared], "v44", True))
        for b, tail in (("v43",[pair,cleared]), ("v44",[pair]), ("v44",[cleared]),
                        ("v44",[pair,cleared,cleared]), ("v44",[pair.replace("live Status=Connected","live Status=?"),cleared])):
            with self.assertRaises(ValueError):
                kits.startup(rows+tail, b, True)

    def mixed(self, later=False):
        self.enterContext(dual.synthetic_install(self.root))
        args = dual.mixed(self.root, self.db(), later)
        # Use the original argument vocabulary for the positive control on both
        # implementations. The previous collector must actually see the two builds.
        index = args.index("--swap")
        swap = self.root / "swap"
        nested = self.root / "flat/swap"
        swap.rename(nested)
        rc, result = self.run_kit(args[:index] + args[index+2:])
        nested.rename(swap)
        self.assertEqual(rc, 1)  # still missing demonstrations
        for key in ("I", "F", "C", "O", "ONE", "MID", "D1", "D2", "HAND", "G3", "L04", "B7"):
            self.assertEqual(result[key], review.OK, key)
        self.assertEqual(result["LOT"], review.OK if later else review.NO)
        self.assertEqual(result["TIME"], review.NO)
        self.assertEqual(self.run_kit(args), (rc, result))
        return args

    def rejected(self, args, key):
        rc, result = self.run_kit(args)
        self.assertEqual((rc, result[key]), (2, review.BAD))
        self.assertNotEqual(set(result.values()), {review.BAD})  # no invocation failure
        if key in ("O", "D1", "D2"):
            for prerequisite in ("I", "F", "C"):
                self.assertEqual(result[prerequisite], review.OK, prerequisite)
        if key in ("D1", "D2"):
            self.assertEqual(result["O"], review.OK)
        if key == "D2":
            self.assertEqual(result["D1"], review.OK)
        if key == "O" and "2026-12-23" in args:
            self.assertEqual((result["D1"], result["D2"], result["HAND"]), (review.OK, review.OK, review.OK))
        return result

    def mutate(self, args, key, path, old, new):
        file = self.root / path
        original = kits.read(file)
        self.assertIn(old, original)
        put(file, original.replace(old, new))
        self.rejected(args, key)
        put(file, original)

    def test_v45_mixed_install_and_archives(self):
        args = self.mixed()
        for name, replacement in (("--cal-install", "current"), ("--install", "old"),
                                  ("--cal-flat", "flat"), ("--flat", "old-flat")):
            altered = list(args)
            altered[altered.index(name)+1] = str(self.root / replacement)
            self.rejected(altered, "F" if "flat" in name else "I")
        for name in ("--cal-install", "--cal-flat"):
            index = args.index(name)
            self.rejected(args[:index] + args[index+2:], "C")
        self.mutate(args, "I", "current/target.env", "v45", "v46")
        self.mutate(args, "I", "old/target.env", "1217", "1218")
        self.mutate(args, "I", "current/10_eval_base_output_verified.txt", "v45", "v44")
        self.mutate(args, "I", "old/10_eval_extreme_output_verified.txt", "v44", "v45")
        with patch.dict(kits.PINS, v45="unapproved"):
            self.rejected(args, "I")
        legacy = self.root / "other"
        legacy.mkdir()
        setup_install(legacy, b"other", dual.CSV)
        with patch.dict(kits.PINS, v43=dual.digest(b"other")):
            args[args.index("--cal-install")+1] = str(legacy)
            self.rejected(args, "I")

    def test_v45_friday_seed_binds_monday_drills(self):
        args = self.mixed()
        current = self.root / "current"
        self.assertEqual(kits.baseline.INSTALL, current)
        # Keep the Analyzer metadata consistent. Only the drill gate requires Friday's date.
        for receipt in ("10_seed_attempt.txt", "10_eval_base_meta.json"):
            path = current / receipt
            original = kits.read(path)
            self.assertIn("20261218", original)
            put(path, original.replace("20261218", "20261217"))
        self.assertEqual(installed(current), (dual.NEW, "1218"))
        for kind in ("D1", "D2"):
            with self.assertRaises(ValueError):
                kits.baseline.gate(self.root / f"run_{kind}_20261221")
        result = self.rejected(args, "D1")
        self.assertEqual((result["D2"], result["HAND"]), (review.BAD, review.BAD))

    def test_v45_transition_proof_and_predecessors(self):
        args = self.mixed()
        self.mutate(args, "C", "cal/cal.env", "2"*32, "4"*32)
        self.mutate(args, "C", "cal/cal.env", "BASE_EXEC=5", "BASE_EXEC=7")
        self.mutate(args, "C", "cal/state.json", '["18:30:03", 50564.14]', '["18:30:03", 50565.08]')
        self.mutate(args, "C", "cal/morning_sr_184100_final.txt", "#3 50564.53", "#3 50564.52")
        self.mutate(args, "I", "current/12_state_check.txt", "now: 5", "now: 0")
        self.mutate(args, "I", "current/12_retained_sr.txt", "files.manual.gate=1", "files.manual.gate=0")
        self.mutate(args, "F", "swap/post_sr.txt", "rec.modelProfit=-22.5", "rec.modelProfit=-22.38")
        self.mutate(args, "F", "swap/post_rows.txt", "b"*64, "c"*64)
        self.mutate(args, "F", "flat/1218_sr_a11_170000.txt", "3"*32, "8"*32)
        self.mutate(args, "F", "flat/1218_sr_a7_170000.txt", "2026-12-21", "2026-12-22")
        self.mutate(args, "O", "one/startup.state", "4"*32, "2"*32)
        self.mutate(args, "O", "one/startup.state", "rec.modelProfit=-22.380000000004657", "rec.modelProfit=-22.37999")
        self.mutate(args, "D2", "run_D2_20261221/drill.env", dual.NEW[1], dual.OLD[1])
        (self.root / "swap/post_sr.txt").unlink()
        self.rejected(args, "F")

    def test_v45_burst_totals_bounds_and_corrections(self):
        args = self.mixed()
        prior = "run_D1_20261221/prior.state"
        # Final balances and the independent account archive still agree in each mutation.
        for old, new in (("#4 50541.76", "#4 50541.77"), ("#8 50540.82", "#8 50540.83"),
                         ("#3 50542.15", "#3 50542.19"), ("#6 50541.22", "#6 50541.22001"),
                         ("#4 50541.76 UTC 2026-12-21T17:35:00.0000000Z",
                          "#4 50541.76 UTC 2026-12-21T17:35:00.0050001Z"),
                         ("#5 50541.41", "#5 50542.70"), ("#9 50544.82", "#9 50544.83"),
                         ("execution sequence 4", "execution sequence 3")):
            self.mutate(args, "O", prior, old, new)

    def test_v45_later_independent_history(self):
        args = self.mixed(later=True)
        self.mutate(args, "O", "multi/ord_multi_off_state.txt", "9"*32, fx.RID)
        self.mutate(args, "O", "multi/stopped.state", "log.sha256=", "log.sha256=1")
        put(self.root / "multi/2026-12-23_midday/history.before.json",
            kits.read(self.root / "run_D1_20261221/history.before.json"))
        self.rejected(args, "O")

    def test_v45_c4_and_extra_banner(self):
        with patch.dict(kits.PINS, v45=dual.digest(b"current")):
            lines = start(identity=dual.NEW)
            pair = STAMP + ("connection update Status=Connecting, PriceStatus=Connecting, PreviousStatus=Disconnected, "
                            "PreviousPriceStatus=Disconnected, live Status=Connected, live PriceStatus=Connected, deferred=True")
            clear = STAMP + "connection confirmed, deferred update cleared"
            self.assertTrue(kits.startup(lines[3:] + [pair, clear], "v45", True))
            for tail in ([pair], [clear], [pair, clear, clear], [pair.replace("live Status=Connected", "live Status=?"), clear]):
                with self.assertRaises(ValueError):
                    kits.startup(lines[3:] + tail, "v45", True)
            for extra in (dual.OLD, dual.NEW):
                with self.assertRaises(ValueError):
                    kits.segment(lines + [STAMP + kits.banner(*extra)], RID, kits.banner(*dual.NEW), False)

    def test_no_trade_day_and_interrupted_slot(self):
        logs, snap = ordinary_day(self.root, self.db(), slot=None)
        self.assertFalse(ordinary(self.root, DAY, ID, logs, snap)[2])
        put(self.root / (DAY+"_night/summary.txt"), "ORD ATTENTION night: incomplete check\n")
        with self.assertRaises(ValueError):
            ordinary(self.root, DAY, ID, logs, snap)

    def test_missing_claim(self):
        logs, snap = ordinary_day(self.root, self.db())
        (self.root / (DAY+"_morning")).rename(self.root / "omitted")
        with self.assertRaises(ValueError):
            ordinary(self.root, DAY, ID, logs, snap)

    def test_reported_fees_and_open_trade_are_distinct(self):
        logs, snap = ordinary_day(self.root, self.db("1","-1"), slot="open")
        flags = ordinary(self.root, DAY, ID, logs, snap)[2]
        self.assertTrue({"reported", "single-open"} <= flags)
        self.assertEqual(review.coverage(flags), {"ONE","OPEN"})

    def test_one_micro_working_pair_timed_and_short_debit(self):
        logs, snap = ordinary_day(self.root, self.db(), extra=True)
        flags = ordinary(self.root, DAY, ID, logs, snap)[2]
        self.assertEqual(review.coverage(flags), {"ONE","MID","PAIR","TIME","L04"})
        # A transient one-cent shortfall followed by the right debit AND right final posting.
        i = next(index for index, line in enumerate(logs) if "USD CashValue #1" in line)
        short = logs[i].replace("50573.63", "50573.64")
        changed = [s.replace("CashValue #2","CashValue #3").replace("CashValue #1","CashValue #2")
                    .replace("execution sequence 1","execution sequence 2").replace(" sequence 2,"," sequence 3,") for s in logs]
        changed.insert(i,short)
        with self.assertRaises(ValueError):
            ordinary(self.root, DAY, ID, changed, snap)

    def test_no_inference_from_cap_or_return(self):
        logs, snap = ordinary_day(self.root, self.db("40"))
        flags = ordinary(self.root, DAY, ID, logs, snap)[2]
        self.assertEqual(review.coverage(flags), {"L04"})

    def test_multi_partial_cancel_and_residual_size(self):
        logs, snap = ordinary_day(self.root, self.db("40"), multi=True, extra=True)
        flags = ordinary(self.root, DAY, ID, logs, snap)[2]
        self.assertTrue({"LOT","PART","RESID","R3"} <= review.coverage(flags))
        with self.assertRaises(ValueError):
            ordinary(self.root, DAY, ID, [s.replace("qty 3 signed 3","qty 5 signed 5") for s in logs], snap)
        leg = next(row for row in snap["order_terms"].values() if row[0] == "Stop loss" and row[6].startswith("790"))
        leg[6] = "unmatched"
        with self.assertRaises(ValueError):
            ordinary(self.root, DAY, ID, logs, snap)

    def test_cancel_without_fill(self):
        f = self.db()
        logs, snap = ordinary_day(self.root, f, slot=None)
        sig = "FPL9_"+"9"*32
        t = "2026-12-18 11:36:00.000 "
        messages = [
            f"recovery marker installed for {sig}, entry cutoff CT {DAY}T14:15:00",
            f"submitting midday entry {sig} side 1 qty 1 stop 12 target 20 ticks, CT deadline {DAY}T14:30:00, cash 50574.08, model 9.00, room 2000.00",
            f"entry return {sig} 890000", "cancellation requested for remaining "+sig,
            "cash expected 50574.08 from 50574.08, gross 0.00, modeled net 0.00, execution fees 0, execution sequence 0",
            "cash confirmed 50574.08, real profit 9.00, model 9.00, sizing 9.00",
            f"retired {sig}, flat and cleaned up, recovery marker cleared, status trading"]
        logs[-1:-1] = [t+m for m in messages]
        report = self.root / (DAY + "_midday/evidence.json")
        put(report, dict(kits.data(report), lines=len(logs)-1, logDigest="c"*64, orders=14))
        f.order("890000",sig,0,1,1,0,fx.datetime.fromisoformat(DAY+"T11:36:00"))
        from samples import snapshot
        snap = snapshot(f)
        self.assertEqual(review.coverage(ordinary(self.root, DAY, ID, logs, snap)[2]), {"CANCEL"})
        snap["order_terms"]["890000"][5] = 2
        with self.assertRaises(ValueError):
            ordinary(self.root, DAY, ID, logs, snap)

    def test_disconnect_and_mutated_marker(self):
        fixture(self.root, self.db(), "D1")
        self.assertEqual(recovery(self.root, ID)[0], "D1")
        put(self.root/"fault_failed.txt","D1_failed")
        with self.assertRaises(ValueError):
            recovery(self.root, ID)

    def test_pre_record_strict_sub_micro_tolerance(self):
        fixture(self.root, self.db(), "D1")
        path = self.root / "pre_baseline.json"
        pre = kits.data(path)
        for k in ("start", "floor", "confirmedProfit", "modelProfit", "dayPnl"):
            value = kits.number(pre[k])
            for sign in (1, -1):
                put(path, dict(pre, **{k: str(value + sign * kits.number(".000000999"))}))
                before(self.root)
                put(path, dict(pre, **{k: str(value + sign * kits.number(".000001"))}))
                with self.assertRaises(ValueError):
                    before(self.root)
        put(path, dict(pre, cash=pre["cash"] + 0.0000001))
        with self.assertRaises(ValueError):
            before(self.root)
        pre["exec_terms"][next(iter(pre["exec_terms"]))][5] += 0.0000001
        put(path, pre)
        with self.assertRaises(ValueError):
            before(self.root)

    def test_post_rounds_model_and_daily_to_cents(self):
        fixture(self.root, self.db(), "D2")
        # Same trading date, so both PREs already contain the same round-trip doubles.
        pre = kits.data(self.root / "pre_baseline.json")
        pre.update(modelProfit="8.999999999995343", dayPnl="0.000000000004657")
        for name in ("pre_first.json", "pre_baseline.json", "history.before.json"):
            put(self.root / name, pre)
        self.assertEqual(recovery(self.root, ID)[0], "D2")
        raw = kits.only(self.root, "reconcile_POST.*")
        put(raw, kits.read(raw).replace("fee_check_ok=True", "fee_check_ok=False"))
        with self.assertRaises(ValueError):
            recovery(self.root, ID)

    def test_same_evening_d1_then_d2(self):
        first, second = Path("D1"), Path("D2")
        d1 = dict(EVENING="2026-12-21", DRILL="18:30", DRILL_KIND="D1", PREV_ROUTE="ordinary", PREV_RUN=fx.RID,
                  VERIFIED_RT="1", CASH_ONLY="0.45", COST="2.00")
        d2 = dict(d1, DRILL="20:00", DRILL_KIND="D2", PREV_ROUTE="post_drill", PREV_RUN=RID)
        hist = dict(order_terms={"910000": [1]}, exec_terms={"910000_1": [1]}, manual_ids={}, cash=50613.08)
        def collect(env=d2, pre=hist, stopped=True):
            def recover(path, identity):
                if path == first:
                    if not stopped:
                        raise ValueError()
                    return "D1", RID, hist, False
                return env["DRILL_KIND"], "d"*32, {}, False
            sources = {first: (d1, {}, []), second: (env, pre, [])}
            # Deliberately supply the later folder first.
            with patch("completion.admission"), patch("recovery.before", side_effect=sources.__getitem__), patch("recovery.recovery", recover):
                return review.collect(review.arguments(["--drill", "D2", "--drill", "D1", "--b8", str(b8(self.root))]))
        result = collect()
        self.assertEqual((result["D1"], result["D2"]), (review.OK, review.OK))
        self.assertEqual(collect(dict(d2, EVENING="2026-12-22"))["D2"], review.OK)
        for change in (dict(DRILL="18:30"), dict(DRILL="18:00"), dict(PREV_RUN=RID[:-1]+"a"),
                       dict(PREV_ROUTE="ordinary")):
            self.assertEqual(collect(dict(d2, **change))["D2"], review.BAD)
        self.assertEqual(collect(dict(d2, DRILL_KIND="D1"))["D1"], review.BAD)
        for key in hist:
            self.assertEqual(collect(pre=dict(hist, **{key: None}))["D2"], review.BAD)
        self.assertEqual(collect(stopped=False)["D2"], review.BAD)
        self.assertEqual(collect(dict(d2, PREV_ROUTE="ordinary"), stopped=False)["D2"], review.BAD)

    def test_restart_and_dll_change(self):
        fixture(self.root, self.db(), "D2")
        self.assertEqual(recovery(self.root, ID)[0], "D2")
        file = self.root / "recover_state_after.txt"
        put(file,kits.read(file).replace("d"*64,"f"*64))
        with self.assertRaises(ValueError):
            recovery(self.root, ID)

    def test_pre_fault_pair_cannot_be_replaced(self):
        fixture(self.root, self.db(), "D1")
        view = self.root / "tf_183150_456.txt"
        put(view, kits.read(view).replace("910001", "980001"))
        with self.assertRaises(ValueError):
            recovery(self.root, ID)

    def test_no_unverified_handoff(self):
        fixture(self.root, self.db(), "D1")
        st = kits.data(self.root / "state.json")
        st.update(end="D1_OPEN_HELD: test", hold=dict(code="D1_OPEN_HANDOFF",state="completed"),ack=True)
        put(self.root / "state.json", st)
        # 16 Dec (R159/I167): an open outcome needs the session's delegated handoff (route owner, no closing ids).
        with self.assertRaises(ValueError):
            kits.baseline.main(self.root, "gate", [])
        put(self.root / "handoff.json", dict(run=st["run"], exclusive=True, verified=True, route="owner",
                                              authorized_ct=st["evening"] + "T21:00:00"))
        kits.baseline.main(self.root, "gate", [])
        put(self.root / "state.json", dict(st,ack=False))
        with self.assertRaises(ValueError):
            kits.baseline.main(self.root, "gate", [])

    def test_drill_reconciliation_and_no_early_close_credit(self):
        fixture(self.root, self.db(), "D2")
        file = self.root / "state.json"
        put(file,dict(kits.data(file),end="PRE_FAULT_CLOSED: test"))
        with self.assertRaises(ValueError):
            recovery(self.root, ID)

    def test_combined_and_prior_failure_persists(self):
        opts = review.arguments(["--b8",str(b8(self.root)),"--install","i","--flat","f","--cal","c","--ordinary","o",DAY,"--drill","d"])
        logs = start(fx.RID)
        logs[0] = logs[0].split("fees per micro=")[0]+"fees per micro=1"
        api = kits.evaluator(CONFIG,DAY,{})
        flags = {"single-working","single-sibling","one","entry-cancel","single-timed","exact-debit"}
        env = dict(EVENING="2026-12-20",DRILL="18:30",PREV_ROUTE="ordinary",PREV_RUN=fx.RID,DRILL_KIND="D1",
                   VERIFIED_RT="1",CASH_ONLY="0.45",COST="2")
        fees = (1,kits.number("0.45"),2)
        with patch("receipts.installed",return_value=(("v44", ID[1]),"1217")), patch("receipts.rehearsal",return_value=RID), \
             patch("receipts.calibration",return_value=fees[:2]), patch("recovery.before",return_value=(env,{},logs)), \
             patch("recovery.recovery",return_value=("D1",RID,{},True)), \
             patch("ordinary.ordinary",return_value=(api.digest(fx.RID),fees,flags)) as obs:
            result = review.collect(opts)
            for k in ("I","F","C","O","ONE","CANCEL","TIME","D1","HAND","R2","B7"):
                self.assertEqual(result[k],review.OK)
            self.assertEqual(result["D2"],review.NO)
            opts.ordinary *= 2
            obs.side_effect = [ValueError(), obs.return_value]
            self.assertEqual(review.collect(opts)["O"], review.BAD)


if __name__ == "__main__":
    # Keep exception payloads and file paths private, even for a changed kit.
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Review)
    import regressions
    suite.addTests(regressions.suite())
    suite_result = unittest.TestResult()
    with redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
        suite.run(suite_result)
    for failed_case, details in suite_result.errors + suite_result.failures:
        print("FAIL", failed_case._testMethodName)
    print("synthetic checks", suite_result.testsRun, "failed", len(suite_result.errors)+len(suite_result.failures))
    sys.exit(0 if suite_result.wasSuccessful() else 1)
