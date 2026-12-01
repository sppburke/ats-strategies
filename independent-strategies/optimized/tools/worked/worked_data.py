"""Align the inherited trade locator and forecasts to a chronological execution tape.

Prices on the tape are points. Spreads, impact and buffers are ticks. Headroom is
in contracts of the traded book *before* integer flooring by the replay.
"""
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LIB = HERE.parent / "lib"
sys.path.insert(0, str(LIB))
import capacity
import entrykind
from capacity import bars, parity, sel

NMIN = capacity.NMIN

# Published session classifications in ../fix_capacity/CHANGES.md. The 2020-10-23
# recording cutoff was an outage. Unscheduled endings never reclassify the morning.
_HOLIDAYS = """
2019-01-21 2019-02-18 2019-05-27 2019-07-04 2019-09-02 2019-11-28
2020-01-20 2020-02-17 2020-05-25 2020-07-03 2020-09-07 2020-11-26
2021-01-18 2021-02-15 2021-04-02 2021-05-31 2021-07-05 2021-09-06 2021-11-25
2022-01-17 2022-02-21 2022-05-30 2022-06-20 2022-07-04 2022-09-05 2022-11-24
2023-01-16 2023-02-20 2023-04-07 2023-05-29 2023-06-19 2023-07-04 2023-09-04 2023-11-23
2024-01-15 2024-02-19 2024-05-27 2024-06-19 2024-07-04 2024-09-02 2024-11-28
2025-01-09 2025-01-20 2025-02-17 2025-05-26 2025-06-19 2025-07-04 2025-09-01 2025-11-27
2026-01-19 2026-02-16 2026-04-03 2026-05-25 2026-06-19 2026-07-03 2026-09-07
""".split()
_HALF_DAYS = """
2019-07-03 2019-11-29 2019-12-24 2020-11-27 2020-12-24 2021-11-26
2022-11-25 2023-07-03 2023-11-24 2024-07-03 2024-11-29 2024-12-24
2025-07-03 2025-11-28 2025-12-24
""".split()


def _cache_books(books):
    """Read existing v2 inputs, writing any new cache only under this project."""
    source = Path(bars.S) / "opt" / "bars"
    cache = Path(os.environ.get("CAPACITY_CACHE_DIR", capacity.CACHE_DIR)).resolve()
    if cache == source.resolve():
        cache = HERE / ".cache"
    if not cache.is_relative_to(HERE):
        raise ValueError("CAPACITY_CACHE_DIR must be inside the worked directory")
    cache.mkdir(exist_ok=True, parents=True)
    capacity.CACHE_DIR = str(cache)
    for book in books:
        if not (source / f"{book}_m1.parquet").is_file():
            raise FileNotFoundError(f"Missing read-only minute parquet for {book}")
        for kind in ("mat", "prof"):
            src = source / f"{book}_{kind}_v2.npz"
            if src.is_file():
                try:
                    (cache / src.name).symlink_to(src)
                except FileExistsError:
                    pass


def _close_policy(meta):
    field = "IsExitOnSessionCloseStrategy"
    for record in (meta.get("settings_actual") or {}, meta.get("base_settings") or {}):
        for key in ("StrategyBasePropertyGridEditorPDEX_" + field, field):
            if key in record:
                value = str(record[key]).strip().lower()
                if value in ("true", "false", "1", "0"):
                    return value in ("true", "1"), True
    # Explicit ex-ante default for sparse exports. A subsequent exit label cannot
    # determine whether the clock starts working this position earlier.
    return True, False


def _cash_end(days):
    end = np.full(len(days), capacity.K_CASH1)
    end[np.isin(days, np.array(_HOLIDAYS, dtype="datetime64[D]"))] = 0
    end[np.isin(days, np.array(_HALF_DAYS, dtype="datetime64[D]"))] = 19 * 60
    return end


def _session_end(days):
    """Last eligible futures slot on the known schedule, indexed from 17:00."""
    end = np.full(len(days), NMIN - 1)
    end[np.isin(days, np.array(_HOLIDAYS, dtype="datetime64[D]"))] = 19 * 60 - 1
    end[np.isin(days, np.array(_HALF_DAYS, dtype="datetime64[D]"))] = 19 * 60 + 15 - 1
    early = np.array(["2021-04-02", "2023-04-07", "2026-04-03"], dtype="datetime64[D]")
    end[np.isin(days, early)] = 15 * 60 + 15 - 1
    end[days == np.datetime64("2025-01-09")] = 15 * 60 + 30 - 1
    return end


