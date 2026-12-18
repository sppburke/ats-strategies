#!/usr/bin/env python3
"""Comprehensive offline tests for live_watch/ using stubs and real pwsh (no network, no real VPS/wake)."""
from datetime import datetime, timedelta, timezone
import json
import os
import re
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from zoneinfo import ZoneInfo

TESTS_DIR = Path(__file__).resolve().parent
KIT_DIR = TESTS_DIR.parent
sys.path.insert(0, str(TESTS_DIR))
sys.path.insert(0, str(KIT_DIR))

from fixture import (
    LiveFixture,
    MVID,
    RAW_ACCOUNT,
    RID,
    START_BALANCE,
    STEM,
    SYNTH_USER,
    ct_to_utc,
    fmt_utc7,
    sha256_bytes,
)

BOT = KIT_DIR.parent.parent if KIT_DIR.parent.name == "impl_livewatch" else KIT_DIR.parent
sys.path.append(str(BOT / "ord_fe/tests"))
import bracket_fixture

CT = ZoneInfo("America/Chicago")
PWSH_BIN = str(Path.home() / ".local/pwsh/pwsh")
DOTNET_ROOT = str(Path.home() / ".dotnet-sdk")
SETUP_HOST_MD = BOT / "impl_livehost/SETUP_HOST.md"


def pwsh_env(extra=None):
    env = dict(os.environ)
    env["DOTNET_ROOT"] = DOTNET_ROOT
    env["PATH"] = DOTNET_ROOT + os.pathsep + env.get("PATH", "")
    if extra:
        env.update(extra)
    return env


