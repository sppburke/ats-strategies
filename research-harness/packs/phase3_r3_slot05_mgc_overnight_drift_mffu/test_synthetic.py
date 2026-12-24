"""Synthetic tests and the power study for the MGC overnight-drift pack. Nothing here reads market data.

    python3 -B -m unittest -v packs.phase3_r3_slot05_mgc_overnight_drift_mffu.test_synthetic
    python3 -B -m packs.phase3_r3_slot05_mgc_overnight_drift_mffu.test_synthetic --drift 30 --seeds 10000 10010

The second form reruns part of the power table in HYPOTHESIS.md. It prints one JSON row per history and
is deterministic, so any split of the seeds across processes gives the same rows.
"""

import argparse
from collections import Counter
import contextlib
from dataclasses import replace
from functools import partial
import io
import json
from math import isfinite, sqrt
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import numpy as np
from packs.phase3_r3_slot05_mgc_overnight_drift_mffu import run_study
from numba import njit, prange

from harness import fleet_sim, lucid_bridge, mffu_sim, prop_bridge, registry
from harness.data import BarGrid, _reference_minute, cme_session_end
from harness.instruments import load_calendar, load_instrument
from harness.signals import compute_yardstick
from harness.sim_core import _ratchet
from harness.stats import TrialLedger
from packs.phase3_r3_slot05_mgc_overnight_drift_mffu.strategy import generate_events


MGC = load_instrument("MGC")
CALENDAR = load_calendar("cme_comex_metals")
SESSION_M = 1380
ARM = run_study.PARAM_GRID["below_average"]
CASH_OPEN_M = 930  # 08:30 CT, when the MNQ incumbents start


# --- Synthetic MGC history -------------------------------------------------------------------------------------------
# Assumptions, not measurements. Share of a day's variance by clock hour from 17:00 CT:
HOURLY_VARIANCE = np.array([.020, .020, .030, .040, .030, .022, .020, .025, .035, .045, .040, .035, .035, .040,
                            .095, .110, .110, .080, .050, .040, .040, .025, .013])
MINUTE_VARIANCE = np.repeat(HOURLY_VARIANCE / HOURLY_VARIANCE.sum() / 60, 60)
# Close-to-close SD in ticks: assumed successive low and high volatility regimes.
DAILY_SD = {"2023-05-15": 160, "2023-12-31": 190, "2024-06-30": 230, "2024-12-31": 270, "2025-06-30": 430,
            "2025-12-31": 560, "2026-03-31": 800, "2026-07-31": 600}


def metals_dates(first="2023-05-15", last="2026-07-31"):
    days = np.arange(np.datetime64(first), np.datetime64(last) + 1)
    return [str(d) for d in days if np.is_busday(d) and str(d) not in CALENDAR.full_holidays]


def make_grid(dates, bars, instrument="MGC", ends=None):
    """bars holds open, high, low and close as (sessions, 1380) arrays of prices."""
    days = np.array(dates, dtype="datetime64[D]").astype(np.int64)
    ends = np.array([CALENDAR.session_end(d) for d in dates] if ends is None else ends, dtype=np.int64)
    after_close = np.arange(SESSION_M + 1)[None, :] > ends[:, None]
    padded = []
    for values in (*bars, np.full((len(dates), SESSION_M), 100.0)):
        full = np.concatenate([np.full((len(dates), 1), np.nan), values], axis=1)
        full[after_close] = np.nan
        padded.append(full)
    return BarGrid(days, list(dates), *padded, ref=np.array([_reference_minute(int(d)) for d in days], dtype=np.int64),
                   session_end=ends, is_shortened=ends < SESSION_M, dataset_id="synthetic", symbol=instrument,
                   price_adjustment="back_adjusted" if instrument == "MGC" else "unadjusted")


def synthetic_history(seed, drift=0., decay=30., dates=None):
    """Synthetic MGC with transient demand at two handoffs. All price changes are in ticks.

    drift sets the amplitude per handoff at 200 ticks of daily volatility. A positive value
    plants a mild average premium plus a response to latent selling. The response can be
    negative on a rally. No trade decisions, stop levels or future shocks enter this model.
    """
    rng = np.random.default_rng(seed)
    dates = dates or metals_dates()
    days = np.array(dates, dtype="datetime64[D]").astype(np.int64)
    n = len(days)
    knots = np.array(list(DAILY_SD), dtype="datetime64[D]").astype(np.int64)
    level = np.exp(np.interp(days, knots, np.log(list(DAILY_SD.values()))))
    log_vol, shock = np.empty(n), 0.30 * rng.normal(size=n)
    log_vol[0] = shock[0]
    for d in range(1, n):
        log_vol[d] = 0.95 * log_vol[d - 1] + shock[d] * np.sqrt(1 - 0.95**2)
    sd = level * np.exp(log_vol - 0.30**2 / 2)

    minute_sd = sd[:, None] * np.sqrt(MINUTE_VARIANCE) * np.sqrt(3 / rng.chisquare(5, size=(n, SESSION_M)))
    steps = rng.standard_normal((n, SESSION_M, 4)) * (minute_sd / 2)[:, :, None]
    ends = np.array([CALENDAR.session_end(d) for d in dates])
    steps[np.arange(SESSION_M) >= ends[:, None]] = 0
    gap_sd = 0.05 * sd * np.where((days + 3) % 7 == 0, 4, 1)
    gap = gap_sd * rng.normal(size=n)
    early = gap + steps[:, :180].sum(axis=(1, 2))
    z = early / np.sqrt(sd**2 * MINUTE_VARIANCE[:180].sum() + gap_sd**2)
    selling = np.clip(-0.8 * z + 0.6 * rng.normal(size=n), -1.5, 1.5)
    pulse = drift * np.sqrt(sd / 200) * (0.25 + selling)
    for start_m in (180, 540):
        # A random delay of up to five minutes. Drift continues beyond the strategy's exit.
        elapsed = np.arange(180)[None, :] - rng.integers(0, 6, size=(n, 1))
        w = np.where(elapsed >= 0, np.exp(-elapsed / decay), 0.)
        w /= w.sum(axis=1, keepdims=True)
        steps[:, start_m:start_m + 180] += (pulse[:, None] * w / 4)[:, :, None]

    path = steps.reshape(n, -1).cumsum(axis=1)
    start = 20_000 + np.concatenate([[0.0], path[:-1, -1].cumsum()]) + gap.cumsum()
    price = (start[:, None] + path).reshape(n, SESSION_M, 4)
    opens = np.concatenate([start[:, None], price[:, :-1, -1]], axis=1)
    bars = (opens, np.maximum(price.max(axis=2), opens), np.minimum(price.min(axis=2), opens), price[:, :, -1])
    return make_grid(dates, [np.rint(b) * MGC.tick_size for b in bars])


