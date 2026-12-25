"""Offline MNQ fixtures. Run with python3 -B -m unittest -v test_synthetic."""
import os
from pathlib import Path
import tempfile
import unittest

import numpy as np

# The worker may have a read-only shared cache. Keep these JIT artifacts local.
_cache = tempfile.TemporaryDirectory(prefix="mnq-test-")
os.environ["NUMBA_CACHE_DIR"] = _cache.name
os.environ.setdefault("NUMBA_NUM_THREADS", "2")

from harness import lucid_bridge as bridge
from harness.data import BarGrid
from harness.instruments import load_instrument
from harness.optimizer import assert_causal_strategy
from harness.signals import compute_yardstick
from strategy import ARM_POLICIES, GRID_LAYOUT, PARAM_GRID, generate_events
from run_study import add_ablation, FIXED

MNQ = load_instrument("MNQ")


def flat(n):
    dates = np.busday_offset("2022-03-14", np.arange(n))
    bars = [np.full((n, 1381), v, dtype=float) for v in (10000, 10001, 9999, 10000, 100)]
    for arr in bars:
        arr[:, 0] = np.nan
    return BarGrid(dates.astype(np.int64), dates.astype(str).tolist(), *bars,
                   np.full(n, 61), np.full(n, 1380), np.zeros(n, dtype=bool))


def shorten(g, d, end):
    g.session_end[d] = end
    g.is_shortened[d] = True
    for arr in (g.O, g.H, g.L, g.C, g.V):
        arr[d, end + 1:] = np.nan


def move(g, d, m, ticks):
    px = 10000 + ticks * .25
    g.C[d, m] = px
    g.H[d, m] = max(px, 10001)
    g.L[d, m] = min(px, 9999)


def impulse(g, d, ticks=40):
    move(g, d, 876, ticks)
    g.V[d, 871:877] = 150


def events(g, arm="combo"):
    return generate_events(g, MNQ, PARAM_GRID[arm])


def signals(n):
    g = flat(n)
    move(g, slice(None), 136, 5)
    impulse(g, slice(None), -40)
    return g


def incumbent_fixture():
    # Build 120 days of history, then force both cash-session breakouts.
    g = signals(128)
    move(g, slice(120, None), 960, 32)
    move(g, slice(120, None), 1110, 80)
    return g


