"""Preregistered prop-firm studies on the development feeds."""
from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict, replace
import json
import math
import os
from pathlib import Path

import numpy as np

from . import data, datasets, lucid_bridge as lucid, mffu_sim, registry, stats, studies
from .gate_b_verify import _sanitize_text
from .instruments import load_instrument, round_trip_fee, to_ticks
from .optimizer import resolve_code_version
from .signals import compute_yardstick


SCOPE = {
    "phase1": (("lucid",), ("MNQ",)),
    "phase2": (("boxcar", "combined", "mffu"), ("MNQ",)),
    "phase3": (("lucid", "boxcar", "mffu"), ("MES", "MGC")),
}
INDEX_ERAS = {"era_2020_2023": ("2020-01-01", "2023-12-31"),
              "era_2024_2026": ("2024-01-01", data.RESEARCH[0])}
GOLD_ERAS = {"era_2023_2024": ("2023-05-14", "2024-12-31"),
             "era_2025_2026": ("2025-01-01", data.RESEARCH[0])}


def resolve_economics(firm, symbol):
    instrument = load_instrument(symbol)
    if firm == "mffu":
        profile = mffu_sim.MFFU["eval"]
        firm_fee = profile["published_rt_fee_usd"]
        fee = profile["fee_promo_usd"]
        economics = asdict(mffu_sim.MffuPolicy())
        economics.update(max_micros=profile["max_micros"], max_exit_m=mffu_sim.SAFETY_FLAT)
    else:
        fleet = studies.FLEETS[firm]
        profile = studies.BOXCAR.eval if firm == "boxcar" else studies.LUCID.eval
        firm_fee = profile.verified_rt_fee_usd
        fee = fleet["lucid_eval_fee"]
        economics = dict(**fleet, max_micros=profile.max_micros, max_exit_m=lucid.MAX_EXIT_M,
                         opening_wallet=studies.OPENING_WALLET, settlement_days=studies.LUCID.funded.settlement_lag_sessions,
                         eval_fee_provenance="standard" if firm == "lucid" else "Boxcar provisional",
                         fee_verified=firm == "lucid" and symbol == "MNQ")
    base = max(round_trip_fee(instrument, 0, 0, 1), firm_fee)
    stress = max(instrument.stress_fee_per_unit_rt, 3.30)
    slip = instrument.default_slippage_ticks
    standard = dict(rt_fee=base, eval_fee=fee, slip_ticks=0)
    if firm == "combined":
        standard["boxcar_eval_fee"] = fleet["boxcar_eval_fee"]
    scenarios = {
        "base": standard,
        "half_edge": dict(standard, half_edge=True),
        "stress_fee": dict(standard, rt_fee=stress),
        "track2_1x": dict(standard, slip_ticks=slip),
        "track2_2x": dict(standard, slip_ticks=2 * slip),
        "target_first": dict(standard, stop_first=False),
    }
    if firm in ("lucid", "combined"):
        scenarios["promo_127"] = dict(standard, eval_fee=lucid.LUCID_PROMO_FEE)
        scenarios["list_223"] = dict(standard, eval_fee=lucid.LUCID_LIST_STRESS_FEE)
    elif firm == "boxcar":
        scenarios["promo_145"] = dict(standard, eval_fee=profile.fee_promo_sensitivity_usd)
    if symbol == "MNQ":
        scenarios["measured_1"] = dict(standard, friction="measured_1")
    return dict(economics, eval_fee=fee, base_rt_fee=base, stress_rt_fee=stress,
                default_slippage_ticks=slip, cost_scenarios=scenarios)


def _feeds(symbol):
    if symbol == "MNQ":
        return dict(primary=data.UNADJ_DEV.name, secondary=data.NT_BACKADJ_DEV.name)
    mes, mes_unadj, mgc = datasets.PHASE3_BARS
    feeds = dict(primary="phase3/" + (mes if symbol == "MES" else mgc), mnq=data.UNADJ_DEV.name)
    if symbol == "MES":
        feeds["secondary"] = "phase3/" + mes_unadj
    return feeds


