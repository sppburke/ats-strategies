"""Offline tests for the masked log pull. A local executable stands in for SSH on every path."""

import base64
import json
import os
import re
import shutil
import subprocess
import unittest
from datetime import datetime
from pathlib import Path

import schema
from test_telemetry import DAY, ROOT, Harness, line, private_tokens

BOTS = ("FastEval50K", "FastFunded50K", "FastEval50K_MFFU", "FastFunded50K_MFFU")
SSH_OPTIONS = (
    "-T -oBatchMode=yes -oConnectionAttempts=1 -oConnectTimeout=5 -oStrictHostKeyChecking=yes "
    "-oUpdateHostKeys=no -oControlPath=none -oClearAllForwardings=yes -oForwardAgent=no -oForwardX11=no"
).split()
RUN = "ab" * 16
SLASH = chr(92)
# Synthetic identities. The strategy turns the dash and the space into _ for its file names.
ACCOUNT = "LTE" + "-50K " + "7" * 9
STEM = re.sub(r"\W", "_", ACCOUNT)
USER = "Ann O'Hara"
# Equal to a telemetry code on purpose. Masking must leave the JSON alone.
HOST = "VORB"
FOLDER = "C:" + SLASH + SLASH.join(["Users", USER, "Documents", "NinjaTrader 8", "FastEval50K"])
HEARTBEAT = FOLDER + SLASH + STEM + ".txt.heartbeat"
MASKED_HEARTBEAT = "NT8_STATE" + SLASH + "LIVE.txt.heartbeat"

SSH = """#!/usr/bin/python3
import json, os, subprocess, sys
from pathlib import Path
here, target = Path(__file__).parent, sys.argv[-2]
with (here / "calls").open("a") as log:
    log.write(json.dumps(sys.argv[1:]) + "\\n")
def pick(name):
    return next((p for p in (here / f"{name}.{target}", here / name) if p.exists()), None)
if shell := pick("shell"):
    spec = json.loads(shell.read_text())
    words = sys.argv[-1].split(" ")[1:]
    sys.exit(subprocess.run([spec["pwsh"], *words], env={**os.environ, **spec["env"]}).returncode)
if reply := pick("reply"):
    sys.stdout.buffer.write(reply.read_bytes())
    sys.stdout.flush()
sys.exit(int(pick("status").read_text()) if pick("status") else 0)
"""


def wire(event, fields, bot="FastEval50K", build="v47", day=DAY):
    """Field order and values come from lines the v47 offline driver emitted."""
    head = f'"v":1,"event":"{event}","ts":"{day}T17:15:04Z","tradingDate":"{day}"'
    return f'TELEMETRY_V1 {{{head},"bot":"{bot}","build":"{build}",{fields}}}'


EOD = (
    '"yardstick":null,"roomStart":null,"roomEnd":2016,"floorRel":-2000,"confirmedProfit":18,'
    '"modelProfit":16,"driftUSD":2,"dayPnl":16,"tradesCount":0,"blockedCount":0,"holdCount":0'
)
TRADE = (
    '"slot":"VORB","side":"LONG","entrySignal":"FPL1","qtyRequested":2,"qtyFilled":2,"fillCount":2,'
    '"entrySpanMs":45,"signalPrice":19999.75,"avgEntryPrice":20000,"entrySlipTicks":1,"exitReason":"FPX",'
    '"expectedExitPrice":20005.25,"avgExitPrice":20005,"exitSlipTicks":1,"mfeTicks":32,"maeTicks":18,'
    '"grossUSD":20,"actualFeeUSD":2,"modeledFeeUSD":4,"netActualUSD":18,"netModeledUSD":16,"driftUSD":2,'
    '"holdSeconds":7200,"yardstick":40,"roomBefore":2000,"stopTicks":40,"targetTicks":80'
)
UNKNOWN_PRICE = (
    TRADE.replace('"FPL1"', '"FPL2"')
    .replace('"signalPrice":19999.75', '"signalPrice":null')
    .replace('"entrySlipTicks":1', '"entrySlipTicks":null')
)
UNSIZED = (
    '"slot":"VORB","side":"LONG","reason":"SizingUnavailable","signalPrice":null,"yardstick":null,'
    '"room":2000,"dayPnl":0,"intendedQty":null,"cappedQty":0'
)
STARTUP_PREFIX = "no entry: CT session awaiting validation, "


