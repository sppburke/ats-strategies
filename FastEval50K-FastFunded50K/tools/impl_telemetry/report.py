#!/usr/bin/env python3
"""Quantitative execution, model drift, cash and reliability scorecards."""

from __future__ import annotations

import json
import math
import os
import re
import statistics
import sys
from collections import Counter, defaultdict
from contextlib import closing
from datetime import date, datetime, timedelta
from pathlib import Path

import drift_audit
import schema
import store
from ingest import Parser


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


def operations(ops, safety, observations):
    kinds = Counter(r["kind"] for r in safety)
    ordered = sorted(ops, key=lambda r: r["ts"] or "")
    nt_rows = [r for r in ordered if r["nt_pid"] is not None]
    latest_nt = nt_rows[-1] if nt_rows else None
    return {
        "checks": len(ops),
        "sources": dict(Counter(r["source"] for r in ops)),
        "ssh_rtt_ms": stats(values(ops, "ssh_rtt_ms")),
        "watcher_latency_ms": stats(values(ops, "watcher_latency_ms")),
        "max_abs_ntp_ms": max(map(abs, values(ops, "ntp_offset_ms")), default=None),
        "peak_ram_mb": max(values(ops, "nt_working_set_mb"), default=None),
        "min_disk_gb": min(values(ops, "disk_free_gb"), default=None),
        "nt_priority_classes": dict(Counter(values(ops, "nt_priority_class"))),
        "logical_processors": sorted(set(values(ops, "logical_processor_count"))),
        "latest_nt_pid": latest_nt["nt_pid"] if latest_nt else None,
        "latest_nt_priority": latest_nt["nt_priority_class"] if latest_nt else None,
        "latest_nt_start_utc": latest_nt["nt_start_time_utc"] if latest_nt else None,
        "nt_restarts": _ops_restarts(ops),
        "disconnects": kinds["DISCONNECT"],
        "holds": kinds["HOLD"],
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
    vorb_regime = audit.get("vorb_entry_regime")
    if vorb_regime in ("WATCH", "ACT"):
        flag(
            1 if vorb_regime == "ACT" else 2,
            "VORB_SLIP_WARN",
            "VORB entries are outside the normal range, check fill timing and order type.",
        )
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


def scorecard(db, *, days="all", end=None, firm=None, bot=None, tick=0.5, floor=0.5, drift=None):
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
        active_days = len(
            {
                r[0]
                for name in day_tables
                for r in db.execute(f"SELECT DISTINCT trading_date FROM {name}{where}", args)
            }
        )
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
            "safety_events": "kind,detail,legacy",
            "exec_timings": "*",
            "legacy_observations": "kind,cash_expected_usd,net_modeled_usd,actual_fee_usd",
            "prop_ledger": "*",
            "ops_health": ops_select,
        }
        rows = {
            name: db.execute(f"SELECT {columns} FROM {name}{where}", args).fetchall()
            for name, columns in projections.items()
        }
    e = execution(rows["trades"], tick)
    p = performance(rows["trades"], rows["sessions"], active_days, tick)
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
    raw_waterfall = [r for r in rows["exec_timings"] if r["kind"] in WATERFALL]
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
    e["latency_ms"] = latency(waterfall_rows)
    e["startup_methods"] = stats(values(waterfall_rows, "prep_prepared"))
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
            "latency_ms": latency(grp),
            "startup_methods": stats(values(grp, "prep_prepared")),
        }
    blocks = blocked_attribution(rows["blocked_signals"])
    firms = economics(rows["prop_ledger"], start, end)
    ops = operations(rows["ops_health"], rows["safety_events"], rows["legacy_observations"])
    if drift:
        drift = drift_audit.select(drift, start=start, end=end, firm=firm, bot=bot)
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


def _render_waterfall_block(title, stages, methods):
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
    orders = (stages["entry_dispatch"], stages["exit_dispatch"])
    if not any(sample["n"] for kind in orders for sample in kind.values()):
        lines += ["Awaiting the first execution timing sample in this window.", ""]
    return lines


def waterfall(e):
    """The latency subsection, grouped per build when timing rows exist."""
    groups = e.get("latency_ms_by_build") or {}
    if groups:
        lines = []
        for label_key, grp in groups.items():
            lines += _render_waterfall_block(
                f"Execution Engine Latency Waterfall (`{label_key}`)",
                grp["latency_ms"],
                grp["startup_methods"],
            )
        return lines
    return _render_waterfall_block(
        "Execution Engine Latency Waterfall",
        e["latency_ms"],
        e["startup_methods"],
    )


def markdown(data):
    data = schema.sanitize_obj(data)
    s, e, p, b, o = (data[k] for k in ("scope", "execution", "performance", "blocked", "ops"))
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
        f"**Trades {p['trades']}** · blocked {b['total']} · checks {o['checks']} · trading days {p['trading_days']}",
        "",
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
        f"- SSH p50/p95 {fmt(o['ssh_rtt_ms']['median'])} / {fmt(o['ssh_rtt_ms']['p95'])} ms · watcher p95 {fmt(o['watcher_latency_ms']['p95'])} ms · peak absolute NTP offset {fmt(o['max_abs_ntp_ms'])} ms",
        f"- NT peak {fmt(o['peak_ram_mb'])} MB · priority {tally(o['nt_priority_classes'])} · CPUs {','.join(str(c) for c in o['logical_processors']) or '—'} · restarts {'unknown' if o['nt_restarts'] is None else o['nt_restarts']} · minimum disk free {fmt(o['min_disk_gb'])} GB · pending reboot samples {o['pending_reboot_checks']}",
        f"- Disconnects {o['disconnects']} · disconnected checks {o['disconnected_checks']} · HOLDs {o['holds']} · unresolved recoveries {o['unresolved_recoveries']} · stale polls {o['stale_polls']} · stale events {o['stale_events']}",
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


def main(argv=None):
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--days", choices=("7", "30", "90", "all"), default="all")
    parser.add_argument("--through", type=date.fromisoformat)
    parser.add_argument("--firm", type=schema.label)
    parser.add_argument("--bot", type=schema.label)
    parser.add_argument("--tick-usd", type=float, default=0.5)
    parser.add_argument("--win-rate-floor", type=float, default=0.5)
    parser.add_argument("--drift-json", type=Path, default=store.state_dir() / "drift_latest.json")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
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
