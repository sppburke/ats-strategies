"""Pre-registered Q1-Q3 studies, the Gate D receipt and the V1 decision report (SPEC 3-5, PLAN milestone 4).

A study registers its arms in the trial ledger before it simulates anything, runs every arm of a cell on the same
resampled years, and saves one JSON file under reports/. A saved file with the same design is reused, so an interrupted
sweep resumes at the study it was in. Cash is after-tax, bank-settled dollars per fleet per year, not per slot.

    PYTHONPATH=src scripts/sandbox.sh --mode=build python3 -m harness.studies gate-d
    PYTHONPATH=src scripts/sandbox.sh --mode=sweep python3 -m harness.studies all --B 1000
"""
import argparse
import fcntl
import hashlib
import os
import json
import math
import re
import subprocess
from datetime import date, datetime, timedelta, timezone
from functools import cache
from itertools import pairwise
from pathlib import Path
from typing import NamedTuple

import numpy as np
import pyarrow.parquet as pq

from harness import datasets, stats, tbbo
from harness.data import MNQ_PACK, RESEARCH, ROOT, BarGrid, QuarantineError, load_nt_backadj, load_unadj_dev
from harness.fleet_sim import (FLEET_COLUMNS, FleetPolicy, diagnose_v9_stuck_accounts, load_firm_spec,
                               precompute_eval_outcomes, precompute_funded_paths, simulate_fleet_batch)
from harness.gate_b_verify import _sanitize_text
from harness.registry import params_digest
from harness.signals import VORB, build_events, compute_yardstick
from harness.stats import CHANGE, HORIZON, INSUFFICIENT, KEEP, TrialLedger

REPORTS = MNQ_PACK / "reports" if (MNQ_PACK / "reports").exists() else ROOT / "reports"
OUTPUTS = {"gate-d": "gate_d_tbbo_receipt.json", "q1": "q1_results.json", "q2": "q2_results.json",
           "q3": "q3_results.json", "report": "V1_DECISION_REPORT.md"}
GATE_D_SCHEMA = "gate_d_tbbo.v1"

PRIMARY, SECONDARY = "unadj_dev", "nt_backadj"
ERAS = {
    "era_2020_2023": ("2020-05-26", "2023-12-31"),
    "era_2024_2026": ("2024-01-01", "2026-07-31"),
    "full_dev": ("2019-11-25", "2026-07-31"),
}
SCORED = ("era_2020_2023", "era_2024_2026")
SEED = 20261222
MAIN_BLOCK, SECOND_BLOCK = 21, 63
BLOCKS = (MAIN_BLOCK, SECOND_BLOCK)

LUCID, BOXCAR = load_firm_spec("lucidpro_50k_dll_off.json"), load_firm_spec("boxcarprime_50k.json")
OPENING_WALLET = 5000.0
# The two contracts differ only in the evaluation fee, and slots 0-4 always pay `lucid_eval_fee`, so a Boxcar-only fleet
# is five slots at Boxcar's fee.
FLEETS = {
    "lucid": {"n_slots": 5, "lucid_eval_fee": LUCID.eval.fee_usd},
    "boxcar": {"n_slots": 5, "lucid_eval_fee": BOXCAR.eval.fee_usd},
    "combined": {"n_slots": 10, "lucid_eval_fee": LUCID.eval.fee_usd, "boxcar_eval_fee": BOXCAR.eval.fee_usd},
}
DELTA_MIN = {
    "Q1": {"lucid": 500.0, "boxcar": 500.0, "combined": 1000.0},
    "Q2": {"lucid": 1250.0, "boxcar": 1250.0, "combined": 2500.0},
}
STRENGTH = (KEEP, INSUFFICIENT, CHANGE)

MAX_CAP = -1.0  # fleet_sim's code for a request that waits for the payout's full cap
RESERVES = {  # kept above the buffer at payouts 1-5, ordered so that neighbors differ by one step
    "fixed_0": (0.0, 0.0, 0.0, 0.0, 0.0),
    "dynamic_0_1k_0": (0.0, 1000.0, 1000.0, 1000.0, 0.0),
    "fixed_1000": (1000.0, 1000.0, 1000.0, 1000.0, 0.0),
    "fixed_2000": (2000.0, 2000.0, 2000.0, 2000.0, 0.0),
}
REQUESTS = {"r500": 500.0, "r1000": 1000.0, "r1500": 1500.0, "r2000": 2000.0, "rmax": MAX_CAP}
Q1_LAYOUT = [[f"{reserve}_{request}" for request in REQUESTS] for reserve in RESERVES]
Q1_BASELINE, NO_DRAIN = "fixed_2000_r500", "fixed_2000_no_p5_drain"

MIN1_FRACTIONS = (0.00, 0.20, 0.25, 0.33, 1.00)
STUCK_ROOMS = {
    "fixed_$400": {"stuck_room_mode": 0, "stuck_room_fixed": 400.0},
    "scaled_5x_vorb_risk": {"stuck_room_mode": 1, "stuck_room_mult": 5.0},
    "fixed_$750": {"stuck_room_mode": 0, "stuck_room_fixed": 750.0},
}
Q2_LAYOUT = [[f"{fraction:.2f}/{room}" for room in STUCK_ROOMS] for fraction in MIN1_FRACTIONS]
Q2_BASELINE = "0.20/fixed_$400"

FEES = (1.00, 1.50, 2.00, 2.90, 3.30)
LADDER = (0, 1, 2, 3, 4, 6, 8, 10, 12)
PAUSE, STOP = 10, 15  # average ticks per round trip above which to pause new evaluations, and to stop
STOP_REASON, TARGET, TIMED_REASON = 1, 2, 3  # fleet_sim exit reasons: stop, limit target, timed/FPX exit
FRICTION_VERSION = 4


class Friction(NamedTuple):
    """What a round trip costs: dollars, adverse ticks on each market or stop order, and the edge assumed."""

    fee: float = 1.0
    vorb_ticks: float = 0.0
    vbreak2_ticks: float = 0.0
    half_edge: bool = False
    vorb_entry_only: bool = False
    vorb_timed_ticks: float | None = None
    vbreak2_timed_ticks: float | None = None
    vorb_stop_ticks: float | None = None
    vbreak2_stop_ticks: float | None = None


@cache
def _friction(**values):
    if values.keys() != set(Friction._fields) - {"half_edge", "vorb_entry_only"} or not all(
        type(x) in (int, float) and math.isfinite(x) for x in values.values()
    ):
        raise ValueError("Measured archive requires a finite fee and all per-leg costs")
    return Friction(**values)


def _measured_rungs():
    archive = tbbo.archive_fixtures()
    one = archive["MEASURED_1"]
    return {
        "measured_1": _friction(**one),
        "measured_1_vorb_low": _friction(**(one | {"vorb_ticks": archive["MEASURED_1_VORB_LOW"]})),
        "measured_1_vorb_high": _friction(**(one | {"vorb_ticks": archive["MEASURED_1_VORB_HIGH"]})),
        "measured_6": _friction(**archive["MEASURED_6"]),
    }


def __getattr__(name):
    if name == "VORB_P90":
        return tbbo.archive_fixtures()[name]
    if name == "SCENARIOS":
        return _scenarios()
    if name == "MEASURED_RUNGS":
        return _measured_rungs()
    if name in ("MEASURED_1", "MEASURED_6", "MEASURED_1_VORB_LOW", "MEASURED_1_VORB_HIGH"):
        return _measured_rungs()[name.lower()]
    raise AttributeError(name)


_HISTORICAL = {
    "base": Friction(),
    "all_in_2.00": Friction(2.0),
    "all_in_3.30": Friction(3.3),
    "half_edge": Friction(half_edge=True),
    "half_edge_2.00": Friction(2.0, half_edge=True),
    "track2_2tick": Friction(1.0, 2.0, 2.0),
    "track2_4tick": Friction(1.0, 4.0, 4.0),
}


def _scenarios():
    rungs = _measured_rungs()
    return _HISTORICAL | {name: rungs[name] for name in ("measured_1", "measured_6")}


class EraInputs(NamedTuple):
    """One bar series, ready to simulate."""

    grid: BarGrid
    A: np.ndarray  # yardstick by session
    eo: np.ndarray  # session d owns events E[eo[d]:eo[d + 1]]
    E: np.ndarray
    eras: dict  # era: its grid sessions in order
    years: dict  # (era, L): (B, K, 252) resampled grid sessions, shared by every arm
    h_pts: np.ndarray  # causal half-edge entry shift, (sessions, 4)
    haircut: dict  # era: sleeve: what that shift really cost


def prepare_era_inputs(B=1000, grids=None):
    """{series: EraInputs} for the primary and the secondary bars, both ending before the quarantine."""
    grids = grids or (load_unadj_dev(), load_nt_backadj("research"))
    return {grid.dataset_id: _prepare(grid, B) for grid in grids}


def _prepare(grid, B):
    if grid.dates[-1] > RESEARCH[0]:
        raise QuarantineError(f"{grid.dataset_id} holds sessions after {RESEARCH[0]}")
    eo, E = build_events(grid, include_s6=False, suppress_shortened_vb2=True)
    dates = np.array(grid.dates)
    eras = {era: np.flatnonzero((dates >= first) & (dates <= last)) for era, (first, last) in ERAS.items()}
    years = {(era, L): eras[era][stats.era_bootstrap_paths(len(eras[era]), L, B=B, seed=SEED)]
             for era in SCORED for L in BLOCKS}
    market = EraInputs(grid, compute_yardstick(grid), eo, E, eras, years, np.zeros((len(dates), 4)), {})

    # Trades before 2020 feed the first scored session's mean but are never shifted or scored themselves.
    full = precompute_funded_paths(*_execution(market, Friction()))
    trades = one_micro_trades(E, full)
    session, sleeve = E[trades, 0].astype(np.int64), E[trades, 2].astype(np.int64)
    h_pts, _ = stats.compute_causal_half_edge_shift(grid.dates, session, sleeve, full[trades, 2],
                                                    warmup_end_date=ERAS[SCORED[0]][0])
    market = market._replace(h_pts=h_pts)
    half = precompute_funded_paths(*_execution(market, Friction(half_edge=True)))
    return market._replace(haircut={
        era: stats.realized_haircut_summary(full[trades, 2], half[trades, 2], sleeve, np.isin(session, sessions))
        for era, sessions in eras.items()})