def v47_log(account="LIVE", heartbeat=MASKED_HEARTBEAT, module="[ID]", day=DAY):
    """One v47 start and trade in the on-disk order. The defaults give the masked form."""
    signal = "FPL1_" + "cd" * 16
    return text_log(
        "session close enabled=True, seconds=30, tick=0.25, point value=2, fees per micro=1",
        "trading hours CME US Index Futures ETH / CME US Index Futures ETH, cash sessions 120, "
        "ranges 20, MaxMicros 40, quantity Strategy, brackets PerEntryExecution",
        f"FastEval50K v47, module {module}, Calculate=OnBarClose",
        f"startup {account} MNQ 03-27, run={RUN}, stateOk=True, orders and prices connected=True, "
        "flat=True, recovery required=False ",
        STARTUP_PREFIX + "extra settings: DrillOnly=False, EnableNight=False, ProfitTarget=3000, "
        "AbandonBelowRoom=300, CashOnlyEntryPerMicro=0.5",
        "signed strategy 0, PositionAccount 0, account row 0, ledger 0, other exposure False: agree",
        STARTUP_PREFIX + wire("session_eod", EOD, day=day),
        f"session {day}, confirmed cash 50000.00, model 0.00, floor -2000.00, room 2000.00, "
        "daily 0.00, status trading",
        "live on MNQ 03-27, start 50000.00, yardstick 40.00, active contract True, mode evaluation, "
        "status trading",
        f"watchdog started, heartbeat {heartbeat}, run={RUN}",
        "waiting: " + wire("signal_blocked", UNSIZED, day=day),
        f"recovery marker installed for {signal}, entry cutoff CT {day}T10:30:00",
        "cash expected 50018.00 from 50000.00, gross 20.00, modeled net 16.00, execution fees 2, "
        "execution sequence 2",
        "waiting: " + wire("trade_complete", TRADE, day=day),
        f"closed long 2 micros, 20000 -> 20005 (FPX1_{signal}), model 16.00, daily 16.00 on {day}",
        f"retired {signal}, flat and cleaned up, recovery marker cleared, status trading",
        "waiting: " + wire("trade_complete", UNKNOWN_PRICE, day=day),
        day=day,
    )


def text_log(*messages, day=DAY):
    return "".join(f"{day} 09:15:{i:02d}.000 {m}\r\n" for i, m in enumerate(messages))


def powershell(home):
    """Locate PowerShell 7 and the runtime its .NET tool shim needs. Keep its caches in home."""
    binary = shutil.which("pwsh") or str(Path.home() / ".local/pwsh/pwsh")
    if not Path(binary).is_file():
        raise unittest.SkipTest("PowerShell 7 not installed")
    env = dict(
        HOME=str(home),
        TMPDIR=str(home),
        DOTNET_CLI_HOME=str(home),
        DOTNET_EnableDiagnostics="0",
        POWERSHELL_TELEMETRY_OPTOUT="1",
        PATH=os.environ["PATH"],
    )
    sdk = Path.home() / ".dotnet-sdk"
    if sdk.is_dir():
        env.update(DOTNET_ROOT=str(sdk), PATH=str(sdk) + os.pathsep + env["PATH"])
    return binary, env


class PullHarness(Harness):
    def setUp(self):
        super().setUp()
        self.remote = self.root / "remote"
        self.remote.mkdir()
        self.state.mkdir()
        ssh = self.remote / "ssh"
        ssh.write_text(SSH)
        ssh.chmod(0o700)
        self.env["ATS_TELEMETRY_SSH_BIN"] = str(ssh)
        self.snapshots = self.state / "snapshots"
        self.snapshot = self.snapshots / "lane-a_FastEval50K.log"

    def rows(self, *rows):
        (self.state / "pull_map.tsv").write_text("\n".join("\t".join(row) for row in rows))

    def reply(self, text, target=None):
        name = f"reply.{target}" if target else "reply"
        (self.remote / name).write_bytes(text if isinstance(text, bytes) else text.encode())

    def pull(self, code=0):
        out = self.invoke("bash", "log_pull.sh", code=code)
        return [json.loads(row) for row in out.splitlines()]

    def calls(self):
        path = self.remote / "calls"
        return [json.loads(row) for row in path.read_text().splitlines()] if path.exists() else []


