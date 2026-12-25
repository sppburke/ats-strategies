"""Integer-tick execution and paired studies for intraday, direct-account strategies."""

from copy import deepcopy
from dataclasses import asdict, dataclass, replace
from math import isfinite
import os
from pathlib import Path
import subprocess

import numpy as np
from numba import njit

from . import stats
from .account import simulate_direct_account
from .data import RESEARCH, BarGrid, QuarantineError
from .gate_b_verify import _sanitize_text
from .instruments import InstrumentSpec


GENERIC_EVENT_COLUMNS = ("day", "dec_m", "sleeve", "side", "stop_ticks", "target_ticks", "exit_m")
EXTENDED_GENERIC_EVENT_COLUMNS = (
    *GENERIC_EVENT_COLUMNS, "be_trigger_ticks", "trail_ticks", "risk_scale_bps",
)
RISK_SCALE_BPS_BASE = 10_000
GENERIC_PATH_COLUMNS = ("filled", "exit_m", "entry_px", "exit_px", "gross_pts", "exit_reason",
                        "stop_pts", "ambiguous")


def normalize_generic_events(events: np.ndarray, *, pad_extended: bool = False) -> np.ndarray:
    """Validate 7-column or optional 10-column generic events as int64 (optionally padding to 10 cols)."""
    arr = np.asarray(events)
    if arr.size == 0:
        if arr.ndim == 2 and arr.shape[1] in (7, 10):
            cols = 10 if pad_extended else arr.shape[1]
            return np.empty((0, cols), dtype=np.int64)
        if arr.ndim == 1 or (arr.ndim == 2 and arr.shape[1] == 0):
            return np.empty((0, 10 if pad_extended else 7), dtype=np.int64)
        raise ValueError(f"Expected 7 or 10 generic event columns (got shape {arr.shape})")
    if arr.ndim != 2 or arr.shape[1] not in (7, 10):
        raise ValueError(f"Expected 2D generic events with 7 or 10 columns (got shape {arr.shape})")
    if not np.issubdtype(arr.dtype, np.integer):
        if not (np.isfinite(arr).all() and np.all(arr == np.floor(arr))):
            raise ValueError("Generic event fields must be finite integers")
    out = arr.astype(np.int64, copy=False)
    if out.shape[1] == 10:
        if np.any(out[:, 7] < 0) or np.any(out[:, 8] < 0):
            raise ValueError("be_trigger_ticks and trail_ticks must be >= 0")
        if np.any(out[:, 9] < 1) or np.any(out[:, 9] > RISK_SCALE_BPS_BASE):
            raise ValueError(f"risk_scale_bps must be in 1..{RISK_SCALE_BPS_BASE}")
    elif pad_extended:
        padded = np.empty((len(out), 10), dtype=np.int64)
        padded[:, :7] = out
        padded[:, 7] = 0
        padded[:, 8] = 0
        padded[:, 9] = RISK_SCALE_BPS_BASE
        return padded
    return out


@dataclass(frozen=True)
class GenericFriction:
    fee_per_unit_rt: float | None = None
    fee_bps_notional_rt: float | None = None
    slippage_ticks: float = 0.0
    half_edge: bool = False
    stop_first: bool = True
    limit_on_touch: bool = False


