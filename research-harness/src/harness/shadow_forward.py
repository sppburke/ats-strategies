"""Private host-only preregistered LucidPro $50K shadow forward-test tracker.

Reads canonical private telemetry bars and cumulative drift audits under <state_root>
(default ~/.local/state/ats_telemetry/, kernel-masked from all research sandboxes) and
writes locked, SHA-256 hash-chained ledgers with atomic sibling .head.json tip receipts.
Carries zero trading, live-mutation, or deployment authority.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import date, datetime, time, timedelta, timezone
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
from typing import Any

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from . import data, fleet_sim, instruments, lucid_bridge, signals, stats, studies, tbbo

DEFAULT_STATE_ROOT = Path.home() / ".local" / "state" / "ats_telemetry"
LEDGER_SUBDIR = "shadow_forward"
BARS_RELPATH = Path("bars") / "MNQ_live_1m.parquet"
DRIFT_RELPATH = Path("drift_cumulative.json")
STUDY_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

HORIZON_SESSIONS = 252
INTERIM_SESSIONS = 126
MIN_QUALIFIED_SIGNALS = 30
WARMUP_VORB_MIN_SESSIONS = 120
WARMUP_YARDSTICK_MIN_SESSIONS = 20
OUTLAY_TOLERANCE = 0.005
TERMINAL_STATUSES = frozenset(("PASSED", "FAILED", "INSUFFICIENT_EVIDENCE"))

LUCID_STANDARD_FEE = float(lucid_bridge.LUCID_STANDARD_FEE)
LUCID_LIST_FEE = float(lucid_bridge.LUCID_LIST_STRESS_FEE)

SCENARIO_SPECS: tuple[tuple[str, dict[str, float]], ...] = (
    ("base", {"eval_fee": LUCID_STANDARD_FEE, "rt_fee": 1.0, "slip_ticks": 0.0, "outlay_cap": 2500.0}),
    ("all_in_3.30", {"eval_fee": LUCID_STANDARD_FEE, "rt_fee": 3.3, "slip_ticks": 0.0, "outlay_cap": 2500.0}),
    ("track2_2tick", {"eval_fee": LUCID_STANDARD_FEE, "rt_fee": 1.0, "slip_ticks": 2.0, "outlay_cap": 2500.0}),
    ("track2_4tick", {"eval_fee": LUCID_STANDARD_FEE, "rt_fee": 1.0, "slip_ticks": 4.0, "outlay_cap": 2500.0}),
    ("list_223", {"eval_fee": LUCID_LIST_FEE, "rt_fee": 1.0, "slip_ticks": 0.0, "outlay_cap": 5000.0}),
)


def _utc_now() -> datetime:
    """Real host UTC clock; patched strictly in-process by unit tests (never exposed on CLI)."""
    return datetime.now(timezone.utc)


def _validate_study_id(study_id: str) -> str:
    if not isinstance(study_id, str) or not STUDY_ID_RE.fullmatch(study_id):
        raise ValueError(f"Invalid study_id: {study_id!r}")
    return study_id


def _validate_iso_date(value: str, label: str) -> str:
    if not isinstance(value, str) or not DATE_RE.fullmatch(value):
        raise ValueError(f"Invalid {label}: {value!r}")
    date.fromisoformat(value)
    return value


def _repo_root() -> Path:
    return data.ROOT.parent.resolve()


def _forbidden_roots() -> tuple[Path, ...]:
    roots = [
        _repo_root(),
        data.ROOT.resolve(),
        data.STATE_ROOT.resolve(),
        data.BACKTESTS_ROOT.resolve(),
        data.MARKET_DATA_ROOT.resolve(),
        data.MARKET_DATA_HUB.resolve(),
    ]
    unique: list[Path] = []
    for root in roots:
        if root not in unique:
            unique.append(root)
    return tuple(unique)


def _check_not_research_path(resolved: Path, label: str) -> None:
    if "2026-08-01" in str(resolved):
        raise ValueError(f"{label} references holdout date boundary: {resolved}")
    nt_backadj = data.NT_BACKADJ.resolve()
    if resolved == nt_backadj:
        raise ValueError(f"{label} cannot reference research parity bars: {resolved}")
    for root in _forbidden_roots():
        if resolved == root or resolved.is_relative_to(root):
            raise ValueError(f"{label} must stay outside repository and harness research state: {resolved}")


def _resolve_state_root(state_root: str | Path | None) -> Path:
    base = Path(DEFAULT_STATE_ROOT if state_root is None else state_root).expanduser()
    resolved = base.resolve()
    _check_not_research_path(resolved, "state_root")
    return resolved


def _resolve_contained_path(state_root: Path, relpath: Path, label: str) -> Path:
    candidate = state_root / relpath
    resolved = candidate.resolve()
    if not resolved.is_relative_to(state_root):
        raise ValueError(f"{label} escapes state_root via symlink or traversal: {candidate}")
    _check_not_research_path(resolved, label)
    return resolved


def _validate_contained_output_dir(state_root: Path, *, create: bool) -> Path:
    folder = state_root / LEDGER_SUBDIR
    if folder.is_symlink():
        raise ValueError(f"Output directory cannot be a symlink: {folder}")
    resolved = folder.resolve()
    if not resolved.is_relative_to(state_root):
        raise ValueError(f"Output directory escapes state_root: {folder}")
    _check_not_research_path(resolved, "shadow_forward_dir")
    if create:
        if folder.exists() and not folder.is_dir():
            raise ValueError(f"Output path exists and is not a directory: {folder}")
        folder.mkdir(mode=0o700, parents=False, exist_ok=True)
        if folder.is_symlink() or folder.resolve() != resolved:
            raise ValueError(f"Output directory changed unexpectedly during creation: {folder}")
        os.chmod(folder, 0o700)
    return folder


def _validate_output_file(state_root: Path, folder: Path, path: Path, label: str) -> Path:
    if path.is_symlink():
        raise ValueError(f"{label} cannot be a symlink: {path}")
    resolved = path.resolve()
    folder_resolved = folder.resolve()
    if not resolved.is_relative_to(folder_resolved) or not resolved.is_relative_to(state_root):
        raise ValueError(f"{label} escapes private shadow_forward directory: {path}")
    _check_not_research_path(resolved, label)
    return path


def _ledger_paths(state_root: Path, study_id: str, *, create_dir: bool = False) -> tuple[Path, Path, Path, Path]:
    sid = _validate_study_id(study_id)
    folder = _validate_contained_output_dir(state_root, create=create_dir)
    lock_path = _validate_output_file(state_root, folder, folder / f"{sid}.lock", "lock_file")
    ledger_path = _validate_output_file(state_root, folder, folder / f"{sid}.jsonl", "ledger_file")
    head_path = _validate_output_file(state_root, folder, folder / f"{sid}.head.json", "head_receipt")
    return folder, lock_path, ledger_path, head_path


@contextmanager
def _study_lock(state_root: Path, study_id: str):
    _, lock_path, _, _ = _ledger_paths(state_root, study_id, create_dir=True)
    flags = os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(lock_path, flags, 0o600)
    os.fchmod(fd, 0o600)
    with os.fdopen(fd, "a+b") as lock_file:
        fcntl.flock(lock_file, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lock_file, fcntl.LOCK_UN)


def _atomic_write_json_private(path: Path, payload: dict[str, Any]) -> None:
    if path.is_symlink():
        raise ValueError(f"Refusing to write private JSON to symlink: {path}")
    raw = (json.dumps(payload, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    tmp = path.with_suffix(f"{path.suffix}.tmp.{os.getpid()}.{secrets.token_hex(6)}")
    flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(tmp, flags, 0o600)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp, 0o600)
        os.replace(tmp, path)
    except Exception:
        if tmp.exists():
            tmp.unlink()
        raise


def _append_ledger_row(ledger_path: Path, rows: list[dict[str, Any]], fields: dict[str, Any]) -> dict[str, Any]:
    if ledger_path.is_symlink():
        raise ValueError(f"Refusing to append to symlinked ledger: {ledger_path}")
    row: dict[str, Any] = {
        "seq": len(rows),
        "utc": _utc_now().isoformat(timespec="seconds"),
        **fields,
        "prev_hash": rows[-1]["entry_hash"] if rows else "0" * 64,
    }
    row = json.loads(json.dumps(row, sort_keys=True, allow_nan=False))
    row["entry_hash"] = stats._hash(row)
    line = (json.dumps(row, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    flags = os.O_CREAT | os.O_RDWR | os.O_APPEND | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(ledger_path, flags, 0o600)
    os.fchmod(fd, 0o600)
    with os.fdopen(fd, "a+b", buffering=0) as handle:
        end = handle.seek(0, os.SEEK_END)
        if handle.write(line) != len(line):
            handle.truncate(end)
            os.fsync(handle.fileno())
            raise OSError("shadow_forward ledger write truncated and rolled back")
        os.fsync(handle.fileno())
    return row


def _head_receipt(study_id: str, prereg_sha256: str, tip: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema": "shadow_forward.head.v1",
        "study_id": study_id,
        "prereg_sha256": prereg_sha256,
        "seq": tip["seq"],
        "event": tip["event"],
        "status": tip["status"],
        "as_of_date": tip.get("as_of_date"),
        "last_accepted_as_of_date": tip.get("last_accepted_as_of_date"),
        "entry_hash": tip["entry_hash"],
    }


def _append_and_commit_head(
    ledger_path: Path,
    head_path: Path,
    rows: list[dict[str, Any]],
    fields: dict[str, Any],
    *,
    study_id: str,
    prereg_sha256: str,
) -> dict[str, Any]:
    """Append one chained row and atomically replace .head.json, rolling back the row on receipt failure."""
    existed = ledger_path.exists()
    prev_size = ledger_path.stat().st_size if existed else 0
    row = _append_ledger_row(ledger_path, rows, fields)
    try:
        _atomic_write_json_private(head_path, _head_receipt(study_id, prereg_sha256, row))
    except Exception:
        if existed:
            with open(ledger_path, "r+b", buffering=0) as handle:
                handle.truncate(prev_size)
                os.fsync(handle.fileno())
        elif ledger_path.exists():
            ledger_path.unlink()
        raise
    return row


def _clean_code_version() -> str:
    ver = studies.code_version()
    if ver.endswith("+uncommitted"):
        raise ValueError(f"Repository has uncommitted harness/config/pack changes: {ver}")
    return ver


def _policy_to_dict(policy: fleet_sim.FleetPolicy) -> dict[str, Any]:
    out = {}
    for key, val in policy._asdict().items():
        if key in ("max_fills_per_day", "fill_sleeves") and not policy.max_fills_per_day:
            continue
        if isinstance(val, np.ndarray):
            out[key] = [float(x) for x in val.tolist()]
        elif isinstance(val, (np.floating, float)):
            out[key] = float(val)
        elif isinstance(val, (np.integer, int)) and not isinstance(val, bool):
            out[key] = int(val)
        else:
            out[key] = val
    return out


def _policy_from_dict(doc: dict[str, Any]) -> fleet_sim.FleetPolicy:
    fields = dict(doc)
    if "fill_sleeves" in fields:
        fields["fill_sleeves"] = tuple(fields["fill_sleeves"])
    reserves = np.array(fields["reserves_5"], dtype=np.float64)
    reserves.flags.writeable = False
    fields["reserves_5"] = reserves
    return fleet_sim.FleetPolicy(**fields)


def _load_reservation_overrides(res_path: str | Path, arm: str) -> tuple[dict[str, Any], dict[str, str]]:
    """Load policy-only overrides from a git-tracked, clean Phase-1 LucidPro MNQ reservation JSON."""
    if not arm:
        raise ValueError("--arm is required with --reservation-file")
    packs_root = (data.ROOT / "packs").resolve()
    resolved = Path(res_path).expanduser().resolve()
    if not resolved.is_file() or not resolved.is_relative_to(packs_root):
        raise ValueError(f"Reservation file must be an existing file under research-harness/packs/: {resolved}")

    repo = _repo_root()
    rel = str(resolved.relative_to(repo))
    tracked = subprocess.run(
        ["git", "-C", str(repo), "ls-files", "--error-unmatch", "--", rel],
        capture_output=True,
        text=True,
    )
    if tracked.returncode != 0:
        raise ValueError(f"Reservation file is not git-tracked: {rel}")
    dirty = subprocess.run(
        ["git", "-C", str(repo), "status", "--porcelain", "--", rel],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    if dirty:
        raise ValueError(f"Reservation file has uncommitted modifications: {rel}")

    raw_bytes = resolved.read_bytes()
    payload = json.loads(raw_bytes.decode("utf-8"))
    if not isinstance(payload, dict) or not isinstance(payload.get("arm_policies"), dict):
        raise ValueError(f"Reservation file missing arm_policies mapping: {rel}")
    if arm not in payload["arm_policies"]:
        raise ValueError(f"Arm {arm!r} not found in reservation arm_policies: {sorted(payload['arm_policies'])}")
    # Refuse non-empty param_grid entries on reservation import so signal-altering arms cannot be treated as policy-only;
    # policy-only controls from mixed-arm reservations can still be passed explicitly via --candidate-policy-json.
    param_grid = payload.get("param_grid")
    if isinstance(param_grid, dict) and arm in param_grid and param_grid[arm]:
        raise ValueError(f"Arm {arm!r} has non-empty signal parameters; shadow_forward supports policy-only candidates")
    fixed = payload.get("fixed")
    if isinstance(fixed, dict):
        if fixed.get("firm") not in (None, "lucidpro_50k_dll_off"):
            raise ValueError(f"Unsupported firm in reservation: {fixed.get('firm')!r}")
        if fixed.get("symbol") not in (None, "MNQ"):
            raise ValueError(f"Unsupported symbol in reservation: {fixed.get('symbol')!r}")
        if fixed.get("generic_events") not in (None, 0):
            raise ValueError("shadow_forward supports signal-identical (generic_events=0) policies only")
    meta = {
        "source": "reservation_file",
        "reservation_file": rel,
        "arm": arm,
        "reservation_sha256": hashlib.sha256(raw_bytes).hexdigest(),
    }
    return dict(payload["arm_policies"][arm]), meta


def _resolve_candidate_policy(
    *,
    candidate_policy_json: str | None = None,
    reservation_file: str | Path | None = None,
    arm: str | None = None,
) -> tuple[fleet_sim.FleetPolicy, fleet_sim.FleetPolicy, dict[str, Any], dict[str, Any]]:
    has_json = candidate_policy_json is not None
    has_res = reservation_file is not None
    if has_json == has_res:
        raise ValueError("Supply exactly one of --candidate-policy-json or --reservation-file (with --arm)")
    if has_json:
        if arm is not None:
            raise ValueError("--arm cannot be combined with --candidate-policy-json")
        raw = json.loads(candidate_policy_json)
        if not isinstance(raw, dict):
            raise ValueError("--candidate-policy-json must decode to a JSON object")
        overrides, source_meta = raw, {"source": "candidate_policy_json"}
    else:
        overrides, source_meta = _load_reservation_overrides(reservation_file, arm or "")

    incumbent = lucid_bridge.lucid_phase1_policy()
    resolved_policies, resolved_dicts = lucid_bridge.resolve_arm_policies(
        {"candidate": {}},
        arm_policies={"candidate": overrides},
    )
    candidate = resolved_policies["candidate"]
    if _policy_to_dict(candidate) == _policy_to_dict(incumbent):
        raise ValueError("Candidate policy does not differ materially from the unmodified LucidPro v48/v9 incumbent")
    return incumbent, candidate, resolved_dicts["candidate"], source_meta


def _calendar_and_sha256() -> tuple[instruments.CalendarSpec, str]:
    cal_path = instruments.CONFIG_ROOT / "calendars" / "cme_equity_index.json"
    cal = instruments.load_calendar(cal_path)
    return cal, hashlib.sha256(cal_path.read_bytes()).hexdigest()


def _session_open_utc(trading_date: str) -> datetime:
    d = date.fromisoformat(trading_date)
    open_ct = datetime.combine(d - timedelta(days=1), time(17, 0), tzinfo=data.CHICAGO)
    return open_ct.astimezone(timezone.utc)


def _expected_bar_end_ct(trading_date: str, session_end_min: int) -> datetime:
    # CME minute `m` is wall-clock minutes after the prior evening's 17:00 CT open (m=1380 -> 16:00 CT).
    wall = datetime.fromisoformat(trading_date) + timedelta(minutes=int(session_end_min) - 420)
    return wall.replace(tzinfo=data.CHICAGO)


def _eligible_calendar_sessions(cal: instruments.CalendarSpec, start_date: str) -> list[str]:
    _validate_iso_date(start_date, "start_date")
    if not (cal.first_date <= start_date <= cal.last_date):
        raise ValueError(f"start_date {start_date} is outside cme_equity_index ({cal.first_date}..{cal.last_date})")
    start_d = date.fromisoformat(start_date)
    if start_d.weekday() >= 5 or start_date in cal.full_holidays:
        raise ValueError(f"start_date {start_date} is not an eligible CME equity-index trading session")
    end_d = date.fromisoformat(cal.last_date)
    out: list[str] = []
    cur = start_d
    while cur <= end_d:
        ds = cur.isoformat()
        if cur.weekday() < 5 and ds not in cal.full_holidays:
            out.append(ds)
        cur += timedelta(days=1)
    return out


def _canonical_prereg_payload(
    *,
    code_version: str,
    calendar_sha256: str,
    incumbent: fleet_sim.FleetPolicy,
    candidate: fleet_sim.FleetPolicy,
    start_date: str,
) -> dict[str, Any]:
    return {
        "schema": "shadow_forward.prereg.v1",
        "firm": "lucidpro_50k_dll_off",
        "symbol": "MNQ",
        "code_version": code_version,
        "calendar_name": "cme_equity_index",
        "calendar_sha256": calendar_sha256,
        "incumbent_policy": _policy_to_dict(incumbent),
        "candidate_policy": _policy_to_dict(candidate),
        "start_date": start_date,
        "horizon": HORIZON_SESSIONS,
        "interim_sessions": INTERIM_SESSIONS,
        "min_signals": MIN_QUALIFIED_SIGNALS,
        "scenarios": [{"name": name, **cfg} for name, cfg in SCENARIO_SPECS],
    }


def _compute_prereg_sha256(payload: dict[str, Any]) -> str:
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    ).hexdigest()


def register_study(
    *,
    study_id: str,
    start_date: str,
    candidate_policy_json: str | None = None,
    reservation_file: str | Path | None = None,
    arm: str | None = None,
    state_root: str | Path | None = None,
    now_utc: datetime | None = None,
) -> dict[str, Any]:
    """Prospectively preregister one signal-identical five-slot LucidPro candidate before start_date opens."""
    sid = _validate_study_id(study_id)
    _validate_iso_date(start_date, "start_date")
    root = _resolve_state_root(state_root)
    cal, cal_sha = _calendar_and_sha256()
    eligible = _eligible_calendar_sessions(cal, start_date)
    if len(eligible) < HORIZON_SESSIONS:
        raise ValueError(
            f"start_date {start_date} leaves only {len(eligible)} eligible calendar sessions through {cal.last_date} "
            f"(need >= {HORIZON_SESSIONS})"
        )

    code_ver = _clean_code_version()
    incumbent, candidate, resolved_overrides, source_meta = _resolve_candidate_policy(
        candidate_policy_json=candidate_policy_json,
        reservation_file=reservation_file,
        arm=arm,
    )

    with _study_lock(root, sid):
        _, _, ledger_path, head_path = _ledger_paths(root, sid)
        if ledger_path.exists() or head_path.exists():
            raise ValueError(f"Shadow forward-test study already exists: {sid}")
        clock_now = _utc_now() if now_utc is None else now_utc.astimezone(timezone.utc)
        open_utc = _session_open_utc(start_date)
        if not (clock_now < open_utc):
            raise ValueError(
                f"Prospective registration refused: now_utc ({clock_now.isoformat()}) is not strictly before "
                f"{start_date} session open ({open_utc.isoformat()})"
            )

        prereg_payload = _canonical_prereg_payload(
            code_version=code_ver,
            calendar_sha256=cal_sha,
            incumbent=incumbent,
            candidate=candidate,
            start_date=start_date,
        )
        prereg_sha = _compute_prereg_sha256(prereg_payload)
        return _append_and_commit_head(
            ledger_path,
            head_path,
            [],
            {
                "event": "PREREGISTER",
                "status": "PREREGISTERED",
                "study_id": sid,
                "prereg_sha256": prereg_sha,
                "prereg": prereg_payload,
                "candidate_overrides": resolved_overrides,
                "candidate_source": source_meta,
                "open_utc": open_utc.isoformat(timespec="seconds"),
                "as_of_date": None,
                "last_accepted_as_of_date": None,
                "last_accepted_bars_prefix_sha256": None,
                "last_accepted_drift_prefix_sha256": None,
                "n_forward_sessions": 0,
                "forward_signals_verified": 0,
                "trading_mode": "unknown_from_masked_audit",
            },
            study_id=sid,
            prereg_sha256=prereg_sha,
        )


def _verify_loaded_study(root: Path, study_id: str) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    sid = _validate_study_id(study_id)
    _, _, ledger_path, head_path = _ledger_paths(root, sid)
    if not ledger_path.is_file():
        raise ValueError(f"Shadow forward-test ledger not found: {ledger_path}")
    if not head_path.is_file():
        raise ValueError(f"Shadow forward-test head receipt missing: {head_path}")

    rows = stats._verified_rows(ledger_path.read_bytes())
    if not rows or rows[0].get("event") != "PREREGISTER":
        raise ValueError("Shadow forward-test ledger missing PREREGISTER genesis row")

    genesis = rows[0]
    if genesis.get("study_id") != sid:
        raise ValueError(f"Ledger study_id {genesis.get('study_id')!r} != requested {sid!r}")
    prereg = genesis.get("prereg")
    if not isinstance(prereg, dict):
        raise ValueError("Ledger genesis missing prereg payload")
    expected_prereg_sha = _compute_prereg_sha256(prereg)
    if genesis.get("prereg_sha256") != expected_prereg_sha:
        raise ValueError("Ledger genesis prereg_sha256 mismatch")

    current_code = _clean_code_version()
    if prereg.get("code_version") != current_code:
        raise ValueError(
            f"Code version drift: study registered at {prereg.get('code_version')!r}, current is {current_code!r}"
        )
    _, current_cal_sha = _calendar_and_sha256()
    if prereg.get("calendar_sha256") != current_cal_sha:
        raise ValueError("Calendar cme_equity_index.json changed since study preregistration")

    prev_accepted: str | None = None
    for row in rows[1:]:
        acc = row.get("last_accepted_as_of_date")
        if prev_accepted is not None:
            if acc is None or acc < prev_accepted:
                raise ValueError(f"Non-monotonic accepted date at seq {row['seq']}: {acc!r} < {prev_accepted!r}")
        if acc is not None:
            prev_accepted = acc

    receipt = json.loads(head_path.read_text(encoding="utf-8"))
    tip = rows[-1]
    expected_receipt = _head_receipt(sid, expected_prereg_sha, tip)
    if receipt != expected_receipt:
        raise ValueError("Head receipt does not match verified ledger tip (possible tail truncation or tamper)")
    return rows, receipt


def _load_bounded_bars(bars_path: Path, cal: instruments.CalendarSpec) -> tuple[data.BarGrid, str | None]:
    bars = pq.read_table(bars_path, columns=["time", *data.OHLCV]).to_pandas()
    if bars.empty:
        raise ValueError(f"Live bars parquet is empty: {bars_path}")
    if bars["time"].dtype.kind in "iuf":
        raise TypeError(f"{bars_path.name}: time column must hold timestamps, not numbers")
    stamps = pd.DatetimeIndex(pd.to_datetime(bars["time"]))
    if stamps.isna().any():
        raise ValueError(f"{bars_path.name}: contains null timestamps")
    if stamps.tz is not None:
        closed_ct = stamps.tz_convert(data.CHICAGO).tz_localize(None)
    else:
        closed_ct = stamps

    ohlcv = bars[data.OHLCV].to_numpy(dtype=np.float64)
    if not np.all(np.isfinite(ohlcv)):
        raise ValueError(f"{bars_path.name}: contains non-finite OHLCV values")

    trading_days = data._closed_local_trading_days(closed_ct, cal)
    raw_max_day = str(np.datetime64(int(trading_days.max()), "D")) if trading_days.size else None
    last_day_int = int(np.datetime64(cal.last_date).astype(np.int64))
    mask = trading_days <= last_day_int
    if not np.any(mask):
        raise ValueError(f"{bars_path.name}: no bars on or before calendar last_date {cal.last_date}")

    mnq = instruments.load_instrument("MNQ")
    grid = data.build_instrument_grid(
        closed_ct[mask],
        bars.iloc[np.flatnonzero(mask)],
        mnq,
        horizon=(cal.last_date, ""),
        dataset_id="mnq_live_1m",
        price_adjustment="back_adjusted",
        require_on_tick=False,
    )
    tick = mnq.tick_size
    for arr in (grid.O, grid.H, grid.L, grid.C):
        finite = arr[np.isfinite(arr)]
        if finite.size:
            off = np.abs(finite - np.round(finite / tick) * tick) > 1e-6 * tick
            if np.any(off):
                raise ValueError(f"mnq_live_1m: prices are not multiples of {tick}, such as {finite[off][0]}")
    return grid, raw_max_day


def _session_finality_flags(
    grid: data.BarGrid,
    *,
    raw_max_day: str | None,
    drift_last_complete: str | None,
) -> list[bool]:
    flags: list[bool] = []
    n_days = len(grid.dates)
    for i, day_str in enumerate(grid.dates):
        end_m = int(grid.session_end[i])
        has_open_ref = bool(np.isfinite(grid.O[i, 1]) and np.isfinite(grid.O[i, int(grid.ref[i])]))
        finite_cols = np.flatnonzero(np.isfinite(grid.C[i]))
        last_bar = int(finite_cols[-1]) if finite_cols.size else 0
        if end_m == data.LAST_M:
            cash_cont = bool(np.all(np.isfinite(grid.C[i, signals.CASH_FIRST_M : data.CASH_LAST_M + 1])))
            flags.append(has_open_ref and cash_cont and last_bar >= end_m)
        else:
            has_later_bar = (i + 1 < n_days) or (raw_max_day is not None and raw_max_day > day_str)
            drift_confirms = drift_last_complete is not None and drift_last_complete >= day_str
            flags.append(has_open_ref and last_bar >= end_m and (has_later_bar or drift_confirms))
    return flags


def _slice_grid(grid: data.BarGrid, keep_indices: list[int]) -> data.BarGrid:
    idx = np.asarray(keep_indices, dtype=np.int64)
    return data.BarGrid(
        days=grid.days[idx],
        dates=[grid.dates[i] for i in keep_indices],
        O=grid.O[idx],
        H=grid.H[idx],
        L=grid.L[idx],
        C=grid.C[idx],
        V=grid.V[idx],
        ref=grid.ref[idx],
        session_end=grid.session_end[idx],
        is_shortened=grid.is_shortened[idx],
        dataset_id=grid.dataset_id,
        cutoff_utc=grid.cutoff_utc,
        symbol=grid.symbol,
        price_adjustment=grid.price_adjustment,
    )


def _count_warmup_readiness(grid: data.BarGrid, start_date: str) -> tuple[int, int]:
    """Count effective VORB ring-buffer completions and yardstick cash sessions strictly before start_date."""
    current_bar = -1
    vorb_completed = 0
    yardstick_cash = 0
    for d, day_str in enumerate(grid.dates):
        if day_str >= start_date:
            break
        if np.isfinite(grid.H[d, signals.CASH_FIRST_M : data.CASH_LAST_M + 1]).any():
            yardstick_cash += 1
        blocked = False
        has_ref = False
        last_cash = signals.CASH_FIRST - 1
        opening_high, opening_low = -math.inf, math.inf
        ref_m = int(grid.ref[d])
        shortened = bool(grid.is_shortened[d])
        for m in range(1, data.LAST_M + 1):
            c = grid.C[d, m]
            if not np.isfinite(c):
                continue
            current_bar += 1
            if current_bar < 15:
                continue
            if m == ref_m:
                has_ref = True
            minute = m - 420
            if blocked or minute < signals.CASH_FIRST or minute > signals.CASH_LAST:
                continue
            if not (has_ref or shortened) or minute != last_cash + 1:
                blocked = True
                continue
            last_cash = minute
            if minute <= signals.OPENING_LAST:
                opening_high = max(opening_high, float(grid.H[d, m]))
                opening_low = min(opening_low, float(grid.L[d, m]))
            if minute == signals.CASH_LAST and not shortened and has_ref and opening_high > opening_low:
                vorb_completed += 1
    return vorb_completed, yardstick_cash


def _bars_prefix_sha256(grid: data.BarGrid, through_date: str) -> str:
    keep = [i for i, d in enumerate(grid.dates) if d <= through_date]
    sub = _slice_grid(grid, keep)
    h = hashlib.sha256()
    h.update(json.dumps(sub.dates, separators=(",", ":")).encode("utf-8"))
    for arr in (sub.days, sub.ref, sub.session_end, sub.is_shortened):
        h.update(np.ascontiguousarray(arr).tobytes())
    for arr in (sub.O, sub.H, sub.L, sub.C, sub.V):
        clean = np.where(np.isfinite(arr), arr, np.nan).astype(np.float64, copy=False)
        h.update(np.ascontiguousarray(clean).tobytes())
    return h.hexdigest()


def _price_tables(
    grid: data.BarGrid,
    A: np.ndarray,
    eo: np.ndarray,
    E: np.ndarray,
    *,
    friction: studies.Friction,
    rt_fee: float,
) -> tuple[np.ndarray, fleet_sim.EvalOutcomes]:
    entry_t, timed_t, stop_t = studies._leg_slip_arrays(friction)
    zeros = np.zeros((len(grid.dates), 4), dtype=np.float64)
    paths = fleet_sim.precompute_funded_paths(
        grid.O, grid.H, grid.L, grid.C, grid.session_end, A, eo, E,
        entry_t, timed_t, stop_t, zeros, False,
    )
    evals = fleet_sim.precompute_eval_outcomes(
        grid.O, grid.H, grid.L, grid.C, grid.session_end, A, eo, E,
        entry_t, timed_t, stop_t, zeros, False, rt_fee,
    )
    return paths, evals


def _fleet_metrics(res: fleet_sim.FleetResult, opening_wallet: float) -> dict[str, float]:
    return {
        "net_after_tax_cash": float(res.net_after_tax_cash),
        "total_net_payouts_settled": float(res.total_net_payouts_settled),
        "pending_receivables_at_end": float(res.pending_receivables_at_end),
        "total_eval_fees": float(res.total_eval_fees),
        "total_vps_fees": float(res.total_vps_fees),
        "ending_wallet": float(res.ending_wallet),
        "min_wallet": float(res.min_wallet),
        "realized_outlay": float(opening_wallet - res.min_wallet),
        "ruined": float(res.ruined),
        "eval_passes": float(res.eval_passes),
        "eval_fails": float(res.eval_fails),
        "payout_count": float(res.payout_count),
        "funded_sessions": float(res.funded_sessions),
    }


def _evaluate_scenarios_snapshot(
    grid: data.BarGrid,
    A: np.ndarray,
    eo: np.ndarray,
    E: np.ndarray,
    forward_indices: np.ndarray,
    incumbent: fleet_sim.FleetPolicy,
    candidate: fleet_sim.FleetPolicy,
    *,
    interim_indices: np.ndarray | None = None,
) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]] | None]:
    """Price each decision scenario once and replay full (and optional 126-session interim) horizons."""
    full_out: dict[str, dict[str, Any]] = {}
    interim_out: dict[str, dict[str, Any]] | None = {} if interim_indices is not None else None
    for name, cfg in SCENARIO_SPECS:
        friction = studies.Friction(cfg["rt_fee"], cfg["slip_ticks"], cfg["slip_ticks"])
        paths, evals = _price_tables(grid, A, eo, E, friction=friction, rt_fee=cfg["rt_fee"])
        ctrl_pol = studies.staff(incumbent, "lucid", friction)._replace(
            lucid_eval_fee=cfg["eval_fee"], real_rt_fee=cfg["rt_fee"]
        )
        cand_pol = studies.staff(candidate, "lucid", friction)._replace(
            lucid_eval_fee=cfg["eval_fee"], real_rt_fee=cfg["rt_fee"]
        )
        for target_idx, bucket in (
            (forward_indices, full_out),
            (interim_indices, interim_out),
        ):
            if target_idx is None or bucket is None:
                continue
            ctrl_m = _fleet_metrics(
                fleet_sim.simulate_fleet_path(target_idx, A, eo, E, paths, evals, ctrl_pol),
                incumbent.opening_wallet,
            )
            cand_m = _fleet_metrics(
                fleet_sim.simulate_fleet_path(target_idx, A, eo, E, paths, evals, cand_pol),
                candidate.opening_wallet,
            )
            bucket[name] = {
                "eval_fee": cfg["eval_fee"],
                "rt_fee": cfg["rt_fee"],
                "slip_ticks": cfg["slip_ticks"],
                "outlay_cap": cfg["outlay_cap"],
                "incumbent": ctrl_m,
                "candidate": cand_m,
                "delta_net_after_tax_cash": float(cand_m["net_after_tax_cash"] - ctrl_m["net_after_tax_cash"]),
            }
    return full_out, interim_out


def _diagnostic_measured_replay(
    grid: data.BarGrid,
    A: np.ndarray,
    eo: np.ndarray,
    E: np.ndarray,
    forward_indices: np.ndarray,
    incumbent: fleet_sim.FleetPolicy,
    candidate: fleet_sim.FleetPolicy,
    per_slot_measured_slip: dict[str, dict[str, Any]],
) -> dict[str, Any] | None:
    vorb = per_slot_measured_slip.get("VORB") or {}
    vb2 = per_slot_measured_slip.get("VBreak2") or {}
    if not (vorb.get("signals") or vb2.get("signals")):
        return None
    vorb_e = max(0.0, float(vorb["mean_entry_ticks"])) if vorb.get("mean_entry_ticks") is not None else 0.0
    vorb_x = max(0.0, float(vorb["mean_exit_ticks"])) if vorb.get("mean_exit_ticks") is not None else 0.0
    vb2_e = max(0.0, float(vb2["mean_entry_ticks"])) if vb2.get("mean_entry_ticks") is not None else 0.0
    vb2_x = max(0.0, float(vb2["mean_exit_ticks"])) if vb2.get("mean_exit_ticks") is not None else 0.0
    friction = studies.Friction(
        1.0, vorb_e, vb2_e,
        vorb_timed_ticks=vorb_x, vbreak2_timed_ticks=vb2_x,
        vorb_stop_ticks=vorb_x, vbreak2_stop_ticks=vb2_x,
    )
    paths, evals = _price_tables(grid, A, eo, E, friction=friction, rt_fee=1.0)
    ctrl_pol = studies.staff(incumbent, "lucid", friction)._replace(lucid_eval_fee=LUCID_STANDARD_FEE, real_rt_fee=1.0)
    cand_pol = studies.staff(candidate, "lucid", friction)._replace(lucid_eval_fee=LUCID_STANDARD_FEE, real_rt_fee=1.0)
    ctrl_m = _fleet_metrics(
        fleet_sim.simulate_fleet_path(forward_indices, A, eo, E, paths, evals, ctrl_pol),
        incumbent.opening_wallet,
    )
    cand_m = _fleet_metrics(
        fleet_sim.simulate_fleet_path(forward_indices, A, eo, E, paths, evals, cand_pol),
        candidate.opening_wallet,
    )
    return {
        "decision_bearing": False,
        "vorb_entry_ticks": vorb_e,
        "vorb_exit_ticks": vorb_x,
        "vbreak2_entry_ticks": vb2_e,
        "vbreak2_exit_ticks": vb2_x,
        "incumbent": ctrl_m,
        "candidate": cand_m,
        "delta_net_after_tax_cash": float(cand_m["net_after_tax_cash"] - ctrl_m["net_after_tax_cash"]),
    }


def evaluate_study(
    *,
    study_id: str,
    through: str | None = None,
    state_root: str | Path | None = None,
) -> dict[str, Any]:
    """Evaluate one registered shadow forward-test study up through finalized forward bars."""
    sid = _validate_study_id(study_id)
    if through is not None:
        _validate_iso_date(through, "through")
    root = _resolve_state_root(state_root)
    cal, _ = _calendar_and_sha256()

    with _study_lock(root, sid):
        rows, _ = _verify_loaded_study(root, sid)
        genesis = rows[0]
        tip = rows[-1]
        if tip["status"] in TERMINAL_STATUSES:
            raise ValueError(f"Study {sid} is already terminal ({tip['status']}); refusing further evaluation")

        prereg = genesis["prereg"]
        prereg_sha = genesis["prereg_sha256"]
        start_date = prereg["start_date"]
        incumbent = _policy_from_dict(prereg["incumbent_policy"])
        candidate = _policy_from_dict(prereg["candidate_policy"])
        eligible_252 = _eligible_calendar_sessions(cal, start_date)[:HORIZON_SESSIONS]
        terminal_date = eligible_252[-1]

        last_accepted_as_of = tip.get("last_accepted_as_of_date")
        last_accepted_bars_sha = tip.get("last_accepted_bars_prefix_sha256")
        last_accepted_drift_sha = tip.get("last_accepted_drift_prefix_sha256")

        if last_accepted_as_of is not None and through is not None and through < last_accepted_as_of:
            raise ValueError(
                f"Backward evaluation refused: --through {through} precedes last_accepted_as_of_date {last_accepted_as_of}"
            )

        bars_path = _resolve_contained_path(root, BARS_RELPATH, "bars_parquet")
        drift_path = _resolve_contained_path(root, DRIFT_RELPATH, "drift_json")
        if not bars_path.is_file():
            raise ValueError(f"Canonical live bars parquet not found: {bars_path}")

        drift_doc: dict[str, Any] | None = None
        drift_last_complete: str | None = None
        if drift_path.is_file():
            drift_doc = json.loads(drift_path.read_text(encoding="utf-8"))
            if not isinstance(drift_doc, dict) or drift_doc.get("schema") != "telemetry.drift.v1":
                raise ValueError("Expected telemetry.drift.v1 cumulative drift document")
            scope = drift_doc.get("scope")
            if not isinstance(scope, dict) or "from" not in scope or scope["from"] is not None:
                raise ValueError("Cumulative drift audit must have explicit scope['from'] == None")
            bars_meta = drift_doc.get("bars")
            if isinstance(bars_meta, dict) and isinstance(bars_meta.get("last_complete_session"), str):
                drift_last_complete = bars_meta["last_complete_session"]

        raw_grid, raw_max_day = _load_bounded_bars(bars_path, cal)
        final_flags = _session_finality_flags(
            raw_grid, raw_max_day=raw_max_day, drift_last_complete=drift_last_complete
        )

        # Restrict to sessions within the effective date horizon after computing finality from full bar history.
        upper_bound = terminal_date if through is None else min(through, terminal_date)
        bounded_indices = [i for i, d in enumerate(raw_grid.dates) if d <= upper_bound]
        finalized_warmup_idx = [
            i for i in bounded_indices if raw_grid.dates[i] < start_date and final_flags[i]
        ]
        finalized_forward_idx = [
            i for i in bounded_indices if raw_grid.dates[i] >= start_date and final_flags[i]
        ]

        if not finalized_forward_idx:
            if last_accepted_as_of is not None:
                raise ValueError(
                    f"Cannot revert started study {sid} (last_accepted_as_of_date={last_accepted_as_of}) to PENDING_START"
                )
            vorb_n, yard_n = (
                _count_warmup_readiness(_slice_grid(raw_grid, finalized_warmup_idx), start_date)
                if finalized_warmup_idx
                else (0, 0)
            )
            if vorb_n < WARMUP_VORB_MIN_SESSIONS or yard_n < WARMUP_YARDSTICK_MIN_SESSIONS:
                raise ValueError(
                    f"Insufficient finalized warm-up history before {start_date}: "
                    f"vorb_completed={vorb_n} (< {WARMUP_VORB_MIN_SESSIONS}), "
                    f"yardstick_cash={yard_n} (< {WARMUP_YARDSTICK_MIN_SESSIONS})"
                )
            return {
                "study_id": sid,
                "event": "PENDING_START",
                "status": "PENDING_START",
                "start_date": start_date,
                "as_of_date": None,
                "last_accepted_as_of_date": None,
                "n_forward_sessions": 0,
                "forward_signals_verified": 0,
                "entry_hash": tip["entry_hash"],
                "seq": tip["seq"],
                "appended": False,
            }

        last_fwd_raw_idx = finalized_forward_idx[-1]
        as_of_date = raw_grid.dates[last_fwd_raw_idx]
        if last_accepted_as_of is not None and as_of_date < last_accepted_as_of:
            raise ValueError(
                f"Backward evaluation refused: finalized as_of_date {as_of_date} < last_accepted_as_of_date {last_accepted_as_of}"
            )

        # Keep only finalized warm-up and finalized forward sessions so incomplete sessions never enter indicators.
        finalized_keep_idx = finalized_warmup_idx + finalized_forward_idx
        scored_grid = _slice_grid(raw_grid, finalized_keep_idx)

        vorb_n, yard_n = _count_warmup_readiness(scored_grid, start_date)
        if vorb_n < WARMUP_VORB_MIN_SESSIONS or yard_n < WARMUP_YARDSTICK_MIN_SESSIONS:
            raise ValueError(
                f"Insufficient finalized warm-up history before {start_date}: "
                f"vorb_completed={vorb_n} (< {WARMUP_VORB_MIN_SESSIONS}), "
                f"yardstick_cash={yard_n} (< {WARMUP_YARDSTICK_MIN_SESSIONS})"
            )

        bars_prefix_sha = _bars_prefix_sha256(scored_grid, as_of_date)
        hold_reasons: list[str] = []
        fail_reasons: list[str] = []

        def _add_hold(reason: str) -> None:
            if reason not in hold_reasons:
                hold_reasons.append(reason)

        def _add_fail(reason: str) -> None:
            if reason not in fail_reasons:
                fail_reasons.append(reason)

        expected_window = [d for d in eligible_252 if d <= as_of_date]
        finalized_fwd_dates = {raw_grid.dates[i] for i in finalized_forward_idx}
        missing_or_incomplete = [d for d in expected_window if d not in finalized_fwd_dates]
        if missing_or_incomplete:
            _add_hold("INTERIOR_SESSION_GAP")

        expected_end_dt = _expected_bar_end_ct(as_of_date, int(scored_grid.session_end[-1]))
        if drift_doc is None:
            _add_hold("MISSING_DRIFT_AUDIT")
            drift_summary = tbbo.empty_forward_drift_summary(
                firm="lucid", start_date=start_date, end_date=as_of_date, hold_reasons=["MISSING_DRIFT_AUDIT"]
            )
        else:
            drift_summary = tbbo.summarize_qualified_forward_drift(
                drift_doc,
                firm="lucid",
                start_date=start_date,
                end_date=as_of_date,
                expected_bar_end_ct=expected_end_dt,
            )
            for reason in drift_summary["hold_reasons"]:
                _add_hold(reason)
            for reason in drift_summary["fail_reasons"]:
                _add_fail(reason)

        # Verify historical prefix immutability BEFORE scoring or failing on revised evidence.
        historical_prefix_changed = False
        if last_accepted_as_of is not None:
            prefix_bars_now = _bars_prefix_sha256(scored_grid, last_accepted_as_of)
            if prefix_bars_now != last_accepted_bars_sha:
                historical_prefix_changed = True
            elif drift_doc is not None and last_accepted_drift_sha is not None:
                prefix_drift_now = tbbo.summarize_qualified_forward_drift(
                    drift_doc,
                    firm="lucid",
                    start_date=start_date,
                    end_date=last_accepted_as_of,
                    expected_bar_end_ct=None,
                )["prefix_semantic_sha256"]
                if prefix_drift_now != last_accepted_drift_sha:
                    historical_prefix_changed = True
            if historical_prefix_changed:
                _add_hold("HISTORICAL_PREFIX_CHANGED")

        forward_indices = np.array(
            [i for i, d in enumerate(scored_grid.dates) if d >= start_date], dtype=np.int64
        )
        n_forward = int(forward_indices.size)
        scenarios: dict[str, dict[str, Any]] = {}
        interim_126_report: dict[str, Any] | None = None
        diag_replay: dict[str, Any] | None = None

        # Gate financial simulation on a complete, unmutated forward timeline so incomplete sessions
        # never crash bracket walks or trigger irreversible failures on corrupted inputs.
        if not missing_or_incomplete and not historical_prefix_changed:
            A = signals.compute_yardstick(scored_grid)
            eo, E = signals.build_events(scored_grid, include_s6=False, suppress_shortened_vb2=True)
            interim_idx = forward_indices[:INTERIM_SESSIONS] if n_forward >= INTERIM_SESSIONS else None
            scenarios, interim_scenarios = _evaluate_scenarios_snapshot(
                scored_grid, A, eo, E, forward_indices, incumbent, candidate, interim_indices=interim_idx
            )
            if interim_scenarios is not None:
                interim_126_report = {
                    "sessions": INTERIM_SESSIONS,
                    "as_of_date": scored_grid.dates[int(forward_indices[INTERIM_SESSIONS - 1])],
                    "scenarios": interim_scenarios,
                }
            diag_replay = _diagnostic_measured_replay(
                scored_grid, A, eo, E, forward_indices, incumbent, candidate, drift_summary["per_slot_measured_slip"]
            )
            for sc_name, sc in scenarios.items():
                cand = sc["candidate"]
                if cand["ruined"] > 0.0:
                    _add_fail(f"CANDIDATE_RUIN:{sc_name}")
                if cand["realized_outlay"] > sc["outlay_cap"] + OUTLAY_TOLERANCE:
                    _add_fail(f"OUTLAY_CAP_BREACH:{sc_name}")

        verified_signals = int(drift_summary["forward_signals_verified"])
        if historical_prefix_changed:
            status = "HOLD"
        elif fail_reasons:
            status = "FAILED"
        elif hold_reasons:
            status = "HOLD"
        elif n_forward < HORIZON_SESSIONS:
            status = "RUNNING"
        elif verified_signals < MIN_QUALIFIED_SIGNALS:
            _add_hold("INSUFFICIENT_QUALIFIED_SIGNALS")
            status = "HOLD"
        else:
            all_five_ok = all(
                sc["candidate"]["net_after_tax_cash"] > 0.0
                and sc["candidate"]["net_after_tax_cash"] >= sc["incumbent"]["net_after_tax_cash"]
                and sc["candidate"]["ruined"] == 0.0
                for sc in scenarios.values()
            )
            base_strict = (
                scenarios["base"]["candidate"]["net_after_tax_cash"]
                > scenarios["base"]["incumbent"]["net_after_tax_cash"]
            )
            status = "PASSED" if (all_five_ok and base_strict) else "INSUFFICIENT_EVIDENCE"

        drift_semantic_sha = drift_summary["prefix_semantic_sha256"]
        if (
            tip.get("event") == "EVALUATE"
            and tip.get("status") == status
            and tip.get("as_of_date") == as_of_date
            and tip.get("bars_prefix_sha256") == bars_prefix_sha
            and tip.get("drift_semantic_sha256") == drift_semantic_sha
        ):
            return {**tip, "appended": False}

        # Preserve last_accepted_* on HOLD so delayed settlement, stale audits, or reverted history recover cleanly.
        if status == "HOLD":
            next_acc_date = last_accepted_as_of
            next_acc_bars = last_accepted_bars_sha
            next_acc_drift = last_accepted_drift_sha
        else:
            next_acc_date = as_of_date
            next_acc_bars = bars_prefix_sha
            next_acc_drift = drift_semantic_sha

        _, _, ledger_path, head_path = _ledger_paths(root, sid)
        row = _append_and_commit_head(
            ledger_path,
            head_path,
            rows,
            {
                "event": "EVALUATE",
                "status": status,
                "study_id": sid,
                "prereg_sha256": prereg_sha,
                "start_date": start_date,
                "as_of_date": as_of_date,
                "n_forward_sessions": n_forward,
                "forward_signals_verified": verified_signals,
                "trading_mode": drift_summary["trading_mode"],
                "bars_prefix_sha256": bars_prefix_sha,
                "drift_semantic_sha256": drift_semantic_sha,
                "last_accepted_as_of_date": next_acc_date,
                "last_accepted_bars_prefix_sha256": next_acc_bars,
                "last_accepted_drift_prefix_sha256": next_acc_drift,
                "hold_reasons": hold_reasons,
                "fail_reasons": fail_reasons,
                "missing_or_incomplete_sessions": missing_or_incomplete,
                "warmup_vorb_sessions": vorb_n,
                "warmup_yardstick_sessions": yard_n,
                "drift_summary": drift_summary,
                "scenarios": scenarios,
                "interim_126_report": interim_126_report,
                "diagnostic_measured_replay": diag_replay,
            },
            study_id=sid,
            prereg_sha256=prereg_sha,
        )
        return {**row, "appended": True}


def verify_study(*, study_id: str, state_root: str | Path | None = None) -> dict[str, Any]:
    """Verify ledger hash chain, genesis preregistration, clean matching code_version, and .head.json tip."""
    sid = _validate_study_id(study_id)
    root = _resolve_state_root(state_root)
    with _study_lock(root, sid):
        rows, receipt = _verify_loaded_study(root, sid)
        tip = rows[-1]
        genesis = rows[0]
        return {
            "study_id": sid,
            "verified": True,
            "status": tip["status"],
            "event": tip["event"],
            "seq": tip["seq"],
            "rows": len(rows),
            "start_date": genesis["prereg"]["start_date"],
            "horizon": genesis["prereg"]["horizon"],
            "code_version": genesis["prereg"]["code_version"],
            "prereg_sha256": genesis["prereg_sha256"],
            "as_of_date": tip.get("as_of_date"),
            "last_accepted_as_of_date": tip.get("last_accepted_as_of_date"),
            "n_forward_sessions": int(tip.get("n_forward_sessions") or 0),
            "forward_signals_verified": int(tip.get("forward_signals_verified") or 0),
            "trading_mode": tip.get("trading_mode", "unknown_from_masked_audit"),
            "hold_reasons": tip.get("hold_reasons", []),
            "fail_reasons": tip.get("fail_reasons", []),
            "entry_hash": receipt["entry_hash"],
        }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="harness.shadow_forward",
        description="Private host-only preregistered LucidPro $50K shadow forward-test tracker.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    reg = sub.add_parser("register", help="Prospectively preregister one LucidPro $50K policy before start_date open")
    reg.add_argument("--study-id", required=True)
    reg.add_argument("--start-date", required=True)
    reg.add_argument("--candidate-policy-json", default=None)
    reg.add_argument("--reservation-file", type=Path, default=None)
    reg.add_argument("--arm", default=None)
    reg.add_argument("--state-root", type=Path, default=None)

    ev = sub.add_parser("evaluate", help="Evaluate finalized forward bars and cumulative drift audit")
    ev.add_argument("--study-id", required=True)
    ev.add_argument("--through", default=None)
    ev.add_argument("--state-root", type=Path, default=None)
    ev.add_argument("--json", action="store_true", dest="as_json")

    ver = sub.add_parser("verify", help="Verify hash chain, genesis, code version, and sibling .head.json tip")
    ver.add_argument("--study-id", required=True)
    ver.add_argument("--state-root", type=Path, default=None)
    ver.add_argument("--json", action="store_true", dest="as_json")

    st = sub.add_parser("status", help="Emit verified status summary")
    st.add_argument("--study-id", required=True)
    st.add_argument("--state-root", type=Path, default=None)
    st.add_argument("--json", action="store_true", dest="as_json")
    return parser


def _format_text_summary(doc: dict[str, Any]) -> str:
    return (
        f"study_id={doc['study_id']} status={doc['status']} as_of_date={doc.get('as_of_date')} "
        f"last_accepted_as_of_date={doc.get('last_accepted_as_of_date')} "
        f"sessions={doc.get('n_forward_sessions', 0)} signals={doc.get('forward_signals_verified', 0)} "
        f"entry_hash={doc['entry_hash']}"
    )


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "register":
            row = register_study(
                study_id=args.study_id,
                start_date=args.start_date,
                candidate_policy_json=args.candidate_policy_json,
                reservation_file=args.reservation_file,
                arm=args.arm,
                state_root=args.state_root,
            )
            print(json.dumps(row, sort_keys=True))
            return 0
        if args.command == "evaluate":
            row = evaluate_study(study_id=args.study_id, through=args.through, state_root=args.state_root)
            print(json.dumps(row, sort_keys=True) if args.as_json else _format_text_summary(row))
            return 1 if row["status"] == "FAILED" else 0
        summary = verify_study(study_id=args.study_id, state_root=args.state_root)
        print(json.dumps(summary, sort_keys=True) if args.as_json else _format_text_summary(summary))
        return 1 if summary["status"] == "FAILED" else 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
