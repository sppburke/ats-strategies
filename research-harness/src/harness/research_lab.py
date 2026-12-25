"""Reusable fast development-slice workbench for strategy-research workers (`<= 2023-12-31`).

Eliminates repetitive boilerplate across research packs by providing:
  - `one_micro_report(...)`: instant single-position-per-day 1-micro R/Sharpe/PF/yearly/overlap
    diagnostics, including volatility-rescaled R/yr for `2011-2018` pre-MNQ NQ ranking.
  - `screen_dev_train(...)`: cached unmodified `incumbent_v9` baseline + paired dual-feed
    LucidPro $50K scoring (`L=21`, `L=63`, Romano-Wolf stepdown FWER, ruin/outlay).
  - `verify_candidate_full(...)`: one-call pre-registration verification battery (per-sleeve
    causality on both feeds, `+1`-bar delay, all mandatory stresses + `target_first` +
    `measured_1`, 21-start chronological halves, and multi-seed solvency `p_ruin <= incumbent`).
"""
from __future__ import annotations

from collections import OrderedDict
from collections.abc import Callable, Mapping, Sequence
import hashlib
from typing import Any

import numpy as np

from . import data, lucid_bridge, optimizer, private_exam, signals, stats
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
    "measured_1",
)

_BASELINE_CACHE: OrderedDict[tuple[Any, ...], dict[str, Any]] = OrderedDict()
_MAX_BASELINE_CACHE = 4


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