def synthetic_mnq(dates, seed=1):
    """A random walk on the MNQ calendar, only so the scorer can run its diversification table."""
    rng = np.random.default_rng(seed)
    close = 60_000 + (rng.normal(size=(len(dates), SESSION_M)) * 9).cumsum(axis=1)
    opens = np.concatenate([close[:, :1], close[:, :-1]], axis=1)
    bars = (opens, np.maximum(opens, close) + 4, np.minimum(opens, close) - 4, close)
    return make_grid(dates, [np.rint(b) * 0.25 for b in bars], "MNQ", [cme_session_end(d) for d in dates])


# --- Fast MFFU simulator, for the power study only -------------------------------------------------------------------
# The production simulator walks the minute bars again for every evaluation trade, because the profit target depends on
# the account. This one tabulates the exit for every target once. test_fast_simulator_is_exact holds it to identical bits.
TARGETS = 3200


@njit
def _exit_table(E, ev):
    """Gross ticks and exit bar of each event for every target in ticks. Column 0 is no target."""
    tick = ev.tick_size
    gross = np.zeros((len(E), TARGETS), np.int32)
    bar = np.zeros((len(E), TARGETS), np.int32)
    for k in range(len(E)):
        if ev.fills[k, 0] < 0:
            continue
        d, typ, side, stop = int(E[k, 0]), int(E[k, 2]), int(E[k, 3]), int(E[k, 4])
        entry, last = round(ev.fills[k, 1] / tick), int(ev.cutoff_m[k])
        reached, g, x = 1, 0, 0
        for m in range(int(ev.fills[k, 0]), last + 1):
            if not (isfinite(ev.O[d, m]) and isfinite(ev.H[d, m]) and isfinite(ev.L[d, m]) and isfinite(ev.C[d, m])):
                continue
            opened = side * (round(ev.O[d, m] / tick) - entry)
            best, worst = side * (round(ev.H[d, m] / tick) - entry), side * (round(ev.L[d, m] / tick) - entry)
            if side < 0:
                best, worst = worst, best
            if opened <= -stop:
                g, x = opened - int(ev.stop[typ]), m
                break
            stopped = worst <= -stop
            limit = opened if stopped and ev.stop_first else best
            while reached < min(TARGETS, limit):  # a limit order needs a trade one tick through it
                gross[k, reached], bar[k, reached] = reached, m
                reached += 1
            if stopped:
                g, x = -stop - int(ev.stop[typ]), m
                break
            if m == last:
                g, x = side * (round(ev.C[d, m] / tick) - entry) - int(ev.timed[typ]), m
        if x == 0:
            raise ValueError("Missing exit bar")
        gross[k, 0], bar[k, 0] = g, x
        gross[k, reached:], bar[k, reached:] = g, x
    return gross, bar


@njit
def _eval_day(d, eo, E, ev, gross, bar, live, state, used):
    """mffu_sim._eval_day with its bar walk replaced by a table lookup."""
    eps = mffu_sim._CASH_EPS
    cash = model = state.confirmed_profit
    if cash - state.floor < mffu_sim._ABANDON - eps:
        return state, -1
    tick_dollars = ev.tick_size * ev.point_value
    used[:] = 0
    busy, best, days, status = -1, state.best_day, state.trade_days, 0
    for k in range(eo[d], eo[d + 1]):
        m, typ = int(E[k, 1]), int(E[k, 2])
        if m < busy or used[typ] >= mffu_sim._ENTRIES or m >= ev.cutoff_m[k] or not live[k]:
            continue
        n, target = mffu_sim._eval_size(int(E[k, 4]), int(E[k, 5]), min(model, cash), state.floor,
                                        max(model, cash) - state.confirmed_profit, tick_dollars, ev.internal,
                                        max(ev.internal, ev.real_fee), min(ev.max_micros, mffu_sim._MAX_N))
        if not n:
            continue
        used[typ] += 1
        if ev.fills[k, 0] < 0:
            continue
        if target >= TARGETS:
            busy, dollars = fleet_sim._eval_walk(ev, d, k, typ, int(E[k, 3]), int(E[k, 4]), target)
        else:
            busy, dollars = bar[k, target], gross[k, target] * tick_dollars
        model += n * (dollars - ev.internal)
        cash += n * (dollars - ev.real_fee)
        days = state.trade_days + 1
        best = max(state.best_day, cash - state.confirmed_profit)
        if (cash >= mffu_sim._PASS - eps and days >= mffu_sim._DAYS
                and best <= mffu_sim._CONSISTENCY * cash + eps):
            status = 1
            break
        if cash <= state.floor + 1.0 + eps:
            status = -1
            break
    floor = _ratchet(state.floor, cash, mffu_sim._DD, mffu_sim._LOCK)
    if cash - floor < mffu_sim._ABANDON - eps:
        status = -1
    return mffu_sim._Account(cash, model, floor, days, best, 0, 0.0), status