def one_micro_trades(E, paths, *, max_fills_per_day=0, fill_sleeves=()):
    """Filled, non-overlapping rows for one micro, subject to the account's daily fill limit."""
    rows, day, busy, filled = [], -1, -1, 0
    for k in np.flatnonzero(paths[:, 0] > 0):
        if E[k, 0] != day:
            day, busy, filled = E[k, 0], -1, 0
        if E[k, 1] < busy:
            continue
        if max_fills_per_day and (not fill_sleeves or E[k, 2] in fill_sleeves):
            if filled >= max_fills_per_day:
                continue
            filled += 1
        rows.append(k)
        busy = paths[k, 1]
    return np.array(rows, dtype=np.int64)


def _leg_slip_arrays(friction):
    """(entry_t, timed_t, stop_t) per-sleeve tick arrays of shape (4,), honoring explicit 0.0 overrides."""
    entry_t = np.array([0.0, 0.0, friction.vorb_ticks, friction.vbreak2_ticks], dtype=np.float64)
    vorb_default = 0.0 if friction.vorb_entry_only else friction.vorb_ticks
    timed_t = np.array([
        0.0,
        0.0,
        vorb_default if friction.vorb_timed_ticks is None else friction.vorb_timed_ticks,
        friction.vbreak2_ticks if friction.vbreak2_timed_ticks is None else friction.vbreak2_timed_ticks,
    ], dtype=np.float64)
    stop_t = np.array([
        0.0,
        0.0,
        vorb_default if friction.vorb_stop_ticks is None else friction.vorb_stop_ticks,
        friction.vbreak2_ticks if friction.vbreak2_stop_ticks is None else friction.vbreak2_stop_ticks,
    ], dtype=np.float64)
    return entry_t, timed_t, stop_t


def _execution(market, friction):
    """The arguments both fleet_sim precomputations share. Limit targets need a tick of penetration and never slip."""
    grid = market.grid
    entry_t, timed_t, stop_t = _leg_slip_arrays(friction)
    shift = market.h_pts if friction.half_edge else np.zeros_like(market.h_pts)
    return (grid.O, grid.H, grid.L, grid.C, grid.session_end, market.A, market.eo, market.E,
            entry_t, timed_t, stop_t, shift, False)


def price(market, friction):
    """(A, eo, E, paths, evals): what simulate_fleet_batch takes between the sessions and the policy."""
    execution = _execution(market, friction)
    return (market.A, market.eo, market.E, precompute_funded_paths(*execution),
            precompute_eval_outcomes(*execution, friction.fee))


def chronological_years(sessions):
    """(starts, 252) grid sessions: every complete year of consecutive sessions inside one era."""
    return sessions[np.arange(len(sessions) - HORIZON + 1)[:, None] + np.arange(HORIZON)]


def fleet_policy(reserves=RESERVES["fixed_2000"], min_request=500.0, **changes):
    """Study baseline payout policy ($2,000 reserve on payouts 1-4, $0 on payout 5, $500 minimum request) on PLAN's primary setup."""
    return FleetPolicy(reserves_5=np.array(reserves), min_request=min_request, opening_wallet=OPENING_WALLET, **changes)


def q1_policies():
    """21 payout policies: a 4 x 5 grid that sets the fifth reserve to zero, and one that retains $2,000."""
    grid = {f"{reserve}_{request}": fleet_policy(kept, dollars)
            for reserve, kept in RESERVES.items() for request, dollars in REQUESTS.items()}
    return grid | {NO_DRAIN: fleet_policy((2000.0,) * 5, min_request=500.0)}


def q2_policies():
    """15 cells: the share of room one micro may risk, by the room below which an account is retired."""
    return {f"{fraction:.2f}/{name}": fleet_policy(f_min1_cap_frac=fraction, **room)
            for fraction in MIN1_FRACTIONS for name, room in STUCK_ROOMS.items()}


def q3_rungs():
    """Track 1 is all-in dollars. Track 2 is a 1.00 fee plus ticks per side. Measured rungs use per-leg archive ticks."""
    fees = {f"fee_{fee:.2f}": Friction(fee) for fee in FEES}
    ladder = {f"ticks_{rung}": Friction(1.0, rung, rung) for rung in LADDER}
    p90 = tbbo.archive_fixtures()["VORB_P90"]
    return fees | ladder | {f"ticks_{p90}_vorb": Friction(1.0, p90, 0.0, vorb_entry_only=True)} | _measured_rungs()


def staff(policy, fleet, friction):
    return policy._replace(**FLEETS[fleet], real_rt_fee=friction.fee)


def design(B):
    """What must match before a saved study or a registered trial is taken up again."""
    return {"B": B, "seed": SEED, "blocks": list(BLOCKS), "horizon": HORIZON, "friction_version": FRICTION_VERSION}


def ledger_rows(ledger):
    """The ledger's rows, once its hash chain verifies."""
    ledger.verify_chain()
    return [json.loads(line) for line in ledger.path.read_text().splitlines()]


def register_trials(ledger, study, arms, inputs, git_sha):
    """{arm: trial_id}. An arm with an open registration matching this design keeps its row, so a resumed study adds none."""
    ledger.seed_prior_trials()
    dataset = " + ".join(f"{series} < {market.grid.cutoff_utc}" for series, market in inputs.items())
    settings = design(len(inputs[PRIMARY].years[SCORED[0], MAIN_BLOCK]))

    def identity(row):
        return json.dumps([row[key] for key in ("study_id", "hypothesis_id", "params", "dataset_id")], sort_keys=True)

    rows = ledger_rows(ledger)
    closed = {row["trial_id"] for row in rows if row["status"] in ("COMPLETED", "FAILED")}
    # Reuse only OPEN (unclosed) trials so interrupted runs resume cleanly while post-completion reruns register anew.
    known = {identity(row): row["trial_id"] for row in rows
             if row["status"] == "PRE_REGISTERED" and row["trial_id"] not in closed}
    trials = {}
    for arm, params in arms.items():
        trial = {"study_id": study, "hypothesis_id": arm, "params": _plain({**params, **settings}),
                 "dataset_id": dataset}
        trials[arm] = known.get(identity(trial)) or ledger.preregister(**trial, git_sha=git_sha)
    return trials


def close_trials(ledger, trials, outcome):
    """Complete the trials still open. outcome(arm) returns (metrics, verdict)."""
    closed = {row["trial_id"] for row in ledger_rows(ledger) if row["status"] in ("COMPLETED", "FAILED")}
    for arm, trial_id in trials.items():
        if trial_id not in closed:
            ledger.complete(trial_id, *outcome(arm))


def _setup(policy, **world):
    """What a trial row records: the controls that hold in every world, the fleets, and the friction."""
    varies = (*FLEETS["combined"], "real_rt_fee")
    if not policy.max_fills_per_day:
        varies += ("max_fills_per_day", "fill_sleeves")
    return {"policy": {name: value for name, value in policy._asdict().items() if name not in varies},
            "fleets": FLEETS, **world}


def run_fleet(years, tables, policy):
    """One arm on (B, K, 252) sessions: its cash by replicate and year, and its single-year outcomes."""
    out = dict(zip(FLEET_COLUMNS, simulate_fleet_batch(years.reshape(-1, HORIZON), *tables, policy).T))
    cash, attempts = out["net_after_tax_cash"], out["eval_passes"] + out["eval_fails"]
    return cash.reshape(years.shape[:2]), {
        **stats.annual_outcomes(cash, out["payout_count"], out["ruined"], OPENING_WALLET - out["min_wallet"]),
        "pass_rate": out["eval_passes"].sum() / attempts.sum(),
        "pending_receivables": float(out["pending_receivables_at_end"].mean()),
        "unused_payout_tickets": float(out["unused_payout_tickets"].mean()),
        "retained_account_equity": float(out["retained_account_equity"].mean()),
        "peak_20s_rebuy_draw": float(out["peak_20s_rebuy_draw"].mean()),
    }


def compare_arms(years, tables, policies, baseline):
    """{arm: row} on the same resampled years, with every candidate tested against the baseline as one family."""
    cash, rows = {}, {}
    for arm, policy in policies.items():
        cash[arm], rows[arm] = run_fleet(years, tables, policy)
    rows[baseline]["delta"] = 0.0
    candidates = [arm for arm in policies if arm != baseline]
    family = stats.romano_wolf_max_t(
        np.column_stack([(cash[arm] - cash[baseline]).mean(axis=1) for arm in candidates]))
    for arm, p_adj, lower in zip(candidates, family["p_adj"], family["lower"]):
        paired = stats.paired_bootstrap_summary(cash[arm], cash[baseline])
        rows[arm] |= {"delta": paired["expected_delta"], "ci90": paired["ci90_expected_delta"],
                      "p_adj": p_adj, "adj_lower": lower}
    return rows


# A cell is one arm of one fleet on one resampled era in one friction world.
KEYS = ("series", "scenario", "era", "L", "fleet", "arm")


def _index(rows):
    return {tuple(row[key] for key in KEYS): row for row in rows}


def worst_era_gain(cells, fleet, arm):
    return min(cells[PRIMARY, "base", era, MAIN_BLOCK, fleet, arm]["delta"] for era in SCORED)


def neighbors_hold(cells, fleet, arm, layout):
    """adjacent_grid_check in both eras. An arm outside the layout has only the baseline, at zero, beside it."""
    spot = [(i, line.index(arm)) for i, line in enumerate(layout) if arm in line]
    gains = [[worst_era_gain(cells, fleet, name) for name in line] for line in layout]
    return not spot or stats.adjacent_grid_check(gains, spot[0])


def judge(study, cells, fleet, arm, baseline, layout):
    """(verdict, reasons) of stats.evaluate_verdict for one arm, in fleet dollars and with no added risk allowed."""
    def row(era, scenario="base", series=PRIMARY, L=MAIN_BLOCK, arm=arm):
        return cells[series, scenario, era, L, fleet, arm]

    eras = dict(zip(stats.ERAS, SCORED))
    verdict, reasons = stats.evaluate_verdict(
        DELTA_MIN[study][fleet],
        unadj_dev={name: {L: {"mean": row(era, L=L)["delta"], "adj_lower": row(era, L=L)["adj_lower"],
                              "upper": row(era, L=L)["ci90"][1]} for L in stats.BLOCKS}
                   for name, era in eras.items()},
        nt_backadj={name: row(era, series=SECONDARY)["delta"] for name, era in eras.items()},
        stresses={stress: {name: {"net_cash": row(era, stress)["mean"], "delta": row(era, stress)["delta"]}
                           for name, era in eras.items()} for stress in stats.STRESSES},
        risk={name: {"cand": row(era), "base": row(era, arm=baseline)} for name, era in eras.items()},
        neighbors_ok=neighbors_hold(cells, fleet, arm, layout))
    return verdict, [reason.replace(stats.ERAS[0], _era(SCORED[0])) for reason in reasons]