def _fast(book, d, k, sigma, end):
    # Recover the causal trailing sigma ratio; the inherited fast flag also uses
    # the day's final observed bar, which isn't an input at the decision time.
    u0 = capacity.profiles(book)["u0"][np.maximum(d, 0), k]
    floor = capacity.P["features"]["sigma_floor_ticks"]
    clock = capacity.P["clock"]
    fw = clock["fast_window_minutes_after_cash_open_before_cash_close_and_after_globex_reopen"]
    cash = (k >= capacity.K_CASH0) & (k < end)
    fast = ((sigma >= clock["fast_trailing_volatility_ratio"] * np.maximum(u0, floor)) |
            (k < fw) | (cash & ((k < capacity.K_CASH0 + fw) | (k >= end - fw))))
    return cash, fast


def _features(root, scenario, d, k, od, cash_end, observed):
    name, sh, _ = capacity.settings(scenario)
    fam = sel.FAMILY[root]
    other = fam if root != fam else capacity.MICRO[fam]
    ins = capacity.P["instruments"][root][name]
    mini = capacity.P["instruments"][fam][name]
    weight = capacity.P["instruments"][root]["mini_equivalents"]
    lam = sh["credited_micro_volume_fraction_in_family"]
    f = capacity.fill_features(root, d, k, scenario)
    vol = f["Vhat"]
    real = f["Vreal"]
    other_vol, other_sigma, _, _ = capacity._book_forecast(other, od, k, sh)
    other_real = capacity.matrices(other)["V"][np.maximum(od, 0), k]
    cash, fast = _fast(root, d, k, f["sigma"], cash_end)
    _, other_fast = _fast(other, od, k, other_sigma, cash_end)
    family_fast = fast | (np.isfinite(other_vol) & other_fast)

    def combined(local, remote):
        vm, vu = (local, remote) if root == fam else (remote, local)
        return vm + (lam / 10) * np.nan_to_num(vu, nan=0.0)

    family = combined(vol, other_vol)
    local_min = np.minimum(vol, real)
    family_min = combined(local_min, np.minimum(other_vol, other_real))
    kp = np.where(fast, sh["fast_cap_multiplier"], 1.0)
    fkp = np.where(family_fast, sh["fast_cap_multiplier"], 1.0)
    out = {}
    for kind, cap, throttle in (("worked_cap", "wcap", "wreal"), ("instant_cap", "cap", "ireal")):
        out[cap] = np.minimum(kp * ins[kind] * vol, fkp * mini[kind] * family / weight)
        out[throttle] = np.minimum(kp * ins[kind] * local_min, fkp * mini[kind] * family_min / weight)
        # A missing deadline bar can anchor a clock decision, but can't supply volume.
        out[cap][~observed] = 0
        out[throttle][~observed] = 0
    kI = np.where(fast, sh["fast_local_impact_multiplier"], 1.0)
    spread = np.where(cash, ins["spread_cash"], ins["spread_extended"])
    with np.errstate(divide="ignore", invalid="ignore"):
        out["local_one"] = ins["local_impact_y"] * kI * f["sigma"] / np.sqrt(vol)
    out.update(j1=f["J1"], half_spread=spread / 2 * np.where(fast, sh["fast_spread_multiplier"], 1.0),
               stop_buffer=f["sigma"] * np.where(fast, sh["stop_sigma_fast"], sh["stop_sigma_normal"]),
               supported=~observed | (f["supported"] & np.isfinite(family_min) & np.isfinite(real)))
    return out


