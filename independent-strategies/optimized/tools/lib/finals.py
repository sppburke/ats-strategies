"""Per-fill one-contract evaluation of ordinary Strategy Analyzer trade lists."""
import math
import os
import sys

import numpy as np

_here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _here)
sys.path.insert(1, os.path.join(os.path.dirname(_here), "lib"))
import bars
import capacity
import parity
import sel

RECENT = 2024
COSTS = ("sel", "stress_base", "stress_cons")


def metrics(d, tv, years, trades, cost_per_trade, gross_per_trade, daily_counts=None, range_ticks=None,
            unresolved=0):
    """One-contract statistics on the entire session calendar, including idle days."""
    d, years = np.asarray(d, dtype=float), np.asarray(years)
    usd = np.where(np.isfinite(d), d * tv, np.nan)
    recent = usd[years >= RECENT]
    days = len(usd)
    avg = float(usd.mean()) if days else 0.
    sd = float(usd.std(ddof=1)) if days >= 2 else 0.
    dd = float(sel.max_drawdown(usd)) if days and np.isfinite(usd).all() else np.nan
    downside = np.sqrt(np.mean(np.minimum(usd, 0.) ** 2)) if days else np.nan
    traded = int(np.count_nonzero(daily_counts)) if daily_counts is not None else np.nan
    norm = np.full(d.shape, np.nan)
    if range_ticks is not None:
        ranges = np.asarray(range_ticks, dtype=float)
        np.divide(d, ranges, out=norm, where=np.isfinite(ranges) & (ranges > 0))

    def sharpe(values, zero_if_flat):
        if zero_if_flat and (len(values) < 2 or np.ptp(values) == 0):
            return 0.
        return capacity._sharpe(values)

    def risk_ratio(numerator, denominator):
        if unresolved and denominator == 0:
            return 0.
        return capacity._ratio(numerator, denominator)

    return {
        "trades": int(trades), "traded_days": traded, "days_traded": capacity._ratio(traded, days),
        "gross/trade": float(gross_per_trade), "cost/trade": float(cost_per_trade),
        "net/trade": float(gross_per_trade - cost_per_trade), "usd/day": avg, "sd/day": sd,
        "sharpe": sharpe(usd, unresolved), "sharpe_norm": sharpe(norm, unresolved),
        "maxdd": dd, "calmar": risk_ratio(avg * sel.ANN, dd),
        "sortino": risk_ratio(avg * math.sqrt(sel.ANN), downside),
        "pf": risk_ratio(np.maximum(usd, 0.).sum(), -np.minimum(usd, 0.).sum()),
        "total": float(usd.sum()) if days else np.nan,
        # The recent-window diagnostic is zero for an empty, single-day or
        # constant sample, including a strategy entirely idle since 2024.
        "recent_sharpe": sharpe(recent, True),
        "recent_usd/day": float(recent.mean()) if len(recent) else 0.,
        "by_year": {int(y): [float(usd[years == y].sum()), sharpe(usd[years == y], unresolved)]
                    for y in np.unique(years)},
    }


def evaluate(run_id, costs=COSTS, start=None, end=None, **kw):
    if parity.valid(run_id) is not None:
        raise ValueError(f"Unusable result folder: {run_id}")
    out = {"run_id": run_id}
    for sc in costs:
        tr = capacity.Trades(run_id, sc, start=start, end=end, **kw)
        d, c, *_ = tr.daily_net(1)
        audit = capacity._counts(tr, 1, c)
        # An unmatched entry with unknown quantity stays in the audit count.
        executed = (tr.entry_quantity(1) > 0) | ~np.isfinite(c)
        priced = executed & np.isfinite(c)
        trades = int(executed.sum())
        assigned = priced & (tr.col >= 0)
        counts = np.bincount(tr.col[assigned], minlength=len(tr.cal))
        if "_cal" not in out:
            ranges = sel.avg_range(tr.root, tr.cal)
            matched = np.r_[tr.e_ok, tr.x_ok]
            out.update(root=tr.root, located=float(matched.mean()) if len(matched) else 0.,
                       _daily=d * bars.TICK_VALUE[tr.root], _cal=tr.cal,
                       exits=tr.t.loc[executed, "exit_name"].value_counts().to_dict())
        cost = float(c[priced].mean()) if priced.any() else 0.
        gross = float(tr.gross(1)[priced].mean()) if priced.any() else 0.
        m = metrics(d, bars.TICK_VALUE[tr.root], tr.cal.year, trades, cost, gross, counts, ranges,
                    unresolved=audit["unresolved_trades"])
        if not priced.any():
            # Explicitly represent an empty priced cohort as a flat book.
            m.update({k: 0. for k, v in m.items() if isinstance(v, float) and not np.isfinite(v)})
            m["by_year"] = {year: [0., 0.] for year in m["by_year"]}
        m.update(audit)
        m["unmatched fills"] = audit["unmatched_fills"]
        m["unresolved trades"] = audit["unresolved_trades"]
        out[sc] = m
    return out


def line(name, e, sc="sel"):
    m = e[sc]
    stress_base = e.get("stress_base", {}).get("sharpe", np.nan)
    stress_cons = e.get("stress_cons", {}).get("sharpe", np.nan)
    return (f"{name:34s} {m['trades']:6d} {m.get('traded_days', np.nan):5.0f} {m.get('unsupported_fills', np.nan):5.0f} "
            f"{m['gross/trade']:7.1f} {m['cost/trade']:6.1f} {m['net/trade']:7.1f} "
            f"{m['usd/day']:8.0f} {m['sd/day']:7.0f} {m['sharpe']:6.2f} {m.get('sharpe_norm', np.nan):6.2f} "
            f"{m['recent_sharpe']:6.2f} {m['recent_usd/day']:8.0f} {m['maxdd']:9.0f} "
            f"{m['calmar']:6.2f}   {stress_base:5.2f} {stress_cons:5.2f}")


HEAD = (f"{'run':34s} {'trades':>6s} {'days':>5s} {'unsup':>5s} {'gross/t':>7s} {'cost/t':>6s} "
        f"{'net/t':>7s} {'$/day':>8s} {'sd$':>7s} {'Sharpe':>6s} {'norm':>6s} {'S24+':>6s} "
        f"{'$/d 24+':>8s} {'maxDD$':>9s} {'Calmar':>6s}   {'S.sb':>5s} {'S.sc':>5s}")


def years_line(e, sc="sel"):
    return "  ".join(f"{y}: {v[0]:.0f}/{v[1]:.1f}" for y, v in e[sc]["by_year"].items())


if __name__ == "__main__":
    print(HEAD)
    for rid in sys.argv[1:]:
        e = evaluate(rid)
        print(line(rid, e))
        print("    by year ($/Sharpe): " + years_line(e))