def historical_evidence(market, tables, era, candidate, baseline):
    """Real calendar years in place of resampled ones: independent cohorts, N_eff and the volatility split."""
    sessions = market.eras[era]
    years = chronological_years(sessions)
    cand, base = (run_fleet(years[:, None], tables, policy)[0][:, 0] for policy in (candidate, baseline))
    by_start = np.full(len(sessions), np.nan)
    by_start[:len(years)] = cand - base
    return {"cohorts": stats.non_overlapping_cohorts([market.grid.dates[d] for d in sessions], by_start),
            "n_eff": stats.effective_sample_size_nw(cand - base),
            "terciles": stats.volatility_tercile_breakdown(market.A, years[:, 0], cand, base)}


def _coverage(inputs):
    return {series: {"first": market.grid.dates[0], "last": market.grid.dates[-1], "sessions": len(market.grid.dates)}
            for series, market in inputs.items()}


def run_policy_study(study, policies, baseline, layout, inputs, ledger, git_sha):
    """Every arm in every world, a verdict for each, and the lead arm of each fleet.

    The lead is the arm with the strongest verdict, then the best gain in its worse era. So a fleet reads KEEP only
    when every alternative is ruled out.
    """
    scenarios = _scenarios()
    worlds = {name: friction._asdict() for name, friction in scenarios.items()}
    trials = register_trials(ledger, study, {arm: _setup(policy, worlds=worlds) for arm, policy in policies.items()},
                             inputs, git_sha)
    cells = {}
    for series, market in inputs.items():
        for scenario, friction in scenarios.items():
            print(f"{study} {series} {scenario}", flush=True)
            tables = price(market, friction)
            for (era, L), years in market.years.items():
                if L != MAIN_BLOCK and (series, scenario) != (PRIMARY, "base"):
                    continue
                for fleet in FLEETS:
                    staffed = {arm: staff(policy, fleet, friction) for arm, policy in policies.items()}
                    for arm, row in compare_arms(years, tables, staffed, baseline).items():
                        cells[series, scenario, era, L, fleet, arm] = row

    market, base = inputs[PRIMARY], scenarios["base"]
    tables, verdicts, summary, history = price(market, base), {}, {}, {}
    for fleet in FLEETS:
        judged = {arm: judge(study, cells, fleet, arm, baseline, layout) for arm in policies if arm != baseline}
        lead = max(judged, key=lambda arm: (STRENGTH.index(judged[arm][0]), worst_era_gain(cells, fleet, arm)))
        verdicts[fleet] = judged
        summary[fleet] = {"verdict": judged[lead][0], "lead": lead, "reasons": judged[lead][1],
                          "delta_min": DELTA_MIN[study][fleet], "neighbors_ok": neighbors_hold(cells, fleet, lead, layout)}
        pair = [staff(policies[arm], fleet, base) for arm in (lead, baseline)]
        history[fleet] = {era: historical_evidence(market, tables, era, *pair) for era in SCORED}

    close_trials(ledger, trials, lambda arm: (
        {f"{era}/{fleet}": cells[PRIMARY, "base", era, MAIN_BLOCK, fleet, arm]["delta"]
         for era in SCORED for fleet in FLEETS},
        "BASELINE" if arm == baseline else verdicts["combined"][arm][0]))
    return _plain({"baseline": baseline, "series": _coverage(inputs), "summary": summary, "verdicts": verdicts,
                   "haircut": {series: market.haircut for series, market in inputs.items()}, "history": history,
                   "rows": [dict(zip(KEYS, key)) | row for key, row in cells.items()]})


def run_q1_study(inputs, ledger, git_sha):
    return run_policy_study("Q1", q1_policies(), Q1_BASELINE, Q1_LAYOUT, inputs, ledger, git_sha)


def run_q2_study(inputs, ledger, git_sha):
    decomposition = decompose_v9(inputs)
    return {"decomposition": decomposition,
            **run_policy_study("Q2", q2_policies(), Q2_BASELINE, Q2_LAYOUT, inputs, ledger, git_sha)}


def decompose_v9(inputs):
    """How often v9's own rules block, recover, retire or finish an account, over every historical year."""
    rows = []
    for series, market in inputs.items():
        paths = precompute_funded_paths(*_execution(market, Friction()))
        for era in SCORED:
            years = chronological_years(market.eras[era])
            lives = diagnose_v9_stuck_accounts(market.A, market.eo, market.E, paths, years)
            blocked, never = lives.pop("mean_kept_stuck_vs_nonstuck")
            rows.append({"series": series, "era": era, "starts": len(years), **lives, "kept_blocked": blocked,
                         "kept_never_blocked": never, "net_cash_impact": blocked - never})
    return _plain(rows)


def round_trip_ticks(market, friction, paths, sessions):
    """Average adverse ticks per round trip. Matches _execution's exact per-leg entry, timed, and stop slippage."""
    trades = one_micro_trades(market.E, paths)
    trades = trades[np.isin(market.E[trades, 0], sessions)]
    sleeve = market.E[trades, 2].astype(np.int64)
    entry_t, timed_t, stop_t = _leg_slip_arrays(friction)
    why = paths[trades, 3]
    exit_t = np.where(why == STOP_REASON, stop_t[sleeve], np.where(why == TIMED_REASON, timed_t[sleeve], 0.0))
    return (entry_t[sleeve] + exit_t).mean()


def first_below(ticks, values, level):
    """Ticks at which values first fall to level, linear between rungs. None if the ladder ends before that."""
    if values[0] <= level:
        return ticks[0]
    for (x0, y0), (x1, y1) in pairwise(zip(ticks, values)):
        if y1 <= level:
            return x0 + (x1 - x0) * (y0 - level) / (y0 - y1)
    return None


def operating_thresholds(ladder):
    """Round-trip ticks at which cash halves and runs out, and the fleet at the pause and stop markers."""
    ticks, cash = [row["round_trip_ticks"] for row in ladder], [row["mean"] for row in ladder]
    return {"half_cash_ticks": first_below(ticks, cash, cash[0] / 2), "breakeven_ticks": first_below(ticks, cash, 0.0),
            "ladder_end_ticks": ticks[-1],
            "at_marker": {marker: {metric: np.interp(marker, ticks, [row[metric] for row in ladder], right=np.nan)
                                   for metric in ("pass_rate", "mean", "p_ruin")} for marker in (PAUSE, STOP)}}


def run_q3_study(inputs, ledger, git_sha):
    """Cash, pass rate and ruin of the production fleet as friction rises, in dollars and then in ticks."""
    policy, rungs = fleet_policy(), q3_rungs()
    trials = register_trials(
        ledger, "Q3",
        {rung: _setup(policy, friction=friction._asdict(),
                      edges=[False, True] if rung.startswith("fee") else [False])
         for rung, friction in rungs.items()},
        inputs, git_sha,
    )
    rows = []
    for series, market in inputs.items():
        print(f"Q3 {series}", flush=True)
        reference = {}  # (era, fleet): cash at the first rung, a 1.00 fee with full edge and no slippage
        for rung, friction in rungs.items():
            for half_edge in (False, True) if rung.startswith("fee") else (False,):
                world = friction._replace(half_edge=half_edge)
                tables = price(market, world)
                for era in SCORED:
                    ticks = round_trip_ticks(market, world, tables[3], market.eras[era])
                    for fleet in FLEETS:
                        cash, row = run_fleet(market.years[era, MAIN_BLOCK], tables, staff(policy, fleet, world))
                        paired = stats.paired_bootstrap_summary(cash, reference.setdefault((era, fleet), cash))
                        rows.append({"series": series, "rung": rung, "era": era, "fleet": fleet, **world._asdict(),
                                     "round_trip_ticks": ticks, **row, "delta": paired["expected_delta"],
                                     "ci90": paired["ci90_expected_delta"]})

    def pick(**where):
        return [row for row in rows if all(row[key] == value for key, value in where.items())]

    ladder = [f"ticks_{ticks}" for ticks in LADDER]
    thresholds = [{**where, **operating_thresholds([row for row in pick(**where) if row["rung"] in ladder])}
                  for where in ({"series": series, "fleet": fleet, "era": era}
                                for series in inputs for fleet in FLEETS for era in SCORED)]
    close_trials(ledger, trials, lambda rung: (
        {f"{row['era']}/{row['fleet']}/{'half' if row['half_edge'] else 'full'}": row["mean"]
         for row in pick(series=PRIMARY, rung=rung)},
        "SENSITIVITY"))
    live = tbbo.read_execution_physics()
    return _plain({
        "policy": Q1_BASELINE, "series": _coverage(inputs), "thresholds": thresholds, "rows": rows,
        "summary": {"verdict": INSUFFICIENT, "reason": (
            f"live slippage is unmeasured: {live['v48_distinct_trades']} of {live['min_required']} v48+ trades, "
            f"{live['status']}")}})


def first_rung(ticks, include_vorb_p90=False):
    """The mildest rung at least this bad. Reserve the tail stress for VORB entries."""
    rungs = (*LADDER, tbbo.archive_fixtures()["VORB_P90"]) if include_vorb_p90 else LADDER
    return next((rung for rung in rungs if rung >= ticks), None)


def zone(ticks):
    """Operating zone (run, pause, stop) for an average round-trip tick cost."""
    if math.isnan(ticks):
        return "unmeasured"
    return "stop" if ticks > STOP else "pause" if ticks > PAUSE else "run"


