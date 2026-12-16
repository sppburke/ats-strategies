"""Independent v43 log, marked record and heartbeat fixtures, in December CST."""

import hashlib
import json
import re

RUN = "2" * 32
SIGNAL = "FPL1_" + "a" * 32
DAY = "2026-12-17"
EVENING = "2026-12-16"
DEADLINE = EVENING + "T18:40:01"

# session match 16 Dec — transport.mark and evidence.fault_times bind each
# observation to a run. The UTC day rolls over at 18:00 in this CST fixture.
ROW_OFF = "INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off"
LEGS = {"stop": "900002", "target": "900003"}


def marker(c, name, kind, at):
    (c.out / (name + ".txt")).write_text(
        f"utc={DAY}T00:{at}Z\nkind={kind}\nrun={RUN}\nevening={EVENING}\n"
    )


def d1_evidence(c):
    # session match 16 Dec — independent controller/watch observations, kept
    # constant even when the log, account history or execution times change.
    for name, kind, at in [
        ("fault_started", "D1_disconnect", "32:00"),
        ("cut_start", "D1_disconnected", "32:01"),
        ("cut_verified", "D1_duration", "33:02"),
        ("cut_end", "D1_connected", "33:05"),
        ("fault_ended", "D1_reconnect", "33:05"),
    ]:
        marker(c, name, kind, at)
    state = dict(
        kind="D1", evening=EVENING, run=RUN, legs=LEGS,
        entry=dict(id="900001_1", name=SIGNAL, time="12/16/2026 06:30:01 PM"),
        exit=None, fault_started="18:32:00", fault_ended="18:33:05",
        down=EVENING + "T18:32:01", fault_valid=True,
        outage_pair=[EVENING + "T18:32:10", EVENING + "T18:32:17"],
    )
    (c.out / "state.json").write_text(json.dumps(state))
    return state


def line(clock, body):
    return f"{EVENING} 18:{clock} {body}"


def startup():
    return [
        line("10:00.100", "Simulation drills enabled on DEMO at 18:30 Chicago, DrillOnly=True"),
        line(
            "10:00.200",
            "session close enabled=True, seconds=30, tick=0.25, point value=2, fees per micro=1.88",
        ),
        line(
            "10:00.300",
            "trading hours CME US Index Futures ETH / CME US Index Futures ETH, cash sessions 150, ranges 50, MaxMicros 1, quantity Strategy, brackets PerEntryExecution",
        ),
        line(
            "10:00.400", "FastEval50K v43, module 17a49aca-e19b-4095-94d2-3b0aecb0c445, Calculate=OnBarClose"
        ),
        line(
            "10:00.500",
            f"startup DEMO MNQ 03-27, run={RUN}, stateOk=True, orders and prices connected=True, flat=True, recovery required=False ",
        ),
        line(
            "10:00.600",
            "live on MNQ 03-27, start 50565.08, yardstick 120.50, active contract True, mode evaluation, status trading",
        ),
        line("10:00.700", rf"watchdog started, heartbeat C:\test\DEMO.txt.heartbeat, run={RUN}"),
    ]


def trade():
    return [
        line("30:00.100", f"recovery marker installed for {SIGNAL}, entry cutoff CT {DAY}T15:30:00"),
        line(
            "30:00.200",
            f"submitting drill entry {SIGNAL} side 1 qty 1 stop 40 target 80 ticks, CT deadline {EVENING}T18:40:00, live",
        ),
        line("30:01.000", "drill deadline CT " + DEADLINE),
    ]


def stopped(clock="32:05.000"):
    return line(
        clock, f"watchdog stopped, recovery required=True {SIGNAL}, stateOk=True, validated=True, run={RUN}"
    )


def connection(clock, up):
    s, p = ("Connected", "Disconnected") if up else ("Disconnected", "Connected")
    return line(
        clock,
        f"connection update Status={s}, PriceStatus={s}, PreviousStatus={p}, PreviousPriceStatus={p}, live Status={s}, live PriceStatus={s}, deferred=False",
    )


