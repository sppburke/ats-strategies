"""Reusable fast development-slice workbench for strategy-research workers (`<= 2023-12-31`).

Eliminates repetitive boilerplate across research packs by providing:
  - `one_micro_report(...)`: instant single-position-per-day 1-micro R/Sharpe/PF/yearly/overlap
    diagnostics, including volatility-rescaled R/yr for `2011-2018` pre-MNQ NQ ranking.
  - `screen_dev_train(...)`: cached unmodified `incumbent_v9` baseline + paired dual-feed
    LucidPro $50K scoring (`L=21`, `L=63`, Romano-Wolf stepdown FWER, ruin/outlay).
  - `scout_pass1(...)`: preregistered first-pass screening with a fixed promotion rule.
  - `verify_candidate_full(...)`: one-call pre-registration verification battery (per-sleeve
    causality on both feeds, `+1`-bar delay, all mandatory stresses including `target_first`,
    21-start chronological halves, and multi-seed solvency `p_ruin <= incumbent`).
  - Frozen development admission and lead-only independent reproduction plus measured costs.
"""
from __future__ import annotations

import argparse
from collections import OrderedDict
from collections.abc import Callable, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import replace
from functools import wraps
import hashlib
import json
import math
import os
from pathlib import Path
from typing import Any

import numpy as np

from . import (context, data, datasets, fleet_sim, lucid_bridge, optimizer, phase1_frontier, private_exam, registry, signals,
               stats, studies)
from .instruments import InstrumentSpec, load_instrument

DEV_SPLITS: dict[str, tuple[str, str]] = {
    "2020-2021": stats.DEV_PLATEAU_WINDOW,
    "2022-2023": ("2022-01-01", "2023-12-31"),
    "2020-2023": ("2020-01-01", "2023-12-31"),
}
MANDATORY_STRESSES: tuple[str, ...] = (
    "base",
    "all_in_3.30",
    "track2_2tick",
    "track2_4tick",
    "list_223",
    "half_edge",
    "target_first",
)
_FEEDS = ("unadj", "nt")
_SEEDS = (42, 1042, 2042)
_B = 2000
_SCOUT_B = 200
_SCOUT_GAIN = 750.0
_RECEIPT = "DEV_ADMISSION_RECEIPT.json"
_FREEZE = "FREEZE_TRANSITION.json"

_BASELINE_CACHE: OrderedDict[tuple[Any, ...], dict[str, Any]] = OrderedDict()
_MAX_BASELINE_CACHE = len(_FEEDS) * len(_SEEDS)
_MAX_BASELINE_BYTES = 512 * 1024**2


def _discovery_only(fn):
    default_split = (fn.__kwdefaults__ or {}).get("split")

    @wraps(fn)
    def run(*args, **kwargs):
        if os.environ.get("HARNESS_FROZEN_VALIDATION_MANIFEST") and not _pass1():
            raise PermissionError("Only the frozen validation command can score Pass 2")
        split = kwargs.get("split", default_split)
        first = (kwargs.get("pass1_only") or split == "2020-2021"
                 or (isinstance(split, tuple) and len(split) == 2 and str(split[1]) <= data.PASS1_CUTOFF[0])
                 or (kwargs.get("cutoff") or data.TRAIN_CUTOFF[0]) <= data.PASS1_CUTOFF[0])
        with context.development_only(pass1_only=True if first else None):
            return fn(*args, **kwargs)
    return run


def _pass1() -> bool:
    return data.research_horizon() == data.PASS1_CUTOFF


def _cutoff(cutoff, pass1_only):
    horizon = data.research_horizon(dev_train=True, pass1_only=pass1_only or None)
    return min(cutoff or horizon[0], horizon[0])


def _bounded_grid(grid: data.BarGrid, cutoff: str) -> data.BarGrid:
    """Boolean indexing copies the warm-up and active rows without retaining a future array base."""
    keep = (np.asarray(grid.dates) <= cutoff) & (grid.days <= np.datetime64(cutoff, "D").astype(np.int64))
    if not keep.any():
        raise ValueError(f"No grid sessions through {cutoff}")
    until = str(np.datetime64(cutoff, "D") + 1) + "T00:00:00Z"
    fields = ("days", "O", "H", "L", "C", "V", "ref", "session_end", "is_shortened")
    if (keep.all() and grid.cutoff_utc <= until
            and all(getattr(grid, name).base is None for name in fields)):
        return grid
    arrays = {name: getattr(grid, name)[keep] for name in fields}
    return replace(grid, dates=np.asarray(grid.dates)[keep].tolist(), cutoff_utc=until, **arrays)


def _grid_fingerprint(grid: data.BarGrid) -> str:
    """Fast content digest so modified/clock-shifted BarGrids never collide on reused Python id()."""
    h = hashlib.blake2b(digest_size=16)
    h.update(grid.dataset_id.encode("utf-8"))
    h.update("\n".join(grid.dates).encode("ascii"))
    for arr in (grid.O, grid.H, grid.L, grid.C, grid.V, grid.ref, grid.session_end, grid.is_shortened, grid.days):
        a = np.ascontiguousarray(arr)
        h.update(a.shape.__repr__().encode("ascii"))
        h.update(memoryview(a).cast("B"))
    return h.hexdigest()


def _incumbent_day_series(
    grid: data.BarGrid,
    instrument: InstrumentSpec,
    rt_fee: float,
    slip_ticks: float,
    rescaled_yard_pts: float | None,
) -> tuple[np.ndarray, np.ndarray]:
    """Return (active_day_mask[nd], daily_net_r[nd]) using canonical stock VORB + VBreak2 pricing."""
    A = signals.compute_yardstick(grid)
    eo, E_inc, fl, sn = lucid_bridge.build_phase1_tape(grid, A, None, mode="incumbent")
    nd = len(grid.days)
    daily_r = np.zeros(nd, dtype=np.float64)
    active = np.zeros(nd, dtype=bool)
    if not len(E_inc):
        return active, daily_r
    max_code = max([3, *sn.keys()])
    # When rescaling to a modern yardstick, price zero-slip paths and deduct scaled fees + slippage
    # so fixed raw ticks do not inflate friction 4x-5x on low-index historical sessions (2011-2018).
    sim_slip = 0.0 if rescaled_yard_pts is not None else float(slip_ticks)
    slip_vec = np.full(max_code + 1, sim_slip, dtype=np.float64)
    zeros_s = np.zeros((nd, max_code + 1), dtype=np.float64)
    P_inc = lucid_bridge.precompute_generic_funded_paths(
        grid.O, grid.H, grid.L, grid.C, grid.session_end, A, eo, E_inc, fl,
        slip_vec, slip_vec, slip_vec, zeros_s, False, True, lucid_bridge.MAX_EXIT_M,
        instrument=None if instrument.symbol == "MNQ" else instrument,
    )
    fee_pts = rt_fee / instrument.point_value
    slip_pts = float(slip_ticks) * instrument.tick_size
    for k in studies.one_micro_trades(E_inc, P_inc):
        d = int(E_inc[k, 0])
        stop_pts = float(P_inc[k, 0])
        if stop_pts <= 0:
            continue
        if rescaled_yard_pts is not None:
            scale = (rescaled_yard_pts / float(A[d])) if A[d] > 0 else 1.0
            legs = 1.0 if int(P_inc[k, 3]) == 2 else 2.0
            eff_cost = (fee_pts + legs * slip_pts) / scale
        else:
            eff_cost = fee_pts
        daily_r[d] += (float(P_inc[k, 2]) - eff_cost) / stop_pts
        active[d] = True
    return active, daily_r


def _price_one_micro(
    grid: data.BarGrid,
    events: np.ndarray,
    instrument: InstrumentSpec,
    *,
    rt_fee: float,
    slip_ticks: float,
    rescaled_yard_pts: float | None,
) -> dict[str, Any]:
    ev = optimizer.normalize_generic_events(events)
    nd = len(grid.days)
    daily_r = np.zeros(nd, dtype=np.float64)
    daily_trades = np.zeros(nd, dtype=np.int64)
    if not len(ev):
        return {"daily_r": daily_r, "daily_trades": daily_trades, "trade_r": np.zeros(0),
                "unit_r": np.zeros(0), "trade_days": np.zeros(0, dtype=np.int64)}

    order = np.lexsort((ev[:, 2], ev[:, 1], ev[:, 0]))
    E = ev[order]
    has_ext = E.shape[1] == 10
    max_s = max(1, int(E[:, 2].max()))
    zero = np.zeros((nd, max_s + 1), dtype=np.float64)
    sim_slip = 0.0 if rescaled_yard_pts is not None else float(int(round(slip_ticks)))
    paths = optimizer.simulate_generic_trades(
        grid.O, grid.H, grid.L, grid.C, grid.session_end, E,
        instrument.tick_size, sim_slip, zero, False, True, False,
    )
    A = signals.compute_yardstick(grid)
    fee_pts = rt_fee / instrument.point_value
    slip_pts = float(slip_ticks) * instrument.tick_size

    free_at = np.full(nd, -1, dtype=np.int64)
    trade_r: list[float] = []
    unit_r: list[float] = []
    trade_days: list[int] = []
    for k in range(len(E)):
        if paths[k, 0] <= 0 or paths[k, 6] <= 0:
            continue
        d = int(E[k, 0])
        dec = int(E[k, 1])
        if dec < free_at[d]:
            continue
        free_at[d] = int(paths[k, 1])
        stop_pts = float(paths[k, 6])
        gross_pts = float(paths[k, 4])
        if rescaled_yard_pts is not None:
            scale = (rescaled_yard_pts / float(A[d])) if A[d] > 0 else 1.0
            legs = 1.0 if int(paths[k, 5]) == 2 else 2.0
            eff_cost_pts = (fee_pts + legs * slip_pts) / scale
        else:
            eff_cost_pts = fee_pts
        r_net = (gross_pts - eff_cost_pts) / stop_pts
        r_scale = (float(E[k, 9]) / optimizer.RISK_SCALE_BPS_BASE) if has_ext else 1.0
        r_eff = r_net * r_scale
        trade_r.append(r_eff)
        unit_r.append(r_net)
        trade_days.append(d)
        daily_r[d] += r_eff
        daily_trades[d] += 1
    return {
        "daily_r": daily_r,
        "daily_trades": daily_trades,
        "trade_r": np.asarray(trade_r, dtype=np.float64),
        "unit_r": np.asarray(unit_r, dtype=np.float64),
        "trade_days": np.asarray(trade_days, dtype=np.int64),
    }


