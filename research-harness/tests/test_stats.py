"""Statistics and trial-ledger fixtures. Synthetic data and fixed seeds only."""

import json
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path

import numpy as np

from harness.stats import (
    BLOCKS, CHANGE, DELTA_MIN, ERAS, INSUFFICIENT, KEEP, STRESSES, TrialLedger, _hash,
    adjacent_grid_check, annual_outcomes, circular_block_indices,
    compute_causal_half_edge_shift, effective_sample_size_nw, era_bootstrap_paths,
    evaluate_verdict, non_overlapping_cohorts, paired_bootstrap_summary,
    realized_haircut_summary, romano_wolf_max_t, volatility_tercile_breakdown)


def evidence(mean=150.0, adj_lower=40.0, upper=260.0, delta_min=DELTA_MIN["Q1"]):
    """Everything CHANGE needs, with a tie wherever SPEC 5.4 says >= 0."""
    cell = {"mean": mean, "adj_lower": adj_lower, "upper": upper}
    year = {"p_ruin": 0.02, "worst5_outlay": 600.0}
    return {
        "delta_min": delta_min,
        "unadj_dev": {era: {L: dict(cell) for L in BLOCKS} for era in ERAS},
        "nt_backadj": dict.fromkeys(ERAS, 0.0),
        "stresses": {name: {era: {"net_cash": 900.0, "delta": 0.0} for era in ERAS}
                     for name in STRESSES},
        "risk": {era: {"cand": dict(year), "base": dict(year)} for era in ERAS},
        "neighbors_ok": True,
    }


def spoiled(*faults):
    result = evidence()
    for (*keys, last), value in faults:
        node = result
        for key in keys:
            node = node[key]
        node[last] = value
    return result


# Each fault alone rules out CHANGE. A blocker proves KEEP, a doubt only leaves it open.
BLOCKERS = [
    *((("unadj_dev", era, L, "upper"), 99.0) for era in ERAS for L in BLOCKS),
    *((("stresses", name, era, "net_cash"), 0.0) for name in STRESSES for era in ERAS),
    *((("stresses", name, era, "delta"), -1.0) for name in STRESSES for era in ERAS),
    *((("risk", era, "cand", "p_ruin"), 0.03) for era in ERAS),
    *((("risk", era, "cand", "worst5_outlay"), 601.0) for era in ERAS),
]
DOUBTS = [
    *((("unadj_dev", era, L, "adj_lower"), 0.0) for era in ERAS for L in BLOCKS),
    *((("unadj_dev", era, L, "mean"), 99.0) for era in ERAS for L in BLOCKS),
    *((("nt_backadj", era), -1.0) for era in ERAS),
    (("neighbors_ok",), False),
]


