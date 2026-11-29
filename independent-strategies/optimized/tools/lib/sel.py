"""Offline parameter selection from AtsOptLog iteration logs (format: opt/cs/AtsOptLog.cs).

A grid is every iteration of one or more optimizer runs of one strategy on one instrument: for each parameter set, the
profit in ticks, the number of trades and the number of fills that are not limit orders, per calendar day. Everything
else (costs, risk-adjusted return, walk-forward, overfitting checks) is computed here.

Conventions
  - one contract per trade (the logs are checked for it), so a day's ticks are per contract;
  - optimizer logs: a day is the calendar day of the exit (platform clock, US Central), which is what the log
    records; exits on days without a session (Sunday evening) go to the next session day. An exit between 17:00 and
    midnight therefore counts one session early. Trade lists (from_trades) use the session day, (time + 7 h).
    Every session day of the instrument counts, traded or not;
  - a grid is first laid on the instrument's whole calendar and then cut to the dates asked for: nothing from
    outside those dates is folded into them;
  - cost per day = slip * (fills that are not limit orders) + commission in ticks * trades. With a named cost model
    the cost per fill is the set's average over its whole run (the log has the hours of the fills only as totals of
    the run), applied to each day's fills: a set's cost on one day depends on where its other fills were;
  - "norm" series: the day's net ticks divided by the average full-session range (ticks) of the 20 complete sessions
    before it, so that quiet and volatile years weigh the same.
"""
import itertools
import json
import math
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, os.path.dirname(__file__))
import bars  # noqa: E402

S = bars.S
RUNS = S + "/opt/runs"
EPOCH = pd.Timestamp("2000-01-01")
ANN = 252
# Assumptions (stated in every report): all-in commission and fees per contract per round trip, USD.
COMM_RT = {"NQ": 5.0, "ES": 5.0, "MNQ": 1.5, "MES": 1.5}
FAMILY = {"NQ": "NQ", "MNQ": "NQ", "ES": "ES", "MES": "ES"}
# Cost models (assumptions; spreads and fees from opt/capacity/capacity_params.json, full spread in ticks cash/extended,
# fee in USD per side). "sel" is the one used to choose settings: the base spreads and fees with a stop buffer of
# kappa 0.05 (the adverse travel of a 0.25 s delay under a random walk); "base" and "conservative" use the capacity
# model's own stop buffers (0.15 and 0.35).
COST = {
    "sel": {"spread": {"NQ": (2.0, 6.0), "MNQ": (2.5, 6.0), "ES": (1.25, 2.0), "MES": (1.5, 2.5)},
            "fee": {"NQ": 2.5, "ES": 2.5, "MNQ": 0.75, "MES": 0.75}, "kappa": 0.05},
    "base": {"spread": {"NQ": (2.0, 6.0), "MNQ": (2.5, 6.0), "ES": (1.25, 2.0), "MES": (1.5, 2.5)},
             "fee": {"NQ": 2.5, "ES": 2.5, "MNQ": 0.75, "MES": 0.75}, "kappa": 0.15},
    "conservative": {"spread": {"NQ": (3.0, 8.0), "MNQ": (4.0, 9.0), "ES": (2.0, 3.0), "MES": (2.5, 4.0)},
                     "fee": {"NQ": 3.5, "ES": 3.5, "MNQ": 1.25, "MES": 1.25}, "kappa": 0.35},
}
# Share of each clock hour (Central) inside the cash session 08:30-15:00: the log has fills by hour only, so the hour
# from 08:00 is taken as half cash, half extended. Cash holidays are not known here (the per-fill evaluation knows them).
CASH_SHARE = np.zeros(24)
CASH_SHARE[9:15] = 1.0
CASH_SHARE[8] = 0.5
# one-minute volatility (RMS of the range-based proxy, ticks) as a share of the average full-session range:
# measured on the exported bars, 2019-2026: about 0.035 in the cash session, 0.016 outside it (NQ and ES alike)
SIGMA_SHARE = (0.035, 0.016)


def _num(v):
    if v in ("True", "False"):
        return v == "True"
    try:
        f = float(v)
    except ValueError:
        return v
    return int(f) if f == int(f) and "." not in v and "E" not in v.upper() else f


