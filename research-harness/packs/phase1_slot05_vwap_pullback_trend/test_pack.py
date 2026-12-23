"""Synthetic checks for the RTH session-VWAP pullback sleeve. No real bar is read and the pack's ledger is not touched.

    python3 -B -m unittest -v test_pack.py
"""
import json
import statistics
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

import numpy as np

import strategy
from harness import lucid_bridge, stats
from harness.data import LAST_M, BarGrid, _reference_minute, cme_session_end
from harness.fleet_sim import precompute_generic_funded_paths
from harness.instruments import load_calendar, load_instrument

PACK = Path(__file__).resolve().parent
MNQ = load_instrument("MNQ")
TICK = MNQ.tick_size
ARMS = strategy.PARAM_GRID
DAY, DEC, SLEEVE, SIDE, STOP, TARGET, EXIT = range(7)


def make_grid(O, H, L, C, V, first_date="2023-01-03"):
    """Wrap bars in a BarGrid on consecutive real CME sessions, with nothing after a calendar early close."""
    holidays = load_calendar("cme_equity_index").full_holidays
    dates, day = [], np.datetime64(first_date)
    while len(dates) < len(C):
        if np.is_busday(day) and str(day) not in holidays:
            dates.append(str(day))
        day += 1
    end = np.array([cme_session_end(date) for date in dates], dtype=np.int64)
    bars = [np.array(x, dtype=np.float64) for x in (O, H, L, C, V)]
    for x in bars:
        x[:, 0] = np.nan
        x[np.arange(LAST_M + 1) > end[:, None]] = np.nan
    days = np.array(dates, dtype="datetime64[D]").astype(np.int64)
    return BarGrid(days, dates, *bars, ref=np.array([_reference_minute(d) for d in days], dtype=np.int64),
                   session_end=end, is_shortened=end <= 1320, cutoff_utc="2026-08-01T00:00:00Z")


def random_grid(sessions=220, seed=11, trend_share=0.45, first_date="2023-01-03"):
    """MNQ-like Globex and cash bars: U-shaped volume and volatility, volatility regimes, and one-sided cash flow on a
    share of the days. With trend_share=0 the price is a martingale and no causal rule can have an edge."""
    rng = np.random.default_rng(seed)
    m = np.arange(LAST_M + 1)
    cash = (m >= 931) & (m <= 1320)
    u = np.clip((m - 931) / 389, 0, 1)
    shape = np.where(cash, 0.75 + 1.3 * np.exp(-u * 9) + 0.45 * u ** 6, 0.28)
    level = np.exp(0.25 * np.convolve(rng.normal(size=sessions + 9), np.ones(10) / 10 ** 0.5, "valid"))
    scale = 9.0 * level[:, None] * shape
    side = rng.choice([-1, 1], sessions) * (rng.random(sessions) < trend_share)
    steps = rng.normal(size=(sessions, LAST_M + 1, 4)) * scale[..., None] / 2
    steps += (0.11 * side[:, None] * scale * cash)[..., None] / 4
    path = 15_000 + np.cumsum(steps.reshape(-1)).reshape(steps.shape)
    close = path[..., -1]
    opened = np.r_[15_000.0, close.reshape(-1)[:-1]].reshape(close.shape)
    O, C = (np.round(x / TICK) * TICK for x in (opened, close))
    H = np.maximum(np.ceil(path.max(axis=2) / TICK) * TICK, np.maximum(O, C))
    L = np.minimum(np.floor(path.min(axis=2) / TICK) * TICK, np.minimum(O, C))
    V = np.round(np.where(cash, 2600, 220) * shape * level[:, None] * rng.lognormal(0, 0.35, close.shape)) + 1
    return make_grid(O, H, L, C, V, first_date)


def events_of(grid, arm):
    return strategy.generate_events(grid, MNQ, ARMS[arm])