def outage():
    return [
        line(
            "32:00.100",
            "HOLD: connection lost, orders Disconnected, prices Disconnected, reconcile orders, fills, positions and cash manually before restart (no new entries until restart)",
        ),
        connection("32:00.105", False),
        line(
            "32:16.100",
            "additional safety fault: protection unverified for 15 seconds with open exposure, check closing orders and connection",
        ),
        connection("33:05.100", True),
        line(
            "33:08.100",
            "reconnect 2, new order callback=False, position callback=False, changed cash=False, matching views=True, manual reconciliation required",
        ),
    ]


def open_past_deadline():
    return [
        line("40:01.300", "exit wanted: scheduled CT deadline " + DEADLINE),
        line(
            "40:01.301", f"exit (scheduled CT deadline {DEADLINE}) waiting for ownership or platform recovery"
        ),
    ]


def record(marked):
    return dict(
        format=9,
        mode="evaluation",
        FundedVersion=10,
        start=50565.08,
        floor=-1874.5,
        status="RECOVERY" if marked else "",
        lastEod=DAY,
        confirmedProfit=125.5,
        confirmedDate=DAY,
        modelProfit=120,
        modelDate=DAY,
        dayPnl=40,
        dayPnlDate=DAY,
        recoveryRequired=int(marked),
        pendingSignal=SIGNAL if marked else "",
        pendingDate=DAY if marked else "",
    )


def state_read(logs, minute="46", frozen=None, held=False, validated=True, completed=True, second=10):
    # session match 16 Dec — allow multiple advancing reads in one minute,
    # including a complete pair strictly inside the confirmed cut.
    data = {
        "nowUtc": f"{DAY}T00:{minute}:{second:02}Z",
        "nowUtc2": f"{DAY}T00:{minute}:{second + 7:02}Z",
        "records": 1,
        "recmeta.accountLines": 1,
        "recmeta.accountMatchesStem": True,
        "recmeta.lines": 17,
        "log.terminated": True,
        "log.sent": len(logs),
        "log.count": len(logs),
        "log.since": "",
        "log.sha256": hashlib.sha256(("\n".join(logs) + "\n").encode()).hexdigest(),
        "id.startup": "1/1",
        "id.drill": "1/1",
        "id.manualOn": "0/0",
    }
    for stem in ("txt.heartbeat", "manual", "manual.gate", "lock", "log"):
        data["files." + stem] = int(stem != "manual")
        data["stem." + stem] = stem != "manual"
    data.update({"rec." + k: v for k, v in record(True).items()})
    for sample, dispatch in [(1, second - 7), (2, second + 1)]:
        stamp = f"{DAY}T00:" + (frozen or f"{minute}:{dispatch:02}")
        hb = dict(
            dispatchUtc=stamp + ".0000000Z",
            lastCompletedAuditUtc=stamp + ".1000000Z",
            run=RUN,
            held=held,
            completed=completed,
            manualHold=False,
            validated=validated,
            stateOk=True,
            recoveryRequired=True,
        )
        data.update({f"hb{sample}." + k: v for k, v in hb.items()})
    return "".join(f"{k}={v}\n" for k, v in data.items()) + "".join("log: " + row + "\n" for row in logs)


def verdict(c, stage, logs, **flags):
    p = c.out / "sr.txt"
    p.write_text(state_read(logs, **flags))
    extra = ["--expect-recovery", "True", "--route", "d2"] if stage == "stopped" else []
    # session match 16 Dec — the new CLI consumes a directory. The earlier
    # CLI has no --evidence option. Both receive the same full read and logs.
    if stage == "d1_check":
        c.configure(evening=EVENING)
        d1_evidence(c)
    if stage == "d2_check":
        # Mutate both reads together so equality alone cannot catch a bad stop.
        (c.out / "sr_d2_down_183210.txt").write_text(state_read(logs, minute="32", **flags))
        (c.out / "d2_row.txt").write_text(ROW_OFF + "\n[exit 0]\n")
    if stage in ("d1_check", "d2_check") and '"--evidence"' in (c.kit / "drill_state_eval.py").read_text():
        extra += ["--evidence", c.out]
    r = c.python(
        "drill_state_eval.py",
        stage,
        p,
        "--day",
        DAY,
        "--run",
        RUN,
        "--start",
        "50565.08",
        "--floor",
        "-1874.5",
        "--confirmed-profit",
        "125.5",
        "--model-profit",
        "120",
        "--day-pnl",
        "40",
        "--verified-rt",
        "1.88",
        "--drill-side",
        "1",
        *extra,
    )
    c.require(
        r.returncode in (0, 1, 3) and re.search("^VERDICT " + stage + r": ", r.stdout, re.M),
        "missing state verdict or changed CLI",
    )
    return r


