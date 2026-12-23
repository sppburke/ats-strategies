"""Offline promotion tests. Synthetic accounts only, and every writable file is under this folder.

The Fleet code, its NT8-shaped fixtures and both strategy sources are the real sibling files,
read only. No test connects to a live host.
"""

import asyncio
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

sys.dont_write_bytecode = True  # keep the sibling folders untouched
TESTS = Path(__file__).resolve().parent
KIT = TESTS.parent
FLEET = KIT.parent / "impl_fleet"
sys.path[:0] = [str(KIT), str(FLEET / "tests")]
import fleet_promote_cutover as cutover  # noqa: E402
import test_fleet as nt8  # noqa: E402

fleet, replay, CT, NOW, DAY = nt8.fleet, nt8.replay, nt8.CT, nt8.NOW, nt8.DAY
V47 = KIT.parent / "impl_v47/FastEval50K.cs"
V8 = KIT.parent / "impl_ff8/FastFunded50K.cs"
SCRIPT = KIT / "promote_eval_to_funded_v8.ps1"
EVAL_ACCOUNT, FUNDED_ACCOUNT, OTHER_ACCOUNT = nt8.ACCOUNT, "SYNTH-FUNDED-77", "SYNTH-OTHER-33"
PRIVATE = [s for a in (EVAL_ACCOUNT, FUNDED_ACCOUNT, OTHER_ACCOUNT) for s in (a, nt8.grammar.stem(a))]
OLD, NEW = "b" * 32, "f" * 32
DLL, DISK, LOADED = "d" * 64, "11111111-abcd-1234-1234-1234567890ab", "22222222-abcd-1234-1234-1234567890ab"


def put(path, data, mode=0o600):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    path.write_bytes(data if isinstance(data, bytes) else data.encode())
    path.chmod(mode)


def snapshot(root):
    return {
        str(p.relative_to(root)): (p.stat().st_mode, p.read_bytes() if p.is_file() else None)
        for p in sorted(root.rglob("*"))
    }


def contents(root):
    """Names and bytes only. A restored file keeps its ACL on Windows, but not its Unix mode here."""
    return {name: data for name, (_, data) in snapshot(root).items()}


def lab(test):
    tmp = tempfile.TemporaryDirectory(dir=TESTS, prefix="lab-")
    test.addCleanup(tmp.cleanup)
    return Path(tmp.name)