class LogPull(PullHarness):
    ROW = ("chi1", "lucid", "lane-a", "FastEval50K")

    def test_ops_command_limit_precedes_both_calls(self):
        env = dict(self.env, PATH=str(self.remote) + os.pathsep + self.env["PATH"])
        self.reply(json.dumps({"ts": DAY + "T15:00:00Z", "pendingReboot": False}))
        self.invoke("bash", "ops_probe.sh", "fixture", env=env)
        handshake, sample = self.calls()
        self.assertEqual(handshake[-1], "cmd.exe /d /c exit 0")
        self.assertLessEqual(len(sample[-1]), 8000)
        sent = base64.b64decode(sample[-1].split()[-1], validate=True).decode("utf-16le")
        source = (ROOT / "vps_ops_probe.ps1").read_text()
        self.assertEqual(sent.splitlines(), [
            s.strip() for s in source.splitlines() if s.strip() and not s.lstrip().startswith("#")
        ])
        for name in ("ops_probe.sh", "schema.py"):
            shutil.copyfile(ROOT / name, self.root / name)
        (self.root / "vps_ops_probe.ps1").write_text(source + "\n" + "x" * 3000)
        self.invoke("bash", self.root / "ops_probe.sh", "fixture", env=env, code=1)
        self.assertEqual(self.calls(), [handshake, sample])

    def test_snapshot_ingest_append_and_idempotent_rerun(self):
        self.rows(("# ssh_alias", "firm", "alias", "bot"), ("",), ("  # note",), self.ROW)
        self.reply(v47_log())
        (first,) = self.pull()
        self.assertEqual((first["inserted"], first["rejected"], first["ok"]), (9, 0, True))
        self.assertEqual(self.snapshot.read_bytes(), v47_log().encode())
        self.assertEqual(self.snapshot.stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.snapshots.stat().st_mode & 0o777, 0o700)
        (again,) = self.pull()
        self.assertEqual((again["inserted"], again["duplicates"], again["ok"]), (0, 0, True))
        self.reply(v47_log() + text_log("waiting: " + wire("safety_event", '"kind":"HOLD","detail":"Cash"')))
        (grown,) = self.pull()
        self.assertEqual((grown["inserted"], grown["duplicates"]), (1, 0))
        self.assertEqual(
            self.query("select distinct firm,alias,bot from trades"), [("lucid", "lane-a", "FastEval50K")]
        )
        self.assertEqual([p.name for p in self.snapshots.iterdir()], [self.snapshot.name])

    def test_ssh_posture_and_allowlisted_payload(self):
        self.rows(*((f"host{i}", "mffu", f"lane-{i}", bot) for i, bot in enumerate(BOTS)))
        self.reply(v47_log())
        self.pull()
        for i, (bot, argv) in enumerate(zip(BOTS, self.calls(), strict=True)):
            self.assertEqual(argv[:-1], [*SSH_OPTIONS, f"host{i}"])
            command, encoded = argv[-1].rsplit(" ", 1)
            self.assertEqual(command, "powershell.exe -NoLogo -NoProfile -NonInteractive -EncodedCommand")
            # cmd.exe, the default Windows SSH shell, refuses 8192 characters or more.
            self.assertLessEqual(len(argv[-1]), 8000)
            script = base64.b64decode(encoded, validate=True).decode("utf-16le")
            self.assertTrue(script.startswith("& {\nparam(") and script.endswith(f"\n}} -Bot '{bot}'"))
            self.assertIn("[IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete", script)

    def test_unmasked_or_damaged_replies_are_refused(self):
        good = v47_log()
        bad = [good + text_log(f"HOLD: seen {token} here") for token in private_tokens()]
        bad += [
            v47_log(account="BX-7"),  # Not a known pattern. Its position gives it away.
            v47_log(heartbeat=MASKED_HEARTBEAT.replace("LIVE", "BX_7")),
            good + text_log("Simulation drills enabled on Desk at 09:15 Chicago, DrillOnly=True"),
            good + text_log("HOLD: seen " + SLASH * 2 + "box" + SLASH + "share"),
            good + text_log("HOLD: seen 2001:db8::1"),
            good + text_log("HOLD: seen someone@example.invalid"),
            good.encode() + b"\x00\r\n",
            good.encode() + b"\xff\r\n",
            good.removesuffix("\r\n"),
            b"",
        ]
        self.rows(*((f"host{i}", "lucid", f"lane-{i}", "FastEval50K") for i in range(len(bad))))
        for i, reply in enumerate(bad):
            self.reply(reply, f"host{i}")
        rows = self.pull(code=1)
        self.assertEqual([r["status"] for r in rows], [65] * len(bad))
        self.assertEqual({tuple(r) for r in rows}, {("alias", "bot", "error", "status")})
        self.assertEqual(list(self.snapshots.iterdir()), [])
        self.assertFalse(self.db.exists())

    def test_refused_reply_keeps_the_previous_snapshot(self):
        self.rows(self.ROW)
        self.reply(v47_log())
        self.pull()
        self.reply(v47_log(account=ACCOUNT))
        failed, kept = self.pull(code=1)
        self.assertEqual((failed["status"], kept["inserted"], kept["ok"]), (65, 0, True))
        self.assertEqual(self.snapshot.read_bytes(), v47_log().encode())

    def test_invalid_rows_never_reach_ssh(self):
        a, firm, alias, bot = self.ROW
        bad = [
            (a, firm, alias, "FastEval50K_X"),
            (a, firm, alias, "fasteval50k"),
            (a, firm, alias, "FastEval50K'; exit #"),
            (a, "apex", alias, bot),
            (a, firm, "../lane", bot),
            (a, firm, "x" * 64, bot),
            ("-oProxyCommand=true", firm, alias, bot),
            ("me@host", firm, alias, bot),
            (a, firm, alias),
            (a, firm, alias, bot, "extra"),
            (a, firm, "", alias, bot),
            (a, firm, alias, bot + " "),
        ]
        private = (a, firm, "LTE" + "7" * 9, bot)
        self.rows(*bad, private, self.ROW, ("chi2", *self.ROW[1:]))
        self.reply(v47_log())
        *invalid, masked, pulled, duplicate = self.pull(code=1)
        self.assertEqual(
            invalid, [{"error": "invalid pull map row", "row": i + 1} for i in range(len(bad))]
        )
        self.assertEqual((masked["error"], masked["status"]), ("pull failed", 65))
        self.assertEqual((pulled["inserted"], pulled["ok"]), (9, True))
        self.assertEqual(duplicate, {"error": "duplicate alias and bot", "row": len(bad) + 3})
        self.assertEqual([argv[-2] for argv in self.calls()], ["chi1"])

    def test_offline_host_still_ingests_the_previous_snapshot(self):
        self.rows(self.ROW)
        (self.remote / "status").write_text("255")
        self.snapshots.mkdir()
        self.snapshot.write_bytes(v47_log().encode())
        failed, kept = self.pull(code=1)
        self.assertEqual(failed["status"], 255)
        self.assertEqual((kept["inserted"], kept["rejected"]), (9, 0))
        # A dropped connection can deliver a clean prefix. The exit code decides.
        self.reply(v47_log() + text_log("HOLD: later"))
        self.assertEqual(self.pull(code=1)[0]["status"], 255)
        self.assertEqual(self.snapshot.read_bytes(), v47_log().encode())

    def test_missing_map(self):
        self.assertEqual(self.pull(code=2), [])

    def test_spd046_lazy_atomic_archiving_rolling_tail_and_fail_closed(self):
        self.rows(self.ROW)
        v48_run1 = (
            f"{DAY} 08:25:00.000 session close enabled=True\n"
            f"{DAY} 08:25:00.010 FastEval50K v48, module test\n"
            f"{DAY} 09:00:00.000 trading hours 08:30-15:00 MaxMicros=40\n"
        )
        # 1. Initial pull -> no archive dir created lazily.
        self.reply(v48_run1)
        self.pull()
        arch_dir = self.snapshots / "archive"
        self.assertFalse(arch_dir.exists())

        # 2. Identical retry & append continuation -> still NO archive created.
        self.pull()
        self.assertFalse(arch_dir.exists())
        v48_appended = v48_run1 + f"{DAY} 09:15:00.000 unrelated note\n"
        self.reply(v48_appended)
        self.pull()
        self.assertFalse(arch_dir.exists())

        # 3. Clean rolling-tail overlap (dropped prefix has no startup/banner/trade/settlement evidence) -> NO archive.
        filler = "".join(f"{DAY} 09:16:{i:02d}.000 heartbeat ok {i:04d} xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx\n" for i in range(40))
        self.snapshot.write_text(f"{DAY} 09:15:30.000 noise only\n" + filler)
        self.reply(filler + f"{DAY} 09:17:00.000 tail line\n")
        self.pull()
        self.assertFalse(arch_dir.exists())

        # 3b (B4): Rolling-tail overlap dropping settlement evidence ('recovery marker cleared') MUST archive!
        self.snapshot.write_text(f"{DAY} 09:15:30.000 retired FPS1, recovery marker cleared, status trading\n" + filler)
        self.reply(filler + f"{DAY} 09:17:05.000 tail line\n")
        self.pull()
        self.assertTrue(arch_dir.is_dir())
        self.assertEqual(len(list(arch_dir.glob("*.log"))), 1)
        for p in arch_dir.glob("*.log"):
            p.unlink()
        arch_dir.rmdir()

        # 4. Genuine build replacement (v48 -> v49) -> archives v48 atomically with mode 0600!
        self.snapshot.write_text(v48_appended)
        v49_run = (
            "2026-12-28 08:25:00.000 session close enabled=True\n"
            "2026-12-28 08:25:00.010 FastEval50K v49, module test\n"
        )
        self.reply(v49_run)
        self.pull()
        self.assertTrue(arch_dir.is_dir())
        archived = sorted(p.name for p in arch_dir.glob("*.log"))
        self.assertEqual(archived, [f"lane-a_FastEval50K_v48_{DAY}.log"])
        arch_file = arch_dir / archived[0]
        self.assertEqual(arch_file.stat().st_mode & 0o777, 0o600)
        self.assertEqual(arch_file.read_text(), v48_appended)
        self.assertEqual(self.snapshot.read_text(), v49_run)

        # 5. Identical archive bytes deduplicate; distinct collision gets -2 suffix.
        self.snapshot.write_text(v48_appended)
        self.reply(v49_run)
        self.pull()
        self.assertEqual(sorted(p.name for p in arch_dir.glob("*.log")), [f"lane-a_FastEval50K_v48_{DAY}.log"])
        self.snapshot.write_text(v48_appended + f"{DAY} 09:20:00.000 extra\n")
        self.reply(v49_run)
        self.pull()
        self.assertEqual(
            sorted(p.name for p in arch_dir.glob("*.log")),
            [f"lane-a_FastEval50K_v48_{DAY}-2.log", f"lane-a_FastEval50K_v48_{DAY}.log"],
        )

        # 6. Fail-closed on archive failure (make archive path unwritable): preserves active snapshot!
        before_snap = self.snapshot.read_bytes()
        arch_dir.chmod(0o500)
        try:
            self.reply(v48_run1)
            failed = self.pull(code=1)
            self.assertEqual(failed[0]["status"], 73)
            self.assertEqual(self.snapshot.read_bytes(), before_snap)
        finally:
            arch_dir.chmod(0o700)