def _validate_grid(arms, layout):
    """A neighbor changes one ordered control. Include policy overrides in the count."""
    values = {a: {**p, **{f"policy.{k}": v for k, v in arms.get("arm_policies", {}).get(a, {}).items()}}
              for a, p in arms["param_grid"].items()}
    keys = set().union(*values.values())
    if any(p.keys() != keys for p in values.values()):
        raise ValueError("All arms must specify the same controls")
    mirrored = {f"policy.{k}" for k in keys if f"policy.{k}" in keys
                and all(p[k] == p[f"policy.{k}"] for p in values.values())}
    varying = [k for k in keys - mirrored if any(p[k] != values[layout.flat[0]][k] for p in values.values())]
    axes = [axis for axis, n in enumerate(layout.shape) if n > 1]
    if len(varying) != len(axes):
        raise ValueError("Expected one free parameter per grid axis, at most two")
    for k in varying:
        ordered = False
        for axis in axes:
            lines = np.moveaxis(layout, axis, -1).reshape(-1, layout.shape[axis])
            levels = [values[a][k] for a in lines[0]]
            if any([values[a][k] for a in line] != levels for line in lines[1:]):
                continue
            if "cap" in k or "target_ticks" in k:
                levels = [math.inf if x == 0 else x for x in levels]
            if (all(x < y for x, y in zip(levels, levels[1:]))
                    or all(x > y for x, y in zip(levels, levels[1:]))):
                axes.remove(axis)
                ordered = True
                break
        if not ordered:
            raise ValueError("Grid must be monotonic along each parameter axis")


def build_prop_reservation_payload(param_grid, grid_layout, mode="standalone", *, phase, firm, symbol,
                                   mechanism_key, delta_min, max_ruin_prob, max_outlay,
                                   hypothesis_family=registry.MNQ_FAMILY, exploratory_transfer=False,
                                   B=1000, seed=20261222, warmup_sessions=0, eras=None, horizon=252,
                                   bootstrap_stride=None, outlay_budget=0.0, arm_policies=None,
                                   required_minutes=(), blocks=stats.BLOCKS):
    """Canonical --params-json for both host admission and scoring."""
    phase = registry.normalize_phase(phase)
    if not isinstance(hypothesis_family, str):
        raise ValueError("Expected a named hypothesis_family")
    hypothesis_family = registry.normalize_mechanism_key(hypothesis_family)
    firms, symbols = SCOPE[phase]
    if firm not in firms or symbol not in symbols or (symbol != "MNQ" and mode != "standalone"):
        raise ValueError(f"Unsupported study: {phase} {firm} {symbol} {mode}")
    layout = np.asarray(grid_layout, dtype=object)
    if not 1 <= len(param_grid) <= 4 or layout.ndim not in (1, 2) or sorted(layout.flat) != sorted(param_grid):
        raise ValueError("Expected 1..4 arms, each once in a grid of at most two dimensions")
    if "mnq" in param_grid or "incumbent_mffu_v3" in param_grid:
        raise ValueError("Reserved diagnostic or incumbent name")
    if firm == "mffu" and arm_policies:
        raise ValueError("MFFU v3 uses fixed preset 21")
    if hypothesis_family != registry.MNQ_FAMILY and (mode == "composite" or arm_policies or phase == "phase1"):
        raise ValueError("Incumbent descendants must share the incumbent family")
    arms = lucid.build_policy_reservation_payload(param_grid, grid_layout, mode, arm_policies=arm_policies,
                                                  horizon=horizon, bootstrap_stride=bootstrap_stride,
                                                  outlay_budget=outlay_budget, max_outlay=max_outlay)
    if firm == "mffu":
        del arms["arm_policies"]
    _validate_grid(arms, layout)
    thresholds = {k: lucid._as_real_float(v, k) for k, v in
                  dict(delta_min=delta_min, max_ruin_prob=max_ruin_prob, max_outlay=max_outlay).items()}
    if not (delta_min > 0 and 0 < max_ruin_prob <= 1 and max_outlay > 0):
        raise ValueError("Invalid thresholds")
    economics = resolve_economics(firm, symbol)
    bounds = eras or (GOLD_ERAS if symbol == "MGC" else INDEX_ERAS)
    return dict(phase=phase, firm=firm, symbol=symbol, mechanism_key=registry.normalize_mechanism_key(mechanism_key),
                hypothesis_family=hypothesis_family, exploratory_transfer=exploratory_transfer, arms=arms,
                thresholds=thresholds, feeds=_feeds(symbol), era_bounds={e: tuple(pair) for e, pair in bounds.items()},
                warmup_sessions=lucid._as_int(warmup_sessions, "warmup_sessions"), required_minutes=list(required_minutes),
                cost_scenarios=economics.pop("cost_scenarios"), economics=economics,
                B=lucid._as_int(B, "B", minimum=2), seed=lucid._as_int(seed, "seed"), horizon=horizon,
                blocks=list(blocks), bootstrap_stride=bootstrap_stride or horizon, outlay_budget=float(outlay_budget))


