#!/usr/bin/env python3
"""Quantitative execution, model drift, cash and reliability scorecards."""

from __future__ import annotations

import json
import math
import os
import re
import shutil
import statistics
import sys
from collections import Counter, defaultdict
from contextlib import closing
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path

import drift_audit
import schema
import store
from ingest import FILL_IDENTITY, FILL_MEASUREMENTS, Parser


def ratio(top, bottom):
    return top / bottom if bottom else None


def quantile(ordered, p):
    if not ordered:
        return None
    pos = (len(ordered) - 1) * p
    lo, hi = math.floor(pos), math.ceil(pos)
    return ordered[lo] + (ordered[hi] - ordered[lo]) * (pos - lo)


def stats(values):
    ordered = sorted(x for x in values if x is not None)
    return {
        "n": len(ordered),
        "mean": statistics.fmean(ordered) if ordered else None,
        "median": quantile(ordered, 0.50),
        "p95": quantile(ordered, 0.95),
        "max": ordered[-1] if ordered else None,
    }


def wilson(wins, n):
    if not n:
        return [None, None]
    z = 1.959963984540054
    p = wins / n
    center = p + z * z / (2 * n)
    half = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n)
    return [(center + sign * half) / (1 + z * z / n) for sign in (-1, 1)]


def values(rows, key):
    return [r[key] for r in rows if r[key] is not None]


def total(rows, key):
    nums = values(rows, key)
    return math.fsum(nums) if nums else None


def execution(trades, tick):
    slip = {}
    for name, reason in (
        ("entry", None),
        ("exit", None),
        ("stop", "StopLoss"),
        ("target", "ProfitTarget"),
        ("FPX", "FPX"),
    ):
        field = "entry_slip_ticks" if name == "entry" else "exit_slip_ticks"
        sample = [
            r for r in trades if r[field] is not None and (not reason or r["exit_reason"] == reason)
        ]
        slip[name] = {
            "ticks": stats(r[field] for r in sample),
            "usd": stats(r[field] * r["qty_filled"] * tick for r in sample if r["qty_filled"]),
        }
    fills = values(trades, "fill_count")
    partial = [r for r in trades if r["qty_requested"] and r["qty_filled"] is not None]
    fees = [r for r in trades if r["actual_fee_usd"] is not None and r["qty_filled"]]
    contracts = sum(r["qty_filled"] for r in fees)
    favorable = [
        r
        for r in trades
        if r["qty_filled"] and r["mfe_ticks"] is not None and r["gross_usd"] is not None
    ]
    adverse = [
        r
        for r in trades
        if r["qty_filled"] and r["mae_ticks"] is not None and (r["gross_usd"] or 0) < 0
    ]
    both = [r for r in favorable if r["mae_ticks"] is not None]

    def excursion(rows, name):
        return math.fsum(r[name] * tick * r["qty_filled"] for r in rows)

    return {
        "slippage": slip,
        "fill_sample": len(fills),
        "max_fills": max(fills, default=None),
        "multi_fill_rate": ratio(sum(x > 1 for x in fills), len(fills)),
        "partial_fill_rate": ratio(
            sum(r["qty_filled"] < r["qty_requested"] for r in partial), len(partial)
        ),
        "entry_span_ms": stats(values(trades, "entry_span_ms")),
        "fee_contracts": contracts,
        "fee_per_rt_usd": ratio(math.fsum(r["actual_fee_usd"] for r in fees), contracts),
        "modeled_rt_usd": 2.0,
        "ceiling_rt_usd": 2.90,
        "mfe_capture": ratio(
            math.fsum(r["gross_usd"] for r in favorable), excursion(favorable, "mfe_ticks")
        ),
        "mae_loss_capture": ratio(
            -math.fsum(r["gross_usd"] for r in adverse), excursion(adverse, "mae_ticks")
        ),
        "mfe_mae_ratio": ratio(excursion(both, "mfe_ticks"), excursion(both, "mae_ticks")),
    }


# Stages in the order they happen. Entry stages from save to enter add up to total.
WATERFALL = {
    "entry_dispatch": (
        "Entry",
        "barToSub watch recon save brackets check enter total barLag".split(),
    ),
    "exit_dispatch": ("Scheduled exit", "barToExit prep exitCall barLag".split()),
    "startup_prep": ("Startup", ["prep"]),
    "fill_latency": ("Fill", ["fillToStop", "exitToFill"]),
}
# Verified inclusive non-emitting production release ranges (none emit signal_eval/order_submit/fill_exec).
# FastEval50K v31-v34 used the FastPass50K identity; FastEval50K begins at v35.
NON_GRANULAR_VERSION_RANGES = {
    "FastEval50K": (35, 49),
    "FastFunded50K": (1, 10),
    "FastEval50K_MFFU": (1, 3),
    "FastFunded50K_MFFU": (1, 3),
}


def _is_verified_non_granular_build(bot, build):
    rng = NON_GRANULAR_VERSION_RANGES.get(bot)
    if rng is None or not isinstance(build, str):
        return False
    m = re.fullmatch(r"v([1-9]\d*)", build)
    if not m:
        return False
    ver = int(m[1])
    return rng[0] <= ver <= rng[1]


def latency(rows):
    """Milliseconds per stage of every timing line. One prep is an exit check, the other startup work."""
    return {
        kind: {
            stage: stats(r[store.snake(stage + "Ms")] for r in rows if r["kind"] == kind)
            for stage in stages
        }
        for kind, (_, stages) in WATERFALL.items()
    }


def _fill_samples(rows):
    identity = tuple(map(store.snake, FILL_IDENTITY))
    measurements = tuple(map(store.snake, FILL_MEASUREMENTS))
    groups = defaultdict(lambda: defaultdict(dict))
    for row in rows:
        if row["kind"] != "fill_latency":
            continue
        key = tuple(row[k] for k in identity)
        evidence = frozenset((k, row[k]) for k in measurements if row[k] is not None)
        groups[key][row["build"]][evidence] = row
    for builds in groups.values():
        unknown = builds.pop(None, {})
        if len(builds) == 1:
            build, known = next(iter(builds.items()))
            attributed = tuple(known)
            for evidence, row in unknown.items():
                if any(previous < evidence for previous in attributed):
                    row = dict(row, build=build)
                known.setdefault(evidence, row)
        elif unknown:
            builds[None] = {e: r for e, r in unknown.items() if not any(e in group for group in builds.values())}
        for samples in builds.values():
            for evidence, row in samples.items():
                # A replay supersedes a sample only if every measured value agrees.
                if not any(evidence < other for other in samples):
                    yield row


def _timing_summary(rows):
    stages = latency(rows)
    fills = [r for r in rows if r["kind"] == "fill_latency"]
    return {
        "latency_ms": stages,
        "startup_methods": stats(values(rows, "prep_prepared")),
        "fill_latency_samples": len(fills),
        "fill_to_stop_ms": stages["fill_latency"]["fillToStop"],
        "exit_to_fill_ms": stages["fill_latency"]["exitToFill"],
        "missing_working_stops": sum(values(fills, "missing_working_stops")),
    }


def performance(trades, sessions, active_days, tick):
    pnl = values(trades, "net_actual_usd")
    wins, losses = [x for x in pnl if x > 0], [-x for x in pnl if x < 0]
    risks = [
        r for r in trades if r["net_actual_usd"] is not None and r["qty_filled"] and r["stop_ticks"]
    ]
    paired = [
        r["net_actual_usd"] - r["net_modeled_usd"]
        for r in trades
        if r["net_actual_usd"] is not None and r["net_modeled_usd"] is not None
    ]
    slots = Counter(r["slot"] or "Unknown" for r in trades)
    return {
        "trades": len(trades),
        "priced_trades": len(pnl),
        "wins": len(wins),
        "win_rate": ratio(len(wins), len(pnl)),
        "wilson_95": wilson(len(wins), len(pnl)),
        "profit_factor": ratio(math.fsum(wins), math.fsum(losses)),
        "no_losses_with_profit": bool(wins and not losses),
        "net_actual_usd": math.fsum(pnl) if pnl else None,
        "expectancy_usd": ratio(math.fsum(pnl), len(pnl)),
        "expectancy_per_risk_usd": ratio(
            math.fsum(r["net_actual_usd"] for r in risks),
            math.fsum(r["qty_filled"] * tick * r["stop_ticks"] for r in risks),
        ),
        "paired_trades": len(paired),
        "drift_usd": math.fsum(paired) if paired else None,
        "eod_drift_usd": total(sessions, "drift_usd"),
        "sessions": len(sessions),
        "trading_days": active_days,
        "by_slot": {
            s: {"trades": slots[s], "per_day": ratio(slots[s], active_days)}
            for s in sorted(set(schema.SLOTS) | slots.keys())
        },
    }