def place_on_ladder(bands):
    """Observed L1 impact in the units of track 2 and of the pause/stop markers.

    Quantiles do not add up across legs, so each leg's go to a per-side rung on their own. Means do, so entry plus
    scheduled exit gives the round trip. Orders L1 cannot cover are counted, never priced.
    """
    placed = []
    for (sleeve, latency, size), legs in bands.groupby(["sleeve", "latency_ms", "size"], sort=False):
        legs = legs.set_index("leg")
        round_trip, orders = legs["supported_only_mean_ticks"].sum(skipna=False), legs["total_N"].sum()
        row = {"sleeve": sleeve, "latency_ms": latency, "size": size, "round_trip_ticks": round_trip,
               "zone": zone(round_trip), "covered_pct": 100 * legs["supported_k"].sum() / orders,
               "unmodelable_pct": 100 * legs["unmodelable_without_MBP10_k"].sum() / orders}
        for leg in ("entry", "scheduled_exit"):
            ticks = {name: legs.at[leg, f"supported_only_{name}_ticks"] for name in ("median", "p90", "p95")}
            allow_p90 = sleeve == "VORB" and leg == "entry"
            row[leg] = {name: {"ticks": value, "rung": first_rung(value, allow_p90)} for name, value in ticks.items()}
        placed.append(row)
    return placed


def _vorb_bracket_pnl_by_date():
    """1-minute bar VORB bracket P&L in ticks on nt_backadj for the passive-limit adverse-selection check."""
    grid = load_nt_backadj("research")
    A = compute_yardstick(grid)
    eo, E = build_events(grid, include_s6=False, suppress_shortened_vb2=True)
    zeros_t = np.zeros(4, dtype=np.float64)
    zeros_s = np.zeros((len(grid.days), 4), dtype=np.float64)
    P = precompute_funded_paths(grid.O, grid.H, grid.L, grid.C, grid.session_end, A, eo, E,
                                zeros_t, zeros_t, zeros_t, zeros_s, False)
    return {grid.dates[int(row[0])]: float(P[i, 2] / tbbo.TICK)
            for i, row in enumerate(E) if int(row[2]) == VORB and P[i, 0] > 0}


def run_gate_d(windows=tbbo.WINDOWS, boundaries=tbbo.BOUNDARIES, bbo_1s=tbbo.BBO_1S,
               bracket_pnl_ticks_by_date=None):
    """Latency bands (ts_event & ts_recv), feed delay quantiles, pinned TBBO fixtures, and live-fill gate."""
    tbbo.check_quote_bounds(Path(windows), source=tbbo.WINDOWS)
    tbbo.check_quote_bounds(Path(boundaries), source=tbbo.BOUNDARIES)
    win_df = pq.read_table(windows).to_pandas()
    tape = tbbo.Tape(win_df)
    signals = pq.read_table(boundaries).to_pandas()
    bands = {series: tbbo.calibrate_latency_bands(tape, signals[signals["dataset"] == series], clock_mode="ts_event")
             for series in (PRIMARY, SECONDARY)}
    bands_recv = tbbo.calibrate_latency_bands(tape, signals[signals["dataset"] == PRIMARY], clock_mode="ts_recv")
    # Both forensic studies used the VORB signals of nt_backadj, so the fixtures do too.
    vorb = signals[(signals["dataset"] == SECONDARY) & (signals["sleeve"] == "VORB")]
    if bracket_pnl_ticks_by_date is None and Path(windows) == tbbo.WINDOWS:
        bracket_pnl_ticks_by_date = _vorb_bracket_pnl_by_date()
    live = tbbo.read_execution_physics()
    return _plain({
        "status": live["status"],
        "live": live,
        "feed_delay_ms": tbbo.feed_delay_summary(win_df),
        "spd032": tbbo.run_spd032_fixture(tape, bbo_1s, vorb),
        "spd011": tbbo.run_spd011_fixture(tape, vorb, bracket_pnl_ticks_by_date=bracket_pnl_ticks_by_date),
        "ladder": {series: place_on_ladder(frame) for series, frame in bands.items()},
        "bands": {series: frame.to_dict("records") for series, frame in bands.items()},
        "bands_ts_recv": bands_recv.to_dict("records"),
    })


def _gate_d_inputs():
    return {**datasets.verified_quote_hashes("phase1"), **datasets.verified_dataset_hashes("phase1"),
            tbbo.ARCHIVE_NAME: params_digest(tbbo.archive_fixtures())}


def _build_gate_d(out):
    receipt = {"schema_version": GATE_D_SCHEMA, "input_sha256": _gate_d_inputs(),
               **run_gate_d(tbbo.WINDOWS, tbbo.BOUNDARIES, tbbo.BBO_1S)}
    receipt["receipt_sha256"] = params_digest(receipt)
    write_json(out, receipt)


def _verified_gate_d(path):
    """Sweeps cannot reopen the raw one-second buckets used by the build."""
    if path.is_symlink() or not path.is_file():
        raise ValueError("Missing Gate D receipt. Run gate-d in build mode first.")
    receipt = json.loads(path.read_text())
    fields = {"schema_version", "receipt_sha256", "input_sha256", "status", "live", "feed_delay_ms",
              "spd032", "spd011", "ladder", "bands", "bands_ts_recv"}
    if not isinstance(receipt, dict) or set(receipt) != fields or receipt["schema_version"] != GATE_D_SCHEMA:
        raise ValueError("Invalid Gate D receipt schema")
    checksum = receipt.pop("receipt_sha256")
    if checksum != params_digest(receipt):
        raise ValueError("Invalid Gate D receipt checksum")
    live = tbbo.read_execution_physics()
    if receipt["status"] != live["status"] or receipt["live"] != live or receipt["input_sha256"] != _gate_d_inputs():
        raise ValueError("Stale Gate D receipt. Run gate-d in build mode again.")
    return receipt


def _plain(value):
    """A JSON-ready copy: numpy becomes Python, keys become text and a missing number becomes null."""
    if isinstance(value, dict):
        return {str(key): _plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, np.ndarray)):
        return [_plain(item) for item in value]
    if isinstance(value, np.generic):
        value = value.item()
    return None if isinstance(value, float) and not math.isfinite(value) else value


def write_json(out, result):
    """Write through a temporary file, so an interrupted run cannot leave half a checkpoint."""
    partial = out.with_suffix(".partial")
    partial.write_text(json.dumps(result, indent=1, allow_nan=False) + "\n")
    partial.replace(out)


def checkpoint(out, B, run):
    """The saved study if it has this design, otherwise a new one. Delete the file to rerun it after a code change."""
    if out.exists() and (saved := json.loads(out.read_text()))["design"] == design(B):
        print(f"{out.name} is already complete", flush=True)
        return saved
    result = {"design": design(B), **run()}
    write_json(out, result)
    return result


def _era(era):
    return era.removeprefix("era_").replace("_", "-")


def _num(value, spec=",.0f"):
    return "n/a" if value is None else format(value, spec)


def _pair(rows, metric, spec=",.0f"):
    return " / ".join(_num(row[metric], spec) for row in rows)


def _gain(row):
    low, high = row["ci90"]
    return f"{row['delta']:+,.0f} [{low:+,.0f}, {high:+,.0f}]"


def _why(summary):
    return "; ".join(summary["reasons"][:2]) or "passes every test"


def _table(header, rows):
    return "\n".join("| " + " | ".join(map(str, line)) + " |" for line in (header, ["---"] * len(header), *rows))


def _verdict_section(q1, q2, q3, gate_b, live):
    rows = []
    for question, result in (("Q1. Payout and reserve policy", q1), ("Q2. Stuck funded account", q2)):
        summary, cells = result["summary"], _index(result["rows"])
        lead = summary["combined"]["lead"]
        gains = [cells[PRIMARY, "base", era, MAIN_BLOCK, "combined", lead] for era in SCORED]
        rows.append([question, *(f"`{summary[fleet]['verdict']}`" for fleet in ("combined", "lucid", "boxcar")),
                     f"`{lead}`", _pair(gains, "delta", "+,.0f"), _why(summary["combined"])])
    rows.append(["Q3. Execution cost", *[f"`{q3['summary']['verdict']}`"] * 3, "none", "n/a", q3["summary"]["reason"]])
    return [
        "## 1. Verdicts",
        _table(["Question", "10 slots, both firms", "5 slots, lucid", "5 slots, boxcar", "Lead alternative",
                "Its gain, 2020-2023 / 2024-2026", "Why"], rows),
        f"The 10-slot column is the headline. `{KEEP}` means every alternative failed an interval, a stress or a "
        f"safety check. `{INSUFFICIENT}` means at least one is still open, so the baseline stays. `{CHANGE}` means one "
        "passed every test, on history that earlier work had already seen.",
        f"The gain required (`delta_min`) follows SPEC 5.4: {DELTA_MIN['Q1']['lucid']:,.0f}/yr per 5-slot firm "
        f"({DELTA_MIN['Q1']['combined']:,.0f}/yr combined, $100/slot/yr) for Q1, and {DELTA_MIN['Q2']['lucid']:,.0f}/yr "
        f"per 5-slot firm ({DELTA_MIN['Q2']['combined']:,.0f}/yr combined, $250/slot/yr) for Q2.",
        f"Nothing here authorizes a live change. Gate B is `{gate_b['status']}`, and live fills are `{live['status']}` "
        f"with {live['v48_distinct_trades']} of {live['min_required']} v48+ trades."]


def _gate_section(gate_ac, gate_b, gate_d):
    parity = {name: check for name, check in gate_ac["gate_a"].items() if "diffs_count" in check}
    signals, clock, live = gate_ac["gate_c"], gate_d["spd032"]["fixed_clock"], gate_d["live"]
    feeds = signals["jan_may_2026_spd031"]
    if "mnqh6" in feeds and "mnqm6" in feeds:
        open_n = feeds["mnqh6"]["sessions"] + feeds["mnqm6"]["sessions"]
        open_disagree = feeds["total_aligned_disagreements_gt_1tick"]
    else:
        open_n = feeds.get("sessions_with_0831_open", 0)
        open_disagree = feeds.get("aligned_open_disagreements_gt_1tick", 0)
    delay = gate_d.get("feed_delay_ms") or {}
    delay_txt = (f" Feed delay median {_num(delay.get('p50_ms'), '.2f')} ms (p95 {_num(delay.get('p95_ms'), '.2f')} ms)."
                 if delay else "")
    same = ", ".join(f"{name} {signals[key]['exact_minute_side_match']:,} of {signals[key]['both_days']:,}"
                     for name, key in (("VORB", "vorb"), ("VBreak2", "vbreak2")))
    rows = [
        ["A. C# and Python agree", gate_ac["status"],
         f"{sum(check['diffs_count'] for check in parity.values())} differences in "
         f"{sum(check['fields_compared_count'] for check in parity.values()):,} fields, {len(parity)} comparisons"],
        ["B. Windows NT8 agrees", gate_b["status"],
         "; ".join(f"{name}: {check['status']}" for name, check in gate_b["checks"].items()) or "no manifest yet"],
        ["C. The two bar series agree", gate_ac["status"],
         f"{signals['common_sessions']:,} shared sessions. Same minute and side on shared signal days: {same}. "
         f"January to May 2026: {feeds['vorb_diff_count']} VORB signals differ, and "
         f"{open_disagree} of {open_n} per-contract aligned opens are more than a tick apart"],
        ["D. TBBO and live fills", gate_d["status"],
         f"A one-second bucket held a later quote on {clock['future_entry_k']} of {clock['N']} entries and "
         f"{clock['future_cover_k']} of {clock['N']} covers.{delay_txt} Live v48+ trades: {live['v48_distinct_trades']} of "
         f"{live['min_required']} ({tbbo.format_physics_slice_summary(live)})"]]
    return [
        "## 2. Gates",
        _table(["Gate", "Status", "Evidence"], [[gate, f"`{status}`", evidence] for gate, status, evidence in rows]),
        _table(["Gate A comparison", "Status", "Rows", "Fields", "Differences"],
               [[name, f"`{check['status']}`", f"{check['driver_rows']:,}", f"{check['fields_compared_count']:,}",
                 check["diffs_count"]] for name, check in parity.items()])]