@njit
def _path(seq, eo, E, P, ev, gross, bar, live, slots, opening, lag, monthly, tax):
    """mffu_sim._path with the table-driven evaluation day."""
    eps, fee = mffu_sim._CASH_EPS, mffu_sim._FEE
    states = [mffu_sim._NEW for _ in range(slots)]
    phase, bank = np.zeros(slots, np.int8), np.zeros(len(seq))
    used = np.zeros(len(ev.timed), np.int64)
    wallet = low = opening
    settled = fees = vps = escrow = pending = 0.0
    passes = fails = payouts = retired = funded_sessions = 0
    for j in range(len(seq)):
        d = seq[j]
        if bank[j] > 0:
            wallet, settled, escrow = fleet_sim._settle(bank[j], wallet, settled, fees, escrow, tax, True)
        if (j + 1) % 21 == 0:
            wallet -= monthly
            vps += monthly
        approvals = 0.0
        for s in range(slots):
            if phase[s] == fleet_sim._EMPTY and low >= -eps and wallet >= fee - eps:
                wallet -= fee
                fees += fee
                phase[s], states[s] = fleet_sim._EVAL, mffu_sim._NEW
            if phase[s] == fleet_sim._EVAL:
                states[s], status = _eval_day(d, eo, E, ev, gross, bar, live, states[s], used)
                if status > 0:
                    passes += 1
                    phase[s], states[s] = fleet_sim._FUNDED, mffu_sim._NEW
                elif status < 0:
                    fails += 1
                    phase[s] = fleet_sim._EMPTY
            elif phase[s] == fleet_sim._FUNDED:
                funded_sessions += 1
                state, amount = mffu_sim._funded_day(d, eo, E, P, ev, states[s])
                states[s] = state
                if amount > 0:
                    approvals += mffu_sim._SPLIT * amount
                    payouts += 1
                if state.confirmed_profit - state.floor < mffu_sim._STUCK - eps:
                    retired += int(state.confirmed_profit > state.floor + eps)
                    phase[s] = fleet_sim._EMPTY
        low = min(low, wallet)
        if approvals > 0:
            wallet, settled, escrow, pending = fleet_sim._bank_approval(
                approvals, bank, j, lag, wallet, settled, fees, escrow, tax, True, pending)
    equity = 0.0
    for s in range(slots):
        if phase[s] == fleet_sim._FUNDED:
            equity += states[s].confirmed_profit
    ruined = low < -eps or (not np.any(phase) and pending == 0.0 and wallet < fee - eps)
    return fleet_sim.FleetResult(wallet - opening, settled, pending, fees, vps, escrow, wallet, low, 0.0, 0.0,
                                 1.0 if ruined else 0.0, 1.0 if not payouts else 0.0, 0.0, equity, float(passes),
                                 float(fails), float(payouts), 0.0, 0.0, 0.0, float(retired), 0.0,
                                 float(funded_sessions))


@njit(parallel=True)
def _batch(seqs, eo, E, P, ev, gross, bar, live, slots, opening, lag, monthly, tax):
    out = np.empty((len(seqs), len(fleet_sim.FLEET_COLUMNS)))
    for b in prange(len(seqs)):
        row = _path(seqs[b], eo, E, P, ev, gross, bar, live, slots, opening, lag, monthly, tax)
        for col in range(len(fleet_sim.FLEET_COLUMNS)):
            out[b, col] = row[col]
    return out


def fast_mffu_batch(seqs, A, eo, E, P, ev, policy=mffu_sim.MffuPolicy(), *, tables=None):
    """Drop-in for mffu_sim.simulate_mffu_batch when every event is generic and priced in whole ticks."""
    if ev.incumbent_flag.any() or not ev.whole_ticks or ev.touch:
        raise ValueError("The table covers whole-tick generic events only")
    if tables is None:
        tables = {}
    key = id(ev.fills)
    if key not in tables:
        if len(tables) >= 4:
            tables.clear()
        live = np.isfinite(ev.O[E[:, 0].astype(np.int64), E[:, 1].astype(np.int64)])
        tables[key] = (*_exit_table(E, ev), live, ev.fills)  # retain fills to prevent id reuse
    gross, bar, live, _ = tables[key]
    return _batch(seqs, eo, E, P, ev, gross, bar, live, policy.n_slots, float(policy.opening_wallet),
                  policy.settlement_days, float(policy.vps_monthly_usd), policy.tax_rate)


# --- Power study -----------------------------------------------------------------------------------------------------
STRESSES = ("half_edge", "stress_fee", "track2_1x", "track2_2x")