class Grid:
    """params: DataFrame (one row per parameter set, only the settings that vary); fixed: the others;
    ticks, fills, trades: arrays [sets, days]; cal: DatetimeIndex of the days; summary: DataFrame of the log's totals."""

    def __init__(self, root, strategy, bars_period, params, fixed, ticks, fills, trades, cal, summary, hours, runs, ftot=None):
        self.root, self.strategy, self.bars_period = root, strategy, bars_period
        self.params, self.fixed = params, fixed
        self.ticks, self.fills, self.trades = ticks, fills, trades
        self.cal, self.summary, self.hours, self.runs = cal, summary, hours, runs
        # fills that are not limit orders over each set's WHOLE run: the population the hour and stop totals describe
        self.ftot = np.asarray(fills.sum(1) if ftot is None else ftot, np.float64)
        self.years = np.asarray(cal.year)
        self.tick_value = bars.TICK_VALUE[root]

    @property
    def n(self):
        return len(self.params)

    def net(self, slip=1.0, comm_rt=None, size=1, yscale=1.0):
        """Net ticks per contract per day [sets, days]. slip: ticks per fill that is not a limit order (a number), or
        the name of a cost model ("sel", "base", "conservative"; see cost_per_fill). size: contracts per order; above
        one, every fill that is not a limit order also pays what that size adds to the impact (size_impact)."""
        if isinstance(slip, str):
            per_fill, comm = self.cost_per_fill(slip, size=size, yscale=yscale)
            return self.ticks - per_fill * self.fills - comm * self.trades
        comm = (COMM_RT[self.root] if comm_rt is None else comm_rt) / self.tick_value
        return self.ticks - slip * self.fills - comm * self.trades

    def cost_per_fill(self, model="sel", size=1, yscale=1.0):
        """Cost in ticks of a fill that is not a limit order, [sets, days], and the commission in ticks per trade.
        Half the spread at the hour of the fill (cash 08:30-15:00 Central, wider outside) plus, for the share of those
        fills that are stop exits, kappa x minute volatility, where minute volatility is taken as a fixed share of the
        average daily range of the day. The hours and the stop share are each set's totals over its whole run (the log
        has no more), whatever dates the grid has been cut to."""
        m = COST[model]
        cash, ext = m["spread"][self.root]
        hs = CASH_SHARE * cash / 2.0 + (1 - CASH_SHARE) * ext / 2.0
        ratio = CASH_SHARE * SIGMA_SHARE[0] + (1 - CASH_SHARE) * SIGMA_SHARE[1]
        eh = self.hours[:, 0, :].astype(np.float64)          # entries by hour (all of them)
        xh = self.hours[:, 1, :].astype(np.float64)          # exits that are not limit orders, by hour
        F = np.maximum(self.ftot, 1e-9)
        ne = np.maximum(F - xh.sum(1), 0.0)                  # entries that are not limit orders
        we = ne / np.maximum(eh.sum(1), 1e-9)
        hs_eff = ((eh * we[:, None] + xh) * hs[None, :]).sum(1) / F
        if "x_stop" in self.summary:
            stops = self.summary["x_stop"].to_numpy(np.float64)
        else:
            stops = np.zeros(self.n)
        c_eff = (xh * ratio[None, :]).sum(1) / np.maximum(xh.sum(1), 1e-9)
        stop_share = stops / F
        rng = avg_range(self.root, self.cal)
        per_fill = hs_eff[:, None] + (m["kappa"] * c_eff * stop_share)[:, None] * rng[None, :]
        if size and size > 1:
            w = (eh * we[:, None] + xh) / F[:, None]             # where the set's non-limit fills are, by hour
            per_fill = per_fill + yscale * (w @ size_impact(self.root, self.cal, size))
        return per_fill.astype(np.float32), 2.0 * m["fee"][self.root] / self.tick_value

    def find(self, **values):
        """Index of the parameter set with these values (the settings not named must be unique among the matches)."""
        m = np.ones(self.n, bool)
        for k, v in values.items():
            if k in self.params.columns:
                col = self.params[k].to_numpy()
                m &= np.isclose(col.astype(float), float(v)) if not isinstance(v, (bool, str)) else (col == v)
            elif k in self.fixed:
                if str(self.fixed[k]) != str(v) and not (not isinstance(v, (bool, str)) and math.isclose(float(self.fixed[k]), float(v))):
                    return None
            else:
                raise KeyError(k)
        idx = np.flatnonzero(m)
        return int(idx[0]) if len(idx) == 1 else None

    def subset(self, mask):
        mask = np.asarray(mask)
        p = self.params[mask].reset_index(drop=True)
        fixed = dict(self.fixed)
        for c in list(p.columns):
            if p[c].nunique() == 1:
                fixed[c] = p[c].iloc[0]
                p = p.drop(columns=c)
        return Grid(self.root, self.strategy, self.bars_period, p, fixed, self.ticks[mask], self.fills[mask], self.trades[mask],
                    self.cal, self.summary[mask].reset_index(drop=True), self.hours[mask], self.runs, self.ftot[mask])

    def reorder(self, order, cols=None):
        """The same grid with its sets in another order (and its varying settings in the order `cols`)."""
        p = self.params.iloc[order].reset_index(drop=True)
        return Grid(self.root, self.strategy, self.bars_period, p[cols] if cols else p, self.fixed, self.ticks[order],
                    self.fills[order], self.trades[order], self.cal, self.summary.iloc[order].reset_index(drop=True),
                    self.hours[order], self.runs, self.ftot[order])

    def period(self, start=None, end=None):
        m = np.ones(len(self.cal), bool)
        if start is not None:
            m &= self.cal >= pd.Timestamp(start)
        if end is not None:
            m &= self.cal <= pd.Timestamp(end)
        return Grid(self.root, self.strategy, self.bars_period, self.params, self.fixed, self.ticks[:, m], self.fills[:, m],
                    self.trades[:, m], self.cal[m], self.summary, self.hours, self.runs, self.ftot)


