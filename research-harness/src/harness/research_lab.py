"""Reusable fast development-slice workbench for strategy-research workers (`<= 2023-12-31`).

Eliminates repetitive boilerplate across research packs by providing:
  - `one_micro_report(...)`: instant single-position-per-day 1-micro R/Sharpe/PF/yearly/overlap
    diagnostics, including volatility-rescaled R/yr for `2011-2018` pre-MNQ NQ ranking.
  - `screen_dev_train(...)`: cached unmodified `incumbent_v9` baseline + paired dual-feed
    LucidPro $50K scoring (`L=21`, `L=63`, Romano-Wolf stepdown FWER, ruin/outlay).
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

from . import context, data, datasets, lucid_bridge, optimizer, phase1_frontier, private_exam, registry, signals, stats
from .instruments import InstrumentSpec, load_instrument

DEV_SPLITS: dict[str, tuple[str, str]] = {
    "2020-2021": ("2020-01-01", "2021-12-31"),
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
_RECEIPT = "DEV_ADMISSION_RECEIPT.json"
_FREEZE = "FREEZE_TRANSITION.json"

_BASELINE_CACHE: OrderedDict[tuple[Any, ...], dict[str, Any]] = OrderedDict()
_MAX_BASELINE_CACHE = 4


def _discovery_only(fn):
    @wraps(fn)
    def run(*args, **kwargs):
        if os.environ.get("HARNESS_FROZEN_VALIDATION_MANIFEST") and not _pass1():
            raise PermissionError("Only the frozen validation command can score Pass 2")
        split = kwargs.get("split", "2020-2021" if fn is _screen_dev_train else None)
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
    if keep.all():
        return grid
    arrays = {name: getattr(grid, name)[keep] for name in
              ("days", "O", "H", "L", "C", "V", "ref", "session_end", "is_shortened")}
    until = str(np.datetime64(cutoff, "D") + 1) + "T00:00:00Z"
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
    for k in lucid_bridge.one_micro_trades(E_inc, P_inc):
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
        return {"daily_r": daily_r, "daily_trades": daily_trades, "trade_r": np.zeros(0), "trade_days": np.zeros(0, dtype=np.int64)}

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
        trade_days.append(d)
        daily_r[d] += r_eff
        daily_trades[d] += 1
    return {
        "daily_r": daily_r,
        "daily_trades": daily_trades,
        "trade_r": np.asarray(trade_r, dtype=np.float64),
        "trade_days": np.asarray(trade_days, dtype=np.int64),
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
    dates = np.asarray(grid.dates)
    mask = np.ones(len(dates), dtype=bool)
    if start_date is not None:
        mask &= dates >= start_date
    if end_date is not None:
        mask &= dates <= end_date

    priced = _price_one_micro(
        grid, events, inst, rt_fee=rt_fee, slip_ticks=slip_ticks, rescaled_yard_pts=rescaled_yard_pts,
    )
    dr = priced["daily_r"][mask]
    tr_mask = mask[priced["trade_days"]] if len(priced["trade_days"]) else np.zeros(0, dtype=bool)
    tr = priced["trade_r"][tr_mask]
    tdays = priced["trade_days"][tr_mask]

    n_sessions = int(mask.sum())
    n_trades = int(len(tr))
    years_span = max(n_sessions / 252.0, 1e-9)
    sum_r = float(tr.sum()) if n_trades else 0.0
    wins = float(tr[tr > 0].sum()) if n_trades else 0.0
    losses = float(-tr[tr < 0].sum()) if n_trades else 0.0
    pf = float(wins / losses) if losses > 0 else (float("inf") if wins > 0 else 0.0)
    sd = float(dr.std(ddof=1)) if len(dr) > 1 else 0.0
    sharpe = float((dr.mean() / sd) * np.sqrt(252.0)) if sd > 0 else 0.0
    t_stat = float(tr.mean() / (tr.std(ddof=1) / np.sqrt(n_trades))) if n_trades > 1 and tr.std(ddof=1) > 0 else 0.0
    eq = np.cumsum(dr)
    dd = float(np.max(np.maximum.accumulate(eq) - eq)) if len(eq) else 0.0

    by_year: dict[str, dict[str, Any]] = {}
    for yr in sorted({d[:4] for d in dates[mask]}):
        ym = mask & np.char.startswith(dates, yr)
        y_tr = priced["trade_r"][ym[priced["trade_days"]]] if len(priced["trade_days"]) else np.zeros(0)
        yw = float(y_tr[y_tr > 0].sum()) if len(y_tr) else 0.0
        yl = float(-y_tr[y_tr < 0].sum()) if len(y_tr) else 0.0
        by_year[yr] = {
            "trades": int(len(y_tr)),
            "sum_r": float(y_tr.sum()) if len(y_tr) else 0.0,
            "mean_r": float(y_tr.mean()) if len(y_tr) else 0.0,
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
        "win_rate": float((tr > 0).mean()) if n_trades else 0.0,
        "profit_factor": pf,
        "sharpe": sharpe,
        "t_stat": t_stat,
        "max_dd_r": dd,
        "positive_years": sum(1 for v in by_year.values() if v["sum_r"] > 0),
        "total_years": len(by_year),
        "by_year": by_year,
    }
    if include_incumbent_overlap:
        inc_act, inc_dr = _incumbent_day_series(grid, inst, rt_fee, slip_ticks, rescaled_yard_pts)
        cand_act = priced["daily_trades"] > 0
        cand_in = cand_act & mask
        overlap = float((cand_in & inc_act).sum() / cand_in.sum()) if cand_in.any() else 0.0
        c_sub, i_sub = priced["daily_r"][mask], inc_dr[mask]
        corr = float(np.corrcoef(c_sub, i_sub)[0, 1]) if c_sub.std() > 0 and i_sub.std() > 0 else 0.0
        out["active_day_overlap_with_incumbent"] = overlap
        out["daily_r_corr_with_incumbent"] = corr
    return out


one_micro_report = _discovery_only(_one_micro_report)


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
    key = (
        _grid_fingerprint(grid), grid.dataset_id, len(grid.dates), window, warmup_end_date,
        tuple(scenarios), tuple(blocks), B, seed, horizon, bootstrap_stride,
    )
    if key in _BASELINE_CACHE:
        _BASELINE_CACHE.move_to_end(key)
        return _BASELINE_CACHE[key]

    A = signals.compute_yardstick(grid)
    dates = np.asarray(grid.dates)
    idx = np.flatnonzero((dates >= window[0]) & (dates <= window[1]))
    if len(idx) < 40:
        raise ValueError(f"Window {window} has too few sessions ({len(idx)}) in {grid.dataset_id}")
    years_by_L = {
        int(L): idx[stats.era_bootstrap_paths(len(idx), int(L), horizon=horizon, stride=bootstrap_stride, B=B, seed=seed)]
        for L in blocks
    }
    eo_i, E_i, fl_i, sn_i = lucid_bridge.build_phase1_tape(grid, A, None, mode="incumbent")
    scen_res: dict[str, dict[str, Any]] = {}
    for sc_name in scenarios:
        sc = lucid_bridge.SCENARIOS[sc_name]
        pol = lucid_bridge.lucid_phase1_policy(eval_fee=sc["eval_fee"], real_rt_fee=sc["rt_fee"])
        P_i, ev_i, _ = lucid_bridge.price_phase1_tape(
            grid, A, eo_i, E_i, fl_i, sn_i, sc, warmup_end_date=warmup_end_date,
        )
        per_L = {}
        for L, yrs in years_by_L.items():
            cash, row = lucid_bridge._simulate_fleet_matrix(yrs, A, eo_i, E_i, P_i, ev_i, pol)
            per_L[int(L)] = {"cash": cash, "row": row}
        scen_res[sc_name] = {"per_L": per_L, "eo": eo_i, "E": E_i, "P": P_i, "ev": ev_i, "policy": pol}
    entry = {"A": A, "idx": idx, "years_by_L": years_by_L, "scenarios": scen_res}
    _BASELINE_CACHE[key] = entry
    while len(_BASELINE_CACHE) > _MAX_BASELINE_CACHE:
        _BASELINE_CACHE.popitem(last=False)
    return entry


def _solvent(cell: Mapping[str, Any], scenario: str) -> bool:
    return lucid_bridge.phase1_ruin_ok(cell, scenario) and lucid_bridge.phase1_outlay_ok(cell)


def _comparison(cash, row, inc_cash, inc_row, scenario: str) -> dict[str, Any]:
    cell = {
        "mean": float(row["mean"]),
        "incumbent_mean": float(inc_row["mean"]),
        "delta": float(row["mean"] - inc_row["mean"]),
        "p": private_exam.one_sided_paired_p(cash, inc_cash),
        "p_ruin": float(row["p_ruin"]),
        "incumbent_p_ruin": float(inc_row["p_ruin"]),
        "worst5_outlay": float(row["worst5_outlay"]),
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
) -> dict[str, Any]:
    """Screen param_grid on both real dev_train feeds against cached unmodified incumbent_v9."""
    if mode not in ("standalone", "composite"):
        raise ValueError(f"Unsupported mode {mode!r}; expected 'standalone' or 'composite'")
    if eval_mode not in ("same", "incumbent_v48"):
        raise ValueError(f"Unsupported eval_mode {eval_mode!r}; expected 'same' or 'incumbent_v48'")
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
    eval_inc_only = eval_mode == "incumbent_v48"
    funded_gen_only = mode == "standalone" and eval_inc_only
    tape_mode = "composite" if funded_gen_only else mode

    out_feeds: dict[str, Any] = {}
    arm_names = list(param_grid.keys())
    for label, grid in (("unadj", grid_u), ("nt", grid_n)):
        grid = _bounded_grid(grid, last)
        base = _get_baseline(grid, window, warmup_end_date, scenarios, blocks, B, seed, horizon, bootstrap_stride)
        A = base["A"]
        preserved = {}
        arms_out: dict[str, dict[str, Any]] = {}
        delta_mats: dict[int, list[np.ndarray]] = {int(L): [] for L in blocks}

        for arm in arm_names:
            ev_raw = strategy_fn(grid, inst, dict(param_grid[arm]))
            if delay and mode == "standalone":
                _, stock = signals.build_events(grid, include_s6=False)
                ev_raw, preserved[arm] = private_exam.shift_new_events_entry_delay(ev_raw, stock, 1)
            elif delay:
                ev_raw = private_exam.shift_events_entry_delay(ev_raw, 1)
            eo, E, fl, sn = lucid_bridge.build_phase1_tape(grid, A, ev_raw, mode=tape_mode)
            sc_out: dict[str, Any] = {}
            for sc_name in scenarios:
                sc = lucid_bridge.SCENARIOS[sc_name]
                pol = lucid_bridge.lucid_phase1_policy(eval_fee=sc["eval_fee"], real_rt_fee=sc["rt_fee"])
                P, ev, _ = lucid_bridge.price_phase1_tape(
                    grid, A, eo, E, fl, sn, sc,
                    warmup_end_date=warmup_end_date,
                    eval_incumbent_only=eval_inc_only,
                    funded_generic_only=funded_gen_only,
                )
                per_L = {}
                for L in blocks:
                    yrs = base["years_by_L"][int(L)]
                    b_cash = base["scenarios"][sc_name]["per_L"][int(L)]["cash"]
                    b_row = base["scenarios"][sc_name]["per_L"][int(L)]["row"]
                    c_cash, c_row = lucid_bridge._simulate_fleet_matrix(yrs, A, eo, E, P, ev, pol)
                    per_L[int(L)] = _comparison(c_cash, c_row, b_cash, b_row, sc_name)
                    if sc_name == "base":
                        delta_mats[int(L)].append((c_cash - b_cash).mean(axis=1))
                sc_out[sc_name] = per_L
                if chronological and sc_name == "base":
                    stock = base["scenarios"][sc_name]
                    sc_out["chronological_delta"] = (
                        private_exam._chronological_cash(grid, A, eo, E, P, ev, pol, *window)
                        - private_exam._chronological_cash(
                            grid, A, stock["eo"], stock["E"], stock["P"], stock["ev"], pol, *window)
                    )
            arms_out[arm] = sc_out

        rw_fwer = {}
        if arm_names and "base" in scenarios:
            for L in blocks:
                mat = np.column_stack(delta_mats[int(L)])
                rw = stats.romano_wolf_max_t(mat)
                rw_fwer[int(L)] = {arm: float(rw["p_adj"][i]) for i, arm in enumerate(arm_names)}
        out_feeds[label] = {"window": window, "arms": arms_out, "romano_wolf_base": rw_fwer}
        if delay:
            out_feeds[label]["preserved_incumbent_entries"] = preserved
    return {"split": split, "mode": mode, "eval_mode": eval_mode, "B": B, "feeds": out_feeds}


screen_dev_train = _discovery_only(_screen_dev_train)


@_discovery_only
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
) -> dict[str, Any]:
    """One-call pre-registration check: per-(sleeve, side) causality, +1-bar delay, stresses, halves, 3-seed L21/L63 ruin."""
    last = _cutoff(cutoff, pass1_only)
    return _verify_grid(
        _bounded_grid(grid_u, last), _bounded_grid(grid_n, last), strategy_fn, {"cand": dict(params)},
        mode=mode, eval_mode=eval_mode, warmup_end_date=warmup_end_date, B=B, seeds=seeds, horizon=horizon,
        bootstrap_stride=bootstrap_stride, stresses=stresses, cutoff=last,
    )["cand"]


def _verify_grid(grid_u, grid_n, strategy_fn, param_grid, *, mode, eval_mode, warmup_end_date="2019-12-31",
                 B=_B, seeds=_SEEDS, horizon=252, bootstrap_stride=21, stresses=MANDATORY_STRESSES,
                 cutoff="2023-12-31"):
    settings = dict(mode=mode, eval_mode=eval_mode, split="2020-2023", warmup_end_date=warmup_end_date,
                    B=B, horizon=horizon, bootstrap_stride=bootstrap_stride, cutoff=cutoff)
    screens = {
        int(s): _screen_dev_train(grid_u, grid_n, strategy_fn, param_grid, scenarios=stresses,
                                  seed=int(s), **settings)
        for s in seeds
    }
    return {
        arm: _verify_arm(grid_u, grid_n, strategy_fn, dict(params), arm, screens, **settings)
        for arm, params in param_grid.items()
    }


def _verify_arm(grid_u, grid_n, strategy_fn, pdict, arm, screens, *, mode, eval_mode, warmup_end_date,
                B, horizon, bootstrap_stride, split, cutoff):
    inst = load_instrument("MNQ")
    causality = {
        "unadj": lucid_bridge.verify_causality_suite(grid_u, inst, strategy_fn, pdict),
        "nt": lucid_bridge.verify_causality_suite(grid_n, inst, strategy_fn, pdict),
    }

    seed = next(iter(screens))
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
    ruin_violations: list[dict[str, Any]] = []

    def check_ruin(s, feed, scenario, block, cell):
        if not cell["ruin_ok"]:
            ruin_violations.append({"seed": s, "feed": feed, "scenario": scenario, "L": block, **cell})

    for label, feed in delay_screen["feeds"].items():
        check_ruin(seed, label, "delay_base", 21, feed["arms"]["cand"]["base"][21])
    for s, screen in screens.items():
        for label, feed in screen["feeds"].items():
            for scenario, per_L in feed["arms"][arm].items():
                for block, cell in per_L.items():
                    check_ruin(s, label, scenario, block, cell)

    # 21-start chronological halves across 2020-2021 and 2022-2023 on both feeds (plus symmetric
    # +1-bar latency comparison when a standalone arm surgically preserves exact incumbent entry keys).
    eval_inc_only = eval_mode == "incumbent_v48"
    funded_gen_only = mode == "standalone" and eval_inc_only
    tape_mode = "composite" if funded_gen_only else mode
    halves_out: dict[str, dict[str, Any]] = {}
    delay_symmetric: dict[str, dict[str, Any]] = {}
    annual = {}
    sc_base = lucid_bridge.SCENARIOS["base"]
    pol_base = lucid_bridge.lucid_phase1_policy(eval_fee=sc_base["eval_fee"], real_rt_fee=sc_base["rt_fee"])
    for label, grid in (("unadj", grid_u), ("nt", grid_n)):
        A = signals.compute_yardstick(grid)
        eo_i, E_i, fl_i, sn_i = lucid_bridge.build_phase1_tape(grid, A, None, mode="incumbent")
        P_i, ev_i, _ = lucid_bridge.price_phase1_tape(grid, A, eo_i, E_i, fl_i, sn_i, sc_base, warmup_end_date=warmup_end_date)
        ev_raw = strategy_fn(grid, inst, pdict)
        eo_c, E_c, fl_c, sn_c = lucid_bridge.build_phase1_tape(grid, A, ev_raw, mode=tape_mode)
        P_c, ev_c, _ = lucid_bridge.price_phase1_tape(
            grid, A, eo_c, E_c, fl_c, sn_c, sc_base,
            warmup_end_date=warmup_end_date, eval_incumbent_only=eval_inc_only, funded_generic_only=funded_gen_only,
        )
        if mode == "standalone" and preserved_counts[label] > 0:
            window = delay_screen["feeds"][label]["window"]
            base = _get_baseline(grid, window, warmup_end_date, ("base",), (21,), B, seed, horizon, bootstrap_stride)
            yrs = base["years_by_L"][21]
            inc_del = private_exam.shift_tape_entry_delay((eo_i, E_i, fl_i, sn_i), len(grid.days), 1)
            P_id, ev_id, _ = lucid_bridge.price_phase1_tape(grid, A, *inc_del, sc_base, warmup_end_date=warmup_end_date)
            i_del_cash, i_del_row = lucid_bridge._simulate_fleet_matrix(yrs, A, inc_del[0], inc_del[1], P_id, ev_id, pol_base)
            c_del = private_exam.shift_tape_entry_delay((eo_c, E_c, fl_c, sn_c), len(grid.days), 1)
            P_cd, ev_cd, _ = lucid_bridge.price_phase1_tape(
                grid, A, *c_del, sc_base,
                warmup_end_date=warmup_end_date, eval_incumbent_only=eval_inc_only, funded_generic_only=funded_gen_only,
            )
            c_del_cash, c_del_row = lucid_bridge._simulate_fleet_matrix(yrs, A, c_del[0], c_del[1], P_cd, ev_cd, pol_base)
            delay_symmetric[label] = {
                "preserved_incumbent_entries": preserved_counts[label],
                **_comparison(c_del_cash, c_del_row, i_del_cash, i_del_row, "delay_symmetric"),
            }
            check_ruin(seed, label, "delay_symmetric", 21, delay_symmetric[label])
        annual[label] = {}
        for year in sorted({date[:4] for date in grid.dates if date >= "2020-01-01"}):
            start, end = year + "-01-01", year + "-12-31"
            cash = private_exam._chronological_cash(grid, A, eo_c, E_c, P_c, ev_c, pol_base, start, end, max_starts=1)
            micro = _one_micro_report(grid, ev_raw, instrument=inst, start_date=start, end_date=end)
            annual[label][year] = {
                "cash": cash, "survived": cash > 0, **{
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
            c_h = private_exam._chronological_cash(grid, A, eo_c, E_c, P_c, ev_c, pol_base, s_d, e_d)
            i_h = private_exam._chronological_cash(grid, A, eo_i, E_i, P_i, ev_i, pol_base, s_d, e_d)
            halves_out[label][h_name] = {"cand": c_h, "incumbent": i_h, "delta": c_h - i_h}

    return {
        "causality": causality,
        "delay_base": delay_screen,
        "delay_symmetric": delay_symmetric,
        "halves_21start": halves_out,
        "preserved_counts": preserved_counts,
        "annual": annual,
        "seeds": screens,
        "ruin_violations": ruin_violations,
        "solvency_all_ok": len(ruin_violations) == 0,
    }


def _validate_design(design: dict, module) -> None:
    grid, arms = design["param_grid"], design["arms"]
    if (design["settings"] != {} or design["kill_rule"] != "all_dev_gates"
            or design["mode"] not in ("standalone", "composite")
            or design["eval_mode"] not in ("same", "incumbent_v48")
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


def _neighbors(params: dict) -> dict:
    result = {}
    for key, value in params.items():
        for direction in (-1, 1):
            step = abs(value) * 0.15
            if isinstance(value, int):
                step = max(1, round(step))
            if not step:
                raise ValueError("A zero-valued continuous parameter has no 15% neighborhood")
            result[f"{key}:{15 * direction:+d}%"] = {**params, key: value + direction * step}
    return result


def _shift_clock(grid: data.BarGrid, shift: int) -> data.BarGrid:
    arrays = {}
    for key in ("O", "H", "L", "C", "V"):
        source = getattr(grid, key)
        result = np.full_like(source, np.nan)
        if shift == 1:
            result[:, 2:] = source[:, 1:-1]
        else:
            result[:, 1:-1] = source[:, 2:]
        result[np.arange(source.shape[1]) > grid.session_end[:, None]] = np.nan
        arrays[key] = result
    return replace(grid, **arrays)


def _check_starts(grids, splits) -> None:
    for grid in grids:
        for split in splits:
            start, end = DEV_SPLITS[split]
            if sum(start <= day <= end for day in grid.dates) < 4 * 21:
                raise ValueError(f"Insufficient sessions for 21 chronological starts in {split}")


@_discovery_only
def screen_pass1_chronological(grid_u, grid_n, strategy_fn, param_grid, *, mode, eval_mode) -> dict:
    """Assess perturbations only on first-pass bars. No perturbed design opens validation."""
    grids = tuple(_bounded_grid(g, data.PASS1_CUTOFF[0]) for g in (grid_u, grid_n))
    _check_starts(grids, ("2020-2021",))

    def screen(pair, arms, blocks=()):
        return _screen_dev_train(
            *pair, strategy_fn, arms, mode=mode, eval_mode=eval_mode, pass1_only=True,
            split="2020-2021", blocks=blocks, chronological=True,
        )["feeds"]

    def deltas(feeds, arm):
        return {label: feeds[label]["arms"][arm]["chronological_delta"] for label in _FEEDS}

    with context.development_only(pass1_only=True):
        base = screen(grids, param_grid, stats.BLOCKS)
        clocks = {str(s): screen(tuple(_shift_clock(g, s) for g in grids), param_grid) for s in (-1, 1)}
        results = {}
        for arm, params in param_grid.items():
            neighbors = _neighbors(params)
            nearby = screen(grids, neighbors) if neighbors else {}
            results[arm] = {
                "chronological_delta": deltas(base, arm),
                "romano_wolf_base": {
                    label: {str(L): base[label]["romano_wolf_base"][L][arm] for L in stats.BLOCKS}
                    for label in _FEEDS
                },
                "neighbors": {key: deltas(nearby, key) for key in neighbors},
                "clock_shift": {key: deltas(feeds, arm) for key, feeds in clocks.items()},
            }
        return results


def _pass1_ok(metrics, params) -> bool:
    def gains(row):
        return all(math.isfinite(row[label]) and row[label] > 0 for label in _FEEDS)

    return (
        gains(metrics["chronological_delta"])
        and all(gains(metrics["clock_shift"][str(shift)]) for shift in (-1, 1))
        and all(gains(metrics["neighbors"][key]) for key in _neighbors(params))
        and all(0 < metrics["romano_wolf_base"][label][str(L)] <= 1 for label in _FEEDS for L in stats.BLOCKS)
    )


def _verified_inputs() -> tuple[dict, str]:
    bars = datasets.verified_train_hashes()
    layers = datasets.verified_context_hashes(dev_train=True)
    return {"bars": bars, "context": layers}, registry.params_digest([bars, layers])


def _train_grids():
    return data.load_unadj_train(), data.load_nt_backadj_train()


@contextmanager
def _trial_batch(pack, params, dataset_id, revision):
    ledger = stats.TrialLedger(pack / "ledger/trials.jsonl")
    trials = {}
    outcomes = {}
    try:
        for arm, values in params.items():
            trials[arm] = ledger.preregister(os.environ["HARNESS_CLAIM_ID"], arm, values, dataset_id, revision)
        yield outcomes
    finally:
        for arm, tid in trials.items():
            if arm in outcomes:
                metrics, passed = outcomes[arm]
                ledger.complete(tid, metrics, "PASS" if passed else "FAIL")
            else:
                ledger.complete(tid, {}, "FAILED", status="FAILED")


def _screen_request(pack: Path) -> None:
    if not _pass1():
        raise PermissionError("Screening requires Pass 1 isolation")
    request = json.loads((pack / "reports/FREEZE.json").read_bytes())
    digest = hashlib.sha256((pack / "strategy.py").read_bytes()).hexdigest()
    with context.development_only(pass1_only=True):
        _, dataset_id = _verified_inputs()
        module = private_exam.load_strategy_bytes(pack, digest)
        _validate_design(request, module)
        grid = request["param_grid"]
        with _trial_batch(pack, grid, dataset_id, optimizer.resolve_code_version()) as outcomes:
            metrics = screen_pass1_chronological(*_train_grids(), module.generate_events, grid,
                                                 mode=module.MODE, eval_mode=module.EVAL_MODE)
            outcomes.update({a: (metrics[a], _pass1_ok(metrics[a], grid[a])) for a in grid})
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
    events = optimizer.normalize_generic_events(strategy_fn(grid, inst, params))
    if not len(events):
        raise ValueError("Cannot verify causality without events")
    day, minute = map(int, events[0, :2])

    def peek(g, instrument, settings):
        raw = optimizer.normalize_generic_events(strategy_fn(g, instrument, settings)).copy()
        if not np.isfinite(g.C[day + 1:]).any():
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
    if result["solvency_all_ok"] is not True or result["ruin_violations"]:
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
    results = _verify_grid(*grids, strategy, grid, mode=frozen["mode"], eval_mode=frozen["eval_mode"])
    outcomes, chosen = {}, {}
    for arm, result in results.items():
        result["lookahead_rejected"] = {k: _reject_lookahead(g, strategy, grid[arm]) for k, g in zip(_FEEDS, grids)}
        passed = result["passed"] = _historical_ok(result, arm)
        outcomes[arm] = ({"evidence_sha256": registry.params_digest(result)}, passed)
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
    registry.check_prior_trials(registry.MNQ_FAMILY, ledger["prior_trials"])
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
                     "clock_shift": [-1, 1], "neighbor_pct": 15, "pass1_B": 500, "chronological_starts": 21},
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
        module = private_exam.load_strategy_bytes(pack, frozen["strategy_sha256"])
        _validate_design(frozen, module)
        params = {a: frozen["param_grid"][a] for a in frozen["arms"]}
        with _trial_batch(pack, params, dataset_id, revision) as outcomes:
            result, trials = _selection(frozen, module, params)
            outcomes.update(trials)
    ledger = _accounting(pack, frozen, dataset_id, revision, outcomes)
    receipt = _canonical({**binding, **result, "ledger": ledger})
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
    with context.development_only():
        inputs, dataset_id = _verified_inputs()
        binding = _binding(pack, frozen, revision, inputs, False)
        if any(receipt.get(key) != value for key, value in _canonical(binding).items()):
            raise ValueError("Registration does not match frozen admission bindings")
        _BASELINE_CACHE.clear()
        with context.development_only(pass1_only=True):
            if _verified_inputs()[1] != frozen["pass1_data"]:
                raise ValueError("First-pass inputs changed")
            module = private_exam.load_strategy_bytes(pack, manifest["strategy.py"])
            _validate_design(frozen, module)
            first = screen_pass1_chronological(*_train_grids(), module.generate_events, frozen["param_grid"],
                                               mode=module.MODE, eval_mode=module.EVAL_MODE)
            if first != binding["pass1"]:
                raise ValueError("First-pass selection did not reproduce")
        module = private_exam.load_strategy_bytes(pack, manifest["strategy.py"])
        _validate_design(frozen, module)
        params = {a: frozen["param_grid"][a] for a in frozen["arms"]}
        result, outcomes = _selection(frozen, module, params)
    ledger = _accounting(pack, frozen, dataset_id, revision, outcomes)
    expected = _canonical({**binding, **result, "ledger": ledger})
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
