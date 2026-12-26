#!/usr/bin/env python3
"""Read bounded snapshots of offline evidence. No watcher APIs or source locks."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import sys
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

import schema
import store

MAX_LINE = 1024 * 1024
MAX_JSON = 16 * MAX_LINE
MAX_SNAPSHOT = 32 * MAX_LINE
BAD_DATA = (ValueError, TypeError, KeyError, OverflowError, RecursionError)
FILL_IDENTITY = ("ts", "tradingDate", "firm", "alias", "bot", "slot", "entrySignal")
FILL_MEASUREMENTS = tuple(sorted(schema.FILL_LATENCY_FIELDS.difference(FILL_IDENTITY)))
PULL_LABEL = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,62}")
PULL_BOT = re.compile(r"Fast(?:Eval|Funded)50K(?:_MFFU)?")


def source_labels(path, *, pull=False, mode=None):
    """Resolve labels for the audit and bar pull. A current map cannot attest archived trades."""
    try:
        lines = Path(path).read_bytes().split(b"\n")
    except OSError:
        return
    for raw in lines:
        if not raw.strip() or raw.lstrip().startswith(b"#"):
            continue
        try:
            row = raw.decode("utf-8").split("\t")
        except UnicodeError:
            continue
        if mode is not None and (len(row) != 5 or row[-1] != mode):
            continue
        if len(row) == 5 and row[-1] in schema.TRADING_MODES:
            row.pop()
        if len(row) != 4 or not all(row):
            continue
        if pull and not (
            PULL_LABEL.fullmatch(row[0]) and row[1] in ("lucid", "boxcar", "mffu", "fundednext")
            and PULL_LABEL.fullmatch(row[2]) and PULL_BOT.fullmatch(row[3])
        ):
            continue
        yield row


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, '{"error":"invalid arguments; see --help"}\n')


def arguments(argv):
    parser = Parser(description=__doc__, allow_abbrev=False)
    modes = parser.add_mutually_exclusive_group(required=True)
    for name in ("strategy-log", "fleet-dir", "livewatch-dir", "ops-json"):
        modes.add_argument("--" + name, type=Path)
    modes.add_argument("--record-ledger", action="store_true")
    modes.add_argument(
        "--backfill-fill-latencies", action="store_true",
        help="Add fill timing evidence from retained snapshots and archives without moving checkpoints.",
    )
    for key in ("firm", "alias", "bot", "build", "reference"):
        parser.add_argument("--" + key, type=schema.label)
    parser.add_argument("--trading-mode", choices=list(schema.TRADING_MODES), default=None)
    parser.add_argument("--trading-date", "--date", type=schema.iso_day)
    parser.add_argument(
        "--status", type=str.lower, choices=["purchase", "pass", "fail", "reset", "payout", "cost"]
    )
    parser.add_argument("--phase", type=str.lower, choices=["eval", "funded"])
    for cost in ("eval-cost", "reset-cost", "vps-cost", "payout"):
        parser.add_argument("--" + cost + "-usd", "--" + cost, type=float, default=0.0)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if args.record_ledger:
        if not all((args.status, args.firm, args.alias, args.trading_date)):
            parser.error("ledger context required")
        if args.status == "payout" and args.payout_usd <= 0:
            parser.error("payout amount required")
        if args.phase and (
            (args.phase == "funded" and args.status in {"pass", "purchase"})
            or (args.phase == "eval" and args.status == "payout")
        ):
            parser.error("invalid phase")
    elif (
        args.status
        or args.phase
        or args.reference
        or any((args.eval_cost_usd, args.reset_cost_usd, args.vps_cost_usd, args.payout_usd))
    ):
        parser.error("ledger only")
    if args.trading_mode and not args.strategy_log:
        parser.error("trading-mode requires strategy-log")
    return args


def ledger(args, context):
    # Calendar noon is unambiguous across DST boundaries. Repeated CLI calls deduplicate.
    phase = args.phase or ("funded" if args.status == "payout" else "eval")
    ts = datetime.fromisoformat(args.trading_date + "T12:00:00").replace(tzinfo=schema.CT)
    return schema.validate(
        {
            **context,
            "event": "prop_ledger",
            "ts": ts.isoformat(),
            "phase": phase,
            "status": args.status,
            "reference": args.reference,
            "evalCostUSD": args.eval_cost_usd,
            "resetCostUSD": args.reset_cost_usd,
            "vpsCostUSD": args.vps_cost_usd,
            "payoutUSD": args.payout_usd,
        }
    )


def files(args):
    if args.strategy_log:
        yield "strategy", args.strategy_log.expanduser()
    elif args.ops_json:
        yield "ops_probe", args.ops_json.expanduser()
    else:
        fleet = args.fleet_dir is not None
        root = (args.fleet_dir if fleet else args.livewatch_dir).expanduser()
        if not root.is_dir():
            raise ValueError("missing input directory")

        # Prefer the summary in a check directory to its component evidence files.
        def fail(error):
            raise error

        for folder, dirs, names in os.walk(root, onerror=fail, followlinks=False):
            dirs.sort()
            if "summary.json" in names:
                yield "fleet" if fleet else "live_watch", Path(folder) / "summary.json"
            elif not fleet:
                for name in sorted(names):
                    if name.endswith(".json") and (
                        Path(folder).name in ("evidence", "checks")
                        or any(
                            word in name.lower()
                            for word in (
                                "evidence",
                                "check",
                                "watch",
                                "health",
                                "snapshot",
                                "status",
                                "result",
                                "summary",
                                "probe",
                            )
                        )
                    ):
                        yield "live_watch", Path(folder) / name


def open_source(path):
    flags = os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW
    fd = os.open(path, flags)
    stream = os.fdopen(fd, "rb")
    if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
        stream.close()
        raise ValueError("regular file required")
    return stream


def snapshot_lines(stream, size):
    if size > MAX_SNAPSHOT:
        raise ValueError("oversized log")
    while stream.tell() < size:
        raw = stream.readline(min(MAX_LINE + 1, size - stream.tell()))
        if not raw or len(raw) > MAX_LINE:
            raise ValueError("invalid line size")
        if raw.endswith(b"\n"):
            yield raw.decode("utf-8-sig")


def _insert_event(db, event, *, known_source=False):
    if event["event"] == "trade_complete" and event.get("tradingMode"):
        from drift_audit import deployment_for_trade

        deployment_id = None if event.get("legacy") else deployment_for_trade(event)
        return store.insert(db, event, deployment_id=deployment_id, known_source=known_source)
    if event["event"] == "exec_timing" and event.get("build") is None:
        fields = ("kind", "ts", "alias", "bot")
        if event["kind"] == "fill_latency":
            fields = ("kind", *FILL_IDENTITY, *FILL_MEASUREMENTS)
        match = " AND ".join(f"{store.snake(k)} IS ?" for k in fields)
        if db.execute(
            f"SELECT 1 FROM exec_timings WHERE build IS NOT NULL AND {match} LIMIT 1",
            [event.get(k) for k in fields],
        ).fetchone():
            return False
    return store.insert(db, event)


def backfill_fill_latencies(db, filters, result):
    # Share audit label resolution, including pull-map aliases and numbered archives.
    from drift_audit import logs

    snapshots = (store.state_dir() / "snapshots").absolute()
    archive = snapshots / "archive"
    if snapshots.is_symlink() or archive.is_symlink():
        raise ValueError("invalid snapshot directory")
    for path, firm, alias, bot, _ in logs(()):
        if path.parent not in (snapshots, archive) or path.suffix != ".log":
            continue
        result["files"] += 1
        try:
            with open_source(path) as stream:
                info = os.fstat(stream.fileno())
                events = schema.extract_fill_latencies(
                    snapshot_lines(stream, info.st_size),
                    context={"firm": firm, "alias": alias, "bot": bot},
                    read_ticks=info.st_mtime_ns // 100,
                    is_archive=path.parent == archive,
                )
            added = duplicates = 0
            with db:
                for event in events:
                    if any(value is not None and event.get(k) != value for k, value in filters.items()):
                        continue
                    if _insert_event(db, event):
                        added += 1
                    else:
                        duplicates += 1
            result["inserted"] += added
            result["duplicates"] += duplicates
        except BAD_DATA + (OSError,):
            result["errors"] += 1


def peek_startup(stream, size, max_lines=30):
    """Look ahead within the same startup block without moving stream.tell().

    Returns (next_ts, saw_header, build, hit_eof_in_startup).
    """
    here = stream.tell()
    next_ts = None
    saw_header = False
    build = None
    saw_post_startup = False
    saw_partial = False
    scanned = 0
    while stream.tell() < size and scanned < max_lines:
        raw = stream.readline(min(MAX_LINE + 1, size - stream.tell()))
        if not raw:
            break
        if not raw.endswith(b"\n"):
            saw_partial = True
            break
        scanned += 1
        line = raw.decode("utf-8", "replace").strip()
        if "live path prepared" in line or "watchdog stopped" in line:
            saw_post_startup = True
            break
        if next_ts is None:
            next_ts = schema.stamp(line)
        if "session close enabled=" in line:
            saw_header = True
        if m := schema.BANNER.search(line):
            build = m[2]
            break
        if saw_header and (
            "dispatch timing ms" in line
            or "exit timing ms" in line
            or "TELEMETRY_V1" in line
            or "submitting " in line
        ):
            saw_post_startup = True
            break
    hit_eof_in_startup = (stream.tell() >= size or saw_partial) and not saw_post_startup and build is None
    stream.seek(here)
    return next_ts, saw_header, build, hit_eof_in_startup, saw_partial


def consume_log(stream, size, previous, context, accept, result):
    stamp = None
    detected_build = None
    after_stop = False
    prefix = hashlib.sha256()
    offset = 0
    if previous and 0 < previous["last_offset"] <= size:
        end = previous["last_offset"]
        buf = b""
        last_block = b""
        while stream.tell() < end:
            block = stream.read(min(end - stream.tell(), MAX_LINE))
            if not block:
                raise ValueError("short read")
            prefix.update(block)
            last_block = block
            buf += block
            while b"\n" in buf:
                raw_ln, buf = buf.split(b"\n", 1)
                ln = raw_ln.decode("utf-8-sig", "replace").strip()
                if found := schema.stamp(ln):
                    stamp = found
                if "watchdog stopped" in ln:
                    after_stop = True
                    detected_build = None
                elif "session close enabled=" in ln:
                    after_stop = False
                    detected_build = None
                elif m := schema.BANNER.search(ln):
                    after_stop = False
                    detected_build = m[2]
        if prefix.hexdigest() == previous["prefix_hash"] and last_block.endswith(b"\n"):
            offset = end
        else:
            stream.seek(0)
            prefix = hashlib.sha256()
            stamp = None
            detected_build = None
            after_stop = False
    start_offset = offset
    while offset < size:
        line_start = offset
        raw = stream.readline(min(MAX_LINE + 1, size - offset))
        if not raw or len(raw) > MAX_LINE:
            raise ValueError("invalid line size")
        line_decoded = raw.decode("utf-8-sig", "replace").strip()
        if not raw.endswith(b"\n") and (
            "cash confirmed" in line_decoded.lower()
            or any(tok in line_decoded for tok in (" order ", " execution ", " closed ", " submitting "))
        ):
            # Unterminated cash confirmation or trade/order timing line at EOF: wait for the trailing newline before parsing.
            stream.seek(line_start)
            break
        if "live path prepared" in line_decoded and not schema.stamp(line_decoded):
            next_ts, saw_header, startup_build, hit_eof_in_startup, saw_partial = peek_startup(stream, size)
            if hit_eof_in_startup and (
                (after_stop and next_ts is None)
                or ((saw_header or saw_partial) and startup_build is None and not context.get("build"))
            ):
                # Unfinished startup at EOF: stop checkpointing before this line so a later append
                # ingests once with the real startup timestamp and banner build.
                stream.seek(line_start)
                break
        prefix.update(raw)
        offset += len(raw)
        try:
            line = raw.decode("utf-8-sig").strip()
            if found := schema.stamp(line):
                stamp = found
            if "watchdog stopped" in line:
                after_stop = True
                detected_build = None
            elif "session close enabled=" in line:
                after_stop = False
                detected_build = None
            elif m := schema.BANNER.search(line):
                after_stop = False
                detected_build = m[2]
            timing_build = context.get("build") or detected_build
            if "live path prepared" in line:
                next_ts, _, startup_build, _, _ = peek_startup(stream, size)
                if not schema.stamp(line):
                    near = next_ts or (None if after_stop else stamp)
                    if near:
                        # Only the Output window shows this line, without a clock, just before the first dated one.
                        line = f"{near} {line}"
                if not context.get("build") and startup_build:
                    timing_build = startup_build
            event = schema.parse_line(line, context, timing_build=timing_build)
            if event:
                accept(event)
            else:
                result["ignored"] += 1
        except BAD_DATA:
            result["rejected"] += 1
    return offset, prefix.hexdigest(), offset > start_offset


def ingest_file(db, path, mode, context, result):
    path_hash = store.digest(str(path.absolute()))
    context_hash = store.digest(store.canonical([mode, context]))
    added = duplicates = 0

    def accept(event):
        nonlocal added, duplicates
        if _insert_event(db, event, known_source=previous is not None):
            added += 1
        else:
            duplicates += 1

    before = result["rejected"]
    with open_source(path) as stream, db:
        info = os.fstat(stream.fileno())
        size = info.st_size
        db.execute("BEGIN IMMEDIATE")
        previous = db.execute(
            "SELECT * FROM ingested_sources WHERE source_path_hash=?", (path_hash,)
        ).fetchone()
        if previous and previous["context_hash"] != context_hash:
            # Adding a source attestation starts at the verified offset. Never replay that prefix
            # under a new mode or allow an already classified source to switch modes in place.
            prior = previous["context_hash"]
            unclassified = {k: v for k, v in context.items() if k != "tradingMode"}
            if mode == "strategy" and context.get("tradingMode"):
                if prior != store.digest(store.canonical([mode, unclassified])):
                    raise ValueError("conflicting source or trading mode")
            else:
                if mode == "strategy" and any(
                    prior == store.digest(store.canonical([mode, {**context, "tradingMode": m}]))
                    for m in schema.TRADING_MODES
                ):
                    raise ValueError("missing source trading mode")
                previous = None
        checkpoint_offset = size
        held_back = []
        if mode == "strategy":
            read_ticks = info.st_mtime_ns // 100
            checkpoint_offset, content_hash, advanced = consume_log(
                stream, size, previous, context, accept, result
            )
            if advanced and checkpoint_offset > 0:
                stream.seek(0)
                text_lines = stream.read(checkpoint_offset).decode("utf-8-sig", "replace").splitlines()
                for fl_event in schema.extract_fill_latencies(
                    text_lines, context=context, read_ticks=read_ticks, pending=held_back
                ):
                    accept(fl_event)
        else:
            if size > MAX_JSON:
                raise ValueError("oversized JSON")
            raw = stream.read(size)
            if len(raw) != size:
                raise ValueError("short read")
            content_hash = hashlib.sha256(raw).hexdigest()
            if previous and previous["prefix_hash"] == content_hash:
                result["unchanged"] += 1
                return
            data = schema.strict_json(raw.decode("utf-8-sig"))
            fallback = datetime.fromtimestamp(info.st_mtime, timezone.utc).isoformat()
            for event in schema.snapshots(data, mode, context, fallback):
                accept(event)
            if not added + duplicates:
                raise ValueError("empty snapshot")
        if before == result["rejected"] and not held_back:
            store.checkpoint(db, path_hash, checkpoint_offset, content_hash, context_hash)
    result["inserted"] += added
    result["duplicates"] += duplicates


def source_context(firm, alias, bot, trading_mode, *, build=None, trading_date=None):
    context = dict(firm=firm, alias=alias, bot=bot, build=build, tradingDate=trading_date)
    if trading_mode is not None:
        context["tradingMode"] = trading_mode
    return context


def main(argv=None):
    os.umask(0o077)
    args = arguments(argv)
    context = source_context(args.firm, args.alias, args.bot, args.trading_mode,
                             build=args.build, trading_date=args.trading_date)
    result = dict(files=0, inserted=0, duplicates=0, ignored=0, rejected=0, unchanged=0, errors=0)
    try:
        with closing(store.connect()) as db:
            if args.record_ledger:
                with db:
                    result["inserted"] = int(store.insert(db, ledger(args, context)))
                    result["duplicates"] = 1 - result["inserted"]
            elif args.backfill_fill_latencies:
                backfill_fill_latencies(db, context, result)
            else:
                for mode, path in files(args):
                    result["files"] += 1
                    try:
                        ingest_file(db, path, mode, context, result)
                    except BAD_DATA + (OSError,):
                        result["errors"] += 1
            store.flush_jsonl(db)
    except Exception:
        # Never echo paths, JSON, remote errors or argparse values into the journal.
        result["errors"] += 1
    result["ok"] = not (result["errors"] or result["rejected"])
    output = schema.sanitize_obj(result)
    print(
        json.dumps(output, sort_keys=True)
        if args.json
        else " ".join(f"{k}={v}" for k, v in output.items())
    )
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