def _policy_blocks(result, shown):
    """The verdict per fleet, then 10 slots: both eras, the lead under each stress, and the lead over real years."""
    cells, baseline, lead = _index(result["rows"]), result["baseline"], result["summary"]["combined"]["lead"]

    def row(era, arm, L=MAIN_BLOCK, scenario="base", series=PRIMARY):
        return cells[series, scenario, era, L, "combined", arm]

    blocks = [_table(["Fleet", "Verdict", "Gain required", "Lead alternative", "Grid neighbors hold", "Why"],
                     [[fleet, f"`{line['verdict']}`", _num(line["delta_min"]), f"`{line['lead']}`",
                       "yes" if line["neighbors_ok"] else "no", _why(line)]
                      for fleet, line in result["summary"].items()])]
    for era in SCORED:
        lines = []
        for arm in (baseline, *shown):
            tests = ["baseline"] + ["n/a"] * 3 if arm == baseline else [
                _gain(row(era, arm)), _gain(row(era, arm, SECOND_BLOCK)),
                " / ".join(f"{row(era, arm, L)['p_adj']:.3f}" for L in BLOCKS),
                " / ".join(f"{row(era, arm, L)['adj_lower']:+,.0f}" for L in BLOCKS)]
            lines.append([f"`{arm}`", _num(row(era, arm)["mean"]), *tests, f"{row(era, arm)['p_ruin']:.1%}",
                          _num(row(era, arm)["worst5_outlay"])])
        blocks += [f"**{_era(era)}**, 10 slots, `{PRIMARY}`, 1.00 per round trip, no slippage:",
                   _table(["Policy", "Net cash", f"Gain, L={MAIN_BLOCK} [90% CI]", f"Gain, L={SECOND_BLOCK} [90% CI]",
                           f"Adjusted p, L={MAIN_BLOCK} / {SECOND_BLOCK}",
                           f"Adjusted lower bound, L={MAIN_BLOCK} / {SECOND_BLOCK}", "P(ruin)",
                           "Worst-5% outlay"], lines)]
    bal_rows = []
    for arm in (baseline, lead):
        b_eras = [row(era, arm) for era in SCORED]
        bal_rows.append([
            f"`{arm}`",
            _pair(b_eras, "pending_receivables"),
            _pair(b_eras, "unused_payout_tickets", ".1f"),
            _pair(b_eras, "retained_account_equity"),
            _pair(b_eras, "peak_20s_rebuy_draw"),
        ])
    blocks += [
        f"**End-of-horizon balances & rebuy draw ({_era(SCORED[0])} / {_era(SCORED[1])})**, 10 slots, `{PRIMARY}`:",
        _table(["Policy", "Pending receivables", "Unused tickets", "Retained equity", "Peak 20s rebuy draw"], bal_rows),
    ]
    return blocks + [
        f"**`{lead}` in each friction world**, 10 slots, L=21:",
        _table(["Series", "World", *(f"Gain, {_era(era)} [90% CI]" for era in SCORED), "Net cash, both eras"],
               [[f"`{series}`", scenario, *(_gain(row(era, lead, scenario=scenario, series=series)) for era in SCORED),
                 _pair([row(era, lead, scenario=scenario, series=series) for era in SCORED], "mean")]
                for series in (PRIMARY, SECONDARY) for scenario in _scenarios()]),
        f"**`{lead}` over real calendar years**, 10 slots, `{PRIMARY}`:",
        _table(["Era", "`N_years`", "`N_eff`", "Gain by independent year", "Gain by volatility, low / mid / high"],
               [[_era(era), line["cohorts"]["N_years"], _num(line["n_eff"], ".1f"),
                 ", ".join(f"{start}: {gain:+,.0f}" for start, gain in line["cohorts"]["cohorts"]),
                 _pair([line["terciles"][tercile] for tercile in ("low", "mid", "high")], "delta", "+,.0f")]
                for era, line in result["history"]["combined"].items()])]


def _ranked(result):
    cells = _index(result["rows"])
    return sorted(result["verdicts"]["combined"], key=lambda arm: -worst_era_gain(cells, "combined", arm))


def _q1_section(q1):
    lead = q1["summary"]["combined"]["lead"]
    top = _ranked(q1)[:5]
    shown = [lead, *(arm for arm in top if arm != lead)][:5]
    if NO_DRAIN not in shown:
        shown.append(NO_DRAIN)
    return [
        "## 3. Q1: payout and reserve policy",
        f"The baseline `{Q1_BASELINE}` follows PLAN's payout-5 drain setup (keeps 2,000 at payouts 1 to 4, drains at "
        f"payout 5, requests from 500). `{NO_DRAIN}` keeps 2,000 at payout 5 as well, matching unmodified `v9`. All "
        f"{len(q1['verdicts']['combined']) + 1} policies are in `{OUTPUTS['q1']}`.",
        *_policy_blocks(q1, shown),
        "**What half edge really removed.** Funded-path stops and fixed strategy targets (measured in the table "
        "below) stay anchored to the unshifted entry, while dynamic evaluation pass-line ceilings require the extra "
        "causal shift distance clamped by any unshifted strategy native target; prior-mean lag and warmup leave the "
        "realized era cut measured rather than an exact 50%. `full-dev` includes the unshifted weeks of 2019.",
        _table(["Series", "Era", "Sleeve", "Trades", "Points per trade, full edge", "Half edge", "Haircut, %"],
               [[f"`{series}`", _era(era), sleeve, _num(row["n"]), _num(row["raw_mean"], ".2f"),
                 _num(row["shifted_mean"], ".2f"), _num(row["haircut_pct"], ".0f")]
                for series, eras in q1["haircut"].items() for era, sleeves in eras.items()
                for sleeve, row in sleeves.items()])]


def _q2_section(q2):
    percents = ("pct_any_vorb_blocked", "pct_any_both_blocked", "pct_recovered_after_vorb_block",
                "pct_retired_below_stuck_room", "pct_inactivity_closed", "pct_completed_5_payouts")
    return [
        "## 4. Q2: stuck funded account",
        "**What v9 does today.** One funded account per start, from every session with a full year left in its era. A "
        "block means the 20% rule refused a one-micro trade. The last column compares accounts blocked at least once "
        "with the rest. It shows who gets stuck, not what unblocking would earn, which the grid below tests.",
        _table(["Series", "Era", "Starts", "VORB blocked, %", "Both blocked, %", "Recovered, % of blocked",
                "Retired below 400, %", "Inactive, %", "Five payouts, %", "Sessions blocked, mean",
                "Kept, blocked / never blocked", "Difference"],
               [[f"`{row['series']}`", _era(row["era"]), row["starts"], *(_num(row[name], ".1f") for name in percents),
                 _num(row["mean_sessions_vorb_blocked"], ".1f"),
                 f"{_num(row['kept_blocked'])} / {_num(row['kept_never_blocked'])}",
                 _num(row["net_cash_impact"], "+,.0f")] for row in q2["decomposition"]]),
        "**The 15 cells.** A name is the share of room one micro may risk, then the retirement rule. The baseline is "
        f"`{Q2_BASELINE}`.",
        *_policy_blocks(q2, _ranked(q2))]