def _verify_reservation(design, study_s, sha, ledger_path):
    phase = design["phase"]
    if os.environ.get("HARNESS_PHASE", phase) != phase or int(os.environ.get("HARNESS_STUDY_S", study_s)) != study_s:
        raise ValueError("Study phase or study_s differs from host")
    rid = os.environ.get("HARNESS_RESERVATION_ID")
    if not rid:
        raise ValueError("Scoring development files requires an open host reservation")
    info = registry.Phase1Registry(phase=phase).get_open_reservation(rid)
    if info is None:
        raise ValueError(f"No open reservation {rid}")
    expected = dict(study_s=study_s, code_version=sha, mechanism_key=design["mechanism_key"],
                    params_hash=registry.params_digest(design), **design["thresholds"])
    if info.get("pack_ledger_path"):
        expected["pack_ledger_path"] = str(Path(ledger_path).resolve())
    for key, value in expected.items():
        if info[key] != value:
            raise ValueError(f"Study {key} differs from open reservation")
    if Path(ledger_path).is_file():
        rows = stats._verified_rows(Path(ledger_path).read_bytes())
        if any(r.get("params", {}).get("reservation_id") == rid for r in rows):
            raise ValueError(f"Reservation {rid} already used in this ledger")
    hashes = datasets.verified_exam_hashes() if "exam_sha256" in design else datasets.verified_dataset_hashes(phase)
    if hashes != info["dataset_hashes"]:
        raise ValueError("Development files differ from reserved dataset_hashes")
    return info


def _load_grids(design):
    grids = {}
    for role, filename in design["feeds"].items():
        if filename == data.UNADJ_DEV.name:
            grid = data.load_unadj_dev(path=data.UNADJ_DEV)
        elif filename == data.NT_BACKADJ_DEV.name:
            grid = data.load_nt_backadj("research", path=data.NT_BACKADJ_DEV)
        else:
            primary = role == "primary"
            grid = data.load_instrument_bars(
                data.STATE_ROOT / "data" / filename, load_instrument(design["symbol"]),
                time_col="time" if primary else "ts", timestamp_mode="close" if primary else "open",
                price_adjustment="back_adjusted" if primary else "unadjusted",
            )
        grids[role] = grid
    return grids