def blocked_attribution(rows):
    deduped = []
    seen_bar_gaps = set()
    for r in rows:
        reason = r["reason"]
        if reason == "BarGap":
            keys = set(r.keys()) if hasattr(r, "keys") else set()
            bm = r["bar_minute"] if "bar_minute" in keys else None
            if bm is not None:
                sig = (
                    r["trading_date"] if "trading_date" in keys else None,
                    r["alias"] if "alias" in keys else None,
                    r["bot"] if "bot" in keys else None,
                    r["slot"],
                    bm,
                )
                if sig in seen_bar_gaps:
                    continue
                seen_bar_gaps.add(sig)
        deduped.append(r)
    grouped = Counter((r["reason"], r["slot"] or "Unknown") for r in deduped)
    reasons = Counter(r["reason"] for r in deduped)
    return {
        "total": len(deduped),
        "by_reason": dict(sorted(reasons.items(), key=lambda p: (-p[1], p[0]))),
        "by_slot": dict(Counter(r["slot"] or "Unknown" for r in deduped)),
        "breakdown": [
            {"reason": reason, "slot": slot, "count": n}
            for (reason, slot), n in sorted(grouped.items(), key=lambda p: (-p[1], p[0]))
        ],
        "top_reason": min(reasons, key=lambda r: (-reasons[r], r)) if reasons else None,
    }


def economics(ledger, start, end):
    groups = defaultdict(list)
    for row in ledger:
        groups[row["firm"]].append(row)
    out = {}
    for firm, rows in sorted(groups.items()):
        passes = sum(r["phase"] == "eval" and r["status"] == "pass" for r in rows)
        fails = sum(r["phase"] == "eval" and r["status"] == "fail" for r in rows)
        costs = {k: total(rows, k) or 0 for k in ("eval_cost_usd", "reset_cost_usd", "vps_cost_usd")}
        cost = math.fsum(costs.values())
        payout = total(rows, "payout_usd") or 0
        count = sum(r["payout_usd"] > 0 for r in rows)
        dates = [date.fromisoformat(r["trading_date"]) for r in rows]
        span = ((end or max(dates)) - (start or min(dates))).days + 1
        out[firm] = {
            **costs,
            "passes": passes,
            "fails": fails,
            "pass_rate": ratio(passes, passes + fails),
            "cost_usd": cost,
            "cost_per_pass_usd": ratio(cost, passes),
            "payout_usd": payout,
            "payouts": count,
            "net_cash_usd": payout - cost,
            "roi": ratio(payout - cost, cost),
            "days": span,
            "payouts_per_30d": count * 30 / span,
            "payout_usd_per_30d": payout * 30 / span,
        }
    return out


def _ops_restarts(ops):
    """Chronological same-host restart count, carrying last known start time across missing samples.

    Only falls back to anonymous (source,) grouping when every PID-bearing observation lacks an alias.
    """
    has_named = any(row["nt_pid"] is not None and row["alias"] for row in ops)
    groups = defaultdict(list)
    for row in ops:
        pid = row["nt_pid"]
        if pid is None:
            continue
        alias = row["alias"]
        source = row["source"]
        if has_named and not alias:
            continue
        key = (alias, source) if alias else ("", source)
        groups[key].append((row["ts"] or "", pid, row["nt_start_time_utc"]))
    comparable_pairs = 0
    restarts = 0
    for samples in groups.values():
        samples.sort(key=lambda item: item[0])
        if len(samples) < 2:
            continue
        last_pid = samples[0][1]
        last_start = samples[0][2]
        for _, pid, start_utc in samples[1:]:
            comparable_pairs += 1
            if pid != last_pid:
                restarts += 1
                last_pid = pid
                last_start = start_utc
            else:
                if start_utc and last_start and start_utc != last_start:
                    restarts += 1
                if start_utc:
                    last_start = start_utc
    return restarts if comparable_pairs > 0 else None


def _timestamp_ticks(raw):
    if not isinstance(raw, str) or not raw.strip():
        return None
    try:
        return schema.parse_log_ts_100ns(raw)[1]
    except (ValueError, OverflowError):
        return None


def _count_incidents(safety, kind, *, ignore_legacy=False, window_s=120.0):
    """Deduplicate adjacent safety events within window_s per (firm, alias, bot, kind)."""
    window_ticks = int(round(window_s * 10_000_000))
    grouped = defaultdict(list)
    unparseable = 0
    for r in safety:
        if r["kind"] != kind:
            continue
        if ignore_legacy and r["legacy"] == 1:
            continue
        ticks = _timestamp_ticks(r["ts"])
        if ticks is None:
            unparseable += 1
            continue
        grouped[(r["firm"] or "", r["alias"] or "", r["bot"] or "")].append(ticks)
    incidents = unparseable
    for times in grouped.values():
        times.sort()
        prev = None
        for cur in times:
            if prev is None or (cur - prev) > window_ticks:
                incidents += 1
            prev = cur
    return incidents


def _host_disk_free_bytes():
    probe_dir = store.state_dir()
    try:
        while not probe_dir.exists() and probe_dir != probe_dir.parent:
            probe_dir = probe_dir.parent
        return shutil.disk_usage(probe_dir).free
    except OSError:
        return None


def operations(ops, safety, observations):
    kinds = Counter(r["kind"] for r in safety)
    ordered = sorted(ops, key=lambda r: r["ts"] or "")
    nt_rows = [r for r in ordered if r["nt_pid"] is not None]
    latest_nt = nt_rows[-1] if nt_rows else None
    disconnects = _count_incidents(safety, "DISCONNECT", ignore_legacy=True)
    holds = _count_incidents(safety, "HOLD", ignore_legacy=False)
    free_bytes = _host_disk_free_bytes()
    return {
        "checks": len(ops),
        "sources": dict(Counter(r["source"] for r in ops)),
        "ssh_rtt_ms": stats(values(ops, "ssh_rtt_ms")),
        "watcher_latency_ms": stats(values(ops, "watcher_latency_ms")),
        "max_abs_ntp_ms": max(map(abs, values(ops, "ntp_offset_ms")), default=None),
        "peak_ram_mb": max(values(ops, "nt_working_set_mb"), default=None),
        "min_disk_gb": min(values(ops, "disk_free_gb"), default=None),
        "host_disk_free_bytes": free_bytes,
        "host_disk_free_gb": round(free_bytes / 1024**3, 2) if free_bytes is not None else None,
        "nt_priority_classes": dict(Counter(values(ops, "nt_priority_class"))),
        "logical_processors": sorted(set(values(ops, "logical_processor_count"))),
        "latest_nt_pid": latest_nt["nt_pid"] if latest_nt else None,
        "latest_nt_priority": latest_nt["nt_priority_class"] if latest_nt else None,
        "latest_nt_start_utc": latest_nt["nt_start_time_utc"] if latest_nt else None,
        "nt_restarts": _ops_restarts(ops),
        "disconnects": disconnects,
        "legacy_only_disconnects": bool(kinds["DISCONNECT"] and not disconnects),
        "holds": holds,
        "unresolved_recoveries": sum(
            r["kind"] == "RECOVERY" and not schema.recovered(r) for r in safety
        ),
        "stale_events": kinds["WATCHDOG_STALE"],
        "stale_polls": sum(r["stale"] == 1 for r in ops),
        "disconnected_checks": sum(r["connected"] == 0 for r in ops),
        "pending_reboot_checks": sum(r["pending_reboot"] == 1 for r in ops),
        "sshd": dict(Counter(values(ops, "sshd_status"))),
        "updates": dict(Counter(values(ops, "update_status"))),
        "statuses": dict(Counter(values(ops, "status"))),
        "safety": dict(kinds),
        "legacy": dict(Counter(r["kind"] for r in observations)),
    }