class StreamingTwin:
    """The NinjaTrader handler in design.md section 6: one closed bar per call and nothing else, so it cannot look
    ahead. VWAP and sigma use plain running sums here, not the recurrence in strategy.py."""

    def __init__(self, trend_z, pull_z):
        self.trend_z, self.pull_z, self.history = trend_z, pull_z, []

    def new_session(self, shortened):
        self.shortened, self.sigmas = shortened, {}
        self.side, self.pulled_back, self.done, self.base = 0, False, False, None
        self.v = self.pv = self.ppv = 0.0
        self.bars = []

    def on_bar_close(self, m, o, h, l, c, volume):
        if not 931 <= m <= 1230:
            return None
        if m == 931:
            self.base = o
        if self.base is None:
            return None
        x = (h + l + c) / 3 - self.base
        self.v, self.pv, self.ppv = self.v + volume, self.pv + x * volume, self.ppv + x * x * volume
        mean = self.pv / self.v
        sigma = max(self.ppv / self.v - mean * mean, 0.0) ** 0.5
        self.sigmas[m] = sigma
        away, signal = c - self.base - mean, None
        if self.side and self.side * away < -0.25 * sigma:
            self.side, self.pulled_back = 0, False
        last5 = self.bars[-5:]
        if self.side and len(last5) == 5 and (
                c > max(b[0] for b in last5) if self.side > 0 else c < min(b[1] for b in last5)):
            if (self.pulled_back and not self.done and not self.shortened and m >= 1050
                    and self.side * away > 0 and self.side * mean > 0):
                stop = int(min(max(np.ceil((self.side * away + 0.25 * sigma) / TICK - 1e-9), 80), 400))
                signal, self.done = (m, 1, self.side, stop, 2 * stop, 1290), True
            self.pulled_back = False
        if self.side and self.side * away <= self.pull_z * sigma:
            self.pulled_back = True
        if m >= 960 and len(self.history) >= 10 and sigma > 0:
            usual = statistics.median(day[m] for day in self.history[-20:])
            if abs(away) >= self.trend_z * max(sigma, usual):
                self.side = 1 if away > 0 else -1
        self.bars.append((h, l))
        return signal

    def end_session(self):
        if not self.shortened and self.base is not None:
            self.history.append(self.sigmas)


def scripted_grid(peak=1040, sign=1, tail=()):
    """Twelve quiet sessions, then one by hand. Cash opens at 15,000 and gains one point a minute to `peak`, falls three
    a minute for 17 minutes, then closes 20 higher at m = peak + 18. `tail` sets the (O, H, L, C) bars from there on."""
    close = np.full((13, LAST_M + 1), 15_000.0)
    close[:12, 931:] += 2.0 * np.where(np.arange(931, LAST_M + 1) % 2, 1, -1)
    m = np.arange(931, LAST_M + 1)
    ramp = np.where(m <= peak, m - 930.0, peak - 930.0 - 3.0 * (m - peak))
    turn = peak + 18
    ramp[m >= turn] = ramp[turn - 1 - 931] + 20
    close[12, 931:] += sign * ramp
    opened = np.c_[close[:, 0], close[:, :-1]]
    O, H, L, C = opened, np.maximum(opened, close), np.minimum(opened, close), close
    for i, (o, h, l, c) in enumerate(tail):
        at = slice(turn + 1 + i, None) if i == len(tail) - 1 else turn + 1 + i
        O[12, at], H[12, at], L[12, at], C[12, at] = o, h, l, c
    return make_grid(O, H, L, C, np.full(close.shape, 1000.0)), turn


class SignalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grid = random_grid()
        cls.events = {arm: events_of(cls.grid, arm) for arm in ARMS}

    def test_grid_is_realistic(self):
        g = self.grid
        self.assertGreaterEqual(len(g.days), 180)
        self.assertGreater(int(g.is_shortened.sum()), 3)
        for d, end in enumerate(g.session_end):
            for bars in (g.O, g.H, g.L, g.C, g.V):
                self.assertTrue(np.isfinite(bars[d, 1:end + 1]).all())
        full = ~g.is_shortened
        self.assertGreater(np.median(g.V[full, 931:1321]), 5 * np.median(g.V[full, 1:931]))
        cash_range = g.H[full, 931:1321].max(axis=1) - g.L[full, 931:1321].min(axis=1)
        self.assertTrue(150 < np.median(cash_range) < 500, np.median(cash_range))

    def test_causality_suite_every_arm(self):
        for arm, params in ARMS.items():
            with self.subTest(arm):
                receipt = lucid_bridge.verify_causality_suite(self.grid, MNQ, strategy.generate_events, params)
                self.assertGreaterEqual(min(receipt.values()), 6)
                for day, m in self.events[arm][::9, :2]:    # and at real decisions all through the sample
                    lucid_bridge.assert_truncated_future_causal(
                        self.grid, MNQ, strategy.generate_events, params, probe_day=int(day), probe_m=int(m))

    def test_peeking_variant_is_caught(self):
        def peek(grid, instrument, params):
            events = strategy.generate_events(grid, instrument, params)
            ahead = grid.C[events[:, DAY], events[:, DEC] + 5] - grid.C[events[:, DAY], events[:, DEC]]
            events[:, SIDE] = np.where(ahead > 0, 1, -1)
            return events

        with self.assertRaises(AssertionError):
            lucid_bridge.verify_causality_suite(self.grid, MNQ, peek, ARMS["tz150_pz100"])

    def test_event_contract_every_arm(self):
        g = self.grid
        for arm, ev in self.events.items():
            with self.subTest(arm):
                np.testing.assert_array_equal(lucid_bridge.validate_generic_events(ev, g), ev)
                self.assertEqual((ev.dtype, ev.shape[1]), (np.dtype(np.int64), 7))
                self.assertGreater(len(ev), 15)
                self.assertEqual(set(ev[:, SIDE]), {-1, 1})
                self.assertTrue(((ev[:, STOP] >= 80) & (ev[:, STOP] <= 400)).all())
                np.testing.assert_array_equal(ev[:, TARGET], 2 * ev[:, STOP])
                self.assertTrue(((ev[:, DEC] >= 1050) & (ev[:, DEC] <= 1230)).all())
                self.assertTrue((ev[:, EXIT] == 1290).all() and 1290 <= lucid_bridge.MAX_EXIT_M)
                self.assertFalse(g.is_shortened[ev[:, DAY]].any())
                self.assertEqual(len(np.unique(ev[:, DAY])), len(ev))
                self.assertTrue(np.isfinite(g.C[ev[:, DAY], ev[:, DEC]]).all())

    def test_streaming_twin_makes_the_same_decisions(self):
        g = self.grid
        for arm, params in ARMS.items():
            twin, rows = StreamingTwin(**params), []
            for d in range(len(g.days)):
                twin.new_session(bool(g.is_shortened[d]))
                for m in range(931, 1231):
                    bar = [float(x[d, m]) for x in (g.O, g.H, g.L, g.C, g.V)]
                    signal = twin.on_bar_close(m, *bar) if np.isfinite(bar).all() else None
                    if signal:
                        rows.append((d, *signal))
                twin.end_session()
            with self.subTest(arm):
                np.testing.assert_array_equal(np.array(rows, dtype=np.int64), self.events[arm])

    def test_mirrored_prices_flip_only_the_side(self):
        g = deepcopy(self.grid)
        high = 30_000 - g.L
        g.L[:], g.H[:], g.O[:], g.C[:] = 30_000 - g.H, high, 30_000 - g.O, 30_000 - g.C
        for arm, ev in self.events.items():
            with self.subTest(arm):
                np.testing.assert_array_equal(events_of(g, arm) * [1, 1, 1, -1, 1, 1, 1], ev)

    def test_back_adjustment_changes_no_decision(self):
        g = deepcopy(self.grid)
        for bars in (g.O, g.H, g.L, g.C):
            bars += 3778.0                              # the largest offset PLAYBOOK 2.5 reports for the second feed
        for arm, ev in self.events.items():
            np.testing.assert_array_equal(events_of(g, arm), ev)

    def test_first_bar_sigma_is_exactly_zero(self):
        """It once came out NaN for some prices and volumes, which dropped whole sessions from sigma_ref."""
        _, sigma = strategy.session_vwap_sigma(self.grid.H, self.grid.L, self.grid.C, self.grid.V)
        opened = np.isfinite(self.grid.C[:, 931])
        self.assertEqual([self.grid.dates[d] for d in np.flatnonzero(~opened)], ["2023-04-07"])    # over at 08:15 CT
        self.assertTrue((sigma[opened, 0] == 0).all() and np.isfinite(sigma[opened]).all())

    def test_both_parameters_are_monotonic_in_signal_days(self):
        first = {arm: dict(ev[:, [DAY, DEC]].tolist()) for arm, ev in self.events.items()}
        layout = strategy.GRID_LAYOUT
        looser = [(layout[1][i], layout[0][i]) for i in (0, 1)] + [(layout[i][0], layout[i][1]) for i in (0, 1)]
        for strict, loose in looser:
            with self.subTest(strict=strict, loose=loose):
                self.assertLess(len(first[strict]), len(first[loose]))
                for day, m in first[strict].items():
                    self.assertLessEqual(first[loose][day], m)

    def test_missing_bars_neither_crash_nor_decide(self):
        g = deepcopy(self.grid)
        holes = np.random.default_rng(3).random(g.C.shape) < 0.03
        holes[40, 931:1100] = holes[41, 931:] = holes[42] = True
        for bars in (g.O, g.H, g.L, g.C, g.V):
            bars[holes] = np.nan
        for arm in ARMS:
            ev = lucid_bridge.validate_generic_events(events_of(g, arm), g)
            self.assertGreater(len(ev), 10)
            self.assertFalse(holes[ev[:, DAY], ev[:, DEC]].any())
            self.assertFalse(np.isin(ev[:, DAY], [40, 41, 42]).any())