def calendar(root, start=None, end=None):
    d = bars.daily(root)
    full = d["bars"] >= 0  # every session day, short ones included
    cal = d.index[full]
    if start is not None:
        cal = cal[cal >= pd.Timestamp(start)]
    if end is not None:
        cal = cal[cal <= pd.Timestamp(end)]
    return cal


def avg_range(root, cal, lookback=20):
    """Average full-session range in ticks of the last `lookback` complete sessions BEFORE each day of cal. A session
    is complete when it has at least 70% of the bars of the longest session seen up to then (known at the time, as
    in OpenOptimizedBase). Nothing later than the day is used, with one exception that cannot be avoided: the first
    session of the history has nothing before it and takes its own range. Days two to five use what exists."""
    d = bars.daily(root)
    complete = d["bars"] >= 0.7 * d["bars"].cummax()
    stat = d.loc[complete, "range_ticks"].rolling(lookback, min_periods=1).mean()
    known = stat.reindex(d.index).ffill().shift(1)        # as of the close of the session before
    known.iloc[0] = d["range_ticks"].iloc[0]
    known = known.fillna(d["range_ticks"].expanding().mean().shift(1))   # early sessions that were all short
    out = known.reindex(cal)
    if out.isna().any():
        raise ValueError(f"{root}: {int(out.isna().sum())} days of the calendar have no bars")
    return out.to_numpy()


_SIZE = {}


def size_impact(root, cal, size):
    """[24 clock hours, days of cal]: ticks per contract that an order of `size` contracts pays over a one-contract
    order (opt/capacity/CAPACITY_MODEL.md, base parameters without the fast-minute surcharges):
    max(Y sigma_h sqrt(size / V_h), J1 sqrt(size)) - max(Y sigma_h sqrt(1 / V_h), J1), with sigma_h and V_h the hour's
    one-minute volatility and median volume per minute over the 60 sessions before the day, J1 the family's daily
    term at one contract."""
    key = (root, size, len(cal), str(cal[0]), str(cal[-1]))
    if key in _SIZE:
        return _SIZE[key]
    import capacity
    m, pr = capacity.matrices(root), capacity.profiles(root)
    ins = capacity.P["instruments"][root]["base"]
    hour = (17 + np.arange(capacity.NMIN) // 60) % 24
    nd = len(m["days"])
    sig, vol = np.full((nd, 24), np.nan), np.full((nd, 24), np.nan)
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)          # the first sessions have no profile yet (all NaN)
        for h in range(24):
            cols = hour == h
            if cols.any():
                sig[:, h] = np.sqrt(np.nanmean(pr["u0"][:, cols].astype(np.float64) ** 2, axis=1))
                vol[:, h] = np.nanmean(pr["v50"][:, cols].astype(np.float64), axis=1)
    sig[:, 16], vol[:, 16] = sig[:, 15], vol[:, 15]              # no bars 16:00-17:00: a fill booked there is the close
    dd = capacity.daily(root)
    days = pd.DatetimeIndex(m["days"])
    w = capacity.P["instruments"][root]["mini_equivalents"]
    j1 = (capacity.P["shared"]["base"]["parent_impact_y"] * dd["sigma_D"] * np.sqrt(w / dd["D50"])).reindex(days).to_numpy()
    y = ins["local_impact_y"]
    with np.errstate(divide="ignore", invalid="ignore"):
        loc1 = y * np.maximum(sig, 1.0) / np.sqrt(np.maximum(vol, 1e-9))
    one = np.fmax(loc1, j1[:, None])
    big = np.fmax(loc1 * math.sqrt(size), j1[:, None] * math.sqrt(size))
    ex = pd.DataFrame(big - one, index=days).ffill().bfill()
    out = ex.reindex(cal, method="ffill").bfill().to_numpy().T
    _SIZE[key] = out
    return out