def _q3_section(q3, gate_d):
    p90 = tbbo.archive_fixtures()["VORB_P90"]
    rungs = _measured_rungs()
    cost = {(row["series"], row["rung"], row["half_edge"], row["era"], row["fleet"]): row for row in q3["rows"]}

    def eras(rung, half_edge=False, fleet="combined", series=PRIMARY):
        return [cost[series, rung, half_edge, era, fleet] for era in SCORED]

    def outcomes(rung, half_edge=False):
        return [*(_pair(eras(rung, half_edge, fleet), "mean") for fleet in FLEETS),
                _pair(eras(rung, half_edge, series=SECONDARY), "mean"),
                *(_pair(eras(rung, half_edge), metric, ".1%") for metric in ("pass_rate", "p_ruin"))]

    def reached(row, name):
        return f"above {row['ladder_end_ticks']:.1f}" if row[name] is None else f"{row[name]:.1f}"

    def at(marker):
        return f"{_num(marker['mean'])}, {_num(marker['pass_rate'], '.1%')}, {_num(marker['p_ruin'], '.1%')}"

    columns = [*(f"{fleet} cash" for fleet in FLEETS), f"combined cash, `{SECONDARY}`", "Pass rate", "P(ruin)"]
    return [
        "## 5. Q3: execution cost",
        f"The Q1 production baseline (`{q3['policy']}`, draining on payout 5) on `{PRIMARY}`, L=21. Paired values read 2020-2023 / 2024-2026. Pass "
        "rate and ruin are for 10 slots.",
        "**Track 1: all-in dollars per round trip, no extra slippage.**",
        _table(["Fee", "Edge", *columns],
               [[f"{fee:.2f}", edge, *outcomes(f"fee_{fee:.2f}", half_edge)]
                for fee in FEES for edge, half_edge in (("full", False), ("half", True))]),
        "**Track 2: a 1.00 fee plus ticks on every market and stop order.** Targets are limit orders and do not slip, "
        f"so a rung costs less than twice its ticks per round trip. `ticks_{p90}_vorb` puts {p90} ticks on "
        "VORB entry only (0 on VORB exit/stop and 0 on VBreak2, matching R173's p90 VORB-entry stress).",
        _table(["Rung", "Ticks per round trip", *columns],
               [[f"`{rung}`", _pair(eras(rung), "round_trip_ticks", ".1f"), *outcomes(rung)]
                for rung in q3_rungs() if rung.startswith("ticks")]),
        "**Measured per-leg slippage (Jan–May 2026 archive, $1.00 fee).** Diagnostic archive scenarios "
        "(`measured_1`: 1-micro mean, `measured_6`: 6-micro mean, `measured_1_vorb_low` / `measured_1_vorb_high`: "
        f"95% CI on VORB entry mean at {rungs['measured_1_vorb_low'].vorb_ticks:.2f} / "
        f"{rungs['measured_1_vorb_high'].vorb_ticks:.2f} ticks). Limitations: 5-month Jan–May 2026 pre-holdout quote "
        "window, constant per-leg means rather than full distributions, and multi-level depth extrapolation beyond "
        "L1; these archive scenarios are diagnostic and do not establish live Gate D calibration.",
        _table(["Rung", "Ticks per round trip", *columns],
               [[f"`{rung}`", _pair(eras(rung), "round_trip_ticks", ".1f"), *outcomes(rung)]
                for rung in rungs]),
        f"**Operating thresholds.** R173 pauses new evaluations above {PAUSE} ticks per average round trip and stops "
        f"above {STOP}.",
        _table(["Series", "Fleet", "Era", "Cash halves at", "Cash runs out at",
                *(f"At {marker} ticks: cash, pass rate, P(ruin)" for marker in (PAUSE, STOP))],
               [[f"`{row['series']}`", row["fleet"], _era(row["era"]), reached(row, "half_cash_ticks"),
                 reached(row, "breakeven_ticks"), *(at(row["at_marker"][str(marker)]) for marker in (PAUSE, STOP))]
                for row in q3["thresholds"]]),
        *_tbbo_blocks(gate_d["ladder"][PRIMARY]), *_fixture_blocks(gate_d["spd032"], gate_d["spd011"])]


def _tbbo_blocks(placed):
    spots = {(spot["sleeve"], spot["latency_ms"], spot["size"]): spot for spot in placed}
    places = [(sleeve, latency) for sleeve in ("VORB", "VBreak2") for latency in tbbo.LATENCIES_MS]

    def impact(spot):
        return (f"{_num(spot['round_trip_ticks'], '.1f')} {spot['zone']} "
                f"({spot['covered_pct']:.0f}% / {spot['unmodelable_pct']:.0f}%)")

    def legs(spot):
        return [f"{_num(cell['ticks'], '.1f')} ({_num(cell['rung'], 'd')})"
                for leg in ("entry", "scheduled_exit") for cell in spot[leg].values()]

    return [
        f"**Observed L1 impact, January to May 2026, `{PRIMARY}` signals.** Average ticks per round trip for orders "
        "the best quote covers, then R173's zone. In brackets: the share of orders covered, and the share that needs "
        "deeper book data (`unmodelable_without_MBP10`). The rest had a stale or missing quote. Covered orders met "
        "deeper quotes, so their average is not the cost of the others.",
        _table(["Sleeve", "Latency, ms", *(f"{size} micros" for size in tbbo.SIZES)],
               [[*place, *(impact(spots[*place, size]) for size in tbbo.SIZES)] for place in places]),
        "**The same quotes leg by leg, one micro.** Ticks, then the first per-side rung at least that bad.",
        _table(["Sleeve", "Latency, ms", "Entry median", "Entry p90", "Entry p95", "Exit median", "Exit p90",
                "Exit p95"], [[*place, *legs(spots[*place, 1])] for place in places])]


def _fixture_blocks(spd032, spd011):
    brk = spd011.get("bracket_1m_pnl")
    def readings(clock, limit, bracket=None):
        if bracket:
            return [f"{clock['future_entry_k']} of {clock['N']}", f"{clock['future_cover_k']} of {clock['N']}",
                    _num(clock["p95_abs_round_trip_ticks"], ".2f"), f"{bracket['filled_k']} of {bracket['filled_k'] + bracket['missed_k']}",
                    _num(bracket["filled_mean_ticks"], ".2f"), _num(bracket["missed_mean_ticks"], ".2f"),
                    _num(bracket["missed_to_filled_ratio"], ".2f")]
        return [f"{clock['future_entry_k']} of {clock['N']}", f"{clock['future_cover_k']} of {clock['N']}",
                _num(clock["p95_abs_round_trip_ticks"], ".2f"), f"{limit['filled_k']} of {limit['N']}",
                *(_num(limit[name], ".2f") for name in ("filled_market_pnl_ticks", "missed_market_pnl_ticks",
                                                        "missed_to_filled_ratio"))]

    labels = ["SPD-032: entry bucket held a later quote", "SPD-032: cover bucket held a later quote",
              "SPD-032: p95 round-trip error, ticks", "SPD-011: close limits filled",
              "SPD-011: market result when the limit filled, ticks", "SPD-011: when it missed, ticks",
              "SPD-011: missed to filled"]
    depth = {(row["basis"], row["size"]): f"{row['k_671ms']} / {row['k_529_5ms']} / {row['k_paired']}"
             for row in spd032["vorb_l1_coverage"]}
    note = ("**Pinned fixtures.** SPD-011 P&L uses 1-minute VORB bracket replay on the exact "
            f"{brk['filled_k']} filled vs {brk['missed_k']} missed "
            "close-limit signals." if brk else
            "**Pinned fixtures.** SPD-011 is measured on ±60s windows without intrabar bracket replay.")
    return [
        note,
        _table(["Fixture", "Measured", "Published"],
               zip(labels, readings(spd032["fixed_clock"], spd011, brk),
                   readings(spd032["published"]["fixed_clock"], spd011["published"]))),
        f"VORB entries out of {spd032['vorb_l1_coverage'][0]['N']} whose best quote held the whole order at 671 ms / "
        "529.5 ms / both. `burst` is the causal count.",
        _table(["Depth basis", *(f"{size} micros" for size in tbbo.SIZES)],
               [[f"`{basis}`", *(depth[basis, size] for size in tbbo.SIZES)]
                for basis in ("raw", "last_print", "burst")])]


def _audit_section(ledger, q1):
    rows = ledger_rows(ledger)
    prior, total = rows[0]["n_trials"], rows[-1]["n_trials"]
    registered = [row for row in rows if row["status"] == "PRE_REGISTERED"]
    return [
        "## 6. Trials and quarantine",
        _table(["Item", "Value"], [
            ["Prior trials (`N_prior`)", f"{prior:,}"], ["Closed here (`N_new`)", f"{total - prior:,}"],
            ["All trials (`N_total`)", f"{total:,}"], ["Registered but still open", len(registered) - (total - prior)],
            ["Ledger head, SHA-256", f"`{rows[-1]['entry_hash']}`"],
            ["Code version", ", ".join(f"`{sha}`" for sha in sorted({row["git_sha"] for row in registered}))]]),
        _table(["Series", "First session", "Last session", "Sessions"],
               [[f"`{series}`", line["first"], line["last"], f"{line['sessions']:,}"]
                for series, line in q1["series"].items()]),
        f"Q1 to Q3 loaded no session after {RESEARCH[0]}, so the holdout from 2026-08-01Z stayed out of them. Gates A "
        "and B replay `nt_backadj` through 2026-12-08, for code parity only. Everything from 2019 to 2026 is "
        "development data that earlier studies had already used."]


def _validate_report_receipts(q1, q2, q3):
    """Require all three study receipts to share the same complete current design and required scenario/rung rows."""
    q1_design = q1.get("design")
    B = q1_design.get("B") if isinstance(q1_design, dict) else None
    if not isinstance(B, int) or isinstance(B, bool) or B <= 0:
        raise ValueError(f"q1 receipt has invalid design {q1_design!r}; regenerate q1/q2/q3 receipts under friction_version={FRICTION_VERSION}")
    expected = design(B)
    for name, doc in (("q1", q1), ("q2", q2), ("q3", q3)):
        if doc.get("design") != expected:
            raise ValueError(
                f"{name} receipt design {doc.get('design')!r} does not match expected current design {expected!r}; "
                f"regenerate q1/q2/q3 receipts together under friction_version={FRICTION_VERSION}"
            )
    for name, doc, arms in (("q1", q1, q1_policies()), ("q2", q2, q2_policies())):
        cells = _index(doc.get("rows", ()))
        for series in (PRIMARY, SECONDARY):
            for scenario in _scenarios():
                for era in SCORED:
                    for fleet in FLEETS:
                        for arm in arms:
                            key = (series, scenario, era, MAIN_BLOCK, fleet, arm)
                            if key not in cells:
                                raise ValueError(
                                    f"{name} receipt is missing required cell {key!r}; "
                                    f"regenerate {name} under friction_version={FRICTION_VERSION}"
                                )
        for era in SCORED:
            for fleet in FLEETS:
                for arm in arms:
                    key = (PRIMARY, "base", era, SECOND_BLOCK, fleet, arm)
                    if key not in cells:
                        raise ValueError(
                            f"{name} receipt is missing required cell {key!r}; "
                            f"regenerate {name} under friction_version={FRICTION_VERSION}"
                        )
    q3_keys = {
        (row["series"], row["rung"], row["half_edge"], row["era"], row["fleet"])
        for row in q3.get("rows", ())
    }
    for series in (PRIMARY, SECONDARY):
        for rung in q3_rungs():
            for half_edge in ((False, True) if rung.startswith("fee") else (False,)):
                for era in SCORED:
                    for fleet in FLEETS:
                        key = (series, rung, half_edge, era, fleet)
                        if key not in q3_keys:
                            raise ValueError(
                                f"q3 receipt is missing required cell {key!r}; "
                                f"regenerate q3 under friction_version={FRICTION_VERSION}"
                            )