def screen_sessions(grid, *, max_exit_m, required_minutes=(), news=False):
    """Filter against calendar endpoints and known exits before constructing any indicators."""
    if max(grid.dates) > data.RESEARCH[0]:
        raise data.QuarantineError("Study extends into the holdout")
    rows = np.arange(len(grid.days))
    keep = np.ones(len(rows), dtype=bool)
    for minute in (1, grid.session_end, max_exit_m, *required_minutes):
        col = np.minimum(minute, grid.session_end)
        for prices in (grid.O, grid.H, grid.L, grid.C):
            keep &= np.isfinite(prices[rows, col])
    if news:
        for d, day in enumerate(grid.dates):
            for release in mffu_sim.news_minutes(day):
                if release - 5 <= grid.session_end[d] and not all(
                        np.isfinite(a[d, release - 5]) for a in (grid.O, grid.H, grid.L, grid.C)):
                    keep[d] = False
    if keep.all():
        return grid
    fields = ("days", "O", "H", "L", "C", "V", "ref", "session_end", "is_shortened")
    return replace(grid, dates=np.asarray(grid.dates)[keep].tolist(), **{f: getattr(grid, f)[keep] for f in fields})


def _sessions(grids, design):
    warmup, eras = design["warmup_sessions"], design["era_bounds"]
    sessions, counts = {}, {}
    for role, grid in grids.items():
        dates = np.asarray(grid.dates)
        if warmup >= len(dates):
            raise ValueError(f"No scored {role} sessions after warmup")
        active = np.arange(len(dates)) >= warmup
        sessions[role] = {e: np.flatnonzero(active & (dates >= start) & (dates <= end))
                          for e, (start, end) in eras.items()}
    for era, indices in sessions["primary"].items():
        if len(indices) < max(design["blocks"]):
            raise ValueError(f"Insufficient primary sessions in {era}")
        if design["symbol"] == "MNQ" and len(sessions["secondary"][era]) < design["blocks"][0]:
            raise ValueError(f"Insufficient secondary sessions in {era}")
    if design["symbol"] == "MES":
        sessions["primary_overlap"] = {}
        counts["confirmation"] = {}
        for era, idx in sessions["primary"].items():
            sec = sessions["secondary"][era]
            common, ip, isec = np.intersect1d(np.asarray(grids["primary"].dates)[idx],
                                               np.asarray(grids["secondary"].dates)[sec], return_indices=True)
            ok = common >= "2025-05-21"
            common = common[ok]
            counts["confirmation"][era] = dict(aligned_sessions=len(common),
                                               first=common[0] if len(common) else None,
                                               last=common[-1] if len(common) else None)
            sessions["primary_overlap"][era] = idx[ip[ok]]
            sessions["secondary"][era] = sec[isec[ok]]
        if max(map(len, sessions["secondary"].values())) < design["blocks"][0]:
            raise ValueError("Insufficient common MES sessions after warmup")
    for role, grid in grids.items():
        counts[role] = dict(warmup=warmup, usable=len(grid.dates), scored={e: len(i) for e, i in sessions[role].items()})
    return sessions, counts


def _daily_net(grid, indices, events, paths, rt_fee):
    daily = {grid.dates[d]: None for d in indices}
    inst = load_instrument(grid.symbol)
    for k in studies.one_micro_trades(events, paths):
        date = grid.dates[int(events[k, 0])]
        if date in daily:
            ticks = to_ticks(paths[k, 2], inst.tick_size)
            daily[date] = (daily[date] or 0.0) + ticks * (inst.tick_size * inst.point_value) - rt_fee
    return daily


def diversification(candidate, mnq):
    """One-contract net per common date. None denotes no trade, distinct from a scratch."""
    dates = sorted(candidate.keys() & mnq.keys())
    c, m = [{d for d in dates if series[d] is not None} for series in (candidate, mnq)]
    x, y = (np.array([series[d] or 0.0 for d in dates]) for series in (candidate, mnq))
    corr = float(np.corrcoef(x, y)[0, 1]) if len(dates) > 1 and x.std() and y.std() else None
    return dict(aligned_sessions=len(dates), candidate_days=len(c), mnq_days=len(m), overlap_days=len(c & m),
                mnq_losing_days=int((y < 0).sum()), overlap_rate=len(c & m) / len(c) if c else None,
                jaccard=len(c & m) / len(c | m) if c | m else None, daily_net_corr=corr,
                cond_pnl_on_mnq_losing_days=float(x[y < 0].mean()) if (y < 0).any() else None)