class HandWorkedTests(unittest.TestCase):
    def test_scripted_entry(self):
        for sign in (1, -1):
            grid, turn = scripted_grid(sign=sign)
            x = (grid.H + grid.L + grid.C)[12, 931:turn + 1] / 3
            vwap = x.mean()                             # every bar has the same volume
            stop = np.ceil((sign * (grid.C[12, turn] - vwap) + 0.25 * x.std()) / TICK)
            for arm in ("tz150_pz050", "tz150_pz100"):
                np.testing.assert_array_equal(events_of(grid, arm), [[12, turn, 1, sign, stop, 2 * stop, 1290]])
            # A straight line stands at most sqrt(3) sigmas from its own mean, so it never arms trend_z = 2.
            self.assertEqual(len(events_of(grid, "tz200_pz100")), 0)

    def test_no_trade_before_the_window_or_on_a_half_day(self):
        self.assertEqual(len(events_of(scripted_grid(peak=1020)[0], "tz150_pz100")), 0)
        grid = scripted_grid()[0]
        grid.session_end[12], grid.is_shortened[12] = 1140, True
        self.assertEqual(len(events_of(grid, "tz150_pz100")), 0)

    def test_six_exits_in_the_bridge_engine(self):
        base, turn = scripted_grid()
        event = events_of(base, "tz150_pz100")
        c, st = base.C[12, turn], event[0, STOP] * TICK
        flat = (c, c, c, c)
        cases = {                                       # bars after the decision, then reason, exit bar and points
            "stop": ([flat, (c, c, c - st, c)], (1, turn + 2, -st)),
            "gap through the stop": ([flat, (c - st - 9, c, c - st - 9, c)], (1, turn + 2, -st - 9)),
            "target": ([flat, (c, c + 2 * st + TICK, c, c)], (2, turn + 2, 2 * st)),
            "target touched, not passed": ([flat, (c, c + 2 * st, c, c), flat], (3, 1290, 0.0)),
            "both in one bar": ([flat, (c, c + 2 * st + 1, c - st, c)], (1, turn + 2, -st)),
            "timed": ([flat, (c, c + 5, c, c + 5)], (3, 1290, 5.0)),
        }
        for name, (tail, (reason, bar, points)) in cases.items():
            grid = scripted_grid(tail=tail)[0]
            ev = events_of(grid, "tz150_pz100")
            with self.subTest(name):
                np.testing.assert_array_equal(ev, event)
                path = price(grid, ev)[0]
                self.assertEqual((path[3], path[1], path[2]), (reason, bar, points))