def _one_micro_from_tape(grid, instrument, replay):
    """Use the complete priced tape, including native brackets, risk scales and daily limits."""
    _, E, paths, _, policy = replay
    rows = studies.one_micro_trades(E, paths, max_fills_per_day=policy.max_fills_per_day,
                                    fill_sleeves=policy.fill_sleeves)
    days = E[rows, 0].astype(np.int64)
    unit = (paths[rows, 2] - policy.real_rt_fee / instrument.point_value) / paths[rows, 0]
    weighted = unit * (E[rows, 9] / optimizer.RISK_SCALE_BPS_BASE) if E.shape[1] >= 10 else unit
    return {
        "daily_r": np.bincount(days, weights=weighted, minlength=len(grid.days)),
        "daily_trades": np.bincount(days, minlength=len(grid.days)),
        "trade_r": weighted, "unit_r": unit, "trade_days": days,
    }


def _one_micro_report(
    grid: data.BarGrid,
    events: np.ndarray,
    *,
    instrument: InstrumentSpec | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    rt_fee: float = 1.0,
    slip_ticks: float = 1.0,
    rescaled_yard_pts: float | None = None,
    include_incumbent_overlap: bool = True,
) -> dict[str, Any]:
    """Fast 1-micro R/Sharpe/PF/yearly/overlap summary (rescales both fees and slippage when rescaled_yard_pts is set)."""
    if rescaled_yard_pts is not None and (not np.isfinite(rescaled_yard_pts) or rescaled_yard_pts <= 0):
        raise ValueError(f"rescaled_yard_pts must be finite and positive (got {rescaled_yard_pts!r})")
    if not np.isfinite(slip_ticks) or slip_ticks < 0:
        raise ValueError(f"slip_ticks must be finite and nonnegative (got {slip_ticks!r})")
    if not np.isfinite(rt_fee) or rt_fee < 0:
        raise ValueError(f"rt_fee must be finite and nonnegative (got {rt_fee!r})")
    if _pass1():
        grid = _bounded_grid(grid, data.PASS1_CUTOFF[0])
        events = optimizer.normalize_generic_events(events)
        events = events[events[:, 0] < len(grid.days)]
    inst = instrument or load_instrument("MNQ")
    priced = _price_one_micro(
        grid, events, inst, rt_fee=rt_fee, slip_ticks=slip_ticks, rescaled_yard_pts=rescaled_yard_pts,
    )
    incumbent = None
    if include_incumbent_overlap:
        incumbent = _incumbent_day_series(grid, inst, rt_fee, slip_ticks, rescaled_yard_pts)
    return _summarize_one_micro(grid, priced, start_date, end_date, incumbent)


def _summarize_one_micro(grid, priced, start_date, end_date, incumbent):
    dates = np.asarray(grid.dates)
    mask = np.ones(len(dates), dtype=bool)
    if start_date is not None:
        mask &= dates >= start_date
    if end_date is not None:
        mask &= dates <= end_date

    dr = priced["daily_r"][mask]
    tr_mask = mask[priced["trade_days"]]
    tr = priced["trade_r"][tr_mask]
    unit_tr = priced["unit_r"][tr_mask]

    n_sessions = int(mask.sum())
    n_trades = int(len(tr))
    years_span = max(n_sessions / 252.0, 1e-9)
    sum_r = float(tr.sum())
    unit_sum_r = float(unit_tr.sum())
    wins = float(tr[tr > 0].sum()) if n_trades else 0.0
    losses = float(-tr[tr < 0].sum()) if n_trades else 0.0
    pf = float(wins / losses) if losses > 0 else (float("inf") if wins > 0 else 0.0)
    sd = float(dr.std(ddof=1)) if len(dr) > 1 else 0.0
    sharpe = float((dr.mean() / sd) * np.sqrt(252.0)) if sd > 0 else 0.0
    t_stat = float(tr.mean() / (tr.std(ddof=1) / np.sqrt(n_trades))) if n_trades > 1 and tr.std(ddof=1) > 0 else 0.0
    eq = np.cumsum(np.r_[0.0, dr])
    dd = float(np.max(np.maximum.accumulate(eq) - eq))

    by_year: dict[str, dict[str, Any]] = {}
    for yr in sorted({d[:4] for d in dates[mask]}):
        ym = mask & np.char.startswith(dates, yr)
        y_mask = ym[priced["trade_days"]]
        y_tr = priced["trade_r"][y_mask]
        y_unit = priced["unit_r"][y_mask]
        yw = float(y_tr[y_tr > 0].sum()) if len(y_tr) else 0.0
        yl = float(-y_tr[y_tr < 0].sum()) if len(y_tr) else 0.0
        by_year[yr] = {
            "trades": int(len(y_tr)),
            "sum_r": float(y_tr.sum()) if len(y_tr) else 0.0,
            "mean_r": float(y_tr.mean()) if len(y_tr) else 0.0,
            "unit_sum_r": float(y_unit.sum()),
            "unit_mean_r": float(y_unit.mean()) if len(y_unit) else 0.0,
            "pf": float(yw / yl) if yl > 0 else (float("inf") if yw > 0 else 0.0),
        }

    out: dict[str, Any] = {
        "sessions": n_sessions,
        "trades": n_trades,
        "trades_per_year": float(n_trades / years_span),
        "sum_r": sum_r,
        "r_per_day": float(sum_r / max(n_sessions, 1)),
        "r_per_year": float(sum_r / years_span),
        "mean_r": float(tr.mean()) if n_trades else 0.0,
        "unit_sum_r": unit_sum_r,
        "unit_r_per_year": unit_sum_r / years_span,
        "unit_mean_r": float(unit_tr.mean()) if n_trades else 0.0,
        "win_rate": float((tr > 0).mean()) if n_trades else 0.0,
        "profit_factor": pf,
        "sharpe": sharpe,
        "t_stat": t_stat,
        "max_dd_r": dd,
        "positive_years": sum(1 for v in by_year.values() if v["sum_r"] > 0),
        "total_years": len(by_year),
        "by_year": by_year,
    }
    if incumbent is not None:
        inc_act, inc_dr = incumbent
        cand_act = priced["daily_trades"] > 0
        cand_in = cand_act & mask
        overlap = float((cand_in & inc_act).sum() / cand_in.sum()) if cand_in.any() else 0.0
        c_sub, i_sub = priced["daily_r"][mask], inc_dr[mask]
        corr = float(np.corrcoef(c_sub, i_sub)[0, 1]) if n_sessions and c_sub.std() > 0 and i_sub.std() > 0 else 0.0
        out["active_day_overlap_with_incumbent"] = overlap
        out["daily_r_corr_with_incumbent"] = corr
    return out


one_micro_report = _discovery_only(_one_micro_report)


def _baseline_cache_bytes() -> int:
    """Count retained array buffers once, including the bars referenced by evaluation outcomes."""
    seen = set()

    def size(obj):
        if isinstance(obj, np.ndarray):
            while isinstance(obj.base, np.ndarray):
                obj = obj.base
            if id(obj) in seen:
                return 0
            seen.add(id(obj))
            return obj.nbytes
        if isinstance(obj, dict):
            return sum(map(size, obj.values()))
        if isinstance(obj, tuple):
            return sum(map(size, obj))
        return 0

    return size(_BASELINE_CACHE)


def _get_baseline(
    grid: data.BarGrid,
    window: tuple[str, str],
    warmup_end_date: str,
    scenarios: Sequence[str],
    blocks: Sequence[int],
    B: int,
    seed: int,
    horizon: int,
    bootstrap_stride: int,
) -> dict[str, Any]:
    price_key = (_grid_fingerprint(grid), warmup_end_date)
    key = (price_key, window, B, seed, horizon, bootstrap_stride)
    dates = np.asarray(grid.dates)
    idx = np.flatnonzero((dates >= window[0]) & (dates <= window[1]))
    if len(idx) < 40:
        raise ValueError(f"Window {window} has too few sessions ({len(idx)}) in {grid.dataset_id}")
    entry = _BASELINE_CACHE.get(key)
    if entry is None:
        shared = next((v["shared"] for k, v in _BASELINE_CACHE.items() if k[0] == price_key), None)
        if shared is None:
            A = signals.compute_yardstick(grid)
            shared = {"A": A, "tape": lucid_bridge.build_phase1_tape(grid, A, None, mode="incumbent"), "prices": {}}
        entry = {"shared": shared, "results": {}}
    shared = entry["shared"]
    A = shared["A"]
    eo_i, E_i, fl_i, sn_i = shared["tape"]
    # A full matrix takes B × starts × horizon indices. Rebuild it only for the caller's active seed.
    years_by_L = {
        int(L): idx[stats.era_bootstrap_paths(len(idx), int(L), horizon=horizon, stride=bootstrap_stride, B=B, seed=seed)]
        for L in blocks
    }
    scen_res: dict[str, dict[str, Any]] = {}
    for sc_name in scenarios:
        if sc_name not in shared["prices"]:
            sc = lucid_bridge.SCENARIOS[sc_name]
            pol = lucid_bridge.lucid_phase1_policy(eval_fee=sc["eval_fee"], real_rt_fee=sc["rt_fee"])
            P_i, ev_i, _ = lucid_bridge.price_phase1_tape(
                grid, A, eo_i, E_i, fl_i, sn_i, sc, warmup_end_date=warmup_end_date,
            )
            shared["prices"][sc_name] = P_i, ev_i, pol
        P_i, ev_i, pol = shared["prices"][sc_name]
        results = entry["results"].setdefault(sc_name, {})
        for L, yrs in years_by_L.items():
            if L not in results:
                cash, row = lucid_bridge._simulate_fleet_matrix(yrs, A, eo_i, E_i, P_i, ev_i, pol)
                results[L] = {"cash": cash, "row": row}
        per_L = {L: results[L] for L in years_by_L}
        scen_res[sc_name] = {"per_L": per_L, "eo": eo_i, "E": E_i, "P": P_i, "ev": ev_i, "policy": pol}
    _BASELINE_CACHE[key] = entry
    _BASELINE_CACHE.move_to_end(key)
    while len(_BASELINE_CACHE) > _MAX_BASELINE_CACHE or _baseline_cache_bytes() > _MAX_BASELINE_BYTES:
        _BASELINE_CACHE.popitem(last=False)
    return {"A": A, "idx": idx, "years_by_L": years_by_L, "scenarios": scen_res}