class CutoverTests(unittest.TestCase):
    """The Linux tool against the real fleet_eval.py."""

    def setUp(self):
        self.lab = lab(self)
        self.config, self.state = self.lab / "config", self.lab / "state"
        for path in (self.config, self.config / "fleet.d", self.state):
            path.mkdir(mode=0o700)
        for name in ("key", "hosts"):
            put(self.lab / name, "synthetic")
        self.accounts, self.registry = {}, dict(schema=2, shortened=["2026-12-24"], accounts={})
        self.enroll("lucid_e1", OLD)

    def enroll(self, alias, binding, host="chi1", **changes):
        c = nt8.profile(alias)
        c.update(binding=binding, host=host, **changes)
        c["profileSha256"] = fleet.profile_hash(c)
        self.accounts[alias] = c
        env = dict(
            HOST_ID=host, FIRM=c["firm"], FEED=c["feed"], BOT=c["bot"], CONTRACT=c["contract"], STAGE=c["stage"],
            REVISION=c["revision"], BINDING=binding, LIVE_SSH_HOST=f"{host}.private.invalid", LIVE_SSH_USER="fleetwatch_ro",
            LIVE_SSH_PORT=22, LIVE_SSH_KEY=self.lab / "key", LIVE_KNOWN_HOSTS=self.lab / "hosts", LIVE_SSH_TIMEOUT=30,
            LIVE_EXPECTED_BUILD=c["build"], LIVE_EXPECTED_START_BALANCE=50000, LIVE_EXPECTED_MAX_MICROS=c["maxMicros"],
            LIVE_EXPECTED_VERIFIED_FEE="1.00", LIVE_EXPECTED_COST_PER_MICRO="2.0", LIVE_EXPECTED_ABANDON_ROOM=300,
            CASH_ONLY_ENTRY_PER_MICRO="0.50", LIVE_EXPECTED_SOURCE_SHA256=c["sourceSha256"],
            LIVE_EXPECTED_DLL_SHA256=c["dllSha256"], LIVE_EXPECTED_MVID=c["loadedMvid"], DISK_MVID=c["diskMvid"],
            LIVE_MAX_HB_AGE=30, STAGE2_REOPEN_CT="",
        )  # fmt: skip
        put(self.config / "fleet.d" / f"{alias}.env", f"# [{alias}]\n" + nt8.text_fields(env))
        self.registry["accounts"][alias] = {k: c[k] for k in ("host", "binding", "history")}
        put(self.config / "fleet.json", json.dumps(self.registry))

    def fleet_pass(self, slot, now):
        """A real scheduled pass. Only SSH and the clock are simulated."""
        profiles, shortened, revision, retired = fleet.load_roster(self.config)
        hosts = {}
        for c in profiles.values():
            wire = hosts.setdefault(c["host"], dict(nt8.verification(c), roster=[], sources=[], diskMvid=c["diskMvid"]))
            row = nt8.verification(c)
            wire["roster"] += row["roster"]
            wire["sources"] += [s for s in row["sources"] if s not in wire["sources"]]

        async def ssh(c, request, deadline):
            await asyncio.sleep(0)
            if request == "verify":
                return hosts[c["host"]]
            d = nt8.request(c, now=now)
            d["log"] = d["log"].replace(nt8.MVID, c["loadedMvid"])
            d["since"] = int(request.split()[2])
            return replay.replay(d)

        with patch.object(fleet, "ssh", ssh), patch.object(fleet, "datetime", wraps=datetime) as clock:
            clock.now.return_value = now
            return fleet.check(self.state, profiles, shortened, slot, None, 0, revision, retired)

    def args(self, *extra, mode="--apply", state=True, **changes):
        values = dict(
            config_dir=self.config, fleet_eval=FLEET / "linux/fleet_eval.py", eval_alias="lucid_e1",
            funded_alias="lucid_f1", funded_binding=NEW, new_revision=2, trade_date=DAY,
            dll_sha256=DLL, disk_mvid=DISK, loaded_mvid=LOADED,
        )  # fmt: skip
        if state:
            values["state_dir"] = self.state
        values.update(changes)
        return [mode, *extra] + [x for k, v in values.items() for x in ("--" + k.replace("_", "-"), str(v))]

    def run_tool(self, *extra, now=NOW, **changes):
        out, err = io.StringIO(), io.StringIO()
        with patch.object(cutover, "utcnow", return_value=now), redirect_stdout(out), redirect_stderr(err):
            code = cutover.main(self.args(*extra, **changes))
        text = out.getvalue() + err.getvalue()
        self.assertNotRegex(text, r"private\.invalid|/key|/hosts|fleetwatch_ro", "SSH settings leaked")
        for secret in PRIVATE:
            self.assertNotIn(secret, text)
        return code, text

    def refused(self, message, *extra, code=1, **changes):
        before = snapshot(self.lab)
        got, text = self.run_tool(*extra, **changes)
        self.assertEqual(got, code, text)
        self.assertIn(message, text)
        self.assertEqual(snapshot(self.lab), before, "a refusal changed files")

    def test_retires_eval_and_next_fleet_pass_is_healthy(self):
        ok, message = self.fleet_pass("midday", NOW - timedelta(minutes=1))
        self.assertTrue(ok, message)
        cursor = next(self.state.rglob("lucid_e1/*/state.json"))
        old_cursor, old_state = cursor.read_bytes(), snapshot(self.state)

        code, text = self.run_tool()
        self.assertEqual(code, 0, text)
        self.assertIn("RESULT=APPLIED, config and history pass every Fleet check", text)
        self.assertEqual(snapshot(self.state), old_state, "the proof must not write to the state root")

        profiles, _, _, retired = fleet.load_roster(self.config)
        self.assertEqual((set(profiles), retired), ({"lucid_f1"}, {"lucid_e1": OLD}))
        registry = json.loads((self.config / "fleet.json").read_text())
        self.assertEqual(
            registry["accounts"]["lucid_f1"],
            dict(host="chi1", binding=NEW, history=dict(tradeDate=DAY, peakEodEquity=50000, previousProfit=0, cycleNet=0, bestDay=0)),
        )
        env = fleet.parse_env(self.config / "fleet.d/lucid_f1.env")
        expected = dict(
            BOT="FastFunded50K", BINDING=NEW, STAGE="verified", REVISION="2", LIVE_EXPECTED_BUILD="v10",
            LIVE_EXPECTED_SOURCE_SHA256=hashlib.sha256(V8.read_bytes()).hexdigest(), LIVE_EXPECTED_DLL_SHA256=DLL,
            LIVE_EXPECTED_MVID=LOADED, DISK_MVID=DISK, LIVE_EXPECTED_MAX_MICROS="40", LIVE_EXPECTED_VERIFIED_FEE="1.00",
            CASH_ONLY_ENTRY_PER_MICRO="0.50", LIVE_SSH_HOST="chi1.private.invalid", LIVE_SSH_KEY=str(self.lab / "key"),
        )  # fmt: skip
        self.assertEqual({k: env[k] for k in expected}, expected)
        for path in self.config.rglob("*"):
            self.assertEqual(path.stat().st_mode & 0o777, 0o700 if path.is_dir() else 0o600, path)

        ok, message = self.fleet_pass("close", NOW)
        self.assertEqual((ok, message), (True, "FLEET OK close 1/1 CLEAR"))
        self.assertEqual(cursor.read_bytes(), old_cursor)
        index = json.loads((self.state / "enrollments.json").read_text())
        self.assertEqual((set(index["accounts"]), index["retired"]), ({"lucid_f1"}, {"lucid_e1": OLD}))
        self.refused("lucid_e1 is already retired")

    def test_eval_without_a_cursor_needs_no_retired_entry(self):
        # Control: Fleet itself rejects a retired entry when that evaluation never saved a cursor.
        profiles, _, _, _ = fleet.load_roster(self.config)
        with self.assertRaisesRegex(fleet.Invalid, "ROSTER"):
            fleet.prior_states(self.state, {"lucid_f1": profiles["lucid_e1"]}, 1, {"lucid_e1": OLD})
        code, text = self.run_tool()
        self.assertEqual(code, 0, text)
        self.assertIn("RETIRED_ENTRY=omitted", text)
        self.assertEqual(fleet.load_roster(self.config)[3], {})
        self.assertEqual(self.fleet_pass("close", NOW), (True, "FLEET OK close 1/1 CLEAR"))

    def test_without_state_dir_says_what_was_not_proved(self):
        code, text = self.run_tool(state=False)
        self.assertEqual(code, 0, text)
        self.assertIn("NOT_PROVED=saved cursor history", text)
        self.assertNotIn("history pass", text)
        self.assertEqual(fleet.load_roster(self.config)[3], {"lucid_e1": OLD})

    def test_dry_run_leaves_files_untouched(self):
        self.fleet_pass("midday", NOW - timedelta(minutes=1))
        before = {p: p.stat().st_mtime_ns for p in self.lab.rglob("*")}
        self.refused("RESULT=DRY_RUN_OK, nothing changed", mode="--dry-run", code=0)
        self.assertEqual({p: p.stat().st_mtime_ns for p in self.lab.rglob("*")}, before)

    def test_refuses_bad_input(self):
        self.enroll("lucid_e2", "c" * 32)
        self.enroll("lucid_f2", "7" * 32)
        self.registry["retired"] = {"lucid_e9": "9" * 32}
        put(self.config / "fleet.json", json.dumps(self.registry))
        for message, changes in (
            ("the evaluation's own binding", dict(funded_binding=OLD)),
            ("belongs to a retired account", dict(funded_binding="9" * 32)),
            ("already in use", dict(funded_binding="c" * 32)),
            ("32 lowercase hex", dict(funded_binding="F" * 32)),
            ("lucid_e3 is not enrolled", dict(eval_alias="lucid_e3")),
            ("lucid_e9 is already retired", dict(eval_alias="lucid_e9")),
            ("lucid_f2 is already enrolled", dict(funded_alias="lucid_f2")),
            ("aliases must look like", dict(eval_alias="lucid_f1", funded_alias="lucid_e1")),
            ("share one supported firm", dict(funded_alias="boxcar_f1")),
            ("share one supported firm", dict(eval_alias="mffu_e1", funded_alias="mffu_f1")),
            ("--new-revision must be 2", dict(new_revision=1)),
            ("--new-revision must be 2", dict(new_revision=3)),
            ("--dll-sha256", dict(dll_sha256="D" * 64)),
            ("--state-dir not found", dict(state_dir=self.lab / "typo")),
            ("--disk-mvid", dict(disk_mvid="not-a-guid")),
            ("--loaded-mvid", dict(loaded_mvid="")),
            ("before the next session", dict(trade_date="2026-12-18")),
            ("weekend or shortened", dict(trade_date="2026-12-26")),
            ("weekend or shortened", dict(trade_date="2026-12-24")),
            ("too far ahead", dict(trade_date="2027-12-21")),
            ("must be YYYY-MM-DD", dict(trade_date="12/22/2026")),
            # The session that closed at 16:00 cannot be the first funded one.
            ("before the next session, 2026-12-22", dict(now=NOW + timedelta(hours=1))),
            ("Fleet rejects stage=observe", dict(stage="observe", max_micros=40)),
            ("Fleet rejects stage=observe", dict(stage="observe", verified_fee="1.00", cash_only_entry="0.50")),
            ("Fleet rejects stage=verified", dict(verified_fee=-1, cash_only_entry=-1, max_micros=1)),
            ("Fleet rejects stage=verified", dict(cash_only_entry="0.10")),
            ("Fleet rejects stage=verified", dict(verified_fee="2.91", cash_only_entry=-1)),
            ("Fleet rejects stage=verified", dict(max_micros=41)),
        ):
            with self.subTest(message=message, changes=changes):
                self.refused(message, **changes)

    def test_refuses_a_cursor_that_names_another_binding(self):
        self.fleet_pass("midday", NOW - timedelta(minutes=1))
        self.enroll("lucid_e1", "a" * 32)
        self.refused("Fleet rejects the new config: ROSTER")

    def test_refuses_loose_permissions_and_a_busy_lock(self):
        env = self.config / "fleet.d/lucid_e1.env"
        env.chmod(0o644)
        self.refused("fails its own Fleet checks: PERMISSIONS")
        env.chmod(0o600)
        fd = os.open(self.config, os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            self.refused("BUSY", code=75)
        finally:
            os.close(fd)

    def test_observe_stage_uses_one_micro_and_unknown_fees(self):
        code, text = self.run_tool(stage="observe")
        self.assertEqual(code, 0, text)
        c = fleet.load_roster(self.config)[0]["lucid_f1"]
        self.assertEqual((c["stage"], c["maxMicros"], c["turn"], c["cash"]), ("observe", 1, -1, -1))

    def test_fundednext_fees(self):
        self.enroll("fundednext_e1", "d" * 32, host="chi3")
        code, text = self.run_tool(
            eval_alias="fundednext_e1", funded_alias="fundednext_f1", verified_fee="1.88", cash_only_entry="0.94"
        )
        self.assertEqual(code, 0, text)
        profiles = fleet.load_roster(self.config)[0]
        self.assertEqual(set(profiles), {"lucid_e1", "fundednext_f1"})
        self.assertEqual((profiles["fundednext_f1"]["turn"], profiles["fundednext_f1"]["cash"]), (1.88, 0.94))

    def test_other_aliases_follow_only_on_the_same_host(self):
        self.enroll("lucid_e2", "c" * 32)
        self.enroll("boxcar_f1", "e" * 32, host="chi2")
        self.fleet_pass("midday", NOW - timedelta(minutes=1))
        before = {a: fleet.parse_env(self.config / f"fleet.d/{a}.env") for a in ("lucid_e2", "boxcar_f1")}
        code, text = self.run_tool()
        self.assertEqual(code, 0, text)
        after = {a: fleet.parse_env(self.config / f"fleet.d/{a}.env") for a in before}
        pins = dict(REVISION="2", LIVE_EXPECTED_DLL_SHA256=DLL, LIVE_EXPECTED_MVID=LOADED, DISK_MVID=DISK)
        self.assertEqual(after, {"lucid_e2": before["lucid_e2"] | pins, "boxcar_f1": before["boxcar_f1"]})
        self.assertTrue((self.config / "fleet.d/lucid_e2.env").read_text().startswith("# [lucid_e2]\n"))

    def test_failure_at_any_write_restores_the_original(self):
        self.enroll("lucid_e2", "c" * 32)
        before, real = snapshot(self.config), cutover.write
        for fatal in range(1, 4):  # the funded env, the sibling env and fleet.json
            live = []

            def flaky(path, data, scratch):
                if scratch == self.config:
                    live.append(path.name)
                    if len(live) == fatal:
                        raise OSError(28, "No space left on device")
                real(path, data, scratch)

            with self.subTest(fatal=fatal), patch.object(cutover, "write", flaky):
                code, text = self.run_tool(now=NOW + timedelta(seconds=fatal))  # one backup folder per attempt
                self.assertEqual(code, 1, text)
                self.assertIn("ROLLED_BACK", text)
                after = snapshot(self.config)
                self.assertEqual({k: v for k, v in after.items() if not k.startswith("promote_backups")}, before)

    def test_failure_after_writing_restores_the_original(self):
        real = cutover.prove

        def fail_on_live(fleet_module, root, state):
            if root == self.config:
                self.assertFalse((root / "fleet.d/lucid_e1.env").exists(), "the failure must come after the writes")
                raise OSError(28, "No space left on device")
            return real(fleet_module, root, state)

        before = snapshot(self.config)
        with patch.object(cutover, "prove", fail_on_live):
            code, text = self.run_tool()
        self.assertEqual(code, 1)
        self.assertIn("ROLLED_BACK", text)
        self.assertIn("FAILED: No space left on device", text)
        after = snapshot(self.config)
        self.assertEqual({k: v for k, v in after.items() if not k.startswith("promote_backups")}, before)

    def test_command_line_with_a_loose_umask(self):
        # A separate process with the real clock and the documented isolated-mode flags.
        first = fleet.trading_day(cutover.utcnow() + timedelta(hours=1))
        while first.weekday() > 4 or first.isoformat() in self.registry["shortened"]:
            first += timedelta(days=1)
        result = subprocess.run(
            [sys.executable, "-I", "-B", KIT / "fleet_promote_cutover.py", *self.args(trade_date=first)],
            capture_output=True, text=True, timeout=30, preexec_fn=lambda: os.umask(0o002),
        )  # fmt: skip
        self.assertEqual(result.returncode, 0, result.stderr)
        for path in self.config.rglob("*"):
            self.assertEqual(path.stat().st_mode & 0o777, 0o700 if path.is_dir() else 0o600, path)
        backup = next((self.config / "promote_backups").iterdir())
        self.assertIn("BOT=FastEval50K", (backup / "fleet.d/lucid_e1.env").read_text())
        self.assertFalse(list(FLEET.rglob("__pycache__")), "the kit must not write beside Fleet")


def find_pwsh():
    """First PowerShell 7 that really starts. Set PWSH to choose one."""
    sdk = Path.home() / ".dotnet-sdk"
    env = dict(os.environ, POWERSHELL_TELEMETRY_OPTOUT="1", POWERSHELL_UPDATECHECK="Off", DOTNET_EnableDiagnostics="0")
    if sdk.is_dir():
        env.update(DOTNET_ROOT=str(sdk), PATH=str(sdk) + os.pathsep + env["PATH"])
    tools = sorted(Path("/mnt/data/tools").glob("powershell-7*/pwsh"), reverse=True)
    for path in filter(None, [os.environ.get("PWSH"), shutil.which("pwsh"), *tools, Path.home() / ".local/pwsh/pwsh"]):
        if Path(path).is_file():
            probe = subprocess.run([path, "-NoProfile", "-Version"], env=env, capture_output=True, timeout=60)
            if probe.returncode == 0:
                return str(path), env
    return None, env


PWSH, PWSH_ENV = find_pwsh()


@unittest.skipUnless(PWSH, "PowerShell 7 not installed")
class WindowsLab(unittest.TestCase):
    """A synthetic VPS built from the real Fleet scripts and strategy sources."""

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory(dir=TESTS, prefix="lab-")
        cls.addClassCleanup(tmp.cleanup)
        cls.template = Path(tmp.name) / "vps"
        nt, home = cls.template / "NinjaTrader 8", Path(tmp.name) / "home"
        home.mkdir()
        cls.env = dict(PWSH_ENV, HOME=str(home), DOTNET_CLI_HOME=str(home), LAB_FUNDED=FUNDED_ACCOUNT)
        custom = nt / "bin/Custom"
        (custom / "Strategies").mkdir(parents=True)
        shutil.copy(V47, custom / "Strategies")
        shutil.copy(V8, cls.template / "staged_v8.cs")
        # The compiled DLLs need only what Fleet's verifier reads: namespaces, classes and build banners.
        code = {
            bot: f'namespace NinjaTrader.NinjaScript.Strategies.{ns} {{ public class {bot} {{ public string B = "{bot} {build}, module "; }} }}'
            for bot, ns, build in (("FastEval50K", "FastEval", "v49"), ("FastFunded50K", "FastFunded", "v10"))
        }
        put(
            cls.template / "build.ps1",
            f"Add-Type -TypeDefinition '{code['FastEval50K']}' -OutputAssembly '{custom}/NinjaTrader.Custom.dll'\n"
            f"Add-Type -TypeDefinition '{''.join(code.values())}' -OutputAssembly '{cls.template}/compiled.dll'\n"
            f"Add-Type -TypeDefinition '{code['FastFunded50K']}' -OutputAssembly '{cls.template}/v8_only.dll'\n",
        )
        subprocess.run([PWSH, "-NoProfile", "-File", cls.template / "build.ps1"], env=cls.env, check=True, timeout=90)
        # Stand-in for the GUI helper that presses F5.
        put(cls.template / "compile.py", "import shutil, pathlib\nd = pathlib.Path(__file__).parent\n"
            "shutil.copyfile(d / 'compiled.dll', d / 'NinjaTrader 8/bin/Custom/NinjaTrader.Custom.dll')\n")  # fmt: skip
        put(cls.template / "bin/icacls.exe", '#!/bin/sh\nprintf \'%s\\n\' "$*" >>"$0.log"\nexit ${ICACLS_RC:-0}\n', 0o700)
        shutil.copytree(FLEET / "windows", cls.template / "fleet/windows")

        c = nt8.profile("lucid_e1")
        passed = nt8.request(c, trade=True)
        record = passed["record"].replace("confirmedProfit=19.0", "confirmedProfit=3025.0").replace("status=\n", "status=PASSED\n")
        stop = f"{DAY} 15:59:00.000 watchdog stopped, recovery required=False , stateOk=True, validated=True, run={nt8.RID}\n"
        cls.write_state(nt, c["bot"], EVAL_ACCOUNT, record, passed["log"] + stop)
        dll = custom / "NinjaTrader.Custom.dll"
        python = os.path.realpath(sys.executable)
        cls.write_config(
            cls.template,
            {"lucid_e1": (EVAL_ACCOUNT, OLD)},
            python=python,
            pythonSha256=hashlib.sha256(Path(python).read_bytes()).hexdigest(),
            dllSha256=hashlib.sha256(dll.read_bytes()).hexdigest(),
            diskMvid=nt8.DISK,
            loadedMvid=nt8.MVID,
        )

    @staticmethod
    def write_state(nt, bot, account, record, log):
        base = nt / bot / nt8.grammar.stem(account)
        for suffix, data in ((".txt", record), (".log", log), (".txt.heartbeat", "x=1\n"), (".lock", "")):
            put(base.with_name(base.name + suffix), data.replace(EVAL_ACCOUNT, account))

    @staticmethod
    def write_config(root, accounts, firm="lucid", **pins):
        path = root / "fleet/private/profiles.json"
        profiles = json.loads(path.read_text()) if path.exists() else {}
        profiles.update(pins)
        profiles["ntRoot"] = str(root / "NinjaTrader 8")
        profiles.setdefault("sources", {"FastEval50K": dict(build="v49", sha256=hashlib.sha256(V47.read_bytes()).hexdigest())})
        limits = dict(maxMicros=40, verifiedRoundTurn=1.0, cashOnlyEntryPerMicro=0.5, abandonRoom=300, stage2ReopenCT="")
        profiles["profiles"] = {alias: limits for alias in accounts}
        put(path, json.dumps(profiles, indent=2))
        rows = {
            alias: dict(bot="FastEval50K", account=account, stem=nt8.grammar.stem(account), binding=binding, stage="verified")
            for alias, (account, binding) in accounts.items()
        }
        put(
            root / "fleet/private/fleet_accounts.json",
            json.dumps(dict(schema=2, host="chi1", firm=firm, feed="tradovate", revision=1, contract="MNQ 03-27", accounts=rows)),
        )
        put(root / "fleet/private/hmac.key", "e" * 64)

    def vps(self):
        root = lab(self) / "vps"
        shutil.copytree(self.template, root)
        config = root / "fleet/private/profiles.json"
        put(config, config.read_text().replace(str(self.template), str(root)))
        return root

    def promote(self, root, *extra, window_check=False, meanwhile=None, **env):
        """Run the script. Extra arguments come as name, value pairs, with True for a switch."""
        args = {
            "-Firm": "lucid", "-EvalAlias": "lucid_e1", "-FundedAlias": "lucid_f1", "-FundedAccount": "env:LAB_FUNDED",
            "-StagedV8Path": root / "staged_v8.cs", "-NtDir": root / "NinjaTrader 8", "-FleetDir": root / "fleet",
            "-BackupRoot": root / "backups", "-CompileScript": root / "compile.py", "-SettleSeconds": "0",
            "-CompileTimeoutSeconds": "2",
        }  # fmt: skip
        args.update(zip(extra[::2], extra[1::2], strict=True))
        if not window_check:
            args["-SkipWindowCheck"] = True
        words = [str(x) for k, v in args.items() for x in ((k,) if v is True else (k, v))]
        run_env = dict(self.env, **env, PATH=str(root / "bin") + os.pathsep + self.env["PATH"])
        process = subprocess.Popen(
            [PWSH, "-NoProfile", "-NonInteractive", "-File", SCRIPT, *words],
            env=run_env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True,
        )  # fmt: skip
        if meanwhile:
            meanwhile(process)
        text = process.communicate(timeout=120)[0]
        for secret in PRIVATE:
            self.assertNotIn(secret, text, "an account ID or stem reached the console")
        for receipt in (root / "backups").glob("*/receipt.txt"):
            for secret in PRIVATE:
                self.assertNotIn(secret, receipt.read_text() + str(receipt))
        return process.returncode, text

    def handoff(self, text):
        return json.loads(text.strip().splitlines()[-1])


class PromotionTests(WindowsLab):
    """The Windows script, when it should succeed."""

    def test_syntax_and_window_boundaries(self):
        times = ["15:59:59", "16:00:00", "16:48:59", "16:49:00", "17:00:00", "04:10:00"]
        code = f"""
            $e = $null
            $ast = [Management.Automation.Language.Parser]::ParseFile('{SCRIPT}', [ref]$null, [ref]$e)
            if ($e.Count) {{ throw $e[0].Message }}
            $type = [Management.Automation.Language.FunctionDefinitionAst]
            $fn = $ast.Find({{ $args[0] -is $type -and $args[0].Name -eq 'Test-BreakWindow' }}, $true)
            . ([scriptblock]::Create($fn.Extent.Text))
            foreach ($t in '{"','".join(times)}') {{ "$t=$(Test-BreakWindow ([datetime]"2026-12-22 $t"))" }}"""
        result = subprocess.run([PWSH, "-NoProfile", "-Command", code], env=self.env, capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.split(), [f"{t}={t in ('16:00:00', '16:48:59')}" for t in times]
        )

    def test_window_is_enforced_by_default(self):
        root = self.vps()
        now = datetime.now(CT)
        inside = 960 <= now.hour * 60 + now.minute <= 1008
        code, text = self.promote(root, "-DryRun", True, window_check=True)
        self.assertEqual(code, 0 if inside else 1, text)
        self.assertEqual("REFUSE outside the 16:00-16:48 CT break" in text, not inside)

    def test_dry_run_changes_nothing(self):
        root = self.vps()
        before = snapshot(root)
        code, text = self.promote(root, "-DryRun", True)
        self.assertEqual(code, 0, text)
        self.assertEqual(snapshot(root), before)
        handoff = self.handoff(text)
        self.assertEqual((handoff["dryRun"], handoff["fundedBinding"], handoff["newHostRevision"]), (True, None, 2))

    def test_full_promotion(self):
        root = self.vps()
        nt, private = root / "NinjaTrader 8", root / "fleet/private"
        eval_files = {p.name: p.read_bytes() for p in (nt / "FastEval50K").iterdir()}
        before = json.loads((private / "profiles.json").read_text())
        code, text = self.promote(root)
        self.assertEqual(code, 0, text)

        handoff = self.handoff(text)
        self.assertEqual(
            list(handoff),
            ["evalAlias", "retiredBinding", "fundedAlias", "fundedBinding", "newHostRevision", "dllSha256", "diskMvid"],
        )
        self.assertEqual((handoff["evalAlias"], handoff["retiredBinding"]), ("lucid_e1", OLD))
        self.assertEqual((handoff["fundedAlias"], handoff["newHostRevision"]), ("lucid_f1", 2))
        self.assertRegex(handoff["fundedBinding"], r"\A[0-9a-f]{32}\Z")
        self.assertNotEqual(handoff["fundedBinding"], OLD)

        registry = json.loads((private / "fleet_accounts.json").read_text())
        self.assertEqual(registry["revision"], 2)
        self.assertEqual(
            registry["accounts"],
            {
                "lucid_f1": dict(
                    bot="FastFunded50K", account=FUNDED_ACCOUNT, stem="SYNTH_FUNDED_77",
                    binding=handoff["fundedBinding"], stage="verified",
                )
            },
        )  # fmt: skip
        dll = (nt / "bin/Custom/NinjaTrader.Custom.dll").read_bytes()
        after = json.loads((private / "profiles.json").read_text())
        self.assertEqual(handoff["dllSha256"], hashlib.sha256(dll).hexdigest())
        self.assertEqual((after["dllSha256"], after["diskMvid"]), (handoff["dllSha256"], handoff["diskMvid"]))
        self.assertEqual(after["sources"]["FastEval50K"], before["sources"]["FastEval50K"])
        self.assertEqual(
            after["sources"]["FastFunded50K"], dict(build="v10", sha256=hashlib.sha256(V8.read_bytes()).hexdigest())
        )
        self.assertEqual(
            after["profiles"],
            {"lucid_f1": dict(maxMicros=40, verifiedRoundTurn=1, cashOnlyEntryPerMicro=0.5, abandonRoom=300, stage2ReopenCT="")},
        )
        self.assertIn('"verifiedRoundTurn": 1.00', (private / "profiles.json").read_text())
        for key in ("ntRoot", "python", "pythonSha256", "loadedMvid"):
            self.assertEqual(after[key], before[key])

        self.assertEqual((nt / "bin/Custom/Strategies/FastFunded50K.cs").read_bytes(), V8.read_bytes())
        self.assertEqual((nt / "bin/Custom/Strategies/FastEval50K.cs").read_bytes(), V47.read_bytes())
        self.assertEqual(list((nt / "FastEval50K").iterdir()), [])
        self.assertEqual(list((nt / "FastFunded50K").iterdir()), [])
        archive = next((root / "backups").iterdir())
        self.assertRegex(archive.name, r"\Aeval_retired_lucid_e1_\d{8}T\d{6}Z\Z")
        self.assertEqual({p.name: p.read_bytes() for p in archive.glob("SYNTH_*")}, eval_files)
        self.assertEqual(json.loads((archive / "handoff.json").read_text()), handoff)
        self.assertEqual(json.loads((archive / "config_before/profiles.json").read_text()), before)
        self.assertFalse([p for p in root.rglob("*.tmp")])

        grants = (root / "bin/icacls.exe.log").read_text().splitlines()
        funded, custom = nt / "FastFunded50K", nt / "bin/Custom"
        user = os.uname().nodename.split(".")[0] + r"\fleetwatch_ro"
        self.assertEqual(
            grants,
            [
                f"{funded} /grant {user}:(RX)",
                f"{funded} /grant {user}:(OI)(R)",
                f"{custom / 'Strategies'} /grant {user}:(OI)(CI)(RX)",
                f"{custom / 'NinjaTrader.Custom.dll'} /grant {user}:(R)",
            ],
        )

    def test_other_evaluation_stays_and_older_v8_is_replaced(self):
        root = self.vps()
        nt = root / "NinjaTrader 8"
        source = nt / "FastEval50K" / nt8.grammar.stem(EVAL_ACCOUNT)
        self.write_state(nt, "FastEval50K", OTHER_ACCOUNT, Path(f"{source}.txt").read_text(), Path(f"{source}.log").read_text())
        self.write_config(root, {"lucid_e1": (EVAL_ACCOUNT, OLD), "lucid_e2": (OTHER_ACCOUNT, "c" * 32)})
        put(nt / "bin/Custom/Strategies/FastFunded50K.cs", "older build")
        kept = {p.name: p.read_bytes() for p in (nt / "FastEval50K").glob("SYNTH_OTHER_33.*")}
        code, text = self.promote(root)
        self.assertEqual(code, 0, text)
        self.assertEqual({p.name: p.read_bytes() for p in (nt / "FastEval50K").iterdir()}, kept)
        registry = json.loads((root / "fleet/private/fleet_accounts.json").read_text())
        self.assertEqual(set(registry["accounts"]), {"lucid_e2", "lucid_f1"})
        archive = next((root / "backups").iterdir())
        self.assertEqual((archive / "replaced_FastFunded50K.cs").read_text(), "older build")

    def test_fundednext_fees(self):
        root = self.vps()
        self.write_config(root, {"fundednext_e1": (EVAL_ACCOUNT, OLD)}, firm="fundednext")
        code, text = self.promote(
            root, "-Firm", "fundednext", "-EvalAlias", "fundednext_e1", "-FundedAlias", "fundednext_f1",
            "-VerifiedRoundTurn", "1.88", "-CashOnlyEntryPerMicro", "0.94",
        )  # fmt: skip
        self.assertEqual(code, 0, text)
        limits = json.loads((root / "fleet/private/profiles.json").read_text())["profiles"]["fundednext_f1"]
        self.assertEqual((limits["verifiedRoundTurn"], limits["cashOnlyEntryPerMicro"]), (1.88, 0.94))

    def test_missing_eval_source(self):
        # Alone, the evaluation's source may already be gone. Fleet then wants its pin gone too.
        root = self.vps()
        source = root / "NinjaTrader 8/bin/Custom/Strategies/FastEval50K.cs"
        source.unlink()
        put(root / "compile.py", (root / "compile.py").read_text().replace("compiled.dll", "v8_only.dll"))
        code, text = self.promote(root)
        self.assertEqual(code, 0, text)
        sources = json.loads((root / "fleet/private/profiles.json").read_text())["sources"]
        self.assertEqual(set(sources), {"FastFunded50K"})

        # Another evaluation still needs it.
        root = self.vps()
        (root / "NinjaTrader 8/bin/Custom/Strategies/FastEval50K.cs").unlink()
        self.write_config(root, {"lucid_e1": (EVAL_ACCOUNT, OLD), "lucid_e2": (OTHER_ACCOUNT, "c" * 32)})
        code, text = self.promote(root)
        self.assertEqual(code, 1, text)
        self.assertIn("FastEval50K.cs is missing but another evaluation still needs it", text)

    def test_observe_stage_and_account_file(self):
        root = self.vps()
        put(root / "account.txt", FUNDED_ACCOUNT + "\r\n")
        code, text = self.promote(root, "-Stage", "observe", "-FundedAccount", f"file:{root}/account.txt")
        self.assertEqual(code, 0, text)
        profiles = json.loads((root / "fleet/private/profiles.json").read_text())["profiles"]
        self.assertEqual(
            profiles["lucid_f1"],
            dict(maxMicros=1, verifiedRoundTurn=-1, cashOnlyEntryPerMicro=-1, abandonRoom=300, stage2ReopenCT=""),
        )


class RefusalTests(WindowsLab):
    """The Windows script, when it must refuse without touching a file."""

    def refuse_all(self, cases):
        """Each case is (expected message, change to the host, extra arguments or one environment pair)."""

        def run(case):
            message, change, extra = case
            root = self.vps()
            if change:
                change(root)
            env = dict([extra]) if extra and extra[0].isupper() else {}
            args = [str(root / "NinjaTrader 8/x") if x == "NT" else x for x in ([] if env else extra)]
            before = snapshot(root)
            code, text = self.promote(root, *args, **env)
            return message, code, text, snapshot(root) == before

        with ThreadPoolExecutor(4) as pool:
            for message, code, text, unchanged in pool.map(run, cases):
                with self.subTest(message=message):
                    self.assertEqual(code, 1, text)
                    self.assertIn(message, text)
                    self.assertTrue(unchanged, "a refusal changed files")

    def test_refuses_bad_host_state(self):
        stem = nt8.grammar.stem(EVAL_ACCOUNT)

        def edit(name, old, new):
            def change(root):
                path = root / "NinjaTrader 8/FastEval50K" / (stem + name)
                self.assertIn(old, path.read_text())
                put(path, path.read_text().replace(old, new))

            return change

        def add(path, data="x"):
            return lambda root: put(root / path, data)

        exposed = "signed strategy 1, PositionAccount 1, account row 1, ledger 1, other exposure False: agree\n"
        exposed += f"{DAY} 15:59:00.000 watchdog stopped"
        pending = "recoveryRequired=1\npendingSignal=FPL2_" + "a" * 32 + f"\npendingDate={DAY}\n"

        def recovery(root):
            edit(".txt", "recoveryRequired=0\npendingSignal=\npendingDate=\n", pending)(root)
            edit(".txt", "status=PASSED", "status=RECOVERY")(root)

        self.refuse_all([
            ("unreconciled trade", recovery, ()),
            ("status is '', not PASSED", edit(".txt", "status=PASSED", "status="), ()),
            ("does not end with a clean stop", edit(".log", "recovery required=False , stateOk=True, validated=True, run=" + nt8.RID, "x"), ()),
            ("does not end flat", edit(".log", "watchdog stopped", exposed), ()),
            ("unreleased manual HOLD", add(f"NinjaTrader 8/FastEval50K/{stem}.manual"), ()),
            ("1 unregistered file(s)", add("NinjaTrader 8/FastEval50K/SYNTH_STRAY.log"), ()),
            ("1 unregistered file(s)", add("NinjaTrader 8/FastFunded50K/SYNTH_FUNDED_77.lock"), ()),
            ("missing, extra or invalid state files", lambda root: (root / f"NinjaTrader 8/FastEval50K/{stem}.txt.heartbeat").unlink(), ()),
            ("not FastFunded50K v10", add("staged_v8.cs", V8.read_bytes() + b"\n"), ()),
            ("FastEval50K.cs does not match", add("NinjaTrader 8/bin/Custom/Strategies/FastEval50K.cs", V47.read_bytes() + b"\n"), ()),
            ("FastFunded50K_old.cs", add("NinjaTrader 8/bin/Custom/Strategies/FastFunded50K_old.cs"), ()),
            ("does not validate", add("fleet/private/fleet_accounts.json", "{}"), ()),
        ])

    def test_refuses_bad_arguments(self):
        self.refuse_all([
            ("the funded account is the evaluation account", None, ("LAB_FUNDED", EVAL_ACCOUNT)),
            ("blank, numeric, DEMO, Sim", None, ("LAB_FUNDED", "1234567")),
            ("source is empty", None, ("LAB_FUNDED", " ")),
            ("never the account ID itself", None, ("-FundedAccount", FUNDED_ACCOUNT)),
            ("lucid_e2 is not enrolled", None, ("-EvalAlias", "lucid_e2")),
            ("must look like lucid_f1", None, ("-FundedAlias", "boxcar_f1")),
            ("enrolled for lucid, not boxcar", None, ("-Firm", "boxcar")),
            ("-NtDir differs", None, ("-NtDir", str(TESTS))),
            ("-BackupRoot is inside", None, ("-BackupRoot", "NT")),
            ("Fleet rejects the new enrollment", None, ("-CashOnlyEntryPerMicro", "0.10")),
            ("Fleet rejects the new enrollment", None, ("-VerifiedRoundTurn", "1.005")),
            ("Fleet rejects the new enrollment", None, ("-Stage", "observe", "-MaxMicros", "40")),
        ])

    def test_rehearsal_on_a_live_evaluation(self):
        # The README promises exactly these three refusals while the evaluation is still trading.
        root = self.vps()
        base = root / "NinjaTrader 8/FastEval50K" / nt8.grammar.stem(EVAL_ACCOUNT)
        for suffix, old, new in ((".txt", "status=PASSED", "status="), (".log", "watchdog stopped", "waiting: x")):
            path = Path(f"{base}{suffix}")
            put(path, path.read_text().replace(old, new))
        with open(f"{base}.lock", "r+b") as held:
            fcntl.flock(held, fcntl.LOCK_EX)  # .NET's FileShare.None uses the same lock on Linux
            code, text = self.promote(root, "-DryRun", True)
        self.assertEqual(code, 1, text)
        self.assertEqual(
            re.findall(r"REFUSE (.*)", text),
            [
                "lucid_e1 still holds its lock, disable its strategy row",
                "lucid_e1 status is '', not PASSED",
                "the lucid_e1 log does not end with a clean stop",
            ],
        )

    def test_pin_needs_a_running_row(self):
        root = self.vps()
        pin = ("-PinLoadedMvid", True)
        self.assertIn("lucid_f1 is not enrolled", self.promote(root, *pin)[1])
        self.assertEqual(self.promote(root)[0], 0)
        self.assertIn("lucid_f1 has never been enabled", self.promote(root, *pin)[1])
        put(root / "NinjaTrader 8/FastFunded50K/SYNTH_FUNDED_77.lock", "")
        before = snapshot(root)
        code, text = self.promote(root, *pin)
        self.assertEqual(code, 1, text)
        self.assertIn("lucid_f1 is not running", text)
        self.assertEqual(snapshot(root), before)


class RollbackTests(WindowsLab):
    """The Windows script, when it fails partway."""

    def test_failures_roll_back(self):
        def compile_fails(root):
            put(root / "compile.py", "raise SystemExit(4)\n")

        def commit_fails(root):
            (root / "fleet/private").chmod(0o500)  # the replacement file cannot be created
            self.addCleanup((root / "fleet/private").chmod, 0o700)

        def second_write_fails(root):
            (root / "fleet/private/fleet_accounts.json.promote.tmp").mkdir()  # profiles.json is already replaced

        cases = [
            ("no verified FastFunded50K v10 build", compile_fails, {}, False),
            ("icacls could not grant", None, {"ICACLS_RC": "5"}, True),
            ("is denied", commit_fails, {}, True),
            ("is denied", second_write_fails, {}, True),
        ]

        def run(case):
            message, change, env, compiled = case
            root = self.vps()
            if change:
                change(root)
            watched = [root / "NinjaTrader 8/FastEval50K", root / "fleet/private"]
            before = [contents(p) for p in watched]
            code, text = self.promote(root, **env)
            installed = (root / "NinjaTrader 8/bin/Custom/Strategies/FastFunded50K.cs").exists()
            return case, code, text, [contents(p) for p in watched] == before, installed

        with ThreadPoolExecutor(4) as pool:
            for (message, _, _, compiled), code, text, restored, installed in pool.map(run, cases):
                with self.subTest(message=message):
                    self.assertEqual(code, 1, text)
                    self.assertIn(message, text)
                    self.assertIn("ROLLED_BACK", text)
                    self.assertTrue(restored, "state files or config were not restored")
                    self.assertEqual(installed, compiled)

    def test_ctrl_c_is_undone(self):
        root = self.vps()
        source = root / "NinjaTrader 8/bin/Custom/Strategies/FastFunded50K.cs"
        put(root / "compile.py", "import time\ntime.sleep(30)\n")
        watched = [root / "NinjaTrader 8/FastEval50K", root / "fleet/private"]
        before = [snapshot(p) for p in watched]

        def interrupt(process):
            deadline = time.monotonic() + 30
            while not source.exists() and time.monotonic() < deadline:
                time.sleep(0.1)
            self.assertTrue(source.exists(), "v10 was never installed")
            time.sleep(1)  # let the compile helper start
            os.killpg(process.pid, signal.SIGINT)  # like a terminal, which signals the whole group

        _, text = self.promote(root, meanwhile=interrupt)  # PowerShell itself exits 0 after Ctrl+C
        self.assertIn("ROLLED_BACK", text)
        self.assertRegex(text, r"RESULT=FAILED interrupted\s*\Z", "no handoff may follow an interrupted run")
        self.assertFalse(source.exists())
        self.assertEqual([snapshot(p) for p in watched], before)

    def test_rerun_after_a_rollback_succeeds(self):
        root = self.vps()
        self.assertEqual(self.promote(root, ICACLS_RC="5")[0], 1)
        code, text = self.promote(root)
        self.assertEqual(code, 0, text)
        self.assertIn("v10 build already installed", text)


@unittest.skipUnless(PWSH, "PowerShell 7 not installed")
class ChainTests(unittest.TestCase):
    """Both tools, then Fleet's own Linux check reading the promoted host through its real dispatcher."""

    def test_windows_to_linux(self):
        WindowsLab.setUpClass()
        self.addCleanup(WindowsLab.doClassCleanups)
        windows, linux = WindowsLab(), CutoverTests()
        for case in (windows, linux):
            self.addCleanup(case.doCleanups)
        linux.setUp()
        root = windows.vps()
        nt = root / "NinjaTrader 8"
        # Only this test may run a process with this name: Fleet insists on exactly one.
        shutil.copy("/bin/sleep", root / "NinjaTrader")
        process = subprocess.Popen([root / "NinjaTrader", "90"])
        self.addCleanup(process.wait)
        self.addCleanup(process.kill)

        def press_f5(_):  # no compile helper, so the script waits for the operator
            source = nt / "bin/Custom/Strategies/FastFunded50K.cs"
            deadline = time.monotonic() + 30
            while not source.exists() and time.monotonic() < deadline:
                time.sleep(0.1)
            subprocess.run([sys.executable, root / "compile.py"], check=True)

        manual = ("-CompileScript", "", "-CompileTimeoutSeconds", "30")
        code, text = windows.promote(root, *manual, meanwhile=press_f5)
        self.assertEqual(code, 0, text)
        self.assertIn("press F5", text)
        handoff = windows.handoff(text)

        # The funded row starts: NT8 writes its files, holds the lock and refreshes the heartbeat.
        c = nt8.profile("lucid_f1")
        now = datetime.now(nt8.UTC)
        today, base = fleet.trading_day(now).isoformat(), nt / "FastFunded50K/SYNTH_FUNDED_77"
        started = (now - timedelta(seconds=15)).astimezone(CT).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        d = nt8.request(c)
        log = "".join(started + line[23:] for line in d["log"].splitlines(keepends=True))
        log = log.replace(DAY, today).replace(d["base"], str(base)).replace(nt8.MVID, LOADED)
        windows.write_state(nt, "FastFunded50K", FUNDED_ACCOUNT, d["record"].replace(DAY, today), log.replace(EVAL_ACCOUNT, FUNDED_ACCOUNT))
        stopped = threading.Event()

        def heartbeat():
            while not stopped.is_set():
                sample = nt8.request(c, now=datetime.now(nt8.UTC))["samples"][1]["text"]
                put(nt / "beat", sample)
                os.replace(nt / "beat", f"{base}.txt.heartbeat")
                stopped.wait(1)

        beat = threading.Thread(target=heartbeat)
        beat.start()
        self.addCleanup(beat.join)
        self.addCleanup(stopped.set)

        held = Path(f"{base}.lock").open("r+b")
        self.addCleanup(held.close)
        fcntl.flock(held, fcntl.LOCK_EX)
        # Linux needs the pin on disk, not the end of the script's own 7-second state read.
        profiles, evidence = root / "fleet/private/profiles.json", []

        def cut_over(_):
            deadline = time.monotonic() + 30
            while LOADED not in profiles.read_text() and time.monotonic() < deadline:
                time.sleep(0.1)
            evidence.append(self.linux_side(linux, root, handoff, now))

        code, text = windows.promote(root, "-PinLoadedMvid", True, meanwhile=cut_over)
        self.assertEqual(code, 0, text)
        self.assertIn("FLEET_VERIFY=OK", text)
        self.assertEqual(windows.handoff(text)["loadedMvid"], LOADED)
        if fleet.trading_day(now).weekday() > 4:  # Fleet itself refuses evidence on a weekend
            return
        result = evidence[0]
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        wire = json.loads(result.stdout)
        self.assertEqual((wire["alias"], wire["build"], wire["issues"]), ("lucid_f1", "v10", []))
        self.assertEqual(wire["loadedMvid"], LOADED)
        for secret in PRIVATE:
            self.assertNotIn(secret, result.stdout)

    def linux_side(self, linux, root, handoff, now):
        # Linux starts with the evaluation enrolled and a healthy saved cursor.
        self.assertTrue(linux.fleet_pass("midday", NOW - timedelta(minutes=1))[0])
        first = fleet.trading_day(datetime.now(nt8.UTC) + timedelta(hours=1))
        while first.weekday() > 4 or first.isoformat() in linux.registry["shortened"]:
            first += timedelta(days=1)
        code, text = linux.run_tool(
            now=datetime.now(nt8.UTC), funded_binding=handoff["fundedBinding"], new_revision=handoff["newHostRevision"],
            dll_sha256=handoff["dllSha256"], disk_mvid=handoff["diskMvid"], loaded_mvid=LOADED, trade_date=first,
        )  # fmt: skip
        self.assertEqual(code, 0, text)
        self.assertIn(handoff["retiredBinding"], text)

        # Real Fleet, real dispatcher, verifier, reader and replay. Only the SSH hop is replaced.
        ssh = linux.lab / "ssh"
        put(ssh, f"""#!/bin/sh
for request; do :; done
SSH_ORIGINAL_COMMAND="$request" exec '{PWSH}' -NoProfile -NonInteractive -File '{root}/fleet/windows/ssh_dispatch_fleet.ps1'
""", 0o700)  # fmt: skip
        env = dict(
            WindowsLab.env, FLEET_CONFIG_DIR=str(linux.config), FLEET_STATE_DIR=str(linux.state), FLEET_SSH_BIN=str(ssh)
        )
        return subprocess.run(
            [FLEET / "linux/fleet_check.sh", "evidence", "lucid_f1"], env=env, capture_output=True, text=True, timeout=40
        )


class RunbookTests(unittest.TestCase):
    """The README's row table must match the strategy source, property by property."""

    def test_row_table_matches_source(self):
        source = V8.read_text()
        defaults = dict(re.findall(r"^ {16}(\w+) = ([^;]+);", source.split("State == State.SetDefaults")[1].split("State.Configure")[0], re.M))
        exposed = re.findall(r"\[NinjaScriptProperty\](?:\s*\[[^\n]+\])*\s*public \S+ (\w+)", source)
        rows = re.findall(r"^\| `(\w+)` \| ([^|]+) \| ([^|]+) \|", (KIT / "README.md").read_text(), re.M)
        table = {name: (dry.strip(), live.strip()) for name, dry, live in rows}
        self.assertEqual(set(exposed) - set(table), set(), "strategy properties missing from the README")

        def clean(text):
            text = re.sub(r"[*`,$]|\w+\.(?=[A-Z])", "", text).strip()
            text = {"": "", '""': "", "empty": "", "true": "True", "false": "False"}.get(text, text)
            try:
                return float(text)
            except ValueError:
                return re.sub(r"\W", "", text).lower()

        changed = dict(MaxMicros=(1, 40), DrillOnly=("true", "false"), VerifiedRoundTurn=(-1, 1), CashOnlyEntryPerMicro=(-1, 0.5))
        for name, (dry, live) in table.items():
            if name in ("ChainStart",) or name not in defaults:
                continue
            with self.subTest(property=name):
                want = changed.get(name, (clean(defaults[name]),) * 2)
                self.assertEqual((clean(dry), clean(live)), want)
        self.assertIn("private int FundedVersion => 11;", source)
        self.assertNotIn("FundedVersion", table)

    def test_kit_holds_no_private_values(self):
        for path in (SCRIPT, KIT / "fleet_promote_cutover.py", KIT / "README.md", Path(__file__)):
            text = path.read_text()
            self.assertNotRegex(text, r"\b(?!0\.0\.0\.0|127\.)(?:\d{1,3}\.){3}\d{1,3}\b", path.name)
            self.assertNotRegex(text, r"BEGIN [A-Z ]*PRIVATE KEY|ssh-(?:rsa|ed25519) AAAA", path.name)
        allowed = {fleet.SOURCES[b][1] for b in ("FastEval50K", "FastFunded50K")}
        for path in (SCRIPT, KIT / "fleet_promote_cutover.py", KIT / "README.md"):
            self.assertLessEqual(set(re.findall(r"\b[0-9a-f]{64}\b", path.read_text())), allowed)


if __name__ == "__main__":
    unittest.main()
