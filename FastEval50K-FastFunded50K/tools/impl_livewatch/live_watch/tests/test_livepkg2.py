"""Offline live-package regressions. Reuse the kit's synthetic state, SSH and wake fixtures."""
from datetime import datetime
from decimal import Decimal
import fcntl
import json
import math
import time
import re
from types import SimpleNamespace
import unittest

import test_live_watch as original
from fixture import LiveFixture, ct_to_utc, fmt_utc7, sha256_bytes
import live_eval
import bracket_fixture as brackets
import r165_fixture as replay

BUILDS = (("FastEval50K", "v45"), ("FastFunded50K", "v6"))
DAY_CHECK = datetime(2026, 12, 21, 11, 20)
EVENING = datetime(2026, 12, 22, 18, 45)
ALERTS = {"HOLD", "recovery required", "open reservation"}
MEASUREMENT = "measuredFeePerSideUSD"


def bracket_history(identity, mutation, wait=False):
    # Match the watcher replay's synthetic entry and compress its surrounding callbacks.
    fx = LiveFixture(bot=identity[0], build=identity[1])
    fx.trade(qty=1, entry_price=27465.25, exit_price=27455)
    fx.log = [row.replace("TDV-ORD-E1", "789800").replace("TDV-ORD-TP1", "789801")
              .replace("Profit target", "Stop loss").replace("stop 20 target 40", "stop 40 target 80")
              .replace("micros, 27465.2 ->", "micros, 27465.25 ->")
              for row in fx.log if not row[24:].startswith(("order TDV-ORD-SL", "order TDV-ORD-TP"))]
    # The ordinary replay also edits a desktop row. Only terminal callbacks are used here.
    history = SimpleNamespace(log=fx.log, orders=[["789802"]])
    if wait:
        replay.exit_wait(history, mutation)
    elif mutation == "snapshot_only":
        replay.bracket_change(history, "snapshot_Working")
        fx.log[:] = [item for item in fx.log if not item[24:].startswith("order 789802 ")]
    else:
        replay.bracket_change(history, mutation)
    for index, line in enumerate(fx.log):
        if line[24:].startswith(("execution ", "USD CashValue ")):
            timestamp = fmt_utc7(ct_to_utc(datetime.fromisoformat(line[:23])))
            fx.log[index] = re.sub(r"\d{4}-\d\d-\d\dT[0-9:.]+Z", timestamp, line)
    return fx


def burst(identity=BUILDS[0], mode="verified", variant="r149"):
    sample = LiveFixture(bot=identity[0], build=identity[1], max_micros=40 if mode == "verified" else 1,
                         verified_fee=1.88 if mode == "verified" else -1)
    return original.cash_fixture(mode, variant, sample)


def change_posting(rows, sequence, change):
    index = replay.position(rows, f"USD CashValue #{sequence} ")
    fields = rows[index].split()
    fields[5] = str(change(Decimal(fields[5])))
    rows[index] = " ".join(fields)


def protective_exit(rows, leg):
    filled = replay.position(rows, "FPX")
    order_id = rows[filled].split()[-1]
    closer = rows.pop(filled).split()[2]
    del rows[filled]
    terminal = next(idx for idx, item in enumerate(rows)
                    if leg in item and "Sell Cancelled" in item)
    rows[terminal] = rows[terminal].replace("Cancelled", "Filled").replace("filled 0", "filled 1")
    leg_id = rows[terminal].split()[3]
    rows[:] = [row.replace(closer, leg).replace(order_id, leg_id) for row in rows]