def _solvent(cell: Mapping[str, Any], scenario: str) -> bool:
    return lucid_bridge.phase1_ruin_ok(cell, scenario) and lucid_bridge.phase1_outlay_ok(cell)


def _comparison(cash, row, inc_cash, inc_row, scenario: str) -> dict[str, Any]:
    cell = {
        **row,
        "incumbent_mean": float(inc_row["mean"]),
        "delta": float(row["mean"] - inc_row["mean"]),
        "p": private_exam.one_sided_paired_p(cash, inc_cash),
        "incumbent_p_ruin": float(inc_row["p_ruin"]),
        "paths": cash.size,
        "cand_ruins": round(row["p_ruin"] * cash.size),
        "stock_ruins": round(inc_row["p_ruin"] * cash.size),
    }
    return {**cell, "ruin_ok": _solvent(cell, scenario)}


def _screen_dev_train(
    grid_u: data.BarGrid,
    grid_n: data.BarGrid,
    strategy_fn: Callable[[data.BarGrid, InstrumentSpec, dict[str, Any]], np.ndarray],
    param_grid: Mapping[str, Mapping[str, Any]],
    *,
    mode: str = "standalone",
    eval_mode: str = "same",
    split: str | tuple[str, str] = "2020-2021",
    warmup_end_date: str = "2019-12-31",
    scenarios: Sequence[str] = ("base",),
    blocks: Sequence[int] = (21, 63),
    B: int = 500,
    seed: int = 42,
    horizon: int = 252,
    bootstrap_stride: int = 21,
    pass1_only: bool = False,
    cutoff: str | None = None,
    delay: bool = False,
    chronological: bool = False,
    full_arms: set[str] | None = None,
    check_exposure: bool = False,
    opposing: set[str] | None = None,
) -> dict[str, Any]:
    """Screen param_grid on both real dev_train feeds against cached unmodified incumbent_v9."""
    if mode not in ("standalone", "composite"):
        raise ValueError(f"Unsupported mode {mode!r}; expected 'standalone' or 'composite'")
    if eval_mode not in lucid_bridge.VALID_EVAL_MODES:
        raise ValueError(f"Unsupported eval_mode {eval_mode!r}")
    if isinstance(split, str):
        if split not in DEV_SPLITS:
            raise ValueError(f"Unknown split {split!r}; expected one of {sorted(DEV_SPLITS)} or a (start, end) tuple")
        window = DEV_SPLITS[split]
    elif isinstance(split, tuple) and len(split) == 2 and all(isinstance(x, str) for x in split):
        window = split
    else:
        raise ValueError(f"Unknown split {split!r}; expected one of {sorted(DEV_SPLITS)} or a (start, end) tuple")
    last = min(window[1], _cutoff(cutoff, pass1_only))
    window = window[0], last
    if window[0] > last:
        raise ValueError("Split starts after the development cutoff")
    if "measured_1" in scenarios and (_pass1() or pass1_only or os.environ.get("HARNESS_DEV_TRAIN") == "1"):
        raise PermissionError("Measured archive is concealed during discovery")
    inst = load_instrument("MNQ")
    out_feeds: dict[str, Any] = {}
    arm_names = list(param_grid.keys())
    for label, grid in (("unadj", grid_u), ("nt", grid_n)):
        grid = _bounded_grid(grid, last)
        base = _get_baseline(grid, window, warmup_end_date, scenarios, blocks, B, seed, horizon, bootstrap_stride)
        A = base["A"]
        preserved = {}
        arms_out: dict[str, dict[str, Any]] = {}
        deltas: dict[int, dict[str, np.ndarray]] = {int(L): {} for L in blocks}

        for arm in arm_names:
            base_only = ((full_arms is not None and arm not in full_arms)
                         or (opposing is not None and arm in opposing))
            if base_only and (delay or not blocks or "base" not in scenarios):
                continue
            try:
                tape, preserved[arm] = lucid_bridge.build_challenger_tape(
                    grid, A, strategy_fn, dict(param_grid[arm]), mode=mode, instrument=inst, delay=delay,
                )
                sc_out: dict[str, Any] = {}
                for sc_name in scenarios:
                    # Rejected scouts still supply their paired base series to the joint test.
                    if base_only and sc_name != "base":
                        continue
                    baseline = base["scenarios"][sc_name]
                    stock = tuple(baseline[k] for k in ("eo", "E", "P", "ev", "policy"))
                    replay = lucid_bridge.price_roles(
                        grid, A, None, tape, lucid_bridge.SCENARIOS[sc_name], baseline["policy"],
                        eval_mode=eval_mode, strategy_fn=strategy_fn, warmup_end_date=warmup_end_date, priced_stock=stock,
                    )
                    per_L = {}
                    for L in blocks:
                        yrs = base["years_by_L"][int(L)]
                        b_cash = baseline["per_L"][int(L)]["cash"]
                        b_row = baseline["per_L"][int(L)]["row"]
                        try:
                            c_cash, c_row = lucid_bridge._simulate_fleet_matrix(yrs, A, *replay)
                        except fleet_sim.OpposingExposureError:
                            if opposing is None or sc_name != "base":
                                raise
                            opposing.add(arm)
                            base_only = True
                            continue
                        per_L[int(L)] = _comparison(c_cash, c_row, b_cash, b_row, sc_name)
                        if sc_name == "base":
                            # A later exposure veto cannot erase an already measured paired series.
                            deltas[int(L)][arm] = (c_cash - b_cash).mean(axis=1)
                    sc_out[sc_name] = per_L
                    if chronological and not base_only and sc_name == "base":
                        if check_exposure:
                            paths = lucid_bridge._chronological_paths(grid, *window)
                            if not fleet_sim.check_cross_account_hedging(paths, A, *replay):
                                raise fleet_sim.OpposingExposureError("Opposing cross-account exposure")
                        paired = lucid_bridge._paired_chronological(grid, A, replay, stock, *window)
                        sc_out.update(chronological_cash=paired["cand"], chronological_delta=paired["delta"],
                                      chronological=paired)
            except fleet_sim.OpposingExposureError:
                if opposing is None:
                    raise
                opposing.add(arm)
                continue
            arms_out[arm] = sc_out

        rw_fwer = {}
        for block, paired in deltas.items():
            if paired:
                rw = stats.romano_wolf_max_t(np.column_stack(list(paired.values())))
                rw_fwer[block] = {arm: float(rw["p_adj"][i]) for i, arm in enumerate(paired)}
        out_feeds[label] = {"window": window, "arms": arms_out, "romano_wolf_base": rw_fwer}
        if delay:
            out_feeds[label]["preserved_incumbent_entries"] = preserved
    return {"split": split, "mode": mode, "eval_mode": eval_mode, "B": B, "feeds": out_feeds}


def _host_screen(fn):
    screened = _discovery_only(fn)

    @wraps(fn)
    def run(*args, **kwargs):
        if (os.environ.get("HARNESS_CLAIM_ID") and os.environ.get("HARNESS_DEV_TRAIN") == "1"
                and not os.environ.get("HARNESS_FROZEN_VALIDATION_MANIFEST")):
            raise PermissionError("Use scout_pass1 with the entire grid and request host verification")
        return screened(*args, **kwargs)
    return run


screen_dev_train = _host_screen(_screen_dev_train)


@_discovery_only
def role_attribution_report(grid_u, grid_n, strategy_fn, params, *, mode="composite", split="2020-2021",
                            warmup_end_date="2019-12-31", scenario="base", B=500, seed=42, horizon=252,
                            blocks=stats.BLOCKS, bootstrap_stride=21, pass1_only=False, cutoff=None):
    """Diagnostic paired counterfactuals. Only the registered role can establish admission."""
    start, end = DEV_SPLITS[split] if isinstance(split, str) else split
    window = start, min(end, _cutoff(cutoff, pass1_only))
    if scenario == "measured_1":
        raise PermissionError("Measured pricing is reserved for the lead after freeze")
    sc = lucid_bridge.SCENARIOS[scenario]
    feeds = {}
    for label, grid in zip(_FEEDS, (grid_u, grid_n)):
        grid = _bounded_grid(grid, window[1])
        base = _get_baseline(grid, window, warmup_end_date, (scenario,), blocks, B, seed, horizon, bootstrap_stride)
        A = base["A"]
        baseline = base["scenarios"][scenario]
        stock = tuple(baseline[k] for k in ("eo", "E", "P", "ev", "policy"))
        tape, _ = lucid_bridge.build_challenger_tape(grid, A, strategy_fn, dict(params), mode=mode,
                                                     instrument=load_instrument("MNQ"))
        challenger = lucid_bridge.price_roles(
            grid, A, None, tape, sc, baseline["policy"], eval_mode="same", strategy_fn=strategy_fn,
            warmup_end_date=warmup_end_date,
        )
        by_block = {L: {} for L in blocks}
        chronology = {}
        for role, eval_mode in lucid_bridge.ROLE_MODES.items():
            replay = lucid_bridge._priced_roles(eval_mode, stock, challenger)
            chronology[role] = lucid_bridge._paired_chronological(grid, A, replay, stock, *window, rolling=True)
            for L in blocks:
                if role == "V00":
                    row = baseline["per_L"][L]["row"]
                else:
                    _, row = lucid_bridge._simulate_fleet_matrix(base["years_by_L"][L], A, *replay)
                by_block[L][role] = dict(row)
        for rows in by_block.values():
            v00, v10, v01, v11 = (rows[key]["mean"] for key in ("V00", "V10", "V01", "V11"))
            rows.update(eval_contribution=v10 - v00, funded_contribution=v01 - v00,
                        interaction=v11 - v10 - v01 + v00)
        feeds[label] = {"blocks": by_block, "chronological": chronology}
    return {"diagnostic_only": True, "scenario": scenario, "window": window, "feeds": feeds}