class HalfEdgeTests(unittest.TestCase):
    def test_prior_only_mean_per_trade_by_hand(self):
        dates = ["2020-05-21", "2020-05-22", "2020-05-25", "2020-05-26", "2020-05-27"]
        trades = np.array([
            (0, 2, 10), (0, 3, 4), (0, 3, 8),  # VBreak2 re-enters: a mean of 6 per trade, not 12
            (1, 2, -2),
            (2, 2, 100), (2, 3, -30),          # a session never moves its own shift
            (3, 2, -400)], dtype=np.float64)
        h, valid = compute_causal_half_edge_shift(dates, *trades.T)
        np.testing.assert_array_equal(valid, [False, False, True, True, True])
        # Four columns indexed by sleeve code, the shape fleet_sim insists on.
        np.testing.assert_array_equal(h, [
            [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 2, 3], [0, 0, 18, 0], [0, 0, 0, 0]])

    def test_future_outcomes_never_move_an_earlier_shift(self):
        rng = np.random.default_rng(7)
        dates = np.arange("2019-11-25", "2021-01-01", dtype="datetime64[D]")
        session, sleeve = rng.integers(len(dates), size=600), rng.integers(2, 4, size=600)
        pts = rng.uniform(1, 9, size=600)
        h, valid = compute_causal_half_edge_shift(dates, session, sleeve, pts)
        self.assertEqual(str(dates[valid][0]), "2020-05-25")
        self.assertTrue((h[valid][:, [2, 3]] > 0).all() and (h[~valid] == 0).all())
        for d in (0, 181, 182, 183, 300):  # session 182 is the first valid one
            with self.subTest(d=d):
                future = np.where(session >= d, -1e6 * pts, pts)
                moved, _ = compute_causal_half_edge_shift(dates, session, sleeve, future)
                np.testing.assert_array_equal(moved[:d + 1], h[:d + 1])
                self.assertTrue((moved[d + 1:] != h[d + 1:]).any())

    def test_inputs_that_would_break_causality_are_refused(self):
        days = ["2020-06-01", "2020-06-02"]
        for error, dates, session, sleeve in (
            (ValueError, days[::-1], 0, 2),
            (ValueError, days[:1] * 2, 0, 2),
            (TypeError, [20200601, 20200602], 0, 2),
            (ValueError, days, -1, 2),  # a failed date lookup would land before every session
            (ValueError, days, 0, 1),
        ):
            with self.subTest(dates=dates, session=session, sleeve=sleeve):
                with self.assertRaises(error):
                    compute_causal_half_edge_shift(dates, [session], [sleeve], [1.0])

    def test_realized_haircut_by_sleeve_and_era(self):
        raw, shifted, sleeves = [10, 20, -6, 8, 4], [7, 14, -6, 2, 4], [2, 2, 2, 3, 3]
        era = realized_haircut_summary(raw, shifted, sleeves, [True, True, True, True, False])
        self.assertEqual(era["VORB"], {
            "n": 3, "raw_mean": 8.0, "shifted_mean": 5.0, "haircut_pct": 37.5})
        self.assertEqual(era["VBreak2"], {
            "n": 1, "raw_mean": 8.0, "shifted_mean": 2.0, "haircut_pct": 75.0})
        loser = realized_haircut_summary(raw, shifted, sleeves, [False, False, True, False, False])
        self.assertEqual((loser["VORB"]["n"], loser["VBreak2"]["n"]), (1, 0))
        self.assertTrue(np.isnan([row["haircut_pct"] for row in loser.values()]).all())