def actions(rows, action, timing):
    first = replay.position(rows, "USD CashValue #1 ")
    if action == "cancel":
        protective_exit(rows, brackets.STOP)
        submit = replay.position(rows, "submitting ")
        rows[submit] = rows[submit].replace("qty 1", "qty 2")
        callback = replay.position(rows, "order ")
        rows[callback] = rows[callback].replace("Filled qty 1", "PartFilled qty 2")
        signal = rows[submit].split()[5]
        completed = "cancellation requested for remaining " + signal
    else:
        returned = rows.pop(replay.position(rows, "FPX"))
        completed = returned[24:]
    stamp = rows[first][:20]
    for number, delay in enumerate((0, 1, 4, 5)):
        item = rows[first+number]
        logged = 7 if timing.startswith("queued") else delay
        rows[first+number] = stamp + f"{logged:03d}" + item[23:-8] + f"{delay:03d}0000Z"
    # Posting timestamps win over a delayed log flush. Use row order for ties.
    at = {"early": 3, "queued_early": 3, "tie_before": 5, "tie_after": 5, "one": 0}.get(timing, 6)
    offset = 0 if timing.startswith("queued") else 1 if timing == "one" else 2 if at == 3 else (
        3 if timing == "tie_before" else 4)
    rows.insert(first+offset, stamp + f"{at:03d} " + completed)
    if action == "cancel":
        terminal = rows[callback][24:].replace("PartFilled", "Cancelled")
        rows.insert(first+5, stamp + "008 " + terminal)
    if action == "fpx":
        check_at = 0 if timing == "one" else 2
        intro = stamp + f"{check_at:03d} "
        spot = first + min(offset, 2)
        rows[spot:spot] = [intro + "exit wanted: end of the slot",
                           intro + "exit (end of the slot) checking " + completed.split()[0] + " qty 1 signed 1"]


