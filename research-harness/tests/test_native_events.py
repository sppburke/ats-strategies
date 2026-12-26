"""Synthetic native event contracts for the Phase-1 execution bridge."""

import os
import unittest

import numpy as np

from harness import fleet_sim, lucid_bridge as bridge, private_exam, signals
from harness.instruments import load_instrument
from test_phase1_orchestration import _synthetic_mnq_grid
from test_tbbo import use_synthetic_archive


MNQ = load_instrument("MNQ")
DEVELOPMENT = any(os.environ.get(k) == "1" for k in ("HARNESS_DEV_TRAIN", "HARNESS_PASS1_ONLY"))


def native_grid():
    """Warm up the opening-range history, then break out in each direction."""
    g = _synthetic_mnq_grid("native", n_days=123)
    for bars in (g.O, g.H, g.L, g.C):
        bars[np.isfinite(bars)] = 20000
        bars[121, 960:] = 20030
        bars[122, 960:] = 19970
    g.H[:, 931:946] += 5
    g.L[:, 931:946] -= 5
    return g


def strategy(modify, generic=()):
    def generate_events(grid, instrument, params):
        return np.asarray(generic, dtype=np.int64)

    generate_events.modify_native_events = modify
    return generate_events


def only(sleeve, **changes):
    def modify(grid, A, eo, E, params):
        return {tuple(r[:4]): changes if r[2] == sleeve else {"keep": False} for r in E}

    return strategy(modify)