def score_history(grid, B, verify=False):
    """Judge one history with the registered design at s = 1, using the harness's own scorer and verdict rules."""
    design = prop_bridge.build_prop_reservation_payload(
        run_study.PARAM_GRID, run_study.GRID_LAYOUT, **dict(run_study.STUDY, B=B))
    grid = prop_bridge.screen_sessions(grid, max_exit_m=design["economics"]["max_exit_m"], news=True,
                                       required_minutes=design["required_minutes"])
    mnq = synthetic_mnq([d for d in grid.dates if d != "2025-01-09"])
    mnq = prop_bridge.screen_sessions(mnq, max_exit_m=design["economics"]["max_exit_m"], news=True,
                                      required_minutes=(1095, 1096, 1290, 1291))
    sessions, _ = prop_bridge._sessions({"primary": grid, "mnq": mnq}, design)
    with mock.patch.object(mffu_sim, "simulate_mffu_batch", partial(fast_mffu_batch, tables={})):
        lead, verdicts, cells, _, diagnostics = prop_bridge._score(
            {"primary": grid, "mnq": mnq}, sessions, design, generate_events, dict.fromkeys(run_study.PARAM_GRID), 1, False)
    if verify:
        # Independent replay with the public runner, including its unmodified MFFU simulator.
        with tempfile.TemporaryDirectory() as folder:
            result = prop_bridge.run_prop_study(
                "synthetic-reference", grid, generate_events, run_study.PARAM_GRID, run_study.GRID_LAYOUT,
                mode="standalone", study_s=1, ledger_path=Path(folder) / "trials.jsonl", mnq_grid=mnq,
                git_sha=os.getenv("HARNESS_CODE_VERSION") or "0" * 40, allow_small_b_synthetic=True,
                **dict(run_study.STUDY, B=B))
        if (result["lead"] != lead or result["design"] != design or result["mnq_diagnostics"] != diagnostics
                or any(result["verdicts"][a]["verdict"] != v[0] for a, v in verdicts.items())):
            raise AssertionError("Reference verdict, design or diversification mismatch")
        for row in result["rows"]:
            fast = cells[row["series"], row["scenario"], row["era"], row["L"]][row["arm"]]
            if any(row[key] != value for key, value in fast.items()):
                raise AssertionError(f"Reference row differs: {row}")
    return design, lead, verdicts, cells


def trade_diagnostics(grid, lead):
    """Measure the actual rounded entry shift for each executed, stressed one-micro trade."""
    yard = compute_yardstick(grid)
    rows = generate_events(grid, MGC, run_study.PARAM_GRID[lead])
    eo, E, flags, names = lucid_bridge.build_phase1_tape(grid, yard, rows, mode="standalone")
    limits = mffu_sim.news_flatten_m(grid.dates, E, grid.O)
    worlds = run_study.build_design()["cost_scenarios"]
    out = {}
    for world in ("base", "half_edge"):
        P, _, _ = lucid_bridge.price_phase1_tape(
            grid, yard, eo, E, flags, names, worlds[world],
            warmup_end_date=grid.dates[run_study.STUDY["warmup_sessions"]],
            max_exit_m=mffu_sim.SAFETY_FLAT, max_micros=30, instrument=MGC, news_flatten_m=limits)
        k = lucid_bridge.one_micro_trades(E, P)
        if world == "base":
            raw = P
            out.update(count=len(k), wins=int((P[k, 2] * MGC.point_value > worlds["base"]["rt_fee"]).sum()),
                       gross_ticks=int(np.rint(P[k, 2].sum() / MGC.tick_size)),
                       stop_ticks=int(E[k, 4].sum()))
        else:
            shifts = np.rint((P[k, 4] - raw[k, 4]) / MGC.tick_size)
            out.update(shift_ticks=int(shifts.sum()), at_or_above_20pct=int((5 * shifts >= E[k, 4]).sum()))
    return out


def power_row(seed, drift, decay=30., B=2000, verify=False):
    """The verdict on one history, with the gates its lead arm passed in both eras."""
    grid = synthetic_history(seed, drift, decay)
    design, lead, verdicts, cells = score_history(grid, B, verify)
    eras, thresholds = tuple(design["era_bounds"]), design["thresholds"]
    base = [cells["primary", "base", e, 21][lead] for e in eras]
    every = [cells["primary", "base", e, L][lead] for e in eras for L in design["blocks"]]
    gates = {s: all(cells["primary", s, e, 21][lead]["mean"] > 0 for e in eras) for s in STRESSES}
    gates["significant"] = all(r["mean"] >= thresholds["delta_min"] and r["adj_lower_vs_zero"] > 0
                               and r["p_adj_vs_zero"] <= registry.alpha_for_study(1) for r in every)
    gates["risk"] = all(r["p_ruin"] <= thresholds["max_ruin_prob"] and r["worst5_outlay"] <= thresholds["max_outlay"] + 0.005
                        for r in base)
    return dict(seed=seed, drift=drift, decay=decay, B=B, lead=lead,
                worst_p_adj=max(r["p_adj_vs_zero"] for r in every),
                trades=trade_diagnostics(grid, lead),
                verdict=verdicts[lead][0], gates=gates, base_cash=[round(r["mean"]) for r in base],
                half_edge_cash=[round(cells["primary", "half_edge", e, 21][lead]["mean"]) for e in eras],
                track2_2x_cash=[round(cells["primary", "track2_2x", e, 21][lead]["mean"]) for e in eras])


def power_summary(rows):
    """Aggregate independent histories. The bootstrap replicates do not count as new histories."""
    n = len(rows)
    if not n or len({r["seed"] for r in rows}) != n or len({(r["B"], r["drift"], r["decay"]) for r in rows}) != 1:
        raise ValueError("Supply distinct seeds from one synthetic scenario")
    counts = Counter(r["verdict"] for r in rows)
    p = counts["CHANGE"] / n
    z = 1.959963984540054
    center = (p + z**2 / (2*n)) / (1 + z**2/n)
    radius = z * sqrt(p*(1-p)/n + z**2/(4*n**2)) / (1 + z**2/n)
    trades = Counter()
    for r in rows:
        trades.update(r["trades"])
    # A separate diagnostic, never a substitute for the harness's verdict.
    changes_below_20pct = sum(
        r["verdict"] == "CHANGE" and 5 * r["trades"]["shift_ticks"] < r["trades"]["stop_ticks"]
        for r in rows
    )
    return dict(histories=n, verdicts=counts, power=p, wilson95=[max(0., center-radius), min(1., center+radius)],
                changes_below_20pct=changes_below_20pct,
                gates={g: sum(r["gates"][g] for r in rows) for g in rows[0]["gates"]},
                trades=trades, leads=Counter(r["lead"] for r in rows),
                median_cash={k: np.median([r[k] for r in rows], axis=0).tolist()
                             for k in ("base_cash", "half_edge_cash", "track2_2x_cash")})