class LivePackage(unittest.TestCase):
    def setUp(self):
        self.runner = original.LiveWatchTests()
        self.runner.setUp()
        self.addCleanup(self.runner.doCleanups)
        self.counter = 0

    def check(self, fixture, reason=None, *, unknown=False, measured=False, slot="open", now=DAY_CHECK,
              pins=None, **options):
        self.counter += 1
        runner = self.runner
        runner.run_dir = runner.tmp / str(self.counter)
        config = {"LIVE_EXPECTED_BUILD": fixture.build, "LIVE_EXPECTED_MAX_MICROS": str(fixture.max_micros),
                  "LIVE_EXPECTED_MVID": fixture.mvid, "LIVE_EXPECTED_DLL_SHA256": sha256_bytes(fixture.dll_bytes),
                  "LIVE_EXPECTED_SOURCE_SHA256": sha256_bytes(fixture.source_bytes),
                  "LIVE_EXPECTED_VERIFIED_FEE": "-1" if unknown else str(fixture.verified_fee)}
        config.update(pins or {})
        runner.write_live_env(config)
        result = runner.run_check(slot, fixture.bot, now, fixture, **options)
        self.assertEqual(result.returncode, int(reason is not None), result.stdout)
        self.assertFalse(result.stderr)
        report, = runner.run_dir.rglob("evidence.json")
        report_text = report.read_text()
        runner.assert_no_leaks(report_text + result.stdout, (brackets.STOP_TEMP, brackets.TARGET_TEMP))
        evidence = json.loads(report_text)
        if reason:
            self.assertIn(reason, evidence["issues"])
            self.assertIn(reason, result.stdout)
            runner.assert_no_cache(fixture)
        else:
            self.assertEqual(result.stdout.strip(), f"LIVE OK {fixture.bot} {slot}")
            self.assertFalse(evidence["issues"])
        if measured:
            self.assertEqual(set(evidence["issues"]), ALERTS)
            self.assertEqual(Decimal(evidence[MEASUREMENT]), Decimal("0.94"))
            self.assertNotIn(evidence[MEASUREMENT], result.stdout)
        else:
            self.assertNotIn(MEASUREMENT, evidence)
        return evidence

    def test_migration_evidence(self):
        for identity in BUILDS:
            for variant, reason in (
                    ("Submitted", None), ("Accepted", None), ("Working", None), ("snapshot_Working", None),
                    ("submitted_only", "temporary bracket state"), ("submitted_first", "temporary bracket state"),
                    ("long_id", "missing bracket provider"), ("empty_oco", "bracket OCO"),
                    ("Initialized", "bracket provider state"), ("Unknown", "bracket provider state"),
                    ("CancelPending", "bracket provider state"), ("CancelSubmitted", "bracket provider state"),
                    ("snapshot_CancelPending", "bracket provider state"), ("snapshot_only", "missing bracket provider")):
                with self.subTest(build=identity[1], variant=variant):
                    sample = bracket_history(identity, variant)
                    self.check(sample, reason)
                    aliases = live_eval.submission_aliases(sample.log, lambda problem: None)
                    self.assertEqual(aliases.get((brackets.STOP, brackets.STOP_TEMP)), "789801")
                    self.assertEqual(aliases.get((brackets.TARGET, brackets.TARGET_TEMP)),
                                     None if reason else "789802")

    def test_exit_wait(self):
        for identity in BUILDS:
            for variant, reason in (
                    ("matching", None), ("orphan", "unpaired order"), ("name", "temporary bracket ID reused"),
                    ("state", "temporary bracket state"), ("fill", "temporary bracket fill"),
                    ("late", "temporary bracket after final")):
                with self.subTest(build=identity[1], variant=variant):
                    sample = bracket_history(identity, variant, wait=True)
                    self.check(sample, reason)
                    aliases = live_eval.submission_aliases(sample.log, lambda problem: None)
                    self.assertEqual(aliases.get((brackets.TARGET, brackets.TARGET_TEMP)), "789802")
                    self.assertEqual(aliases.get((brackets.STOP, brackets.STOP_TEMP)),
                                     "789801" if variant in ("matching", "orphan") else None)

    def dispatch_cases(self, kind):
        for identity in BUILDS:
            for timing in ("early", "queued_early", "complete", "queued_complete", "tie_before", "tie_after",
                           "one", "repeated", "late"):
                with self.subTest(build=identity[1], timing=timing):
                    sample = burst(identity)
                    actions(sample.log, kind, timing)
                    reason = None
                    if timing in ("early", "queued_early", "tie_before"):
                        reason = "incomplete entry debit at dispatch"
                    if timing == "repeated":
                        # Existing component validation still refuses unchanged readings in a burst.
                        first = replay.position(sample.log, "USD CashValue #1 ")
                        change_posting(sample.log, 2, lambda unused: sample.log[first].split()[5])
                        reason = "cash component credit or repeat"
                    if timing == "late":
                        fourth = replay.position(sample.log, "USD CashValue #4 ")
                        sample.log[fourth] = sample.log[fourth][:-2] + "1Z"
                        reason = "cash burst split"
                    self.check(sample, reason)

    def test_split_entry_fpx(self):
        self.dispatch_cases("fpx")

    def test_split_entry_cancel(self):
        self.dispatch_cases("cancel")

    def test_dispatch_scope(self):
        for timing in ("early", "complete", "wrong_signal", "check_only"):
            with self.subTest(timing=timing):
                sample = burst()
                actions(sample.log, "cancel", timing)
                reason = None
                if timing == "wrong_signal":
                    idx = replay.position(sample.log, "cancellation requested ")
                    sample.log[idx] = sample.log[idx].replace("FPL1_", "FPL2_")
                    reason = "order evidence"
                if timing == "check_only":
                    middle = replay.position(sample.log, "USD CashValue #3 ")
                    label = sample.log[replay.position(sample.log, "entry return ")].split()[-2]
                    sample.log.insert(middle, sample.log[middle][:20] +
                                      f"002 exit (end of the slot) checking FPX1_{label} qty 1 signed 1")
                if timing == "early":
                    reason = "incomplete entry debit at dispatch"
                original.cash_fixture("verified", "r149", sample, DAY_CHECK.replace(hour=10))
                self.check(sample, reason)

    def test_combined_settlement(self):
        for identity in BUILDS:
            for route in ("stop", "target", "timed", "slot"):
                with self.subTest(build=identity[1], route=route):
                    sample = burst(identity)
                    replay.settlement(sample, "combined")
                    if route in ("stop", "target"):
                        protective_exit(sample.log, brackets.STOP if route == "stop" else brackets.TARGET)
                    else:
                        rows = sample.log
                        index = replay.position(rows, "FPX")
                        why = "scheduled CT deadline " + sample.day + "T11:15:00" if route == "timed" else "end of the slot"
                        rows.insert(index, rows[index][:24] + f"exit ({why}) checking {rows[index].split()[2]} qty 1 signed 1")
                    self.check(sample)
            for bad in ("short_entry", "short_exit", "wrong_net", "early", "unknown", "bad_cache", "bad_booking",
                        "unverified", "observation_first"):
                with self.subTest(build=identity[1], bad=bad):
                    held = bad == "unknown"
                    sample = burst(identity, "held" if held else "verified")
                    replay.settlement(sample, bad)
                    reason = "unexplained cash change"
                    overrides = {}
                    if bad == "unverified":
                        overrides["LIVE_EXPECTED_VERIFIED_FEE"] = ""
                        reason = "build or settings mismatch"
                    if bad == "observation_first":
                        at = replay.position(sample.log, "USD CashValue #5 ")
                        sample.log[at:at+2] = reversed(sample.log[at:at+2])
                    if bad == "early":
                        last = replay.position(sample.log, "USD CashValue #5 ")
                        sample.log[last] = sample.log[last].replace("15:20:01.", "15:19:59.")
                    if bad == "bad_cache":
                        obs = replay.position(sample.log, "cash observed ")
                        parts = sample.log[obs].split()
                        parts[4] = f"{Decimal(parts[4].rstrip(',')) + Decimal('.01')},"
                        sample.log[obs] = " ".join(parts)
                        reason = "record inconsistent"
                    if bad == "bad_booking":
                        del sample.log[replay.position(sample.log, "applied ")]
                        reason = "record inconsistent"
                    self.check(sample, reason, unknown=held, pins=overrides)

    def test_raw_cash_round_trip(self):
        for mode in ("verified", "held"):
            # Only discovery compares the interior component sequence.
            for number in ((2, 4, 9) if mode == "held" else (4, 9)):
                for distance in ("ulp_up", "ulp_down", "two_ulps", "fraction", "cent"):
                    with self.subTest(mode=mode, number=number, distance=distance):
                        sample = burst(mode=mode)
                        def perturb(amount):
                            if distance in ("cent", "fraction"):
                                return amount + Decimal(".01" if distance == "cent" else ".000001")
                            adjacent = math.nextafter(float(amount), -math.inf if distance == "ulp_down" else math.inf)
                            return math.nextafter(adjacent, math.inf) if distance == "two_ulps" else adjacent

                        change_posting(sample.log, number, perturb)
                        held = mode == "held"
                        good = distance.startswith("ulp_")
                        problem = ("HOLD" if held else None) if good else "unexplained cash change"
                        self.check(sample, problem, unknown=held, measured=held and good)

    def test_execution_reported_fees(self):
        for identity in BUILDS:
            for variant in ("correct", "wrong_sum", "wrong_model", "wrong_close", "missing_total"):
                with self.subTest(build=identity[1], variant=variant):
                    sample = burst(identity, "held")
                    sample.log = [item.replace("commission 0", "commission 0.94")
                                  .replace("execution fees 0,", "execution fees 1.88,") for item in sample.log]
                    if variant != "correct":
                        prefix = "closed " if variant == "wrong_close" else "cash expected "
                        index = replay.position(sample.log, prefix)
                        match, substitute = {
                            "wrong_sum": ("fees 1.88", "fees 1.87"),
                            "missing_total": ("fees 1.88", "fees 0"),
                            "wrong_model": ("net -22.50", "net -22.49"),
                            "wrong_close": ("long", "short"),
                        }[variant]
                        sample.log[index] = sample.log[index].replace(match, substitute)
                    report = self.check(sample, "HOLD", unknown=True)
                    self.assertTrue(ALERTS.issubset(report["issues"]))
                    self.assertEqual("model inconsistent" in report["issues"], variant != "correct")
                    self.assertEqual(report["modelConsistent"], variant == "correct")

    # Decision 38 deliberately preserves these acceptance limits in both trees.
    def test_accepted_by_design_different_components(self):
        for mode in ("verified", "held"):
            sample = burst(mode=mode)
            change_posting(sample.log, 5, lambda value: value + Decimal(".02"))
            held = mode == "held"
            self.check(sample, "cash burst incomplete or duplicated" if held else None, unknown=held)

    def test_accepted_by_design_duplicated_pair(self):
        for mode in ("verified", "held"):
            sample = burst(mode=mode)
            for first in (1, 5):
                # Same four debits on both sides, made by repeating a pair.
                change_posting(sample.log, first+1, lambda value: value + Decimal(".07"))
                change_posting(sample.log, first+2, lambda value: value - Decimal(".27"))
            held = mode == "held"
            self.check(sample, "HOLD" if held else None, unknown=held, measured=held)

    def test_accepted_by_design_indistinguishable_posting(self):
        for mode in ("verified", "held"):
            sample = burst(mode=mode)
            # Substitute an unrelated charge for part of the fee on both sides.
            # CashValue contains no origin tag. Both ordered sequences still match.
            for number in (1, 5):
                change_posting(sample.log, number, lambda value: value + Decimal(".03"))
            held = mode == "held"
            self.check(sample, "HOLD" if held else None, unknown=held, measured=held)

    def tuesday(self, held=False):
        history = LiveFixture(day="2026-12-23", start_ct="2026-12-22T17:02:00", verified_fee=-1, max_micros=1)
        if held:
            original.cash_fixture("held", "r149", history, datetime(2026, 12, 22, 18, 30))
            history.log = [row.replace("submitting open", "submitting night") for row in history.log]
        return history

    def test_evening_evidence(self):
        for scheduled in live_eval.VALID_SLOTS:
            with self.subTest(scheduled=scheduled):
                self.check(self.tuesday(True), "slot boundary", slot=scheduled, now=EVENING, unknown=True)
        notifications = self.runner.wake_entries()
        for after_trade in (False, True):
            with self.subTest(after_trade=after_trade):
                fixture = self.tuesday(after_trade)
                self.check(fixture, "HOLD" if after_trade else None, slot="evidence", now=EVENING,
                           unknown=True, measured=after_trade)
                self.runner.assert_no_cache(fixture)
                self.assertEqual(self.runner.wake_entries(), notifications)
                self.assertEqual(self.runner.ssh_calls()[-1]["cmd"], "state FastEval50K")
                private, = self.runner.run_dir.rglob("evidence.json")
                self.assertEqual(private.parent.parent.name, "on-demand")
                self.assertEqual(private.stat().st_mode & 0o777, 0o600)
                self.assertEqual(private.parent.stat().st_mode & 0o777, 0o700)
                self.assertFalse((self.runner.run_dir / fixture.bot / ".lock").exists())

    def test_evening_isolation(self):
        runner = self.runner
        sample = self.tuesday()
        self.check(sample, slot="evidence", now=EVENING, unknown=True)
        cache = runner.run_dir / sample.bot
        saved = {cache / "state.json": b'{"log_lines":1}', cache / "masked_log.txt": b"unrelated"}
        for path, content in saved.items():
            path.write_bytes(content)
        with (cache / ".lock").open("w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            result = runner.run_check("evidence", sample.bot, EVENING, sample)
            self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual([call["cmd"] for call in runner.ssh_calls()], ["state FastEval50K"] * 2)
        self.assertEqual({key: key.read_bytes() for key in saved}, saved)
        self.assertFalse(runner.wake_entries())
        self.assertEqual(len(list(cache.rglob("evidence.json"))), 2)

    def test_evening_guards(self):
        for variant, reason in (
                ("early", "slot boundary"), ("tomorrow", "slot boundary"), ("stopped", "run absent or stopped"),
                ("stalled", "heartbeat stalled"), ("failed", "ssh failed"), ("rate", "build or settings mismatch"),
                ("pin", "hash mismatch"), ("bad_hold", "HOLD"), ("before_reopen", "slot boundary")):
            with self.subTest(variant=variant):
                sample = self.tuesday(True)
                instant = EVENING
                options = {}
                if variant == "early":
                    instant = EVENING.replace(hour=16)
                elif variant == "tomorrow":
                    instant = EVENING.replace(day=23, hour=8)
                elif variant == "stopped":
                    sample.note(instant, f"watchdog stopped, recovery required=True {sample.pending_signal}, "
                                f"stateOk=True, validated=True, run={sample.rid}")
                elif variant == "stalled":
                    options["stalled"] = True
                elif variant == "failed":
                    options["ssh_mode"] = "fail"
                    options["ssh_rc"] = 255
                elif variant == "rate":
                    options["pins"] = {"LIVE_EXPECTED_VERIFIED_FEE": ""}
                elif variant == "pin":
                    options["pins"] = {"LIVE_EXPECTED_DLL_SHA256": "b" * 64}
                elif variant == "bad_hold":
                    sample.log[-1] = sample.log[-1].replace("commission unverified", "synthetic_secret_hold")
                elif variant == "before_reopen":
                    sample.log = [entry.replace("17:02:", "16:59:") for entry in sample.log]
                self.check(sample, reason, slot="evidence", now=instant, unknown=True, **options)
                self.assertFalse(self.runner.wake_entries())

    def test_evening_deadline(self):
        runner = self.runner
        runner.write_live_env({"LIVE_SSH_TIMEOUT": "120"})
        blocked = runner.tmp / "blocked"
        blocked.write_text("#!/bin/bash\ntrap '' TERM\nexec sleep 60\n")
        blocked.chmod(0o700)
        start = time.monotonic()
        result = runner.run_check("evidence", BUILDS[0][0], EVENING, self.tuesday(),
                                  extra_env={"LIVE_SSH_BIN": str(blocked)})
        self.assertLess(time.monotonic() - start, 35)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.strip(), "LIVE ATTENTION FastEval50K evidence: evidence unavailable")
        self.assertFalse(result.stderr)
        self.assertFalse(runner.wake_entries())

    def test_instructions(self):
        command = "bash live_watch/live_check.sh evidence FastEval50K"
        guide = (original.KIT_DIR / "RUNBOOK_live_watch.md").read_text()
        saturday = (original.BOT / "impl_vpskit/SATURDAY_RUN.md").read_text()
        stage = saturday.split("\n32. **[")[1].split("\n33. **[")[0]
        setup = saturday.split("\n34. **[")[1].split("\n35. **[")[0]
        for passage in (stage, guide):
            self.assertIn(command, passage)
            self.assertIn("never wait", passage.lower())
        self.assertIn("before enabling", setup.lower())
        self.assertIn("after enabling", setup.lower())
        self.assertNotIn("and a manual check", setup)

    def test_cash_limits_in_both_guides(self):
        for path in (original.KIT_DIR / "RUNBOOK_live_watch.md",
                     original.BOT / "impl_vpskit/docs/RECOVERY.md"):
            with self.subTest(guide=path.name):
                wording = " ".join(path.read_text().lower().split())
                for concept in ("different component amounts", "duplicated two-component sequence",
                                "indistinguishable", "multiple fills", "asymmetric fees",
                                "alternative posting order", "demo component prices", "combined exit"):
                    self.assertTrue(concept in wording, concept)


if __name__ == "__main__":
    unittest.main(verbosity=2)
