"""Checks on synthetic bars only. From research-harness/:

    PYTHONPATH=src:. python3 -B -m unittest -v packs.phase3_r2_slot04_mes_orb_fade_lucid.test_synthetic
"""
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from dataclasses import replace
from functools import cache
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import numpy as np

from harness import lucid_bridge as lucid, registry, stats
from harness.data import BarGrid
from harness.instruments import load_calendar, load_instrument
from harness.optimizer import assert_causal_strategy, simulate_generic_trades
from harness.prop_bridge import diversification, resolve_economics, screen_sessions
from packs.phase3_r2_slot04_mes_orb_fade_lucid import run_study
from packs.phase3_r2_slot04_mes_orb_fade_lucid.power import micros, payout_profile, synthetic_feeds, trade_profile
from packs.phase3_r2_slot04_mes_orb_fade_lucid.strategy import (
    GRID_LAYOUT, LATEST_EXIT_M, PARAM_GRID, REQUIRED_MINUTES, WARMUP_SESSIONS, generate_events,
)

MES = load_instrument("MES")
P10, P20 = PARAM_GRID["p10_c24"], PARAM_GRID["p20_c24"]
OPEN = 5000.0


@cache
def feeds(bps=0.0):
    """Two years with both eras, half-days, clock changes and the start of the unadjusted feed."""
    return synthetic_feeds(3, bps, 30.0, "2023-08-01", "2025-08-29")


def shifted(grid, offset):
    """Add a constant, or one constant per session."""
    offset = np.reshape(offset, (-1, 1))
    return replace(grid, **{name: getattr(grid, name) + offset for name in "OHLC"})


def mirrored(grid):
    return replace(grid, O=-grid.O, H=-grid.L, L=-grid.H, C=-grid.C)


def drawn(bars, day="2024-07-02", opening=(-20, 20), quiet=20):
    """One session drawn in ticks from a 5,000.00 open, after `quiet` sessions with a 40-tick opening range.

    `bars` maps a minute to (open, high, low, close). Other minutes stay flat at the last drawn close.
    """
    calendar = load_calendar(MES.calendar_name)
    every = np.arange(np.datetime64(day) - 60, np.datetime64(day) + 1)
    dates = [str(d) for d in every[np.is_busday(every)] if str(d) not in calendar.full_holidays]
    dates = [d for d in dates if d == day or calendar.session_end(d) == 1380][-quiet - 1:]
    ohlc = np.zeros((4, len(dates), 1381))
    ohlc[1, :, 931:946], ohlc[2, :, 931:946] = 20, -20
    ohlc[1, -1, 931:946], ohlc[2, -1, 931:946] = opening[1], opening[0]
    last = 0
    for m in range(946, 1381):
        ohlc[:, -1, m] = bars.get(m, (last,) * 4)
        last = ohlc[3, -1, m]
    end = np.array([calendar.session_end(d) for d in dates])
    for d, close in enumerate(end):
        ohlc[:, d, close + 1:] = np.nan
    ohlc[:, :, 0] = np.nan
    prices = OPEN + ohlc * MES.tick_size
    return BarGrid(np.array(dates, dtype="datetime64[D]").astype(np.int64), dates, *prices, np.ones(prices.shape[1:]),
                   ref=np.ones(len(dates), dtype=np.int64), session_end=end, is_shortened=end < 1380, symbol="MES")


def decisions(grid, params=P20):
    """(minute, side, stop, target, exit) on the drawn session."""
    events = generate_events(grid, MES, params)
    return [tuple(int(x) for x in row[[1, 3, 4, 5, 6]]) for row in events if row[0] == len(grid.dates) - 1]


# High of 28 is 8 ticks past the edge, a fifth of the usual 40. The close at 18 is back inside.
FAILED_HIGH = {950: (0, 28, 0, 25), 951: (25, 26, 17, 18)}