class DailySync(PullHarness):
    def setUp(self):
        super().setUp()
        self.day = datetime.now(schema.CT).date().isoformat()
        self.log.write_text(line(tradingDate=self.day))
        (self.state / "sources.tsv").write_text(f"{self.log}\tlucid\tlane-b\tv47\n")

    def sync(self, code=0):
        self.invoke("bash", "telemetry_sync.sh", code=code)
        self.assertFalse(list(self.state.glob(".sync.*")))
        return (self.state / "reports" / f"{self.day}.md").read_text()

    def test_pull_precedes_the_report(self):
        self.rows(("chi1", "lucid", "lane-a", "FastEval50K"))
        self.reply(v47_log(day=self.day))
        for _ in range(2):
            report = self.sync()
            self.assertIn("**Trades 3**", report)
            self.assertNotIn("Incomplete evidence", report)

    def test_offline_pull_fails_open(self):
        self.rows(("chi1", "lucid", "lane-a", "FastEval50K"))
        (self.remote / "status").write_text("255")
        report = self.sync(code=1)
        self.assertIn("**Trades 1**", report)
        self.assertIn("Incomplete evidence", report)
        self.assertEqual(len(self.calls()), 1)

    def test_pull_is_optional_unless_named(self):
        self.assertNotIn("Incomplete evidence", self.sync())
        self.env["ATS_TELEMETRY_PULL_MAP"] = str(self.root / "missing.tsv")
        report = self.sync(code=1)
        self.assertIn("**Trades 1**", report)
        self.assertIn("Incomplete evidence", report)
        self.assertEqual(self.calls(), [])


