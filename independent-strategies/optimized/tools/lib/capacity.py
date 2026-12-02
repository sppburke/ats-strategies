"""Estimate per-fill execution costs and integer capacity from a NinjaTrader trade list.

Market orders pay half the modeled spread, the larger of local and family impact,
and a fee. Stops also pay a volatility buffer. A passive entry trades only its
captured lots. A target remainder pays the move and execution costs at fallback.
The anchored scenarios charge only incremental impact above one contract.

Minute bars represent outright books without expiry, queue or order-book data.
Market and stop orders of one run on the same side of the market in the same minute (a
reversal's close and entry, several entries or exits at once) are one order for the impact
and for the participation limit; each lot pays the impact of the whole (since 2026-12-01,
as in the first design; before, every booked order was priced alone). Residual children of
one target share their own parent's impact within a session. Profiles pool ordinary and
shortened sessions.
"""
import json
import math
import os
import sys

import numpy as np
import pandas as pd
from pandas.tseries import holiday

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "lib"))
import bars
import parity
import sel

sys.path.insert(0, _HERE)

S = bars.S
with open(os.path.join(S, "opt", "capacity", "capacity_params.json")) as _params:
    P = json.load(_params)
NMIN = 1380
K_CASH0, K_CASH1 = 930, 1320
MICRO = {"NQ": "MNQ", "ES": "MES"}
_MAT, _DAY, _PROF = {}, {}, {}

# The third field anchors one contract to its selection cost. yscale applies
# to the incremental impact only, as in the original model.
SCENARIOS = {
    "sel": ("base", {"target_rule": "through", "stop_sigma_normal": 0.05, "stop_sigma_fast": 0.05,
                     "fast_spread_multiplier": 1.0, "fast_local_impact_multiplier": 1.0, "fast_cap_multiplier": 1.0}, True),
    "base": ("base", {"target_rule": "through"}, False),
    "conservative": ("conservative", {"target_rule": "bin"}, False),
    "stress_base": ("base", {"target_rule": "through", "stop_sigma_normal": 0.15, "stop_sigma_fast": 0.15,
                             "fast_spread_multiplier": 1.0, "fast_local_impact_multiplier": 1.0,
                             "fast_cap_multiplier": 1.0}, True),
    "stress_cons": ("conservative", {"target_rule": "bin", "stop_sigma_normal": 0.35, "stop_sigma_fast": 0.35,
                                     "fast_spread_multiplier": 1.0, "fast_local_impact_multiplier": 1.0,
                                     "fast_cap_multiplier": 1.0}, True),
}


def settings(scenario):
    name, over, anchored = SCENARIOS[scenario]
    return name, dict(P["shared"][name], **over), anchored


CACHE_DIR = os.environ.get("CAPACITY_CACHE_DIR", os.path.join(S, "opt", "bars"))


def _cached_arrays(root, kind, build):
    import tempfile

    path = os.path.join(CACHE_DIR, f"{root}_{kind}_v2.npz")
    if os.path.exists(path):
        with np.load(path, allow_pickle=False) as z:
            return {k: z[k] for k in z.files}
    data = build(root)
    os.makedirs(CACHE_DIR, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=CACHE_DIR, suffix=".npz", delete=False) as tmp:
        try:
            np.savez(tmp, **data)
            tmp.close()
            os.replace(tmp.name, path)
        finally:
            if os.path.exists(tmp.name):
                os.unlink(tmp.name)
    return data