class Rules(unittest.TestCase):
    def test_failed_high_is_sold(self):
        # Stop 28 - 18 + 2 = 12. Target 18 to the middle of the range.
        self.assertEqual(decisions(drawn(FAILED_HIGH)), [(951, -1, 12, 18, 1011)])

    def test_failed_low_is_bought(self):
        bars = {m: (-o, -low, -h, -c) for m, (o, h, low, c) in FAILED_HIGH.items()}
        self.assertEqual(decisions(drawn(bars)), [(951, 1, 12, 18, 1011)])

    def test_one_bar_sweep(self):
        self.assertEqual(decisions(drawn({950: (0, 28, 0, 18)})), [(950, -1, 12, 18, 1010)])

    def test_updates_extreme_until_reentry_then_requires_a_new_probe(self):
        bars = {946: (0, 28, 0, 26), 947: (26, 31, 23, 24), 948: (24, 26, 18, 18), 949: (18, 27, 15, 19)}
        self.assertEqual(decisions(drawn(bars)), [(948, -1, 15, 18, 1008)])
        gap = drawn(bars)
        gap.C[-1, 947] = np.nan
        self.assertEqual(decisions(gap), [])

    def test_scale_uses_only_prior_openings_and_rounds_probe_up(self):
        grid = drawn(FAILED_HIGH)
        grid.H[:10, 935] += MES.tick_size  # median of 40 and 41 is 40.5, so require 9 ticks
        self.assertEqual(decisions(grid), [])
        grid.H[-1, 950] += MES.tick_size
        self.assertEqual(decisions(grid), [(951, -1, 13, 18, 1011)])

    def test_probe_threshold(self):
        short = {950: (0, 27, 0, 25), 951: (25, 26, 17, 18)}
        self.assertEqual(decisions(drawn(short)), [])
        self.assertEqual(decisions(drawn(short), P10), [(951, -1, 11, 18, 1011)])

    def test_close_on_the_edge_is_not_inside(self):
        self.assertEqual(decisions(drawn({950: (0, 28, 0, 20), 951: (20, 20, 19, 19)})), [(951, -1, 11, 19, 1011)])

    def test_stop_floor_and_cap(self):
        self.assertEqual(decisions(drawn({950: (0, 24, 0, 19)}), P10), [(950, -1, 10, 19, 1010)])
        deep = {950: (0, 80, 0, 15)}
        self.assertEqual(decisions(drawn(deep)), [(950, -1, 24, 24, 1010)])
        self.assertEqual(decisions(drawn(deep), PARAM_GRID["p20_c16"]), [(950, -1, 16, 16, 1010)])

    def test_accepted_breakout_is_left_alone(self):
        for minutes_outside, expected in ((30, 1), (31, 0)):
            bars = {950: (0, 30, 0, 30), 950 + minutes_outside: (30, 30, 15, 15)}
            self.assertEqual(len(decisions(drawn(bars))), expected)

    def test_no_trade_when_both_sides_fail_or_the_middle_is_passed(self):
        self.assertEqual(decisions(drawn({950: (0, 30, -30, 5)})), [])
        self.assertEqual(decisions(drawn({950: (0, 30, -5, -5)})), [])

    def test_calm_gate(self):
        for half, expected in ((40, 1), (41, 0)):       # 80 ticks is twice the median
            bars = {950: (0, half + 8, 0, 10)}
            self.assertEqual(len(decisions(drawn(bars, opening=(-half, half)))), expected)

    def test_entry_window_and_session_cap(self):
        sweep = (0, 28, 0, 18)
        self.assertEqual([row[0] for row in decisions(drawn({1110: sweep}))], [1110])
        self.assertEqual(decisions(drawn({1111: sweep})), [])
        self.assertEqual([row[0] for row in decisions(drawn({m: sweep for m in range(950, 1000, 10)}))],
                         [950, 960, 970, 980])

    def test_needs_twenty_earlier_opening_ranges(self):
        self.assertEqual(decisions(drawn(FAILED_HIGH, quiet=19)), [])
        gap = drawn(FAILED_HIGH)
        gap.H[-1, 940] = np.nan
        self.assertEqual(decisions(gap), [])

    def test_bad_parameters_are_refused(self):
        for change in (dict(probe_frac=0), dict(stop_cap_ticks=9), dict(lookback=0), dict(stop_floor_ticks=9),
                       dict(stop_cap_ticks=16.5), dict(max_hold_min=0), dict(max_hold_min=300)):
            with self.assertRaises(ValueError):
                generate_events(drawn({}), MES, {**P20, **change})


