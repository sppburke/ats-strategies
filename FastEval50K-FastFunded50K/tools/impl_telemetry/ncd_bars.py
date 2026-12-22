#!/usr/bin/env python3
"""Decode NinjaTrader 8 minute .ncd files and stitch them onto the verified MNQ history."""

from __future__ import annotations

import io
import json
import math
import os
import re
import struct
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd

import schema
import store
from ingest import Parser

TICK = 0.25
HEADER = struct.Struct("<Iddq")
MAX_FILE = 512 * 1024
FIELDS = ("time", "open", "high", "low", "close", "volume")
PRICES = ["open", "high", "low", "close"]
HIST = "/mnt/data/ats-strategies-backtests/2026-12-08-per-future/data/bars/MNQ_m1.parquet"
FOLDER = re.compile(r"MNQ[_ ](03|06|09|12)-(\d\d)")
FILE = re.compile(r"(\d{8})\.Last\.ncd")
VOLUME_SCALE = (0, 1, 100, 500, 1000, 1, 1, 1)
VOLUME_SIZE = (0, 1, 1, 1, 1, 2, 4, 8)
SIZE = (0, 1, 2, 4)
BIAS = (0, 0x80, 0x8000, 0x40000000)


class BarError(ValueError):
    """A refused input. The message is fixed text and never quotes a path or a file."""

    def __init__(self, message, **stats):
        super().__init__(message)
        self.stats = stats