def price(grid, events):
    """Frictionless one-micro paths from the bridge's own engine, in fleet_sim.PATH_COLUMNS order."""
    zero = np.zeros(2)
    return precompute_generic_funded_paths(
        grid.O, grid.H, grid.L, grid.C, grid.session_end, np.ones(len(grid.days)),
        np.searchsorted(events[:, 0], np.arange(len(grid.days) + 1)), events.astype(np.float64),
        np.zeros(len(events), dtype=np.int8), zero, zero, zero, np.zeros((len(grid.days), 2)))


class StudyTests(unittest.TestCase):
    def test_no_edge_on_a_martingale(self):
        """A leak or a favourable fill would show up as profit here, where the true edge is zero."""
        r = []
        for seed in range(3):
            grid = random_grid(sessions=600, seed=100 + seed, trend_share=0.0, first_date="2020-06-01")
            path = price(grid, events_of(grid, "tz150_pz100"))
            r.append(path[:, 2] / path[:, 0])
        r = np.concatenate(r)
        self.assertGreater(len(r), 300)
        self.assertLess(abs(r.mean()), 3 * r.std() / len(r) ** 0.5)

    def test_end_to_end_smoke(self):
        grid = random_grid()
        other = deepcopy(grid)
        for bars in (other.O, other.H, other.L, other.C):
            bars += 283.75                              # a back-adjusted feed differs by a constant
        dates = grid.dates
        eras = {"early": (dates[130], dates[174]), "late": (dates[175], dates[-1])}
        real_ledger = PACK / "ledger" / "trials.jsonl"
        before = real_ledger.read_bytes() if real_ledger.exists() else None
        with tempfile.TemporaryDirectory(dir=PACK / "reports", prefix=".smoke_") as folder:
            ledger, report = Path(folder) / "trials.jsonl", Path(folder) / "decision.md"
            result = lucid_bridge.run_phase1_lucid_study(
                "phase1_slot05_synthetic_smoke", grid, strategy.generate_events, ARMS, strategy.GRID_LAYOUT,
                study_s=4, eras=eras, warmup_end_date=dates[130], ledger_path=ledger, report_out=report,
                mode=strategy.STUDY_MODE, reserves_5=lucid_bridge.UNMODIFIED_V9_RESERVES, secondary_grid=other,
                B=4, horizon=20, blocks=(5,), allow_small_b_synthetic=True, allow_non_decision_unknown=True,
                **strategy.THRESHOLDS)
            self.assertEqual(stats.TrialLedger(ledger).verify_chain(), result["ledger_head"])
            self.assertIn(result["lead"], report.read_text(encoding="utf-8"))
        self.assertEqual(before, real_ledger.read_bytes() if real_ledger.exists() else None)
        self.assertEqual((result["mode"], set(result["verdicts"])), ("composite", set(ARMS)))
        rows = [r for r in result["rows"] if r["arm"] in ARMS]
        self.assertEqual({r["series"] for r in rows}, {"primary", "secondary"})
        self.assertEqual({r["scenario"] for r in rows}, set(lucid_bridge.SCENARIOS))
        self.assertTrue(all(np.isfinite([r["mean"], r["delta_vs_inc"], r["p_ruin"], r["worst5_outlay"]]).all()
                            for r in rows))
        for arm in ARMS:
            self.assertGreater(result["composite_overlap"][arm]["generic_trade_days"], 0)

    def test_design_card_matches_the_code(self):
        card = (PACK / "design.md").read_text(encoding="utf-8")
        self.assertIn(json.dumps(ARMS, separators=(",", ":")), card)
        self.assertIn(strategy.MECHANISM_KEY, card)
        for flag, key in (("--delta-min", "delta_min"), ("--max-ruin", "max_ruin_prob"), ("--max-outlay", "max_outlay")):
            self.assertIn(f"{flag} {strategy.THRESHOLDS[key]:g}", card)


if __name__ == "__main__":
    unittest.main()