def _window(root, start=None, end=None):
    """The session days from start to end, and a function that places day numbers (days since EPOCH) on them: each
    goes to the first session day on or after it within the instrument's WHOLE calendar; -1 when that day is outside
    start..end (or after the last bar)."""
    full = calendar(root)
    fulln = ((full - EPOCH).days).to_numpy()
    keep = np.ones(len(full), bool)
    if start is not None:
        keep &= full >= pd.to_datetime(start)
    if end is not None:
        keep &= full <= pd.to_datetime(end)
    index = np.where(keep, np.cumsum(keep) - 1, -1)

    def place(daynum):
        col = np.searchsorted(fulln, np.asarray(daynum, np.int64), side="left")
        ok = col < len(full)
        out = np.full(len(col), -1, np.int64)
        out[ok] = index[col[ok]]
        return out

    return full[keep], place


def load(run_ids, root=None, start=None, end=None, quiet=False):
    """Read one or more runs (their parameter sets together form the grid). root: NQ, ES, MNQ, MES (default: from the log)."""
    if isinstance(run_ids, str):
        run_ids = [run_ids]
    rows, seen = [], set()
    strategy = period = instrument = None
    for rid in run_ids:
        path = f"{RUNS}/{rid}/iterations.csv"
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                p = line.rstrip("\r\n").split("|")
                if len(p) < 8:
                    continue
                if strategy is None:
                    strategy, instrument, period = p[0], p[1], p[2]
                elif (p[0], p[1], p[2]) != (strategy, instrument, period):
                    raise ValueError(f"{rid}: {p[0]} {p[1]} {p[2]} does not belong with {strategy} {instrument} {period}")
                if p[3] in seen:
                    continue
                seen.add(p[3])
                rows.append(p)
    if not rows:
        raise RuntimeError(f"no iterations in {run_ids}")
    root = root or instrument.split()[0]
    meta = {}
    for rid in run_ids:
        try:
            meta[rid] = json.load(open(f"{RUNS}/{rid}/meta.json"))
        except Exception:
            meta[rid] = {}
    m0 = meta[run_ids[0]]
    spec = m0.get("spec") or {}
    run_from, run_to = spec.get("from") or m0.get("from_applied"), spec.get("to") or m0.get("to_applied")
    for rid in run_ids[1:]:
        sp = meta[rid].get("spec") or {}
        other = (sp.get("from") or meta[rid].get("from_applied"), sp.get("to") or meta[rid].get("to_applied"))
        if other != (run_from, run_to):
            raise ValueError(f"{rid}: dates {other} differ from {run_ids[0]}'s {(run_from, run_to)}")
    start = start or run_from
    end = end or run_to
    cal, place = _window(root, start, end)
    n, d = len(rows), len(cal)
    ticks = np.zeros((n, d), np.float32)
    fills = np.zeros((n, d), np.float32)
    trades = np.zeros((n, d), np.float32)
    ftot = np.zeros(n, np.float64)
    settings, summ, hours = [], [], np.zeros((n, 2, 24), np.int32)
    lost = 0
    for i, p in enumerate(rows):
        settings.append({k: _num(v) for k, v in (kv.split("=", 1) for kv in p[3].split(";") if kv)})
        summ.append([float(x) for x in p[4].split(";")])
        hours[i, 0] = np.array(p[5].split(","), np.int32)
        hours[i, 1] = np.array(p[6].split(","), np.int32)
        if p[7]:
            a = np.array(p[7].replace(";", ",").rstrip(",").split(","), np.float64).reshape(-1, 5)
            col = place(a[:, 0].astype(np.int64))
            ok = col >= 0
            lost += int((~ok).sum())
            ftot[i] = a[:, 3].sum()
            np.add.at(ticks[i], col[ok], a[ok, 1])
            np.add.at(fills[i], col[ok], a[ok, 3])
            np.add.at(trades[i], col[ok], a[ok, 4])
            if not np.allclose(a[:, 2], a[:, 4]):
                raise RuntimeError(f"{run_ids}: a trade of more than one contract (row {i}); the per-contract series cannot be recovered")
    allp = pd.DataFrame(settings)
    vary = [c for c in allp.columns if allp[c].nunique(dropna=False) > 1]
    fixed = {c: allp[c].iloc[0] for c in allp.columns if c not in vary}
    cols = ["trades", "long", "wins", "qticks", "q", "minq", "maxq", "dd", "minutes", "x_limit", "x_stop", "x_market", "mae", "mfe"]
    summary = pd.DataFrame(summ, columns=cols)
    if not quiet:
        print(f"{'+'.join(run_ids)}: {strategy} {instrument} {period}  sets={n} days={d} ({cal[0].date()}..{cal[-1].date()})"
              f"  vary={vary}  trades/set median={int(summary['trades'].median())}" + (f"  day records outside these dates: {lost}" if lost else ""))
    return Grid(root, strategy, period, allp[vary].reset_index(drop=True), fixed, ticks, fills, trades, cal, summary, hours, list(run_ids), ftot)


