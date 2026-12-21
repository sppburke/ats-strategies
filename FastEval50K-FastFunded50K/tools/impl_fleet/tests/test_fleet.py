"""Offline NT8-shaped samples. All writable test directories are inside Fleet."""

from datetime import datetime, timedelta, timezone
import asyncio
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "windows"))
sys.path.insert(0, str(ROOT / "linux"))
import fleet_grammar as grammar  # noqa: E402
import fleet_replay as replay  # noqa: E402
import fleet_eval as fleet  # noqa: E402

CT = ZoneInfo("America/Chicago")
UTC = timezone.utc
NOW = datetime(2026, 12, 21, 15, 6, tzinfo=CT).astimezone(UTC)
DAY = "2026-12-21"
RID = "a" * 32
MVID = "12345678-abcd-1234-1234-1234567890ab"
DISK = "00000000-abcd-1234-1234-1234567890ab"
ACCOUNT = "SYNTH-ACCT01"
BASE = r"C:\Synthetic\Documents\NinjaTrader 8"
FLAT = "signed strategy 0, PositionAccount 0, account row 0, ledger 0, other exposure False: agree"


def iso(t):
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S.%f0Z")


def text_fields(d):
    return "".join(f"{k}={v}\n" for k, v in d.items())


def profile(alias="lucid_e1", route="cash"):
    firm = alias.split("_")[0]
    mffu = firm == "mffu"
    funded = "_f" in alias
    bot = ("FastFunded50K" if funded else "FastEval50K") + ("_MFFU" if mffu else "")
    rithmic = firm == "boxcar"
    turn = {"lucid": 1.00, "boxcar": 1.00, "fundednext": 1.88, "mffu": 1.90}[firm]
    c = dict(
        alias=alias,
        firm=firm,
        host="chi1",
        feed="rithmic" if rithmic else "tradovate",
        bot=bot,
        stage="verified",
        revision=1,
        contract="MNQ 03-27",
        binding="b" * 32,
        turn=turn,
        maxMicros=30 if mffu else 40,
        build="v1" if mffu else ("v8" if funded else "v47"),
        loadedMvid=MVID,
        diskMvid=DISK,
        cash=-1 if route == "execution" else turn / 2,
        dllSha256="c" * 64,
        sourceSha256=fleet.SOURCES[bot][1],
        abandon=300,
        reopen="",
        age=30,
        history=dict(
            tradeDate=DAY,
            peakEodEquity=50000,
            previousProfit=0,
            cycleNet=0 if funded else None,
            bestDay=0 if funded else None,
        ),
    )
    c["profileSha256"] = fleet.profile_hash(c)
    return c


def request(c=None, now=NOW, trade=False, burst_ms=5, delay_ms=1000, single=False, gross_gap_ms=500):
    c = c or profile()
    funded = "Funded" in c["bot"]
    bot, turn = c["bot"], c["turn"]
    base = BASE + "\\" + bot + "\\" + grammar.stem(ACCOUNT)
    a = dict(account=ACCOUNT, stem=grammar.stem(ACCOUNT), stage=c["stage"], bot=bot, binding=c["binding"])
    p = dict(
        maxMicros=c["maxMicros"],
        verifiedRoundTurn=turn,
        cashOnlyEntryPerMicro=c["cash"],
        abandonRoom=300,
        stage2ReopenCT=c["reopen"],
    )
    samples = []
    for stamp in (now - timedelta(seconds=7), now):
        samples.append(
            dict(
                sampleUtc=iso(stamp),
                text=text_fields(
                    dict(
                        dispatchUtc=iso(stamp - timedelta(seconds=2)),
                        lastCompletedAuditUtc=iso(stamp - timedelta(seconds=1)),
                        completed=True,
                        held=False,
                        manualHold=False,
                        stateOk=True,
                        validated=True,
                        recoveryRequired=False,
                        run=RID,
                    )
                ),
            )
        )
    log = []

    def note(t, msg):
        log.append(t.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3] + " " + msg + "\n")

    start = datetime(2026, 12, 21, 8, tzinfo=CT)
    mode = ("funded 21" if bot == "FastFunded50K_MFFU" else "funded 11") if funded else "evaluation"
    settings = ""
    if bot == "FastEval50K_MFFU":
        settings = ", EvalRiskFrac 0.25, DailyTargetCap 875, DailyEntryStop 650, MaxEntriesPerSlot 1"
    startup_msgs = [
        f"session close enabled=True, seconds=30, tick=0.25, point value=2, fees per micro={turn}",
        f"trading hours CME US Index Futures ETH / CME US Index Futures ETH{settings}, cash sessions 120, "
        f"ranges 25, MaxMicros {c['maxMicros']}, quantity Strategy, brackets PerEntryExecution",
        f"{bot} {c['build']}, module {MVID}, Calculate=OnBarClose",
    ]
    if bot == "FastFunded50K_MFFU":
        startup_msgs.append("MFFU Tier-1 news: 56 distinct CT releases, pad 5 minutes, valid through 2027-12-31")
    startup_msgs.extend(
        (
            f"startup {ACCOUNT} {c['contract']}, run={RID}, stateOk=True, orders and prices connected=True, flat=True, recovery required=False ",
            FLAT,
            f"session {DAY}, confirmed cash 50000.00, model 0.00, floor -2000.00, room 2000.00, daily 0.00, status trading",
            f"live on {c['contract']}, start 50000.00, yardstick 225.50, active contract True, mode {mode}, status trading",
            f"watchdog started, heartbeat {base}.txt.heartbeat, run={RID}",
        )
    )
    for msg in startup_msgs:
        note(start, msg)

    if trade:
        sig = "FPL1_" + "1" * 32
        t = start + timedelta(hours=1)
        fee = turn / 2 if c["cash"] == -1 else 0
        entry = fee or c["cash"]
        parts = [entry] if single or turn != 1.88 else [0.20, 0.14, 0.30, 0.30]
        note(t, f"recovery marker installed for {sig}, entry cutoff CT {DAY}T10:30:00")
        note(
            t,
            f"submitting open entry {sig} side 1 qty 1 stop 20 target 40 ticks, CT deadline {DAY}T11:15:00, cash 50000.00, model 0.00, room 2000.00",
        )
        note(t, f"entry return {sig} SYNTHORDER")
        note(
            t,
            f"order SYNTHORDER {sig} () Buy Filled qty 1 filled 1 stop 0 limit 0 error NoError provider OCO  at {iso(t)}",
        )
        note(
            t, f"execution EXE01 order SYNTHORDER {sig} Buy qty 1 price 25000 signal  at {iso(t)} commission {fee}"
        )
        note(t, "signed strategy 1, PositionAccount 1, account row 1, ledger 1, other exposure False: agree")
        sl = f"order STOP01 Stop loss ({sig}) Sell "
        tp = f"order TARGET01 Profit target ({sig}) Sell "
        note(t, sl + f"Working qty 1 filled 0 stop 24995 limit 0 error NoError  OCO EXE01 at {iso(t)}")
        note(t, tp + f"Working qty 1 filled 0 stop 0 limit 25010 error NoError  OCO EXE01 at {iso(t)}")
        seq, cash = 0, 50000

        def post(ms, amount):
            nonlocal seq, cash
            ts = t + timedelta(milliseconds=ms)
            seq += 1
            cash += amount
            note(ts, f"USD CashValue #{seq} {cash:.2f} UTC {iso(ts)}")

        for i, part in enumerate(parts):
            post(delay_ms - (burst_ms if i < len(parts) - 1 else 0), -part)
        t += timedelta(minutes=5)
        note(t, sl + f"Cancelled qty 1 filled 0 stop 24995 limit 0 error NoError  OCO EXE01 at {iso(t)}")
        note(t, tp + f"Filled qty 1 filled 1 stop 0 limit 25010 error NoError  OCO EXE01 at {iso(t)}")
        note(
            t,
            f"execution EXE02 order TARGET01 Profit target Sell qty 1 price 25010 signal {sig} at {iso(t)} commission {fee}",
        )
        note(t, f"applied EXE02 on {DAY}, entry qty 1, closed 1, remaining 0")
        note(t, FLAT)
        note(
            t,
            f"cash expected {50020 - turn:.2f} from 50000.00, gross 20.00, modeled net 18.00, execution fees {fee * 2}, execution sequence {seq}",
        )
        note(t, f"closed long 1 micros, 25000 -> 25010 (Profit target), model 18.00, daily 18.00 on {DAY}")
        for part in ([turn - entry] if len(parts) == 1 else parts):
            post(500, -part)
        post(500 + gross_gap_ms, 20)
        t += timedelta(seconds=1)
        note(t, f"cash observed {cash:.2f}, update {cash:.2f} sequence {seq}, pre-trade sequence 0")
        note(
            t,
            f"cash confirmed {cash:.2f}, real profit {20 - turn:.2f}, model 18.00, sizing {min(18, 20 - turn):.2f}",
        )
        note(t, f"retired {sig}, flat and cleaned up, recovery marker cleared, status trading")

    record = dict(
        format=9,
        account=ACCOUNT,
        mode=mode.split()[0],
        FundedVersion=(21 if bot == "FastFunded50K_MFFU" else 11) if funded else 10,
        start=50000,
        floor=-2000,
        status="",
        lastEod=DAY,
        confirmedProfit=20 - turn if trade else 0,
        confirmedDate=DAY,
        modelProfit=18 if trade else 0,
        modelDate=DAY,
        dayPnl=18 if trade else 0,
        dayPnlDate=DAY,
        recoveryRequired=0,
        pendingSignal="",
        pendingDate="",
    )
    return dict(
        c,
        account=a,
        profile=p,
        base=base,
        processCount=1,
        manual=False,
        timezone="America/Chicago",
        samples=samples,
        since=0,
        record=text_fields(record),
        log="".join(log),
        key="e" * 64,
    )


