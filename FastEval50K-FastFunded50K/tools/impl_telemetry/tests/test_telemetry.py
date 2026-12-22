import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import schema
import store

ROOT = Path(__file__).resolve().parents[1]
DAY = "2026-12-21"
BASE = dict(ts="2026-12-21T09:00:00.0000001-06:00", tradingDate=DAY, bot="v47", build="b1")
SIGNAL = dict(
    slot="VORB",
    side="LONG",
    signalPrice=100,
    yardstick=8,
    room=400,
    dayPnl=0,
    intendedQty=3,
    cappedQty=2,
)
TRADE = dict(
    alias="lane-a",
    slot="VORB",
    side="LONG",
    entrySignal="break",
    qtyRequested=3,
    qtyFilled=2,
    fillCount=2,
    entrySpanMs=10,
    signalPrice=100,
    avgEntryPrice=100.25,
    entrySlipTicks=1,
    exitReason="StopLoss",
    expectedExitPrice=98.5,
    avgExitPrice=97.75,
    exitSlipTicks=3,
    mfeTicks=5,
    maeTicks=12,
    grossUSD=-10,
    actualFeeUSD=5,
    modeledFeeUSD=4,
    netActualUSD=-15,
    netModeledUSD=-14,
    driftUSD=-1,
    holdSeconds=80,
    yardstick=8,
    roomBefore=400,
    stopTicks=7,
    targetTicks=20,
)
FIXTURES = {
    "session_start": dict(alias="lane-a", yardstick=8, roomStart=400, activeContract=True),
    "signal_eval": SIGNAL,
    "signal_blocked": {**SIGNAL, "reason": "DailyEntryStop"},
    "order_submit": dict(
        slot="VORB", side="LONG", entrySignal="break", qtyRequested=3, signalPrice=100
    ),
    "fill_exec": dict(
        slot="VORB", side="LONG", entrySignal="break", qtyFilled=1, fillPrice=100.25, actualFeeUSD=1.25
    ),
    "trade_complete": TRADE,
    "session_eod": dict(
        yardstick=8,
        orWidthPts=10,
        roomStart=400,
        roomEnd=385,
        floorRel=-500,
        confirmedProfit=-15,
        modelProfit=-14,
        driftUSD=-1,
        dayPnl=-15,
        tradesCount=1,
        blockedCount=1,
        holdCount=1,
    ),
    "safety_event": dict(kind="HOLD", detail="manual review"),
}
OPS = dict(
    ts=BASE["ts"],
    sshRttMs=12.5,
    ntpOffsetMs=-2,
    ntPid=11,
    ntSessionId=2,
    ntCpuSec=28,
    ntWorkingSetMB=1234,
    sshdStatus="Running",
    pendingReboot=True,
    diskFreeGB=20,
    connected=True,
    openOrders=2,
    openPositions=1,
    updateStatus="Stopped",
)


def line(name="trade_complete", **changes):
    return (
        "prefix TELEMETRY_V1 "
        + json.dumps({"event": name, **BASE, **FIXTURES[name], **changes}, separators=(",", ":"))
        + "\n"
    )


def private_tokens():
    # Compose solely synthetic test markers. No private literals in files or diagnostics.
    return [
        "LTE" + str(50123456789001).zfill(15),
        "LTTWB" + "9" * 3,
        ".".join(map(str, (192, 0, 2, 55))),
        "C:" + chr(92) + "Users" + chr(92) + "".join(map(chr, (65, 108, 105, 99, 101))),
        "DEMO" + "42",
        "Sim" + "777",
        "f" * 64,
        "-".join("a" * n for n in (8, 4, 4, 4, 12)),
    ]