def cases(add):
    for flaw in (
        "second_loss",
        "missing_timers",
        "missing_protection",
        "missing_deadline",
        "invented_audit",
        "audit_before_reconnect",
        "authored_cancel",
    ):

        @add("F10_d1_" + flaw)
        def d1(c, flaw=flaw):
            base = startup() + trade()
            loss = outage()
            past = open_past_deadline()
            good = verdict(c, "d1_check", base + loss + past, held=True)
            c.require(
                good.returncode == 0 and "VERDICT d1_check: PASS" in good.stdout,
                "complete D1 control rejected, check state inputs",
            )
            if flaw == "second_loss":
                past.append(connection("45:09.000", False))
            if flaw in ("missing_timers", "missing_protection"):
                del loss[2]
            if flaw in ("missing_timers", "missing_deadline"):
                past = []
            if flaw == "invented_audit":
                loss[-1] = line("33:08.100", "reconnect 2, arbitrary phrase, manual reconciliation required")
            if flaw == "audit_before_reconnect":
                loss.insert(-1, loss.pop().replace("33:08.100", "33:04.100"))
            if flaw == "authored_cancel":
                past.append(line("45:10.000", "cancellation requested for Stop loss"))
            r = verdict(c, "d1_check", base + loss + past, held=True)
            c.check(
                r.returncode != 0 and "VERDICT d1_check: PASS" not in r.stdout,
                "D1 accepted " + flaw.replace("_", " "),
            )

    for flaw in ("late_heartbeat", "hold_unvalidated", "incomplete_audit", "unexpected_hold"):

        @add("F10_d2_" + flaw)
        def d2(c, flaw=flaw):
            logs = startup() + trade() + [stopped()]
            flags = dict(frozen="32:04")
            good = verdict(c, "d2_check", logs, **flags)
            c.require(
                good.returncode == 0 and "VERDICT d2_check: PASS" in good.stdout,
                "ordinary D2 control rejected, check offline snapshot and row interfaces",
            )
            if flaw == "late_heartbeat":
                flags.update(frozen="45:59")
            if flaw == "incomplete_audit":
                flags.update(completed=False)
            if flaw in ("hold_unvalidated", "unexpected_hold"):
                logs.insert(-1, line("31:59.000", "HOLD: unexpected fault (no new entries until restart)"))
                flags.update(held=True, validated=flaw != "hold_unvalidated")
            r = verdict(c, "d2_check", logs, **flags)
            c.check(
                r.returncode != 0 and "VERDICT d2_check: PASS" not in r.stdout,
                "D2 accepted " + flaw.replace("_", " "),
            )
            # session match 16 Dec — also test an audit after shutdown that
            # still predates the offline acquisition. Keep the original late case.
            if flaw == "late_heartbeat":
                r = verdict(c, "d2_check", logs, frozen="32:09")
                c.check(r.returncode != 0 and "VERDICT d2_check: PASS" not in r.stdout,
                        "D2 accepted a post-stop audit from before the offline read")

    @add("F12_failed_stop_release")
    def release(c):
        r = verdict(c, "stopped", startup() + trade(), frozen="32:04")
        c.require(r.returncode != 0, "missing stop accepted")
        c.check("A10 release argument" not in r.stdout, "release argument printed despite missing stop")