class BootstrapTests(unittest.TestCase):
    def test_blocks_are_seeded_contiguous_and_circular(self):
        n = 640
        for L in (5, 21, 63, 126):
            with self.subTest(L=L):
                paths = circular_block_indices(n, L, seed=3)
                self.assertEqual(paths.shape, (1000, 252))
                np.testing.assert_array_equal(paths, circular_block_indices(n, L, seed=3))
                self.assertFalse(np.array_equal(paths, circular_block_indices(n, L, seed=4)))
                inside = np.arange(1, 252) % L != 0
                steps = np.diff(paths, axis=1)[:, inside]
                self.assertEqual(set(steps.ravel().tolist()), {1, 1 - n})  # next, or wrapped
                visits = np.bincount(paths.ravel(), minlength=n)
                self.assertEqual(len(visits), n)
                # 394 visits expected each. Without wrapping, the era's end sessions get < 100.
                self.assertTrue(250 < visits.min() and visits.max() < 550)
        for L in (0, 21):
            with self.assertRaises(ValueError):
                circular_block_indices(20, L)

    def test_replicate_years_tile_the_whole_resampled_era(self):
        for n, K in ((1000, 4), (640, 3), (252, 1), (200, 1)):
            with self.subTest(n=n):
                era = circular_block_indices(n, 21, horizon=n, B=5, seed=9)
                years = era_bootstrap_paths(n, 21, B=5, seed=9)
                self.assertEqual(years.shape, (5, K, 252))
                np.testing.assert_array_equal(years.reshape(5, -1), np.tile(era, 2)[:, :K * 252])
        self.assertEqual(era_bootstrap_paths(640, 21, stride=21, B=2).shape, (2, 31, 252))

    def test_ci_of_the_expected_gain_is_calibrated(self):
        """400 four-year eras whose daily edge averages $1 and stays correlated for five days.

        E[DeltaCash] is $252. Blocks of 21 should cover it near 88% of the time (theory for
        this design). Resampling single days ignores the dependence and covers about 54%.
        """
        noise = np.random.default_rng(5).normal(0, 20, size=(400, 1008 + 5)).cumsum(axis=1)
        eras = 1.0 + noise[:, 5:] - noise[:, :-5]

        def coverage(L):
            paths = era_bootstrap_paths(1008, L, B=400, seed=1).reshape(1600, 252)
            visits = np.array([np.bincount(p, minlength=1008) for p in paths], dtype=np.float64)
            hits = 0
            for cash in eras @ visits.T:  # each year's cash is the sum over the days it visits
                cash = cash.reshape(400, 4)
                summary = paired_bootstrap_summary(cash, np.zeros_like(cash))
                low, high = summary["ci90_expected_delta"]
                hits += low <= 252 <= high
            return hits / len(eras)

        self.assertTrue(0.78 < coverage(21) < 0.97)
        self.assertLess(coverage(1), 0.70)

    def test_one_year_luck_is_not_uncertainty_about_the_mean(self):
        rng = np.random.default_rng(2)
        market, edge = rng.normal(0, 300, size=1008), rng.normal(2, 40, size=1008)
        paths = era_bootstrap_paths(1008, 21)
        base, cand = market[paths].sum(axis=2), (market + edge)[paths].sum(axis=2)
        summary, delta = paired_bootstrap_summary(cand, base), cand - base
        low, high = summary["ci90_expected_delta"]
        self.assertAlmostEqual(summary["expected_delta"], delta.mean())
        self.assertTrue(low < summary["expected_delta"] < high)
        # Four independent years per era: their mean is twice as certain as any one of them.
        self.assertEqual(summary["years_per_replicate"], 4)
        self.assertAlmostEqual(delta.std() / summary["se_expected_delta"], 2.0, delta=0.25)
        self.assertLess(summary["outcome_quantiles"]["P05"], low)
        self.assertGreater(summary["outcome_quantiles"]["P90"], high)
        # Shared paths cancel the market, which is 7.5 times noisier than the edge.
        self.assertLess(summary["se_expected_delta"], base.mean(axis=1).std() / 4)

    def test_unpaired_or_missing_cash_is_refused(self):
        cash = np.arange(12.0).reshape(6, 2)
        self.assertEqual(paired_bootstrap_summary(cash[:, 0], cash[:, 1])["years_per_replicate"], 1)
        for bad in (cash[:, :1], np.where(cash == 5, np.nan, cash)):
            with self.assertRaises(ValueError):
                paired_bootstrap_summary(cash, bad)

    def test_annual_outcomes(self):
        year = np.arange(100.0).reshape(50, 2)
        got = annual_outcomes(year, payouts=year >= 30, ruined=year < 7, outlay=year)
        for key, value in {"mean": 49.5, "P05": 4.95, "P10": 9.9, "P50": 49.5, "P90": 89.1,
                           "p_zero_payouts": 0.30, "p_ruin": 0.07, "worst5_outlay": 97.0}.items():
            self.assertAlmostEqual(got[key], value, msg=key)


