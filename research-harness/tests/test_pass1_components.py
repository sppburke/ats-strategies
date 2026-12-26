"""Synthetic reference values and negative controls for the Pass 1 components."""
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
import runpy
import tempfile
import unittest

import numpy as np

from harness import data, instruments, lucid_bridge, optimizer, pass1_components as parts


def grid(n, start="2020-01-06"):
    dates = np.busday_offset(start, np.arange(n))
    prices = np.full((n, data.LAST_M + 1), 100.)
    return data.BarGrid(dates.astype(np.int64), dates.astype(str).tolist(), prices, prices + .25,
                        prices - .25, prices.copy(), np.ones_like(prices), np.ones(n, dtype=np.int64),
                        np.full(n, data.LAST_M), np.zeros(n, dtype=bool))


def close(g, d, m, values):
    g.C[d, m] = values
    g.H[d, m] = np.maximum(g.H[d, m], values)
    g.L[d, m] = np.minimum(g.L[d, m], values)


class ReferenceEvents(unittest.TestCase):
    def test_zero_friction_first_finite_open_touch_through_retry_and_reset(self):
        g = grid(2)
        g.O[:, 961] = np.nan
        g.H[0, 961:964] = [110, 102, 102.25]
        g.L[1, 961:964] = [90, 98, 97.75]
        g.L[0, 965], g.H[1, 965] = 99., 101.
        raw = np.array([[d, m, 4, side, 4, 8, 1315, 0, 0, 5000]
                        for d, side in enumerate((1, -1)) for m in range(960, 967)])
        for cap, limit, expected in ((2, 1290, [960, 963]), (3, 965, [960, 963, 965]), (3, 962, [960])):
            with self.subTest(cap=cap, limit=limit):
                events = parts.cap_reference_events(raw[::-1], g.O, g.H, g.L, max_fills=cap, limit_m=limit)
                np.testing.assert_array_equal(events, raw[np.isin(raw[:, 1], expected)])

    def test_timed_release_and_same_minute_priority(self):
        g = grid(1)
        raw = [[0, 960, 4, 1, 4, 0, 962], [0, 960, 2, -1, 4, 8, 970],
               [0, 961, 2, -1, 4, 8, 970], [0, 962, 2, -1, 4, 8, 970]]
        np.testing.assert_array_equal(parts.cap_reference_events(raw, g.O, g.H, g.L), [raw[0], raw[3]])

    def test_f15_f16_s55_stop_threshold_and_target_rounding(self):
        g = grid(17)
        g.O[:, 930] = 110.
        close(g, slice(None), 960, [101.] * 14 + [102., 98., 102.])
        yard = np.array([10.] * 14 + [1.5, 2.5, 4.25])
        f15 = parts.noise_band_events(g, yard, target_r=2.5)
        np.testing.assert_array_equal(f15, [[15, 960, 1, -1, 3, 7, 1315], [16, 960, 1, 1, 5, 12, 1315]])
        for sleeve in (1, 4):
            with self.subTest(sleeve=sleeve):
                events = parts.noise_band_events(g, yard, target_r=2.5, sleeve=sleeve, stop_mode="clamp_ge2",
                                                 target_round="nearest_even", max_fills=23 if sleeve == 4 else 2)
                np.testing.assert_array_equal(events, [[14, 960, sleeve, 1, 2, 5, 1315],
                                                       [15, 960, sleeve, -1, 3, 8, 1315],
                                                       [16, 960, sleeve, 1, 5, 12, 1315]])
        for kwargs in (dict(stop_mode="round"), dict(target_round="half_up"), dict(lookback=0),
                       dict(step_m=0), dict(delay=-1)):
            with self.assertRaises(ValueError):
                parts.noise_band_events(g, yard, **kwargs)

    def test_noise_prior_valid_slots_strict_boundary_and_shortened_history(self):
        g = grid(5)
        close(g, slice(None), 960, [101., np.nan, 103., 101.5, 102.])
        close(g, slice(None), 975, [101., 101., 104., np.nan, 102.])
        g.is_shortened[2] = True
        yard = np.full(5, 10.)
        # Day 3 exactly matches .75 * mean(1, 3). Day 4 learns that quiet observation.
        np.testing.assert_array_equal(parts.noise_band_events(g, yard, lookback=2),
                                      [[4, 960, 1, 1, 12, 24, 1315]])
        np.testing.assert_array_equal(parts.noise_band_events(g, yard, lookback=2, allow_shortened_history=False),
                                      [[4, 960, 1, 1, 12, 24, 1315]])
        # Force a retry. The other clock's history contains the suppressed session only when enabled.
        g.L[4, 961] = 97.
        close(g, 4, 975, 101.5)
        for allow, expected in ((True, [960]), (False, [960, 975])):
            events = parts.noise_band_events(g, yard, lookback=2, allow_shortened_history=allow)
            self.assertEqual(events[:, 1].tolist(), expected)

    def test_s69_shifted_five_minute_asymmetry_and_delayed_occupancy(self):
        g = grid(2)
        close(g, 1, 962, 102.)
        close(g, 1, 967, 99.5)
        g.L[1, 963] = 90.  # Before the delayed entry, cannot free the reference book.
        controls = dict(lookback=1, step_m=5, clock_offset=2, delay=1, sleeve=4, target_r=2.5,
                        short_target_r=1.5, stop_mode="clamp_ge2")
        yard = np.full(2, 2.5)
        first = [1, 963, 4, 1, 3, 7, 1315]
        np.testing.assert_array_equal(parts.noise_band_events(g, yard, **controls), [first])
        g.L[1, 967] = 99.25
        np.testing.assert_array_equal(parts.noise_band_events(g, yard, **controls),
                                      [first, [1, 968, 4, -1, 3, 4, 1315]])

    def test_s61_prior_complete_stretch_half_up_and_loss_retry(self):
        g = grid(5)
        g.H[:4, 1320] = [101., 110., 110., 104.]
        g.L[:4, 1320] = [97., 90., 90., 97.]
        g.O[1, 1300] = np.nan
        g.is_shortened[2] = True
        g.H[4, 1320], g.L[4, 1320] = 150., 50.
        close(g, 4, 935, 103.)  # 1.5 * mean(1, 3) exactly.
        close(g, 4, 936, 103.25)
        close(g, 4, 937, 96.75)
        events = parts.crabel_stretch_events(g, np.ones(5), lookback=2)
        np.testing.assert_array_equal(events, [[4, 936, 1, 1, 1, 3, 1315], [4, 937, 1, -1, 1, 3, 1315]])


