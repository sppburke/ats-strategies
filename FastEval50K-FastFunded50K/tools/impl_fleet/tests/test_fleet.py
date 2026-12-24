"""Offline NT8-shaped samples. All writable test directories are inside Fleet."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal
import asyncio
import fcntl
import hashlib
import json
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "windows"))
sys.path.insert(0, str(ROOT / "linux"))
import fleet_grammar as grammar  # noqa: E402
import fleet_replay as replay  # noqa: E402
import fleet_eval as fleet  # noqa: E402
import fleet_pulse as pulse  # noqa: E402

CT = ZoneInfo("America/Chicago")
UTC = timezone.utc
NOW = datetime(2026, 12, 21, 15, 6, tzinfo=CT).astimezone(UTC)
MORNING = datetime(2026, 12, 21, 8, 31, tzinfo=CT)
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


def powershell_lab(tmp):
    pwsh = shutil.which("pwsh") or str(Path.home() / ".local/pwsh/pwsh")
    if not Path(pwsh).is_file():
        raise unittest.SkipTest("PowerShell 7 not installed")
    env = dict(
        os.environ,
        HOME=str(tmp),
        TMPDIR=str(tmp),
        XDG_CONFIG_HOME=str(tmp),
        XDG_DATA_HOME=str(tmp),
        XDG_CACHE_HOME=str(tmp),
        POWERSHELL_TELEMETRY_OPTOUT="1",
        DOTNET_CLI_HOME=str(tmp),
        DOTNET_EnableDiagnostics="0",
    )
    sdk = Path.home() / ".dotnet-sdk"
    if sdk.is_dir():
        env.update(DOTNET_ROOT=str(sdk), PATH=str(sdk) + os.pathsep + env["PATH"])
    return pwsh, env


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
        build="v3" if mffu else ("v10" if funded else "v49"),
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


# The four fills and seven cash events of 22 December 2026, in the order and at the times the live log has them.
# A fill is (log time, provider time, signed micros, price). Cash is (log time, its own time, change).
LIVE_SPLIT = (
    ("10:01:01.008", "10:01:00.6710000", -1, 27730.00),
    ("10:01:01.071", "10:01:01.0118366", -0.50),
    ("10:01:01.074", "10:01:00.6710000", -4, 27729.75),
    ("10:01:01.093", "10:01:01.0768403", -2.00),
    ("11:15:00.222", "11:15:00.1320000", 4, 27645.75),
    ("11:15:00.243", "11:15:00.2286919", -2.00),
    ("11:15:00.243", "11:15:00.2326934", 504.00),
    ("11:15:00.243", "11:15:00.2326934", 168.50),
    ("11:15:00.248", "11:15:00.1320000", 1, 27646.00),
    ("11:15:00.285", "11:15:00.2836934", -0.50),
    ("11:15:00.285", "11:15:00.2846926", 167.50),
)
LIVE_DAY = "2026-12-22"


def live_split(*groups):
    """The live fills, each followed by the given changes in cash 100 ns apart."""
    fills = [step for step in LIVE_SPLIT if len(step) > 3]
    clocks = (
        ("10:01:01.071", "10:01:01.011"),
        ("10:01:01.093", "10:01:01.076"),
        ("11:15:00.243", "11:15:00.228"),
        ("11:15:00.285", "11:15:00.283"),
    )
    steps = []
    for fill, (logged, posted), changes in zip(fills, clocks, groups, strict=True):
        steps.append(fill)
        steps.extend((logged, f"{posted}{i:04}", change) for i, change in enumerate(changes))
    return steps


def split_request(steps, c=None, day=DAY, opening=50000.0, hold=False, *, numeric_ids=False, temp_brackets=False):
    """A v49 log of one trade that filled in parts, from its fills and cash in log order.

    A closing fill belongs to the scheduled exit unless a fifth field names the entry fill whose bracket it is:
    an int k for Profit target, or (k, "Stop loss") / (k, "Profit target").
    """
    c = c or profile()
    now = datetime.fromisoformat(day + "T15:06").replace(tzinfo=CT).astimezone(UTC)
    d = request(c, now=now)
    fills = [step for step in steps if len(step) > 3]
    side = 1 if fills[0][2] > 0 else -1
    enter, leave = ("Buy", "Sell") if side == 1 else ("SellShort", "BuyToCover")
    sig = f"FP{'L' if side == 1 else 'S'}1_" + "1" * 32
    fpx = "FPX1_" + sig
    total = sum(abs(f[2]) for f in fills if f[2] * side > 0)
    scheduled = sum(abs(f[2]) for f in fills if f[2] * side < 0 and len(f) == 4)
    paid, received = (sum(abs(f[2]) * f[3] for f in fills if f[2] * side * way > 0) for way in (1, -1))
    gross = (received - paid) * side * 2
    modeled = gross - 2 * total
    model = opening - 50000 + modeled
    rate = c["turn"] / 2 if c["cash"] == -1 else 0
    net = opening + gross - total * c["turn"]
    last = max(i for i, step in enumerate(steps) if len(step) > 3)
    log = []

    def stop_id(k):
        return f"1000000{k + 1}" if numeric_ids else f"STOP{k}"

    def target_id(k):
        return f"2000000{k + 1}" if numeric_ids else f"TARGET{k}"

    def temp_id(kind, k):
        prefix = "a" if kind == "Stop loss" else "b"
        return f"{prefix}{k:031x}"

    def note(clock, msg):
        log.append(f"{day} {clock} {msg}\n")

    def order(clock, oid, name, link, action, state, qty, filled, stop=0, limit=0, oco=""):
        note(
            clock,
            f"order {oid} {name} ({link}) {action} {state} qty {qty} filled {filled} stop {stop} limit {limit} "
            f"error NoError  OCO {oco} at {day}T{clock}",
        )

    def bracket(clock, k, state, filled=0, filled_leg="Profit target"):
        """Both legs of one entry fill. A filled leg cancels its sibling."""
        _, _, qty, price = entries[k]
        terms = (price - side * 100, 0), (0, price + side * 300)
        for oid, name, (stop, limit) in zip((stop_id(k), target_id(k)), ("Stop loss", "Profit target"), terms):
            done = filled if name == filled_leg else 0
            leg = "Filled" if done else state
            order(clock, oid, name, sig, leave, leg, abs(qty), done, stop, limit, f"EXE{k}")

    entries, closed_brackets, closed, count, balance = {}, set(), 0, 0, Decimal(str(opening))
    entry_indices = [idx for idx, f in enumerate(fills) if f[2] * side > 0]
    numbers = iter(range(len(fills)))
    begin = fills[0][0][:9] + "000"
    note(begin, f"recovery marker installed for {sig}, entry cutoff CT {day}T10:30:00")
    note(
        begin,
        f"submitting open entry {sig} side {side} qty {total} stop 400 target 1200 ticks, CT deadline {day}T11:15:00, "
        f"cash {opening:.2f}, model {opening - 50000:.2f}, room {opening - 48000:.2f}",
    )
    note(begin, f"entry return {sig} ENTRY")
    order(begin, "ENTRY", sig, "", enter, "Filled", total, total)
    retained_emitted = set()
    for i, step in enumerate(steps):
        clock, instant, amount = step[:3]
        if len(step) == 3:
            count += 1
            balance += Decimal(str(amount))
            shown = f"{balance:.2f}".rstrip("0").rstrip(".")
            # Central Standard Time is six hours behind UTC.
            utc = f"{int(instant[:2]) + 6}{instant[2:]}"
            note(clock, f"USD CashValue #{count} {shown} UTC {day}T{utc}Z")
            continue
        k, qty = next(numbers), abs(amount)
        entering = amount * side > 0
        oid, name, link = ("ENTRY", sig, "") if entering else ("EXIT", fpx, sig)
        if entering:
            entries[k] = step[:4]
        elif len(step) > 4:
            ref = step[4]
            leg_k, leg_name = ref if isinstance(ref, tuple) else (ref, "Profit target")
            oid = stop_id(leg_k) if leg_name == "Stop loss" else target_id(leg_k)
            name = leg_name
            closed_brackets.add(leg_k)
            bracket(clock, leg_k, "Cancelled", qty, filled_leg=leg_name)
        elif not any(row[24:].startswith(fpx) for row in log):
            note(clock, f"{fpx} returned order EXIT")
            order(clock, "EXIT", fpx, sig, leave, "Filled", scheduled, scheduled)
        note(
            clock,
            f"execution EXE{k} order {oid} {name} {enter if entering else leave} qty {qty} price {step[3]:.15g} "
            f"signal {link} at {day}T{instant} commission {rate * qty:.15g}",
        )
        if entering:
            if temp_brackets:
                for leg_name in ("Stop loss", "Profit target"):
                    note(clock, f"retaining account evidence {leg_name} {temp_id(leg_name, k)} Initialized filled 0")
                    retained_emitted.add((leg_name, k))
                # For multi-leg entries, emit interleaved waiting diagnostic on second entry's Stop loss
                # AFTER first entry's final broker callbacks and BEFORE second entry's final callbacks.
                if k == entry_indices[0]:
                    bracket(clock, k, "Working")
                else:
                    note(
                        clock,
                        f"waiting: unresolved account evidence Stop loss {temp_id('Stop loss', k)} "
                        "Initialized filled 0, reconcile order identity and executions",
                    )
                    bracket(clock, k, "Working")
            else:
                bracket(clock, k, "Working")
        else:
            closed += qty
            closer = name
            note(
                clock, f"applied EXE{k} on {day}, entry qty {total}, closed {closed}, remaining {total - closed}"
            )
        held = side * (sum(abs(f[2]) for f in entries.values()) - closed)
        note(
            clock,
            f"signed strategy {held}, PositionAccount {held}, account row {held}, ledger {held}, "
            "other exposure False: agree",
        )
        if i == last:
            for other in entries.keys() - closed_brackets:
                bracket(clock, other, "Cancelled")
            note(
                clock,
                f"cash expected {net:.2f} from {opening:.2f}, gross {gross:.2f}, modeled net {modeled:.2f}, "
                f"execution fees {rate * 2 * total:.15g}, execution sequence {count}",
            )
            note(
                clock,
                f"closed {'long' if side == 1 else 'short'} {total} micros, {paid / total:.15g} -> "
                f"{received / total:.15g} ({closer}), model {model:.2f}, daily {modeled:.2f} on {day}",
            )
    end = steps[-1][0]
    note(end, f"cash observed {balance:.2f}, update {balance:.2f} sequence {count}, pre-trade sequence 0")
    changed = dict(confirmedProfit=net - 50000, modelProfit=model, dayPnl=modeled)
    if hold:
        note(end, "HOLD: state write failed: recovery changed during final commit (no new entries until restart)")
        changed = dict(confirmedProfit=opening - 50000, modelProfit=opening - 50000, dayPnl=0)
        changed.update(status="RECOVERY", recoveryRequired=1, pendingSignal=sig, pendingDate=day)
        for item in d["samples"]:
            for flag in ("held", "recoveryRequired"):
                item["text"] = item["text"].replace(flag + "=False", flag + "=True")
    else:
        profit = net - 50000
        sizing = min(profit, model)
        note(end, f"cash confirmed {net:.2f}, real profit {profit:.2f}, model {model:.2f}, sizing {sizing:.2f}")
        note(end, f"retired {sig}, flat and cleaned up, recovery marker cleared, status trading")
    d["record"] = re.sub(
        r"(?m)^(\w+)=.*$", lambda m: f"{m[1]}={changed[m[1]]}" if m[1] in changed else m[0], d["record"]
    ).replace(DAY, day)
    d["log"] = d["log"].replace(DAY, day).replace(
        "cash 50000.00, model 0.00, floor -2000.00, room 2000.00",
        f"cash {opening:.2f}, model {opening - 50000:.2f}, floor -2000.00, room {opening - 48000:.2f}",
    ) + "".join(log)
    return d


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
        for alias, bot, build in (("lucid_e1", "FastEval50K", "v49"), ("lucid_f1", "FastFunded50K", "v10")):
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


class SplitFillTests(unittest.TestCase):
    """Cash-only trades that fill in parts, and exposure between fills that share a time."""

    def live(self, steps=LIVE_SPLIT, **options):
        return split_request(steps, day=LIVE_DAY, opening=49799.0, **options)

    def assert_settled(self, d, c=None):
        wire = replay.replay(d)
        c = c or profile()
        self.assertEqual(wire["issues"], [])
        self.assertEqual(wire["measuredFeePerSideUSD"], c["turn"] / 2)
        self.assertEqual((wire["signedQty"], wire["workingOrders"], wire["pendingSides"]), (0, 0, []))
        now = datetime.fromisoformat(wire["tradeDate"] + "T15:06").replace(tzinfo=CT).astimezone(UTC)
        self.assertEqual(fleet.validate_state(wire, c, "close", now), set())
        return wire

    def assert_unproven(self, d):
        wire = replay.replay(d)
        self.assertIn("CASH", wire["issues"])
        self.assertIsNone(wire["measuredFeePerSideUSD"])
        return wire

    def assert_exposure(self, wire, *expected):
        found = [
            (
                i["qty"],
                (datetime.fromisoformat(i["toUtc"]) - datetime.fromisoformat(i["fromUtc"])).total_seconds(),
            )
            for i in wire["intervals"]
        ]
        self.assertEqual(found, list(expected))

    def test_live_trade_of_22_december(self):
        d = self.live()
        with patch.object(replay, "cash_components", wraps=replay.cash_components) as proof:
            wire = self.assert_settled(d)
        self.assert_exposure(wire, (-5, 4439.461))
        self.assertEqual(wire["intervals"][0]["fromUtc"], "2026-12-22T16:01:00.671000+00:00")
        self.assertEqual(wire["record"]["confirmedProfit"], 634)
        proof.assert_called_once()
        args, options = proof.call_args
        half, problem = replay.cash_components(*args, **options)
        gross = Decimal(str(args[5]))
        self.assertIsNone(problem)
        self.assertEqual((gross, 2 * half, gross - 2 * half), (840, 5, 835))
        # The seven events of the live log add up to the same figures.
        changes = [Decimal(str(step[2])) for step in LIVE_SPLIT if len(step) == 3]
        self.assertEqual((len(changes), sum(changes)), (7, 835))
        self.assertEqual(sum(change for change in changes if change > 0), gross)

    def test_losing_split_trade(self):
        # The live fills on the other side. Lots and fees are all debits, and two of the debits are equal.
        steps = [
            (*step[:2], -step[2] if len(step) > 3 or abs(step[2]) > 2 else step[2], *step[3:])
            for step in LIVE_SPLIT
        ]
        self.assertEqual(
            [step[2] for step in steps if len(step) == 3], [-0.5, -2, -2, -504, -168.5, -0.5, -167.5]
        )
        wire = self.assert_settled(self.live(steps))
        self.assert_exposure(wire, (5, 4439.461))
        self.assertEqual(wire["record"]["confirmedProfit"], -201 - 840 - 5)
        # A lot worth exactly one fee, next to that fee.
        steps = [
            ("09:00:00.300", "09:00:00.0000000", 1, 25000),
            ("09:00:00.320", "09:00:00.3100000", -0.50),
            ("09:00:00.330", "09:00:00.0000000", 2, 25000.25),
            ("09:00:00.350", "09:00:00.3400000", -1),
            ("09:05:00.300", "09:05:00.0000000", -3, 25000),
            ("09:05:00.320", "09:05:00.3100000", -1.50),
            ("09:05:00.320", "09:05:00.3110000", -1),
        ]
        self.assert_exposure(self.assert_settled(split_request(steps)), (3, 300))
        steps[-2:] = [(*steps[-2][:2], -1), (*steps[-1][:2], -1.50)]
        self.assert_unproven(split_request(steps))

    def test_target_then_scheduled_exit(self):
        # A target closes four micros. The account pairs one of them with the other entry price.
        steps = list(LIVE_SPLIT[:4]) + [
            ("10:30:00.222", "10:30:00.1320000", 4, 27429.75, 1),
            ("10:30:00.243", "10:30:00.2286919", -2.00),
            ("10:30:00.243", "10:30:00.2326934", 1800.00),
            ("10:30:00.243", "10:30:00.2326934", 600.50),
            ("11:15:00.222", "11:15:00.1320000", 1, 27646.00),
            ("11:15:00.243", "11:15:00.2286919", -0.50),
            ("11:15:00.243", "11:15:00.2326934", 167.50),
        ]
        self.assert_exposure(self.assert_settled(self.live(steps)), (-5, 1739.461), (-1, 2700))
        # A posting of one exit never belongs to the other, 45 minutes away.
        for k, stamp in ((7, "11:15:00.1330000"), (9, "10:30:00.2400000")):
            moved = list(steps)
            moved[k] = (stamp[:12], stamp, moved[k][2])
            moved.sort(key=lambda step: step[0])
            self.assert_unproven(self.live(moved))

    def test_postings_that_explain_a_split_trade(self):
        for name, steps in (
            ("lots of one fill in the other order", live_split([-0.5], [-2], [-2, 168.5, 504], [-0.5, 167.5])),
            ("both fees before any lot", live_split([-0.5], [-2], [-2], [-0.5, 504, 168.5, 167.5])),
            ("one price posted in two lots", live_split([-0.5], [-2], [-2, 336, 168.5, 168], [-0.5, 167.5])),
        ):
            with self.subTest(name):
                self.assert_exposure(self.assert_settled(self.live(steps)), (-5, 4439.461))
        # Cash for a second fill can reach the log ahead of its execution line, once the first line is there.
        steps = list(LIVE_SPLIT)
        steps[2:4] = ("10:01:01.077", *steps[3][1:]), ("10:01:01.078", *steps[2][1:])
        self.assert_settled(self.live(steps))
        steps = list(LIVE_SPLIT)
        steps[8:10] = ("11:15:00.284", *steps[9][1:]), ("11:15:00.285", *steps[8][1:])
        d = self.live(steps)
        self.assertIn("execution sequence 6\n", d["log"])
        self.assert_settled(d)
        # The sequence recorded with the last execution has to include what was logged before it.
        self.assert_unproven(dict(d, log=d["log"].replace("execution sequence 6\n", "execution sequence 5\n")))
        # No cash belongs ahead of the first line on either side.
        for k in (0, 4):
            steps = list(LIVE_SPLIT)
            steps[k], steps[k + 1] = (steps[k][0], *steps[k + 1][1:]), (steps[k + 1][0], *steps[k][1:])
            self.assert_unproven(self.live(steps))

    def test_flat_lots_and_one_sided_splits(self):
        def cash(clock, *changes):
            return [(f"{clock}.400", f"{clock}.390000{i}", change) for i, change in enumerate(changes)]

        def entry(*fills):
            return [("09:00:00.300", "09:00:00.0000000", *fill) for fill in fills]

        def leave(*fills, apart=0):
            return [("09:05:00.300", f"09:05:00.{i * apart:07}", *fill) for i, fill in enumerate(fills)]

        in_two = entry((2, 25000), (3, 25000.25)) + cash("09:00:00", -1, -1.5)
        for name, steps, exposure in (
            ("entry only", in_two + leave((-5, 25010)) + cash("09:05:00", -2.5, 58.5, 40), [(5, 300)]),
            (
                "entry only, at one price",
                entry((2, 25000), (3, 25000))
                + cash("09:00:00", -1, -1.5)
                + leave((-5, 25010))
                + cash("09:05:00", -2.5, 100),
                [(5, 300)],
            ),
            (
                "exit only, 1 ms apart",
                entry((5, 25000))
                + cash("09:00:00", -2.5)
                + leave((-2, 25010), (-3, 25010), apart=10_000)
                + cash("09:05:00", -1, 40, -1.5, 60),
                [(5, 300), (3, 0.001)],
            ),
            ("a lot at its entry price", in_two + leave((-5, 25000)) + cash("09:05:00", -2.5, -1.5), [(5, 300)]),
            (
                "every lot at its entry price",
                entry((2, 25000), (3, 25000))
                + cash("09:00:00", -1, -1.5)
                + leave((-1, 25000), (-4, 25000))
                + cash("09:05:00", -0.5, -2),
                [(5, 300)],
            ),
        ):
            with self.subTest(name):
                self.assert_exposure(self.assert_settled(split_request(steps)), *exposure)

    def test_spd087_split_fill_multi_bracket_group_resolution(self):
        """Sanitized Dec 23 3+3 split entry with 4 bare 32-hex bracket notes, interleaved waiting diagnostic, and 2 stop exits."""
        steps = [
            ("09:00:00.300", "09:00:00.1000000", 3, 25000.0),
            ("09:00:00.350", "09:00:00.3400000", -1.5),
            ("09:00:00.400", "09:00:00.1000000", 3, 25000.0),
            ("09:00:00.450", "09:00:00.4400000", -1.5),
            ("09:19:00.200", "09:19:00.1000000", -3, 24900.0, (0, "Stop loss")),
            ("09:19:00.250", "09:19:00.2400000", -1.5),
            ("09:19:00.260", "09:19:00.2500000", -600.0),
            ("09:19:00.300", "09:19:00.2000000", -3, 24900.0, (1, "Stop loss")),
            ("09:19:00.350", "09:19:00.3400000", -1.5),
            ("09:19:00.360", "09:19:00.3500000", -600.0),
        ]
        d = split_request(steps, day="2026-12-23", numeric_ids=True, temp_brackets=True)
        # Verify internal aliases resolve all 4 bare temporary notes cleanly with 0 internal errors.
        lines = d["log"].splitlines()
        internal_errors, inv, res = [], {}, set()
        aliases = replay.bracket_aliases(lines, internal_errors.append, inv, res)
        self.assertEqual(internal_errors, [])
        self.assertEqual(
            aliases,
            {
                ("Stop loss", "a" + "0" * 31): "10000001",
                ("Stop loss", "a" + "0" * 30 + "1"): "10000002",
                ("Profit target", "b" + "0" * 31): "20000001",
                ("Profit target", "b" + "0" * 30 + "1"): "20000002",
            },
        )
        # End-to-end replay + Linux validate_state: exposure [6, 3], flat final state, fee 0.50, zero issues.
        wire = self.assert_settled(d)
        self.assertEqual([i["qty"] for i in wire["intervals"]], [6, 3])
        self.assert_exposure(wire, (6, 1140.0), (3, 0.1))

    def test_spd087_mixed_early_and_bare_and_negative_guards(self):
        """Mixed early+bare group succeeds; every negative invariant fails closed with exact internal error."""
        base_steps = [
            ("09:00:00.300", "09:00:00.1000000", 3, 25000.0),
            ("09:00:00.350", "09:00:00.3400000", -1.5),
            ("09:00:00.400", "09:00:00.1000000", 3, 25000.5),
            ("09:00:00.450", "09:00:00.4400000", -1.5),
            ("09:19:00.200", "09:19:00.1000000", -3, 24900.0, (0, "Stop loss")),
            ("09:19:00.250", "09:19:00.2400000", -1.5),
            ("09:19:00.260", "09:19:00.2500000", -600.0),
            ("09:19:00.300", "09:19:00.2000000", -3, 24900.5, (1, "Stop loss")),
            ("09:19:00.350", "09:19:00.3400000", -1.5),
            ("09:19:00.360", "09:19:00.3500000", -600.0),
        ]
        base_d = split_request(base_steps, day="2026-12-23", numeric_ids=True, temp_brackets=True)
        sig = "FPL1_" + "1" * 32
        t_s0 = "a" + "0" * 31
        t_s1 = "a" + "0" * 30 + "1"

        # 1. Mixed early callback on tempS0 + bare tempS1 resolves cleanly (Pass 1 assigns 10000001, Pass 2 assigns 10000002).
        early_line = (
            f"2026-12-23 09:00:00.300 order {t_s0} Stop loss ({sig}) Sell Submitted qty 3 filled 0 "
            f"stop 24900 limit 0 error NoError  OCO EXE0 at 2026-12-23T09:00:00.300\n"
        )
        mixed_d = dict(base_d)
        mixed_d["log"] = base_d["log"].replace(
            f"retaining account evidence Stop loss {t_s0} Initialized filled 0\n",
            f"retaining account evidence Stop loss {t_s0} Initialized filled 0\n{early_line}",
            1,
        )
        errs, inv, res = [], {}, set()
        aliases = replay.bracket_aliases(mixed_d["log"].splitlines(), errs.append, inv, res)
        self.assertEqual(errs, [])
        self.assertEqual((aliases[("Stop loss", t_s0)], aliases[("Stop loss", t_s1)]), ("10000001", "10000002"))
        self.assert_settled(mixed_d)

        def check_failure(mutated_log, expected_err):
            errs_neg, inv_neg, res_neg = [], {}, set()
            replay.bracket_aliases(mutated_log.splitlines(), errs_neg.append, inv_neg, res_neg)
            self.assertIn(expected_err, errs_neg, f"expected {expected_err!r} in {errs_neg!r}")
            wire_neg = replay.replay(dict(base_d, log=mutated_log))
            self.assertTrue(wire_neg["issues"], f"public replay unexpectedly clean for {expected_err}")

        # 2. Too many providers (extra third numeric Stop loss callback) -> ambiguous bracket provider.
        extra_stop = (
            f"2026-12-23 09:00:00.400 order 10000009 Stop loss ({sig}) Sell Working qty 3 filled 0 "
            f"stop 24900 limit 0 error NoError  OCO EXE0 at 2026-12-23T09:00:00.400\n"
        )
        check_failure(
            base_d["log"].replace(
                "2026-12-23 09:00:00.400 order 10000002 Stop loss",
                f"{extra_stop}2026-12-23 09:00:00.400 order 10000002 Stop loss",
                1,
            ),
            "ambiguous bracket provider",
        )

        # 3. Too few providers (add third bare Stop loss temp note) -> missing bracket provider.
        t_s2 = "a" + "0" * 30 + "2"
        check_failure(
            base_d["log"].replace(
                f"retaining account evidence Stop loss {t_s1} Initialized filled 0\n",
                f"retaining account evidence Stop loss {t_s1} Initialized filled 0\n"
                f"2026-12-23 09:00:00.400 retaining account evidence Stop loss {t_s2} Initialized filled 0\n",
                1,
            ),
            "missing bracket provider",
        )

        # 4. Incompatible provider state (Initialized on final 10000002) -> bracket provider state.
        check_failure(
            base_d["log"].replace("order 10000002 Stop loss (" + sig + ") Sell Working", "order 10000002 Stop loss (" + sig + ") Sell Initialized", 1),
            "bracket provider state",
        )

        # 5. Filled before switch (first callback on 10000002 already Filled) -> bracket filled before switch.
        check_failure(
            base_d["log"].replace("order 10000002 Stop loss (" + sig + ") Sell Working qty 3 filled 0", "order 10000002 Stop loss (" + sig + ") Sell Filled qty 3 filled 3", 1),
            "bracket filled before switch",
        )

        # 6. Invalid terms / quantity / parent / OCO on one of the two finals.
        check_failure(
            base_d["log"].replace("order 10000002 Stop loss (" + sig + ") Sell Working qty 3 filled 0 stop 24900.5", "order 10000002 Stop loss (" + sig + ") Sell Working qty 3 filled 0 stop 24899.0", 1),
            "bracket terms",
        )
        check_failure(
            base_d["log"].replace("order 10000002 Stop loss (" + sig + ") Sell Working qty 3 filled 0", "order 10000002 Stop loss (" + sig + ") Sell Working qty 2 filled 0", 1),
            "bracket quantity",
        )
        check_failure(
            base_d["log"].replace("order 10000002 Stop loss (" + sig + ") Sell Working", "order 10000002 Stop loss (WRONG_SIG) Sell Working", 1),
            "bracket parent",
        )
        check_failure(
            base_d["log"].replace("order 10000002 Stop loss (" + sig + ") Sell Working qty 3 filled 0 stop 24900.5 limit 0 error NoError  OCO EXE1", "order 10000002 Stop loss (" + sig + ") Sell Working qty 3 filled 0 stop 24900.5 limit 0 error NoError  OCO EXE9", 1),
            "bracket OCO",
        )

        # 7. Late bare temp mention after BOTH finals -> temporary bracket after final.
        late_wait = (
            f"2026-12-23 09:00:00.400 waiting: unresolved account evidence Stop loss {t_s1} "
            "Initialized filled 0, reconcile order identity and executions\n"
        )
        check_failure(
            base_d["log"].replace("order 10000002 Stop loss (" + sig + ") Sell Working qty 3 filled 0 stop 24900.5 limit 0 error NoError  OCO EXE1 at 2026-12-23T09:00:00.400\n",
                                  "order 10000002 Stop loss (" + sig + ") Sell Working qty 3 filled 0 stop 24900.5 limit 0 error NoError  OCO EXE1 at 2026-12-23T09:00:00.400\n" + late_wait, 1),
            "temporary bracket after final",
        )

        # 8. Competing Pass 1 + bare assignment: early temp claims 10000001 and 10000002 while bare temp still needs a final.
        early_line2 = (
            f"2026-12-23 09:00:00.400 order {t_s1} Stop loss ({sig}) Sell Submitted qty 3 filled 0 "
            f"stop 24900.5 limit 0 error NoError  OCO EXE1 at 2026-12-23T09:00:00.400\n"
        )
        t_s_extra = "a" + "0" * 30 + "9"
        competing_log = mixed_d["log"].replace(
            f"retaining account evidence Stop loss {t_s1} Initialized filled 0\n",
            f"retaining account evidence Stop loss {t_s1} Initialized filled 0\n{early_line2}"
            f"2026-12-23 09:00:00.300 retaining account evidence Stop loss {t_s_extra} Initialized filled 0\n",
            1,
        )
        check_failure(competing_log, "competing temporary bracket IDs")

        # 9. One early assignment consumes the sole later provider while two bare temps remain -> temporary bracket after final.
        one_later_log = "\n".join(
            ln for ln in competing_log.replace(early_line2, "", 1).splitlines() if "10000002" not in ln
        ) + "\n"
        check_failure(one_later_log, "temporary bracket after final")

    def test_tampered_split_cash(self):
        for name, groups in {
            "$50 credited and taken back inside the lots": ([-0.5], [-2], [-2, 554, 118.5], [-0.5, 167.5]),
            "$50 in and out between the exits": ([-0.5], [-2], [-2, 504, 168.5, 50, -50], [-0.5, 167.5]),
            "$50 out and in after the net": ([-0.5], [-2], [-2, 504, 168.5], [-0.5, 167.5, -50, 50]),
            "$50 in and out during the entry": ([-0.5, 50, -50], [-2], [-2, 504, 168.5], [-0.5, 167.5]),
            "a cent in and out": ([-0.5], [-2], [-2, 504, 168.5, 0.01, -0.01], [-0.5, 167.5]),
            "an extra fee": ([-0.5], [-2], [-2, 504, 168.5], [-0.5, -0.5, 167.5]),
            "an extra fee refunded": ([-0.5], [-2], [-2, 504, 168.5], [-0.5, -0.5, 0.5, 167.5]),
            "an extra fee inside a lot": ([-0.5], [-2], [-2, 504, 168.5], [-0.5, -0.5, 168]),
            "a missing exit fee": ([-0.5], [-2], [-2, 504, 168.5], [167.5]),
            "a missing entry fee": ([], [-2], [-2, 504, 168.5], [-0.5, 167.5]),
            "an exit fee only inside a lot": ([-0.5], [-2], [502, 168.5], [-0.5, 167.5]),
            "the last fee only inside a lot": ([-0.5], [-2], [-2, 504, 168.5], [167]),
            "an entry fee after the exit": ([-0.5], [], [-2, -2, 504, 168.5], [-0.5, 167.5]),
            "one debit for two entry fills": ([], [-2.5], [-2, 504, 168.5], [-0.5, 167.5]),
            "entry fees in the wrong parts": ([-0.5], [-1.5, -0.5], [-2, 504, 168.5], [-0.5, 167.5]),
            "gross ahead of its own fee": ([-0.5], [-2], [504, -2, 168.5], [-0.5, 167.5]),
            "the last gross ahead of its own fee": ([-0.5], [-2], [-2, 504, 168.5], [167.5, -0.5]),
            "a lot off by ten cents": ([-0.5], [-2], [-2, 504.1, 168.4], [-0.5, 167.5]),
            "a lot off by a dollar": ([-0.5], [-2], [-2, 503, 169.5], [-0.5, 167.5]),
            "one posting for two entry prices": ([-0.5], [-2], [-2, 672.5], [-0.5, 167.5]),
            "one micro closed twice": ([-0.5], [-2], [-2, 168.5, 168.5, 335.5], [-0.5, 167.5]),
            "a lot of the last fill ahead of it": ([-0.5], [-2], [-2, 167.5, 504, 168.5], [-0.5]),
            "one update for the whole exit": ([-0.5], [-2], [], [837.5]),
        }.items():
            with self.subTest(name):
                self.assert_unproven(self.live(live_split(*groups)))
        # Any single event lost, folded into the next one or repeated.
        cash = [k for k, step in enumerate(LIVE_SPLIT) if len(step) == 3]
        for k, after in zip(cash, cash[1:] + [None]):
            lost = list(LIVE_SPLIT[:k] + LIVE_SPLIT[k + 1 :])
            folded = list(lost)
            if after:
                folded[after - 1] = (*LIVE_SPLIT[after][:2], LIVE_SPLIT[k][2] + LIVE_SPLIT[after][2])
            for name, steps in (
                ("lost", lost),
                ("folded", folded),
                ("repeated", LIVE_SPLIT[: k + 1] + LIVE_SPLIT[k:]),
            ):
                with self.subTest(event=k, change=name):
                    self.assert_unproven(self.live(steps))
        # An unchanged balance is not a posting either.
        d = self.live()
        row = next(row for row in d["log"].splitlines(True) if " #7 50634 " in row)
        again = d["log"].replace(row, row + row.replace("#7", "#8")).replace("sequence 7,", "sequence 8,")
        self.assert_unproven(dict(d, log=again))

    def test_misplaced_split_micros_and_fees(self):
        def trade(entries, debits, exits, closes):
            return split_request(
                [("09:00:00.300", "09:00:00.0000000", *fill) for fill in entries]
                + [("09:00:00.400", f"09:00:00.390000{i}", change) for i, change in enumerate(debits)]
                + [("09:05:00.300", "09:05:00.0000000", *fill) for fill in exits]
                + [("09:05:00.400", f"09:05:00.390000{i}", change) for i, change in enumerate(closes)]
            )

        for name, entries, exits, good, bad in (
            (
                "a lot larger than its closing fill",
                [(5, 25000)],
                [(-2, 25010), (-3, 25010)],
                [-1, 40, -1.5, 60],
                [-1, 60, -1.5, 40],
            ),
            (
                "ten cents moved from a loss to a win",
                [(2, 25000)],
                [(-1, 25010), (-1, 24990)],
                [-0.5, 20, -0.5, -20],
                [-0.5, 20.1, -0.5, -20.1],
            ),
            (
                "two lots that cancel out, never posted",
                [(2, 25000)],
                [(-1, 25000.25), (-1, 24999.75)],
                [-0.5, 0.5, -0.5, -0.5],
                [-0.5, -0.5],
            ),
        ):
            debits = [-qty / 2 for qty, _ in entries]
            with self.subTest(name):
                self.assert_settled(trade(entries, debits, exits, good))
                self.assert_unproven(trade(entries, debits, exits, bad))
        # A commission on one execution does not belong to the cash-only route.
        d = self.live()
        charged = d["log"].replace("commission 0\n", "commission 0.5\n", 1)
        self.assert_unproven(dict(d, log=charged.replace("execution fees 0,", "execution fees 0.5,")))
        # A quick exit. The last entry debit posts after it traded, or is logged after its line.
        steps = [
            ("09:00:00.300", "09:00:00.0000000", 1, 25000),
            ("09:00:00.350", "09:00:00.3100000", -0.5),
            ("09:00:00.400", "09:00:00.0000000", 1, 25000),
            ("09:00:00.450", "09:00:00.4100000", -0.5),
            ("09:00:01.300", "09:00:01.2000000", -2, 25010),
            ("09:00:01.500", "09:00:01.4000000", -1),
            ("09:00:01.500", "09:00:01.4010000", 40),
        ]
        self.assert_settled(split_request(steps))
        late = [*steps[:3], ("09:00:01.250", "09:00:01.2000000", -0.5), *steps[4:]]
        self.assert_unproven(split_request(late))
        logged = [*steps[:3], steps[4], ("09:00:01.300", "09:00:01.1000000", -0.5), *steps[5:]]
        self.assert_unproven(split_request(logged))

    def test_split_posting_windows(self):
        def delayed(k, logged, posted):
            """The event at k and everything posted after the same fill, no earlier than the given times."""
            return self.live(
                LIVE_SPLIT[:k]
                + tuple(
                    (max(logged, step[0]), max(posted, step[1]), step[2]) if len(step) == 3 else step
                    for step in LIVE_SPLIT[k:]
                )
            )

        # Two seconds from the fill itself, inclusive, to the last digit.
        self.assert_settled(delayed(9, "11:15:02.200", "11:15:02.1320000"))
        self.assert_unproven(delayed(9, "11:15:02.200", "11:15:02.1320001"))
        self.assert_settled(delayed(3, "10:01:02.700", "10:01:02.6710000"))
        self.assert_unproven(delayed(3, "10:01:02.700", "10:01:02.6710001"))
        # Cash cannot precede its fill, even in the right place in the log.
        for k, stamp in ((1, "10:01:00.6709999"), (5, "11:15:00.1319999")):
            steps = list(LIVE_SPLIT)
            steps[k] = (steps[k][0], stamp, steps[k][2])
            self.assert_unproven(self.live(steps))
        # Log order and time order have to agree.
        steps = list(LIVE_SPLIT)
        steps[7] = (steps[7][0], "11:15:00.2326933", steps[7][2])
        self.assert_unproven(self.live(steps))

    def test_split_fee_components(self):
        def split(components, width=48_000, other=None):
            """Two fills a side. The components of each fee are spread over the given number of 100 ns ticks."""

            def pay(clock, start, qty, parts=components):
                gaps = [0, 16_000, 32_000, width][: len(parts)]
                return [
                    (f"{clock}.900", f"{clock}.{start + gap:07}", round(-part * qty, 2))
                    for gap, part in zip(gaps, parts, strict=True)
                ]

            def lot(posted, change):
                return ("09:05:00.900", f"09:05:00.{posted}", change)

            return [
                ("09:00:00.300", "09:00:00.0000000", -1, 25000),
                ("09:00:00.300", "09:00:00.0000000", -4, 25000.25),
                *pay("09:00:00", 3_500_000, 1),
                *pay("09:00:00", 4_500_000, 4),
                ("09:05:00.300", "09:05:00.0000000", 3, 24990),
                ("09:05:00.300", "09:05:00.0000000", 2, 24990),
                *pay("09:05:00", 3_500_000, 3, other or components),
                lot("4100000", 41.0),
                lot("4100000", 20.0),
                *pay("09:05:00", 4_500_000, 2),
                lot("5100000", 41.0),
            ]

        c = profile("fundednext_e1")
        parts = [0.35, 0.19, 0.01, 0.39]
        self.assert_settled(split_request(split(parts), c), c)
        self.assert_settled(split_request(split([0.94]), c), c)
        # Five milliseconds, inclusive, to the last digit.
        self.assert_settled(split_request(split(parts, width=50_000), c), c)
        self.assert_unproven(split_request(split(parts, width=50_001), c))
        for name, steps in (
            ("three components", split([0.35, 0.20, 0.39])),
            ("components in another order", split(parts, other=[0.19, 0.35, 0.01, 0.39])),
            ("one debit among components", split(parts, other=[0.94])),
            ("a credit among components", split([0.50, 0.50, -0.10, 0.04])),
        ):
            with self.subTest(name):
                self.assert_unproven(split_request(steps, c))
        # With uneven rates, the same components on both sides cannot add up to the round turn.
        c = dict(c, cash=0.95)
        c["profileSha256"] = fleet.profile_hash(c)
        self.assert_unproven(split_request(split([0.36, 0.19, 0.01, 0.39]), c))
        # Rithmic posts one debit per fee and never components.
        c = profile("boxcar_e1")
        self.assert_settled(split_request(split([0.5]), c), c)
        self.assert_unproven(split_request(split([0.2, 0.1, 0.1, 0.1]), c))
        self.assert_settled(split_request(split([0.2, 0.1, 0.1, 0.1])))
        # Fees reported on executions keep their own rule of one fill per side.
        self.assert_unproven(split_request(split([0.5]), profile("lucid_e1", "execution")))

    def test_split_dispatch_waits_for_the_whole_entry_debit(self):
        d = self.live()
        rows = d["log"].splitlines(True)
        sent = next(row for row in rows if " returned order EXIT" in row)
        for event in (sent[24:], "cancellation requested for remaining FPS1_" + "1" * 32 + "\n"):
            rest = [row for row in rows if row[24:] != event]
            at = next(i for i, row in enumerate(rest) if "CashValue #2 " in row)
            early = [*rest[:at], f"{LIVE_DAY} 10:01:01.075 {event}", *rest[at:]]
            complete = [*rest[: at + 1], f"{LIVE_DAY} 10:01:01.093 {event}", *rest[at + 1 :]]
            with self.subTest(event=event[:12]):
                self.assert_unproven(dict(d, log="".join(early)))
                self.assert_settled(dict(d, log="".join(complete)))

    def test_split_search_is_bounded(self):
        with patch.object(replay, "SPLIT_SEARCH", 3):
            self.assert_unproven(self.live())
        self.assert_settled(self.live())
        # Forty micros at eight prices a side allow countless pairings, and the last two events fit none.
        fees = [-2.5] * 8
        lots = [2.5, -2.5] * 12 + [0.25, -0.25]
        steps = [
            *((f"09:00:00.{300 + i}", "09:00:00.0000000", 5, 25000 + i / 4) for i in range(8)),
            *(("09:00:00.900", f"09:00:00.{4_000_000 + i}", change) for i, change in enumerate(fees)),
            *((f"09:05:00.{300 + i}", "09:05:00.0000000", -5, 25001.75 - i / 4) for i in range(8)),
            *(("09:05:00.900", f"09:05:00.{4_000_000 + i}", change) for i, change in enumerate(fees + lots)),
        ]
        with patch.object(replay, "divmod", wraps=divmod, create=True) as pairing:
            self.assert_unproven(split_request(steps))
        self.assertGreater(pairing.call_count, 1000)
        self.assertLess(pairing.call_count, replay.SPLIT_SEARCH + 100)

    def test_random_split_trades(self):
        # A first in, first out account. It charges each fill and then posts the lots of that fill, newest first.
        for seed in range(30):
            rng = random.Random(seed)
            side, qty = rng.choice((1, -1)), rng.randint(5, 40)

            def fills(clock, way, around):
                cuts = [0, *sorted(rng.sample(range(1, qty), rng.randint(1, 3))), qty]
                return [
                    (f"{clock}.300", f"{clock}.0000000", side * way * (b - a), around + rng.randrange(5) / 4)
                    for a, b in zip(cuts, cuts[1:])
                ]

            def posted(clock, changes):
                changes = [change for change in changes if change]
                return [(f"{clock}.900", f"{clock}.{4_000_000 + i}", change) for i, change in enumerate(changes)]

            entries = fills("09:00:00", 1, 25000)
            exits = fills("09:05:00", -1, 25000 + rng.randint(-30, 30))
            queue = [[abs(fill[2]), fill[3]] for fill in entries]
            changes = []
            for _, _, size, price in exits:
                left, lots = abs(size), []
                while left:
                    n = min(left, queue[0][0])
                    lots.insert(0, side * (price - queue[0][1]) * 2 * n)
                    queue[0][0] -= n
                    left -= n
                    if not queue[0][0]:
                        queue.pop(0)
                changes += [-abs(size) / 2, *lots]
            steps = entries + posted("09:00:00", [-abs(fill[2]) / 2 for fill in entries])
            steps += exits + posted("09:05:00", changes)
            with self.subTest(seed=seed):
                self.assert_exposure(self.assert_settled(split_request(steps)), (side * qty, 300))
                k = rng.choice([i for i, step in enumerate(steps) if len(step) == 3])
                bounce = [(*steps[k][:2], 50), (*steps[k][:2], -50)]
                self.assert_unproven(split_request(steps[: k + 1] + bounce + steps[k + 1 :]))

    def test_split_hold_reporting(self):
        # The same trade as v47 left it, unresolved. Its exposure is still one interval.
        wire = replay.replay(self.live(hold=True))
        self.assertLessEqual({"HOLD", "RECOVERY", "RESERVATION"}, set(wire["issues"]))
        self.assertIsNone(wire["measuredFeePerSideUSD"])
        self.assertEqual(wire["record"]["status"], "RECOVERY")
        self.assert_exposure(wire, (-5, 4439.461))
        # A HOLD after a settled split trade is reported too.
        d = self.live()
        d["log"] += f"{LIVE_DAY} 11:20:00.000 HOLD: unexpected (no new entries until restart)\n"
        self.assertEqual(replay.replay(d)["issues"], ["HOLD"])

    def test_every_split_execution_is_checked_first(self):
        d = self.live()
        rows = d["log"].splitlines(True)
        _, second, _, fourth = [row for row in rows if row[24:].startswith("execution EXE")]

        def changed(*pairs):
            log = d["log"]
            for old, new in pairs:
                self.assertEqual(log.count(old), 1)
                log = log.replace(old, new)
            return dict(d, log=log)

        # NT8 can report one execution again. That adds nothing.
        self.assert_exposure(self.assert_settled(changed((second, second * 2))), (-5, 4439.461))
        note = second[:24] + "duplicate execution EXE1\n"
        self.assert_settled(changed((second, second * 2 + note)))
        for name, pairs in {
            "time runs back 100 ns within the entry": [(second, second.replace("00.6710000", "00.6709999"))],
            "time runs back 100 ns within the exit": [(fourth, fourth.replace("00.1320000", "00.1319999"))],
            "one ID with another quantity": [(second, second + second.replace("qty 4", "qty 3"))],
            "one ID with another price": [(second, second + second.replace("27729.75", "27730"))],
            "one ID on another order": [(fourth, fourth.replace("EXE3", "EXE2"))],
            "one fill under two IDs": [(second, second + second.replace("EXE1", "EXE9"))],
            "a fill without an ID": [(second, second.replace("EXE1 ", " "))],
            "a fill of an unknown order": [(second, second.replace("order ENTRY", "order OTHER"))],
            "a fill that never arrived": [(second, "")],
            "a repeat of an unknown fill": [(second, second + note.replace("EXE1", "EXE9"))],
        }.items():
            with self.subTest(name):
                try:
                    wire = replay.replay(changed(*pairs))
                except ValueError:
                    continue
                self.assertTrue(wire["issues"])
                self.assertIsNone(wire["measuredFeePerSideUSD"])

    def test_equal_times_never_hide_an_illegal_order(self):
        enter, leave = ("09:00:00.300", "09:00:00.0000000"), ("09:05:00.300", "09:05:00.0000000")
        after = ("09:00:00.300", "09:00:00.0000001")
        # Netted by time, each of these is a sound position that ends flat. With the order and cash evidence
        # taken as proven, only the sequence of the executions can tell the two versions apart.
        with (
            patch.object(replay, "reconcile_orders", return_value=0),
            patch.object(replay, "cash_components") as proof,
        ):
            for name, fills in {
                "an exit ahead of its entry": [(*enter, 1, 25000), (*leave, -2, 25010), (*leave, 1, 25000)],
                "an exit larger than the position": [(*enter, 4, 25000), (*leave, -5, 25010), (*leave, 1, 25000)],
                "a reversal inside one instant": [(*enter, 3, 25000), (*enter, -5, 25010), (*enter, 2, 25000)],
                "an exit on a flat position": [
                    (*enter, 1, 25000),
                    (*leave, -1, 25010),
                    (*leave, -4, 25010),
                    (*leave, 4, 25000),
                ],
                "a time 100 ns before the last": [(*after, 3, 25000), (*enter, 2, 25000), (*leave, -5, 25010)],
            }.items():
                quantity = sum(fill[2] for fill in fills if fill[2] > 0)
                proof.return_value = (Decimal(quantity) / 2, None)
                net = ("09:05:00.900", "09:05:00.4000000", 20 * quantity - quantity)
                legal = sorted(fills, key=lambda fill: (fill[2] < 0, fill[1]))
                with self.subTest(name):
                    self.assertEqual(replay.replay(split_request([*legal, net]))["issues"], [])
                    self.assertEqual(replay.replay(split_request([*fills, net]))["issues"], ["INCOMPLETE"])

    def test_exposure_intervals(self):
        t = [NOW + timedelta(seconds=n) for n in range(5)]
        end = t[4]

        def spans(*points, until=end):
            return [
                (i["qty"], datetime.fromisoformat(i["fromUtc"]), datetime.fromisoformat(i["toUtc"]))
                for i in replay.intervals_from_fills(list(points), until)
            ]

        for name, points, expected in (
            ("no fills", [], []),
            ("one fill per side", [(t[0], 2), (t[1], -2)], [(2, t[0], t[1])]),
            ("entry tie", [(t[0], -1), (t[0], -4), (t[1], 5)], [(-5, t[0], t[1])]),
            ("exit tie", [(t[0], 5), (t[1], -4), (t[1], -1)], [(5, t[0], t[1])]),
            ("both ties", [(t[0], -1), (t[0], -4), (t[1], 4), (t[1], 1)], [(-5, t[0], t[1])]),
            (
                "steps",
                [(t[0], 1), (t[1], 4), (t[2], -2), (t[3], -3)],
                [(1, t[0], t[1]), (5, t[1], t[2]), (3, t[2], t[3])],
            ),
            ("opened and closed at once", [(t[0], 3), (t[0], -3)], []),
            ("closed and opened at once", [(t[0], 5), (t[1], -5), (t[1], 5), (t[2], -5)], [(5, t[0], t[2])]),
            (
                "reversed at once",
                [(t[0], 5), (t[1], -5), (t[1], -2), (t[2], 2)],
                [(5, t[0], t[1]), (-2, t[1], t[2])],
            ),
            ("still open", [(t[0], 1), (t[0], 1)], [(2, t[0], end)]),
            ("opened at the sample", [(end, 1), (end, 4)], []),
            ("raised at the sample", [(t[0], 1), (end, 4)], [(1, t[0], end)]),
        ):
            with self.subTest(name):
                self.assertEqual(spans(*points), expected)
        for name, points in (
            ("entry runs back", [(t[1], 1), (t[0], 4), (t[2], -5)]),
            ("exit runs back", [(t[0], 5), (t[2], -4), (t[1], -1)]),
            ("fill after the sample", [(end + timedelta(microseconds=1), 1)]),
        ):
            with self.subTest(name), self.assertRaises(ValueError):
                spans(*points)

    def test_trade_without_duration(self):
        # Entry and exit on one provider time. No exposure to report, and no crash. Its cash stays unproven,
        # because no entry debit can have posted before the exit.
        when = ("09:00:00.300", "09:00:00.0000000")
        steps = [(*when, 2, 25000), (*when, 3, 25000), (*when, -5, 25010)]
        steps += [("09:00:00.900", f"09:00:00.400000{i}", x) for i, x in enumerate((-1, -1.5, -2.5, 100))]
        wire = self.assert_unproven(split_request(steps))
        self.assertEqual((wire["intervals"], wire["signedQty"]), ([], 0))


class ContractTests(unittest.TestCase):
    def test_source_pins_match_strategies(self):
        directories = {
            "FastEval50K": "impl_v47",
            "FastFunded50K": "impl_ff8",
            "FastEval50K_MFFU": "impl_mffu_eval_v1",
            "FastFunded50K_MFFU": "impl_mffu_funded_v1",
        }
        self.assertEqual(directories.keys(), fleet.SOURCES.keys())
        readme = (ROOT / "README.md").read_text()
        for bot, directory in directories.items():
            with self.subTest(bot=bot):
                source = (ROOT.parent / directory / f"{bot}.cs").read_bytes()
                build, digest = fleet.SOURCES[bot]
                self.assertIn(f'"{bot} {build}, module '.encode(), source)
                self.assertEqual(hashlib.sha256(source).hexdigest(), digest)
                self.assertRegex(readme, rf"\| {bot} {build} \| [^|]+ \| `{digest}` \|")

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
        with tempfile.TemporaryDirectory(dir=ROOT / "tests") as tmp:
            pwsh, env = powershell_lab(tmp)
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

    def test_risk_rollover_recovery(self):
        shortened = {fleet.day("2026-12-24"), fleet.day("2026-12-25")}
        for alias in ("lucid_e1", "mffu_e1"):
            c = profile(alias)
            w = replay.replay(request(c))
            w["tradeDate"] = "2026-12-28"
            # Opening profit reconstructed via modelProfit - dayPnl = 300 - (-500) = 800; peak stays max(50600, 50800) = 50800.
            w["record"].update(floor=-1200, confirmedProfit=305, modelProfit=300, dayPnl=-500)
            h = dict(c["history"], tradeDate="2026-12-23", peakEodEquity=50600, previousProfit=600)
            # Without established cursor continuity (default allow_rollover=False), outdated seed fails closed.
            row_no, nxt_no, probs_no = fleet.risk(c, w, h, False, shortened)
            self.assertIn("HISTORY", probs_no)
            self.assertIsNone(nxt_no)
            self.assertIsNone(row_no["drawdown"])
            # With established cursor continuity across 1 missed eligible close (Dec 23 -> Dec 28), recovery succeeds.
            row, nxt, probs = fleet.risk(c, w, h, False, shortened, allow_rollover=True)
            self.assertFalse(probs)
            self.assertEqual(row["rolledCloses"], 1)
            self.assertEqual(nxt["tradeDate"], "2026-12-28")
            self.assertEqual(nxt["previousProfit"], 800)
            self.assertEqual(nxt["peakEodEquity"], 50800)
            self.assertEqual(row["drawdown"], 495)
            # First recovery occurring at close advances to the next trading session using current confirmedProfit.
            row_c, nxt_c, probs_c = fleet.risk(c, w, h, True, shortened, allow_rollover=True)
            self.assertFalse(probs_c)
            self.assertEqual(row_c["rolledCloses"], 1)
            self.assertEqual(nxt_c["tradeDate"], "2026-12-29")
            self.assertEqual(nxt_c["previousProfit"], 305)
            self.assertEqual(nxt_c["peakEodEquity"], 50800)
            # Elevated FloorOverride does not fabricate an unproven historical equity peak.
            w_ovr = dict(w, record=dict(w["record"], floor=-500, confirmedProfit=200, modelProfit=200, dayPnl=0))
            h_ovr = dict(c["history"], tradeDate="2026-12-23", peakEodEquity=50500, previousProfit=200)
            row_o, nxt_o, probs_o = fleet.risk(c, w_ovr, h_ovr, False, shortened, allow_rollover=True)
            self.assertFalse(probs_o)
            self.assertEqual(nxt_o["peakEodEquity"], 50500)
            # Floor below peak-implied bound still fails FLOOR.
            w_bad_floor = dict(w, record=dict(w["record"], floor=-1300))
            _, _, probs_f = fleet.risk(c, w_bad_floor, h, False, shortened, allow_rollover=True)
            self.assertIn("FLOOR", probs_f)
            # Locked floor with multiple missed eligible closes (Dec 22 -> Dec 28 => missed=2) fails HISTORY.
            w_lock = dict(w, record=dict(w["record"], floor=100, confirmedProfit=1500, modelProfit=1500, dayPnl=0))
            h_multi = dict(c["history"], tradeDate="2026-12-22", peakEodEquity=50600, previousProfit=600)
            row_m, nxt_m, probs_m = fleet.risk(c, w_lock, h_multi, False, shortened, allow_rollover=True)
            self.assertIn("HISTORY", probs_m)
            self.assertIsNone(nxt_m)
            self.assertIsNone(row_m["drawdown"])
            # Future-dated history fails closed even with allow_rollover=True.
            h_future = dict(c["history"], tradeDate="2026-12-29", peakEodEquity=50600, previousProfit=600)
            _, nxt_fut, probs_fut = fleet.risk(c, w, h_future, False, shortened, allow_rollover=True)
            self.assertIn("HISTORY", probs_fut)
            self.assertIsNone(nxt_fut)
            # Exposure on any excluded intervening date (shortened or weekend, or spanning into one) fails HISTORY.
            for label_iv, t0, t1 in (
                ("shortened_day", datetime(2026, 12, 24, 9, 0, tzinfo=CT), datetime(2026, 12, 24, 9, 5, tzinfo=CT)),
                ("shortened_eve", datetime(2026, 12, 23, 17, 5, tzinfo=CT), datetime(2026, 12, 23, 17, 10, tzinfo=CT)),
                ("spanning_shortened", datetime(2026, 12, 23, 15, 55, tzinfo=CT), datetime(2026, 12, 24, 9, 5, tzinfo=CT)),
                ("weekend_day", datetime(2026, 12, 26, 10, 0, tzinfo=CT), datetime(2026, 12, 26, 10, 5, tzinfo=CT)),
            ):
                with self.subTest(alias=alias, interval=label_iv):
                    w_ex = dict(
                        w,
                        intervals=[dict(fromUtc=iso(t0.astimezone(UTC)), toUtc=iso(t1.astimezone(UTC)), qty=1)],
                    )
                    row_ex, nxt_ex, probs_ex = fleet.risk(c, w_ex, h, False, shortened, allow_rollover=True)
                    self.assertIn("HISTORY", probs_ex)
                    self.assertIsNone(nxt_ex)
                    self.assertIsNone(row_ex["drawdown"])
            # Exposure strictly on eligible Dec 23 (up to half-open 17:00 CT boundary) or current Dec 28 still recovers.
            w_ok_iv = dict(
                w,
                intervals=[
                    dict(
                        fromUtc=iso(datetime(2026, 12, 23, 14, 30, tzinfo=CT).astimezone(UTC)),
                        toUtc=iso(datetime(2026, 12, 23, 17, 0, tzinfo=CT).astimezone(UTC)),
                        qty=1,
                    ),
                    dict(
                        fromUtc=iso(datetime(2026, 12, 27, 17, 5, tzinfo=CT).astimezone(UTC)),
                        toUtc=iso(datetime(2026, 12, 28, 8, 30, tzinfo=CT).astimezone(UTC)),
                        qty=-1,
                    ),
                ],
            )
            row_ok_iv, nxt_ok_iv, probs_ok_iv = fleet.risk(c, w_ok_iv, h, False, shortened, allow_rollover=True)
            self.assertFalse(probs_ok_iv)
            self.assertEqual(row_ok_iv["rolledCloses"], 1)
            self.assertEqual(nxt_ok_iv["tradeDate"], "2026-12-28")
        # Passing Dec 23 close advances cleanly across Dec 24-25 shortened + weekend to Dec 28 with no rollover.
        c = profile("lucid_e1")
        w23 = replay.replay(request(c))
        w23["tradeDate"] = "2026-12-23"
        w23["record"].update(floor=-1600, confirmedProfit=400, modelProfit=400, dayPnl=0)
        h23 = dict(c["history"], tradeDate="2026-12-23", peakEodEquity=50400, previousProfit=400)
        row23, nxt23, probs23 = fleet.risk(c, w23, h23, True, shortened, allow_rollover=True)
        self.assertFalse(probs23)
        self.assertNotIn("rolledCloses", row23)
        self.assertEqual(nxt23["tradeDate"], "2026-12-28")
        # Funded accounts keep HISTORY failure even on 1 missed close.
        cf = profile("lucid_f1")
        wf = replay.replay(request(cf))
        wf["tradeDate"] = "2026-12-28"
        hf = dict(cf["history"], tradeDate="2026-12-23", peakEodEquity=51000, previousProfit=1000)
        row_fd, nxt_fd, probs_fd = fleet.risk(cf, wf, hf, False, shortened, allow_rollover=True)
        self.assertIn("HISTORY", probs_fd)
        self.assertIsNone(nxt_fd)
        self.assertIsNone(row_fd["drawdown"])


class FleetFixture(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory(dir=ROOT / "tests")
        self.addCleanup(td.cleanup)
        self.lab = Path(td.name)
        self.config = self.lab / "config"
        self.state = self.lab / "state"
        self.pulse_path = self.lab / "state_pulse/pulse.json"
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
cmd = sys.argv[-1]
host = sys.argv[-2].split("@", 1)[1]
with (root/"calls").open("a") as f:
    print(cmd,file=f)
assert "BatchMode=yes" in sys.argv and "StrictHostKeyChecking=yes" in sys.argv
assert "ClearAllForwardings=yes" in sys.argv and "PasswordAuthentication=no" in sys.argv
assert sys.argv[-2].startswith("fleetwatch_ro@")
if os.environ.get("HANG"): time.sleep(10)
if cmd == "verify":
    rc = int(os.environ.get("VERIFY_RC", "0"))
    if rc:
        sys.exit(rc)
    hp = root / f"verify_{host}"
    print((hp if hp.exists() else root / "verify").read_text())
else:
    alias = cmd.split()[1]
    rc_key = f"STATE_RC_{alias.upper()}"
    rc = int(os.environ.get(rc_key, os.environ.get("STATE_RC", "0")))
    if rc:
        sys.exit(rc)
    raw = os.environ.get(f"RAW_WIRE_{alias.upper()}", os.environ.get("RAW_WIRE"))
    if raw is not None:
        sys.stdout.write(raw)
    else:
        ap = root / f"wire_{alias}"
        print((ap if ap.exists() else root / "wire").read_text())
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
        self.env.pop("FLEET_PULSE_STATE_DIR", None)
        self.env.pop("FLEET_ALERT_SLOTS", None)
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
if os.environ.get("RAISE_VALIDATE_STATE"):
    def _boom(*_a, **_kw):
        raise RuntimeError("boom")
    f.validate_state = _boom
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

    def pulse_state(self):
        return fleet.decode(fleet.read(self.pulse_path))


class TransportTests(FleetFixture):
    def test_morning_record_precedes_wake_and_manual_cache_failure_supersedes_ok(self):
        self.put(
            self.lab / "wake",
            """#!/bin/bash