class RomanoWolfTests(unittest.TestCase):
    def setUp(self):
        """Six correlated arms with true t of 5, 2.2, 1.8, 1, 0 and -1."""
        rng = np.random.default_rng(8)
        noise = 0.6 * rng.normal(size=(1000, 1)) + 0.8 * rng.normal(size=(1000, 6))
        self.delta = 100 * (np.array([5, 2.2, 1.8, 1, 0, -1]) + noise)

    def test_stepdown_matches_its_definition(self):
        out = romano_wolf_max_t(self.delta)
        t_null = (self.delta - out["mean"]) / out["se"]
        standing, p = set(range(6)), 0.0
        while standing:
            best = max(standing, key=lambda k: out["t_obs"][k])
            beaten = t_null[:, sorted(standing)].max(axis=1) >= out["t_obs"][best]
            p = max(p, (1 + beaten.sum()) / 1001)
            self.assertAlmostEqual(out["p_adj"][best], p)
            standing.remove(best)

    def test_adjustment_is_monotone_and_only_ever_costs(self):
        out = romano_wolf_max_t(self.delta)
        alone = [romano_wolf_max_t(self.delta[:, [k]])["p_adj"][0] for k in range(6)]
        overall = ((self.delta - out["mean"]) / out["se"]).max(axis=1)
        one_step = (1 + (overall[:, None] >= out["t_obs"]).sum(axis=0)) / 1001
        self.assertTrue((np.diff(out["p_adj"][np.argsort(-out["t_obs"])]) >= 0).all())
        self.assertTrue((alone <= out["p_adj"]).all())
        self.assertTrue((out["p_adj"] <= one_step).all())
        self.assertLess(out["p_adj"][1], one_step[1])  # stepping past the winner buys power

    def test_lower_bound_and_p_value_agree_on_the_best_arm(self):
        for winner in np.linspace(0, 400, 41):
            out = romano_wolf_max_t(self.delta - self.delta.mean(axis=0) + [winner, 0, 0, 0, 0, 0])
            best = np.argmax(out["t_obs"])
            self.assertEqual(out["p_adj"][best] <= 0.10, out["lower"][best] > 0)

    def test_twenty_null_arms_err_ten_percent_of_the_time_not_ninety(self):
        rng = np.random.default_rng(12)
        adjusted = alone = 0
        for _ in range(200):
            luck = rng.normal(size=20)  # each arm's sampling error. No arm has a true gain.
            out = romano_wolf_max_t(luck + rng.normal(size=(400, 20)))
            adjusted += out["p_adj"].min() <= 0.10
            alone += (out["mean"] - 1.2816 * out["se"]).max() > 0
        self.assertLess(adjusted / 200, 0.20)
        self.assertGreater(alone / 200, 0.70)

    def test_only_the_real_edge_among_twenty_null_arms_reaches_change(self):
        rng = np.random.default_rng(21)
        arms = [{era: {} for era in ERAS} for _ in range(21)]
        for era, n in zip(ERAS, (1008, 640)):
            daily = rng.normal(0, 60, size=(n, 21))
            daily[:, 20] += 20  # the only real edge, $5,040 a year
            for L in BLOCKS:
                cash = daily[era_bootstrap_paths(n, L, B=250)].sum(axis=2)  # (B, K, arms)
                adjusted = romano_wolf_max_t(cash.mean(axis=1))
                self.assertGreater(adjusted["mean"][:20].max(), DELTA_MIN["Q1"])  # luck looks good
                for k, cells in enumerate(arms):
                    paired = paired_bootstrap_summary(cash[:, :, k], np.zeros(cash.shape[:2]))
                    cells[era][L] = {"mean": paired["expected_delta"],
                                     "adj_lower": adjusted["lower"][k],
                                     "upper": paired["ci90_expected_delta"][1]}
        verdicts = [evaluate_verdict(**{**evidence(), "unadj_dev": cells})[0] for cells in arms]
        self.assertNotIn(CHANGE, verdicts[:20])
        self.assertEqual(verdicts[20], CHANGE)

    def test_a_copy_of_the_baseline_is_never_significant(self):
        winner = 100 + np.random.default_rng(3).normal(size=500)
        out = romano_wolf_max_t(np.column_stack([np.zeros(500), winner]))
        np.testing.assert_allclose(out["p_adj"], [1.0, 1 / 501])
        self.assertLessEqual(out["lower"][0], 0)
        with self.assertRaises(ValueError):
            romano_wolf_max_t(np.where(winner > 100, np.nan, winner))


