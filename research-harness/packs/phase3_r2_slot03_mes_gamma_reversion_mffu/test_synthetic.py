"""Synthetic checks for the MES failed-extension fade. No market data is read and nothing is written to this pack.

From research-harness/:

    HARNESS_STATE=... PYTHONPATH=src:. python3 -B -m unittest -v \
        packs.phase3_r2_slot03_mes_gamma_reversion_mffu.test_synthetic

Each class is independent, so `...test_synthetic.StudyTests` and the others can also run side by side.

One full-horizon power replicate per seed, with the study's own arms, gates and thresholds. `--rebound 8` plants an
8-tick drift back toward VWAP in the hour after a stretched move turns:

    python3 -B -m packs.phase3_r2_slot03_mes_gamma_reversion_mffu.test_synthetic --rebound 8 --seeds 1 2 -B 2000
"""
from __future__ import annotations

import argparse
from contextlib import redirect_stdout
from copy import deepcopy
from dataclasses import replace
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from packs.phase3_r2_slot03_mes_gamma_reversion_mffu import run_study
from harness import data, lucid_bridge as lucid, mffu_sim, prop_bridge as bridge, registry, stats, studies
from harness.instruments import load_calendar, load_instrument
from harness.optimizer import assert_causal_strategy
from harness.sim_core import _funded_size
from packs.phase3_r2_slot03_mes_gamma_reversion_mffu.strategy import FIXED, SLEEVES, generate_events, session_band


MES = load_instrument("MES")
TICK_USD = MES.tick_size * MES.point_value              # $1.25 a micro
ARMS = run_study.PARAM_GRID
STUDY = run_study.STUDY
MAX_EXIT_M = mffu_sim.SAFETY_FLAT
FIELDS = ("days", "O", "H", "L", "C", "V", "ref", "session_end", "is_shortened")


# --- Synthetic market ---------------------------------------------------------------------------------------------

def _shape() -> np.ndarray:
    """Relative one-minute volatility: quiet overnight, high at the cash open, lowest midday, up into the close."""
    shape = np.full(data.LAST_M + 1, 0.35)
    x = np.linspace(0.0, 1.0, 390)
    shape[931:1321] = 0.75 + 0.85 * np.exp(-9 * x) + 0.45 * np.exp(-9 * (1 - x))
    shape[1321:] = 0.5
    return shape


SHAPE = _shape()


def sessions(first: str, last: str) -> list[str]:
    calendar = load_calendar(MES.calendar_name)
    days = np.arange(np.datetime64(first), np.datetime64(last) + 1)
    return [d for d in map(str, days[np.is_busday(days)]) if d not in calendar.full_holidays]


