#!/usr/bin/env python3
"""Read bounded snapshots of offline evidence. No watcher APIs or source locks."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import sys
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

import schema
import store

MAX_LINE = 1024 * 1024
MAX_JSON = 16 * MAX_LINE
BAD_DATA = (ValueError, TypeError, KeyError, OverflowError, RecursionError)


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, '{"error":"invalid arguments; see --help"}\n')


def arguments(argv):
    parser = Parser(description=__doc__, allow_abbrev=False)
    modes = parser.add_mutually_exclusive_group(required=True)
    for name in ("strategy-log", "fleet-dir", "livewatch-dir", "ops-json"):
        modes.add_argument("--" + name, type=Path)
    modes.add_argument("--record-ledger", action="store_true")
    for key in ("firm", "alias", "bot", "build", "reference"):
        parser.add_argument("--" + key, type=schema.label)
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


def next_stamp(stream, size):
    """Date and time of the next line that has them. The read position stays where it was."""
    here, stamp = stream.tell(), None
    while not stamp and stream.tell() < size:
        stamp = schema.stamp(stream.readline(MAX_LINE).decode("utf-8", "replace"))
    stream.seek(here)
    return stamp


def consume_log(stream, size, previous, context, accept, result):
    stamp = None
    prefix = hashlib.sha256()
    offset = 0
    if previous and 0 < previous["last_offset"] <= size:
        end = previous["last_offset"]
        while stream.tell() < end:
            block = stream.read(min(end - stream.tell(), MAX_LINE))
            if not block:
                raise ValueError("short read")
            prefix.update(block)
        if prefix.hexdigest() == previous["prefix_hash"] and block.endswith(b"\n"):
            offset = end
        else:
            stream.seek(0)
            prefix = hashlib.sha256()
    while offset < size:
        raw = stream.readline(min(MAX_LINE + 1, size - offset))
        if not raw or len(raw) > MAX_LINE:
            raise ValueError("invalid line size")
        prefix.update(raw)
        offset += len(raw)
        try:
            line = raw.decode("utf-8-sig").strip()
            if found := schema.stamp(line):
                stamp = found
            elif "live path prepared" in line and (near := next_stamp(stream, size) or stamp):
                # Only the Output window shows this line, without a clock, just before the first dated one.
                line = f"{near} {line}"
            event = schema.parse_line(line, context)
            if event:
                accept(event)
            else:
                result["ignored"] += 1
        except BAD_DATA:
            result["rejected"] += 1
    return prefix.hexdigest()


def ingest_file(db, path, mode, context, result):
    path_hash = store.digest(str(path.absolute()))
    context_hash = store.digest(store.canonical([mode, context]))
    added = duplicates = 0

    def accept(event):
        nonlocal added, duplicates
        if store.insert(db, event):
            added += 1
        else:
            duplicates += 1

    before = result["rejected"]
    with open_source(path) as stream, db:
        info = os.fstat(stream.fileno())
        size = info.st_size
        db.execute("BEGIN IMMEDIATE")
        previous = db.execute(
            "SELECT * FROM ingested_sources WHERE source_path_hash=? AND context_hash=?",
            (path_hash, context_hash),
        ).fetchone()
        if mode == "strategy":
            content_hash = consume_log(stream, size, previous, context, accept, result)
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
        if before == result["rejected"]:
            store.checkpoint(db, path_hash, size, content_hash, context_hash)
    result["inserted"] += added
    result["duplicates"] += duplicates


def main(argv=None):
    os.umask(0o077)
    args = arguments(argv)
    context = {
        "firm": args.firm,
        "alias": args.alias,
        "bot": args.bot,
        "build": args.build,
        "tradingDate": args.trading_date,
    }
    result = dict(files=0, inserted=0, duplicates=0, ignored=0, rejected=0, unchanged=0, errors=0)
    try:
        with closing(store.connect()) as db:
            if args.record_ledger:
                with db:
                    result["inserted"] = int(store.insert(db, ledger(args, context)))
                    result["duplicates"] = 1 - result["inserted"]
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