def _locate(root, t, period, m, run_id=""):
    near_e, near_x = [], []
    kinds = entrykind.exit_kinds(run_id, t["exit_name"])
    ed, em, eok = capacity.locate(root, t["t_in"], t["entry"], period, "market", approx=near_e)
    xd, xm, xok = capacity.locate(root, t["t_out"], t["exit"], period, kinds,
                                  exit_names=t["exit_name"], entry=(ed, em), approx=near_x)
    clock = (t["exit_name"] == "Exit on session close").to_numpy()
    if clock.any():
        # The END stamp is the actual recorded deadline. Predicting an outage
        # from today's final available bar would pull the schedule forward.
        ts = pd.DatetimeIndex(t.loc[clock, "t_out"])
        days = (ts + pd.Timedelta(hours=7)).normalize()
        ds = pd.DatetimeIndex(m["days"]).get_indexer(days)
        # a stamp inside a minute (the last tick's time of a class with a tick series) belongs to the minute that contains it
        ks = np.ceil(((ts - days) / pd.Timedelta(minutes=1) + 7 * 60 - 1).to_numpy() - 1e-9)
        ok = (ds >= 0) & (ks >= 0) & (ks < NMIN)
        ok &= eok[clock] & ((ds > ed[clock]) | ((ds == ed[clock]) & (ks >= em[clock])))
        xd[clock], xm[clock], xok[clock] = np.where(ok, ds, -1), np.where(ok, ks, -1), ok
    xkind = np.select([clock, kinds == "stop", kinds == "limit"], [1, 2, 3], default=0)
    return (np.where(eok, ed*NMIN+em, -1), np.where(xok, xd*NMIN+xm, -1), xkind,
            np.asarray(near_e+near_x, dtype=int))