def recommendations(e, p, blocks, ops, firms, floor, drift=None):
    actions = []

    def flag(priority, name, text):
        actions.append({"priority": priority, "flag": name, "action": text})

    audit = drift["summary"] if drift else {}
    if audit.get("parity_status") == "ALERT":
        flag(
            1,
            "MODEL_PARITY_MISMATCH",
            f"Live and model disagree on {', '.join(audit['flags'])}. Compare settings, bars and logs for those rows before the next session.",
        )
    n_total = audit.get("total_slip_measured") or 0
    mean_total = audit.get("mean_total_ticks")
    if (
        n_total >= drift_audit.MIN_PAUSE_STOP_FILLS
        and mean_total is not None
        and mean_total > drift_audit.STOP_LIMIT
    ):
        flag(
            1,
            "DRIFT_STOP",
            "Round-trip slippage averages above 15 ticks across 30+ complete fills. Stop until the cause is known.",
        )
    elif (
        n_total >= drift_audit.MIN_PAUSE_STOP_FILLS
        and mean_total is not None
        and mean_total > drift_audit.PAUSE_LIMIT
    ):
        flag(
            1,
            "DRIFT_PAUSE",
            "Round-trip slippage averages above 10 ticks across 30+ complete fills. Pause new sessions and review fills by slot and time.",
        )
    elif audit.get("overall_slip_regime") == "ACT":
        flag(
            1,
            "DRIFT_PAUSE",
            f"Round-trip slippage averages above the 99th-percentile normal range for {n_total} complete fills. Pause new sessions and review fills by slot and time.",
        )
    split_vorb_n = (audit.get("vorb_0900_entry_measured") or 0) + (
        audit.get("vorb_later_entry_measured") or 0
    )
    if split_vorb_n > 0:
        later_reg = audit.get("vorb_later_entry_regime")
        open_reg = audit.get("vorb_0900_entry_regime")
        if later_reg == "ACT" or open_reg == "ACT":
            flag(
                1,
                "VORB_SLIP_WARN",
                "VORB entries are outside the normal range, check fill timing and order type.",
            )
        elif later_reg == "WATCH":
            flag(
                2,
                "VORB_SLIP_WARN",
                "VORB entries are outside the normal range, check fill timing and order type.",
            )
    else:
        # Older documents lacking signalBar retain pooled VORB slippage alerts after select().
        vorb_regime = audit.get("vorb_entry_regime")
        if vorb_regime in ("WATCH", "ACT"):
            flag(
                1 if vorb_regime == "ACT" else 2,
                "VORB_SLIP_WARN",
                "VORB entries are outside the normal range, check fill timing and order type.",
            )
    vb2_regime = audit.get("vbreak2_entry_regime")
    if vb2_regime in ("WATCH", "ACT"):
        flag(
            1 if vb2_regime == "ACT" else 2,
            "VBREAK2_SLIP_WARN",
            "VBreak2 entries are outside the normal range, check fill timing and order type.",
        )
    maximum = (e.get("fill_to_stop_ms") or {}).get("max")
    missing_stops = e.get("missing_working_stops") or 0
    stop_alerts = []
    if maximum is not None and maximum > 2000.0:
        stop_alerts.append("fill-to-stop delays above 2,000 ms")
    if missing_stops > 0:
        stop_alerts.append("missing Working stop-order callback evidence")
    if stop_alerts:
        flag(
            1,
            "STOP_PLACEMENT_SLOW",
            f"Review {' and '.join(stop_alerts)} against broker records.",
        )
    free_bytes = ops.get("host_disk_free_bytes")
    if free_bytes is not None and free_bytes < 10 * 1024**3:
        flag(1, "HOST_DISK_LOW", "Less than 10 GiB free on the telemetry host. Review storage usage.")
    if ops["disconnects"] or ops["holds"] or ops["disconnected_checks"]:
        flag(
            1,
            "CONNECTIVITY_OR_HOLD",
            "Reconcile HOLD and connection times with open orders and recovery logs.",
        )
    if ops["stale_polls"] or ops["stale_events"]:
        flag(
            1, "WATCHER_STALE", "Compare stale polls with watcher duration, host load and SSH latency."
        )
    expected_priority = os.environ.get("ATS_EXPECTED_NT_PRIORITY", "High")
    if any(p != expected_priority for p in ops.get("nt_priority_classes", {})):
        flag(
            1,
            "NT_PRIORITY_DRIFT",
            f"Observed NinjaTrader priority class {tally(ops['nt_priority_classes'])} differs from expected {expected_priority}.",
        )
    if (ops.get("nt_restarts") or 0) > 0:
        flag(
            2,
            "NT_PROCESS_RESTART",
            f"Observed {ops['nt_restarts']} NinjaTrader process restart(s) in this window; verify priority class and clean startup.",
        )
    if (
        any(k != "RUNNING" for k in ops["sshd"])
        or ops["pending_reboot_checks"]
        or any(k in {"ERROR", "FAILED", "PENDING", "REBOOT_REQUIRED"} for k in ops["updates"])
    ):
        flag(
            1,
            "OPS_MAINTENANCE",
            "Review service and update evidence before scheduling off-session maintenance.",
        )
    if any(k in {"RED", "ERROR", "FAIL", "FAILED", "CRITICAL", "UNHEALTHY"} for k in ops["statuses"]):
        flag(
            1, "CHECK_FAILED", "Review failed watcher checks against the corresponding safety timeline."
        )
    if (e["slippage"]["stop"]["ticks"]["mean"] or 0) > 2:
        flag(
            2,
            "SLIPPAGE_HIGH",
            "Inspect stop fills by time and slot. Replay with the measured adverse ticks.",
        )
    if (e["fee_per_rt_usd"] or 0) > e["ceiling_rt_usd"]:
        flag(1, "FEE_ABOVE_CEILING", "Reconcile contract counts and all-in fees against statements.")
    if (e["fee_per_rt_usd"] or 0) > e["modeled_rt_usd"]:
        flag(2, "FEE_ABOVE_MODEL", "Reprice the comparison backtest with the realized round-turn fee.")
    if (e["multi_fill_rate"] or 0) > 0.25:
        flag(2, "FILL_FRAG_HIGH", "Compare entry spans and slippage by requested size and session.")
    if p["priced_trades"] >= 20 and p["wilson_95"][1] < floor:
        flag(
            2,
            "WINRATE_UNDER_BAND",
            "Compare matched signals and outcomes by slot against the reference cohort.",
        )
    if (p["drift_usd"] or 0) < 0:
        flag(
            2, "DRIFT_NEGATIVE", "Attribute paired net shortfall to fees, fills and model differences."
        )
    if p["paired_trades"] < p["trades"]:
        flag(
            2,
            "DRIFT_INCOMPLETE",
            "Collect both net values on each completion before interpreting drift.",
        )
    if blocks["top_reason"]:
        flag(
            3,
            "BLOCK_REVIEW",
            f"Audit {blocks['top_reason']} decisions by slot using offline counterfactuals.",
        )
    if any(f["net_cash_usd"] < 0 for f in firms.values()):
        flag(3, "CASH_NEGATIVE", "Check purchase, reset and VPS allocations against settled payouts.")
    if not p["trades"]:
        flag(3, "NO_TRADES", "Check source coverage and the date range before evaluating execution.")
    return sorted(actions, key=lambda x: x["priority"])


def _cumulative_gate_d(cumulative_drift, raw_drift, *, firm=None, bot=None, report_through=None):
    """Build private cumulative Gate D progress strictly from an all-history (scope.from is None) audit."""
    source = None
    for cand in (cumulative_drift, raw_drift):
        scope = cand.get("scope") if isinstance(cand, dict) else None
        if (
            isinstance(scope, dict)
            and "from" in scope
            and scope["from"] is None
            and isinstance(scope.get("through"), str)
            and scope["through"].strip()
        ):
            source = cand
            break
    if source is None:
        return {
            "status": "unavailable",
            "through": None,
            "qualified": None,
            "required": drift_audit.PUBLIC_BATCH_SIZE,
            "published_batch": None,
            "excluded_rows": None,
        }
    filtered = drift_audit.select(source, firm=firm, bot=bot)
    gd = filtered["summary"]["gate_d"]
    cum_through = filtered["scope"]["through"].strip()
    status = "stale" if (report_through and cum_through < report_through) else "ok"
    return {"status": status, "through": cum_through, **gd}


def _uncovered_intervals(sources, since, until):
    start = since or date.min
    end = until or datetime.now(schema.CT).date()
    spans = []
    for doc in sources:
        scope = doc.get("scope") or {}
        try:
            first = date.min if scope["from"] is None else date.fromisoformat(scope["from"])
            last = date.fromisoformat(scope["through"])
        except (KeyError, TypeError, ValueError):
            continue
        if first <= last:
            spans.append((first, last))
    gaps = []
    for first, last in sorted(spans):
        if first > end:
            break
        if first > start:
            gaps.append((start, first - timedelta(days=1)))
        if last >= end:
            start = None
            break
        start = max(start, last + timedelta(days=1))
    if start is not None and start <= end:
        gaps.append((start, end))
    return [
        {"from": first.isoformat() if first != date.min else None, "through": last.isoformat()}
        for first, last in gaps
    ]