def verification(c):
    return dict(
        protocol="fleet.v2",
        op="verify",
        host=c["host"],
        firm=c["firm"],
        feed=c["feed"],
        revision=c["revision"],
        roster=[{k: c[k] for k in ("alias", "binding", "bot", "profileSha256")}],
        sources=[dict(bot=c["bot"], build=c["build"], sha256=c["sourceSha256"])],
        dllSha256=c["dllSha256"],
        diskMvid=DISK,
        inventoryOk=True,
    )


class ReplayTests(unittest.TestCase):
    def test_mffu_eval_operational_limits(self):
        d = request(profile("mffu_e1"))
        fields = ", EvalRiskFrac 0.25, DailyTargetCap 875, DailyEntryStop 650, MaxEntriesPerSlot 1"
        for risk, cap, stop, slots, valid in (
            (1, 150, 0, 1, True),
            (0.5, 890, 890, 2, True),
            (0, 875, 650, 1, False),
            (1.01, 875, 650, 1, False),
            (1, 149.99, 0, 1, False),
            (1, 890.01, 0, 1, False),
            (1, 875, -0.01, 1, False),
            (1, 875, 875.01, 1, False),
            (1, 875, 500, 0, False),
            (1, 875, 500, 1.5, False),
        ):
            settings = f", EvalRiskFrac {risk}, DailyTargetCap {cap}, DailyEntryStop {stop}, MaxEntriesPerSlot {slots}"
            with self.subTest(settings=settings):
                candidate = dict(d, log=d["log"].replace(fields, settings))
                if valid:
                    self.assertEqual(replay.replay(candidate)["issues"], [])
                else:
                    self.assert_rejected(candidate)
        for bad in ("", fields * 2, fields.replace("EvalRiskFrac", "Risk"), fields.replace("0.25", "NaN")):
            self.assert_rejected(dict(d, log=d["log"].replace(fields, bad)))

    def assert_rejected(self, candidate):
        try:
            result = replay.replay(candidate)
        except ValueError:
            return
        self.assertTrue(result["issues"])

    def test_mffu_news_covers_trading_day(self):
        # At Sunday reopen the calendar must already cover Monday.
        now = datetime(2026, 12, 20, 17, 1, tzinfo=CT)
        d = request(profile("mffu_f1"), now=now)
        valid = (
            d["log"]
            .replace(DAY + " 08:00", "2026-12-20 17:00")
            .replace("56 distinct", "12 distinct")
            .replace("2027-12-31", DAY)
        )
        self.assertEqual(replay.replay(dict(d, log=valid))["issues"], [])
        for bad in ("2020-01-01", "2026-12-20", "2027-02-29"):
            self.assert_rejected(dict(d, log=valid.replace("valid through " + DAY, "valid through " + bad)))
        for old, replacement in (("12 distinct", "11 distinct"), ("pad 5", "pad 2"), ("pad 5", "pad 31")):
            self.assert_rejected(dict(d, log=valid.replace(old, replacement)))

    def test_all_bots_and_expiries(self):
        for firm in fleet.FEEDS:
            for phase in "ef":
                c = profile(f"{firm}_{phase}1")
                for contract in ("03-27", "MAR27", "06-27", "JUN27"):
                    with self.subTest(alias=c["alias"], contract=contract):
                        c["contract"] = "MNQ " + contract
                        req = request(c)
                        wire = replay.replay(req)
                        self.assertFalse(fleet.validate_state(wire, c, "close", NOW))
        bad = request()
        bad["log"] = bad["log"].replace("03-27", "06-27")
        with self.assertRaises(ValueError):
            replay.replay(bad)

    def test_retained_quarterly_rollover(self):
        old_run = "c" * 32
        prior = request()["log"].replace(RID, old_run).replace(DAY, "2026-12-18")
        prior += (
            "2026-12-18 15:10:00.000 watchdog stopped, recovery required=False , "
            f"stateOk=True, validated=True, run={old_run}\n"
        )
        c = profile()
        c["contract"] = "MNQ 06-27"
        c["profileSha256"] = fleet.profile_hash(c)
        d = request(c)
        active = d["log"]
        d["log"] = prior + active
        self.assertEqual(d["since"], 0)
        self.assertEqual(fleet.validate_state(replay.replay(d), c, "close", NOW), set())
        for invalid in (
            prior + active.replace("MNQ 06-27", "MNQ 03-27"),
            prior.replace("MNQ 03-27", "NQ 03-27") + active,
            prior.replace("MNQ 03-27", "MNQ 04-27") + active,
            prior.replace(ACCOUNT, "SYNTH-ACCT02") + active,
            prior.replace("validated=True", "validated=False") + active,
            prior.removesuffix(prior.splitlines(True)[-1]) + active,
        ):
            with self.assertRaises(ValueError):
                replay.replay(dict(d, log=invalid))

    def test_delayed_cash_startup(self):
        def delayed(c, **kwargs):
            d = request(c, **kwargs)
            rows = d["log"].splitlines(True)
            i = next(i for i, row in enumerate(rows) if row[24:].startswith("session " + DAY))
            first = rows[i].replace("08:00:00", "08:00:05")
            rows[i] = rows[i][:24] + "waiting for account cash\n"
            rows[i + 1] = rows[i + 1].replace("status trading", "status waiting for confirmed cash")
            rows.insert(i + 3, first)
            d["log"] = "".join(rows)
            return d, first

        for alias in ("lucid_e1", "lucid_f1", "mffu_e1", "mffu_f1"):
            with self.subTest(alias=alias):
                d, first = delayed(profile(alias), trade=True)
                for status in ("waiting for confirmed cash", "waiting for cash"):
                    log = d["log"].replace("waiting for confirmed cash", status)
                    wire = replay.replay(dict(d, log=log))
                    self.assertEqual(wire["issues"], [])
                    self.assertEqual(wire["measuredFeePerSideUSD"], d["turn"] / 2)

        d, first = delayed(profile())
        self.assertEqual(replay.replay(d)["issues"], [])
        trade = request(trade=True)["log"].splitlines()
        for prefix in ("recovery marker", "submitting ", "execution "):
            event = next(line[24:] for line in trade if line[24:].startswith(prefix))
            log = d["log"].replace(first, f"{DAY} 08:00:03.000 {event}\n" + first)
            self.assertTrue(replay.replay(dict(d, log=log))["issues"], prefix)
        for invalid in (
            d["log"].replace(f"{DAY} 08:00:00.000 waiting for account cash\n", ""),
            d["log"].replace("room 2000.00", "room 1999.00"),
            d["log"].replace("floor -2000.00", "floor -1900.00"),
            d["log"].replace("status trading", "status FAILED"),
            d["log"].replace("08:00:05", "08:01:01"),
            d["log"].replace(first, ""),
        ):
            self.assertTrue(replay.replay(dict(d, log=invalid))["issues"])
        early, first = delayed(profile(), now=datetime(2026, 12, 21, 8, 0, 15, tzinfo=CT))
        early["log"] = early["log"].replace(first, "")
        self.assertEqual(replay.replay(early)["issues"], ["PENDING_CASH"])

    def test_position_account_recovery(self):
        d = request(trade=True)
        agree = next(row[24:] for row in d["log"].splitlines() if "signed strategy 1," in row)
        reduction = agree.replace("PositionAccount 1", "PositionAccount 0").replace(": agree", ": discrepancy")
        before, after = d["log"].split(f"{DAY} 09:05:00.000 ", 1)
        after = f"{DAY} 09:05:00.000 " + after

        def replay_exposure(discrepancy, audits=2, tail=after):
            lines = f"{DAY} 09:01:00.000 {discrepancy}\n"
            for n in range(1, audits + 1):
                lines += f"{DAY} 09:01:{n * 5:02d}.000 {agree}\n"
            return replay.replay(dict(d, log=before + lines + tail))

        recovered = replay_exposure(reduction)
        self.assertEqual(recovered["issues"], [])
        self.assertEqual(recovered["measuredFeePerSideUSD"], 0.50)
        for invalid in (
            replay_exposure(reduction, audits=0),  # only the final flat agreement
            replay_exposure(reduction, audits=0, tail=""),
            replay_exposure(reduction.replace("exposure False", "exposure True")),
            replay_exposure(reduction.replace("PositionAccount 0", "PositionAccount -1")),
            replay_exposure(reduction.replace("PositionAccount 0", "PositionAccount 2")),
            replay_exposure(reduction.replace("account row 1", "account row 0")),
            replay_exposure(reduction.replace("ledger 1", "ledger 0")),
        ):
            self.assertIn("INCOMPLETE", invalid["issues"])
            self.assertIsNone(invalid["measuredFeePerSideUSD"])

    def test_lucid_stage3_single_debits_and_telemetry(self):
        for alias, bot, build in (("lucid_e1", "FastEval50K", "v47"), ("lucid_f1", "FastFunded50K", "v8")):
            with self.subTest(alias=alias):
                c = profile(alias)
                d = request(c, trade=True, single=True, gross_gap_ms=2)
                self.assertEqual(d["account"]["stage"], "verified")
                self.assertEqual(d["profile"]["maxMicros"], 40)
                self.assertEqual(d["profile"]["verifiedRoundTurn"], 1.00)
                self.assertEqual(d["profile"]["cashOnlyEntryPerMicro"], 0.50)

                # NT writes telemetry as diagnostics between ledger events.
                rows = []
                for row in d["log"].splitlines(keepends=True):
                    rows.append(row)
                    if row[24:].startswith("USD CashValue #1 "):
                        rows.append(
                            f'{DAY} 09:01:00.000 waiting: TELEMETRY_V1 {{"v":1,"event":"signal_blocked",'
                            f'"ts":"{DAY}T15:01:00Z","tradingDate":"{DAY}","bot":"{bot}","build":"{build}",'
                            '"slot":"VORB","side":"LONG","reason":"Reserved"}\n'
                        )
                    if row[24:].startswith("cash expected "):
                        rows.append(
                            f'{row[:24]}waiting: TELEMETRY_V1 {{"v":1,"event":"trade_complete",'
                            f'"ts":"{DAY}T15:05:00Z","tradingDate":"{DAY}","bot":"{bot}","build":"{build}",'
                            '"qtyFilled":1,"grossUSD":20,"actualFeeUSD":1,"modeledFeeUSD":2,"netActualUSD":19}\n'
                        )
                d["log"] = "".join(rows)
                wire = replay.replay(d)
                self.assertEqual((wire["bot"], wire["build"]), (bot, build))
                self.assertEqual(wire["issues"], [])
                self.assertEqual(wire["measuredFeePerSideUSD"], 0.50)
                self.assertEqual(fleet.validate_state(wire, c, "close", NOW), set())

    def test_fee_routes_and_bounds(self):
        for c in (profile(), profile("fundednext_e1"), profile("boxcar_e1"), profile("boxcar_f1", "execution")):
            for delay in (1000, 2000, 2001):
                with self.subTest(c=c["alias"], delay=delay):
                    w = replay.replay(request(c, trade=True, delay_ms=delay))
                    if delay > 2000:
                        self.assertTrue(w["issues"])
                        self.assertIsNone(w["measuredFeePerSideUSD"])
                    else:
                        self.assertEqual(w["issues"], [])
                        self.assertEqual(w["measuredFeePerSideUSD"], c["turn"] / 2)
                        self.assertEqual(len(w["intervals"]), 1)
                        self.assertFalse(fleet.validate_state(w, c, "close", NOW))
            d = request(c, trade=True)
            d["log"] = d["log"].replace(f"{50020 - c['turn']:.2f}", "50020.00")
            self.assertTrue(replay.replay(d)["issues"])
        self.assertTrue(replay.replay(request(profile("fundednext_e1"), trade=True, burst_ms=6))["issues"])
        c = profile("boxcar_e1", "execution")
        d = request(c, trade=True)
        d["log"] = d["log"].replace("commission 0.5", "commission 0")
        self.assertTrue(replay.replay(d)["issues"])

    def test_verified_fee_routes_all_firms(self):
        for firm in fleet.FEEDS:
            for route in ("cash", "execution"):
                c = profile(f"{firm}_f1", route)
                with self.subTest(firm=firm, route=route):
                    d = request(c, trade=True, single=True)
                    w = replay.replay(d)
                    self.assertEqual(w["issues"], [])
                    self.assertEqual(w["measuredFeePerSideUSD"], c["turn"] / 2)
                    self.assertEqual(fleet.validate_state(w, c, "close", NOW), set())
                    with self.assertRaisesRegex(fleet.Invalid, "FEE"):
                        fleet.validate_state(dict(w, measuredFeePerSideUSD=0.93), c, "close", NOW)
                    # A single exit update can combine the exit fee and gross settlement.
                    combined = "".join(
                        row for row in d["log"].splitlines(True) if "USD CashValue #2 " not in row
                    )
                    combined = combined.replace("CashValue #3", "CashValue #2").replace(
                        "sequence 3,", "sequence 2,"
                    )
                    self.assertEqual(replay.replay(dict(d, log=combined))["issues"], [])
                    d["profile"]["cashOnlyEntryPerMicro"] = -1 if route == "cash" else c["turn"] / 2
                    self.assert_rejected(d)
        for cash in (-1, 1.45):
            c = dict(profile(), turn=2.90, cash=cash)
            c["profileSha256"] = fleet.profile_hash(c)
            w = replay.replay(request(c, trade=True, single=True))
            self.assertEqual(fleet.validate_state(w, c, "close", NOW), set())
        c = dict(profile(), cash=0.51)
        d = request(c, trade=True, single=True)
        self.assertEqual(replay.replay(d)["issues"], [])
        # The same round turn with the wrong entry debit still fails.
        d["profile"]["cashOnlyEntryPerMicro"] = 0.50
        self.assert_rejected(d)

    def test_net_only_execution_settlement(self):
        for firm in fleet.FEEDS:
            with self.subTest(firm=firm):
                self.check_net_settlement(profile(f"{firm}_e1", "execution"))

    def check_net_settlement(self, c):
        d = request(c, trade=True, single=True)
        rows = [
            line
            for line in d["log"].splitlines(True)
            if "USD CashValue #1 " not in line and "USD CashValue #2 " not in line
        ]
        d["log"] = (
            "".join(rows)
            .replace("execution sequence 1", "execution sequence 0")
            .replace("USD CashValue #3", "USD CashValue #1")
            .replace("sequence 3,", "sequence 1,")
        )
        w = replay.replay(d)
        self.assertEqual(fleet.validate_state(w, c, "close", NOW), set())
        d["log"] = d["log"].replace(f"#1 {50020 - c['turn']:.2f}", "#1 50020.00")
        self.assertTrue(replay.replay(d)["issues"])

    def test_calibration_hold_is_private_evidence_only(self):
        for c in (
            profile(),
            profile("fundednext_e1"),
            profile("boxcar_e1"),
            profile("boxcar_e1", "execution"),
            profile("mffu_e1", "execution"),
        ):
            d = request(c, trade=True, gross_gap_ms=2)
            d["profile"].update(
                verifiedRoundTurn=-1, cashOnlyEntryPerMicro=-1, maxMicros=1, stage2ReopenCT=DAY + "T07:00"
            )
            d["account"]["stage"] = "calibrate"
            for item in d["samples"]:
                item["text"] = (
                    item["text"]
                    .replace("held=False", "held=True")
                    .replace("recoveryRequired=False", "recoveryRequired=True")
                )
            d["record"] = (
                request(c)["record"]
                .replace("status=", "status=RECOVERY")
                .replace("recoveryRequired=0", "recoveryRequired=1")
                .replace("pendingSignal=", "pendingSignal=FPL1_" + "1" * 32)
                .replace("pendingDate=", "pendingDate=" + DAY)
            )
            log = d["log"].splitlines()
            log = [line for line in log if not line[24:].startswith(("cash confirmed", "retired "))]
            log.append(log[-1][:24] + replay.COMMISSION_HOLD)
            d["log"] = (
                ("\n".join(log) + "\n")
                .replace(f"MaxMicros {c['maxMicros']}", "MaxMicros 1")
                .replace(
                    f"fees per micro={c['turn']}", "fees per micro=unknown, first fill requires reconciliation"
                )
                .replace(f"cash expected {50020 - c['turn']:.2f}", "cash expected NaN")
            )
            w = replay.replay(d)
            self.assertEqual(w["issues"], ["HOLD", "RECOVERY", "RESERVATION"])
            self.assertEqual(w["measuredFeePerSideUSD"], c["turn"] / 2)
            d["log"] = d["log"].replace(replay.COMMISSION_HOLD, "HOLD: unexpected")
            self.assertIsNone(replay.replay(d)["measuredFeePerSideUSD"])

    def test_privacy_and_malformed_input(self):
        d = request(trade=True)
        private = r"SYNTHACCT02 C:\Synthetic\SYNTH_ACCT03 exception SYNTHACCT04"
        d["log"] = d["log"].replace("provider", private)
        d["log"] += f"{DAY} 10:00:00.000 exception {private}\n"

        def run():
            return subprocess.run(
                [sys.executable, "-I", "-B", ROOT / "windows/fleet_replay.py"],
                input=json.dumps(d),
                capture_output=True,
                text=True,
            )

        r = run()
        self.assertEqual(r.returncode, 0)
        self.assertFalse(r.stderr)
        self.assertLess(len(r.stdout), 262144)
        self.assertEqual(json.loads(r.stdout)["protocol"], "fleet.v2")
        self.assertIn("INCOMPLETE", json.loads(r.stdout)["issues"])
        for token in (
            "SYNTH",
            "Synthetic",
            "SYNTHORDER",
            "TARGET01",
            "EXE01",
            RID,
            "exception",
            "startup",
            "watchdog",
            "FPL1_",
            "heartbeat, run=",
        ):
            self.assertNotIn(token, r.stdout)
        d["record"] += "account=SYNTHACCT02\n"
        r = run()
        self.assertEqual((r.returncode, r.stdout, r.stderr), (1, "INCOMPLETE\n", ""))

    def test_damaged_evidence(self):
        for old, new in (
            ("OCO EXE01", "OCO "),
            ("Cancelled", "Working"),
            ("order TARGET01", "order ALTERED"),
            ("filled 1 stop 0 limit 25010", "filled 0 stop 0 limit 25010"),
            ("MaxMicros 40", "MaxMicros 41"),
            ("SYNTH_ACCT01", "SYNTH_ACCT02"),
            ("startup SYNTH-ACCT01", "startup SYNTH-ACCT02"),
            (MVID, DISK),
        ):
            d = request(trade=True)
            d["log"] = d["log"].replace(old, new, -1 if old == "OCO EXE01" else 1)
            d["since"] = 8
            with self.subTest(mutation=old):
                try:
                    self.assertTrue(replay.replay(d)["issues"])
                except ValueError:
                    pass
        d = request()
        d["log"] = d["log"].rstrip()
        with self.assertRaises(ValueError):
            replay.replay(d)