if flock -n "$FLEET_CONFIG_DIR" true; then exit 1; fi
cat "$FLEET_STATE_DIR"_pulse/pulse.json >"$(dirname "$0")/wakes"
""",
            0o700,
        )
        with patch.dict(os.environ, self.env), fleet.pulse_state("2026-12-18") as previous:
            previous.update(morning_alerted=True, aliases={"lucid_e1": {"incident": True}})
        self.assertFalse(self.state.exists())
        fleet.private(self.pulse_path.parent, True)
        fleet.private(self.pulse_path.with_name("pulse.lock"))
        self.assertEqual(self.check_slot("morning", now=MORNING), "FLEET OK morning 1/1 CLEAR")
        self.assertIn("lucid_e1", json.loads((self.state / "enrollments.json").read_text()))
        self.assertFalse(list(self.state.rglob("pulse.json")))
        self.assertEqual(self.wakes.read_bytes(), self.pulse_path.read_bytes())
        saved = self.pulse_state()
        self.assertEqual((saved["date"], saved["morning_status"]), (DAY, "OK"))
        self.assertEqual(fleet.utc(saved["recorded_utc"]), MORNING)
        self.assertIs(saved["morning_alerted"], False)
        self.assertEqual(saved["aliases"], {})
        self.env.pop("FLEET_WAKE_BIN")
        self.put(next(self.state.rglob("state.json")), "{}")
        later = MORNING + timedelta(minutes=5)
        lock = os.open(self.config, os.O_DIRECTORY)
        try:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.assertEqual(self.check_slot("morning", now=later, rc=75), "")
            self.assertEqual(self.pulse_state(), saved)
        finally:
            os.close(lock)
        self.assertIn("ATTENTION morning CACHE", self.check_slot("morning", now=later, rc=1))
        self.assertEqual(self.pulse_state()["morning_status"], "ATTENTION")
        self.assertEqual(fleet.utc(self.pulse_state()["recorded_utc"]), later)

    def test_manual_config_failure_and_morning_alert_reset(self):
        self.pulse_path = self.lab / "alternate/pulse.json"
        self.env["FLEET_PULSE_STATE_DIR"] = str(self.pulse_path.parent)
        self.check_slot("morning", now=MORNING)
        self.env.pop("FLEET_WAKE_BIN")
        self.env_path.chmod(0o644)
        self.assertIn("ATTENTION morning PERMISSIONS", self.check_slot("morning", now=NOW, rc=1))
        saved = self.pulse_state()
        self.assertEqual(saved["morning_status"], "ATTENTION")
        self.assertIs(saved["morning_alerted"], False)
        aliases = {"lucid_e1": {"incident": True}}
        fleet.atomic(self.pulse_path, dict(saved, morning_alerted=True, aliases=aliases))
        self.check_slot("morning", now=NOW + timedelta(minutes=1), rc=1)
        self.assertIs(self.pulse_state()["morning_alerted"], True)
        self.env_path.chmod(0o600)
        self.check_slot("morning", now=NOW + timedelta(minutes=2), offset=8)
        self.assertEqual(self.pulse_state()["morning_status"], "OK")
        self.env_path.unlink()
        self.check_slot("morning", now=MORNING.replace(hour=23), sample=request(), rc=1)
        self.assertEqual(self.pulse_state()["date"], DAY)
        self.assertIs(self.pulse_state()["morning_alerted"], False)
        self.assertEqual(self.pulse_state()["aliases"], aliases)
        self.check_slot("morning", now=MORNING + timedelta(days=1), sample=request(), rc=1)
        self.assertEqual(self.pulse_state()["date"], "2026-12-22")
        self.assertEqual(self.pulse_state()["aliases"], {})

    def test_off_until_is_optional_and_canonical(self):
        path = self.config / "fleet.json"
        roster = json.loads(path.read_text())
        self.assertIsNone(fleet.read_registry(self.config)[-1])
        for value in (None, DAY):
            self.put(path, json.dumps(dict(roster, off_until=value)))
            self.assertEqual(fleet.read_registry(self.config)[-1], value)
            self.assertIn("lucid_e1", fleet.load_roster(self.config)[0])
        for value in ("", "20261221", "2026-12-32", DAY + "T00:00", True, [], {}):
            with self.subTest(value=value), self.assertRaisesRegex(fleet.Invalid, "^ROSTER$"):
                self.put(path, json.dumps(dict(roster, off_until=value)))
                fleet.load_roster(self.config)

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

    def test_split_fill_day_passes_the_close(self):
        msg = self.check_slot("close", sample=split_request(LIVE_SPLIT, self.c))
        self.assertEqual(msg, "FLEET OK close 1/1 CLEAR")
        summary = json.loads(next(self.state.rglob("summary.json")).read_text())
        self.assertTrue(summary["healthy"])
        self.assertEqual(summary["totals"]["confirmedProfit"], 835)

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

    @staticmethod
    def _dated_sample(c, session_day, now, prior_log=None, rollover_from=None, run_id=RID,
                      confirmed=0.0, model=0.0, day_pnl=0.0, floor=-2000.0, held=False,
                      extra_lines=(), pending_cash=False, prev_confirmed=None, prev_model=None):
        d = request(c, now=now)
        start_day = rollover_from or session_day
        if prior_log is None:
            log = d["log"].replace(DAY, start_day).replace(RID, run_id)
            if pending_cash:
                rows = log.splitlines(True)
                rows[5] = rows[5][:24] + "waiting for account cash\n"
                rows[6] = rows[6].replace("status trading", "status waiting for confirmed cash")
                log = "".join(rows)
        else:
            log = prior_log
        if rollover_from is not None:
            t_roll = datetime.fromisoformat(f"{session_day}T08:00:00").replace(tzinfo=CT)
            ts = t_roll.strftime("%Y-%m-%d %H:%M:%S.000")
            p_model = round(model - day_pnl, 2) if prev_model is None else round(prev_model, 2)
            p_cash = round(confirmed, 2) if prev_confirmed is None else round(prev_confirmed, 2)
            p_room = round(min(p_cash, p_model) - floor, 2)
            log += (
                f"{ts} prior confirmed close {rollover_from} profit {p_cash:.2f}\n"
                f"{ts} session {session_day}, confirmed cash {50000 + p_cash:.2f}, "
                f"model {p_model:.2f}, floor {floor:.2f}, room {p_room:.2f}, "
                f"daily 0.00, status trading\n"
            )
            if extra_lines:
                for ln in extra_lines:
                    log += ln
        elif extra_lines:
            for ln in extra_lines:
                log += ln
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
                            held=held,
                            manualHold=False,
                            stateOk=True,
                            validated=True,
                            recoveryRequired=False,
                            run=run_id,
                        )
                    ),
                )
            )
        rec = dict(
            format=9,
            account=ACCOUNT,
            mode="evaluation",
            FundedVersion=10,
            start=50000,
            floor=floor,
            status="",
            lastEod=session_day,
            confirmedProfit=confirmed,
            confirmedDate=session_day,
            modelProfit=model,
            modelDate=session_day,
            dayPnl=day_pnl,
            dayPnlDate=session_day,
            recoveryRequired=0,
            pendingSignal="",
            pendingDate="",
        )
        d["samples"] = samples
        d["log"] = log
        d["record"] = text_fields(rec)
        return d

    @staticmethod
    def _trade_lines(day_str, t_entry, sig, seq_start, cash_start, model_start, day_start,
                     exit_price=25010.0, turn=1.0, fee_debit=0.50, fee_comm=0.0, tag="01",
                     floor=-2000.0, net_settlement=False):
        lines = []

        def note(ts, msg):
            lines.append(ts.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3] + " " + msg + "\n")

        t = t_entry
        gross = round((exit_price - 25000.0) * 2.0, 2)
        modeled_net = round(gross - 2.0, 2)
        model_end = round(model_start + modeled_net, 2)
        day_end = round(day_start + modeled_net, 2)
        real_net = round(gross - turn, 2)
        real_profit_end = round((cash_start - 50000.0) + real_net, 2)
        room = round(min(cash_start - 50000.0, model_start) - floor, 2)
        note(t, f"recovery marker installed for {sig}, entry cutoff CT {day_str}T10:30:00")
        note(
            t,
            f"submitting open entry {sig} side 1 qty 1 stop 200 target 200 ticks, CT deadline {day_str}T11:15:00, "
            f"cash {cash_start:.2f}, model {model_start:.2f}, room {room:.2f}",
        )
        note(t, f"entry return {sig} SYNTHORDER{tag}")
        note(
            t,
            f"order SYNTHORDER{tag} {sig} () Buy Filled qty 1 filled 1 stop 0 limit 0 error NoError provider OCO  at {iso(t)}",
        )
        note(
            t,
            f"execution EXE{tag}A order SYNTHORDER{tag} {sig} Buy qty 1 price 25000 signal  at {iso(t)} commission {fee_comm}",
        )
        note(t, "signed strategy 1, PositionAccount 1, account row 1, ledger 1, other exposure False: agree")
        sl = f"order STOP{tag} Stop loss ({sig}) Sell "
        tp = f"order TARGET{tag} Profit target ({sig}) Sell "
        note(t, sl + f"Working qty 1 filled 0 stop 24925 limit 0 error NoError  OCO EXE{tag}A at {iso(t)}")
        note(t, tp + f"Working qty 1 filled 0 stop 0 limit 25076 error NoError  OCO EXE{tag}A at {iso(t)}")
        seq, cash = seq_start, cash_start

        def post(ms, amount):
            nonlocal seq, cash
            ts = t + timedelta(milliseconds=ms)
            seq += 1
            cash = round(cash + amount, 2)
            note(ts, f"USD CashValue #{seq} {cash:.2f} UTC {iso(ts)}")

        if fee_debit:
            post(500, -fee_debit)
        t += timedelta(minutes=5)
        closer_is_tp = exit_price >= 25000.0
        if closer_is_tp:
            note(t, sl + f"Cancelled qty 1 filled 0 stop 24925 limit 0 error NoError  OCO EXE{tag}A at {iso(t)}")
            note(t, tp + f"Filled qty 1 filled 1 stop 0 limit 25076 error NoError  OCO EXE{tag}A at {iso(t)}")
            exit_oid, exit_name = f"TARGET{tag}", "Profit target"
        else:
            note(t, tp + f"Cancelled qty 1 filled 0 stop 0 limit 25076 error NoError  OCO EXE{tag}A at {iso(t)}")
            note(t, sl + f"Filled qty 1 filled 1 stop 24925 limit 0 error NoError  OCO EXE{tag}A at {iso(t)}")
            exit_oid, exit_name = f"STOP{tag}", "Stop loss"
        note(
            t,
            f"execution EXE{tag}B order {exit_oid} {exit_name} Sell qty 1 price {exit_price:g} signal {sig} at {iso(t)} commission {fee_comm}",
        )
        note(t, f"applied EXE{tag}B on {day_str}, entry qty 1, closed 1, remaining 0")
        note(t, FLAT)
        note(
            t,
            f"cash expected {cash_start + real_net:.2f} from {cash_start:.2f}, gross {gross:.2f}, "
            f"modeled net {modeled_net:.2f}, execution fees {fee_comm * 2}, execution sequence {seq}",
        )
        note(
            t,
            f"closed long 1 micros, 25000 -> {exit_price:g} ({exit_name}), model {model_end:.2f}, daily {day_end:.2f} on {day_str}",
        )
        if net_settlement:
            post(502, real_net)
        else:
            if fee_debit:
                post(500, -(turn - fee_debit))
            post(502, gross)
        t += timedelta(seconds=1)
        note(t, f"cash observed {cash:.2f}, update {cash:.2f} sequence {seq}, pre-trade sequence {seq_start}")
        note(
            t,
            f"cash confirmed {cash:.2f}, real profit {real_profit_end:.2f}, model {model_end:.2f}, "
            f"sizing {min(model_end, real_profit_end):.2f}",
        )
        note(t, f"retired {sig}, flat and cleaned up, recovery marker cleared, status trading")
        return lines, seq, cash, model_end, day_end

    def test_single_close_rollover_and_outdated_seed_boundaries(self):
        shortened = ["2026-12-24", "2026-12-25"]
        self.c["history"]["tradeDate"] = "2026-12-23"
        self.put(
            self.config / "fleet.json",
            json.dumps(
                dict(
                    schema=2,
                    shortened=shortened,
                    accounts={"lucid_e1": {k: self.c[k] for k in ("host", "binding", "history")}},
                )
            ),
        )
        self.put(self.env_path, self.env_path.read_text().replace("TIMEOUT=30", "TIMEOUT=1"))
        t23_mid = datetime(2026, 12, 23, 14, 35, tzinfo=CT).astimezone(UTC)
        t23_close = datetime(2026, 12, 23, 15, 6, tzinfo=CT).astimezone(UTC)
        t28_morn = datetime(2026, 12, 28, 8, 31, tzinfo=CT).astimezone(UTC)
        t28_mid = datetime(2026, 12, 28, 14, 35, tzinfo=CT).astimezone(UTC)
        t28_close = datetime(2026, 12, 28, 15, 6, tzinfo=CT).astimezone(UTC)

        # 1. Establish a healthy saved cursor on Dec 23 midday.
        d23 = self._dated_sample(self.c, "2026-12-23", t23_mid)
        self.assertEqual(self.check_slot("midday", now=t23_mid, sample=d23), "FLEET OK midday 1/1 CLEAR")
        n23 = len(d23["log"].splitlines())
        # 2. Transient failed close (TIMEOUT) leaves saved cursor on 2026-12-23.
        self.assertIn("TIMEOUT", self.check_slot("close", now=t23_close, sample=d23, offset=n23, HANG="1", rc=1))
        saved_after_fail = json.loads(next(self.state.rglob("state.json")).read_text())
        self.assertEqual(saved_after_fail["history"]["tradeDate"], "2026-12-23")
        # 3. Clean continuous next-session morning (same runTag, continuous log prefix) recovers with ROLLED(1).
        d28_m = self._dated_sample(
            self.c, "2026-12-28", t28_morn, prior_log=d23["log"], rollover_from="2026-12-23"
        )
        msg = self.check_slot("morning", now=t28_morn, sample=d28_m, offset=n23)
        self.assertEqual(msg, "FLEET OK morning 1/1 CLEAR lucid_e1:ROLLED(1)")
        sum28 = json.loads(sorted(self.state.rglob("summary.json"))[-1].read_text())
        self.assertTrue(sum28["healthy"])
        self.assertEqual(sum28["accounts"]["lucid_e1"]["rolledCloses"], 1)
        self.assertEqual(sum28["notices"], {"lucid_e1": ["ROLLED(1)"]})
        saved28 = json.loads(next(self.state.rglob("state.json")).read_text())
        idx28 = json.loads((self.state / "enrollments.json").read_text())
        self.assertEqual(saved28["history"]["tradeDate"], "2026-12-28")
        self.assertEqual(idx28["lucid_e1"], saved28)
        n28 = len(d28_m["log"].splitlines())
        # 4. Subsequent Dec 28 midday & close pass cleanly with no duplicate ROLLED notice and advance to Dec 29.
        d28_mid = self._dated_sample(self.c, "2026-12-28", t28_mid, prior_log=d28_m["log"])
        self.assertEqual(self.check_slot("midday", now=t28_mid, sample=d28_mid, offset=n28), "FLEET OK midday 1/1 CLEAR")
        d28_cl = self._dated_sample(self.c, "2026-12-28", t28_close, prior_log=d28_m["log"])
        self.assertEqual(self.check_slot("close", now=t28_close, sample=d28_cl, offset=n28), "FLEET OK close 1/1 CLEAR")
        self.assertEqual(json.loads(next(self.state.rglob("state.json")).read_text())["history"]["tradeDate"], "2026-12-29")

        # 5. Blocked conditions (HOLD, FLOOR, BREACH, RESTART) each fail cleanly with ONLY their target fault and suppress ROLLED.
        fl_lines, _, fl_cash, _, _ = self._trade_lines(
            "2026-12-23",
            datetime(2026, 12, 23, 14, 40, tzinfo=CT),
            "FPL1_" + "5" * 32,
            0,
            50000.0,
            0.0,
            0.0,
            exit_price=25076.0,
            turn=1.0,
            fee_debit=0.50,
            fee_comm=0.0,
            tag="05",
            floor=-2000.0,
        )
        for label_case, expect_code in (("HOLD", "HOLD"), ("FLOOR", "FLOOR"), ("BREACH", "BREACH"), ("RESTART", "RESTART")):
            with self.subTest(case=label_case):
                shutil.rmtree(self.state)
                self.assertEqual(self.check_slot("midday", now=t23_mid, sample=d23), "FLEET OK midday 1/1 CLEAR")
                extra_env = {}
                if label_case == "RESTART":
                    d_bad = self._dated_sample(self.c, "2026-12-28", t28_morn, run_id="9" * 32)
                elif label_case == "FLOOR":
                    # Clean Dec 23 win (+151 cash) implies floor >= -1849; wire under-reporting floor=-1900 triggers ONLY risk() FLOOR.
                    d_bad = self._dated_sample(
                        self.c,
                        "2026-12-28",
                        t28_morn,
                        prior_log=d23["log"] + "".join(fl_lines),
                        rollover_from="2026-12-23",
                        confirmed=151.0,
                        model=151.0,
                        day_pnl=0.0,
                        floor=-1849.0,
                        prev_confirmed=151.0,
                        prev_model=151.0,
                    )
                    w_fl = replay.replay(dict(d_bad, since=n23))
                    self.assertEqual(w_fl["issues"], [])
                    w_fl["record"]["floor"] = -1900.0
                    extra_env["RAW_WIRE"] = json.dumps(w_fl)
                elif label_case == "HOLD":
                    d_bad = self._dated_sample(
                        self.c, "2026-12-28", t28_morn, prior_log=d23["log"], rollover_from="2026-12-23", held=True
                    )
                else:
                    d_bad = self._dated_sample(
                        self.c, "2026-12-28", t28_morn, prior_log=d23["log"], rollover_from="2026-12-23"
                    )
                    w_br = replay.replay(dict(d_bad, since=n23))
                    self.assertEqual(w_br["issues"], [])
                    w_br["record"].update(confirmedProfit=-2000.0, modelProfit=-2000.0)
                    extra_env["RAW_WIRE"] = json.dumps(w_br)
                before_bad = set(self.state.rglob("summary.json"))
                bad_msg = self.check_slot("morning", now=t28_morn, sample=d_bad, offset=n23, rc=1, **extra_env)
                bad_sum = json.loads(next(iter(set(self.state.rglob("summary.json")) - before_bad)).read_text())
                self.assertEqual(bad_sum["problems"], {"lucid_e1": [expect_code]})
                self.assertNotIn("ROLLED", bad_msg)
                self.assertEqual(
                    json.loads(next(self.state.rglob("state.json")).read_text())["history"]["tradeDate"],
                    "2026-12-23",
                )

        # 6. Persistent replay failure (exact FEE,INCOMPLETE in continuous log) retains ATTENTION & suppresses ROLLED.
        shutil.rmtree(self.state)
        self.assertEqual(self.check_slot("midday", now=t23_mid, sample=d23), "FLEET OK midday 1/1 CLEAR")
        fee_lines, _, _, _, _ = self._trade_lines(
            "2026-12-23",
            datetime(2026, 12, 23, 14, 40, tzinfo=CT),
            "FPL1_" + "2" * 32,
            0,
            50000.0,
            0.0,
            0.0,
            exit_price=25010.0,
            turn=1.0,
            fee_debit=0.50,
            fee_comm=0.0,
            tag="02",
            floor=-2000.0,
        )
        # Mismatching closer label keeps cash settlement clean (no CASH) while flagging INCOMPLETE -> measuredFee=None -> FEE,INCOMPLETE.
        fee_lines = [ln.replace("(Profit target), model", "(Stop loss), model") for ln in fee_lines]
        d23_bad = self._dated_sample(
            self.c,
            "2026-12-23",
            t23_close,
            prior_log=d23["log"],
            confirmed=19.0,
            model=18.0,
            day_pnl=18.0,
            extra_lines=fee_lines,
        )
        before_fee_cl = set(self.state.rglob("summary.json"))
        self.check_slot("close", now=t23_close, sample=d23_bad, offset=n23, rc=1)
        cl_sum = json.loads(next(iter(set(self.state.rglob("summary.json")) - before_fee_cl)).read_text())
        self.assertEqual(cl_sum["problems"], {"lucid_e1": ["FEE", "INCOMPLETE"]})
        d28_persist = self._dated_sample(
            self.c,
            "2026-12-28",
            t28_morn,
            prior_log=d23_bad["log"],
            rollover_from="2026-12-23",
            confirmed=19.0,
            model=19.0,
            day_pnl=0.0,
            floor=-1981.0,
            prev_confirmed=19.0,
            prev_model=19.0,
        )
        before_fee_m = set(self.state.rglob("summary.json"))
        p_msg = self.check_slot("morning", now=t28_morn, sample=d28_persist, offset=n23, rc=1)
        p_sum = json.loads(next(iter(set(self.state.rglob("summary.json")) - before_fee_m)).read_text())
        self.assertEqual(p_sum["problems"], {"lucid_e1": ["FEE", "INCOMPLETE"]})
        self.assertNotIn("ROLLED", p_msg)
        self.assertEqual(
            json.loads(next(self.state.rglob("state.json")).read_text())["history"]["tradeDate"], "2026-12-23"
        )

        # 7. Calendar mismatch: clean validated replay showing trading on excluded shortened 2026-12-24 rejects rollover with SOLE fault HISTORY.
        shutil.rmtree(self.state)
        self.assertEqual(self.check_slot("midday", now=t23_mid, sample=d23), "FLEET OK midday 1/1 CLEAR")
        t23_win_lines, seq23, cash23, _, _ = self._trade_lines(
            "2026-12-23",
            datetime(2026, 12, 23, 14, 40, tzinfo=CT),
            "FPL1_" + "3" * 32,
            0,
            50000.0,
            0.0,
            0.0,
            exit_price=25076.0,
            turn=1.0,
            fee_debit=0.50,
            fee_comm=0.0,
            tag="03",
            floor=-2000.0,
        )
        t24_loss_lines, _, cash24, model24, _ = self._trade_lines(
            "2026-12-24",
            datetime(2026, 12, 24, 9, 0, tzinfo=CT),
            "FPL1_" + "4" * 32,
            seq23,
            cash23,
            151.0,
            0.0,
            exit_price=24925.0,
            turn=1.0,
            fee_debit=0.50,
            fee_comm=0.0,
            tag="04",
            floor=-1849.0,
        )
        d24_roll = self._dated_sample(
            self.c,
            "2026-12-24",
            datetime(2026, 12, 24, 9, 10, tzinfo=CT).astimezone(UTC),
            prior_log=d23["log"] + "".join(t23_win_lines),
            rollover_from="2026-12-23",
            confirmed=round(cash24 - 50000.0, 2),
            model=model24,
            day_pnl=round(model24 - 151.0, 2),
            floor=-1849.0,
            extra_lines=t24_loss_lines,
            prev_confirmed=151.0,
            prev_model=151.0,
        )
        d28_excl = self._dated_sample(
            self.c,
            "2026-12-28",
            t28_morn,
            prior_log=d24_roll["log"],
            rollover_from="2026-12-24",
            confirmed=0.0,
            model=0.0,
            day_pnl=0.0,
            floor=-1849.0,
            prev_confirmed=0.0,
            prev_model=0.0,
        )
        self.assertEqual(replay.replay(dict(d28_excl, since=n23))["issues"], [])
        before_excl = set(self.state.rglob("summary.json"))
        excl_msg = self.check_slot("morning", now=t28_morn, sample=d28_excl, offset=n23, rc=1)
        self.assertEqual(excl_msg, "FLEET ATTENTION morning 1/1 CLEAR lucid_e1=HISTORY")
        excl_sum = json.loads(next(iter(set(self.state.rglob("summary.json")) - before_excl)).read_text())
        self.assertEqual(excl_sum["problems"], {"lucid_e1": ["HISTORY"]})
        self.assertIsNone(excl_sum["accounts"]["lucid_e1"]["drawdown"])
        self.assertEqual(
            json.loads(next(self.state.rglob("state.json")).read_text())["history"]["tradeDate"], "2026-12-23"
        )

        # 8. Outdated seed WITHOUT a saved cursor (initial PENDING_CASH + next-session changed run) MUST fail HISTORY!
        shutil.rmtree(self.state)
        d23_pend = self._dated_sample(self.c, "2026-12-23", t23_close, pending_cash=True)
        self.assertIn("PENDING_CASH", self.check_slot("close", now=t23_close, sample=d23_pend, rc=1))
        self.assertFalse(list(self.state.rglob("state.json")))
        d28_newrun = self._dated_sample(self.c, "2026-12-28", t28_morn, run_id="8" * 32)
        h_msg = self.check_slot("morning", now=t28_morn, sample=d28_newrun, rc=1)
        self.assertIn("HISTORY", h_msg)
        self.assertNotIn("ROLLED", h_msg)
        self.assertFalse(list(self.state.rglob("state.json")))
        sum_no_cur = json.loads(sorted(self.state.rglob("summary.json"))[-1].read_text())
        self.assertIsNone(sum_no_cur["accounts"]["lucid_e1"]["drawdown"])
        # Reconciling fleet.json seed to 2026-12-28 then passes cleanly.
        self.c["history"]["tradeDate"] = "2026-12-28"
        self.put(
            self.config / "fleet.json",
            json.dumps(
                dict(
                    schema=2,
                    shortened=shortened,
                    accounts={"lucid_e1": {k: self.c[k] for k in ("host", "binding", "history")}},
                )
            ),
        )
        self.assertEqual(self.check_slot("morning", now=t28_morn, sample=d28_newrun), "FLEET OK morning 1/1 CLEAR")

    def test_shortened_sessions_remote_errors_and_telemetry_consumer(self):
        shortened = ["2026-12-24", "2026-12-25"]
        self.c["history"]["tradeDate"] = "2026-12-23"
        self.put(
            self.config / "fleet.json",
            json.dumps(
                dict(
                    schema=2,
                    shortened=shortened,
                    accounts={"lucid_e1": {k: self.c[k] for k in ("host", "binding", "history")}},
                )
            ),
        )
        t23_mid = datetime(2026, 12, 23, 14, 35, tzinfo=CT).astimezone(UTC)
        d23 = self._dated_sample(self.c, "2026-12-23", t23_mid)
        self.assertEqual(self.check_slot("midday", now=t23_mid, sample=d23), "FLEET OK midday 1/1 CLEAR")
        cursor_before = next(self.state.rglob("state.json")).read_bytes()

        # 1. Eight consecutive shortened-date polls (Dec 24 & Dec 25) with verify=0, state=1 (empty stdout)
        # report ATTENTION + UNKNOWN + REMOTE_STATE + PLANNED_OFF_UNVERIFIED without altering cursor.
        slots = (("morning", 8, 31), ("open", 11, 20), ("midday", 14, 35), ("close", 15, 6))
        shortened_summary_path = None
        for d_num in (24, 25):
            for slot, h, m in slots:
                now = datetime(2026, 12, d_num, h, m, tzinfo=CT).astimezone(UTC)
                msg = self.check_slot(slot, now=now, sample=d23, rc=1, STATE_RC="1")
                expected = f"FLEET ATTENTION {slot} 0/1 UNKNOWN lucid_e1=REMOTE_STATE lucid_e1:PLANNED_OFF_UNVERIFIED"
                if d_num == 24 and slot == "morning":
                    expected += " SHORTENED_TOMORROW OWNER_SHUTDOWN_BEFORE_REOPEN"
                self.assertEqual(msg, expected)
                shortened_summary_path = sorted(self.state.rglob("summary.json"))[-1]
        self.assertEqual(next(self.state.rglob("state.json")).read_bytes(), cursor_before)

        # 2. Transient holiday transport/verify/wire/local-state failures never emit PLANNED_OFF_UNVERIFIED, and next poll stays independent.
        t24_open = datetime(2026, 12, 24, 11, 20, tzinfo=CT).astimezone(UTC)
        for label_err, env_extra, expect_err in (
            ("SSH_255", dict(STATE_RC="255"), "lucid_e1=SSH"),
            ("VERIFY_1", dict(VERIFY_RC="1"), "lucid_e1=VERIFY"),
            ("WIRE_BAD_JSON", dict(RAW_WIRE="{broken"), "lucid_e1=WIRE"),
            ("WIRE_DUP_KEY", dict(RAW_WIRE='{"a":1,"a":2}'), "lucid_e1=WIRE"),
            ("LOCAL_STATE_EXC", dict(RAISE_VALIDATE_STATE="1"), "lucid_e1=STATE"),
        ):
            with self.subTest(err=label_err):
                em = self.check_slot("open", now=t24_open, sample=d23, rc=1, **env_extra)
                self.assertIn(expect_err, em)
                self.assertNotIn("PLANNED_OFF_UNVERIFIED", em)
        # Immediately following poll recovers its independent REMOTE_STATE + PLANNED_OFF_UNVERIFIED diagnostic.
        self.assertIn(
            "lucid_e1:PLANNED_OFF_UNVERIFIED",
            self.check_slot("open", now=t24_open, sample=d23, rc=1, STATE_RC="1"),
        )

        # 3. Running strategy on a shortened date fails with SHORTENED and never advances cursor.
        d24_run = self._dated_sample(self.c, "2026-12-24", t24_open, prior_log=d23["log"], rollover_from="2026-12-23")
        run_msg = self.check_slot("open", now=t24_open, sample=d24_run, offset=len(d23["log"].splitlines()), rc=1)
        self.assertIn("SHORTENED", run_msg)
        self.assertNotIn("ROLLED", run_msg)
        self.assertEqual(next(self.state.rglob("state.json")).read_bytes(), cursor_before)

        # 4. Mixed 2-alias roster on Dec 24 preserves full expected coverage (1/2 UNKNOWN) and aggregate completeness.
        c2 = profile("boxcar_e1")
        c2.update(host="chi2", binding="d" * 32)
        c2["history"]["tradeDate"] = "2026-12-24"
        c2["profileSha256"] = fleet.profile_hash(c2)
        env2 = fleet.parse_env(self.env_path)
        env2.update(
            HOST_ID="chi2",
            FIRM="boxcar",
            FEED="rithmic",
            BINDING=c2["binding"],
            LIVE_SSH_HOST="chi2.invalid",
            LIVE_EXPECTED_BUILD=c2["build"],
            LIVE_EXPECTED_SOURCE_SHA256=c2["sourceSha256"],
        )
        self.put(self.config / "fleet.d/boxcar_e1.env", text_fields(env2))
        self.put(
            self.config / "fleet.json",
            json.dumps(
                dict(
                    schema=2,
                    shortened=shortened,
                    accounts={
                        "lucid_e1": {k: self.c[k] for k in ("host", "binding", "history")},
                        "boxcar_e1": {k: c2[k] for k in ("host", "binding", "history")},
                    },
                )
            ),
        )
        self.put(self.lab / "verify_chi2.invalid", json.dumps(verification(c2)))
        d24_lucid = self._dated_sample(self.c, "2026-12-24", t24_open, prior_log=d23["log"], rollover_from="2026-12-23")
        d24_lucid["since"] = len(d23["log"].splitlines())
        self.put(self.lab / "wire_lucid_e1", json.dumps(replay.replay(d24_lucid)))
        before_mix = set(self.state.rglob("summary.json"))
        mix_msg = self.check_slot("open", now=t24_open + timedelta(seconds=1), sample=d24_lucid, rc=1, STATE_RC_BOXCAR_E1="1")
        self.assertEqual(
            mix_msg,
            "FLEET ATTENTION open 1/2 UNKNOWN boxcar_e1=REMOTE_STATE lucid_e1=SHORTENED boxcar_e1:PLANNED_OFF_UNVERIFIED",
        )
        mix_path = next(iter(set(self.state.rglob("summary.json")) - before_mix))
        mix_sum = json.loads(mix_path.read_text())
        self.assertEqual((mix_sum["coverage"], mix_sum["expected"], mix_sum["hedge"]), (1, 2, "UNKNOWN"))
        self.assertIsNone(mix_sum["totals"]["drawdown"])
        # Evidence mode leaves cache and wakes untouched even on a shortened date.
        wakes_before = self.wakes.read_text()
        state_before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in self.state.rglob("*") if p.is_file()}
        d24_ev = self._dated_sample(self.c, "2026-12-24", t24_open + timedelta(seconds=2), prior_log=d23["log"], rollover_from="2026-12-23")
        self.put(self.lab / "wire_lucid_e1", json.dumps(replay.replay(d24_ev)))
        ev_json = json.loads(self.check_slot("evidence", "lucid_e1", now=t24_open + timedelta(seconds=2), sample=d24_ev))
        self.assertEqual(ev_json["alias"], "lucid_e1")
        self.assertEqual(self.wakes.read_text(), wakes_before)
        self.assertEqual(
            {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in self.state.rglob("*") if p.is_file()},
            state_before,
        )

        # 5. Embedded telemetry consumer test: feed real recovered ROLLED(1) and shortened REMOTE_STATE summaries
        # through bot/impl_telemetry/{schema,store,drift_audit}.py using an isolated temporary SQLite DB.
        tel_dir = ROOT.parent / "impl_telemetry"
        if not tel_dir.is_dir():
            self.skipTest("impl_telemetry sibling not present")
        # Generate a recovered ROLLED(1) summary on single-alias roster first.
        (self.config / "fleet.d/boxcar_e1.env").unlink()
        (self.lab / "wire_lucid_e1").unlink()
        self.put(
            self.config / "fleet.json",
            json.dumps(
                dict(
                    schema=2,
                    shortened=shortened,
                    accounts={"lucid_e1": {k: self.c[k] for k in ("host", "binding", "history")}},
                )
            ),
        )
        t28_morn = datetime(2026, 12, 28, 8, 31, tzinfo=CT).astimezone(UTC)
        d28_m = self._dated_sample(self.c, "2026-12-28", t28_morn, prior_log=d23["log"], rollover_from="2026-12-23")
        self.assertEqual(
            self.check_slot("morning", now=t28_morn, sample=d28_m, offset=len(d23["log"].splitlines())),
            "FLEET OK morning 1/1 CLEAR lucid_e1:ROLLED(1)",
        )
        rolled_summary_path = sorted(self.state.rglob("summary.json"))[-1]

        sys.path.insert(0, str(tel_dir))
        try:
            import drift_audit as da  # noqa: E402
            import schema as tel_schema  # noqa: E402
            import store as tel_store  # noqa: E402

            rolled_data = json.loads(rolled_summary_path.read_text())
            short_data = json.loads(shortened_summary_path.read_text())
            with tempfile.TemporaryDirectory(dir=ROOT / "tests") as ttmp:
                with patch.dict(os.environ, {"ATS_TELEMETRY_DIR": ttmp}):
                    db = tel_store.connect()
                    try:
                        with db:
                            r_events = list(tel_schema.snapshots(rolled_data, "fleet", {}, rolled_data["checkedUtc"]))
                            s_events = list(tel_schema.snapshots(short_data, "fleet", {}, short_data["checkedUtc"]))
                            for ev in r_events + s_events:
                                tel_store.insert(db, ev)
                        rows = db.execute(
                            "SELECT trading_date, alias, bot, build, max_micros, status FROM ops_health ORDER BY ts"
                        ).fetchall()
                        self.assertEqual(len(rows), 2)
                        short_row, rolled_row = rows[0], rows[1]
                        self.assertEqual(short_row["status"], "FAIL")
                        self.assertIsNone(short_row["alias"])
                        self.assertIsNone(short_row["max_micros"])
                        self.assertEqual(rolled_row["status"], "OK")
                        self.assertEqual(rolled_row["alias"], "lucid_e1")
                        self.assertEqual(rolled_row["bot"], "FastEval50K")
                        self.assertEqual(rolled_row["max_micros"], 40)
                        from collections import defaultdict as _dd

                        ev_loader = object.__new__(da.Evidence)
                        ev_loader.fleet_caps = _dd(list)
                        ev_loader.fleet_untrusted = set()
                        ev_loader._load_fleet_caps(db)
                        self.assertIn(("2026-12-28", "lucid_e1", "FastEval50K"), ev_loader.fleet_caps)
                        self.assertEqual(ev_loader.fleet_caps[("2026-12-28", "lucid_e1", "FastEval50K")][0]["max_micros"], 40)
                        self.assertNotIn(("2026-12-25", "lucid_e1", "FastEval50K"), ev_loader.fleet_caps)
                    finally:
                        db.close()
        finally:
            if str(tel_dir) in sys.path:
                sys.path.remove(str(tel_dir))

    def test_spd101_provisional_2027_calendar_and_next_weekday_reminders(self):
        example = json.loads((ROOT / "fleet.json.example").read_text(encoding="utf-8"))
        expected_dates = [
            "2026-12-24", "2026-12-25", "2027-01-01",
            "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18",
            "2027-07-05", "2027-09-06", "2027-11-25", "2027-11-26", "2027-12-24",
        ]
        self.assertEqual(example["shortened"], expected_dates)

        # Verify all 5 required weekday reminder scenarios through real fleet_eval transport fixtures.
        cases = [
            ("2027-01-15", "SHORTENED_NEXT_SESSION(2027-01-18) OWNER_SHUTDOWN_BEFORE_REOPEN"),
            ("2027-02-12", "SHORTENED_NEXT_SESSION(2027-02-15) OWNER_SHUTDOWN_BEFORE_REOPEN"),
            ("2026-12-23", "SHORTENED_TOMORROW OWNER_SHUTDOWN_BEFORE_REOPEN"),
            ("2026-12-31", "SHORTENED_TOMORROW OWNER_SHUTDOWN_BEFORE_REOPEN"),
            ("2027-01-08", None),
        ]
        for day_s, want_tag in cases:
            with self.subTest(day=day_s):
                # Fresh isolated state per date so history matches day_s cleanly.
                for p in list(self.state.glob("*")):
                    if p.is_dir():
                        shutil.rmtree(p)
                    else:
                        p.unlink()
                c = dict(self.c, history=dict(self.c["history"], tradeDate=day_s))
                self.put(
                    self.config / "fleet.json",
                    json.dumps(
                        dict(
                            schema=2,
                            shortened=expected_dates,
                            accounts={"lucid_e1": {k: c[k] for k in ("host", "binding", "history")}},
                        )
                    ),
                )
                now = datetime.fromisoformat(f"{day_s}T08:31:00-06:00").astimezone(UTC)
                sample = self._dated_sample(c, day_s, now)
                msg = self.check_slot("morning", now=now, sample=sample)
                if want_tag:
                    self.assertEqual(msg, f"FLEET OK morning 1/1 CLEAR {want_tag}")
                else:
                    self.assertEqual(msg, "FLEET OK morning 1/1 CLEAR")
                    self.assertNotIn("SHORTENED", msg)

        # Consecutive 2027 Thanksgiving shortened days (Nov 25-26): excluded exposure fails HISTORY, cursor unchanged.
        for p in list(self.state.glob("*")):
            if p.is_dir():
                shutil.rmtree(p)
            else:
                p.unlink()
        c_tg = dict(self.c, history=dict(self.c["history"], tradeDate="2027-11-24"))
        self.put(
            self.config / "fleet.json",
            json.dumps(
                dict(
                    schema=2,
                    shortened=expected_dates,
                    accounts={"lucid_e1": {k: c_tg[k] for k in ("host", "binding", "history")}},
                )
            ),
        )
        t24 = datetime(2027, 11, 24, 14, 35, tzinfo=CT).astimezone(UTC)
        d24 = self._dated_sample(c_tg, "2027-11-24", t24)
        self.assertEqual(self.check_slot("midday", now=t24, sample=d24), "FLEET OK midday 1/1 CLEAR")
        cursor_before = next(self.state.rglob("state.json")).read_bytes()
        for d_num in (25, 26):
            t_sh = datetime(2027, 11, d_num, 8, 31, tzinfo=CT).astimezone(UTC)
            msg = self.check_slot("morning", now=t_sh, sample=d24, rc=1, STATE_RC="1")
            self.assertIn("PLANNED_OFF_UNVERIFIED", msg)
            if d_num == 25:
                self.assertIn("SHORTENED_TOMORROW OWNER_SHUTDOWN_BEFORE_REOPEN", msg)
        self.assertEqual(next(self.state.rglob("state.json")).read_bytes(), cursor_before)
        short_set = {datetime.fromisoformat(f"{x}T00:00:00").date() for x in expected_dates}
        w_tg = replay.replay(request(c_tg))
        w_tg["tradeDate"] = "2027-11-29"
        w_tg["intervals"] = [
            dict(
                fromUtc=iso(datetime(2027, 11, 25, 9, 0, tzinfo=CT).astimezone(UTC)),
                toUtc=iso(datetime(2027, 11, 25, 9, 5, tzinfo=CT).astimezone(UTC)),
                qty=1,
            )
        ]
        _, nxt_tg, probs_tg = fleet.risk(c_tg, w_tg, c_tg["history"], False, short_set, allow_rollover=True)
        self.assertIn("HISTORY", probs_tg)
        self.assertIsNone(nxt_tg)


class PulseTests(FleetFixture):
    warning = "FLEET ATTENTION morning 0/1 UNKNOWN lucid_e1=SSH"
    map_row = "lab-pull\tlucid\tlucid_e1\tFastEval50K\n"
    delivered = subprocess.CompletedProcess([], 0, b'{"ok":true}')

    def setUp(self):
        super().setUp()
        self.now = MORNING.replace(hour=9, minute=0)
        self.pull_map = self.lab / "pull_map.tsv"
        self.put(self.pull_map, self.map_row)
        self.env.update(
            ATS_TELEMETRY_PULL_MAP=str(self.pull_map),
            ATS_TELEMETRY_SSH_BIN="/bin/false",
            ATS_TELEGRAM_SCRIPT=str(self.lab / "telegram"),
        )
        self.enterContext(patch.dict(os.environ, self.env, clear=True))
        clock = self.enterContext(patch.object(pulse, "datetime", wraps=datetime))
        clock.now.side_effect = lambda tz: self.now.astimezone(tz)
        self.timer = self.enterContext(patch.object(pulse, "time", wraps=time))
        self.timer.sleep.return_value = None
        self.send = self.enterContext(patch.object(subprocess, "run", return_value=self.delivered))
        self.good = dict(
            dispatchUtc=iso(self.now), held=False, manualHold=False, completed=True, stateOk=True, validated=True
        )

    def morning(self, status="OK", stamp=MORNING):
        with fleet.pulse_state(DAY) as state:
            state.update(morning_status=status, recorded_utc=iso(stamp), morning_alerted=False)

    def alert(self):
        self.send.assert_called_once()
        call = self.send.call_args
        self.assertEqual(call.kwargs["stderr"], subprocess.DEVNULL)
        message = call.args[0][-1]
        self.assertIn("lucid_e1", message)
        for private in (ACCOUNT, grammar.stem(ACCOUNT), self.c["binding"], "chi1", "lab-pull",
                        "fixture.invalid", self.c["bot"], "SSH", str(self.lab)):
            self.assertNotIn(private, message)
        return message

    def test_missing_or_invalid_morning_warns_once_without_sampling(self):
        with patch.object(pulse, "sample_pass") as read:
            for stamp in (None, MORNING - timedelta(days=1), MORNING.replace(minute=30),
                          self.now + timedelta(seconds=1)):
                with self.subTest(stamp=stamp):
                    if stamp:
                        self.morning(stamp=stamp)
                    self.send.reset_mock()
                    self.assertEqual(pulse.pulse(), 0)
                    self.assertEqual(pulse.pulse(), 0)
                    self.assertIn("morning Fleet check missing or failed", self.alert())
                    self.assertIs(self.pulse_state()["morning_alerted"], True)
            read.assert_not_called()
        self.assertFalse(self.state.exists())

    def test_last_pulse_warns_if_manual_recheck_fails_during_wait(self):
        self.now = MORNING.replace(hour=14, minute=37, second=30)
        self.morning()

        def recheck(seconds):
            self.now += timedelta(seconds=seconds)
            self.morning("ATTENTION", stamp=self.now)

        self.timer.sleep.side_effect = recheck
        with patch.object(pulse, "sample_pass", return_value={"lucid_e1": "BAD"}) as read:
            self.assertEqual(pulse.pulse(), 0)
            read.assert_called_once()
        self.timer.sleep.assert_called_once_with(45.0)
        self.assertIn("morning Fleet check missing or failed", self.alert())
        self.assertIs(self.pulse_state()["morning_alerted"], True)
        self.assertEqual(self.pulse_state()["aliases"], {})

    def test_invalid_morning_during_second_read_warns_instead_of_opening_incident(self):
        self.morning()

        def read(profiles, hosts, deadline):
            if self.timer.sleep.called:
                self.morning(stamp=MORNING - timedelta(days=1))
            return {"lucid_e1": "BAD"}

        with patch.object(pulse, "sample_pass", side_effect=read) as sample:
            self.assertEqual(pulse.pulse(), 0)
            self.assertEqual(sample.call_count, 2)
        self.assertIn("morning Fleet check missing or failed", self.alert())
        self.assertIs(self.pulse_state()["morning_alerted"], True)
        self.assertEqual(self.pulse_state()["aliases"], {})

    def test_wake_timeout_and_unconfirmed_delivery_retry(self):
        self.morning("ATTENTION")
        self.send.side_effect = [
            subprocess.TimeoutExpired("telegram", 4),
            subprocess.CompletedProcess([], 1, b'{"ok":true}'),
            subprocess.CompletedProcess([], 0, b'{"ok":1}'),
            subprocess.CompletedProcess([], 0, b"malformed"),
            self.delivered,
        ]
        self.assertEqual(pulse.wake(self.warning), 0)
        self.assertEqual(self.send.call_args.kwargs["timeout"], 4.0)
        self.assertIn("morning Fleet check missing or failed", self.alert())
        for attempt in range(2, 6):
            self.assertIs(self.pulse_state()["morning_alerted"], False)
            self.assertEqual(pulse.pulse(), 0)
            self.assertEqual(self.send.call_count, attempt)
        self.assertIs(self.pulse_state()["morning_alerted"], True)
        self.assertEqual(pulse.wake(self.warning), 0)
        self.assertEqual(pulse.pulse(), 0)
        self.assertEqual(self.send.call_count, 5)
        self.timer.sleep.assert_not_called()

    def test_schedule_off_until_shortened_and_wake_slots(self):
        path = self.config / "fleet.json"
        roster = json.loads(path.read_text())
        for changes in (dict(off_until=DAY), dict(off_until="2026-12-22"), dict(shortened=[DAY])):
            self.put(path, json.dumps(dict(roster, **changes)))
            self.assertEqual(pulse.wake(self.warning), 0)
            self.assertEqual(pulse.pulse(), 0)
        self.put(path, json.dumps(dict(roster, off_until="2026-12-20")))
        for stamp in (MORNING.replace(minute=30), self.now - timedelta(days=1)):
            self.now = stamp
            self.assertEqual(pulse.wake(self.warning), 0)
            self.assertEqual(pulse.pulse(), 0)
        self.now = MORNING
        self.assertEqual(pulse.pulse(), 0)
        self.assertEqual(pulse.wake("FLEET OK morning 1/1 CLEAR"), 0)
        self.now = MORNING.replace(hour=14, minute=38)
        self.assertEqual(pulse.pulse(), 0)
        midday = self.warning.replace("morning", "midday")
        self.assertEqual(pulse.wake(midday), 0)
        self.send.assert_not_called()
        os.environ["FLEET_ALERT_SLOTS"] = "morning,midday"
        self.assertEqual(pulse.wake(midday), 0)
        self.assertIn("midday", self.alert())
        self.send.reset_mock()
        self.now = self.now.replace(minute=37, second=59)
        self.assertEqual(pulse.pulse(), 0)
        self.assertIn("morning Fleet check missing or failed", self.alert())

    def test_two_samples_and_confirmed_delivery_for_each_transition(self):
        self.morning()
        for first, second, delivered, text, incident in (
            ("BAD", "GOOD", True, "", False),
            ("GOOD", "BAD", True, "", False),
            ("BAD", "BAD", False, "heartbeat", False),
            ("TIMEOUT", "UNMAPPED", True, "heartbeat", True),
            ("BAD", "BAD", True, "", True),
            ("GOOD", "BAD", True, "", True),
            ("BAD", "GOOD", True, "", True),
            ("GOOD", "GOOD", False, "all clear", True),
            ("GOOD", "GOOD", True, "all clear", False),
            ("GOOD", "GOOD", True, "", False),
        ):
            self.send.reset_mock()
            self.send.return_value = self.delivered if delivered else subprocess.CompletedProcess([], 0, b'{"ok":false}')
            with patch.object(pulse, "sample", side_effect=[first, second]) as sample:
                self.assertEqual(pulse.pulse(), 0)
                self.assertEqual(sample.call_count, 2)
            if text:
                self.assertIn(text, self.alert())
            else:
                self.send.assert_not_called()
            state = self.pulse_state()["aliases"].get("lucid_e1", {})
            self.assertIs(state.get("incident", False), incident)

    def test_unmapped_duplicate_or_mismatched_pull_map_is_bad(self):
        self.morning()
        for row in ("", self.map_row * 2, self.map_row.replace("lucid\t", "boxcar\t"),
                    self.map_row.replace("Eval", "Funded")):
            self.put(self.pull_map, row)
            self.assertEqual(pulse.mapping({"lucid_e1": self.c}), {})
        self.pull_map.unlink()
        with patch.object(pulse, "sample") as sample:
            self.assertEqual(pulse.pulse(), 0)
            sample.assert_not_called()
        self.assertIn("heartbeat", self.alert())

    def test_heartbeat_utc_boundaries_and_strict_flags(self):
        for age in (-11, -10, 60, 61):
            reply = dict(self.good, dispatchUtc=iso(self.now - timedelta(seconds=age)))
            self.assertIs(pulse.healthy(reply, self.now), -10 <= age <= 60)
        for key, value in self.good.items():
            missing = dict(self.good)
            del missing[key]
            self.assertFalse(pulse.healthy(missing, self.now))
            for bad in ((not value, int(value), str(value)) if type(value) is bool else ("today", None)):
                self.assertFalse(pulse.healthy(dict(self.good, **{key: bad}), self.now))

    def test_ten_stalled_aliases_leave_time_for_warning(self):
        self.morning()
        path = self.config / "fleet.json"
        roster = json.loads(path.read_text())
        accounts = roster["accounts"]
        for i in range(2, 11):
            alias, binding = f"lucid_e{i}", f"{i:032x}"
            accounts[alias] = dict(accounts["lucid_e1"], binding=binding)
            env = self.env_path.read_text().replace(self.c["binding"], binding)
            self.put(self.env_path.with_name(alias + ".env"), env)
        self.put(path, json.dumps(roster))
        self.put(self.pull_map, "".join(self.map_row.replace("lucid_e1", a) for a in accounts))
        self.timer.monotonic.return_value = 0.0
        seen = []

        def advance(seconds):
            self.timer.monotonic.return_value += seconds

        # Advance the clock once per concurrent wave, without waiting out real SSH timeouts.
        stalled = threading.Barrier(10, action=lambda: advance(12), timeout=3)

        def timeout(c, host, limit, deadline):
            seen.append((c["alias"], limit, deadline))
            stalled.wait()
            return "TIMEOUT"

        self.timer.sleep.side_effect = advance
        with patch.object(pulse, "sample", side_effect=timeout):
            self.assertEqual(pulse.pulse(), 0)
        self.assertFalse(stalled.broken)
        self.timer.sleep.assert_called_once_with(45.0)
        self.assertCountEqual(seen, [(a, 12, end) for a in accounts for end in (25, 82)])
        self.assertCountEqual(re.findall(r"lucid_e\d+", self.alert()), accounts.keys())
        budget = self.send.call_args.kwargs["timeout"]
        self.assertEqual(budget, 10)
        self.assertLess(self.timer.monotonic() + budget, 110)

    def test_remote_identity_and_recovery_marker_with_real_powershell(self):
        pwsh, env = powershell_lab(self.lab)
        env["USERPROFILE"] = "owner"
        account = dict(
            account=ACCOUNT, stem=grammar.stem(ACCOUNT), binding=self.c["binding"], bot=self.c["bot"], stage="verified"
        )
        registry = dict(
            schema=2, host="chi1", firm="lucid", feed="tradovate", revision=1,
            contract="MNQ 03-27", accounts={"lucid_e1": account},
        )
        # Linux treats backslashes as literal filename characters, so the encoded script runs unchanged.
        path = self.lab / r"C:\ats-fleet\private\fleet_accounts.json"
        hb = self.lab / (r"owner\Documents\NinjaTrader 8\FastEval50K" + "\\" + account["stem"] + ".txt.heartbeat")
        data = text_fields(dict(self.good, recoveryRequired=True, run=RID))
        self.put(path, json.dumps(registry))
        self.put(hb, data)
        popen = subprocess.Popen

        def local(argv, **kwargs):
            return popen([pwsh, *argv[-1].split()[1:]], cwd=self.lab, env=env, **kwargs)

        with patch.object(subprocess, "Popen", side_effect=local) as transport:
            self.assertEqual(pulse.sample(self.c, "lab-pull", 12), "GOOD")
            call = transport.call_args
            args = call.args[0]
            self.assertIn("-oBatchMode=yes", args)
            self.assertIn("-oStrictHostKeyChecking=yes", args)
            self.assertEqual(call.kwargs["stderr"], subprocess.DEVNULL)
            self.assertLessEqual(len(args[-1]), 8000)
            self.put(hb, data + "x" * 8192)
            self.assertNotEqual(pulse.sample(self.c, "lab-pull", 12), "GOOD")
            self.put(hb, data)
            peer = dict(account, account="SYNTH-ACCT02", stem="SYNTH_ACCT02", binding="c" * 32)
            self.put(path, json.dumps(dict(registry, accounts={"lucid_e1": account, "lucid_e2": peer})))
            self.assertEqual(pulse.sample(self.c, "lab-pull", 12), "GOOD")
            conflicts = (
                dict(schema=1), dict(host="CHI1"), dict(firm="boxcar"),
                dict(feed="rithmic"), dict(revision=0), dict(revision="1"), dict(contract="MNQ 04-27"),
                dict(extra=1),
                dict(accounts={"lucid_e2": account}),
                dict(accounts={"LUCID_E1": account}),
                dict(accounts={"lucid_e1": {k: v for k, v in account.items() if k != "account"}}),
                dict(accounts={"lucid_e1": dict(account, binding="c" * 32)}),
                dict(accounts={"lucid_e1": dict(account, bot="FastFunded50K")}),
                dict(accounts={"lucid_e1": dict(account, stem="")}),
                dict(accounts={"lucid_e1": dict(account, stage="unknown")}),
                dict(accounts={"lucid_e1": dict(account, account="Sim01", stem="Sim01")}),
                dict(accounts={"lucid_e1": dict(account, extra="unknown")}),
                dict(accounts={"lucid_e1": account, "lucid_f2": peer}),
                dict(accounts={"lucid_e1": account, "lucid_e2": dict(peer, binding="abc")}),
                dict(accounts={"lucid_e1": account, "lucid_e2": dict(peer, binding=self.c["binding"])}),
                dict(accounts={"lucid_e1": account, "lucid_e2": dict(peer, account="SYNTH-ACCT03")}),
                dict(accounts={"lucid_e1": account, "lucid_e2": dict(peer, account="synth.acct01", stem="synth_acct01")}),
            )
            for key in ("feed", "revision", "contract"):
                with self.subTest(missing=key):
                    self.put(path, json.dumps({k: v for k, v in registry.items() if k != key}))
                    self.assertEqual(pulse.sample(self.c, "lab-pull", 12), "UNMAPPED")
            for changed in conflicts:
                with self.subTest(changed=changed):
                    self.put(path, json.dumps(dict(registry, **changed)))
                    self.assertEqual(pulse.sample(self.c, "lab-pull", 12), "UNMAPPED")
            path.unlink()
            self.assertEqual(pulse.sample(self.c, "lab-pull", 12), "UNMAPPED")
            self.assertEqual(transport.call_count, 7 + len(conflicts))


if __name__ == "__main__":
    unittest.main()