def decode_ncd_bytes(raw: bytes) -> pd.DataFrame:
    """Return validated bars. Raise ValueError on any byte the known format does not explain."""
    if len(raw) < HEADER.size:
        raise BarError("incomplete header")
    version, tick, price, ticks = HEADER.unpack_from(raw)
    if version != 1:
        raise BarError("unsupported version")
    if not 0 < tick <= 1000:
        raise BarError("invalid tick size")
    if not math.isfinite(price) or abs(price) > 1e9:
        raise BarError("invalid opening price")
    try:
        stamp = datetime.min + timedelta(microseconds=ticks // 10)
    except OverflowError:
        raise BarError("invalid start time") from None
    pos, rows = HEADER.size, []

    def take(size):
        nonlocal pos
        end = pos + size
        if end > len(raw):
            raise BarError("truncated record")
        value = int.from_bytes(raw[pos:end], "big")
        pos = end
        return value

    while pos + 2 <= len(raw):
        first, second = raw[pos], raw[pos + 1]
        pos += 2
        volume_code, open_code, time_code = first >> 5, first >> 2 & 7, first & 3
        low_code, high_code, unused, close_code = (
            second >> 6,
            second >> 4 & 3,
            second >> 2 & 3,
            second & 3,
        )
        if open_code > 3 or unused:
            raise BarError("unknown record mask")
        minutes = take(SIZE[time_code]) if time_code else 1
        move = take(SIZE[open_code]) - BIAS[open_code]
        up, down, body = take(SIZE[high_code]), take(SIZE[low_code]), take(SIZE[close_code])
        volume = take(VOLUME_SIZE[volume_code]) * VOLUME_SCALE[volume_code]
        # The header already holds the first bar's own time, so only the first step may be zero.
        if not minutes and rows:
            raise BarError("time does not advance")
        try:
            stamp += timedelta(minutes=minutes)
        except OverflowError:
            raise BarError("invalid bar time") from None
        price = round(price + move * tick, 10)
        high, low = round(price + up * tick, 10), round(price - down * tick, 10)
        close = round(low + body * tick, 10)
        if not low <= close <= high:
            raise BarError("close outside the bar")
        rows.append((stamp, price, high, low, close, volume))
    if pos != len(raw):
        raise BarError("trailing bytes")
    frame = pd.DataFrame(rows, columns=FIELDS)
    return frame.astype(
        {"time": "datetime64[us]", **dict.fromkeys(PRICES, "float64"), "volume": "int64"}
    )


def decode_ncd_file(path: Path) -> pd.DataFrame:
    with Path(path).open("rb") as stream:
        raw = stream.read(MAX_FILE + 1)
    if len(raw) > MAX_FILE:
        raise BarError("oversized file")
    return decode_ncd_bytes(raw)


def front_month(day: date) -> str:
    """Quarterly contract of one trading day. The next one starts after the second Friday."""
    year, month = day.year, (day.month + 2) // 3 * 3
    first = date(year, month, 1)
    if day > first + timedelta(days=(4 - first.weekday()) % 7 + 7):
        year, month = (year, month + 3) if month < 12 else (year + 1, 3)
    return f"{month:02d}-{year % 100:02d}"


def session_minutes(times):
    """Trading day in days since 1970 and minutes after 17:00 CT, exactly as sig_vorb.raw maps them."""
    stamps = times.to_numpy("datetime64[m]").astype("int64")
    day = (stamps - 1021) // 1440 + 1
    return day, stamps - 1020 - (day - 1) * 1440


def in_session(frame: pd.DataFrame) -> pd.DataFrame:
    """Keep the bars of weekday sessions, 17:01 to 16:00 CT, and label each with its trading day."""
    day, minute = session_minutes(frame["time"])
    keep = (minute >= 1) & (minute <= 1380) & ((day + 3) % 7 < 5)
    names = pd.to_datetime(day[keep], unit="D").date
    return frame[keep].assign(day=names)


def check_file(raw: bytes, stamp: str) -> pd.DataFrame:
    """Decode one MNQ file and check that its bars belong to the calendar day in its name."""
    frame = decode_ncd_bytes(raw)
    if HEADER.unpack_from(raw)[1] != TICK:
        raise BarError("wrong tick size")
    if any((frame["time"] - pd.Timedelta(minutes=1)).dt.strftime("%Y%m%d") != stamp):
        raise BarError("bars outside the named day")
    return frame


def read_cache(root: Path):
    """Decode every cached file. A file that fails validation is counted and never used."""
    frames, bad = [], 0
    for folder in sorted(p for p in Path(root).iterdir() if p.is_dir()):
        contract = FOLDER.fullmatch(folder.name)
        for path in sorted(folder.iterdir()) if contract else ():
            name = FILE.fullmatch(path.name)
            if not name:
                continue
            try:
                with path.open("rb") as stream:
                    frame = check_file(stream.read(MAX_FILE + 1), name[1])
            except (ValueError, OSError):
                bad += 1
                continue
            frames.append(frame.assign(contract=f"{contract[1]}-{contract[2]}"))
    if not frames:
        return pd.DataFrame(columns=[*FIELDS, "day"]).astype({"time": "datetime64[us]"}), bad
    bars = in_session(pd.concat(frames, ignore_index=True))
    bars = bars.drop_duplicates(["contract", "time"], keep="last")
    # Choose once per session. Two contracts inside one session would look like a price jump.
    front = bars["contract"] == bars["day"].map({d: front_month(d) for d in bars["day"].unique()})
    by_day = bars["day"]
    only = bars["contract"].groupby(by_day).transform("nunique") == 1
    bars = bars[front | (only & ~front.groupby(by_day).transform("any"))]
    return bars.drop(columns="contract").sort_values("time", ignore_index=True), bad


def pull_since(root: Path, today: date, hist_end: date | None = None) -> date:
    """First day to request. Two weeks, or back to hist_end when the cache is empty."""
    days = [n[1] for p in Path(root).glob("*/*.ncd") if (n := FILE.fullmatch(p.name))]
    recent = today - timedelta(days=14)
    if not days:
        return min(recent, hist_end) if hist_end else recent
    return min(recent, datetime.strptime(max(days), "%Y%m%d").date() - timedelta(days=3))


def build_stitched_bars(
    hist_parquet: Path,
    ncd_root: Path,
    out_parquet: Path,
    *,
    lookback_days: int = 260,
    verify_overlap: bool = True,
) -> dict:
    """Join recent history and the decoded cache into one front-month series. Return its summary.

    The lookback counts from the first cached bar, so every live session keeps the 120 full cash
    sessions VORB needs however long the cache grows.
    """
    live, bad = read_cache(ncd_root)
    end = pd.read_parquet(hist_parquet, columns=["time"])["time"].max()
    start = min([end, *live["time"][:1]]) - pd.Timedelta(days=lookback_days)
    hist = in_session(
        pd.read_parquet(hist_parquet, columns=list(FIELDS), filters=[("time", ">=", start)])
    )
    stats = {"overlap_checked": None, "overlap_ohlc_exact": None}
    if verify_overlap:
        both = hist.merge(live, on="time", suffixes=("", "_ncd"))
        exact = (both[PRICES].to_numpy() == both[[c + "_ncd" for c in PRICES]].to_numpy()).all(axis=1)
        gap = (both["volume"] - both["volume_ncd"]).abs() / both["volume"].clip(lower=1)
        stats = {
            "overlap_checked": len(both),
            "overlap_ohlc_exact": int(exact.sum()),
            "overlap_volume_diffs": int((gap > 0).sum()),
            "overlap_volume_max_pct": round(100 * float(gap.max()), 4) if len(both) else 0.0,
        }
        if not exact.all() or (gap > 0.01).any():
            raise BarError("overlap mismatch", **stats)
    bars = pd.concat([hist[~hist["time"].isin(live["time"])], live], ignore_index=True)
    bars = bars.sort_values("time", ignore_index=True)
    if bars.empty or not bars["time"].is_unique:
        raise BarError("no usable bars")
    buffer = io.BytesIO()
    bars.to_parquet(buffer, index=False)
    store.write_private(out_parquet, buffer.getvalue())
    return {
        "ok": True,
        "bars": len(bars),
        "from": bars["time"].iloc[0].isoformat(timespec="minutes"),
        "through": bars["time"].iloc[-1].isoformat(timespec="minutes"),
        "trading_days": int(bars["day"].nunique()),
        "refused_files": bad,
        **stats,
    }


def main(argv=None):
    os.umask(0o077)
    parser = Parser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True, parser_class=Parser)
    stitch = commands.add_parser("stitch", allow_abbrev=False)
    root = store.state_dir() / "bars"
    stitch.add_argument(
        "--hist", type=Path, default=Path(os.environ.get("ATS_TELEMETRY_HIST_PARQUET") or HIST)
    )
    stitch.add_argument("--ncd-dir", type=Path, default=root / "ncd")
    stitch.add_argument("--out", type=Path, default=root / "MNQ_live_1m.parquet")
    stitch.add_argument("--json", action="store_true")
    commands.add_parser("decode", allow_abbrev=False).add_argument("file", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "decode":
            decode_ncd_file(args.file).to_csv(sys.stdout, index=False)
            return 0
        result = build_stitched_bars(args.hist, args.ncd_dir, args.out)
    except Exception as exc:
        # Messages from other libraries can contain private paths.
        known = isinstance(exc, BarError)
        result = {
            "ok": False,
            "error": str(exc) if known else "unavailable",
            **(exc.stats if known else {}),
        }
        args.json = getattr(args, "json", True)
    result = schema.sanitize_obj(result)
    print(json.dumps(result) if args.json else " ".join(f"{k}={v}" for k, v in result.items()))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