def _build_matrices(root):
    df = bars.load(root)
    days, di = np.unique(df["day"].to_numpy().astype("datetime64[D]"), return_inverse=True)
    start = df["time"] - pd.Timedelta(minutes=1)
    k = ((start - (df["day"] - pd.Timedelta(hours=7))).dt.total_seconds() // 60).to_numpy(int)
    valid = (k >= 0) & (k < NMIN)
    m = {"days": days}
    for col, name in (("open", "O"), ("high", "H"), ("low", "L"), ("close", "C"), ("volume", "V")):
        a = np.full((len(days), NMIN), np.nan, np.float32 if name == "V" else np.float64)
        a[di[valid], k[valid]] = df[col].to_numpy()[valid]
        m[name] = a
    u = np.maximum((m["H"] - m["L"]) / (P["features"]["range_scale_divisor"] * bars.TICK),
                   np.abs(m["C"] - m["O"]) / bars.TICK)
    m["U2"] = (u * u).astype(np.float32)
    return m


def matrices(root):
    """Session by minute, with NaN for absent bars and zero for actual zero-volume bars."""
    if root not in _MAT:
        _MAT[root] = _cached_arrays(root, "mat", _build_matrices)
    return _MAT[root]


def _build_profiles(root):
    m = matrices(root)
    w = P["features"]["profile_prior_comparable_sessions"]
    minimum = P["features"]["minimum_comparable_sessions"]
    v = pd.DataFrame(m["V"]).rolling(w, min_periods=minimum)
    u2 = pd.DataFrame(m["U2"]).rolling(w, min_periods=minimum)
    return {"v50": v.median().shift(1).to_numpy(np.float32),
            "v25": v.quantile(0.25).shift(1).to_numpy(np.float32),
            "u0": np.sqrt(u2.mean().shift(1)).to_numpy(np.float32)}


def profiles(root):
    """Clock-minute volume quantiles and RMS movement from completed prior sessions."""
    if root not in _PROF:
        _PROF[root] = _cached_arrays(root, "prof", _build_profiles)
    return _PROF[root]


def daily(root):
    """Causal family volatility and volume, in mini equivalents."""
    fam = sel.FAMILY[root]
    if fam not in _DAY:
        d = bars.daily(fam)
        micro = bars.daily(MICRO[fam])["volume"].reindex(d.index)
        w = P["features"]["daily_sigma_prior_sessions"]
        minimum = P["features"]["minimum_comparable_sessions"]
        vm = d["volume"].rolling(w, min_periods=minimum)
        vu = micro.rolling(w, min_periods=minimum)
        chg = d["close"].diff() / bars.TICK
        out = pd.DataFrame({"sigma_D": (chg.pow(2).rolling(w, min_periods=minimum).mean().shift(1)) ** 0.5})
        for scenario, column in (("base", "D50"), ("conservative", "D25")):
            sh = P["shared"][scenario]
            q = sh["volume_profile_quantile"]
            # The family can use the mini book alone before a micro profile exists.
            out[column] = (vm.quantile(q) + sh["credited_micro_volume_fraction_in_family"] *
                           vu.quantile(q).fillna(0.0) / 10).shift(1)
        _DAY[fam] = out
    return _DAY[fam]


def _cash_close(m):
    """Scheduled US equity close in session-minute units, zero on cash holidays.

    Rules cover the supplied equity-index history (2019 onward). A Saturday
    New Year's Day leaves the preceding Friday open on US equity exchanges.
    """
    if "cash_close" not in m:
        days = pd.DatetimeIndex(m["days"])
        holidays = holiday.AbstractHolidayCalendar(rules=[
            holiday.Holiday("New Year", month=1, day=1, observance=holiday.sunday_to_monday),
            holiday.USMartinLutherKingJr, holiday.USPresidentsDay, holiday.GoodFriday, holiday.USMemorialDay,
            holiday.Holiday("Juneteenth", start_date="2022-01-01", month=6, day=19, observance=holiday.nearest_workday),
            holiday.Holiday("Independence Day", month=7, day=4, observance=holiday.nearest_workday),
            holiday.USLaborDay, holiday.USThanksgivingDay,
            holiday.Holiday("Christmas", month=12, day=25, observance=holiday.nearest_workday),
        ]).holidays(days.min(), days.max())
        closed = (days.weekday >= 5) | days.isin(holidays) | (days == "2025-01-09")  # Carter day of mourning
        after_thanksgiving = (days.month == 11) & (days.weekday == 4) & (days.day >= 23) & (days.day <= 29)
        short = after_thanksgiving | ((days.month == 12) & (days.day == 24)) | ((days.month == 7) & (days.day == 3))
        m["cash_close"] = np.select([closed, short], [0, 19 * 60], default=K_CASH1)
    return m["cash_close"]


def _last_minute(m):
    """Last recorded open, for retrospective data-coverage checks."""
    if "last" not in m:
        present = np.isfinite(m["O"])
        m["last"] = np.where(present.any(axis=1), present.shape[1] - 1 - present[:, ::-1].argmax(axis=1), -1)
    return m["last"]


def next_indices(root, di, k):
    """Next observed minute, across gaps and session boundaries, or (-1, -1)."""
    m = matrices(root)
    if "slots" not in m:
        m["slots"] = np.flatnonzero(np.isfinite(m["O"])).astype(np.int32)
    slots = m["slots"]
    di, k = np.asarray(di, int), np.asarray(k, int)
    width = m["O"].shape[1]
    pos = np.searchsorted(slots, di * width + k, side="right")
    valid = (di >= 0) & (di < len(m["days"])) & (k >= 0) & (k < width) & (pos < len(slots))
    after = np.full(di.shape, -1)
    after[valid] = slots[pos[valid]]
    return after // width, np.where(valid, after % width, -1)


def _book_forecast(root, di, k, sh):
    m, pr = matrices(root), profiles(root)
    present = (di >= 0) & (di < len(m["days"])) & (k >= 0) & (k < m["O"].shape[1])
    d = np.clip(di, 0, len(m["days"]) - 1)
    minute = np.clip(k, 0, m["O"].shape[1] - 1)
    present &= np.isfinite(m["O"][d, minute])
    recent = P["features"]["recent_contiguous_minutes"]
    prior = np.maximum(0, minute[:, None] - np.arange(recent, 0, -1))
    idx = (d[:, None], prior)
    contiguous = (present & (minute >= recent) & np.isfinite(m["O"][idx]).all(axis=1)
                  & np.isfinite(m["V"][idx]).all(axis=1) & np.isfinite(m["U2"][idx]).all(axis=1))
    v0 = pr["v50"][idx].sum(axis=1, dtype=float)
    u02 = (pr["u0"][idx].astype(float) ** 2).sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        rv = np.where(contiguous & (v0 > 0), np.minimum(1, m["V"][idx].sum(axis=1, dtype=float) / v0), 1)
        rs = np.where(contiguous & (u02 > 0), np.maximum(1, np.sqrt(m["U2"][idx].sum(axis=1, dtype=float) / u02)), 1)
    q = "v50" if sh["volume_profile_quantile"] == 0.5 else "v25"
    vhat = np.where(present, pr[q][d, minute] * rv, np.nan)
    sigma = np.where(present, np.maximum(P["features"]["sigma_floor_ticks"], pr["u0"][d, minute]) * rs, np.nan)
    cash_end = _cash_close(m)[d]
    cash = present & (minute >= K_CASH0) & (minute < cash_end)
    fw = P["clock"]["fast_window_minutes_after_cash_open_before_cash_close_and_after_globex_reopen"]
    fast = present & ((rs >= P["clock"]["fast_trailing_volatility_ratio"]) | (minute < fw) |
                      (cash & ((minute < K_CASH0 + fw) | (minute >= cash_end - fw))))
    return vhat, sigma, cash, fast


def _headroom(root, name, sh, local, companion, kp, family_kp):
    """Combine the two book volumes only after applying their respective throttles."""
    fam = sel.FAMILY[root]
    vm, vu = (local, companion) if root == fam else (companion, local)
    family = vm + sh["credited_micro_volume_fraction_in_family"] * np.where(np.isfinite(vu), vu, 0.) / 10
    ins = P["instruments"][root][name]
    mini = P["instruments"][fam][name]
    w = P["instruments"][root]["mini_equivalents"]

    def cap(kind):
        return np.floor(np.minimum(kp * ins[kind] * local, family_kp * mini[kind] * (family / w)))

    return cap("instant_cap"), cap("worked_cap"), family


def fill_features(root, di, k, scenario="base"):
    """Forecasts at an observed minute. Family caps use the tighter fast flag and both book forecasts."""
    di, k = np.asarray(di, int), np.asarray(k, int)
    name, sh, _ = settings(scenario)
    fam = sel.FAMILY[root]
    m = matrices(root)
    d = np.clip(di, 0, len(m["days"]) - 1)
    minute = np.clip(k, 0, m["O"].shape[1] - 1)
    days = pd.DatetimeIndex(m["days"][d])
    ins = P["instruments"][root][name]
    w = P["instruments"][root]["mini_equivalents"]
    vhat, sigma, cash, fast = _book_forecast(root, di, k, sh)
    valid = (di == d) & (minute == k)
    vreal = np.where(valid, m["V"][d, minute], np.nan)
    other = MICRO[fam] if root == fam else fam
    om = matrices(other)
    other_di = pd.DatetimeIndex(om["days"]).get_indexer(days)
    other_v, _, _, other_fast = _book_forecast(other, other_di, k, sh)
    other_real = np.where(valid & (other_di >= 0) & (k < om["V"].shape[1]),
                          om["V"][np.maximum(other_di, 0), np.clip(k, 0, om["V"].shape[1] - 1)], np.nan)
    kp = np.where(fast, sh["fast_cap_multiplier"], 1.0)
    fkp = np.where(fast | other_fast, sh["fast_cap_multiplier"], 1.0)
    cap, wcap, vf = _headroom(root, name, sh, vhat, other_v, kp, fkp)
    ireal, wreal, _ = _headroom(root, name, sh, np.minimum(vhat, vreal), np.minimum(other_v, other_real), kp, fkp)
    spread = np.where(cash, ins["spread_cash"], ins["spread_extended"]) * np.where(fast, sh["fast_spread_multiplier"], 1.0)
    dd = daily(root).reindex(days)
    denom = dd["D50" if name == "base" else "D25"].to_numpy()
    sd = dd["sigma_D"].to_numpy()
    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        j1 = sh["parent_impact_y"] * sd * np.sqrt(w / denom)
    j1 = np.where((denom > 0) & np.isfinite(denom) & np.isfinite(j1), j1, np.nan)
    supported = np.isfinite(vhat) & np.isfinite(vf) & np.isfinite(sigma) & np.isfinite(j1)
    # A subsequent open is unavailable at this fill. Retain the legacy output key.
    return {"Vhat": vhat, "family_Vhat": vf, "sigma": sigma, "fast": fast, "cash": cash, "S": spread,
            "kI": np.where(fast, sh["fast_local_impact_multiplier"], 1.0), "kp": kp,
            "kappa": np.where(fast, sh["stop_sigma_fast"], sh["stop_sigma_normal"]),
            "cap": cap, "wcap": wcap, "J1": j1, "Y": ins["local_impact_y"], "fee": ins["fee"] / bars.TICK_VALUE[root],
            "Vreal": vreal, "companion_Vhat": other_v, "companion_Vreal": other_real, "family_kp": fkp,
            "ireal": ireal, "wreal": wreal,
            **{p: np.where(valid, m[p][d, minute], np.nan) for p in ("O", "H", "L")},
            "supported": supported, "next_open": np.full(len(di), np.nan)}


def _fill_period(meta, period=None):
    """Search the applied fill series, falling back to the recorded base settings."""
    def setting(field, default=None):
        name = "OrderFillResolution" + field
        full_name = "StrategyBasePropertyGridEditorPDEX_" + name
        actual = meta.get("settings_actual") or {}
        base = meta.get("base_settings") or {}
        if not field and meta.get("fill_resolution") is not None:
            default = meta["fill_resolution"]
        else:
            default = base.get(full_name, base.get(name, default))
        return actual.get(full_name, actual.get(name, default))

    mode = str(setting("", "Standard")).strip().lower()
    if mode == "high":
        unit = str(setting("Type")).strip().lower()
        value = setting("Value")
        if unit == "minute" and str(value).strip() in ("1", "1.0"):
            return 1
        raise ValueError(f"High fill resolution requires a one-minute series, got {unit} {value}")
    if mode != "standard":
        raise ValueError(f"unsupported fill resolution {mode!r}")
    if period is None:
        if str(meta.get("bar_type", "Minute")).strip().lower() != "minute":
            raise ValueError("Standard fill resolution requires a primary period in minutes")
        period = meta.get("bar_value") or 1
    if int(period) < 1 or int(period) != float(period):
        raise ValueError("primary period must be a positive whole number of minutes")
    return int(period)


def locate(root, stamps, prices, period, kind, *, exit_names=None, entry=None, approx=None):
    """Return session and minute indices, or (-1, -1) for an unmatched fill.

    NT stamps the end of the fill bar. Minute zero starts at 17:00 CT. For exits
    pass exit_names and, when available, the entry's (session, minute) indices.
    A market fill whose price is found nowhere in its bar (a minute missing from the
    exported bars) is placed at the bar's first minute with a bar, where a market order
    fills, and its index is appended to the list `approx` when one is given: only the
    cost inputs of that minute are used, never a price. An exit on the session close
    whose deadline minute has no bar is placed, in the same way, at the latest earlier
    minute of its session that has one (not before the entry) and appended to `approx`.
    """
    if int(period) != period or period < 1:
        raise ValueError("period must be a positive whole number of minutes")
    period = int(period)
    m = matrices(root)
    stamps = pd.DatetimeIndex(stamps)
    session = (stamps + pd.Timedelta(hours=7)).normalize()
    days = session.to_numpy("datetime64[D]")
    day_index = np.searchsorted(m["days"], days)
    minutes = (stamps - session + pd.Timedelta(hours=7)) / pd.Timedelta(minutes=1)
    prices = np.broadcast_to(np.asarray(prices, dtype=float), len(stamps))
    kinds = np.broadcast_to(np.asarray(kind), len(stamps))
    closes = np.broadcast_to(np.asarray(exit_names) == "Exit on session close", len(stamps))
    is_exit = exit_names is not None or entry is not None
    di = np.full(len(stamps), -1, dtype=int)
    ks = np.full(len(stamps), -1, dtype=int)

    def ticks(field, d, window):
        return np.rint(m[field][d, window] / bars.TICK).astype(np.int64)

    for i, (d, end, px) in enumerate(zip(day_index, minutes, prices)):
        # A time inside a minute (a class with a series of ticks: an exit on the session close is stamped with the last tick's
        # time, 15:59:59.408) belongs to the minute that contains it. Such fills were left out until 2026-11-30 21:50 (found by a review).
        # A fill stamped inside a minute comes from a series of ticks: it happened in that minute, wherever the chart's bar begins (2026-12-01: the orders of Strategy 88
        # fill on its 1-tick series and were looked for in the chart's 11 or 14 minutes).
        step = 1 if abs(end - round(end)) > 1e-6 else period
        end = float(np.ceil(end - 1e-9))
        if d == len(m["days"]) or m["days"][d] != days[i] or not (1 <= end <= NMIN):
            continue
        earliest = 0
        if entry is not None:
            ed, ek = entry[0][i], entry[1][i]
            if ed < 0 or ek < 0 or d < ed:
                continue
            if ed == d:
                earliest = ek
        if closes[i]:
            deadline = int(end) - 1
            if earliest <= deadline < m["O"].shape[1]:
                if np.isfinite(m["O"][d, deadline]):
                    di[i], ks[i] = d, deadline
                else:
                    # The deadline's own minute has no bar (thin last minutes of an expiring contract, an export
                    # gap). The exit happened at the recorded time and price; its cost inputs are taken from the
                    # latest earlier minute of the session that has a bar (nothing later is looked at), and the
                    # fill is counted as approximated. With no such minute since the entry it stays unmatched.
                    earlier = np.flatnonzero(np.isfinite(m["O"][d, earliest:deadline]))
                    if len(earlier):
                        di[i], ks[i] = d, earliest + earlier[-1]
                        if approx is not None:
                            approx.append(i)
            continue
        if not np.isfinite(px):
            continue
        end = int(end)  # exclusive minute index
        first = ((end - 1) // step) * step
        window = np.arange(first, end)
        window = window[window >= earliest]
        if not len(window):
            continue
        tick = int(round(px / bars.TICK))
        if kinds[i] == "market":
            have = window[np.isfinite(m["O"][d, window]) & np.isfinite(m["C"][d, window])]
            if is_exit:
                first_open = m["O"][d, first]
                if first >= earliest and np.isfinite(first_open) and round(first_open / bars.TICK) == tick:
                    hits = [first]
                else:
                    window = window[np.isfinite(m["C"][d, window])]
                    hits = window[ticks("C", d, window) == tick][-1:]
            else:
                window = window[np.isfinite(m["O"][d, window])]
                hits = window[ticks("O", d, window) == tick][:1]
            if not len(hits) and len(have):
                hits = have[:1]
                if approx is not None:
                    approx.append(i)
        else:
            window = window[np.isfinite(m["L"][d, window]) & np.isfinite(m["H"][d, window])]
            hits = window[(ticks("L", d, window) <= tick) & (ticks("H", d, window) >= tick)][:1]
        if len(hits):
            di[i], ks[i] = d, hits[0]
    return di, ks, ks >= 0


def _impact(f, n, anchored=False, yscale=1.0):
    """Square-root impact per executed lot. The selection model charges only the increase over one lot."""
    n = np.maximum(np.asarray(n, float), 0)
    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        one = np.maximum(f["kI"] * f["Y"] * f["sigma"] / np.sqrt(f["Vhat"]), f["J1"])
        factor = yscale * np.maximum(np.sqrt(n) - 1, 0) if anchored else np.sqrt(n)
        impact = one * factor
    return np.where(n == 0, 0.0, np.where(np.isfinite(impact), impact, np.nan))


# how an exit's name tells its order type (checked in this order, by the beginning of the name; everything else is a market order). Completed on 2026-11-29 after a
# review: parabolic stops had been priced as market orders, the replica of 130's catch-up (a market order) as a stop; the custom names of the author's classes that place
# their own limit and stop exits were added
EXIT_KIND = (("TrailCatchup", "market"), ("Target", "limit"), ("Profit target", "limit"), ("TakeProfit", "limit"), ("TP_ALL", "limit"), ("PT1", "limit"), ("PT2", "limit"),
             ("LXToVWAP", "limit"), ("SXToVWAP", "limit"), ("LXTarget", "limit"), ("SXTarget", "limit"), ("ORB_Long_T", "limit"), ("ORB_Short_T", "limit"),
             ("VWAP_L_T", "limit"), ("VWAP_S_T", "limit"), ("Stop", "stop"), ("Trail", "stop"), ("Parabolic stop", "stop"), ("SL_ALL", "stop"), ("SL", "stop"), ("LXStop", "stop"),
             ("SXStop", "stop"), ("ORB_Long_S", "stop"), ("ORB_Short_S", "stop"), ("VWAP_L_S", "stop"), ("VWAP_S_S", "stop"), ("MT_Long_Trail", "stop"), ("MT_Short_Trail", "stop"))


def exit_kind(names):
    return np.array([next((k for p, k in EXIT_KIND if str(s).startswith(p)), "market") for s in names], dtype=str)


def _passive_room(f, prices, sides, sh, ins):
    """Whole passive lots available at a resting price, bounded by forecast and realized worked headroom."""
    hi, lo, px = (np.rint(np.asarray(a) / bars.TICK) for a in (f["H"], f["L"], prices))
    bins = hi - lo + 1
    beyond = np.where(sides < 0, hi - px, px - lo)
    reached = beyond >= 0
    if sh["target_rule"] == "through":
        eligible_bins = np.clip(beyond + 1, 0, bins)
    elif sh["target_rule"] == "bin":
        eligible_bins = reached.astype(float)
    else:
        raise ValueError("unknown target_rule")
    touch = np.where(beyond == 0, sh["ohlcv_touch_only_multiplier"], 1.0)
    available = sh["ohlcv_eligible_fraction_per_price_bin"] * f["Vreal"] * eligible_bins / bins
    captured = np.floor(sh["eligible_target_volume_capture"] * available * touch)
    # The worked replay also calls this helper with a synthetic, capture-only allowance.
    real_cap = f.get("wreal")
    if real_cap is None:
        real_cap = np.floor(f["kp"] * ins["worked_cap"] * f["Vreal"])
    return np.maximum(0, np.minimum(captured, np.minimum(real_cap, f["wcap"])))


def _subset(f, idx):
    return {key: val[idx] if np.ndim(val) else val for key, val in f.items()}


def _breach(q, cap):
    """Unknown quantities or limits give an unknown breach; no order consumes no headroom."""
    return np.where((q == 0) | (np.isfinite(q) & np.isfinite(cap)), q > cap, np.nan)


class Trades:
    """A run's trades with matched execution minutes and causal forecasts for one scenario.

    Size-dependent counters describe the last cost(n) or daily_net(n) replay.
    """

    def __init__(self, run_id, scenario="base", period=None, root=None, start=None, end=None, trades=None,
                 entry_kind="market", yscale=1.0):
        if parity.valid(run_id) is not None:
            raise ValueError(f"Unusable result folder: {run_id}")
        if entry_kind not in ("market", "stop", "limit"):
            raise ValueError("entry_kind must be market, stop or limit")
        meta = parity.meta(run_id)
        self.period = _fill_period(meta, period)
        t = sel.read_trades(run_id) if trades is None else trades
        self.root = root or t.attrs.get("root") or str(meta.get("instrument", "")).split()[0]
        self.scenario, self.run_id, self.ekind, self.yscale = scenario, run_id, entry_kind, yscale
        self.name, self.sh, self.anchored = settings(scenario)
        start, end = start or meta.get("from"), end or meta.get("to")
        self.cal = sel.calendar(self.root, start, end)
        day = (pd.DatetimeIndex(t["t_out"]) + pd.Timedelta(hours=7)).normalize()
        in_window = np.ones(len(t), bool)
        if start is not None:
            in_window &= day >= pd.Timestamp(start)
        if end is not None:
            in_window &= day <= pd.Timestamp(end)
        t, day = t[in_window], day[in_window]
        xkind = exit_kind(t["exit_name"])
        near = []
        di, k, self.e_ok = locate(self.root, t["t_in"], t["entry"], self.period, [entry_kind] * len(t), approx=near)
        dx, kx, self.x_ok = locate(self.root, t["t_out"], t["exit"], self.period, xkind,
                                   exit_names=t["exit_name"], entry=(di, k), approx=near)
        self.approx_fills = len(near)      # market fills costed at a neighbouring minute (price or deadline bar not found)
        e = fill_features(self.root, di, k, scenario)
        x = fill_features(self.root, dx, kx, scenario)
        no_e = self.e_ok & ~e["supported"]
        no_x = self.x_ok & ~x["supported"]
        # A zero volume forecast has zero passive room, but cannot price a taker.
        if entry_kind != "limit":
            no_e |= self.e_ok & (e["Vhat"] <= 0)
        no_x |= self.x_ok & (xkind != "limit") & (x["Vhat"] <= 0)
        borrow = no_x & self.e_ok & ~no_e & (e["Vhat"] > 0)
        if borrow.any():
            for key in ("Vhat", "companion_Vhat", "family_Vhat", "sigma", "cash", "fast", "S", "kI", "kp",
                        "family_kp", "kappa", "cap", "wcap", "J1", "supported"):
                x[key][borrow] = e[key][borrow]
            # Each book is throttled by its own exit-minute prints, even if the forecasts had to be borrowed.
            x["ireal"][borrow], x["wreal"][borrow], _ = _headroom(
                self.root, self.name, self.sh, np.minimum(x["Vhat"][borrow], x["Vreal"][borrow]),
                np.minimum(x["companion_Vhat"][borrow], x["companion_Vreal"][borrow]),
                x["kp"][borrow], x["family_kp"][borrow])
        # Entry history is known when the order arrives. Later coverage cannot cancel it.
        keep = ~no_e
        self._borrowed = borrow[keep]
        self._unpriced_exit = (no_x & ~borrow)[keep]
        self.unsupported_fills = int(no_e.sum() + (no_e & no_x).sum())
        self.unsupported_trades = int((~keep).sum())
        self._admission_counts = self.unsupported_fills, self.unsupported_trades
        self.unmatched_fills = int((~self.e_ok).sum() + (~self.x_ok).sum())
        self.t = t = t[keep].reset_index(drop=True)
        self.e, self.x = _subset(e, keep), _subset(x, keep)
        self.xkind = xkind[keep]
        self.col = self.cal.get_indexer(day[keep])
        self.a_exit = -t["dir"].to_numpy(float)
        self._raw_gross = t["ticks"].to_numpy(float)
        self._join_orders(di[keep], k[keep], dx[keep], kx[keep], entry_kind)
        self._entry_room = np.where(self.e_ok[keep], np.inf, np.nan)
        self._missing_entry_room = 0
        ins = P["instruments"][self.root][self.name]
        if entry_kind == "limit":
            self._entry_room = _passive_room(self.e, t["entry"], -self.a_exit, self.sh, ins)
            unconfirmed = self.e_ok[keep] & ~np.isfinite(self._entry_room)
            self._entry_room[unconfirmed] = 0.
            self._missing_entry_room = int(unconfirmed.sum())
        self._target = self.xkind == "limit"
        self._book = matrices(self.root)
        self._all_days = pd.DatetimeIndex(self._book["days"])
        self._report_days = self._all_days.get_indexer(self.cal)
        entry_dates = (pd.DatetimeIndex(t["t_in"]) + pd.Timedelta(hours=7)).normalize()
        self._entry_day = self._all_days.get_indexer(entry_dates)
        self._exit_day = self._all_days.get_indexer(day[keep])
        self._exit_px = t["exit"].to_numpy(float)
        self._entry_px = t["entry"].to_numpy(float)
        self.forecast_fallback_fills = self.missing_passive_fills = 0
        self.over_limit_children = self.skipped_opens = self.settlement_fallback_days = 0
        self.unresolved_trades = self.priced_trades = 0
        self.unresolved_gross_ticks = 0.
        if self._target.any():
            self._exit_room = _passive_room(self.x, t["exit"], self.a_exit, self.sh, ins)
            # Minute bars do not establish how much volume traded after an intrabar entry.
            simultaneous = self.e_ok & self.x_ok & (di == dx) & (k == kx)
            self._exit_room[simultaneous[keep]] = 0.
            # No measurable passive quantity: retain the obligation and liquidate the whole remainder.
            self._missing_passive = self._target & self.x_ok[keep] & ~np.isfinite(self._exit_room)
            self._exit_room[self._missing_passive] = 0.
            self._prepare_fallback(dx[keep], kx[keep])

    def _join_orders(self, di, k, dx, kx, entry_kind):
        """Groups of immediate orders (market and stop) of this run that go to the same side of the market in the same minute."""
        n = len(di)
        side_e, side_x = -self.a_exit > 0, self.a_exit > 0
        use = np.r_[(entry_kind != "limit") & (di >= 0) & (k >= 0), (self.xkind != "limit") & (dx >= 0) & (kx >= 0)]
        key = np.r_[(di * NMIN + k) * 2 + side_e, (dx * NMIN + kx) * 2 + side_x]
        self._grp = np.full(2 * n, -1)
        ids, inv, cnt = np.unique(key[use], return_inverse=True, return_counts=True)
        many = cnt > 1                                        # an order that is alone keeps its own size
        number = np.where(many, np.cumsum(many) - 1, -1)
        self._grp[use] = number[inv]
        self._ngrp = int(many.sum())
        self.joined_orders = int((self._grp >= 0).sum())

    def _joined(self, q):
        """Contracts of the whole order that each entry and each exit is a part of, at these executed quantities."""
        if not self._ngrp:
            return q, q
        both = np.r_[q, q]
        g = self._grp
        inside = g >= 0
        total = np.bincount(g[inside], weights=np.where(np.isfinite(both[inside]), both[inside], 0.0), minlength=self._ngrp)
        out = both.astype(float).copy()
        out[inside] = np.where(np.isfinite(both[inside]), total[g[inside]], both[inside])
        return out[:len(q)], out[len(q):]

    def _prepare_fallback(self, dx, kx):
        # Each cursor starts strictly after that trade's recorded target review minute.
        m = self._book
        if "slots" not in m:
            m["slots"] = np.flatnonzero(np.isfinite(m["O"])).astype(np.int32)
        self._slots = m["slots"]
        self._width = m["O"].shape[1]
        self._cursor = np.searchsorted(self._slots, dx * self._width + kx, side="right")
        self._available = self._exit_room.copy()
        self._search = self._target & (dx >= 0) & np.isfinite(self._available)
        self._first_cap = np.full(len(dx), np.nan)
        self._last_child_day = np.full(len(dx), -1)
        self._day_capacity = np.zeros(len(dx))
        self._clips = []
        self._skips = []
        self._has_skips = np.zeros(len(dx), bool)

    def _extend_fallback(self, q):
        """Cache contiguous candidate opens. Later opens never change earlier quantities or prices."""
        while True:
            ids = np.flatnonzero(self._search & (q > self._available))
            if not len(ids):
                return
            # A priceable open takes at least one lot. Batch the scan across longer gaps in coverage.
            remaining = int(np.max(q[ids] - self._available[ids]))
            width = min(256, max(1, 2048 // len(ids)), max(remaining, 64 if self._has_skips[ids].any() else 1))
            pos = self._cursor[ids, None] + np.arange(width)
            present = pos < len(self._slots)
            slot = np.full(pos.shape, -1)
            slot[present] = self._slots[pos[present]]
            days, minutes = np.divmod(slot, self._width)
            f = fill_features(self.root, days.ravel(), minutes.ravel(), self.scenario)
            true_cap = f["ireal"].reshape(pos.shape)
            valid = (present & f["supported"].reshape(pos.shape) & np.isfinite(true_cap) & (true_cap >= 0)
                     & np.isfinite(_impact(f, 1)).reshape(pos.shape))
            room = np.where(valid, np.maximum(1., true_cap), 0.)
            # Preserve the first observed open's true cap when known, even if impact is undefined.
            # If that cap is missing, use the first priceable open.
            first = np.isnan(self._first_cap[ids])
            initial = first & ~self._has_skips[ids] & present[:, 0] & np.isfinite(true_cap[:, 0]) & (true_cap[:, 0] >= 0)
            self._first_cap[ids[initial]] = true_cap[initial, 0]
            later = first & ~initial & valid.any(axis=1)
            self._first_cap[ids[later]] = true_cap[later, valid[later].argmax(axis=1)]
            # A trade reaching a candidate has consumed every preceding allowance.
            before = room.cumsum(axis=1) - room
            skipped, cols = np.nonzero(present & ~valid)
            if len(skipped):
                self._has_skips[ids[skipped]] = True
                self._skips.append((ids[skipped], self._available[ids[skipped]] + before[skipped, cols]))
            # Reset the parent quantity at each trade date, including across batches.
            day_start = np.column_stack((days[:, 0] != self._last_child_day[ids], days[:, 1:] != days[:, :-1]))
            origin = np.where(day_start, before, -np.inf)
            origin[:, 0] = np.where(day_start[:, 0], 0., -self._day_capacity[ids])
            previous = before - np.maximum.accumulate(origin, axis=1)
            rows, cols = np.nonzero(room > 0)
            if len(rows):
                take = rows * pos.shape[1] + cols
                clip = _subset(f, take)
                local = clip["kI"] * clip["Y"] * clip["sigma"] / np.sqrt(clip["Vhat"])
                fixed = (self.a_exit[ids[rows]] * (clip["O"] - self._exit_px[ids[rows]]) / bars.TICK
                         + clip["S"] / 2 + clip["fee"])
                self._clips.append((ids[rows], days[rows, cols], self._available[ids[rows]] + before[rows, cols],
                                    room[rows, cols], true_cap[rows, cols], fixed, local, clip["J1"], previous[rows, cols]))
            self._available[ids] += room.sum(axis=1)
            self._cursor[ids] += pos.shape[1]
            self._last_child_day[ids] = days[:, -1]
            self._day_capacity[ids] = previous[:, -1] + room[:, -1]
            self._search[ids[self._cursor[ids] >= len(self._slots)]] = False

    def _liquidate(self, q, n):
        self._extend_fallback(q)
        cost = np.zeros(len(q))
        settled = np.zeros(len(self._all_days))
        inventory = settled.copy()
        flat = q <= self._available
        breached = np.zeros(len(q), bool)
        self.skipped_opens = sum(int(np.count_nonzero(q[ids] > before)) for ids, before in self._skips)
        self.over_limit_children = 0
        for ids, day, before, room, true_cap, fixed, local, j1, previous in self._clips:
            child = np.clip(q[ids] - before, 0, room)
            over = child > true_cap
            self.over_limit_children += int(over.sum())
            breached[ids[over]] = True
            # A partially liquidated but unresolved trade contributes no debits, cash or inventory to statistics.
            active = (child > 0) & flat[ids]
            if not active.any():
                continue
            i, size, prior = ids[active], child[active], previous[active]
            parent = j1[active] * ((prior + size)**1.5 - prior**1.5) / size
            impact = np.maximum(local[active] * np.sqrt(size), parent)
            if self.anchored:
                impact = self.yscale * np.maximum(0., impact - np.maximum(local[active], j1[active]))
            debit = (size / n) * (fixed[active] + impact)
            np.add.at(cost, i, debit)
            change = self.a_exit[i] * size
            np.add.at(inventory, day[active], change)
            np.add.at(settled, day[active], -change * self._exit_px[i] / (n * bars.TICK) - debit)
        cost[q > self._available] = np.nan
        return cost, settled, inventory, breached

    def entry_quantity(self, n):
        """Executed entry contracts per retained opportunity."""
        if not np.isfinite(n) or n < 0 or n != int(n):
            raise ValueError("size must be a nonnegative integer")
        return np.minimum(n, self._entry_room) if n else np.zeros(len(self.t))

    def gross(self, n):
        """Booked gross ticks attributable to executed entries, per requested contract."""
        return self._raw_gross * self.entry_quantity(n) / n if n else np.zeros(len(self.t))

    def supported(self, n):
        """Rows with the history required by the orders at this size. Unmatched orders remain unresolved."""
        q = self.entry_quantity(n)
        missing = (q > 0) & self._unpriced_exit
        if self._target.any():
            self._extend_fallback(q)
            missing |= self._has_skips & (q > self._available)
        return ~missing

    def _market(self, f, q):
        return f["S"] / 2 + _impact(f, q, self.anchored, self.yscale) + f["fee"]

    def _price(self, n):
        q = self.entry_quantity(n)
        self.forecast_fallback_fills = int(np.count_nonzero((q > 0) & self._borrowed))
        self.missing_passive_fills = self._missing_entry_room if n else 0
        self.settlement_fallback_days = 0
        share = q / n if n else q
        e, x = self.e, self.x
        qe, qx = self._joined(q)
        if self.ekind == "limit":
            ce = share * e["fee"]
            oe = np.where(np.isfinite(q), False, np.nan)
        else:
            debit = self._market(e, np.where(q == 0, 0.0, qe))
            if self.ekind == "stop":
                debit += e["kappa"] * e["sigma"]
            ce = share * debit
            oe = _breach(np.where(q == 0, 0.0, qe), e["cap"])
        debit = self._market(x, np.where(q == 0, 0.0, qx)) + np.where(self.xkind == "stop", x["kappa"] * x["sigma"], 0.0)
        cx = share * debit
        ox = _breach(np.where(q == 0, 0.0, qx), x["cap"])
        filled = np.ones(len(q))
        cx = np.where(self._unpriced_exit, np.nan, cx)
        ox = np.where(self._unpriced_exit, np.nan, ox)
        passive_cost = cx.copy()
        booked_qty = q.copy()
        settled = np.zeros(len(self._all_days))
        inventory = settled.copy()
        lm = self._target
        if lm.any():
            held = q[lm]
            passive = np.minimum(held, self._exit_room[lm])
            rest = held - passive
            deferred, settled, inventory, breached = self._liquidate(q, n)
            self.missing_passive_fills += int(np.count_nonzero((q > 0) & self._missing_passive))
            booked_qty[lm] = passive
            passive_cost[lm] = passive * x["fee"] / n if n else 0.
            cx[lm] = passive_cost[lm] + deferred[lm]
            with np.errstate(invalid="ignore", divide="ignore"):
                filled[lm] = passive / held
            ox[lm] = np.where(breached[lm], 1., _breach(rest, self._first_cap[lm]))
        ce = np.where(q == 0, 0, np.where(np.isfinite(ce), ce, np.nan))
        cx = np.where(q == 0, 0, np.where(np.isfinite(cx), cx, np.nan))
        ox = np.where(q == 0, 0, ox)
        self.priced_trades, self.unresolved_trades, self.unresolved_gross_ticks = _sample_counts(self, n, ce + cx, q)
        missing = int((~self.supported(n)).sum()) if self.unresolved_trades else 0
        self.unsupported_fills = self._admission_counts[0] + missing
        self.unsupported_trades = self._admission_counts[1] + missing
        return (ce, cx, filled, oe.astype(bool) if np.isfinite(oe).all() else oe,
                ox.astype(bool) if np.isfinite(ox).all() else ox,
                (booked_qty, passive_cost, settled, inventory))

    def cost(self, n):
        """Entry and exit debits per requested lot, target share of entered lots, entry/market-exit cap flags."""
        ce, cx, filled, oe, ox, _ = self._price(n)
        return ce, cx, filled, oe, ox

    def daily_net(self, n):
        """Session cash flows plus the change in marked inventory, per requested lot."""
        ce, cx, filled, oe, ox, ledger = self._price(n)
        cost = ce + cx
        booked_qty, booked_debit, cash, inventory = ledger
        q = self.entry_quantity(n)
        # Unresolved children are also excluded from the two aggregated liquidation arrays.
        active = (q > 0) & np.isfinite(cost)
        for qty, side, px, debit, day in ((q, -self.a_exit, self._entry_px, ce, self._entry_day),
                                         (booked_qty, self.a_exit, self._exit_px, booked_debit, self._exit_day)):
            use = active & (day >= 0)
            change = qty[use] * side[use]
            np.add.at(inventory, day[use], change)
            np.add.at(cash, day[use], -change * px[use] / (max(n, 1) * bars.TICK) - debit[use])
        # sel.read_trades derives gross from the matched prints. Preserve explicit gross ticks
        # if a caller supplies an adjusted benchmark through trades=.
        use = active & (self._exit_day >= 0)
        implied = -self.a_exit[use] * (self._exit_px[use] - self._entry_px[use]) / bars.TICK
        np.add.at(cash, self._exit_day[use], (self._raw_gross[use] - implied) * q[use] / max(n, 1))
        balance = np.cumsum(inventory)
        held = balance != 0
        marked = np.zeros(len(cash))
        if held.any():
            if "settle" not in self._book:
                close = self._book["C"]
                valid = np.isfinite(close)
                have_close = valid.any(axis=1)
                last = close.shape[1] - 1 - valid[:, ::-1].argmax(axis=1)
                price = close[np.arange(len(last)), last].copy()
                # A session with no close can still have an observed opening print.
                missing = np.flatnonzero(~have_close)
                if len(missing):
                    opens = self._book["O"][missing]
                    last_open = opens.shape[1] - 1 - np.isfinite(opens[:, ::-1]).argmax(axis=1)
                    price[missing] = opens[np.arange(len(opens)), last_open]
                self._book["settle"] = pd.Series(price).ffill().to_numpy()
                self._book["no_close"] = ~have_close
            marked[held] = balance[held] * self._book["settle"][held] / (n * bars.TICK)
        daily = cash + np.diff(marked, prepend=0.)
        have = self._report_days >= 0
        out = np.zeros(len(self.cal))
        out[have] = daily[self._report_days[have]]
        self.settlement_fallback_days = 0
        if held.any():
            seen = self._report_days[have]
            self.settlement_fallback_days = int(np.sum(held[seen] & self._book["no_close"][seen]))
            # A report-only date with no instrument bar carries the preceding mark.
            prior = self._all_days.searchsorted(self.cal[~have]) - 1
            self.settlement_fallback_days += int(held[prior[prior >= 0]].sum())
        return out, cost, filled, oe, ox


SIZES = (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000)


def _ratio(numerator, denominator):
    if not np.isfinite(numerator) or not np.isfinite(denominator):
        return np.nan
    if denominator == 0:
        return np.inf if numerator > 0 else np.nan
    return float(numerator / denominator)


def _sharpe(d):
    d = np.asarray(d, dtype=float)
    if len(d) < 2 or not np.isfinite(d).all():
        return np.nan
    return _ratio(d.mean() * math.sqrt(sel.ANN), d.std(ddof=1))


COUNT_FIELDS = ("unsupported_fills", "unsupported_trades", "unmatched_fills", "approx_fills",
                "forecast_fallback_fills", "missing_passive_fills", "skipped_opens", "over_limit_children",
                "settlement_fallback_days", "priced_trades", "unresolved_trades", "unresolved_gross_ticks")


def _sample_counts(tr, n, cost, q=None):
    if q is None:
        q = tr.entry_quantity(n)
    unresolved = ~np.isfinite(cost)
    gross = 0.
    if unresolved.any():
        # An unlocated entry has no modeled quantity. Disclose its booked, intended gross.
        if "ticks" in tr.t:
            qty = np.where(np.isfinite(q[unresolved]), q[unresolved], n)
            gross = np.sum(tr.t["ticks"].to_numpy()[unresolved] * qty)
        else:
            gross = np.sum(tr.gross(n)[unresolved] * n)
    return int(np.sum((q > 0) & ~unresolved)), int(unresolved.sum()), float(gross)


def _counts(tr, n, cost):
    counts = {key: getattr(tr, key, 0) for key in COUNT_FIELDS}
    if not hasattr(tr, "_admission_counts"):
        counts["priced_trades"], counts["unresolved_trades"], counts["unresolved_gross_ticks"] = _sample_counts(tr, n, cost)
        missing = int((~tr.supported(n)).sum())
        counts["unsupported_fills"] += missing
        counts["unsupported_trades"] += missing
    return counts


def curve(run_id, scenario="base", sizes=SIZES, **kw):
    """Unrestricted diagnostics at the requested sizes, with an integer replay for levels()."""
    tr = kw.pop("trades_obj", None) or Trades(run_id, scenario, **kw)
    tv = bars.TICK_VALUE[tr.root]
    booked = tr.t["ticks"].to_numpy(float)
    one_cost = tr.daily_net(1)[1] + (booked - tr.gross(1))

    def row(n):
        if n < 0 or int(n) != n:
            raise ValueError("Contract size must be a nonnegative integer")
        d, c, filled, oe, ox = tr.daily_net(n)
        counts = _counts(tr, n, c)
        keep = np.isfinite(c)
        qty = tr.entry_quantity(n)
        limit = tr.xkind == "limit"
        # Even an ultimately unresolved position can have a known, breached child.
        # Participation is an execution diagnostic over orders with known flags.
        immediate = (qty > 0) & (~limit | (filled < 1))
        entry_flags = oe[np.isfinite(oe)]
        exit_flags = ox[immediate & np.isfinite(ox)]
        ne, nx = len(entry_flags), len(exit_flags)
        entry_over = entry_flags.mean() if ne else 0.
        exit_over = exit_flags.mean() if nx else 0.
        over = (entry_flags.sum() + exit_flags.sum()) / (ne + nx) if ne + nx else 0.
        qty, limit, c, filled = (a[keep] for a in (qty, limit, c, filled))
        cols, intended = tr.col[keep], booked[keep]
        dated = (cols >= 0) & (cols < len(tr.cal))
        gross_daily = np.bincount(cols[dated], weights=intended[dated], minlength=len(tr.cal))
        count = len(intended)
        gross = intended.mean() if count else 0.
        gross_sr = _sharpe(gross_daily) if dated.all() else np.nan
        # The priced cohort still pays the opportunity cost of canceled passive entries.
        opportunity = intended - tr.gross(n)[keep]
        total_cost = opportunity + c
        cost = total_cost.mean() if count and n else 0.
        baseline = one_cost[keep]
        paired = np.isfinite(baseline)
        edge = (intended[paired] - baseline[paired]).mean() if paired.any() else np.nan
        added = _ratio((total_cost[paired] - baseline[paired]).mean(), edge) if n and edge > 0 else np.nan
        usd = d * tv * n
        mean = usd.mean() if len(usd) else 0.
        sd = usd.std(ddof=1) if len(usd) > 1 else 0.
        sr = _sharpe(usd)
        if counts["unresolved_trades"]:
            if not np.isfinite(sr):
                sr = 0.
            if not np.isfinite(gross_sr):
                gross_sr = 0.
        targets = (qty > 0) & limit
        target_fill = np.average(filled[targets], weights=qty[targets]) if targets.any() else np.nan
        cost_fraction = _ratio(cost, gross) if gross > 0 else np.nan
        if not count or (counts["unresolved_trades"] and gross <= 0):
            cost_fraction = cost / gross if gross else 0.
        return {"N": int(n), "trades": len(booked), **counts, "unsupported fills": counts["unsupported_fills"],
                "unsupported trades": counts["unsupported_trades"], "unmatched fills": counts["unmatched_fills"],
                "unresolved trades": counts["unresolved_trades"],
                "gross/trade": gross, "cost/trade": cost, "opportunity/trade": opportunity.mean() if count and n else 0.,
                "net/trade": gross - cost, "usd/day": mean, "sd/day": sd, "sharpe": sr, "gross sharpe": gross_sr,
                "cost/gross": cost_fraction,
                "net/gross sharpe": _ratio(sr, gross_sr) if gross_sr > 0 else np.nan, "added/one net": added,
                "entry>cap": entry_over, "exit>cap": exit_over, "fills>cap": over, "target filled": target_fill,
                "aum": sd / P["capacity"]["daily_target_vol_fraction"]}

    cv = pd.DataFrame(row(n) for n in sizes)
    if cv.empty:
        raise ValueError("At least one diagnostic size is required")
    cv.attrs["_row_at_size"] = row
    return cv, tr


def levels(cv, max_over_cap=0.10):
    """Search the contiguous integer sizes from zero through the largest tested size."""
    if not 0 <= max_over_cap <= 1:
        raise ValueError("max_over_cap must be between zero and one")
    observations = {r["N"]: r for r in cv.to_dict("records")}
    replay = cv.attrs.get("_row_at_size")
    highest = int(max(observations, default=0))
    feasible = []
    first = failed = None
    bound = "tested range"

    def priceable(row):
        return (row.get("priced_trades", 1) > 0 and not row.get("unresolved trades", 0)
                and np.isfinite([row["usd/day"], row["entry>cap"], row["exit>cap"]]).all())

    for n in range(1, highest + 1):
        row = observations.get(n)
        if row is None:
            if replay is None:
                raise ValueError(f"Missing integer size {n}. Supply a curve() replay or a dense table.")
            row = replay(n)
        if n == 1:
            first = row
        if not priceable(row):
            empty = row.get("priced_trades") == 0 and not row.get("unresolved trades")
            bound = "no priced trades" if empty else "unresolved or missing data"
            failed = row
            break
        if max(row["entry>cap"], row["exit>cap"]) > max_over_cap:
            bound, failed = "participation", row
            break
        feasible.append(row)

    valid = first is not None and priceable(first)
    blocked = first is not None and (first.get("unresolved trades", 0) > 0 or first.get("priced_trades") == 0)
    known_bound = valid or blocked or highest == 0
    out = {"max feasible N": len(feasible) if known_bound else np.nan,
           "feasibility bound": bound, "max_over_cap": max_over_cap}
    best_n, best_profit = 0, 0.0
    for r in feasible:
        if r["usd/day"] > best_profit:
            best_n, best_profit = int(r["N"]), r["usd/day"]
    out["N max usd/day"] = best_n if known_bound else np.nan
    out["max usd/day"] = best_profit if known_bound else np.nan
    out["first infeasible N"] = failed["N"] if failed is not None else np.nan
    for share in ("entry>cap", "exit>cap"):
        best_share = feasible[best_n - 1][share] if best_n else 0.0
        out[f"profit optimum {share}"] = best_share if known_bound else np.nan
        out[f"first infeasible {share}"] = failed[share] if bound == "participation" else np.nan
    out["profit at grid boundary"] = bool(feasible and best_n == highest)

    cfg = P["capacity"]
    edge = first["net/trade"] if valid else np.nan
    gross_ok = valid and first["gross/trade"] > 0
    gross_sr = first.get("gross sharpe", np.nan) if valid else np.nan
    sr_ok = np.isfinite(gross_sr) and gross_sr > 0
    sr_min = cfg["minimum_fraction_of_gross_sharpe"]
    spec_ratios = np.array([_ratio(r["cost/trade"], r["gross/trade"]) if r["gross/trade"] > 0 else np.nan
                            for r in feasible])
    sr_ratios = np.array([_ratio(r["sharpe"], r["gross sharpe"]) if r.get("gross sharpe", np.nan) > 0 else np.nan
                          for r in feasible])
    added = np.array([r.get("added/one net", _ratio(r["cost/trade"] - first["cost/trade"], edge))
                      for r in feasible])

    def prefix(margin, defined):
        # Once a threshold fails, a later isolated passing size adds no headroom.
        if blocked:
            return 0
        if not defined:
            return np.nan
        for i, v in enumerate(margin):
            if not np.isfinite(v):
                return np.nan
            if v < 0:
                return i
        return len(margin)

    for frac in cfg["gross_edge_fraction_levels"]:
        label = f"{frac:.0%}"
        out[f"spec N cost/gross <= {label}"] = prefix(frac - spec_ratios, gross_ok)
        hit = np.flatnonzero(spec_ratios >= frac)
        out[f"spec first N cost/gross >= {label}"] = int(hit[0] + 1) if len(hit) and gross_ok else np.nan
        out[f"added by size N <= {label}"] = prefix(frac - added, edge > 0)

    out[f"spec N net/gross Sharpe >= {sr_min:.0%}"] = prefix(sr_ratios - sr_min, sr_ok)
    deploy = np.minimum(cfg["deployment_edge_fraction_max"] - spec_ratios, sr_ratios - sr_min)
    profitable = np.array([r["usd/day"] > 0 for r in feasible], dtype=bool)
    out["spec deployment N"] = prefix(np.where(profitable, deploy, -1), gross_ok and sr_ok)
    return out


def report(run_id, scenarios=(("sel", 1.0), ("sel", 0.5), ("base", 1.0), ("conservative", 1.0)),
           max_over_cap=0.10, **kw):
    out = {}
    for sc, ys in scenarios:
        cv, tr = curve(run_id, sc, yscale=ys, **kw)
        lv = levels(cv, max_over_cap)
        first = cv.loc[cv["N"] == 1]
        one = first.iloc[0] if len(first) else cv.attrs["_row_at_size"](1)
        cap = tr.e["cap"]
        lv["immediate limit median"] = float(np.median(cap)) if len(cap) else np.nan
        lv["immediate limit 5th pct"] = float(np.percentile(cap, 5)) if len(cap) else np.nan
        located = np.r_[tr.e_ok, tr.x_ok]
        lv["fills located"] = located.mean() if len(located) else np.nan
        out[sc if ys == 1.0 else f"{sc} x{ys:g}"] = {
            "curve": cv, "levels": lv, "target_rule": tr.sh["target_rule"],
            "unsupported fills": int(one["unsupported fills"]), "unsupported trades": int(one["unsupported trades"])}
    return out


if __name__ == "__main__":
    pd.set_option("display.width", 220)
    for sc, result in report(sys.argv[1]).items():
        print(sc, "target_rule =", result["target_rule"], "unsupported fills =", result["unsupported fills"])
        print(result["curve"].round(2).to_string(index=False))
        print({k: round(float(v), 2) if isinstance(v, (float, np.floating)) else v for k, v in result["levels"].items()})
