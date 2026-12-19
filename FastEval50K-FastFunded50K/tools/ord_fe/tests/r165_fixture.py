"""Shared R165 histories. Each replay uses the selected kit's own desktop, ledger and reconciliation."""
import bracket_fixture as brackets


def position(rows, prefix):
    return next(index for index, line in enumerate(rows) if line[24:].startswith(prefix))


def bracket_change(history, variant):
    rows = history.log
    brackets.replay(rows, "staggered")
    retained = position(rows, "retaining account evidence Profit target " + brackets.TARGET_TEMP)
    provider = position(rows, "order 789802 ")
    if variant == "submitted_only":
        rows[retained] = rows[retained].replace("Initialized", "Submitted")
    elif variant == "submitted_first":
        rows.insert(retained, rows[retained].replace("Initialized", "Submitted"))
    elif variant == "long_id":
        long_id = "7" * 32
        history.orders[-1][0] = long_id  # The cancelled sibling has no execution.
        rows[:] = [line.replace("789802", long_id) for line in rows]
    elif variant == "empty_oco":
        rows[provider] = rows[provider].replace("OCO 789800_1", "OCO ")
    elif variant.startswith("snapshot_"):
        state = variant.removeprefix("snapshot_")
        rows.insert(provider, rows[provider][:24] + f"retaining account evidence Profit target 789802 {state} filled 0")
    else:
        rows[provider] = rows[provider].replace("Sell Submitted", "Sell " + variant)


def exit_wait(history, variant):
    rows = history.log
    brackets.replay(rows, "staggered")
    wait = position(rows, "waiting: unresolved account evidence Stop loss ")
    message = rows[wait].replace("waiting:", "exit (end of the slot) waiting for")
    if variant == "orphan":
        message = message.replace(brackets.STOP_TEMP, "ed" * 16)
    elif variant == "name":
        message = message.replace("Stop loss", "Profit target")
    elif variant == "state":
        message = message.replace("Initialized", "Submitted")
    elif variant == "fill":
        message = message.replace("filled 0", "filled 1")
    elif variant == "late":
        wait = position(rows, "order 789801 ")
        message = rows[wait][:24] + message[24:]
    rows.insert(wait + 1, message)


def dispatch(history, action, timing):
    rows = history.log
    if action == "cancel":
        start = position(rows, "cancellation requested for remaining ")
        actions = [rows.pop(start)]
    else:
        start = position(rows, "exit wanted: ")
        actions = rows[start:start+3]
        del rows[start:start+3]
    # Distinct UTC posting ticks and CT log milliseconds. Debit four is exactly 5 ms after one.
    first = position(rows, "USD CashValue #1 ")
    for delta, offset in enumerate((0, 1, 4, 5)):
        row = rows[first + delta]
        fraction = 236 + offset
        rows[first + delta] = row[:20] + str(fraction) + row[23:-8] + f"{fraction}0000Z"
    # FlushCashLog can write the last two postings after the action, even when
    # the UTC stamps prove that the full debit had already arrived.
    if timing in ("delayed_log", "queued_incomplete"):
        for remaining in range(first if timing == "queued_incomplete" else first+2, first+4):
            rows[remaining] = rows[remaining][:20] + "243" + rows[remaining][23:]
    prefix = rows[first][:20]
    for item in reversed(actions):
        returned = item[24:].startswith("FPX")
        completed = timing in ("complete", "delayed_log") or (timing == "check" and returned)
        millis = 242 if completed else 239 if returned else 238
        insert_at = first + (4 if completed and timing != "delayed_log" else 2)
        rows.insert(first if timing == "queued_incomplete" else insert_at, prefix + str(millis) + item[23:])


def settlement(history, variant):
    rows = history.log
    # Keep the post-execution net. Renumber the observation and the final posting together.
    start = position(rows, "USD CashValue #5 ")
    if variant == "short_entry":
        start_entry = position(rows, "USD CashValue #4 ")
        fields = rows[start_entry].split()
        fields[5] = f"{float(fields[5]) + .01:.2f}"
        rows[start_entry] = " ".join(fields)
    keep = int(variant == "short_exit")
    del rows[start+keep:start+4]
    history.seq = 5 + keep
    last = start + keep
    rows[last] = rows[last].replace("#9 ", f"#{history.seq} ")
    if variant == "wrong_net":
        rows[last] = rows[last].replace(f"{history.cash:.2f}", f"{history.cash + .01:.2f}")
    observed = position(rows, "cash observed ")
    rows[observed] = rows[observed].replace("sequence 9,", f"sequence {history.seq},")


class EvidenceCases:
    def verdict(self, runner, problem=None):
        report = runner.check(day=runner.f.day, reason=problem)
        self.assertEqual(report["differences"], 0)
        self.assertEqual(report["reconciled"], problem is None)
        for token in (brackets.STOP_TEMP, brackets.TARGET_TEMP):
            self.assertNotIn(token, str(report))

    def test_migration_evidence(self):
        for variant, problem in (
                ("Submitted", None), ("Accepted", None), ("Working", None),
                ("submitted_only", "temporary bracket state"), ("submitted_first", "temporary bracket state"),
                ("long_id", "missing bracket provider"),
                ("empty_oco", "bracket OCO"), ("Initialized", "bracket provider state"),
                ("Unknown", "bracket provider state"), ("CancelPending", "bracket provider state"),
                ("CancelSubmitted", "bracket provider state"), ("snapshot_Working", None),
                ("snapshot_CancelPending", "bracket provider state")):
            with self.subTest(variant=variant):
                runner = self.start_history(False)
                runner.f.burst("stop")
                bracket_change(runner.f, variant)
                self.verdict(runner, problem)

    def test_exit_wait(self):
        for variant, problem in (("matching", None), ("orphan", "unpaired order"),
                                 ("name", "temporary bracket ID reused"), ("state", "temporary bracket state"),
                                 ("fill", "temporary bracket fill"), ("late", "temporary bracket after final")):
            with self.subTest(variant=variant):
                runner = self.start_history(False)
                runner.f.burst("stop")
                exit_wait(runner.f, variant)
                self.verdict(runner, problem)

    def test_split_entry_fpx(self):
        for timing in ("complete", "check", "delayed_log", "incomplete", "queued_incomplete"):
            with self.subTest(timing=timing):
                runner = self.start_history(False)
                runner.f.burst("slot_end")
                dispatch(runner.f, "fpx", timing)
                self.verdict(runner, "unexplained cash movement" if timing.endswith("incomplete") else None)

    def test_split_entry_cancel(self):
        for timing in ("complete", "delayed_log", "incomplete", "queued_incomplete"):
            with self.subTest(timing=timing):
                runner = self.start_history(True)
                runner.f.burst("partial")
                dispatch(runner.f, "cancel", timing)
                self.verdict(runner, "unexplained cash movement" if timing.endswith("incomplete") else None)

    def test_combined_settlement(self):
        for route in ("stop", "target", "timed", "slot_end"):
            with self.subTest(route=route):
                runner = self.start_history(False)
                runner.f.burst(route)
                settlement(runner.f, "combined")
                self.verdict(runner)
        for variant in ("short_entry", "short_exit", "wrong_net"):
            with self.subTest(variant=variant):
                runner = self.start_history(False)
                runner.f.burst("stop")
                settlement(runner.f, variant)
                self.verdict(runner, "unexplained cash movement")
