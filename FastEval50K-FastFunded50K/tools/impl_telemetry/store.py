"""Private SQLite warehouse plus a recoverable, append-only JSONL mirror."""

from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

import schema

TABLES = {
    "trade_complete": "trades",
    "signal_blocked": "blocked_signals",
    "session_eod": "sessions",
    "safety_event": "safety_events",
    "ops_health": "ops_health",
    "prop_ledger": "prop_ledger",
    "legacy_observation": "legacy_observations",
    "session_start": "session_starts",
    "signal_eval": "signal_evals",
    "order_submit": "order_submits",
    "fill_exec": "fills",
    "exec_timing": "exec_timings",
}
BASE = ("ts", "tradingDate", "firm", "alias", "bot", "build")
COLUMNS = {k: list(dict.fromkeys([*BASE, *v])) for k, v in {**schema.WIRE, **schema.EXTRA}.items()}
COLUMNS["trade_complete"].extend(("cashExpectedUSD", "tradingMode", "sourceVerified", "deploymentId"))


def state_dir():
    return Path(os.environ.get("ATS_TELEMETRY_DIR") or "~/.local/state/ats_telemetry").expanduser()


def write_private(path, data):
    """Replace a file with complete, synced bytes. Readers see the old file or the new one."""
    path = Path(path)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd, scratch = tempfile.mkstemp(dir=path.parent, prefix=".write.")
    try:
        with os.fdopen(fd, "wb") as out:
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
        os.replace(scratch, path)
    except BaseException:
        os.unlink(scratch)
        raise


def canonical(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def snake(name):
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name).lower()


def sql_type(key):
    if key in schema.TEXT or key == "deploymentId":
        return "TEXT"
    return "INTEGER" if key in schema.INTEGERS | schema.BOOLS or key == "sourceVerified" else "REAL"


def create_table(db, kind, temporary=""):
    columns = ", ".join(f"{snake(key)} {sql_type(key)}" for key in COLUMNS[kind])
    db.execute(f"""CREATE {temporary} TABLE IF NOT EXISTS {TABLES[kind]} (
        event_hash TEXT PRIMARY KEY NOT NULL REFERENCES events(event_hash),
        legacy INTEGER NOT NULL, {columns})""")


def initialize(db):
    db.executescript("""
        CREATE TABLE IF NOT EXISTS ingested_sources(
            source_path_hash TEXT PRIMARY KEY, last_offset INTEGER NOT NULL,
            updated_utc TEXT NOT NULL, prefix_hash TEXT NOT NULL, context_hash TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS events(
            id INTEGER PRIMARY KEY, event_hash TEXT NOT NULL UNIQUE, payload TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS export_cursor(
            singleton INTEGER PRIMARY KEY CHECK(singleton=1), last_id INTEGER, file_size INTEGER);
        INSERT OR IGNORE INTO export_cursor VALUES(1,0,0);
    """)
    for kind, table in TABLES.items():
        create_table(db, kind)
        for cols in ("trading_date", "firm,trading_date", "bot,trading_date"):
            db.execute(
                f"CREATE INDEX IF NOT EXISTS {table}_{cols.replace(',', '_')} ON {table}({cols})"
            )
    # Targeted idempotent column upgrades for existing pre-v49 SQLite warehouses.
    # Run PRAGMA table_info + ALTER TABLE inside BEGIN IMMEDIATE so concurrent
    # first-upgrade writers serialize cleanly without duplicate-column aborts.
    db.commit()
    db.execute("BEGIN IMMEDIATE")
    try:
        for table, additions in (
            (
                "ops_health",
                (
                    ("nt_priority_class", "TEXT"),
                    ("nt_start_time_utc", "TEXT"),
                    ("logical_processor_count", "INTEGER"),
                    ("max_micros", "INTEGER"),
                    ("run_since", "TEXT"),
                ),
            ),
            ("trades", (("trading_mode", "TEXT"), ("source_verified", "INTEGER"), ("deployment_id", "TEXT"))),
            ("blocked_signals", (("bar_minute", "INTEGER"),)),
            (
                "exec_timings",
                (
                    ("slot", "TEXT"),
                    ("entry_signal", "TEXT"),
                    ("submit_to_fill_ms", "REAL"),
                    ("bar_close_to_fill_ms", "REAL"),
                    ("clock_offset_min_ms", "REAL"),
                    ("clock_offset_max_ms", "REAL"),
                    ("fill_to_stop_ms", "REAL"),
                    ("exit_to_fill_ms", "REAL"),
                    ("missing_working_stops", "INTEGER"),
                ),
            ),
        ):
            existing = {row[1] for row in db.execute(f"PRAGMA table_info({table})")}
            for col, col_type in additions:
                if col not in existing:
                    db.execute(f"ALTER TABLE {table} ADD COLUMN {col} {col_type}")
        db.execute("CREATE INDEX IF NOT EXISTS blocked_dims ON blocked_signals(reason,slot)")
        db.execute("CREATE INDEX IF NOT EXISTS safety_kinds ON safety_events(kind,trading_date)")
        db.commit()
    except Exception:
        db.rollback()
        raise