class V47Lines(Harness):
    def test_startup_eod_and_trades_reach_the_scorecard(self):
        self.log.write_text(v47_log())
        result = self.ingest(
            "--strategy-log", self.log, "--firm", "lucid", "--alias", "lane-a", "--bot", "FastEval50K"
        )
        self.assertEqual((result["inserted"], result["rejected"], result["errors"]), (9, 0, 0))
        self.assertEqual(
            self.query("select alias,build,room_start,yardstick,room_end,drift_usd from sessions"),
            [("lane-a", "v47", None, None, 2016, 2)],
        )
        self.assertEqual(
            self.query("select entry_signal,signal_price,entry_slip_ticks from trades order by 1"),
            [("FPL1", 19999.75, 1), ("FPL2", None, None)],
        )
        self.assertEqual(
            self.query("select reason,signal_price,yardstick,intended_qty,capped_qty from blocked_signals"),
            [("SizingUnavailable", None, None, None, 0)],
        )
        data = self.report()
        self.assertEqual(data["counts"]["trades"], 2)
        self.assertEqual(data["execution"]["fee_per_rt_usd"], 1)
        self.assertEqual(data["execution"]["slippage"]["entry"]["ticks"]["n"], 1)
        self.assertEqual((data["performance"]["drift_usd"], data["performance"]["sessions"]), (4, 1))
        self.assertEqual(data["performance"]["legacy_cash_gap_usd"]["mean"], 2)
        # A normal start, entry and exit name the recovery record without needing attention.
        self.assertEqual(data["ops"]["safety"], {})
        self.assertNotIn("DRIFT_INCOMPLETE", data["flags"])
        self.assertIn("| VORB | 2 | 2.00 |", self.report(md=True))

    def test_only_unobservable_measurements_may_be_null(self):
        def parse(event, fields):
            return schema.validate(schema.parse_line(wire(event, fields), {"alias": "lane-a"}))

        self.assertIsNone(parse("trade_complete", UNKNOWN_PRICE)["signalPrice"])
        self.assertIsNone(parse("signal_blocked", UNSIZED)["intendedQty"])
        for event, fields in (
            ("trade_complete", TRADE.replace('"grossUSD":20', '"grossUSD":null')),
            ("trade_complete", TRADE.replace('"signalPrice":19999.75,', "")),
            ("signal_blocked", UNSIZED.replace('"room":2000', '"room":null')),
            ("signal_blocked", UNSIZED.replace('"intendedQty":null,', "")),
        ):
            with self.assertRaises(ValueError):
                parse(event, fields)

    def test_recovery_that_needs_attention_is_kept(self):
        for message, kind in (
            (f"startup LIVE MNQ 03-27, run={RUN}, flat=True, recovery required=True FPL1 {DAY}", "RECOVERY"),
            ("exit (scheduled CT deadline) waiting for ownership or platform recovery", "RECOVERY"),
            ("HOLD CLEARED", "RECOVERY"),
            ("HOLD: trade cash unconfirmed", "HOLD"),
        ):
            event = schema.parse_line(text_log(message).strip(), {})
            self.assertEqual((event["event"], event["kind"]), ("safety_event", kind))
        held = "retired FPL1, flat and cleaned up, recovery marker cleared, status HOLD: cash unconfirmed"
        self.assertIsNone(schema.parse_line(text_log(held).strip(), {}))