@_host_screen
def verify_candidate_full(
    grid_u: data.BarGrid,
    grid_n: data.BarGrid,
    strategy_fn: Callable[[data.BarGrid, InstrumentSpec, dict[str, Any]], np.ndarray],
    params: Mapping[str, Any],
    *,
    mode: str = "standalone",
    eval_mode: str = "same",
    warmup_end_date: str = "2019-12-31",
    B: int = _B,
    seeds: Sequence[int] = _SEEDS,
    horizon: int = 252,
    bootstrap_stride: int = 21,
    stresses: Sequence[str] = MANDATORY_STRESSES,
    pass1_only: bool = False,
    cutoff: str | None = None,
    arm: str = "cand",
) -> dict[str, Any]:
    """Host single-arm diagnostics. Worker requests use the joint, preregistered path."""
    last = _cutoff(cutoff, pass1_only)
    return _verify_grid(
        _bounded_grid(grid_u, last), _bounded_grid(grid_n, last), strategy_fn, {arm: dict(params)},
        mode=mode, eval_mode=eval_mode, warmup_end_date=warmup_end_date, B=B, seeds=seeds, horizon=horizon,
        bootstrap_stride=bootstrap_stride, stresses=stresses, cutoff=last,
    )[arm]


def _verify_grid(grid_u, grid_n, strategy_fn, param_grid, *, mode, eval_mode, warmup_end_date="2019-12-31",
                 B=_B, seeds=_SEEDS, horizon=252, bootstrap_stride=21, stresses=MANDATORY_STRESSES,
                 cutoff="2023-12-31", full_arms=None, opposing=None):
    split = "2020-2021" if cutoff <= data.PASS1_CUTOFF[0] else "2020-2023"
    settings = dict(mode=mode, eval_mode=eval_mode, split=split, warmup_end_date=warmup_end_date,
                    B=B, horizon=horizon, bootstrap_stride=bootstrap_stride, cutoff=cutoff)
    screens = {
        int(s): _screen_dev_train(grid_u, grid_n, strategy_fn, param_grid, scenarios=stresses,
                                  seed=int(s), full_arms=full_arms, opposing=opposing, **settings)
        for s in seeds
    }
    verified = {}
    for arm, params in param_grid.items():
        if (full_arms is not None and arm not in full_arms) or (opposing is not None and arm in opposing):
            continue
        try:
            verified[arm] = _verify_arm(
                grid_u, grid_n, strategy_fn, dict(params), arm, screens,
                allow_partial_exposure=opposing is not None, **settings,
            )
            if opposing is not None and not verified[arm]["zero_cross_account_hedging"]:
                opposing.add(arm)
        except fleet_sim.OpposingExposureError:
            if opposing is None:
                raise
            opposing.add(arm)
            # The historical matrix completed before these independent diagnostics.
            verified[arm] = dict(seeds=screens, zero_cross_account_hedging=False, delay_base=None,
                                 delay_symmetric={}, evaluation={}, solvency_all_ok=False)
    return verified


def _verify_arm(grid_u, grid_n, strategy_fn, pdict, arm, screens, *, mode, eval_mode, warmup_end_date,
                B, horizon, bootstrap_stride, split, cutoff, allow_partial_exposure=False):
    inst = load_instrument("MNQ")
    causality = {
        "unadj": lucid_bridge.verify_causality_suite(grid_u, inst, strategy_fn, pdict),
        "nt": lucid_bridge.verify_causality_suite(grid_n, inst, strategy_fn, pdict),
    }

    seed = next(iter(screens))
    hedging_ok = True
    delay_screen = None
    preserved_counts = {label: 0 for label in _FEEDS}
    try:
        delay_screen = _screen_dev_train(
            grid_u, grid_n, strategy_fn, {"cand": pdict}, delay=True, cutoff=cutoff,
            mode=mode, eval_mode=eval_mode, split=split, warmup_end_date=warmup_end_date,
            scenarios=("base",), blocks=(21,), B=B, seed=seed,
            horizon=horizon, bootstrap_stride=bootstrap_stride,
        )
        preserved_counts = {
            label: feed["preserved_incumbent_entries"].get("cand", 0)
            for label, feed in delay_screen["feeds"].items()
        }
    except fleet_sim.OpposingExposureError:
        if not allow_partial_exposure:
            raise
        hedging_ok = False
    ruin_violations: list[dict[str, Any]] = []

    def check_ruin(s, feed, scenario, block, cell):
        if not cell["ruin_ok"]:
            ruin_violations.append({"seed": s, "feed": feed, "scenario": scenario, "L": block, **cell})

    if delay_screen is not None:
        for label, feed in delay_screen["feeds"].items():
            check_ruin(seed, label, "delay_base", 21, feed["arms"]["cand"]["base"][21])
    for s, screen in screens.items():
        for label, feed in screen["feeds"].items():
            for scenario, per_L in feed["arms"][arm].items():
                for block, cell in per_L.items():
                    check_ruin(s, label, scenario, block, cell)

    halves_out: dict[str, dict[str, Any]] = {}
    delay_symmetric: dict[str, dict[str, Any]] = {}
    annual = {}
    evaluation = {}
    sc_base = lucid_bridge.SCENARIOS["base"]
    pol_base = lucid_bridge.lucid_phase1_policy(eval_fee=sc_base["eval_fee"], real_rt_fee=sc_base["rt_fee"])
    for label, grid in (("unadj", grid_u), ("nt", grid_n)):
        A = signals.compute_yardstick(grid)
        incumbent = lucid_bridge.build_phase1_tape(grid, A, None, mode="incumbent")
        tape, _ = lucid_bridge.build_challenger_tape(grid, A, strategy_fn, pdict, mode=mode, instrument=inst)

        def price_pair(stock_tape, candidate_tape):
            settings = dict(strategy_fn=strategy_fn, warmup_end_date=warmup_end_date)
            stock = lucid_bridge.price_roles(grid, A, stock_tape, None, sc_base, pol_base,
                                             eval_mode="stock", **settings)
            candidate = lucid_bridge.price_roles(grid, A, stock_tape, candidate_tape, sc_base, pol_base,
                                                 eval_mode="same", **settings)
            return stock, lucid_bridge._priced_roles(eval_mode, stock, candidate), candidate

        stock, challenger, candidate = price_pair(incumbent, tape)
        if cutoff == data.PASS1_CUTOFF[0] and B == _B:
            sessions = lucid_bridge._chronological_paths(grid, *DEV_SPLITS["2020-2021"], max_starts=1)
            if len(sessions):
                evaluation[label] = fleet_sim.evaluation_diagnostics(sessions[0], A, *challenger)
        if delay_screen is not None and preserved_counts[label] > 0:
            window = delay_screen["feeds"][label]["window"]
            base = _get_baseline(grid, window, warmup_end_date, ("base",), (21,), B, seed, horizon, bootstrap_stride)
            yrs = base["years_by_L"][21]
            inc_del, c_del, _ = price_pair(*(private_exam.shift_tape_entry_delay(t, len(grid.days))
                                             for t in (incumbent, tape)))
            try:
                i_del_cash, i_del_row = lucid_bridge._simulate_fleet_matrix(yrs, A, *inc_del)
                c_del_cash, c_del_row = lucid_bridge._simulate_fleet_matrix(yrs, A, *c_del)
            except fleet_sim.OpposingExposureError:
                if not allow_partial_exposure:
                    raise
                hedging_ok = False
            else:
                delay_symmetric[label] = {
                    "preserved_incumbent_entries": preserved_counts[label],
                    **_comparison(c_del_cash, c_del_row, i_del_cash, i_del_row, "delay_symmetric"),
                }
                check_ruin(seed, label, "delay_symmetric", 21, delay_symmetric[label])
        priced = _one_micro_from_tape(grid, inst, candidate)
        inc = _one_micro_from_tape(grid, inst, stock)
        inc_series = inc["daily_trades"] > 0, inc["daily_r"]
        annual[label] = {}
        for year in sorted({date[:4] for date in grid.dates if date >= "2020-01-01"}):
            start, end = year + "-01-01", year + "-12-31"
            try:
                cash = private_exam._chronological_cash(grid, A, *challenger, start, end, max_starts=1)
            except fleet_sim.OpposingExposureError:
                if not allow_partial_exposure:
                    raise
                hedging_ok = False
                cash = float("nan")
            micro = _summarize_one_micro(grid, priced, start, end, inc_series)
            annual[label][year] = {
                "cash": cash if math.isfinite(cash) else None, "survived": bool(math.isfinite(cash) and cash > 0), **{
                    key: micro[key] if math.isfinite(micro[key]) else None
                    for key in ("trades", "mean_r", "profit_factor", "max_dd_r", "active_day_overlap_with_incumbent",
                                "daily_r_corr_with_incumbent")
                },
            }
        halves_out[label] = {}
        for h_name in ("2020-2021", "2022-2023"):
            s_d, e_d = DEV_SPLITS[h_name]
            if s_d > cutoff:
                continue
            e_d = min(e_d, cutoff)
            try:
                halves_out[label][h_name] = lucid_bridge._paired_chronological(
                    grid, A, challenger, stock, s_d, e_d, rolling=True,
                )
            except fleet_sim.OpposingExposureError:
                if not allow_partial_exposure:
                    raise
                hedging_ok = False

    return {
        "causality": causality,
        "zero_cross_account_hedging": hedging_ok,
        "delay_base": delay_screen,
        "delay_symmetric": delay_symmetric,
        "halves_21start": halves_out,
        "preserved_counts": preserved_counts,
        "annual": annual,
        "evaluation": evaluation,
        "seeds": screens,
        "ruin_violations": ruin_violations,
        "solvency_all_ok": hedging_ok and len(ruin_violations) == 0,
    }


