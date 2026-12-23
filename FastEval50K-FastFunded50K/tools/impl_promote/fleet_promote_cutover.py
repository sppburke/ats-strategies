#!/usr/bin/env python3
"""Retire a passed evaluation and enroll its funded account in the Linux Fleet v2 config.

Every rule is checked by the real fleet_eval.py, first on a private copy and then on the
live files. Any failure leaves, or puts back, the original files.
"""

import argparse
from datetime import datetime, timedelta, timezone
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile

sys.dont_write_bytecode = True  # never leave a cache beside the Fleet code

BOT, BUILD = "FastFunded50K", "v10"
SOURCE_SHA256 = "ecc5af459d41e375535892d09768bad1772f0b726084349f45a28f26892d1586"
ABANDON_ROOM = 300  # fixed in the Windows profile too, both sides hash it
FIRMS = ("lucid", "boxcar", "fundednext")  # MFFU uses different bots
SIZING = {"verified": ("40", "1.00", "0.50"), "observe": ("1", "-1", "-1")}
MAX_DAYS_AHEAD = 14
INSTALLED = Path.home() / ".local/share/ats-fleet/linux/fleet_eval.py"
REPO_COPY = Path(__file__).resolve().parent.parent / "impl_fleet/linux/fleet_eval.py"


class Refused(Exception):
    pass


def require(ok, reason):
    if not ok:
        raise Refused(reason)


def utcnow():
    return datetime.now(timezone.utc)


def reason(exc):
    """Paths and values can be private. Fleet's own codes and OS error names are not."""
    code = str(exc) if type(exc).__name__ == "Invalid" else getattr(exc, "strerror", None)
    return code or type(exc).__name__


def load_fleet(path):
    require(path.is_file(), "fleet_eval.py not found, pass --fleet-eval")
    spec = importlib.util.spec_from_file_location("fleet_eval", path)
    fleet = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fleet)
    require(fleet.SOURCES.get(BOT) == (BUILD, SOURCE_SHA256), f"fleet_eval.py does not pin {BOT} {BUILD}")
    return fleet


def write(path, data, scratch):
    """Atomic 0600 replacement. Temporary files stay out of fleet.d, whose listing Fleet checks."""
    fd, tmp = tempfile.mkstemp(dir=scratch, prefix=".promote-")
    try:
        with os.fdopen(fd, "wb") as out:
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)
    sync(path.parent)