def _entry_bar(row):
    try:
        if isinstance(row.get("entry_time"), str):
            entry = schema.parse_log_ts(row["entry_time"])
        elif row.get("hold_seconds") is not None and isinstance(row.get("ts"), str):
            # Wire completions truncate seconds. Mirror the audit's rounding at bar boundaries.
            entry = schema.parse_log_ts(row["ts"]) + timedelta(seconds=1 - row["hold_seconds"])
        else:
            return None
        return drift_audit.minute_of(entry, date.fromisoformat(row["trading_date"]))
    except (TypeError, ValueError, OverflowError):
        return None


def _same_execution(a, b):
    bars = _entry_bar(a), _entry_bar(b)
    if None not in bars:
        gap = abs(bars[0] - bars[1])
        if gap >= 30:
            return False
        if gap <= 1:
            return True
    prices = ("avg_entry_price", "avg_exit_price")
    if all(row.get(k) is not None for row in (a, b) for k in prices):
        return all(abs(Decimal(str(a[k])) - Decimal(str(b[k]))) < Decimal("0.000001") for k in prices)
    if a.get("net_actual_usd") is None or b.get("net_actual_usd") is None:
        return False
    if abs(Decimal(str(a["net_actual_usd"])) - Decimal(str(b["net_actual_usd"]))) > Decimal("0.01"):
        return False
    if not a.get("ts") or not b.get("ts"):
        return True
    exits = _timestamp_ticks(a["ts"]), _timestamp_ticks(b["ts"])
    return None not in exits and abs(exits[0] - exits[1]) <= 60 * 10_000_000


def _match_once(candidate, records, seen):
    for index, (row, prior) in enumerate(records):
        if index in seen or not _same_execution(candidate, row):
            continue
        seen.add(index)
        # A sparse legacy row can match two trades, one of which also has a precise wire match.
        if prior is None or _match_once(prior, records, seen):
            records[index] = row, candidate
            return True
    return False


def _log_trade(session, trade):
    return {
        "trading_date": session["tradingDate"],
        "alias": session.get("alias"),
        "bot": session.get("bot"),
        "slot": trade.get("slot"),
        "side": trade.get("side"),
        "ts": trade.get("liveExitTime"),
        "entry_time": trade.get("liveEntryTime"),
        "avg_entry_price": trade.get("liveAvgEntry"),
        "avg_exit_price": trade.get("liveAvgExit"),
        "net_actual_usd": trade["liveNetActualUSD"],
        "net_modeled_usd": trade.get("liveNetModeledUSD"),
        "actual_fee_usd": trade.get("liveActualFeeUSD"),
        "qty_filled": trade.get("liveQty"),
        "qty_requested": trade.get("liveQtyRequested"),
        "fill_count": trade.get("liveFillCount"),
        "entry_slip_ticks": trade.get("entrySlipTicks"),
        "exit_slip_ticks": trade.get("exitSlipTicks"),
        "exit_reason": trade.get("liveExitReason"),
        "stop_ticks": trade.get("liveStopTicks"),
        "entry_span_ms": None,
        "mfe_ticks": None,
        "mae_ticks": None,
        "gross_usd": None,
    }


def _merged_audit_sessions(sources, *, since=None, until=None, prefer_complete=False):
    """Merge audit sessions across sources, keeping one authoritative session per (day, alias, bot)."""
    first, last = str(since or date.min), str(until or date.max)
    sessions = {}
    for doc in sources:
        if not doc:
            continue
        stamp = _timestamp_ticks(doc.get("generatedUtc"))
        for session in doc.get("sessions", []):
            day = session.get("tradingDate")
            if not isinstance(day, str) or not first <= day <= last:
                continue
            key = day, session.get("alias"), session.get("bot")
            previous = sessions.get(key)
            if previous is not None:
                prev_stamp, prev_session = previous
                prev_complete = bool(prev_session.get("twin_audited"))
                curr_complete = bool(session.get("twin_audited"))
                if prefer_complete and prev_complete != curr_complete:
                    if prev_complete:
                        continue
                elif None not in (stamp, prev_stamp):
                    if stamp < prev_stamp:
                        continue
                    if stamp == prev_stamp and prev_complete and not curr_complete:
                        continue
                elif prev_complete and not curr_complete:
                    continue
            sessions[key] = stamp, session
    return [
        sess
        for _, sess in sorted(
            sessions.values(),
            key=lambda item: (
                item[1]["tradingDate"],
                item[1].get("firm") or "",
                item[1].get("alias") or "",
                item[1].get("bot") or "",
            ),
        )
    ]


def _scope_span(doc):
    scope = doc.get("scope") or {}
    try:
        first = date.min if scope.get("from") is None else date.fromisoformat(scope["from"])
        last = date.fromisoformat(scope["through"])
    except (KeyError, TypeError, ValueError):
        return None
    return (first, last) if first <= last else None


def _select_parity_drift(cumulative_drift, rolling_drift, *, start=None, end=None, firm=None, bot=None):
    """Select bounded parity evidence across cumulative and rolling audits with explicit coverage metadata."""
    sources = [doc for doc in (cumulative_drift, rolling_drift) if doc]
    if not sources:
        return None
    req_start = start or date.min
    req_end = end or datetime.now(schema.CT).date()
    overlapping = []
    for doc in sources:
        span = _scope_span(doc)
        if span is not None and span[0] <= req_end and span[1] >= req_start:
            overlapping.append((doc, span))

    def _freshness_key(item):
        doc, span = item
        covers_all = span[0] <= req_start and span[1] >= req_end
        stamp = _timestamp_ticks(doc.get("generatedUtc"))
        return (covers_all, stamp is not None, stamp or -1, span[1])

    if overlapping:
        base_doc, _ = max(overlapping, key=_freshness_key)
        src_from = None if any(sp[0] == date.min for _, sp in overlapping) else min(sp[0] for _, sp in overlapping).isoformat()
        src_through = max(sp[1] for _, sp in overlapping).isoformat()
        eff_through = min(req_end.isoformat(), src_through) if end is not None else src_through
        gen_candidates = [d.get("generatedUtc") for d, _ in overlapping if isinstance(d.get("generatedUtc"), str)]
        meta_docs = [d for d, _ in overlapping]
    else:
        base_doc = sources[-1]
        spans = [sp for d in sources if (sp := _scope_span(d)) is not None]
        src_from = (
            None
            if not spans or any(sp[0] == date.min for sp in spans)
            else min(sp[0] for sp in spans).isoformat()
        )
        src_through = max(sp[1] for sp in spans).isoformat() if spans else (base_doc.get("scope") or {}).get("through")
        eff_through = None
        gen_candidates = [d.get("generatedUtc") for d in sources if isinstance(d.get("generatedUtc"), str)]
        meta_docs = sources

    merged_sessions = _merged_audit_sessions(sources, since=start, until=end, prefer_complete=True)
    uncovered = _uncovered_intervals(sources, start, end)
    explicit_modes = {
        (d.get("scope") or {}).get("trading_mode")
        for d in meta_docs
        if (d.get("scope") or {}).get("trading_mode") is not None
    }
    combined_scope = {
        **(base_doc.get("scope") or {}),
        "from": src_from,
        "through": src_through,
        "source_from": src_from,
        "source_through": src_through,
    }
    if len(explicit_modes) == 1:
        combined_scope["trading_mode"] = next(iter(explicit_modes))
    elif len(explicit_modes) > 1:
        combined_scope.pop("trading_mode", None)
    combined = {
        **base_doc,
        "generatedUtc": max(gen_candidates, key=lambda g: _timestamp_ticks(g) or -1) if gen_candidates else base_doc.get("generatedUtc"),
        "incomplete_trades": max((int(d.get("incomplete_trades") or 0) for d in meta_docs), default=0),
        "unread_logs": max((int(d.get("unread_logs") or 0) for d in meta_docs), default=0),
        "scope": combined_scope,
        "sessions": merged_sessions,
    }
    return drift_audit.select(
        combined,
        start=start,
        end=end,
        firm=firm,
        bot=bot,
        uncovered_intervals=uncovered,
        effective_through=eff_through,
    )


