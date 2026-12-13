#!/usr/bin/env python3
# SPDX-License-Identifier: 0BSD
"""Independent, offline portfolio rules from published ATS descriptions.

This is a research selector, not an order router or a reproduction of protected code.
Only the Python standard library is used. Import ``select_portfolio`` and
``simulate_swing`` with the parameter dataclasses for offline parameter searches.

CSV schemas (headers required; strategy is the same stable string in all files):
  roster: effective_at,strategy,started_at,eligible,front_page
  daily:  strategy,session_date,available_at,net,gross_profit,gross_loss,trades
  trades: strategy,entry_time,exit_time,pnl[,trade_id]
Timestamps require an explicit UTC offset. session_date is YYYY-MM-DD, representing
the completed futures trading session, not necessarily a trade's calendar date.
Daily gross_loss is a positive magnitude. P&L uses one consistent currency and cost
convention supplied by the caller. Each daily row is the final result of that session;
available_at must be no earlier than its session close. Rows can be in any order.
Roster rows are changes effective from their timestamp until the next change for
that strategy. Supply historical eligibility/front-page changes, not today's flags
backfilled over the past. Missing roster membership excludes a strategy.

Declared conventions where the articles do not specify an implementation:
* S1 maximizes positive-day share over observed traded days, after 20 such days.
  A3/A4 require 20 calendar days of age and >=50% positive completed traded weeks.
  A3 minimizes average weekly P&L (3 picks); A4 minimizes lifetime PF (6 picks),
  with at least 4 completed traded weeks. Neither adds a positive-net filter.
* Daily/weekly picks use the latest weekday/Friday 16:30 America/Chicago cutoff
  at or before --as-of. Friday's daily picks are for Monday. Only data available
  by that cutoff is used. Incomplete weeks are excluded from weekly statistics;
  a strategy's first partial week counts once that week has ended. Holidays with
  no observations add no invented days. No-trade days/weeks are excluded from
  winning-period denominators and daily standard deviations. Flat traded periods
  are non-winning. Ties break by ascending strategy ID, lexicographically.
* Swing Watch observes the entire supplied trade stream, including skipped trades.
  An entry is decided BEFORE any closures/daily observations at the same timestamp.
  This prevents a trade's eventual P&L or a simultaneous close from enabling it.
  Simultaneous closures use lexical trade_id order, then daily observations. Supply
  stable trade IDs if input rows may be reordered; otherwise CSV row numbers are IDs.
  The lifetime eligibility screen is reapplied at each entry; gates keep tracking
  while a strategy is ineligible. Default screen: PF [0.9,1.1], >30 closed trades,
  age >=60 calendar days, and point-in-time eligible roster membership.
* PF Swing compares each rolling-20-trade PF with earlier rolling readings, after
  20 earlier readings. Nearest-rank quantiles define the 20%/80% boundaries. Enter
  at/below the lower boundary, exit at/above the upper; equal boundaries do not
  open a gate. Zero losses with gains means infinity; all-flat PF is undefined.
* Dip Swing uses closed-trade cumulative equity/high-water mark and sample SD of
  completed traded-day P&L (>=10 days). Open at drawdown >=2 SD; close after a day
  earns >=1.5 times the SD known BEFORE that day. A recovery close takes priority
  over reopening on that same daily observation. Later observations may reopen.
* No open trade is forcibly flattened when a gate closes. Output is a decision
  about copying each NEW entry, with its original closed result used for scoring.

Examples:
  python portfolio_rules.py a3 --as-of 2026-11-27T16:30:00-06:00 \
    --roster roster.csv --daily daily.csv
  python portfolio_rules.py swing --as-of 2026-11-27T16:30:00-06:00 \
    --roster roster.csv --daily daily.csv --trades trades.csv --summary-only
JSON goes to stdout, or to --output PATH; infinite PF is the JSON string "inf".
Future results are never exposed in a
decision's realized P&L. Reports do not represent achievable fills or net results
unless the input P&L already models those assumptions.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
import sys
from bisect import bisect_right, insort
from collections import defaultdict, deque
from dataclasses import asdict, dataclass, field
from datetime import date, datetime, time, timedelta
from pathlib import Path
from typing import Iterable
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def timestamp(value: str) -> datetime:
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.tzinfo is None or result.utcoffset() is None:
        raise ValueError(f"timestamp needs a UTC offset: {value!r}")
    return result


def number(value: str) -> float:
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("P&L inputs must be finite")
    return result


def boolean(value: str) -> bool:
    value = value.strip().lower()
    if value not in ("true", "false", "1", "0"):
        raise ValueError(f"expected true/false or 1/0, got {value!r}")
    return value in ("true", "1")


@dataclass(frozen=True)
class RosterRow:
    effective_at: datetime
    strategy: str
    started_at: datetime
    eligible: bool
    front_page: bool


@dataclass(frozen=True)
class DailyRow:
    strategy: str
    session_date: date
    available_at: datetime
    net: float
    gross_profit: float
    gross_loss: float
    trades: int


@dataclass(frozen=True)
class Trade:
    strategy: str
    entry_time: datetime
    exit_time: datetime
    pnl: float
    trade_id: str = ""


@dataclass(frozen=True)
class SelectionParameters:
    timezone: str = "America/Chicago"
    cutoff_time: time = time(16, 30)
    session_close: time = time(16)
    top_k: int | None = None
    min_age_days: int = 20
    min_trading_days: int = 20
    min_weeks: int | None = None
    min_winning_week_share: float = 0.5


@dataclass(frozen=True)
class SwingParameters:
    timezone: str = "America/Chicago"
    session_close: time = time(16)
    min_age_days: int = 60
    min_closed_trades: int = 30  # published threshold is strictly greater than this
    eligible_pf_min: float = 0.9
    eligible_pf_max: float = 1.1
    pf_window: int = 20
    pf_min_readings: int = 20
    pf_lower_quantile: float = 0.2
    pf_upper_quantile: float = 0.8
    sd_min_days: int = 10
    dip_multiple: float = 2.0
    recovery_multiple: float = 1.5


def _csv_rows(path: str | Path, required: set[str]) -> Iterable[dict[str, str]]:
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"{path}: missing columns: {', '.join(sorted(missing))}")
        for row in reader:
            if None in row or any(row[k] is None for k in required):
                raise ValueError(f"{path}: malformed CSV row {reader.line_num}")
            if not row["strategy"].strip():
                raise ValueError(f"{path}: empty strategy at row {reader.line_num}")
            yield row


def read_roster(path: str | Path) -> list[RosterRow]:
    keys = {"effective_at", "strategy", "started_at", "eligible", "front_page"}
    return [RosterRow(timestamp(r["effective_at"]), r["strategy"].strip(), timestamp(r["started_at"]),
                      boolean(r["eligible"]), boolean(r["front_page"])) for r in _csv_rows(path, keys)]


def read_daily(path: str | Path) -> list[DailyRow]:
    keys = {"strategy", "session_date", "available_at", "net", "gross_profit", "gross_loss", "trades"}
    return [DailyRow(r["strategy"].strip(), date.fromisoformat(r["session_date"]), timestamp(r["available_at"]),
                     number(r["net"]), number(r["gross_profit"]), number(r["gross_loss"]), int(r["trades"]))
            for r in _csv_rows(path, keys)]


def read_trades(path: str | Path) -> list[Trade]:
    keys = {"strategy", "entry_time", "exit_time", "pnl"}
    return [Trade(r["strategy"].strip(), timestamp(r["entry_time"]), timestamp(r["exit_time"]),
                  number(r["pnl"]), r.get("trade_id") or f"row-{i}")
            for i, r in enumerate(_csv_rows(path, keys), 2)]


class _Roster:
    def __init__(self, rows: Iterable[RosterRow]):
        self.rows: dict[str, list[RosterRow]] = defaultdict(list)
        for row in rows:
            _aware(row.effective_at)
            _aware(row.started_at)
            self.rows[row.strategy].append(row)
        self.times = {}
        for strategy, versions in self.rows.items():
            versions.sort(key=lambda r: r.effective_at)
            times = [r.effective_at for r in versions]
            if len(set(times)) != len(times):
                raise ValueError(f"duplicate roster change for {strategy}")
            self.times[strategy] = times

    def at(self, strategy: str, when: datetime) -> RosterRow | None:
        i = bisect_right(self.times.get(strategy, []), when) - 1
        return self.rows[strategy][i] if i >= 0 else None


def _aware(value: datetime) -> None:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("all timestamps must include a UTC offset")


def _daily_valid(rows: Iterable[DailyRow], zone: ZoneInfo, close: time) -> list[DailyRow]:
    result, seen = list(rows), set()
    for row in result:
        _aware(row.available_at)
        key = (row.strategy, row.session_date)
        if key in seen:
            raise ValueError(f"duplicate daily result: {key}")
        seen.add(key)
        if row.session_date.weekday() >= 5:
            raise ValueError(f"session_date must be a weekday futures session: {key}")
        if row.available_at < datetime.combine(row.session_date, close, zone):
            raise ValueError(f"daily result available before its session close: {key}")
        if row.trades < 0 or row.gross_profit < 0 or row.gross_loss < 0:
            raise ValueError(f"negative count/gross magnitude: {key}")
        if not all(math.isfinite(x) for x in (row.net, row.gross_profit, row.gross_loss)):
            raise ValueError(f"non-finite daily result: {key}")
        if not row.trades and any((row.net, row.gross_profit, row.gross_loss)):
            raise ValueError(f"nonzero P&L on a no-trade day: {key}")
    return result


def profit_factor(profits: float, losses: float) -> float | None:
    return profits / losses if losses > 0 else (math.inf if profits > 0 else None)


def scheduled_cutoff(model: str, as_of: datetime, params: SelectionParameters) -> datetime:
    """Most recent declared daily/weekly cutoff; DST follows the configured time zone."""
    _aware(as_of)
    zone = ZoneInfo(params.timezone)
    day = as_of.astimezone(zone).date()
    while True:
        result = datetime.combine(day, params.cutoff_time, zone)
        if day.weekday() < 5 and (model == "s1" or day.weekday() == 4) and result <= as_of:
            return result
        day -= timedelta(days=1)


def _next_weekday(day: date) -> date:
    day += timedelta(days=1)
    while day.weekday() >= 5:
        day += timedelta(days=1)
    return day


def select_portfolio(model: str, as_of: datetime, roster: Iterable[RosterRow], daily: Iterable[DailyRow],
                     params: SelectionParameters = SelectionParameters()) -> dict:
    """Return point-in-time candidates and picks for s1, a3 or a4, without placing orders."""
    if model not in ("s1", "a3", "a4"):
        raise ValueError("model must be s1, a3 or a4")
    top_k = params.top_k if params.top_k is not None else {"s1": 1, "a3": 3, "a4": 6}[model]
    min_weeks = params.min_weeks if params.min_weeks is not None else (4 if model == "a4" else 1)
    if (top_k < 1 or params.min_age_days < 0 or params.min_trading_days < 1 or min_weeks < 1
            or not 0 <= params.min_winning_week_share <= 1 or params.cutoff_time < params.session_close):
        raise ValueError("invalid selection parameters")
    zone, universe = ZoneInfo(params.timezone), _Roster(roster)
    cutoff = scheduled_cutoff(model, as_of, params)
    observations: dict[str, list[DailyRow]] = defaultdict(list)
    for row in _daily_valid(daily, zone, params.session_close):
        if row.available_at <= cutoff and row.session_date <= cutoff.date() and row.trades:
            observations[row.strategy].append(row)
    candidates = []
    for strategy in sorted(universe.rows):
        membership = universe.at(strategy, cutoff)
        if not membership or not membership.eligible or membership.started_at > cutoff:
            continue
        start = membership.started_at.astimezone(zone).date()
        rows = [r for r in observations[strategy] if r.session_date >= start]
        if model == "s1":
            if not membership.front_page or len(rows) < params.min_trading_days:
                continue
            score = sum(r.net > 0 for r in rows) / len(rows)
            candidates.append({"strategy": strategy, "winning_day_share": score, "trading_days": len(rows),
                               "net": sum(r.net for r in rows)})
        else:
            if (cutoff.date() - start).days < params.min_age_days:
                continue
            weeks: dict[date, float] = defaultdict(float)
            completed = []
            for row in rows:
                friday = row.session_date + timedelta(days=4 - row.session_date.weekday())
                if friday <= cutoff.date():
                    weeks[friday] += row.net
                    completed.append(row)
            if len(weeks) < min_weeks:
                continue
            wins = sum(net > 0 for net in weeks.values()) / len(weeks)
            if wins < params.min_winning_week_share:
                continue
            pf = profit_factor(sum(r.gross_profit for r in completed), sum(r.gross_loss for r in completed))
            if model == "a4" and pf is None:
                continue
            candidates.append({"strategy": strategy, "winning_week_share": wins, "weeks": len(weeks),
                               "average_week": sum(weeks.values()) / len(weeks), "profit_factor": pf,
                               "net": sum(weeks.values())})
    key = {"s1": "winning_day_share", "a3": "average_week", "a4": "profit_factor"}[model]
    candidates.sort(key=lambda r: (-r[key] if model == "s1" else r[key], r["strategy"]))
    target = _next_weekday(cutoff.date())
    return {"model": model, "as_of": as_of, "cutoff": cutoff, "period_start": target,
            "period_end": target if model == "s1" else target + timedelta(days=4),
            "parameters": asdict(params), "effective_top_k": top_k,
            "effective_min_weeks": min_weeks if model != "s1" else None,
            "picks": [r["strategy"] for r in candidates[:top_k]],
            "eligible_candidates": candidates}


def _quantile(values: list[float], fraction: float) -> float:
    """Nearest-rank quantile of the maintained sorted historical readings."""
    return values[max(0, math.ceil(fraction * len(values)) - 1)]


@dataclass
class _SwingState:
    closed: int = 0
    profits: float = 0.0
    losses: float = 0.0
    equity: float = 0.0
    peak: float = 0.0
    recent: deque = field(default_factory=deque)
    readings: list[float] = field(default_factory=list)
    days: list[float] = field(default_factory=list)
    sd: float | None = None
    pf_gate: bool = False
    dip_gate: bool = False

    def maybe_dip(self, params: SwingParameters) -> None:
        if self.sd is not None and self.sd > 0 and self.peak - self.equity >= params.dip_multiple * self.sd:
            self.dip_gate = True

    def close_trade(self, pnl: float, params: SwingParameters) -> None:
        self.closed += 1
        self.profits += max(0, pnl)
        self.losses += max(0, -pnl)
        self.equity += pnl
        self.peak = max(self.peak, self.equity)
        self.recent.append(pnl)
        if len(self.recent) > params.pf_window:
            self.recent.popleft()
        if len(self.recent) == params.pf_window:
            pf = profit_factor(sum(max(0, x) for x in self.recent), sum(max(0, -x) for x in self.recent))
            if pf is not None:
                if len(self.readings) >= params.pf_min_readings:
                    lower = _quantile(self.readings, params.pf_lower_quantile)
                    upper = _quantile(self.readings, params.pf_upper_quantile)
                    if self.pf_gate and pf >= upper:
                        self.pf_gate = False
                    elif not self.pf_gate and lower < upper and pf <= lower:
                        self.pf_gate = True
                insort(self.readings, pf)
        self.maybe_dip(params)

    def close_day(self, row: DailyRow, params: SwingParameters) -> None:
        if not row.trades:
            return
        recovered = self.sd is not None and self.sd > 0 and row.net >= params.recovery_multiple * self.sd
        if recovered:
            self.dip_gate = False
        self.days.append(row.net)
        self.sd = statistics.stdev(self.days) if len(self.days) >= params.sd_min_days else None
        if not recovered:
            self.maybe_dip(params)


def simulate_swing(as_of: datetime, roster: Iterable[RosterRow], daily: Iterable[DailyRow], trades: Iterable[Trade],
                   params: SwingParameters = SwingParameters()) -> dict:
    """Simulate both entry gates; keep learning from skipped trades, using only prior observations."""
    _aware(as_of)
    if (params.min_age_days < 0 or params.min_closed_trades < 0 or params.pf_window < 1
            or params.pf_min_readings < 1 or params.sd_min_days < 2
            or not 0 < params.pf_lower_quantile < params.pf_upper_quantile < 1
            or not 0 <= params.eligible_pf_min <= params.eligible_pf_max
            or not math.isfinite(params.dip_multiple) or not math.isfinite(params.recovery_multiple)
            or params.dip_multiple <= 0 or params.recovery_multiple <= 0):
        raise ValueError("invalid swing parameters")
    zone, universe = ZoneInfo(params.timezone), _Roster(roster)
    days = _daily_valid(daily, zone, params.session_close)
    trades = list(trades)
    events, ids = [], set()
    for i, trade in enumerate(trades):
        _aware(trade.entry_time)
        _aware(trade.exit_time)
        if trade.exit_time < trade.entry_time or not math.isfinite(trade.pnl):
            raise ValueError("invalid trade timestamps or P&L")
        trade_id = trade.trade_id or f"trade-{i}"
        if trade_id in ids:
            raise ValueError(f"duplicate trade_id: {trade_id}")
        ids.add(trade_id)
        if trade.entry_time <= as_of:
            events.append((trade.entry_time, 0, trade_id, trade))
        if trade.exit_time <= as_of:
            events.append((trade.exit_time, 1, trade_id, trade))
    for row in days:
        if row.available_at <= as_of:
            events.append((row.available_at, 2, f"{row.strategy}|{row.session_date.isoformat()}", row))
    states: dict[str, _SwingState] = defaultdict(_SwingState)
    decisions = []
    for when, kind, identity, event in sorted(events, key=lambda e: e[:3]):
        state = states[event.strategy]
        if kind == 1:
            state.close_trade(event.pnl, params)
        elif kind == 2:
            state.close_day(event, params)
        else:
            membership = universe.at(event.strategy, when)
            pf = profit_factor(state.profits, state.losses)
            age = ((when.astimezone(zone).date() - membership.started_at.astimezone(zone).date()).days
                   if membership else None)
            eligible = bool(membership and membership.eligible and membership.started_at <= when
                            and age >= params.min_age_days and state.closed > params.min_closed_trades
                            and pf is not None and params.eligible_pf_min <= pf <= params.eligible_pf_max)
            decisions.append({"trade_id": identity, "strategy": event.strategy, "entry_time": when,
                              "eligible": eligible, "prior_closed_trades": state.closed, "lifetime_pf": pf,
                              "pf_gate": state.pf_gate, "dip_gate": state.dip_gate,
                              "pf_copy": eligible and state.pf_gate, "dip_copy": eligible and state.dip_gate,
                              "realized_pnl": event.pnl if event.exit_time <= as_of else None})
    summary = {}
    for label, decision in (("always_on", None), ("eligible_always_on", "eligible"),
                            ("pf_swing", "pf_copy"), ("dip_swing", "dip_copy")):
        chosen = [r for r in decisions if decision is None or r[decision]]
        closed = [r["realized_pnl"] for r in chosen if r["realized_pnl"] is not None]
        summary[label] = {"entries": len(chosen), "closed_trades": len(closed), "net": sum(closed),
                          "profit_factor": profit_factor(sum(max(0, x) for x in closed),
                                                         sum(max(0, -x) for x in closed))}
    return {"model": "swing", "as_of": as_of, "parameters": asdict(params),
            "summary": summary, "entry_decisions": decisions}


def json_ready(value):
    if isinstance(value, dict):
        return {k: json_ready(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_ready(v) for v in value]
    if isinstance(value, (datetime, date, time)):
        return value.isoformat()
    if isinstance(value, float) and not math.isfinite(value):
        return "inf" if value > 0 else "-inf"
    return value


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="model", required=True)
    for model in ("s1", "a3", "a4", "swing"):
        sub = commands.add_parser(model)
        sub.add_argument("--as-of", required=True, type=timestamp)
        sub.add_argument("--roster", required=True)
        sub.add_argument("--daily", required=True)
        sub.add_argument("--timezone", default="America/Chicago")
        sub.add_argument("--session-close", type=time.fromisoformat, default=time(16))
        sub.add_argument("--output", type=Path)
        if model == "swing":
            sub.add_argument("--trades", required=True)
            sub.add_argument("--summary-only", action="store_true")
            defaults = SwingParameters()
            for name in ("min_age_days", "min_closed_trades", "pf_window", "pf_min_readings", "sd_min_days"):
                sub.add_argument("--" + name.replace("_", "-"), type=int, default=getattr(defaults, name))
            for name in ("eligible_pf_min", "eligible_pf_max", "pf_lower_quantile", "pf_upper_quantile",
                         "dip_multiple", "recovery_multiple"):
                sub.add_argument("--" + name.replace("_", "-"), type=float, default=getattr(defaults, name))
        else:
            sub.add_argument("--cutoff-time", type=time.fromisoformat, default=time(16, 30))
            sub.add_argument("--top-k", type=int)
            if model == "s1":
                sub.add_argument("--min-trading-days", type=int, default=20)
            else:
                sub.add_argument("--min-age-days", type=int, default=20)
                sub.add_argument("--min-weeks", type=int)
                sub.add_argument("--min-winning-week-share", type=float, default=0.5)
    args = parser.parse_args(argv)
    try:
        roster, daily = read_roster(args.roster), read_daily(args.daily)
        cls = SwingParameters if args.model == "swing" else SelectionParameters
        params = cls(**{key: getattr(args, key) for key in cls.__dataclass_fields__ if hasattr(args, key)})
        if args.model == "swing":
            report = simulate_swing(args.as_of, roster, daily, read_trades(args.trades), params)
            if args.summary_only:
                report.pop("entry_decisions")
        else:
            report = select_portfolio(args.model, args.as_of, roster, daily, params)
        text = json.dumps(json_ready(report), indent=2, allow_nan=False) + "\n"
        if args.output:
            args.output.write_text(text, encoding="utf-8")
        else:
            print(text, end="")
    except (OSError, ValueError, ZoneInfoNotFoundError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    sys.exit(main())