class HandWorkedTrades(unittest.TestCase):
    """Sold at 5,004.50 (18 ticks) with a 12-tick stop at 5,007.50 and an 18-tick target at 5,000.00."""

    def price(self, later, scenario="base", **changes):
        """Net dollars per micro. Both of the harness's engines have to agree."""
        grid = drawn({**FAILED_HIGH, 952: (18, 18, 18, 18), **later})
        scenario = {**resolve_economics("lucid", "MES")["cost_scenarios"][scenario], **changes}
        events = generate_events(grid, MES, P20)
        yard = np.full(len(grid.dates), 40.0)
        eo, tape, flags, names = lucid.build_phase1_tape(grid, yard, events, mode="standalone")
        funded, _, _ = lucid.price_phase1_tape(grid, yard, eo, tape, flags, names, scenario, instrument=MES,
                                               warmup_end_date=grid.dates[0], max_micros=40)
        generic = simulate_generic_trades(grid.O, grid.H, grid.L, grid.C, grid.session_end, events, MES.tick_size,
                                          scenario["slip_ticks"], np.zeros((len(grid.days), 2)), False,
                                          scenario.get("stop_first", True), False)
        self.assertEqual(len(funded), 1)
        self.assertEqual(funded[0, 2], generic[0, 4])
        self.assertEqual(funded[0, 1], generic[0, 1])
        return round(funded[0, 2] * MES.point_value - scenario["rt_fee"], 2), int(funded[0, 1])

    def test_target(self):
        self.assertEqual(self.price({960: (18, 18, 0, 5)})[1], 1011)    # touched, not traded through
        self.assertEqual(self.price({960: (18, 18, -1, 5)}), (20.62, 960))      # 4.50 points x $5 - $1.88

    def test_decision_close_is_not_the_fill(self):
        # Gaps two ticks down into the next open. The short earns 8 ticks at the timed exit.
        self.assertEqual(self.price({952: (16, 18, 8, 8)}), (8.12, 1011))

    def test_stop(self):
        self.assertEqual(self.price({960: (18, 30, 18, 25)}), (-16.88, 960))    # -3.00 points x $5 - $1.88
        # One tick each way: sold at 17, stopped at 29, filled at 30.
        self.assertEqual(self.price({960: (18, 30, 18, 25)}, "track2_1x"), (-18.13, 960))

    def test_gap_through_the_stop(self):
        self.assertEqual(self.price({960: (35, 36, 34, 35)}), (-23.13, 960))    # filled at the 5,008.75 open

    def test_both_in_one_bar(self):
        both = {960: (18, 31, -2, 25)}          # closes outside, so no second signal
        self.assertEqual(self.price(both), (-16.88, 960))
        self.assertEqual(self.price(both, "target_first"), (20.62, 960))

    def test_timed_exit(self):
        self.assertEqual(self.price({960: (18, 18, 10, 10)}), (8.12, 1011))     # 2.00 points x $5 - $1.88

    def test_half_day(self):
        self.assertEqual(decisions(drawn(FAILED_HIGH, day="2024-07-03")), [])
        self.assertEqual(len(decisions(drawn(FAILED_HIGH, day="2024-07-02"))), 1)