def sync(folder):
    fd = os.open(folder, os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def apply(changes, root):
    """Write new files first and delete last, so an interrupted run fails the next Fleet pass."""
    for path, data in sorted(changes.items(), key=lambda item: item[1] is None):
        if data is None:
            (root / path).unlink(missing_ok=True)
            sync((root / path).parent)
        else:
            write(root / path, data, root)


def restore(originals, root):
    """Put back every file that changed. No failed step may strand the others."""
    complete = True
    for path, data in originals.items():
        target = root / path
        try:
            if (target.read_bytes() if target.exists() else None) != data:
                apply({path: data}, root)
        except OSError:
            complete = False
    return complete


def cached_binding(fleet, state, alias):
    """Binding of the alias's saved cursor, or None if no healthy pass ever saved one."""
    index = state / "enrollments.json"
    if not index.exists():
        return None
    saved = fleet.decode(fleet.read(index))
    return saved.get("accounts", saved).get(alias, {}).get("binding")


def prove(fleet, root, state):
    """Run Fleet's own roster and history checks. The history check creates folders, so give it a copy."""
    profiles, _, revision, retired = fleet.load_roster(root)
    if state is not None:
        with tempfile.TemporaryDirectory(prefix="fleet-promote-") as tmp:
            # The checks folder must exist in the copy, but its evidence is large and not read here.
            skip = lambda folder, names: names if Path(folder) == state / "checks" else ()
            copy = shutil.copytree(fleet.private(state, True), Path(tmp) / "state", symlinks=True, ignore=skip)
            fleet.prior_states(copy, profiles, revision, retired)


def check_date(fleet, text, shortened):
    try:
        first = fleet.day(text)
    except ValueError:
        raise Refused("--trade-date must be YYYY-MM-DD") from None
    # During the 16:00 break the day that just closed can no longer be the first funded date.
    earliest = fleet.trading_day(utcnow() + timedelta(hours=1))
    require(first >= earliest, f"--trade-date {first} is before the next session, {earliest}")
    require(first <= earliest + timedelta(days=MAX_DAYS_AHEAD), f"--trade-date {first} is too far ahead")
    require(first.weekday() < 5 and first not in shortened, f"--trade-date {first} is a weekend or shortened date")
    return first


def plan(fleet, args, root):
    """Return the file changes as {relative path: bytes, or None to delete}, plus a summary."""
    try:
        profiles, shortened, _, retired = fleet.load_roster(root)
    except (fleet.Invalid, OSError, ValueError) as exc:
        raise Refused(f"the current config fails its own Fleet checks: {reason(exc)}") from None
    names = [re.fullmatch(fleet.ALIAS, a) for a in (args.eval_alias, args.funded_alias)]
    require(all(names) and names[0][2] == "e" and names[1][2] == "f", "aliases must look like lucid_e1 and lucid_f1")
    require(
        names[0][1] == names[1][1] and names[0][1] in FIRMS,
        "aliases must share one supported firm: " + ", ".join(FIRMS),
    )
    require(args.eval_alias not in retired, f"{args.eval_alias} is already retired")
    require(args.eval_alias in profiles, f"{args.eval_alias} is not enrolled")
    require(args.funded_alias not in profiles, f"{args.funded_alias} is already enrolled")

    old = profiles[args.eval_alias]
    binding, host = args.funded_binding, old["host"]
    require(re.fullmatch(r"[a-f0-9]{32}", binding), "--funded-binding must be 32 lowercase hex characters")
    require(binding != old["binding"], "--funded-binding is the evaluation's own binding")
    require(binding not in retired.values(), "--funded-binding belongs to a retired account")
    require(binding not in {c["binding"] for c in profiles.values()}, "--funded-binding is already in use")
    require(
        args.new_revision == old["revision"] + 1,
        f"--new-revision must be {old['revision'] + 1}, one above the {host} revision here",
    )
    require(re.fullmatch(fleet.HASH, args.dll_sha256), "--dll-sha256 must be 64 lowercase hex characters")
    for name in ("disk_mvid", "loaded_mvid"):
        require(re.fullmatch(fleet.GUID, getattr(args, name)), f"--{name.replace('_', '-')} must be a lowercase GUID")
    first = check_date(fleet, args.trade_date, shortened)

    size, fee, cash = (
        given or default
        for given, default in zip((args.max_micros, args.verified_fee, args.cash_only_entry), SIZING[args.stage])
    )
    host_pins = dict(
        REVISION=str(args.new_revision),
        LIVE_EXPECTED_DLL_SHA256=args.dll_sha256,
        LIVE_EXPECTED_MVID=args.loaded_mvid,
        DISK_MVID=args.disk_mvid,
    )
    env = fleet.parse_env(root / "fleet.d" / f"{args.eval_alias}.env")
    env.update(
        host_pins,
        BOT=BOT,
        BINDING=binding,
        STAGE=args.stage,
        STAGE2_REOPEN_CT="",
        LIVE_EXPECTED_BUILD=BUILD,
        LIVE_EXPECTED_SOURCE_SHA256=SOURCE_SHA256,
        LIVE_EXPECTED_MAX_MICROS=size,
        LIVE_EXPECTED_VERIFIED_FEE=fee,
        CASH_ONLY_ENTRY_PER_MICRO=cash,
        LIVE_EXPECTED_ABANDON_ROOM=str(ABANDON_ROOM),
    )
    enrollment = dict(
        host=host,
        binding=binding,
        history=dict(tradeDate=first.isoformat(), peakEodEquity=50000, previousProfit=0, cycleNet=0, bestDay=0),
    )
    try:
        fleet.config(args.funded_alias, enrollment, env)
    except (fleet.Invalid, ValueError, ArithmeticError):
        raise Refused(
            f"Fleet rejects stage={args.stage} with max micros {size}, round turn {fee}, entry debit {cash}"
        ) from None

    registry = fleet.decode(fleet.read(root / "fleet.json"))
    registry["accounts"] = {
        args.funded_alias if a == args.eval_alias else a: enrollment if a == args.eval_alias else row
        for a, row in registry["accounts"].items()
    }
    # Fleet rejects a retired entry for an evaluation that never saved a cursor.
    retire = args.state_dir is None or cached_binding(fleet, args.state_dir, args.eval_alias) is not None
    if retire:
        registry.setdefault("retired", {})[args.eval_alias] = old["binding"]

    changes = {
        f"fleet.d/{args.funded_alias}.env": "".join(f"{k}={env[k]}\n" for k in fleet.ENV_KEYS).encode(),
        f"fleet.d/{args.eval_alias}.env": None,
        "fleet.json": (json.dumps(registry, indent=2) + "\n").encode(),
    }
    # All aliases on a host share one DLL and one revision.
    siblings = sorted(a for a, c in profiles.items() if c["host"] == host and a != args.eval_alias)
    for a in siblings:
        path = f"fleet.d/{a}.env"
        text = fleet.read(root / path).decode()
        for key, value in host_pins.items():
            text = re.sub(rf"^{key}=.*$", f"{key}={value}", text, flags=re.M)
        changes[path] = text.encode()

    summary = [
        f"HOST={host} revision {old['revision']} -> {args.new_revision}",
        f"RETIRE={args.eval_alias} binding {old['binding']}",
        f"RETIRED_ENTRY={'added' if retire else 'omitted, this evaluation has no saved cursor to authorize'}",
        f"ENROLL={args.funded_alias} {BOT} {BUILD} binding {binding}",
        f"PROFILE=stage {args.stage}, max micros {size}, round turn {fee}, entry debit {cash}",
        f"FIRST_FUNDED_DATE={first}",
        f"SAME_HOST_UPDATED={','.join(siblings) or 'none'}",
    ]
    return changes, summary


def promote(args):
    fleet = load_fleet(args.fleet_eval)
    root = args.config_dir
    require(root.is_dir(), "--config-dir not found")
    # A mistyped path would look like a Fleet that never ran, and hide a cursor that needs retiring.
    require(
        args.state_dir is None or args.state_dir.is_dir(),
        "--state-dir not found. If Fleet has never run here, create it first with mkdir -m 700",
    )
    lock = os.open(root, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)  # the same lock a Fleet pass holds
        except BlockingIOError:
            print("BUSY: a Fleet pass owns the config lock, retry in a minute", file=sys.stderr)
            return 75

        changes, summary = plan(fleet, args, root)
        originals = {p: fleet.read(root / p) if (root / p).exists() else None for p in changes}
        with tempfile.TemporaryDirectory(prefix="fleet-promote-") as tmp:
            trial = Path(tmp) / "config"
            trial.mkdir(mode=0o700)
            shutil.copy2(root / "fleet.json", trial)
            shutil.copytree(root / "fleet.d", trial / "fleet.d")
            apply(changes, trial)
            try:
                prove(fleet, trial, args.state_dir)
            except (fleet.Invalid, OSError, ValueError) as exc:
                raise Refused(f"Fleet rejects the new config: {reason(exc)}") from None

        digest = hashlib.sha256(args.fleet_eval.read_bytes()).hexdigest()
        print("\n".join(summary + [f"PROVED_BY={args.fleet_eval} sha256 {digest[:16]}"]))
        if args.state_dir is None:
            print("NOT_PROVED=saved cursor history, pass --state-dir to include it")
        if args.dry_run:
            print("RESULT=DRY_RUN_OK, nothing changed")
            return 0

        backup = root / "promote_backups" / f"{utcnow():%Y%m%dT%H%M%S%fZ}-{args.eval_alias}"
        (backup / "fleet.d").mkdir(mode=0o700, parents=True)
        for path, data in originals.items():
            if data is not None:
                write(backup / path, data, backup)
        try:
            apply(changes, root)
            prove(fleet, root, args.state_dir)
        except BaseException:
            if restore(originals, root):
                print("ROLLED_BACK=original config restored", file=sys.stderr)
            else:
                print(f"ROLLBACK_INCOMPLETE=restore by hand from {backup}", file=sys.stderr)
            raise
        print(f"BACKUP={backup}")
        print("RESULT=APPLIED, config and history pass every Fleet check" if args.state_dir else "RESULT=APPLIED")
        return 0
    finally:
        os.close(lock)


def parse(argv):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--config-dir", type=Path, default=Path.home() / ".config/live_watch")
    p.add_argument("--state-dir", type=Path, help="Fleet state root, usually ~/.local/state/live_watch_fleet")
    p.add_argument("--fleet-eval", type=Path, default=INSTALLED if INSTALLED.is_file() else REPO_COPY)
    p.add_argument("--eval-alias", required=True)
    p.add_argument("--funded-alias", required=True)
    p.add_argument("--funded-binding", required=True, help="fundedBinding from the Windows handoff")
    p.add_argument("--new-revision", required=True, type=int, help="newHostRevision from the Windows handoff")
    p.add_argument("--trade-date", required=True, metavar="YYYY-MM-DD", help="first funded trading date")
    p.add_argument("--dll-sha256", required=True)
    p.add_argument("--disk-mvid", required=True)
    p.add_argument("--loaded-mvid", required=True, help="from -PinLoadedMvid, once the funded row is running")
    p.add_argument("--stage", choices=SIZING, default="verified")
    p.add_argument("--max-micros", help="default 40, or 1 for observe")
    p.add_argument("--verified-fee", help="default 1.00, or -1 for observe")
    p.add_argument("--cash-only-entry", help="default 0.50, or -1 for observe")
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--apply", action="store_true")
    return p.parse_args(argv)


def main(argv=None):
    os.umask(0o077)
    args = parse(argv)
    try:
        return promote(args)
    except Refused as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
    except Exception as exc:
        print(f"FAILED: {reason(exc)}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