def generate_decision_report(reports=REPORTS, ledger=TrialLedger(), out=None, *, gate_d=None):
    """Render the decision report from the saved receipts. Refuses to write text that identifies a person or host."""
    if gate_d is None:
        gate_d = json.loads((reports / OUTPUTS["gate-d"]).read_text())
    gate_ac, q1, q2, q3 = (json.loads((reports / name).read_text()) for name in (
        "gate_a_c_receipt.json", *(OUTPUTS[step] for step in ("q1", "q2", "q3"))))
    _validate_report_receipts(q1, q2, q3)
    # SPEC 3: a missing Gate B artifact reports as blocked, never as a pass.
    manifest = reports / "gate_b_manifest.json"
    gate_b = json.loads(manifest.read_text()) if manifest.exists() else {
        "status": "BLOCKED_AWAITING_NT8_EXPORT", "checks": {}}
    text = "\n\n".join([
        "# V1 decision report",
        f"MNQ VORB + VBreak2, `v48` evaluations and `v9` funded accounts, {q1['design']['B']:,} resampled eras per "
        "cell. Money is after-tax, bank-settled US dollars per fleet per year.",
        *_verdict_section(q1, q2, q3, gate_b, gate_d["live"]), *_gate_section(gate_ac, gate_b, gate_d),
        *_q1_section(q1), *_q2_section(q2), *_q3_section(q3, gate_d), *_audit_section(ledger, q1)]) + "\n"
    if _sanitize_text(text) != text:
        raise ValueError("Refusing to write report containing private identifiers")
    (out or reports / OUTPUTS["report"]).write_text(text)
    return text


def _git(*args):
    return subprocess.run(["git", "-C", ROOT, *args], check=True, capture_output=True).stdout


def code_version(*, harness_only=False):
    """Track the full study checkout or just the paths frozen during development."""
    def git(*args):
        return _git(*args).decode().strip()
    if harness_only:
        paths = ("src", "configs", "scripts")
        revision = git("log", "-1", "--format=%H", "--", *paths)
        if not re.fullmatch("[0-9a-f]{40}", revision) or git("status", "--porcelain", "-uall", "--", *paths):
            raise ValueError("Frozen evaluations require clean committed harness code")
        return revision
    dirty = git(
        "status", "--porcelain", "-uall", "--",
        "src", "configs", "packs",
        ":(glob,exclude)packs/*/ledger/**",
        ":(glob,exclude)packs/*/reports/**",
    )
    return git("rev-parse", "HEAD") + ("+uncommitted" if dirty else "")


def _deployment_checkout(pack, candidate):
    """Only the frozen pack's committed, append-only promotion evidence may follow the study."""
    if _git("status", "--porcelain", "-uall"):
        raise ValueError("Deployment validation requires a clean checkout including the trial ledger")
    head = _git("rev-parse", "HEAD").decode().strip()
    try:
        _git("merge-base", "--is-ancestor", candidate, head)
        _git("ls-files", "--error-unmatch", "--", pack / "ledger/trials.jsonl", pack / "strategy.py",
             pack / "REGISTRATION.sha256", pack / "REGISTRATION.md", pack / "DEV_ADMISSION_RECEIPT.json")
    except subprocess.CalledProcessError as exc:
        raise ValueError("Expected the frozen candidate in checkout history and a committed trial ledger") from exc

    prefix = Path(_git("rev-parse", "--show-prefix").decode().strip()) / pack.relative_to(ROOT)
    changes = _git("log", "--raw", "--format=", "--no-abbrev", "--no-renames", "--no-relative",
                   "-m", "-z", f"{candidate}..{head}").split(b"\0")[:-1]
    for meta, name in zip(changes[::2], changes[1::2], strict=True):
        old_mode, mode, old, new, action = meta.decode().split()
        path = Path(os.fsdecode(name))
        if not path.is_relative_to(prefix):
            raise ValueError("Changes outside the promoted pack")
        rel = path.relative_to(prefix)
        report = rel.parts[0] in ("reports", "evidence") and rel.suffix in (".md", ".json", ".jsonl", ".csv", ".txt")
        if (mode != "100644" or old_mode not in (":000000", ":100644") or action not in ("A", "M")
                or not report and rel.as_posix() not in ("ledger/trials.jsonl", "HANDOFF_TO_LIVE_OPS.md")):
            raise ValueError("Expected only promotion evidence since the frozen candidate")
        if action == "M" and not _git("cat-file", "blob", new).startswith(_git("cat-file", "blob", old)):
            raise ValueError("Promotion evidence must be append-only")
    return head


def _promotion_evidence(reg, promotion, provenance):
    """Verify existing lead records without executing the exam or opening holdout data."""
    from . import data, lucid_bridge, phase1_frontier, private_exam, registry

    rows = reg._rows()
    state = reg._compute_state(rows)
    rid = promotion["reservation_id"]
    registered = state["reservations"].get(rid)
    sha = provenance["candidate_commit"]
    if (not registered or registered["state"] != "COMPLETED" or registered["code_version"] != sha
            or registered["hypothesis_family"] != registry.MNQ_FAMILY):
        raise ValueError("Expected the frozen candidate checkout and a completed Phase 1 study")
    design = registered["params"]
    pack = ROOT / "packs" / registered["pack_id"]
    arm = promotion["arm"]
    if (pack.parent != ROOT / "packs" or pack.name in ("", "..")
            or pack.name != provenance.get("pack_id")
            or design["strategy_sha256"] != provenance["strategy_sha256"]
            or design["arms"]["mode"] != provenance["mode"] or design["eval_mode"] != provenance["eval_mode"]
            or design["registration_sha256"] != provenance["registration_sha256"]
            or params_digest(design["execution_config"]) != params_digest(provenance["execution_config"])
            or arm not in design["arms"]["param_grid"]
            or params_digest(design["arms"]["param_grid"][arm]) != params_digest(provenance["locked_params"])):
        raise ValueError("Deployment differs from the frozen registration, parameters or execution settings")
    checkout = _deployment_checkout(pack, sha)
    hashes = registered["dataset_hashes"]
    lucid_bridge.verify_phase1_dispatch(pack, design, reservation_hashes=hashes)
    exams = private_exam._read_ledger_rows(private_exam.default_exam_ledger_path())
    by_hash = {row["entry_hash"]: row for row in exams}
    grade = by_hash[design["exam_sha256"]]
    passed = by_hash[grade["discoveries"][pack.name]]
    start = exams[passed["start_seq"] - 1]
    reproduced = by_hash.get(promotion["reproduction_sha256"])
    if not reproduced or reproduced["event"] != "EXAM_COMPLETE" or not reproduced["is_reproduction"]:
        raise ValueError("Missing independent lead reproduction")
    repeated_start = exams[reproduced["start_seq"] - 1]
    metadata = {"seq", "utc", "prev_hash", "entry_hash", "is_reproduction", "start_seq"}
    for original, repeat in ((start, repeated_start), (passed, reproduced)):
        if (not repeat["is_reproduction"] or repeat["seq"] <= original["seq"]
                or any(original[k] != repeat.get(k) for k in original.keys() - metadata)):
            raise ValueError("Lead reproduction disagrees with the passing exam")
    if (passed["arm_verdicts"][arm] != "EXAM_PASS" or start["event"] != "EXAM_START"
            or start["strategy_sha256"] != design["strategy_sha256"]
            or start["execution_config"] != design["execution_config"]
            or not re.fullmatch("[0-9a-f]{64}", start["measured_cost_sha256"])
            or start["code_version"] != design["harness_revision"]):
        raise ValueError("Missing matching exam pass or independent lead reproduction")

    trials = phase1_frontier._ledger(pack)
    registry.check_prior_trials(registry.MNQ_FAMILY, registered["prior_trials_total"])
    registry.check_prior_trials(design.get("discovery_family", registry.MNQ_FAMILY),
                                phase1_frontier._snapshot(trials)["prior_trials"])
    opened = {r["trial_id"]: r for r in trials if r["status"] == "PRE_REGISTERED"}
    closed = {r["trial_id"]: r for r in trials if r["status"] == "COMPLETED"}
    winner = [r for r in opened.values() if r["hypothesis_id"] == arm and r["params"].get("reservation_id") == rid]
    head = next(r["ledger_head"] for r in rows if r["event"] == "COMPLETE" and r["reservation_id"] == rid)
    if (len(winner) != 1 or winner[0]["git_sha"] != sha
            or winner[0]["params"]["params_hash"] != registered["params_hash"]
            or winner[0]["params"]["dataset_hashes"] != hashes
            or params_digest(winner[0]["params"]["design"]) != params_digest(design)
            or winner[0]["trial_id"] not in closed):
        raise ValueError("Missing registered candidate trial")
    decision = closed[winner[0]["trial_id"]]
    if (decision["verdict"] != CHANGE or decision["metrics"]["zero_cross_account_hedging"] is not True
            or head not in {r["entry_hash"] for r in trials[decision["seq"]:]}):
        raise ValueError("Missing registered CHANGE decision")

    uses = state["holdout_uses"]
    veto = promotion["holdout_trial_id"]
    if (len(uses) != 1 or uses[0]["pack_id"] != pack.name or uses[0]["candidate_sha"] != sha
            or any(uses[0]["parity_receipts"].get("gate_" + gate) != "PASS" for gate in "abc")
            or veto not in closed or opened[veto]["git_sha"] != sha or opened[veto]["hypothesis_id"] != arm
            or opened[veto]["seq"] <= decision["seq"] or closed[veto]["verdict"] != "PASS"):
        raise ValueError("Missing prior parity receipts or single-use veto passage")
    checks = ("mode_verification", "gate_d", "forward_test", "local_checks", "hosted_checks")
    reviews = promotion["review_families"]
    if (any(promotion["checks"].get(key) != "PASS" for key in checks)
            or not isinstance(reviews, dict) or len({name.strip().casefold() for name in reviews if name.strip()}) < 2
            or set(reviews.values()) != {"PASS"}):
        raise ValueError("Missing verified mode, cost, forward, checks or independent reviews")
    dry = promotion["dry_sessions"]
    first = max(datetime.fromisoformat(stamp) for stamp in
                (provenance["frozen_utc"], uses[0]["utc"], closed[veto]["utc"])).astimezone(data.CHICAGO).date()
    last = datetime.fromisoformat(provenance["calibration_start_utc"]).astimezone(data.CHICAGO).date()
    calendar = data.load_calendar("cme_equity_index")
    if not isinstance(dry, dict) or len(dry) < 10 or set(dry.values()) != {"MATCHED"}:
        raise ValueError("Expected ten distinct matching dry sessions before calibration")
    for day in dry:
        session = date.fromisoformat(day)
        calendar.session_end(day)
        if session.isoformat() != day or session.weekday() >= 5 or not first < session < last:
            raise ValueError("Invalid dry trading session")
    receipts = dict(reproduction=reproduced["entry_hash"], study=decision["entry_hash"],
                    unlock=uses[0]["entry_hash"], veto=closed[veto]["entry_hash"])
    return pack, design, hashes, receipts, checkout