class Causality(unittest.TestCase):
    def test_every_arm_on_both_feeds(self):
        for role in ("primary", "secondary"):
            for arm, params in PARAM_GRID.items():
                with self.subTest(role=role, arm=arm):
                    lucid.verify_causality_suite(feeds()[role], MES, generate_events, params)

    def test_around_decisions_and_half_days(self):
        grid = feeds()["primary"]
        for arm, params in PARAM_GRID.items():
            events = generate_events(grid, MES, params)
            probes = [(int(d), int(m) + shift) for d, m in events[::len(events) // 3, :2] for shift in (-1, 0, 1)]
            probes += [(int(np.flatnonzero(grid.is_shortened)[0]), 945), (len(grid.dates) - 1, 1110)]
            for day, minute in probes:
                with self.subTest(arm=arm, day=day, minute=minute):
                    assert_causal_strategy(grid, MES, generate_events, params, probe_day=day, probe_m=minute)
                    lucid.assert_truncated_future_causal(grid, MES, generate_events, params, probe_day=day,
                                                         probe_m=minute)

    def test_a_peeking_version_is_caught(self):
        def peek(grid, instrument, params):
            """Acts one minute before the close that confirms the failure."""
            events = generate_events(grid, instrument, params).copy()
            events[:, 1] -= 1
            return events

        grid = feeds()["primary"]
        day, minute = peek(grid, MES, P20)[100, :2]
        for check in (assert_causal_strategy, lucid.assert_truncated_future_causal):
            with self.assertRaises(AssertionError):
                check(grid, MES, peek, P20, probe_day=int(day), probe_m=int(minute))


class Invariance(unittest.TestCase):
    def test_price_level_never_matters(self):
        grid = feeds()["primary"]
        per_session = np.random.default_rng(0).integers(-4000, 4000, len(grid.dates)) * MES.tick_size
        for arm, params in PARAM_GRID.items():
            base = generate_events(grid, MES, params)
            self.assertGreater(len(base), 300)
            for offset in (12347 * MES.tick_size, 0.1, per_session):    # the harness's shift, an off-tick roll, rolls
                with self.subTest(arm=arm):
                    np.testing.assert_array_equal(base, generate_events(shifted(grid, offset), MES, params))

    def test_highs_and_lows_are_treated_alike(self):
        grid = feeds()["primary"]
        events = generate_events(grid, MES, P20)
        events[:, 3] *= -1
        np.testing.assert_array_equal(events, generate_events(mirrored(grid), MES, P20))

    def test_both_mes_feeds_agree(self):
        primary, secondary = feeds()["primary"], feeds()["secondary"]
        start = primary.dates.index(secondary.dates[0]) + WARMUP_SESSIONS
        for params in PARAM_GRID.values():
            a, b = (generate_events(g, MES, params) for g in (primary, secondary))
            a, b = a[a[:, 0] >= start], b[b[:, 0] >= WARMUP_SESSIONS]
            a[:, 0] -= start - WARMUP_SESSIONS
            np.testing.assert_array_equal(a, b)


class Contract(unittest.TestCase):
    def test_every_possible_exit_and_entry_is_screened_before_scoring(self):
        grid = drawn(FAILED_HIGH)
        for minute in (931, 945, 951, 952, 1011, 1170):
            with self.subTest(minute=minute):
                missing = replace(grid, O=grid.O.copy())
                missing.O[-1, minute] = np.nan
                clean = screen_sessions(missing, max_exit_m=lucid.MAX_EXIT_M, required_minutes=REQUIRED_MINUTES)
                self.assertNotIn(grid.dates[-1], clean.dates)

    def test_every_event_is_tradable(self):
        for grid in (feeds()["primary"], feeds()["secondary"]):
            for params in PARAM_GRID.values():
                before = deepcopy(params)
                events = generate_events(grid, MES, params)
                self.assertEqual(params, before)
                self.assertEqual(events.dtype, np.int64)
                lucid.validate_generic_events(events, grid)
                day, minute, _, _, stop, target, exit_m = events.T
                self.assertTrue(((946 <= minute) & (minute <= 1110)).all())
                self.assertTrue((exit_m == minute + 60).all() and exit_m.max() <= LATEST_EXIT_M <= lucid.MAX_EXIT_M)
                self.assertTrue(((10 <= stop) & (stop <= params["stop_cap_ticks"]) & (target >= stop)).all())
                self.assertLessEqual(np.bincount(day).max(), 4)
                self.assertFalse(grid.is_shortened[day].any())

    def test_fresh_funded_account_trades_5_to_12_micros(self):
        self.assertEqual([micros(stop) for stop in (10, 12, 16, 20, 24)], [12, 10, 7, 6, 5])
        self.assertEqual([micros(stop, risk_frac=0.10) for stop in (10, 12, 16, 20, 24)], [16, 13, 10, 8, 6])

    def test_planted_edge_is_found_and_no_edge_is_not(self):
        for arm, params in PARAM_GRID.items():
            null, edge = (trade_profile(feeds(bps)["primary"], params) for bps in (0.0, 20.0))
            with self.subTest(arm=arm):
                self.assertLess(abs(null["gross_ticks"]), 4 * null["gross_se"])
                self.assertGreater(edge["gross_ticks"], 4 * edge["gross_se"])


class Study(unittest.TestCase):
    def test_reservation_is_admitted_as_the_first_study(self):
        with mock.patch("sys.argv", ["run_study.py", "--print-reservation"]), redirect_stdout(io.StringIO()) as out:
            run_study.main()
        spec = json.loads(out.getvalue())
        self.assertEqual(set(spec), {"mechanism_key", "hypothesis_family", "delta_min", "max_ruin_prob", "max_outlay",
                                     "params"})
        design = spec.pop("params")
        self.assertEqual(design, json.loads(json.dumps(run_study.build_design())))
        self.assertEqual((design["phase"], design["hypothesis_family"], design["B"]),
                         ("phase3", "mes_orb_fade_lucid", 2000))
        self.assertEqual((design["firm"], design["symbol"], design["arms"]["mode"]), ("lucid", "MES", "standalone"))
        self.assertEqual(design["arms"]["grid_layout"], GRID_LAYOUT)
        economics = design["economics"]
        self.assertEqual((economics["max_micros"], economics["n_slots"], economics["eval_fee"]), (40, 5, 156.10))
        self.assertEqual((MES.tick_size, MES.point_value, economics["default_slippage_ticks"],
                          economics["base_rt_fee"], economics["stress_rt_fee"]), (0.25, 5, 1, 1.88, 3.30))
        self.assertEqual(set(design["feeds"]), {"primary", "secondary", "mnq"})
        varying = {key for key in P10 if len({p[key] for p in PARAM_GRID.values()}) > 1}
        self.assertEqual(varying, {"probe_frac", "stop_cap_ticks"})
        self.assertEqual(len(PARAM_GRID), 4)
        with tempfile.TemporaryDirectory() as folder:
            host = registry.Phase1Registry(Path(folder) / "phase3_multi_instrument.jsonl", phase="phase3")
            row = host.reserve(spec.pop("mechanism_key"), design, pack_id="synthetic", dataset_hashes={"bars": "0"},
                               code_version="synthetic", require_design=True, **spec)
        self.assertEqual((row["study_s"], row["alpha_s"], row["prior_trials_total"]), (1, 0.05, 0))
        self.assertEqual(row["params_hash"], registry.params_digest(run_study.build_design()))
        self.assertGreaterEqual(design["B"], row["min_B"])

    def test_trade_table_covers_every_arm_and_era(self):
        section = run_study.trade_section(feeds()["primary"], run_study.build_design())
        rows = [line.split(" | ")[:2] for line in section.splitlines() if line.startswith("| p")]
        self.assertEqual(rows, [[f"| {arm}", era] for arm in PARAM_GRID for era in ("era_2020_2023", "era_2024_2026")])

    def test_trade_profile_excludes_warmup_and_overlaps(self):
        bars = {**FAILED_HIGH, 953: (18, 28, 17, 18)}  # second signal before first position closes
        single = trade_profile(drawn(bars, quiet=WARMUP_SESSIONS), P20)
        self.assertEqual((single["trades"], single["skipped"], single["per_session"]), (1, 0.5, 1.0))
        self.assertIsNone(single["gross_se"])
        self.assertEqual(trade_profile(drawn(bars), P20)["trades"], 0)
        self.assertEqual(trade_profile(drawn({}, quiet=WARMUP_SESSIONS), P20)["trades"], 0)

    def test_date_alignment_counts_flat_mes_days_on_losing_mnq_dates(self):
        mes = {"2024-07-01": 12., "2024-07-02": None, "2024-07-03": -100.}
        mnq = {"2024-07-02": -20., "2024-07-01": -40., "2024-07-05": -5.}
        diag = diversification(mes, mnq)
        self.assertEqual((diag["aligned_sessions"], diag["mnq_losing_days"], diag["overlap_days"]), (2, 2, 1))
        self.assertEqual(diag["cond_pnl_on_mnq_losing_days"], 6.)
        self.assertAlmostEqual(diag["daily_net_corr"], -1.)

    def test_a_failed_trade_table_does_not_void_the_study(self):
        done = dict.fromkeys(("study_id", "lead", "verdict", "verdicts", "evidence_coverage", "restrictions",
                              "actionable_change", "mnq_diagnostics", "ledger_head"))
        with (mock.patch("sys.argv", ["run_study.py"]), mock.patch.dict(os.environ, HARNESS_STUDY_S="1"),
              mock.patch.object(run_study, "run_prop_study", return_value=done) as study,
              mock.patch.object(run_study, "load_instrument_bars", side_effect=OSError("no bars")),
              redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()) as errors):
            run_study.main()
        self.assertIn("no bars", errors.getvalue())
        self.assertIsNone(study.call_args.args[1])      # the runner loads the host-bound feeds itself
        self.assertEqual(study.call_args.kwargs["ledger_path"], run_study.PACK / "ledger/trials.jsonl")
        self.assertEqual(study.call_args.kwargs["report_out"], run_study.PACK / "reports/study_report.md")
        self.assertEqual(study.call_args.args[2:], (generate_events, PARAM_GRID, GRID_LAYOUT))
        self.assertEqual(study.call_args.kwargs["study_s"], 1)
        for key, value in {**run_study.STUDY, **run_study.THRESHOLDS, **run_study.SCORING}.items():
            self.assertEqual(study.call_args.kwargs[key], value)

    def test_small_study_end_to_end(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.dict(os.environ):
            for name in ("HARNESS_RESERVATION_ID", "HARNESS_STUDY_S"):
                os.environ.pop(name, None)
            result = run_study.score_synthetic(feeds(), folder, B=8)
            ledger = [json.loads(line) for line in (Path(folder) / "trials.jsonl").read_text().splitlines()]
            self.assertEqual(stats.TrialLedger(Path(folder) / "trials.jsonl").verify_chain(), result["ledger_head"])
            self.assertIn("MNQ diversification", (Path(folder) / "report.md").read_text())
        self.assertEqual(ledger[0]["n_trials"], 0)
        self.assertEqual([row["status"] for row in ledger[1:]], ["PRE_REGISTERED"] * 4 + ["COMPLETED"] * 4)
        self.assertEqual(result["evidence_coverage"], "PROVISIONAL_PARTIAL_CONFIRMATION")
        self.assertEqual(set(result["restrictions"]), {"SYNTHETIC", "PROVISIONAL_PARTIAL_CONFIRMATION"})
        self.assertIsNone(result["news_coverage_status"])
        self.assertEqual(result["alpha_s"], 0.05)
        confirmation = result["session_counts"]["confirmation"]
        self.assertEqual(confirmation["era_2020_2023"]["aligned_sessions"], 0)
        self.assertEqual(confirmation["era_2024_2026"]["first"], feeds()["secondary"].dates[WARMUP_SESSIONS])
        self.assertEqual(result["design"], {**run_study.build_design(), "B": 8})
        self.assertFalse(result["actionable_change"])
        lead = result["lead"]
        payouts = payout_profile(feeds()["primary"], PARAM_GRID[lead], result["design"])
        for era, annual in payouts.items():
            row = next(r for r in result["rows"] if r["series"] == "primary" and r["arm"] == lead
                       and r["scenario"] == "base" and r["L"] == 21 and r["era"] == era)
            net = annual["total_net_payouts_settled"] - annual["total_eval_fees"] - annual["total_vps_fees"]
            self.assertAlmostEqual(net - annual["tax_escrow"], row["mean"], places=3)
            self.assertAlmostEqual(annual["net_after_tax_cash"], row["mean"], places=3)
        for arm in PARAM_GRID:
            self.assertEqual(result["verdicts"][arm]["verdict"], stats.KEEP)
            self.assertGreater(result["mnq_diagnostics"][arm]["aligned_sessions"], 400)
            self.assertIsNotNone(result["mnq_diagnostics"][arm]["cond_pnl_on_mnq_losing_days"])


if __name__ == "__main__":
    unittest.main()