def synthetic_feeds(dates: list[str], seed: int, *, rebound: float = 0.0, pull: float = 0.0, trend_share: float = 0.0,
                    trend: float = 0.0, sigma_ticks: float = 7.0) -> dict[str, data.BarGrid]:
    """MES, MNQ and an unadjusted second MES feed driven by one price path. All values are in ticks until the end.

    Daily volatility is a persistent lognormal around `sigma_ticks` per cash minute. With every effect at zero the
    price is a random walk, so no rule has an edge before costs. The effects:

    rebound      The hypothesis itself. Whenever a 5-minute close at least 2 sigma from VWAP is followed by one closer
                 to it, price drifts `rebound` ticks toward VWAP over the next hour.
    pull         Constant mean reversion: each minute closes this share of the gap to VWAP.
    trend_share  On this share of days neither applies, and price drifts one way by `trend` one-minute sigmas a minute.
    """
    calendar, rng, nd = load_calendar(MES.calendar_name), np.random.default_rng(seed), len(dates)
    end = np.array([calendar.session_end(d) for d in dates], dtype=np.int64)
    log_vol = np.empty(nd)
    x = 0.4 * rng.standard_normal()
    for d in range(nd):
        log_vol[d] = x
        x = 0.97 * x + 0.4 * np.sqrt(1 - 0.97 ** 2) * rng.standard_normal()
    sigma = sigma_ticks * np.exp(log_vol)
    trending = rng.random(nd) < trend_share
    drift = np.where(trending, trend * rng.choice((-1.0, 1.0), nd), 0.0)
    toward, rebound = np.where(trending, 0.0, pull), np.where(trending, 0.0, rebound)

    mes, mnq = np.full((2, 5, nd, data.LAST_M + 1), np.nan)
    p, q, vwap, paid, shares, squares, left, heading = np.zeros((8, nd))
    before = stretch = band = np.zeros(nd)              # close, distance from VWAP and sigma five minutes ago
    for m in range(1, data.LAST_M + 1):
        cash, live = 931 <= m <= 1320, m <= end
        s = sigma * SHAPE[m] * np.exp(0.35 * rng.standard_normal(nd) - 0.06)
        path, other = [p], [q]
        for _ in range(4):
            step = 0.5 * s * rng.standard_normal(nd)
            if cash:
                step = step + (drift * sigma * SHAPE[m] - toward * (p - vwap) + (left > 0) * heading * rebound / 60) / 4
            p = p + step
            q = q + 5.0 * step + 0.85 * s * rng.standard_normal(nd)     # MNQ moves about 5 of its ticks per MES tick
            path.append(p)
            other.append(q)
        volume = np.floor(1 + 3000 * SHAPE[m] ** 2 * np.exp(0.5 * rng.standard_normal(nd))
                          * (0.6 + 0.4 * np.abs(p - path[0]) / s))
        for out, points in ((mes, np.rint(path)), (mnq, np.rint(other))):
            bar = np.array([points[0], points.max(axis=0), points.min(axis=0), points[-1], volume])
            out[:, live, m] = bar[:, live]
        if cash:
            points = np.rint(path)
            typical = (points.max(axis=0) + points.min(axis=0) + points[-1]) / 3.0
            paid, squares, shares = paid + typical * volume, squares + typical ** 2 * volume, shares + volume
            vwap, left = paid / shares, np.maximum(left - 1, 0)
            if m % 5 == 0:
                turned = (np.abs(stretch) >= 2.0 * band) & (band > 0) & (np.sign(stretch) * (points[-1] - before) < 0)
                left, heading = np.where(turned, 60, left), np.where(turned, -np.sign(stretch), heading)
                before, stretch = points[-1], points[-1] - vwap
                band = np.sqrt(np.maximum(squares / shares - vwap ** 2, 0.0))

    days = np.array(dates, dtype="datetime64[D]").astype(np.int64)
    meta = dict(ref=np.array([data._reference_minute(d) for d in days], dtype=np.int64), session_end=end,
                is_shortened=end < data.LAST_M)

    def grid(bars, start, **labels):
        last = bars[3, np.arange(nd), end]
        base = start + np.concatenate(([0.0], np.cumsum(last)[:-1]))    # each session opens at the previous close
        prices = (bars[:4] + base[None, :, None]) * 0.25
        return data.BarGrid(days.copy(), list(dates), *prices, bars[4].copy(), cutoff_utc=data.RESEARCH[1],
                            **{k: v.copy() for k, v in meta.items()}, **labels)

    feeds = {"primary": grid(mes, 16_000.0, dataset_id="synthetic_mes", symbol="MES", price_adjustment="back_adjusted"),
             "mnq": grid(mnq, 64_000.0, dataset_id="synthetic_mnq", symbol="MNQ")}
    recent = np.array([d >= "2025-05-20" for d in dates])
    if recent.any():
        # The traded contract: another price level each quarter, slightly different volume, and a few missing minutes.
        part = {k: getattr(feeds["primary"], k)[recent].copy() for k in FIELDS}
        kept = [d for d in dates if d >= "2025-05-20"]
        quarter = np.array([4 * int(d[:4]) + (int(d[5:7]) - 1) // 3 for d in kept])
        for k in "OHLC":
            part[k] += 50.0 * (quarter - quarter.max())[:, None]
        part["V"] = np.floor(part["V"] * np.exp(0.1 * rng.standard_normal(part["V"].shape))) + 1
        gone = rng.random(part["V"].shape) < 0.002
        gone[:, [1, 1195, MAX_EXIT_M, *STUDY["required_minutes"]]] = False
        gone[np.arange(len(kept)), part["session_end"]] = False
        for k in "OHLCV":
            part[k][gone] = np.nan
        feeds["secondary"] = data.BarGrid(dates=kept, dataset_id="synthetic_mes_unadjusted", symbol="MES",
                                          cutoff_utc=data.RESEARCH[1], price_adjustment="unadjusted", **part)
    return feeds


def shifted(grid: data.BarGrid, ticks) -> data.BarGrid:
    """Add whole ticks to every price, one number for all sessions or one per session."""
    move = np.broadcast_to(np.asarray(ticks, dtype=np.float64), len(grid.days))[:, None] * MES.tick_size
    return replace(grid, **{k: getattr(grid, k) + move for k in "OHLC"})


def priced_tape(grid: data.BarGrid, events: np.ndarray, *, slip_ticks: int = 0, stop_first: bool = True):
    """Match the bridge's funded-only news guard, including vetoes on delayed fills."""
    yard = np.ones(len(grid.days))
    eo, rows, flags, names = lucid.build_phase1_tape(grid, yard, events, mode="standalone")
    scenario = dict(rt_fee=1.90, slip_ticks=slip_ticks, stop_first=stop_first)
    paths, ev, _ = lucid.price_phase1_tape(
        grid, yard, eo, rows, flags, names, scenario, warmup_end_date=grid.dates[0],
        max_exit_m=MAX_EXIT_M, max_micros=30, instrument=MES,
        news_flatten_m=mffu_sim.news_flatten_m(grid.dates, rows, grid.O))
    return eo, rows, paths, ev


def one_micro(grid: data.BarGrid, events: np.ndarray, **execution):
    """Nonoverlapping funded trades. Column 2 of each path is gross points."""
    _, rows, paths, _ = priced_tape(grid, events, **execution)
    kept = studies.one_micro_trades(rows, paths)
    return rows[kept], paths[kept]


def opening_range_breakout(grid, instrument, params):
    """Trend-breakout proxy inspired by round 1, with a 30-minute range, 5% buffer, held to 15:00."""
    events = []
    for d in range(len(grid.days)):
        if grid.session_end[d] < 1320:
            continue
        high, low = np.nanmax(grid.H[d, 931:961]), np.nanmin(grid.L[d, 931:961])
        width = (high - low) / instrument.tick_size
        for m in range(965, 1141, 5):
            c = grid.C[d, m]
            side = int(c > high + 0.05 * (high - low)) - int(c < low - 0.05 * (high - low))
            if side:
                events.append((d, m, 1, side, max(16, int(np.rint(params["stop_frac"] * width))), 0, 1320))
                break
    return np.asarray(events, dtype=np.int64).reshape(-1, 7)


# --- Hand-built sessions ------------------------------------------------------------------------------------------

LEVEL = 20_000                                          # 5,000.00 in ticks
DAY = 21                                                # the scripted session follows 21 quiet ones


def scripted_session(after: dict | None = None, *, end: int = 1380, sign: int = 1, normal: int = 200, pullback=40):
    """Bars with no range, 100 contracts each, in ticks around LEVEL.

    08:31-09:25 alternates +10 and -10. 09:26-09:30 trades +60, the extension. 09:31-09:35 trades `pullback`, the
    failure. Then flat there unless `after` gives {minute: (open, high, low, close)}. `sign=-1` mirrors everything.
    """
    nd, last = DAY + 1, data.LAST_M + 1
    price = np.zeros((nd, last))
    price[DAY, 931:986] = np.where(np.arange(55) % 2 == 0, 10, -10)
    price[DAY, 986:991], price[DAY, 991:] = 60, pullback
    O, H, L, C = (price.copy() for _ in range(4))
    H[:DAY, 1000], L[:DAY, 1000] = normal // 2, -(normal // 2)      # the 21 sessions that set the normal range
    for m, bar in (after or {}).items():
        for x, value in zip((O, H, L, C), bar):
            x[DAY, m] = value
    if sign < 0:
        O, H, L, C = -O, -L, -H, -C
    ends = np.full(nd, 1380, dtype=np.int64)
    ends[DAY] = end
    V = np.full((nd, last), 100.0)
    for x in (O, H, L, C, V):
        x[DAY, end + 1:] = np.nan
        x[:, 0] = np.nan
    dates = sessions("2024-02-05", "2024-03-15")[:nd]
    days = np.array(dates, dtype="datetime64[D]").astype(np.int64)
    return data.BarGrid(days, dates, *((x + LEVEL) * 0.25 for x in (O, H, L, C)), V, ref=np.ones(nd, dtype=np.int64),
                        session_end=ends, is_shortened=ends < 1380, dataset_id="scripted", symbol="MES",
                        price_adjustment="back_adjusted")


class HandWorkedTrades(unittest.TestCase):
    """The scripted signal, worked out by hand.

    At 09:35 (m = 995) there are 65 equal-volume bars: 28 at +10, 27 at -10, 5 at +60 and 5 at +40.
        sum = 280 - 270 + 300 + 200 = 510           VWAP = 510 / 65 = 7.846
        squares = 5,500 + 18,000 + 8,000 = 31,500   sigma = sqrt(31,500 / 65 - 7.846^2) = 20.57
    Price is 40 - 7.846 = 32.15 ticks above VWAP, or 1.56 sigma, back inside the band. Five minutes earlier it was
    60 - 310/60 = 54.83 ticks above with sigma 19.10, or 2.87 sigma, beyond it. So sell at the next open: target 26
    ticks (80% of 32.15), stop floored at 22 ticks in both columns. The gaps are 78.3% then 45.9% of the 70-tick range.
    """
    ARM = "r55_s100"

    def signal(self, grid, arm=ARM):
        return generate_events(grid, MES, ARMS[arm]).tolist()

    def test_signal_matches_the_arithmetic_in_every_arm(self):
        for sign in (1, -1):
            for arm in ARMS:
                with self.subTest(sign=sign, arm=arm):
                    self.assertEqual(self.signal(scripted_session(sign=sign), arm),
                                     [[DAY, 995, 1, -sign, 22, 26, 1140]])

    def test_bracket_and_timed_outcomes(self):
        """Short filled at the 996 open of +40, less one tick of slippage: 39. Stop 61, target 13."""
        flat = (40, 40, 40, 40)
        cases = {
            # name: (later bars, half day, stop first?, exit minute, ticks per micro)
            "target":              ({996: flat, 1000: (40, 40, 12, 20)}, 1380, True, 1000, 26),
            "target needs a tick": ({996: flat, 1000: (40, 40, 13, 40)}, 1380, True, 1140, 39 - 41),
            "stop":                ({996: flat, 1000: (40, 61, 40, 50)}, 1380, True, 1000, 39 - 62),
            "gap through stop":    ({996: flat, 1000: (70, 72, 68, 70)}, 1380, True, 1000, 39 - 71),
            "both, stop first":    ({996: flat, 1000: (40, 61, 12, 30)}, 1380, True, 1000, 39 - 62),
            "both, target first":  ({996: flat, 1000: (40, 61, 12, 30)}, 1380, False, 1000, 26),
            "timed exit":          ({996: flat, 1140: (36, 36, 35, 35)}, 1380, True, 1140, 39 - 36),
            "half day at noon":    ({996: flat, 1140: (36, 36, 35, 35)}, 1140, True, 1140, 39 - 36),
        }
        for name, (after, end, stop_first, exit_m, ticks) in cases.items():
            for sign in (1, -1):
                with self.subTest(name, sign=sign):
                    grid = scripted_session(after, end=end, sign=sign)
                    events = generate_events(grid, MES, ARMS[self.ARM])
                    self.assertEqual(events.tolist(), [[DAY, 995, 1, -sign, 22, 26, 1140]])
                    rows, paths = one_micro(grid, events, slip_ticks=1, stop_first=stop_first)
                    got = int(paths[0, 1]), round(paths[0, 2] / MES.tick_size)
                    self.assertEqual(got, (exit_m, ticks))

    def test_net_dollars(self):
        """A stopped short at one tick of slippage loses 23 ticks: 23 x $1.25 + $1.90 = $30.65 a micro."""
        grid = scripted_session({1000: (40, 61, 40, 50)})
        rows, paths = one_micro(grid, generate_events(grid, MES, ARMS[self.ARM]), slip_ticks=1)
        daily = bridge._daily_net(grid, [DAY], rows, paths, rt_fee=1.90)
        self.assertAlmostEqual(daily[grid.dates[DAY]], -30.65)


class SignalTests(unittest.TestCase):
    def events(self, **kwargs):
        return [generate_events(scripted_session(**kwargs), MES, p).tolist() for p in ARMS.values()]

    def test_stands_aside(self):
        nothing = [[]] * len(ARMS)
        self.assertEqual(self.events(normal=68), nothing)           # 70 ticks travelled is more than a normal day
        self.assertNotEqual(self.events(normal=70), nothing)
        self.assertEqual(self.events(pullback=60), nothing)         # VWAP catches up but price never turns
        self.assertEqual(self.events(pullback=-20), nothing)        # already through VWAP
        self.assertEqual(self.events(pullback=30), nothing)         # 80% of 23 ticks to VWAP is under the 22-tick stop
        self.assertEqual(self.events(end=930), nothing)             # no cash session

    def test_warmup_and_missing_signal_bars(self):
        for missing in (931, 990, 995):
            grid = scripted_session()
            grid.V[DAY, missing] = 0.0
            for params in ARMS.values():
                self.assertEqual(generate_events(grid, MES, params).shape, (0, 7))
        grid = scripted_session()
        grid.is_shortened[:2] = True  # Only 19 eligible earlier sessions.
        self.assertFalse(any(len(generate_events(grid, MES, p)) for p in ARMS.values()))

    def test_steady_trend_never_turns(self):
        """With even volume a straight line sits half the running range from VWAP and never turns."""
        for slope in (1, 4, 25):
            grid = scripted_session()
            line = LEVEL + slope * np.arange(data.LAST_M + 1, dtype=np.float64)
            for k in "OHLC":
                getattr(grid, k)[DAY, 1:] = line[1:] * 0.25
            _, close, vwap, _, span = session_band(grid, DAY, 1290, MES.tick_size)
            np.testing.assert_allclose(close - vwap, 0.5 * span)
            loose = [dict(p, range_limit=1e9) for p in ARMS.values()]
            self.assertEqual([len(generate_events(grid, MES, p)) for p in loose], [0] * len(ARMS))

    def test_every_event_obeys_the_contract(self):
        feeds = synthetic_feeds(sessions("2023-06-01", "2024-08-30"), 5)
        grid = feeds["primary"]
        for arm, params in ARMS.items():
            with self.subTest(arm):
                before = deepcopy(params)
                ev = generate_events(grid, MES, params)
                self.assertEqual(params, before)
                self.assertGreater(len(ev), 40)
                self.assertEqual(ev.dtype, np.int64)
                lucid.validate_generic_events(ev, grid, max_exit_m=MAX_EXIT_M)
                d, dec, sleeve, side, stop, target, flat = ev.T
                self.assertTrue(((dec >= 960) & (dec <= 1260)).all())           # 09:00 to 14:00 CT
                self.assertTrue((flat - dec >= 60).all() and (flat <= 1290).all())
                self.assertTrue((flat <= grid.session_end[d]).all())
                self.assertTrue(((stop >= 22) & (stop <= 30) & (target >= stop) & (target <= 2 * stop)).all())
                self.assertEqual(len(np.unique(d * 10 + sleeve)), len(ev))      # one per block, so one per eval slot
                self.assertEqual(set(sleeve.tolist()), set(SLEEVES))
                self.assertEqual(set(side.tolist()), {-1, 1})
                for day, m, _, direction, *_ in ev:
                    _, c, mean, _, span = session_band(grid, day, m, MES.tick_size)
                    prev = -1 - params["bar_minutes"]
                    prior_gap = -direction * (c[prev] - mean[prev])
                    gap = -direction * (c[-1] - mean[-1])
                    self.assertGreaterEqual(prior_gap, params["entry_range"] * span[prev])
                    self.assertTrue(0 < gap < min(prior_gap, params["entry_range"] * span[-1]))
                    self.assertGreater(direction * (c[-1] - c[prev]), 0)
                rows, _ = one_micro(grid, ev)
                self.assertEqual(len(rows), len(ev))                            # blocks never overlap


class InvarianceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.feeds = synthetic_feeds(sessions("2025-05-20", "2025-12-31"), 9)

    def test_causality_on_both_feeds(self):
        """The host's suite, then every decision of three busy sessions, the minute before and the minute after."""
        for role in ("primary", "secondary"):
            grid = self.feeds[role]
            for arm, params in ARMS.items():
                with self.subTest(role=role, arm=arm):
                    receipt = lucid.verify_causality_suite(grid, MES, generate_events, params)
                    self.assertGreaterEqual(receipt["perturbation_probes"], 5)
                    ev = generate_events(grid, MES, params)
                    for d in np.unique(ev[:, 0])[[1, len(np.unique(ev[:, 0])) // 2, -1]]:
                        for m in {m + k for m in ev[ev[:, 0] == d, 1].tolist() for k in (-1, 0, 1)}:
                            for probe in (assert_causal_strategy, lucid.assert_truncated_future_causal):
                                probe(grid, MES, generate_events, params, probe_day=int(d), probe_m=int(m))

    def test_a_peeking_version_fails(self):
        def peeks(grid, instrument, params):
            ev = generate_events(grid, instrument, params)
            after, now = grid.C[ev[:, 0], ev[:, 1] + 1], grid.C[ev[:, 0], ev[:, 1]]
            return ev[ev[:, 3] * (after - now) >= 0]
        grid, params = self.feeds["primary"], ARMS["r50_s075"]
        d, m = map(int, generate_events(grid, MES, params)[10, :2])
        for probe in (assert_causal_strategy, lucid.assert_truncated_future_causal):
            with self.assertRaises(AssertionError):
                for day in range(d, d + 12):            # the peeked bar has to matter on at least one of these days
                    for row in generate_events(grid, MES, params):
                        if row[0] == day:
                            probe(grid, MES, peeks, params, probe_day=day, probe_m=int(row[1]))

    def test_price_level_never_matters(self):
        """The host adds 12,347 ticks to everything. A different shift every session is stricter: no roll can matter."""
        rng = np.random.default_rng(1)
        for role in ("primary", "secondary"):
            grid = self.feeds[role]
            moves = (12_347, -9_001, rng.integers(-4_000, 4_000, len(grid.days)))
            for arm, params in ARMS.items():
                want = generate_events(grid, MES, params)
                for move in moves:
                    np.testing.assert_array_equal(generate_events(shifted(grid, move), MES, params), want)

    def test_a_percentage_version_fails(self):
        def percent(grid, instrument, params):
            ev = generate_events(grid, instrument, params)
            return ev[ev[:, 5] * instrument.tick_size / grid.C[ev[:, 0], ev[:, 1]] > 0.002]
        grid, params = self.feeds["primary"], ARMS["r50_s075"]
        self.assertFalse(np.array_equal(percent(grid, MES, params), percent(shifted(grid, 12_347), MES, params)))


class SizingTests(unittest.TestCase):
    """MyFundedFutures preset 21: 7.5% of room until the floor locks at +$100, then 10%, and no daily profit cap."""

    @staticmethod
    def micros(stop_ticks, room, risk):
        return _funded_size(stop_ticks * MES.tick_size, np.inf, 0.0, room, risk, 0.20, 100.0, 30,
                            2.0, 2.0, MES.tick_size, MES.point_value)[0]

    def test_contract_terms(self):
        self.assertEqual((MES.tick_size, MES.point_value), (0.25, 5.0))
        terms = run_study.build_design()["economics"]
        self.assertEqual((terms["n_slots"], terms["max_micros"], terms["max_exit_m"]), (3, 30, 1325))
        self.assertEqual((terms["base_rt_fee"], terms["stress_rt_fee"], terms["default_slippage_ticks"]), (1.9, 3.3, 1.0))
        rules = mffu_sim.MFFU["strategy_v3_defaults"]
        self.assertEqual((rules["funded_preset"], rules["funded_day_cap_usd"]), (21, 0.0))
        self.assertTrue(rules["funded_enforce_tier1_news_blackout"])

    def test_tier_one_funded_blackout(self):
        grid = scripted_session()
        grid.dates[DAY] = "2026-01-28"
        grid.days[DAY] = np.datetime64(grid.dates[DAY]).astype(np.int64)
        self.assertEqual(mffu_sim.news_minutes(grid.dates[DAY]), (1200,))
        def price(decision):
            event = np.array([[DAY, decision, 2, 1, 22, 26, 1290]])
            _, _, paths, ev = priced_tape(grid, event)
            self.assertGreater(ev.fills[0, 0], 0)  # Evaluation retains its own rules.
            return paths[0, :2].tolist()
        self.assertEqual(price(1193), [5.5, 1195])
        for m in range(1194, 1206):
            self.assertEqual(price(m), [0, 0])
        self.assertEqual(price(1206), [5.5, 1290])
        grid.O[DAY, 1194] = np.nan
        self.assertEqual(price(1193), [0, 0])  # Next available open falls inside the blackout.

    def test_contract_scaling(self):
        """Compare each funded state separately, including immediately at lock and after payout."""
        states = [(2000., .075, (4, 5)), (2000., .10, (5, 7)), (3500., .10, (9, 12))]
        for room, risk, bounds in states:
            sizes = [self.micros(s, room, risk) for s in range(22, 31)]
            self.assertEqual((min(sizes), max(sizes)), bounds)
        grid = synthetic_feeds(sessions("2022-01-03", "2024-12-31"), 4)["primary"]
        for arm, params in ARMS.items():
            stops = generate_events(grid, MES, params)[:, 4]
            self.assertGreater(len(np.unique(stops)), 2)
            for room, risk, (lower, upper) in states:
                with self.subTest(arm=arm, room=room, risk=risk):
                    sizes = np.array([self.micros(s, room, risk) for s in stops])
                    self.assertTrue(((lower <= sizes) & (sizes <= upper)).all())

    def test_no_daily_cap_after_a_large_winner(self):
        """Two trades in one session, the first up $300 or more. Both must be booked at the size their room allows."""
        grid = scripted_session({1000: (40, 40, -13, 40), 1250: (40, 93, 40, 40)})
        events = np.array([[DAY, 995, 1, -1, 26, 52, 1140], [DAY, 1200, 2, 1, 26, 52, 1290]])
        eo, rows, paths, ev = priced_tape(grid, events)
        locked = mffu_sim._NEW._replace(confirmed_profit=2100., model_profit=2100., floor=100.)
        state, paid = mffu_sim._funded_day(DAY, eo, rows, paths, ev, locked)
        # Room $2,000 then $2,378. At 10% risk this buys 6 then 7 micros.
        self.assertAlmostEqual(state.confirmed_profit - 2100., (6 + 7) * (52 * TICK_USD - 1.90))
        fresh, _ = mffu_sim._funded_day(DAY, eo, rows, paths, ev, mffu_sim._NEW)
        self.assertAlmostEqual(fresh.confirmed_profit, (4 + 5) * (52 * TICK_USD - 1.90))
        self.assertEqual(paid, 0.0)


class DiversificationTests(unittest.TestCase):
    def test_common_dates_keep_inactivity_and_distinguish_a_scratch(self):
        mes = {"d1": 2., "d2": 0., "d3": None, "d4": -2., "mes_only": 1000.}
        mnq = {"d4": 3., "d2": None, "d1": -3., "d3": -4., "mnq_only": -1000.}
        got = bridge.diversification(mes, mnq)
        self.assertEqual((got["aligned_sessions"], got["mnq_losing_days"]), (4, 2))
        self.assertEqual((got["candidate_days"], got["mnq_days"], got["overlap_days"]), (3, 3, 2))
        self.assertEqual((got["jaccard"], got["overlap_rate"]), (0.5, 2 / 3))
        self.assertAlmostEqual(got["daily_net_corr"], np.corrcoef([2, 0, 0, -2], [-3, 0, -4, 3])[0, 1])
        self.assertEqual(got["cond_pnl_on_mnq_losing_days"], 1.)

    def test_fade_offsets_a_breakout_on_an_edgeless_market(self):
        """The MES breakout is a separate structural control. The MNQ incumbent is tested in StudyTests."""
        for seed in range(1, 6):
            grid = synthetic_feeds(sessions("2022-01-03", "2024-12-31"), seed)["primary"]
            scored = range(STUDY["warmup_sessions"], len(grid.days))
            breakout = one_micro(grid, opening_range_breakout(grid, MES, {"stop_frac": 0.40}))
            proxy = bridge._daily_net(grid, scored, *breakout, rt_fee=1.90)
            for arm, params in ARMS.items():
                fade = bridge._daily_net(grid, scored, *one_micro(grid, generate_events(grid, MES, params)), rt_fee=1.90)
                result = bridge.diversification(fade, proxy)
                with self.subTest(seed=seed, arm=arm):
                    self.assertLess(result["daily_net_corr"], -0.05)
                    self.assertGreater(result["cond_pnl_on_mnq_losing_days"], 0.0)


class ReservationTests(unittest.TestCase):
    def test_normal_invocation_uses_host_feeds_and_the_printed_design(self):
        fake = dict(study_id="synthetic", lead="r50_s075", verdict="KEEP", restrictions=[],
                    actionable_change=False, ledger_head="synthetic", mnq_diagnostics={})
        with patch.dict(os.environ, HARNESS_STUDY_S="1"), patch.object(
                run_study, "run_prop_study", return_value=fake) as runner, redirect_stdout(io.StringIO()) as out:
            self.assertEqual(run_study.main([]), 0)
        self.assertEqual(json.loads(out.getvalue()), fake)
        runner.assert_called_once_with(
            run_study.PACK.name + "-s1", None, generate_events, ARMS, run_study.GRID_LAYOUT,
            study_s=1, ledger_path=run_study.PACK / "ledger/trials.jsonl",
            report_out=run_study.PACK / "reports/study_report.md", **STUDY)

    def test_printed_reservation_survives_the_host_round_trip(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(run_study.main(["--print-reservation"]), 0)
        spec, design = json.loads(out.getvalue()), run_study.build_design()
        self.assertEqual(set(spec), {"mechanism_key", "hypothesis_family", "delta_min", "max_ruin_prob", "max_outlay",
                                     "params"})
        self.assertEqual(registry.params_digest(spec["params"]), registry.params_digest(design))
        self.assertEqual(spec["hypothesis_family"], "mes_intraday_gamma_reversion")
        self.assertEqual(design["thresholds"], run_study.THRESHOLDS)
        self.assertNotEqual(spec["hypothesis_family"], registry.MNQ_FAMILY)
        self.assertEqual((design["phase"], design["firm"], design["symbol"], design["arms"]["mode"]),
                         ("phase3", "mffu", "MES", "standalone"))
        self.assertEqual(set(design["feeds"]), {"primary", "secondary", "mnq"})
        self.assertEqual((design["horizon"], design["blocks"]), (252, [21, 63]))
        self.assertEqual(set(design["cost_scenarios"]),
                         {"base", "half_edge", "track2_1x", "track2_2x", "stress_fee", "target_first"})

    def test_first_study_of_the_family_is_admissible(self):
        self.assertEqual(registry.alpha_for_study(1), 0.05)
        self.assertEqual(STUDY["B"], 2000)
        self.assertGreaterEqual(STUDY["B"], registry.min_bootstrap_for_study(1))
        registry._check_bootstrap(run_study.build_design(), 1, registry.min_bootstrap_for_study(1))
        with tempfile.TemporaryDirectory() as folder:
            book = registry.Phase1Registry(Path(folder) / "phase3_multi_instrument.jsonl", phase="phase3")
            spec = run_study.reservation()
            row = book.reserve(spec["mechanism_key"], spec["params"], pack_id=run_study.PACK.name, slot=3,
                               dataset_hashes={"synthetic": "0"}, code_version="0" * 40, require_design=True,
                               **run_study.THRESHOLDS)
            self.assertEqual((row["study_s"], row["alpha_s"], row["prior_trials_total"]), (1, 0.05, 0))

    def test_two_ordered_parameters_and_four_arms(self):
        varying = {k for k in ARMS["r50_s075"] if len({json.dumps(p[k]) for p in ARMS.values()}) > 1}
        self.assertEqual(varying, {"entry_range", "stop_sigma"})
        self.assertLessEqual(len(ARMS), 4)
        self.assertTrue(all({k: p[k] for k in FIXED} == FIXED for p in ARMS.values()))
        self.assertEqual(min(p["entry_range"] for p in ARMS.values()), 0.5)


def run_synthetic_study(feeds: dict, folder: str, **overrides) -> dict:
    """`run_prop_study` exactly as the host calls it, but on explicit synthetic grids and a throwaway ledger."""
    folder = Path(folder)
    return bridge.run_prop_study(
        "synthetic-s1", feeds["primary"], generate_events, ARMS, run_study.GRID_LAYOUT, study_s=1,
        secondary_grid=feeds["secondary"], mnq_grid=feeds["mnq"], ledger_path=folder / "trials.jsonl",
        report_out=folder / "report.md", git_sha=os.environ.get("HARNESS_CODE_VERSION") or "synthetic",
        allow_small_b_synthetic=True, **{**STUDY, **overrides})


class StudyTests(unittest.TestCase):
    """The whole decision pipeline at s = 1, alpha = 0.05 and B = 2,000, on seven months of each era."""
    DATES = sessions("2023-06-01", "2023-12-29") + sessions("2025-05-20", "2025-12-31")

    @classmethod
    def setUpClass(cls):
        if os.environ.get("HARNESS_RESERVATION_ID"):
            raise unittest.SkipTest("Synthetic studies never run inside a host reservation")

    def test_a_strong_reversion_is_found(self):
        with tempfile.TemporaryDirectory() as folder:
            result = run_synthetic_study(synthetic_feeds(self.DATES, 1, rebound=80.0), folder)
            report = (Path(folder) / "report.md").read_text(encoding="utf-8")
            self.assertEqual(stats.TrialLedger(Path(folder) / "trials.jsonl").verify_chain(), result["ledger_head"])
        self.assertEqual(result["alpha_s"], 0.05)
        self.assertEqual((result["study_s"], result["design"]["B"]), (1, 2000))
        self.assertEqual(result["verdict"], "CHANGE", result["verdicts"][result["lead"]])
        # Even then it cannot act: one MES confirmation window, no historical news calendar, and synthetic bars.
        self.assertFalse(result["actionable_change"])
        self.assertEqual(result["restrictions"],
                         ["PROVISIONAL_PARTIAL_CONFIRMATION", "PROVISIONAL_INCOMPLETE_NEWS", "SYNTHETIC"])
        self.assertEqual(set(result["mnq_diagnostics"]), set(ARMS))
        for arm, d in result["mnq_diagnostics"].items():
            with self.subTest(arm=arm):
                self.assertEqual(d["aligned_sessions"], len(self.DATES) - STUDY["warmup_sessions"])
                self.assertGreater(d["overlap_days"], 0)
                self.assertGreater(d["mnq_losing_days"], 0)
                self.assertTrue(np.isfinite(d["daily_net_corr"]))
                self.assertTrue(np.isfinite(d["cond_pnl_on_mnq_losing_days"]))
        confirmation = result["session_counts"]["confirmation"]
        self.assertEqual(confirmation["era_2020_2023"]["aligned_sessions"], 0)
        self.assertGreaterEqual(confirmation["era_2024_2026"]["first"], "2025-05-21")
        self.assertLessEqual(confirmation["era_2024_2026"]["last"], "2026-07-31")
        self.assertIn("MNQ diversification", report)

    def test_a_random_walk_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            result = run_synthetic_study(synthetic_feeds(self.DATES, 2), folder)
        self.assertEqual({v["verdict"] for v in result["verdicts"].values()}, {"KEEP"})


# --- Power --------------------------------------------------------------------------------------------------------

def power_replicate(seed: int, rebound: float, B: int) -> dict:
    """Score one full-horizon synthetic history with the study's own arms, eras, gates and thresholds.

    Run all six scenarios. The causality and ledger checks run separately in StudyTests.
    """
    feeds = synthetic_feeds(sessions(data.FIRST_SESSION, data.RESEARCH[0]), seed, rebound=rebound)
    design = run_study.build_design()
    design["B"] = B
    grids = {role: bridge.screen_sessions(grid, max_exit_m=MAX_EXIT_M, news=True, required_minutes=(
        (1095, 1096, 1290, 1291) if role == "mnq" else STUDY["required_minutes"])) for role, grid in feeds.items()}
    scored, _ = bridge._sessions(grids, design)
    lead, verdicts, cells, _, diagnostics = bridge._score(grids, scored, design, generate_events, None, 1, False)
    active = np.concatenate(list(scored["primary"].values()))
    close = grids["primary"].C[active[~grids["primary"].is_shortened[active]]]
    past, following = (np.concatenate([close[:, m + b] - close[:, m + a] for m in range(1020, 1231, 30)])
                       for a, b in ((-60, 0), (0, 60)))
    ok = np.isfinite(past) & np.isfinite(following)
    out = dict(seed=seed, rebound=rebound, B=B, lead=lead, verdict=verdicts[lead][0], reasons=verdicts[lead][1],
               hourly_autocorrelation=np.corrcoef(past[ok], following[ok])[0, 1], arms={})
    for arm, params in ARMS.items():
        rows, paths = one_micro(grids["primary"], generate_events(grids["primary"], MES, params))
        keep = np.isin(rows[:, 0], active)
        rows, paths = rows[keep], paths[keep]
        ticks = paths[:, 2] / MES.tick_size
        out["arms"][arm] = dict(
            verdict=verdicts[arm][0], trades_per_year=len(rows) / (len(active) / 252),
            gross_ticks=ticks.mean(), trades=len(rows), median_stop=np.median(rows[:, 4]),
            base_net_r=np.mean((ticks - 1.90 / TICK_USD) / rows[:, 4]),
            corr=diagnostics[arm]["daily_net_corr"], on_mnq_losing_days=diagnostics[arm]["cond_pnl_on_mnq_losing_days"],
            **{f"{era}/{world}": cells["primary", world, era, 21][arm]["mean"]
               for era in design["era_bounds"] for world in design["cost_scenarios"]},
            **{f"{era}/{k}": cells["primary", "base", era, 21][arm][k]
               for era in design["era_bounds"] for k in ("p_adj_vs_zero", "p_ruin", "worst5_outlay")})
    return json.loads(json.dumps(out, default=float))


def main() -> None:
    parser = argparse.ArgumentParser(description="Full-horizon synthetic power replicates, one JSON line per seed.")
    parser.add_argument("--rebound", type=float, required=True, help="ticks back toward VWAP in the following hour")
    parser.add_argument("--seeds", type=int, nargs="+", required=True)
    parser.add_argument("-B", type=int, default=STUDY["B"])
    args = parser.parse_args()
    for seed in args.seeds:
        print(json.dumps(power_replicate(seed, args.rebound, args.B)), flush=True)


if __name__ == "__main__":
    main()