class LiveWatchTests(unittest.TestCase):
    def setUp(self):
        # Strictly outside any git repo (under /tmp) so live_check.sh's outside-repo guard passes
        self._td = tempfile.TemporaryDirectory(prefix="live_watch_test_")
        self.addCleanup(self._td.cleanup)
        self.tmp = Path(self._td.name)
        self.run_dir = self.tmp / "private_run"
        self.cfg_dir = self.tmp / "cfg"
        self.cfg_dir.mkdir(mode=0o700)
        self.key_file = self.cfg_dir / "ro_key"
        self.key_file.write_text("SYNTHETIC-KEY-NOT-REAL\n", encoding="utf-8")
        self.key_file.chmod(0o600)
        self.known_hosts = self.cfg_dir / "known_hosts"
        self.known_hosts.write_text("192.0.2.10 ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAISYNTHETIC\n", encoding="utf-8")
        self.known_hosts.chmod(0o600)
        self.ssh_log = self.tmp / "ssh_calls.jsonl"
        self.wake_log = self.tmp / "wake_calls.tsv"
        self.stdout_file = self.tmp / "stub_state_read.txt"
        self.raw_log_file = self.tmp / "stub_raw_log.txt"
        self.env_file = self.cfg_dir / "live.env"

    def write_live_env(self, extra: dict = None, run_dir: Path = None):
        cfg = {
            "LIVE_SSH_HOST": "192.0.2.10",
            "LIVE_SSH_USER": "livewatch_ro",
            "LIVE_SSH_PORT": "22",
            "LIVE_SSH_KEY": str(self.key_file),
            "LIVE_KNOWN_HOSTS": str(self.known_hosts),
            "LIVE_RUN_DIR": str(run_dir or self.run_dir),
            "LIVE_SSH_TIMEOUT": "15",
            "LIVE_SHORTENED_FILE": str(KIT_DIR / "shortened.txt"),
            "LIVE_EXPECTED_START_BALANCE": "50000",
            "LIVE_EXPECTED_COST_PER_MICRO": "2.0",
            "LIVE_MAX_HB_AGE": "30",
        }
        if extra:
            cfg.update(extra)
        text = "".join(f"{k}={v}\n" for k, v in cfg.items())
        self.env_file.write_text(text, encoding="utf-8")
        self.env_file.chmod(0o600)

    def assert_no_leaks(self, text: str, extra_secrets=()):
        forbidden = [
            RAW_ACCOUNT,
            STEM,
            SYNTH_USER,
            "recovery marker installed",
            "cash expected ",
            "watchdog started",
            "submitting ",
            "secret_stderr_marker",
            "synthetic_secret_hold",
        ] + list(extra_secrets)
        for tok in forbidden:
            self.assertNotIn(tok, text, f"Leaked forbidden token {tok!r} in output:\n{text}")

    def run_check(
        self,
        slot: str,
        bot: str,
        now_ct: datetime,
        fixture: LiveFixture = None,
        ssh_mode: str = "file",
        ssh_rc: int = 0,
        hb_age_sec: float = 4.0,
        stalled: bool = False,
        hb_missing: bool = False,
        rec_overrides: dict = None,
        dynamic_slice: bool = True,
        extra_env: dict = None,
        raw_override: str = None,
    ):
        if raw_override is not None:
            self.stdout_file.write_text(raw_override, encoding="utf-8")
            dynamic_slice = False
        elif fixture is not None and ssh_mode == "file":
            self.stdout_file.write_text(
                fixture.render_state_read(
                    now_ct,
                    since_line=0,
                    hb_age_sec=hb_age_sec,
                    stalled=stalled,
                    hb_missing=hb_missing,
                    rec_overrides=rec_overrides,
                ),
                encoding="utf-8",
            )
            self.raw_log_file.write_text("\n".join(fixture.log) + ("\n" if fixture.log else ""), encoding="utf-8")

        env = pwsh_env(
            {
                "LIVE_ENV": str(self.env_file),
                "LIVE_SSH_BIN": str(TESTS_DIR / "stub_ssh.py"),
                "LIVE_WAKE_BIN": str(TESTS_DIR / "stub_wake.sh"),
                "LIVE_PYTHON_BIN": sys.executable,
                "LIVE_NOW_UTC": fmt_utc7(ct_to_utc(now_ct)),
                "STUB_SSH_LOG": str(self.ssh_log),
                "STUB_WAKE_LOG": str(self.wake_log),
                "STUB_SSH_MODE": ssh_mode,
                "STUB_SSH_RC": str(ssh_rc),
                "STUB_SSH_STDOUT_FILE": str(self.stdout_file),
                "STUB_SSH_RAW_LOG_FILE": str(self.raw_log_file),
                "STUB_SSH_DYNAMIC_SLICE": "1" if dynamic_slice else "0",
            }
        )
        if extra_env:
            env.update(extra_env)

        p = subprocess.run(
            ["/bin/bash", str(KIT_DIR / "live_check.sh"), slot, bot],
            env=env,
            capture_output=True,
            text=True,
            timeout=45,
        )
        # Never leak account, username, or log lines to stdout, stderr, wake.sh, or evidence.json
        self.assert_no_leaks(p.stdout + "\n" + p.stderr)
        if self.wake_log.exists():
            self.assert_no_leaks(self.wake_log.read_text(encoding="utf-8"))
        for ev in self.run_dir.rglob("evidence.json"):
            self.assert_no_leaks(ev.read_text(encoding="utf-8"))
        for sm in self.run_dir.rglob("summary.txt"):
            self.assert_no_leaks(sm.read_text(encoding="utf-8"))
        return p

    def wake_entries(self):
        if not self.wake_log.exists():
            return []
        out = []
        for ln in self.wake_log.read_text(encoding="utf-8").splitlines():
            kind, msg = ln.split("\t", 1)
            out.append((kind, msg))
        return out

    def ssh_calls(self):
        if not self.ssh_log.exists():
            return []
        return [json.loads(ln) for ln in self.ssh_log.read_text(encoding="utf-8").splitlines()]

    # ---- 1. Normal day (FastEval50K, Sun evening start + all 5 weekday checks + incremental offsets) ----
    def test_01_normal_day_fasteval(self):
        fx = LiveFixture(bot="FastEval50K", build="v45", day="2026-12-21", start_ct="2026-12-20T17:02:00")
        self.write_live_env(
            {
                "LIVE_EXPECTED_VERIFIED_FEE": "1.00",
                "LIVE_EXPECTED_MAX_MICROS": "40",
                "LIVE_EXPECTED_BUILD": "v45",
                "LIVE_EXPECTED_MVID": MVID,
                "LIVE_EXPECTED_SOURCE_SHA256": sha256_bytes(fx.source_bytes),
                "LIVE_EXPECTED_DLL_SHA256": sha256_bytes(fx.dll_bytes),
            }
        )

        # Sunday 17:05 CT night-slot start check
        p = self.run_check("night", "FastEval50K", datetime.fromisoformat("2026-12-20T17:05:00"), fx)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(p.stdout.splitlines(), ["LIVE OK FastEval50K night"])

        # Night trade completes before 08:30 CT
        fx.trade("night", datetime.fromisoformat("2026-12-21T02:10:00"), side=1, qty=3, entry_price=25000.0, exit_price=25015.0)
        p = self.run_check("morning", "FastEval50K", datetime.fromisoformat("2026-12-21T08:31:00"), fx)
        self.assertEqual(p.returncode, 0, p.stdout)
        self.assertEqual(p.stdout.splitlines(), ["LIVE OK FastEval50K morning"])

        p = self.run_check("night", "FastEval50K", datetime.fromisoformat("2026-12-21T08:35:00"), fx)
        self.assertEqual(p.returncode, 0, p.stdout)
        self.assertEqual(p.stdout.splitlines(), ["LIVE OK FastEval50K night"])

        # Open short trade + midday long trade
        fx.trade("open", datetime.fromisoformat("2026-12-21T09:15:00"), side=-1, qty=2, entry_price=25100.0, exit_price=25085.0)
        p = self.run_check("open", "FastEval50K", datetime.fromisoformat("2026-12-21T11:20:00"), fx)
        self.assertEqual(p.returncode, 0, p.stdout)
        self.assertEqual(p.stdout.splitlines(), ["LIVE OK FastEval50K open"])

        fx.trade("midday", datetime.fromisoformat("2026-12-21T12:30:00"), side=1, qty=4, entry_price=25050.0, exit_price=25060.0)
        p = self.run_check("midday", "FastEval50K", datetime.fromisoformat("2026-12-21T14:35:00"), fx)
        self.assertEqual(p.returncode, 0, p.stdout)
        self.assertEqual(p.stdout.splitlines(), ["LIVE OK FastEval50K midday"])

        p = self.run_check("close", "FastEval50K", datetime.fromisoformat("2026-12-21T15:35:00"), fx)
        self.assertEqual(p.returncode, 0, p.stdout)
        self.assertEqual(p.stdout.splitlines(), ["LIVE OK FastEval50K close"])

        # Verify incremental SSH commands advanced SinceLine and wake.sh received every line
        cmds = [c["cmd"] for c in self.ssh_calls()]
        self.assertEqual(cmds[0], "state FastEval50K")
        self.assertTrue(all(c.startswith("state FastEval50K ") for c in cmds[1:]), cmds)
        offsets = [int(c.split()[2]) for c in cmds[1:]]
        self.assertEqual(offsets, sorted(offsets))
        self.assertGreater(offsets[-1], offsets[0])

        wakes = self.wake_entries()
        self.assertEqual(len(wakes), 6)
        self.assertTrue(all(k == "live" and m.startswith("LIVE OK FastEval50K ") for k, m in wakes))

    # ---- 2. Normal day (FastFunded50K v5 preset 11 + payout reminder + night slot refused) ----
    def test_02_normal_day_fastfunded_and_payout_reminder(self):
        fx = LiveFixture(
            bot="FastFunded50K",
            build="v5",
            day="2026-12-21",
            start_ct="2026-12-20T17:02:00",
            opening_cash=54700.0,
            opening_floor=100.0,
            startup_conn_pair=True,
        )
        self.write_live_env({"LIVE_EXPECTED_BUILD": "v5", "LIVE_EXPECTED_VERIFIED_FEE": "1.00"})

        p = self.run_check("morning", "FastFunded50K", datetime.fromisoformat("2026-12-21T08:31:00"), fx)
        self.assertEqual(p.returncode, 0, p.stdout)
        self.assertEqual(p.stdout.splitlines(), ["LIVE OK FastFunded50K morning"])

        fx.trade("open", datetime.fromisoformat("2026-12-21T09:15:00"), side=1, qty=2, entry_price=25000.0, exit_price=25010.0)
        p = self.run_check("open", "FastFunded50K", datetime.fromisoformat("2026-12-21T11:20:00"), fx)
        self.assertEqual(p.returncode, 0, p.stdout)

        p = self.run_check("close", "FastFunded50K", datetime.fromisoformat("2026-12-21T15:35:00"), fx)
        self.assertEqual(p.returncode, 0, p.stdout)

        # Verify payout reminder counted in evidence.json
        evs = sorted(self.run_dir.rglob("evidence.json"))
        ev_data = json.loads(evs[-1].read_text(encoding="utf-8"))
        self.assertGreaterEqual(ev_data["counts"]["payoutReminders"], 1)

        # Funded night slot must fail closed
        p = self.run_check("night", "FastFunded50K", datetime.fromisoformat("2026-12-21T08:35:00"), fx)
        self.assertEqual(p.returncode, 1)
        self.assertIn("invalid slot for funded", p.stdout)

    # ---- 3. HOLD, manual HOLD, safety fault, terminal status (unexpected vs expected) ----
    def test_03_hold_and_terminal_statuses(self):
        fx = LiveFixture(bot="FastEval50K", day="2026-12-21", start_ct="2026-12-20T17:02:00")
        fx.note(datetime.fromisoformat("2026-12-21T08:10:00"), "HOLD: synthetic_secret_hold reason (no new entries until restart)")
        fx.hb_overrides["held"] = "True"
        self.write_live_env()

        p = self.run_check("night", "FastEval50K", datetime.fromisoformat("2026-12-21T08:35:00"), fx)
        self.assertEqual(p.returncode, 1)
        self.assertEqual(len(p.stdout.splitlines()), 1)
        self.assertTrue(p.stdout.startswith("LIVE ATTENTION FastEval50K night: "))
        self.assertIn("HOLD", p.stdout)
        self.assertNotIn("synthetic_secret_hold", p.stdout)

        # Manual switch present + manualHold
        fx2 = LiveFixture(bot="FastEval50K", day="2026-12-21", start_ct="2026-12-20T17:02:00")
        fx2.manual_present = True
        fx2.hb_overrides["held"] = "True"
        fx2.hb_overrides["manualHold"] = "True"
        p = self.run_check("open", "FastEval50K", datetime.fromisoformat("2026-12-21T11:20:00"), fx2)
        self.assertEqual(p.returncode, 1)
        self.assertIn("manual switch present", p.stdout)
        self.assertIn("manual HOLD", p.stdout)

        # Unexpected terminal status PASSED -> ATTENTION; expected PASSED -> OK
        fx3 = LiveFixture(bot="FastEval50K", day="2026-12-21", start_ct="2026-12-20T17:02:00", opening_cash=53050.0, opening_floor=100.0)
        fx3.status = "PASSED"
        fx3.log.clear()
        fx3._emit_startup(startup_conn_pair=False)
        p = self.run_check("close", "FastEval50K", datetime.fromisoformat("2026-12-21T15:35:00"), fx3)
        self.assertEqual(p.returncode, 1)
        self.assertIn("status PASSED", p.stdout)

        self.write_live_env({"LIVE_EXPECTED_STATUS": "PASSED"})
        p = self.run_check("close", "FastEval50K", datetime.fromisoformat("2026-12-21T15:35:00"), fx3)
        self.assertEqual(p.returncode, 0, p.stdout)
        self.assertEqual(p.stdout.splitlines(), ["LIVE OK FastEval50K close"])

    # ---- 4. Stale heartbeat, stalled heartbeat, missing heartbeat, NT not running ----
    def test_04_stale_stalled_missing_heartbeat_and_nt_down(self):
        fx = LiveFixture(bot="FastEval50K", day="2026-12-21", start_ct="2026-12-20T17:02:00")
        self.write_live_env()

        # Stale (> 30s)
        p = self.run_check("open", "FastEval50K", datetime.fromisoformat("2026-12-21T11:20:00"), fx, hb_age_sec=45.0)
        self.assertEqual(p.returncode, 1)
        self.assertEqual(p.stdout.splitlines(), ["LIVE ATTENTION FastEval50K open: stale heartbeat"])

        # Stalled (identical hb1/hb2)
        p = self.run_check("open", "FastEval50K", datetime.fromisoformat("2026-12-21T11:20:00"), fx, hb_age_sec=4.0, stalled=True)
        self.assertEqual(p.returncode, 1)
        self.assertIn("heartbeat stalled", p.stdout)

        # Missing heartbeat
        p = self.run_check("open", "FastEval50K", datetime.fromisoformat("2026-12-21T11:20:00"), fx, hb_missing=True)
        self.assertEqual(p.returncode, 1)
        self.assertIn("heartbeat missing", p.stdout)

        # NinjaTrader process down
        fx.nt_running = False
        p = self.run_check("open", "FastEval50K", datetime.fromisoformat("2026-12-21T11:20:00"), fx)
        self.assertEqual(p.returncode, 1)
        self.assertIn("NinjaTrader not running", p.stdout)

    # ---- 5. Position or working order after a slot end ----
    def test_05_position_or_working_order_after_slot_end(self):
        self.write_live_env()

        # Open position still held after open slot end (11:20 CT)
        fx_pos = LiveFixture(bot="FastEval50K", day="2026-12-21", start_ct="2026-12-20T17:02:00")
        fx_pos.trade("open", datetime.fromisoformat("2026-12-21T10:15:00"), side=1, qty=2, leave_open_position=True)
        p = self.run_check("open", "FastEval50K", datetime.fromisoformat("2026-12-21T11:20:00"), fx_pos)
        self.assertEqual(p.returncode, 1)
        self.assertEqual(len(p.stdout.splitlines()), 1)
        self.assertIn("open position", p.stdout)
        self.assertIn("working order", p.stdout)
        self.assertIn("recovery required", p.stdout)

        # Flat position but surviving working protective order after midday slot end (14:35 CT)
        fx_ord = LiveFixture(bot="FastEval50K", day="2026-12-21", start_ct="2026-12-20T17:02:00")
        fx_ord.trade("midday", datetime.fromisoformat("2026-12-21T12:00:00"), side=1, qty=2, leave_working_order=True)
        p = self.run_check("midday", "FastEval50K", datetime.fromisoformat("2026-12-21T14:35:00"), fx_ord)
        self.assertEqual(p.returncode, 1)
        self.assertIn("working order", p.stdout)

        # Account obstacle unresolved order after close
        fx_obs = LiveFixture(bot="FastEval50K", day="2026-12-21", start_ct="2026-12-20T17:02:00")
        fx_obs.note(datetime.fromisoformat("2026-12-21T15:31:00"), "account obstacle: unresolved order TDV-999 Stop loss Working MNQ 03-27")
        p = self.run_check("close", "FastEval50K", datetime.fromisoformat("2026-12-21T15:35:00"), fx_obs)
        self.assertEqual(p.returncode, 1)
        self.assertIn("working order", p.stdout)

    # ---- 6. Connection pair at startup (accepted) and later (refused) ----
    def test_06_connection_pair_startup_accepted_and_later_refused(self):
        self.write_live_env()

        # Startup Connecting/Connecting deferred + cleared -> ACCEPTED
        fx = LiveFixture(bot="FastEval50K", day="2026-12-21", start_ct="2026-12-20T17:02:00", startup_conn_pair=True)
        p = self.run_check("morning", "FastEval50K", datetime.fromisoformat("2026-12-21T08:31:00"), fx)
        self.assertEqual(p.returncode, 0, p.stdout)
        self.assertEqual(p.stdout.splitlines(), ["LIVE OK FastEval50K morning"])

        # Subsequent incremental check with a NEW Connecting/Connecting pair -> REFUSED
        fx.note(
            datetime.fromisoformat("2026-12-21T08:33:00"),
            "connection update Status=Connecting, PriceStatus=Connecting, PreviousStatus=Connected, PreviousPriceStatus=Connected, live Status=Connected, live PriceStatus=Connected, deferred=True",
        )
        fx.note(datetime.fromisoformat("2026-12-21T08:33:05"), "connection confirmed, deferred update cleared")
        p = self.run_check("night", "FastEval50K", datetime.fromisoformat("2026-12-21T08:35:00"), fx)
        self.assertEqual(p.returncode, 1)
        self.assertIn("connection problem", p.stdout)

        # Fresh run (no prior check) with Connecting/Connecting deferred=True + cleared 20 min AFTER startup -> REFUSED
        shutil.rmtree(self.run_dir, ignore_errors=True)
        fx_late = LiveFixture(bot="FastEval50K", day="2026-12-21", start_ct="2026-12-20T17:02:00", startup_conn_pair=False)
        fx_late.note(
            datetime.fromisoformat("2026-12-20T17:25:00"),
            "connection update Status=Connecting, PriceStatus=Connecting, PreviousStatus=Connected, PreviousPriceStatus=Connected, live Status=Connected, live PriceStatus=Connected, deferred=True",
        )
        fx_late.note(datetime.fromisoformat("2026-12-20T17:25:05"), "connection confirmed, deferred update cleared")
        p = self.run_check("morning", "FastEval50K", datetime.fromisoformat("2026-12-21T08:31:00"), fx_late)
        self.assertEqual(p.returncode, 1)
        self.assertIn("connection problem", p.stdout)

        # Connecting/Connecting deferred=False later -> REFUSED
        fx_nondef = LiveFixture(bot="FastEval50K", day="2026-12-21", start_ct="2026-12-20T17:02:00", startup_conn_pair=False)
        fx_nondef.note(
            datetime.fromisoformat("2026-12-21T10:00:00"),
            "connection update Status=Connecting, PriceStatus=Connecting, PreviousStatus=Connected, PreviousPriceStatus=Connected, live Status=Connected, live PriceStatus=Connected, deferred=False",
        )
        p = self.run_check("open", "FastEval50K", datetime.fromisoformat("2026-12-21T11:20:00"), fx_nondef)
        self.assertEqual(p.returncode, 1)
        self.assertIn("connection problem", p.stdout)

        # Uncleared startup deferral -> REFUSED
        fx_open = LiveFixture(bot="FastEval50K", day="2026-12-21", start_ct="2026-12-20T17:02:00", startup_conn_pair=False)
        fx_open.note(
            datetime.fromisoformat("2026-12-20T17:02:02"),
            "connection update Status=Connecting, PriceStatus=Connecting, PreviousStatus=Connected, PreviousPriceStatus=Connected, live Status=Connected, live PriceStatus=Connected, deferred=True",
        )
        p = self.run_check("morning", "FastEval50K", datetime.fromisoformat("2026-12-21T08:31:00"), fx_open)
        self.assertEqual(p.returncode, 1)
        self.assertIn("connection problem", p.stdout)

    # ---- 7. Record & model inconsistency, tampered incremental log, wrong mode ----
    def test_07_record_model_consistency_and_log_tamper(self):
        self.write_live_env()
        fx = LiveFixture(bot="FastEval50K", day="2026-12-21", start_ct="2026-12-20T17:02:00")
        fx.trade("open", datetime.fromisoformat("2026-12-21T09:15:00"), side=1, qty=2)

        # Model mismatch in record
        p = self.run_check(
            "open", "FastEval50K", datetime.fromisoformat("2026-12-21T11:20:00"), fx, rec_overrides={"modelProfit": "999.00"}
        )
        self.assertEqual(p.returncode, 1)
        self.assertIn("model inconsistent", p.stdout)

        # Wrong mode in record (funded record checked as FastEval50K)
        p = self.run_check(
            "open", "FastEval50K", datetime.fromisoformat("2026-12-21T11:20:00"), fx, rec_overrides={"mode": "funded", "FundedVersion": "11"}
        )
        self.assertEqual(p.returncode, 1)
        self.assertIn("evaluation or funded mode mismatch", p.stdout)

        # Clean check 1, then tamper earlier log line before incremental check 2 -> log history changed
        p = self.run_check("open", "FastEval50K", datetime.fromisoformat("2026-12-21T11:20:00"), fx)
        self.assertEqual(p.returncode, 0, p.stdout)
        fx.log[0] = fx.log[0].replace("seconds=30", "seconds=31")
        p = self.run_check("midday", "FastEval50K", datetime.fromisoformat("2026-12-21T14:35:00"), fx)
        self.assertEqual(p.returncode, 1)
        self.assertIn("log history changed", p.stdout)

    # ---- 8. Shortened sessions reminder (day before 2026-12-24) and shortened-day active guard ----
    def test_08_shortened_sessions_reminder(self):
        self.write_live_env()
        fx = LiveFixture(bot="FastEval50K", day="2026-12-23", start_ct="2026-12-22T17:02:00")

        # Day before 2026-12-24 -> morning check adds exact LIVE REMINDER
        p = self.run_check("morning", "FastEval50K", datetime.fromisoformat("2026-12-23T08:31:00"), fx)
        self.assertEqual(p.returncode, 0, p.stdout)
        self.assertEqual(
            p.stdout.splitlines(),
            [
                "LIVE OK FastEval50K morning",
                "LIVE REMINDER: 2026-12-24 shortened, switch the row off before 17:00 CT",
            ],
        )
        wakes = self.wake_entries()
        self.assertEqual(len(wakes), 1)
        self.assertEqual(wakes[0][0], "live")
        self.assertIn("LIVE OK FastEval50K morning", wakes[0][1])
        self.assertIn("LIVE REMINDER: 2026-12-24 shortened, switch the row off before 17:00 CT", wakes[0][1])

        # Non-morning check on 2026-12-23 -> NO reminder (strictly 1 line)
        p = self.run_check("open", "FastEval50K", datetime.fromisoformat("2026-12-23T11:20:00"), fx)
        self.assertEqual(p.returncode, 0, p.stdout)
        self.assertEqual(p.stdout.splitlines(), ["LIVE OK FastEval50K open"])

        # Two days before (2026-12-22 morning) -> NO reminder
        shutil.rmtree(self.run_dir, ignore_errors=True)
        fx22 = LiveFixture(bot="FastEval50K", day="2026-12-22", start_ct="2026-12-21T17:02:00")
        p = self.run_check("morning", "FastEval50K", datetime.fromisoformat("2026-12-22T08:31:00"), fx22)
        self.assertEqual(p.returncode, 0, p.stdout)
        self.assertEqual(p.stdout.splitlines(), ["LIVE OK FastEval50K morning"])

        # Running on 2026-12-24 itself -> ATTENTION shortened day active
        shutil.rmtree(self.run_dir, ignore_errors=True)
        fx24 = LiveFixture(bot="FastEval50K", day="2026-12-24", start_ct="2026-12-23T17:02:00")
        p = self.run_check("morning", "FastEval50K", datetime.fromisoformat("2026-12-24T08:31:00"), fx24)
        self.assertEqual(p.returncode, 1)
        self.assertIn("shortened day active", p.stdout)

    # ---- 9. SSH failure -> ATTENTION, dispatcher refusal, fail-closed config & git-repo guard ----
    def test_09_ssh_failure_and_fail_closed_config(self):
        self.write_live_env()
        p = self.run_check("open", "FastEval50K", datetime.fromisoformat("2026-12-21T11:20:00"), ssh_mode="fail", ssh_rc=255)
        self.assertEqual(p.returncode, 1)
        self.assertEqual(p.stdout.splitlines(), ["LIVE ATTENTION FastEval50K open: ssh failed"])
        self.assertEqual(self.wake_entries()[-1], ("live", "LIVE ATTENTION FastEval50K open: ssh failed"))

        p = self.run_check("open", "FastEval50K", datetime.fromisoformat("2026-12-21T11:20:00"), ssh_mode="refused", ssh_rc=126)
        self.assertEqual(p.returncode, 1)
        self.assertEqual(p.stdout.splitlines(), ["LIVE ATTENTION FastEval50K open: state read refused"])

        # LIVE_RUN_DIR inside a git repo -> fail closed
        fake_repo = self.tmp / "fake_repo"
        (fake_repo / ".git").mkdir(parents=True)
        self.write_live_env(run_dir=fake_repo / "sub" / "run")
        p = self.run_check("open", "FastEval50K", datetime.fromisoformat("2026-12-21T11:20:00"), ssh_mode="fail")
        self.assertEqual(p.returncode, 1)
        self.assertEqual(p.stdout.splitlines(), ["LIVE ATTENTION FastEval50K open: run dir inside repository"])

        # Missing live.env -> fail closed
        self.env_file.unlink()
        p = self.run_check("open", "FastEval50K", datetime.fromisoformat("2026-12-21T11:20:00"), ssh_mode="fail")
        self.assertEqual(p.returncode, 1)
        self.assertEqual(p.stdout.splitlines(), ["LIVE ATTENTION FastEval50K open: config missing"])

    # ---- 10. Real pwsh: live_state_read.ps1 valid shared-read, 7s advancing hb, masking, SinceLine ----
    def test_10_pwsh_live_state_read_shared_and_masked(self):
        nt_dir = (self.tmp / "nt_vps").resolve()
        now_utc = datetime.now(timezone.utc)
        now_ct = now_utc.astimezone(CT).replace(tzinfo=None)
        day = (now_ct + timedelta(minutes=420)).date().isoformat()
        start_ct = (now_ct - timedelta(minutes=10)).strftime("%Y-%m-%dT%H:%M:%S")
        fx = LiveFixture(bot="FastEval50K", day=day, start_ct=start_ct)
        fx.trade("open", now_ct - timedelta(minutes=6), side=1, qty=1)
        state_dir = fx.write_disk(nt_dir, now_utc - timedelta(seconds=3), now_utc - timedelta(seconds=2))
        hb_path = state_dir / f"{fx.stem}.txt.heartbeat"
        rec_path = state_dir / f"{fx.stem}.txt"

        # Background thread simulates NinjaTrader's periodic watchdog (updates heartbeat every 2s
        # while holding the record open for read, verifying non-blocking shared read & 7s advance)
        stop_ev = threading.Event()

        def updater():
            with open(rec_path, "rb") as _fh:
                while not stop_ev.wait(2.0):
                    t_now = datetime.now(timezone.utc)
                    hb_path.write_text(
                        fx.heartbeat_text(t_now - timedelta(milliseconds=200), t_now),
                        encoding="utf-8",
                    )

        th = threading.Thread(target=updater)
        th.start()
        try:
            p = subprocess.run(
                [
                    PWSH_BIN,
                    "-NoProfile",
                    "-NonInteractive",
                    "-File",
                    str(KIT_DIR / "live_state_read.ps1"),
                    "-Bot",
                    "FastEval50K",
                    "-SinceLine",
                    "0",
                    "-NinjaTraderDir",
                    str(nt_dir),
                ],
                env=pwsh_env(),
                capture_output=True,
                text=True,
                timeout=30,
            )
        finally:
            stop_ev.set()
            th.join()

        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        # Account name, stem, and username MUST NOT appear anywhere in stdout
        self.assertNotIn(RAW_ACCOUNT, p.stdout)
        self.assertNotIn(STEM, p.stdout)
        self.assertNotIn(SYNTH_USER, p.stdout)
        self.assertIn("protocol=live_state_read.v1\n", p.stdout)
        self.assertIn("rec.account=LIVE\n", p.stdout)
        self.assertIn("recmeta.accountMatchesStem=True\n", p.stdout)
        self.assertIn("rec.changed=False\n", p.stdout)
        self.assertIn("log.terminated=True\n", p.stdout)

        # Verify hb1 and hb2 actually advanced across the real 7s sleep
        kv = dict(ln.split("=", 1) for ln in p.stdout.splitlines() if "=" in ln and not ln.startswith("log: "))
        self.assertNotEqual(kv["hb1.lastCompletedAuditUtc"], kv["hb2.lastCompletedAuditUtc"])
        self.assertEqual(kv["id.startup"], "1/1")
        self.assertEqual(kv["id.watchdog"], "1/1")
        self.assertEqual(kv["id.manual"], "0/0")
        self.assertEqual(kv["id.drill"], "0")

        # Test incremental -SinceLine with fast 0s wait
        half = len(fx.log) // 2
        p2 = subprocess.run(
            [
                PWSH_BIN,
                "-NoProfile",
                "-NonInteractive",
                "-File",
                str(KIT_DIR / "live_state_read.ps1"),
                "-Bot",
                "FastEval50K",
                "-SinceLine",
                str(half),
                "-SampleWaitSeconds",
                "0",
                "-NinjaTraderDir",
                str(nt_dir),
            ],
            env=pwsh_env(),
            capture_output=True,
            text=True,
            timeout=20,
        )
        self.assertEqual(p2.returncode, 0, p2.stdout + p2.stderr)
        kv2 = dict(ln.split("=", 1) for ln in p2.stdout.splitlines() if "=" in ln and not ln.startswith("log: "))
        self.assertEqual(int(kv2["log.sent"]), len(fx.log) - half)
        self.assertEqual(kv2["log.all_lines_sha256"], kv["log.all_lines_sha256"])

    # ---- 11. Real pwsh: live_state_read.ps1 refuses 0, >1, DEMO*, Sim*, digits-only stems/accounts ----
    def test_11_pwsh_live_state_read_refuses_bad_stems(self):
        cases = [
            ("zero_stems", [], "error=no_live_stem", []),
            ("two_stems", [("SYNTH_ONE", "SYNTH-ONE"), ("SYNTH_TWO", "SYNTH-TWO")], "error=ambiguous_stems", ["SYNTH_ONE", "SYNTH_TWO"]),
            ("demo_digits", [("DEMO12345", "DEMO12345")], "error=forbidden_stem", ["DEMO12345"]),
            ("demo_alpha", [("DemoPropX", "DemoPropX")], "error=forbidden_stem", ["DemoPropX"]),
            ("sim_stem", [("Sim101", "Sim101")], "error=forbidden_stem", ["Sim101"]),
            ("digits_only", [("98765432", "98765432")], "error=forbidden_stem", ["98765432"]),
            ("valid_stem_demo_inside", [("SYNTH_WRAP", "DEMO7777")], "error=forbidden_account", ["SYNTH_WRAP", "DEMO7777"]),
            ("valid_stem_digits_inside", [("SYNTH_WRAP2", "00123456")], "error=forbidden_account", ["SYNTH_WRAP2", "00123456"]),
            ("valid_stem_sim_inside", [("SYNTH_WRAP3", "Sim999")], "error=forbidden_account", ["SYNTH_WRAP3", "Sim999"]),
        ]
        for label, entries, want_err, secrets in cases:
            with self.subTest(case=label):
                nt_dir = (self.tmp / f"bad_{label}").resolve()
                sdir = nt_dir / "FastEval50K"
                sdir.mkdir(parents=True)
                for stem, acct in entries:
                    (sdir / f"{stem}.txt").write_text(f"format=9\naccount={acct}\n", encoding="utf-8")
                    (sdir / f"{stem}.log").write_text("", encoding="utf-8")
                p = subprocess.run(
                    [
                        PWSH_BIN,
                        "-NoProfile",
                        "-NonInteractive",
                        "-File",
                        str(KIT_DIR / "live_state_read.ps1"),
                        "-Bot",
                        "FastEval50K",
                        "-SampleWaitSeconds",
                        "0",
                        "-NinjaTraderDir",
                        str(nt_dir),
                    ],
                    env=pwsh_env(),
                    capture_output=True,
                    text=True,
                    timeout=20,
                )
                self.assertEqual(p.returncode, 1, (label, p.stdout, p.stderr))
                self.assertIn(want_err, p.stdout, (label, p.stdout))
                for sec in secrets:
                    self.assertNotIn(sec, p.stdout, f"Stem/account {sec} leaked in {label}")

        # Also test 1 valid .txt plus stray second stem .log -> ambiguous_stems
        nt_dir = (self.tmp / "bad_stray_log").resolve()
        sdir = nt_dir / "FastEval50K"
        sdir.mkdir(parents=True)
        (sdir / "SYNTH_MAIN.txt").write_text("format=9\naccount=SYNTH_MAIN\n", encoding="utf-8")
        (sdir / "SYNTH_EXTRA.log").write_text("", encoding="utf-8")
        p = subprocess.run(
            [
                PWSH_BIN, "-NoProfile", "-NonInteractive", "-File", str(KIT_DIR / "live_state_read.ps1"),
                "-Bot", "FastEval50K", "-SampleWaitSeconds", "0", "-NinjaTraderDir", str(nt_dir),
            ],
            env=pwsh_env(), capture_output=True, text=True, timeout=20,
        )
        self.assertEqual(p.returncode, 1)
        self.assertIn("error=ambiguous_stems", p.stdout)
        self.assertNotIn("SYNTH_MAIN", p.stdout)
        self.assertNotIn("SYNTH_EXTRA", p.stdout)

    # ---- 12. Real pwsh: ssh_dispatch.ps1 allowlist & refusal of every other request ----
    def test_12_pwsh_ssh_dispatch_allowlist_and_refusals(self):
        nt_dir = self.tmp / "disp_nt"
        nt_dir.mkdir()
        called_log = self.tmp / "disp_called.txt"
        stub_verify = self.tmp / "stub_verify.ps1"
        stub_state = self.tmp / "stub_state.ps1"
        stub_verify.write_text(
            "param([string]$Bot,[string]$Build,[string]$ExpectedSha256,[string]$NinjaTraderDir)\n"
            f"Add-Content -LiteralPath '{called_log}' -Value \"VERIFY:${{Bot}}:${{Build}}:${{ExpectedSha256}}\"\n"
            "Write-Output 'RESULT: PASS'\n",
            encoding="utf-8",
        )
        stub_state.write_text(
            "param([string]$Bot,[int]$SinceLine,[string]$NinjaTraderDir)\n"
            f"Add-Content -LiteralPath '{called_log}' -Value \"STATE:${{Bot}}:${{SinceLine}}\"\n"
            "Write-Output \"STATE_OK:${Bot}:${SinceLine}\"\n",
            encoding="utf-8",
        )

        def run_disp(cmd_val):
            env = pwsh_env()
            if cmd_val is None:
                env.pop("SSH_ORIGINAL_COMMAND", None)
            else:
                env["SSH_ORIGINAL_COMMAND"] = cmd_val
            return subprocess.run(
                [
                    PWSH_BIN,
                    "-NoProfile",
                    "-NonInteractive",
                    "-File",
                    str(KIT_DIR / "ssh_dispatch.ps1"),
                    "-NinjaTraderDir",
                    str(nt_dir),
                    "-VerifyScript",
                    str(stub_verify),
                    "-StateScript",
                    str(stub_state),
                    "-VerifyBot",
                    "FastEval50K",
                    "-VerifyBuild",
                    "v45",
                    "-VerifySha256",
                    "a" * 64,
                ],
                env=env,
                capture_output=True,
                text=True,
                timeout=20,
            )

        # Allowed exact commands
        allowed = [
            ("verify", "RESULT: PASS", f"VERIFY:FastEval50K:v45:{'a'*64}"),
            ("state FastEval50K", "STATE_OK:FastEval50K:0", "STATE:FastEval50K:0"),
            ("state FastFunded50K", "STATE_OK:FastFunded50K:0", "STATE:FastFunded50K:0"),
            ("state FastEval50K 0", "STATE_OK:FastEval50K:0", "STATE:FastEval50K:0"),
            ("state FastEval50K 42", "STATE_OK:FastEval50K:42", "STATE:FastEval50K:42"),
            ("state FastFunded50K 12345", "STATE_OK:FastFunded50K:12345", "STATE:FastFunded50K:12345"),
        ]
        for req, expect_out, expect_call in allowed:
            with self.subTest(allowed=req):
                if called_log.exists():
                    called_log.unlink()
                p = run_disp(req)
                self.assertEqual(p.returncode, 0, (req, p.stdout, p.stderr))
                self.assertEqual(p.stdout.strip(), expect_out)
                self.assertEqual(called_log.read_text(encoding="utf-8").strip(), expect_call)

        # Disallowed requests MUST be refused (exit 126, exact static message, never invoke child, never echo input)
        disallowed = [
            None,
            "",
            "VERIFY",
            "verify ",
            " verify",
            "verify extra",
            "verify\n",
            "verify; whoami",
            "state",
            "state OtherBot",
            "state FastEval50K -1",
            "state FastEval50K 01",
            "state FastEval50K 99999999999",
            "state  FastEval50K",
            "state FastEval50K 10 ",
            "state FastEval50K 10\n",
            "state FastEval50K 10; whoami",
            "state FastEval50K 10 | cat",
            "state FastEval50K $(id)",
            "whoami",
            "powershell",
            "sftp",
            "scp -t /tmp/x",
            "cmd /c dir",
        ]
        for req in disallowed:
            with self.subTest(disallowed=repr(req)):
                if called_log.exists():
                    called_log.unlink()
                p = run_disp(req)
                self.assertEqual(p.returncode, 126, (req, p.stdout, p.stderr))
                self.assertEqual(p.stdout.strip(), "REFUSED: disallowed request")
                self.assertFalse(called_log.exists(), f"Child script was executed for disallowed request {req!r}")

    # ---- 13. Full end-to-end pipeline: live_check.sh -> stub_ssh -> REAL pwsh dispatch -> live_state_read -> live_eval -> stub_wake ----
    def test_13_end_to_end_through_real_pwsh_dispatch(self):
        nt_dir = (self.tmp / "e2e_nt").resolve()
        now_utc = datetime.now(timezone.utc)
        now_ct = datetime(2026, 12, 21, 11, 20)
        day = (now_ct + timedelta(minutes=420)).date().isoformat()
        start_ct = (now_ct - timedelta(minutes=10)).strftime("%Y-%m-%dT%H:%M:%S")
        fx = LiveFixture(bot="FastEval50K", build="v45", day=day, start_ct=start_ct, startup_conn_pair=True)
        state_dir = fx.write_disk(nt_dir, now_utc - timedelta(seconds=3), now_utc - timedelta(seconds=2))
        hb_path = state_dir / f"{fx.stem}.txt.heartbeat"

        self.write_live_env(
            {
                "LIVE_EXPECTED_BUILD": "v45",
                "LIVE_EXPECTED_MVID": MVID,
                "LIVE_EXPECTED_SOURCE_SHA256": sha256_bytes(fx.source_bytes),
                "LIVE_EXPECTED_DLL_SHA256": sha256_bytes(fx.dll_bytes),
            }
        )

        # Background thread simulates NinjaTrader's periodic watchdog heartbeat every 2s
        stop_ev = threading.Event()

        def tick():
            while not stop_ev.wait(2.0):
                t_now = datetime.now(timezone.utc)
                hb_path.write_text(
                    fx.heartbeat_text(t_now - timedelta(milliseconds=200), t_now),
                    encoding="utf-8",
                )

        th = threading.Thread(target=tick)
        th.start()
        try:
            p = self.run_check(
                "open",
                "FastEval50K",
                now_ct,
                ssh_mode="dispatch_pwsh",
                extra_env={
                    "STUB_PWSH_BIN": PWSH_BIN,
                    "STUB_DISPATCH_PS1": str(KIT_DIR / "ssh_dispatch.ps1"),
                    "STUB_VERIFY_PS1": str(KIT_DIR / "live_state_read.ps1"),
                    "STUB_STATE_PS1": str(KIT_DIR / "live_state_read.ps1"),
                    "STUB_NT_DIR": str(nt_dir),
                    "STUB_SSH_SIMULATE_NT": "1",
                },
            )
        finally:
            stop_ev.set()
            th.join()

        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(p.stdout.splitlines(), ["LIVE OK FastEval50K open"])
        self.assertEqual(self.wake_entries()[-1], ("live", "LIVE OK FastEval50K open"))

        # Now drop a DEMO stem file into the VPS folder and re-run -> ATTENTION: ambiguous or forbidden stem
        (state_dir / "DEMO99999.txt").write_text("format=9\naccount=DEMO99999\n", encoding="utf-8")
        p2 = self.run_check(
            "midday",
            "FastEval50K",
            now_ct + timedelta(seconds=10),
            ssh_mode="dispatch_pwsh",
            extra_env={
                "STUB_PWSH_BIN": PWSH_BIN,
                "STUB_DISPATCH_PS1": str(KIT_DIR / "ssh_dispatch.ps1"),
                "STUB_VERIFY_PS1": str(KIT_DIR / "live_state_read.ps1"),
                "STUB_STATE_PS1": str(KIT_DIR / "live_state_read.ps1"),
                "STUB_NT_DIR": str(nt_dir),
                "STUB_SSH_SIMULATE_NT": "1",
            },
        )
        self.assertEqual(p2.returncode, 1)
        self.assertEqual(p2.stdout.splitlines(), ["LIVE ATTENTION FastEval50K midday: ambiguous or forbidden stem"])
        self.assertNotIn("DEMO99999", p2.stdout)

    # ---- 14. SETUP_HOST.diff applies cleanly & systemd templates valid & not installed ----
    def test_14_setup_host_diff_and_systemd_templates(self):
        # Apply SETUP_HOST.diff to a temp copy of SETUP_HOST.md
        dst_root = self.tmp / "patch_check"
        dst_file = dst_root / "bot/impl_livehost/SETUP_HOST.md"
        dst_file.parent.mkdir(parents=True)
        shutil.copy2(SETUP_HOST_MD, dst_file)

        p = subprocess.run(
            ["patch", "-p1", "--dry-run", "-i", str(KIT_DIR / "SETUP_HOST.diff")],
            cwd=dst_root,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

        # Verify all 5 systemd timer + service templates exist and contain no desktop notifications
        sd = KIT_DIR / "systemd"
        expected_slots = {
            "morning": ["Mon..Fri *-*-* 08:31:00 America/Chicago"],
            "night": ["Sun *-*-* 17:05:00 America/Chicago", "Mon..Fri *-*-* 08:35:00 America/Chicago"],
            "open": ["Mon..Fri *-*-* 11:20:00 America/Chicago"],
            "midday": ["Mon..Fri *-*-* 14:35:00 America/Chicago"],
            "close": ["Mon..Fri *-*-* 15:35:00 America/Chicago"],
        }
        for slot, calendars in expected_slots.items():
            timer = sd / f"live-watch-{slot}@.timer"
            svc = sd / f"live-watch-{slot}@.service"
            self.assertTrue(timer.is_file(), timer)
            self.assertTrue(svc.is_file(), svc)
            t_txt = timer.read_text(encoding="utf-8")
            s_txt = svc.read_text(encoding="utf-8")
            for cal in calendars:
                self.assertIn(f"OnCalendar={cal}", t_txt)
            self.assertIn("UMask=0077", s_txt)
            self.assertIn(f"live_check.sh {slot} %i", s_txt)
            self.assertNotIn("notify-send", t_txt + s_txt)

        # Verify none of these templates are installed in ~/.config/systemd/user
        user_sd = Path.home() / ".config/systemd/user"
        if user_sd.exists():
            installed = list(user_sd.glob("live-watch-*"))
            self.assertEqual(installed, [], f"Timers must NOT be installed: {installed}")

        # Verify zero notify-send anywhere in the entire kit
        for f in KIT_DIR.rglob("*"):
            if f.is_file() and f.name != "test_live_watch.py" and f.name != "RUNBOOK_live_watch.md":
                self.assertNotIn("notify-send", f.read_text(encoding="utf-8", errors="ignore"), str(f))

    # ---- 15. Multi-day rollover ratchet, funded night entry refusal, STUCK status, expected HOLD ----
    def test_15_rollover_funded_night_and_expected_hold(self):
        self.write_live_env()

        # Multi-day rollover: Day 1 gain -> Day 2 EOD trailing floor ratchet -> LIVE OK
        fx = LiveFixture(bot="FastEval50K", day="2026-12-21", start_ct="2026-12-20T17:02:00")
        fx.trade("open", datetime.fromisoformat("2026-12-21T09:15:00"), side=1, qty=10, entry_price=25000.0, exit_price=25025.0)
        p1 = self.run_check("close", "FastEval50K", datetime.fromisoformat("2026-12-21T15:35:00"), fx)
        self.assertEqual(p1.returncode, 0, p1.stdout)
        fx.emit_session(datetime.fromisoformat("2026-12-21T17:01:00"), "2026-12-22", rollover=True)
        self.assertAlmostEqual(fx.floor, -1510.0, places=2)  # +490 confirmedProfit - 2000 = -1510
        p2 = self.run_check("morning", "FastEval50K", datetime.fromisoformat("2026-12-22T08:31:00"), fx)
        self.assertEqual(p2.returncode, 0, p2.stdout)
        self.assertEqual(p2.stdout.splitlines(), ["LIVE OK FastEval50K morning"])

        # Funded bot with night slot trade logged -> ATTENTION: night slot entry
        shutil.rmtree(self.run_dir, ignore_errors=True)
        fx_ff = LiveFixture(bot="FastFunded50K", build="v5", day="2026-12-21", start_ct="2026-12-20T17:02:00")
        fx_ff.trade("night", datetime.fromisoformat("2026-12-21T02:00:00"), side=1, qty=1)
        p3 = self.run_check("morning", "FastFunded50K", datetime.fromisoformat("2026-12-21T08:31:00"), fx_ff)
        self.assertEqual(p3.returncode, 1)
        self.assertIn("night slot entry", p3.stdout)

        # Funded STUCK status -> ATTENTION unless expected
        shutil.rmtree(self.run_dir, ignore_errors=True)
        fx_stuck = LiveFixture(bot="FastFunded50K", build="v5", day="2026-12-21", start_ct="2026-12-20T17:02:00", opening_cash=48350.0, opening_floor=-2000.0)
        fx_stuck.status = "STUCK"
        fx_stuck.log.clear()
        fx_stuck._emit_startup(startup_conn_pair=False)
        p4 = self.run_check("morning", "FastFunded50K", datetime.fromisoformat("2026-12-21T08:31:00"), fx_stuck)
        self.assertEqual(p4.returncode, 1)
        self.assertIn("status STUCK", p4.stdout)

        # Expected HOLD accepted ONLY when matching exact single HOLD; wrong HOLD still alerts
        shutil.rmtree(self.run_dir, ignore_errors=True)
        fx_h = LiveFixture(bot="FastEval50K", day="2026-12-21", start_ct="2026-12-20T17:02:00")
        fx_h.note(datetime.fromisoformat("2026-12-21T09:20:00"), "HOLD: commission unverified, reconcile calibration trade and cash manually (no new entries until restart)")
        fx_h.hb_overrides["held"] = "True"
        self.write_live_env({"LIVE_EXPECTED_HOLD": "commission unverified"})
        p5 = self.run_check("open", "FastEval50K", datetime.fromisoformat("2026-12-21T11:20:00"), fx_h)
        self.assertEqual(p5.returncode, 0, p5.stdout)
        self.write_live_env({"LIVE_EXPECTED_HOLD": "other expected reason"})
        p6 = self.run_check("open", "FastEval50K", datetime.fromisoformat("2026-12-21T11:20:00"), fx_h)
        self.assertEqual(p6.returncode, 1)
        self.assertIn("HOLD", p6.stdout)

    # R156. Each case starts from its own baseline unless testing cache continuity.
    def check_case(self, label, fx, reason=None, *, slot="open", at="2026-12-21T11:20:00",
                   config=None, **kwargs):
        self.run_dir = self.tmp / label
        self.write_live_env(config)
        result = self.run_check(slot, fx.bot, datetime.fromisoformat(at), fx, **kwargs)
        if reason is None:
            self.assertEqual((result.returncode, result.stdout.strip()), (0, f"LIVE OK {fx.bot} {slot}"))
        else:
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertTrue(result.stdout.startswith(f"LIVE ATTENTION {fx.bot} {slot}: "), result.stdout)
            self.assertIn(reason, result.stdout)

    def test_16_reader_refuses_before_output(self):
        now = datetime.now(timezone.utc)
        for case in ("wrong_case", "startup_spaces", "heartbeat_name", "heartbeat_dir",
                     "manual_dir", "duplicate_account", "stem_mismatch", "bad_value", "linked_log",
                     "hardlinked_record", "linked_dir", "hb_duplicate", "hb_bool", "hb_extra"):
            with self.subTest(case=case):
                fx = LiveFixture()
                nt = (self.tmp / case).resolve()
                if case == "manual_dir":
                    fx.note(fx.start_dt, f"MANUAL ON UTC {fmt_utc7(now)} OTHER/{STEM}.manual, "
                            f"run={RID}, HOLD, no authored orders until reconciliation and restart")
                state = fx.write_disk(nt, now, now)
                rec, log, hb = (state / f"{STEM}.{suffix}" for suffix in ("txt", "log", "txt.heartbeat"))
                secret = "SYNTH OTHER ACCOUNT"
                if case == "wrong_case":
                    rec.write_text(rec.read_text().replace("account=", "Account="))
                    secret = RAW_ACCOUNT
                elif case == "startup_spaces":
                    log.write_text(log.read_text().replace(RAW_ACCOUNT, secret))
                elif case == "heartbeat_name":
                    secret = "OTHER_PRIVATE_FILE"
                    log.write_text(log.read_text().replace(STEM, secret))
                elif case == "heartbeat_dir":
                    log.write_text(log.read_text().replace(str(hb), "OTHER/" + hb.name))
                elif case == "duplicate_account":
                    rec.write_text(rec.read_text() + f"account={secret}\n")
                elif case == "stem_mismatch":
                    rec.write_text(rec.read_text().replace(RAW_ACCOUNT, secret))
                elif case == "bad_value":
                    rec.write_text(rec.read_text().replace("status=\n", f"status={secret}\n"))
                elif case == "linked_log":
                    log.symlink_to(log.rename(nt / "other.log"))
                elif case == "hardlinked_record":
                    os.link(rec, nt / "other.txt")
                elif case == "linked_dir":
                    state.symlink_to(state.rename(nt / "other"), target_is_directory=True)
                elif case == "hb_duplicate":
                    hb.write_text(hb.read_text().replace("manualHold=False", "held=True"))
                elif case == "hb_bool":
                    hb.write_text(hb.read_text().replace("held=False", "held=Tru"))
                elif case == "hb_extra":
                    hb.write_text(hb.read_text() + "extra=True\n")
                p = subprocess.run(
                    [PWSH_BIN, "-NoProfile", "-NonInteractive", "-File", str(KIT_DIR / "live_state_read.ps1"),
                     "-Bot", fx.bot, "-SampleWaitSeconds", "0", "-NinjaTraderDir", str(nt)],
                    env=pwsh_env(), capture_output=True, text=True, timeout=20,
                )
                self.assertFalse(secret in p.stdout + p.stderr, "synthetic token exposed")
                self.assertEqual(p.returncode, 1, "reader accepted invalid input")
                self.assertEqual(p.stderr, "")
                self.assertRegex(p.stdout, r"\Aprotocol=live_state_read.v1\nerror=[a-z_]+\n\Z")

    def test_17_flatness_orders_and_reservations(self):
        for case, reason in (
            ("no_exposure", "open position"), ("no_orders", "order"), ("other_oco", "working order"),
            ("orphan_fill", "orphan trade event"), ("orphan_cash", "orphan trade event"),
            ("duplicate_submission", "open reservation"), ("missing_submission", "open reservation"),
            ("terminal_qty", "order"), ("missing_terminal", "order"), ("wrong_execution_id", "order"),
            ("same_oco", None), ("different_terms", "working order"), ("duplicate_terminal", None),
        ):
            with self.subTest(case=case):
                fx = LiveFixture()
                if case == "no_exposure":
                    fx.log = [l for l in fx.log if not l[24:].startswith("signed strategy ")]
                elif case == "orphan_fill":
                    fx.note(fx.start_dt, f"order EXTRA SYNTH () Buy Filled qty 1 filled 1 stop 0 limit 0 "
                            f"error NoError  OCO  at {fmt_utc7(ct_to_utc(fx.start_dt))}")
                elif case == "orphan_cash":
                    fx.note(fx.start_dt, "cash confirmed 50000.00, real profit 0.00, model 0.00, sizing 0.00")
                elif case == "missing_submission":
                    # No balance movement to expose an empty reservation indirectly.
                    sig = "FPL1_" + RID
                    fx.note(fx.start_dt, f"recovery marker installed for {sig}, entry cutoff CT 2026-12-21T10:30:00")
                    fx.note(fx.start_dt, f"retired {sig}, flat and cleaned up, recovery marker cleared, status trading")
                else:
                    fx.trade()
                    i = next(i for i, l in enumerate(fx.log) if l[24:].startswith("submitting "))
                    if case == "no_orders":
                        fx.log = [l for l in fx.log if not l[24:].startswith("order ")]
                    elif case in ("other_oco", "same_oco", "different_terms"):
                        for n, line in enumerate(fx.log):
                            if "Stop loss" in line and "Sell Working" in line:
                                fx.log[n] = line.replace("order TDV-ORD-SL1 ", "order  ")
                            elif "Sell Cancelled" in line:
                                if case == "other_oco":
                                    fx.log[n] = line.replace("OCO TDV-ORD-E1_1", "OCO OTHER")
                                if case == "different_terms":
                                    fx.log[n] = line.replace("stop 24995", "stop 24994")
                    elif case == "duplicate_submission":
                        fx.log.insert(i, fx.log[i])
                    elif case == "terminal_qty":
                        fx.log = [l.replace("Buy Filled qty 2 filled 2", "Buy Filled qty 2 filled 1") for l in fx.log]
                    elif case == "missing_terminal":
                        fx.log = [l for l in fx.log if "Buy Filled" not in l]
                    elif case == "wrong_execution_id":
                        fx.log = [l.replace("_1 order TDV-ORD-TP1", "_1 order OTHER") for l in fx.log]
                    elif case == "duplicate_terminal":
                        fx.log.append(next(l for l in fx.log if "Buy Filled" in l))
                self.check_case(case, fx, reason)

    def test_18_heartbeat_and_hold(self):
        for n in (1, 2):
            for key in ("held", "manualHold", "recoveryRequired", "extra"):
                with self.subTest(sample=n, key=key):
                    fx = LiveFixture()
                    raw = fx.render_state_read(datetime(2026, 12, 21, 11, 20))
                    field = f"hb{n}.{key}="
                    raw = raw + field + "True\n" if key == "extra" else raw.replace(field + "False", field + "Tru")
                    self.check_case(f"hb{n}_{key}", fx, "heartbeat flags", raw_override=raw)
        for case in ("no_line", "substring", "unrecognized", "not_held", "only_one_held",
                     "recovery", "exposure"):
            with self.subTest(case=case):
                fx = LiveFixture()
                reason = "commission unverified"
                text = reason + ", reconcile calibration trade and cash manually (no new entries until restart)"
                if case == "substring":
                    text = "other " + text
                if case != "no_line":
                    fx.note(fx.start_dt, "HOLD: " + text)
                if case == "unrecognized":
                    reason = "commission"
                if case != "not_held":
                    fx.hb_overrides["held"] = "True"
                if case == "recovery":
                    fx.recovery_required = "1"
                if case == "exposure":
                    fx.log = [l for l in fx.log if "signed strategy " not in l]
                raw = fx.render_state_read(datetime(2026, 12, 21, 11, 20))
                if case == "only_one_held":
                    raw = raw.replace("hb2.held=True", "hb2.held=False")
                want = {"recovery": "recovery required", "exposure": "open position"}.get(case, "HOLD")
                self.check_case(case, fx, want, config={"LIVE_EXPECTED_HOLD": reason}, raw_override=raw)

    def test_19_startup_boundaries(self):
        for case, reason in (
            ("initial_prior_close", None), ("repeated", None), ("same_ms_loss", "connection problem"),
            ("preamble_hold", "build or settings mismatch"), ("preamble_loss", "build or settings mismatch"),
            ("wrong_contract", "build or settings mismatch"), ("bad_month", "log grammar"),
            ("wrong_status", "build or settings mismatch"), ("march_alias", None),
            ("late_clearance", "connection problem"), ("rollover", "connection problem"),
        ):
            with self.subTest(case=case):
                fx = LiveFixture(startup_conn_pair=True)
                ts = fx.log[0][:24]
                if case == "initial_prior_close":
                    i = next(i for i, l in enumerate(fx.log) if l[24:].startswith("session 2026"))
                    fx.log.insert(i, ts + "prior confirmed close 2026-12-18 profit 0.00")
                elif case == "repeated":
                    fx.log.insert(-1, fx.log[-2])
                elif case == "same_ms_loss":
                    fx.log[-2:] = [ts + "connection update Status=Connected, PriceStatus=Connected, "
                                   "PreviousStatus=ConnectionLost, PreviousPriceStatus=Connected, "
                                   "live Status=Connected, live PriceStatus=Connected, deferred=False"]
                elif case.startswith("preamble"):
                    fx.log.insert(1, ts + ("HOLD: unexpected" if case == "preamble_hold"
                                          else "connection lost, orders unavailable"))
                elif case == "wrong_contract":
                    fx.log = [l.replace("live on MNQ 03-27", "live on MNQ MAR27") for l in fx.log]
                elif case in ("bad_month", "march_alias"):
                    fx.log = [l.replace("03-27", "99-27" if case == "bad_month" else "MAR27") for l in fx.log]
                elif case == "wrong_status":
                    fx.log = [l.replace("status trading", "status STUCK") if "live on " in l else l for l in fx.log]
                elif case == "late_clearance":
                    fx.log.insert(-1, ts + "order activity")
                elif case == "rollover":
                    fx.log.insert(-1, ts + "prior confirmed close 2026-12-21 profit 0.00")
                self.check_case(case, fx, reason)

    def test_20_cash_and_quantity(self):
        for case, reason in (
            ("pinned_max", "record inconsistent"), ("oversize_fill", "order"),
            ("no_cash", "record inconsistent"), ("no_postings", "record inconsistent"),
            ("no_observation", "record inconsistent"), ("intermediate", "unexplained cash change"),
            ("execution_sequence", "record inconsistent"), ("duplicate_confirmation", "model inconsistent"),
            ("late_observation", "model inconsistent"), ("missing_applied", "record inconsistent"),
        ):
            with self.subTest(case=case):
                fx = LiveFixture(max_micros=1 if case == "pinned_max" else 40)
                fx.trade(qty=4)
                if case == "oversize_fill":
                    fx.log = [l.replace("qty 4 stop", "qty 1 stop") for l in fx.log]
                if case in ("no_cash", "no_postings"):
                    fx.log = [l for l in fx.log if "USD CashValue " not in l]
                if case in ("no_cash", "no_observation"):
                    fx.log = [l for l in fx.log if "cash observed " not in l]
                if case == "no_observation":
                    # All available postings agree with final cash but the observation is absent.
                    fx.log = [l.replace("#1 49998.00", f"#1 {fx.cash:.2f}") for l in fx.log]
                if case == "intermediate":
                    fx.log = [l.replace("#1 49998.00", "#1 51000.00") for l in fx.log]
                if case == "execution_sequence":
                    fx.log = [l.replace("execution sequence 1", "execution sequence 2") for l in fx.log]
                if case == "duplicate_confirmation":
                    fx.log.insert(-1, fx.log[-2])
                if case == "late_observation":
                    fx.log[-2], fx.log[-3] = fx.log[-3], fx.log[-2]
                if case == "missing_applied":
                    fx.log = [l for l in fx.log if not l[24:].startswith("applied ")]
                self.check_case(case, fx, reason, config={"LIVE_EXPECTED_MAX_MICROS": str(fx.max_micros)})

    def test_21_terminal_thresholds(self):
        with self.subTest(case="pass"):
            self.check_case("pass", LiveFixture(opening_cash=53000, opening_floor=100), "record inconsistent")
        with self.subTest(case="replace"):
            fx = LiveFixture(opening_cash=48999)
            fx.emit_session(datetime(2026, 12, 21, 17, 1), "2026-12-22", rollover=True)
            self.check_case("replace", fx, "record inconsistent", at="2026-12-22T11:20:00")
        fx = LiveFixture(bot="FastFunded50K", opening_cash=48400)
        fx.trade(qty=1, exit_price=24995)
        with self.subTest(case="intraday_low_room"):
            self.check_case("intraday", fx)
        with self.subTest(case="low_room_rollover"):
            fx.emit_session(datetime(2026, 12, 21, 17, 1), "2026-12-22", rollover=True)
            fx.trade(qty=4, exit_price=25010)
            self.check_case("rollover", fx, "funded room", at="2026-12-22T11:20:00")

    def test_22_premature_audits(self):
        for slot, time in (("morning", "08:29:00"), ("night", "08:29:00"), ("open", "11:14:00"),
                           ("midday", "14:29:00"), ("close", "08:31:00"), ("close", "15:34:55")):
            with self.subTest(slot=slot, time=time):
                self.check_case(slot + time, LiveFixture(), "slot boundary", slot=slot,
                                at="2026-12-21T" + time)

    def test_23_cache_pair_and_digest(self):
        for case in ("missing_log", "missing_state", "edited_log", "fresh_read"):
            with self.subTest(case=case):
                fx = LiveFixture()
                self.check_case(case, fx)
                bot_dir = self.run_dir / fx.bot
                log = bot_dir / "masked_log.txt"
                if case == "missing_log":
                    log.unlink()
                elif case == "missing_state":
                    (bot_dir / "state.json").unlink()
                elif case == "edited_log":
                    log.write_bytes(log.read_bytes().replace(b"ranges 25", b"ranges 26"))
                if case != "edited_log":
                    fx.log[1] = fx.log[1].replace("ranges 25", "ranges 26")
                self.check_case(case, fx, "log history changed", slot="midday",
                                at="2026-12-21T14:35:00", dynamic_slice=case != "fresh_read")

    def test_24_historical_manual(self):
        prior = LiveFixture()
        prior.note(prior.start_dt, f"MANUAL ON UTC {fmt_utc7(ct_to_utc(prior.start_dt))} "
                   f"{prior._win_manual_path()}, run={RID}, HOLD, no authored orders until reconciliation and restart")
        with self.subTest(case="current"):
            self.check_case("current", prior, "manual or drill")
        prior.note(prior.start_dt, f"watchdog stopped, recovery required=False , stateOk=True, validated=True, run={RID}")
        fx = LiveFixture()
        fx.log = [l.replace(RID, "b" * 32) for l in prior.log] + fx.log
        with self.subTest(case="authorized_restart"):
            self.check_case("restart", fx)
        with self.subTest(case="historical_mismatch"):
            raw = fx.render_state_read(datetime(2026, 12, 21, 11, 20))
            self.check_case("mismatch", fx, "identity mismatch", raw_override=raw.replace("id.manual=1/1", "id.manual=0/1"))

    def test_26_second_build_line_in_run(self):
        # As R155 found in the ordinary kits: a second build line during the current run means another instance.
        for case, reason in (("second_build", "build or settings mismatch"), ("control", None)):
            with self.subTest(case=case):
                fx = LiveFixture()
                if case == "second_build":
                    fx.log.append(fx.log[-1][:24] + fx.bot + " v999, module 0a1b2c3d-0000-4000-8000-000000000999, Calculate=OnBarClose")
                self.check_case(case, fx, reason)

    def test_25_wake_failure(self):
        self.write_live_env()
        wake = self.tmp / "fail.sh"
        wake.write_text('echo secret_stderr_marker >&2\nexit 19\n')
        fx = LiveFixture(day="2026-12-23", start_ct="2026-12-22T17:02:00")
        p = self.run_check("morning", fx.bot, datetime(2026, 12, 23, 8, 31), fx,
                           extra_env={"LIVE_WAKE_BIN": str(wake)})
        self.assertEqual(p.returncode, 1)
        self.assertEqual(p.stdout.splitlines(), [
            "LIVE ATTENTION FastEval50K morning: session notification failed",
            "LIVE REMINDER: 2026-12-24 shortened, switch the row off before 17:00 CT",
        ])
        directory = next(self.run_dir.rglob("evidence.json")).parent
        self.assertEqual((directory / "wake_status.txt").read_text(), "19\n")
        self.assertIn("secret_stderr_marker", (directory / "wake.log").read_text())
        self.assertEqual((directory / "summary.txt").read_text(), p.stdout)

    def test_26_evidence_failures(self):
        for case in ("mkdir", "write"):
            with self.subTest(case=case):
                self.run_dir = self.tmp / case
                self.write_live_env()
                fx = LiveFixture()
                bot_dir = self.run_dir / fx.bot
                checks = bot_dir / "checks"
                checks.mkdir(parents=True)
                env = {}
                if case == "mkdir":
                    checks.chmod(0o500)
                    self.addCleanup(checks.chmod, 0o700)
                else:
                    # Simulate an I/O failure after the check directory was created.
                    wake = self.tmp / "block_write.sh"
                    wake.write_text(f'for dir in "{checks}"/*; do mkdir "$dir/wake_status.txt"; done\n')
                    env["LIVE_WAKE_BIN"] = str(wake)
                p = self.run_check("open", fx.bot, datetime(2026, 12, 21, 11, 20), fx, extra_env=env)
                self.assertEqual(p.returncode, 1)
                self.assertEqual(p.stdout, "LIVE ATTENTION FastEval50K open: evidence unavailable\n")
                self.assertEqual(p.stderr, "")


    def test_v45_example(self):
        pins = dict(line.split("=", 1) for line in (KIT_DIR / "live.env.example").read_text().splitlines()
                    if line.startswith("LIVE_EXPECTED_"))
        self.assertEqual(pins["LIVE_EXPECTED_BUILD"], "v45")
        for rate in (-1, 0, 1.88):
            with self.subTest(rate=rate):
                fx = LiveFixture(build="v45", verified_fee=rate, max_micros=1, startup_conn_pair=True)
                fx.source_bytes = (BOT / "impl_vpskit/vps_bundle/FastEval50K.cs").read_bytes()
                self.assertEqual(pins["LIVE_EXPECTED_SOURCE_SHA256"], sha256_bytes(fx.source_bytes))
                pins.update(LIVE_EXPECTED_MVID=fx.mvid, LIVE_EXPECTED_DLL_SHA256=sha256_bytes(fx.dll_bytes))
                self.check_case("example" + str(rate), fx, None if rate == -1 else "build or settings mismatch",
                                config=pins)
        self.assertEqual(pins.get("LIVE_EXPECTED_VERIFIED_FEE"), "-1")

    def test_v45_build_pin(self):
        for build in ("v45", "v44"):
            with self.subTest(build=build):
                fx = LiveFixture(build=build, startup_conn_pair=True)
                # Even a self-consistent v44 DLL, MVID and source cannot satisfy v45.
                self.check_case(build, fx, None if build == "v45" else "build or settings mismatch",
                                config={"LIVE_EXPECTED_BUILD": "v45", "LIVE_EXPECTED_MVID": fx.mvid,
                                        "LIVE_EXPECTED_SOURCE_SHA256": sha256_bytes(fx.source_bytes),
                                        "LIVE_EXPECTED_DLL_SHA256": sha256_bytes(fx.dll_bytes)})

    def test_cash_bursts(self):
        for mode in ("verified", "unknown", "held"):
            for variant, problem in (
                ("r149", None), ("other_price", None), ("boundary", None),
                ("exit_split", "cash burst split"), ("duplicate_both", "cash burst"),
                ("partial_both", "cash burst"), ("split", "cash burst split"), ("late", "cash outside fill window"),
                ("interleaved", "cash component credit or repeat"),
                ("incomplete", "cash burst"), ("duplicated", "cash burst"),
                ("credit", "cash component credit or repeat"), ("no_fill", "unexplained cash change"),
                ("wrong_gross", "cash settlement mismatch"), ("wrong_side", "cash burst"),
                ("reverse", "cash posting order"), ("before_fill", "cash outside fill window"),
            ):
                with self.subTest(mode=mode, variant=variant):
                    fx = cash_fixture(mode, variant)
                    pins = {"LIVE_EXPECTED_BUILD": "v45", "LIVE_EXPECTED_MAX_MICROS": "1"}
                    if mode == "verified":
                        pins["LIVE_EXPECTED_VERIFIED_FEE"] = str(fx.verified_fee)
                    expected = {"unknown": "record inconsistent", "held": "HOLD", "verified": None}
                    self.check_case(mode + variant, fx, problem or expected[mode], config=pins)
                    evidence_file, = self.run_dir.rglob("evidence.json")
                    evidence = json.loads(evidence_file.read_text())
                    if mode == "held" and not problem:
                        self.assertEqual(evidence.get("measuredFeePerSideUSD"),
                                         "0.76" if variant == "other_price" else "0.94")
                        self.assertCountEqual(evidence["issues"], ["HOLD", "recovery required", "open reservation"])
                    else:
                        self.assertNotIn("measuredFeePerSideUSD", evidence)
                    if problem or mode != "verified":
                        self.assert_no_cache(fx)

    def assert_no_cache(self, fx):
        for filename in ("state.json", "masked_log.txt"):
            self.assertFalse((self.run_dir / fx.bot / filename).exists())

    def test_unknown_confirmation_cached(self):
        baseline = LiveFixture(build="v45", verified_fee=-1, max_micros=1)
        self.check_case("cached", baseline, slot="morning", at="2026-12-21T08:31:00")
        cache = self.run_dir / baseline.bot
        saved = {name: (cache / name).read_bytes() for name in ("state.json", "masked_log.txt")}
        prior_reports = set(self.run_dir.rglob("evidence.json"))
        self.check_case("cached", cash_fixture("unknown", "r149"), "record inconsistent")
        report, = set(self.run_dir.rglob("evidence.json")) - prior_reports
        self.assertNotIn("measuredFeePerSideUSD", json.loads(report.read_text()))
        for name, data in saved.items():
            self.assertTrue((cache / name).read_bytes() == data)

    def test_unknown_no_fill_cancellation(self):
        fx = cash_fixture("unknown", "r149")
        fx.cash, fx.model, fx.daily = 50000, 0, 0
        fx.log = [row.replace("Buy Filled qty 1 filled 1", "Buy Cancelled qty 1 filled 0")
                  for row in fx.log if not row[24:].startswith(("execution ", "USD CashValue", "FPX",
                  "applied ", "closed ", "cash observed ", "signed strategy 1", "order TDV-ORD-"))
                  and not (row[24:].startswith("order ") and " Sell " in row)]
        for i, row in enumerate(fx.log):
            if row[24:].startswith("cash expected "):
                fx.log[i] = (row[:24] + "cash expected 50000.00 from 50000.00, gross 0.00, modeled net 0.00, "
                             "execution fees 0, execution sequence 0")
            if row[24:].startswith("cash confirmed "):
                fx.log[i] = row[:24] + "cash confirmed 50000.00, real profit 0.00, model 0.00, sizing 0.00"
        self.check_case("cancel", fx)

    def test_discovery_evidence(self):
        for case in ("signal", "date", "status", "flag", "no_close", "wrong_close", "no_observed",
                     "wrong_observed", "duplicate_marker", "duplicate_submit", "wrong_hold", "fault",
                     "no_hold", "no_recovery", "neither", "hb1.held", "hb2.held",
                     "hb1.recoveryRequired", "hb2.recoveryRequired", "ack", "extra_trade"):
            with self.subTest(case=case):
                fx = cash_fixture("held", "r149")
                if case == "signal":
                    fx.pending_signal = fx.pending_signal.replace("FPL", "FPS")
                if case == "date":
                    fx.pending_date = "2026-12-20"
                if case == "status":
                    fx.status = ""
                if case == "flag":
                    fx.recovery_required = "0"
                    fx.hb_overrides["recoveryRequired"] = "True"
                if case in ("no_recovery", "neither"):
                    fx.status = fx.pending_signal = fx.pending_date = ""
                    fx.recovery_required = "0"
                if case in ("no_hold", "neither"):
                    fx.hb_overrides["held"] = "False"
                    fx.log = [row for row in fx.log if not row[24:].startswith("HOLD:")]
                if case in ("no_close", "no_observed"):
                    prefix = "closed " if case == "no_close" else "cash observed "
                    fx.log = [row for row in fx.log if not row[24:].startswith(prefix)]
                if case == "wrong_close":
                    fx.log = [row.replace("closed long", "closed short") for row in fx.log]
                if case == "wrong_observed":
                    fx.log = [row.replace("update 49977.62", "update 49977.61") for row in fx.log]
                if case in ("duplicate_marker", "duplicate_submit"):
                    prefix = "recovery marker" if case == "duplicate_marker" else "submitting "
                    idx = next(i for i, row in enumerate(fx.log) if row[24:].startswith(prefix))
                    fx.log.insert(idx, fx.log[idx])
                if case == "wrong_hold":
                    fx.log = [row.replace("HOLD: commission unverified", "HOLD: unrelated") for row in fx.log]
                if case == "fault":
                    fx.note(datetime(2026, 12, 21, 9, 22), "additional safety fault: execution commission changed "
                            "for fixture, reconcile fees and final cash manually")
                if case == "extra_trade":
                    fx.trade(dt_ct=datetime(2026, 12, 21, 10), qty=1)
                raw = fx.render_state_read(datetime(2026, 12, 21, 11, 20))
                if case.startswith("hb"):
                    raw = raw.replace(case + "=True", case + "=False")
                config = {"LIVE_EXPECTED_HOLD": "commission unverified"} if case == "ack" else {}
                self.check_case(case, fx, "HOLD", raw_override=raw, config=config)
                report, = self.run_dir.rglob("evidence.json")
                evidence = json.loads(report.read_text())
                self.assert_no_cache(fx)
                if case == "ack":
                    self.assertEqual(evidence.get("measuredFeePerSideUSD"), "0.94")
                else:
                    self.assertNotIn("measuredFeePerSideUSD", evidence)
                for alert in ("recovery required", "open reservation"):
                    self.assertIn(alert, evidence["issues"])

    def test_discovery_idle_posting(self):
        for amount in ("50000.00", "49999.99"):
            with self.subTest(amount=amount):
                fx = LiveFixture(build="v45", verified_fee=-1, max_micros=1)
                fx.note(datetime(2026, 12, 21, 9, 14), f"USD CashValue #1 {amount} UTC 2026-12-21T15:14:00Z")
                fx.seq = 1
                cash_fixture("held", "r149", fx)
                self.check_case(amount, fx, "HOLD")
                report, = self.run_dir.rglob("evidence.json")
                evidence = json.loads(report.read_text())
                self.assert_no_cache(fx)
                if amount == "50000.00":
                    self.assertEqual(evidence.get("measuredFeePerSideUSD"), "0.94")
                    self.assertCountEqual(evidence["issues"], ["HOLD", "recovery required", "open reservation"])
                else:
                    self.assertIn("unexplained cash change", evidence["issues"])
                    self.assertNotIn("measuredFeePerSideUSD", evidence)

    def test_reservation_times(self):
        for case, shift in (("yesterday", -86400), ("future", 3), ("overlap", -900), ("reversed", -1500),
                            ("prior_settlement", -1), ("idle_reverse", 0), ("ordered", 0),
                            ("early_limit", -2), ("late_limit", 2)):
            with self.subTest(case=case):
                fx = cash_fixture("verified", "r149")
                first = 0
                if case in ("overlap", "reversed", "ordered", "prior_settlement"):
                    first = len(fx.log)
                    start = (datetime(2026, 12, 21, 9, 20, 2) if case == "prior_settlement"
                             else datetime(2026, 12, 21, 9, 30))
                    cash_fixture("verified", "r149", fx, start)
                if case == "idle_reverse":
                    fx.note(datetime(2026, 12, 21, 9, 21), "USD CashValue #10 49977.62 UTC 2026-12-21T15:20:00Z")
                for i in range(first, len(fx.log)):
                    row = fx.log[i]
                    if shift and row[24:].startswith(("execution ", "USD CashValue ")):
                        stamp, = re.findall(r"\d{4}-\d\d-\d\dT[0-9:.]+Z", row)
                        when = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
                        fx.log[i] = row.replace(stamp, fmt_utc7(when + timedelta(seconds=shift)))
                valid = case in ("ordered", "early_limit", "late_limit")
                self.check_case(case, fx, None if valid else "cash")
                if not valid:
                    self.assert_no_cache(fx)

    def test_held_cash_observation(self):
        fx = cash_fixture("held", "r149")
        fx.log = [line.replace("sequence 9,", "sequence 8,") for line in fx.log]
        self.check_case("stale", fx, "unexplained cash change")
        report, = self.run_dir.rglob("evidence.json")
        self.assertNotIn("measuredFeePerSideUSD", json.loads(report.read_text()))

    def test_cash_exact_pin(self):
        fx = cash_fixture("verified", "r149")
        fx.log[0] = fx.log[0].replace("fees per micro=1.88", "fees per micro=1.881")
        self.check_case("subcent", fx, "cash burst fee mismatch")


def cash_fixture(mode, variant, fx=None, start=datetime(2026, 12, 21, 9, 15)):
    """Synthetic R149 cash path, including the actual unretired first-trade shape."""
    cents = [35, 19, 1, 39] if variant != "other_price" else [12, 25, 8, 31]
    rate = 2 * sum(cents) / 100
    if fx is None:
        fx = LiveFixture(build="v45", verified_fee=rate if mode == "verified" else -1, max_micros=1)
    if variant == "no_fill":
        fx.note(start, f"USD CashValue #1 49999.65 UTC {fmt_utc7(ct_to_utc(start))}")
        return fx
    first_row = len(fx.log)
    opening = round(fx.cash * 100)
    pre = fx.seq
    fx.verified_fee = rate  # Generate the realized ledger independently of the settings line.
    fx.trade(qty=1, dt_ct=start, entry_price=25000, exit_price=24989.75, fpx=True, retire=mode != "held")
    entry = cents.copy()
    closing = cents.copy()
    if variant == "interleaved":
        entry[2:2] = [5, -5]
    if variant == "credit":
        closing[1] *= -1
    if variant == "incomplete":
        closing.pop()
    if variant == "partial_both":
        closing.pop()
        entry.pop()
    if variant == "duplicate_both":
        closing *= 2
        entry *= 2
    if variant == "duplicated":
        closing *= 2
    if variant == "wrong_side":
        entry[-1] += 1
        closing[-1] -= 1
    entry_count = len(entry)
    closing.append(2051 if variant == "wrong_gross" else 2050)
    running = opening
    seq = pre
    original = fx.log[first_row:]
    del fx.log[first_row:]
    for row in original:
        message = row[24:]
        if message.startswith("USD CashValue "):
            is_exit = seq > pre
            at = start + timedelta(minutes=5 if is_exit else 0, seconds=1)
            for pos, debit in enumerate(closing if is_exit else entry):
                seq += 1
                running -= debit
                offset = 15000 if is_exit and pos == len(closing) - 1 else pos * 250
                if variant == "r149" and pos < 4:
                    offset = 0  # NT can timestamp all four components at the very same tick.
                if variant == "exit_split" and is_exit and pos == 3:
                    offset = 6000
                if not is_exit:
                    if variant == "late":
                        offset += 2000000
                    if variant == "before_fill":
                        offset -= 1500000
                    if pos == 3 and variant in ("split", "boundary"):
                        offset = 5000
                    if pos == 2 and variant == "reverse":
                        offset = 100
                stamp = fmt_utc7(ct_to_utc(at + timedelta(microseconds=offset)))
                if not is_exit and variant == "split" and pos == 3:
                    stamp = stamp[:-2] + "1Z"  # one 100 ns tick outside the inclusive window
                fx.note(at, f"USD CashValue #{seq} {running/100:.2f} UTC {stamp}")
            continue
        if message.startswith("closed "):
            row = row.replace("24989.8", "24989.75")
        if message.startswith("execution "):
            row = row.partition(" commission ")[0] + " commission 0"
        if message.startswith("cash expected "):
            row = row.partition("execution fees ")[0] + f"execution fees 0, execution sequence {pre + entry_count}"
            if mode == "held":
                row = row.partition("cash expected ")[0] + "cash expected NaN from " + row.partition(" from ")[2]
        if message.startswith("cash observed "):
            row = row.replace(f"sequence {pre + 2},", f"sequence {seq},")
            fx.seq = seq
        if mode == "held" and message.startswith("cash confirmed "):
            continue
        fx.log.append(row)
    if mode == "held":
        fx.cash, fx.model, fx.daily = 50000, 0, 0
        fx.hb_overrides = {"held": "True"}
        fx.note(start + timedelta(minutes=6),
                "HOLD: commission unverified, reconcile calibration trade and cash manually (no new entries until restart)")
    return fx


def bracket_case(case, reason):
    def test(self):
        fx = LiveFixture()
        # Keep live commission accounting and signed exposure around the replay.
        if case.startswith("split_"):
            fx.trade(fpx=True, qty=4, entry_price=27465.25, exit_price=27467)
            fx.log = [row.replace("700000000100", "789800").replace("stop 20 target 40", "stop 60 target 120")
                      .replace("micros, 27465.2 ->", "micros, 27465.25 ->")
                      for row in fx.log if not row[24:].startswith(("order TDV-ORD-SL", "order TDV-ORD-TP"))]
            pos = next(i for i, row in enumerate(fx.log) if "execution 789800_1" in row)
            part = fx.log[pos].replace("qty 4", "qty 2").replace("commission 2", "commission 1")
            fx.log[pos:pos+1] = [part, part.replace("789800_1", "789800_2")]
            bracket_fixture.split_replay(fx.log, case)
        else:
            fx.trade(qty=1, entry_price=27465.25, exit_price=27455)
            fx.log = [row.replace("TDV-ORD-E1", "789800").replace("TDV-ORD-TP1", "789801")
                      .replace("Profit target", "Stop loss").replace("stop 20 target 40", "stop 40 target 80")
                      .replace("micros, 27465.2 ->", "micros, 27465.25 ->")
                      for row in fx.log if not row[24:].startswith(("order TDV-ORD-SL", "order TDV-ORD-TP"))]
            bracket_fixture.replay(fx.log, case)
            # The shared replay compresses five synthetic minutes into 14 seconds.
            # Give the synthetic fills and postings their replay callback times too.
            for index, row in enumerate(fx.log):
                if row[24:].startswith(("execution ", "USD CashValue ")):
                    stamp = fmt_utc7(ct_to_utc(datetime.fromisoformat(row[:23])))
                    fx.log[index] = re.sub(r"\d{4}-\d\d-\d\dT[0-9:.]+Z", stamp, row)
        if case == "execution_collision":
            fx.log = [row.replace("789801_1", bracket_fixture.STOP_TEMP) for row in fx.log]
        if case == "collision":
            # Terminal callbacks are livewatch's independent inventory.
            fx.log = [row.replace("order 789802 ", "order " + bracket_fixture.STOP_TEMP + " ")
                      if "Sell Cancelled" in row else row for row in fx.log]
        now = datetime(2026, 12, 21, 11, 20)
        result = subprocess.run(
            [sys.executable, "-IB", KIT_DIR / "live_eval.py", "--bot", fx.bot, "--slot", "open",
             "--now-utc", fmt_utc7(ct_to_utc(now)), "--shortened-file", KIT_DIR / "shortened.txt",
             "--evidence-dir", self.run_dir],
            input=fx.render_state_read(now), text=True, capture_output=True)
        output = result.stdout + result.stderr + (self.run_dir / "evidence.json").read_text()
        self.assert_no_leaks(output, [bracket_fixture.STOP_TEMP, bracket_fixture.TARGET_TEMP])
        self.assertEqual(result.returncode, int(reason is not None), result.stdout)
        self.assertIn(reason or "LIVE OK", result.stdout)
        if not reason:
            # A clean verdict alone used to be possible by ignoring retained evidence.
            resolve = runpy.run_path(str(KIT_DIR / "live_eval.py"))["submission_aliases"]
            mapping = resolve(fx.log, self.fail)
            self.assertEqual(mapping.get(("Stop loss", bracket_fixture.STOP_TEMP)), "789801")
            second = ("Stop loss", "789803") if case.startswith("split_") else ("Profit target", "789802")
            self.assertEqual(mapping.get((second[0], bracket_fixture.TARGET_TEMP)), second[1])
    return test


for variant, expected in bracket_fixture.CASES.items():
    if variant == "collision":
        expected = "temporary ID conflicts with terminal order"
    elif variant == "execution_collision":
        expected = "temporary ID conflicts with execution"
    setattr(LiveWatchTests, "test_bracket_" + variant, bracket_case(variant, expected))


def submission_case(fpx, case, reason):
    def test(self):
        fx = LiveFixture()
        signal = fx.trade(qty=1, fpx=True, exit_price=25005)
        temp = "9f00e1d2c3b4a5968778695a4b3c2d1e"
        name = "FPX1_" + signal if fpx else signal
        prefix = name + " returned order " if fpx else "entry return " + name + " "
        i = next(i for i, l in enumerate(fx.log) if l[24:].startswith(prefix))
        ret, filled = fx.log[i:i+2]
        oid = ret.split()[-1]
        retained = ret[:24] + f"retaining account evidence {name} {temp} Initialized filled 0"
        submitted = filled.replace("Filled qty 1 filled 1", "Submitted qty 1 filled 0")
        rows = [ret.replace(oid, temp), retained, submitted, submitted.replace("Submitted", "Accepted"), filled]
        if case == "no_evidence":
            rows.remove(retained)
        elif case == "wrong_return":
            wrong = "FPX2_" + signal if fpx else "FPL9_" + "c"*32
            rows[0] = rows[0].replace(name, wrong)
        elif case == "mixed":
            null = (name + " returned null, requires terminal acknowledgement and executions"
                    if fpx else prefix + "null")
            rows.insert(0, ret[:24] + null)
        elif case == "other_name":
            rows[1] = retained.replace(name, "Other")
        elif case == "duplicate":
            rows.insert(0, rows[0])
        elif case == "late":
            rows.insert(-1, retained)
        elif case == "different":
            rows[1] = retained.replace(temp, "a"*32)
        elif case == "state":
            rows[1] = retained.replace("Initialized", "Submitted")
        elif case == "missing":
            rows = rows[:2]
        elif case == "earlier":
            rows.insert(0, submitted)
        elif case == "ambiguous":
            rows[3] = rows[3].replace(oid, "700000000199")
        elif case == "numeric":
            rows = [ret.replace(oid, "700000000199"), filled]
        elif case == "collision":
            fx.log = [l.replace("TDV-ORD-SL1", temp) for l in fx.log]
        elif case == "execution":
            fx.log = [l.replace("700000000103_1", temp) for l in fx.log]
        fx.log[i:i+2] = rows
        if case == "reuse":
            sig2 = fx.trade(dt_ct=datetime(2026, 12, 21, 9, 45), fpx=True)
            j = next(i for i, l in enumerate(fx.log) if "entry return " + sig2 in l)
            fx.log[j] = fx.log[j].rsplit(" ", 1)[0] + " " + temp

        now = datetime(2026, 12, 21, 11, 20)
        result = subprocess.run(
            [sys.executable, "-IB", KIT_DIR / "live_eval.py", "--bot", fx.bot, "--slot", "open",
             "--now-utc", fmt_utc7(ct_to_utc(now)), "--shortened-file", KIT_DIR / "shortened.txt",
             "--evidence-dir", self.run_dir],
            input=fx.render_state_read(now), text=True, capture_output=True)
        output = result.stdout + result.stderr + (self.run_dir / "evidence.json").read_text()
        self.assert_no_leaks(output, [temp])
        self.assertEqual(result.returncode, int(reason is not None), result.stdout)
        self.assertIn(reason or "LIVE OK", result.stdout)
    return test


for fpx in (False, True):
    for case, reason in {
        "wrong_return": "missing or ambiguous terminal order", "mixed": "duplicate order return",
        "valid": None, "no_evidence": None, "other_name": "temporary ID reused",
        "duplicate": "duplicate order return", "late": "temporary ID reused",
        "different": "inconsistent retained", "state": "temporary ID reused",
        "numeric": "FPX return mismatch" if fpx else "entry return mismatch",
        "missing": "missing or ambiguous terminal order", "earlier": "conflicting or earlier",
        "ambiguous": "conflicting or earlier", "collision": "temporary ID reused",
        "execution": "temporary ID reused", "reuse": "temporary ID reused",
    }.items():
        setattr(LiveWatchTests, "test_submission_" + ("fpx_" if fpx else "entry_") + case, submission_case(fpx, case, reason))


if __name__ == "__main__":
    unittest.main(verbosity=2)