# --- Tests -----------------------------------------------------------------------------------------------------------
def handmade_grid(last_move, span=100, n=26):
    """The first n-1 sessions alternate +40 and -40 ticks with an early range of span."""
    dates = metals_dates("2024-01-02", "2024-03-29")[:n]
    moves = [40 if i % 2 == 0 else -40 for i in range(n - 1)] + [last_move]
    c = np.repeat((20_000 + np.cumsum(moves))[:, None], SESSION_M, axis=1)
    h, l = c.copy(), c.copy()
    h[:, 59] += span // 2
    l[:, 119] -= span - span // 2
    return make_grid(dates, [b * MGC.tick_size for b in (c, h, l, c)])


class StrategyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grid = synthetic_history(7, drift=30)

    def test_filter_and_stop_by_hand(self):
        # Lagged signed mean 0, absolute mean 40. The thresholds are 0 and -20 ticks.
        for move, loose, strict in ((-21, True, True), (-20, True, True), (-19, True, False),
                                    (0, True, False), (1, False, False)):
            grid = handmade_grid(move)
            for params, admitted in zip(run_study.PARAM_GRID.values(), (loose, strict)):
                events = generate_events(grid, MGC, params)
                expected = [[25, 180, 1, 1, 80, 0, 270], [25, 540, 2, 1, 80, 0, 630]] if admitted else []
                self.assertEqual(events[events[:, 0] == 25].tolist(), expected, (move, params))

    def test_signed_drift_and_lagged_range(self):
        grid = handmade_grid(1)
        self.assertFalse(np.any(generate_events(grid, MGC, ARM)[:, 0] == 25))
        grid.C[-2, 180] += 40 * MGC.tick_size  # prior signed mean rises by two ticks
        grid.H[-1, 75] += 500 * MGC.tick_size  # today's range must not enter the stop
        events = generate_events(grid, MGC, ARM)
        self.assertEqual(events[events[:, 0] == 25, 4].tolist(), [80, 80])

    def test_stop_clamps_and_warmup(self):
        for span, stop in ((60, 65), (90, 72), (100, 80), (900, 85)):
            self.assertEqual(set(generate_events(handmade_grid(-10, span), MGC, ARM)[:, 4]), {stop})
        empty = generate_events(handmade_grid(-10, n=21), MGC, ARM)
        self.assertEqual((empty.dtype, empty.shape), (np.int64, (0, 7)))
        for override in ({"stop_min": 39}, {"stop_min": 0}, {"stop_max": 86}, {"stop_min": 65.5}):
            with self.assertRaises(ValueError):
                generate_events(handmade_grid(0), MGC, {**ARM, **override})

    def test_contract_for_every_arm(self):
        self.assertEqual(len(self.grid.days), 831)  # the session count of the staged file
        for name, params in run_study.PARAM_GRID.items():
            events = generate_events(self.grid, MGC, params)
            lucid_bridge.validate_generic_events(events, self.grid, max_exit_m=mffu_sim.SAFETY_FLAT)
            day, decision, sleeve, side, stop, target, exit_m = events.T
            self.assertEqual(events.dtype, np.int64)
            self.assertTrue(set(zip(decision, sleeve)) == {(180, 1), (540, 2)} and (side == 1).all())
            self.assertTrue(((stop >= 65) & (stop <= 85)).all() and (target == 0).all(), name)
            self.assertTrue((decision >= 180).all() and (decision <= 570).all())
            self.assertTrue((exit_m == decision + 90).all() and exit_m.max() < 860 < CASH_OPEN_M)
            self.assertGreaterEqual(day.min(), run_study.STUDY["warmup_sessions"])
            self.assertEqual(len({(d, s) for d, s in zip(day, sleeve)}), len(events))
            limits = mffu_sim.news_flatten_m(self.grid.dates, events, self.grid.O)
            self.assertTrue((limits >= exit_m).all(), "a funded news rule reaches the overnight window")

    def test_input_gaps_and_prior_close(self):
        for day, m, left in ((25, 180, []), (25, 540, [1]), (24, 1380, []), (25, 300, [1, 2])):
            grid = handmade_grid(-30)
            for bars in (grid.O, grid.H, grid.L, grid.C, grid.V):
                bars[day, m] = np.nan
            events = generate_events(grid, MGC, ARM)
            self.assertEqual(events[events[:, 0] == 25, 2].tolist(), left, (day, m))

    def test_session_screen_and_stale_close(self):
        design = run_study.build_design()
        self.assertEqual(design["required_minutes"], [270, 570, 630])
        for minute in (1, 270, 570, 630, 1325, 1380):
            raw = handmade_grid(-30)
            raw.C[-2, minute] = np.nan
            grid = prop_bridge.screen_sessions(raw, max_exit_m=mffu_sim.SAFETY_FLAT, news=True,
                                               required_minutes=design["required_minutes"])
            self.assertEqual(grid.dates, raw.dates[:-2] + raw.dates[-1:])
            self.assertFalse(np.any(generate_events(grid, MGC, ARM)[:, 0] == len(grid.days) - 1))

    def test_clock_changes_and_shortened_previous_session(self):
        # Prior close follows each COMEX calendar endpoint. Chicago decisions keep fixed offsets.
        grid = self.grid
        days = np.flatnonzero((np.diff(grid.ref) != 0) | grid.is_shortened[:-1]) + 1
        self.assertEqual(set(grid.session_end[days - 1]), {1140, 1185, 1230, 1245, 1380})
        for d in days:
            if d <= 21:
                continue
            close = grid.C.copy()
            close[d, 180] = close[d-1, grid.session_end[d-1]] - 1000
            events = generate_events(replace(grid, C=close), MGC, ARM)
            self.assertEqual(events[events[:, 0] == d, 1].tolist(), [180, 540])

    def test_friction_law(self):
        costs = prop_bridge.resolve_economics("mffu", "MGC")["cost_scenarios"]["track2_2x"]
        round_trip = costs["rt_fee"] + 2 * costs["slip_ticks"] * MGC.tick_size * MGC.point_value
        self.assertAlmostEqual(round_trip, 10.58)
        self.assertLess(round_trip / (ARM["stop_min"] * MGC.tick_size * MGC.point_value), 0.22)

    def test_adding_a_constant_changes_nothing(self):
        half_tick = replace(self.grid, **{k: getattr(self.grid, k) + 0.05 for k in "OHLC"})
        for base in (self.grid, half_tick):
            for params in run_study.PARAM_GRID.values():
                expected = generate_events(base, MGC, params)
                for ticks in (12347, -9001, 1):
                    moved = replace(base, **{k: getattr(base, k) + ticks * MGC.tick_size for k in "OHLC"})
                    np.testing.assert_array_equal(expected, generate_events(moved, MGC, params))

    def test_causal_at_every_kind_of_probe(self):
        short = int(np.flatnonzero(self.grid.is_shortened)[3])
        for params in run_study.PARAM_GRID.values():
            lucid_bridge.verify_causality_suite(self.grid, MGC, generate_events, params)
        events = generate_events(self.grid, MGC, ARM)
        busy = int(events[len(events) // 2, 0])
        for day in (busy, short, 21):
            for m in (179, 180, 181, 270, 539, 540, 541, 630):
                lucid_bridge.assert_truncated_future_causal(
                    self.grid, MGC, generate_events, ARM, probe_day=day, probe_m=m)

    def test_a_peeking_version_is_caught(self):
        def peek(grid, instrument, params):
            events = generate_events(grid, instrument, params)
            return events[grid.C[events[:, 0], events[:, 6]] > grid.C[events[:, 0], events[:, 1]]]

        with self.assertRaises(AssertionError):
            lucid_bridge.verify_causality_suite(self.grid, MGC, peek, ARM)


class ExecutionTests(unittest.TestCase):
    """Trades worked by hand, then priced by the engine the study uses. Fills are in ticks from 20,000."""

    def price(self, edits, scenario="base", dates=("2024-03-04", "2024-03-05"), target=0):
        flat = np.full((len(dates), SESSION_M), 20_000.0)
        bars = [flat.copy() for _ in range(4)]
        for (m, column), value in edits.items():
            bars["OHLC".index(column)][1, m - 1] = 20_000 + value
        opens, high, low, close = bars
        high, low = np.maximum.reduce([opens, high, close]), np.minimum.reduce([opens, low, close])
        grid = make_grid(dates, [b * MGC.tick_size for b in (opens, high, low, close)])
        events = np.array([(1, 180, 1, 1, 80, target, 270), (1, 540, 2, 1, 80, target, 630)], dtype=np.int64)
        yard = compute_yardstick(grid)
        eo, E, flags, names = lucid_bridge.build_phase1_tape(grid, yard, events, mode="standalone")
        paths, _, _ = lucid_bridge.price_phase1_tape(
            grid, yard, eo, E, flags, names, prop_bridge.resolve_economics("mffu", "MGC")["cost_scenarios"][scenario],
            warmup_end_date=dates[0], max_exit_m=mffu_sim.SAFETY_FLAT, max_micros=30, instrument=MGC,
            news_flatten_m=mffu_sim.news_flatten_m(grid.dates, E, grid.O))
        taken = lucid_bridge.one_micro_trades(E, paths)
        return [(int(E[k, 2]), int(paths[k, 1]), round(paths[k, 2] / MGC.tick_size)) for k in taken]

    def test_next_open_and_timed_exit(self):
        self.assertEqual(self.price({(181, "O"): 4, (270, "C"): 30}), [(1, 270, 26), (2, 630, 0)])

    def test_stop_and_london_open(self):
        self.assertEqual(self.price({(200, "L"): -80, (630, "C"): 25}), [(1, 200, -80), (2, 630, 25)])

    def test_gap_through_the_stop_is_not_capped(self):
        self.assertEqual(self.price({(200, "O"): -130})[0], (1, 200, -130))

    def test_limit_requires_trade_through(self):
        # Invented target for execution parity. The registered funded trades have target zero.
        self.assertEqual(self.price({(200, "H"): 60}, target=60)[0], (1, 270, 0))
        self.assertEqual(self.price({(200, "H"): 61}, target=60)[0], (1, 200, 60))

    def test_ambiguous_bar(self):
        both = {(200, "H"): 61, (200, "L"): -80}
        self.assertEqual(self.price(both, target=60)[0], (1, 200, -80))
        self.assertEqual(self.price(both, "target_first", target=60)[0], (1, 200, 60))

    def test_double_slippage(self):
        # The stop is 80 below the worse fill. An excursion of -76 now reaches it.
        self.assertEqual(self.price({(270, "C"): 30}, "track2_2x")[0], (1, 270, 22))
        self.assertEqual(self.price({(200, "L"): -76}, "track2_2x")[0], (1, 200, -84))
        self.assertEqual(self.price({(200, "L"): -76})[0], (1, 270, 0))

    def test_half_day_and_fomc_day_are_unaffected(self):
        for dates in (("2024-07-03", "2024-07-04"), ("2026-01-27", "2026-01-28")):
            self.assertEqual(self.price({(630, "C"): 30}, dates=dates), [(1, 270, 0), (2, 630, 30)])

    def test_half_edge_moves_stop_and_late_open_cannot_escape_window(self):
        dates = ("2024-03-04", "2024-03-05")
        bars = [np.full((2, SESSION_M), 20_000.) for _ in range(4)]
        # First Asia trade earns 24 ticks. Tomorrow the long fill and its stop both rise by 12.
        bars[1][0, 269] += 24
        bars[3][0, 269] += 24
        bars[2][1, 199] -= 68
        for a in bars:
            a[1, 540:569] = np.nan
        grid = make_grid(dates, [b * MGC.tick_size for b in bars])
        events = np.array([[0, 180, 1, 1, 80, 0, 270], [1, 180, 1, 1, 80, 0, 270],
                           [1, 540, 2, 1, 80, 0, 630]], dtype=np.int64)
        yard = compute_yardstick(grid)
        eo, E, flags, names = lucid_bridge.build_phase1_tape(grid, yard, events, mode="standalone")
        paths, ev, _ = lucid_bridge.price_phase1_tape(
            grid, yard, eo, E, flags, names, run_study.build_design()["cost_scenarios"]["half_edge"],
            warmup_end_date=dates[1], max_exit_m=mffu_sim.SAFETY_FLAT, max_micros=30, instrument=MGC,
            news_flatten_m=mffu_sim.news_flatten_m(grid.dates, E, grid.O))
        self.assertEqual(ev.fills[:, 0].tolist(), [181, 181, 570])
        np.testing.assert_array_equal(np.rint(paths[:, 4] / MGC.tick_size), [20_000, 20_012, 20_000])
        np.testing.assert_array_equal(paths[:, 1], [270, 200, 630])
        np.testing.assert_array_equal(np.rint(paths[:, 2] / MGC.tick_size), [24, -80, 0])


class StudyTests(unittest.TestCase):
    def test_fast_simulator_is_exact(self):
        grid = synthetic_history(3, drift=22)
        yard, rng = compute_yardstick(grid), np.random.default_rng(5)
        rows = generate_events(grid, MGC, run_study.PARAM_GRID["deep_discount"])
        rows[::7, 3], rows[::3, 5] = -1, 60  # also cover shorts and a strategy target
        eo, E, flags, names = lucid_bridge.build_phase1_tape(grid, yard, rows, mode="standalone")
        seqs = rng.integers(21, len(grid.days), size=(24, 252))
        limits = mffu_sim.news_flatten_m(grid.dates, E, grid.O)
        for name in run_study.build_design()["cost_scenarios"]:
            P, ev, _ = lucid_bridge.price_phase1_tape(
                grid, yard, eo, E, flags, names, prop_bridge.resolve_economics("mffu", "MGC")["cost_scenarios"][name],
                warmup_end_date=grid.dates[21], max_exit_m=mffu_sim.SAFETY_FLAT, max_micros=30, instrument=MGC,
                news_flatten_m=limits)
            production = mffu_sim.simulate_mffu_batch(seqs, yard, eo, E, P, ev)
            self.assertEqual(production.tobytes(), fast_mffu_batch(seqs, yard, eo, E, P, ev).tobytes(), name)
            passes, fails = production[:, 14].sum(), production[:, 15].sum()
            self.assertTrue(passes > 0 and fails > 0, "the comparison must reach funded accounts")

    def test_reservation(self):
        out = io.StringIO()
        with mock.patch("sys.argv", ["run_study.py", "--print-reservation"]), contextlib.redirect_stdout(out):
            run_study.main()
        spec = json.loads(out.getvalue())
        design = run_study.build_design()
        self.assertEqual(list(spec), ["mechanism_key", "hypothesis_family", "delta_min", "max_ruin_prob", "max_outlay",
                                      "params"])
        self.assertEqual(registry.params_digest(spec["params"]), registry.params_digest(design))
        self.assertEqual((design["firm"], design["symbol"], design["arms"]["mode"], design["B"]),
                         ("mffu", "MGC", "standalone", 2000))
        self.assertEqual(design["era_bounds"], prop_bridge.GOLD_ERAS)
        self.assertEqual(design["hypothesis_family"], "mgc_overnight_drift_mffu")
        self.assertEqual(design["phase"], "phase3")
        self.assertEqual((design["blocks"], design["horizon"]), ([21, 63], 252))
        self.assertEqual(mffu_sim.MFFU["strategy_v3_defaults"]["funded_day_cap_usd"], 0)
        self.assertEqual((MGC.tick_size, MGC.point_value, MGC.default_slippage_ticks), (0.1, 10., 2))
        self.assertEqual((design["economics"]["base_rt_fee"], design["economics"]["stress_rt_fee"]), (2.58, 4.5))
        self.assertEqual((design["economics"]["eval_fee"], design["economics"]["max_micros"],
                          design["economics"]["n_slots"]), (165.0, 30, 3))
        with tempfile.TemporaryDirectory() as folder:
            row = registry.Phase1Registry(Path(folder) / "registry.jsonl", phase="phase3").reserve(
                spec["mechanism_key"], spec["params"], pack_id="synthetic", dataset_hashes={"synthetic": "0" * 64},
                code_version="0" * 40, hypothesis_family=spec["hypothesis_family"], require_design=True,
                **{k: spec[k] for k in ("delta_min", "max_ruin_prob", "max_outlay")})
        self.assertEqual((row["study_s"], row["alpha_s"], row["prior_trials_total"]), (1, 0.05, 0))

    def test_host_runner_matches_reservation(self):
        env = {"HARNESS_STUDY_S": "1", "HARNESS_CODE_VERSION": "f" * 40}
        with (mock.patch.dict(os.environ, env), mock.patch("sys.argv", ["run_study.py"]),
              mock.patch.object(run_study, "run_prop_study") as runner, contextlib.redirect_stdout(io.StringIO())):
            run_study.main()
        runner.assert_called_once()
        study_id, primary, strategy, params, layout = runner.call_args.args
        self.assertIn(env["HARNESS_CODE_VERSION"], study_id)
        self.assertIsNone(primary)
        self.assertIs(strategy, generate_events)
        options = runner.call_args.kwargs.copy()
        self.assertEqual(options.pop("study_s"), 1)
        self.assertEqual(options.pop("ledger_path"), run_study.PACK_DIR / "ledger/trials.jsonl")
        self.assertEqual(options.pop("report_out"), run_study.PACK_DIR / "reports/study_report.md")
        self.assertEqual(prop_bridge.build_prop_reservation_payload(params, layout, **options), run_study.build_design())

    def test_full_study_on_driftless_bars(self):
        """The registered design through run_prop_study: causality, scoring, ledger, report and MNQ table."""
        dates = metals_dates("2024-06-03", "2025-06-30")
        mnq_dates = [d for d in dates if d != "2025-01-09"]  # MNQ closed at 08:30 CT that day
        with tempfile.TemporaryDirectory() as folder:
            ledger, report = Path(folder) / "trials.jsonl", Path(folder) / "report.md"
            result = prop_bridge.run_prop_study(
                "synthetic", synthetic_history(11, dates=dates), generate_events, run_study.PARAM_GRID,
                run_study.GRID_LAYOUT, study_s=1, ledger_path=ledger, report_out=report, mnq_grid=synthetic_mnq(mnq_dates),
                git_sha=os.getenv("HARNESS_CODE_VERSION") or "0" * 40, allow_small_b_synthetic=True,
                **dict(run_study.STUDY, B=20))
            self.assertEqual(result["ledger_head"], TrialLedger(ledger).verify_chain())
            for marker in ("PROVISIONAL_SINGLE_FEED", "PROVISIONAL_INCOMPLETE_NEWS", "MNQ diversification"):
                self.assertIn(marker, report.read_text(encoding="utf-8"))
        self.assertEqual({v["verdict"] for v in result["verdicts"].values()}, {"KEEP"})
        self.assertFalse(result["actionable_change"])
        self.assertEqual(result["restrictions"], ["PROVISIONAL_SINGLE_FEED", "PROVISIONAL_INCOMPLETE_NEWS", "SYNTHETIC"])
        self.assertEqual(set(result["mnq_diagnostics"]), set(run_study.PARAM_GRID))
        for diagnostics in result["mnq_diagnostics"].values():
            self.assertEqual(diagnostics["aligned_sessions"], len(mnq_dates) - 21)
            self.assertGreater(diagnostics["candidate_days"], 50)
            self.assertTrue(-1 <= diagnostics["daily_net_corr"] <= 1)
            self.assertTrue(isfinite(diagnostics["cond_pnl_on_mnq_losing_days"]))

    def test_verdict_responds_to_the_planted_drift(self):
        rows = [power_row(0, drift, B=60, verify=bool(drift)) for drift in (0., 34.)]
        self.assertEqual(rows[0]["verdict"], "KEEP")
        self.assertLess(max(rows[0]["base_cash"]), min(rows[1]["base_cash"]))
        self.assertTrue(rows[1]["gates"]["track2_2x"] and rows[1]["gates"]["risk"])
        self.assertTrue(rows[1]["gates"]["half_edge"])
        self.assertEqual(power_summary(rows[:1])["power"], 0)
        self.assertEqual(power_summary(rows[:1])["changes_below_20pct"], 0)
        with self.assertRaises(ValueError):
            power_summary(rows)


def main():
    parser = argparse.ArgumentParser(description="Rerun part of the power study, one JSON row per history.")
    parser.add_argument("--drift", type=float, required=True, help="pulse amplitude, ticks at 200 daily SD")
    parser.add_argument("--decay", type=float, default=30., help="pulse decay time in minutes")
    parser.add_argument("--seeds", type=int, nargs=2, default=(0, 10), metavar=("FIRST", "STOP"))
    parser.add_argument("--B", type=int, default=2000)
    parser.add_argument("--verify", action="store_true", help="also replay every history with the unmodified bridge")
    parser.add_argument("--summary", action="store_true", help="print a single aggregate JSON result")
    args = parser.parse_args()
    if args.seeds[0] < 0 or args.seeds[1] <= args.seeds[0] or args.decay <= 0:
        parser.error("Require positive decay and a nonempty seed range")
    rows = []
    for seed in range(*args.seeds):
        row = power_row(seed, args.drift, args.decay, args.B, args.verify)
        if args.summary:
            rows.append(row)
        else:
            print(json.dumps(row), flush=True)
    if args.summary:
        print(json.dumps(power_summary(rows)))


if __name__ == "__main__":
    main()
