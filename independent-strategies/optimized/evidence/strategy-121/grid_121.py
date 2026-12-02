"""Prespecified grid, neighbourhoods, and session-level evaluation for Strategy 121."""

from datetime import date, timedelta
from itertools import combinations, product
from math import fsum, sqrt

import numpy as np


EPOCH = date(1970, 1, 1)
MIDPOINT = (date(2026, 6, 1) - EPOCH).days
TEN_HOURS_US = 36_000_000_000
DAY_US = 86_400_000_000
ROOTS = ("NQ", "ES")
WINDOWS = {"A": (14500, 53000), "B": (220000, 14500), "C": (94500, 121500)}
PERIODS = {"A": (500, 700, 1000, 1500, 2000, 3000),
           "B": (2, 3, 4, 5, 6, 8, 10, 15), "C": (2, 3, 4, 5, 6, 8, 10, 15)}


def reference(cls):
    start, end = WINDOWS[cls]
    return {"BarSize": 1000 if cls == "A" else 5, "CloseLocMax": 0.34,
            "StopTicks": 30, "TargetTicks": 160, "MaxBarsInTrade": 20,
            "StartTime": start, "EndTime": end, "MinBarDelta": 0, "MinDeltaSl": 0}


def _time_levels(hhmmss):
    h, mmss = divmod(hhmmss, 10000)
    return tuple(((h + offset) % 24) * 10000 + mmss for offset in (-1, 0, 1))


def design(cls):
    """Stable order, reference first; BarSize and distances in NQ units."""
    ref = reference(cls)
    levels = {"CloseLocMax": (0.20, 0.34, 0.50), "StopTicks": (15, 30, 60),
              "TargetTicks": (80, 160, 240), "MaxBarsInTrade": (8, 20, 40),
              "StartTime": _time_levels(ref["StartTime"]), "EndTime": _time_levels(ref["EndTime"]),
              "MinBarDelta": (0, 10, 30), "MinDeltaSl": (0, 5, 15)}
    axes = tuple(levels)
    blocks = [*combinations(axes, 2),
              ("CloseLocMax", "StopTicks", "TargetTicks", "MaxBarsInTrade"),
              ("StartTime", "EndTime", "MinBarDelta", "MinDeltaSl"),
              ("CloseLocMax", "StopTicks", "StartTime", "MinBarDelta")]
    points = set()
    for block in blocks:
        for values in product(*(levels[key] for key in block)):
            item = dict(ref)
            item.update(zip(block, values))
            points.add(tuple(item[key] for key in axes))
    result = [ref]
    for size in PERIODS[cls]:
        for point in sorted(points):
            settings = {"BarSize": size, **dict(zip(axes, point))}
            if settings != ref:
                result.append(settings)
    return result


def market_settings(settings, market):
    params = dict(settings)
    if market in ("ES", "MES"):
        for key in ("StopTicks", "TargetTicks"):
            params[key] = max(1, round(params[key] / 5))
    elif market not in ("NQ", "MNQ"):
        raise ValueError(f"Unknown market {market!r}")
    return params


def neighbours(grid):
    """Global one-step levels only. No jumping across missing sparse-grid cells."""
    axes = tuple(grid[0])
    points = [tuple(row[axis] for axis in axes) for row in grid]
    ids = {point: i for i, point in enumerate(points)}
    if len(ids) != len(grid):
        raise ValueError("Duplicate grid setting")
    steps = []
    for axis in range(len(axes)):
        values = sorted({point[axis] for point in points})
        one_step = {v: values[max(0, j - 1):j] + values[j + 1:j + 2]
                    for j, v in enumerate(values)}
        steps.append(one_step)
    adjacent = []
    for i, point in enumerate(points):
        group = [i]
        for axis, lookup in enumerate(steps):
            for value in lookup[point[axis]]:
                other = ids.get((*point[:axis], value, *point[axis + 1:]))
                if other is not None:
                    group.append(other)
        adjacent.append(group)
    return adjacent


def _daily_results(trades, days):
    sessions = trades["session"]
    indexes = np.searchsorted(days, sessions)
    if indexes.size and (indexes.max() >= len(days) or np.any(days[indexes] != sessions)):
        raise ValueError("Exit session missing from scoring calendar")
    return np.bincount(indexes, weights=trades["net"], minlength=len(days))


def metrics(trades, days):
    """Statistics of one market over the supplied ordered session-day calendar."""
    days = np.asarray(days)
    daily = _daily_results(trades, days)
    avg = float(daily.mean()) if len(daily) else 0.0
    sd = float(daily.std()) if len(daily) else 0.0
    equity = np.r_[0., daily.cumsum()]
    losses = -trades["net"][trades["net"] < 0].sum()
    gains = trades["net"][trades["net"] > 0].sum()
    n = len(trades)
    long_holds = int(np.count_nonzero(trades["exit_us"] - trades["entry_us"] > TEN_HOURS_US))
    return {"trades": n, "days": len(daily), "net": float(daily.sum()), "usd_per_day": avg,
            "sharpe": sqrt(252) * avg / sd if sd else 0.0,
            "max_drawdown": float(np.max(np.maximum.accumulate(equity) - equity)),
            "profit_factor": float(gains / losses) if losses else None,
            "over_10h": long_holds, "over_10h_share": long_holds / n if n else 0.0}


def summarize(trades, days):
    days = np.asarray(days)
    split = int(days.searchsorted(MIDPOINT))
    before = trades["session"] < MIDPOINT
    return {"full": metrics(trades, days), "first": metrics(trades[before], days[:split]),
            "second": metrics(trades[~before], days[split:])}


