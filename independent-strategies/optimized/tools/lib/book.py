"""A book of strategies: daily net P&L (USD, one contract each unless sized) of several ordinary runs side by side,
their correlations and the statistics of the sum. Per-fill costs of capacity.py (scenario 'sel' unless told otherwise).

daily(run_id, scenario, n) -> pandas Series (USD per session day from fully priced trades)
book(run_ids, sizes=None, scenario="sel") -> dict including frame, stats, corr, total, counts"""
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import bars      # noqa: E402
import capacity  # noqa: E402
import sel       # noqa: E402

_T = {}


def trades_obj(run_id, scenario="sel"):
    key = (run_id, scenario)
    if key not in _T:
        _T[key] = capacity.Trades(run_id, scenario)
    return _T[key]


def daily(run_id, scenario="sel", n=1):
    """Net USD per session day at n contracts per entry (the model's costs at that size)."""
    tr = trades_obj(run_id, scenario)
    d, costs, *_ = tr.daily_net(n)
    result = pd.Series(d * bars.TICK_VALUE[tr.root] * n, index=pd.DatetimeIndex(tr.cal), name=run_id)
    result.attrs["counts"] = capacity._counts(tr, n, costs)
    return result


def stats(x):
    x = np.asarray(x, float)
    ok = np.isfinite(x)
    if not ok.all():
        return {"usd/day": np.nan, "sd/day": np.nan, "sharpe": np.nan, "maxdd": np.nan, "worst_day": np.nan, "days": int(ok.sum())}
    avg = float(x.mean()) if len(x) else 0.
    sd = float(x.std(ddof=1)) if len(x) > 1 else 0.
    return {"usd/day": avg, "sd/day": sd, "sharpe": avg / sd * math.sqrt(sel.ANN) if sd > 0 else 0.,
            "maxdd": float(sel.max_drawdown(x)) if len(x) else 0., "worst_day": float(x.min()) if len(x) else 0.,
            "days": len(x)}


def book(run_ids, sizes=None, scenario="sel", start=None, end=None, names=None):
    """The strategies' daily series on the union of their calendars (a strategy without a session that day counts 0),
    each at its size (default 1), their statistics, the correlation matrix and the total.
    Counts audit each full run at its requested size. start/end slice the marked daily P&L."""
    sizes = sizes or {}
    cols = {}
    for i, rid in enumerate(run_ids):
        s = daily(rid, scenario, sizes.get(rid, 1))
        cols[(names or run_ids)[i]] = s
    f = pd.DataFrame(cols).sort_index()
    if start is not None:
        f = f[f.index >= pd.Timestamp(start)]
    if end is not None:
        f = f[f.index <= pd.Timestamp(end)]
    # A calendar gap after inception contributes zero. An existing session with
    # missing P&L remains unknown, including a strategy's first session.
    idx = pd.DatetimeIndex(f.index)
    if cols and all(len(s) for s in cols.values()):
        idx = idx[idx >= max(s.index.min() for s in cols.values())]
    else:
        idx = idx[:0]
    common = pd.DataFrame({c: s.reindex(idx, fill_value=0.) for c, s in cols.items()}, index=idx)
    total = common.sum(axis=1, skipna=False)
    complete = common.loc[:, np.isfinite(common).all()]
    corr = complete.corr().fillna(0.).reindex(index=common.columns, columns=common.columns)
    out = {"frame": f, "common": common, "corr": corr, "total": total,
           "counts": {c: s.attrs.get("counts", {}) for c, s in cols.items()},
           "stats": {c: stats(common[c]) for c in common}, "total_stats": stats(total)}
    rec = common[common.index.year >= common.index.year.max() - sel.RECENT_YEARS + 1]
    out["recent_stats"] = {c: stats(rec[c]) for c in rec}
    out["recent_total"] = stats(total.loc[rec.index])
    out["by_year"] = {int(y): stats(total[total.index.year == y]) for y in sorted(set(total.index.year))}
    return out


def text(b, title="book"):
    dates = b["common"].index
    span = f" {dates[0].date()} .. {dates[-1].date()}" if len(dates) else ""
    L = [f"=== {title}: {len(dates)} common session days{span}",
         f"{'strategy':34s} {'$/day':>8s} {'sd':>8s} {'Sharpe':>6s} {'maxDD':>9s} {'worst':>8s} {'rec.$':>7s} {'rec.Sh':>6s}"]
    for c, s in b["stats"].items():
        r = b["recent_stats"][c]
        L.append(f"{c:34s} {s['usd/day']:8.0f} {s['sd/day']:8.0f} {s['sharpe']:6.2f} {s['maxdd']:9.0f} {s['worst_day']:8.0f} {r['usd/day']:7.0f} {r['sharpe']:6.2f}")
    s, r = b["total_stats"], b["recent_total"]
    L.append(f"{'TOTAL':34s} {s['usd/day']:8.0f} {s['sd/day']:8.0f} {s['sharpe']:6.2f} {s['maxdd']:9.0f} {s['worst_day']:8.0f} {r['usd/day']:7.0f} {r['sharpe']:6.2f}")
    L.append(f"capital carried at 0.5% daily volatility: ${s['sd/day'] / 0.005:,.0f}")
    L.append("by year ($/day, Sharpe): " + "  ".join(f"{y}: {v['usd/day']:.0f}/{v['sharpe']:.1f}" for y, v in b["by_year"].items()))
    L.append("correlations of daily P&L:")
    L.append(b["corr"].round(2).to_string())
    return "\n".join(L)