# ---------------------------------------------------------------------------------------------------------- statistics
def sharpe(x, axis=-1):
    x = np.asarray(x, np.float64)
    sd = x.std(axis=axis, ddof=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(sd > 0, x.mean(axis=axis) / sd * math.sqrt(ANN), 0.0)


def max_drawdown(x, axis=-1):
    c = np.cumsum(np.asarray(x, np.float64), axis=axis)
    peak = np.maximum.accumulate(np.maximum(c, 0), axis=axis)
    return (peak - c).max(axis=axis)


def table(x, trades=None):
    """Metrics per parameter set of daily series x [sets, days]. A ratio whose denominator is zero is inf when its
    numerator is positive and nan otherwise (never 0). days_traded needs the trade counts."""
    x = np.asarray(x, np.float64)
    mean, sd = x.mean(1), x.std(1, ddof=1)
    down = np.sqrt((np.minimum(x, 0) ** 2).mean(1))
    dd = max_drawdown(x)
    pos, neg = np.maximum(x, 0).sum(1), -np.minimum(x, 0).sum(1)

    def ratio(num, den):
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.where(den > 0, num / np.where(den > 0, den, 1), np.where(num > 0, np.inf, np.nan))

    out = pd.DataFrame({
        "mean": mean, "sd": sd,
        "sharpe": np.where(sd > 0, mean / np.where(sd > 0, sd, 1) * math.sqrt(ANN), 0),
        "sortino": ratio(mean * math.sqrt(ANN), down),
        "maxdd": dd,
        "calmar": ratio(mean * ANN, dd),
        "pf": ratio(pos, neg),
        "total": x.sum(1),
    })
    if trades is not None:
        tr = np.asarray(trades, np.float64)
        t = tr.sum(1)
        out["trades"] = t
        out["per_trade"] = np.where(t > 0, x.sum(1) / np.maximum(t, 1), 0)
        out["days_traded"] = (tr > 0).mean(1)
    return out


def by_year(x, years):
    """Net per year and Sharpe per year of one series."""
    x = np.asarray(x, np.float64)
    rows = []
    for y in np.unique(years):
        m = years == y
        rows.append({"year": int(y), "days": int(m.sum()), "total": float(x[m].sum()), "sharpe": float(sharpe(x[m]))})
    return pd.DataFrame(rows)


def _ordinal(col):
    """Is this setting a number whose values have an order worth smoothing over (not a switch, not a name)?"""
    return pd.api.types.is_numeric_dtype(col.dtype) and not pd.api.types.is_bool_dtype(col.dtype)


def lattice(params):
    """Neighbours on the parameter lattice: sets that differ in exactly one numeric setting by one grid step
    (switches and named modes have no neighbours: they must be equal)."""
    cols = [c for c in params.columns if _ordinal(params[c])]
    other = [c for c in params.columns if c not in cols]
    levels = {c: {v: i for i, v in enumerate(sorted(params[c].unique()))} for c in cols}
    key = {}
    coords = []
    for i, row in enumerate(params.itertuples(index=False)):
        r = dict(zip(params.columns, row))
        k = tuple(levels[c][r[c]] for c in cols) + tuple(r[c] for c in other)
        key[k] = i
        coords.append(k)
    nb = []
    for i, k in enumerate(coords):
        mine = []
        for j in range(len(cols)):
            for step in (-1, 1):
                kk = k[:j] + (k[j] + step,) + k[j + 1:]
                if kk in key:
                    mine.append(key[kk])
        nb.append(mine)
    return nb


def smooth(score, nb):
    """Plateau score: the mean of a set's score and its lattice neighbours' (a lone spike is pulled down)."""
    score = np.asarray(score, np.float64)
    out = np.empty_like(score)
    for i, mine in enumerate(nb):
        out[i] = (score[i] + score[mine].sum()) / (1 + len(mine)) if mine else score[i]
    return out


# ------------------------------------------------------------------------------------------------- the selection rule
RECENT_YEARS = 3        # "recent regime": the last three calendar years of the part of the history looked at


def rule(xs, yrs, trs, masks=None, nb=None, min_trades_per_year=20):
    """THE rule that picks a parameter set from a part of the history; the same function is used for the final choice,
    inside every walk-forward fold and inside every cross-validation split.

    xs: one array [sets, days] of daily (norm) net per instrument; yrs: each instrument's year per day; trs: each
    instrument's trades [sets, days]; masks: each instrument's days of the part (None = all).
    Score of a set = mean over instruments of 0.5 x Sharpe over the part + 0.5 x Sharpe over the part's last
    RECENT_YEARS calendar years; smoothed over lattice neighbours when nb is given. A set is eligible when on every
    instrument it has at least min_trades_per_year trades per 252 days of the part.
    Returns (index of the best eligible set or None, smoothed score, raw score, eligible)."""
    raws, ok = [], np.ones(xs[0].shape[0], bool)
    for k, (x, y, tr) in enumerate(zip(xs, yrs, trs)):
        m = np.ones(x.shape[1], bool) if masks is None or masks[k] is None else masks[k]
        if m.sum() < 2:
            raise ValueError("the part of the history has fewer than two days")
        rec = m & (y > y[m].max() - RECENT_YEARS)
        raws.append(0.5 * sharpe(x[:, m]) + 0.5 * sharpe(x[:, rec]))
        ok &= tr[:, m].sum(1) >= min_trades_per_year * m.sum() / ANN
    raw = np.mean(raws, axis=0)
    score = smooth(raw, nb) if nb is not None else raw
    cand = np.where(ok, score, -np.inf)
    best = int(np.argmax(cand)) if ok.any() else None
    return best, score, raw, ok


def walk_forward(xs, yrs, trs, k, nb=None, min_train=2, min_trades_per_year=20, own=False):
    """Out-of-sample series of instrument k: for every test year with at least min_train earlier years of its own
    history, the rule picks a set from the days before that year (each instrument cut by its OWN dates; with `own`
    from instrument k alone) and its result on instrument k in the test year is kept.
    Returns (series over instrument k's days, mask of the days covered, {year: chosen index})."""
    use = [k] if own else list(range(len(xs)))
    years = yrs[k]
    ys = sorted(np.unique(years))
    oos = np.zeros(xs[k].shape[1], np.float64)
    mask = np.zeros(xs[k].shape[1], bool)
    choice = {}
    for y in ys[min_train:]:
        parts = [j for j in use if (yrs[j] < y).sum() >= 2]
        i = rule([xs[j] for j in parts], [yrs[j] for j in parts], [trs[j] for j in parts],
                 [yrs[j] < y for j in parts], nb, min_trades_per_year)[0]
        if i is None:
            continue
        te = years == y
        oos[te] = xs[k][i, te]
        mask |= te
        choice[int(y)] = i
    return oos, mask, choice


def _midrank(b, i):
    """Relative rank of b[i] among b, CSCV convention: one-based midrank / (N + 1)."""
    return ((b < b[i]).sum() + 0.5 * (b == b[i]).sum() + 0.5) / (len(b) + 1.0)


def pbo(x, blocks=10):
    """Probability of backtest overfitting by combinatorially symmetric cross-validation (Bailey, Borwein, Lopez de
    Prado, Zhu) with the plain rule "best Sharpe": days cut into `blocks` consecutive blocks (an even number); for
    every half/half split the relative out-of-sample rank of the in-sample best set (ties among in-sample bests are
    averaged). Returns (pbo, median relative rank, mean OOS Sharpe of the in-sample best, mean IS Sharpe of it)."""
    x = np.asarray(x, np.float64)
    n, d = x.shape
    if blocks % 2 or d < 2 * blocks:
        raise ValueError("CSCV needs an even number of blocks, each with at least two days")
    edges = np.linspace(0, d, blocks + 1).astype(int)
    cnt = np.diff(edges).astype(np.float64)
    s1 = np.stack([x[:, a:b].sum(1) for a, b in zip(edges[:-1], edges[1:])], 1)
    s2 = np.stack([(x[:, a:b] ** 2).sum(1) for a, b in zip(edges[:-1], edges[1:])], 1)

    def sr(sel):
        c = cnt[sel].sum()
        m = s1[:, sel].sum(1) / c
        v = (s2[:, sel].sum(1) - c * m * m) / (c - 1)
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.where(v > 0, m / np.sqrt(np.where(v > 0, v, 1)) * math.sqrt(ANN), 0)

    below, pct, oos_sr, is_sr = 0.0, [], [], []
    combos = list(itertools.combinations(range(blocks), blocks // 2))
    for c in combos:
        ins = np.zeros(blocks, bool)
        ins[list(c)] = True
        a, b = sr(ins), sr(~ins)
        win = np.flatnonzero(a == a.max())
        w = np.array([_midrank(b, i) for i in win])
        pct.append(w.mean())
        below += ((w < 0.5) + 0.5 * (w == 0.5)).mean()
        oos_sr.append(b[win].mean())
        is_sr.append(a.max())
    return below / len(combos), float(np.median(pct)), float(np.mean(oos_sr)), float(np.mean(is_sr))


def pbo_rule(xs, yrs, trs, cals, nb=None, blocks=10, min_trades_per_year=20):
    """The same cross-validation with THE selection rule (rule()) applied inside every split, jointly over the
    instruments: the days are cut into `blocks` consecutive date ranges (the same dates for every instrument); in each
    half/half split the rule picks a set on the in-sample half and its out-of-sample result is the mean over the
    instruments of its Sharpe on the other half, ranked among all sets.
    Returns (pbo, median relative rank, mean OOS Sharpe of the in-sample choice, mean IS raw score of it, splits used)."""
    if blocks % 2:
        raise ValueError("CSCV needs an even number of blocks")
    all_days = cals[0]
    for c in cals[1:]:
        all_days = all_days.union(c)
    cuts = all_days[np.linspace(0, len(all_days), blocks + 1).astype(int)[1:-1]]
    blk = [np.searchsorted(cuts.values, c.values, side="right") for c in cals]
    below, pct, oos_sr, is_sr, used = 0.0, [], [], [], 0
    for c in itertools.combinations(range(blocks), blocks // 2):
        ins = [np.isin(b, c) for b in blk]
        if any(m.sum() < 2 or (~m).sum() < 2 for m in ins):
            continue
        i, _, raw, _ = rule(xs, yrs, trs, ins, nb, min_trades_per_year)
        if i is None:
            continue
        b = np.mean([sharpe(x[:, ~m]) for x, m in zip(xs, ins)], axis=0)
        w = _midrank(b, i)
        used += 1
        pct.append(w)
        below += (w < 0.5) + 0.5 * (w == 0.5)
        oos_sr.append(b[i])
        is_sr.append(raw[i])
    if not used:
        return float("nan"), float("nan"), float("nan"), float("nan"), 0
    return below / used, float(np.median(pct)), float(np.mean(oos_sr)), float(np.mean(is_sr)), used


def deflated_sharpe(x, trial_sharpes_ann, n_trials):
    """Deflated Sharpe ratio (Bailey & Lopez de Prado 2014) of one daily series, given the annualised Sharpes of the
    trials it was chosen from and the number of independent trials assumed (count every set ever tried on these
    data, earlier grids included). With one trial it is the probabilistic Sharpe ratio against zero.
    Returns (probability, the expected maximum annualised Sharpe of n_trials unskilled trials)."""
    x = np.asarray(x, np.float64)
    t = len(x)
    sr = x.mean() / x.std(ddof=1)
    g3, g4 = stats.skew(x), stats.kurtosis(x, fisher=False)
    ts = np.asarray(trial_sharpes_ann, np.float64)
    n_trials = float(n_trials)
    if n_trials <= 1 or len(ts) < 2:
        sr0 = 0.0
    else:
        v = np.var(ts / math.sqrt(ANN), ddof=1)
        em = 0.5772156649
        sr0 = math.sqrt(v) * ((1 - em) * stats.norm.ppf(1 - 1 / n_trials) + em * stats.norm.ppf(1 - 1 / (n_trials * math.e)))
    den = math.sqrt(max(1e-12, 1 - g3 * sr + (g4 - 1) / 4 * sr * sr))
    return float(stats.norm.cdf((sr - sr0) * math.sqrt(t - 1) / den)), float(sr0 * math.sqrt(ANN))


def effective_trials(x):
    """Number of independent trials implied by the correlation of ALL the sets' daily series: the participation ratio
    of the correlation matrix's eigenvalues, (sum)^2 / sum of squares = n^2 / ||C||_F^2, computed from the days x days
    Gram matrix (exact, no sampling). It cannot exceed the number of days."""
    x = np.asarray(x, np.float64)
    sd = x.std(1)
    z = x[sd > 0]
    n = len(z)
    if n < 2:
        return float(n)
    z = (z - z.mean(1, keepdims=True)) / z.std(1, keepdims=True)
    g = z.T @ z / z.shape[1]                      # days x days; ||Z Z'/d||_F = ||Z'Z/d||_F
    return float(n * n / (g * g).sum())


def boot_sharpe(x, y=None, block=5, reps=2000, seed=11):
    """Moving-block bootstrap of the annualised Sharpe of x (and, with y, of the difference x - y on the same days):
    returns (5%, 50%, 95%) and, with y, also the share of resamples in which x's Sharpe is above y's."""
    x = np.asarray(x, np.float64)
    d = len(x)
    rng = np.random.default_rng(seed)
    nb = int(math.ceil(d / block))
    starts = rng.integers(0, d - block + 1, size=(reps, nb))
    idx = (starts[:, :, None] + np.arange(block)[None, None, :]).reshape(reps, -1)[:, :d]
    sx = sharpe(x[idx])
    if y is None:
        return tuple(np.percentile(sx, [5, 50, 95]))
    sy = sharpe(np.asarray(y, np.float64)[idx])
    return tuple(np.percentile(sx - sy, [5, 50, 95])) + (float((sx > sy).mean()),)


def describe(grid, i):
    """The settings of set i (those that vary in the grid)."""
    return {k: (v.item() if hasattr(v, "item") else v) for k, v in grid.params.iloc[i].to_dict().items()}


# ------------------------------------------------------------------------------------------- ordinary runs (trade lists)
RESULTS = S + "/results"
TRADE_COLS = ["n", "instrument", "side", "qty", "entry", "exit", "t_in", "t_out", "entry_name", "exit_name", "profit", "commission",
              "mae", "mfe", "points", "mode"]


def read_trades(run_id):
    """The trade list of an ordinary Strategy Analyzer run (results/<run_id>/trades.csv), one row per trade, with
    ticks per contract (signed), and the adverse and favourable excursions in ticks per contract."""
    path = f"{RESULTS}/{run_id}/trades.csv"
    try:
        t = pd.read_csv(path, header=None, names=TRADE_COLS, encoding="utf-8-sig")
    except pd.errors.EmptyDataError:
        t = pd.DataFrame(columns=TRADE_COLS)
    t["t_in"] = pd.to_datetime(t["t_in"])
    t["t_out"] = pd.to_datetime(t["t_out"])
    root = str(t["instrument"].iloc[0]).split()[0] if len(t) else None
    t["dir"] = np.where(t["side"].astype(str).str.lower().str.startswith("l"), 1, -1)
    t["ticks"] = np.round(t["dir"] * (t["exit"] - t["entry"]) / bars.TICK).astype(float)
    if root:
        tv = bars.TICK_VALUE[root]
        t["mae_ticks"] = t["mae"] / tv / t["qty"]
        t["mfe_ticks"] = t["mfe"] / tv / t["qty"]
    t.attrs["root"] = root
    return t


def from_trades(run_id, root=None, start=None, end=None, limit_exits=("Target1", "Profit target"), limit_entries=False):
    """A one-set Grid from an ordinary run's trade list (per-contract ticks by exit day, like the optimizer log's).
    Exits whose name starts with one of limit_exits are limit fills (no slippage charged); every entry is a market or
    stop fill unless limit_entries. Returns (grid, trades)."""
    import parity
    why = parity.valid(run_id)
    if why:
        raise ValueError(f"{run_id} cannot be used: {why}")
    t = read_trades(run_id)
    try:
        meta = json.load(open(f"{RESULTS}/{run_id}/meta.json"))
    except Exception:
        meta = {}
    root = root or t.attrs.get("root") or str(meta.get("instrument", "")).split()[0]
    start = start or meta.get("from")
    end = end or meta.get("to")
    cal, place = _window(root, start, end)
    d = len(cal)
    ticks = np.zeros((1, d), np.float32)
    fills = np.zeros((1, d), np.float32)
    trades = np.zeros((1, d), np.float32)
    hours = np.zeros((1, 2, 24), np.int32)
    lim = t["exit_name"].astype(str).str.startswith(tuple(limit_exits)).to_numpy() if len(t) else np.zeros(0, bool)
    stop = t["exit_name"].astype(str).str.startswith(("Stop", "Trail")).to_numpy() if len(t) else np.zeros(0, bool)
    nfill = (0 if limit_entries else 1) + (~lim).astype(int)
    if len(t):
        day = (((t["t_out"] + pd.Timedelta(hours=7)).dt.normalize() - EPOCH).dt.days).to_numpy()   # the session day
        col = place(day)
        ok = col >= 0
        np.add.at(ticks[0], col[ok], t["ticks"].to_numpy()[ok])
        np.add.at(fills[0], col[ok], nfill[ok])
        np.add.at(trades[0], col[ok], 1)
        np.add.at(hours[0, 0], t["t_in"].dt.hour.to_numpy(), 0 if limit_entries else 1)
        np.add.at(hours[0, 1], t["t_out"].dt.hour.to_numpy()[~lim], 1)
    t["limit_exit"] = lim
    summary = pd.DataFrame([{"trades": len(t), "long": int((t["dir"] > 0).sum()) if len(t) else 0,
                             "wins": int((t["ticks"] > 0).sum()) if len(t) else 0, "x_stop": int(stop.sum())}])
    g = Grid(root, meta.get("strategy_display", run_id), f"Minute:{meta.get('bar_value', '')}", pd.DataFrame(index=[0]),
             dict(meta.get("params") or {}), ticks, fills, trades, cal, summary, hours, [run_id], np.array([float(nfill.sum())]))
    return g, t