class NativeEvents(unittest.TestCase):
    def setUp(self):
        self.grid = native_grid()
        self.yard = np.full(len(self.grid.days), 400.0)

    def build(self, strategy_fn, **kwargs):
        return bridge.build_challenger_tape(self.grid, self.yard, strategy_fn, {}, mode="composite",
                                            instrument=MNQ, **kwargs)

    def price(self, tape, scenario="base"):
        return bridge.price_phase1_tape(self.grid, self.yard, *tape, bridge.SCENARIOS[scenario],
                                        warmup_end_date=self.grid.dates[120])[:2]

    def test_keep_all_is_bit_exact_in_every_world(self):
        if not DEVELOPMENT:
            use_synthetic_archive(self)
        self.assertEqual(len(bridge.SCENARIOS), 10)
        g = self.grid
        for bars in (g.O, g.H, g.L, g.C):
            bars[121, 1096] += 8
        stock = bridge.build_phase1_tape(g, self.yard, None, mode="incumbent")
        eo, E = signals.build_events(g)
        self.assertEqual(set(map(tuple, E[:, 2:4])), {(2, 1), (2, -1), (3, 1), (3, -1)})
        unchanged, _ = self.build(strategy(lambda *args: {}))
        np.testing.assert_array_equal(unchanged[0], eo)
        np.testing.assert_array_equal(unchanged[1][:, :7], E)
        np.testing.assert_array_equal(unchanged[2], 1)
        self.assertEqual(unchanged[3], stock[3])
        for name in bridge.SCENARIOS:
            if DEVELOPMENT and name == "measured_1":
                continue
            with self.subTest(name=name):
                P, ev = self.price(stock, name)
                paths, trial = self.price(unchanged, name)
                slip = bridge.SCENARIOS[name]["slip_ticks"]
                expected = []
                for d, _, sleeve, side in E[:, :4]:
                    entry_ticks = timed_ticks = slip
                    if name == "measured_1":
                        entry_ticks, timed_ticks = (6.5, .5) if sleeve == 2 else (1.5, 2.5)
                    shift = 4 if name == "half_edge" and d == 122 and sleeve == 2 else 0
                    price = 20000 + side * 30
                    entry = price + side * (shift + entry_ticks * .25)
                    close = price + (8 if d == 121 and sleeve == 2 else 0) - side * timed_ticks * .25
                    stop = 12.5 if sleeve == 2 else (44.25 if side > 0 else 80.)
                    expected.append([stop, 1096 if sleeve == 2 else 1291, side * (close - entry), 3, entry, close])
                self.assertEqual(P.tobytes(), np.asarray(expected).tobytes())
                for before, after in ((P, paths), (ev.first, trial.first), (ev.fills, trial.fills),
                                      (ev.anchor_px, trial.anchor_px)):
                    self.assertEqual(before.shape, after.shape)
                    self.assertEqual(before.tobytes(), after.tobytes())
                for d in (121, 122):
                    self.assertEqual(
                        fleet_sim.eval_step_day(d, 500., -1500., self.yard, eo, E, ev),
                        fleet_sim.eval_step_day(d, 500., -1500., self.yard, *unchanged[:2], trial),
                    )
                if name == "half_edge":
                    # The long gained eight points. The short's entry shifts four against it.
                    self.assertEqual(paths[eo[122], 4], 19966)
                    self.assertEqual(trial.anchor_px[eo[122]], 19970)

    @unittest.skipIf(DEVELOPMENT, "The measured archive is hidden during development")
    def test_fractional_native_and_generic_slippage_and_timed_callback(self):
        use_synthetic_archive(self)
        g = self.grid
        for bars in (g.O, g.H, g.L, g.C):
            bars[121, 971] += 8
        g.H[122, 962] += 10
        native, _ = self.build(only(2, stop_ticks=20, target_ticks=40, exit_m=970))
        generic = bridge.build_phase1_tape(g, self.yard, np.array([
            [121, 960, 2, 1, 20, 40, 970], [122, 960, 2, -1, 20, 40, 970],
        ]), mode="standalone")
        P, ev = self.price(native, "measured_1")
        G, gen = self.price(generic, "measured_1")
        np.testing.assert_array_equal(P[:, 3], [3, 1])
        np.testing.assert_array_equal(G[:, 3], [3, 1])
        self.assertEqual(P[0, 1], 971)
        self.assertEqual(G[0, 1], 970)
        self.assertEqual(P[0, 4], 20030 + 6.5 * .25)
        self.assertEqual(G[0, 4], 20030 + 1.5 * .25)
        self.assertEqual(P[0, 5], 20038 - .5 * .25)
        self.assertEqual(G[0, 5], 20030 - 2.5 * .25)
        self.assertEqual(P[1, 2], -5.)
        self.assertEqual(G[1, 2], -5. - .25 * .25)
        np.testing.assert_array_equal(ev.fills[:, 1], P[:, 4])
        np.testing.assert_array_equal(gen.fills[:, 1], G[:, 4])

    def test_yardstick_sizing_and_vbreak2_overrides_follow_defaults(self):
        self.grid.H[121, 1112] += 4
        self.grid.H[122, 1112] += 6
        tape, _ = self.build(only(3, stop_ticks=20, target_ticks=12, risk_scale_bps=5000))
        _, E, _, _ = tape
        P, ev = self.price(tape)
        np.testing.assert_array_equal(E[:, 4:7], 0)
        np.testing.assert_array_equal(P[:, 0], 5)
        self.assertEqual(P[0, 2], 3)
        self.assertEqual(P[0, 3], 2)
        self.assertEqual(P[6, 2], -5)
        self.assertEqual(P[6, 3], 1)
        # Six micros from half of $2,000 room / ($2 per point * 20% of 400).
        # First target earns $5 net each. The next flat trade costs one fee per micro.
        self.assertEqual(ev.first[121, 0], 6 * (5 - 1))
        self.assertEqual(ev.first[122, 0], 6 * (-11 - 1))

    def test_native_bracket_priority_in_both_bar_geometries(self):
        if not DEVELOPMENT:
            use_synthetic_archive(self)
        g = self.grid
        g.O[121, 961] = g.C[121, 961] = 10000.
        decision = np.array([[121, 960, 2, 1, 20, 30, -1, 1, 0, 10000]])
        cases = (("stock", 20, 30, None), ("unchanged", 20, 30, decision),
                 ("stop", 24, 30, decision), ("target", 20, 32, decision), ("both", 24, 32, decision))
        for name, scenario in bridge.SCENARIOS.items():
            if DEVELOPMENT and name == "measured_1":
                continue
            slip = scenario["slip_ticks"] * .25
            entry = 10000. + (6.5 * .25 if name == "measured_1" else slip)
            # Widen slipped bars equally on both sides so both exits remain reachable.
            pad = 2 if entry > 10000 else 0
            for high, low, high_nearer in ((10008., 9990., True), (10010., 9992., False)):
                g.H[121, 961], g.L[121, 961] = high + pad, low - pad
                for case, stop, target, override in cases:
                    with self.subTest(name=name, high=high, case=case):
                        raw = np.array([[121, 960, 2, 1, stop, target, stop * .25]])
                        tape = bridge._assemble_tape(len(g.days), raw, None, override)
                        paths, ev = self.price(tape, name)
                        win = high_nearer if case in ("stock", "unchanged") else name == "target_first"
                        points = 7.5 if win else -5. - slip
                        self.assertEqual(paths[0, 3], 2 if win else 1)
                        self.assertEqual(paths[0, 5], entry + points)
                        self.assertEqual(ev.first[121, 0], 8 * (2 * points - scenario["rt_fee"]))
                        if name == "base":
                            args = (g.O, g.H, g.L, g.C, g.session_end, self.yard, *tape[:2],
                                    *np.zeros((3, 4)), np.zeros((len(g.days), 4)))
                            np.testing.assert_array_equal(fleet_sim.precompute_funded_paths(*args), paths)
                            np.testing.assert_array_equal(fleet_sim.precompute_eval_outcomes(*args).first, ev.first)

    def test_native_versus_generic_eval_quantity(self):
        self.grid.O[121, 971] += 1
        self.grid.C[121, 970] += 1
        self.grid.H[121, 970:972] += 1
        native, _ = self.build(only(2, stop_ticks=20, exit_m=970))
        generic = bridge.build_phase1_tape(self.grid, self.yard, np.array([
            [121, 960, 2, 1, 20, 40, 970],
        ]), mode="standalone")
        self.assertEqual(native[1][0, 6], 12.5)
        self.assertEqual(self.price(native)[1].first[121, 0], 8)
        self.assertEqual(self.price(generic)[1].first[121, 0], 40)

    def test_causal_history_uses_only_fills_in_scope(self):
        g = self.grid
        for bars in (g.O, g.H, g.L, g.C):
            bars[121, 1115] += 4
            bars[121, 1145] += 8

        def modify(grid, A, eo, E, params):
            return {tuple(r[:4]): {"exit_m": int(r[1]) + 4} for r in E if r[2] == 3}

        tape, _ = self.build(strategy(modify, [[121, 950, 1, 1, 20, 40, 953]]))
        # VBreak2 earned 4, 8, 0, 0, 0, 0 points. A one-fill limit either selects
        # its first gain or leaves no history when the earlier generic fill counts.
        first_short = tape[0][122] + 1
        self.assertEqual(tape[1][first_short, 2], 3)
        for cap, scope, shift in ((0, (), 1), (1, (3,), 2), (1, (), 0), (1, (4,), 1)):
            with self.subTest(cap=cap, scope=scope):
                P, ev, _ = bridge.price_phase1_tape(
                    g, self.yard, *tape, bridge.SCENARIOS["half_edge"], warmup_end_date=g.dates[120],
                    max_fills_per_day=cap, fill_sleeves=scope,
                )
                self.assertEqual(P[first_short, 4], 19970 - shift)
                self.assertEqual(ev.fills[first_short, 1], 19970 - shift)
                self.assertEqual(ev.anchor_px[first_short], 19970)

    def test_additive_tie_order_and_both_delays(self):
        def modify(grid, A, eo, E, params):
            self.assertFalse(any(arr.flags.writeable for arr in (grid.C, grid.days, A, eo, E)))
            return {tuple(r[:4]): {"exit_m": 961 if r[3] < 0 else 970}
                    if r[2] == 2 else {"keep": False} for r in E}

        fn = strategy(modify, [[121, 960, 2, 1, 20, 40, 970, 3, 4, 5000]])
        source = signals.build_events(self.grid)
        decisions = bridge._causal_decisions(self.grid, MNQ, fn, {}, source=source)
        self.assertTrue(all(arr.flags.writeable for arr in (self.grid.C, self.yard, *source)))
        self.assertEqual(decisions[decisions[:, 2] < 0, 7].sum(), 2)
        regular, _ = self.build(fn)
        delayed, preserved = self.build(fn, delay=True)
        self.assertEqual(preserved, 2)
        self.assertEqual(regular[3], {2: "VORB", 3: "VBreak2", 5: "GEN_5"})
        np.testing.assert_array_equal(regular[1][:, 2], [2, 5, 2])
        np.testing.assert_array_equal(delayed[1][:, 1], [960, 961, 960])
        np.testing.assert_array_equal(delayed[1][1, 7:], [3, 4, 5000, -1, -1, -1])
        symmetric = private_exam.shift_tape_entry_delay(regular, len(self.yard))
        np.testing.assert_array_equal(symmetric[1][:, 1], [961, 961])
        np.testing.assert_array_equal(symmetric[2], [1, 0])
        self.assertEqual(symmetric[1][0, 6], 12.5)
        self.assertEqual(self.price(symmetric)[1].fills[0, 0], 962)

    def test_probe_every_side_including_drops_and_empty_generic(self):
        for check in ("perturb", "truncate"):
            def peek(grid, A, eo, E, params):
                changes = {}
                for r in E:
                    d, m, sleeve, side = map(int, r[:4])
                    if (d, m, sleeve, side) == (121, 1230, 3, 1):
                        future = grid.C[d, m + 1]
                        if check == "perturb":
                            changes[tuple(r[:4])] = {"keep": future > 25000}
                        else:
                            changes[tuple(r[:4])] = {"exit_m": m + (10 if np.isfinite(future) else 20)}
                return changes

            with self.subTest(check=check), self.assertRaisesRegex(AssertionError, "[Ll]ook-ahead"):
                bridge.verify_causality_suite(self.grid, MNQ, strategy(peek), {})
        counts = bridge.verify_causality_suite(self.grid, MNQ, only(2, exit_m=970), {})
        self.assertGreaterEqual(min(counts.values()), 5)

    def test_both_callbacks_preserve_shared_bars_and_registered_parameters(self):
        g = self.grid
        first_date = g.dates[0]
        params = {"settings": {"stop_ticks": 20}}

        def change_bars(grid, *args):
            grid.dates[0] = "changed"
            grid.C[121, 960] = 0

        def change_params(grid, *args):
            args[-1]["settings"]["stop_ticks"] = 40
            return {}

        def build(fn):
            bridge.build_challenger_tape(g, self.yard, fn, params, mode="composite", instrument=MNQ)

        def probe(fn):
            bridge._causal_decisions(g, MNQ, fn, params)

        for path in (build, probe):
            for callback, reason in ((change_bars, "read-only"), (change_params, "registered parameters")):
                for fn in (callback, strategy(callback)):
                    with self.subTest(path=path.__name__, callback=fn.__name__, change=callback.__name__):
                        with self.assertRaisesRegex(ValueError, reason):
                            path(fn)
                        self.assertEqual(g.dates[0], first_date)
                        self.assertTrue(g.C.flags.writeable)
                        self.assertEqual(g.C[121, 960], 20030)
                        self.assertEqual(params, {"settings": {"stop_ticks": 20}})

    def test_reject_invalid_or_non_deterministic_decisions(self):
        for changes in ({"stop_ticks": 0}, {"target_ticks": True}, {"exit_m": 960},
                        {"exit_m": 1365}, {"risk_scale_bps": 10001}, {"risk_scale_bps": 0},
                        {"keep": 1}, {"keep": False, "exit_m": 970}, {"raw_risk": 0}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.build(only(2, **changes))
        with self.assertRaisesRegex(ValueError, "Unknown native event"):
            self.build(strategy(lambda *args: {(0, 960, 2, 1): {}}))
        sequence = iter([True, False])
        with self.assertRaisesRegex(AssertionError, "Non-deterministic"):
            bridge.verify_causality_suite(self.grid, MNQ, strategy(
                lambda g, A, eo, E, params: {tuple(E[0, :4]): {"keep": next(sequence)}}), {})