def prepare(run_id, scenario="base", *, trades=None, max_horizon=30, max_size=1000, cap_scale=1., yscale=1.):
    """Load the full observed timeline and the original exit-window opportunities.

    max_horizon, max_size and cap_scale are accepted as planning hints. The tape
    itself is size-independent and permits liquidation through the end of data.
    """
    if parity.valid(run_id) is not None:
        raise ValueError(f"Unusable result folder: {run_id}")
    meta = parity.meta(run_id)
    t = sel.read_trades(run_id) if trades is None else trades
    root = t.attrs.get("root") or str(meta["instrument"]).split()[0]
    fam = sel.FAMILY[root]
    other = fam if root != fam else capacity.MICRO[fam]
    _cache_books((root, other))
    close_policy, known_policy = _close_policy(meta)
    try:
        period = capacity._fill_period(meta)
    except (ValueError, TypeError):
        # Valid run folders can use tick/range bars without recoverable decision minutes.
        period = None
    start, end = meta.get("from"), meta.get("to")
    window = pd.DatetimeIndex(sel.calendar(root, start, end))
    dates = (pd.DatetimeIndex(t["t_out"]) + pd.Timedelta(hours=7)).normalize()
    keep = np.ones(len(t), bool)
    if start:
        keep &= dates >= pd.Timestamp(start)
    if end:
        keep &= dates <= pd.Timestamp(end)
    t, dates = t.loc[keep].reset_index(drop=True), dates[keep]
    m = capacity.matrices(root)
    days = pd.DatetimeIndex(m["days"])
    cal = window.append(days[days > window[-1]]) if len(window) else window
    gross_day = cal.get_indexer(dates)
    if period is None:
        entry_slot = np.full(len(t), -1, dtype=int)
        exit_slot = entry_slot.copy()
        xkind = np.full(len(t), -1, dtype=int)
        near = np.empty(0, dtype=int)
    else:
        entry_slot, exit_slot, xkind, near = _locate(root, t, period, m, run_id)
    unmatched = (exit_slot < 0)
    if period is not None and unmatched.any():
        # Earliest possible decision in an unlocated reporting interval. The
        # unknown outcome invalidates the liquidation, never the preceding entry.
        ts = pd.DatetimeIndex(t.loc[unmatched, "t_out"])
        ds = days.get_indexer(dates[unmatched])
        end_k = np.ceil(((ts - dates[unmatched]) / pd.Timedelta(minutes=1) + 7*60 - 1).to_numpy() - 1e-9)
        ok = (ds >= 0) & (end_k >= 0) & (end_k < NMIN)
        first = np.where(xkind[unmatched] == 1, end_k, end_k // period * period)
        nominal = np.maximum(ds*NMIN + first.astype(int), entry_slot[unmatched])
        exit_slot[unmatched] = np.where(ok, nominal, -1)
    observed = np.isfinite(m["O"]) & np.isfinite(m["C"]) & np.isfinite(m["H"]) & np.isfinite(m["L"])
    # Include the recorded deadline even during a recording gap.
    select = observed.copy() if period is not None else np.zeros_like(observed)
    clock_slots = exit_slot[(xkind == 1) & (exit_slot >= 0)]
    missing_clock = int((~observed.ravel()[np.unique(clock_slots)]).sum())
    markers = ((xkind == 1) | unmatched) & (exit_slot >= 0)
    select.ravel()[exit_slot[markers]] = True
    select[cal.get_indexer(days) < 0] = False
    slots = np.flatnonzero(select).astype(np.int32)
    di, k = divmod(slots, NMIN)
    ndi = pd.DatetimeIndex(capacity.matrices(other)["days"]).get_indexer(days)
    ce = _cash_end(m["days"])
    observed = observed.ravel()[slots]

    def locate_index(indices):
        if not len(slots):
            return np.full(len(indices), -1, dtype=np.int32)
        p = np.minimum(np.searchsorted(slots, indices), len(slots)-1)
        return np.where(slots[p] == indices, p, -1).astype(np.int32)

    ek, xk = locate_index(entry_slot), locate_index(exit_slot)
    name, sh, anchored = capacity.settings(scenario)
    out = {}
    chunk = 64000
    for a in range(0, max(1, len(slots)), chunk):
        sl = slice(a, a+chunk)
        ds = di[sl]
        part = _features(root, scenario, ds, k[sl], ndi[ds], ce[ds], observed[sl])
        for key, arr in part.items():
            if key not in out:
                out[key] = np.empty(len(slots), dtype=arr.dtype)
            out[key][sl] = arr
    for dst, src in (("open","O"),("high","H"),("low","L"),("close","C")):
        out[dst] = m[src].ravel()[slots]
    if len(slots):
        no_e = (ek >= 0) & ~out["supported"][np.maximum(ek,0)]
        no_x = (xk >= 0) & ~out["supported"][np.maximum(xk,0)]
    else:
        no_e = no_x = np.full(len(t), period is None, dtype=bool)
    keep = ~no_e
    day = cal.get_indexer(days)[di].astype(np.int32)
    mark = np.full(len(cal), np.nan)
    if observed.any():
        # Last chronological observed close per day, also for shortened sessions.
        ob = np.flatnonzero(observed)
        last = ob[np.r_[np.diff(day[ob]) != 0, True]]
        mark[day[last]] = out["close"][last]
    room = np.zeros(len(t))
    lim = (xkind == 3) & keep & (xk >= 0) & ~unmatched & ~no_x
    if lim.any():
        ix = xk[lim]
        # Unclipped queue capture; dynamic headroom and sensitivity scaling are
        # applied by the replay after competing orders have consumed their lots.
        queue = dict(H=out["high"][ix], L=out["low"][ix], kp=1., wcap=np.inf,
                     Vreal=m["V"].ravel()[slots[ix]])
        room[lim] = capacity._passive_room(queue, t.loc[lim,"exit"], -t.loc[lim,"dir"], sh, {"worked_cap":1.})
    gross = t["ticks"].to_numpy(float)
    local_start = (days - pd.Timedelta(hours=7)).tz_localize("America/Chicago")
    utc_start = local_start.tz_convert(None).to_numpy("datetime64[m]").astype(np.int64)
    out.update(slot=slots, day=day, wall_minute=utc_start[di] + k,
               cal=cal, end_slot=_session_end(cal.to_numpy("datetime64[D]")), window_days=len(window), mark=mark, n_raw=len(t), root=root, run_id=run_id,
               scenario=scenario, period=period, close_policy=close_policy, close_policy_known=known_policy, tick=bars.TICK, tick_value=bars.TICK_VALUE[root],
               fee=capacity.P["instruments"][root][name]["fee"]/bars.TICK_VALUE[root],
               anchored=anchored, conservative=(name == "conservative"), yscale=yscale,
               direction=t["dir"].to_numpy(np.int32)[keep], xkind=xkind[keep],
               ek=ek[keep], xk=xk[keep], exit_unknown=(unmatched | no_x)[keep],
               exit_unprofiled=no_x[keep], passive_room=room[keep], entry=t["entry"].to_numpy(float)[keep],
               exit=t["exit"].to_numpy(float)[keep], gross_ticks=gross[keep], gross_day=gross_day[keep],
               excluded_day=gross_day[~keep], excluded_gross_ticks=gross[~keep],
               excluded_fills=(no_e.astype(int)+no_x.astype(int))[~keep], approx_fills=len(near), approx_day=gross_day[near],
               unmatched_fills=int(np.sum(ek < 0)+np.sum(unmatched | (xk < 0))), missing_clock_bars=missing_clock)
    return out