def enable_wal(db):
    # On a new database two PRAGMA upgrades can collide without invoking
    # SQLite's busy handler. Bound the retry to our private writer startup.
    deadline = time.monotonic() + 3
    delay = 0.01
    while True:
        try:
            mode = db.execute("PRAGMA journal_mode=WAL").fetchone()[0]
            if mode != "wal":
                raise RuntimeError("WAL unavailable")
            return
        except sqlite3.OperationalError as exc:
            if (
                getattr(exc, "sqlite_errorcode", None) != sqlite3.SQLITE_BUSY
                or time.monotonic() >= deadline
            ):
                raise
            time.sleep(delay)
            delay = min(0.2, delay * 2)


def connect(*, readonly=False):
    root = state_dir()
    path = root / "telemetry.db"
    if readonly:
        if not path.exists():
            db = sqlite3.connect(":memory:")
            initialize(db)
        else:
            db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True, timeout=3)
            # Only a writer upgrades an older file. Until then its missing tables read as empty ones.
            db.execute("PRAGMA temp_store=MEMORY")
            known = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            for kind, table in TABLES.items():
                if table not in known:
                    create_table(db, kind, "TEMP")
        db.execute("PRAGMA query_only=ON")
    else:
        root.mkdir(mode=0o700, parents=True, exist_ok=True)
        db = sqlite3.connect(path, timeout=3)
        try:
            enable_wal(db)
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("PRAGMA synchronous=FULL")
            initialize(db)
        except Exception:
            db.close()
            raise
    db.row_factory = sqlite3.Row
    return db


def insert(db, event, *, deployment_id=None, known_source=False):
    """Caller owns the transaction. The event registry and projections commit together."""
    row = schema.validate(event, legacy=event.get("legacy", False))
    kind = row["event"]
    payload = canonical(row)
    if kind == "trade_complete":
        event_hash = digest(canonical({k: v for k, v in row.items() if k != "tradingMode"}))
    else:
        event_hash = digest(payload)
    result = db.execute(
        "INSERT INTO events(event_hash,payload) VALUES(?,?) ON CONFLICT(event_hash) DO NOTHING",
        (event_hash, payload),
    )
    if not result.rowcount:
        if kind == "trade_complete":
            existing = db.execute(
                "SELECT payload FROM events WHERE event_hash=?",
                (event_hash,),
            ).fetchone()
            prior_mode = json.loads(existing["payload"]).get("tradingMode")
            # A rolling window can repeat an unclassified prefix from before the mapping upgrade.
            if prior_mode != row.get("tradingMode") and not (known_source and prior_mode is None):
                raise ValueError("conflicting tradingMode for existing trade")
        return False
    # These private source attestations belong to the first insertion only, outside wire identity.
    if kind == "trade_complete" and row.get("tradingMode") is not None:
        row["sourceVerified"] = True
        row["deploymentId"] = deployment_id
    keys = COLUMNS[kind]
    columns = ",".join(map(snake, keys))
    params = [event_hash, int(bool(row.get("legacy"))), *(row.get(key) for key in keys)]
    db.execute(
        f"INSERT INTO {TABLES[kind]}(event_hash,legacy,{columns}) VALUES({','.join('?' for _ in params)})",
        params,
    )
    return True


def checkpoint(db, path_hash, offset, prefix_hash, context_hash):
    db.execute(
        """INSERT OR REPLACE INTO ingested_sources VALUES (?,?,?,?,?)""",
        (path_hash, offset, datetime.now(timezone.utc).isoformat(), prefix_hash, context_hash),
    )


def flush_jsonl(db):
    """Serialize writers on our own DB. Resume a partial append without truncation."""
    path = state_dir() / "events.jsonl"
    with db:
        db.execute("BEGIN IMMEDIATE")
        last, offset = db.execute("SELECT last_id,file_size FROM export_cursor").fetchone()
        with path.open("a+b", buffering=0) as out:
            size = out.tell()
            if size < offset:
                last, offset = 0, 0
            out.seek(offset)
            for event_id, payload in db.execute(
                "SELECT id,payload FROM events WHERE id>? ORDER BY id", (last,)
            ):
                line = payload.encode("ascii") + b"\n"
                # A process may have died after writing but before committing its cursor.
                present = out.read(min(len(line), max(0, size - offset)))
                if not line.startswith(present):
                    raise ValueError("mirror mismatch")
                if len(present) < len(line):
                    missing = line[len(present) :]
                    if out.write(missing) != len(missing):
                        raise OSError("short write")
                last, offset = event_id, offset + len(line)
            if out.tell() != max(size, offset):
                raise ValueError("unexpected mirror suffix")
            os.fsync(out.fileno())
        db.execute("UPDATE export_cursor SET last_id=?, file_size=?", (last, offset))