class Harness(unittest.TestCase):
    """Private temporary state and CLI helpers, shared with test_log_pull.py."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.state = self.root / "state"
        self.log = self.root / "sample.log"
        self.db = self.state / "telemetry.db"
        self.mirror = self.state / "events.jsonl"
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("ATS_TELEMETRY_")}
        self.env.update(ATS_TELEMETRY_DIR=str(self.state), HOME=str(self.root), TMPDIR=str(self.root))
        self.context = ["--firm", "lucid", "--bot", "v47", "--alias", "lane-a"]

    def invoke(self, *argv, code=0, env=None):
        res = subprocess.run(
            list(map(str, argv)), cwd=ROOT, env=env or self.env, capture_output=True, timeout=20
        )
        self.assertEqual(res.returncode, code)
        self.assertFalse(res.stderr and code == 0)
        return (res.stdout + res.stderr).decode()

    def ingest(self, *args, code=0):
        return json.loads(self.invoke(sys.executable, "-B", "ingest.py", *args, "--json", code=code))

    def strategy(self, **kw):
        return self.ingest("--strategy-log", self.log, *self.context, **kw)

    def report(self, *args, md=False):
        out = self.invoke(sys.executable, "-B", "report.py", *args, *([] if md else ["--json"]))
        return out if md else json.loads(out)

    def query(self, sql):
        db = sqlite3.connect(self.db)
        try:
            return db.execute(sql).fetchall()
        finally:
            db.close()

    def write_json(self, name, data):
        path = self.root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(json.dumps(data))
        return path


class Suite(Harness):
    def test_empty_is_read_only(self):
        self.assertFalse(self.report()["performance"]["trades"])
        self.assertIn("NO_TRADES", self.report(md=True))
        self.assertFalse(self.db.exists())

    def test_documented_golden_bytes(self):
        examples = [
            x
            for x in (ROOT / "TELEMETRY_SPEC.md").read_text().splitlines()
            if x.startswith(schema.MARKER)
        ]
        self.assertEqual(len(examples), 8)
        for raw, (name, keys) in zip(examples, schema.WIRE.items(), strict=True):
            data = json.loads(raw.removeprefix(schema.MARKER))
            self.assertEqual(raw, schema.MARKER + json.dumps(data, separators=(",", ":")))
            self.assertEqual(list(data), ["event", *keys])
            self.assertEqual(schema.parse_line(raw, {})["event"], name)
        self.log.write_text("\n".join(examples) + "\n")
        self.assertEqual(self.strategy()["inserted"], 8)

    def test_concurrent_ingest(self):
        self.log.write_text("".join(line(entrySignal=f"order{i}") for i in range(40)))
        jobs = [
            subprocess.Popen(
                [
                    sys.executable,
                    "-B",
                    "ingest.py",
                    "--strategy-log",
                    self.log,
                    *self.context,
                    "--json",
                ],
                cwd=ROOT,
                env=self.env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            for _ in range(3)
        ]
        results = [job.communicate(timeout=20) for job in jobs]
        self.assertTrue(all(job.returncode == 0 for job in jobs))
        self.assertEqual(sum(json.loads(out)["inserted"] for out, _ in results), 40)
        self.assertEqual(self.query("select count(*) from trades"), [(40,)])
        self.assertEqual(len(self.mirror.read_text().splitlines()), 40)

    def test_nested_fleet_and_anonymous_members(self):
        self.write_json(
            "fleet/summary.json",
            {
                "ts": BASE["ts"],
                "status": "OK",
                "checks": [
                    {"account_alias": "lane-a", "ok": False, "elapsed_seconds": 1.25},
                    {"account_alias": "lane-b", "verdict": "STALE"},
                ],
            },
        )
        self.write_json(
            "fleet/b/summary.json",
            {"ts": BASE["ts"], "accounts": {"first": {"status": "OK"}, "second": {"status": "OK"}}},
        )
        self.assertEqual(self.ingest("--fleet-dir", self.root / "fleet")["inserted"], 4)
        self.assertEqual(
            self.query("select alias,status,watcher_latency_ms from ops_health where status='FAIL'"),
            [("lane-a", "FAIL", 1250)],
        )
        self.assertEqual(self.report()["ops"]["stale_polls"], 1)

    def test_wire_and_three_pass_idempotency(self):
        self.log.write_text("".join(line(k) for k in FIXTURES))
        self.assertEqual([self.strategy()["inserted"] for _ in range(3)], [8, 0, 0])
        for k in FIXTURES:
            self.assertEqual(self.query(f"select count(*) from {store.TABLES[k]}"), [(1,)])
        self.assertEqual(
            self.query("select ts,entry_span_ms,room_before,exit_reason from trades"),
            [("2026-12-21T15:00:00.0000001Z", 10, 400, "StopLoss")],
        )
        self.assertEqual(self.query("pragma journal_mode"), [("wal",)])
        self.assertEqual(
            self.query("select last_offset from ingested_sources"), [(self.log.stat().st_size,)]
        )
        self.assertEqual(self.query("select count(distinct event_hash) from events"), [(8,)])
        self.assertEqual(len(self.mirror.read_text().splitlines()), 8)
        self.assertTrue(
            all(json.loads(x)["schema"] == schema.SCHEMA for x in self.mirror.read_text().splitlines())
        )

    def test_normalization_append_and_rotation(self):
        self.log.write_text(line())
        self.strategy()
        with self.log.open("a") as out:
            out.write(line("safety_event"))
        self.assertEqual(self.strategy()["inserted"], 1)
        self.log.write_text(
            line("signal_blocked") + line(ts="2026-12-21T15:00:00.0000001Z", grossUSD=-10.0)
        )
        result = self.strategy()
        self.assertEqual((result["inserted"], result["duplicates"]), (1, 1))
        self.log.write_text(line("session_eod") + " " * 1000 + "\n")
        self.assertEqual(self.strategy()["inserted"], 1)
        self.assertEqual(len(self.mirror.read_text().splitlines()), 4)

    def test_recovery_after_partial_jsonl_append(self):
        self.log.write_text(line() + line("signal_blocked"))
        self.strategy()
        full = self.mirror.read_bytes()
        self.mirror.write_bytes(full[:-30])
        self.assertTrue(self.strategy()["ok"])
        self.assertTrue(self.mirror.read_bytes() == full)

    def test_bad_rows_and_incomplete_line_recovery(self):
        broken = line("signal_blocked")
        self.log.write_text(line() + "unrelated\n" + broken[:85])
        result = self.strategy(code=1)
        self.assertEqual((result["inserted"], result["ignored"], result["rejected"]), (1, 1, 1))
        with self.log.open("a") as out:
            out.write(broken[85:])
        self.assertEqual(self.strategy()["inserted"], 1)
        self.assertEqual(self.query("select count(*) from events"), [(2,)])

    def test_strict_validation(self):
        self.log.write_text(
            "".join(
                [
                    line(slot="bad"),
                    line(side="bad"),
                    line(qtyFilled=-1),
                    line(fillCount=True),
                    line(avgEntryPrice=float("nan")),
                    line("safety_event", kind="bad"),
                    line("signal_blocked", reason="bad"),
                    line(exitReason="bad"),
                    line(ts="bad"),
                    line(tradingDate="bad"),
                    'TELEMETRY_V1 {"event":"session_eod","event":"unknown"}\n',
                    'TELEMETRY_V1 {"event":"trade_complete"}\n',
                ]
            )
        )
        self.assertEqual(self.strategy(code=1)["rejected"], 12)
        self.assertEqual(self.query("select count(*) from events"), [(0,)])

    def test_legacy_frozen_log(self):
        messages = [
            "WATCHDOG START",
            "activeContract=true",
            "OR high=20 low=12 yardstick=4.5",
            "EXEC fee=$1.25",
            "TRADE COMPLETE VORB LONG StopLoss qty=2 gross=-$10.00 fees=$5.00 net=-15.00 modeledNet=-14",
            "CASH expected=-15 modeled=-14 drift=-1",
            "HOLD connection",
            "HOLD CLEARED",
            "WATCHDOG STOP",
            "BLOCKED Night SHORT fDayCap",
            "BLOCKED Drill LONG MaxMicros",
            "EOD dayPnl=-15 trades=1",
            "unrelated line",
        ]
        self.log.write_text(
            "".join(f"[2026-12-21 09:00:{i:02d}.123] {m}\n" for i, m in enumerate(messages))
        )

        def load():
            return self.ingest(
                "--strategy-log", self.log, "--bot", "v46", "--firm", "lucid", "--alias", "lane-a"
            )

        self.assertEqual([load()["inserted"] for _ in range(3)], [12, 0, 0])
        self.assertEqual(
            self.query(
                "select bot,actual_fee_usd,net_actual_usd,net_modeled_usd,slot,exit_reason from trades"
            ),
            [("v46", 5, -15, -14, "VORB", "StopLoss")],
        )
        self.assertEqual(
            self.query("select or_width_pts,yardstick from legacy_observations where kind='RANGE'"),
            [(8, 4.5)],
        )
        self.assertEqual(
            self.query(
                "select cash_expected_usd,net_modeled_usd from legacy_observations where kind='CASH'"
            ),
            [(-15, -14)],
        )
        self.assertEqual(
            self.query("select actual_fee_usd from legacy_observations where kind='EXEC_FEE'"),
            [(1.25,)],
        )
        self.assertEqual(
            self.query("select active_contract from legacy_observations where kind='ACTIVE_CONTRACT'"),
            [(1,)],
        )
        data = self.report()
        self.assertEqual(data["ops"]["safety"], {"HOLD": 1, "RECOVERY": 1})
        self.assertEqual(data["ops"]["legacy"]["WATCHDOG_START"], 1)
        self.assertEqual(data["ops"]["legacy"]["WATCHDOG_STOP"], 1)
        self.assertEqual(data["blocked"]["by_reason"], {"DailyTargetCap": 1, "MaxMicrosCap": 1})
        self.assertEqual(data["performance"]["drift_usd"], -1)
        self.assertIsNone(data["execution"]["multi_fill_rate"])
        self.assertEqual(data["performance"]["legacy_cash_gap_usd"]["mean"], -1)
        self.assertEqual(data["execution"]["legacy_execution_fees_usd"]["mean"], 1.25)
        self.assertIn("Legacy expected cash", self.report(md=True))

    def test_legacy_fee_variants(self):
        for key in (
            "exec fee",
            "execution fees",
            "actualFee",
            "actualFees",
            "commission",
            "fees",
            "feeUSD",
        ):
            event = schema.parse_legacy(f"{DAY} 09:01:02 {key}=$1.25", {})
            self.assertEqual(event["actualFeeUSD"], 1.25)

    def test_legacy_clock_only_explicit_date(self):
        self.log.write_text("09:00:03 TRADE PnL=+$1,234.50 slot=VBreak2 side=SHORT\n")
        self.ingest("--strategy-log", self.log, "--bot", "v7", "--trading-date", DAY)
        self.assertEqual(
            self.query("select net_actual_usd,slot,side from trades"), [(1234.5, "VBreak2", "SHORT")]
        )

    def test_snapshots_three_pass_and_ops(self):
        self.write_json(
            "fleet/checks/a/summary.json",
            {
                "checked_at_utc": BASE["ts"],
                "accounts": [
                    {"alias": "lane-a", "firm": "lucid", "bot": "v47", "latency_ms": 80, "stale": True},
                    {"alias": "lane-b", "durationMs": 20, "connected": False},
                ],
            },
        )
        self.write_json(
            "watch/a/evidence.json",
            {
                "ts": BASE["ts"],
                "health": {"connected": True, "open_orders": [], "open_positions": [{}]},
                "status": "OK",
            },
        )
        ops = self.write_json(
            "ops.json", [OPS, {**OPS, "ts": "2026-12-21T15:30:01Z", "sshRttMs": 30, "ntpOffsetMs": 1}]
        )
        for flag, path, n in [
            ("--fleet-dir", self.root / "fleet", 2),
            ("--livewatch-dir", self.root / "watch", 1),
            ("--ops-json", ops, 2),
        ]:
            self.assertEqual([self.ingest(flag, path)["inserted"] for _ in range(3)], [n, 0, 0])
        result = self.report()
        o = result["ops"]
        self.assertEqual((o["checks"], o["stale_polls"], o["disconnected_checks"]), (5, 1, 1))
        self.assertEqual(o["ssh_rtt_ms"]["median"], 21.25)
        self.assertAlmostEqual(o["ssh_rtt_ms"]["p95"], 29.125)
        self.assertEqual((o["max_abs_ntp_ms"], o["peak_ram_mb"]), (2, 1234))
        self.assertEqual(o["sshd"], {"RUNNING": 2})
        self.assertEqual(o["updates"], {"STOPPED": 2})
        self.assertEqual(
            self.query("select open_orders,open_positions from ops_health where source='live_watch'"),
            [(0, 1)],
        )
        self.assertIn("WATCHER_STALE", result["flags"])
        self.assertEqual(self.report("--firm", "lucid")["ops"]["checks"], 1)

    def test_privacy_all_paths_and_outputs(self):
        tokens = private_tokens()
        text = " ".join(tokens)
        leaf = tokens[3].split(chr(92))[-1]
        nested = schema.sanitize_obj(
            {"nested": [text, {"api_key": leaf, "username": leaf, "accountId": leaf}]}
        )
        self.log.write_text(
            line("safety_event", detail=text, build=tokens[4])
            + line(alias=tokens[0], entrySignal=tokens[1])
            + f"{DAY} 09:00:30 HOLD {text}\n"
        )
        ops = self.write_json(
            "check.json", {**OPS, "bot": tokens[5], "debug": text, "alias": tokens[1]}
        )
        self.write_json(
            "fleet/summary.json", {"ts": OPS["ts"], "status": text, "alias": tokens[0], "detail": text}
        )
        outputs = [
            json.dumps(nested),
            json.dumps(self.strategy()),
            json.dumps(self.ingest("--ops-json", ops)),
            json.dumps(self.ingest("--fleet-dir", self.root / "fleet")),
            json.dumps(
                self.ingest(
                    "--record-ledger",
                    "--firm",
                    tokens[0],
                    "--alias",
                    tokens[1],
                    "--date",
                    DAY,
                    "--status",
                    "pass",
                )
            ),
            self.report(md=True),
            json.dumps(self.report()),
            self.report("--bot", tokens[1], md=True),
            self.invoke(sys.executable, "-B", "ingest.py", "--invalid", tokens[2], code=2),
        ]
        with sqlite3.connect(self.db) as db:
            outputs.append("\n".join(db.iterdump()))
            blobs = [x.read_bytes() for x in self.state.iterdir() if x.is_file()]
        for value in [*tokens, leaf]:
            self.assertFalse(any(value in out for out in outputs))
            self.assertFalse(any(value.encode() in blob for blob in blobs))
        self.assertIn(schema.MASK, self.mirror.read_text())

    def test_secondary_redaction_on_report(self):
        self.log.write_text(line())
        self.strategy()
        value = private_tokens()[1]
        with sqlite3.connect(self.db) as db:
            db.execute("update trades set slot=?", (value,))
        self.assertFalse(value in self.report(md=True))
        self.assertFalse(value in json.dumps(self.report()))

    def test_ledger_economics(self):
        items = [
            ("purchase", "--eval-cost", "80"),
            ("pass",),
            ("fail", "--reset-cost", "10"),
            ("payout", "--payout", "220", "--vps-cost", "20"),
        ]
        for status, *args in items:

            def add():
                return self.ingest(
                    "--record-ledger", *self.context, "--status", status, "--date", DAY, *args
                )

            self.assertEqual([add()["inserted"] for _ in range(3)], [1, 0, 0])
        firm = self.report("--days", "30", "--through", DAY)["firms"]["lucid"]
        self.assertEqual(
            (firm["pass_rate"], firm["cost_per_pass_usd"], firm["net_cash_usd"], firm["roi"]),
            (0.5, 110, 110, 1),
        )
        self.assertEqual((firm["payouts_per_30d"], firm["payout_usd_per_30d"]), (1, 220))
        self.assertFalse(self.report("--firm", "mffu")["firms"])

    def test_scorecard_math_and_blocked(self):
        self.log.write_text(
            line()
            + line(
                entrySignal="second",
                slot="Night",
                entrySlipTicks=3,
                exitSlipTicks=-1,
                exitReason="ProfitTarget",
                grossUSD=20,
                netActualUSD=15,
                netModeledUSD=16,
                fillCount=1,
                entrySpanMs=50,
                mfeTicks=25,
                maeTicks=3,
            )
            + line("signal_blocked")
            + line("signal_blocked", slot="Night")
            + line("signal_blocked", reason="NewsBlackout")
        )
        self.strategy()
        data = self.report()
        e, p, b = data["execution"], data["performance"], data["blocked"]
        self.assertEqual(
            e["slippage"]["entry"]["ticks"], {"n": 2, "mean": 2, "median": 2, "p95": 2.9, "max": 3}
        )
        self.assertEqual(e["slippage"]["stop"]["usd"]["mean"], 3)
        self.assertEqual(
            self.report("--tick-usd", "1.25")["execution"]["slippage"]["target"]["usd"]["mean"], -2.5
        )
        self.assertEqual(
            (
                e["fee_per_rt_usd"],
                e["partial_fill_rate"],
                e["multi_fill_rate"],
                e["entry_span_ms"]["p95"],
            ),
            (2.5, 1, 0.5, 48),
        )
        self.assertAlmostEqual(e["mfe_capture"], 1 / 3)
        self.assertAlmostEqual(e["mae_loss_capture"], 10 / 12)
        self.assertEqual(e["mfe_mae_ratio"], 2)
        self.assertEqual(
            (p["win_rate"], p["profit_factor"], p["expectancy_usd"], p["drift_usd"]), (0.5, 1, 0, -2)
        )
        self.assertEqual(p["by_slot"]["VORB"]["per_day"], 1)
        self.assertEqual(b["by_reason"], {"DailyEntryStop": 2, "NewsBlackout": 1})
        self.assertEqual(b["by_slot"], {"Night": 1, "VORB": 2})
        self.assertEqual(b["top_reason"], "DailyEntryStop")
        self.assertIn("BLOCK_REVIEW", data["flags"])

    def test_wilson_and_drift_flags(self):
        self.log.write_text("".join(line(entrySignal=f"entry{i}") for i in range(19)))
        self.strategy()
        self.assertNotIn("WINRATE_UNDER_BAND", self.report()["flags"])
        with self.log.open("a") as stream:
            stream.write(line(entrySignal="last"))
        self.strategy()
        data = self.report()
        self.assertAlmostEqual(data["performance"]["wilson_95"][1], 0.16112516)
        self.assertEqual(data["performance"]["expectancy_per_risk_usd"], -15 / 7)
        for flag in (
            "SLIPPAGE_HIGH",
            "FEE_ABOVE_MODEL",
            "FILL_FRAG_HIGH",
            "WINRATE_UNDER_BAND",
            "DRIFT_NEGATIVE",
        ):
            self.assertIn(flag, data["flags"])
        self.assertNotIn("WINRATE_UNDER_BAND", self.report("--win-rate-floor", "0.1")["flags"])

    def test_windows_and_filters(self):
        self.log.write_text(
            line() + line(tradingDate="2026-12-15") + line(tradingDate="2026-12-14") + line(bot="other")
        )
        self.strategy()
        self.assertEqual(
            self.report("--days", "7", "--through", DAY, "--bot", "v47")["counts"]["trades"], 2
        )
        self.assertEqual(self.report("--days", "90", "--through", DAY)["counts"]["trades"], 4)
        self.assertFalse(self.report("--firm", "boxcar")["counts"]["trades"])

    def test_missing_input_and_invalid_args(self):
        self.assertFalse(self.strategy(code=1)["ok"])
        self.assertIn("error", self.ingest("--record-ledger", code=2))
        self.assertIn("error", self.ingest("--strategy-log", self.log, "--ops-json", self.log, code=2))

    def test_ssh_wrapper_synthetic_only(self):
        ssh = self.root / "ssh"
        ssh.write_text(
            "#!/bin/sh\nprintf '%s\\n' '" + json.dumps({**OPS, "ignored": private_tokens()[0]}) + "'\n"
        )
        ssh.chmod(0o700)
        env = {**self.env, "PATH": str(self.root) + os.pathsep + self.env["PATH"]}
        out = self.invoke("bash", "ops_probe.sh", "fixture", env=env)
        self.assertFalse(private_tokens()[0] in out)
        data = json.loads(out)
        self.assertGreaterEqual(data["sshRttMs"], 0)
        self.assertEqual(data["ntWorkingSetMB"], 1234)
        self.assertEqual(self.invoke("bash", "ops_probe.sh", "-bad", code=2, env=env), "")

    def test_daily_report_and_partial_failure(self):
        day = datetime.now(schema.CT).date().isoformat()
        self.log.write_text(line(tradingDate=day))
        path = self.root / "sources.tsv"
        path.write_text(f"{self.log}\tlucid\tlane-a\tv47\n")
        env = {**self.env, "ATS_TELEMETRY_SOURCES": str(path)}
        self.invoke("bash", "telemetry_sync.sh", env=env)
        report = self.state / "reports" / f"{day}.md"
        self.assertIn("**Trades 1**", report.read_text())
        env["ATS_TELEMETRY_OPS_JSON"] = str(self.root / "missing")
        self.invoke("bash", "telemetry_sync.sh", env=env, code=1)
        self.assertIn("Incomplete evidence", report.read_text())
        self.assertFalse(list(self.state.glob(".sync.*")))

    def test_strategy_emitter_wire_parity(self):
        """Verify exact TELEMETRY_V1 wire lines emitted by v47/v8/MFFU ingest cleanly."""
        self.log.write_text(
            "\n".join(
                [
                    '2026-12-21 09:00:01.000 waiting: TELEMETRY_V1 {"v":1,"event":"trade_complete","ts":"2026-12-21T15:15:01Z","tradingDate":"2026-12-21","bot":"FastEval50K","build":"v47","slot":"VORB","side":"LONG","entrySignal":"FPL1","qtyRequested":10,"qtyFilled":10,"fillCount":2,"entrySpanMs":45,"signalPrice":21500.25,"avgEntryPrice":21500.5,"entrySlipTicks":1,"exitReason":"FPX","expectedExitPrice":21520,"avgExitPrice":21519.75,"exitSlipTicks":1,"mfeTicks":112,"maeTicks":18,"grossUSD":385,"actualFeeUSD":10,"modeledFeeUSD":20,"netActualUSD":375,"netModeledUSD":365,"driftUSD":10,"holdSeconds":4501,"yardstick":320.5,"roomBefore":2000,"stopTicks":240,"targetTicks":480}',
                    '2026-12-21 09:05:01.000 waiting: TELEMETRY_V1 {"v":1,"event":"trade_complete","ts":"2026-12-21T15:20:01Z","tradingDate":"2026-12-21","bot":"FastEval50K","build":"v47","slot":"VORB","side":"SHORT","entrySignal":"FPS2","qtyRequested":1,"qtyFilled":1,"fillCount":1,"entrySpanMs":0,"signalPrice":21500,"avgEntryPrice":21500,"entrySlipTicks":0,"exitReason":"StopLoss","expectedExitPrice":null,"avgExitPrice":21510,"exitSlipTicks":null,"mfeTicks":4,"maeTicks":40,"grossUSD":-20,"actualFeeUSD":-1,"modeledFeeUSD":2,"netActualUSD":null,"netModeledUSD":-22,"driftUSD":null,"holdSeconds":300,"yardstick":320.5,"roomBefore":2000,"stopTicks":40,"targetTicks":80}',
                    '2026-12-21 12:00:01.000 signal skipped, TELEMETRY_V1 {"v":1,"event":"signal_blocked","ts":"2026-12-21T18:00:01Z","tradingDate":"2026-12-21","bot":"FastEval50K_MFFU","build":"v1","slot":"VBreak2","side":"LONG","reason":"DailyCap","signalPrice":21510,"yardstick":320.5,"room":2000,"dayPnl":700,"intendedQty":8,"cappedQty":0}',
                    '2026-12-21 17:00:01.000 waiting: TELEMETRY_V1 {"v":1,"event":"session_eod","ts":"2026-12-21T23:00:01Z","tradingDate":"2026-12-21","bot":"FastEval50K","build":"v47","yardstick":null,"roomStart":null,"roomEnd":2375,"floorRel":-2000,"confirmedProfit":375,"modelProfit":365,"driftUSD":10,"dayPnl":365,"tradesCount":1,"blockedCount":0,"holdCount":0}',
                ]
            )
            + "\n"
        )
        res = self.strategy()
        self.assertEqual((res["inserted"], res["rejected"], res["errors"]), (4, 0, 0))
        # Stage 2 calibration trade with actualFeeUSD=-1 MUST be stored as NULL (never -1.0!)
        fees = self.query("select entry_signal, alias, actual_fee_usd from trades order by entry_signal")
        self.assertEqual(fees, [("FPL1", "lane-a", 10.0), ("FPS2", "lane-a", None)])
        rep = self.report()
        self.assertEqual(rep["counts"]["trades"], 2)
        self.assertAlmostEqual(rep["execution"]["fee_per_rt_usd"], 1.0, places=4)

    def test_r171_regressions_no_duplicate_trades_cash_gap_and_sanitizer(self):
        """R171 B1 (no duplicate trade from closed summary), B2 (net cash gap), B7 (sanitizer)."""
        self.log.write_text(
            "\n".join(
                [
                    "2026-12-21 11:15:01.000 cash expected 50375.00 from 50000.00, gross 385.00, modeled net 365.00, execution fees 10, execution sequence 2",
                    '2026-12-21 11:15:01.001 waiting: TELEMETRY_V1 {"v":1,"event":"trade_complete","ts":"2026-12-21T17:15:01Z","tradingDate":"2026-12-21","bot":"FastEval50K","build":"v47","slot":"VORB","side":"LONG","entrySignal":"FPL1","qtyRequested":10,"qtyFilled":10,"fillCount":2,"entrySpanMs":45,"signalPrice":21500.25,"avgEntryPrice":21500.5,"entrySlipTicks":1,"exitReason":"FPX","expectedExitPrice":21520,"avgExitPrice":21519.75,"exitSlipTicks":1,"mfeTicks":112,"maeTicks":18,"grossUSD":385,"actualFeeUSD":10,"modeledFeeUSD":20,"netActualUSD":375,"netModeledUSD":365,"driftUSD":10,"holdSeconds":4501,"yardstick":320.5,"roomBefore":2000,"stopTicks":240,"targetTicks":480}',
                    "2026-12-21 11:15:01.002 closed long 10 micros, 21500.5 -> 21519.75 (FPX), model 365.00, daily 365.00 on 2026-12-21",
                    '2026-12-21 11:16:00.000 waiting: TELEMETRY_V1 {"v":1,"event":"safety_event","ts":"2026-12-21T17:16:00Z","tradingDate":"2026-12-21","bot":"FastEval50K","build":"v47","kind":"HOLD","detail":"account_id=EXAMPLE-12345 license_key=EXAMPLE-KEY-12345"}',
                ]
            )
            + "\n"
        )
        res = self.strategy()
        self.assertEqual((res["inserted"], res["rejected"], res["errors"]), (4, 0, 0))
        # B1: EXACTLY 1 trade row (never duplicated by "closed long 10 micros ... model 365.00"!)
        self.assertEqual(self.query("select count(*) from trades")[0][0], 1)
        # B2: legacy cash gap MUST be $10.00 (50375 - 50000 - 365), NOT $50,010!
        rep = self.report()
        self.assertAlmostEqual(rep["performance"]["legacy_cash_gap_usd"]["mean"], 10.0, places=4)
        self.assertNotIn("DRIFT_INCOMPLETE", rep["flags"])
        # B7: account_id= and license_key= MUST be redacted in SQLite AND JSONL!
        detail = self.query("select detail from safety_events")[0][0]
        self.assertNotIn("EXAMPLE-12345", detail)
        self.assertNotIn("EXAMPLE-KEY-12345", detail)
        mirror_text = self.mirror.read_text()
        self.assertNotIn("EXAMPLE-12345", mirror_text)
        self.assertNotIn("EXAMPLE-KEY-12345", mirror_text)

    def test_realized_model_line_is_not_read_as_a_year(self):
        """The generic pair pattern took the 2026 of the date for the modeled result."""
        event = schema.parse_legacy("2026-12-21 09:49:08.640 realized model 2026-12-21 -202.00", {})
        self.assertEqual(
            (event["event"], event["kind"], event["tradingDate"], event["netModeledUSD"]),
            ("legacy_observation", "REALIZED_MODEL", DAY, -202.0),
        )
        self.log.write_text(
            f"{DAY} 09:49:08.640 realized model {DAY} -202.00\n"
            # A trade closed after 17:00 belongs to the date in the line, not to the calendar day.
            f"{DAY} 17:30:00.000 realized model 2026-12-22 12.5\n"
        )
        self.assertEqual(self.strategy()["inserted"], 2)
        self.assertEqual(
            self.query("select trading_date,kind,net_modeled_usd from legacy_observations order by 1"),
            [(DAY, "REALIZED_MODEL", -202.0), ("2026-12-22", "REALIZED_MODEL", 12.5)],
        )
        # It is one side of a comparison, so it adds neither a trade nor a cash gap.
        report = self.report()
        self.assertEqual((report["counts"]["trades"], report["performance"]["legacy_cash_gap_usd"]["n"]), (0, 0))

    def test_rollback_projection_failure(self):
        with patch.dict(os.environ, self.env, clear=True):
            db = store.connect()
            try:
                db.execute("DROP TABLE trades")
                with self.assertRaises(sqlite3.OperationalError), db:
                    store.insert(db, schema.parse_line(line(), {}))
                self.assertEqual(db.execute("select count(*) from events").fetchone()[0], 0)
            finally:
                db.close()


if __name__ == "__main__":
    unittest.main()