def _score(grids, sessions, design, strategy_fn, policies, study_s, descendant):
    symbol, firm = design["symbol"], design["firm"]
    economics = design["economics"]
    mffu = firm == "mffu"
    simulator = mffu_sim.simulate_mffu_batch if mffu else None
    if not mffu and design["phase"] != "phase1":
        simulator = lucid.simulate_fleet_batch
    scenarios = design["cost_scenarios"]
    params = design["arms"]["param_grid"]
    incumbent = ("incumbent_mffu_v3" if mffu else "incumbent_v9") if symbol == "MNQ" else None
    horizon, blocks = design["horizon"], design["blocks"]
    cells, yearly, daily = {}, {}, {}
    for role, grid in grids.items():
        yard = compute_yardstick(grid)
        instrument = load_instrument(grid.symbol)
        tape = {}
        if incumbent or role == "mnq":
            tape[incumbent or "mnq"] = lucid.build_phase1_tape(grid, yard, None, mode="incumbent")
        if role != "mnq":
            for arm, p in params.items():
                raw_ev = np.asarray(strategy_fn(grid, instrument, p))
                if raw_ev.size and not np.issubdtype(raw_ev.dtype, np.integer):
                    raise ValueError("Generic decisions must use whole ticks and integer minutes")
                events = lucid.normalize_generic_events(raw_ev).copy()
                if np.any(events[:, 1] >= events[:, 6]):
                    raise ValueError("Scheduled exit must follow the decision")
                end = np.minimum(grid.session_end[events[:, 0]], economics["max_exit_m"])
                events[:, 6] = np.minimum(events[:, 6], end)
                events = events[events[:, 1] < end]
                tape[arm] = lucid.build_phase1_tape(grid, yard, events, mode=design["arms"]["mode"])
        scored = np.concatenate(list(sessions[role].values()))
        mask = np.isin(np.arange(len(grid.days)), scored)
        worlds = scenarios if role == "primary" else {"base": scenarios["base"]}
        for name, scenario in worlds.items():
            priced = {}
            for arm, (eo, events, flags, names) in tape.items():
                sc = resolve_economics(firm, "MNQ")["cost_scenarios"]["base"] if role == "mnq" else scenario
                limits = mffu_sim.news_flatten_m(grid.dates, events, grid.O) if mffu else None
                paths, ev, _ = lucid.price_phase1_tape(
                    grid, yard, eo, events, flags, names, sc, warmup_end_date=grid.dates[design["warmup_sessions"]],
                    max_exit_m=economics["max_exit_m"], max_micros=economics["max_micros"],
                    instrument=None if sc.get("friction") else instrument, news_flatten_m=limits,
                )
                if name == "base" and role != "secondary" and symbol != "MNQ":
                    daily[arm] = _daily_net(grid, scored, events, paths, sc["rt_fee"])
                if role == "mnq":
                    continue
                if mffu:
                    policy = mffu_sim.MffuPolicy()
                else:
                    policy = (lucid.lucid_phase1_policy() if arm == incumbent else policies[arm])._replace(
                        **dict(studies.FLEETS[firm], lucid_eval_fee=sc["eval_fee"], real_rt_fee=sc["rt_fee"]))
                priced[arm] = (yard, eo, events, paths, ev, policy)
                if name == "base" and role == "primary":
                    diagnostics = lucid._yearly_diagnostics(grid, *priced[arm], mask, simulate=simulator)
                    if not np.isfinite(diagnostics["n_eff_nw"]):
                        diagnostics["n_eff_nw"] = None
                    yearly[arm] = diagnostics
            if role == "mnq":
                continue
            series = [role]
            if role == "primary" and symbol == "MES" and name == "base":
                series.append("primary_overlap")
            for feed in series:
                for era, idx in sessions[feed].items():
                    lengths = blocks if feed == "primary" and name == "base" else blocks[:1]
                    for L in lengths:
                        if len(idx) < L:
                            continue
                        years = idx[stats.era_bootstrap_paths(len(idx), L, horizon=horizon, B=design["B"],
                                                             stride=design["bootstrap_stride"], seed=design["seed"])]
                        cash, rows = {}, {}
                        for arm, args in priced.items():
                            cash[arm], rows[arm] = lucid._simulate_fleet_matrix(years, *args, simulate=simulator)
                        cells[feed, name, era, L] = lucid._paired_cell(
                            cash, rows, params, horizon, incumbent, include_incumbent_vs_zero=design["phase"] == "phase2")
                        del years
    mandatory = tuple(s for s in scenarios if s not in ("base", "promo_127", "promo_145", "target_first", "measured_1"))
    lead, verdicts = lucid._study_verdicts(
        cells, params, np.asarray(design["arms"]["grid_layout"], dtype=object), tuple(design["era_bounds"]),
        blocks, mandatory, registry.alpha_for_study(study_s), **design["thresholds"],
        outlay_budget=design["outlay_budget"], descendant=descendant, incumbent=incumbent,
        require_secondary=symbol == "MNQ",
    )
    orthogonal = {a: diversification(daily[a], daily["mnq"]) for a in params} if symbol != "MNQ" else {}
    return lead, verdicts, cells, yearly, orthogonal