class ContractTests(unittest.TestCase):
    def test_frozen(self):
        trees = {
            "impl_livewatch/live_watch": "da64c9a4d7b9b0964b92c737af03141fa76af6a0624bb26847f092069deda10e",
            "impl_vpskit/vps_bundle_v46": "f63df5a7d8ab819d2efebf1706f0c77cb752809d158f4f070576773d58a1c1ce",
            "impl_v46": "9b8bc4f9730d5cab4e48289b579b602674a0e81c1a081b5ac5f0277ff52a867f",
            "impl_ff7": "50988d00fc30fbeaed58bbc57dd4fcf0c11ce7fa1345ec142424bbf0d19f0e1e",
        }
        for name, expected in trees.items():
            base = ROOT.parent / name
            h = hashlib.sha256()
            for f in sorted(base.rglob("*")):
                if f.is_file():
                    h.update(
                        f.relative_to(base).as_posix().encode() + b"\0" + hashlib.sha256(f.read_bytes()).digest()
                    )
            self.assertEqual(h.hexdigest(), expected)
        self.assertEqual(
            hashlib.sha256((ROOT / "FLEET_V2.md").read_bytes()).hexdigest(),
            "d749800e86f403c6a433b2ad08acbde0e38dc5f5d47bf5226f415bfa53606030",
        )
        bundle = ROOT.parent / "impl_vpskit/vps_bundle_v46"
        manifest = (bundle / "SHA256SUMS").read_text().splitlines()
        self.assertEqual(len(manifest), 9)
        for row in manifest:
            digest, path = row.split()
            self.assertEqual(hashlib.sha256((bundle / path).read_bytes()).hexdigest(), digest)
        for folder in ("windows", "linux", "owner", "systemd"):
            for script in (ROOT / folder).iterdir():
                if script.is_file():
                    self.assertNotRegex(
                        script.read_text(), r"impl_(livewatch|vpskit|v46|ff7)|\b(live_eval|log_grammar)\b"
                    )

    def test_matrix(self):
        for firm, feeds in fleet.FEEDS.items():
            for phase in ("e", "f"):
                alias = f"{firm}_{phase}1"
                c = profile(alias)
                for bot in grammar.BOTS:
                    for feed in ("tradovate", "cqg", "rithmic"):
                        for cap in (0, 1, 30, 31, 40, 41):
                            accepted = bot == c["bot"] and feed in feeds and 1 <= cap <= c["maxMicros"]
                            for fn in (fleet.matrix, grammar.matrix):
                                with self.subTest(alias=alias, bot=bot, feed=feed, cap=cap):
                                    if accepted:
                                        fn(alias, firm, feed, bot, cap)
                                    else:
                                        with self.assertRaises(ValueError):
                                            fn(alias, firm, feed, bot, cap)
        with self.assertRaises(ValueError):
            fleet.matrix("lucid_e1", "fundednext", "cqg", "FastEval50K", 40)

    def test_dispatch(self):
        source = (ROOT / "windows/ssh_dispatch_fleet.ps1").read_text()
        regexes = [re.compile(s.replace(r"\z", r"\Z")) for s in re.findall(r"\$cmd -cmatch '([^']+)'", source)]
        self.assertEqual(len(regexes), 2)
        ok = ["verify"] + [
            f"state {firm}_{phase}{n}{tail}"
            for firm in fleet.FEEDS
            for phase in "ef"
            for n in (1, 99)
            for tail in ("", " 0", " 99999999")
        ]
        bad = [
            "VERIFY",
            "verify\n",
            " verify",
            "state  lucid_e1",
            "state lucid_e1 01",
            "state lucid_e1 100000000",
            "state lucid_e1\n",
            "state lucid_e1 0\r\nverify",
            "state Mffu_f1",
            "state lucid_E1",
            "state other_e1",
            "state SYNTH_ACCT01",
            "state mffu_e0",
            "state boxcar_f01",
            "state lucid_e1 1 extra",
            "state lucid_e100",
        ]
        for x in ok + bad:
            self.assertEqual(any(p.fullmatch(x) for p in regexes), x in ok, x)
        for x in (
            "exit 125",
            "exit 126",
            "exit 0",
            "exit 1",
            "ContainsKey($aliasName)",
            "-NoProfile -NonInteractive -File",
        ):
            self.assertIn(x, source)
        self.assertNotIn("Invoke-Expression", source)

    def test_registry_inventory(self):
        self.assertEqual(grammar.stem("ACC-1"), grammar.stem("ACC_1"))
        self.assertEqual(grammar.stem("A-Ω𝔸1"), "A_Ω__1")
        for bad in ("DEMO01", "SimOne", "1234"):
            with self.assertRaises(ValueError):
                grammar.stem(bad)
        for src in [b'{"x":1,"x":2}', b'{"x":{"x":1,"\\u0078":2}}']:
            with self.assertRaises(ValueError):
                fleet.decode(src)
        # Exercise the actual PowerShell implementation when installed, including the .NET tool shim.
        pwsh = shutil.which("pwsh") or str(Path.home() / ".local/pwsh/pwsh")
        if not Path(pwsh).is_file():
            self.skipTest("PowerShell 7 not installed")
        with tempfile.TemporaryDirectory(dir=ROOT / "tests") as tmp:
            env = dict(
                os.environ,
                HOME=tmp,
                TMPDIR=tmp,
                POWERSHELL_TELEMETRY_OPTOUT="1",
                DOTNET_CLI_HOME=tmp,
                DOTNET_EnableDiagnostics="0",
            )
            sdk = Path.home() / ".dotnet-sdk"
            if sdk.is_dir():
                env.update(DOTNET_ROOT=str(sdk), PATH=str(sdk) + os.pathsep + env["PATH"])
            proc = subprocess.run(
                [
                    pwsh,
                    "-NoProfile",
                    "-NonInteractive",
                    "-File",
                    ROOT / "tests/test_windows.ps1",
                    "-InventoryOnly",
                ],
                env=env,
                capture_output=True,
                text=True,
                timeout=90,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("PASS inventory", proc.stdout)

    def test_installed_sources_independent_of_active_roster(self):
        for firm in fleet.FEEDS:
            for phase, other in (("f", "e"), ("e", "f")):
                c = profile(f"{firm}_{phase}1")
                group = {c["alias"]: c}
                v = verification(c)
                active = v["sources"][0]
                extra = verification(profile(f"{firm}_{other}1"))["sources"][0]
                foreign = verification(profile("lucid_e1" if firm == "mffu" else "mffu_e1"))["sources"][0]
                with self.subTest(alias=c["alias"]):
                    fleet.verify(v, group)
                    fleet.verify(dict(v, sources=[extra, active]), group)
                    for sources in (
                        [extra],
                        [active, extra, extra],
                        [active, foreign],
                        [active, dict(extra, bot="Unknown")],
                        [active, dict(extra, build="v99")],
                        [active, dict(extra, sha256="d" * 64)],
                        [dict(active, sha256="d" * 64), extra],
                    ):
                        with self.assertRaisesRegex(fleet.Invalid, "BINARY"):
                            fleet.verify(dict(v, sources=sources), group)
                    with self.assertRaises(ValueError):
                        fleet.verify(dict(v, roster=[], sources=[active, extra]), group)

    def test_verify_and_continuity(self):
        c = profile()
        v = verification(c)
        fleet.verify(v, {c["alias"]: c})
        for field, val in (("diskMvid", MVID), ("roster", v["roster"] * 2), ("sources", []), ("extra", True)):
            with self.assertRaises(ValueError):
                fleet.verify(dict(v, **{field: val}), {c["alias"]: c})
        first = replay.replay(request(now=NOW - timedelta(minutes=5)))
        prev = {k: first[k] for k in "host alias binding bot profileSha256 count fullTag runTag".split()}
        prev.update(auditUtc=first["heartbeat"][-1]["auditUtc"], floor=-2000, start=50000, history=c["history"])
        d = request(trade=True)
        d["since"] = prev["count"]
        w = replay.replay(d)
        self.assertEqual(fleet.validate_state(w, c, "close", NOW, prev), set())
        self.assertEqual(w["prefixTag"], prev["fullTag"])
        edits = dict(d, log=d["log"].replace("ranges 25", "ranges 26"))
        for invalid in (
            replay.replay(edits),
            dict(w, runTag="a" * 64),
            dict(w, count=3),
            dict(w, binding="f" * 32),
            dict(w, loadedMvid=DISK),
            dict(w, unknown=1),
        ):
            with self.assertRaises(ValueError):
                fleet.validate_state(invalid, c, "close", NOW, prev)
        for change in (dict(floor=-1999), dict(auditUtc=iso(NOW)), dict(fullTag="broken"), dict(binding="a" * 32)):
            with self.assertRaises(ValueError):
                fleet.validate_state(w, c, "close", NOW, dict(prev, **change))
        with self.assertRaises(ValueError):
            fleet.validate_state(w, c, "close", NOW + timedelta(seconds=31), prev)
        d["samples"][1]["text"] = d["samples"][0]["text"]
        with self.assertRaises(ValueError):
            replay.replay(d)

    def test_two_per_host_fanout(self):
        configs, verifications = {}, {}
        for firm in ("lucid", "mffu"):
            for i in range(1, 6):
                alias = f"{firm}_{'e' if i < 4 else 'f'}{i}"
                c = profile(alias)
                c.update(host=firm, binding=f"{len(configs) + 1:032x}")
                c["profileSha256"] = fleet.profile_hash(c)
                configs[alias] = c
                if firm not in verifications:
                    verifications[firm] = verification(c)
                else:
                    v = verifications[firm]
                    v["roster"].extend(verification(c)["roster"])
                    if i == 4:
                        v["sources"].extend(verification(c)["sources"])
        active = dict(lucid=0, mffu=0)
        peak = active.copy()
        verified = active.copy()

        async def mock_ssh(c, req, deadline):
            firm = c["firm"]
            if req == "verify":
                verified[firm] += 1
                return verifications[firm]
            active[firm] += 1
            peak[firm] = max(peak[firm], active[firm])
            await asyncio.sleep(0.01)
            active[firm] -= 1
            return replay.replay(request(c))

        with patch.object(fleet, "ssh", mock_ssh), patch.object(fleet, "datetime", wraps=datetime) as clock:
            clock.now.return_value = NOW
            rows, failures = asyncio.run(fleet.poll(configs, {}, "close", None, 0))
        self.assertEqual(len(rows), 10, failures)
        self.assertFalse(any(failures.values()))
        self.assertEqual(peak, dict(lucid=2, mffu=2))
        self.assertEqual(verified, dict(lucid=1, mffu=1))

    def test_freshness_at_fleet_decision(self):
        profiles = {}
        for n in range(1, 11):
            c = profile(f"lucid_e{n}")
            c["binding"] = f"{n:032x}"
            c["profileSha256"] = fleet.profile_hash(c)
            profiles[c["alias"]] = c
        verify = verification(profiles["lucid_e1"])
        verify["roster"] = [verification(c)["roster"][0] for c in profiles.values()]
        waves = [120] * 5

        async def mock_ssh(c, req, deadline):
            if req == "verify":
                return verify
            await asyncio.sleep(0)
            _, alias, offset = req.split()
            wave = (int(alias.split("_e")[1]) - 1) // 2
            fetched = NOW - timedelta(seconds=waves[wave])
            clock.now.return_value = fetched
            d = request(c, now=fetched, trade=bool(int(offset)) and wave == 0)
            d["since"] = int(offset)
            w = replay.replay(d)
            if alias == "lucid_e3" and int(offset):
                # A 29-second-old sample with a 31-second-old audit must also expire.
                hb = w["heartbeat"][1]
                hb["auditUtc"] = hb["dispatchUtc"]
            return w

        with tempfile.TemporaryDirectory(dir=ROOT / "tests") as tmp, patch.object(
            fleet, "ssh", mock_ssh
        ), patch.object(fleet, "datetime", wraps=datetime) as clock:
            root = Path(tmp)
            ok, msg = fleet.check(root, profiles, set(), "midday", None, 0)
            self.assertTrue(ok, msg)
            previous, _ = fleet.prior_states(root, profiles)
            waves = [36, 29, 20, 10, 0]  # first two audits age from 1s at fetch to 37s at decision
            ok, msg = fleet.check(root, profiles, set(), "close", None, 0)
            self.assertFalse(ok)
            self.assertIn("FLEET ATTENTION close 7/10 UNKNOWN", msg)
            summary = json.loads(sorted(root.rglob("summary.json"))[-1].read_text())
            self.assertEqual(summary["checkedUtc"], NOW.isoformat())
            self.assertEqual(summary["hedge"], "UNKNOWN")
            self.assertEqual(summary["totals"]["confirmedProfit"], 0)
            self.assertIsNone(summary["totals"]["drawdown"])
            updated, _ = fleet.prior_states(root, profiles)
            for alias in ("lucid_e1", "lucid_e2", "lucid_e3"):
                self.assertEqual(summary["problems"][alias], ["STALE"])
                self.assertNotIn(alias, summary["accounts"])
                self.assertEqual(updated[alias], previous[alias])
            self.assertEqual(fleet.utc(updated["lucid_e4"]["auditUtc"]), NOW - timedelta(seconds=30))

    def test_close_boundary_and_rollover(self):
        boundary = NOW - timedelta(minutes=1)
        for delta in (-1, 0, 1):
            now = boundary + timedelta(seconds=delta + 1)
            w = replay.replay(request(now=now))
            if delta <= 0:
                with self.assertRaises(ValueError):
                    fleet.validate_state(w, profile(), "close", now)
            else:
                self.assertFalse(fleet.validate_state(w, profile(), "close", now))
        for month in (1, 7):
            t = datetime(2027, month, 11, 17, tzinfo=CT).astimezone(UTC)
            self.assertEqual(fleet.trading_day(t).day, 12)
            self.assertEqual(fleet.trading_day(t - timedelta(seconds=1)).day, 11)

    def test_hedge(self):
        def position(qty, start=0, end=10, pending=()):
            return dict(
                firm="lucid",
                signedQty=0,
                pendingSides=pending,
                intervals=[
                    dict(
                        qty=qty,
                        fromUtc=iso(NOW + timedelta(seconds=start)),
                        toUtc=iso(NOW + timedelta(seconds=end)),
                    )
                ]
                if qty
                else [],
            )

        states = {"a": position(2), "b": position(3)}
        self.assertEqual(fleet.hedge(states, states), ("CLEAR", 5, 0))
        states["b"] = position(-2)
        self.assertEqual(fleet.hedge(states, states)[0], "HEDGE")
        states["b"] = position(-2, 10, 20)
        self.assertEqual(fleet.hedge(states, states)[0], "CLEAR")
        self.assertEqual(fleet.hedge(states, states, True)[0], "UNKNOWN")
        self.assertEqual(fleet.hedge(states, "abc")[0], "UNKNOWN")
        states = {"a": position(0, pending=[1]), "b": position(0, pending=[-1])}
        self.assertEqual(fleet.hedge(states, states)[0], "POSSIBLE_HEDGE")
        states["a"]["firm"] = "tradeify"
        self.assertEqual(fleet.hedge(states, states)[0], "POLICY")

    def test_risk(self):
        c = profile("mffu_f1")
        w = replay.replay(request(c))
        w["record"].update(floor=100, confirmedProfit=3100, modelProfit=3000, dayPnl=100)
        h = dict(c["history"], peakEodEquity=54000, previousProfit=3000, cycleNet=1000, bestDay=800)
        row, nxt, issues = fleet.risk(c, w, h, True, set())
        self.assertFalse(issues)
        self.assertEqual(
            (row["cashRoom"], row["sizingRoom"], row["floorUSD"], row["drawdown"]), (3000, 2900, 50100, 900)
        )
        self.assertEqual(nxt["cycleNet"], 1100)
        self.assertEqual(nxt["peakEodEquity"], 54000)
        self.assertEqual(row["payout"]["buffer"], 2100)
        self.assertTrue(row["payout"]["consistent"])
        self.assertEqual(row["payout"]["consistencyPercent"], 0)
        for firm in fleet.FEEDS:
            base = 3600 if firm == "mffu" else 4100
            self.assertEqual(fleet.payout(firm, base, 1000, 400)["aboveReserve"], 0)
            self.assertFalse(fleet.payout(firm, base + 499.99, 1000, 400)["review"])
            eligible = fleet.payout(firm, base + 500, 1000, 400)
            self.assertEqual(eligible["aboveReserve"], 500)
            self.assertTrue(eligible["review"])
        for firm in ("lucid", "boxcar", "fundednext"):
            self.assertFalse(fleet.payout(firm, 5000, 1000, 401)["consistent"])
            self.assertTrue(fleet.payout(firm, 5000, 1000, 400)["consistent"])
        self.assertFalse(fleet.payout("mffu", 5000, 0, 0)["consistent"])
        w["record"]["confirmedProfit"] = 50
        breached, _, issues = fleet.risk(c, w, h, False, set())
        self.assertIn("BREACH", issues)
        totals = fleet.aggregate({"a": row, "b": breached}, 2)
        self.assertEqual(totals["breached"], ["b"])
        self.assertGreater(totals["cashRoom"], 0)
        self.assertEqual(totals["drawdown"], 4850)
        self.assertIsNone(fleet.aggregate({"a": row}, 2)["drawdown"])
        self.assertIn("HISTORY", fleet.risk(c, w, None, False, set())[2])


class TransportTests(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory(dir=ROOT / "tests")
        self.addCleanup(td.cleanup)
        self.lab = Path(td.name)
        self.config = self.lab / "config"
        self.state = self.lab / "state"
        self.config.mkdir(mode=0o700)
        (self.config / "fleet.d").mkdir(mode=0o700)
        self.c = profile()
        self.env_path = self.config / "fleet.d/lucid_e1.env"
        self.calls, self.wakes = self.lab / "calls", self.lab / "wakes"
        self.put(
            self.config / "fleet.json",
            json.dumps(
                dict(
                    schema=2,
                    shortened=[],
                    accounts={"lucid_e1": {k: self.c[k] for k in ("host", "binding", "history")}},
                )
            ),
        )
        data = (ROOT / "alias.env.example").read_text()
        replacements = dict(
            RANDOM_32_HEX="b" * 32,
            PRIVATE_HOST="fixture.invalid",
            ABSOLUTE_SSH_KEY=self.lab / "key",
            ABSOLUTE_KNOWN_HOSTS=self.lab / "hosts",
            HOST_DLL_SHA256="c" * 64,
            LOADED_MVID=MVID,
            DISK_MVID=DISK,
        )
        for k, v in replacements.items():
            data = data.replace("<" + k + ">", str(v))
        self.put(self.env_path, data)
        for name in ("hosts", "key"):
            self.put(self.lab / name, "synthetic")
        self.put(
            self.lab / "ssh",
            """#!/usr/bin/python3
import os,sys,time
from pathlib import Path
root = Path(__file__).parent
with (root/"calls").open("a") as f:
    print(sys.argv[-1],file=f)
assert "BatchMode=yes" in sys.argv and "StrictHostKeyChecking=yes" in sys.argv
assert "ClearAllForwardings=yes" in sys.argv and "PasswordAuthentication=no" in sys.argv
assert "fleetwatch_ro@fixture.invalid" == sys.argv[-2]
if os.environ.get("HANG"): time.sleep(10)
print((root/("verify" if sys.argv[-1]=="verify" else "wire")).read_text())
""",
            0o700,
        )
        self.put(
            self.lab / "wake",
            """#!/bin/bash
printf '%s\\n' "$1" >>"$(dirname "$0")/wakes"
[[ -z ${FAIL_WAKE-} ]]
""",
            0o700,
        )
        self.env = dict(
            os.environ,
            FLEET_CONFIG_DIR=str(self.config),
            FLEET_STATE_DIR=str(self.state),
            FLEET_SSH_BIN=str(self.lab / "ssh"),
            FLEET_WAKE_BIN=str(self.lab / "wake"),
        )
        self.put(self.lab / "verify", json.dumps(verification(self.c)))
        # A disposable entry point supplies only a weekday clock. No production time override.
        shutil.copy2(ROOT / "linux/fleet_check.sh", self.lab / "fleet_check.sh")
        self.put(
            self.lab / "fleet_eval.py",
            f"""import sys, os
sys.path.insert(0,{str(ROOT / "linux")!r})
import fleet_eval as f
class Clock(f.datetime):
    @classmethod
    def now(cls,tz):
        return cls.fromisoformat(os.environ["LAB_NOW"]).astimezone(tz)
f.datetime = Clock
sys.exit(f.main(sys.argv[1:]))
""",
        )

    @staticmethod
    def put(path, data, mode=0o600):
        path.write_text(data)
        path.chmod(mode)

    def check_slot(self, *args, now=NOW, offset=0, rc=0, sample=None, **extra):
        d = sample or request(self.c, now=now)
        d["since"] = offset
        w = replay.replay(d)
        self.put(self.lab / "wire", json.dumps(w))
        env = dict(self.env, LAB_NOW=now.isoformat(), **extra)
        result = subprocess.run(
            [self.lab / "fleet_check.sh", *args], text=True, capture_output=True, env=env, timeout=8
        )
        self.assertEqual(result.returncode, rc, (result.stdout, result.stderr))
        self.assertEqual(result.stderr, "")
        if rc != 75:
            self.assertEqual(len(result.stdout.splitlines()), 1)
        return result.stdout.strip()

    def test_profile_fee_and_stage_limits(self):
        env = fleet.parse_env(self.env_path)
        for firm in fleet.FEEDS:
            c = profile(f"{firm}_e1")
            enrollment = {k: c[k] for k in ("host", "binding", "history")}
            env.update(
                FIRM=firm,
                FEED=c["feed"],
                BOT=c["bot"],
                LIVE_EXPECTED_BUILD=c["build"],
                LIVE_EXPECTED_SOURCE_SHA256=c["sourceSha256"],
            )
            for stage, size, turn, cash, valid in (
                ("verified", 1, c["turn"], c["cash"], True),
                ("verified", 1, c["turn"], -1, True),
                ("verified", 1, 1, -1, True),
                ("verified", 1, 2.90, 1.44, True),
                ("verified", 1, 2.91, -1, False),
                ("verified", 1, 1.90, 0.93, False),
                ("verified", 1, 1, 1.01, False),
                ("verified", 1, 1, -0.01, False),
                ("verified", 1, 0, -1, False),
                ("verified", 1, -1, -1, False),
                ("calibrate", 1, -1, -1, True),
                ("calibrate", 1, 1, -1, False),
                ("observe", 1, -1, -1, True),
                ("observe", 30, -1, -1, False),
                ("observe", 30, c["turn"], c["cash"], False),
                ("observe", 1, c["turn"], -1, False),
                ("observe", 1, -1, 0, False),
            ):
                with self.subTest(firm=firm, stage=stage, size=size, turn=turn, cash=cash):
                    env.update(
                        STAGE=stage,
                        LIVE_EXPECTED_MAX_MICROS=str(size),
                        LIVE_EXPECTED_VERIFIED_FEE=str(turn),
                        CASH_ONLY_ENTRY_PER_MICRO=str(cash),
                        STAGE2_REOPEN_CT=DAY + "T07:00" if stage == "calibrate" else "",
                    )
                    if valid:
                        actual = fleet.config(c["alias"], enrollment, env)
                        self.assertEqual((actual["turn"], actual["cash"]), (turn, cash))
                    else:
                        with self.assertRaises(fleet.Invalid):
                            fleet.config(c["alias"], enrollment, env)
                        d = request(dict(c, stage=stage, maxMicros=size, turn=turn, cash=cash))
                        with self.assertRaises(ValueError):
                            replay.replay(d)

    def test_four_bot_examples(self):
        registry = json.loads((ROOT / "fleet_accounts.json.example").read_text())
        pins = json.loads((ROOT / "profiles.json.example").read_text())
        roster = json.loads((ROOT / "fleet.json.example").read_text())
        base = fleet.parse_env(self.env_path)
        sections = (ROOT / "alias.env.example").read_text().split("\n\n")
        self.assertEqual(len(sections), 4)
        for i, section in enumerate(sections, 1):
            alias = re.search(r"# \[(\w+)\]", section)[1]
            enrollment = roster["accounts"][alias]
            host = enrollment["host"]
            r, p = registry[host], pins[host]
            account = r["accounts"][alias]
            self.assertEqual(enrollment["binding"], account["binding"])
            self.assertIn("BINDING=" + account["binding"], section)
            env = base | dict(re.findall(r"^# (\w+)=(.*)$", section, re.M))
            binding = enrollment["binding"] = f"{i:032x}"
            enrollment["history"]["tradeDate"] = DAY
            env.update(
                BINDING=binding,
                LIVE_SSH_HOST=host + ".invalid",
                LIVE_EXPECTED_DLL_SHA256="c" * 64,
                LIVE_EXPECTED_MVID=MVID,
                DISK_MVID=DISK,
            )
            self.put(self.config / "fleet.d" / (alias + ".env"), text_fields(env))
            self.assertEqual(env["BOT"], account["bot"])
            self.assertEqual(env["STAGE"], account["stage"])
            self.assertEqual(env["FIRM"], r["firm"])
            self.assertEqual(env["FEED"], r["feed"])
            self.assertEqual(env["CONTRACT"], r["contract"])
            self.assertEqual(int(env["REVISION"]), r["revision"])
            self.assertEqual(int(env["LIVE_EXPECTED_MAX_MICROS"]), p["profiles"][alias]["maxMicros"])
            self.assertEqual(
                float(env["LIVE_EXPECTED_VERIFIED_FEE"]), p["profiles"][alias]["verifiedRoundTurn"]
            )
            self.assertEqual(
                float(env["CASH_ONLY_ENTRY_PER_MICRO"]), p["profiles"][alias]["cashOnlyEntryPerMicro"]
            )
            source = p["sources"][account["bot"]]
            self.assertEqual((source["build"], source["sha256"]), fleet.SOURCES[account["bot"]])
            self.assertEqual(env["LIVE_EXPECTED_SOURCE_SHA256"], source["sha256"])
        self.put(self.config / "fleet.json", json.dumps(roster))
        profiles, _, _, _ = fleet.load_roster(self.config)
        self.assertEqual({c["bot"] for c in profiles.values()}, set(fleet.SOURCES))
        for c in profiles.values():
            self.assertFalse(fleet.validate_state(replay.replay(request(c, trade=True)), c, "close", NOW))

    def test_pending_initial_cash_blocks_close(self):
        d = request()
        rows = d["log"].replace("08:00:00", "15:05:45").splitlines(True)
        first = rows[5].replace("15:05:45", "15:05:58")
        rows[5] = rows[5][:24] + "waiting for account cash\n"
        rows[6] = rows[6].replace("status trading", "status waiting for confirmed cash")
        d["log"] = "".join(rows)
        msg = self.check_slot("close", sample=d, rc=1)
        self.assertEqual(msg, "FLEET ATTENTION close 0/1 UNKNOWN lucid_e1=PENDING_CASH")
        summary = json.loads(next(self.state.rglob("summary.json")).read_text())
        self.assertFalse(summary["healthy"])
        self.assertEqual(summary["accounts"], {})
        self.assertEqual(json.loads((self.state / "enrollments.json").read_text()), {})
        self.assertFalse(list(self.state.rglob("state.json")))
        d["log"] += first
        self.assertIn("OK close 1/1 CLEAR", self.check_slot("close", sample=d))
        saved = json.loads(next(self.state.rglob("state.json")).read_text())
        self.assertEqual(saved["history"]["tradeDate"], "2026-12-22")

    def test_funded_transition_with_revision(self):
        self.promote(revision=2)

    def test_explicit_eval_retirement(self):
        self.promote(retired={"lucid_e1": self.c["binding"]})
        for alias, binding in (("lucid_e1", "a" * 32), ("lucid_e2", "b" * 32)):
            reused = dict(profile(alias), binding=binding)
            with self.assertRaisesRegex(fleet.Invalid, "ROSTER"):
                fleet.prior_states(self.state, {"lucid_f1": self.c, alias: reused})
        # A revision increase never silently discards a funded cursor.
        with self.assertRaisesRegex(fleet.Invalid, "ROSTER"):
            fleet.prior_states(self.state, {"lucid_e2": profile("lucid_e2")}, revision=2)

    def promote(self, **authorization):
        self.check_slot("midday", now=NOW - timedelta(minutes=1))
        prior_path = next(self.state.rglob("state.json"))
        prior = prior_path.read_bytes()
        old = self.c
        c = self.c = profile("lucid_f1")
        c.update(binding="f" * 32, revision=2)
        c["profileSha256"] = fleet.profile_hash(c)
        env = fleet.parse_env(self.env_path)
        env.update(
            BOT=c["bot"],
            BINDING=c["binding"],
            REVISION="2",
            LIVE_EXPECTED_BUILD=c["build"],
            LIVE_EXPECTED_SOURCE_SHA256=c["sourceSha256"],
        )
        self.env_path.unlink()
        self.put(self.config / "fleet.d/lucid_f1.env", text_fields(env))
        path = self.config / "fleet.json"
        roster = dict(
            schema=2, shortened=[], accounts={"lucid_f1": {k: c[k] for k in ("host", "binding", "history")}}
        )
        v = verification(c)
        v["sources"].extend(verification(old)["sources"])
        self.put(self.lab / "verify", json.dumps(v))
        # Neither deleting an eval nor naming the wrong binding authorizes retirement.
        for bad in ({}, {"retired": {"lucid_e1": "a" * 32}}):
            self.put(path, json.dumps(dict(roster, **bad)))
            self.assertIn("ROSTER", self.check_slot("close", rc=1))
        self.put(path, json.dumps(dict(roster, **authorization)))
        self.assertEqual(self.check_slot("close"), "FLEET OK close 1/1 CLEAR")
        self.assertEqual(self.calls.read_text().splitlines()[-1], "state lucid_f1 0")
        self.assertEqual(prior_path.read_bytes(), prior)
        index = json.loads((self.state / "enrollments.json").read_text())
        self.assertEqual(index["retired"], {"lucid_e1": old["binding"]})
        self.assertEqual(set(index["accounts"]), {"lucid_f1"})
        self.assertEqual(index["accounts"]["lucid_f1"]["history"]["cycleNet"], 0)
        if "revision" in authorization:
            self.put(path, json.dumps(dict(roster, revision=1)))
            self.assertIn("ROSTER", self.check_slot("close", rc=1))

    def test_revision_preserves_continuing_alias(self):
        self.check_slot("midday", now=NOW - timedelta(minutes=2))
        path = next(self.state.rglob("state.json"))
        previous = path.read_bytes()
        self.c["revision"] = 2
        self.c["profileSha256"] = fleet.profile_hash(self.c)
        changed = dict(self.c, maxMicros=10)
        changed["profileSha256"] = fleet.profile_hash(changed)
        with self.assertRaisesRegex(fleet.Invalid, "IDENTITY"):
            fleet.validate_cursor(json.loads(previous), changed)
        self.put(self.lab / "verify", json.dumps(verification(self.c)))
        self.put(self.env_path, self.env_path.read_text().replace("REVISION=1", "REVISION=2"))
        roster = self.config / "fleet.json"
        self.put(roster, json.dumps(dict(json.loads(roster.read_text()), revision=2)))
        self.assertIn("PREFIX", self.check_slot("close", offset=0, rc=1))
        self.assertEqual(path.read_bytes(), previous)
        self.assertIn("OK close", self.check_slot("close", offset=8))

    def test_full_day_and_evidence(self):
        for index, (slot, h, m) in enumerate(
            (("morning", 8, 31), ("open", 11, 20), ("midday", 14, 35), ("close", 15, 6))
        ):
            now = datetime(2026, 12, 21, h, m, tzinfo=CT).astimezone(UTC)
            msg = self.check_slot(slot, now=now, offset=8 if index else 0)
            self.assertEqual(msg, f"FLEET OK {slot} 1/1 CLEAR")
            self.assertEqual(self.wakes.read_text().splitlines()[-1], msg)

        def snapshot():
            return {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in self.state.rglob("*") if p.is_file()}

        before = snapshot()
        self.assertEqual(len(list(self.state.rglob("summary.json"))), 4)
        self.assertEqual(json.loads(self.check_slot("evidence", "lucid_e1"))["since"], 0)
        self.assertEqual(snapshot(), before)
        self.assertEqual(len(self.wakes.read_text().splitlines()), 4)
        self.assertEqual(
            self.calls.read_text().splitlines(),
            ["verify", "state lucid_e1 0"] + ["verify", "state lucid_e1 8"] * 3 + ["verify", "state lucid_e1 0"],
        )
        for p in self.state.rglob("*"):
            self.assertEqual(p.stat().st_mode & 0o777, 0o700 if p.is_dir() else 0o600)

    def test_bad_config_and_lock(self):
        self.env_path.chmod(0o644)
        self.assertIn("PERMISSIONS", self.check_slot("close", rc=1))
        self.env_path.chmod(0o600)
        self.put(self.env_path, self.env_path.read_text() + f"UNKNOWN=$(touch {self.lab}/unexpected)\n")
        self.assertIn("ATTENTION", self.check_slot("close", rc=1))
        self.assertFalse((self.lab / "unexpected").exists())
        self.env_path.unlink()
        self.assertIn("ROSTER", self.check_slot("close", rc=1))
        fd = os.open(self.config, os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            self.assertEqual(self.check_slot("morning", rc=75), "")
        finally:
            os.close(fd)
        self.assertFalse(self.calls.exists())
        self.assertEqual(len(self.wakes.read_text().splitlines()), 3)

    def test_early_audit_cache_corruption_and_wake(self):
        self.assertIn("SLOT", self.check_slot("close", now=NOW - timedelta(seconds=59), rc=1))
        self.assertFalse(list(self.state.rglob("state.json")))
        self.assertIn("WAKE_FAILED", self.check_slot("open", FAIL_WAKE="1", rc=1))
        path = next(self.state.rglob("state.json"))
        self.put(path, "{}")
        self.assertIn("CACHE", self.check_slot("midday", rc=1))
        self.assertEqual(len(self.calls.read_text().splitlines()), 4)

    def test_host_timeout(self):
        self.put(self.env_path, self.env_path.read_text().replace("TIMEOUT=30", "TIMEOUT=1"))
        self.assertIn("TIMEOUT", self.check_slot("morning", HANG="1", rc=1))
        self.assertFalse(list(self.state.rglob("state.json")))
        self.assertEqual(len(self.wakes.read_text().splitlines()), 1)


if __name__ == "__main__":
    unittest.main()
