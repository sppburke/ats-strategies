"""Verify NT8 Strategy Analyzer exports and pin the evidence for Gate B."""
from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import json
import re
import tempfile
from contextlib import suppress
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Mapping

__all__ = ["ALLOWED_GATE_STATUSES", "verify_meta", "verify_output", "verify_bar_trade_linkage",
           "compare_trade_csvs", "compare_payout_csvs", "write_gate_b_manifest", "main"]
ALLOWED_GATE_STATUSES = frozenset({"PASS", "FAIL", "BLOCKED_AWAITING_NT8_EXPORT", "BLOCKED_HOST_LOAD", "UNCALIBRATED"})
_HOURS = "<Use instrument settings>"
_MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
_DAY = r"\d{4}-\d\d-\d\d"
_TIMESTAMP = re.compile(_DAY + r" \d\d:\d\d:\d\d(?:\.\d{1,6})?")
_UUID = r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}"
_PRIVATE_PATTERNS = (
    (re.compile(r"""[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s"']+""", re.I), "<REDACTED_HOME>"),
    (re.compile(r"/(?:home|Users)/[\w.-]+"), "<REDACTED_HOME>"),
    (re.compile(_UUID), "<REDACTED_UUID>"),
    (re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"), "<REDACTED_IP>"),
    (re.compile(r"\bDEMO\d+\b", re.I), "DEMO_REDACTED"),
    (re.compile(r"\b" + "ch" + "i1" + r"\b", re.I), "<REDACTED_HOST>"),
)
_FORBIDDEN_OUTPUT_RULES = {
    "FAILED": r"\bFAILED\b", "Error on calling": "Error on calling", "callback exception": "callback exception",
    "Exception": r"\b\w*Exception\b", "Unbound": r"\bUnbound\b",
    "Reused funded FPX": "Reused funded FPX", "unconfirmed": r"\bunconfirmed\b",
}
_FORBIDDEN_NTLOG_RE = re.compile("|".join([r"\|3\|", *_FORBIDDEN_OUTPUT_RULES.values()]), re.I)

def _sanitize_text(text):
    for pattern, replacement in _PRIVATE_PATTERNS:
        text = pattern.sub(replacement, text)
    return text

def _verdict(passed, **fields):
    return dict(status="PASS" if passed else "FAIL", passed=bool(passed), **fields)

class _Checks(list):
    def add(self, name, passed, detail=""):
        self.append(dict(name=name, passed=bool(passed), detail=_sanitize_text(detail)))

    def result(self, **fields):
        failed = [check["name"] for check in self if not check["passed"]]
        return _verdict(not failed, checks=list(self), failed_checks=failed, **fields)

def _instrument(value):
    text = " ".join(str(value or "").upper().split())
    match = re.fullmatch(r"([A-Z0-9]+) ([A-Z]{3})(\d\d)", text)
    if match and match[2] in _MONTHS:
        return f"{match[1]} {_MONTHS.index(match[2]) + 1:02}-{match[3]}"
    numeric = re.fullmatch(r"[A-Z0-9]+ (\d\d)-\d\d", text)
    return None if numeric and not 1 <= int(numeric[1]) <= 12 else text or None

def _parse_time(value, formats=("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M:%S")):
    for fmt in formats:
        with suppress(ValueError):
            return datetime.strptime(str(value).strip(), fmt)

def _date(value):
    dt = _parse_time(value, ("%Y-%m-%d", "%m/%d/%Y", "%Y-%m-%d %H:%M:%S", "%m/%d/%Y %I:%M:%S %p",
                             "%m/%d/%Y %H:%M:%S", "%m/%d/%Y %I:%M %p", "%m/%d/%Y %H:%M"))
    return dt.date().isoformat() if dt and dt.time() == datetime.min.time() else None

def _decimal(value):
    with suppress(InvalidOperation):
        number = Decimal(str(value))
        return number if number.is_finite() else None

def _param(value):
    text = str(value).strip()
    if value is None or text.lower() in ("true", "false"):
        return None if value is None else text.lower()
    return number if (number := _decimal(text)) is not None else _date(text) or text

def _on_close(value):
    return re.sub(r"[\s_-]+", "", str(value)).lower() == "onbarclose"

def verify_meta(meta_path: str | Path, expected_strategy: str, expected_instrument: str, expected_from: str,
                expected_to: str, expected_params: Mapping[str, Any] | None = None, *, not_before: str | None = None,
                expected_trading_hours: str = _HOURS) -> dict[str, Any]:
    path, checks = Path(meta_path), _Checks()
    strategy, instrument = expected_strategy, _instrument(expected_instrument)
    try:
        meta = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        checks.add("meta_json_valid" if path.is_file() else "meta_file_exists", False, type(exc).__name__)
        return checks.result(strategy=strategy, instrument=instrument)
    if not isinstance(meta, dict):
        checks.add("meta_json_object", False, type(meta).__name__)
        return checks.result(strategy=strategy, instrument=instrument)

    start, end = _date(expected_from), _date(expected_to)
    checks.add("expected_instrument_valid", instrument, instrument or "<invalid>")
    checks.add("expected_date_range_valid", start and end and start <= end, f"{start}..{end}")
    dump, status = strategy == "BarDump", meta.get("status")
    empty_dump = dump and status == "no_trades" and meta.get("trades_dumped") in (0, None)
    checks.add("status_ok_no_error", (status == "ok" or empty_dump) and not meta.get("error"), f"status={status!r}")
    if not_before is not None:
        times = list(map(_parse_time, (not_before, meta.get("started"), meta.get("finished"))))
        checks.add("fresh_timestamps", all(times) and times == sorted(times))
    display, classes = meta.get("strategy_display"), meta.get("param_class")
    valid_class = display in (None, strategy) and classes == [strategy]
    checks.add("strategy_class", display == strategy and classes in ([], [strategy], None) if dump else valid_class)

    grid = meta.get("settings_actual")
    with suppress(ValueError, SyntaxError):
        grid = ast.literal_eval(grid) if isinstance(grid, str) else grid
    grid = grid if isinstance(grid, dict) else {}
    checks.add("settings_actual_recorded", grid, f"keys={len(grid)}")
    applied = _instrument(meta.get("instrument_applied"))
    checks.add("instrument_exact", instrument and instrument == applied == _instrument(grid.get("textBox"))
               == _instrument(meta.get("instrument", instrument)), f"expected={instrument}, applied={applied}")
    dates = [_date(meta.get(k + "_applied")) for k in ("from", "to")]
    queued = [_date(meta.get("from", start)), _date(meta.get("to", end))]
    shown = [_date(grid.get("NinjaScriptBasePropertyGridEditorPDEX_" + k)) for k in ("From", "To")]
    checks.add("date_range_exact", start and end and [start, end] == dates == queued == shown)

    def setting(name, expected, applied, key, norm=str):
        value = grid.get(key)
        checks.add(name, norm(applied) == norm(value) == norm(expected), f"applied={applied!r}, grid={value!r}")

    period, prefix = "BarsPeriodPropertyGridEditorPDEX_PDEX_", "StrategyBasePropertyGridEditorPDEX_"
    setting("bar_type_minute", "Minute", meta.get("bar_type_applied"), "PART_editor", _param)
    setting("bar_value_1", 1, meta.get("bar_value_applied"), period + "Value", _decimal)
    checks.add("market_data_type_last", grid.get(period + "MarketDataType") == "Last")
    checks.add("backtest_type_backtest", grid.get("StrategyAnalyzerTabPropertiesPropertyGridEditorBacktestType") == "Backtest")
    setting("trading_hours", expected_trading_hours, meta.get("trading_hours_applied"), prefix + "TradingHoursInstance")
    setting("tick_replay_off", False, meta.get("tick_replay_applied"), prefix + "IsTickReplay", _param)
    fill = meta.get("fill_resolution_applied", "Standard" if dump else None)
    setting("fill_resolution_standard", "Standard", fill, prefix + "OrderFillResolution")
    base, params, requested = (meta[k] if isinstance(meta.get(k), dict) else {}
                               for k in ("base_settings_applied", "params_applied", "params"))
    required = base or (not dump and "base_settings" in meta)
    for name, key, value in (("slippage_zero", "Slippage", 0), ("fill_limit_on_touch_false", "IsFillLimitOnTouch", False)):
        setting(name, value, base.get(key) if required else value, prefix + key, _param)

    calc = [v for source in (grid, base) for k, v in source.items() if "calculate" in str(k).lower()]
    calc.extend(meta[k] for k in ("calculate", "calculate_applied", "Calculate") if k in meta)
    detail = f"verified_in_meta ({len(calc)} field(s))" if calc else "absent_in_nt8_grid_verify_in_output_build_line"
    checks.add("calculate_on_bar_close", all(map(_on_close, calc)), detail)
    checks.add("runner_no_param_drift", meta.get("params_missing") in (None, []) and
               all(meta.get(k) in (None, {}) for k in ("param_mismatch", "settings_off")))
    notes = meta.get("notes") or []
    checks.add("output_capture_clean", not any(isinstance(n, dict) and "output_capture_error" in n for n in notes))
    for key, expected in (expected_params or {}).items():
        field = f"{strategy}PropertyGridEditorPDEX_{key}"
        grid_ok = field in grid and _param(grid[field]) == _param(expected)
        applied_ok = _param(params[key]) == _param(expected) if key in params else key not in requested
        checks.add(f"param.{key}", grid_ok and applied_ok, f"grid_match={grid_ok}, applied_match={applied_ok}")

    errors = meta.get("ntlog_errors") or []
    tokens = (strategy, "FastEval50K", "FastFunded50K", "BarDump")
    lines = map(str, errors) if isinstance(errors, list) else ()
    count = sum(1 for s in lines if _FORBIDDEN_NTLOG_RE.search(s) or any(t in s for t in tokens))
    checks.add("ntlog_errors_zero", isinstance(errors, list) and count == 0, f"forbidden_count={count}")
    return checks.result(strategy=strategy, instrument=applied or instrument, meta_status=status, calculate_check=detail,
                         ntlog_forbidden_count=count, **{"from": dates[0], "to": dates[1]})

def verify_output(output_path: str | Path, expected_build_prefix: str, require_funded_complete_date: str | None = None,
                  *, expected_exceptions: bool | None = None,
                  expected_range_line: str | None = None) -> dict[str, Any]:
    path, checks = Path(output_path), _Checks()
    try:
        lines = [s.strip() for s in path.read_text(encoding="utf-8-sig", errors="replace").splitlines()]
    except OSError as exc:
        checks.add("output_file_readable" if path.is_file() else "output_file_exists", False, type(exc).__name__)
        return checks.result(build_line_found=False, build_mvid_present=False, forbidden_hits_count=0)

    requested = _date(require_funded_complete_date) if require_funded_complete_date is not None else None
    withheld_pat = (rf"FastFunded50K: funded range FAILED, final settlement withheld, requested ({_DAY}), "
                    rf"primary ({_DAY}), secondary ({_DAY}), historical data exceptions=(True|False)")
    canonical_withheld = None
    if requested and expected_range_line is not None:
        wm = re.fullmatch(withheld_pat, expected_range_line)
        if (wm and wm[1] == wm[2] == wm[3] == requested
                and (expected_exceptions is None or expected_exceptions is (wm[4] == "True"))):
            canonical_withheld = expected_range_line

    def category(line):
        if canonical_withheld is not None and line == canonical_withheld:
            return None
        return next((name for name, rule in _FORBIDDEN_OUTPUT_RULES.items() if re.search(rule, line, re.I)), None)
    hits = [dict(line_number=i, category=hit) for i, line in enumerate(lines, 1) if (hit := category(line))]
    checks.add("zero_forbidden_lines", not hits, f"hits={len(hits)}")
    stem = expected_build_prefix.strip().removesuffix(", module").strip()
    build = re.compile(rf"{re.escape(stem.partition(' ')[0])}\s+v\d+,\s*module\s+")
    exact = re.compile(rf"{re.escape(stem)},\s*module\s+{_UUID},\s*Calculate=(\S+)")
    builds = [line for line in lines if build.match(line)]
    matches = [m[1] for line in builds if (m := exact.fullmatch(line))]
    calc = matches[-1] if matches else None
    checks.add("build_line_exact", len(builds) == 1 and _on_close(calc), f"strategy_build_lines={len(builds)}")

    complete = exceptions = None
    if require_funded_complete_date is not None:
        checks.add("funded_complete_date_valid", requested, f"requested={requested}")
        ranges = [s for s in lines if s.startswith(("FastFunded50K: funded range ", "FastEval50K: funded range "))]
        if expected_range_line is not None:
            exact_match = canonical_withheld is not None and len(ranges) == 1 and ranges[0] == canonical_withheld
            exceptions = exact_match and "historical data exceptions=True" in ranges[0]
            complete = False
            checks.add("funded_range_line_parity", exact_match, f"range_lines={len(ranges)}")
        else:
            pattern = (rf"FastFunded50K: funded range COMPLETE, requested ({_DAY}), primary ({_DAY}), secondary ({_DAY}), "
                       r"historical data exceptions=(True|False)")
            match = re.fullmatch(pattern, ranges[0]) if requested and len(ranges) == 1 else None
            exceptions = match and match[4] == "True"
            complete = bool(match and match[1] == match[2] == match[3] == requested
                            and (expected_exceptions is None or expected_exceptions is exceptions))
            checks.add("funded_range_complete_exact", complete, f"range_lines={len(ranges)}")
    return checks.result(build_prefix=stem, build_line_found=len(matches) == 1, build_line_count=len(builds),
                         build_mvid_present=bool(matches), build_calculate=calc, total_lines=len(lines),
                         forbidden_hits_count=len(hits), forbidden_hits_sample=hits[:10], funded_complete_date=requested,
                         funded_complete_verified=complete, historical_data_exceptions=exceptions)

_TRADES = "entry_time exit_time side n entry exit type account x_after why stop_ticks target_ticks floor yardstick"
_ALIASES = {"typ": "type", "acc": "account", "stop_t": "stop_ticks"}

def _timestamp(text):
    if _TIMESTAMP.fullmatch(text):
        with suppress(ValueError):
            datetime.fromisoformat(text)
            return text.rstrip("0").rstrip(".") if "." in text else text

def _read_csv(path, payouts=False):
    lines = Path(path).read_text(encoding="utf-8-sig").splitlines()
    markers = [s for s in lines if s.startswith("#")]
    if markers and (not payouts or any(not s.startswith("# HISTORICAL DATA EXCEPTION ") for s in markers)):
        raise ValueError("unexpected CSV comment")
    reader = csv.reader(s for s in lines if s.strip() and not s.startswith("#"))
    header = [_ALIASES.get(h, h) for h in map(str.strip, next(reader, []))]
    if not header or len(header) != len(set(header)):
        raise ValueError("missing or duplicate header columns")
    return set(header), [dict(zip(header, map(str.strip, row), strict=True)) for row in reader], markers

def _compare(nt8, driver, *, payouts=False, funded=False, allow_empty=False, compare_markers=True):
    stats = {} if payouts else {"is_funded": bool(funded)}
    counts = dict(nt8_rows=0, driver_rows=0)
    def fail(reason, **details):
        return _verdict(False, diffs_count=1, first_mismatch=dict(reason=reason, **details), **counts, **stats)
    tables = []
    for side, path in (("nt8", nt8), ("driver", driver)):
        try:
            tables.append(_read_csv(path, payouts))
        except (OSError, ValueError, csv.Error) as exc:
            return fail(side + "_parse_error", detail=type(exc).__name__ if isinstance(exc, OSError) else str(exc))
        counts[side + "_rows"] = len(tables[-1][1])
    (nt_cols, left, markers), (drv_cols, right, other) = tables
    fields = ("date account amount balance_after" if payouts else _TRADES).split()
    extras = {"target_ticks", "yardstick"}
    missing = set(fields) - (nt_cols & drv_cols)
    if funded and missing and missing <= extras:
        if any(len(header & extras) == 1 for header in (nt_cols, drv_cols)):
            return fail("incomplete_trade_header")
        fields = [f for f in fields if f not in extras]
    elif missing:
        return fail("missing_required_columns", nt8_missing=sorted(missing - nt_cols), driver_missing=sorted(missing - drv_cols))
    stats["compared_fields"] = fields
    if not payouts and not allow_empty and (not left or not right):
        return fail("empty_trade_csv", **counts)

    first, diffs = None, abs(len(left) - len(right))
    if payouts:
        sizes = dict(nt8_markers_count=len(markers), driver_markers_count=len(other))
        stats.update(sizes, markers_match=markers == other)
        if compare_markers and markers != other:
            first = dict(reason="exception_markers_mismatch", nt8_markers=markers, driver_markers=other, **sizes)
            diffs += 1
    summary = {"account": [], "x_after": [], "amount": []}
    for i, (row, ref) in enumerate(zip(left, right)):
        for field in fields:
            if field == "date":
                x, y = (s if re.fullmatch(_DAY, s) else None for s in (row[field], ref[field]))
                kind = "date"
            else:
                kind, parse = ("timestamp", _timestamp) if field.endswith("_time") else ("decimal", _decimal)
                x, y = parse(row[field]), parse(ref[field])
            valid = x is not None and y is not None
            if valid and field in summary:
                summary[field].append(x)
            if valid and x == y:
                continue
            diffs += 1
            if first is None:
                first = dict(row_index=i, field=field, nt8_value=str(x) if valid else row[field],
                             driver_value=str(y) if valid else ref[field])
                if not valid:
                    first["reason"] = "invalid_" + kind
                elif kind == "decimal":
                    first["delta"] = str(x - y)
                if kind == "decimal" or (kind == "timestamp" and valid):
                    first[fields[0]] = row[fields[0]]
    common = min(len(left), len(right))
    if len(left) != len(right) and first is None:
        first = dict(row_index=common, reason="row_count_mismatch", **counts)
    if payouts:
        stats.update(total_payout_usd=f"{sum(summary['amount']):.2f}")
    else:
        stats.update(distinct_accounts=len(set(summary["account"])),
                     final_x_after=f"{summary['x_after'][-1]:.2f}" if summary["x_after"] else None)
    return _verdict(not diffs, diffs_count=diffs, first_mismatch=first, fields_compared_count=common * len(fields),
                    **counts, **stats)

def compare_trade_csvs(nt8_trades_csv: str | Path, driver_trades_csv: str | Path, is_funded: bool = False,
                       *, allow_empty: bool = False) -> dict[str, Any]:
    return _compare(nt8_trades_csv, driver_trades_csv, funded=is_funded, allow_empty=allow_empty)

def compare_payout_csvs(nt8_payouts_csv: str | Path, driver_payouts_csv: str | Path,
                        *, compare_markers: bool = True) -> dict[str, Any]:
    return _compare(nt8_payouts_csv, driver_payouts_csv, payouts=True, compare_markers=compare_markers)

def verify_bar_trade_linkage(bardump_csv: str | Path, trades_csv: str | Path) -> dict[str, Any]:
    """Stream BarDump, retaining OHLC only at trade timestamps."""
    count, first, last, bars = 0, None, None, {}
    def fail(reason, **details):
        return _verdict(False, checked_trades=0, bardump_rows=count, mismatch_count=1,
                        first_mismatch=dict(reason=reason, **details))

    try:
        _, rows, _ = _read_csv(trades_csv)
        trades = [[(_timestamp(r.get(k + "_time", "")), _decimal(r.get(k))) for k in ("entry", "exit")] for r in rows]
        needed = {stamp for trade in trades for stamp, _ in trade}
        if not trades or None in needed or any(price is None for trade in trades for _, price in trade):
            return fail("empty trades_csv or invalid timestamp or price")
        with Path(bardump_csv).open(encoding="utf-8-sig", newline="") as source:
            reader = csv.reader(source)
            names = [h.strip().lower() for h in next(reader, [])]
            columns = ["time", "open", "high", "low", "close"]
            if "time" not in names and len(names) in (5, 6, 7):
                names = columns if len(names) == 5 else ["bar", *columns, "volume"][-len(names):]
                source.seek(0)
            if len(set(names)) != len(names) or not set(columns) <= set(names):
                return fail("missing or duplicate header columns in bardump_csv")
            time, *prices = map(names.index, columns)
            for count, row in enumerate(filter(bool, reader), 1):
                if len(row) != len(names):
                    return fail("malformed_bar_row", bar_row_index=count - 1)
                last = _timestamp(row[time].strip())
                if last is None:
                    return fail("invalid_bar_timestamp", bar_row_index=count - 1)
                first = first or last
                if last not in needed:
                    continue
                ohlc = tuple(_decimal(row[j]) for j in prices)
                if None in ohlc:
                    return fail("invalid_bar_ohlc", time=last, bar_row_index=count - 1)
                opening, high, low, close = ohlc
                if not (low <= opening <= high and low <= close <= high):
                    return fail("inconsistent_bar_ohlc", time=last, **dict(zip(columns[1:], map(str, ohlc))))
                if bars.setdefault(last, ohlc) != ohlc:
                    return fail("conflicting_duplicate_bar", time=last)
    except (OSError, ValueError, csv.Error) as exc:
        return fail(type(exc).__name__)
    if not count:
        return fail("bardump_csv has 0 bar rows")

    def mismatch(entry, exit):
        if entry[0] > exit[0]:
            return dict(reason="exit_before_entry", entry_time=entry[0], exit_time=exit[0])
        for leg, (stamp, price) in (("entry", entry), ("exit", exit)):
            detail = {leg + "_time": stamp, leg: str(price)}
            if stamp not in bars:
                return dict(reason=f"missing_{leg}_bar", **detail)
            _, high, low, _ = bars[stamp]
            if not low <= price <= high:
                return dict(reason=f"{leg}_outside_bar_range", bar_low=str(low), bar_high=str(high), **detail)

    errors = [dict(row_index=i, **error) for i, trade in enumerate(trades) if (error := mismatch(*trade))]
    return _verdict(not errors, checked_trades=len(trades), unique_trade_timestamps=len(needed),
                    matched_timestamps=len(bars), bardump_rows=count, first_bar_time=first, last_bar_time=last,
                    mismatch_count=len(errors), first_mismatch=errors[0] if errors else None)

def _check_all_passed(checks):
    found, pending = False, [checks]
    while pending:
        item = pending.pop()
        if isinstance(item, Mapping):
            if item.get("passed", True) is not True or item.get("status", "PASS") not in ("PASS", "OK"):
                return False
            found |= item.get("passed") is True
            pending.extend(item.values())
        elif isinstance(item, (list, tuple)):
            pending.extend(item)
    return found

def _pin(path, base):
    if path is None:
        return dict(present=False, path=None, sha256=None, size_bytes=None)
    path = Path(path).resolve()
    if not path.is_file():
        raise FileNotFoundError(path.name)
    root = next((p for p in path.parents if p == base or (len(p.parts) >= 3 and p in base.parents)), path.parent)
    label = path.relative_to(root).as_posix()
    with path.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    return dict(present=True, path=label if _sanitize_text(label) == label else path.name,
                sha256=digest, size_bytes=path.stat().st_size)

def write_gate_b_manifest(out_path: str | Path, artifacts_dict: Mapping[str, str | Path | None],
                          status: str, checks: Any) -> dict[str, Any]:
    if status not in ALLOWED_GATE_STATUSES:
        raise ValueError(f"Invalid Gate B status {status!r}")
    if status == "PASS" and (not artifacts_dict or None in artifacts_dict.values() or not _check_all_passed(checks)):
        raise ValueError("PASS requires every artifact and explicit passing checks")
    dest = Path(out_path)
    artifacts = {k: _pin(path, dest.resolve().parent) for k, path in sorted(artifacts_dict.items())}
    manifest = dict(schema_version="1.0", gate="B", status=status, artifacts=artifacts, checks=checks,
                    generated_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    payload = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    if _sanitize_text(payload) != payload:
        raise ValueError("Refusing to write manifest containing private identifiers")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as folder:
        tmp = Path(folder) / "manifest.json"
        tmp.touch(mode=0o600)
        tmp.write_text(payload, encoding="utf-8")
        tmp.replace(dest)
    return manifest

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python3 -m harness.gate_b_verify")
    meta = parser.add_subparsers(required=True).add_parser("verify-meta")
    for key in ("meta", "strategy", "instrument", "from", "to"):
        meta.add_argument("--" + key, required=True, dest="start" if key == "from" else key)
    meta.add_argument("--not-before")
    meta.add_argument("--trading-hours", default=_HOURS)
    meta.add_argument("--params", type=json.loads, default={})
    meta.add_argument("--param", action="append", default=[])
    args = parser.parse_args(argv)
    if not isinstance(args.params, dict):
        raise ValueError("--params must be a JSON object")
    args.params.update((k.strip(), v) for k, v in (item.split("=", 1) for item in args.param))
    result = verify_meta(args.meta, args.strategy, args.instrument, args.start, args.to, args.params,
                         not_before=args.not_before, expected_trading_hours=args.trading_hours)
    print(json.dumps(result, indent=2, sort_keys=True))
    return int(not result["passed"])

if __name__ == "__main__":
    raise SystemExit(main())
