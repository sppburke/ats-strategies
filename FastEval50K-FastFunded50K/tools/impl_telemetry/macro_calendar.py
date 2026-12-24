"""Stdlib-only US macro economic release calendar cache for private drift auditing."""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import schema
import store

SCHEMA = "us_macro_calendar.v1"
ENDPOINT = "https://www.financecalendar.com/wp-json/fc/v1/calendar"
MAX_CHUNK_DAYS = 90
PAGE_LIMIT = 200
VALID_IMPACTS = frozenset({"high", "medium"})
CANCELLED_STATUSES = frozenset({"cancelled", "canceled"})


def default_env_path() -> Path:
    override = os.environ.get("ATS_MACRO_CALENDAR_ENV")
    if override:
        return Path(override).expanduser()
    return Path.home() / ".config" / "ats-strategies" / "macro_calendar.env"


def attempt_sidecar_path(out_path: str | Path) -> Path:
    return Path(out_path).with_suffix(".attempt.json")


def load_api_key(env_path: str | Path | None = None) -> tuple[str | None, str]:
    """Read FINANCE_CALENDAR_API_KEY exclusively from the owner-only file outside git."""
    path = Path(env_path).expanduser() if env_path is not None else default_env_path()
    if not path.is_file():
        return None, "missing_env"
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return None, "unreadable_env"
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].strip()
        if "=" not in line:
            continue
        k, v = line.split("=", 1)
        if k.strip() != "FINANCE_CALENDAR_API_KEY":
            continue
        val = v.strip().strip('"').strip("'").strip()
        if val:
            return val, "ok"
    return None, "missing_key"


def _parse_utc(value: object) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        dt = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        return None
    return dt.astimezone(timezone.utc)


def _fetch_page(api_key: str, start_day: date, end_day: date, offset: int, *, timeout_s: float) -> dict:
    qs = urllib.parse.urlencode(
        {
            "from": start_day.isoformat(),
            "to": end_day.isoformat(),
            "country": "US",
            "limit": PAGE_LIMIT,
            "offset": offset,
        }
    )
    req = urllib.request.Request(
        f"{ENDPOINT}?{qs}",
        headers={"X-API-Key": api_key, "User-Agent": "ats-telemetry-calendar/1"},
    )
    with urllib.request.urlopen(req, timeout=timeout_s) as resp:
        if getattr(resp, "status", 200) != 200:
            raise ValueError(f"http_{getattr(resp, 'status', 'err')}")
        body = json.loads(resp.read().decode("utf-8"))
    if not isinstance(body, dict) or not isinstance(body.get("events"), list):
        raise ValueError("invalid_payload")
    return body


def fetch_finance_calendar(
    api_key: str,
    start_day: date,
    end_day: date,
    *,
    timeout_s: float = 15.0,
    fetcher=_fetch_page,
) -> list[dict]:
    """Fetch timed US high/medium releases in <=90-day provider-compliant chunks."""
    if end_day < start_day:
        raise ValueError("invalid_window")
    seen: dict[object, dict] = {}
    cur = start_day
    while cur <= end_day:
        chunk_end = min(end_day, cur + timedelta(days=MAX_CHUNK_DAYS - 1))
        offset = 0
        while True:
            body = fetcher(api_key, cur, chunk_end, offset, timeout_s=timeout_s)
            events = body["events"]
            if "total" not in body or isinstance(body["total"], bool):
                raise ValueError("missing_total")
            total = int(body["total"])
            count = int(body["count"]) if "count" in body and not isinstance(body["count"], bool) else len(events)
            if total < 0 or count < 0 or count != len(events):
                raise ValueError("incomplete_page")
            if offset < total and count == 0:
                raise ValueError("stalled_pagination")
            for ev in events:
                if not isinstance(ev, dict):
                    continue
                if str(ev.get("country") or "").upper() != "US":
                    continue
                impact = str(ev.get("impact") or "").lower()
                if impact not in VALID_IMPACTS:
                    continue
                status = str(ev.get("status") or "").lower()
                if status in CANCELLED_STATUSES or ev.get("is_cancelled") or ev.get("cancelled"):
                    continue
                if ev.get("all_day") is True:
                    continue
                utc_dt = _parse_utc(ev.get("release_at_utc"))
                if utc_dt is None:
                    continue
                name = str(ev.get("name") or ev.get("title") or "").strip()
                if not name:
                    continue
                ct_dt = utc_dt.astimezone(schema.CT)
                eid = ev.get("id")
                dedup_key = ("id", str(eid)) if eid is not None and str(eid) != "" else ("ts", utc_dt.isoformat(), name)
                seen[dedup_key] = {
                    "id": None if eid is None else str(eid),
                    "dateCt": ct_dt.date().isoformat(),
                    "timeCt": ct_dt.strftime("%H:%M"),
                    "releaseAtUtc": utc_dt.isoformat(timespec="seconds"),
                    "impact": impact,
                    "name": name,
                    "sourceName": str(ev.get("source_name") or "").strip() or None,
                }
            if count == 0 or offset + count >= total:
                break
            offset += count
        cur = chunk_end + timedelta(days=1)
    return sorted(seen.values(), key=lambda r: (r["dateCt"], r["timeCt"], r["name"], r["id"] or ""))