def log_only_trades(sources, stored, *, since=None, until=None, firm=None, bot=None):
    """Reconcile cumulative then latest audit sessions against both kinds of stored completions."""
    sessions = _merged_audit_sessions(sources, since=since, until=until)
    if not sessions:
        return []

    def identity(row):
        return tuple(row.get(k) for k in ("trading_date", "alias", "bot", "slot", "side", "qty_filled"))

    available = defaultdict(list)
    for record in stored:
        row = dict(record)
        key = identity(row)
        if None not in key:
            available[key].append((row, None))
    unmatched = []
    for session in sessions:
        if session.get("idle") or firm not in (None, session.get("firm")) or bot not in (None, session.get("bot")):
            continue
        for trade in session["trades"]:
            if trade.get("source") != "legacy_log" or trade.get("liveNetActualUSD") is None:
                continue
            candidate = _log_trade(session, trade)
            if not _match_once(candidate, available[identity(candidate)], set()):
                unmatched.append(candidate)
    return unmatched


def scorecard(
    db,
    *,
    days="all",
    end=None,
    firm=None,
    bot=None,
    tick=0.5,
    floor=0.5,
    drift=None,
    cumulative_drift=None,
):
    if days != "all":
        end = end or datetime.now(schema.CT).date()
        start = end - timedelta(days=int(days) - 1)
    else:
        start = None
    clauses, args = [], []
    for clause, value in (
        ("trading_date>=?", start),
        ("trading_date<=?", end),
        ("firm=?", firm),
        ("bot=?", bot),
    ):
        if value is not None:
            clauses.append(clause)
            args.append(str(value))
    where = " WHERE " + " AND ".join(clauses) if clauses else ""
    with db:
        db.execute("BEGIN")
        # Avoid materializing a year of per-tick evaluations and individual fills.
        counts = {
            name: db.execute(f"SELECT count(*) FROM {name}{where}", args).fetchone()[0]
            for name in store.TABLES.values()
        }
        day_tables = ("trades", "sessions", "session_starts", "signal_evals", "blocked_signals")
        active_days = {
            r[0]
            for name in day_tables
            for r in db.execute(f"SELECT DISTINCT trading_date FROM {name}{where}", args)
        }
        cap_tables = ("trades", "sessions", "session_starts", "blocked_signals", "safety_events", "exec_timings")
        observed_builds = set()
        unattributed_non_legacy = False
        for name in cap_tables:
            tcols = {r[1] for r in db.execute(f"PRAGMA table_info({name})")}
            if not {"bot", "build"} <= tcols:
                continue
            for r in db.execute(f"SELECT DISTINCT bot, build FROM {name}{where}", args):
                if r[1] is not None:
                    observed_builds.add((r[0], r[1]))
            if "legacy" in tcols:
                null_clause = f"{where} AND " if where else " WHERE "
                if db.execute(
                    f"SELECT 1 FROM {name}{null_clause}legacy=0 AND build IS NULL LIMIT 1", args
                ).fetchone():
                    unattributed_non_legacy = True
        granular_events_logged = not (
            counts["signal_evals"] == 0
            and counts["order_submits"] == 0
            and counts["fills"] == 0
            and observed_builds
            and not unattributed_non_legacy
            and all(_is_verified_non_granular_build(b_bot, b_ver) for b_bot, b_ver in observed_builds)
        )
        ops_cols = {r[1] for r in db.execute("PRAGMA table_info(ops_health)")}
        ops_select = ", ".join(
            [
                "ts",
                "alias",
                "source",
                "ssh_rtt_ms",
                "watcher_latency_ms",
                "ntp_offset_ms",
                "nt_pid",
                "nt_working_set_mb",
                "nt_priority_class" if "nt_priority_class" in ops_cols else "NULL AS nt_priority_class",
                "nt_start_time_utc" if "nt_start_time_utc" in ops_cols else "NULL AS nt_start_time_utc",
                "logical_processor_count" if "logical_processor_count" in ops_cols else "NULL AS logical_processor_count",
                "disk_free_gb",
                "stale",
                "connected",
                "pending_reboot",
                "sshd_status",
                "update_status",
                "status",
            ]
        )
        blocked_cols = {r[1] for r in db.execute("PRAGMA table_info(blocked_signals)")}
        timing_cols = {r[1] for r in db.execute("PRAGMA table_info(exec_timings)")}
        timing_select = ", ".join(
            col if col in timing_cols else f"NULL AS {col}"
            for col in map(store.snake, store.COLUMNS["exec_timing"])
        )
        blocked_select = ", ".join(
            [
                "trading_date",
                "alias",
                "bot",
                "reason",
                "slot",
                "bar_minute" if "bar_minute" in blocked_cols else "NULL AS bar_minute",
            ]
        )
        projections = {
            "trades": "*",
            "sessions": "drift_usd",
            "blocked_signals": blocked_select,
            "safety_events": "ts,firm,alias,bot,kind,detail,legacy",
            "exec_timings": timing_select,
            "legacy_observations": "kind,cash_expected_usd,net_modeled_usd,actual_fee_usd",
            "prop_ledger": "*",
            "ops_health": ops_select,
        }
        rows = {
            name: db.execute(f"SELECT {columns} FROM {name}{where}", args).fetchall()
            for name, columns in projections.items()
        }
    sources = [doc for doc in (cumulative_drift, drift) if doc]
    extra = log_only_trades(sources, rows["trades"], since=start, until=end, firm=firm, bot=bot)
    active_days.update(t["trading_date"] for t in extra)
    trades = rows["trades"] + extra
    e = execution(trades, tick)
    p = performance(trades, rows["sessions"], len(active_days), tick)
    p["log_only_trades"] = len(extra)
    p["log_only_uncovered"] = _uncovered_intervals(sources, start, end)
    # A legacy cash observation may be cumulative. Report the distribution, never
    # sum these differences into trade drift or double-count standalone execution fees.
    p["legacy_cash_gap_usd"] = stats(
        r["cash_expected_usd"] - r["net_modeled_usd"]
        for group in ("trades", "legacy_observations")
        for r in rows[group]
        if r["cash_expected_usd"] is not None and r["net_modeled_usd"] is not None
    )
    e["legacy_execution_fees_usd"] = stats(
        r["actual_fee_usd"] for r in rows["legacy_observations"] if r["kind"] == "EXEC_FEE"
    )
    raw_waterfall = [
        r for r in rows["exec_timings"] if r["kind"] in WATERFALL and r["kind"] != "fill_latency"
    ]
    # Prefer build-attributed rows when an identical (ts, alias, bot, kind) arrived both bannerless and attributed.
    attributed_keys = {
        (r["ts"], r["alias"] or "", r["bot"] or "", r["kind"])
        for r in raw_waterfall
        if r["build"] is not None
    }
    waterfall_rows = [
        r
        for r in raw_waterfall
        if r["build"] is not None
        or (r["ts"], r["alias"] or "", r["bot"] or "", r["kind"]) not in attributed_keys
    ]
    waterfall_rows.extend(_fill_samples(rows["exec_timings"]))
    e.update(_timing_summary(waterfall_rows))
    by_group = {}
    for r in waterfall_rows:
        b = r["build"] or "unknown"
        bot_name = r["bot"] or ""
        by_group.setdefault((bot_name, b), []).append(r)
    multi_bot = len({bot_name for bot_name, _ in by_group if bot_name}) > 1
    colliding_builds = {
        b for _, b in by_group if len({bn for bn, bb in by_group if bb == b}) > 1
    }

    def _build_sort_key(item):
        bot_name, b = item[0]
        m = re.fullmatch(r"v(\d+)", b)
        return (b == "unknown", bot_name, 0 if m else 1, int(m[1]) if m else 0, b)

    e["latency_ms_by_build"] = {}
    for (bot_name, b), grp in sorted(by_group.items(), key=_build_sort_key):
        if multi_bot or b in colliding_builds:
            key = f"{bot_name or 'unspecified'} {b}"
        else:
            key = b
        e["latency_ms_by_build"][key] = {
            "bot": bot_name or None,
            "build": None if b == "unknown" else b,
            **_timing_summary(grp),
        }
    blocks = blocked_attribution(rows["blocked_signals"])
    firms = economics(rows["prop_ledger"], start, end)
    ops = operations(rows["ops_health"], rows["safety_events"], rows["legacy_observations"])
    raw_drift = drift
    drift = _select_parity_drift(
        cumulative_drift,
        raw_drift,
        start=start,
        end=end,
        firm=firm,
        bot=bot,
    )
    report_through = (
        end.isoformat()
        if end is not None
        else (
            ((drift.get("scope") or {}).get("effective_through") or (drift.get("scope") or {}).get("through"))
            if isinstance(drift, dict)
            else None
        )
    )
    gate_d_cum = _cumulative_gate_d(
        cumulative_drift, raw_drift, firm=firm, bot=bot, report_through=report_through
    )
    actions = recommendations(e, p, blocks, ops, firms, floor, drift)
    return schema.sanitize_obj(
        {
            "schema": schema.SCHEMA,
            "scope": {
                "from": start.isoformat() if start else None,
                "through": end.isoformat() if end else None,
                "firm": firm,
                "bot": bot,
                "tick_usd": tick,
                "win_rate_floor": floor,
            },
            "counts": counts,
            "granular_events_logged": granular_events_logged,
            "execution": e,
            "performance": p,
            "drift": drift,
            "gate_d_cumulative": gate_d_cum,
            "blocked": blocks,
            "firms": firms,
            "ops": ops,
            "flags": [a["flag"] for a in actions],
            "recommendations": actions,
        }
    )