def _deployment_session(now: datetime) -> str:
    from .instruments import load_calendar

    calendar = load_calendar("cme_equity_index")
    session = now.astimezone(calendar.zoneinfo()).date()
    while session.weekday() >= 5 or session.isoformat() in calendar.full_holidays:
        session -= timedelta(days=1)
    calendar.session_end(session.isoformat())
    return session.isoformat()


def _deployment_inputs(root, mode, expected_sha256):
    folder = root / "deployment"
    paths = [folder / f"{name}_{mode}.json" for name in ("deployment", "promotion", "ready")]
    snapshot = root / "inputs" / f"execution_physics_{mode}.json"
    if any(p.is_symlink() or not p.is_file() for p in (*paths, snapshot)):
        raise ValueError("Missing or invalid private deployment evidence")
    raw, promotion_bytes, ready_bytes = (p.read_bytes() for p in paths)
    provenance, promotion, ready = (json.loads(b, object_pairs_hook=tbbo._unique_json_fields)
                                    for b in (raw, promotion_bytes, ready_bytes))
    deployment_id = hashlib.sha256(raw).hexdigest()
    now = datetime.now(timezone.utc)
    published = datetime.fromisoformat(ready["published_utc"])
    session = _deployment_session(now)
    if (ready["snapshot_sha256"] != expected_sha256 or ready["deployment_mode"] != mode
            or ready["deployment_id"] != deployment_id or provenance["deployment_mode"] != mode
            or promotion["deployment_id"] != deployment_id or published.utcoffset() != timedelta(0)
            or not timedelta(0) <= now - published < timedelta(days=1)
            or ready.get("evidence_session") != session or _deployment_session(published) != session
            or published < datetime.fromisoformat(provenance["calibration_start_utc"])):
        raise ValueError("Stale or mismatched deployment publication")
    profile = tbbo._read_deployment_profile(snapshot, expected_sha256, raw)
    pins = dict(deployment_id=deployment_id, deployment_mode=mode, snapshot_sha256=expected_sha256,
                promotion_sha256=hashlib.sha256(promotion_bytes).hexdigest(), profile_sha256=params_digest(profile))
    return provenance, promotion, profile, pins


def reconcile_deployment(owner_pid: int):
    """Close a killed sweep's reservation and bound trial without touching other host jobs."""
    from .registry import Phase1Registry

    reg = Phase1Registry()
    path = reg.path.parent.parent / "deployment/trials.jsonl"
    for rid in reg.status()["open_reservations"]:
        row = reg.get_open_reservation(rid)
        if (row and row["owner_pid"] == owner_pid and row["pack_ledger_path"] == str(path.resolve())
                and "validation_sha256" in row["params"]):
            reg.reconcile_abandoned(rid, reason="deployment_sweep_interrupted", force=True)


def run_deployment_cost_rescore(deployment_mode: str, snapshot_sha256: str) -> dict:
    """Spend one family study per fresh, qualified candidate batch. Never grant trading authority."""
    from . import data, lucid_bridge, phase1_frontier, registry

    tbbo._check_calibration_access(deployment=True)
    if os.getenv("HARNESS_PHASE", "phase1") != "phase1":
        raise PermissionError("Requires dedicated Phase 1 deployment validation")
    if deployment_mode not in ("broker_sim", "real_money") or not re.fullmatch("[0-9a-f]{64}", snapshot_sha256):
        raise ValueError("Expected a classified mode and published SHA-256")
    root = data.STATE_ROOT
    folder = root / "deployment"
    reg = registry.Phase1Registry()
    ledger = TrialLedger(folder / "trials.jsonl")
    with (folder / ".validation.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        provenance, promotion, profile, pins = _deployment_inputs(root, deployment_mode, snapshot_sha256)
        pack, design, hashes, receipts, checkout = _promotion_evidence(reg, promotion, provenance)
        arm = promotion["arm"]
        sha = provenance["candidate_commit"]
        limit = provenance["max_units_per_slot"]
        costs = lucid_bridge.deployment_cost_scenarios(profile, max_units_per_slot=limit)
        binding = dict(**pins, receipts=receipts, design=design, candidate_commit=sha, arm=arm, costs=costs,
                       dataset_hashes=hashes, profile=profile, max_units_per_slot=limit)
        decision_pins = dict(pins)
        if "eval_risk_scale_bps" in design["execution_config"]:
            decision_pins.update(eval_mode=design["eval_mode"], execution_config=design["execution_config"])
        study_id = f"deployment-{snapshot_sha256}"
        destination = folder / f"decision_{snapshot_sha256}.json"
        ledger.seed_prior_trials(registry.PRIOR_MNQ_TRIALS)
        rows = ledger_rows(ledger)
        summary = phase1_frontier._snapshot(rows)
        registry.check_prior_trials(registry.MNQ_FAMILY, summary["prior_trials"])
        prior = next((r for r in rows if r.get("study_id") == study_id), None)
        if prior:
            if params_digest(prior["params"]["binding"]) != params_digest(binding):
                raise ValueError("Deployment batch already registered with different evidence")
            terminal = next((r for r in rows if r.get("trial_id") == prior["trial_id"]
                             and r["status"] in ("COMPLETED", "FAILED")), None)
            if not terminal:
                raise ValueError("Interrupted deployment trial requires reconciliation")
            rid = prior["params"]["reservation_id"]
            registry_rows = reg._rows()
            reservation = reg._compute_state(registry_rows)["reservations"].get(rid)
            if (not reservation or reservation["state"] != terminal["status"]
                    or reservation["params"].get("validation_sha256") != params_digest(binding)
                    or not any(r["event"] in ("COMPLETE", "FAIL") and r["reservation_id"] == rid
                               and r["ledger_head"] == terminal["entry_hash"] for r in registry_rows)):
                raise ValueError("Missing matching terminal deployment reservation")
        else:
            if summary["open"]:
                raise ValueError("Reconcile open deployment trials before scoring")
            B = max(design["B"], reg.status()["next_min_B"])
            # Keep deployment records private. The shared registry spends alpha on the commitment only.
            params = dict(validation_sha256=params_digest(binding), B=B, era_bounds=design["era_bounds"],
                          horizon=design["horizon"], bootstrap_stride=design["bootstrap_stride"])
            reservation = reg.reserve(design["mechanism_key"], params, pack_id=pack.name,
                                      dataset_hashes=hashes, code_version=checkout, pack_ledger_path=ledger.path,
                                      owner_pid=int(os.getenv("HARNESS_DEPLOYMENT_OWNER_PID", os.getpid())),
                                      **design["thresholds"])
            rid, s = reservation["reservation_id"], reservation["study_s"]
            tid = None
            try:
                trial = dict(binding=binding, B=B, study_s=s, alpha_s=reservation["alpha_s"], reservation_id=rid)
                tid = ledger.preregister(study_id, arm, trial, params_digest(hashes), checkout)
                reg.bind_trials(rid, ledger.path, [tid])
                result = lucid_bridge.score_deployment_costs(
                    pack, design, arm, profile, study_s=s, B=B, max_units_per_slot=limit,
                )
                if (_deployment_inputs(root, deployment_mode, snapshot_sha256)[-1] != pins
                        or params_digest(binding) != params["validation_sha256"]
                        or datasets.verified_exam_hashes() != hashes or _deployment_checkout(pack, sha) != checkout):
                    raise ValueError("Deployment evidence changed during replay")
                terminal = ledger.complete(tid, _plain(result), result["verdict"])
            except BaseException as exc:
                if tid:
                    terminal = ledger.complete(tid, {"error_type": type(exc).__name__}, "FAILED", status="FAILED")
                reg.complete(rid, "FAILED", {}, status="FAILED", ledger_head=ledger.verify_chain())
                if tid:
                    write_json(destination, dict(**decision_pins, trial_id=tid, ledger_head=terminal["entry_hash"],
                                                 verdict="FAILED", validated_max_units_per_slot=0))
                raise
            reg.complete(rid, "COMPLETED", {}, ledger_head=terminal["entry_hash"])
        passed = terminal["status"] == "COMPLETED" and terminal["verdict"] == CHANGE
        decision = dict(**decision_pins, trial_id=terminal["trial_id"], ledger_head=terminal["entry_hash"],
                        verdict=terminal["verdict"], validated_max_units_per_slot=limit if passed else 0)
        if not destination.exists() or json.loads(destination.read_bytes()) != decision:
            write_json(destination, decision)
        return decision


def main():
    parser = argparse.ArgumentParser(prog="harness.studies", description="V1 studies, Gate D receipt and report")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, filename in OUTPUTS.items():
        command = commands.add_parser(name)
        command.add_argument("--out", type=Path, default=REPORTS / filename)
        if name.startswith("q"):
            command.add_argument("--B", type=int, default=1000)
    commands.add_parser("all").add_argument("--B", type=int, default=1000)
    validation = commands.add_parser("deployment-cost")
    validation.add_argument("--deployment-mode", required=True, choices=("broker_sim", "real_money"))
    validation.add_argument("--snapshot-sha256", required=True)
    args = parser.parse_args()
    if args.command == "deployment-cost":
        decision = run_deployment_cost_rescore(args.deployment_mode, args.snapshot_sha256)
        print("Deployment validation", decision["verdict"])
        return

    ledger, inputs = TrialLedger(), cache(lambda: prepare_era_inputs(args.B))

    def study(run):
        return lambda out: checkpoint(out, args.B, lambda: run(inputs(), ledger, code_version()))

    gate_d = _verified_gate_d(REPORTS / OUTPUTS["gate-d"]) if args.command == "all" else None
    steps = {"gate-d": _build_gate_d, "q1": study(run_q1_study), "q2": study(run_q2_study), "q3": study(run_q3_study),
             "report": lambda out: generate_decision_report(ledger=ledger, out=out, gate_d=gate_d)}
    for name in ("q1", "q2", "q3", "report") if args.command == "all" else [args.command]:
        out = REPORTS / OUTPUTS[name] if args.command == "all" else args.out
        steps[name](out)
        print(f"{name}: {out.name}", flush=True)


if __name__ == "__main__":
    main()