class Decisions(unittest.TestCase):
    def test_arms(self):
        g = signals(1)
        tokyo = [0, 136, 1, 1, 48, 96, 390]
        macro = [0, 876, 2, -1, 48, 96, 925]
        expected = {"policy_only": [], "tokyo": [tokyo], "macro": [macro], "combo": [tokyo, macro]}
        self.assertEqual(set(PARAM_GRID), set(expected))
        self.assertEqual(np.shape(GRID_LAYOUT), (2, 2))
        for arm, rows in expected.items():
            with self.subTest(arm=arm):
                result = events(g, arm)
                self.assertEqual(result.dtype, np.int64)
                self.assertEqual(result.shape, (len(rows), 7))
                self.assertEqual(result.tolist(), rows)

    def test_tokyo_first_qualifying_close_and_bounds(self):
        g = flat(5)
        move(g, 0, 136, 4)  # touch
        move(g, 0, 137, 5)
        g.V[0, 137] = 99
        move(g, 0, 138, -5)
        move(g, 0, 139, 5)
        move(g, 1, 180, 5)
        move(g, 2, 181, -5)
        g.H[3, 121] = 10015
        move(g, 3, 136, 61)
        g.L[4, 135] = 9940
        move(g, 4, 136, -241)
        self.assertEqual(events(g).tolist(), [
            [0, 138, 1, -1, 48, 96, 390],
            [1, 180, 1, 1, 48, 96, 390],
            [3, 136, 1, 1, 64, 128, 390],
            [4, 136, 1, -1, 200, 400, 390],
        ])

    def test_macro_thresholds_and_brackets(self):
        g = flat(6)
        impulse(g, 0, 39)
        impulse(g, 1)
        g.V[1, 871] = 149
        impulse(g, 2, 60)
        g.L[2, 871] = 9990  # 60 / 100 ticks
        impulse(g, 3, 60)
        g.L[3, 871] = 9989.75
        impulse(g, 4, -220)
        impulse(g, 5, 40)
        g.V[5, 865] += 1
        self.assertEqual(events(g).tolist(), [
            [2, 876, 2, 1, 100, 200, 925],
            [4, 876, 2, -1, 200, 400, 925],
        ])

    def test_calendar_and_invalid_bars(self):
        g = signals(5)
        for d, end in enumerate((915, 930, 1140, 1155)):
            shorten(g, d, end)
        g.session_end[4] = 389
        self.assertEqual(events(g).shape, (0, 7))
        g = signals(1)
        g.session_end[0] = 924
        self.assertEqual(events(g).tolist(), [[0, 136, 1, 1, 48, 96, 390]])
        for field, bad in (("O", np.nan), ("H", 9998), ("L", 10002), ("C", np.inf), ("V", -1)):
            with self.subTest(field=field):
                g = signals(2)
                getattr(g, field)[0, 122] = bad
                getattr(g, field)[1, 875] = bad
                self.assertEqual(events(g).tolist(), [
                    [0, 876, 2, -1, 48, 96, 925], [1, 136, 1, 1, 48, 96, 390],
                ])

    def test_causality_for_all_arms(self):
        g = signals(3)
        shorten(g, 1, 915)
        probes = [(0, 1), (1, 876), (2, 1380)]
        probes += [(d, m + offset) for d in (0, 2) for m in (136, 876) for offset in (-1, 0, 1)]
        for arm, params in PARAM_GRID.items():
            for day, minute in probes:
                with self.subTest(arm=arm, day=day, minute=minute):
                    for check in (assert_causal_strategy, bridge.assert_truncated_future_causal):
                        check(g, MNQ, generate_events, params, probe_day=day, probe_m=minute)

    def test_cash_clock_changes_do_not_shift_windows(self):
        g = signals(4)
        # Friday and Monday on each side of the spring and autumn CT switches.
        g.dates[:] = ["2022-03-11", "2022-03-14", "2022-11-04", "2022-11-07"]
        g.days[:] = np.array(g.dates, dtype="datetime64[D]").astype(np.int64)
        g.ref[:] = [1, 61, 61, 1]
        self.assertEqual(events(g)[:, 1].tolist(), [136, 876] * 4)

    def test_peeking_rejected(self):
        def peek(g, instrument, params):
            result = generate_events(g, instrument, params)
            if g.C[0, 137] != 10000:
                result[0, 3] *= -1
            return result

        for check in (assert_causal_strategy, bridge.assert_truncated_future_causal):
            with self.assertRaisesRegex(AssertionError, "(?i)look-ahead"):
                check(signals(2), MNQ, peek, PARAM_GRID["combo"], probe_day=0, probe_m=136)