def _check_family(family, mode, eval_mode):
    if not isinstance(family, str) or not family.strip():
        raise ValueError("Expected a nonempty hypothesis family")
    family = registry.discovery_family(family)
    if family != registry.MNQ_FAMILY and (mode != "standalone" or eval_mode != "same"):
        raise ValueError("An incumbent descendant cannot claim an independent trial family")
    return family


def _validate_design(design: dict, module) -> None:
    grid, arms = design["param_grid"], design["arms"]
    settings = design["settings"]
    _check_family(settings.get("hypothesis_family", registry.MNQ_FAMILY), module.MODE, module.EVAL_MODE)
    execution = lucid_bridge.execution_config(getattr(module, "generate_events", None))
    if (set(settings) - {"hypothesis_family", "eval_risk_scale_bps"}
            or fleet_sim.eval_scale_bps(settings.get("eval_risk_scale_bps")) != execution.get("eval_risk_scale_bps", 0)
            or design["kill_rule"] != "all_dev_gates"
            or design["mode"] not in ("standalone", "composite")
            or design["eval_mode"] not in lucid_bridge.VALID_EVAL_MODES
            or (module.MODE, module.EVAL_MODE) != (design["mode"], design["eval_mode"])
            or registry.params_digest(module.PARAM_GRID) != registry.params_digest(grid)):
        raise ValueError("Frozen strategy exports or evaluation settings changed")
    if (not 1 <= len(grid) <= 4 or not 1 <= len(arms) <= 3 or len(set(arms)) != len(arms)
            or not set(arms).issubset(grid) or set(grid).intersection(lucid_bridge.RESERVED_BASELINE_ARMS)):
        raise ValueError("Invalid development or frozen arms")
    keys = set().union(*grid.values())
    if len(keys) > 2 or any(
        set(params) != keys or any(type(v) not in (int, float) or not math.isfinite(v) for v in params.values())
        for params in grid.values()
    ):
        raise ValueError("Use at most two numeric free parameters, common to all arms")


def _shift_clock(grid: data.BarGrid, shift: int) -> data.BarGrid:
    arrays = {}
    for key in ("O", "H", "L", "C", "V"):
        source = getattr(grid, key)
        result = np.full_like(source, np.nan)
        # VBreak2 needs the actual opening observation. Shift only later bars, without duplicating the open.
        result[:, 1] = source[:, 1]
        if shift == 1:
            result[:, 3:] = source[:, 2:-1]
        else:
            result[:, 2:-1] = source[:, 3:]
        result[np.arange(source.shape[1]) > grid.session_end[:, None]] = np.nan
        arrays[key] = result
    return replace(grid, **arrays)


def _check_starts(grids, splits) -> None:
    for grid in grids:
        for split in splits:
            start, end = DEV_SPLITS[split]
            if sum(start <= day <= end for day in grid.dates) < 4 * 21:
                raise ValueError(f"Insufficient sessions for 21 chronological starts in {split}")


def _nq_durability(nq, strategy_fn, params):
    if nq is None:
        return None
    # These closes are inferred from the last observed print. Only the price replay
    # may see them, never the decision callback.
    decisions = replace(nq, is_shortened=np.zeros_like(nq.is_shortened),
                        session_end=np.full_like(nq.session_end, data.LAST_M))
    events = optimizer.normalize_generic_events(
        lucid_bridge._call_strategy(strategy_fn, decisions, params, load_instrument("MNQ"))
    )
    if not len(events):
        return None
    ends = nq.session_end[events[:, 0]]
    tradable = events[:, 1] < ends
    events = events[tradable]
    events[:, 6] = np.minimum(events[:, 6], ends[tradable])
    report = one_micro_report(nq, events, start_date="2011-01-01", end_date="2018-12-31",
                              rescaled_yard_pts=195.0, include_incumbent_overlap=False)
    return {k: report[k] for k in ("trades", "r_per_year", "positive_years", "total_years")}


def _scout_failure(scout):
    if not scout["zero_cross_account_hedging"]:
        return "failed_hedging"
    for feed in scout["feeds"].values():
        if not (feed["chronological_cash"] > 0 and feed["chronological_delta"] > 0):
            return "failed_chronology"
        if any(cell["p_ruin"] != 0 for cell in feed["base"].values()):
            return "failed_base_ruin"
        if any(not cell["delta"] >= _SCOUT_GAIN for cell in feed["base"].values()):
            return "failed_base_ev"
    return None


def _scout(grids, strategy_fn, param_grid, *, mode, eval_mode, nq_grid):
    _check_starts(grids, ("2020-2021",))
    if nq_grid is not None:
        nq_grid = _bounded_grid(nq_grid, context._PRE2019_LIMIT[0])
    instrument = load_instrument("MNQ")
    probes = {
        arm: {label: lucid_bridge.verify_causality_suite(g, instrument, strategy_fn, params)
              for label, g in zip(_FEEDS, grids)}
        for arm, params in param_grid.items()
    }
    if any(min(p["perturbation_probes"], p["nan_truncated_probes"]) < 5
           for arm in probes.values() for p in arm.values()):
        raise ValueError("Incomplete Pass-1 causality probes")

    opposing = set()

    def screen(pair, **kwargs):
        return _screen_dev_train(*pair, strategy_fn, param_grid, mode=mode, eval_mode=eval_mode, opposing=opposing,
                                 pass1_only=True, split="2020-2021", B=_SCOUT_B, **kwargs)["feeds"]

    base = screen(grids, scenarios=("base", "list_223"), chronological=True, check_exposure=True)
    delay = screen(grids, blocks=(21,), delay=True)
    clocks = {str(s): screen(tuple(_shift_clock(g, s) for g in grids), blocks=(), chronological=True)
              for s in (-1, 1)}
    results = {}
    for arm, params in param_grid.items():
        scout = {
            "B": _SCOUT_B, "min_gain": _SCOUT_GAIN, "selection_family": sorted(param_grid),
            "causality": probes[arm], "zero_cross_account_hedging": arm not in opposing,
        }
        adjusted = {label: {str(L): base[label]["romano_wolf_base"].get(L, {}).get(arm) for L in stats.BLOCKS}
                    for label in _FEEDS}
        if arm in opposing:
            scout["promote_to_full"] = False
            results[arm] = dict(scout=scout, failure="failed_hedging", romano_wolf_base=adjusted)
            continue
        feeds = {label: base[label]["arms"][arm] for label in _FEEDS}
        scout.update(nq=_nq_durability(nq_grid, strategy_fn, params), feeds=feeds,
                     delay={label: delay[label]["arms"][arm]["base"][21] for label in _FEEDS})
        failure = _scout_failure(scout)
        scout["promote_to_full"] = failure is None
        results[arm] = {
            "scout": scout, "failure": failure,
            "chronological_delta": {label: feeds[label]["chronological_delta"] for label in _FEEDS},
            "romano_wolf_base": adjusted,
            "clock_shift": {key: {label: clock[label]["arms"][arm]["chronological_delta"] for label in _FEEDS}
                            for key, clock in clocks.items()},
        }
    return results


@_discovery_only
def scout_pass1(grid_u, grid_n, strategy_fn, param_grid, *, pack_dir, mode="standalone", eval_mode="same",
                hypothesis_family=registry.MNQ_FAMILY, nq_grid=None):
    """Register the entire tested grid before any callbacks. Promotion only permits full screening."""
    hypothesis_family = _check_family(hypothesis_family, mode, eval_mode)
    pack = Path(pack_dir)
    worker = os.environ.get("HARNESS_WORKER_PACK")
    if worker and pack.resolve() != (data.ROOT / "packs" / worker).resolve():
        raise PermissionError("Use the assigned worker pack for the trial ledger")
    if (worker and hypothesis_family != registry.MNQ_FAMILY
            and hypothesis_family != registry.normalize_family(os.environ.get("HARNESS_MECHANISM_FAMILY"))):
        raise ValueError("Independent trial family must match its standalone claim")
    with context.development_only(pass1_only=True):
        grids = tuple(_bounded_grid(g, data.PASS1_CUTOFF[0]) for g in (grid_u, grid_n))
        if (nq_grid is None and os.environ.get("HARNESS_DEV_TRAIN") == "1"
                and (context.context_root() / context._PRE2019_FILE).is_file()):
            nq_grid = context.load_pre2019_nq_grid()
        if nq_grid is not None:
            nq_grid = _bounded_grid(nq_grid, context._PRE2019_LIMIT[0])
        inputs = grids if nq_grid is None else (*grids, nq_grid)
        dataset_id = registry.params_digest([_grid_fingerprint(g) for g in inputs])
        with _trial_batch(pack, param_grid, dataset_id, optimizer.resolve_code_version(),
                          family=hypothesis_family) as outcomes:
            execution = lucid_bridge.execution_config(strategy_fn)
            identity = dict(mode=mode, eval_mode=eval_mode, execution_config=execution,
                            hypothesis_family=hypothesis_family)
            if (pack / "strategy.py").is_file():
                identity["strategy_sha256"] = phase1_frontier._sha(pack / "strategy.py")
            _check_scout_identity(pack, identity)
            results = _scout(grids, strategy_fn, param_grid, mode=mode, eval_mode=eval_mode, nq_grid=nq_grid)
            for arm, metrics in results.items():
                metrics["design"] = identity
                outcomes[arm] = metrics, metrics["scout"]["promote_to_full"]
    return results