def fmt(value, unit=""):
    if value is None:
        return "—"
    if unit == "%":
        return f"{value:.1%}"
    return f"{unit}{value:,.2f}"


def tally(counts):
    return ", ".join(f"{k} {v}" for k, v in sorted(counts.items())) or "—"


def _render_waterfall_block(title, group):
    stages, methods = group["latency_ms"], group["startup_methods"]
    lines = [f"### {title}", ""]
    if any(sample["n"] for kind in stages.values() for sample in kind.values()):
        lines += [
            "Milliseconds. `save`, `brackets`, `check` and `enter` add up to `total`. `watch` and `recon` are parts of `barToSub`. `barLag` runs from the bar close to the return of the order call.",
            "",
            "| Path | Stage | n | Median | p95 | Max |",
            "|---|---|---:|---:|---:|---:|",
        ]
        for kind, (path, _) in WATERFALL.items():
            for stage, sample in stages[kind].items():
                if sample["n"]:
                    cols = " | ".join(fmt(sample[k]) for k in ("median", "p95", "max"))
                    lines.append(f"| {path} | {stage} | {sample['n']} | {cols} |")
        lines.append("")
    if methods["n"]:
        starts = f", the median of {methods['n']} starts" if methods["n"] > 1 else ""
        lines += [f"Startup compiled {methods['median']:,.0f} methods{starts}.", ""]
    if group.get("fill_latency_samples"):
        lines += [
            f"Fill latency samples {group['fill_latency_samples']} · missing Working stop-order callback evidence {group['missing_working_stops']}.",
            "",
        ]
    return lines


def waterfall(e):
    """The latency subsection, grouped per build when timing rows exist."""
    groups = e.get("latency_ms_by_build") or {}
    if groups:
        lines = []
        for label_key, grp in groups.items():
            lines += _render_waterfall_block(
                f"Execution Engine Latency Waterfall (`{label_key}`)",
                grp,
            )
    else:
        lines = _render_waterfall_block("Execution Engine Latency Waterfall", e)
    orders = (e["latency_ms"]["entry_dispatch"], e["latency_ms"]["exit_dispatch"])
    if not e.get("fill_latency_samples") and not any(s["n"] for path in orders for s in path.values()):
        lines += ["Awaiting the first execution timing sample in this window.", ""]
    return lines


