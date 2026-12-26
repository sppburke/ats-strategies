import hashlib
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import drift_audit
import ingest
import report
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

# The four live strategies. Tests that read them are skipped where the sources are missing.
STRATEGIES = {
    "FastEval50K": ROOT.parent / "impl_v47/FastEval50K.cs",
    "FastFunded50K": ROOT.parent / "impl_ff8/FastFunded50K.cs",
    "FastEval50K_MFFU": ROOT.parent / "impl_mffu_eval_v1/FastEval50K_MFFU.cs",
    "FastFunded50K_MFFU": ROOT.parent / "impl_mffu_funded_v1/FastFunded50K_MFFU.cs",
}
HAS_SOURCES = all(path.is_file() for path in STRATEGIES.values())
# Lines as v48 writes them. A timer or a callback has no bar, and its line leaves those values out.
STAGES = "recon=0.4 total=20.9 save=15.3 brackets=1.0 check=4.0 enter=0.5"
DISPATCH = f"waiting: dispatch timing ms barToSub=0.6 watch=0.2 {STAGES} barLag=422.0"
EXIT = "waiting: exit timing ms barToExit=0.2 prep=0.4 exitCall=0.3 barLag=104.0"
TIMER_EXIT = "waiting: exit timing ms prep=1.4 exitCall=0.7 barLag=-50.0"
PREPARED = "FastEval50K live path prepared, methods=563, ms=412"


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
        self.env = {
            k: v
            for k, v in os.environ.items()
            if not k.startswith(("ATS_TELEMETRY_", "ATS_MACRO_CALENDAR_", "ATS_EXECUTION_PHYSICS_", "ATS_DEPLOYMENT_"))
            and k != "HARNESS_DEPLOYMENT_VALIDATION"
        }
        self.env.update(
            ATS_TELEMETRY_DIR=str(self.state),
            ATS_TELEMETRY_HIST_PARQUET=str(self.root / "no_history.parquet"),
            ATS_MACRO_CALENDAR_REFRESH="0",
            HOME=str(self.root),
            TMPDIR=str(self.root),
        )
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


class SourceModeTests(Harness):
    bot = "FastEval50K"

    def setUp(self):
        super().setUp()
        self.state.mkdir()
        self.sources = self.state / "sources.tsv"
        self.pull_map = self.state / "pull_map.tsv"
        self.snapshots = self.state / "snapshots"
        self.day = datetime.now(schema.CT).date().isoformat()
        self.daily = self.state / "reports" / f"{self.day}.md"

    def trade(self, alias="lane-a", hour=9, **fields):
        return line(
            bot=self.bot, build="v49", alias=alias, tradingDate=self.day,
            ts=f"{self.day}T{hour:02d}:10:00-06:00", qtyFilled=1, qtyRequested=1, fillCount=1, **fields
        )

    def fake_transport(self):
        from test_log_pull import SSH

        transport = self.root / "fake-transport"
        transport.write_text(SSH)
        transport.chmod(0o700)
        self.env["ATS_TELEMETRY_SSH_BIN"] = str(transport)

    def test_pull_modes_archive_attribution_and_offline_bar_skip(self):
        self.fake_transport()
        self.pull_map.write_text(
            f"hostA\tlucid\tlane-a\t{self.bot}\tbroker_sim\n"
            f"hostB\tboxcar\tlane-b\t{self.bot}"
        )
        (self.root / "reply.hostA").write_text(self.trade())
        (self.root / "reply.hostB").write_text(self.trade("lane-b", tradingMode="real_money"))
        self.invoke("bash", "log_pull.sh")
        (self.root / "reply.hostA").write_text(self.trade(hour=11))
        self.invoke("bash", "log_pull.sh")
        self.assertEqual(
            self.query("SELECT firm,alias,trading_mode FROM trades ORDER BY alias"),
            [("lucid", "lane-a", "broker_sim")] * 2 + [("boxcar", "lane-b", None)],
        )
        archived, = (self.snapshots / "archive").glob("*.log")
        numbered = archived.with_name(archived.stem + "-2.log")
        numbered.write_bytes(archived.read_bytes())
        with patch.dict(os.environ, self.env, clear=True):
            labels = {path: fields for path, *fields in drift_audit.logs(())}
        for path in (archived, numbered, self.snapshots / f"lane-a_{self.bot}.log"):
            self.assertEqual(labels[path], ["lucid", "lane-a", self.bot, False])
        (self.root / "status.hostA").write_text("255")
        (self.root / "calls").write_text("")
        self.invoke("bash", "telemetry_sync.sh", code=1)
        calls = [json.loads(row)[-2] for row in (self.root / "calls").read_text().splitlines()]
        self.assertEqual(calls, ["hostA", "hostB"])
        self.assertIn("Incomplete evidence", self.daily.read_text())

    def test_invalid_columns_rejected_before_transport_or_ingestion(self):
        self.fake_transport()
        self.log.write_text(self.trade())
        for path, source in ((self.sources, self.log), (self.pull_map, "hostA")):
            base = f"{source}\tlucid\tlane-a\t{self.bot}"
            invalid = [base + "\t" + suffix for suffix in (
                "", "sim", "BROKER_SIM", "real_money ", "real_money\t", "\tbroker_sim", "broker_sim\textra"
            )]
            invalid.append(base.replace("lucid", ""))
            path.write_text("\n".join(invalid))
        result = self.invoke("bash", "telemetry_sync.sh", code=1)
        self.assertEqual(result.count("invalid pull map row"), len(invalid))
        self.assertFalse((self.root / "calls").exists())
        self.assertIn("Incomplete evidence", self.daily.read_text())
        with patch.dict(os.environ, self.env, clear=True), closing(store.connect(readonly=True)) as db:
            self.assertEqual(list(drift_audit.logs(())), [])
            self.assertEqual(list(db.execute("SELECT * FROM trades")), [])

    def deployment_receipt(self, alias="lane-a", mode="broker_sim"):
        source = dict(firm="lucid", alias=alias, bot=self.bot, build="v49")
        return self.write_json(f"deployment/deployment_{mode}.json", dict(
            candidate_commit="a" * 40, registration_sha256="b" * 64, locked_params={"X": 1},
            pack_id="fixture", strategy_sha256="c" * 64, mode="standalone", eval_mode="same",
            execution_config={"Y": 2}, deployment_mode=mode, max_units_per_slot=1,
            calibration_start_utc="2026-12-23T01:00:00Z", frozen_utc="2026-12-23T00:00:00Z",
            sources=[source],
        ))

    def test_mode_migration_deployment_rotation_and_conflicts(self):
        path = self.deployment_receipt()
        self.env["ATS_DEPLOYMENT_DIR"] = str(path.parent)
        first = hashlib.sha256(path.read_bytes()).hexdigest()
        args = ["--firm", "lucid", "--alias", "lane-a", "--bot", self.bot]
        old = self.trade(tradingMode="broker_sim")
        self.log.write_text("prefix\n" + old)
        self.ingest("--strategy-log", self.log, *args)
        original = self.mirror.read_bytes()
        with self.log.open("a") as out:
            out.write(self.trade(hour=11))
        args += ["--trading-mode", "broker_sim"]
        migrated = self.ingest("--strategy-log", self.log, *args)
        self.assertEqual((migrated["inserted"], migrated["duplicates"]), (1, 0))
        self.log.write_text(old + self.trade(hour=11))
        rolled = self.ingest("--strategy-log", self.log, *args)
        self.assertEqual((rolled["inserted"], rolled["duplicates"]), (0, 2))
        path.write_text(json.dumps(dict(json.loads(path.read_text()), locked_params={"X": 2})))
        second = hashlib.sha256(path.read_bytes()).hexdigest()
        # A fresh pathname forces full replay. The old trade keeps the first receipt forever.
        replay = self.root / "copy.log"
        replay.write_text(self.trade(hour=11) + self.trade(hour=13))
        recounted = self.ingest("--strategy-log", replay, *args)
        self.assertEqual((recounted["inserted"], recounted["duplicates"]), (1, 1))
        expected = [(None, None, None), ("broker_sim", 1, first), ("broker_sim", 1, second)]
        sql = "SELECT trading_mode,source_verified,deployment_id FROM trades ORDER BY ts"
        self.assertEqual(self.query(sql), expected)
        self.assertTrue(self.mirror.read_bytes().startswith(original))
        before = self.mirror.read_bytes()
        # Reject a map switch even if the file only contains previously unseen lines.
        replay.write_text(self.trade(hour=14))
        wrong = [*args[:-1], "real_money"]
        self.ingest("--strategy-log", replay, *wrong, code=1)
        conflict = self.root / "conflicting.log"
        for row in (self.trade(hour=11), self.trade(hour=15, tradingMode="broker_sim"), self.trade("other")):
            conflict.write_text(row)
            self.ingest("--strategy-log", conflict, *wrong, code=1)
        self.assertEqual(self.query(sql), expected)
        self.assertEqual(self.mirror.read_bytes(), before)

    def test_rolling_replay_of_older_wire_only_mode_stays_unverified(self):
        old = self.trade(tradingMode="broker_sim")
        self.sources.write_text(f"{self.log}\tlucid\tlane-a\t{self.bot}\n")
        self.log.write_text("prefix\n" + old)
        context = dict(firm="lucid", alias="lane-a", bot=self.bot, build=None, tradingDate=None)
        # An older warehouse projected the wire claim without an independent source attestation.
        with patch.dict(os.environ, self.env, clear=True), closing(store.connect()) as db:
            with db:
                db.execute("ALTER TABLE trades DROP COLUMN source_verified")
                db.execute("ALTER TABLE trades DROP COLUMN deployment_id")
                with patch.dict(store.COLUMNS, {"trade_complete": store.COLUMNS["trade_complete"][:-2]}):
                    store.insert(db, {**schema.parse_wire(old, context), "tradingMode": "broker_sim"})
                store.checkpoint(
                    db, store.digest(str(self.log)), self.log.stat().st_size,
                    store.digest(self.log.read_text()), store.digest(store.canonical(["strategy", context])),
                )
            store.flush_jsonl(db)
        mirror = self.mirror.read_bytes()
        self.log.write_text(old + self.trade(hour=11))
        stats = self.invoke("bash", "telemetry_sync.sh")
        result, = [json.loads(row) for row in stats.splitlines() if '"inserted"' in row]
        self.assertEqual((result["inserted"], result["duplicates"], result["rejected"]), (1, 1, 0))
        self.assertEqual(self.query("SELECT last_offset,prefix_hash FROM ingested_sources"),
                         [(self.log.stat().st_size, store.digest(self.log.read_text()))])
        self.assertTrue(self.mirror.read_bytes().startswith(mirror))
        self.assertEqual(self.query("SELECT payload FROM events ORDER BY id LIMIT 1"), [(mirror.decode().strip(),)])
        self.assertEqual(self.query("SELECT trading_mode,source_verified FROM trades ORDER BY ts"),
                         [("broker_sim", None), (None, None)])
        with patch.dict(os.environ, self.env, clear=True), closing(store.connect(readonly=True)) as db:
            for row in drift_audit.table(db, "trade_complete"):
                self.assertIsNone(row["tradingMode"])
                self.assertIsNone(row["deploymentId"])

    def test_rollback_keeps_mixed_monitoring_and_incremental_ingest(self):
        other = self.root / "another log.log"
        self.log.write_text(self.trade())
        other.write_text(self.trade("lane-b"))
        self.sources.write_text(
            f"{self.log}\tlucid\tlane-a\t{self.bot}\tbroker_sim\n"
            f"{other}\tlucid\tlane-b\t{self.bot}\treal_money"
        )
        self.snapshots.mkdir()
        (self.snapshots / "lane-a_v46.log").write_text("")
        sim, real = self.deployment_receipt(), self.deployment_receipt("lane-b", "real_money")
        enabled = {**self.env, "ATS_DEPLOYMENT_DIR": str(sim.parent)}
        self.invoke("bash", "telemetry_sync.sh", env=enabled)
        evidence = self.query("SELECT event_hash,deployment_id FROM trades ORDER BY alias")
        self.assertEqual([digest for _, digest in evidence], [hashlib.sha256(p.read_bytes()).hexdigest() for p in (sim, real)])
        retained = self.mirror.read_bytes()
        self.assertIn("**Trades 2**", self.daily.read_text())
        # Keep the mode-aware suite and source maps, remove deployment and publication settings.
        self.assertIn("skipped_unconfigured", self.invoke("bash", "telemetry_sync.sh"))
        self.assertEqual(self.query("SELECT event_hash,deployment_id FROM trades ORDER BY alias"), evidence)
        with other.open("a") as out:
            out.write(self.trade("lane-b", hour=11))
        stats = self.invoke("bash", "telemetry_sync.sh")
        self.assertIn("skipped_unconfigured", stats)
        self.assertEqual(self.query("SELECT deployment_id FROM trades ORDER BY ts DESC LIMIT 1"), [(None,)])
        ingested = [json.loads(row) for row in stats.splitlines() if '"inserted"' in row]
        self.assertEqual([(r["inserted"], r["duplicates"]) for r in ingested], [(0, 0), (1, 0)])
        self.assertTrue(self.mirror.read_bytes().startswith(retained))
        self.assertIn("**Trades 3**", self.daily.read_text())
        self.assertNotIn("Incomplete evidence", self.daily.read_text())
        audit = json.loads((self.state / "drift_latest.json").read_text())
        self.assertEqual(set(audit["summary"]["gate_d"]), set(schema.TRADING_MODES))
        self.assertTrue(all(gate["qualified"] == 0 for gate in audit["summary"]["gate_d"].values()))
        self.assertEqual(
            sorted(t["tradingMode"] for s in audit["sessions"] for t in s["trades"]),
            ["broker_sim", "real_money", "real_money"],
        )

    def test_cached_audit_without_bar_pull_preserves_monitoring_only(self):
        self.snapshots.mkdir()
        (self.snapshots / "lane-a_v46.log").touch()
        private = self.deployment_receipt().parent
        ready = private / "ready_broker_sim.json"
        ready.write_text("{}")
        snapshot = self.write_json("inputs/execution_physics_broker_sim.json", {"previous": True})
        self.env.update(ATS_DEPLOYMENT_DIR=str(private), ATS_EXECUTION_PHYSICS_DIR=str(snapshot.parent))
        self.assertIn("skipped_no_bar_refresh", self.invoke("bash", "telemetry_sync.sh"))
        self.assertFalse(ready.exists())
        self.assertEqual(json.loads(snapshot.read_bytes()), {"previous": True})
        self.assertTrue((self.state / "drift_cumulative.json").is_file())
        self.assertNotIn("Incomplete evidence", self.daily.read_text())