@njit(cache=True)
def simulate_generic_trades(O, H, L, C, session_end, E, tick_size, slip_ticks, h_shift,  # noqa: E741
                            relative_h, stop_first, limit_on_touch):
    """One path per decision. Reasons 1..4 are stop, target, scheduled and session close.

    h_shift[day, sleeve] holds either points or a fraction of the absolute opening price.
    """
    if (O.shape != H.shape or O.shape != L.shape or O.shape != C.shape or len(O) != len(session_end)
            or np.any(session_end >= O.shape[1]) or len(h_shift) != len(O) or (E.shape[1] != 7 and E.shape[1] != 10)
            or not isfinite(tick_size) or tick_size <= 0 or not isfinite(slip_ticks) or slip_ticks < 0
            or slip_ticks != int(slip_ticks)):
        raise ValueError("Invalid grid, events, tick size or slippage")
    paths = np.zeros((len(E), len(GENERIC_PATH_COLUMNS)))
    slip = int(slip_ticks)
    has_ext = E.shape[1] == 10
    for k, event in enumerate(E):
        for value in event:
            if not isfinite(value) or value != int(value):
                raise ValueError("Event fields must be integers")
        d = int(event[0])
        dec = int(event[1])
        sleeve = int(event[2])
        side = int(event[3])
        st = int(event[4])
        tg = int(event[5])
        scheduled = int(event[6])
        be_t = int(event[7]) if has_ext else 0
        tr_t = int(event[8]) if has_ext else 0
        rs_bps = int(event[9]) if has_ext else 10000
        if (d < 0 or d >= len(O) or dec < 1 or sleeve < 1 or sleeve >= h_shift.shape[1]
                or abs(side) != 1 or st < 0 or tg < 0 or scheduled < 0
                or be_t < 0 or tr_t < 0 or rs_bps < 1 or rs_bps > 10000):
            raise ValueError("Invalid event")
        sess_end = int(session_end[d])
        if scheduled > sess_end:
            raise ValueError("Overnight exit beyond session_end")
        end = scheduled or sess_end
        shift = h_shift[d, sleeve]
        if not isfinite(shift) or shift < 0:
            raise ValueError("Expected a nonnegative entry shift")

        filled, last, ambiguous = False, 0, False
        anchor = entry = stop = target = best_cl = 0
        has_cl = False
        be_armed = be_t == 0
        for m in range(dec + 1, sess_end + 1):
            o, high, low, close = O[d, m], H[d, m], L[d, m], C[d, m]
            if not isfinite(o):
                continue
            op = round(o / tick_size)
            if not filled:
                if m > end:
                    break
                offset = abs(o) * shift if relative_h else shift
                anchor = op + side * slip
                entry = anchor + side * round(offset / tick_size)
                stop, target = anchor - side * st, anchor + side * tg
                best_cl = 0
                has_cl = False
                be_armed = be_t == 0
                filled = True
            if not (isfinite(high) and isfinite(low) and isfinite(close)):
                continue
            hi, lo = round(high / tick_size), round(low / tick_size)
            hit_stop = st > 0 and (lo <= stop if side > 0 else hi >= stop)
            through = hi - target if side > 0 else target - lo
            hit_target = tg > 0 and (through >= 0 if limit_on_touch else through > 0)
            ambiguous = hit_stop and hit_target
            if hit_stop and (stop_first or not hit_target):
                px = (min(op, stop) if side > 0 else max(op, stop)) - side * slip
                reason, last = 1, m
                break
            elif hit_target:
                px, reason, last = target, 2, m
                break
            elif m >= end:
                px = round(close / tick_size) - side * slip
                reason, last = 3 if scheduled else 4, m
                break
            # Bar-close causal stop ratchet effective strictly from bar m + 1 (NT8 OnBarClose parity).
            # Initialize peak close from the first completed close so pure trails never place a stop through the market.
            if st > 0 and (be_t > 0 or tr_t > 0):
                cl_t = round(close / tick_size)
                if side > 0:
                    if not has_cl or cl_t > best_cl:
                        best_cl = cl_t
                        has_cl = True
                    if be_t > 0 and not be_armed and cl_t - anchor >= be_t:
                        be_armed = True
                        if anchor > stop:
                            stop = anchor
                    if tr_t > 0 and be_armed:
                        cand = best_cl - tr_t
                        if cand > stop:
                            stop = cand
                else:
                    if not has_cl or cl_t < best_cl:
                        best_cl = cl_t
                        has_cl = True
                    if be_t > 0 and not be_armed and anchor - cl_t >= be_t:
                        be_armed = True
                        if anchor < stop:
                            stop = anchor
                    if tr_t > 0 and be_armed:
                        cand = best_cl + tr_t
                        if cand < stop:
                            stop = cand
        if filled and not last:
            raise ValueError("Missing exit bar at or after exit deadline")
        if last:
            paths[k] = (1., float(last), entry * tick_size, px * tick_size,
                        side * ((px - entry) * tick_size), float(reason), st * tick_size, 1. if ambiguous else 0.)
    return paths