def _last_attempt_utc(out_path: Path) -> datetime | None:
    for candidate, key in ((attempt_sidecar_path(out_path), "lastAttemptUtc"), (out_path, "generatedUtc")):
        if not candidate.is_file():
            continue
        try:
            doc = json.loads(candidate.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(doc, dict):
            dt = _parse_utc(doc.get(key))
            if dt is not None:
                return dt
    return None


def _write_attempt(out_path: Path, now_utc: datetime, status: str) -> None:
    payload = (
        json.dumps(
            {"lastAttemptUtc": now_utc.isoformat(timespec="seconds"), "status": status},
            sort_keys=True,
            allow_nan=False,
        )
        + "\n"
    ).encode("utf-8")
    store.write_private(attempt_sidecar_path(out_path), payload)


def _error_code(exc: Exception) -> str:
    if isinstance(exc, urllib.error.HTTPError):
        return f"http_{exc.code}"
    if isinstance(exc, urllib.error.URLError):
        return "network_error"
    if isinstance(exc, TimeoutError):
        return "timeout"
    if isinstance(exc, ValueError):
        code = str(exc)
        if code in {"invalid_window", "invalid_payload", "missing_total", "incomplete_page", "stalled_pagination"} or code.startswith("http_"):
            return code
    return "fetch_error"


def refresh_cache(
    out_path: str | Path,
    *,
    env_path: str | Path | None = None,
    days_back: int = 45,
    days_ahead: int = 60,
    min_interval_hours: float = 12.0,
    force: bool = False,
    now_utc: datetime | None = None,
    timeout_s: float = 15.0,
    fetcher=_fetch_page,
) -> dict:
    """Refresh public macro release cache atomically while enforcing minimum attempt spacing."""
    target = Path(out_path)
    now = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
    if not force and min_interval_hours > 0:
        prev = _last_attempt_utc(target)
        if prev is not None and (now - prev) < timedelta(hours=min_interval_hours):
            return {"status": "skipped_cooldown", "preserved_cache": target.is_file()}

    api_key, key_status = load_api_key(env_path)
    if not api_key:
        return {"status": key_status, "preserved_cache": target.is_file()}

    today_ct = now.astimezone(schema.CT).date()
    start_day = today_ct - timedelta(days=int(days_back))
    end_day = today_ct + timedelta(days=int(days_ahead))
    # Persist attempt timestamp before network I/O so an external timeout kill still enforces the cooldown.
    _write_attempt(target, now, "in_progress")
    try:
        events = fetch_finance_calendar(api_key, start_day, end_day, timeout_s=timeout_s, fetcher=fetcher)
    except Exception as exc:
        code = _error_code(exc)
        _write_attempt(target, now, code)
        return {"status": "fetch_error", "code": code, "preserved_cache": target.is_file()}

    doc = schema.sanitize_obj(
        {
            "schema": SCHEMA,
            "generatedUtc": now.isoformat(timespec="seconds"),
            "provider": "financecalendar",
            "windowFrom": start_day.isoformat(),
            "windowTo": end_day.isoformat(),
            "events": events,
        }
    )
    store.write_private(target, (json.dumps(doc, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8"))
    _write_attempt(target, now, "ok")
    return {"status": "ok", "events": len(events), "windowFrom": start_day.isoformat(), "windowTo": end_day.isoformat()}


def load_lookup(cache_path: str | Path | None) -> dict[tuple[str, str], list[str]]:
    """Load the cached schedule once as {(dateCt, timeCt): sorted unique names}."""
    if not cache_path:
        return {}
    path = Path(cache_path)
    if not path.is_file():
        return {}
    try:
        doc = schema.strict_json(path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    if not isinstance(doc, dict) or doc.get("schema") != SCHEMA or not isinstance(doc.get("events"), list):
        return {}
    grouped: dict[tuple[str, str], set[str]] = {}
    for ev in doc["events"]:
        if not isinstance(ev, dict):
            continue
        d = ev.get("dateCt")
        t = ev.get("timeCt")
        name = ev.get("name")
        impact = str(ev.get("impact") or "").lower()
        if isinstance(d, str) and isinstance(t, str) and isinstance(name, str) and name.strip() and impact in VALID_IMPACTS:
            grouped.setdefault((d, t), set()).add(schema.sanitize_text(name.strip()))
    return {k: sorted(v) for k, v in grouped.items()}


def releases_at_clock(cache_path: str | Path | None, trading_date: str, time_ct: str = "09:00") -> list[str]:
    return load_lookup(cache_path).get((trading_date, time_ct), [])


def main(argv: list[str] | None = None) -> int:
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = parser.add_subparsers(dest="cmd", required=True)
    ref = sub.add_parser("refresh")
    ref.add_argument("--force", action="store_true")
    ref.add_argument("--out", type=Path, default=store.state_dir() / "us_macro_calendar.json")
    ref.add_argument("--env-file", type=Path, default=None)
    ref.add_argument("--days-back", type=int, default=45)
    ref.add_argument("--days-ahead", type=int, default=60)
    ref.add_argument("--min-interval-hours", type=float, default=12.0)
    args = parser.parse_args(argv)
    if args.cmd == "refresh":
        res = refresh_cache(
            args.out,
            env_path=args.env_file,
            days_back=args.days_back,
            days_ahead=args.days_ahead,
            min_interval_hours=args.min_interval_hours,
            force=args.force,
        )
        print(json.dumps(res, sort_keys=True, allow_nan=False))
        return 0 if res.get("status") in {"ok", "skipped_cooldown"} else 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