def _coverage(design, news, verdict, synthetic):
    coverage = {"MNQ": "FULL_DUAL_FEED", "MES": "PROVISIONAL_PARTIAL_CONFIRMATION",
                "MGC": "PROVISIONAL_SINGLE_FEED"}[design["symbol"]]
    restrictions = [] if coverage == "FULL_DUAL_FEED" else [coverage]
    if news == "INCOMPLETE_HISTORICAL_NEWS":
        restrictions.append("PROVISIONAL_INCOMPLETE_NEWS")
    if design["exploratory_transfer"]:
        restrictions.append("EXPLORATORY_TRANSFER")
    if synthetic:
        restrictions.append("SYNTHETIC")
    return dict(evidence_coverage=coverage, restrictions=restrictions, news_coverage_status=news,
                actionable_change=verdict.startswith("CHANGE") and not restrictions)


def run_prop_study(study_id, primary_grid, strategy_fn, param_grid, grid_layout, *, phase="phase1", firm="lucid",
                   symbol="MNQ", study_s, ledger_path, delta_min, max_ruin_prob, max_outlay, mechanism_key=None,
                   secondary_grid=None, mnq_grid=None, report_out=None, report_path=None, git_sha=None,
                   allow_small_b_synthetic=False, relative_half_edge=False, price_level_dependent=False, **options):
    """Use primary_grid=None for a reserved study. Explicit grids are for synthetic checks."""
    phase = registry.normalize_phase(phase)
    report = report_out or report_path
    thresholds = dict(delta_min=delta_min, max_ruin_prob=max_ruin_prob, max_outlay=max_outlay)
    if phase == "phase1" and mechanism_key is None and firm == "lucid" and symbol == "MNQ":
        return lucid.run_phase1_lucid_study(
            study_id, primary_grid, strategy_fn, param_grid, grid_layout, study_s=study_s,
            ledger_path=ledger_path, secondary_grid=secondary_grid, git_sha=git_sha, report_out=report,
            allow_small_b_synthetic=allow_small_b_synthetic, **thresholds, **options)
    design = build_prop_reservation_payload(param_grid, grid_layout, phase=phase, firm=firm, symbol=symbol,
                                            mechanism_key=mechanism_key or study_id, **thresholds, **options)
    synthetic = primary_grid is not None and allow_small_b_synthetic and not os.getenv("HARNESS_RESERVATION_ID")
    if not synthetic and (design["B"] < registry.min_bootstrap_for_study(study_s)
                          or tuple(design["blocks"]) != stats.BLOCKS or design["horizon"] != stats.HORIZON):
        raise ValueError("Decision studies require minimum B, both block lengths and a 252-session horizon")
    if not synthetic:
        expected_eras = GOLD_ERAS if symbol == "MGC" else INDEX_ERAS
        if design["era_bounds"] != expected_eras:
            raise ValueError("Decision studies require both preregistered eras")
    resolved_sha = resolve_code_version(git_sha)
    info = {} if synthetic else _verify_reservation(design, study_s, resolved_sha, ledger_path)
    if synthetic:
        grids = {k: g for k, g in dict(primary=primary_grid, secondary=secondary_grid, mnq=mnq_grid).items() if g is not None}
    else:
        if any(g is not None for g in (primary_grid, secondary_grid, mnq_grid)):
            raise ValueError("Reserved studies must use the host-bound files")
        grids = _load_grids(design)
    if grids.keys() != design["feeds"].keys():
        raise ValueError(f"Expected exactly the preregistered feeds {design['feeds']}")
    dropped = {}
    for role, raw in grids.items():
        if raw.symbol != ("MNQ" if role == "mnq" else symbol):
            raise ValueError(f"Unexpected symbol for {role}")
        if raw.price_adjustment == "back_adjusted" and (relative_half_edge or price_level_dependent):
            raise ValueError("Back-adjusted feeds require relative_half_edge=False and price-independent evidence")
        minutes = list(design["required_minutes"]) if role != "mnq" else []
        if raw.symbol == "MNQ":
            minutes.extend((1095, 1096, 1290, 1291))
        grid = screen_sessions(raw, max_exit_m=design["economics"]["max_exit_m"], news=firm == "mffu",
                               required_minutes=minutes)
        grids[role] = grid
        dropped[role] = sorted(set(raw.dates) - set(grid.dates))
    sessions, counts = _sessions(grids, design)
    registry.check_bootstrap_memory(design["B"], max(len(i) for group in sessions.values() for i in group.values()),
                                    design["horizon"], design["bootstrap_stride"])
    news = None
    if firm == "mffu":
        dates = [grids[r].dates[d] for r in grids for idx in sessions[r].values() for d in idx]
        news = mffu_sim.news_coverage_status(min(dates), max(dates))
    instrument = load_instrument(symbol)

    def bound_strategy(grid, instrument, params):
        controls = deepcopy(params)
        events = strategy_fn(grid, instrument, controls)
        if controls != params:
            raise ValueError("Strategy changed its registered parameters")
        return events

    causality = {}
    for role, grid in grids.items():
        if role == "mnq":
            continue
        causality[role] = {}
        for arm, params in param_grid.items():
            causality[role][arm] = lucid.verify_causality_suite(grid, instrument, bound_strategy, params)
            if grid.price_adjustment == "back_adjusted":
                # A whole-tick shift that also moves round-number price levels.
                shift = 12347 * instrument.tick_size
                shifted = replace(grid, **{k: getattr(grid, k) + shift for k in ("O", "H", "L", "C")})
                if not np.array_equal(bound_strategy(grid, instrument, params), bound_strategy(shifted, instrument, params)):
                    raise ValueError("Back-adjusted strategy decisions depend on absolute price levels")
    policies, _ = lucid.resolve_arm_policies(param_grid, arm_policies=options.get("arm_policies"))
    dataset_id = " + ".join(g.dataset_id for g in grids.values())
    if _sanitize_text(f"{study_id} {dataset_id}") != f"{study_id} {dataset_id}":
        raise ValueError("Private identifiers in study metadata")
    ledger = stats.TrialLedger(path=ledger_path)
    descendant = design["hypothesis_family"] == registry.MNQ_FAMILY
    prior = registry.PRIOR_MNQ_TRIALS if descendant else {}
    registry.check_prior_trials(design["hypothesis_family"], ledger.seed_prior_trials(prior)["n_trials"])
    trials = {}
    try:
        provenance = dict(design=design, study_s=study_s, dataset_hashes=info.get("dataset_hashes", {}),
                          quote_hashes=info.get("quote_hashes", {}), reservation_id=info.get("reservation_id"))
        for arm in param_grid:
            trials[arm] = ledger.preregister(study_id, arm, provenance, dataset_id, git_sha=resolved_sha)
        lead, verdicts, cells, yearly, diagnostics = _score(grids, sessions, design, bound_strategy, policies,
                                                          study_s, descendant)
        for arm in param_grid:
            metrics = _coverage(design, news, verdicts[arm][0], synthetic)
            for era in design["era_bounds"]:
                row = cells["primary", "base", era, design["blocks"][0]][arm]
                metrics[f"{era}/mean_yr"] = row["mean"]
                metrics[f"{era}/mean_day"] = row["mean_per_day"]
            receipt = ledger.complete(trials[arm], metrics, verdicts[arm][0])
            del trials[arm]
    except Exception:
        for tid in trials.values():
            ledger.complete(tid, {}, "FAILED", status="FAILED")
        raise
    result = dict(study_id=study_id, phase=phase, firm=firm, symbol=symbol, lead=lead, verdict=verdicts[lead][0],
                  verdicts={k: dict(verdict=v, reasons=r) for k, (v, r) in verdicts.items()},
                  **_coverage(design, news, verdicts[lead][0], synthetic), **provenance,
                  alpha_s=registry.alpha_for_study(study_s), git_sha=resolved_sha, dataset_id=dataset_id,
                  ledger_head=ledger.verify_chain(), n_trials=receipt["n_trials"], causality=causality,
                  yearly_diagnostics=yearly, mnq_diagnostics=diagnostics, session_counts=counts, dropped=dropped,
                  rows=[dict(series=f, scenario=s, era=e, L=L, arm=a, **row)
                        for (f, s, e, L), group in cells.items() for a, row in group.items()])
    if report is not None:
        _write_report(result, Path(report))
    return result