def one_micro_report(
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


def screen_dev_train(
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
    inst = load_instrument("MNQ")
    eval_inc_only = eval_mode == "incumbent_v48"
    funded_gen_only = mode == "standalone" and eval_inc_only
    tape_mode = "composite" if funded_gen_only else mode

    out_feeds: dict[str, Any] = {}
    arm_names = list(param_grid.keys())
    for label, grid in (("unadj", grid_u), ("nt", grid_n)):
        base = _get_baseline(grid, window, warmup_end_date, scenarios, blocks, B, seed, horizon, bootstrap_stride)
        A = base["A"]
        arms_out: dict[str, dict[str, Any]] = {}
        delta_mats: dict[int, list[np.ndarray]] = {int(L): [] for L in blocks}

        for arm in arm_names:
            ev_raw = strategy_fn(grid, inst, dict(param_grid[arm]))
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
                    delta = float(c_row["mean"] - b_row["mean"])
                    p_val = private_exam.one_sided_paired_p(c_cash, b_cash)
                    ruin_cap = 0.0002 if sc_name in ("base", "target_first") else 0.001
                    ruin_ok = (
                        float(c_row["p_ruin"]) <= float(b_row["p_ruin"]) + 1e-12
                        and float(c_row["p_ruin"]) <= ruin_cap + 1e-12
                        and float(c_row["worst5_outlay"]) <= 5000.0 + 1e-9
                    )
                    per_L[int(L)] = {
                        "mean": float(c_row["mean"]),
                        "incumbent_mean": float(b_row["mean"]),
                        "delta": delta,
                        "p": p_val,
                        "p_ruin": float(c_row["p_ruin"]),
                        "incumbent_p_ruin": float(b_row["p_ruin"]),
                        "ruin_ok": ruin_ok,
                        "worst5_outlay": float(c_row["worst5_outlay"]),
                    }
                    if sc_name == "base":
                        delta_mats[int(L)].append((c_cash - b_cash).mean(axis=1))
                sc_out[sc_name] = per_L
            arms_out[arm] = sc_out

        rw_fwer = {}
        if arm_names and "base" in scenarios:
            for L in blocks:
                mat = np.column_stack(delta_mats[int(L)])
                rw = stats.romano_wolf_max_t(mat)
                rw_fwer[int(L)] = {arm: float(rw["p_adj"][i]) for i, arm in enumerate(arm_names)}
        out_feeds[label] = {"window": window, "arms": arms_out, "romano_wolf_base": rw_fwer}
    return {"split": split, "mode": mode, "eval_mode": eval_mode, "B": B, "feeds": out_feeds}


def verify_candidate_full(
    grid_u: data.BarGrid,
    grid_n: data.BarGrid,
    strategy_fn: Callable[[data.BarGrid, InstrumentSpec, dict[str, Any]], np.ndarray],
    params: Mapping[str, Any],
    *,
    mode: str = "standalone",
    eval_mode: str = "same",
    warmup_end_date: str = "2019-12-31",
    B: int = 2000,
    seeds: Sequence[int] = (42, 1042, 2042),
    horizon: int = 252,
    bootstrap_stride: int = 21,
    stresses: Sequence[str] = MANDATORY_STRESSES,
) -> dict[str, Any]:
    """One-call pre-registration check: per-sleeve causality, +1-bar delay, stresses, halves, 3-seed ruin."""
    inst = load_instrument("MNQ")
    pdict = dict(params)
    causality = {
        "unadj": lucid_bridge.verify_causality_suite(grid_u, inst, strategy_fn, pdict),
        "nt": lucid_bridge.verify_causality_suite(grid_n, inst, strategy_fn, pdict),
    }

    preserved_counts: dict[int, int] = {}

    def delayed_fn(g: data.BarGrid, ins: InstrumentSpec, prm: dict[str, Any]) -> np.ndarray:
        raw = strategy_fn(g, ins, prm)
        if mode == "standalone":
            _, inc_ev = signals.build_events(g, include_s6=False)
            shifted, n_pres = private_exam.shift_new_events_entry_delay(raw, inc_ev, 1)
            preserved_counts[id(g)] = n_pres
            return shifted
        return private_exam.shift_events_entry_delay(raw, 1)

    delay_screen = screen_dev_train(
        grid_u, grid_n, delayed_fn, {"cand": pdict},
        mode=mode, eval_mode=eval_mode, split="2020-2023", warmup_end_date=warmup_end_date,
        scenarios=("base",), blocks=(21,), B=B, seed=int(seeds[0]),
        horizon=horizon, bootstrap_stride=bootstrap_stride,
    )

    seed_results = {}
    ruin_violations: list[dict[str, Any]] = []
    for feed_name, fdata in delay_screen["feeds"].items():
        m = fdata["arms"]["cand"]["base"][21]
        if not m["ruin_ok"]:
            ruin_violations.append({
                "seed": int(seeds[0]), "feed": feed_name, "scenario": "delay_base", "L": 21,
                "p_ruin": m["p_ruin"], "incumbent_p_ruin": m["incumbent_p_ruin"],
                "worst5_outlay": m["worst5_outlay"],
            })
    for s in seeds:
        res = screen_dev_train(
            grid_u, grid_n, strategy_fn, {"cand": pdict},
            mode=mode, eval_mode=eval_mode, split="2020-2023", warmup_end_date=warmup_end_date,
            scenarios=stresses, blocks=(21, 63) if s == seeds[0] else (21,),
            B=B, seed=int(s), horizon=horizon, bootstrap_stride=bootstrap_stride,
        )
        seed_results[int(s)] = res
        for feed_name, fdata in res["feeds"].items():
            for sc_name, per_L in fdata["arms"]["cand"].items():
                for L, m in per_L.items():
                    if not m["ruin_ok"]:
                        ruin_violations.append({
                            "seed": int(s), "feed": feed_name, "scenario": sc_name, "L": L,
                            "p_ruin": m["p_ruin"], "incumbent_p_ruin": m["incumbent_p_ruin"],
                            "worst5_outlay": m["worst5_outlay"],
                        })

    # 21-start chronological halves across 2020-2021 and 2022-2023 on both feeds (plus symmetric
    # +1-bar latency comparison when a standalone arm surgically preserves exact incumbent entry keys).
    eval_inc_only = eval_mode == "incumbent_v48"
    funded_gen_only = mode == "standalone" and eval_inc_only
    tape_mode = "composite" if funded_gen_only else mode
    halves_out: dict[str, dict[str, Any]] = {}
    delay_symmetric: dict[str, dict[str, Any]] = {}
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
        if mode == "standalone" and preserved_counts.get(id(grid), 0) > 0:
            base = _get_baseline(grid, DEV_SPLITS["2020-2023"], warmup_end_date, ("base",), (21,), B, int(seeds[0]), horizon, bootstrap_stride)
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
            ruin_ok = (
                float(c_del_row["p_ruin"]) <= float(i_del_row["p_ruin"]) + 1e-12
                and float(c_del_row["p_ruin"]) <= 0.0002 + 1e-12
                and float(c_del_row["worst5_outlay"]) <= 5000.0 + 1e-9
            )
            if not ruin_ok:
                ruin_violations.append({
                    "seed": int(seeds[0]), "feed": label, "scenario": "delay_symmetric", "L": 21,
                    "p_ruin": float(c_del_row["p_ruin"]), "incumbent_p_ruin": float(i_del_row["p_ruin"]),
                    "worst5_outlay": float(c_del_row["worst5_outlay"]),
                })
            delay_symmetric[label] = {
                "preserved_incumbent_entries": preserved_counts[id(grid)],
                "mean": float(c_del_row["mean"]),
                "incumbent_mean": float(i_del_row["mean"]),
                "delta": float(c_del_row["mean"] - i_del_row["mean"]),
                "p": private_exam.one_sided_paired_p(c_del_cash, i_del_cash),
                "p_ruin": float(c_del_row["p_ruin"]),
                "incumbent_p_ruin": float(i_del_row["p_ruin"]),
                "ruin_ok": ruin_ok,
                "worst5_outlay": float(c_del_row["worst5_outlay"]),
            }
        halves_out[label] = {}
        for h_name in ("2020-2021", "2022-2023"):
            s_d, e_d = DEV_SPLITS[h_name]
            c_h = private_exam._chronological_cash(grid, A, eo_c, E_c, P_c, ev_c, pol_base, s_d, e_d)
            i_h = private_exam._chronological_cash(grid, A, eo_i, E_i, P_i, ev_i, pol_base, s_d, e_d)
            halves_out[label][h_name] = {"cand": c_h, "incumbent": i_h, "delta": c_h - i_h}

    return {
        "causality": causality,
        "delay_base": delay_screen,
        "delay_symmetric": delay_symmetric,
        "halves_21start": halves_out,
        "seeds": seed_results,
        "ruin_violations": ruin_violations,
        "solvency_all_ok": len(ruin_violations) == 0,
    }