def _holds_pass(summary, ref, period):
    return all(summary[root][period]["over_10h_share"] <= 0.05 or
               ref[root][period]["over_10h_share"] > 0.05 for root in ROOTS)


def _winner(rows, indexes, keys):
    return max(indexes, key=lambda i: (*(rows[i][key] for key in keys), -i), default=None)


def _strictly_beats(ref, leader, keys):
    return all(leader[key] > ref[key] for key in keys)


def selection(grid, summaries):
    if len(grid) != len(summaries):
        raise ValueError("Expected one summary per setting on each market")
    rows = []
    ref = summaries[0]
    for i, summary in enumerate(summaries):
        scores = {k: (summary["NQ"][k]["sharpe"] + summary["ES"][k]["sharpe"]) / 2
                  for k in ("full", "first", "second")}
        full_ok = _holds_pass(summary, ref, "full")
        first_ok = _holds_pass(summary, ref, "first")
        rows.append({"id": i, "F": scores["full"], "F_first": scores["first"],
                     "F_second": scores["second"], "G": min(scores["first"], scores["second"]),
                     "holding_pass": full_ok, "holding_pass_first": first_ok,
                     "allowed": full_ok and summary["NQ"]["full"]["trades"] >= 30,
                     "allowed_first": first_ok and summary["NQ"]["first"]["trades"] >= 15})
    for row, group in zip(rows, neighbours(grid)):
        row["neighbour_count"] = len(group)
        for local, own in (("neighbourhood_F", "F"), ("neighbourhood_G", "G"),
                           ("first_neighbourhood_F", "F_first"), ("second_neighbourhood_F", "F_second")):
            row[local] = fsum(rows[j][own] for j in group) / len(group)
    keys = ("neighbourhood_G", "G", "F")
    first_keys = ("first_neighbourhood_F", "F_first")
    leader = _winner(rows, (r["id"] for r in rows if r["allowed"]), keys)
    first_leader = _winner(rows, (r["id"] for r in rows if r["allowed_first"]), first_keys)
    excluded = _winner(rows, (i for i, r in enumerate(rows) if not r["holding_pass"]
                              and summaries[i]["NQ"]["full"]["trades"] >= 30), keys)
    chosen = leader if leader is not None and _strictly_beats(rows[0], rows[leader], keys) else 0
    first = (first_leader if first_leader is not None and
             _strictly_beats(rows[0], rows[first_leader], first_keys) else 0)
    return rows, {"chosen": chosen, "leader": leader, "first_chosen": first,
                  "first_leader": first_leader, "best_holding_excluded": excluded,
                  "reference_stands": chosen == 0,
                  "share_of_sets_positive": sum(r["F"] > 0 for r in rows) / len(rows),
                  "share_of_sets_positive_G": sum(r["G"] > 0 for r in rows) / len(rows),
                  "share_of_sets_positive_both": sum(r["G"] > 0 and r["F"] > 0 for r in rows) / len(rows)}


def sensitivity_sizes(cls, bar_size):
    if cls not in PERIODS or bar_size < 1:
        raise ValueError("Expected A, B or C and positive bar size")
    step = max(1, round(bar_size / 50))
    first = max(1, bar_size - 3 * step)
    return [first + i * step for i in range(7)]


def concentration(trades, days):
    """Realized profits by exit-session month; elapsed position time split at midnight on day 1."""
    days = np.asarray(days)
    daily = _daily_results(trades, days)
    best = np.argsort(-daily, kind="stable")[:5]
    best_usd = float(daily[best].sum())
    total = float(daily.sum())
    held = trades["exit_us"] - trades["entry_us"]
    months = days.astype("datetime64[D]").astype("datetime64[M]")
    exit_months = trades["session"].astype("datetime64[D]").astype("datetime64[M]")
    monthly = {}
    for month in np.unique(months):
        current = exit_months == month
        day_values = daily[months == month]
        monthly[str(month)] = {"net": float(day_values.sum()), "sessions": len(day_values),
                               "usd_per_day": float(day_values.mean()), "trades": int(current.sum()),
                               "held_hours": float(held[current].sum() / 3_600_000_000),
                               "over_10h": int(np.count_nonzero(held[current] > TEN_HOURS_US))}
    exposure = {}
    if len(trades):
        first = np.datetime64(int(trades["entry_us"].min()), "us").astype("datetime64[M]")
        last = np.datetime64(int(trades["exit_us"].max()), "us").astype("datetime64[M]")
        for month in np.arange(first, last + np.timedelta64(1, "M"), dtype="datetime64[M]"):
            start_us = int(month.astype("datetime64[us]").astype("int64"))
            end_us = int((month + np.timedelta64(1, "M")).astype("datetime64[us]").astype("int64"))
            elapsed = np.maximum(0, np.minimum(trades["exit_us"], end_us) -
                                 np.maximum(trades["entry_us"], start_us)).sum()
            exposure[str(month)] = {"hours": float(elapsed / 3_600_000_000),
                                    "share": float(elapsed / held.sum()) if held.sum() else 0.0}
    return {"net": total, "best_five_usd": best_usd,
            "best_five_share": best_usd / total if total > 0 else None,
            "best_five_sessions": [{"session": (EPOCH + timedelta(days=int(days[i]))).isoformat(),
                                    "net": float(daily[i])} for i in best],
            "monthly": monthly, "exposure_calendar_month": exposure}