def _write_report(result, path):
    r = result
    lines = [
        f"# {r['phase']} · {r['study_id']}", "",
        f"- Firm `{r['firm']}` · Instrument `{r['symbol']}` · Lead `{r['lead']}`",
        f"- Statistical verdict `{r['verdict']}` · Evidence coverage `{r['evidence_coverage']}`",
        f"- Actionable change `{r['actionable_change']}` · Restrictions {', '.join(r['restrictions']) or 'none'}",
        f"- News coverage `{r['news_coverage_status'] or 'not applicable'}`",
        f"- Study {r['study_s']} · Family threshold {r['alpha_s']} · Commit `{r['git_sha']}`",
        f"- Ledger head `{r['ledger_head']}`", "",
        "## Bank-settled after-tax owner cash", "",
        "| Feed | Era | Block | Scenario | Arm | Cash | Per day | Ruin | Worst 5% outlay | Gain vs incumbent | Adjusted p vs incumbent | Adjusted p vs zero | 90% interval vs incumbent | 90% interval vs zero |",
        "|---|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in r["rows"]:
        lines.append("| " + " | ".join(str(row.get(k, "—")) for k in (
            "series", "era", "L", "scenario", "arm", "mean", "mean_per_day", "p_ruin", "worst5_outlay",
            "delta_vs_inc", "p_adj_vs_inc", "p_adj_vs_zero", "ci90_vs_inc", "ci90_vs_zero")) + " |")
    if r["symbol"] == "MES":
        lines += ["", "Secondary confirmation covers only common sessions from 2025-05-21 through 2026-07-31.",
                  "Earlier sessions and eras have no independent confirmation."]
    for title, keys in [
        ("Decisions", ("verdicts",)),
        ("Registered design, costs and provenance", ("design", "dataset_hashes", "quote_hashes")),
        ("Feed coverage and causality", ("session_counts", "dropped", "causality")),
        ("MNQ diversification · one micro per non-overlapping trade", ("mnq_diagnostics",)),
        ("Calendar years and independent annual cohorts", ("yearly_diagnostics",)),
    ]:
        lines += ["", "## " + title, "", "```json", json.dumps({k: r[k] for k in keys}, indent=2, allow_nan=False), "```"]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