class VpsScript(PullHarness):
    """Run vps_log_pull.ps1 itself under PowerShell 7 against synthetic Windows evidence."""

    SCRIPT = ROOT / "vps_log_pull.ps1"

    def setUp(self):
        super().setUp()
        self.pwsh, self.shell = powershell(self.root)
        self.shell.update(USERNAME=USER, COMPUTERNAME=HOST, USERPROFILE=str(self.root / "profile"))
        self.nt = self.root / "profile/Documents/NinjaTrader 8"

    def write(self, files, bot="FastEval50K", root=None):
        folder = (root or self.nt) / bot
        folder.mkdir(parents=True)
        for name, data in files.items():
            (folder / name).write_bytes(data if isinstance(data, bytes) else data.encode())
        return folder

    def run_pwsh(self, script, *argv):
        path = self.root / "driver.ps1"
        path.write_text(script)
        res = subprocess.run(
            [self.pwsh, "-NoProfile", "-NonInteractive", "-File", path, *map(str, argv)],
            env=self.shell,
            capture_output=True,
            timeout=60,
        )
        self.assertEqual((res.returncode, res.stderr), (0, b""))
        return res.stdout

    def run_cases(self, *cases):
        """Run every case in one PowerShell process. Return (exit code, raw stdout) pairs."""
        out = self.run_pwsh(
            """param($Script, $Cases)
            $stdout = [Console]::OpenStandardOutput()
            foreach ($case in ([IO.File]::ReadAllText($Cases) | ConvertFrom-Json -AsHashtable)) {
                & $Script @case
                $mark = [Text.Encoding]::UTF8.GetBytes("@@$LASTEXITCODE@@")
                $stdout.Write($mark, 0, $mark.Length)
            }""",
            self.SCRIPT,
            self.write_json("cases.json", cases),
        )
        return [(int(code), text) for text, code in re.findall(rb"(?s)(.*?)@@(\d+)@@", out)]

    def test_pending_reboot_indicators_and_unknown_task(self):
        out = self.run_pwsh(
            r"""param($Script)
            function Get-Process { throw 'unavailable' }
            function Get-Service { throw 'unavailable' }
            function Test-Path { $args[0] -like "*\$case" }
            function Get-ItemProperty {
                $items = @('', ' ', 'C:\EdgeUpdate\temp', '')
                if ($case -eq 'rename') { $items += 'C:\other.dll' }
                @{ PendingFileRenameOperations = $items }
            }
            function Get-ScheduledTask {
                param($TaskName,$TaskPath,$ErrorAction)
                if ($TaskName -ne 'Reboot_AC' -or $TaskPath -ne '\Microsoft\Windows\UpdateOrchestrator\' -or
                    $ErrorAction -ne 'Stop') { throw 'query' }
                if ($case -eq 'absent') { return }
                if ($case -notin 'disabled','inactive','expired','missing','invalid','active') { throw 'denied' }
                $future = [DateTimeOffset]::UtcNow.AddDays(1).ToString('o')
                $trigger = @{Enabled=$case -ne 'inactive'}
                if ($case -eq 'expired') {
                    $trigger.StartBoundary = [DateTimeOffset]::UtcNow.AddDays(-1).ToString('o')
                } elseif ($case -eq 'invalid') {
                    $trigger.StartBoundary = 'invalid'
                } elseif ($case -ne 'missing') {
                    $trigger.StartBoundary = $future
                }
                [pscustomobject]@{
                    State = if ($case -eq 'disabled') { 'Disabled' } else { 'Ready' }
                    Triggers = @([pscustomobject]@{Enabled=$false; StartBoundary=$future},[pscustomobject]$trigger)
                }
            }
            foreach ($case in 'disabled','inactive','expired','missing','invalid','active','unknown','absent',
                              'RebootPending','RebootRequired','rename') {
                & $Script
            }""",
            ROOT / "vps_ops_probe.ps1",
        )
        self.assertEqual([json.loads(row)["pendingReboot"] for row in out.splitlines()],
                         [False, False, False, False, False, True, None, None, True, True, True])

    def test_syntax_and_lossless_payload(self):
        source = self.SCRIPT.read_bytes()
        self.assertTrue(source.isascii())
        self.rows(("chi1", "lucid", "lane-a", "FastEval50K"))
        self.reply(v47_log())
        self.pull()
        sent = self.root / "sent.ps1"
        sent.write_bytes(base64.b64decode(self.calls()[0][-1].rsplit(" ", 1)[1]).decode("utf-16le").encode())
        result = json.loads(
            self.run_pwsh(
                """param($Source, $Sent)
                function Read-Code($Path) {
                    $tokens = $errors = $null
                    [void][Management.Automation.Language.Parser]::ParseFile($Path, [ref]$tokens, [ref]$errors)
                    @{ errors = @($errors).Count; tokens = @($tokens | Where-Object Kind -NotIn Comment, NewLine, EndOfInput) }
                }
                $full = Read-Code $Source
                $wire = Read-Code $Sent
                # Windows PowerShell 5.1 cannot parse these operators.
                $newer = 'QuestionMark', 'QuestionQuestion', 'QuestionQuestionEquals', 'QuestionDot',
                    'QuestionLBracket', 'AndAnd', 'OrOr'
                @{
                    errors = $full.errors + $wire.errors
                    newer = @($full.tokens | Where-Object { "$($_.Kind)" -in $newer }).Count
                    full = @($full.tokens | ForEach-Object Text)
                    sent = @($wire.tokens | ForEach-Object Text)
                } | ConvertTo-Json -Compress""",
                self.SCRIPT,
                sent,
            )
        )
        self.assertEqual((result["errors"], result["newer"]), (0, 0))
        # Dropping comments and indentation must not change a single code token.
        self.assertEqual(result["sent"], ["&", "{", *result["full"], "}", "-Bot", "'FastEval50K'"])

    def test_masks_identities_and_keeps_evidence(self):
        home = "C:" + SLASH + "Users" + SLASH + USER
        address = ".".join(map(str, (192, 0, 2, 55)))
        guid = "-".join("a" * n for n in (8, 4, 4, 4, 12))
        accounting = "cash expected 50375.00 from 50000.00, gross 385.00, modeled net 365.00, execution fees 10"
        kept = [accounting, "HOLD: trade cash unconfirmed", "waiting: " + wire("trade_complete", TRADE)]
        folder = "NT8_STATE" + SLASH
        pairs = [
            (f"startup {ACCOUNT} MNQ 03-27, run={RUN}, flat=True", f"startup LIVE MNQ 03-27, run={RUN}, flat=True"),
            (f"startup Desk 9 MNQ 03-27, run={RUN}", f"startup LIVE MNQ 03-27, run={RUN}"),
            (f"watchdog started, heartbeat {HEARTBEAT}, run={RUN}", f"watchdog started, heartbeat {folder}LIVE.txt.heartbeat, run={RUN}"),
            (f"MANUAL ON UTC {FOLDER}{SLASH}{STEM}.manual, run={RUN}, HOLD", f"MANUAL ON UTC {folder}LIVE.manual, run={RUN}, HOLD"),
            (f"HOLD: write failed: '{FOLDER}{SLASH}{STEM}.txt' is denied.", f"HOLD: write failed: '{folder}LIVE.txt' is denied."),
            (f"HOLD: write failed: '{FOLDER}' is denied.", "HOLD: write failed: '[PATH]' is denied."),
            (f"HOLD: open {home} failed, retry", "HOLD: open [PATH], retry"),
            (f"HOLD: open {home.replace(SLASH, '/')}/x y.txt, retry", "HOLD: open [PATH], retry"),
            (f"HOLD: move {home}{SLASH}a.txt to d:{SLASH}{USER}{SLASH}b.txt, retry", "HOLD: move [PATH][PATH], retry"),
            (f"HOLD: open file{home}{SLASH}a.txt, retry", "HOLD: open file[PATH], retry"),
            (f"order 1 rejected for {ACCOUNT.lower()} or {STEM}", "order 1 rejected for LIVE or LIVE"),
            ("order 2 rejected for " + " ".join(private_tokens()[i] for i in (0, 1, 4, 5)), "order 2 rejected for LIVE LIVE LIVE LIVE"),
            (f"connection to {address}:443 and 2001:db8::1ff:fe23:4567:890a", "connection to [IP]:443 and [IP]"),
            (f"login by {HOST}{SLASH}{USER} or someone@example.invalid", f"login by [USER]{SLASH}[USER] or [USER]"),
            ("Simulation drills enabled on My Desk at 09:15 Chicago", "Simulation drills enabled on LIVE at 09:15 Chicago"),
            (f"FastEval50K v47, module {guid}, Calculate=OnBarClose", "FastEval50K v47, module [ID], Calculate=OnBarClose"),
            *((text, text) for text in kept),
        ]
        raw, expected = (text_log(*column) for column in zip(*pairs, strict=True))
        partial = f"{DAY} 09:16:00.000 waiting: TELEMETRY_V1 {{" + '"v":1,"eve'
        log = self.write({STEM + ".log": raw + partial, STEM + ".txt": "x"}) / (STEM + ".log")
        before = (log.read_bytes(), log.stat().st_mtime_ns, sorted(log.parent.iterdir()))
        with self.assertRaises(ValueError):
            schema.guard_log(raw.encode())
        # NinjaTrader keeps appending while the script reads.
        with log.open("ab"):
            ((code, out),) = self.run_cases({"Bot": "FastEval50K", "NtDir": str(self.nt)})
        self.assertEqual(code, 0)
        self.assertEqual(out.decode().splitlines(), expected.splitlines())
        self.assertEqual(schema.guard_log(out), expected.encode())
        self.assertEqual(before, (log.read_bytes(), log.stat().st_mtime_ns, sorted(log.parent.iterdir())))

    def test_selects_one_log_or_refuses(self):
        body = text_log("HOLD: one", "HOLD: two", "HOLD: three")
        last = body.splitlines(keepends=True)[-1]
        layouts = {
            "single": ({"A1.log": body, "A1.txt.heartbeat": "x", "A1.heartbeat.log": "x"}, 0, body),
            "record": ({"A1.log": body, "B2.log": "x\n", "B2.txt.heartbeat": "x", "A1.txt": "x"}, 0, body),
            "two": ({"A1.log": body, "B2.log": body}, 3, ""),
            "two records": ({"A1.log": body, "B2.log": body, "A1.txt": "x", "B2.txt": "x"}, 3, ""),
            "other record": ({"A1.log": body, "B2.log": body, "C3.txt": "x"}, 3, ""),
            "heartbeat only": ({"A1.heartbeat.log": body, "A1.txt.heartbeat": "x", "A1.txt": "x"}, 3, ""),
            "unnamed": ({".log": body}, 3, ""),
            "no whole line": ({"A1.log": "2026"}, 3, ""),
            "not text": ({"A1.log": b"\xff\xfe\r\n"}, 1, ""),
        }
        cases, expected = [], []
        for i, (files, code, text) in enumerate(layouts.values()):
            root = self.root / f"nt{i}"
            self.write(files, root=root)
            cases.append({"Bot": "FastEval50K", "NtDir": str(root)})
            expected.append((code, text.encode()))
        single = cases[0]["NtDir"]
        cases += [
            {"Bot": "FastEval50K", "NtDir": single, "MaxBytes": len(last) + 5},
            {"Bot": "FastEval50K", "NtDir": single, "MaxBytes": len(last) - 5},
            {"Bot": "FastEval50K", "NtDir": single, "MaxBytes": 0},
            {"Bot": "fasteval50k", "NtDir": single},
            {"Bot": "../FastEval50K", "NtDir": single},
            {"NtDir": single},
            {"Bot": "FastFunded50K", "NtDir": single},
        ]
        expected += [(0, last.encode()), (3, b""), (2, b""), (2, b""), (2, b""), (2, b""), (1, b"")]
        self.assertEqual(self.run_cases(*cases), expected)

    def test_exact_payload_from_vps_to_scorecard(self):
        """Run what SSH would run, with the default folder, then read the report."""
        guid = "-".join("a" * n for n in (8, 4, 4, 4, 12))
        self.write({STEM + ".log": v47_log(ACCOUNT, HEARTBEAT, guid), STEM + ".txt": "x"})
        self.write_json("remote/shell", {"pwsh": self.pwsh, "env": self.shell})
        self.rows(("chi1", "lucid", "lane-a", "FastEval50K"))
        self.assertEqual([(r["inserted"], r["rejected"]) for r in self.pull()], [(9, 0)])
        self.assertEqual(self.snapshot.read_bytes(), v47_log().encode())
        self.assertEqual(self.report()["counts"]["trades"], 2)
        for path in self.state.rglob("*"):
            data = path.read_bytes() if path.is_file() else b""
            for private in (ACCOUNT, STEM, USER, "Documents"):
                self.assertNotIn(private.encode(), data)


if __name__ == "__main__":
    unittest.main()