class Masks(unittest.TestCase):
    @staticmethod
    def alternating():
        g = grid(4)
        g.H[1, 1320], g.L[1, 1320] = 102., 98.
        for m in range(931, 943):
            # Each typical price is exactly 100, with the close on alternating sides.
            g.H[2, m], g.L[2, m], g.C[2, m] = (101., 98., 101.) if m % 2 else (102., 99., 99.)
        return g

    def test_s68_prior_outside_day_roll_exclusion_and_strict_crossing(self):
        g = self.alternating()
        outside, chop = parts.rth_vwap_chop_masks(g)
        np.testing.assert_array_equal(outside, [False, False, True, False])
        self.assertFalse(chop[2, :942].any())
        self.assertTrue(chop[2, 942])
        self.assertFalse(chop[:, 1321:].any())
        g.H[1, 1320] = g.H[0, 1320]
        self.assertFalse(parts.rth_vwap_chop_masks(g)[0][2])
        g = replace(self.alternating(), dates=["2021-03-10", "2021-03-11", "2021-03-12", "2021-03-15"])
        self.assertFalse(parts.rth_vwap_chop_masks(g)[0][2])
        self.assertTrue(parts.rth_vwap_chop_masks(g, exclude_roll_days=False)[0][2])

    def test_hlc3_volume_weight_ties_and_strict_balance(self):
        g = grid(1)
        g.H[0, 931], g.L[0, 931], g.C[0, 931], g.V[0, 931] = 101., 98., 101., 10.
        g.H[0, 933], g.L[0, 933], g.C[0, 933] = 102., 99., 99.
        self.assertTrue(parts.rth_vwap_chop_masks(g, min_crosses=0)[1][0, 933])
        self.assertFalse(parts.rth_vwap_chop_masks(g, min_crosses=0, low_dom=1/3)[1][0, 933])
        g.H[0, 932], g.L[0, 932], g.C[0, 932] = 127., 101.5, 101.5
        self.assertTrue(parts.rth_vwap_chop_masks(g, min_crosses=0)[1][0, 933])
        self.assertFalse(parts.rth_vwap_chop_masks(g, min_crosses=0, high_dom=2/3)[1][0, 933])
        g.V[0, 931] = 1.
        self.assertTrue(parts.rth_vwap_chop_masks(g, min_crosses=0)[1][0, 932])

    def test_930_invariance_and_mask_prefixes(self):
        g = self.alternating()
        outside, chop = parts.rth_vwap_chop_masks(g)
        for bars in (g.O, g.H, g.L, g.C, g.V):
            bars[:, 930] = [1e8, 1., 1e8, 1.]
        after = parts.rth_vwap_chop_masks(g)
        np.testing.assert_array_equal(after[0], outside)
        np.testing.assert_array_equal(after[1], chop)
        for day, minute in ((1, 1319), (2, 930), (2, 941), (2, 942), (2, 1320)):
            for change in (np.nan, 400.):
                altered = deepcopy(g)
                for bars in (altered.O, altered.H, altered.L, altered.C, altered.V):
                    bars[day, minute + 1:] = change
                    bars[day + 1:] = change
                h1, h2 = parts.rth_vwap_chop_masks(altered)
                np.testing.assert_array_equal(h1[:day + 1], outside[:day + 1])
                np.testing.assert_array_equal(h2[:day], chop[:day])
                np.testing.assert_array_equal(h2[day, :minute + 1], chop[day, :minute + 1])
                if (day, minute) == (2, 941):
                    self.assertNotEqual(h2[day, minute + 1], chop[day, minute + 1])