class FillLatencyTests(Harness):
    sig = "FPL1_sample"
    fpx = "FPX1_" + sig
    deadline = f"scheduled CT deadline {DAY}T11:15:00"

    def stop(self, eid, fraction, state="Working"):
        return (
            f"{DAY} 09:00:00.250 order S{eid} Stop loss ({self.sig}) Sell {state} qty 1 filled 0 "
            f"stop 90 limit 0 error NoError  OCO {eid} at {DAY}T09:00:00.{fraction}-06:00"
        )

    def request(self, reason):
        return [f"exit wanted: {reason}", f"exit ({reason}) checking {self.fpx} qty 2 signed 2"]

    def trade(self, orders=(), intent=(), *, slot="open", at="11:15:00", exit_name=None):
        name = exit_name or self.fpx
        return [
            f"{DAY} 08:25:00.010 FastEval50K v49, module example",
            f"{DAY} 09:00:00.050 submitting {slot} entry {self.sig} side 1 qty 2 stop 40 target 80 ticks",
            f"{DAY} 09:00:00.120 execution A order O1 {self.sig} Buy qty 1 price 100 signal  at {DAY}T15:00:00.100Z commission 0",
            f"{DAY} 09:00:00.147 execution B order O1 {self.sig} Buy qty 1 price 100 signal  at {DAY}T09:00:00.125-06:00 commission 0",
            *orders,
            *(f"{DAY} {at}.001 {msg}" for msg in intent),
            f"{DAY} {at}.155 execution X order O2 {name} Sell qty 1 price 101 signal {self.sig} at {DAY}T{at}.1219876-06:00 commission 0",
            f"{DAY} {at}.156 execution Y order O2 {name} Sell qty 1 price 101 signal {self.sig} at {DAY}T{at}.110-06:00 commission 0",
            f"{DAY} {at}.160 closed long 2 micros, 100 -> 101 ({name}), model 0.00 on {DAY}",
        ]

    def event(self, *args, **kwargs):
        event, = schema.extract_fill_latencies(self.trade(*args, **kwargs))
        return event

    def test_first_working_per_execution_and_worst_delay(self):
        orders = [
            self.stop("A", "145"),
            self.stop("A", "210"),
            self.stop("B", "135", "Submitted"),
            self.stop("B", "1801236"),
        ]
        event = self.event(orders)
        self.assertEqual(event["fillToStopMs"], 55.124)
        self.assertNotIn("missingWorkingStops", event)
        self.assertNotIn("exitToFillMs", event)
        self.assertEqual(schema.PLAIN_ORDER.groups, 5)
        self.assertNotIn(self.sig, store.canonical(event))

    def test_incomplete_opaque_or_negative_stop_evidence(self):
        a, b = self.stop("A", "140"), self.stop("B", "155")
        for orders, missing in (
            ([], None),
            ([a.replace(self.sig, "other")], None),
            ([a.replace("Stop loss", "Profit target")], 2),
            ([a, a, b.replace("Working", "Accepted")], 1),
            ([self.stop("opaque1", "140"), self.stop("opaque2", "155")], None),
            ([a, self.stop("B", "1249999")], None),
        ):
            with self.subTest(orders=orders):
                event = self.event(orders)
                self.assertNotIn("fillToStopMs", event)
                self.assertEqual(event.get("missingWorkingStops"), missing)
        late = self.trade([a]) + [b.replace("09:00:00.250", "11:15:00.161")]
        self.assertEqual(schema.extract_fill_latencies(late)[0]["missingWorkingStops"], 1)

    def test_scheduled_exit_to_last_fpx_fill(self):
        legacy = [f"exit ({self.deadline}) qty 2 for {self.sig}"]
        for intent, slot, at in (
            (legacy, "open", "11:15:00"),
            (self.request(self.deadline), "open", "11:15:00"),
            (self.request(f"scheduled CT deadline {DAY}T10:30:00"), "open", "10:30:00"),
            (self.request("end of the slot"), "open", "11:15:00"),
            (self.request("end of the slot"), "midday", "14:30:00"),
        ):
            with self.subTest(intent=intent, slot=slot):
                event = self.event(intent=intent, slot=slot, at=at)
                self.assertEqual(event["exitToFillMs"], 121.988)
        retry = self.request(self.deadline)
        retry.extend([f"exit ({self.deadline}) withheld on final exposure check", retry[1]])
        self.assertEqual(self.event(intent=retry)["exitToFillMs"], 121.988)

    def test_unproven_exit_deadlines_do_not_measure(self):
        request = self.request(self.deadline)
        for intent in (
            request[:1],
            request[1:],
            self.request("emergency"),
            self.request("interrupted entry"),
            request + [f"exit ({self.deadline}) withheld on final exposure or closing-order check"],
            request + ["exit wanted: interrupted entry"],
            [f"exit ({self.deadline}) qty 2 for {self.sig}", f"exit (emergency) qty 2 for {self.sig}"],
            [request[0], request[1].replace(self.sig, "other")],
            [request[0], self.request("interrupted entry")[1]],
            [f"exit ({self.deadline}) qty 2 for other"],
        ):
            with self.subTest(intent=intent):
                self.assertNotIn("exitToFillMs", self.event(intent=intent))
        for name in ("Stop loss", "Profit target", "FPX2_" + self.sig):
            self.assertNotIn("exitToFillMs", self.event(intent=request, exit_name=name))
        self.assertNotIn("exitToFillMs", self.event(intent=request, slot="drill"))
        self.assertNotIn("exitToFillMs", self.event(intent=request, at="11:14:59"))

    def test_timing_field_domains_and_types(self):
        event = self.event()
        for key in ("fillToStopMs", "exitToFillMs", "missingWorkingStops"):
            with self.assertRaises(ValueError):
                schema.validate({**event, key: -1})
        with self.assertRaises(ValueError):
            schema.validate({**event, "missingWorkingStops": 1.5})
        for key in ("submitToFillMs", "barCloseToFillMs", "clockOffsetMinMs", "clockOffsetMaxMs"):
            self.assertEqual(schema.validate({**event, key: -1})[key], -1)
        self.assertEqual(
            [(store.snake(k), store.sql_type(k)) for k in store.COLUMNS["exec_timing"][-3:]],
            [("fill_to_stop_ms", "REAL"), ("exit_to_fill_ms", "REAL"), ("missing_working_stops", "INTEGER")],
        )

    def test_backfill_enriches_snapshots_without_moving_checkpoints(self):
        snapshots = self.state / "snapshots"
        archive = snapshots / "archive"
        archive.mkdir(parents=True)
        (self.state / "pull_map.tsv").write_text("host\tlucid\tlane-a\tFastEval50K\n")
        active = snapshots / "lane-a_FastEval50K.log"
        old = archive / "lane-a_FastEval50K_v48_2026-12-21-2.log"
        orders = [self.stop("A", "140"), self.stop("B", "165")]
        lines = self.trade(orders, self.request(self.deadline))
        active.write_text("\n".join(lines) + "\n" + line())
        old.write_text(("\n".join(self.trade(orders[:1])) + "\n").replace("v49", "v48"))
        context = dict(firm="lucid", alias="lane-a", bot="FastEval50K", build=None, tradingDate=None)
        event, = schema.extract_fill_latencies(lines, context=context)
        del event["fillToStopMs"], event["exitToFillMs"]
        with patch.dict(os.environ, self.env, clear=True), closing(store.connect()) as db:
            with db:
                store.insert(db, event)
                store.checkpoint(
                    db, store.digest(str(active)), active.stat().st_size, store.digest(active.read_text()),
                    store.digest(store.canonical(["strategy", context])),
                )
            store.flush_jsonl(db)
        before = self.query("SELECT * FROM ingested_sources")
        registry = self.query("SELECT * FROM events")
        mirror = self.mirror.read_bytes()
        result = self.ingest("--backfill-fill-latencies")
        self.assertEqual((result["files"], result["inserted"]), (2, 2))
        self.assertEqual(self.query("SELECT * FROM ingested_sources"), before)
        self.assertEqual(self.query("SELECT * FROM events ORDER BY id")[:1], registry)
        self.assertTrue(self.mirror.read_bytes().startswith(mirror))
        self.assertEqual(self.query("SELECT count(*) FROM trades"), [(0,)])
        self.assertEqual(
            self.query(
                "SELECT build,fill_to_stop_ms,exit_to_fill_ms,missing_working_stops FROM exec_timings "
                "WHERE firm='lucid' AND alias='lane-a' AND bot='FastEval50K' ORDER BY build,fill_to_stop_ms"
            ),
            [("v48", None, None, 1), ("v49", None, None, None), ("v49", 40, 121.988, None)],
        )
        enriched = self.mirror.read_bytes()
        replay = self.ingest("--backfill-fill-latencies")
        self.assertEqual((replay["inserted"], replay["duplicates"]), (0, 2))
        self.assertEqual(self.query("SELECT * FROM ingested_sources"), before)
        self.assertEqual(self.mirror.read_bytes(), enriched)

    def test_backfill_bounds_and_unterminated_close(self):
        snapshots = self.state / "snapshots"
        snapshots.mkdir(parents=True)
        (snapshots / "partial_FastEval50K.log").write_text("\n".join(self.trade()))
        (snapshots / "oversize_FastEval50K.log").write_bytes(b"x" * (ingest.MAX_LINE + 1))
        with (snapshots / "large_FastEval50K.log").open("wb") as out:
            out.truncate(ingest.MAX_SNAPSHOT + 1)
        result = self.ingest("--backfill-fill-latencies", code=1)
        self.assertEqual((result["files"], result["errors"], result["inserted"]), (3, 2, 0))
        self.assertEqual(self.query("SELECT * FROM ingested_sources"), [])

    def test_incremental_ingest_and_backfill_agree_after_cancel_window(self):
        snapshots = self.state / "snapshots"
        snapshots.mkdir(parents=True)
        log = snapshots / "lucid_e1_FastEval50K.log"
        orders = [self.stop("A", "140"), self.stop("B", "180")]
        log.write_text("\n".join(self.trade(orders, self.request(self.deadline))) + "\n")
        _, closed = schema.parse_log_ts_100ns(f"{DAY}T11:15:00.160-06:00")
        os.utime(log, ns=(closed * 100, closed * 100))
        self.assertEqual(self.ingest("--backfill-fill-latencies")["inserted"], 0)
        after = (closed + schema.POST_CLOSE_WINDOW_100NS) * 100
        os.utime(log, ns=(after, after))
        self.ingest("--strategy-log", log, "--firm", "lucid", "--alias", "lucid_e1", "--bot", "FastEval50K")
        self.assertEqual(
            self.query("SELECT fill_to_stop_ms,exit_to_fill_ms FROM exec_timings"),
            [(55, 121.988)],
        )
        replay = self.ingest("--backfill-fill-latencies")
        self.assertEqual((replay["inserted"], replay["duplicates"]), (0, 1))

    def test_bannerless_replays_require_the_same_fill_and_measurements(self):
        snapshots = self.state / "snapshots"
        snapshots.mkdir(parents=True)
        self.log = snapshots / "lucid_e1_FastEval50K.log"
        self.context = ["--firm", "lucid", "--alias", "lucid_e1", "--bot", "FastEval50K"]
        stops = [self.stop("A", "220"), self.stop("B", "245")]
        lines = self.trade(stops)
        self.log.write_text("\n".join(lines) + "\n")
        self.strategy()
        replay = "\n".join(lines[1:]) + "\n"
        self.log.write_text(replay)
        self.assertEqual(self.strategy()["inserted"], 0)
        self.assertEqual(self.ingest("--backfill-fill-latencies")["duplicates"], 1)
        self.assertEqual(self.query("SELECT build,fill_to_stop_ms FROM exec_timings"), [("v49", 120)])

        self.log.write_text(replay.replace("09:00:00.220", "09:00:03.100"))
        self.strategy()
        slow = self.report()
        self.assertEqual(slow["execution"]["fill_to_stop_ms"], report.stats([120, 3000]))
        self.assertIn("STOP_PLACEMENT_SLOW", slow["flags"])
        self.log.write_text(replay.replace(stops[1], ""))
        self.assertEqual(self.ingest("--backfill-fill-latencies")["inserted"], 1)
        self.assertEqual(self.strategy()["inserted"], 0)
        self.assertEqual(self.report()["execution"]["missing_working_stops"], 1)

        for other in (replay.replace(self.sig, "FPL2_sample"), replay.replace("open entry", "midday entry")):
            self.log.write_text(other)
            self.strategy()
        self.assertEqual(self.report()["execution"]["fill_latency_samples"], 5)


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
        self.assertEqual(data["alias"], "fixture")
        self.assertEqual(self.invoke("bash", "ops_probe.sh", "-bad", code=2, env=env), "")

    def test_spd003_process_priority_restarts_and_bargap_barminute(self):
        # Validate vps_ops_probe.ps1 emits the 3 SPD-003 fields with isolated guards.
        ps1 = (ROOT / "vps_ops_probe.ps1").read_text(encoding="ascii")
        for token in ("ntPriorityClass", "ntStartTimeUtc", "logicalProcessorCount", "ProcessorCount", "PriorityClass", "StartTime"):
            self.assertIn(token, ps1)

        # Schema bounds: invalid priority class, non-positive CPU count, and out-of-range barMinute rejected.
        with self.assertRaises(ValueError):
            schema.validate({**OPS, "event": "ops_health", "tradingDate": DAY, "ntPriorityClass": "Bogus"})
        with self.assertRaises(ValueError):
            schema.validate({**OPS, "event": "ops_health", "tradingDate": DAY, "logicalProcessorCount": 0})
        with self.assertRaises(ValueError):
            schema.validate({**BASE, "event": "signal_blocked", **FIXTURES["signal_blocked"], "reason": "BarGap", "barMinute": 1441})

        # Two distinct barMinute BarGap rows at identical timestamp produce two distinct warehouse rows!
        self.log.write_text(
            line("signal_blocked", reason="BarGap", slot="VBreak2", barMinute=690)
            + line("signal_blocked", reason="BarGap", slot="VBreak2", barMinute=720)
        )
        res = self.strategy()
        self.assertEqual((res["inserted"], res["duplicates"], res["ok"]), (2, 0, True))
        mins = [r[0] for r in self.query("select bar_minute from blocked_signals order by bar_minute")]
        self.assertEqual(mins, [690, 720])

        # Single probe -> nt_restarts is None (unknown, distinct from 0).
        p1 = self.root / "ops1.json"
        p1.write_text(json.dumps({
            **OPS, "ts": "2026-12-22T14:00:00Z", "ntPid": 552,
            "ntPriorityClass": "High", "ntStartTimeUtc": "2026-12-22T13:00:00Z", "logicalProcessorCount": 4,
        }))
        self.ingest("--ops-json", p1, "--alias", "chi1")
        r1 = self.report()
        self.assertIsNone(r1["ops"]["nt_restarts"])
        self.assertEqual(r1["ops"]["logical_processors"], [4])
        self.assertEqual(r1["ops"]["nt_priority_classes"], {"High": 1})

        # Second probe with null start time + third probe with same PID and SAME start time -> 0 restarts!
        p2 = self.root / "ops2.json"
        p2.write_text(json.dumps([
            {**OPS, "ts": "2026-12-22T15:00:00Z", "ntPid": 552, "ntPriorityClass": "High", "logicalProcessorCount": 4},
            {**OPS, "ts": "2026-12-22T16:00:00Z", "ntPid": 552, "ntPriorityClass": "High",
             "ntStartTimeUtc": "2026-12-22T13:00:00Z", "logicalProcessorCount": 4},
            # Different host alias with different PID must NOT create a false restart on chi1!
            {**OPS, "ts": "2026-12-22T16:05:00Z", "ntPid": 999, "ntPriorityClass": "High",
             "ntStartTimeUtc": "2026-12-22T12:00:00Z", "logicalProcessorCount": 8},
        ]))
        self.ingest("--ops-json", p2, "--alias", "chi1")
        # Override last row alias separately via second ingest to verify multi-host separation.
        p_other = self.root / "ops_other.json"
        p_other.write_text(json.dumps({
            **OPS, "ts": "2026-12-22T16:10:00Z", "ntPid": 8888, "ntPriorityClass": "High",
            "ntStartTimeUtc": "2026-12-22T12:00:00Z", "logicalProcessorCount": 8,
        }))
        self.ingest("--ops-json", p_other, "--alias", "a7max")
        # Now same PID (552) with NEW start time AND a new PID (2476) with BelowNormal -> triggers BOTH alerts!
        p3 = self.root / "ops3.json"
        p3.write_text(json.dumps([
            {**OPS, "ts": "2026-12-22T17:00:00Z", "ntPid": 552, "ntPriorityClass": "High",
             "ntStartTimeUtc": "2026-12-22T16:30:00Z", "logicalProcessorCount": 4},
            {**OPS, "ts": "2026-12-22T18:00:00Z", "ntPid": 2476, "ntPriorityClass": "BelowNormal",
             "ntStartTimeUtc": "2026-12-22T17:30:00Z", "logicalProcessorCount": 4},
        ]))
        self.ingest("--ops-json", p3, "--alias", "chi1")
        r3 = self.report()
        self.assertGreaterEqual(r3["ops"]["nt_restarts"], 2)
        flags = {rec["flag"] for rec in r3["recommendations"]}
        self.assertIn("NT_PRIORITY_DRIFT", flags)
        self.assertIn("NT_PROCESS_RESTART", flags)

    def test_spd003_executable_pwsh_mock_anonymous_exclusion_bargap_dedup_and_concurrent_upgrade(self):
        import concurrent.futures
        import shutil

        # 1. Executable PowerShell mock-process test of vps_ops_probe.ps1 (valid + throwing properties).
        pwsh = shutil.which("pwsh")
        if pwsh:
            script_path = str(ROOT / "vps_ops_probe.ps1")
            ok_cmd = (
                "function Get-Process { param($Name,$ErrorAction) "
                "[PSCustomObject]@{ Id=2476; SessionId=1; WorkingSet64=943718400; CPU=12.345; "
                "PriorityClass='High'; StartTime=[DateTime]::Parse('2026-12-22T22:04:15Z') } }; "
                "function Get-Service { param($Name) throw 'no' }; "
                f"& '{script_path}'"
            )
            r_ok = subprocess.run([pwsh, "-NoProfile", "-Command", ok_cmd], capture_output=True, text=True, check=True)
            parsed_ok = json.loads(r_ok.stdout.strip().splitlines()[-1])
            self.assertEqual(parsed_ok["ntPid"], 2476)
            self.assertEqual(parsed_ok["ntPriorityClass"], "High")
            self.assertTrue(parsed_ok["ntStartTimeUtc"].startswith("2026-12-22T22:04:15"))
            self.assertGreaterEqual(parsed_ok["logicalProcessorCount"], 1)

            err_cmd = (
                "function Get-Process { param($Name,$ErrorAction) "
                "$o = [PSCustomObject]@{ Id=2476; SessionId=1; WorkingSet64=943718400; CPU=12.345 }; "
                "$o | Add-Member -MemberType ScriptProperty -Name PriorityClass -Value { throw 'denied' }; "
                "$o | Add-Member -MemberType ScriptProperty -Name StartTime -Value { throw 'denied' }; "
                "$o }; "
                "function Get-Service { param($Name) throw 'no' }; "
                f"& '{script_path}'"
            )
            r_err = subprocess.run([pwsh, "-NoProfile", "-Command", err_cmd], capture_output=True, text=True, check=True)
            parsed_err = json.loads(r_err.stdout.strip().splitlines()[-1])
            self.assertEqual(parsed_err["ntPid"], 2476)
            self.assertIsNone(parsed_err["ntPriorityClass"])
            self.assertIsNone(parsed_err["ntStartTimeUtc"])
            self.assertGreaterEqual(parsed_err["logicalProcessorCount"], 1)

        # 2. Named-vs-anonymous restart precedence: historical anonymous probes must NOT cause false alerts once named probes exist.
        anon = self.root / "ops_anon.json"
        anon.write_text(json.dumps([
            {**OPS, "ts": "2026-12-21T14:00:00Z", "ntPid": 100},
            {**OPS, "ts": "2026-12-21T15:00:00Z", "ntPid": 200},
        ]))
        self.ingest("--ops-json", anon)
        named1 = self.root / "ops_named1.json"
        named1.write_text(json.dumps({
            **OPS, "ts": "2026-12-22T14:00:00Z", "ntPid": 552,
            "ntPriorityClass": "High", "ntStartTimeUtc": "2026-12-22T13:00:00Z", "logicalProcessorCount": 4,
        }))
        self.ingest("--ops-json", named1, "--alias", "chi1")
        rep1 = self.report()
        self.assertIsNone(rep1["ops"]["nt_restarts"])
        named2 = self.root / "ops_named2.json"
        named2.write_text(json.dumps({
            **OPS, "ts": "2026-12-22T15:00:00Z", "ntPid": 552,
            "ntPriorityClass": "High", "ntStartTimeUtc": "2026-12-22T13:00:00Z", "logicalProcessorCount": 4,
        }))
        self.ingest("--ops-json", named2, "--alias", "chi1")
        rep2 = self.report()
        self.assertEqual(rep2["ops"]["nt_restarts"], 0)

        # 3. Cross-restart BarGap deduplication in report.blocked_attribution.
        self.log.write_text(
            "\n".join([
                '2026-12-22 11:30:01.000 waiting: TELEMETRY_V1 {"v":1,"event":"signal_blocked","ts":"2026-12-22T11:30:01-06:00","tradingDate":"2026-12-22","bot":"FastEval50K","build":"v49","slot":"VBreak2","side":"LONG","reason":"BarGap","signalPrice":null,"yardstick":529.75,"room":2000,"dayPnl":0,"intendedQty":null,"cappedQty":0,"barMinute":690}',
                '2026-12-22 12:05:01.000 waiting: TELEMETRY_V1 {"v":1,"event":"signal_blocked","ts":"2026-12-22T12:05:01-06:00","tradingDate":"2026-12-22","bot":"FastEval50K","build":"v49","slot":"VBreak2","side":"LONG","reason":"BarGap","signalPrice":null,"yardstick":529.75,"room":2000,"dayPnl":0,"intendedQty":null,"cappedQty":0,"barMinute":690}',
            ]) + "\n"
        )
        self.strategy()
        rep_blk = self.report()
        self.assertEqual(rep_blk["blocked"]["by_reason"].get("BarGap"), 1)

        # 4. Concurrent first-upgrade migration against frozen warehouse_2026-12-22.sql must serialize cleanly.
        conc_dir = self.root / "conc_upgrade"
        conc_dir.mkdir()
        conc_db = conc_dir / "telemetry.db"
        with closing(sqlite3.connect(conc_db)) as db:
            db.executescript((ROOT / "tests/warehouse_2026-12-22.sql").read_text(encoding="utf-8"))
            db.execute("INSERT INTO export_cursor VALUES(1,0,0)")
            db.commit()

        def upgrade_once():
            with closing(store.connect()) as c:
                cols = {r[1] for r in c.execute("PRAGMA table_info(ops_health)")}
                return "nt_priority_class" in cols and "logical_processor_count" in cols

        with patch.dict(os.environ, {**self.env, "ATS_TELEMETRY_DIR": str(conc_dir)}, clear=True):
            with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
                results = [f.result() for f in [pool.submit(upgrade_once) for _ in range(4)]]
        self.assertEqual(results, [True, True, True, True])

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

    # ---------- v48 timing lines ----------

    def test_timing_lines_reach_the_scorecard(self):
        # The strategy prints the startup line without a clock, right before its first dated line.
        self.log.write_text(
            f"{PREPARED}\n"
            f"FastEval50K {DAY} 08:25:47.788 session close enabled=True, seconds=30\r\n"
            f"{DAY} 10:01:00.422 {DISPATCH}\r\n"
            f"{DAY} 11:15:00.104 {EXIT}\r\n"
            f"{DAY} 11:31:00.090 waiting: dispatch timing ms {STAGES}\r\n"
            f"{DAY} 13:00:00.050 {TIMER_EXIT}\r\n"
        )
        runs = [self.strategy() for _ in range(3)]
        self.assertEqual([(r["inserted"], r["rejected"], r["errors"]) for r in runs], [(5, 0, 0), (0, 0, 0), (0, 0, 0)])
        self.assertEqual(
            self.query(
                "select ts,trading_date,bot,kind,prep_prepared,prep_ms,prep_attempted,prep_failed "
                "from exec_timings where kind='startup_prep'"
            ),
            [("2026-12-21T14:25:47.7880000Z", DAY, "v47", "startup_prep", 563, 412, None, None)],
        )
        self.assertEqual(
            self.query(
                "select bar_to_sub_ms,watch_ms,recon_ms,total_ms,save_ms,brackets_ms,check_ms,enter_ms,bar_lag_ms "
                "from exec_timings where kind='entry_dispatch' order by ts"
            ),
            [(0.6, 0.2, 0.4, 20.9, 15.3, 1, 4, 0.5, 422), (None, None, 0.4, 20.9, 15.3, 1, 4, 0.5, None)],
        )
        self.assertEqual(
            self.query(
                "select bar_to_exit_ms,prep_ms,exit_call_ms,bar_lag_ms,total_ms from exec_timings "
                "where kind='exit_dispatch' order by ts"
            ),
            [(0.2, 0.4, 0.3, 104, None), (None, 1.4, 0.7, -50, None)],
        )
        mirrored = [json.loads(x) for x in self.mirror.read_text().splitlines()]
        self.assertEqual([x["event"] for x in mirrored], ["exec_timing"] * 5)
        data = self.report()
        stages = data["execution"]["latency_ms"]
        self.assertEqual(data["counts"]["exec_timings"], 5)
        self.assertEqual({k: stages["entry_dispatch"]["barToSub"][k] for k in ("n", "max")}, {"n": 1, "max": 0.6})
        self.assertEqual(stages["entry_dispatch"]["total"]["n"], 2)
        # An exit check and the startup work share a column. They must never share a distribution.
        self.assertEqual({k: round(v, 6) for k, v in stages["exit_dispatch"]["prep"].items()},
                         {"n": 2, "mean": 0.9, "median": 0.9, "p95": 1.35, "max": 1.4})  # fmt: skip
        self.assertEqual((stages["startup_prep"]["prep"]["n"], stages["startup_prep"]["prep"]["max"]), (1, 412))
        text = self.report(md=True)
        for part in (
            "### Execution Engine Latency Waterfall (`unknown`)",
            "| Path | Stage | n | Median | p95 | Max |",
            "| Entry | barToSub | 1 | 0.60 | 0.60 | 0.60 |",
            "| Entry | total | 2 | 20.90 | 20.90 | 20.90 |",
            "| Scheduled exit | prep | 2 | 0.90 | 1.35 | 1.40 |",
            "| Scheduled exit | barLag | 2 | 27.00 | 96.30 | 104.00 |",
            "| Startup | prep | 1 | 412.00 | 412.00 | 412.00 |",
            "Startup compiled 563 methods.",
        ):
            self.assertIn(part, text)
        self.assertNotIn("Awaiting", text)
        self.assertNotIn(schema.MASK, text)
        self.assertLess(text.index("## Execution quality"), text.index("### Execution Engine"))
        self.assertLess(text.index("### Execution Engine"), text.index("## Live vs model"))
        self.assertEqual(self.report("--bot", "other")["execution"]["latency_ms"]["entry_dispatch"]["total"]["n"], 0)

    def test_waterfall_waits_for_the_first_fill(self):
        for text, awaiting in (
            ("unrelated", True),
            (f"{DAY} 08:25:47 {PREPARED}", True),
            (f"{DAY} 10:01:00 waiting: dispatch timing ms enter=0.5", False),  # Any one stage is a fill.
            (f"{DAY} 11:15:00 {EXIT}", False),
        ):
            self.log.write_text(text + "\n")
            self.assertEqual(self.strategy()["rejected"], 0)
            report = self.report(md=True)
            self.assertEqual("Awaiting the first execution timing sample" in report, awaiting, text)
            self.assertEqual("| Entry | total |" in report, False)

    def test_startup_line_takes_the_nearest_time(self):
        self.log.write_text(f"{DAY} 08:25:47.788 session close enabled=True\nunrelated\n{PREPARED}\n")
        self.assertEqual(self.strategy()["inserted"], 1)
        self.assertEqual(self.query("select ts from exec_timings"), [("2026-12-21T14:25:47.7880000Z",)])
        counted = "live path prepared: attempted=600 prepared=563 failed=37 ms=412"
        event = schema.parse_line(f"{DAY} 08:25:47 {counted}", {})
        self.assertEqual([event[k] for k in ("prepAttempted", "prepPrepared", "prepFailed", "prepMs")], [600, 563, 37, 412])
        # Alone it has no time at all. The reader never invents one.
        self.log.write_text(PREPARED + "\n")
        self.assertEqual(self.strategy(code=1)["rejected"], 1)

    def test_timing_values_outside_the_format_are_rejected(self):
        whole = f"waiting: dispatch timing ms {STAGES}"
        bad = [whole.replace("20.9", x) for x in ("NaN", "Infinity", "-0.1", "1e3", "20", "20,9", "x", "", "9" * 400 + ".0")]
        bad += [whole + x for x in (" barLag=-2000.1", " barLag=120000.1", " barLag=NaN", " barLag", " enter=0.5", " note", " =1.0")]
        bad += ["waiting: dispatch timing ms", "waiting: dispatch timing ms prep=0.4", "waiting: exit timing ms total=0.4"]
        bad += [PREPARED.replace("563", x) for x in ("-1", "5.5", "many")] + [PREPARED.replace("412", "NaN")]
        self.log.write_text("".join(f"{DAY} 10:01:00.422 {text}\n" for text in bad))
        result = self.strategy(code=1)
        self.assertEqual((result["inserted"], result["rejected"]), (0, len(bad)))
        for lag in (-2000.0, -50.0, 0.0, 120000.0):
            event = schema.parse_line(f"{DAY} 10:01:00.422 {whole} barLag={lag}", {})
            self.assertEqual(event["barLagMs"], lag)
        base = {**BASE, "event": "exec_timing", "kind": "exit_dispatch", "prepMs": 1}
        self.assertEqual(schema.validate(base)["prepMs"], 1.0)
        for change in ({"kind": "other"}, {"kind": None}, {"totalMs": 1}, {"prepMs": None}, {"prepMs": float("inf")}, {"barLagMs": True}):
            with self.assertRaises(ValueError):
                schema.validate({**base, **change})

    def test_a_cut_timing_line_never_yields_a_wrong_number(self):
        whole = f"{DAY} 10:01:00.422 {DISPATCH}"
        known = schema.parse_line(whole, {})
        for size in range(whole.index("barToSub"), len(whole)):
            try:
                event = schema.parse_line(whole[:size], {})
            except ValueError:
                continue
            self.assertLessEqual(event.items(), known.items(), whole[:size])
        self.log.write_text(whole[:-2])
        self.assertEqual(self.strategy(code=1)["rejected"], 1)
        self.log.write_text(whole + "\n")
        self.assertEqual(self.strategy()["inserted"], 1)

    @unittest.skipUnless(HAS_SOURCES, "strategy sources not present")
    def test_reader_matches_the_strategy_sources(self):
        """Fill the format strings of each strategy with numbers and read the result."""
        for bot, path in STRATEGIES.items():
            source = path.read_text(encoding="utf-8")
            for call, kind in (("dispatch", "entry_dispatch"), ("exit", "exit_dispatch")):
                start = source.index(f'Note("waiting: {call} timing ms ')
                texts = [x for x in re.findall(r'"([^"]*)"', source[start : source.index(";", start)]) if x]
                self.assertEqual(len(texts), 4)  # The marker, the bar's values, the others and the bar lag.
                full, fewer = "".join(texts), texts[0] + texts[2]
                for text, names in ((full, set(schema.TIMINGS[kind])), (fewer, set(re.findall(r"(\w+)=", texts[2])))):
                    event = schema.parse_line(f"{DAY} 10:01:00.422 " + re.sub(r"\{\d:F1\}", "1.5", text), {})
                    measured = {name for name, field in schema.TIMINGS[kind].items() if event.get(field) == 1.5}
                    self.assertEqual((event["kind"], measured), (kind, names), bot)
            printed = re.search(r'"(\w+ live path prepared, methods=)\{0\}(, ms=)\{1:F0\}"', source)
            event = schema.parse_line(f"{DAY} 08:25:47 {printed[1]}563{printed[2]}412", {})
            self.assertEqual((event["bot"], event["prepPrepared"], event["prepMs"]), (bot, 563, 412))

    # ---------- upgrade of an existing warehouse ----------

    def test_existing_warehouse_gains_the_timing_table(self):
        """The file holds the schema of a warehouse in use before the table existed."""
        self.state.mkdir()
        self.log.write_text("".join(line(k) for k in FIXTURES) + f"{DAY} 09:00:30 HOLD connection\n")
        context = dict(firm="lucid", alias="lane-a", bot="v47", build=None, tradingDate=None)
        with patch.dict(os.environ, self.env, clear=True), closing(sqlite3.connect(self.db)) as db:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA journal_mode=WAL")
            db.executescript((ROOT / "tests/warehouse_2026-12-22.sql").read_text())
            db.execute("INSERT INTO export_cursor VALUES(1,0,0)")
            db.commit()
            old_cols = {
                kind: [r[1] for r in db.execute(f"PRAGMA table_info({table})") if r[1] not in ("event_hash", "legacy")]
                for kind, table in store.TABLES.items()
                if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table,)).fetchone()
            }
            orig_columns = store.COLUMNS
            try:
                store.COLUMNS = {
                    kind: [k for k in cols if store.snake(k) in old_cols[kind]]
                    if kind in old_cols
                    else cols
                    for kind, cols in orig_columns.items()
                }
                ingest.ingest_file(db, self.log, "strategy", context, dict.fromkeys(("inserted", "duplicates", "ignored", "rejected"), 0))
                for event in (
                    {**OPS, "event": "ops_health", "tradingDate": DAY},
                    {**BASE, "event": "prop_ledger", "firm": "lucid", "status": "pass", "phase": "eval", "payoutUSD": 0},
                    {**BASE, "event": "legacy_observation", "kind": "CASH", "netModeledUSD": 5},
                ):
                    store.insert(db, schema.validate(event))
            finally:
                store.COLUMNS = orig_columns
            db.commit()
            store.flush_jsonl(db)

        def tables():
            names = [n for (n,) in self.query("select name from sqlite_master where type='table' order by 1")]
            return {n: self.query(f"select * from {n} order by 1") for n in names}

        before, mirror = tables(), self.mirror.read_bytes()
        self.assertNotIn("exec_timings", before)
        self.assertTrue(all(before[t] for t in before))  # Every old table holds at least one row.
        # A report must not need a writer first, and must not change the file.
        self.assertEqual(self.report()["counts"], {**{t: len(before[t]) for t in store.TABLES.values() if t in before}, "exec_timings": 0})
        self.assertEqual(tables(), before)
        with self.log.open("a") as out:
            out.write(f"{DAY} 10:01:00.422 {DISPATCH}\n")
        result = self.strategy()
        # The old checkpoint still counts, so no earlier line is read again.
        self.assertEqual((result["inserted"], result["duplicates"], result["ok"]), (1, 0, True))
        after = tables()
        self.assertEqual(len(after.pop("exec_timings")), 1)
        for name in set(before) - {"ingested_sources", "export_cursor", "events", "ops_health", "blocked_signals", "trades"}:
            self.assertEqual(after[name], before[name], name)
        # Migrated ops_health, blocked_signals, and trades preserve every pre-existing row value with NULL in new columns.
        self.assertEqual([r[:-5] for r in after["ops_health"]], before["ops_health"])
        self.assertTrue(all(r[-5:] == (None, None, None, None, None) for r in after["ops_health"]))
        self.assertEqual([r[:-1] for r in after["blocked_signals"]], before["blocked_signals"])
        self.assertTrue(all(r[-1:] == (None,) for r in after["blocked_signals"]))
        self.assertEqual([r[:-3] for r in after["trades"]], before["trades"])
        self.assertTrue(all(r[-3:] == (None, None, None) for r in after["trades"]))
        self.assertEqual(after["events"][:-1], before["events"])
        self.assertTrue(self.mirror.read_bytes().startswith(mirror))
        self.assertEqual(self.query("pragma integrity_check") + self.query("pragma foreign_key_check"), [("ok",)])
        # The upgraded file has the columns of a new one.
        columns = "select name,type from pragma_table_info('{}')"
        with patch.dict(os.environ, {**self.env, "ATS_TELEMETRY_DIR": str(self.root / "fresh")}, clear=True), closing(store.connect()) as db:
            for table in store.TABLES.values():
                self.assertEqual([tuple(r) for r in db.execute(columns.format(table))], self.query(columns.format(table)), table)

    # ---------- HOLD and recovery ----------

    def test_hold_lines_outrank_the_recovery_they_mention(self):
        def parse(message):
            event = schema.parse_line(f"2026-12-22 11:15:00.340 {message}", {})
            return event and (event["event"], event["kind"], event["detail"])

        hold = "HOLD: state write failed: recovery changed during final commit (no new entries until restart)"
        self.assertEqual(parse(hold), ("safety_event", "HOLD", "HOLD"))
        for message, kind, detail in (
            ("HOLD: manual recovery, all authored order actions disabled until restart", "HOLD", "HOLD"),
            ("HOLD recovery marker retained", "HOLD", "HOLD"),
            ("exit (scheduled CT deadline 2026-12-22T11:15:00) waiting for ownership or platform recovery", "RECOVERY", "RECOVERY"),
            ("startup LIVE MNQ 03-27, stateOk=True, recovery required=True FPS1", "RECOVERY", "RECOVERY"),
            # Only these state an outcome.
            ("recovery marker cleared", "RECOVERY", "RECOVERY MARKER CLEARED"),
            ("HOLD CLEARED", "RECOVERY", "HOLD CLEARED"),
        ):
            self.assertEqual(parse(message), ("safety_event", kind, detail), message)
        for message in (
            "recovery marker installed for FPS1, entry cutoff CT 2026-12-22T10:30:00",
            "startup LIVE MNQ 03-27, stateOk=True, recovery required=False ",
            "retired FPS1, flat and cleaned up, recovery marker cleared, status trading",
        ):
            self.assertIsNone(parse(message), message)
        self.log.write_text(f"2026-12-22 11:15:00.340 {hold}\n2026-12-22 11:15:00.223 waiting for platform recovery\n2026-12-22 11:20:00.000 recovery marker cleared\n")
        self.assertEqual(self.strategy()["inserted"], 3)
        ops = self.report()["ops"]
        self.assertEqual((ops["safety"], ops["holds"], ops["unresolved_recoveries"]), ({"HOLD": 1, "RECOVERY": 2}, 1, 1))
        self.assertIn("HOLDs 1 · unresolved recoveries 1", self.report(md=True))

    @unittest.skipUnless(HAS_SOURCES, "strategy sources not present")
    def test_every_hold_reason_of_the_strategies_is_a_hold(self):
        reasons = set()
        for path in STRATEGIES.values():
            source = path.read_text(encoding="utf-8")
            for words in re.findall(r"\b(?:Hold|LatchFromWorker|LoseOwnership)\(((?:[^;\"]|\"[^\"]*\")*)\);", source):
                reasons.add(" 7 ".join(re.findall(r'"([^"]*)"', words)))
            reasons |= {"state write failed: " + x for x in re.findall(r'Exception\("([^"]*)"\)', source)}
        reasons.discard("")
        self.assertGreater(len(reasons), 100)
        self.assertTrue(any("recovery" in reason for reason in reasons))
        for reason in reasons:
            event = schema.parse_line(f"2026-12-22 11:15:00.340 HOLD: {reason} (no new entries until restart)", {})
            self.assertEqual((event["event"], event["kind"]), ("safety_event", "HOLD"), reason)

    def test_new_output_holds_no_private_text(self):
        tokens = private_tokens()
        text = " ".join(tokens)
        self.log.write_text(
            f"{DAY} 10:01:00.422 {text} {DISPATCH}\n"
            f"{DAY} 10:01:00.423 {DISPATCH} {text}\n"  # Refused, and never repeated.
            f"{text} {PREPARED}\n"
            f"{DAY} 11:15:00.340 HOLD: state write failed: recovery changed at {text}\n"
        )
        context = ["--firm", "lucid", "--bot", tokens[4], "--alias", tokens[0]]
        result = self.ingest("--strategy-log", self.log, *context, code=1)
        self.assertEqual((result["inserted"], result["rejected"]), (3, 1))
        outputs = [json.dumps(result), json.dumps(self.report()), self.report(md=True), self.mirror.read_text()]
        with closing(sqlite3.connect(self.db)) as db:
            outputs.append("\n".join(db.iterdump()))
        for token in [*tokens, tokens[3].split(chr(92))[-1]]:
            self.assertFalse(any(token in out for out in outputs))
        self.assertIn("| Entry | total | 1 |", outputs[2])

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

    # ---------- Cycle 16 regressions (SPD-079, SPD-050, SPD-077, SPD-078 migration) ----------

    def test_spd079_cash_confirmed_discards_raw_balance_and_refuses_truncated(self):
        self.log.write_text(
            f"{DAY} 09:19:08.947 cash confirmed 11111.00, real profit -572.00, model -578.00, sizing -578.00\n"
            f"{DAY} 09:19:09.000 cash confirmed 22222.00\n"
            f"{DAY} 09:19:10.000 HOLD: trade cash unconfirmed 33333.00\n"
            f"{DAY} 08:25:00.000 session {DAY}, confirmed cash 50000.00, model 0.00, floor -2000.00, room 2000.00, daily 0.00, status trading\n"
        )
        res = self.strategy()
        self.assertEqual((res["rejected"], res["errors"]), (0, 0))
        rows = self.query(
            "select kind, confirmed_profit, model_profit from legacy_observations where kind='CASH' order by ts"
        )
        self.assertIn(("CASH", -572.0, -578.0), rows)
        mirror_text = self.mirror.read_text()
        self.assertNotIn("11111", mirror_text)
        self.assertNotIn("22222", mirror_text)
        vals = [v for (v,) in self.query("select confirmed_profit from legacy_observations where confirmed_profit is not null")]
        for bad_val in (11111.0, 22222.0, 50000.0):
            self.assertNotIn(bad_val, vals)
        self.assertTrue(all(abs(v) <= 10000.0 for v in vals))
        self.assertEqual(self.query("select count(*) from safety_events where kind='HOLD'")[0][0], 1)

    def test_spd050_build_tracking_prefix_split_startup_night_and_per_build_waterfall(self):
        self.context = ["--firm", "lucid", "--bot", "FastEval50K", "--alias", "lane-a"]
        chunk1 = (
            f"{DAY} 08:00:00.000 session close enabled=True\n"
            f"{DAY} 08:00:00.010 FastEval50K v48, module test\n"
            f"{DAY} 09:15:00.246 waiting: {DISPATCH}\n"
            f"{DAY} 10:00:00.000 watchdog stopped\n"
            f"{PREPARED}\n"
        )
        self.log.write_text(chunk1)
        r1 = self.strategy()
        # Inserts 1 v48 entry_dispatch + 1 WATCHDOG_STOP legacy_observation; defers unfinished startup PREPARED!
        self.assertEqual((r1["inserted"], r1["rejected"]), (2, 0))
        self.assertEqual(self.query("select build, kind from exec_timings"), [("v48", "entry_dispatch")])

        # Append v49 startup header + banner + evening Night dispatch (belongs to next trading session!).
        chunk2 = (
            f"{DAY} 16:04:00.100 session close enabled=True\n"
            f"{DAY} 16:04:00.110 FastEval50K v49, module test\n"
            f"{DAY} 23:00:00.100 waiting: dispatch timing ms {STAGES}\n"
        )
        with self.log.open("a") as out:
            out.write(chunk2)
        r2 = self.strategy()
        self.assertEqual((r2["inserted"], r2["rejected"]), (2, 0))
        self.assertEqual(self.strategy()["inserted"], 0)
        rows = self.query("select build, kind, trading_date from exec_timings order by ts")
        self.assertEqual(
            rows,
            [
                ("v48", "entry_dispatch", DAY),
                ("v49", "startup_prep", DAY),
                ("v49", "entry_dispatch", "2026-12-22"),
            ],
        )

        # Dropped-banner rolling-tail rewrite must NOT duplicate existing v49 row!
        self.log.write_text(f"{DAY} 23:00:00.100 waiting: dispatch timing ms {STAGES}\n")
        r3 = self.strategy()
        self.assertEqual((r3["inserted"], r3["duplicates"]), (0, 1))
        self.assertEqual(len(self.query("select * from exec_timings")), 3)

        # Prefix-split banner across actual 1 MiB (MAX_LINE) read boundary still recovers build cleanly on resume!
        pad = f"{DAY} 08:01:00.000 " + ("x" * 1000) + "\n"
        big_prefix = (pad * 1060) + f"{DAY} 08:02:00.000 FastEval50K v50, module split\n"
        big_log = self.root / "big_split.log"
        big_log.write_text(big_prefix)
        self.ingest("--strategy-log", big_log, *self.context)
        with big_log.open("a") as out:
            out.write(f"{DAY} 09:30:00.100 waiting: dispatch timing ms {STAGES}\n")
        self.ingest("--strategy-log", big_log, *self.context)
        self.assertEqual(
            self.query("select build from exec_timings where ts='2026-12-21T15:30:00.1000000Z'"),
            [("v50",)],
        )

        # B13: Unterminated cash confirmed mid-decimal defers until newline (zero duplicate observations).
        cc_log = self.root / "cc_split.log"
        cc_log.write_text(f"{DAY} 09:19:08.947 cash confirmed 50000.00, real profit -57")
        self.assertEqual(self.ingest("--strategy-log", cc_log, *self.context)["inserted"], 0)
        with cc_log.open("a") as out:
            out.write("2.00, model -578.00, sizing -578.00\n")
        self.assertEqual(self.ingest("--strategy-log", cc_log, *self.context)["inserted"], 1)
        self.assertEqual(
            self.query("select confirmed_profit, model_profit from legacy_observations where ts='2026-12-21T15:19:08.9470000Z'"),
            [(-572.0, -578.0)],
        )

        # B14: Stop + double PREPARED + valid startup never stalls; partial startup header never emits dual v48+v49!
        stall_log = self.root / "stall.log"
        stall_log.write_text(
            f"{DAY} 08:00:00.000 FastEval50K v48, module s\n"
            f"{DAY} 09:00:00.000 watchdog stopped\n"
            f"{PREPARED}\n"
            f"{PREPARED}\n"
            f"{DAY} 16:04:30.100 session close enabled=True\n"
            f"{DAY} 16:04:30.110 FastEval50K v49, module s\n"
        )
        r_stall = self.ingest("--strategy-log", stall_log, *self.context, code=1)
        self.assertEqual((r_stall["inserted"], r_stall["rejected"]), (2, 1))
        part_log = self.root / "part_start.log"
        part_log.write_text(
            f"{DAY} 08:00:00.000 FastEval50K v48, module p\n"
            f"{DAY} 10:00:00.000 watchdog stopped\n"
            f"{PREPARED}\n"
            f"{DAY} 16:05:00.100 session close"
        )
        r_p1 = self.ingest("--strategy-log", part_log, *self.context)
        self.assertEqual(r_p1["rejected"], 0)
        with part_log.open("a") as out:
            out.write(" enabled=True\n" f"{DAY} 16:05:00.110 FastEval50K v49, module p\n")
        self.ingest("--strategy-log", part_log, *self.context)
        self.assertEqual(
            self.query("select build from exec_timings where ts='2026-12-21T22:05:00.1000000Z'"),
            [("v49",)],
        )

        # B15: No report key collision when same build has both named-bot startup and unspecified-bot dispatch!
        nobot_log = self.root / "nobot.log"
        nobot_log.write_text(
            f"{DAY} 08:00:00.000 session close enabled=True\n"
            f"{DAY} 08:00:00.010 FastEval50K v51, module nb\n"
            f"{DAY} 08:00:00.020 {PREPARED}\n"
            f"{DAY} 09:00:00.000 waiting: dispatch timing ms {STAGES}\n"
        )
        self.ingest("--strategy-log", nobot_log, "--firm", "lucid", "--alias", "lane-nb")
        data = self.report()
        v51_groups = {k: v for k, v in data["execution"]["latency_ms_by_build"].items() if v["build"] == "v51"}
        self.assertEqual(len(v51_groups), 2)
        self.assertEqual(sum(v["latency_ms"]["entry_dispatch"]["total"]["n"] for v in v51_groups.values()), 1)

        md = self.report(md=True)
        self.assertIn("### Execution Engine Latency Waterfall (`v48`)", md)
        self.assertIn("### Execution Engine Latency Waterfall (`v49`)", md)
        self.assertTrue({"v48", "v49", "v50"} <= set(data["execution"]["latency_ms_by_build"].keys()))

    def test_spd078_existing_exec_timings_table_migration(self):
        self.state.mkdir()
        with patch.dict(os.environ, self.env, clear=True), closing(sqlite3.connect(self.db)) as db:
            db.executescript((ROOT / "tests/warehouse_2026-12-22.sql").read_text())
            db.execute("INSERT INTO export_cursor VALUES(1,0,0)")
            db.execute(
                "CREATE TABLE exec_timings ("
                "event_hash TEXT PRIMARY KEY NOT NULL REFERENCES events(event_hash), "
                "legacy INTEGER NOT NULL, ts TEXT, trading_date TEXT, firm TEXT, alias TEXT, "
                "bot TEXT, build TEXT, kind TEXT, bar_to_sub_ms REAL, watch_ms REAL, recon_ms REAL, "
                "total_ms REAL, save_ms REAL, brackets_ms REAL, check_ms REAL, enter_ms REAL, "
                "bar_to_exit_ms REAL, prep_ms REAL, exit_call_ms REAL, bar_lag_ms REAL, "
                "prep_attempted INTEGER, prep_prepared INTEGER, prep_failed INTEGER)"
            )
            db.commit()
        with patch.dict(os.environ, self.env, clear=True), closing(store.connect()) as db:
            migrated_cols = [tuple(r) for r in db.execute("SELECT name, type FROM pragma_table_info('exec_timings')")]
        with patch.dict(os.environ, {**self.env, "ATS_TELEMETRY_DIR": str(self.root / "fresh2")}, clear=True), closing(store.connect()) as fresh:
            fresh_cols = [tuple(r) for r in fresh.execute("SELECT name, type FROM pragma_table_info('exec_timings')")]
        self.assertEqual(migrated_cols, fresh_cols)

    def test_spd077_forensic_guards_timers_and_speed_launcher_privacy(self):
        for timer_name, expected_weekend in (
            ("ats-forensic-opus.timer", "Sat,Sun 08,12,16,20:25:00 America/Chicago"),
            ("ats-forensic-speed.timer", "Sat,Sun 12:00:00 America/Chicago"),
        ):
            txt = (ROOT / "systemd" / timer_name).read_text()
            self.assertIn("Persistent=false", txt)
            self.assertIn("OnCalendar=Mon..Fri 00..07:25:00 America/Chicago", txt)
            self.assertIn("OnCalendar=Mon..Fri 17..23:25:00 America/Chicago", txt)
            self.assertIn(f"OnCalendar={expected_weekend}", txt)
            cals = [ln.split("=", 1)[1].strip() for ln in txt.splitlines() if ln.startswith("OnCalendar=")]
            res = subprocess.run(["systemd-analyze", "calendar", *cals], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr)

        cases = [
            ("2026-12-23T08:19:00-06:00", "0", 0, "ALLOW budget=345s"),
            ("2026-12-23T08:20:00-06:00", "0", 0, "BLOCKED_TRADING_HOURS"),
            ("2026-12-23T17:04:00-06:00", "0", 0, "BLOCKED_TRADING_HOURS"),
            ("2026-12-23T17:05:00-06:00", "0", 0, "ALLOW budget="),
            ("2026-12-26T12:00:00-06:00", "0", 0, "ALLOW budget="),
            ("2026-07-15T08:20:00-05:00", "0", 0, "BLOCKED_TRADING_HOURS"),
            ("2026-07-15T17:05:00-05:00", "0", 0, "ALLOW budget="),
            ("2026-12-23T10:00:00-06:00", "1", 0, "ALLOW budget="),
            ("not-a-timestamp", "0", 2, ""),
            ("2026-12-23T10:00:00", "0", 2, ""),
        ]
        for script in ("forensic_opus_agent.sh", "forensic_speed_agent.sh"):
            for now_ct, override, rc, want in cases:
                env = {
                    **self.env,
                    "ATS_FORENSIC_CHECK_ONLY": "1",
                    "ATS_FORENSIC_NOW_CT": now_ct,
                    "ATS_FORENSIC_ALLOW_TRADING_HOURS": override,
                }
                res = subprocess.run(["bash", str(ROOT / script)], env=env, capture_output=True, text=True, timeout=15)
                self.assertEqual(res.returncode, rc, f"{script} {now_ct}: {res.stderr}")
                if want:
                    self.assertIn(want, res.stdout, f"{script} {now_ct}: {res.stdout}")
        speed_src = (ROOT / "forensic_speed_agent.sh").read_text()
        self.assertNotIn('"submitting "', speed_src)
        self.assertIn("--forensic-context", speed_src)
        self.assertIn("--extract-recommendations", speed_src)
        self.assertIn("SCAN_BUDGET", speed_src)
        self.assertIn("POST_BUDGET", speed_src)
        opus_src = (ROOT / "forensic_opus_agent.sh").read_text()
        self.assertIn("--forensic-context", opus_src)
        self.assertIn("--extract-recommendations", opus_src)
        self.assertIn("SCAN_BUDGET", opus_src)
        self.assertIn("POST_BUDGET", opus_src)
        report_src = (ROOT / "report.py").read_text()
        self.assertIn("barToExit", report_src)
        self.assertIn("exitCall", report_src)
        self.assertIn("PUBLIC_SAFETY_DETAILS", report_src)

        priv_token = "PRIVATE_ACCOUNT_LEAK_XYZ"
        snap_dir = self.state / "snapshots"
        snap_dir.mkdir(parents=True, exist_ok=True)
        (snap_dir / "lucid_e1_FastEval50K.log").write_text(
            f"{DAY} 09:00:00.100 waiting: TELEMETRY_V1 "
            + json.dumps({
                "v": 1, "event": "safety_event", "ts": f"{DAY}T09:00:00.100-06:00",
                "bot": "FastEval50K", "build": "v48", "tradingDate": DAY,
                "kind": "HOLD", "detail": priv_token,
            }, separators=(",", ":"))
            + "\n"
            + f"{DAY} 09:00:01.100 waiting: TELEMETRY_V1 "
            + json.dumps({
                "v": 1, "event": "safety_event", "ts": f"{DAY}T09:00:01.100-06:00",
                "bot": "FastEval50K", "build": "v48", "tradingDate": DAY,
                "kind": "HOLD", "detail": "EvidenceContention",
            }, separators=(",", ":"))
            + "\n"
        )
        (self.state / "reports").mkdir(parents=True, exist_ok=True)
        (self.state / "reports" / f"{DAY}.md").write_text(
            "# Trading telemetry\n\n## Execution quality\n\n"
            + ("filler line\n" * 600)
            + "\n## Prioritized improvements\n\n- **P1 TEST_PRIORITY_FIRST** · must appear first\n",
            encoding="utf-8",
        )
        (self.state / "drift_latest.json").write_text(
            json.dumps({
                "scope": {"from": None, "through": DAY},
                "bars": {},
                "problem": None,
                "summary": {"fills": 2},
                "sessions": [
                    {
                        "tradingDate": "2026-12-01",
                        "firm": "lucid",
                        "alias": "lucid_e1",
                        "bot": "FastEval50K",
                        "bar_status": "COMPLETE",
                        "flags": [],
                        "trades": [{"slot": "VORB", "side": "SHORT", "status": "MATCHED", "liveQty": 1}],
                    },
                    {
                        "tradingDate": DAY,
                        "firm": "lucid",
                        "alias": "lucid_e1",
                        "bot": "FastEval50K",
                        "bar_status": "COMPLETE",
                        "start": {"confirmedProfit": 100.0, "floorRel": -2000.0, "room": 2100.0, "source": "session_log"},
                        "session_eod": {
                            "tradingDate": DAY,
                            "build": "v48",
                            "yardstick": 555.0,
                            "roomStart": 1987.65,
                            "confirmedProfit": 123.45,
                            "completedByReader": True,
                        },
                        "flags": [],
                        "trades": [{
                            "slot": "VORB", "side": "SHORT", "status": "MATCHED", "build": "v48",
                            "settlement": "CONFIRMED", "signalBar": "09:00",
                            "macroReleases0900": ["ISM Manufacturing PMI"],
                            "liveQtyRequested": 5, "liveQty": 5, "twinQty": 5,
                            "liveActualFeeUSD": 5.0, "twinModeledFeeUSD": 10.0,
                            "liveNetActualUSD": 835.0, "totalModelDriftUSD": -7.5,
                            "liveRoom": 2000.0, "twinRoom": 2000.0,
                            "flags": [],
                        }],
                    },
                ],
            }),
            encoding="utf-8",
        )
        for mode in ("opus", "speed"):
            out = subprocess.run(
                [sys.executable, "-B", str(ROOT / "report.py"), "--forensic-context", "--state-dir", str(self.state), "--mode", mode],
                capture_output=True, text=True, timeout=15,
            )
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertNotIn(priv_token, out.stdout)
            self.assertIn("EvidenceContention", out.stdout)
            self.assertIn('"detail": "Other"', out.stdout)
            self.assertIn('"bar_status":"COMPLETE"', out.stdout)
            self.assertNotIn('"start":', out.stdout)
            self.assertNotIn('"session_eod":', out.stdout)
            self.assertNotIn("completedByReader", out.stdout)
            self.assertNotIn("1987.65", out.stdout)
            self.assertNotIn("liveRoom", out.stdout)
            self.assertIn("TEST_PRIORITY_FIRST", out.stdout)
            for field in ("liveQtyRequested", "liveQty", "liveActualFeeUSD", "twinModeledFeeUSD", "liveNetActualUSD", "macroReleases0900"):
                self.assertIn(field, out.stdout)
            # Newest session appears before older session in JSONL projection, and every drift line is valid JSON.
            drift_hdr = "### Latest 1-for-1 Live Fills vs Backtest Model Drift Audit (newest-first, balance-free)"
            drift_block = out.stdout.split(drift_hdr + "\n", 1)[1].split("\n\n### ", 1)[0]
            parsed_lines = [json.loads(ln) for ln in drift_block.splitlines() if ln.strip()]
            self.assertEqual(parsed_lines[1]["tradingDate"], DAY)
            self.assertEqual(parsed_lines[2]["tradingDate"], "2026-12-01")

        # Oversized single newest session must still emit valid compact JSON stub without slicing mid-object.
        big_doc = {
            "scope": {"from": None, "through": DAY},
            "bars": {},
            "problem": None,
            "summary": {"fills": 1},
            "sessions": [{
                "tradingDate": DAY,
                "firm": "lucid",
                "alias": "lucid_e1",
                "bot": "FastEval50K",
                "bar_status": "COMPLETE",
                "flags": [],
                "trades": [{"slot": "VORB", "side": "LONG", "status": "MATCHED", "reason": "x" * 9000}],
            }],
        }
        packed_big = report._pack_forensic_drift(big_doc, 4000)
        big_lines = [json.loads(ln) for ln in packed_big.splitlines() if ln.strip()]
        self.assertTrue(big_lines[1]["truncated_newest_session"])
        self.assertEqual(big_lines[1]["trade_count"], 1)

        # Multi-omission report packing must stay strictly within budget when earlier sections were skipped.
        multi_rep = "\n\n".join([
            "# Daily Report",
            "## Prioritized improvements\n" + "p" * 180,
            "## Oversized First Section Alpha\n" + "a" * 500,
            "## Oversized Second Section Beta\n" + "b" * 500,
            "## Trailing Compact Gamma\n" + "g" * 180,
        ])
        packed_rep = report._pack_forensic_report(multi_rep, 430)
        self.assertLessEqual(len(packed_rep), 430)
        self.assertIn("Prioritized improvements", packed_rep)
        self.assertIn("[Omitted sections:", packed_rep)

        # Trailing JSON extractor must reject earlier valid arrays followed by truncated/malformed blocks or prose.
        for label, body, expect_ok in (
            ("valid_end", 'Intro\n```json\n[{"id":"A"}]\n```\n  \n', True),
            ("earlier_then_valid", '```json\n[{"id":"OLD"}]\n```\nBody\n```json\n[{"id":"FINAL"}]\n```\n', True),
            ("earlier_then_truncated", '```json\n[{"id":"OLD"}]\n```\n```json\n[{"id":"BROKEN"', False),
            ("earlier_then_malformed", '```json\n[{"id":"OLD"}]\n```\n```json\n[{"id":}]\n```\n', False),
            ("earlier_then_prose", '```json\n[{"id":"OLD"}]\n```\nTrailing explanation\n', False),
            ("earlier_then_object", '```json\n[{"id":"OLD"}]\n```\n```json\n{"not":"array"}\n```\n', False),
        ):
            with self.subTest(extract_case=label):
                fp = self.root / f"rep_{label}.md"
                fp.write_text(body, encoding="utf-8")
                extracted = report.extract_recommendations_array(fp)
                if expect_ok:
                    self.assertIsNotNone(extracted)
                    self.assertEqual(extracted[0]["id"], "FINAL" if label == "earlier_then_valid" else "A")
                else:
                    self.assertIsNone(extracted)

    def test_forensic_opus_launcher_uses_claude_da3_and_fails_over_to_multicodex(self):
        opus_path = ROOT / "forensic_opus_agent.sh"
        opus_src = opus_path.read_text(encoding="utf-8")
        self.assertIn("claude-da3", opus_src)
        self.assertIsNone(
            re.search(r"\bclaude-da(?!3\b)\w*\b", opus_src),
            "forensic_opus_agent.sh must not reference claude-da4 or unnumbered claude-da anywhere",
        )

        with tempfile.TemporaryDirectory(prefix="forensic_da3_e2e_") as td:
            tdp = Path(td)
            fake_home = tdp / "home"
            fake_state = tdp / "state"
            fake_bin = tdp / "bin"
            for d in (fake_home, fake_state, fake_bin):
                d.mkdir(mode=0o700)
            trace_file = tdp / "trace.log"

            for decoy in ("claude-da4", "claude-da", "claude"):
                p = fake_bin / decoy
                p.write_text(f"#!/usr/bin/env bash\necho DECOY_{decoy} >> '{trace_file}'\nexit 99\n", encoding="utf-8")
                p.chmod(0o700)

            da3_bin = fake_bin / "claude-da3"
            da3_bin.write_text(
                "#!/usr/bin/env bash\n"
                f"echo claude-da3 >> '{trace_file}'\n"
                "cat <<'EOF'\n"
                "# Fake Opus Report\n"
                "DA3_PRIMARY_REPORT_OK\n"
                "```json\n"
                "[{\"id\":\"SPD-TEST\",\"status\":\"VERIFIED\"}]\n"
                "```\n"
                "EOF\n"
                "exit 0\n",
                encoding="utf-8",
            )
            da3_bin.chmod(0o700)

            mc_bin = fake_bin / "multicodex"
            mc_bin.write_text(
                "#!/usr/bin/env bash\n"
                f"echo multicodex >> '{trace_file}'\n"
                "OUT=''\n"
                "while [[ $# -gt 0 ]]; do\n"
                "  if [[ \"$1\" == '-o' ]]; then OUT=\"$2\"; shift 2; else shift; fi\n"
                "done\n"
                "cat <<'EOF' > \"$OUT\"\n"
                "# Fake Astra Failover Report\n"
                "MULTICODEX_FAILOVER_REPORT_OK\n"
                "```json\n"
                "[{\"id\":\"SPD-FALLBACK\",\"status\":\"VERIFIED\"}]\n"
                "```\n"
                "EOF\n"
                "exit 0\n",
                encoding="utf-8",
            )
            mc_bin.chmod(0o700)

            env = {
                **self.env,
                "HOME": str(fake_home),
                "ATS_TELEMETRY_DIR": str(fake_state),
                "ATS_FORENSIC_ALLOW_TRADING_HOURS": "1",
                "PATH": f"{fake_bin}:/usr/bin:/bin",
            }
            history_log = fake_state / "forensic" / "history.log"
            latest_md = fake_state / "forensic" / "LATEST.md"

            r1 = subprocess.run(["bash", str(opus_path)], env=env, capture_output=True, text=True, timeout=30)
            self.assertEqual(r1.returncode, 0, (r1.stdout, r1.stderr))
            self.assertEqual(trace_file.read_text(encoding="utf-8").splitlines(), ["claude-da3"])
            h1 = history_log.read_text(encoding="utf-8").splitlines()[-1]
            self.assertIn("RC=0 runner=claude-da3:opus-5.6-max", h1)
            self.assertIn("DA3_PRIMARY_REPORT_OK", latest_md.read_text(encoding="utf-8"))

            trace_file.unlink()
            da3_bin.write_text(
                "#!/usr/bin/env bash\n"
                f"echo claude-da3_limit >> '{trace_file}'\n"
                "echo 'You have hit your limit'\n"
                "exit 0\n",
                encoding="utf-8",
            )
            da3_bin.chmod(0o700)

            r2 = subprocess.run(["bash", str(opus_path)], env=env, capture_output=True, text=True, timeout=30)
            self.assertEqual(r2.returncode, 0, (r2.stdout, r2.stderr))
            self.assertEqual(trace_file.read_text(encoding="utf-8").splitlines(), ["claude-da3_limit", "multicodex"])
            h2 = history_log.read_text(encoding="utf-8").splitlines()[-1]
            self.assertIn("RC=0 runner=multicodex:astra-6.3-ultra", h2)
            self.assertIn("MULTICODEX_FAILOVER_REPORT_OK", latest_md.read_text(encoding="utf-8"))

            # Valid claude-da3 report mentioning rate/quota phrases in prose MUST be retained (no failover).
            trace_file.unlink()
            da3_bin.write_text(
                "#!/usr/bin/env bash\n"
                f"echo claude-da3_prose >> '{trace_file}'\n"
                "cat <<'EOF'\n"
                "# Prose Report\n"
                "Observed an accurate limit and discussed rate limit behavior.\n"
                "```json\n"
                "[{\"id\":\"SPD-PROSE\",\"status\":\"VERIFIED\"}]\n"
                "```\n"
                "EOF\n"
                "exit 0\n",
                encoding="utf-8",
            )
            da3_bin.chmod(0o700)
            r3 = subprocess.run(["bash", str(opus_path)], env=env, capture_output=True, text=True, timeout=30)
            self.assertEqual(r3.returncode, 0, (r3.stdout, r3.stderr))
            self.assertEqual(trace_file.read_text(encoding="utf-8").splitlines(), ["claude-da3_prose"])
            saved_target = os.readlink(latest_md)
            saved_bytes = Path(saved_target).read_bytes()
            saved_recs = (fake_state / "forensic" / "latest_recommendations.json").read_bytes()
            self.assertIn(b"SPD-PROSE", saved_recs)

            # Same-minute failed retry (invalid JSON from both runners) MUST preserve prior report bytes, link, and recs.
            trace_file.unlink()
            da3_bin.write_text("#!/usr/bin/env bash\necho 'no json block here'\nexit 0\n", encoding="utf-8")
            da3_bin.chmod(0o700)
            mc_bin.write_text(
                "#!/usr/bin/env bash\n"
                "OUT=''\nwhile [[ $# -gt 0 ]]; do if [[ \"$1\" == '-o' ]]; then OUT=\"$2\"; shift 2; else shift; fi; done\n"
                "echo 'broken output without json' > \"$OUT\"\nexit 0\n",
                encoding="utf-8",
            )
            mc_bin.chmod(0o700)
            r4 = subprocess.run(["bash", str(opus_path)], env=env, capture_output=True, text=True, timeout=30)
            self.assertNotEqual(r4.returncode, 0)
            self.assertEqual(os.readlink(latest_md), saved_target)
            self.assertEqual(Path(saved_target).read_bytes(), saved_bytes)
            self.assertEqual((fake_state / "forensic" / "latest_recommendations.json").read_bytes(), saved_recs)

            # Earlier valid array followed by truncated final fence must fail Opus and trigger Astra failover.
            trace_file.unlink(missing_ok=True)
            da3_bin.write_text(
                "#!/usr/bin/env bash\n"
                f"echo claude-da3_trunc >> '{trace_file}'\n"
                "cat <<'EOF'\n"
                "```json\n"
                "[{\"id\":\"SPD-EARLIER\"}]\n"
                "```\n"
                "```json\n"
                "[{\"id\":\"SPD-TRUNC\"\n"
                "EOF\n"
                "exit 0\n",
                encoding="utf-8",
            )
            da3_bin.chmod(0o700)
            mc_bin.write_text(
                "#!/usr/bin/env bash\n"
                f"echo multicodex_recover >> '{trace_file}'\n"
                "OUT=''\nwhile [[ $# -gt 0 ]]; do if [[ \"$1\" == '-o' ]]; then OUT=\"$2\"; shift 2; else shift; fi; done\n"
                "cat <<'EOF' > \"$OUT\"\n"
                "# Recovered Report\n"
                "```json\n"
                "[{\"id\":\"SPD-RECOVERED\",\"status\":\"VERIFIED\"}]\n"
                "```\n"
                "EOF\n"
                "exit 0\n",
                encoding="utf-8",
            )
            mc_bin.chmod(0o700)
            r5 = subprocess.run(["bash", str(opus_path)], env=env, capture_output=True, text=True, timeout=30)
            self.assertEqual(r5.returncode, 0, (r5.stdout, r5.stderr))
            self.assertEqual(trace_file.read_text(encoding="utf-8").splitlines(), ["claude-da3_trunc", "multicodex_recover"])
            self.assertIn(b"SPD-RECOVERED", (fake_state / "forensic" / "latest_recommendations.json").read_bytes())

    def test_forensic_speed_launcher_uses_speed_prefix_and_preserves_published_state(self):
        speed_path = ROOT / "forensic_speed_agent.sh"
        with tempfile.TemporaryDirectory(prefix="forensic_speed_e2e_") as td:
            tdp = Path(td)
            fake_home = tdp / "home"
            fake_state = tdp / "state"
            fake_bin = tdp / "bin"
            for d in (fake_home, fake_state, fake_bin):
                d.mkdir(mode=0o700)
            mc_bin = fake_bin / "multicodex"
            mc_bin.write_text(
                "#!/usr/bin/env bash\n"
                "OUT=''\nwhile [[ $# -gt 0 ]]; do if [[ \"$1\" == '-o' ]]; then OUT=\"$2\"; shift 2; else shift; fi; done\n"
                "cat <<'EOF' > \"$OUT\"\n"
                "# Speed Report\n"
                "```json\n"
                "[{\"id\":\"SPD-SPEED-OK\",\"status\":\"VERIFIED\"}]\n"
                "```\n"
                "EOF\n"
                "exit 0\n",
                encoding="utf-8",
            )
            mc_bin.chmod(0o700)
            env = {
                **self.env,
                "HOME": str(fake_home),
                "ATS_TELEMETRY_DIR": str(fake_state),
                "ATS_FORENSIC_ALLOW_TRADING_HOURS": "1",
                "PATH": f"{fake_bin}:/usr/bin:/bin",
            }
            r1 = subprocess.run(["bash", str(speed_path)], env=env, capture_output=True, text=True, timeout=30)
            self.assertEqual(r1.returncode, 0, (r1.stdout, r1.stderr))
            latest_md = fake_state / "forensic" / "LATEST.md"
            latest_recs = fake_state / "forensic" / "latest_recommendations.json"
            target1 = os.readlink(latest_md)
            self.assertTrue(Path(target1).name.startswith("SPEED_"), target1)
            saved_bytes = Path(target1).read_bytes()
            saved_recs = latest_recs.read_bytes()
            self.assertIn(b"SPD-SPEED-OK", saved_recs)

            # Truncated trailing JSON after an earlier valid block must NOT replace published speed output.
            mc_bin.write_text(
                "#!/usr/bin/env bash\n"
                "OUT=''\nwhile [[ $# -gt 0 ]]; do if [[ \"$1\" == '-o' ]]; then OUT=\"$2\"; shift 2; else shift; fi; done\n"
                "cat <<'EOF' > \"$OUT\"\n"
                "```json\n"
                "[{\"id\":\"SPD-EARLIER\"}]\n"
                "```\n"
                "```json\n"
                "[{\"id\":\"SPD-TRUNC\"\n"
                "EOF\n"
                "exit 0\n",
                encoding="utf-8",
            )
            mc_bin.chmod(0o700)
            r2 = subprocess.run(["bash", str(speed_path)], env=env, capture_output=True, text=True, timeout=30)
            self.assertNotEqual(r2.returncode, 0)
            self.assertEqual(os.readlink(latest_md), target1)
            self.assertEqual(Path(target1).read_bytes(), saved_bytes)
            self.assertEqual(latest_recs.read_bytes(), saved_recs)

    def test_macro_calendar_chunked_pagination_cooldown_and_file_exclusive_key(self):
        import macro_calendar

        sentinel_key = "FC_SENTINEL_SECRET_KEY_999"
        env_file = self.root / "macro_calendar.env"
        env_file.write_text(f"FINANCE_CALENDAR_API_KEY={sentinel_key}\n", encoding="utf-8")
        env_file.chmod(0o600)
        out_cache = self.state / "us_macro_calendar.json"

        # Process env var MUST be ignored when file is missing.
        with patch.dict(os.environ, {"FINANCE_CALENDAR_API_KEY": "ENV_VAR_SHOULD_NEVER_BE_USED"}):
            key_missing, status_missing = macro_calendar.load_api_key(self.root / "absent.env")
            self.assertIsNone(key_missing)
            self.assertEqual(status_missing, "missing_env")

        calls = []

        def fake_fetcher(api_key, start_day, end_day, offset, *, timeout_s):
            self.assertEqual(api_key, sentinel_key)
            self.assertLessEqual((end_day - start_day).days + 1, 90)
            calls.append((start_day.isoformat(), end_day.isoformat(), offset))
            if len(calls) == 1:
                return {
                    "total": 2,
                    "count": 1,
                    "events": [
                        {
                            "id": "e1",
                            "country": "US",
                            "impact": "high",
                            "status": "confirmed",
                            "all_day": False,
                            "release_at_utc": "2026-12-22T15:00:00Z",
                            "name": "Consumer Confidence",
                            "source_name": "Conference Board",
                        }
                    ],
                }
            if len(calls) == 2:
                return {
                    "total": 2,
                    "count": 1,
                    "events": [
                        {
                            "id": "e1",  # duplicate across page boundary
                            "country": "US",
                            "impact": "high",
                            "status": "confirmed",
                            "all_day": False,
                            "release_at_utc": "2026-12-22T15:00:00Z",
                            "name": "Consumer Confidence",
                            "source_name": "Conference Board",
                        },
                        {
                            "id": "e2",
                            "country": "US",
                            "impact": "medium",
                            "status": "confirmed",
                            "all_day": False,
                            "release_at_utc": "2026-12-22T15:00:00Z",
                            "name": "New Home Sales",
                            "source_name": "Census",
                        },
                        {
                            "id": "e_cancel",
                            "country": "US",
                            "impact": "high",
                            "status": "cancelled",
                            "all_day": False,
                            "release_at_utc": "2026-12-22T15:00:00Z",
                            "name": "Cancelled Report",
                        },
                        {
                            "id": "e_null",
                            "country": "US",
                            "impact": "high",
                            "status": "confirmed",
                            "all_day": True,
                            "release_at_utc": None,
                            "name": "Untimed Event",
                        },
                        {
                            "id": "e_low",
                            "country": "US",
                            "impact": "low",
                            "status": "confirmed",
                            "all_day": False,
                            "release_at_utc": "2026-12-22T15:00:00Z",
                            "name": "Bill Auction",
                        },
                        {
                            "id": "e_nonus",
                            "country": "EU",
                            "impact": "high",
                            "status": "confirmed",
                            "all_day": False,
                            "release_at_utc": "2026-12-22T15:00:00Z",
                            "name": "EU CPI",
                        },
                    ],
                }
            return {"total": 0, "count": 0, "events": []}

        # Shared offline harness must never inherit calendar overrides or auto-refresh live endpoints.
        self.assertEqual(self.env.get("ATS_MACRO_CALENDAR_REFRESH"), "0")
        self.assertNotIn("ATS_MACRO_CALENDAR_ENV", self.env)

        # Persist in_progress attempt sidecar BEFORE the first network request so external timeout kills keep cooldown.
        seen_in_progress = []

        def bad_fetcher(api_key, start_day, end_day, offset, *, timeout_s):
            sidecar_path = macro_calendar.attempt_sidecar_path(out_cache)
            self.assertTrue(sidecar_path.is_file())
            seen_in_progress.append(json.loads(sidecar_path.read_text(encoding="utf-8")).get("status"))
            return {"total": 5, "count": 0, "events": []}

        now0 = datetime(2026, 12, 24, 12, 0, tzinfo=timezone.utc)
        res_bad = macro_calendar.refresh_cache(
            out_cache, env_path=env_file, now_utc=now0, fetcher=bad_fetcher
        )
        self.assertEqual(seen_in_progress, ["in_progress"])
        self.assertEqual(res_bad["status"], "fetch_error")
        self.assertEqual(res_bad["code"], "stalled_pagination")
        self.assertFalse(res_bad["preserved_cache"])
        sidecar = macro_calendar.attempt_sidecar_path(out_cache)
        self.assertEqual(sidecar.name, "us_macro_calendar.attempt.json")
        self.assertTrue(sidecar.is_file())
        self.assertNotIn(sentinel_key, sidecar.read_text(encoding="utf-8"))

        # Cooldown enforces 12h spacing even after an interrupted/failed attempt.
        res_cool = macro_calendar.refresh_cache(
            out_cache, env_path=env_file, now_utc=now0 + timedelta(hours=2), fetcher=fake_fetcher
        )
        self.assertEqual(res_cool["status"], "skipped_cooldown")
        self.assertEqual(calls, [])

        def good_fetcher(api_key, start_day, end_day, offset, *, timeout_s):
            body = fake_fetcher(api_key, start_day, end_day, offset, timeout_s=timeout_s)
            body["count"] = len(body["events"])
            if len(calls) == 1:
                body["total"] = 7
            elif len(calls) == 2:
                body["total"] = 7
            return body

        res_ok = macro_calendar.refresh_cache(
            out_cache, env_path=env_file, now_utc=now0 + timedelta(hours=13), fetcher=good_fetcher
        )
        self.assertEqual(res_ok["status"], "ok")
        self.assertEqual(res_ok["events"], 2)
        self.assertEqual(len(calls), 3)  # chunk 1 (2 pages) + chunk 2 (1 page)
        self.assertEqual(
            macro_calendar.releases_at_clock(out_cache, "2026-12-22", "09:00"),
            ["Consumer Confidence", "New Home Sales"],
        )
        self.assertNotIn(sentinel_key, out_cache.read_text(encoding="utf-8"))
        self.assertNotIn(sentinel_key, sidecar.read_text(encoding="utf-8"))

        # Subsequent failure after cooldown preserves existing valid cache untouched.
        before_bytes = out_cache.read_bytes()
        res_fail_after = macro_calendar.refresh_cache(
            out_cache, env_path=env_file, now_utc=now0 + timedelta(hours=26), fetcher=bad_fetcher
        )
        self.assertEqual(res_fail_after["status"], "fetch_error")
        self.assertTrue(res_fail_after["preserved_cache"])
        self.assertEqual(out_cache.read_bytes(), before_bytes)

    def test_incident_deduplication_and_legacy_disconnect_warning(self):
        with patch.dict(os.environ, self.env, clear=True), closing(store.connect()) as db:
            with db:
                # 1. Legacy v46 disconnect should NOT count toward structured disconnects and should flag unverified.
                store.insert(db, schema.validate({
                    "event": "safety_event", "ts": f"{DAY}T08:00:00-06:00", "tradingDate": DAY,
                    "firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K", "build": "v46",
                    "kind": "DISCONNECT", "detail": "ConnectionLoss",
                }, legacy=True))
                # 2. Two HOLDs (one legacy, one structured) 45s apart -> 1 HOLD incident, raw safety HOLD=2.
                store.insert(db, schema.validate({
                    "event": "safety_event", "ts": f"{DAY}T09:10:00-06:00", "tradingDate": DAY,
                    "firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K", "build": "v46",
                    "kind": "HOLD", "detail": "SafetyFault",
                }, legacy=True))
                store.insert(db, schema.validate({
                    "event": "safety_event", "ts": f"{DAY}T09:10:45-06:00", "tradingDate": DAY,
                    "firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K", "build": "v48",
                    "kind": "HOLD", "detail": "SafetyFault",
                }, legacy=False))
            sc1 = report.scorecard(db, days="30", end=date.fromisoformat(DAY))
            self.assertEqual(sc1["ops"]["disconnects"], 0)
            self.assertTrue(sc1["ops"]["legacy_only_disconnects"])
            self.assertEqual(sc1["ops"]["holds"], 1)
            self.assertEqual(sc1["ops"]["safety"], {"DISCONNECT": 1, "HOLD": 2})
            self.assertIn("legacy-only disconnect evidence unverified", report.markdown(sc1))

            # 3. Structured disconnects: two 30s apart merge into 1; a third 10 min later counts as 2;
            # 120.0000001s (7th fractional digit) starts a 3rd incident while exact 120.0000000s stays merged.
            with db:
                for ts in (
                    f"{DAY}T10:00:00.0000000-06:00",
                    f"{DAY}T10:00:30.0000000-06:00",
                    f"{DAY}T10:10:30.0000000-06:00",
                    f"{DAY}T10:12:30.0000000-06:00",
                    f"{DAY}T10:14:30.0000001-06:00",
                ):
                    store.insert(db, schema.validate({
                        "event": "safety_event", "ts": ts, "tradingDate": DAY,
                        "firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K", "build": "v48",
                        "kind": "DISCONNECT", "detail": "ConnectionLoss",
                    }, legacy=False))
            sc2 = report.scorecard(db, days="30", end=date.fromisoformat(DAY))
            self.assertEqual(sc2["ops"]["disconnects"], 3)
            self.assertFalse(sc2["ops"]["legacy_only_disconnects"])
            self.assertEqual(sc2["ops"]["safety"]["DISCONNECT"], 6)