class Execution(unittest.TestCase):
    def test_six_hand_worked_trades(self):
        g = flat(6)
        for day, ticks in enumerate((5, -5, 5, 5)):
            move(g, day, 136, ticks)
        impulse(g, 4)
        impulse(g, 5, -40)
        shorten(g, 5, 915)
        # Two adverse ticks per market order. A limit touch is insufficient.
        g.H[0, 137:139] = (10024.50, 10024.75)
        g.H[1, 137] = 10011.50
        g.O[2, 138] = g.L[2, 138] = 9980
        g.H[3, 137], g.L[3, 137] = 10024.75, 9988.50
        move(g, 4, 925, 16)
        move(g, 5, 915, -12)
        raw = events(g)
        self.assertEqual(raw[:, 0].tolist(), [0, 1, 2, 3, 4])
        # Half-days are muted. Inject one engine-only order to test the 915 cutoff.
        raw = np.vstack([raw, [5, 876, 2, -1, 48, 96, 915]])
        yard = compute_yardstick(g)
        tape = bridge.build_phase1_tape(g, yard, raw, mode="composite")
        scenario = bridge.SCENARIOS["track2_2tick"]
        paths, ev, diagnostics = bridge.price_phase1_tape(
            g, yard, *tape, scenario, warmup_end_date=g.dates[0], eval_incumbent_only=True,
        )
        # Columns are stop distance, exit minute, signed gross points, reason, fill, exit.
        np.testing.assert_array_equal(paths, [
            [12, 138, 24, 2, 10000.5, 10024.5],     # long target
            [12, 137, -12.5, 1, 9999.5, 10012],     # short stop
            [12, 138, -21, 1, 10000.5, 9979.5],     # open below stop
            [12, 137, -12.5, 1, 10000.5, 9988],     # both, stop first
            [12, 925, 3, 3, 10000.5, 10003.5],      # timed
            [12, 915, 2, 3, 9999.5, 9997.5],        # half-day
        ])
        net = paths[:, 2] * MNQ.point_value - scenario["rt_fee"]
        np.testing.assert_array_equal(net, [47, -26, -43, -26, 5, 3])
        self.assertEqual(diagnostics["n_filled_funded"], 6)
        self.assertTrue(np.all(ev.fills[:, 0] == -1))
        alternate, _, _ = bridge.price_phase1_tape(
            g, yard, *tape, {**scenario, "stop_first": False},
            warmup_end_date=g.dates[0], eval_incumbent_only=True,
        )
        np.testing.assert_array_equal(alternate[3], [12, 137, 24, 2, 10000.5, 10024.5])

    def test_incumbent_and_generic_coexist(self):
        g = incumbent_fixture()
        yard = compute_yardstick(g)
        tape = bridge.build_phase1_tape(g, yard, events(g), mode="composite")
        offsets, rows, flags, names = tape
        self.assertEqual(names, {2: "VORB", 3: "VBreak2", 4: "GEN_4", 5: "GEN_5"})
        day = slice(offsets[-2], offsets[-1])
        self.assertEqual(rows[day, 2].tolist(), [4, 5, 2, 3])
        self.assertEqual(flags[day].tolist(), [0, 0, 1, 1])
        self.assertLess(rows[day][1, 6], rows[day][2, 1])
        paths, ev, _ = bridge.price_phase1_tape(
            g, yard, *tape, bridge.SCENARIOS["base"], warmup_end_date=g.dates[120],
            eval_incumbent_only=True,
        )
        self.assertTrue(np.all(paths[day, 0] > 0))
        self.assertEqual(ev.fills[day, 0].tolist(), [-1, -1, 961, 1111])

    def test_locked_reservation(self):
        import json
        from run_study import STUDY_S
        actual = json.loads((Path(__file__).parent / "reports/reservation.json").read_text())
        expected = bridge.build_policy_reservation_payload(
            PARAM_GRID, GRID_LAYOUT, "composite", eval_mode="incumbent_v48",
            arm_policies=ARM_POLICIES, horizon=252, bootstrap_stride=21,
            max_outlay=5000., outlay_budget=2500.,
            fixed=dict(**FIXED, study_s=STUDY_S, friction_version=4, max_outlay=5000.))
        self.assertEqual(actual, json.loads(json.dumps(expected)))
        self.assertEqual(actual["fixed"]["B"], 6000)
        for arm in PARAM_GRID:
            self.assertEqual(ARM_POLICIES[arm], dict(
                canary_gate=False, stagger=0, rebuy_cooldown=126, stop_after_fails=3,
                f_day_cap_p1=1500., f_day_cap_repeat=950., min_request=2000.,
                f_risk1=.075, f_risk2=.125, reserves_5=[2000,2000,2000,2000,0]))

    def test_public_lucid_study(self):
        g = incumbent_fixture()
        with tempfile.TemporaryDirectory() as folder:
            temp = Path(folder)
            result = bridge.run_phase1_lucid_study(
                "synthetic_tokyo_macro", g, generate_events, PARAM_GRID, GRID_LAYOUT,
                study_s=13, eras={"fixture": (g.dates[64], g.dates[-1])},
                warmup_end_date=g.dates[64], ledger_path=temp / "synthetic.jsonl",
                physics_path=temp / "absent.json", mode="composite", eval_mode="incumbent_v48",
                arm_policies=ARM_POLICIES, delta_min=500, max_ruin_prob=.05, max_outlay=5000,
                outlay_budget=2500, bootstrap_stride=21, B=4, allow_small_b_synthetic=True,
                git_sha=os.environ.get("HARNESS_CODE_VERSION") or "synthetic",
            )
        add_ablation(result)
        self.assertEqual(set(result["sleeve_checks"]), {"tokyo", "macro", "combo"})
        for row in result["rows"]:
            if row["arm"] == "policy_only":
                self.assertEqual(row["delta_vs_policy_only"], 0.)
        self.assertEqual(result["n_trials"], 113231 + len(PARAM_GRID))
        self.assertEqual(set(result["verdicts"]), set(PARAM_GRID))
        self.assertEqual(result["composite_overlap"]["policy_only"]["generic_trade_days"], 0)
        self.assertGreater(result["composite_overlap"]["combo"]["overlap_days"], 0)
        for arm in PARAM_GRID:
            self.assertGreaterEqual(result["causality"][arm]["nan_truncated_probes"], 5)
            rows = [row for row in result["rows"] if row["arm"] == arm]
            self.assertEqual({row["scenario"] for row in rows}, set(bridge.SCENARIOS))
            self.assertEqual({row["L"] for row in rows}, {21, 63})
            self.assertTrue(all(np.isfinite(row["mean"]) for row in rows))


if __name__ == "__main__":
    unittest.main()