def pass1_summary(cells):
    """Summarize exactly the 84 paired historical measurements. Delays are a separate experiment."""
    expected = {(feed, scenario, block, seed) for feed in _FEEDS for scenario in MANDATORY_STRESSES
                for block in stats.BLOCKS for seed in _SEEDS}
    for row in cells:
        key = row["feed"], row["scenario"], row["block"], row["seed"]
        if (key not in expected or type(row["delta"]) not in (int, float) or not math.isfinite(row["delta"])
                or type(row["paths"]) is not int or row["paths"] <= 0
                or any(type(row[k]) is not int or not 0 <= row[k] <= row["paths"]
                       for k in ("cand_ruins", "stock_ruins"))):
            raise ValueError("Invalid or repeated historical Pass-1 cell")
        expected.remove(key)
    if expected:
        raise ValueError("Incomplete historical Pass-1 cells")
    base = [r for r in cells if r["scenario"] == "base"]
    base_ruins = sum(r["cand_ruins"] > 0 for r in base)
    excess = sum(r["cand_ruins"] > r["stock_ruins"] for r in cells)
    gain = {label: math.fsum(r["delta"] for r in base if r["feed"] == label) / (len(base) // len(_FEEDS))
            for label in _FEEDS}
    return dict(base_gain=math.fsum(r["delta"] for r in base) / len(base), base_ruins=base_ruins,
                excess_cells=excess, near_miss=not base_ruins and min(gain.values()) >= _SCOUT_GAIN and 1 <= excess <= 12)


def _full_pass1(result, arm):
    def row(feed, scenario, block, seed, cell):
        return dict(feed=feed, scenario=scenario, block=block, seed=seed,
                    **{k: cell[k] for k in ("cand_ruins", "stock_ruins", "paths", "delta")})

    cells, delays, adjustment = [], [], {}
    for seed, screen in result["seeds"].items():
        adjustment[str(seed)] = {}
        for label, feed in screen["feeds"].items():
            if screen["B"] != _B or tuple(feed["window"]) != stats.DEV_PLATEAU_WINDOW:
                raise ValueError("Expected fixed Pass-1 windows and resampling")
            adjustment[str(seed)][label] = feed["romano_wolf_base"]
            for name, blocks in feed["arms"][arm].items():
                for block, cell in blocks.items():
                    cells.append(row(label, name, block, seed, cell))
    if result["delay_base"] is None:
        delays = None
    else:
        for label in _FEEDS:
            ordinary = result["delay_base"]["feeds"][label]["arms"]["cand"]["base"][21]
            for name, cell in (("delay_base", ordinary), ("delay_symmetric", result["delay_symmetric"].get(label))):
                if cell is not None:
                    delays.append(dict(row(label, name, 21, _SEEDS[0], cell), passed=_cell_ok(cell, name)))
    return dict(cells=cells, **pass1_summary(cells), delay=delays, romano_wolf_base=adjustment,
                evaluation=result["evaluation"], solvent=result["solvency_all_ok"])


def _full_failure(full, metrics, params):
    if full["base_ruins"]:
        return "failed_base_ruin"
    if full["excess_cells"]:
        return "failed_stress_ruin"
    if any(not row["passed"] for row in full["delay"]):
        return "failed_delay"
    if not full["solvent"]:
        return "failed_stress_ruin"
    if any(not value > 0 for shift in metrics["clock_shift"].values() for value in shift.values()):
        return "failed_clock_invariance"
    if not stats.dev_plateau_ok(params, metrics["neighbors"], require_positive_stock=True):
        return "failed_plateau"
    return None


def _evaluation_summary(observations):
    if observations is None:
        return None
    rooms = observations["fresh_stop_rooms"]
    resolved = observations["eval_passes"] + observations["eval_fails"]
    return {
        "fresh_stops": len(rooms),
        "room_below_300_rate": sum(room < 300 for room in rooms) / len(rooms) if rooms else None,
        "median_room": float(np.median(rooms)) if rooms else None,
        "resolved": resolved, "pass_rate": observations["eval_passes"] / resolved if resolved else None,
        "failure_streaks": observations["failure_streaks"] if resolved else None,
    }


def near_miss_autopsy(pack_dir, metrics):
    """Write the complete first-pass batch together so one near miss cannot replace its siblings."""
    if not _pass1():
        raise PermissionError("Autopsy requires Pass 1 isolation")
    arms = {}
    for arm, entry in metrics.items():
        full = entry.get("full")
        if not full or not pass1_summary(full["cells"])["near_miss"]:
            continue
        failed = [r for r in full["cells"] if r["cand_ruins"] > r["stock_ruins"]]
        scenarios = {r["scenario"] for r in failed}
        query = ("futures slippage stop orders liquidity" if any(s.startswith("track2") for s in scenarios)
                 else "futures drawdown clustered losses position sizing")
        arms[arm] = {
            "failed_cells": failed, "historical_count": len(full["cells"]), "base_count": 12,
            "failure": entry["failure"], "delay": full["delay"], "delay_count": len(full["delay"] or []),
            "evaluation": {k: _evaluation_summary(full["evaluation"].get(k)) for k in _FEEDS},
            "clock_shift": entry["clock_shift"], "plateau": entry["neighbors"],
            "paper_query": f'python3 -B scripts/query_papers_ro.py --db "$HARNESS_STATE/inputs/academic_pre2022.db" '
                           f'query --query "{query}"',
        }
    if arms:
        report = dict(schema="near-miss-autopsy/v1", claim_id=os.environ["HARNESS_CLAIM_ID"], arms=arms)
        path = Path(pack_dir) / "reports/NEAR_MISS_AUTOPSY.json"
        with path.open("x", encoding="utf-8") as stream:
            json.dump(report, stream, sort_keys=True, allow_nan=False)
            stream.write("\n")
    return arms


def _screen_pass1_chronological(grid_u, grid_n, strategy_fn, param_grid, *, mode, eval_mode,
                                verify_promotions=False, nq_grid=None) -> dict:
    """Assess perturbations only on first-pass bars. No perturbed design opens validation."""
    with context.development_only(pass1_only=True):
        grids = tuple(_bounded_grid(g, data.PASS1_CUTOFF[0]) for g in (grid_u, grid_n))
        results = _scout(grids, strategy_fn, param_grid, mode=mode, eval_mode=eval_mode, nq_grid=nq_grid)
        promoted = {arm for arm in results if results[arm]["scout"]["promote_to_full"]}
        verified = {}
        opposing = {arm for arm, entry in results.items() if entry["failure"] == "failed_hedging"}
        if verify_promotions and promoted:
            verified = _verify_grid(*grids, strategy_fn, param_grid, mode=mode, eval_mode=eval_mode,
                                    B=_B, cutoff=data.PASS1_CUTOFF[0], full_arms=promoted, opposing=opposing)
        for arm, params in param_grid.items():
            entry = results[arm]
            if arm in opposing and arm not in verified:
                entry.update(full=None, failure="failed_hedging")
                continue
            if verify_promotions and arm not in promoted:
                entry["full"] = None
                continue
            if verify_promotions:
                entry["full"] = _full_pass1(verified[arm], arm)
            neighbors = stats.dev_plateau_neighbors(params)
            try:
                nearby = _screen_dev_train(
                    *grids, strategy_fn, neighbors, mode=mode, eval_mode=eval_mode, pass1_only=True,
                    split="2020-2021", blocks=(), chronological=True,
                )["feeds"] if neighbors else {}
            except fleet_sim.OpposingExposureError:
                entry.update(neighbors=None, failure="failed_hedging")
                continue
            entry["neighbors"] = [
                {"perturbation": key, "params": settings, "feeds": {
                    label: {"window": list(nearby[label]["window"]),
                            "stock": nearby[label]["arms"][key]["chronological_delta"],
                            "no_trade": nearby[label]["arms"][key]["chronological_cash"]}
                    for label in _FEEDS
                }} for key, settings in neighbors.items()
            ]
            if arm in opposing:
                entry["failure"] = "failed_hedging"
            elif verify_promotions:
                entry["failure"] = _full_failure(entry["full"], entry, params)
        return results


screen_pass1_chronological = _host_screen(_screen_pass1_chronological)


def _first_pass(module, grid, digest, inputs):
    nq = context.load_pre2019_nq_grid() if context._PRE2019_FILE in inputs.get("context", {}) else None
    results = _screen_pass1_chronological(*_train_grids(), module.generate_events, grid,
                                          mode=module.MODE, eval_mode=module.EVAL_MODE,
                                          verify_promotions=True, nq_grid=nq)
    for arm, metrics in results.items():
        metrics["inputs"] = inputs
        metrics["design"] = stats.dev_plateau_design(
            arm, grid[arm], strategy_sha256=digest, mode=module.MODE, eval_mode=module.EVAL_MODE,
            execution_config=lucid_bridge.execution_config(module.generate_events),
        )
    return results


def _pass1_ok(metrics, params) -> bool:
    def gains(row):
        return all(math.isfinite(row[label]) and row[label] > 0 for label in _FEEDS)

    return (
        metrics.get("failure") != "failed_hedging"
        and ("full" not in metrics or metrics["full"] is not None and metrics["failure"] is None)
        and gains(metrics["chronological_delta"])
        and all(gains(metrics["clock_shift"][str(shift)]) for shift in (-1, 1))
        and stats.dev_plateau_ok(params, metrics["neighbors"], require_positive_stock=True)
        and all(0 < metrics["romano_wolf_base"][label][str(L)] <= 1 for label in _FEEDS for L in stats.BLOCKS)
    )


def _verified_inputs() -> tuple[dict, str]:
    bars = datasets.verified_train_hashes()
    layers = datasets.verified_context_hashes(dev_train=True)
    return {"bars": bars, "context": layers}, registry.params_digest([bars, layers])


def _train_grids():
    return data.load_unadj_train(), data.load_nt_backadj_train()


@contextmanager
def _trial_batch(pack, params, dataset_id, revision, *, family=registry.MNQ_FAMILY):
    if not params or not isinstance(family, str) or not family.strip():
        raise ValueError("A nonempty selection family is required")
    claim = os.environ["HARNESS_CLAIM_ID"]
    if not claim.strip():
        raise ValueError("A scored claim is required")
    rows = phase1_frontier._ledger(pack)
    if phase1_frontier._snapshot(rows)["open"]:
        raise ValueError("Reconcile open trials before scoring")
    if _pass1():
        for row in rows:
            if row["status"] == "PRE_REGISTERED":
                arm = row["hypothesis_id"]
                if arm not in params or registry.params_digest(row["params"]) != registry.params_digest(params[arm]):
                    raise ValueError("Pass 1 must include every attempted arm and its exact parameters")
    ledger = stats.TrialLedger(pack / "ledger/trials.jsonl")
    prior = registry.PRIOR_MNQ_TRIALS if registry.discovery_family(family) == registry.MNQ_FAMILY else {}
    genesis = ledger.seed_prior_trials(prior_trials=prior)
    registry.check_prior_trials(family, genesis["n_trials"])
    trials = {}
    outcomes = {}
    try:
        for arm, values in params.items():
            trials[arm] = ledger.preregister(claim, arm, values, dataset_id, revision)
        yield outcomes
    finally:
        for arm, tid in trials.items():
            if arm in outcomes:
                metrics, passed = outcomes[arm]
                ledger.complete(tid, metrics, "PASS" if passed else "FAIL")
            else:
                ledger.complete(tid, {}, "FAILED", status="FAILED")


def _check_scout_identity(pack, identity):
    for row in phase1_frontier._ledger(pack):
        metrics = row.get("metrics", {})
        if "scout" in metrics:
            for key, value in metrics["design"].items():
                if key in identity and identity[key] != value:
                    raise ValueError(f"Scout {key} changed within the selection family")


def _screen_request(pack: Path) -> None:
    if not _pass1():
        raise PermissionError("Screening requires Pass 1 isolation")
    request = json.loads((pack / "reports/FREEZE.json").read_bytes())
    digest = hashlib.sha256((pack / "strategy.py").read_bytes()).hexdigest()
    with context.development_only(pass1_only=True):
        inputs, dataset_id = _verified_inputs()
        grid = request["param_grid"]
        family = registry.discovery_family(request["settings"].get("hypothesis_family", registry.MNQ_FAMILY))
        with _trial_batch(pack, grid, dataset_id, optimizer.resolve_code_version(), family=family) as outcomes:
            module = private_exam.load_strategy_bytes(pack, digest)
            _validate_design(request, module)
            _check_scout_identity(pack, dict(strategy_sha256=digest, mode=module.MODE, eval_mode=module.EVAL_MODE,
                                             hypothesis_family=family,
                                             execution_config=lucid_bridge.execution_config(module.generate_events)))
            metrics = _first_pass(module, grid, digest, inputs)
            outcomes.update({a: (metrics[a], _pass1_ok(metrics[a], grid[a])) for a in grid})
        near_miss_autopsy(pack, metrics)
        if not all(outcomes[arm][1] for arm in request["arms"]):
            raise DevelopmentRejected("First-pass chronological or stability gate failed")
    evidence = {**request, "strategy_sha256": digest,
                "pass1": {a: metrics[a]["chronological_delta"] for a in request["arms"]}}
    (pack / "reports/PASS1.json").write_text(json.dumps(evidence, allow_nan=False) + "\n", encoding="utf-8")


def _worked_trades() -> dict:
    """One tick each way except passive targets. Stops fill through gaps and win ambiguous bars."""
    tick = load_instrument("MNQ").tick_size
    O = np.full((6, 5), 5000.0)
    H, L, C = O + tick, O - tick, O.copy()
    H[0, 2] = H[3, 2] = 5004.5
    L[1, 2] = L[3, 2] = 4998.0
    O[2, 3] = L[2, 3] = 4997.0
    C[4, 4] = H[4, 4] = 5001.0
    C[5, 3] = L[5, 3] = 4999.0
    events = np.array([(d, 1, 1, 1, 8, 16, 4 if d != 5 else 0) for d in range(6)])
    actual = optimizer.simulate_generic_trades(
        O, H, L, C, np.array([4, 4, 4, 4, 4, 3]), events, tick, 1, np.zeros((6, 2)), False, True, False,
    )
    expected = {"target": 4.0, "stop": -2.25, "gap": -3.50, "both": -2.25, "timed": 0.50, "half_day": -1.50}
    if (not np.array_equal(actual[:, 4], list(expected.values()))
            or not np.array_equal(actual[:, 5], [2, 1, 1, 1, 3, 4]) or actual[3, 7] != 1):
        raise ValueError("Worked trade mismatch")
    return expected


def _reject_lookahead(grid, strategy_fn, params) -> bool:
    inst = load_instrument("MNQ")
    events = lucid_bridge._causal_decisions(grid, inst, strategy_fn, params)
    if not len(events):
        raise ValueError("Cannot verify causality without events")
    day, minute = map(int, events[0, :2])

    def peek(g, instrument, settings):
        raw = optimizer.normalize_generic_events(strategy_fn(g, instrument, settings)).copy()
        if not len(raw):
            raw = np.array([[day, minute, 1, 1, 8, 16, minute + 1]])
        if not np.isfinite(g.C[day, minute + 1:]).any() and not np.isfinite(g.C[day + 1:]).any():
            raw[0, 4] += 1
        return raw

    try:
        lucid_bridge.assert_truncated_future_causal(grid, inst, peek, params, probe_day=day, probe_m=minute)
    except AssertionError:
        return True
    raise ValueError("Look-ahead negative control passed")


def _cell_ok(cell: dict, scenario: str) -> bool:
    return (
        cell["ruin_ok"] is True and _solvent(cell, scenario)
        and cell["mean"] > 0 and cell["delta"] == cell["mean"] - cell["incumbent_mean"]
        and cell["delta"] >= 0 and 0 < cell["p"] <= 1
        and (scenario != "base" or (cell["delta"] >= 1500 and cell["p"] <= 0.04))
        and (not scenario.startswith("delay_") or cell["delta"] > 0)
    )


def _pricing_ok(screens, arm, scenarios):
    return all(
        _cell_ok(screens[seed]["feeds"][feed]["arms"][arm][scenario][L], scenario)
        for seed in _SEEDS for feed in _FEEDS for scenario in scenarios for L in stats.BLOCKS
    )


def _historical_ok(result, arm) -> bool:
    if (result["solvency_all_ok"] is not True or result["ruin_violations"]
            or result["zero_cross_account_hedging"] is not True):
        return False
    if any(result["seeds"][s]["feeds"][f]["arms"][arm]["base"][L]["p_ruin"] != 0
           for s in _SEEDS for f in _FEEDS for L in stats.BLOCKS):
        return False
    for feed in _FEEDS:
        if not _cell_ok(result["delay_base"]["feeds"][feed]["arms"]["cand"]["base"][21], "delay_base"):
            return False
        if result["preserved_counts"][feed] and not _cell_ok(result["delay_symmetric"][feed], "delay_symmetric"):
            return False
        probes = result["causality"][feed]
        if min(probes["perturbation_probes"], probes["nan_truncated_probes"]) < 5:
            return False
        for half in ("2020-2021", "2022-2023"):
            cash = result["halves_21start"][feed][half]
            if not (cash["cand"] > 0 and cash["delta"] > 0):
                return False
    return _pricing_ok(result["seeds"], arm, MANDATORY_STRESSES)


def _selection(frozen, module, grid):
    grids = _train_grids()
    _check_starts(grids, ("2020-2021", "2022-2023"))
    strategy = module.generate_events
    worked = _worked_trades()
    results = _verify_grid(*grids, strategy, grid, mode=frozen["mode"], eval_mode=frozen["eval_mode"], B=_B)
    outcomes, chosen = {}, {}
    for arm, result in results.items():
        result["lookahead_rejected"] = {k: _reject_lookahead(g, strategy, grid[arm]) for k, g in zip(_FEEDS, grids)}
        passed = result["passed"] = _historical_ok(result, arm)
        outcomes[arm] = ({"evidence_sha256": registry.params_digest(result), **frozen["settings"]}, passed)
        if passed and len(chosen) < 2:
            chosen[arm] = grid[arm]
        screens = result.pop("seeds")
    return {
        "seeds": screens, "worked_trades": worked, "selection": results,
        "param_grid": chosen, "solvency_all_ok": all(results[a]["solvency_all_ok"] for a in (chosen or results)),
    }, outcomes


def _binding(pack, frozen, revision, inputs, opening):
    rows = phase1_frontier._ledger(pack)
    ledger = phase1_frontier._snapshot(rows)
    start = rows if opening else rows[:-2 * len(frozen["arms"])]
    registry.check_prior_trials(frozen["settings"].get("hypothesis_family", registry.MNQ_FAMILY), ledger["prior_trials"])
    if (ledger["open"] or not start or start[-1]["entry_hash"] != frozen["trial_head"]
            or frozen["revision"] != revision):
        raise ValueError("Invalid frozen development trial history or outstanding trials")
    grid = frozen["param_grid"]
    batch = phase1_frontier.batch_evidence(start, frozen["claim_id"], grid, frozen["pass1_data"], revision)
    first = {arm: evidence for arm, (evidence, _) in batch.items()}
    for arm in frozen["arms"]:
        if (not batch[arm][1] or not _pass1_ok(first[arm], grid[arm])
                or first[arm]["chronological_delta"] != frozen["pass1"][arm]):
            raise ValueError("Invalid first-pass selection evidence")
    return {
        "schema": "dev-admission/v1", "pack": pack.name, "code_version": revision,
        "freeze_sha256": hashlib.sha256((pack / _FREEZE).read_bytes()).hexdigest(),
        **{k: frozen[k] for k in ("claim_id", "mechanism", "strategy_sha256", "arms", "mode", "eval_mode",
                                 "kill_rule", "pass1_data", "trial_head", "trial_count")},
        "settings": {"B": _B, "seeds": _SEEDS, "blocks": stats.BLOCKS, "horizon": stats.HORIZON,
                     "bootstrap_stride": 21, "warmup_end_date": "2019-12-31", "scenarios": MANDATORY_STRESSES,
                     "clock_shift": [-1, 1], "neighbor_pct": 15, "pass1_B": _B, "scout_B": _SCOUT_B,
                     "scout_gain": _SCOUT_GAIN, "chronological_starts": 21, **frozen["settings"]},
        "tested_param_grid": grid, "pass1": first, "dataset_hashes": inputs,
    }


def _accounting(pack, frozen, dataset_id, revision, outcomes):
    rows = phase1_frontier._ledger(pack)
    ledger = phase1_frontier._snapshot(rows)
    params = {arm: frozen["param_grid"][arm] for arm in frozen["arms"]}
    if (ledger["open"] or ledger["terminal"] != frozen["trial_count"] + len(params)
            or phase1_frontier.batch_evidence(rows, frozen["claim_id"], params, dataset_id, revision) != outcomes):
        raise ValueError("Missing or inconsistent validation trial evidence")
    trials = [row for row in rows if row["status"] == "PRE_REGISTERED"]
    return {
        **ledger,
        "hypotheses": len({r["hypothesis_id"] for r in trials}),
        "distinct_params": len({registry.params_digest(r["params"]) for r in trials}),
    }


def _canonical(value):
    return json.loads(json.dumps(value, allow_nan=False))


def _admission(pack, module, binding, result, ledger):
    selected = result["param_grid"]
    receipt = _canonical({
        **binding, **result, "ledger": ledger,
        "execution_config": lucid_bridge.execution_config(module.generate_events),
        "zero_cross_account_hedging": bool(selected) and all(
            result["selection"][a]["zero_cross_account_hedging"] is True for a in selected
        ),
    })
    receipt["plateau_evidence"] = stats.dev_plateau_evidence(pack, receipt) if len(selected) == 1 else {}
    return receipt


class DevelopmentRejected(ValueError):
    """Screening or validation completed its trials without qualifying for the next stage."""


def build_dev_admission_receipt(pack_dir: str | Path) -> dict:
    """Run exactly the consumed freeze. A failed screen closes its trials but earns no receipt."""
    pack = Path(pack_dir)
    if (os.environ.get("HARNESS_DEV_TRAIN") != "1" or _pass1()
            or os.environ.get("HARNESS_FROZEN_VALIDATION_MANIFEST") != str(pack / _FREEZE)):
        raise PermissionError("Frozen validation sandbox required")
    frozen = phase1_frontier.verify_freeze(pack, opening=True)
    if frozen["claim_id"] != os.environ.get("HARNESS_CLAIM_ID"):
        raise ValueError("Incorrect frozen validation claim")
    target = pack / _RECEIPT
    if target.is_symlink() or not target.is_file() or target.stat().st_size or target.stat().st_nlink != 1:
        raise ValueError("Expected empty, dedicated receipt destination")
    revision = optimizer.resolve_code_version()
    with context.development_only():
        inputs, dataset_id = _verified_inputs()
        binding = _binding(pack, frozen, revision, inputs, True)
        params = {a: frozen["param_grid"][a] for a in frozen["arms"]}
        family = frozen["settings"].get("hypothesis_family", registry.MNQ_FAMILY)
        with _trial_batch(pack, params, dataset_id, revision, family=family) as outcomes:
            module = private_exam.load_strategy_bytes(pack, frozen["strategy_sha256"])
            _validate_design(frozen, module)
            result, trials = _selection(frozen, module, params)
            outcomes.update(trials)
    ledger = _accounting(pack, frozen, dataset_id, revision, outcomes)
    receipt = _admission(pack, module, binding, result, ledger)
    if not receipt["param_grid"] or receipt["solvency_all_ok"] is not True:
        (pack / "reports/DEV_REJECTED.json").write_text(json.dumps(receipt) + "\n", encoding="utf-8")
        raise DevelopmentRejected("No frozen arm passed development admission. See reports/DEV_REJECTED.json")
    target.write_text(json.dumps(receipt, sort_keys=True) + "\n", encoding="utf-8")
    return receipt


def verify_dev_admission_receipt(
    pack_dir: str | Path, *, registration_sha256: str, receipt_sha256: str,
) -> dict:
    """Reproduce both passes from the independently pinned registration and verified development data."""
    private_exam._require_private_exam()
    pack = Path(pack_dir)
    manifest = private_exam.verify_registration_manifest(pack)
    raw = (pack / _RECEIPT).read_bytes()
    if (hashlib.sha256((pack / "REGISTRATION.sha256").read_bytes()).hexdigest() != registration_sha256
            or manifest[_RECEIPT] != receipt_sha256 or hashlib.sha256(raw).hexdigest() != receipt_sha256):
        raise ValueError("Independent registration and receipt pins required")
    receipt = json.loads(raw)
    frozen = phase1_frontier.verify_freeze(pack)
    revision = optimizer.resolve_code_version()
    if (not isinstance(receipt, dict) or receipt.get("solvency_all_ok") is not True
            or manifest["strategy.py"] != frozen["strategy_sha256"]):
        raise ValueError("Failed development admission or changed strategy")
    if len(receipt["param_grid"]) == 1:
        stats.verify_dev_plateau_evidence(pack, receipt)
    with context.development_only():
        inputs, dataset_id = _verified_inputs()
        binding = _binding(pack, frozen, revision, inputs, False)
        if any(receipt.get(key) != value for key, value in _canonical(binding).items()):
            raise ValueError("Registration does not match frozen admission bindings")
        _BASELINE_CACHE.clear()
        with context.development_only(pass1_only=True):
            pass1_inputs, pass1_data = _verified_inputs()
            if pass1_data != frozen["pass1_data"]:
                raise ValueError("First-pass inputs changed")
            module = private_exam.load_strategy_bytes(pack, manifest["strategy.py"])
            _validate_design(frozen, module)
            first = _first_pass(module, frozen["param_grid"], manifest["strategy.py"], pass1_inputs)
            if registry.params_digest(first) != registry.params_digest(binding["pass1"]):
                raise ValueError("First-pass selection did not reproduce")
        module = private_exam.load_strategy_bytes(pack, manifest["strategy.py"])
        _validate_design(frozen, module)
        params = {a: frozen["param_grid"][a] for a in frozen["arms"]}
        result, outcomes = _selection(frozen, module, params)
    ledger = _accounting(pack, frozen, dataset_id, revision, outcomes)
    expected = _admission(pack, module, binding, result, ledger)
    if (not expected["param_grid"] or expected["solvency_all_ok"] is not True
            or registry.params_digest(receipt) != registry.params_digest(expected)):
        raise ValueError("Development admission did not independently reproduce")
    return expected


def verify_post_freeze_measured_cost(
    pack_dir: str | Path, *, registration_sha256: str, receipt_sha256: str,
) -> dict:
    """The archive supplies friction only. Strategy imports and callbacks remain development-scoped."""
    private_exam._require_private_exam()
    if _pass1():
        raise PermissionError("Measured costs cannot run during discovery")
    pack = Path(pack_dir)
    with context.development_only():
        receipt = verify_dev_admission_receipt(
            pack, registration_sha256=registration_sha256, receipt_sha256=receipt_sha256,
        )
        if _verified_inputs()[0] != receipt["dataset_hashes"]:
            raise ValueError("Development inputs changed before measured-cost verification")
        module = private_exam.load_strategy_bytes(pack, receipt["strategy_sha256"])
        grids = _train_grids()
        _BASELINE_CACHE.clear()
        measured = {
            seed: _screen_dev_train(
                *grids, module.generate_events, receipt["param_grid"], mode=receipt["mode"], eval_mode=receipt["eval_mode"],
                split="2020-2023", scenarios=("measured_1",), blocks=stats.BLOCKS, B=_B, seed=seed,
            )
            for seed in _SEEDS
        }
        if not all(_pricing_ok(measured, arm, ("measured_1",)) for arm in receipt["param_grid"]):
            raise ValueError("Post-freeze measured-cost gate failed")
    return {**receipt, "measured_cost": registry.params_digest(_canonical(measured))}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--screen-pass1", action="store_true")
    args = cli.parse_args()
    manifest = Path(os.environ.get("HARNESS_FROZEN_VALIDATION_MANIFEST", ""))
    if manifest.name != _FREEZE or os.environ.get("HARNESS_DEV_TRAIN") != "1":
        cli.error("use the host-selected screening or validation sandbox")
    try:
        if args.screen_pass1:
            _screen_request(manifest.parent)
        else:
            build_dev_admission_receipt(manifest.parent)
    except DevelopmentRejected as exc:
        print(f"REJECTED: {exc}")


if __name__ == "__main__":
    main()