class ReportTests(Harness):
    def test_readonly_timing_columns_before_upgrade(self):
        self.state.mkdir()
        with closing(sqlite3.connect(self.db)) as db, db:
            db.execute(
                "CREATE TABLE exec_timings(ts, trading_date, alias, bot, build, firm, kind, "
                "slot, entry_signal, submit_to_fill_ms, total_ms)"
            )
            db.execute(
                "INSERT INTO exec_timings VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (BASE["ts"], DAY, "lane-a", "v47", "v48", "lucid", "fill_latency", "VORB", "A", 30, None),
            )
        before = self.db.read_bytes()
        card = self.report()
        e = card["execution"]
        self.assertEqual(e["fill_latency_samples"], 1)
        self.assertIsNone(e["fill_to_stop_ms"]["max"])
        self.assertIsNone(e["exit_to_fill_ms"]["max"])
        self.assertEqual(e["missing_working_stops"], 0)
        self.assertNotIn("STOP_PLACEMENT_SLOW", card["flags"])
        self.assertNotIn("Awaiting the first execution timing sample", report.markdown(card))
        self.assertEqual(before, self.db.read_bytes())

    def test_fill_latency_replays_and_conflicting_builds(self):
        fill = dict(
            BASE, event="exec_timing", kind="fill_latency", bot="FastEval50K", build="v48",
            alias="lane-a", slot="VORB", entrySignal="A", submitToFillMs=20,
        )
        with patch.dict(os.environ, self.env, clear=True), closing(store.connect()) as db:
            with db:
                for changes in (
                    dict(build=None, fillToStopMs=3000, exitToFillMs=30),
                    dict(fillToStopMs=2001),
                    dict(fillToStopMs=120, exitToFillMs=20),
                    dict(entrySignal="B", build=None, fillToStopMs=900),
                    dict(entrySignal="B", build="v48", missingWorkingStops=2),
                    dict(entrySignal="B", build="v49", fillToStopMs=300, exitToFillMs=10),
                    dict(slot="Night", fillToStopMs=200),
                    dict(bot="FastFunded50K", fillToStopMs=100),
                ):
                    store.insert(db, {**fill, **changes})
                store.insert(db, dict(BASE, event="exec_timing", kind="startup_prep", prepMs=400))
            card = report.scorecard(db)
        self.assertEqual(card["counts"]["exec_timings"], 9)
        e = card["execution"]
        self.assertEqual(e["fill_latency_samples"], 8)
        self.assertEqual(e["fill_to_stop_ms"], report.stats([3000, 2001, 120, 200, 900, 300, 100]))
        self.assertEqual(e["exit_to_fill_ms"], report.stats([30, 20, 10]))
        self.assertEqual(e["missing_working_stops"], 2)
        groups = e["latency_ms_by_build"]
        self.assertEqual(groups["FastEval50K v48"]["fill_to_stop_ms"], report.stats([2001, 120, 200]))
        self.assertEqual(groups["FastEval50K v48"]["missing_working_stops"], 2)
        self.assertEqual(groups["FastEval50K v49"]["exit_to_fill_ms"], report.stats([10]))
        self.assertEqual(groups["FastFunded50K v48"]["fill_to_stop_ms"], report.stats([100]))
        self.assertEqual(groups["FastEval50K unknown"]["fill_to_stop_ms"], report.stats([3000, 900]))
        md = report.markdown(card)
        self.assertIn("| Fill | fillToStop | 3 |", md)
        self.assertIn("| Fill | exitToFill | 1 |", md)
        self.assertIn("P1 STOP_PLACEMENT_SLOW", md)
        self.assertIn("missing Working stop-order callback evidence", md)
        self.assertNotIn("Awaiting the first execution timing sample", md)

    def test_richer_stop_evidence_survives_replay_in_either_order(self):
        fill = dict(
            BASE, event="exec_timing", kind="fill_latency", firm="lucid", alias="lane-a",
            slot="VORB", entrySignal="A", submitToFillMs=20,
        )
        with patch.dict(os.environ, self.env, clear=True), closing(store.connect()) as db:
            with db:
                for firm, reverse in (("lucid", False), ("boxcar", True)):
                    sparse = dict(fill, firm=firm)
                    rich = dict(sparse, build=None, missingWorkingStops=1)
                    for row in ((rich, sparse) if reverse else (sparse, rich)):
                        store.insert(db, row)
            card = report.scorecard(db)
            self.assertEqual(card["execution"]["fill_latency_samples"], 2)
            self.assertEqual(card["execution"]["latency_ms_by_build"]["b1"]["missing_working_stops"], 2)
            self.assertIn("STOP_PLACEMENT_SLOW", card["flags"])
            with db:
                store.insert(db, dict(fill, missingWorkingStops=1))
                store.insert(db, dict(fill, build=None))
            replay = report.scorecard(db)
            self.assertEqual(replay["execution"], card["execution"])

    def test_stop_alert_threshold_and_empty_stats(self):
        self.assertIsNone(report.stats([])["max"])
        with patch.dict(os.environ, self.env, clear=True):
            ops = report.operations([], [], [])
        for sample, missing, expect in (
            (None, None, False), ([], 0, False), ([2000], None, False),
            ([2000.001], 0, True), ([], 1, True), ([3000], 1, True),
        ):
            with self.subTest(sample=sample, missing=missing):
                e = report.execution([], 0.5)
                e["fill_to_stop_ms"] = None if sample is None else report.stats(sample)
                e["missing_working_stops"] = missing
                recs = report.recommendations(
                    e, report.performance([], [], 0, 0.5), report.blocked_attribution([]), ops, {}, 0.5,
                )
                alerts = [r["priority"] for r in recs if r["flag"] == "STOP_PLACEMENT_SLOW"]
                self.assertEqual(alerts, [1] if expect else [])

    def test_host_disk_uses_exact_bytes_and_nearest_existing_parent(self):
        with patch.dict(os.environ, self.env, clear=True), closing(store.connect(readonly=True)) as db:
            for delta in (-1, 0, 1):
                free = 10 * 1024**3 + delta
                with self.subTest(delta=delta), patch.object(report.shutil, "disk_usage") as usage:
                    usage.return_value.free = free
                    card = report.scorecard(db)
                    usage.assert_called_once_with(self.root)
                    self.assertEqual(card["ops"]["host_disk_free_bytes"], free)
                    self.assertEqual(card["ops"]["host_disk_free_gb"], 10.0)
                    self.assertEqual("HOST_DISK_LOW" in card["flags"], delta < 0)
                    self.assertEqual("P1 HOST_DISK_LOW" in report.markdown(card), delta < 0)
            with patch.object(report.shutil, "disk_usage", side_effect=OSError):
                card = report.scorecard(db)
            self.assertIsNone(card["ops"]["host_disk_free_bytes"])
            self.assertIsNone(card["ops"]["host_disk_free_gb"])
            self.assertNotIn("HOST_DISK_LOW", card["flags"])
            self.assertFalse(self.state.exists())

    def test_forensic_timing_build_is_local_to_each_run(self):
        snapshots = self.state / "snapshots"
        snapshots.mkdir(parents=True)
        banner = "FastEval50K v48, module test"
        lines = [DISPATCH, banner, EXIT, "session close enabled=True", DISPATCH,
                 banner, DISPATCH, "watchdog stopped", EXIT, banner, EXIT]
        (snapshots / "a.log").write_text("".join(f"{DAY} 09:00:00.100 {s}\n" for s in lines))
        (snapshots / "b.log").write_text(f"{DAY} 09:00:00.100 {EXIT}\n")
        for mode in ("speed", "opus"):
            text = report.build_forensic_context(self.state, mode=mode)
            rows = [json.loads(s) for s in text.splitlines() if s.startswith("{")]
            self.assertEqual([r.get("build") for r in rows], [None, "v48", None, "v48", None, "v48", None])
            self.assertEqual(sum("build" in r for r in rows), 3)
            self.assertEqual({r["event"] for r in rows}, {"dispatch_timing_ms", "exit_timing_ms"})