class Causality(unittest.TestCase):
    def setUp(self):
        self.g = grid(8, "2018-01-08")
        self.yard = np.full(8, 10.)
        for d in range(1, 8):
            move = 2 if d % 2 else -2
            close(self.g, d, 935, 100. + move)
            close(self.g, d, 960, 100. + move)
            close(self.g, d, 975, 100. - 2 * move)
        self.mnq = instruments.load_instrument("MNQ")

    def test_pre2019_inferred_shortening_never_changes_events(self):
        g = replace(self.g, symbol="NQ", dataset_id="nq_pre2019_unadj_1m")
        altered = replace(g, is_shortened=~g.is_shortened, session_end=np.full(8, 1100))
        for fn in (parts.noise_band_events, parts.crabel_stretch_events):
            with self.assertRaisesRegex(ValueError, "ignore_shortened"):
                fn(g, self.yard)
            controls = dict(ignore_shortened_for_decisions=True, lookback=1)
            expected = fn(g, self.yard, **controls)
            self.assertGreater(len(expected), 0)
            np.testing.assert_array_equal(fn(altered, self.yard, **controls), expected)

    def test_both_probe_types_per_sleeve_and_side(self):
        def combined(g, instrument, params):
            band = parts.noise_band_events(g, self.yard, lookback=1, sleeve=4)
            stretch = parts.crabel_stretch_events(g, self.yard, lookback=1)
            return np.vstack([band, stretch])

        events = combined(self.g, self.mnq, {})
        self.assertEqual(set(map(tuple, events[:, 2:4])), {(1, 1), (1, -1), (4, 1), (4, -1)})
        probes = lucid_bridge.verify_causality_suite(self.g, self.mnq, combined, {})
        self.assertGreaterEqual(probes["perturbation_probes"], 5)
        self.assertEqual(probes["perturbation_probes"], probes["nan_truncated_probes"])

    def test_cap_only_sees_bars_through_each_retry_decision(self):
        raw = np.array([[d, m, 4, 1 if d % 2 else -1, 4, 8, 1315]
                        for d in range(1, 8) for m in (960, 974, 975)])

        def selected(g, instrument, params):
            return parts.cap_reference_events(raw, g.O, g.H, g.L)

        np.testing.assert_array_equal(selected(self.g, self.mnq, {}), raw[raw[:, 1] != 974])
        for day in (1, 2):
            for minute in (960, 974, 975):
                for probe in (optimizer.assert_causal_strategy, lucid_bridge.assert_truncated_future_causal):
                    probe(self.g, self.mnq, selected, {}, probe_day=day, probe_m=minute)

    def test_deliberate_one_bar_peek_is_rejected_by_both_probes(self):
        def peeking(g, instrument, params):
            events = parts.noise_band_events(g, self.yard, lookback=1)
            return events[g.C[events[:, 0], events[:, 1] + 1] == 100.]

        for probe in (optimizer.assert_causal_strategy, lucid_bridge.assert_truncated_future_causal):
            with self.assertRaisesRegex(AssertionError, "look-ahead|Look-ahead"):
                probe(self.g, self.mnq, peeking, {}, probe_day=1, probe_m=960)

    def test_component_source_firewall(self):
        check = runpy.run_path(str(data.ROOT.parent / "scripts/check_agent_contracts.py"))["check_pass1_components"]
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "pass1_components.py"
            for reference in ("2022", "20231231", "2024", "2025", "2026", "private_exam", "EXAM_FAIL",
                              "Unseen exam", "RESEARCH_YIELD_SCORECARD", "Pass-2", "sr_r2_s02", "2021"):
                source.write_text(f"# {reference}\n", encoding="utf-8")
                errors = []
                check(source, errors)
                self.assertEqual(bool(errors), reference != "2021", reference)