def assert_causal_strategy(grid: BarGrid, instrument: InstrumentSpec, strategy_fn, params: dict, *,
                           probe_day: int | None = None, probe_m: int | None = None) -> None:
    """Perturb future bars at a decision boundary and compare the complete event prefix."""
    base = strategy_fn(grid, instrument, params).copy()
    if probe_day is None:
        probe_day = int(base[len(base) // 2, 0]) if len(base) else len(grid.days) // 2
    if probe_m is None:
        decisions = base[base[:, 0] == probe_day, 1]
        probe_m = int(decisions[0]) if len(decisions) else grid.session_end[probe_day] // 2
    mutated = deepcopy(grid)
    for bars in (mutated.O, mutated.H, mutated.L, mutated.C, mutated.V):
        for future in (bars[probe_day, probe_m + 1:], bars[probe_day + 1:]):
            future[:] = future * 1.37 + 123.0

    def prefix(events):
        norm = normalize_generic_events(events, pad_extended=True)
        d, m = norm[:, 0], norm[:, 1]
        return norm[(d < probe_day) | ((d == probe_day) & (m <= probe_m))]

    before, after = prefix(base), prefix(strategy_fn(mutated, instrument, params))
    if before.dtype != after.dtype or before.shape != after.shape or before.tobytes() != after.tobytes():
        raise AssertionError(f"Look-ahead at or before day {probe_day}, minute {probe_m}")


def _price(grid, instrument, events, sleeves, worlds, sessions, warmup, relative, allow_short):
    """Price each decision once per scenario, before resampling sessions."""
    E = events[np.lexsort((events[:, 1], events[:, 0]))]
    eo = np.searchsorted(E[:, 0], np.arange(len(grid.days) + 1))
    if not np.isin(E[:, 2], list(sleeves)).all():
        raise ValueError("Unknown sleeve")
    zero = np.zeros((len(grid.days), max(sleeves) + 1))

    def price(friction, shift):
        return simulate_generic_trades(grid.O, grid.H, grid.L, grid.C, grid.session_end, E,
                                       instrument.tick_size, friction.slippage_ticks, shift, relative,
                                       friction.stop_first, friction.limit_on_touch)

    base = price(worlds["base"], zero)
    tables = {"base": (eo, E, base)}
    if "half_edge" not in worlds:
        return tables, {}

    # Estimate edge on filled, non-overlapping trades in historical order.
    trades, free_at = [], np.zeros(len(grid.days))
    for k in np.flatnonzero((base[:, 0] > 0) & (base[:, 6] > 0)):
        day = int(E[k, 0])
        if E[k, 1] >= free_at[day] and (allow_short or E[k, 3] > 0):
            trades.append(k)
            free_at[day] = base[k, 1]
    days, codes = E[trades, 0].astype(np.int64), E[trades, 2].astype(np.int64)
    shift, _ = stats.compute_causal_half_edge_shift(
        grid.dates, days, codes, base[trades, 4], warmup, sleeve_names=sleeves,
        entry_prices=base[trades, 2], relative=relative)
    for name, friction in worlds.items():
        if name != "base":
            paths = base if name == "stress_fee" else price(friction, shift if friction.half_edge else zero)
            tables[name] = eo, E, paths
    half = tables["half_edge"][2]
    haircut = {era: stats.realized_haircut_summary(base[trades, 4], half[trades, 4], codes,
                                                  np.isin(days, indices), sleeve_names=sleeves)
               for era, indices in sessions.items()}
    return tables, haircut


def _compare(years, tables, world, grid, instrument, config, baseline):
    """Compare every challenger with the same incumbent on the same (B, K) paths."""
    cash, rows = {}, {}
    for arm, scenarios in tables.items():
        out = simulate_direct_account(years.reshape(-1, years.shape[-1]), *scenarios[world],
                                      grid.session_end, instrument, config)
        cash[arm] = out[:, 0].reshape(years.shape[:2])
        row = stats.annual_outcomes(out[:, 0], out[:, 5], out[:, 4], out[:, 6])
        row["p_no_trades"] = row.pop("p_zero_payouts")
        rows[arm] = row
    if baseline == "no_trade":
        cash[baseline] = np.zeros(years.shape[:2])
        rows[baseline] = {"mean": 0., "p_ruin": 0., "worst5_outlay": 0.}
    candidates = [a for a in tables if a != baseline]
    family = stats.romano_wolf_max_t(np.column_stack(
        [(cash[a] - cash[baseline]).mean(axis=1) for a in candidates]))
    rows[baseline]["delta"] = 0.
    for i, arm in enumerate(candidates):
        paired = stats.paired_bootstrap_summary(cash[arm], cash[baseline])
        rows[arm].update(delta=paired["expected_delta"], ci90=paired["ci90_expected_delta"],
                         years_per_replicate=paired["years_per_replicate"],
                         adj_lower=float(family["lower"][i]), p_adj=float(family["p_adj"][i]))
    return rows


def resolve_code_version(git_sha: str | None = None, *, allow_non_decision_unknown: bool = False) -> str:
    """Resolve provenance from host HARNESS_CODE_VERSION, explicit git_sha, or git HEAD.

    If HARNESS_CODE_VERSION is bound by the host, a conflicting caller-supplied git_sha is rejected.
    """
    host_sha = os.environ.get("HARNESS_CODE_VERSION", "").strip()
    if host_sha and git_sha is not None and git_sha.strip() and git_sha.strip() != host_sha:
        raise ValueError(f"Caller git_sha {git_sha!r} conflicts with host HARNESS_CODE_VERSION {host_sha!r}")
    candidate = host_sha or (git_sha.strip() if git_sha is not None else "")
    if not candidate:
        root = Path(__file__).resolve().parents[2]
        try:
            head = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"],
                                  check=True, capture_output=True, text=True).stdout.strip()
            dirty = subprocess.run(
                ["git", "-C", str(root), "status", "--porcelain", "-uall", "--",
                 "src", "configs", "packs",
                 ":(glob,exclude)packs/*/ledger/**", ":(glob,exclude)packs/*/reports/**"],
                check=True, capture_output=True, text=True,
            ).stdout.strip()
            candidate = head + ("+uncommitted" if dirty else "")
        except Exception:
            candidate = "unknown"
    if not allow_non_decision_unknown and (not candidate or candidate == "unknown" or "+uncommitted" in candidate):
        raise ValueError(f"Decision studies require a clean committed git_sha (got {candidate!r})")
    return candidate


def run_generic_study(study_id, grid, instrument, strategy_fn, sleeve_names, param_grid, grid_layout,
                      baseline_key, account_cfg, *, eras, warmup_end_date, ledger_path, delta_min,
                      blocks=(21, 63), B=200, horizon=252, seed=20261222, secondary_grid=None,
                      require_secondary=False, max_ruin_prob=None, max_outlay=None,
                      relative_half_edge=True, report_out=None, git_sha=None,
                      allow_non_decision_unknown=False):
    """Run a registered grid. Eras map names to inclusive ISO date pairs, layout cells to arm keys.

    As in studies.py, the first block length drives risk, neighbors, stresses and secondary
    confirmation. The primary paired gain must pass at every block length.
    """
    baseline = baseline_key
    if baseline == "no_trade":
        if baseline in param_grid or max_ruin_prob is None or max_outlay is None:
            raise ValueError("no_trade is reserved and requires explicit max_ruin_prob and max_outlay")
    elif baseline not in param_grid:
        raise ValueError("Missing incumbent")
    candidates = [a for a in param_grid if a != baseline]
    if not candidates or not eras or not blocks or B < 2 or horizon < 1:
        raise ValueError("Expected challengers, eras, blocks, B >= 2 and a positive horizon")
    grids = {"primary": grid}
    if secondary_grid is not None:
        grids["secondary"] = secondary_grid
    for market in grids.values():
        if max(market.dates) > RESEARCH[0]:
            raise QuarantineError("Study grid extends into the holdout")
        if market.symbol and market.symbol != instrument.symbol:
            raise ValueError("Grid and instrument symbols differ")
    base_fee = instrument.fee_per_unit_rt if account_cfg.fee_per_unit_rt is None else account_cfg.fee_per_unit_rt
    if instrument.stress_fee_per_unit_rt < base_fee:
        raise ValueError("stress_fee_per_unit_rt is below the fee this account pays")
    dataset = " + ".join(f"{g.dataset_id} ({g.price_adjustment}) < {g.cutoff_utc}" for g in grids.values())
    if _sanitize_text(f"{study_id} {dataset}") != f"{study_id} {dataset}":
        raise ValueError("Refusing to register study containing private identifiers")
    probe = candidates[0] if baseline == "no_trade" else baseline
    assert_causal_strategy(grid, instrument, strategy_fn, param_grid[probe])

    slip = instrument.default_slippage_ticks
    worlds = {"base": GenericFriction(), "half_edge": GenericFriction(half_edge=True),
              "stress_fee": GenericFriction(fee_per_unit_rt=instrument.stress_fee_per_unit_rt),
              "slippage_1x": GenericFriction(slippage_ticks=slip),
              "slippage_2x": GenericFriction(slippage_ticks=2 * slip),
              "target_first": GenericFriction(stop_first=False)}
    stresses = tuple(name for name in worlds if name != "base")
    design = dict(baseline=baseline, eras=eras, warmup_end_date=warmup_end_date, delta_min=delta_min,
                  blocks=blocks, B=B, horizon=horizon, seed=seed, layout=grid_layout, account=asdict(account_cfg),
                  symbol=instrument.symbol, instrument=asdict(instrument), sleeves=sleeve_names,
                  relative_half_edge=relative_half_edge, require_secondary=require_secondary,
                  max_ruin_prob=max_ruin_prob, max_outlay=max_outlay, worlds={k: asdict(v) for k, v in worlds.items()})
    resolved_sha = resolve_code_version(git_sha, allow_non_decision_unknown=allow_non_decision_unknown)
    ledger = stats.TrialLedger(ledger_path)
    ledger.seed_prior_trials(prior_trials={})
    trials, cells, haircut, ambiguous = {}, {}, {}, {}
    main = blocks[0]
    try:
        for arm, params in param_grid.items():
            trials[arm] = ledger.preregister(study_id, arm, dict(params=params, **design), dataset, git_sha=resolved_sha)
        for series, market in grids.items():
            dates = np.asarray(market.dates)
            sessions = {era: np.flatnonzero((dates >= max(start, warmup_end_date)) & (dates <= end))
                        for era, (start, end) in eras.items()}
            scenarios = worlds if series == "primary" else {"base": worlds["base"]}
            tables = {}
            for arm, params in param_grid.items():
                events = strategy_fn(market, instrument, params)
                tables[arm], cuts = _price(market, instrument, events, sleeve_names, scenarios, sessions,
                                           warmup_end_date, relative_half_edge, account_cfg.allow_short)
                if series == "primary":
                    haircut[arm] = cuts
                    ambiguous[arm] = int(tables[arm]["base"][2][:, 7].sum())
            for era, indices in sessions.items():
                for L in (blocks if series == "primary" else (main,)):
                    paths = stats.era_bootstrap_paths(len(indices), L, horizon=horizon, stride=horizon, B=B, seed=seed)
                    years = indices[paths]
                    for name, friction in scenarios.items():
                        if L != main and name != "base":
                            continue
                        fees = {k: v for k, v in asdict(friction).items() if k.startswith("fee_") and v is not None}
                        cells[series, name, era, L] = _compare(
                            years, tables, name, market, instrument, replace(account_cfg, **fees), baseline)

        def row(arm, era, L=main, world="base", series="primary"):
            return cells[series, world, era, L][arm]

        def evidence(r):
            return dict(mean=r["delta"], adj_lower=r["adj_lower"], upper=r["ci90"][1])

        gains = {a: min(row(a, e)["delta"] for e in eras) for a in (*candidates, baseline)}
        layout = np.asarray(grid_layout, dtype=object)
        deltas = np.array([gains.get(a, np.nan) for a in layout.flat]).reshape(layout.shape)
        verdicts = {}
        for arm in candidates:
            coords = np.argwhere(layout == arm)
            neighbors = len(coords) == 1 and stats.adjacent_grid_check(deltas, tuple(coords[0]))
            primary = {e: {L: evidence(row(arm, e, L)) for L in blocks} for e in eras}
            secondary = {e: row(arm, e, series="secondary")["delta"] for e in eras} if secondary_grid else None
            stressed = {s: {e: dict(net_cash=row(arm, e, world=s)["mean"], delta=row(arm, e, world=s)["delta"])
                            for e in eras} for s in stresses}
            risk = {e: dict(cand=row(arm, e), base=row(baseline, e)) for e in eras}
            verdicts[arm] = stats.evaluate_verdict(
                delta_min, primary, secondary, stressed, risk, neighbors, eras=tuple(eras), blocks=blocks,
                stresses_list=stresses, require_secondary=require_secondary,
                max_ruin_prob=max_ruin_prob, max_outlay=max_outlay)
        strength = (stats.KEEP, stats.INSUFFICIENT, stats.CHANGE)
        lead = max(candidates, key=lambda a: (strength.index(verdicts[a][0]), gains[a]))
        for arm in param_grid:
            verdict = "BASELINE" if arm == baseline else verdicts[arm][0]
            receipt = ledger.complete(trials[arm], {e: row(arm, e)["delta"] for e in eras}, verdict)
            del trials[arm]
    except Exception:
        for trial in trials.values():
            ledger.complete(trial, {}, "FAILED", status="FAILED")
        raise

    result = dict(study_id=study_id, **design, lead=lead, verdict=verdicts[lead][0], verdicts=verdicts,
                  haircut=haircut, ambiguous=ambiguous, n_trials=receipt["n_trials"], ledger_head=ledger.verify_chain(),
                  rows=[dict(series=s, scenario=w, era=e, L=L, arm=a, **r)
                        for (s, w, e, L), arms in cells.items() for a, r in arms.items()])
    if report_out is not None:
        _write_report(result, Path(report_out))
    return result


def _write_report(result, path):
    lead = result["lead"]
    lines = [f"# {result['study_id']} decision report", "",
             f"**{result['verdict']}** for {lead} vs {result['baseline']} on {result['symbol']}.",
             f"After-tax USD per {result['horizon']} sessions, {result['B']} paired resamples. "
             f"Minimum gain is ${result['delta_min']:,.2f}.", "", "## Decisions", ""]
    for arm, (verdict, reasons) in result["verdicts"].items():
        lines.append(f"- {arm} **{verdict}** ({result['ambiguous'][arm]} ambiguous bars). " + ". ".join(reasons))
    lines += ["", "## Paired results", "",
              "| Arm | Series | Scenario | Era | Block | Net | Gain | 90% CI | Adjusted lower | p adj | Ruin | Worst 5% outlay |",
              "|---|---|---|---|---:|---:|---:|---|---:|---:|---:|---:|"]
    for r in result["rows"]:
        if r["arm"] == result["baseline"]:
            continue
        lo, hi = r["ci90"]
        lines.append(f"| {r['arm']} | {r['series']} | {r['scenario']} | {r['era']} | {r['L']} "
                     f"| {r['mean']:,.2f} | {r['delta']:+,.2f} | [{lo:+,.2f}, {hi:+,.2f}] "
                     f"| {r['adj_lower']:+,.2f} | {r['p_adj']:.3f} | {r['p_ruin']:.2%} | {r['worst5_outlay']:,.2f} |")
    lines += ["", "## Realized half-edge haircut", "",
              "| Arm | Era | Sleeve | Trades | Haircut |", "|---|---|---|---:|---:|"]
    for arm, era_cuts in result["haircut"].items():
        for era, sleeves in era_cuts.items():
            for sleeve, h in sleeves.items():
                pct = f"{h['haircut_pct']:.1f}%" if isfinite(h["haircut_pct"]) else "n/a"
                lines.append(f"| {arm} | {era} | {sleeve} | {h['n']} | {pct} |")
    lines += ["", f"Ledger head after {result['n_trials']} closed trials", "", result["ledger_head"], ""]
    text = "\n".join(lines)
    if _sanitize_text(text) != text:
        raise ValueError("Refusing to write report containing private identifiers")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