class DiagnosticsTests(unittest.TestCase):
    def test_overlapping_years_are_not_independent(self):
        n = 20_000
        walk = np.append(0, np.random.default_rng(4).normal(size=n + 251)).cumsum()
        yearly = walk[252:] - walk[:-252]  # n daily starts of a 252-day sum

        def bartlett(lag):
            x = yearly - yearly.mean()
            return n / (1 + 2 * sum((1 - k / (lag + 1)) * (x[k:] @ x[:-k]) / (x @ x)
                                    for k in range(1, lag + 1)))

        n_eff = effective_sample_size_nw(yearly)
        self.assertAlmostEqual(n_eff, bartlett(252))
        self.assertEqual(n_eff, effective_sample_size_nw(yearly, max_lag=7))  # 252 is a floor
        self.assertAlmostEqual(effective_sample_size_nw(yearly, max_lag=504), bartlett(504))
        self.assertTrue(0.8 < n_eff / (n / 252) < 3)  # the truth is n / 252
        self.assertGreater(bartlett(7), 10 * n_eff)  # what a short lag would have claimed

    def test_effective_sample_size_edges(self):
        self.assertTrue(1 <= effective_sample_size_nw(np.arange(30.0)) <= 30)
        self.assertTrue(np.isnan(effective_sample_size_nw(np.ones(300))))

    def test_cohorts_share_no_session(self):
        dates = np.datetime64("2021-01-04") + np.arange(600)
        values = np.arange(600.0)
        values[:10] = values[349:] = np.nan  # warm-up, then starts with no full year left
        got = non_overlapping_cohorts(dates, values)
        self.assertEqual((got["N_years"], got["mean"], got["min"], got["max"]), (2, 136, 10, 262))
        self.assertEqual(got["cohorts"], [("2021-01-14", 10.0), ("2021-09-23", 262.0)])
        self.assertEqual(non_overlapping_cohorts(dates, np.full(600, np.nan))["N_years"], 0)

    def test_terciles_rank_starts_by_their_own_yardstick(self):
        yardsticks, starts = [5, 1, 3, 9, 7, 2, np.nan], [3, 0, 6, 1, 4, 5, 2]
        base = np.array([90, 50, 999, 10, 70, 20, 30])
        gain = np.array([4, 1, 999, 2, 5, 6, 3])
        got = volatility_tercile_breakdown(yardsticks, starts, base + gain, base)
        self.assertEqual({name: tuple(row.values()) for name, row in got.items()}, {
            "low": (2, 1.5, 15, 19, 4), "mid": (2, 4, 40, 42, 2), "high": (2, 8, 80, 84.5, 4.5)})

    def test_neighbors_are_one_step_along_one_axis(self):
        grid = np.full((3, 3), -9.0)
        grid[1, :] = grid[:, 1] = 5.0  # only the corners lose, and they are two steps away
        self.assertTrue(adjacent_grid_check(grid, (1, 1)))
        for neighbor, value in (((0, 1), -0.01), ((1, 2), np.nan)):
            bad = grid.copy()
            bad[neighbor] = value
            self.assertFalse(adjacent_grid_check(bad, (1, 1)))
        self.assertTrue(adjacent_grid_check(grid, (0, 0)))  # index -1 would hit a losing corner
        self.assertFalse(adjacent_grid_check([[50.0]], (0, 0)))


class VerdictTests(unittest.TestCase):
    def test_every_mix_of_faults_gets_exactly_one_verdict(self):
        self.assertEqual(evaluate_verdict(**evidence()), (CHANGE, []))
        faults = BLOCKERS + DOUBTS
        for mix in (*combinations(faults, 1), *combinations(faults, 2)):
            verdict, reasons = evaluate_verdict(**spoiled(*mix))
            expected = KEEP if any(fault in BLOCKERS for fault in mix) else INSUFFICIENT
            self.assertEqual(verdict, expected, mix)
            self.assertTrue(reasons, mix)

    def test_sixty_dollars_is_open_when_wide_and_settled_when_tight(self):
        wide = evidence(mean=60.0, adj_lower=-210.0, upper=330.0)
        tight = evidence(mean=60.0, adj_lower=40.0, upper=80.0)
        self.assertEqual(evaluate_verdict(**wide)[0], INSUFFICIENT)
        self.assertEqual(evaluate_verdict(**tight)[0], KEEP)

    def test_thresholds_and_outlay_budget(self):
        self.assertEqual(evaluate_verdict(**evidence(mean=100.0, upper=100.0))[0], CHANGE)
        self.assertEqual(evaluate_verdict(**evidence(delta_min=DELTA_MIN["Q2"]))[0], INSUFFICIENT)
        costlier = spoiled((("risk", ERAS[1], "cand", "worst5_outlay"), 1500.0))
        for budget, expected in ((0.0, KEEP), (1400.0, KEEP), (2000.0, CHANGE)):
            with self.subTest(budget=budget):
                self.assertEqual(evaluate_verdict(**costlier, budget=budget)[0], expected)

    def test_missing_evidence_never_reads_as_change(self):
        for path, _ in BLOCKERS + DOUBTS[:-1]:
            verdict, _ = evaluate_verdict(**spoiled((path, np.nan)))
            self.assertNotEqual(verdict, CHANGE, path)
        partial = evidence()
        del partial["stresses"]["half_edge"]
        with self.assertRaises(KeyError):
            evaluate_verdict(**partial)


class TrialLedgerTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "ledger" / "trials.jsonl"
        self.ledger = TrialLedger(self.path)

    def register(self, **params):
        return self.ledger.preregister("Q1", "reserve", params, "unadj_dev", "4f1f0e8")

    def rows(self):
        return [json.loads(line) for line in self.path.read_text().splitlines()]

    def test_genesis_counts_prior_trials_once(self):
        with self.assertRaises(ValueError):
            self.register()  # nothing runs before the prior trials are on the record
        genesis = self.ledger.seed_prior_trials()
        self.assertEqual(self.ledger.seed_prior_trials(), genesis)
        self.assertEqual(self.rows(), [genesis])
        self.assertEqual((genesis["seq"], genesis["n_trials"]), (0, 36_380))
        self.assertEqual(sorted(genesis["prior_trials"].values()), [92, 36_288])
        self.assertEqual(self.ledger.verify_chain(), genesis["entry_hash"])

    def test_trials_are_registered_before_and_counted_once_after(self):
        self.ledger.seed_prior_trials()
        kept, crashed = self.register(reserve=1000), self.register(reserve=0)
        # As numbers these keys sort 5, 21, 126. As JSON strings they sort 126, 21, 5.
        metrics = {126: np.float64(1.5), 21: np.arange(2), 5: np.bool_(True)}
        self.ledger.complete(kept, metrics, KEEP)
        self.ledger.complete(crashed, {"error": "timeout"}, None, status="FAILED")
        rows = self.rows()
        self.assertEqual([(row["status"], row["n_trials"]) for row in rows], [
            ("GENESIS", 36_380), ("PRE_REGISTERED", 36_380), ("PRE_REGISTERED", 36_380),
            ("COMPLETED", 36_381), ("FAILED", 36_382)])
        self.assertEqual([row.get("trial_id") for row in rows],
                         [None, kept, crashed, kept, crashed])
        self.assertEqual(rows[3]["metrics"], {"126": 1.5, "21": [0, 1], "5": True})
        self.assertEqual(self.ledger.verify_chain(), rows[-1]["entry_hash"])
        for trial_id, status in ((kept, "COMPLETED"), ("Q1-99999", "FAILED"), (crashed, "SKIPPED")):
            with self.subTest(trial_id=trial_id), self.assertRaises(ValueError):
                self.ledger.complete(trial_id, {}, KEEP, status=status)
        self.assertEqual(self.rows(), rows)

    def test_tampering_breaks_the_chain_and_blocks_new_rows(self):
        self.ledger.seed_prior_trials()
        self.ledger.complete(self.register(reserve=1000), {"delta": -40.0}, KEEP)
        lines = self.path.read_text().splitlines(keepends=True)
        tip = self.ledger.verify_chain()

        def edited(i, rehash=False, **changes):
            row = {**json.loads(lines[i]), **changes}
            if rehash:
                del row["entry_hash"]
                row["entry_hash"] = _hash(row)
            return [*lines[:i], json.dumps(row) + "\n", *lines[i + 1:]]

        for name, forged in {
            "edited metric": edited(2, metrics={"delta": 400.0}),
            "fewer prior trials": edited(0, n_trials=0),
            "edited row with its own hash redone": edited(1, rehash=True, params={"reserve": 0}),
            "deleted registration": [lines[0], lines[2]],
            "swapped rows": [lines[0], lines[2], lines[1]],
            "torn last row": [*lines[:2], lines[2][:30]],
        }.items():
            with self.subTest(name):
                self.path.write_text("".join(forged))
                with self.assertRaises(ValueError):
                    self.ledger.verify_chain()
                with self.assertRaises(ValueError):
                    self.register()
        # A cut tail still verifies. Only a tip hash pinned elsewhere gives it away.
        self.path.write_text("".join(lines[:-1]))
        self.assertNotEqual(self.ledger.verify_chain(), tip)

    def test_parallel_runs_cannot_fork_the_chain(self):
        self.ledger.seed_prior_trials()
        with ThreadPoolExecutor(4) as pool:
            ids = list(pool.map(lambda arm: self.register(arm=arm), range(12)))
        self.assertEqual(len(set(ids)), 12)
        self.assertEqual(self.ledger.verify_chain(), self.rows()[-1]["entry_hash"])
        self.assertEqual(len(self.rows()), 13)


if __name__ == "__main__":
    unittest.main()