def markdown(data):
    data = schema.sanitize_obj(data)
    s, e, p, b, o = (data[k] for k in ("scope", "execution", "performance", "blocked", "ops"))
    log_note = f" ({p['log_only_trades']} from the plain log only)" if p.get("log_only_trades") else ""
    if data.get("granular_events_logged") is False:
        granular_line = (
            "Evaluations not logged by this build · "
            "orders submitted not logged by this build · "
            "fill executions not logged by this build"
        )
    else:
        granular_line = (
            f"Evaluations {data['counts']['signal_evals']} · "
            f"orders submitted {data['counts']['order_submits']} · "
            f"fill executions {data['counts']['fills']}"
        )
    lines = [
        "# Trading telemetry",
        "",
        f"{s['from'] or 'First record'} through {s['through'] or 'latest record'} · {s['firm'] or 'All firms'} · {s['bot'] or 'All bots'}",
        "",
        f"**Trades {p['trades']}**{log_note} · blocked {b['total']} · checks {o['checks']} · trading days {p['trading_days']}",
        "",
        *(
            f"Plain-log audit coverage unavailable from {gap['from'] or 'first record'} through {gap['through']}."
            for gap in p["log_only_uncovered"]
        ),
        granular_line,
        "",
        "## Execution quality",
        "",
        f"Adverse slippage is positive. Dollar totals per trade use {fmt(s['tick_usd'], '$')} per tick per contract. Missing measurements appear as —.",
        "",
        "| Leg | Unit | n | Mean | Median | p95 | Max |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for leg, units in e["slippage"].items():
        for unit, sample in units.items():
            cols = " | ".join(fmt(sample[k]) for k in ("mean", "median", "p95", "max"))
            lines.append(
                f"| {leg} | {unit.upper() if unit == 'usd' else unit} | {sample['n']} | {cols} |"
            )
    fees = e["legacy_execution_fees_usd"]
    cash = p["legacy_cash_gap_usd"]
    lo, hi = p["wilson_95"]
    pf = "∞" if p["no_losses_with_profit"] else fmt(p["profit_factor"])
    lines += [
        "",
        f"- Multi-fill {fmt(e['multi_fill_rate'], '%')} of {e['fill_sample']} · max fills {e['max_fills'] or '—'} · partial {fmt(e['partial_fill_rate'], '%')} · p95 entry span {fmt(e['entry_span_ms']['p95'])} ms",
        f"- All-in per RT {fmt(e['fee_per_rt_usd'], '$')} across {e['fee_contracts']} contracts · model $2.00 · ceiling $2.90",
        f"- MFE capture {fmt(e['mfe_capture'], '%')} · MAE captured as loss {fmt(e['mae_loss_capture'], '%')} · MFE/MAE {fmt(e['mfe_mae_ratio'])}",
        "",
        *waterfall(e),
        "## Live vs model",
        "",
        *(
            [
                f"- Legacy expected cash less modeled net · mean {fmt(cash['mean'], '$')} across {cash['n']} observations"
            ]
            if cash["n"]
            else []
        ),
        *(
            [
                f"- Separate legacy execution fees · mean {fmt(fees['mean'], '$')} across {fees['n']} executions"
            ]
            if fees["n"]
            else []
        ),
        f"- Wins {p['wins']}/{p['priced_trades']} · win rate {fmt(p['win_rate'], '%')} · Wilson 95% [{fmt(lo, '%')}, {fmt(hi, '%')}] · reference floor {fmt(s['win_rate_floor'], '%')}",
        f"- Profit factor {pf} · expectancy {fmt(p['expectancy_usd'], '$')} per trade · {fmt(p['expectancy_per_risk_usd'], '$')} per $1 risk",
        f"- Actual net {fmt(p['net_actual_usd'], '$')} · drift {fmt(p['drift_usd'], '$')} on {p['paired_trades']} pairs · separate EOD drift {fmt(p['eod_drift_usd'], '$')} on {p['sessions']} sessions",
        "",
        "| Slot | Trades | Per trading day |",
        "|---|---:|---:|",
    ]
    for slot, item in p["by_slot"].items():
        lines.append(f"| {slot} | {item['trades']} | {fmt(item['per_day'])} |")
    lines += ["", "## Model Drift & Backtest Parity (1-for-1 Fill Audit)", ""]
    lines += (
        drift_audit.section(data["drift"])
        if data["drift"]
        else [
            "No readable audit. `drift_audit.py` stores one. Until then every trade above is booked, and none is confirmed as settled."
        ]
    )
    gdc = data.get("gate_d_cumulative")
    if isinstance(gdc, dict):
        if gdc.get("status") == "unavailable":
            lines.append("- Gate D cumulative calibration progress unavailable (no all-history audit).")
        else:
            ex = gdc.get("excluded_rows") or {}
            stale_note = " [STALE]" if gdc.get("status") == "stale" else ""
            lines.append(
                f"- Gate D cumulative calibration through {gdc.get('through') or '—'}{stale_note}: "
                f"{gdc['qualified']}/{gdc['required']} distinct v48+ settled signals "
                f"(published batch {gdc['published_batch']} · excluded rows: "
                f"before_v48 {ex.get('before_v48', 0)}, uncalibrated_build {ex.get('uncalibrated_build', 0)}, "
                f"pending {ex.get('pending', 0)}, not_settled {ex.get('not_settled', 0)})"
            )
    lines += ["", "## Blocked signals", "", f"Most active rule · {b['top_reason'] or '—'}", ""]
    if b["total"]:
        lines += ["| Reason | Slot | Count |", "|---|---|---:|"]
        for row in b["breakdown"]:
            lines.append(f"| {row['reason']} | {row['slot']} | {row['count']} |")
    lines += ["", "## Prop-firm cash", ""]
    if data["firms"]:
        lines += [
            "| Firm | Pass / fail | Pass rate | Costs | Cost/pass | Payouts | Net cash | ROI | Payouts/30d | USD/30d |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for name, f in data["firms"].items():
            lines.append(
                f"| {name} | {f['passes']} / {f['fails']} | {fmt(f['pass_rate'], '%')} | {fmt(f['cost_usd'], '$')} | {fmt(f['cost_per_pass_usd'], '$')} | {fmt(f['payout_usd'], '$')} | {fmt(f['net_cash_usd'], '$')} | {fmt(f['roi'], '%')} | {fmt(f['payouts_per_30d'])} | {fmt(f['payout_usd_per_30d'], '$')} |"
            )
    else:
        lines.append("No ledger entries in scope.")
    lines += [
        "",
        "## Infrastructure and safety",
        "",
        f"- Telemetry host disk free {fmt(o['host_disk_free_gb'])} GiB",
        f"- SSH p50/p95 {fmt(o['ssh_rtt_ms']['median'])} / {fmt(o['ssh_rtt_ms']['p95'])} ms · watcher p95 {fmt(o['watcher_latency_ms']['p95'])} ms · peak absolute NTP offset {fmt(o['max_abs_ntp_ms'])} ms",
        f"- NT peak {fmt(o['peak_ram_mb'])} MB · priority {tally(o['nt_priority_classes'])} · CPUs {','.join(str(c) for c in o['logical_processors']) or '—'} · restarts {'unknown' if o['nt_restarts'] is None else o['nt_restarts']} · minimum disk free {fmt(o['min_disk_gb'])} GB · pending reboot samples {o['pending_reboot_checks']}",
        f"- Disconnects {o['disconnects']}{' (legacy-only disconnect evidence unverified)' if o.get('legacy_only_disconnects') else ''} · disconnected checks {o['disconnected_checks']} · HOLDs {o['holds']} · unresolved recoveries {o['unresolved_recoveries']} · stale polls {o['stale_polls']} · stale events {o['stale_events']}",
        f"- sshd {tally(o['sshd'])} · updates {tally(o['updates'])} · check status {tally(o['statuses'])}",
        f"- Safety events {tally(o['safety'])} · legacy observations {tally(o['legacy'])}",
        "",
        "## Prioritized improvements",
        "",
    ]
    for item in data["recommendations"]:
        lines.append(f"- **P{item['priority']} {item['flag']}** · {item['action']}")
    if not data["recommendations"]:
        lines.append("No thresholds triggered in this window.")
    return schema.sanitize_text("\n".join(lines)) + "\n"


_FORENSIC_BAL_RE = re.compile(
    r"\b(?:confirmed\s+cash|cash\s+expected|cash\s+observed|cash\s+confirmed|cash|from|update|start|balance)\s*[:=]?\s*\$?-?\d[\d,]*\.\d{2}\b",
    re.I,
)
_FORENSIC_BUDGETS = {
    "opus": {"report": 8000, "drift": 6000, "backlog": 4000},
    "speed": {"report": 5000, "drift": 4000, "backlog": 3500},
}
_FORENSIC_DRIFT_TRADE_KEYS = (
    "slot", "side", "status", "build", "settlement", "signalBar", "macroReleases0900",
    "liveQtyRequested", "liveQty", "twinQty", "sideMatch", "barMatch", "qtyMatch",
    "stopTicksMatch", "targetTicksMatch", "entryVsNextOpenTicks", "entrySlipTicks",
    "exitVsExpectedTicks", "submitToFillMs", "barCloseToFillMs", "clockOffsetBoundMs",
    "liveExitReason", "twinExitReason", "liveActualFeeUSD", "twinModeledFeeUSD",
    "liveNetActualUSD", "totalModelDriftUSD", "reason", "flags",
)
_FORENSIC_WIRE_ALLOW = {
    "trade_complete": (
        "ts", "bot", "build", "tradingDate", "slot", "side", "qtyRequested", "qtyFilled", "fillCount",
        "entrySpanMs", "entrySlipTicks", "exitReason", "exitSlipTicks", "mfeTicks", "maeTicks",
        "actualFeeUSD", "modeledFeeUSD", "driftUSD", "holdSeconds", "yardstick", "stopTicks", "targetTicks",
    ),
    "signal_blocked": ("ts", "bot", "build", "tradingDate", "slot", "side", "reason", "cappedQty", "barMinute"),
    "safety_event": ("ts", "bot", "build", "tradingDate", "kind", "detail"),
}
_FORENSIC_TIMING_HDR_RE = re.compile(
    r"^(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\.\d+)\s+(?:waiting:\s+)?(dispatch|exit)\s+timing\s+ms\s+(.+)$"
)
_FORENSIC_TIMING_KV_RE = re.compile(
    r"\b(total|save|brackets|check|enter|barToSub|watch|recon|barLag|barToExit|prep|exitCall|cancel|submit)=(-?\d+(?:\.\d+)?)\b"
)
_FORENSIC_BACKLOG_KEYS = (
    "id", "status", "layer", "title", "est_ms_saved", "est_ticks_saved_per_rt",
    "risk", "parity_impact", "ready_to_dev_cycle_now",
)


def _scrub_forensic_text(text: str) -> str:
    return schema.sanitize_text(_FORENSIC_BAL_RE.sub("[BALANCE_REDACTED]", text))


def _scrub_forensic_obj(obj):
    if isinstance(obj, str):
        return _scrub_forensic_text(obj)
    if isinstance(obj, list):
        return [_scrub_forensic_obj(v) for v in obj]
    if isinstance(obj, dict):
        return {k: _scrub_forensic_obj(v) for k, v in obj.items()}
    return obj


def _pack_forensic_report(text: str, budget: int) -> str:
    """Split daily report by ## sections, putting Prioritized improvements first without mid-section slicing."""
    scrubbed = _scrub_forensic_text(text).strip()
    if not scrubbed:
        return ""
    parts = re.split(r"(?m)(?=^## )", scrubbed)
    preamble = parts[0].strip() if parts and not parts[0].startswith("## ") else ""
    sections = [p.strip() for p in (parts[1:] if preamble else parts) if p.strip()]
    prio = [s for s in sections if s.lower().startswith("## prioritized improvements")]
    rest = [s for s in sections if not s.lower().startswith("## prioritized improvements")]
    ordered = ([preamble] if preamble else []) + prio + rest
    selected = []
    omitted_names = []
    used = 0
    for idx, sec in enumerate(ordered):
        rem_names = omitted_names + [
            (s.splitlines()[0].lstrip("# ").strip() if s.splitlines() else "section")
            for s in ordered[idx + 1 :]
        ]
        note_len = len(f"\n\n[Omitted sections: {', '.join(rem_names)}]") if rem_names else 0
        sep_len = 2 if selected else 0
        if used + sep_len + len(sec) + note_len <= budget:
            selected.append(sec)
            used += sep_len + len(sec)
        else:
            title = sec.splitlines()[0].lstrip("# ").strip() if sec.splitlines() else "section"
            omitted_names.append(title)
    out = "\n\n".join(selected)
    if omitted_names:
        omitted_line = f"[Omitted sections: {', '.join(omitted_names)}]"
        out = f"{out}\n\n{omitted_line}" if out else omitted_line
    return out


def _project_forensic_session(s: dict) -> dict:
    trades = []
    for tr in s.get("trades", []):
        if not isinstance(tr, dict):
            continue
        trades.append({k: tr[k] for k in _FORENSIC_DRIFT_TRADE_KEYS if k in tr and tr[k] is not None})
    proj = {
        "tradingDate": s.get("tradingDate"),
        "firm": s.get("firm"),
        "alias": s.get("alias"),
        "bot": s.get("bot"),
        "bar_status": s.get("bar_status"),
        "flags": s.get("flags", []),
        "trades": trades,
    }
    if s.get("idle"):
        proj["idle"] = True
        proj["short_day"] = bool(s.get("short_day"))
    return _scrub_forensic_obj(proj)


def _pack_forensic_drift(doc: dict, budget: int) -> str:
    """Emit compact header JSON + newest-first whole session JSON lines within budget."""
    header = _scrub_forensic_obj(
        {
            "scope": doc.get("scope"),
            "bars": doc.get("bars"),
            "problem": doc.get("problem"),
            "summary": doc.get("summary"),
        }
    )
    lines = [json.dumps(header, separators=(",", ":"), sort_keys=True)]
    used = len(lines[0])
    sessions = [s for s in doc.get("sessions", []) if isinstance(s, dict)]
    total_sessions = len(sessions)
    included = 0
    for idx, sess in enumerate(reversed(sessions)):
        remaining_after = total_sessions - (idx + 1)
        omit_reserve = len(f'\n{{"omitted_older_sessions":{remaining_after}}}') if remaining_after > 0 else 0
        line = json.dumps(_project_forensic_session(sess), separators=(",", ":"), sort_keys=True)
        if used + 1 + len(line) + omit_reserve <= budget:
            lines.append(line)
            used += 1 + len(line)
            included += 1
        elif idx == 0:
            stub = _scrub_forensic_obj(
                {
                    "tradingDate": sess.get("tradingDate"),
                    "firm": sess.get("firm"),
                    "alias": sess.get("alias"),
                    "bot": sess.get("bot"),
                    "bar_status": sess.get("bar_status"),
                    "flags": sess.get("flags", []),
                    "trade_count": len(sess.get("trades", [])),
                    "truncated_newest_session": True,
                }
            )
            stub_line = json.dumps(stub, separators=(",", ":"), sort_keys=True)
            lines.append(stub_line)
            used += 1 + len(stub_line)
            included += 1
            break
        else:
            break
    omitted = total_sessions - included
    if omitted > 0:
        lines.append(json.dumps({"omitted_older_sessions": omitted}, separators=(",", ":")))
    return "\n".join(lines)


def _pack_forensic_backlog(items: list, budget: int) -> str:
    """Emit whole compact JSON backlog lines within budget with reserved omission line."""
    valid = [
        _scrub_forensic_obj({k: item[k] for k in _FORENSIC_BACKLOG_KEYS if k in item})
        for item in items
        if isinstance(item, dict)
    ]
    lines = []
    used = 0
    for idx, item in enumerate(valid):
        rem = len(valid) - (idx + 1)
        reserve = len(f'\n{{"omitted_backlog_items":{rem}}}') if rem > 0 else 0
        line = json.dumps(item, separators=(",", ":"), sort_keys=True)
        sep = 1 if lines else 0
        if used + sep + len(line) + reserve <= budget:
            lines.append(line)
            used += sep + len(line)
        else:
            break
    omitted = len(valid) - len(lines)
    if omitted > 0:
        lines.append(json.dumps({"omitted_backlog_items": omitted}, separators=(",", ":")))
    return "\n".join(lines)


def build_forensic_context(state_dir: str | Path, *, mode: str = "opus") -> str:
    """Build balance-free, whole-item-budgeted forensic prompt evidence shared by both launchers."""
    if mode not in _FORENSIC_BUDGETS:
        raise ValueError(f"unsupported forensic mode: {mode!r}")
    budgets = _FORENSIC_BUDGETS[mode]
    state = Path(state_dir)
    out = []

    reports = sorted((state / "reports").glob("*.md"))
    if reports:
        packed = _pack_forensic_report(reports[-1].read_text(errors="ignore"), budgets["report"])
        if packed:
            out.append(f"### Latest Telemetry & Strategy Performance Report ({reports[-1].name})")
            out.append(packed)

    drift = state / "drift_latest.json"
    if drift.is_file():
        try:
            doc = json.loads(drift.read_text(errors="ignore"))
            if isinstance(doc, dict):
                out.append("### Latest 1-for-1 Live Fills vs Backtest Model Drift Audit (newest-first, balance-free)")
                out.append(_pack_forensic_drift(doc, budgets["drift"]))
        except Exception:
            pass

    for s in sorted((state / "snapshots").glob("*.log")):
        structured = []
        current_build = None
        for ln in s.read_text(errors="ignore").splitlines():
            if "session close enabled=" in ln or "watchdog stopped" in ln:
                current_build = None
            elif banner := schema.BANNER.search(ln):
                current_build = banner[2]
            if "TELEMETRY_V1 " in ln:
                try:
                    payload = schema.parse_wire(ln, {})
                    ev = payload.get("event")
                    if ev in _FORENSIC_WIRE_ALLOW:
                        proj = {"event": ev, **{k: payload.get(k) for k in _FORENSIC_WIRE_ALLOW[ev] if k in payload}}
                        if ev == "safety_event" and "detail" in proj:
                            proj["detail"] = proj["detail"] if proj["detail"] in schema.PUBLIC_SAFETY_DETAILS else "Other"
                        structured.append(json.dumps(proj))
                except Exception:
                    continue
            else:
                m = _FORENSIC_TIMING_HDR_RE.match(ln)
                if m:
                    metrics = {k: float(v) for k, v in _FORENSIC_TIMING_KV_RE.findall(m.group(3))}
                    if metrics:
                        if current_build is not None:
                            metrics["build"] = current_build
                        structured.append(json.dumps({"event": f"{m.group(2)}_timing_ms", "ts": m.group(1), **metrics}))
        if structured:
            out.append(f"### Structured Execution & Timing Telemetry ({s.name}, last {min(len(structured), 40)} records)")
            out.append("\n".join(structured[-40:]))

    prev = state / "forensic" / "latest_recommendations.json"
    if prev.is_file():
        try:
            items = json.loads(prev.read_text(errors="ignore"))
            if isinstance(items, list):
                packed_prev = _pack_forensic_backlog(items, budgets["backlog"])
                if packed_prev:
                    out.append("### Previous Forensic Backlog (structured, balance-free)")
                    out.append(packed_prev)
        except Exception:
            pass

    return "\n\n".join(out)


def extract_recommendations_array(report_path: str | Path, out_json: str | Path | None = None):
    """Validate and extract the final fenced JSON array terminating a forensic report."""
    path = Path(report_path)
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8", errors="ignore")
    m = re.search(r"```json\s*((?:(?!```).)*?)\s*```\s*$", text, flags=re.S)
    if not m:
        return None
    try:
        data = json.loads(m.group(1))
    except Exception:
        return None
    if isinstance(data, list) and all(isinstance(item, dict) for item in data):
        if out_json is not None:
            payload = (json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
            store.write_private(Path(out_json), payload)
        return data
    return None


def main(argv=None):
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--days", choices=("7", "30", "90", "all"), default="all")
    parser.add_argument("--through", type=date.fromisoformat)
    parser.add_argument("--firm", type=schema.label)
    parser.add_argument("--bot", type=schema.label)
    parser.add_argument("--tick-usd", type=float, default=0.5)
    parser.add_argument("--win-rate-floor", type=float, default=0.5)
    parser.add_argument("--drift-json", type=Path, default=store.state_dir() / "drift_latest.json")
    parser.add_argument(
        "--cumulative-drift-json",
        type=Path,
        default=store.state_dir() / "drift_cumulative.json",
    )
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--forensic-context", action="store_true")
    parser.add_argument("--state-dir", type=Path)
    parser.add_argument("--mode", choices=("opus", "speed"), default="opus")
    parser.add_argument("--extract-recommendations", type=Path, metavar="REPORT_PATH")
    parser.add_argument("--write-json", type=Path, metavar="OUT_PATH")
    args = parser.parse_args(argv)
    if args.forensic_context:
        print(build_forensic_context(args.state_dir or store.state_dir(), mode=args.mode))
        return 0
    if args.extract_recommendations is not None:
        os.umask(0o077)
        recs = extract_recommendations_array(args.extract_recommendations, args.write_json)
        return 0 if recs is not None else 1
    if not 0 < args.tick_usd <= 1e6 or not 0 <= args.win_rate_floor <= 1:
        parser.error("invalid thresholds")
    try:
        with closing(store.connect(readonly=True)) as db:
            data = scorecard(
                db,
                days=args.days,
                end=args.through,
                bot=args.bot,
                firm=args.firm,
                tick=args.tick_usd,
                floor=args.win_rate_floor,
                drift=drift_audit.load(args.drift_json),
                cumulative_drift=drift_audit.load(args.cumulative_drift_json),
            )
        if args.json:
            print(json.dumps(schema.sanitize_obj(data), sort_keys=True, allow_nan=False, indent=2))
        else:
            print(markdown(data), end="")
        return 0
    except Exception:
        print('{"error":"report unavailable"}', file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