class PlainLogReportTests(Harness):
    def trade(self, **changes):
        return {
            "slot": "VORB", "side": "LONG", "liveQty": 2, "status": "PENDING", "flags": [],
            "source": "legacy_log", "liveNetActualUSD": -15, "liveNetModeledUSD": -14,
            "liveAvgEntry": 100.25, "liveAvgExit": 97.75, "liveActualFeeUSD": 5, **changes,
        }

    def session(self, day=DAY, **changes):
        return {
            "firm": "lucid", "alias": "lane-a", "bot": "v47", "tradingDate": day, "flags": [],
            "bar_status": "PENDING_BAR_FLUSH", "yardstickMatch": None, "twin_audited": False,
            "trades": [self.trade()], **changes,
        }

    def audit(self, *sessions, first=None, through=DAY):
        return {
            "schema": report.drift_audit.DOCUMENT, "scope": {"from": first, "through": through},
            "sessions": list(sessions), "bars": {}, "incomplete_trades": 0, "unread_logs": 0, "problem": None,
        }

    def test_both_audits_and_uncovered_dates_across_windows(self):
        cumulative = self.audit(
            self.session("2026-06-01"), self.session("2026-11-01"), self.session("2026-12-01"),
            through="2026-12-07",
        )
        latest = self.audit(
            self.session("2026-12-12"), self.session("2026-12-13", idle=True),
            self.session("2026-12-14", trades=[self.trade(source="telemetry"), self.trade(liveNetActualUSD=None)]),
            self.session("2026-12-15", firm="boxcar"), self.session("2026-12-16", bot="other"),
            first="2026-12-10", through="2026-12-18",
        )
        self.write_json("state/drift_cumulative.json", cumulative)
        self.write_json("state/drift_latest.json", latest)
        self.log.write_text(line())
        self.strategy()
        for days, additional in (("7", 0), ("30", 2), ("90", 3), ("all", 4)):
            with self.subTest(days=days):
                card = self.report("--days", days, "--through", DAY, "--firm", "lucid", "--bot", "v47")
                self.assertEqual(card["counts"]["trades"], 1)
                p = card["performance"]
                self.assertEqual(p["log_only_trades"], additional)
                self.assertEqual(p["trades"], additional + 1)
                self.assertEqual(p["trading_days"], additional + 1)
                self.assertEqual(p["by_slot"]["VORB"]["per_day"], 1)
                self.assertEqual(p["net_actual_usd"], -15 * (1 + additional))
                self.assertEqual(p["drift_usd"], -1 * (1 + additional))
                self.assertEqual(card["execution"]["fee_contracts"], 2 * (1 + additional))
                gaps = [{"from": "2026-12-19", "through": DAY}]
                if days != "7":
                    gaps.insert(0, {"from": "2026-12-08", "through": "2026-12-09"})
                self.assertEqual(p["log_only_uncovered"], gaps)
                md = report.markdown(card)
                self.assertIn("coverage unavailable from 2026-12-19 through 2026-12-21", md)
                if additional:
                    self.assertIn(f" ({additional} from the plain log only)", md)
                else:
                    self.assertNotIn("from the plain log only", md)
        self.assertEqual(
            report._uncovered_intervals([latest], None, date.fromisoformat("2026-12-18")),
            [{"from": None, "through": "2026-12-09"}],
        )
        self.assertEqual(self.query("SELECT count(*) FROM trades"), [(1,)])

    def test_newest_session_replaces_overlap_even_when_wire_match_appears(self):
        cumulative = self.audit(self.session())
        latest = self.audit(
            self.session(trades=[self.trade(liveNetActualUSD=10)]),
            self.session(alias="lane-b", trades=[self.trade(liveNetActualUSD=20)]),
            first=DAY,
        )
        a = "2026-12-21T12:00:00Z"
        b = "2026-12-21T06:00:00.0000001-06:00"
        for x, y, expected in ((a, b, 10), (b, a, -15), (a, a, 10), (b, None, 10), (None, b, 10)):
            with self.subTest(x=x, y=y):
                cumulative["generatedUtc"], latest["generatedUtc"] = x, y
                extras = report.log_only_trades([cumulative, latest], [])
                self.assertEqual([t["net_actual_usd"] for t in extras], [expected, 20])
        latest["sessions"][0]["trades"][0]["source"] = "telemetry"
        extras = report.log_only_trades([cumulative, latest], [])
        self.assertEqual([t["alias"] for t in extras], ["lane-b"])

    def test_newer_audit_corrects_firm_before_filtering(self):
        old = dict(self.audit(self.session()), generatedUtc="2026-12-21T19:00:00Z")
        new = dict(self.audit(self.session(firm="boxcar")), generatedUtc="2026-12-21T20:00:00Z")
        self.write_json("state/drift_cumulative.json", new)
        self.write_json("state/drift_latest.json", old)
        for args, count in ((("--firm", "lucid"), 0), (("--firm", "boxcar"), 1), ((), 1)):
            with self.subTest(args=args):
                perf = self.report(*args)["performance"]
                self.assertEqual((perf["trades"], perf["log_only_trades"]), (count, count))
                self.assertEqual(perf["net_actual_usd"], -15 if count else None)

    def test_frozen_log_without_prices_or_hold_seconds_matches_once(self):
        self.log.write_text(
            f"[{DAY} 09:00:04.123] TRADE COMPLETE VORB LONG StopLoss qty=2 gross=-$10.00 "
            "fees=$5.00 net=-15.00 modeledNet=-14\n"
        )
        self.strategy()
        self.assertEqual(
            self.query("SELECT legacy,avg_entry_price,avg_exit_price,hold_seconds FROM trades"),
            [(1, None, None, None)],
        )
        audit = self.audit(self.session(trades=[self.trade(), self.trade(liveAvgEntry=None, liveAvgExit=None)]))
        self.write_json("state/drift_latest.json", audit)
        card = self.report()
        self.assertEqual(card["counts"]["trades"], 1)
        self.assertEqual(card["performance"]["log_only_trades"], 1)
        self.assertEqual(card["performance"]["trades"], 2)
        self.assertEqual(card["performance"]["net_actual_usd"], -30)

    def test_sparse_completion_can_be_reassigned_to_avoid_double_counting(self):
        sparse = {
            "trading_date": DAY, "alias": "lane-a", "bot": "v47", "slot": "VORB",
            "side": "LONG", "qty_filled": 2, "legacy": 1, "net_actual_usd": -15,
        }
        priced = dict(sparse, legacy=0, avg_entry_price=100.25, avg_exit_price=97.75)
        doc = self.audit(self.session(trades=[self.trade(), self.trade(liveAvgEntry=110)]))
        for stored in ([sparse, priced], [priced, sparse]):
            self.assertEqual(report.log_only_trades([doc], stored), [])

    def test_match_order_price_tolerance_and_reentry_boundaries(self):
        stored = {
            "trading_date": DAY, "alias": "lane-a", "bot": "v47", "slot": "VORB",
            "side": "LONG", "qty_filled": 2, "legacy": 0, "net_actual_usd": -15,
            "avg_entry_price": 100.25, "avg_exit_price": 97.75,
            "ts": f"{DAY}T16:00:00Z", "hold_seconds": 3600,
        }
        for entry, changes, matched in (
            ("09:01", {"liveAvgEntry": 110}, True),
            ("09:02", {"liveAvgEntry": 110}, False),
            ("09:02", {"liveAvgExit": 97.750001}, False),
            ("09:02", {"liveAvgExit": 97.7500009}, True),
            ("09:05", {"liveAvgExit": None}, True),
            ("09:05", {"liveAvgExit": None, "liveNetActualUSD": -15.01}, True),
            ("09:05", {"liveAvgExit": None, "liveNetActualUSD": -15.02}, False),
            ("09:05", {"liveAvgExit": None, "liveExitTime": f"{DAY}T10:01:00-06:00"}, True),
            ("09:05", {"liveAvgExit": None, "liveExitTime": f"{DAY}T10:05:00-06:00"}, False),
            ("09:29", {}, True),
            ("09:30", {}, False),
            ("10:30", {}, False),
            ("09:30", {"liveAvgEntry": None}, False),
            ("09:00", {"liveQty": 1}, False),
            ("09:00", {"side": "SHORT"}, False),
            ("09:00", {"slot": "Night"}, False),
            ("09:00", {"liveQty": None}, False),
        ):
            with self.subTest(entry=entry, changes=changes):
                trade = self.trade(liveEntryTime=f"{DAY}T{entry}:00-06:00", **changes)
                doc = self.audit(self.session(trades=[trade]))
                self.assertEqual(len(report.log_only_trades([doc], [stored])), int(not matched))
        doc = self.audit(self.session())
        for changes, matched in (
            ({"avg_exit_price": None}, True),
            ({"avg_exit_price": None, "net_actual_usd": None}, False),
            ({"alias": None}, False), ({"bot": "other"}, False), ({"trading_date": "2026-12-20"}, False),
        ):
            with self.subTest(stored=changes):
                extras = report.log_only_trades([doc], [{**stored, **changes}])
                self.assertEqual(len(extras), int(not matched))

    def test_spd177_historical_parity_window_coverage_and_alerts(self):
        """Historical parity selection uses cumulative/combined evidence and refuses OK on uncovered empty windows."""
        missed_vorb = {
            "status": "MISSED_UNEXPLAINED",
            "flags": ["MISSED_UNEXPLAINED"],
            "slot": "VORB",
            "side": "LONG",
            "twinQty": 5,
            "pathDivergence": False,
        }
        clean_trade = {
            "status": "MATCHED",
            "flags": [],
            "slot": "VORB",
            "side": "SHORT",
            "liveQty": 5,
            "twinQty": 5,
            "pathDivergence": False,
            "settlement": "CONFIRMED",
        }
        jan_sess = self.session(
            "2026-01-30",
            bot="FastEval50K",
            bar_status="COMPLETE",
            twin_audited=True,
            flags=["MISSED_UNEXPLAINED"],
            trades=[missed_vorb],
        )
        mar_sess_old = self.session(
            "2026-03-20",
            bot="FastEval50K",
            bar_status="COMPLETE",
            twin_audited=True,
            flags=[],
            trades=[clean_trade],
        )
        mar_sess_fresh = self.session(
            "2026-03-20",
            bot="FastEval50K",
            bar_status="COMPLETE",
            twin_audited=True,
            flags=[],
            trades=[{**clean_trade, "entryVsNextOpenTicks": 1.0, "exitVsExpectedTicks": 0.5}],
        )
        cumulative = {
            **self.audit(jan_sess, mar_sess_old, first=None, through="2026-03-31"),
            "generatedUtc": "2026-03-31T21:00:00Z",
        }
        rolling = {
            **self.audit(mar_sess_fresh, first="2026-03-02", through="2026-03-31"),
            "generatedUtc": "2026-03-31T21:05:00Z",
        }
        self.write_json("state/drift_cumulative.json", cumulative)
        self.write_json("state/drift_latest.json", rolling)

        # All-history and 90-day reports through Mar 31 must include BOTH sessions (no dupes), 1 miss, ALERT.
        for days in ("all", "90"):
            with self.subTest(days=days):
                card = self.report("--days", days, "--through", "2026-03-31")
                d = card["drift"]
                self.assertEqual(d["summary"]["audited_sessions"], 2)
                self.assertEqual(d["summary"]["counts"]["MISSED_UNEXPLAINED"], 1)
                self.assertEqual(d["summary"]["parity_status"], "ALERT")
                self.assertTrue(d["summary"]["coverage_complete"])
                self.assertIn("MODEL_PARITY_MISMATCH", card["flags"])
                # Newer rolling evidence must win on the overlapping Mar 20 session (no duplicate trades).
                mar = next(s for s in d["sessions"] if s["tradingDate"] == "2026-03-20")
                self.assertEqual(len(mar["trades"]), 1)
                self.assertEqual(mar["trades"][0].get("entryVsNextOpenTicks"), 1.0)

        # 7-day historical window through Jan 31 must surface Jan 30 miss, ALERT, and effective_through=2026-01-31.
        jan_card = self.report("--days", "7", "--through", "2026-01-31")
        jd = jan_card["drift"]
        self.assertEqual(jd["summary"]["audited_sessions"], 1)
        self.assertEqual(jd["summary"]["counts"]["MISSED_UNEXPLAINED"], 1)
        self.assertEqual(jd["summary"]["parity_status"], "ALERT")
        self.assertEqual(jd["scope"]["effective_through"], "2026-01-31")
        self.assertEqual(jd["scope"]["requested_through"], "2026-01-31")
        self.assertEqual(jd["scope"]["source_through"], "2026-03-31")
        self.assertIn("MODEL_PARITY_MISMATCH", jan_card["flags"])

        # Ordinary 30-day current window through Mar 31 stays clean OK on Mar 20 only.
        cur_card = self.report("--days", "30", "--through", "2026-03-31")
        self.assertEqual(cur_card["drift"]["summary"]["audited_sessions"], 1)
        self.assertEqual(cur_card["drift"]["summary"]["parity_status"], "OK")
        self.assertNotIn("MODEL_PARITY_MISMATCH", cur_card["flags"])

        # Firm/bot filters apply cleanly to the combined selection.
        self.assertEqual(self.report("--days", "90", "--through", "2026-03-31", "--firm", "boxcar")["drift"]["sessions"], [])
        self.assertEqual(self.report("--days", "90", "--through", "2026-03-31", "--bot", "FastFunded50K")["drift"]["sessions"], [])

        # Newer incomplete/pending rolling session must NOT clobber an older complete audited session.
        pending_rolling = {
            **self.audit(
                self.session("2026-03-20", bot="FastEval50K", bar_status="PENDING_BAR_FLUSH", twin_audited=False, flags=[], trades=[clean_trade]),
                first="2026-03-02",
                through="2026-03-31",
            ),
            "generatedUtc": "2026-03-31T23:59:00Z",
        }
        self.write_json("state/drift_latest.json", pending_rolling)
        self.write_json("state/drift_cumulative.json", cumulative)
        kept = self.report("--days", "30", "--through", "2026-03-31")["drift"]
        self.assertEqual(kept["summary"]["audited_sessions"], 1)
        self.assertTrue(kept["sessions"][0]["twin_audited"])

        # Without cumulative coverage, an uncovered 7-day Jan 31 window must NOT return unconditional OK!
        (self.state / "drift_cumulative.json").unlink()
        uncov_card = self.report("--days", "7", "--through", "2026-01-31")
        ud = uncov_card["drift"]
        self.assertEqual(ud["summary"]["sessions"], 0)
        self.assertEqual(ud["summary"]["parity_status"], "UNCOVERED")
        self.assertFalse(ud["summary"]["coverage_complete"])
        self.assertIsNone(ud["scope"]["effective_through"])
        self.assertEqual(ud["scope"]["requested_through"], "2026-01-31")
        self.assertEqual(ud["scope"]["source_through"], "2026-03-31")
        md = report.markdown(uncov_card)
        self.assertIn("**Parity UNCOVERED**", md)
        self.assertIn("Incomplete historical audit coverage", md)


if __name__ == "__main__":
    unittest.main()
